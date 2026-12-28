"""How exactly does the touch probe set the arm's zeros, and what does it take for a zero that is none?

Run:  python docs/developments_plans/ADR-013-v2/research/fine_zero.py            all of it, some minutes. Or one part: exact, cheap, faults, beside, side, order

By sum, not through the firmware. Arms are made with every error of arm/tolerance.py. Each touches the base plate right after its six pins; then its zeros are put wrong by as much as the first
step lets through, and it touches again. Six numbers are fitted to what has changed since the first time. The places come from probe_touches.py beside this file.
"""

from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path[:0] = [p for p in (str(Path(__file__).parent), *(str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm", "Software"))) if p not in sys.path]

import kinematics  # noqa: E402
import measuring  # noqa: E402
import probe_touches  # noqa: E402

BALL, BEFORE = 2.0, 95.5                                    # mm: the ball's radius, and its middle in front of the tool face
WRONG = np.radians([0.28, 0.26, 0.17, 1.3, 0.63, 2.0])      # what the first step lets through at each joint
FIT, WATCH = 12, 4                                          # touches: that many are fitted, and that many are kept out of the fit to bear it out
APART = 25.0                                                # mm between two touches on one face
MISSES = 0.10                                               # mm: any touch that misses by more, and nothing is taken
REPEATS, WORSE = 0.015, 0.05                                # mm the probe repeats to: as a good one, and a cheap one
BACK = 0.02                                                 # mm: how the tool comes back on its mount
ZEROS = np.arange(6) * 8 + 7                                # where the six zeros stand among the arm's numbers (measuring.Shape), and where its tool does
TOOL = slice(48, 51)

SHAPE = measuring.Shape()
DRAWN = np.zeros(SHAPE.N)


def ball_at(shape, joints, ball, unknown=None, sag=0.0, warm=None, turned=False):
    return SHAPE.tip(shape, joints, sag, ball, grown=warm, unknown=unknown, turned=turned)


def slopes(joints, ball):
    """How the ball moves, and how the tool turns, with each joint of the drawn arm: n x 6 x 6."""
    step, out = 1e-6, np.zeros((len(joints), 6, 6))
    at, stands = ball_at(DRAWN, joints, ball, turned=True)
    for j in range(6):
        moved, turned = ball_at(DRAWN, joints + step * np.eye(6)[j], ball, turned=True)
        spin = np.einsum("nij,nkj->nik", turned - stands, stands) / step
        out[:, :3, j], out[:, 3:, j] = (moved - at) / step, np.stack([spin[:, 2, 1], spin[:, 0, 2], spin[:, 1, 0]], 1)
    return out


class Touches:
    """Every way to touch the plate, with what each zero does to it."""

    def __init__(self, beside=0.0, where=None, how=None):
        rows = probe_touches.touches(beside)
        self.ball = (beside, 0.0, BEFORE)
        steps = slopes(rows[:, 9:15], self.ball)
        even = np.array([[1]] * 3 + [[100]] * 3)
        keep = np.array([np.linalg.cond(s * even) < 60 for s in steps]) & (True if where is None else where(rows[:, :3]))
        keep[keep] = [how(row[3:6], row[9:15]) for row in rows[keep]] if how else True
        rows, self.steps = rows[keep], steps[keep]
        self.place, self.faces, self.how, self.joints = rows[:, :3], rows[:, 3:6], rows[:, 6:9], rows[:, 9:15]
        self.back = np.linalg.inv(self.steps)
        self.zeros = np.einsum("ni,nij->nj", self.faces, self.steps[:, :3])                                         # mm a radian
        self.tip = np.einsum("ni,nij->nj", self.faces, ball_at(DRAWN, self.joints, self.ball, turned=True)[1])      # mm for each mm that the tip is off its place
        self.free = [0, 1, 2, 3, 4] + ([5] if beside else [])                                                       # a tip on J6's axis does not feel J6

    def beside(self, pick, avoid=()):
        return lambda k: all(np.linalg.norm(self.place[k] - self.place[o]) > APART or abs(self.faces[k] @ self.faces[o]) < 0.5 for o in [*pick, *avoid])

    def to_fit(self, count=FIT, seed=0):
        """Those that tell the joints best: chosen at random and exchanged one by one, for the joint that is known worst."""
        slope, chance, best = self.zeros[:, self.free], np.random.default_rng(seed), None
        weight, hair = np.array([1.0] * 5 + [0.15] * (len(self.free) - 5)), 1e-9 * np.eye(len(self.free))
        for _ in range(6):
            pick = []
            while len(pick) < count:
                k = int(chance.integers(len(slope)))
                if self.beside(pick)(k):
                    pick.append(k)
            now, better = (np.sqrt(np.diag(np.linalg.inv(slope[pick].T @ slope[pick] + hair))) * weight).max(), True
            while better:
                better = False
                for i in range(count):
                    rest = pick[:i] + pick[i + 1:]
                    known = np.linalg.inv(slope[rest].T @ slope[rest] + hair)
                    more = slope @ known
                    worst = (np.sqrt(np.maximum(np.diag(known) - more ** 2 / (1 + np.einsum("ni,ni->n", more, slope))[:, None], 0)) * weight).max(1)
                    for k in np.argsort(worst)[:200]:
                        if worst[k] >= now * 0.999:
                            break
                        if self.beside(rest)(k):
                            pick, now, better = pick[:i] + [int(k)] + pick[i + 1:], worst[k], True
                            break
            if best is None or now < best[0]:
                best = now, pick
        return best[1]

    def to_watch(self, pick, count=WATCH):
        """Those that show best what is no zero: a tip off its place, or a link that slid across its joint."""
        shows = [self.tip[:, k] for k in range(3)]
        drawn = np.einsum("ni,ni->n", ball_at(DRAWN, self.joints, self.ball), self.faces)
        for j, across in itertools.product(range(5), (2, 3)):
            slid = DRAWN.copy()
            slid[8 * j + across] = 1e-3
            shows.append((np.einsum("ni,ni->n", ball_at(slid, self.joints, self.ball), self.faces) - drawn) / 1e-3)
        slope = self.zeros[:, self.free]
        fitted = np.linalg.pinv(slope[pick])
        left = np.array([np.abs(s - slope @ (fitted @ s[pick])) for s in shows])
        seen = left[:, pick].max(1)
        left, got = left / np.sqrt(1 + np.linalg.norm(slope @ fitted, axis=1) ** 2), []
        for _ in range(count):
            have = np.maximum(seen, left[:, got].max(1) if got else 0)
            got.append(max((k for k in range(len(slope)) if k not in pick and k not in got), key=lambda k: np.sort(np.minimum(np.maximum(have, left[:, k]), 1.5))[:4].sum()))
        return got


# ---- an arm touches
def about(axis, angle):
    return kinematics.rotation(np.array(axis, float), angle)


def touched(shape, unknown, spots, pick, sag, plate, chance, repeats, tip=0.0):
    """The joints' angles as they are read at each touch: the arm goes to the place by its own reckoning, and on until the ball meets the plate where that really is."""
    lies, off = plate
    faces, ways = spots.faces[pick], spots.back[pick]
    joints, truly, there = spots.joints[pick].copy(), faces @ lies.T, (spots.place[pick] - [0, 0, 12.0]) @ lies.T + [0, 0, 12.0] + off
    shape, warm = shape.copy(), np.full(len(joints), chance.uniform(0, 1))
    shape[TOOL] += tip
    along = lambda far: np.einsum("nij,nj->ni", ways, np.concatenate([-faces * far[:, None], np.zeros_like(faces)], 1))
    for _ in range(4):
        joints = joints + along(np.einsum("ni,ni->n", ball_at(shape, joints, spots.ball, unknown, sag, warm) - there, truly) - BALL)
    late = chance.uniform(-repeats, repeats, len(joints)) + chance.uniform(0, measuring.LATE, len(joints))       # what the probe repeats to, and angles that are read a little late
    return joints + along(late) + chance.uniform(-1, 1, joints.shape) * measuring.COUNT


def height(zeros, joints, spots, pick):
    """mm: how far off the drawn plate the ball is by the arm's own reckoning."""
    shape = DRAWN.copy()
    shape[ZEROS] = zeros
    return np.einsum("ni,ni->n", ball_at(shape, joints, spots.ball) - spots.place[pick], spots.faces[pick]) - BALL


def fitted(joints, first, spots, pick):
    zeros = np.zeros(6)
    for _ in range(4):
        zeros[spots.free] += np.linalg.lstsq(spots.zeros[pick][:, spots.free], first - height(zeros, joints, spots, pick), rcond=None)[0]
    return zeros


def work():
    """Joint angles where the arm works: over the build plate and in front of it."""
    t, out = probe_touches.t, []
    arm = t.ARM.with_tool(t.TIP[probe_touches.PROBE])
    for x, y, z in itertools.product((220, 320, 420), (-150, 0, 150), (30, 180)):
        pose = np.diag([1.0, -1.0, -1.0, 1.0])
        pose[:3, 3] = x, y, z
        ways = [q for q in map(np.asarray, arm.ik(pose)) if t.ARM.working(q)]
        if ways:
            out.append(min(ways, key=lambda q: np.abs(q).sum()))
    return np.array(out)


def trial(spots, pick, watch, arms, fault=None, repeats=REPEATS, drawing=False):
    """For each arm: degrees left at each zero, mm that the worst touch misses by, and mm that the tool is off its place where the arm works. fault(arm, tip, plate, dirt, chance) changes what is given to it.
    drawing: held against the drawing and not against the arm's own first touches."""
    chance, every, places, left, misses, off = np.random.default_rng(1), pick + watch, work(), [], [], []
    sag = measuring.sags(spots.joints[every], ball_at(DRAWN, spots.joints[every], spots.ball))
    for _ in range(arms):
        arm, unknown = measuring.made(SHAPE, chance, 30.0)
        arm[TOOL] = chance.uniform(-0.25, 0.25, 3)
        lies = about([0, 0, 1], chance.uniform(-1, 1) * math.radians(0.9)) @ about([1, 0, 0], chance.uniform(-1, 1) * 6e-4) @ about([0, 1, 0], chance.uniform(-1, 1) * 6e-4)
        plate = lies, np.array([*chance.uniform(-1, 1, 2) * 0.7, chance.uniform(-0.5, 0.5)])
        first = np.mean([height(np.zeros(6), touched(arm, unknown, spots, every, sag, plate, chance, repeats), spots, every) for _ in range(2)], 0)       # touched twice
        wrong = chance.uniform(-1, 1, 6) * WRONG
        tip, dirt, was = chance.uniform(-1, 1, 3) * BACK, np.zeros(len(every)), arm.copy()
        arm = arm.copy()
        arm[ZEROS] += wrong
        before = arm.copy()
        if fault:
            arm, tip, plate, dirt = fault(arm, tip, plate, dirt, chance)
        joints = touched(arm, unknown, spots, every, sag, plate, chance, repeats, tip)
        joints = joints + np.einsum("nij,nj->ni", spots.back[every], np.concatenate([spots.faces[every] * dirt[:, None], np.zeros((len(every), 3))], 1))
        against = np.zeros(len(every)) if drawing else first
        zeros = fitted(joints[:len(pick)], against[:len(pick)], spots, pick)
        rest = zeros - (was[ZEROS] + wrong if drawing else wrong)
        left.append(np.degrees(rest))
        misses.append(np.abs(height(zeros, joints, spots, every) - against).max())
        rest = np.append(rest[:5], 0.0)                         # J6 turns the tool, and does not move a tip on its axis
        off.append(np.linalg.norm(ball_at(arm, places - rest, (0, 0, 97.5)) - ball_at(before, places, (0, 0, 97.5)), axis=1).max())
    return np.abs(left), np.array(misses), np.array(off)


# ---- what else may have changed
def aside(chance):
    a = chance.uniform(0, 2 * math.pi)
    return np.array([math.cos(a), math.sin(a), 0.0])


def knocked(size):
    return lambda arm, tip, plate, dirt, chance: (arm, tip + aside(chance) * size, plate, dirt)


def longer(size):
    return lambda arm, tip, plate, dirt, chance: (arm, tip + np.array([0, 0, chance.choice([-1, 1]) * size]), plate, dirt)


def shifted(size):
    return lambda arm, tip, plate, dirt, chance: (arm, tip, (plate[0], plate[1] + aside(chance) * size), dirt)


def chip(size):
    def on_one(arm, tip, plate, dirt, chance):
        dirt = dirt.copy()
        dirt[chance.integers(0, FIT)] = size
        return arm, tip, plate, dirt
    return on_one


def slid(joint, size):
    def across(arm, tip, plate, dirt, chance):
        arm, way = arm.copy(), aside(chance)
        arm[8 * joint + 2:8 * joint + 4] += size * way[:2]
        return arm, tip, plate, dirt
    return across


FAULTS = {"the tip knocked by 0.1 mm": knocked(0.1), "the tip knocked by 0.3 mm": knocked(0.3), "a stylus 0.3 mm longer or shorter": longer(0.3), "a stylus 0.6 mm longer or shorter": longer(0.6),
          "a chip of 0.2 mm under one touch": chip(0.2), "a chip of 0.5 mm under one touch": chip(0.5), "the plate shifted by 0.2 mm": shifted(0.2),
          **{f"the link on J{j + 1} slid by 0.15 mm": slid(j, 0.15) for j in range(5)}}


# ---- the parts
def shares(values):
    return " ".join(f"{v:.3f}" for v in values)


def exact():
    spots = Touches()
    pick = spots.to_fit()
    watch = spots.to_watch(pick)
    print(f"{FIT} touches fitted and {WATCH} kept out, the tip on J6's axis. Degrees left at J1 to J5:")
    for name, how in ((f"a probe that repeats to {REPEATS} mm", {}), (f"to {WORSE} mm", {"repeats": WORSE}), ("held against the drawing, not against its own first touches", {"drawing": True})):
        left, misses, off = trial(spots, pick, watch, 150, **how)
        print(f"  {name}: {shares(np.percentile(left, 95, 0)[:5])} in 95 of 100, {shares(left.max(0)[:5])} at worst"
              + ("" if how.get("drawing") else f"; the tool {np.percentile(off, 95):.2f} mm off in 95 of 100, {off.max():.2f} at worst; no touch misses by more than {misses.max():.2f}"))


def table(spots, faults, arms):
    pick = spots.to_fit()
    watch = spots.to_watch(pick)
    for name in faults:
        left, misses, off = trial(spots, pick, watch, arms, FAULTS[name])
        taken = misses <= MISSES
        print(f"  {name}: taken for a zero {100 * taken.mean():.0f} times of 100" + (f", the tool then {off[taken].max():.2f} mm off at worst" + (f", J6 by up to {left[taken, 5].max():.1f} degrees" if 5 in spots.free else "")
                                                                                      if taken.any() else ""), flush=True)


def faults():
    print(f"Something else has changed. Nothing is taken when any touch misses by more than {MISSES} mm:")
    table(Touches(), FAULTS, 150)


def cheap():
    print(f"A probe that repeats to {WORSE} mm only. Nothing is taken when any touch misses by more than {MISSES} mm:")
    spots = Touches()
    pick = spots.to_fit()
    watch = spots.to_watch(pick)
    for times, words in ((1, "once"), (3, "three times, their mean taken")):
        repeats = WORSE / math.sqrt(times)
        _, misses, off = trial(spots, pick, watch, 300, repeats=repeats)
        slips = [name for name in ("the tip knocked by 0.3 mm", "a stylus 0.6 mm longer or shorter", "a chip of 0.5 mm under one touch", "the plate shifted by 0.2 mm")
                 if (trial(spots, pick, watch, 100, FAULTS[name], repeats)[1] <= MISSES).any()]
        print(f"  each place touched {words}: refused though nothing is wrong {100 * (misses > MISSES).mean():.0f} times of 100; the tool {off.max():.2f} mm off at worst; taken for a zero: {', '.join(slips) or 'none of the four larger faults'}")


def beside():
    print("The same with the tip 9 mm beside J6's axis, so that it feels J6 too:")
    table(Touches(9.0), ("the tip knocked by 0.1 mm", "the tip knocked by 0.3 mm", "a stylus 0.6 mm longer or shorter"), 200)


def side():
    print("One side of the plate is taken, and all behind x = 60 there:")
    spots = Touches(where=lambda p: ~((p[:, 1] < -50) & (p[:, 0] < 60)) & (p[:, 1] > -149))
    pick = spots.to_fit()
    left, _, off = trial(spots, pick, spots.to_watch(pick), 150)
    print(f"  degrees left at J1 to J5: {shares(np.percentile(left, 95, 0)[:5])} in 95 of 100; the tool {np.percentile(off, 95):.2f} mm off, {off.max():.2f} at worst")
    table(spots, ("the tip knocked by 0.3 mm", "a chip of 0.5 mm under one touch", "the plate shifted by 0.2 mm"), 100)


def in_order(spots):
    """The touches as the arm makes them: two that put it right for the rest, then those to fit and those to watch, mixed. After each one the zeros are fitted as far as they can be told by then, so that the
    next one lands where it should. Each: which it is, what it is for, and how far beside its place the ball lands at most, mm."""
    pick = spots.to_fit()
    watch = spots.to_watch(pick)
    left, known, out = pick + watch, np.diag((WRONG / math.sqrt(3)) ** 2), []

    def lands(k):
        """mm, three spreads: how far beside its place, and how far up or down on an edge of the plate."""
        flat = np.eye(3) - np.outer(spots.faces[k], spots.faces[k])
        spread = flat @ spots.steps[k][:3] @ known @ spots.steps[k][:3].T @ flat
        return 3 * math.sqrt(np.linalg.eigvalsh(spread)[-1]), 3 * math.sqrt(max(spread[2, 2], 0))

    def learnt(k):
        row = spots.zeros[k]
        return known - np.outer(known @ row / (row @ known @ row + 0.03 ** 2), row @ known)

    strip = [k for k in range(len(spots.place)) if spots.faces[k][2] > 0.5 and 95 <= spots.place[k][0] <= 125 and abs(spots.place[k][1]) <= 100 and spots.how[k][0] <= 10]      # room all round
    for _ in range(2):
        k = min(strip, key=lambda k: np.trace(np.diag(1 / WRONG ** 2) @ learnt(k)))
        out.append((k, "first", lands(k)[0]))
        known = learnt(k)
    while left:
        k = min(left, key=lambda k: lands(k)[1] if spots.faces[k][2] < 0.5 else lands(k)[0] / 2)
        out.append((k, "fit" if k in pick else "watch", lands(k)[0]))
        known = learnt(k)
        left.remove(k)
    return out


def order():
    spots = Touches()
    print("In this order: x, y, z of the place, and how far beside it the ball lands at most, mm")
    for k, what, beside in in_order(spots):
        print(f"  {what}: {spots.place[k].round().astype(int).tolist()}, {'an edge' if spots.faces[k][2] < 0.5 else 'the top'}, {beside:.1f}")


PARTS = {"exact": exact, "cheap": cheap, "faults": faults, "beside": beside, "side": side, "order": order}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
