"""The wrist's parts and the quick mount for tools, drawn into the Fusion assembly around EYOU's real joint models.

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
  tool flange      the arm's half of the quick mount: a hub on J6's output with a wall in front, which has the seats for a tool's balls
  lock ring        steel, behind that wall: turned, it pulls a tool's three shoulder screws. Drawn locked
  tool plate       the tool's half, one on every tool. Drawn where it is with a tool on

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

PARTS = ["wrist bracket 1", "wrist bracket 2", "tool flange", "lock ring", "tool plate"]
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
    edge, mill = J4_LEG_EDGE, J4_LEG_MILL
    long = math.hypot(start, LEG / 2) * math.sin(math.acos(r / math.hypot(start, LEG / 2))) - math.sqrt((mill + edge) ** 2 - mill ** 2) - 1.0
    rim = pf.Solid()
    rim.add_cyl([x1 - edge, c4[1], zc], [x1 + 1, c4[1], zc], 2 * r + 2)
    rim.cut_cone([x1 - edge, c4[1], zc], 2 * r, [x1 + 1, c4[1], zc], 2 * (r - edge - 1))
    for touch, n, along in lines:
        pf.chamfer_edge(s, pf.add(touch, along, long / 2), [-1, 0, 0], [-v for v in n], edge, long)
        at = pf.add(pf.add(touch, along, long), n, mill)
        s.cut_cone(pf.add(at, [-1, 0, 0], edge), 2 * mill, pf.add(at, [1, 0, 0], 1.0), 2 * (mill + edge + 1.0))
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


def on_mount(j6, r, angle, high):
    """A place on the quick mount: distance from J6's axis, angle in the tool face's frame, height over J6's output."""
    return pf.around(pf.add(j6["output_face"], j6["axis"], high), j6["axis"], r, angle + 90.0)


def spoke(j6, angle, r0, r1, wide, low, high, middle=0.0):
    """A straight piece that points at J6's axis, from r0 to r1; `middle` puts it off the line through the axis."""
    out, side = ([q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, 1, angle + more, 0))] for more in (0, 90))
    s = pf.Solid()
    s.add_slab(pf.add(on_mount(j6, (r0 + r1) / 2, angle, (low + high) / 2), side, middle), out, j6["axis"], r1 - r0, high - low, wide)
    return s


def finger(j6, angle, r0, r1, wide, low, high):
    """The same with a round end at r1."""
    s = spoke(j6, angle, r0, r1 - wide / 2, wide, low, high)
    s.add_cyl(on_mount(j6, r1 - wide / 2, angle, low), on_mount(j6, r1 - wide / 2, angle, high), wide)
    return s


def sector(j6, r0, r1, a0, a1, low, high):
    """A piece of a ring between two angles, less than half a turn apart."""
    s = pf.Solid()
    s.add_cyl(on_mount(j6, 0, 0, low), on_mount(j6, 0, 0, high), 2 * r1)
    s.cut_cyl(on_mount(j6, 0, 0, low - 1), on_mount(j6, 0, 0, high + 1), 2 * r0)
    for angle in (a0 - 90, a1 + 90):
        away = [q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, 1, angle, 0))]
        s.cut_slab(on_mount(j6, 100.0, angle, (low + high) / 2), away, j6["axis"], 200.0, high - low + 2, 400.0)
    return s


def curved_slot(solid, j6, r, wide, a0, a1, low, high):
    solid.cut_solid(sector(j6, r - wide / 2, r + wide / 2, a0, a1, low, high))
    for angle in (a0, a1):
        solid.cut_cyl(on_mount(j6, r, angle, low), on_mount(j6, r, angle, high), wide)


def pocket(solid, j6, angle, r0, r1, wide, low, high, corner):
    """A straight pocket that points at J6's axis, with round corners."""
    for more, less in ((0.0, 2 * corner), (corner, 0.0)):
        solid.cut_solid(spoke(j6, angle, r0 + more, r1 - more, wide - less, low, high))
    for r in (r0 + corner, r1 - corner):
        for side in (-1, 1):
            solid.cut_solid(_rod(j6, angle, r, side * (wide / 2 - corner), corner, low, high))


def _rod(j6, angle, r, off, radius, low, high):
    s = pf.Solid()
    s.add_cyl(*(pf.add(on_mount(j6, r, angle, z), [q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, 1, angle + 90, 0))], off) for z in (low, high)), 2 * radius)
    return s


