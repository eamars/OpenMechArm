"""Makes paths for the control board and tries each one before it is sent: the only place where a path gets its mark "tested".

    scene = Scene(world=..., fitted=...)                what stands round the arm and what it carries, as sim/model.py takes it
    path = joined(way(here, there), ...)                degrees, a row for each cycle of the board
    verdict = tried(path, scene)                        verdict.ok, verdict.words, verdict.path: the path for Software/link.py, marked when all is well

What is looked at is in moves/trial.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "arm", "sim", "moves")) if p not in sys.path]

import engine  # noqa: E402
import link  # noqa: E402
import trial  # noqa: E402
from trial import LIMITS, NEAR, PERIOD, PULSES, TEXT, Scene, pulses  # noqa: E402

JOINTS, SPEEDS = engine.JOINTS, engine.SPEEDS


# ---- making a path
def cycles(motion):
    """A motion of moves/engine.py as the board wants it: degrees, a row for each of its cycles, two at the least."""
    rows = motion.path().every(PERIOD).angles
    return rows if len(rows) > 1 else np.repeat(rows, 2, axis=0)


def way(start, end, share=0.6):
    """From a stand to a stand, all joints together. share = of what the joints may do, one number or one for each."""
    return cycles(engine.Motion(start, share=share).joints(end))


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


def off(stands, tip, by=30.0, share=0.2, **columns):
    """A motion straight back along the nozzle. With a nozzle that points down that is up; one that lies level leaves the part sideways. tip = the nozzle's, seen from the tool face."""
    motion = engine.Motion(stands, tip, share, **columns)
    return motion.line(-by * motion.pose[:3, 2])


def led_back(stands, point, scene, tip, heights=None):
    """From where a stop has left the arm to a point of its path: off along the nozzle, over, and on along it, tried with the print as it is by then. A tried path, or None.
    On the way over, the nozzle's end may not touch the print either; going off and on it has to be let near it."""
    says = {"grown": -1 if heights is None else 0, "over": False}
    scene.stages = [heights]
    try:
        on = off(point, tip, **says).path()
        motion = off(stands, tip, **says).has(over=True).joints(on.angles[-1]).has(over=False).then(on.backwards())
        verdict = tried(motion.path(), scene, stands=stands)
    except engine.NoWay:
        return None
    finally:
        scene.becomes({**says, "grown": -1})
    return verdict.path if verdict.ok else None


# ---- trying it
def tried(path, scene, stages=(), stands=None):
    """path = degrees, a row for each cycle, or a Path of moves/engine.py. scene = a Scene, or toolpath's Machine, which knows the growing print. stages = [(from which point on, the print's
    height map)] for that one. stands = where the arm is, if it is known: the path has to begin there. The verdict is moves/trial.py's, with the path for Software/link.py in it."""
    path = path.every(PERIOD) if isinstance(path, engine.Path) else engine.Path(np.arange(len(path)) * PERIOD, path)
    stages = sorted(stages, key=lambda s: s[0])
    if stages:
        scene.stages = [heights for _, heights in stages]
        path.columns["grown"] = np.searchsorted([at for at, _ in stages], np.arange(len(path)), "right") - 1             # which of these it is by then; -1: none yet
    verdict = trial.tried(path, scene, stands)
    verdict.path = link.Path_(pulses(path.angles), tested=True) if verdict.ok else None
    return verdict


def weighs(degrees, scene):
    """What each joint has to give to hold the arm there with what it carries, N·m, + with its angle rising. The gear's friction is not in it."""
    model, data = scene.model, mujoco.MjData(scene.model)
    data.qpos[:6] = np.radians(degrees)
    mujoco.mj_forward(model, data)
    return data.qfrc_bias[:6] - data.qfrc_passive[:6] + data.qfrc_gravcomp[:6]
