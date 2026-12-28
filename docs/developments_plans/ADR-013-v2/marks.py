"""How exact are the magnet marks at J1, J2 and J3, and from how far off does a joint find its own?

Run:  .venv\\Scripts\\python.exe docs/developments_plans/ADR-013-v2/marks.py      a second

A disc magnet passes a linear hall sensor, once each way. Each pass has two edges, where the field crosses EDGE; the place is the middle between them. An offset or a
gain of the sensor moves both edges alike, away from the middle, and drops out. Two things do not: a field that differs from one edge to the other, and parts that creep.
"""
import math

import numpy as np

REMANENCE, RADIUS, THICK = 1200.0, 2.5, 3.0     # mT and mm: about N35; 5 mm across, 3 thick
DEEPER = 0.49                                   # mm: the sensing spot of a DRV5055 in its case with legs, under the bevelled face, which looks to the magnet (TI, figure 6-5)
EDGE = 45.0                                     # mT; the sensor, a DRV5055A4, is good to 176 at 3.3 V
STRAY = 2.0                                     # mT: the motor's own field at the sensor, either way (assumed)
CREEP = (0.05, 0.1)                             # mm: what glue, magnet and sensor move between learning and use (assumed)
SEEN = 13.0                                     # mT, 0.1 V: surely the magnet; without one the sensor may rest 0.09 V off the middle by its sheet
JOINTS = {"J1": (2.2, 52.0, 0.28), "J2": (2.7, 50.0, 0.26), "J3": (2.0, 47.0, 0.17)}      # mm from face to face, 1 of it aluminium before the sensor; mm from the axis; degrees needed to take the probe (ADR-012)

r = (np.arange(25) + .5) * RADIUS / 25
turn = np.linspace(0, 2 * math.pi, 48, endpoint=False)
R, TURN = np.meshgrid(r, turn)
AREA, PX, PY = R * RADIUS / 25 * (turn[1] - turn[0]), R * np.cos(TURN), R * np.sin(TURN)


def field(aside, away):
    """mT along the magnet's axis, `aside` of that axis and `away` from its face."""
    return REMANENCE / (4 * math.pi) * sum(sign * np.sum((away + back) * AREA / ((PX - aside) ** 2 + PY ** 2 + (away + back) ** 2) ** 1.5) for back, sign in ((0, 1), (THICK, -1)))


def sums(gap, arm):
    """Degrees: the edge from the middle; the motor's field at one edge only, and against each other at both; creep of 1 mm; how far off the magnet is still seen."""
    x = np.arange(0, 14, .02)
    b = np.array([field(q, gap + DEEPER) for q in x])
    k = int(np.argmax(b < EDGE))
    slope = (b[k - 1] - b[k + 1]) / (x[k + 1] - x[k - 1])
    both = math.degrees(STRAY / slope / arm)
    return math.degrees(x[k] / arm), both / 2, both, math.degrees(1 / arm), math.degrees(x[int(np.argmax(b < SEEN))] / arm)


if __name__ == "__main__":
    print("degrees        edge  seen from   likely   worst   worst, twice the creep   needed")
    for name, (gap, arm, need) in JOINTS.items():
        edge, one, both, per_mm, seen = sums(gap, arm)
        print(f"{name}, {gap} mm    {edge:5.1f}  {seen:8.1f}   {one + CREEP[0] * per_mm:6.2f}  {both + CREEP[0] * per_mm:6.2f}   {both + CREEP[1] * per_mm:21.2f}   {need:6.2f}")
