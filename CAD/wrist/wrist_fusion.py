"""The wrist's three parts, drawn into the Fusion assembly around EYOU's real joint models.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active. It reads
arm/arm.toml and arm/joints.toml for where the joints are, and reads every bolt pattern from the
placed joint models themselves, so a hole is where the model's hole is.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, and whether any part cuts into a joint
            or into another part
  export()  writes one STEP file per part beside this script

The parts (docs/mechanics.md):
  wrist bracket 1  an L on J4's output; its second leg holds J5
  wrist bracket 2  an angle on J5's output; its round head holds J6, which lies over the floor
  tool flange      a round plate on J6's output with the ISO 9409-1-50-4-M6 tool pattern; round its rim the screws for our tools, the
                   camera, the tool plug and the earth lug

J4 is held by the forearm's end wall (CAD/forearm/forearm_fusion.py).

How a joint is held and what bolts onto it (the same on all three wrist joints):
  held:    its Ø70 ring sits POCKET deep in a Ø70 pocket and against a wall SEAT thick; eight
           M3 screws go through the wall into the ring; the output stage passes through a bore
  carries: the next part sits flat on the output, centred by a turned plug through both bores while it is
           screwed on, and clamped by eight M3 screws whose heads are sunk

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

PARTS = ["wrist bracket 1", "wrist bracket 2", "tool flange"]
JOINTS = ["J4", "J5", "J6"]


def hold(solid, joint, pattern, pocket=POCKET):
    pf.hold(solid, joint, pattern["ring"], WRIST_RING, SEAT, pocket, M3_HOLE, BORE_EXTRA)


def carry(solid, joint, angles, thickness):
    pf.carry(solid, joint, angles, WRIST_OUT, thickness, M3_HOLE, M3_HEAD_BORE, M3_UNDER_HEAD, CABLE_HOLE)
    a = joint["axis"]
    pf.bevel(solid, pf.add(joint["output_face"], a, thickness), a, CABLE_HOLE)


def bracket_1(j4, p4, j5, p5):
    c4, c5 = j4["output_face"], j5["output_face"]
    face5 = c5[1] - j5["spec"]["ring_to_output"]        # J5's ring face (J5's axis is +Y)
    y_out, y_in = face5 - J5_POCKET, face5 + SEAT       # the J5 leg's two faces
    x0, x1 = c4[0], c4[0] + J4_LEG                      # the J4 leg's two faces
    zc = c4[2]
    lo, hi = zc - LEG / 2, zc + LEG / 2
    s = pf.Solid()
    # leg on J4: from the inside corner's end it narrows to a round end, along two lines that touch that round
    start, r = y_in + FILLET - c4[1], J4_LEG_END
    way = math.atan2(LEG / 2, start) - math.acos(r / math.hypot(start, LEG / 2))        # towards the point where the line touches
    s.add_box([x0, y_out, lo], [x1, c4[1] + r * math.cos(way), hi])
    lines = []
    for side in (-1, 1):
        n, along = [0.0, math.cos(way), side * math.sin(way)], [0.0, -math.sin(way), side * math.cos(way)]
        touch = [x1, c4[1] + r * n[1], zc + r * n[2]]
        s.cut_slab(pf.add(pf.add(touch, n, 20.0), [-1, 0, 0], J4_LEG / 2), along, [1, 0, 0], 200.0, J4_LEG + 2, 40.0)
        lines.append((touch, n, along))
    s.add_cyl([x0, c4[1], zc], [x1, c4[1], zc], 2 * r)
    s.add_box([x0, y_out, lo], [c5[0], y_in, hi])                     # leg that holds J5
    s.add_cyl([c5[0], y_out, zc], [c5[0], y_in, zc], LEG)
    corner = pf.Solid()
    corner.add_box([x1, y_in, lo], [x1 + FILLET, y_in + FILLET, hi])
    corner.cut_cyl([x1 + FILLET, y_in + FILLET, lo - 1], [x1 + FILLET, y_in + FILLET, hi + 1], 2 * FILLET)
    s.add_solid(corner)
    # that leg's front edges, cut off along both lines and round the end
    edge, long = J4_LEG_EDGE, math.hypot(start, LEG / 2) * math.sin(math.acos(r / math.hypot(start, LEG / 2))) + FILLET / 2
    rim = pf.Solid()
    rim.add_cyl([x1 - edge, c4[1], zc], [x1 + 1, c4[1], zc], 2 * r + 2)
    rim.cut_cone([x1 - edge, c4[1], zc], 2 * r, [x1 + 1, c4[1], zc], 2 * (r - edge - 1))
    for touch, n, along in lines:
        pf.chamfer_edge(s, pf.add(touch, along, long / 2), [-1, 0, 0], [-v for v in n], edge, long)
        rim.cut_slab(pf.add([x1, c4[1], zc], along, 50.0), n, [1, 0, 0], 200.0, 40.0, 100.0)
    s.cut_solid(rim)
    pf.chamfer_edge(s, [x0, y_out, zc], [1, 0, 0], [0, 1, 0], BLUNT, LEG + 2)       # the heel, where the two legs' outer faces meet
    carry(s, j4, p4["output"], J4_LEG)
    hold(s, j5, p5, J5_POCKET)
    # the cable's slot through the J5 leg, between the J4 leg and J5's ring
    sx = x1 + 1.5 + SLOT_W / 2
    half = (SLOT_L - SLOT_W) / 2
    s.cut_box([sx - SLOT_W / 2, y_out - 1, zc - half], [sx + SLOT_W / 2, y_in + FILLET + 1, zc + half])
    for dz in (-half, half):
        s.cut_cyl([sx, y_out - 1, zc + dz], [sx, y_in + FILLET + 1, zc + dz], SLOT_W)
    pf.bevel_slot(s, [sx, y_out, zc - half], [sx, y_out, zc + half], [0, -1, 0], SLOT_W, WIRE_EDGE)
    for angle in p4["output"]:                          # the wires lie across these recesses on their way to the slot
        pf.bevel(s, pf.around([x1, c4[1], zc], j4["axis"], WRIST_OUT / 2, angle), j4["axis"], M3_HEAD_BORE, EDGE)
    # the zero pins. J4's comes from the front, on into the end wall: one more recess like the screws', with a slot in its floor.
    # J5's through bracket 2, on into this part's seat for J5
    pf.zero_slot(s, j4, x0 - 1, x0 + M3_UNDER_HEAD + 1)
    p = pf.zero_at(j4, x0 + M3_UNDER_HEAD)
    s.cut_cyl(p, pf.add(p, [1, 0, 0], J4_LEG - M3_UNDER_HEAD + 1), M3_HEAD_BORE)
    p = pf.zero_at(j5, y_in)
    s.cut_cyl(pf.add(p, [0, 1, 0], 1), pf.add(p, [0, -1, 0], SEAT + 1), ZERO_PIN)
    pf.mounts(s, "wrist bracket 1")
    return s


def bracket_2(j5, p5, j6, p6):
    c5, c6 = j5["output_face"], j6["output_face"]
    face6 = c6[0] - j6["spec"]["ring_to_output"]        # J6's ring face (J6's axis is +X)
    x_in, x_out = face6 - POCKET, face6 + SEAT          # the head's two faces
    y0, y1 = c5[1], c5[1] + FLOOR                       # the floor's two faces
    zc, end = c5[2], LEG / 2
    if y1 > c6[1] - j6["spec"]["ring_d"] / 2 - GAP + 1e-6:
        raise RuntimeError(f"J6's ring would lie less than {GAP} mm from bracket 2's floor")
    s = pf.Solid()
    # the head: round at its top, narrowing to the floor's width along two lines that touch that round
    start = y0 - c6[1]
    way = math.atan2(FLOOR_HALF, start) - math.acos(end / math.hypot(start, FLOOR_HALF))        # towards the point where the line touches
    s.add_box([x_in, y0, zc - end], [x_out, c6[1] + end * math.cos(way), zc + end])
    for side in (-1, 1):
        n, along = [0.0, math.cos(way), side * math.sin(way)], [0.0, -math.sin(way), side * math.cos(way)]
        touch = [(x_in + x_out) / 2, c6[1] + end * n[1], zc + end * n[2]]
        s.cut_slab(pf.add(touch, n, 20.0), along, [1, 0, 0], 200.0, SEAT + POCKET + 2, 40.0)
    s.add_cyl([x_in, c6[1], zc], [x_out, c6[1], zc], LEG)
    # the floor, round at its rear and cut flat there
    floor, swing = pf.Solid(), pf.Solid()
    floor.add_box([c5[0] - BRACKET_2_BACK, y0, zc - FLOOR_HALF], [x_out, y1, zc + FLOOR_HALF])
    swing.add_cyl([c5[0], y0 - 1, zc], [c5[0], y1 + 1, zc], 2 * SWING)
    swing.add_box([c5[0], y0 - 1, zc - end], [x_out + 1, y1 + 1, zc + end])
    floor.keep_inside(swing)
    s.add_solid(floor)
    pf.chamfer_edge(s, [x_out, y0, zc], [-1, 0, 0], [0, 1, 0], BLUNT, LEG + 2)      # the heel, where the floor's and the head's outer faces meet
    carry(s, j5, p5["output"], FLOOR)
    for angle in p5["output"]:                          # the wires lie across these recesses
        pf.bevel(s, pf.around([c5[0], y1, zc], j5["axis"], WRIST_OUT / 2, angle), j5["axis"], M3_HEAD_BORE, EDGE)
    hold(s, j6, p6)
    pf.zero_slot(s, j5, y0 - 1, y1 + 1)                 # J5's zero pin, in a slot through the floor
    p = pf.zero_at(j6, x_out)
    s.cut_cyl(pf.add(p, [1, 0, 0], 1), pf.add(p, [-1, 0, 0], SEAT + POCKET + 1), ZERO_PIN)
    pf.mounts(s, "wrist bracket 2")
    return s


def tool_flange(j6, p6):
    c, a = j6["output_face"], j6["axis"]
    s = pf.Solid()
    s.add_cyl(c, pf.add(c, a, FLANGE), FLANGE_D)
    for m in pf.mounted.MOUNTS:
        if "tool screw" in m[2]:
            pf.lobe(s, c, a, FLANGE, FLANGE_D / 2, m[6][0], FLANGE_LOBE / 2, FLANGE_ROOT)
    carry(s, j6, p6["output"], FLANGE)
    s.cut_cyl(pf.add(c, a, M3_UNDER_HEAD), pf.add(c, a, FLANGE + 1), ISO_CENTRE_D)
    pf.bevel(s, pf.add(c, a, M3_UNDER_HEAD), a, CABLE_HOLE)
    for quarter in range(4):
        at = pf.around(c, a, ISO_CIRCLE / 2, ISO_AT + 90 * quarter)
        s.cut_cyl(pf.add(at, a, -1), pf.add(at, a, FLANGE + 1), ISO_M6_TAP)
    for r, angle in TOOL_PINS:
        at = pf.around(c, a, r, angle)
        s.cut_cyl(pf.add(at, a, FLANGE - TOOL_PIN_DEEP), pf.add(at, a, FLANGE + 1), TOOL_PIN_D)
    for wide, way in FLANGE_SLOTS:       # x of the tool face is up, y to the arm's -Y
        way = [[c[0] + FLANGE, c[1] - y, c[2] + x] for x, y in way]
        pf.groove(s, way, a, wide, FLANGE - M3_UNDER_HEAD)
    face = pf.add(c, a, FLANGE)
    lobes = [pf.lobe_centres(face, a, FLANGE_D / 2, m[6][0], FLANGE_LOBE / 2, FLANGE_ROOT)[0] for m in pf.mounted.MOUNTS if "tool screw" in m[2]]
    for wide, way in FLANGE_SLOTS:
        p, q = [[c[0] + FLANGE, c[1] - y, c[2] + x] for x, y in way]
        pf.slot_corners(s, p, q, a, wide, FLANGE - M3_UNDER_HEAD, [(face, ISO_CENTRE_D / 2, False)], SLOT_CORNER)
        beside = [(spot, FLANGE_LOBE / 2, True) for spot in lobes if math.dist(spot, q) < FLANGE_LOBE + wide / 2]       # it leaves through a lobe's flank
        pf.slot_corners(s, p, q, a, wide, FLANGE - M3_UNDER_HEAD, [(face, FLANGE_D / 2, True), *beside], SLOT_CORNER)
    pf.mounts(s, "tool flange")
    pf.zero_slot(s, j6, c[0] - 1, c[0] + FLANGE + 1)    # J6's zero pin goes through, in a slot, into bracket 2
    return s


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j4, j5, j6 = (joints[n] for n in JOINTS)
    p4, p5, p6 = (pf.phu_patterns(placed[n], joints[n], WRIST_OUT, WRIST_RING, 8, 8) for n in JOINTS)
    pf.draw({
        "wrist bracket 1": bracket_1(j4, p4, j5, p5),
        "wrist bracket 2": bracket_2(j5, p5, j6, p6),
        "tool flange": tool_flange(j6, p6),
    })


def report():
    pf.report(PARTS, JOINTS)
    # how far the wrist pitches before bracket 2 or the tool flange meets what J5 hangs from
    pf.swing(["wrist bracket 2", "tool flange"], pf.joints()["J5"], [105, 110, 114, 116, -110, -114, -116],
             ["wrist bracket 1", "forearm end wall"])


def export():
    pf.export(PARTS, HERE)
