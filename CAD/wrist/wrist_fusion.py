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
  wrist bracket 2  a channel on J5's output; its end wall holds J6, which lies over the low side walls
  tool flange      a disc on J6's output with the ISO 9409-1-50-4-M6 tool pattern, and ears for our tools' three
                   hand screws, the camera and the tool plug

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
    s.add_box([x0, y_out, lo], [x1, c4[1], hi])                       # leg on J4
    s.add_cyl([x0, c4[1], zc], [x1, c4[1], zc], LEG)
    s.add_box([x0, y_out, lo], [c5[0], y_in, hi])                     # leg that holds J5
    s.add_cyl([c5[0], y_out, zc], [c5[0], y_in, zc], LEG)
    corner = pf.Solid()
    corner.add_box([x1, y_in, lo], [x1 + FILLET, y_in + FILLET, hi])
    corner.cut_cyl([x1 + FILLET, y_in + FILLET, lo - 1], [x1 + FILLET, y_in + FILLET, hi + 1], 2 * FILLET)
    s.add_solid(corner)
    # the J4 leg's upper and lower front edges, cut off where J6's body passes
    drop = (LEG - J4_LEG_FRONT) / 2
    n = math.hypot(drop, J4_LEG_CUT)
    y_from, y_to = c5[1] - 0.5, c4[1] + LEG / 2 + 1
    for side in (1, -1):
        normal = [drop / n, 0.0, side * J4_LEG_CUT / n]         # out of the cut face, forwards and outwards
        across = [-side * normal[2], 0.0, side * normal[0]]
        middle = [x1 - J4_LEG_CUT / 2, (y_from + y_to) / 2, zc + side * (LEG + J4_LEG_FRONT) / 4]
        s.cut_slab(pf.add(middle, normal, 10.0), [0.0, 1.0, 0.0], across, y_to - y_from, 60.0, 20.0)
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
    # the zero pins: J4's comes from the front, on into the end wall; J5's through bracket 2, on into this part's seat for J5
    p = pf.zero_at(j4, x0)
    s.cut_cyl(pf.add(p, [-1, 0, 0], 1), pf.add(p, [1, 0, 0], J4_LEG + 1), ZERO_PIN_WRIST)
    p = pf.zero_at(j5, y_in)
    s.cut_cyl(pf.add(p, [0, 1, 0], 1), pf.add(p, [0, -1, 0], SEAT + 1), ZERO_PIN_WRIST)
    for along, across in J5_COVER_SCREWS:               # threads for the cover over J5
        pf.drill(s, [c5[0] - along, y_out, zc + across], [0, 1, 0], COVER_TAP_DEEP, M3_TAP)
    pf.mounts(s, "wrist bracket 1")
    return s


def bracket_2(j5, p5, j6, p6):
    c5, c6 = j5["output_face"], j6["output_face"]
    face6 = c6[0] - j6["spec"]["ring_to_output"]        # J6's ring face (J6's axis is +X)
    x_in, x_out = face6 - POCKET, face6 + SEAT          # the end wall's two faces
    y0, y1 = c5[1], c5[1] + FLOOR                       # the floor's two faces
    zc = c5[2]
    half_out, half_in, end = CHANNEL, CHANNEL - SIDE, LEG / 2      # half widths: the floor, inside its walls, and the end wall
    if y1 > c6[1] - j6["spec"]["ring_d"] / 2 - GAP + 1e-6:
        raise RuntimeError(f"J6's ring would lie less than {GAP} mm from bracket 2's floor")
    y_top, y_side = c6[1] + end, y1 + SIDE_HIGH
    x_back, x_wall = c5[0] - SWING, c5[0] + SIDE_FROM
    s = pf.Solid()
    s.add_box([x_back, y0, zc - half_out], [x_out, y1, zc + half_out])            # floor
    s.add_box([x_in, y0, zc - end], [x_out, y_top, zc + end])                     # end wall
    s.add_box([x_wall, y1, zc + half_in], [x_in, y_side, zc + half_out])
    s.add_box([x_wall, y1, zc - half_out], [x_in, y_side, zc - half_in])
    for side in (-1, 1):                                # the two inside corners a cutter has to round
        za, zb = sorted((zc + side * half_in, zc + side * (half_in - CORNER)))
        corner = pf.Solid()
        corner.add_box([x_in - CORNER, y1, za], [x_in, y_side, zb])
        corner.cut_cyl([x_in - CORNER, y1 - 1, zc + side * (half_in - CORNER)], [x_in - CORNER, y_top + 1, zc + side * (half_in - CORNER)], 2 * CORNER)
        s.add_solid(corner)
    s.cut_cyl([x_in - CORNER - 1, c6[1], zc], [x_in, c6[1], zc], j6["spec"]["ring_d"] + 2.0)         # clear of J6 there
    swing = pf.Solid()
    swing.add_cyl([c5[0], y0 - 1, zc], [c5[0], y_top + 1, zc], 2 * SWING)
    swing.add_box([c5[0], y0 - 1, zc - end - 1], [x_out + 1, y_top + 1, zc + end + 1])
    s.keep_inside(swing)
    s.cut_box([x_back - 1, y0 - 1, zc - half_out], [c5[0] - BRACKET_2_BACK, y1 + 1, zc + half_out])
    for side in (-1, 1):                                # nothing pointed: the end wall's upright edges and the side walls' rear ends are round
        z = zc + side * end
        pf.round_edge(s, [x_out, (y0 + y_top) / 2, z], [-1, 0, 0], [0, 0, -side], BLUNT, y_top - y0 + 2)
        pf.round_edge(s, [x_in, (y0 + y_top) / 2, z], [1, 0, 0], [0, 0, -side], BLUNT, y_top - y0 + 2)
        for at, inward in ((zc + side * half_out, -side), (zc + side * half_in, side)):
            pf.round_edge(s, [x_wall, (y1 + y_side + 1) / 2, at], [1, 0, 0], [0, 0, inward], SIDE / 2, y_side + 1 - y1)
    carry(s, j5, p5["output"], FLOOR)
    for angle in p5["output"]:                          # the wires lie across these recesses
        pf.bevel(s, pf.around([c5[0], y1, zc], j5["axis"], WRIST_OUT / 2, angle), j5["axis"], M3_HEAD_BORE, EDGE)
    hold(s, j6, p6)
    p = pf.zero_at(j5, y0)
    s.cut_cyl(pf.add(p, [0, -1, 0], 1), pf.add(p, [0, 1, 0], FLOOR + 1), ZERO_PIN_WRIST)
    p = pf.zero_at(j6, x_out)
    s.cut_cyl(pf.add(p, [1, 0, 0], 1), pf.add(p, [-1, 0, 0], SEAT + POCKET + 1), ZERO_PIN_WRIST)
    pf.mounts(s, "wrist bracket 2")
    return s


