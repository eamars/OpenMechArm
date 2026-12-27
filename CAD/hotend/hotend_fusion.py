"""The hotend tool's own parts: what holds a bought printhead on a tool plate.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes the STEP file beside this script.

Frame, in mm: the tool face is z = 0 and the tool reaches out along z. x points away from the nozzle's end: the nozzle lies in the plane y = 0 and leans HOTEND_ANGLE off z, its tip
towards -x. The slope looks at the printhead's back.

  hotend wedge  a block with one sloped face, milled. Four M3 x 10 through the tool plate's back hold it, in the same four holes as the gripper's motor. A printed plate, one for each
                kind of printhead, lies on the slope: two M3 x 10 go into the slope at its low end, which a key reaches past the printhead, and two into the high end's side.
                Between them four M3 at 20 x 20, the pattern of a printer's rail carriage (MGN12H), for a printhead that comes with a mount of its own

Why it is like this: docs/developments_plans/ADR-007-hotend_feed.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

PARTS = ["hotend wedge"]


def slope():
    """The sloped face: its middle, over the tool plate's; the way down it, towards the nozzle's inlet; and the way out of it, towards the printhead."""
    a = math.radians(90.0 - HOTEND_ANGLE)
    return (0.0, 0.0, WEDGE_MIDDLE), (math.cos(a), 0.0, -math.sin(a)), (math.sin(a), 0.0, math.cos(a))


def on_slope(down, across, out=0.0):
    middle, along, up = slope()
    return pf.add(pf.add(pf.add(middle, along, down), (0.0, 1.0, 0.0), across), up, out)


def plate_screws():
    """The four that hold the printed plate: where each one's thread begins, and the way it goes in."""
    _, _, up = slope()
    inwards = tuple(-v for v in up)
    end = -WEDGE_CORNERS[-1][0] + WEDGE_ROUND
    return [(on_slope(WEDGE_LOW[0], i * WEDGE_LOW[1]), inwards) for i in (1, -1)] + [((-end, i * WEDGE_HIGH[0], WEDGE_HIGH[1]), (1.0, 0.0, 0.0)) for i in (1, -1)]


def hotend_wedge():
    low, high, r = TOOL_PLATE, WEDGE_MIDDLE + 20.0, WEDGE_ROUND
    corners = [*WEDGE_CORNERS, *((x, -y) for x, y in reversed(WEDGE_CORNERS))]
    s = pf.prism([(x, y, low) for x, y in corners], (0, 0, 1), high - low)
    for (x, y), (u, v) in zip(corners, corners[1:] + corners[:1]):
        s.add_cyl([x, y, low], [x, y, high], 2 * r)
        long = math.dist((x, y), (u, v))
        s.add_slab(((x + u) / 2, (y + v) / 2, (low + high) / 2), ((u - x) / long, (v - y) / long, 0), (0, 0, 1), long, high - low, 2 * r)
    middle, along, up = slope()
    s.cut_slab(pf.add(middle, up, 50.0), along, (0, 1, 0), 200, 200, 100)
    away, seats = TOOL_MOTOR
    for a in seats:
        x, y = away * math.cos(math.radians(a)), away * math.sin(math.radians(a))
        s.cut_cyl([x, y, low - 1], [x, y, low + (WEDGE_THIN if x > 10 else PROBE_THREAD)], M3_TAP)
    for at, into in [*plate_screws(), *((on_slope(i * RAIL / 2, j * RAIL / 2), tuple(-v for v in up)) for i in (1, -1) for j in (1, -1))]:
        s.cut_cyl(pf.add(at, into, -1), pf.add(at, into, WEDGE_THREAD), M3_TAP)
    return s


MAKE = {"hotend wedge": hotend_wedge}
