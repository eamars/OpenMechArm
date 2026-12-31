"""The arm at work comes down on a hand that lies on something hard. How hard does it press, does it notice, and what is left once it stands on its brakes?

Run:  python docs/developments_plans/ADR-018-v3/dfmea-review/pinned.py        half a minute

The control board's own program drives the simulated arm of sim/. The bare tool face comes down flat, by one joint. The hand is a plate on a spring of 75 N for each mm, which is
what ISO/TS 15066 has for hand and fingers; it allows 140 N there for good. A tool with an edge presses on less skin and hurts more: that is not in here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "sim"), str(ROOT / "arm")]
import mujoco                                                               # noqa: E402
from boards_check import Arm, Board, eased, standing, until                 # noqa: E402
from workers import side_by_side                                            # noqa: E402

HAND, SLOW = 75000.0, 0.15              # N/m; m/s, the most with a person near (docs/safety.md)
POSES = {"near, 0.24 m out": [0, -78, -112, 0, 80, 0], "0.34 m out": [0, -60, -100, 0, 50, 0], "far, 0.51 m out": [0, -35, -70, 0, 15, 0]}
FREE = 6.0                              # degrees that the joint may turn at the most before it meets the hand: the edge of the tool face comes first
# pose, joint, m/s at the tool ("full" = as fast as the joint may), and how many degrees past the first touch the path ends (None = it goes on)
CASES = [("near, 0.24 m out", 2, SLOW, None), ("near, 0.24 m out", 2, "full", None), ("0.34 m out", 2, SLOW, None), ("0.34 m out", 2, 0.29, None), ("0.34 m out", 3, SLOW, None),
         ("0.34 m out", 3, "full", None), ("far, 0.51 m out", 2, SLOW, None), ("far, 0.51 m out", 3, SLOW, None), ("far, 0.51 m out", 2, SLOW, 2.0), ("0.34 m out", 2, SLOW, 2.0),
         ("0.34 m out", 2, SLOW, 3.0)]


def face(pose):
    arm = Arm(start=pose)
    arm.clock.run(0.002)
    return arm.data.site_xpos[0].copy()


def comes_down(case):
    where, joint, pace, past = case
    pose, turn = np.array(POSES[where], float), np.zeros(6)
    turn[joint - 1] = 1.0 if joint == 2 else -1.0
    begins, meets = face(pose), face(pose + FREE * turn)
    lever = np.linalg.norm(meets - begins) / np.radians(FREE)
    x, y, z = meets - [0, 0, 0.014]
    world = (f'<body name="post" pos="{x:.4f} {y:.4f} {z:.4f}"><joint name="hand" type="slide" axis="0 0 1" stiffness="{HAND}" damping="150"/>'
             f'<geom name="post" type="box" size="0.09 0.05 0.01" mass="0.4" solref="0.002 1" priority="1"/></body>')
    speed = pace if pace == "full" else np.degrees(pace / lever)
    touch = None if past is None else swings(pose, turn, world, speed, joint, 40.0)[2]
    most, push, _, noticed, stands, speed = swings(pose, turn, world, speed, joint, 40.0 if past is None else touch + past, 2500)
    ends = "goes on" if past is None else f"ends {past * np.radians(1) * lever * 1000:.0f} mm lower"
    return (f"{where:17s} J{joint}  {np.radians(speed) * lever:4.2f} m/s, {ends:17s} {most:4.0f} N at the most, {push:4.0f} N left 2.5 s later   "
            + (f"noticed after {noticed:.2f} s, on its brakes" if noticed and stands else "NOT NOTICED: it stands, switched on, and presses"))


def swings(pose, turn, world, speed, joint, most_turn, after=0):
    """The joint turns by so much. The hardest push, the last one, the turn at the first touch, when the arm noticed, whether it stands on its brakes, and how fast it went."""
    arm = Arm(start=pose, world=world)
    hand = arm.model.jnt_qposadr[mujoco.mj_name2id(arm.model, mujoco.mjtObj.mjOBJ_JOINT, "hand")]
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    limit = board.about[joint - 1]["speed_limit"]
    speed = limit if speed == "full" else min(speed, limit)
    board.follow(lambda t: pose + turn * min(most_turn, speed * eased(t - 0.2, 0.2)))
    until(arm, lambda: arm.hit, 4.0)
    met, touch, most, push, noticed = arm.clock.now, float(np.abs(arm.angles() - pose).max()), 0.0, 0.0, None
    for _ in range(after):
        arm.clock.run(0.001)
        push = -HAND * float(arm.data.qpos[hand])
        most = max(most, push)
        if noticed is None and board.link.report["why"]:
            noticed = arm.clock.now - met
    return most, push, touch, noticed, standing(arm), speed


if __name__ == "__main__":
    with side_by_side(5) as pool:
        for line in pool.map(comes_down, CASES):
            print(line, flush=True)
