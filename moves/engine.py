"""Makes every motion of the arm: how each joint gets to where a job wants the tool, and when.

    way = Motion(stands)                        where the arm stands: six angles, degrees
    way.joints(there)                           all joints together, to six angles, or to a pose of the tool
    way.line([0, 0, -15], speed=15)             straight, mm in the arm's frame, the tool keeping its direction
    way.along(poses, speed=80)                  along poses, 4 x 4, or six angles each, the first where the arm stands; between() gives points close enough together
    way.wait(0.4)                               seconds
    way.mark("lifted")                          a name for this moment
    path = way.path()                           a Path

Motion(stands, tip) speaks of the working point of what the arm carries: its pose as seen from the tool face. Without it, of the tool face itself.

A stretch begins and ends at rest, and takes as long as its limits ask for. The joints' own always hold: arm/arm.toml, arm/sizing.py. Besides, where a job says so:
    speed       mm/s of the working point
    gentle      mm/s2 of the working point
    seconds     it takes at least so long

Motion(stands, share=0.5) lets no joint do more than this share of what it may, all the way; one number, or one for each joint. Half of an acceleration is kept for speeding up along the way and half for its bends.

What else changes on the way goes along as columns of the job's own: Motion(stands, tool=1), and way.has(tool=0) from there on. A number with a point is led along with the arm from row to
row, anything else changes at once.

Where a job leaves open how the tool is held, as a nozzle may turn about itself, it finds out what is free at places along its way, says what it likes less, and choose() picks for all of
them together. What comes out goes along as six angles each.

Whether the arm may go such a way is for moves/trial.py.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path as File

import numpy as np

REPO = File(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "arm"),) if p not in sys.path]

import buses  # noqa: E402
import kinematics  # noqa: E402
import sizing  # noqa: E402

ARM, JOINTS = kinematics.load(), buses.joints()
SPEEDS, HARDEST = np.array([j["speed_limit"] for j in JOINTS], float), sizing.ACCEL_DEG_S2             # degrees/s, degrees/s2
TRUE = 0.02                     # mm: nowhere does the working point leave the straight way from one row to the next by more
STEP = 0.5                      # mm, and degrees: so far a stretch goes from row to row, at most
OVER = 12.0                     # degrees: where a joint would turn more from one pose to the next, the wrist would turn over
JUMP = 50.0                     # degrees: the same between two places for which choose() picks, which lie farther apart


class NoWay(RuntimeError):
    """The arm cannot go like this. Its words say where, and why. place = at which of the places it was asked for, if it was asked for several."""

    def __init__(self, words, place=None):
        super().__init__(words)
        self.place = place


def answer(pose, stands, arm=ARM, far=None):
    """The six angles, degrees, at which the tool is held like this, in the posture in which the arm stands: facing its tool, elbow up, J5 on the same side. far = no joint may be farther
    than this from where it stands, and the posture is then not asked for. None if there are none."""
    stands = np.asarray(stands, float)
    found = [(q, np.degrees(q)) for q in arm.ik(pose)]
    if far is None:
        found = [d for q, d in found if d[4] * stands[4] > 0 and arm.working(q)]
    else:
        found = [d for _, d in found if np.abs(d - stands).max() < far]
    return min(found, key=lambda d: np.abs(d - stands).max(), default=None)


def between(a, b, step=STEP):
    """Points on the straight way from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + (b - a) * np.linspace(0, 1, max(8, math.ceil(np.linalg.norm(b - a) / step)) + 1)[:, None]


def points(angles, arm=ARM):
    """Where the working point is, for many rows of six angles at once."""
    p = np.tile(arm.home[:3, 3], (len(angles), 1))
    for axis, point, angle in reversed(list(zip(arm.axes, arm.points, np.radians(angles).T))):
        axis, v = np.asarray(axis, float), p - point
        c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
        p = point + v * c + np.cross(axis, v) * s + axis * (v @ axis)[:, None] * (1 - c)
    return p