def camera_ear(solid, j6, foot):
    """The wrist camera's place on the wall's rim: straight sides, round corners, and a curve on each side into the rim."""
    angle, out, wide = CAMERA_EAR
    a, thick, rim = j6["axis"], FLANGE - FLANGE_WALL, FLANGE_D / 2
    solid.add_solid(spoke(j6, angle, rim - 6, out - BLUNT, wide, FLANGE_WALL, FLANGE))
    solid.add_solid(spoke(j6, angle, rim - 6, out, wide - 2 * BLUNT, FLANGE_WALL, FLANGE))
    for side in (-1, 1):
        solid.add_solid(_rod(j6, angle, out - BLUNT, side * (wide / 2 - BLUNT), BLUNT, FLANGE_WALL, FLANGE))
    off = wide / 2 + MOUNT_ROOT
    turn, along = math.degrees(math.asin(off / (rim + MOUNT_ROOT))), math.sqrt((rim + MOUNT_ROOT) ** 2 - off ** 2)
    side = [q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, 1, angle + 90, 0))]
    curves = [on_mount(j6, rim + MOUNT_ROOT, angle + k * turn, FLANGE_WALL) for k in (-1, 1)]
    ends = [pf.add(on_mount(j6, along, angle, FLANGE_WALL), side, k * wide / 2) for k in (-1, 1)]
    web = pf.prism([foot, curves[0], ends[0], ends[1], curves[1]], a, thick)
    for middle in curves:
        web.cut_cyl(pf.add(middle, a, -1), pf.add(middle, a, thick + 1), 2 * MOUNT_ROOT)
    solid.add_solid(web)


def slot_edge(solid, j6, at, d, leg):
    """Bevel the floor of the camera wires' slot where a round opening of diameter d breaks into it; `at` is the opening's middle, on J6's output."""
    a, top = j6["axis"], FLANGE + 1
    low = FLANGE - CAMERA_SLOT_DEEP - leg
    tool, beyond = spoke(j6, CAMERA_EAR[0], 10.0, CAMERA_EAR[1], CAMERA_SLOT, low, top), pf.Solid()
    beyond.add_cyl(pf.add(at, a, low - 1), pf.add(at, a, top + 1), 200.0)
    beyond.cut_cone(pf.add(at, a, low - 1), d - 2, pf.add(at, a, top + 1), d + 2 * (top + 1 - low))
    tool.cut_solid(beyond)
    solid.cut_solid(tool)


def tool_flange(j6, p6):
    c, a = j6["output_face"], j6["axis"]
    top, s = FLANGE + 1, pf.Solid()
    s.add_cyl(c, pf.add(c, a, FLANGE), FLANGE_HUB)
    s.add_cyl(pf.add(c, a, FLANGE_WALL), pf.add(c, a, FLANGE), FLANGE_D)
    wall = pf.add(c, a, FLANGE_WALL)
    camera_ear(s, j6, wall)
    for angle in RESTS:
        pf.lobe(s, wall, a, FLANGE - FLANGE_WALL, FLANGE_D / 2, on_mount(j6, REST[0] - REST[1] / 2, angle, FLANGE_WALL), REST[1] / 2, MOUNT_ROOT)
    for angle in MOUNT_SPRINGS:
        s.add_cyl(on_mount(j6, MOUNT_AT, angle, SPRING_POST_END), on_mount(j6, MOUNT_AT, angle, FLANGE), SPRING_POST)
    carry(s, j6, p6["output"], FLANGE)
    # the middle, and the pockets round it
    s.cut_cyl(pf.add(c, a, MIDDLE_FLOOR), pf.add(c, a, top), MIDDLE)
    pf.bevel(s, pf.add(c, a, MIDDLE_FLOOR), a, CABLE_HOLE)
    for (r, angle), wide, floor in [((MIDDLE_EAR_AT, q), MIDDLE_EAR, MIDDLE_EAR_FLOOR) for q in MIDDLE_EARS] + [(EARTH_AT, EARTH_POCKET, EARTH_FLOOR)]:
        s.cut_solid(finger(j6, angle, 10.0, r + wide / 2, wide, floor, top))
    pocket(s, j6, SWITCH_AT, 5.0, *SWITCH_BAY, MIDDLE_FLOOR, top, SEAT_CORNER)
    s.cut_solid(spoke(j6, CAMERA_EAR[0], 10.0, CAMERA_EAR[1] + 2, CAMERA_SLOT, FLANGE - CAMERA_SLOT_DEEP, top))
    slot_edge(s, j6, c, MIDDLE, WIRE_EDGE)                  # the wires bend over it, down into the middle
    for angle in p6["output"]:                              # and lie across the recess of a screw
        slot_edge(s, j6, pf.around(c, a, WRIST_OUT / 2, angle), M3_HEAD_BORE, EDGE)
    # the tool's seats and the ways for its shoulder screws
    wide = (BALL + SEAT_PIN) * math.sin(math.radians(45)) + SEAT_PIN        # each ball touches its two pins at 45 degrees
    for angle in MOUNT_SEATS:
        pocket(s, j6, angle, *SEAT_POCKET, wide, FLANGE - SEAT_DEEP, top, SEAT_PIN_CORNER)
    for angle in MOUNT_STUDS:
        s.cut_cyl(on_mount(j6, MOUNT_AT, angle, 0), on_mount(j6, MOUNT_AT, angle, top), STUD_WAY)
        s.cut_cone(on_mount(j6, MOUNT_AT, angle, FLANGE - STUD_MOUTH), STUD_WAY, on_mount(j6, MOUNT_AT, angle, top), STUD_WAY + 2 * STUD_MOUTH + 2)
    pf.mounts(s, "tool flange")
    for angle in MOUNT_SPRINGS:
        s.cut_cyl(on_mount(j6, MOUNT_AT, angle, 0), on_mount(j6, MOUNT_AT, angle, top), M3_TAP)
    pf.zero_slot(s, j6, c[0] + FLANGE_WALL - 1, c[0] + top)     # J6's zero pin goes through wall and ring into bracket 2
    return s


