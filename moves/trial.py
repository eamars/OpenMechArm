"""Tries a motion before the arm makes it. Only what has passed here may be run.

    scene = Scene(world=..., fitted=...)                what stands round the arm and what it carries, as sim/model.py takes it
    verdict = tried(path, scene)                        path = a Path of moves/engine.py. verdict.ok, verdict.words

What is looked at, along the whole path:
  - every joint stays inside its turning limits and under its speed limit, which the control board looks at again;
  - no joint is asked for more than SHARE of its torque limit where it stands and the way it pushes, the tool's weight counted, but not that of a part in it;
  - nothing comes nearer than NEAR to anything it does not belong to: the arm, its tool, the bench, what stands on it, the print as it grows. Between two
    postures that are looked at nothing moves farther than STEP, and STEP is less than twice NEAR, so nothing slips through between them.
Not looked at: where the arm goes while it stops on a fault, as each joint then slows down for itself.

A job may bring a scene of its own. It has
    model               the arm with what it carries, for its weight: the arm's joints are the first six
    blocker(radians)    what is too near to what with the arm like this, in words, or None
    becomes(row)        only where the path has columns: what they say of this moment, such as which tool the arm holds. Called before each look; and there is a look wherever one changes
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path as File

import mujoco
import numpy as np

REPO = File(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("moves", "arm", "sim")) if p not in sys.path]

import buses  # noqa: E402
import engine  # noqa: E402
import model as arm_model  # noqa: E402

NEAR = 1.0                      # mm
STEP = 1.5                      # mm
SHARE = 0.8                     # of a joint's torque limit
if STEP >= 2 * NEAR:
    raise ValueError("something could slip through between two postures that are looked at: STEP has to be less than twice NEAR")
LEVERS = np.array([700.0, 700.0, 500.0, 250.0, 250.0, 200.0])       # mm the farthest part of the arm or its tool moves, at most, for each radian of a joint
WINDOW = 5                      # cycles over which an acceleration is measured: single pulses would drown it otherwise

TEXT = buses.load()
PERIOD, PULSES = TEXT["cycle"]["period"] / 1000, TEXT["joint"]["pulses"]
LIMITS, PUSHES = np.array([j["limit"] for j in engine.JOINTS]), [j["push"] for j in engine.JOINTS]


def pulses(degrees):
    return np.round(np.asarray(degrees) / 360 * PULSES).astype(np.int32)


class Scene:
    """The arm with what it carries and what stands round it."""

    def __init__(self, **model):
        self.model, self.data = arm_model.load_model(**{"skin": "touched", **model})
        self.model.geom_margin[:] = NEAR / 1000

    def becomes(self, row):
        """Nothing of it changes on the way."""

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
    at: int | None = None       # the board's cycle at which it goes wrong
    why: str = ""               # the words without the time, for whoever thinks in degrees
    path: object = None         # for whoever hands the path on, once it has passed: Software/planner.py


def _torques(angles, model):
    """What every joint has to give along the path, as a share of what it may give there and that way, one row for each window."""
    data, rows = mujoco.MjData(model), np.radians(angles[::WINDOW])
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
        back = push["strong"] if push["front"] is None else np.where(angles[::WINDOW][1:-1, j] > push["front"], push["strong"], push["back"])
        share[:, j] = np.where(gives[:, j] > 0, gives[:, j] / push["forth"], -gives[:, j] / back)
    return share


def tried(path, scene, stands=None):
    """stands = where the arm is, if it is known: the path has to begin there."""
    path = path.every(PERIOD)
    angles = path.angles
    whole, seconds = pulses(angles), (len(angles) - 1) * PERIOD
    said = lambda at, words: Verdict(False, f"after {path.t[0] + at * PERIOD:.2f} s of {path.t[0] + seconds:.1f}: {words}", int(at), words)
    if stands is not None and np.abs(angles[0] - stands).max() > 0.05:
        return said(0, f"it begins {np.abs(angles[0] - stands).max():.1f} degrees from where the arm stands")
    for bad, words in (((whole < pulses(LIMITS[:, 0])) | (whole > pulses(LIMITS[:, 1])), "goes past its turning limit"),
                       (np.abs(np.diff(whole, axis=0, prepend=whole[:1])) > engine.SPEEDS / 360 * PULSES * PERIOD, "is asked to go faster than its speed limit")):
        if bad.any():
            at, joint = np.argwhere(bad)[0]
            return said(at, f"{engine.JOINTS[joint]['name']} {words}")
    pull = _torques(angles, scene.model)
    if pull.max() > SHARE:
        at, joint = np.unravel_index(pull.argmax(), pull.shape)
        return said((at + 1) * WINDOW, f"{engine.JOINTS[joint]['name']} would need {100 * pull.max():.0f} % of its torque limit, {100 * SHARE:.0f} allowed")
    moved = np.concatenate([[0.0], np.cumsum(np.abs(np.diff(np.radians(angles), axis=0)) @ LEVERS)])
    changes = [np.nonzero(v[1:] != v[:-1])[0] + 1 for v in path.columns.values()]
    looks = np.unique(np.concatenate([np.searchsorted(moved, np.arange(0.0, moved[-1], STEP * 0.95)), [0, len(angles) - 1], *changes]).astype(int))
    for at in looks:
        if path.columns:
            scene.becomes(path.row(at))
        what = scene.blocker(np.radians(angles[at]))
        if what:
            return said(at, f"too near: {what}")
    fastest = (np.abs(np.diff(angles, axis=0)).max(0) / PERIOD / engine.SPEEDS).max() if len(angles) > 1 else 0.0
    return Verdict(True, f"{seconds:.1f} s, {len(looks)} postures looked at, nothing in the way; at most {100 * pull.max():.0f} % of a joint's torque and {100 * fastest:.0f} % of its speed")
