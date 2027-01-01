"""What one PHU20 does by itself on a table while it pushes against its own shut brake, and what that says about the shoulder: the test in README.md, "An hour of pushing".

Run:  python docs/developments_plans/ADR-006-shoulder_motor/under-load/hour.py        some ten seconds; uses sim/heat.py and warm.py as they stand
      ... hour.py 18         the same for a joint that was found to rub with 18 N·m at its output
      ... hour.py 18 60      and that pushes with 60 N·m, because its brake holds no more

A motor that stands and pushes turns all that it takes into heat, whether it holds up an arm or pushes against its brake. On the table it has only its own outside to give that heat to,
as no metal is screwed to it: it gets warmer, and sooner, than in the arm. So the minutes on the table are not those in the arm, and this script gives both from one sum.
"""
import math
import sys

import numpy as np

import warm
from warm import J2, J3, RATED, RATIO, TRIPS, heat

ROOM, OVER = heat.ROOM, warm.BOTH["PHU20"][2]       # °C; K/W from the winding to the housing
STILL = float(sys.argv[1]) if sys.argv[1:] else warm.BOTH["PHU20"][0]       # N·m of friction at the output: assumed until the joint was turned slowly both ways
TAKEN = 267 * (1 / .85 - 1)         # W that the winding makes at the motor's rating, as sim/heat.py takes it
WIND = 3.0                          # minutes in which the winding follows the housing (assumed, as in warm.py)


def on_the_table(push, winding, idle=5.0, holds=heat.JOINT_HEAT, over=OVER, minutes=180):
    """(minutes, °C of the motor, °C of the housing) for a push of so many N·m, counted at the output. `winding`: W that it makes at the motor's rating. The brake is shut, so it takes nothing."""
    arm = heat.Arm(0)
    spec, lost = arm.joints[J2]["spec"], (push / RATIO / RATED) ** 2 * winding
    rise, out = 0.0, []
    for second in range(0, minutes * 60 + 1, 10):
        if second % 60 == 0:
            out.append((second / 60, ROOM + rise + over * lost * (1 - math.exp(-second / 60 / WIND)), ROOM + rise))
        rise += (lost + idle - arm.to_air("J2", rise, ROOM + rise) * rise) / (spec["mass_brake"] * holds) * 10
    return np.array(out)


def quits(curve):
    """After how long the motor is at its limit, in words."""
    over = curve[:, 1] >= TRIPS
    return f"{curve[np.argmax(over), 0]:.0f} min" if over.any() else "never"


def in_the_arm(arm, flange, grip, winding, which=(0, 1, 2)):
    """°C of the shoulder's motor for good, in the arm under its skin with the fan, 2 kg: in the hardest job on record, stretched out after a small step down, and stretched out as it came up, in the gripper."""
    cases, out = ((flange, math.hypot(33.0, STILL), math.hypot(flange[J3] * 33 / 44.2, 13.8), heat.WORKING),
                  (grip, heat.STEPPED, max(0.0, grip[J3] - 13.8), heat.HOLDING),
                  (grip, grip[J2] + STILL, grip[J3] + 13.8, heat.HOLDING)), []
    for held, shoulder, elbow, boards in (cases[k] for k in which):
        load = held.copy()
        load[J2], load[J3] = shoulder, elbow
        made, lost = arm.made(load, {}), (shoulder / RATIO / RATED) ** 2 * winding
        made[J2] += lost - heat.copper(arm.joints[J2], shoulder, arm.a["motor"])
        out.append(ROOM + arm.settled(made, False, boards)["J2"] + OVER * lost)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    flange, grip = heat.torques(np.zeros(6), 2.0)[0], heat.torques(np.zeros(6), 2.0, True)[0]
    weight = grip[J2]
    push = float(sys.argv[2]) if sys.argv[2:] else weight + STILL
    print(f"The push: {weight:.0f} N·m for the stretched arm with 2 kg in the gripper and {STILL:.0f} for the friction; here it is {push:.0f}: {push / RATIO:.2f} N·m at the motor, {1000 * push / RATIO / RATED:.0f} in 0x6077. Room {ROOM:.0f} °C")

    print("\nThe joint by itself on a table, nothing screwed to it")
    print(f"  {'the winding makes at its rating':48}{'the supply gives':>18}{'motor after 5, 10, 20 min':>28}{'housing then':>14}{'switches off after':>20}")
    for words, winding, idle in (("24 W, like a published motor of this size", 24.0, 4.0), (f"{TAKEN:.0f} W, as sim/heat.py takes it", TAKEN, 5.0), ("67 W, its unkind value", 267 * (1 / .8 - 1), 7.0)):
        curve, lost = on_the_table(push, winding, idle), (push / RATIO / RATED) ** 2 * winding
        at = lambda m: curve[m, 1]
        print(f"  {words:48}{lost + idle:12.0f} W ({(lost + idle) / 48:.1f} A)" + f"{at(5):.0f}, {at(10):.0f}, {at(20):.0f} °C".rjust(25) + f"{curve[20, 2]:.0f} °C".rjust(14) + quits(curve).rjust(18))

    print("\nWhat the same motor does in the arm, under the skin with its fan: °C for good")
    print(f"  {'W at its rating':>16}{'on the table it switches off after':>38}{'the hardest job':>18}{'stretched out, stepped down':>30}{'stretched out, as it came up':>31}")
    arm = heat.Skinned(heat.looks(), 0, heat.FITTED)
    for winding in (24.0, 30.0, TAKEN, 67.0, 80.0, 100.0, 120.0):
        job, down, up = in_the_arm(arm, flange, grip, winding)
        print(f"  {winding:16.0f}{quits(on_the_table(push, winding)):>38}{job:18.0f}{down:30.0f}{up:31.0f}")

    print(f"\nWhere each of them reaches {TRIPS:.0f} °C, and how many minutes on the table that is; in brackets with the joint's own warmth store and the way out of the winding a fifth smaller and larger")
    for k, words in enumerate(("the hardest job", "stretched out, stepped down", "stretched out, as it came up")):
        low, high = 5.0, 300.0
        for _ in range(12):
            middle = (low + high) / 2
            low, high = (middle, high) if in_the_arm(arm, flange, grip, middle, (k,))[0] < TRIPS else (low, middle)
        ends = [quits(on_the_table(push, low, holds=heat.JOINT_HEAT * a, over=OVER * b)) for a, b in ((1, 1), (.8, 1.2), (1.2, .8))]
        print(f"  {words:32} {low:4.0f} W at its rating, {low / TAKEN:.1f} times what is taken: switches off after {ends[0]} ({ends[1]} to {ends[2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
