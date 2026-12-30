"""What a balance spring at the shoulder would take off its motor and its brake: the shoulder's load in every pose, without a spring and with one.

Run:  python docs/developments_plans/ADR-006-shoulder_motor/under-load/balance.py        some seconds; changes nothing

The spring is only a torque here, most at level and falling with the cosine of the shoulder's angle, as the arm's weight does. What it would look like and where it goes is not in it.
"""
import sys

import mujoco
import numpy as np
import poses                    # beside this file; it finds the arm

cases = {"nothing in the hand": (poses.build(0.0), poses.build(0.0, ("gripper",))), "2 kg in the gripper": (poses.build(2.0, ("gripper",), poses.grip_out()),)}
limits = np.degrees(cases["nothing in the hand"][0][0].jnt_range)
load = {name: [] for name in cases}             # (cosine of the shoulder's angle, N·m that have to be held up from the front)
for shoulder in np.arange(-110.0, 3.1, 5.0):
    for elbow in np.arange(-150.0, 150.1, 10.0):
        for roll, pitch in ((0, 0), (0, 45), (0, -45), (0, 90), (0, -90)):
            q = np.array([0.0, shoulder, elbow, roll, pitch, 0.0])
            if np.any(q < limits[:, 0]) or np.any(q > limits[:, 1]):
                continue
            for name, arms in cases.items():
                for m, d, joints in arms:
                    d.qpos[:] = np.radians(q)
                    mujoco.mj_fwdPosition(m, d)
                    if poses.dynamics.clear(m, d):
                        load[name].append((np.cos(np.radians(shoulder)), poses.lift(m, d, joints, q)))
sys.stdout.reconfigure(encoding="utf-8")
print(f"The shoulder's load over {sum(map(len, load.values()))} poses. A spring that lifts with so many N·m at level, and what is left for motor and brake at the most, N·m, whichever way:")
for spring in (0, 10, 15, 20, 25, 30):
    left = {name: max(abs(w - spring * c) for c, w in rows) for name, rows in load.items()}
    print(f"  {spring:3d}:   " + "   ".join(f"{name} {most:4.1f}" for name, most in left.items()))
