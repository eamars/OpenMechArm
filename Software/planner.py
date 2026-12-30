"""Makes paths for the control board and tries each one before it is sent: the only place where a path gets its mark "tested".

    scene = Scene(world=..., fitted=...)                what stands round the arm and what it carries, as sim/model.py takes it
    path = joined(way(here, there), ...)                degrees, a row for each cycle of the board
    verdict = tried(path, scene)                        verdict.ok, verdict.words, verdict.path: the path for Software/link.py, marked when all is well

What is looked at, along the whole path:
  - every joint stays inside its turning limits and under its speed limit, which the board looks at again;
  - no joint is asked for more than SHARE of its torque limit where it stands and the way it pushes, the tool's weight counted, but not that of a part in it;
  - nothing comes nearer than NEAR to anything it does not belong to: the arm, its tool, the bench, what stands on it, the print as it grows. Between two
    postures that are looked at nothing moves farther than STEP, and STEP is less than twice NEAR, so nothing slips through between them.
Not looked at: where the arm goes while it stops on a fault, as each joint then slows down for itself.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "arm", "sim")) if p not in sys.path]

import buses  # noqa: E402
import link  # noqa: E402
import model as arm_model  # noqa: E402
import sizing  # noqa: E402

NEAR = 1.0                      # mm
STEP = 1.5                      # mm
SHARE = 0.8                     # of a joint's torque limit
if STEP >= 2 * NEAR:
    raise ValueError("something could slip through between two postures that are looked at: STEP has to be less than twice NEAR")
LEVERS = np.array([700.0, 700.0, 500.0, 250.0, 250.0, 200.0])       # mm the farthest part of the arm or its tool moves, at most, for each radian of a joint
WINDOW = 5                      # cycles over which an acceleration is measured: single pulses would drown it otherwise

TEXT, JOINTS = buses.load(), buses.joints()
PERIOD, PULSES = TEXT["cycle"]["period"] / 1000, TEXT["joint"]["pulses"]
LIMITS, SPEEDS = np.array([j["limit"] for j in JOINTS]), np.array([j["speed_limit"] for j in JOINTS])
PUSHES = [j["push"] for j in JOINTS]


def pulses(degrees):
    return np.round(np.asarray(degrees) / 360 * PULSES).astype(np.int32)


# ---- making a path
def way(start, end, share=0.6):
    """From a stand to a stand, all joints together, gently: at `share` of what the joints may do."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    turn = np.abs(end - start)
    seconds = max((1.875 * turn / (SPEEDS * share)).max(), np.sqrt(5.774 * turn / (sizing.ACCEL_DEG_S2 * share)).max(), PERIOD)
    s = np.linspace(0, 1, int(np.ceil(seconds / PERIOD)) + 1)[:, None]
    return start + (end - start) * s ** 3 * (10 - 15 * s + 6 * s ** 2)                  # speed and acceleration begin and end at 0


def timed(seconds, rows):
    """Rows of angles at their times, as a tool path has them, for every cycle of the board. Between two rows each joint turns evenly."""
    seconds, rows = np.asarray(seconds, float) - seconds[0], np.asarray(rows, float)
    at = np.minimum(np.arange(int(np.ceil(seconds[-1] / PERIOD)) + 1) * PERIOD, seconds[-1])
    return np.column_stack([np.interp(at, seconds, column) for column in rows.T])


def joined(*parts):
    """Paths one after the other; each has to begin where the one before ends."""
    for a, b in zip(parts, parts[1:]):
        if np.abs(a[-1] - b[0]).max() > 0.01:
            raise ValueError(f"a part of the path begins {np.abs(a[-1] - b[0]).max():.2f} degrees from where the one before ends")
    return np.vstack([parts[0], *(p[1:] for p in parts[1:])])


def lifted(geometry, degrees, by):
    """The same hold of the tool, `by` mm back along the nozzle, or None where the arm cannot. With a nozzle that points down that is up; one that lies level leaves the part sideways.
    geometry = arm/kinematics.py's arm with the tool on."""
    pose = geometry.fk(np.radians(degrees))
    pose[:3, 3] -= by * pose[:3, 2]
    answers = geometry.ik(pose)
    return np.degrees(min(answers, key=lambda q: np.abs(q - np.radians(degrees)).max())) if answers else None


def led_back(stands, point, scene, geometry, heights=None, lift=30.0, share=0.2):
    """From where a stop has left the arm to a point of its path: off along the nozzle, over, and on along it, tried with the print as it is by then. A tried path, or None.
    On the way over the nozzle's end may not touch the print either; going off and on it has to be let near it."""
    up, over = lifted(geometry, stands, lift), lifted(geometry, point, lift)
    if up is None or over is None:
        return None
    legs = [way(stands, up, share), way(up, over, share), way(over, point, share)]
    prints = hasattr(scene, "printed")
    try:
        for leg, meets in zip(legs, (False, True, False)):
            if prints:
                scene.printed(heights)
                scene.nozzle_meets_print(meets)
            if not tried(leg, scene).ok:
                return None
    finally:
        if prints:
            scene.nozzle_meets_print(False)
    verdict = tried(joined(*legs), scene, stands=stands)            # once more as one, for the joints between the legs
    return verdict.path if verdict.ok else None


