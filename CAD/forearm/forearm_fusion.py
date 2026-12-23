"""The forearm, drawn into the Fusion assembly around EYOU's real elbow and J4 joint models.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, and whether any part cuts into a joint or
            into another part
  export()  writes one STEP file per part beside this script

The parts (docs/mechanics.md):
  forearm           one flat solid bar. One end bolts onto the elbow joint's output; the other opens into a
                    fork round J4. The room over the bar is the board's
  forearm end wall  a flat plate bolted across the fork, with a tongue between the fork's sides. It holds J4

To run one through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)      # Fusion keeps modules loaded between runs
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

PARTS = ["forearm", "forearm end wall"]
JOINTS = ["J3", "J4"]


def _levels(j3, j4):
    """The forearm's outer face, its fork's inner one, and the floor under the elbow screws' heads (Y); where it ends and the
    end wall's front face (X)."""
    if j3["axis"] != [0.0, -1.0, 0.0] or j4["axis"] != [1.0, 0.0, 0.0]:
        raise RuntimeError("the forearm is drawn for J3's axis [0,-1,0] and J4's [1,0,0]; arm.toml has changed")
    y_out = j3["output_face"][1]
    front = j4["output_face"][0] - j4["spec"]["ring_to_output"] + SEAT
    return y_out, y_out - FOREARM_THICK, y_out - FOREARM_FLOOR, front - WALL_THICK, front


def _wall_places(j4, places):
    """Points on the joint between forearm and end wall, each given once and used on both sides."""
    c = j4["output_face"]
    return [(c[1] + across, c[2] + side * up) for across, up in places for side in (-1, 1)]


def forearm(j3, p3, j4):
    y_out, y_in, floor, end, _ = _levels(j3, j4)
    x3, z, axis = j3["output_face"][0], j3["output_face"][2], j4["output_face"][1]
    half, h, top = FOREARM_WIDE / 2, FOREARM_BAR / 2, y_out - FOREARM_FLAT
    fork, above = end - FORK_LONG, axis - y_in
    for down, wide in FORK_BED:                         # J4's body is widest where each step begins
        if wide - math.sqrt((j4["spec"]["body_d"] / 2) ** 2 - above ** 2) < 1.0:
            raise RuntimeError("J4's body needs 1 mm to the fork")
        above = down
    s = pf.Solid()
    s.add_cyl([x3, top, z], [x3, y_out, z], 2 * FOREARM_END)
    s.add_solid(pf.neck(x3, z, FOREARM_END, h, 1, top, y_out, FOREARM_NECK))
    s.add_box([x3, top, z - h], [fork + 5, y_out, z + h])
    r, e, to = FORK_CURVE, half - h, fork + 3           # two curves on each side widen the bar to the fork
    far = math.sqrt(r * r - (r - e / 2) ** 2)
    s.add_box([to, top, z - half], [end, y_out, z + half])
    sides, keep = pf.rounded([fork + POCKET_CORNER + 1, y_in, z - half], [end + 20, top + 1, z + half], 1, BLUNT), pf.Solid()
    keep.add_box([fork, y_in, z - half], [end, top + 1, z + half])
    sides.keep_inside(keep)                             # the fork's sides stand higher than the bar, from where the bed's round corners end
    s.add_solid(sides)
    for side in (-1, 1):
        one, keep = pf.Solid(), pf.Solid()
        one.add_box([to - 2 * far, top, z], [to - far, y_out, z + side * (h + e / 2)])
        one.cut_cyl([to - 2 * far, top - 1, z + side * (h + r)], [to - 2 * far, y_out + 1, z + side * (h + r)], 2 * r)
        s.add_solid(one)
        one = pf.Solid()
        one.add_cyl([to, top, z + side * (half - r)], [to, y_out, z + side * (half - r)], 2 * r)
        keep.add_box([to - far, top - 1, z], [to, y_out + 1, z + side * half])
        one.keep_inside(keep)
        s.add_solid(one)
        s.add_box([to - far, top, z], [to, y_out, z + side * (half - r)])
    for down, wide in FORK_BED:
        s.cut_solid(pf.rounded([fork, y_in - 1, z - wide], [end + 20, y_out + 1 if down is None else axis + down, z + wide], 1, POCKET_CORNER))
    pf.carry(s, j3, p3["output"], 54.0, FOREARM_FLAT, M3_HOLE, M3_HEAD_BORE, FOREARM_FLOOR, ELBOW_CABLE_HOLE)
    pf.bevel(s, [x3, top, z], [0, -1, 0], ELBOW_CABLE_HOLE)
    for y, zz in _wall_places(j4, WALL_SCREWS):
        pf.drill(s, [end, y, zz], [-1, 0, 0], WALL_SCREW_DEEP, M3_TAP)
    p = pf.zero_at(j3, floor)                           # the elbow's zero pin goes through into the upper arm
    s.cut_cyl(pf.add(p, [0, -1, 0], 1), pf.add(p, [0, 1, 0], FOREARM_FLOOR + 1), ZERO_PIN)
    s.cut_cyl(p, pf.add(p, [0, -1, 0], FOREARM_FLAT - FOREARM_FLOOR + 1), ZERO_PIN + 1.0)
    pf.mounts(s, "forearm")
    return s


def end_wall(j3, j4, p4):
    y_out, y_in, _, back, front = _levels(j3, j4)
    c, half = j4["output_face"], FOREARM_WIDE / 2
    s = pf.Solid()
    s.add_cyl([back, c[1], c[2]], [front, c[1], c[2]], FOREARM_WIDE)                 # round about J4's axis
    s.cut_box([back - 1, c[1], c[2] - half - 1], [front + 1, y_out + half, c[2] + half + 1])
    s.add_box([back, c[1], c[2] - half], [front, y_out, c[2] + half])
    (deep, thick, off), slot = WALL_TONGUE, FORK_BED[-1][1]
    s.add_box([back - deep, y_out - thick, c[2] - slot + off], [back + 1, y_out, c[2] + slot - off])
    pf.hold(s, j4, p4["ring"], WRIST_RING, SEAT, POCKET, M3_HOLE, BORE_EXTRA)
    s.cut_cyl([back - deep - 1, c[1], c[2]], [front - SEAT - POCKET, c[1], c[2]], j4["spec"]["ring_d"] + 1.0)      # clear of its body
    for y, zz in _wall_places(j4, WALL_SCREWS):
        s.cut_cyl([back - 1, y, zz], [front + 1, y, zz], M3_HOLE)
    p = pf.zero_at(j4, front)                           # J4's zero pin comes through wrist bracket 1 and ends at the joint's ring
    s.cut_cyl(pf.add(p, [1, 0, 0], 1), pf.add(p, [-1, 0, 0], SEAT + 1), ZERO_PIN_WRIST)
    return s


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j3, j4 = joints["J3"], joints["J4"]
    pf.draw({"forearm": forearm(j3, pf.phu_patterns(placed["J3"], j3, 54.0, 74.0), j4),
             "forearm end wall": end_wall(j3, j4, pf.phu_patterns(placed["J4"], j4, WRIST_OUT, WRIST_RING, 8, 8))})


def report():
    pf.report(PARTS, JOINTS)


def export():
    pf.export(PARTS, HERE)