def lock_ring(j6, turn=0.0):
    """`turn` = 0 locked, -MOUNT_TURN open."""
    seat = FLANGE + MOUNT_GAP - STUD_LONG           # where the shoulder screws' heads bear
    back = seat - RING_SEAT
    low, high, s = back - 1, back + RING + 1, pf.Solid()
    s.add_cyl(on_mount(j6, 0, 0, back), on_mount(j6, 0, 0, back + RING), RING_D)
    for angle in RING_LEVERS:
        pf.lobe(s, on_mount(j6, 0, 0, back), j6["axis"], RING, RING_D / 2, on_mount(j6, RING_LEVER[0] - RING_LEVER[1] / 2, angle + turn, back), RING_LEVER[1] / 2, MOUNT_ROOT)
    s.cut_cyl(on_mount(j6, 0, 0, low), on_mount(j6, 0, 0, high), RING_BORE)
    zero, angle = ZERO_AT["J6"]                     # the zero pin's way through the locked ring, open to its bore
    s.cut_solid(finger(j6, angle - 90 + turn, 20.0, zero + 2.5, 5.0, low, high))
    first, r, wide = RING_PRESSES
    curved_slot(s, j6, r - wide / 2, wide, first + turn, angle - 90 + turn, low, high)
    for angle in MOUNT_SPRINGS:
        air = math.degrees((SPRING_SLOT - SPRING_POST) / 2 / MOUNT_AT)
        curved_slot(s, j6, MOUNT_AT, SPRING_SLOT, angle - RING_PAST + air + turn, angle + MOUNT_TURN - 0.5 + turn, low, high)       # the ring stops at the posts both ways
    edge, ridge, foot = RING_WAY
    middle = (ridge + foot) / 2
    r, wide = (20.0 + 57.0) / 2, 37.0               # across: from inside the bore to past the lever ends, as a step at a lever's root would raise the stress
    for angle in MOUNT_STUDS:
        angle += turn
        curved_slot(s, j6, MOUNT_AT, RING_NECK, angle - 1, angle + MOUNT_TURN, low, high)            # a degree more than the ring turns: it never comes to the screws' necks
        s.cut_cyl(on_mount(j6, MOUNT_AT, angle + MOUNT_TURN, low), on_mount(j6, MOUNT_AT, angle + MOUNT_TURN, high), STUD_WAY)
        # on its back: the head's seat, the slope up to the ridge, the ramp down from there, and the thin place where the head comes in
        at = lambda way, frame: [q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, way, frame, 0))]
        side, out = at(1, angle + 90), at(1, angle)
        face = lambda t, z: pf.add(on_mount(j6, r, angle, z), side, t)
        s.cut_slab(face((edge - 5.2) / 2, seat - 2), side, j6["axis"], edge + 5.2, 4.0, wide)
        _facet(s, j6, face(edge, seat), face(ridge, back), out, wide)
        turned = angle + math.degrees(middle / MOUNT_AT)
        side, out = at(1, turned + 90), at(1, turned)
        face = lambda t, z: pf.add(on_mount(j6, r, turned, z), side, t - middle)
        _facet(s, j6, face(ridge, back), face(foot, back + RING_DROP), out, wide)
        s.cut_slab(face(foot + 5.6, back + RING_DROP - 2), side, j6["axis"], 11.2, 4.0, wide)
    return s


