"""The hot tool's cooling fan, a blower of 40 x 40 x 20, as it looks: for the whole arm's STEP file and for pictures. The checks and the simulator have a box of its size (arm/bought.toml).

After Same Sky's sheet of its CBM-4020B, https://www.sameskydevices.com/product/resource/cbm-40b.pdf, page 5: what has a size there has it here, the rest is measured off that drawing, which is to scale.
That one is for 12 V. GDSTIME's GDB4020 for 24 V, which BOM.csv names, has its holes as far apart (35 mm) and its outlet as wide (30) by its dealers' pages; its maker's own sheet was not found.

  drawn()     [(what, its solid)] in the fan's own frame: 0 = the hole that has another on both sides, x towards the outlet, y towards the corner without a hole, z from the inlet's face to the back
  in_place()  the same on its post, in the nozzle's frame of arm/bought.toml
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / p) for p in ("trials", "")]
import numpy as np  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire  # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism  # noqa: E402
from OCP.GeomAPI import GeomAPI_PointsToBSpline  # noqa: E402
from OCP.collections import Array1_gp_Pnt  # noqa: E402
from OCP.gp import gp_Pnt, gp_Vec  # noqa: E402

import outside  # noqa: E402  (before carriers_fusion, which needs what it puts in Fusion's place)
import solids  # noqa: E402

cf = outside.cf
SIZE, DEEP, PITCH, HOLE = 40.5, 19.5, 35.0, 3.5
MIDDLE = (17.5, 16.2)                       # of the wheel
INLET, OUTLET, INSIDE = 27.5, 27.4, 16.7    # the inlet's width; the outlet's, and how deep it is
# measured off the drawing
RIM = (SIZE - PITCH) / 2                    # from a hole to the outside; an ear is as round
WALL, FRONT, LIP = 1.1, 1.2, 30.2           # of the housing, round it and at the inlet; the outlet's end, from the corner without a hole
TONGUE, NARROW = (12.1, -14.9), 19.1        # where the housing's slanting side meets its round one, from the wheel's middle; how far that one is off it there. It grows up to the side that runs straight to the outlet
BLADES, CAP, TIP = 28, (22.4, 20.6), (25.7, 27.3)      # the wheel: its cap, in front and behind its bevel, and its blades, from and to
WHEEL = (3.4, 15.7)                         # from the inlet's face


def _prism(edges, z0, z1):
    wire = BRepBuilderAPI_MakeWire()
    for e in edges:
        wire.Add(e)
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire.Wire()).Face(), gp_Vec(0, 0, z1 - z0)).Shape()


def _polygon(points, z0, z1):
    at = [gp_Pnt(float(x), float(y), z0) for x, y in points]
    return _prism([BRepBuilderAPI_MakeEdge(a, b).Edge() for a, b in zip(at, at[1:] + at[:1])], z0, z1)


def _housing(inset, z0, z1):
    """The housing's outline, or its room with a wall taken off: from the outlet's lower end along the slanting side, round the wheel, and straight back to the outlet."""
    (cx, cy), high = MIDDLE, PITCH + RIM
    begins = math.atan2(TONGUE[1], TONGUE[0])
    turns = np.linspace(begins, -1.5 * math.pi, 40)                         # round by way of the two holes' side, up to where it is over the middle
    far = [NARROW + (high - cy - NARROW) * max(0.0, (-math.pi / 2 - a) / math.pi) - inset for a in turns]
    points = Array1_gp_Pnt(1, len(turns))
    for i, (a, r) in enumerate(zip(turns, far), 1):
        points.SetValue(i, gp_Pnt(cx + r * math.cos(a), cy + r * math.sin(a), z0))
    out, low = high + (1.0 if inset else 0.0), high - (inset + OUTLET if inset else LIP)
    corners = [points.Value(len(turns)), gp_Pnt(out, high - inset, z0), gp_Pnt(out, low, z0), points.Value(1)]
    return _prism([BRepBuilderAPI_MakeEdge(GeomAPI_PointsToBSpline(points).Curve()).Edge()] + [BRepBuilderAPI_MakeEdge(a, b).Edge() for a, b in zip(corners, corners[1:])], z0, z1)


def _ear(x, y):
    """Round its hole, and with two sides that run to the housing at 30 degrees."""
    sx, sy = (math.copysign(1.0, v - PITCH / 2) for v in (x, y))
    a, b, long = math.cos(math.pi / 6), 0.5, 7.0
    one, two = (x - sx * b * RIM, y + sy * a * RIM), (x + sx * a * RIM, y - sy * b * RIM)
    return BRepAlgoAPI_Fuse(solids.cylinder((x, y, 0.0), (x, y, DEEP), 2 * RIM), _polygon([
        one, (one[0] - sx * a * long, one[1] - sy * b * long), MIDDLE, (two[0] - sx * b * long, two[1] - sy * a * long), two], 0.0, DEEP)).Shape()


def drawn():
    holes, (cx, cy), back = ((0.0, 0.0), (PITCH, 0.0), (0.0, PITCH)), MIDDLE, FRONT + INSIDE
    body = _housing(0.0, 0.0, DEEP)
    for x, y in holes:
        body = BRepAlgoAPI_Fuse(body, _ear(x, y)).Shape()
    for off in (_housing(WALL, FRONT, back), solids.cylinder((cx, cy, -1.0), (cx, cy, FRONT + 1.0), INLET), *(solids.cylinder((x, y, -1.0), (x, y, DEEP + 1.0), HOLE) for x, y in holes)):
        body = BRepAlgoAPI_Cut(body, off).Shape()
    (front, behind), (inner, outer) = CAP, TIP
    wheel = BRepAlgoAPI_Fuse(solids.cylinder((cx, cy, WHEEL[0]), (cx, cy, WHEEL[0] + 0.9), behind), solids.cylinder((cx, cy, WHEEL[0] + 0.9), (cx, cy, WHEEL[1] - 1.0), front)).Shape()
    wheel = BRepAlgoAPI_Fuse(wheel, solids.cylinder((cx, cy, WHEEL[1] - 1.0), (cx, cy, WHEEL[1]), outer)).Shape()          # the disc the blades stand on
    ring = BRepAlgoAPI_Cut(solids.cylinder((cx, cy, WHEEL[0]), (cx, cy, WHEEL[1] - 1.0), outer), solids.cylinder((cx, cy, 0.0), (cx, cy, DEEP), inner)).Shape()
    for i in range(BLADES):                                             # each leans by 35 degrees
        a = 2 * math.pi * i / BLADES
        (ux, uy), (sx, sy) = (math.cos(a), math.sin(a)), (math.cos(a + math.radians(35)), math.sin(a + math.radians(35)))
        mx, my = cx + (inner + outer) / 4 * ux, cy + (inner + outer) / 4 * uy
        blade = _polygon([(mx + p * 1.5 * sx - q * 0.3 * sy, my + p * 1.5 * sy + q * 0.3 * sx) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], WHEEL[0], WHEEL[1] - 1.0)
        wheel = BRepAlgoAPI_Fuse(wheel, BRepAlgoAPI_Common(blade, ring).Shape()).Shape()
    return [("housing", body), ("wheel", wheel)]


def in_place():
    near, far = sorted(cf.BLOWER_POST["holes"])
    if abs(far - near - PITCH) > 0.01:
        raise ValueError(f"the fan's post has its screws {far - near:g} mm apart, the fan its holes {PITCH:g}")
    pose = np.array([[0.0, 1.0, 0.0, cf.ORBITER + 24.4 - far], [0.0, 0.0, 1.0, cf.BLOWER["y"][1] - DEEP], [1.0, 0.0, 0.0, -(cf.WING["screw"] + cf.ORBITER_TIP)]])
    return [(what, solids.placed(solid, pose)) for what, solid in drawn()]
