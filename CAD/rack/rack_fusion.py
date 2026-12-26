"""A tool's holder on the bench: the plate a tool waits in, its two posts and its foot. Every tool has the same.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes each part's STEP file beside its script. CAD/bought/bought_fusion.py takes the files into the
arm's model in Fusion.

python sim/apps/tool_change.py runs the arm with them.

Frame, in mm: the bench is z = 0, the waiting tool's axis stands on x = y = 0, and the arm is on the side of +y. So the tool face looks down: seen from it, x is
the other way round.

  holder plate  the recess in which the tool plate lies, and in one piece with it the four studs that hold the lock ring's lever ends. All of it from above
  holder post   two alike, turned, with two flats near the upper end for a spanner
  holder foot   under both posts. It stands on the bench wherever the arm reaches; the arm finds it with its touch probe. A third one carries the camera's mast
  probe post    two alike: they carry the touch probe's holder plate on the arm's base plate instead, drawn at their height over the bench
  bench strip   steel, under the bench top: the M8 that hold a holder, the camera's mast or one side of the arm's base plate end in it. Lies flat on z = 0
  centring plug no part of the arm: it centres the upper arm, the forearm and the wrist's parts on their joints while they are screwed on, then it comes out.
                Drawn standing on its thin end, turned

Why it is like this: "Changing tools" in docs/mechanics.md.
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

PARTS = ["holder plate", "holder post", "holder foot", "probe post", "bench strip", "centring plug"]


def levels():
    """Heights over the bench: the plate's underside, the recess's floor, the plate's top, the studs' tops."""
    floor = HOLDER_FACE - TOOL_PLATE
    return floor - HOLDER_FLOOR, floor, floor + HOLDER_WALL, HOLDER_FACE + HOLDER_STUD_TOP


def recess():
    """Radius of the round recess: the tool plate's lobes and their air."""
    return MOUNT_AT + TOOL_LOBE + HOLDER_AIR


def holder_plate():
    under, floor, top, studs = levels()
    x0, x1, y0, y1 = HOLDER_PLATE
    s = pf.rounded([x0, y0, under], [x1, y1, top], 2, HOLDER_CORNER)
    out, side, end = HOLDER_STUDS
    for i in (1, -1):
        for j in (1, -1):
            for x in (out, end):
                s.add_cyl([i * x, j * side, floor], [i * x, j * side, studs], HOLDER_STUD)
            s.add_box([i * out, j * side - HOLDER_STUD / 2, floor], [i * end, j * side + HOLDER_STUD / 2, studs])
    s.cut_cyl([0, 0, floor], [0, 0, top + 1], 2 * recess())
    s.cut_cone([0, 0, top - HOLDER_LEAD], 2 * recess(), [0, 0, top + .5], 2 * (recess() + HOLDER_LEAD + .5))
    left, right, back = HOLDER_MOUTH
    s.cut_solid(pf.rounded([left, back, under - 1], [right, y1 + 40.0, top + 1], 2, HOLDER_MOUTH_CORNER))
    s.cut_solid(pf.rounded([left, back, under - 1], [HOLDER_PLUG[0], HOLDER_PLUG[1], top + 1], 2, HOLDER_MOUTH_CORNER))
    for x, inwards in ((left, -1), (right, 1)):
        pf.round_edge(s, [x, y1, (under + top) / 2], [inwards, 0, 0], [0, -1, 0], HOLDER_MOUTH_CORNER, 20.0)
    for x, y in HOLDER_POSTS + PROBE_POSTS:         # one plate for both places
        s.cut_cyl([x, y, under - 1], [x, y, top + 1], POST_SCREW_HOLE)
    return s


def _post(at, low, high):
    s = pf.Solid()
    s.add_cyl([*at, low], [*at, high], HOLDER_POST)
    wide, under, long = HOLDER_POST_FLATS
    for side in (-1, 1):                                # for a spanner that holds it while a screw is tightened, at either end
        x = at[0] + side * (wide / 2 + 5)
        s.cut_box([x - 5, at[1] - HOLDER_POST, high - under - long], [x + 5, at[1] + HOLDER_POST, high - under])
    for z, way in ((low, 1), (high, -1)):
        s.cut_cyl([*at, z - way], [*at, z + way * POST_TAP_DEEP], M8_TAP)
    return s


def holder_post(at=HOLDER_POSTS[0]):
    return _post(at, HOLDER_FOOT[4], levels()[0])


def probe_post(at=PROBE_POSTS[0]):
    return _post(at, BASE_PLATE[2], levels()[0] - HOLDER_FACE + PROBE_HOLDER_FACE)


def holder_foot():
    x0, x1, y0, y1, thick = HOLDER_FOOT
    s = pf.rounded([x0, y0, 0.0], [x1, y1, thick], 2, HOLDER_CORNER)
    for x, y in (*HOLDER_POSTS, MAST_HOLE):
        s.cut_cyl([x, y, -1], [x, y, thick + 1], POST_SCREW_HOLE)
        s.cut_cyl([x, y, -1], [x, y, POST_HEAD_SINK], POST_HEAD_BORE)
    for x, y in HOLDER_BOLTS:
        s.cut_cyl([x, y, -1], [x, y, thick + 1], HOLD_DOWN_HOLE)
    return s


def bench_strip():
    long, wide, thick = BENCH_STRIP
    s = pf.Solid()
    s.add_box([-long / 2, -wide / 2, 0.0], [long / 2, wide / 2, thick])
    for x in (-HOLD_DOWN_NEAR, HOLD_DOWN_NEAR):
        s.cut_cyl([x, 0, -1], [x, 0, thick + 1], M8_TAP)
    return s


def centring_plug():
    (thin, thin_part), (thick, thick_part) = PLUGS["J3"], PLUGS["J2"]
    s, z = pf.Solid(), 0.0
    for d, high in ((thin, PLUG_IN), (thin_part, PLUG_LONG["J3"]), (thick_part, PLUG_LONG["J2"]), (thick, PLUG_IN)):
        s.add_cyl([0, 0, z], [0, 0, z + high], d - PLUG_UNDER)
        z += high
    for d, end, way in ((thin, 0.0, 1), (thick, z, -1)):           # a lead at both ends
        ring = pf.Solid()
        ring.add_cyl([0, 0, end - way], [0, 0, end + way * PLUG_LEAD], d + 2)
        ring.cut_cone([0, 0, end - way], d - PLUG_UNDER - 2 * PLUG_LEAD - 2, [0, 0, end + way * PLUG_LEAD], d - PLUG_UNDER)
        s.cut_solid(ring)
    return s


MAKE = {"holder plate": holder_plate, "holder post": holder_post, "holder foot": holder_foot, "probe post": probe_post, "bench strip": bench_strip,
        "centring plug": centring_plug}