def choose(ways, costs, gaps, leap=None, price=None):
    """How the tool is held at each of many places along a way: one of the ways that are free there, so that the joints have the least to do over all of them together.
    ways = for each place six angles for each way to hold it; costs = how much the job would rather not, s, for each of these; gaps = s that the arm has from each place to the next.
    leap = for each place the one before it from which it can also be reached through the free air, in any posture, or -1; price = what that costs, s.
    The way taken at each place (-1 where the arm goes through the air instead), and the places reached so.

    It is the shortest way through a ladder: a rung for each place, on it what is free there, and between rungs the time that the joints need. (Zhang and others, 2021, do this for printers
    with a tilting table; here the tool's free turn about itself is the choice, which those machines do not have.)"""
    cost, back = [np.asarray(costs[0], float)], [None]
    for i in range(1, len(ways)):
        here, last = ways[i], ways[i - 1]
        new, best = np.full(len(here), np.inf), np.zeros(len(here), int)
        if len(here) and len(last):
            step = np.abs(here[:, None] - last[None])
            need = (step / SPEEDS).max(2)
            each = need + 0.1 * (step / SPEEDS).sum(2) + 5.0 * np.maximum(need - gaps[i - 1], 0.0)
            each[(step > JUMP).any(2)] = np.inf
            total = cost[-1][None, :] + each
            best = total.argmin(1)
            new = total[np.arange(len(best)), best]
        if leap is not None and leap[i] >= 0:
            j = int(cost[leap[i]].argmin())
            over = cost[leap[i]][j] + price[i]
            best = np.where(over < new, -1 - j, best)
            new = np.minimum(over, new)
        cost.append(new + costs[i])
        back.append(best)
    taken, leaps, i = np.full(len(ways), -1), [], len(ways) - 1
    if not np.isfinite(cost[i]).any():
        place = next(k for k, c in enumerate(cost) if not np.isfinite(c).any())
        raise NoWay(f"no way of holding the tool leads past place {place} of {len(ways)}", place)
    taken[i] = cost[i].argmin()
    while i > 0:
        k = back[i][taken[i]]
        if k < 0:
            leaps.append(i)
            i, k = leap[i], -1 - k
        else:
            i -= 1
        taken[i] = k
    return taken, leaps


def smoothed(v, rounds):
    """Values led more softly from one to the next; the ends stay."""
    v = v.copy()
    for _ in range(rounds):
        v[1:-1] = v[1:-1] / 2 + (v[:-2] + v[2:]) / 4
    return v


def timed(angles, points, speed, speeds, hardest, gentle):
    """Seconds for each step of a way, and how fast each joint turns as the step begins and as it ends, degrees/s; as short as these allow: the speed of the working point in each step or in
    all, each joint's speed and acceleration, the working point's acceleration. Counted along whichever goes farther from row to row, as the point may stand still while a joint turns.
    From row to row each joint follows a curve that has its speed at both, so that nothing jerks. Only where that would lead the point off its way it goes straight, and rounds no corner."""
    turned, gone = np.diff(angles, axis=0), np.diff(points, axis=0)
    long = np.maximum(np.maximum(np.abs(turned).max(1), np.linalg.norm(gone, axis=1)), 1e-4)
    turned, gone = turned / long[:, None], gone / long[:, None]
    slope, far = np.abs(turned), np.linalg.norm(gone, axis=1)
    top = np.minimum(speed / np.maximum(far, 1e-9), (speeds / np.maximum(slope, 1e-9)).min(1))
    middle = (long[1:] + long[:-1]) / 2
    joints_bend, bend = np.abs(np.diff(turned, axis=0)) / middle[:, None], np.linalg.norm(np.diff(gone, axis=0), axis=1) / middle
    square = np.minimum((hardest / 2 / np.maximum(joints_bend, 1e-9)).min(1), gentle / 2 / np.maximum(bend, 1e-9))
    gain = (2 * long * np.minimum((hardest / 2 / np.maximum(slope, 1e-9)).min(1), gentle / 2 / np.maximum(far, 1e-9))).tolist()
    v = [0.0, *np.minimum(square, np.minimum(top[1:], top[:-1]) ** 2).tolist(), 0.0]                    # speed squared at each row
    for i in range(1, len(v)):
        v[i] = min(v[i], v[i - 1] + gain[i - 1])
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], v[i + 1] + gain[i])
    v = np.sqrt(v)
    steps = 2 * long / np.maximum(v[1:] + v[:-1], 1e-6)
    rounded = lambda along: np.vstack([along[:1], (along[1:] + along[:-1]) / 2, along[-1:]])
    beside = np.linalg.norm(rounded(gone)[:-1] - gone, axis=1) * v[:-1] + np.linalg.norm(rounded(gone)[1:] - gone, axis=1) * v[1:]
    straight = (4 / 27 * steps * beside > TRUE)[:, None]
    begins, ends = (np.where(straight, turned, rounded(turned)[its]) * v[its][:, None] for its in (slice(None, -1), slice(1, None)))
    return steps, np.stack([begins, ends], 1)