def tool_flange(j6, p6):
    c, a = j6["output_face"], j6["axis"]
    s = pf.Solid()
    s.add_cyl(c, pf.add(c, a, FLANGE), FLANGE_D)
    for angle, *ear in FLANGE_EARS:
        pf.ear(s, c, a, FLANGE, FLANGE_D, angle, *ear, EAR_ROOT)
    carry(s, j6, p6["output"], FLANGE)
    s.cut_cyl(pf.add(c, a, M3_UNDER_HEAD), pf.add(c, a, FLANGE + 1), ISO_CENTRE_D)
    pf.bevel(s, pf.add(c, a, M3_UNDER_HEAD), a, CABLE_HOLE)
    for quarter in range(4):
        at = pf.around(c, a, ISO_CIRCLE / 2, ISO_AT + 90 * quarter)
        s.cut_cyl(pf.add(at, a, -1), pf.add(at, a, FLANGE + 1), ISO_M6_TAP)
    for r, angle in TOOL_PINS:
        at = pf.around(c, a, r, angle)
        s.cut_cyl(pf.add(at, a, FLANGE - TOOL_PIN_DEEP), pf.add(at, a, FLANGE + 1), TOOL_PIN_D)
    for wide, way in FLANGE_SLOTS + [(d, [at]) for d, at in FLANGE_POCKETS]:       # x of the tool face is up, y to the arm's -Y
        way = [[c[0] + FLANGE, c[1] - y, c[2] + x] for x, y in way]
        pf.groove(s, way, a, wide, FLANGE - M3_UNDER_HEAD)
        for p, q in zip(way, way[1:]):
            pf.bevel_slot(s, p, q, a, wide, EDGE)
    # the camera's wires leave over the end of their slot's floor, and the slot opens there
    reach, k, (wide, way) = next(e[3] for e in FLANGE_EARS if e[0] == 180.0), 1 / math.sqrt(2), FLANGE_SLOTS[-1]
    end = [c[0] + M3_UNDER_HEAD, c[1] - reach + WIRE_EDGE, c[2] + way[-1][0]]
    s.cut_slab(pf.add(end, [k, -k, 0], 5.0), [0, 0, 1], [k, k, 0], wide, 10.0, 10.0)
    s.cut_slab([c[0] + M3_UNDER_HEAD + 5.0, c[1] - reach, end[2]], [0, k, k], [0, -k, k], (wide / 2 + 1) / k, (wide / 2 + 1) / k, 10.0)
    pf.mounts(s, "tool flange")
    p = pf.zero_at(j6, c[0])                            # J6's zero pin goes through into bracket 2
    s.cut_cyl(pf.add(p, a, -1), pf.add(p, a, FLANGE + 1), ZERO_PIN_WRIST)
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