# ---- trying it
class Scene:
    """The arm with what it carries and what stands round it."""

    def __init__(self, **model):
        self.model, self.data = arm_model.load_model(**{"skin": "touched", **model})
        self.model.geom_margin[:] = NEAR / 1000

    def blocker(self, radians):
        """What is too near to what, in words, or None."""
        m, d = self.model, self.data
        d.qpos[:6] = radians
        mujoco.mj_kinematics(m, d)
        mujoco.mj_collision(m, d)
        near = min((c for c in d.contact[: d.ncon] if c.dist < NEAR / 1000), key=lambda c: c.dist, default=None)
        return None if near is None else " / ".join(sorted(arm_model.thing(m.geom(g).name) for g in near.geom))


@dataclass
class Verdict:
    ok: bool
    words: str
    path: link.Path_ | None = None
    at: int | None = None       # the point where it goes wrong
    why: str = ""               # the words without the time, for whoever thinks in degrees


def _torques(path, model):
    """What every joint has to give along the path, as a share of what it may give there and that way, one row for each window."""
    data, rows = mujoco.MjData(model), np.radians(path[::WINDOW])
    step, flags, out = WINDOW * PERIOD, model.opt.disableflags, []
    model.opt.disableflags = flags | mujoco.mjtDisableBit.mjDSBL_CONSTRAINT
    for i in range(1, len(rows) - 1):
        data.qpos[:6], data.qvel[:6] = rows[i], (rows[i + 1] - rows[i - 1]) / (2 * step)
        data.qacc[:6] = (rows[i + 1] - 2 * rows[i] + rows[i - 1]) / step ** 2
        mujoco.mj_inverse(model, data)
        out.append(data.qfrc_inverse[:6] + data.qfrc_gravcomp[:6])                      # the model takes the arm's weight off the joints
    model.opt.disableflags = flags
    if not out:
        return np.zeros((1, 6))
    gives, share = np.array(out), np.zeros((len(out), 6))
    for j, push in enumerate(PUSHES):
        back = push["strong"] if push["front"] is None else np.where(path[::WINDOW][1:-1, j] > push["front"], push["strong"], push["back"])
        share[:, j] = np.where(gives[:, j] > 0, gives[:, j] / push["forth"], -gives[:, j] / back)
    return share


def weighs(degrees, scene):
    """What each joint has to give to hold the arm there with what it carries, N·m, + with its angle rising. The gear's friction is not in it."""
    model, data = scene.model, mujoco.MjData(scene.model)
    data.qpos[:6] = np.radians(degrees)
    mujoco.mj_forward(model, data)
    return data.qfrc_bias[:6] - data.qfrc_passive[:6] + data.qfrc_gravcomp[:6]


def tried(path, scene, stages=(), stands=None):
    """path = degrees, a row for each cycle. scene = a Scene, or toolpath's Machine, which knows the growing print. stages = [(from which point on, the print's
    height map)] for that one. stands = where the arm is, if it is known: the path has to begin there."""
    path = np.asarray(path, float)
    whole, seconds = pulses(path), (len(path) - 1) * PERIOD
    said = lambda at, words: Verdict(False, f"after {at * PERIOD:.2f} s of {seconds:.1f}: {words}", at=int(at), why=words)
    if stands is not None and np.abs(path[0] - stands).max() > 0.05:
        return said(0, f"it begins {np.abs(path[0] - stands).max():.1f} degrees from where the arm stands")
    for bad, words in (((whole < pulses(LIMITS[:, 0])) | (whole > pulses(LIMITS[:, 1])), "goes past its turning limit"),
                       (np.abs(np.diff(whole, axis=0, prepend=whole[:1])) > SPEEDS / 360 * PULSES * PERIOD, "is asked to go faster than its speed limit")):
        if bad.any():
            at, joint = np.argwhere(bad)[0]
            return said(at, f"{JOINTS[joint]['name']} {words}")
    pull = _torques(path, scene.model)
    if pull.max() > SHARE:
        at, joint = np.unravel_index(pull.argmax(), pull.shape)
        return said((at + 1) * WINDOW, f"{JOINTS[joint]['name']} would need {100 * pull.max():.0f} % of its torque limit, {100 * SHARE:.0f} allowed")
    moved = np.concatenate([[0.0], np.cumsum(np.abs(np.diff(np.radians(path), axis=0)) @ LEVERS)])
    looks = np.unique(np.concatenate([np.searchsorted(moved, np.arange(0.0, moved[-1], STEP * 0.95)), [0, len(path) - 1]]))
    stages, looks = sorted(stages, key=lambda s: s[0]), np.unique(np.concatenate([looks, [s[0] for s in stages]]).astype(int))
    for at in looks:
        while stages and stages[0][0] <= at:
            scene.printed(stages.pop(0)[1])
        what = scene.blocker(np.radians(path[at]))
        if what:
            return said(at, f"too near: {what}")
    fastest = (np.abs(np.diff(path, axis=0)).max(0) / PERIOD / SPEEDS).max() if len(path) > 1 else 0.0
    return Verdict(True, f"{seconds:.1f} s, {len(looks)} postures looked at, nothing nearer than {NEAR:.0f} mm; at most {100 * pull.max():.0f} % of a joint's torque and {100 * fastest:.0f} % of its speed",
                   link.Path_(whole, tested=True))