class Path:
    """One motion, ready: seconds and angles, a row for each moment, and for each step between two how fast each joint turns as it begins and as it ends. marks = {name: row}; columns = {name: a value for each row}."""

    def __init__(self, t, angles, rates=None, marks=None, columns=None):
        self.t, self.angles = np.asarray(t, float), np.asarray(angles, float)
        self.rates, self.marks, self.columns = rates, dict(marks or {}), {k: np.asarray(v) for k, v in (columns or {}).items()}

    def __len__(self):
        return len(self.t)

    @property
    def seconds(self):
        return float(self.t[-1] - self.t[0])

    def every(self, period):
        """The same, with a row every so many seconds, and one at its end."""
        if len(self.t) < 2:
            return self
        t = self.t[0] + np.minimum(np.arange(math.ceil(self.seconds / period - 1e-6) + 1) * period, self.seconds)
        i = np.clip(np.searchsorted(self.t, t + 1e-9, "right") - 1, 0, len(self.t) - 2)
        long = (self.t[i + 1] - self.t[i])[:, None]
        s, turn = np.clip((t - self.t[i])[:, None] / long, 0, 1), self.angles[i + 1] - self.angles[i]
        angles = self.angles[i] + s * turn
        if self.rates is not None:
            angles = self.angles[i] + s ** 2 * (3 - 2 * s) * turn + s * (1 - s) * long * ((1 - s) * self.rates[i, 0] - s * self.rates[i, 1])
        most = np.abs(turn).argmax(1)[:, None]          # how far it is from row to row, by the joint that turns most: a number is led along with it, and not with the clock
        whole = np.take_along_axis(turn, most, 1)
        gone = np.where(np.abs(whole) > 1e-9, np.take_along_axis(angles - self.angles[i], most, 1) / np.where(whole == 0, 1, whole), s)[:, 0]
        columns = {k: v[i] + gone * (v[i + 1] - v[i]) if v.dtype.kind == "f" and v.ndim == 1 else v[np.where(gone > 1e-9, i + 1, i)] for k, v in self.columns.items()}
        return Path(t, angles, None, {n: int(np.searchsorted(t, self.t[k] - 1e-9)) for n, k in self.marks.items()}, columns)

    def row(self, k):
        """One moment, under the names of the columns of its file."""
        return {**{f"J{j + 1}_deg": a for j, a in enumerate(self.angles[k])}, **{n: v[k] for n, v in self.columns.items()}}

    def table(self):
        """All of it so, for a file."""
        return {"t_s": self.t, **{f"J{j + 1}_deg": a for j, a in enumerate(self.angles.T)}, **self.columns}

    def backwards(self):
        """The same way back."""
        last = len(self) - 1
        return Path(self.t[-1] - self.t[::-1], self.angles[::-1], None if self.rates is None else -self.rates[::-1, ::-1], {n: last - k for n, k in self.marks.items()},
                    {k: v[::-1] for k, v in self.columns.items()})


    def part(self, first, last):
        """The rows from first to last, both with it. Its time goes on counting from the whole's beginning."""
        its = slice(first, last + 1)
        return Path(self.t[its], self.angles[its], None if self.rates is None else self.rates[first:last], None, {k: v[its] for k, v in self.columns.items()})


