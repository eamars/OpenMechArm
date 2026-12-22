"""The forearm, drawn into the Fusion assembly around EYOU's real elbow and J4 joint models.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, and whether any part cuts into a joint or
            into another part
  export()  writes one STEP file per part beside this script

The parts (docs/005-forearm.md):
  forearm           one flat plate with a pocket in its inner side for the cable, like the upper arm.
                    One end bolts onto the elbow joint's output; J4 lies in the other end
  forearm end wall  a flat plate bolted and pinned across that end. It holds J4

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
    """The forearm's outer and inner faces and its pocket's floor (Y); where it ends and the end
    wall's front face (X)."""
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
    x3, z = j3["output_face"][0], j3["output_face"][2]
    half, inside = FOREARM_WIDE / 2, FOREARM_WIDE / 2 - FOREARM_RIM
    room = y_out - FOREARM_STEP - j4["output_face"][1] - j4["spec"]["body_d"] / 2
    if room < 1.0 or inside - j4["spec"]["body_d"] / 2 < 1.0:
        raise RuntimeError(f"J4's body would lie {room:.1f} mm from the forearm; it needs 1 mm")
    s = pf.Solid()
    s.add_box([x3, y_in, z - half], [end, y_out, z + half])
    s.add_cyl([x3, y_in, z], [x3, y_out, z], FOREARM_WIDE)                           # round about the elbow's axis
    step = end - FOREARM_STEP_AT                        # the pocket: deep up to here, then shallower, and open at the end
    s.cut_solid(pf.rounded([x3, y_in - 1, z - inside], [step, floor, z + inside], 1, POCKET_CORNER))
    s.cut_box([x3, y_in - 1, z - inside], [x3 + 2 * POCKET_CORNER, floor, z + inside])
    s.cut_cyl([x3, y_in - 1, z], [x3, floor, z], 2 * inside)
    s.cut_box([step - 2 * POCKET_CORNER, y_in - 1, z - inside], [end + 1, y_out - FOREARM_STEP, z + inside])
    pf.carry(s, j3, p3["output"], 54.0, FOREARM_FLOOR, M3_HOLE, M3_HEAD_BORE, FOREARM_FLOOR, ELBOW_CABLE_HOLE)
    pf.bevel(s, [x3, floor, z], [0, -1, 0], ELBOW_CABLE_HOLE)
    for y, zz in _wall_places(j4, WALL_SCREWS):
        pf.drill(s, [end, y, zz], [-1, 0, 0], M4_DEEP, M4_TAP)
    for y, zz in _wall_places(j4, [WALL_PIN_AT]):
        pf.drill(s, [end, y, zz], [-1, 0, 0], WALL_PIN_DEEP, WALL_PIN)
    p = pf.zero_at(j3, floor)                           # the elbow's zero pin goes through into the upper arm
    s.cut_cyl(pf.add(p, [0, -1, 0], 1), pf.add(p, [0, 1, 0], FOREARM_FLOOR + 1), ZERO_PIN)
    for along, across in FOREARM_COVER_SCREWS:
        pf.drill(s, [x3 + along, y_in, z + across], [0, 1, 0], COVER_TAP_DEEP, M3_TAP)
    pf.mounts(s, "forearm")
    return s


def end_wall(j3, j4, p4):
    y_out, y_in, _, back, front = _levels(j3, j4)
    c, half = j4["output_face"], FOREARM_WIDE / 2
    s = pf.Solid()
    s.add_box([back, c[1], c[2] - half], [front, y_out, c[2] + half])
    s.add_cyl([back, c[1], c[2]], [front, c[1], c[2]], FOREARM_WIDE)                 # round about J4's axis
    pf.hold(s, j4, p4["ring"], 47.0, SEAT, POCKET, M25_HOLE, BORE_EXTRA)
    s.cut_cyl([back - 1, c[1], c[2]], [front - SEAT - POCKET, c[1], c[2]], j4["spec"]["ring_d"] + 1.0)      # clear of its body
    for y, zz in _wall_places(j4, WALL_SCREWS):
        s.cut_cyl([back - 1, y, zz], [front + 1, y, zz], M4_HOLE)
    for y, zz in _wall_places(j4, [WALL_PIN_AT]):
        s.cut_cyl([back - 1, y, zz], [front + 1, y, zz], WALL_PIN)
    p = pf.zero_at(j4, front)                           # J4's zero pin comes from behind, through into wrist bracket 1
    s.cut_cyl(pf.add(p, [1, 0, 0], 1), pf.add(p, [-1, 0, 0], WALL_THICK + 1), ZERO_PIN_WRIST)
    return s


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j3, j4 = joints["J3"], joints["J4"]
    pf.draw({"forearm": forearm(j3, pf.phu_patterns(placed["J3"], j3, 54.0, 74.0), j4),
             "forearm end wall": end_wall(j3, j4, pf.rhu_patterns(placed["J4"], j4))})


def report():
    pf.report(PARTS, JOINTS)


def export():
    pf.export(PARTS, HERE)
