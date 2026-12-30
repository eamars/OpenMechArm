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
import sizing  # noqa: E402
import trial  # noqa: E402
from trial import LIMITS, NEAR, PERIOD, PULSES, TEXT, Scene, pulses  # noqa: E402

JOINTS, SPEEDS = engine.JOINTS, engine.SPEEDS


# ---- making a path
def cycles(motion):
    """A motion of moves/engine.py as the board wants it: degrees, a row for each of its cycles."""
    return motion.path().every(PERIOD).angles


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
def tried(path, scene, stages=(), stands=None):
    """path = degrees, a row for each cycle. scene = a Scene, or toolpath's Machine, which knows the growing print. stages = [(from which point on, the print's
    height map)] for that one. stands = where the arm is, if it is known: the path has to begin there. The verdict is moves/trial.py's, with the path for Software/link.py in it."""
    path, stages = np.asarray(path, float), sorted(stages, key=lambda s: s[0])
    columns = {}
    if stages:
        scene.stages = [heights for _, heights in stages]
        columns["grown"] = np.searchsorted([at for at, _ in stages], np.arange(len(path)), "right") - 1             # which of these it is by then; -1: none yet
    verdict = trial.tried(engine.Path(np.arange(len(path)) * PERIOD, path, columns=columns), scene, stands)
    verdict.path = link.Path_(pulses(path), tested=True) if verdict.ok else None
    return verdict


def weighs(degrees, scene):
    """What each joint has to give to hold the arm there with what it carries, N·m, + with its angle rising. The gear's friction is not in it."""
    model, data = scene.model, mujoco.MjData(scene.model)
    data.qpos[:6] = np.radians(degrees)
    mujoco.mj_forward(model, data)
    return data.qfrc_bias[:6] - data.qfrc_passive[:6] + data.qfrc_gravcomp[:6]
