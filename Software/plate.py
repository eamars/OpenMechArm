"""What the touch probe's touches on the base plate say of the arm's zeros. The arm keeps where it felt the plate right after its zeros were shown by their pins; what has changed since is what its
zeros are off by, if one set of zeros explains it all. J6 the plate does not tell: the tip stands on its axis.

    plate = Plate(file)             file: where it is kept, on the arm's computer. None: nowhere
    plate.known                     whether there is anything to hold a later touch against
    plate.learns(felt, ends)        felt: the joints' angles at each of TOUCHES, degrees; ends: where J6 felt the two ends of the probe's lock ring as it put it back
    plate.beside(felt)              J1 to J5: how many degrees more each joint says than it did then, and "" or why nothing can be told from these touches
    plate.looks(felt)               the same from LOOKS alone, three touches: "" while all is as it was, else what does not fit. It does not say why
    plate.zero_moved(j, by)         joint j, 0 to 4, keeps a new zero that is so many degrees off the one it had then
    plate.turned(ends)              J6: the same, told by the lock ring, to some 0.15 degrees
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "CAD/probe", "arm")) if p not in sys.path]

import kept  # noqa: E402
import probes  # noqa: E402
from tool_change import ARM, TIP, TOOLS  # noqa: E402

TOUCHES = tomllib.loads((REPO / "arm" / "touches.toml").read_text(encoding="utf-8"))["touch"]
BALL = probes.table()[probes.fitted()]["stylus"][2] / 2
SEEMS = 0.15                    # mm: a quick look that misses by more. By sum it never does so for nothing, also not with a cheap probe, and it finds a stylus 0.3 longer, a plate moved by 0.5, a link slipped by 0.2 degrees
MISSES = 0.10                   # mm: a touch that misses by more than this, and nothing is taken (docs/developments_plans/ADR-013-v2/research/fine-zero.md)
TOLD = 5                        # joints the plate tells of
STEP = 1e-5
BALL_AT = TIP[TOOLS.index("touch probe")] @ np.array([0.0, 0.0, -BALL, 1.0])          # its middle, in the tool face's frame

_place, _face = (np.array([t[what] for t in TOUCHES], float) for what in ("place", "face"))
LOOKS = tuple(sorted((k for k, t in enumerate(TOUCHES) if "look" in t), key=lambda k: TOUCHES[k]["look"]))        # its top, its front edge and a side
_fits = np.array([t["what"] != "watch" for t in TOUCHES])


def _over(joints, which=slice(None)):
    """mm: how far off the drawn plate the ball is at each touch, with these angles."""
    balls = np.array([(ARM.fk(np.radians(q)) @ BALL_AT)[:3] for q in joints])
    return np.einsum("ni,ni->n", balls - _place[which], _face[which]) - BALL


def _slope(joints, which=slice(None)):
    """mm for each degree of J1 to J5."""
    return np.stack([(_over(joints + STEP * np.eye(6)[j], which) - _over(joints - STEP * np.eye(6)[j], which)) / (2 * STEP) for j in range(TOLD)], 1)


class Plate:
    def __init__(self, file=None):
        self.file, its = file, (kept.read(file, {}) if file else {})
        self.felt, self.ends = (its["felt"], its["ends"]) if its.get("touches") == self._which() else (None, None)      # else the places have been chosen anew since

    @staticmethod
    def _which():
        return [t["joints"] for t in TOUCHES]

    known = property(lambda self: self.felt is not None)

    def learns(self, felt, ends):
        self.felt, self.ends = np.round(felt, 5).tolist(), [round(float(ends[way]), 3) for way in (-1, 1)]
        self._keeps()

    def _keeps(self):
        if self.file:
            kept.write(self.file, {"touches": self._which(), "felt": self.felt, "ends": self.ends})

    def zero_moved(self, j, by):
        """This joint keeps a new zero, by which it says so many degrees more than it did then: what was felt is told in its new angles from now on."""
        felt = np.array(self.felt)
        felt[:, j] += by
        self.felt = np.round(felt, 5).tolist()
        self._keeps()

    def forgets(self):
        self.felt = self.ends = None
        if self.file:
            kept.write(self.file, {})

    def beside(self, felt):
        """Also from the first few of the touches: then only as far as those tell it, and nothing is said of whether it all fits."""
        felt = np.array(felt, float)
        some, off = slice(len(felt)), np.zeros(6)
        fits, whole = _fits[some], len(felt) == len(TOUCHES)
        then = _over(np.array(self.felt)[some], some) if self.known else np.zeros(len(felt))
        for _ in range(4):
            slope = _slope(felt - off, some)[fits]
            hair = 0.0 if whole else 1e-3                       # what those do not tell stays as it was
            left = (_over(felt - off, some) - then)[fits]
            off[:TOLD] += np.linalg.solve(slope.T @ slope + hair * np.eye(TOLD), slope.T @ left - hair * off[:TOLD])
        misses = np.abs(_over(felt - off, some) - then)
        if whole and misses.max() > MISSES:
            k = int(misses.argmax())
            return off[:TOLD], f"at {words(TOUCHES[k])} the plate is felt {misses[k]:.1f} mm beside where these zeros would have it"
        return off[:TOLD], ""

    def looks(self, felt):
        which = list(LOOKS)
        misses = np.abs(_over(np.array(felt, float), which) - _over(np.array(self.felt)[which], which))
        k = int(misses.argmax())
        return f"at {words(TOUCHES[which[k]])} the plate is felt {misses[k]:.1f} mm beside where it was" if misses[k] > SEEMS else ""

    def turned(self, ends):
        return float(np.mean([ends[way] - was for way, was in zip((-1, 1), self.ends)]))


def words(touch):
    x, y, _ = touch["place"]
    side = {(0, 0, 1): "the top", (1, 0, 0): "the front edge", (0, 1, 0): "the edge on its left", (0, -1, 0): "the edge on its right", (-1, 0, 0): "the back edge"}[tuple(round(v) for v in touch["face"])]
    return f"{side}, {x:.0f} mm in front of the base's middle and {abs(y):.0f} to its {'left' if y > 0 else 'right'},"