def _facet(solid, j6, a, b, across, wide):
    """Cut away what lies behind the flat strip from a to b, this wide along `across`."""
    along = [q - p for p, q in zip(a, b)]
    long = math.sqrt(sum(v * v for v in along))
    along = [v / long for v in along]
    down = pf._cross(along, across)
    if sum(p * q for p, q in zip(down, j6["axis"])) > 0:
        down = [-v for v in down]
    middle = [(p + q) / 2 for p, q in zip(a, b)]
    solid.cut_slab(pf.add(middle, down, 1.5), along, across, long, wide, 3.0)


def tool_plate(j6):
    a, back = j6["axis"], FLANGE + MOUNT_GAP
    foot, s = on_mount(j6, 0, 0, back), pf.Solid()
    low, top = back - 1, back + TOOL_PLATE + 1
    s.add_cyl(foot, pf.add(foot, a, TOOL_PLATE), TOOL_PLATE_D)
    for angle in MOUNT_STUDS + MOUNT_SEATS + [TOOL_EARTH, *TOOL_RESTS]:
        pf.lobe(s, foot, a, TOOL_PLATE, TOOL_PLATE_D / 2, on_mount(j6, MOUNT_AT, angle, back), TOOL_LOBE, TOOL_REST_ROOT if angle in TOOL_RESTS else MOUNT_ROOT)
    s.cut_cyl(on_mount(j6, 0, 0, low), on_mount(j6, 0, 0, back + PAD_BOARD_DEEP), PAD_BOARD)
    s.cut_cyl(on_mount(j6, 0, 0, low), on_mount(j6, 0, 0, top), ISO_CENTRE_D)
    for quarter in range(4):
        s.cut_cyl(on_mount(j6, ISO_CIRCLE / 2, ISO_AT + 90 * quarter, low), on_mount(j6, ISO_CIRCLE / 2, ISO_AT + 90 * quarter, top), ISO_M6_TAP)
    for angle in MOUNT_STUDS:
        s.cut_cyl(on_mount(j6, MOUNT_AT, angle, low), on_mount(j6, MOUNT_AT, angle, top), STUD_TAP)
    s.cut_cyl(on_mount(j6, MOUNT_AT, TOOL_EARTH, low), on_mount(j6, MOUNT_AT, TOOL_EARTH, top), M3_TAP)
    angle, wide, deep = TOOL_WIRES
    s.cut_solid(spoke(j6, angle, 12.0, MOUNT_AT + 14, wide, low, back + deep))
    r, seats = TOOL_MOTOR
    for angle, deep in seats.items():
        s.cut_solid(spoke(j6, angle, 10.0, r, M3_HEAD_BORE, low, back + deep))
        s.cut_cyl(on_mount(j6, r, angle, low), on_mount(j6, r, angle, back + deep), M3_HEAD_BORE)
        s.cut_cyl(on_mount(j6, r, angle, low), on_mount(j6, r, angle, top), M3_HOLE)
    tip = ball_centre() + BALL / 2 * math.sqrt(2)           # where the 90 degree bottom would end
    for angle in MOUNT_SEATS:
        r, wide, deep = PIN_ROOM
        pocket(s, j6, angle, r, MOUNT_AT + 14, wide, low, back + deep, SEAT_CORNER)
        at = lambda z: on_mount(j6, MOUNT_AT, angle, z)
        s.cut_cyl(at(low), at(tip - BALL_HOLE / 2), BALL_HOLE)
        s.cut_cone(at(tip - BALL_HOLE / 2), BALL_HOLE, at(tip - BALL_CONE_END / 2), BALL_CONE_END)
        s.cut_cyl(at(low), at(top), BALL_CONE_END)
    return s


def ball_centre():
    """How high the seated balls' middles are over J6's output."""
    return FLANGE - SEAT_DEEP + SEAT_PIN / 2 + (BALL + SEAT_PIN) / 2 * math.cos(math.radians(45))


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j4, j5, j6 = (joints[n] for n in JOINTS)
    p4, p5, p6 = (pf.phu_patterns(placed[n], joints[n], WRIST_OUT, WRIST_RING, 8, 8) for n in JOINTS)
    pf.draw({
        "wrist bracket 1": bracket_1(j4, p4, j5, p5),
        "wrist bracket 2": bracket_2(j5, p5, j6, p6),
        "tool flange": tool_flange(j6, p6),
        "lock ring": lock_ring(j6),
        "tool plate": tool_plate(j6),
    })


def report():
    pf.report(PARTS, JOINTS)
    # how far the wrist pitches before bracket 2 or the tool flange meets what J5 hangs from
    pf.swing(["wrist bracket 2", "tool flange", "lock ring"], pf.joints()["J5"], [105, 110, 114, 116, -110, -114, -116],
             ["wrist bracket 1", "forearm end wall"])


def export():
    pf.export(PARTS, HERE)
