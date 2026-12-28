"""The touch probe as a tool: a bought probe, and the foot that holds it on a tool plate. The foot is a family: one shape for every row of probes.toml, milled for the probe that stays,
printed while one is tried.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes the fitted probe's foot as a STEP file beside its script. CAD/bought/bought_fusion.py takes the files into the
arm's model in Fusion. For another probe, or a foot to print:

    python CAD/probe/try_probes.py write MT25-2-PLus            its milled foot, into out/probe
    python CAD/probe/try_probes.py write MT25-2-PLus printed    the same foot, for the printer

Frame, in mm: the tool face is z = 0 and the probe reaches out along z; x points to the wrist camera, and the tool plate's wires leave towards -y.

  probe foot    one outline along y from end to end: a base 14 thick with four M3 x 20 on its ends, screwed from the front into the tool plate; a core between them, as high as the probe needs.
                For a shank the core has a bore and two M3 x 10 from -y, which press the shank against the bore's far wall. For a nut the core is a slot, open at both sides, with a wall in
                front: the slot holds the nut by its flats, so the probe is turned, and wires that leave the probe backwards go out through it. One hole takes the tie for plug and cable.
                Milled in two clampings: from the front, and from -y for a shank or from behind for a slot.
                Printed it lies on its +y side: no support, and its layers run along the legs. Its side screws then turn in lock nuts, which go in from the front
  probe()       the bought one, in the sizes its dealer gives

Why it is like this: "The touch probe" in docs/mechanics.md.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402
import probes as P  # noqa: E402

importlib.reload(dims)
importlib.reload(pf)
importlib.reload(P)
from dims import *  # noqa: E402,F401,F403

PARTS = ["probe foot"]
LAYER = 0.2


def foot(r, printed=False):
    f, back = P.follows(r), TOOL_PLATE
    y, top, front, c = f["half"], back + P.BASE[1], f["front"], P.CHAMFER
    corners = lambda x: [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]
    block = lambda x, z0, z1: pf.prism([(*p, z0) for p in corners(x)], (0.0, 0.0, 1.0), z1 - z0)
    s = block(P.BASE[0], back, top)
    s.add_solid(block(P.CORE, back, front))
    for x, at in P.screws():
        s.cut_cyl([x, at, back - 1], [x, at, top + 1], M3_HOLE)
    if f["slot"]:
        s.cut_box([-f["slot"], -y - 1, back - 1], [f["slot"], y + 1, f["under"]])
    s.cut_cyl([0, 0, back - 1], [0, 0, front + 1], f["bore"])
    if printed and f["bore"] > 7.5:                     # its roof as it prints, -y up: two slopes and a short flat, 0.2 over the round
        t, a = f["bore"] / 2 + LAYER, f["bore"] / 2 * math.sqrt(.5)
        w = f["bore"] / 2 * math.sqrt(2) - t
        s.cut_solid(pf.prism([(-a, -a, back - 1), (a, -a, back - 1), (w, -t, back - 1), (-w, -t, back - 1)], (0.0, 0.0, 1.0), front - back + 2))
    x, at = f["tie"]
    s.cut_cyl([x, at, back - 1], [x, at, front + 1], M3_HOLE)
    if f["kind"] == "shank":
        under, heights = P.side_screws(r)
        floor = under - P.OFF
        if printed:                                     # on a layer, counted from the bed
            floor = math.floor((floor + y) / LAYER) * LAYER - y
        for z in heights:
            s.cut_cyl([0, 0, z], [0, -y - 1, z], M3_HOLE if printed else M3_TAP)
            s.cut_cyl([0, -floor, z], [0, -y - 1, z], M3_HEAD_BORE)
        if printed:                                     # a slot from the front for two M3 lock nuts, 5.5 over their flats and 4 thick
            s.cut_box([-2.85, -10.7, heights[0] - 3.4], [2.85, -6.5, front + 1])
        s.cut_cyl([x, at, back], [x, -y - 1, back], M3_HOLE)       # the tie's way between foot and tool plate: half round, so the cutter that comes for the side threads leaves it
    if printed:                                         # the edge that lies on the bed, as far as the corners' chamfers do not take it
        for z, way in ((back, 1), (front, -1)):
            pf.chamfer_edge(s, [0, y, z], [0, -1, 0], [0, 0, way], 0.4, 2 * P.BASE[0] + 2)
    return s


def probe_foot():
    return foot(P.table()[P.fitted()])


def probe():
    """The bought probe that is fitted, and its ball: the middle, Ø."""
    r = P.table()[P.fitted()]
    f, (reach, stem, ball) = P.follows(r), r["stylus"]
    s, middle = pf.Solid(), [0, 0, f["tip"] - ball / 2]
    s.add_cyl([0, 0, f["begins"]], [0, 0, f["front"] + 1 if "body" in r else f["end"]], f["d"])
    if "body" in r:
        s.add_cyl([0, 0, f["front"]], [0, 0, f["end"]], r["body"][0])
    for z in f["nuts"]:
        s.add_cyl([0, 0, z], [0, 0, z + r["nut"][1]], r["nut"][0] * 1.1)
    s.add_cyl([0, 0, f["end"] - 1], middle, stem)
    return s, (middle, ball)


def heads():
    """The heads of the foot's screws: from the metal they lie on, to their ends."""
    r = P.table()[P.fitted()]
    out = [([x, y, TOOL_PLATE + P.BASE[1]], [x, y, TOOL_PLATE + P.BASE[1] + 3.0]) for x, y in P.screws()]
    if r["mount"][0] == "shank":
        under, heights = P.side_screws(r)
        out += [([0.0, -under, z], [0.0, -under - 3.0, z]) for z in heights]
    return out


MAKE = {"probe foot": probe_foot}