class Motion:
    def __init__(self, stands, tip=None, share=1.0, **columns):
        self.arm, self.share = ARM if tip is None else ARM.with_tool(tip), share
        self.t, self.rows, self.rates, self.marks = [0.0], [np.array(stands, float)], [], {}
        self.now, self.columns = columns, {k: [v] for k, v in columns.items()}

    @property
    def stands(self):
        """Where the arm stands by now, degrees."""
        return self.rows[-1].copy()

    @property
    def pose(self):
        """And how it holds its working point there."""
        return self.arm.fk(np.radians(self.rows[-1]))

    def has(self, **columns):
        self.now = {**self.now, **columns}
        return self

    def mark(self, name):
        self.marks[name] = len(self.rows) - 1
        return self

    def _add(self, rows, points, speed=None, gentle=None, seconds=0.0):
        steps, rates = timed(np.asarray(rows), points, np.inf if speed is None else speed, self.share * SPEEDS, self.share * HARDEST, np.inf if gentle is None else gentle)
        slower = max(1.0, seconds / steps.sum())
        self.t += (self.t[-1] + np.cumsum(steps * slower)).tolist()
        self.rows += list(rows[1:])
        self.rates += list(rates / slower)
        self._columns(len(rows) - 1)
        return self

    def _columns(self, count):
        for k, v in self.now.items():
            self.columns[k] += [v] * count

    def joints(self, there, speed=None, gentle=None, **limits):
        there = np.asarray(there, float)
        if there.shape == (4, 4):
            at, there = there[:3, 3], answer(there, self.rows[-1], self.arm)
            if there is None:
                raise NoWay(f"the arm cannot hold its tool as wanted at ({at[0]:.0f}, {at[1]:.0f}, {at[2]:.0f}) mm")
        turn = there - self.rows[-1]
        if np.abs(turn).max() < 1e-6:
            return self
        rows = self.rows[-1] + np.linspace(0, 1, max(8, math.ceil(np.abs(turn).max() / STEP)) + 1)[:, None] * turn
        return self._add(rows, np.zeros((len(rows), 3)) if speed is None and gentle is None else points(rows, self.arm), speed, gentle, **limits)

    def along(self, poses, speed=None, **limits):
        poses = np.asarray(poses, float)
        if poses.ndim == 2:
            self._begins(poses[0])
            return self._add(poses, points(poses, self.arm), speed, **limits)
        rows = [self.rows[-1]]
        for k, pose in enumerate(poses[1:], 1):
            found = answer(pose, rows[-1], self.arm, OVER)
            if found is None:
                at = pose[:3, 3]
                raise NoWay(f"the arm cannot follow the way at ({at[0]:.0f}, {at[1]:.0f}, {at[2]:.0f}) mm, pose {k} of {len(poses) - 1}", k)
            rows.append(found)
        return self._add(rows, poses[:, :3, 3], speed, **limits)

    def line(self, by, speed=None, **limits):
        poses = np.repeat(self.pose[None], len(way := between(np.zeros(3), by)), axis=0)
        poses[:, :3, 3] += way
        return self.along(poses, speed, **limits) if np.any(way) else self

    def wait(self, seconds):
        self.t.append(self.t[-1] + seconds)
        self.rows.append(self.rows[-1])
        self.rates.append(np.zeros((2, 6)))
        self._columns(1)
        return self

    def _begins(self, there):
        apart = np.abs(there - self.rows[-1]).max()
        if apart > 0.01:
            raise ValueError(f"the next part begins {apart:.2f} degrees from where the one before ends")

    def then(self, path):
        """A path that begins where the arm stands, as it is. What it changed on the way stays so; of its marks those stay that have no name in this one yet."""
        self._begins(path.angles[0])
        self.marks = {**{n: k + len(self.rows) - 1 for n, k in path.marks.items()}, **self.marks}
        self.t += (self.t[-1] + path.t[1:] - path.t[0]).tolist()
        self.rows += list(path.angles[1:])
        self.rates += list(path.rates)
        for k in self.now:
            self.columns[k] += list(path.columns[k][1:]) if k in path.columns else [self.now[k]] * (len(path) - 1)
        return self.has(**{k: path.columns[k][-1] for k in self.now if k in path.columns})

    def path(self):
        return Path(self.t, self.rows, np.array(self.rates).reshape(-1, 2, 6), self.marks, self.columns)
