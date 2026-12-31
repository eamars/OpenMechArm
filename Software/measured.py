"""The arm as it was measured, against the arm as it is drawn. Every job thinks in the drawn arm: it wants the tool where the drawn arm would have it. This turns the drawn arm's angles into those at which the
measured arm has its tool there, and back. link.py asks it for every path on its way to the control board, and for everything that comes from there, so no job has to know of it.

    arm = Measured(file)            kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    arm.known                       whether the arm has been measured. If not, both ways leave every angle as it is
    arm.own(rows, tool, tip)        the joints' own angles for rows of the drawn arm's, degrees. tip: the point that has to be in its place, seen from the tool face, mm
    arm.drawn(angles, tool, tip)    the way back, for one row
    arm.learns(numbers, misses)     those of measuring.Shape, as the touches gave them (touched.py); and the mm by which the touches missed that were kept out of the fit
    arm.zero_moved("J3", by)        its zero was newly shown, and the joint says so many degrees more than it did when the arm was measured: the numbers take that up
    arm.forgets()                   a joint or a link was off: it is another arm

The tip comes to its place, to a hundredth of a millimetre. How the tool leans follows as far as it can: with J5 nearly straight, J4 would have to turn by many degrees for a tenth of a degree of lean. There it turns by
about one at the most, smoothly, and what is left of the lean is left.

What the numbers rest on is the joints' zeros as they were. One that is newly shown is set fine by the touch probe before any job runs, and then they hold again (docs/zeroing.md).
"""

from __future__ import annotations

import hashlib
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "arm", "sim", "CAD")) if p not in sys.path]

import kept  # noqa: E402

SOFT = 0.12                     # how nearly straight J5 has to be, as its sine, before the lean gives way: J4 then turns by 1 / (2 SOFT) of the lean at the most, 4 degrees for each
FAR = 50.0                      # mm that count as much as one radian there
ROWS = 2000                     # so many at once


@lru_cache(1)
def _shape():
    import measuring
    return measuring.Shape()


@lru_cache(None)
def _sag(tool):
    import measuring
    return measuring.Sag(tool)


def _drawing():
    """Of the drawn arm: numbers say how far an arm is off this one, and off no other."""
    arm = _shape().arm
    return hashlib.md5(np.concatenate([np.ravel(v) for v in (arm.axes, arm.points, arm.home)]).round(6).tobytes()).hexdigest()


def _cross(m):
    """The way by which one attitude is turned from another, from their product: small turns only."""
    return np.stack([m[:, 2, 1] - m[:, 1, 2], m[:, 0, 2] - m[:, 2, 0], m[:, 1, 0] - m[:, 0, 1]], 1) / 2


class Measured:
    def __init__(self, file=None):
        self.file, its = file, kept.read(file, {}) if file else {}
        self.numbers, self.misses = (np.array(its["numbers"]), its["misses"]) if its and its["of"] == _drawing() else (None, None)

    known = property(lambda self: self.numbers is not None)

    def _is(self, numbers, misses):
        self.numbers, self.misses = numbers, misses
        if self.file:
            kept.write(self.file, {} if numbers is None else {"of": _drawing(), "numbers": numbers.tolist(), "misses": misses})

    def learns(self, numbers, misses):
        numbers = np.array(numbers, float)
        numbers[48:51] = numbers[76] = 0.0                      # the probe's own
        self._is(numbers, round(float(misses), 4))

    def zero_moved(self, joint, by):
        if self.known:
            numbers = self.numbers.copy()
            numbers[8 * _shape().arm.names.index(joint) + 7] -= np.radians(by)
            self._is(numbers, self.misses)

    def forgets(self):
        if self.known:
            self._is(None, None)

    # ---- there and back
    def own(self, rows, tool=None, tip=(0.0, 0.0, 0.0)):
        rows = np.asarray(rows, float)
        if not self.known or not len(rows):
            return rows
        return np.concatenate([self._own(rows[k:k + ROWS], tool, tuple(tip)) for k in range(0, len(rows), ROWS)])

    def _own(self, rows, tool, tip):
        shape, q = _shape(), np.radians(rows)
        meant, stands = shape.tip(np.zeros(shape.N), q, 0.0, tip, turned=True)
        sag, back = _sag(tool)(q, meant), self._back(q, meant)
        for again in range(3):
            at, turned = shape.tip(self.numbers, q, sag, tip, turned=True)
            lean = _cross(stands @ turned.transpose(0, 2, 1)) * (again == 0)
            q = q + np.einsum("nij,nj->ni", back, np.concatenate([(meant - at) / FAR, lean], 1))
        return np.degrees(q)

    @staticmethod
    def _back(q, tips):
        """What each joint turns for each mm / FAR that the tip is to move and each radian that the tool is to turn."""
        arm, n = _shape().arm, len(q)
        rot, at, way = np.broadcast_to(np.eye(3), (n, 3, 3)), np.zeros((n, 3)), np.zeros((n, 6, 6))
        for j in range(6):
            x, y, z = arm.axes[j]
            axis, on = rot @ arm.axes[j], np.einsum("nij,j->ni", rot, arm.points[j]) + at
            way[:, :3, j], way[:, 3:, j] = np.cross(axis, tips - on) / FAR, axis
            k, t = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]]), q[:, j, None, None]
            r = np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * (k @ k)
            at = at + np.einsum("nij,nj->ni", rot, arm.points[j] - r @ arm.points[j])
            rot = rot @ r
        turned = way.transpose(0, 2, 1)
        return np.linalg.solve(turned @ way + SOFT ** 2 * np.eye(6), turned)

    def drawn(self, angles, tool=None, tip=(0.0, 0.0, 0.0)):
        angles = np.asarray(angles, float)
        if not self.known:
            return angles
        at, step = angles.copy(), 1e-3
        for _ in range(4):
            its = self.own(np.vstack([at, at + step * np.eye(6)]), tool, tip)
            at = at - np.linalg.solve((its[1:] - its[0]).T / step, its[0] - angles)
        return at
