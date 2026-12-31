"""The wrist's parts and the quick mount for tools, drawn around EYOU's real joint models.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes each part's STEP file beside its script.

The parts (docs/mechanics.md):
  wrist bracket 1  an L on J4's output; its second leg holds J5
  wrist bracket 2  an angle on J5's output; its round head holds J6, which lies over the floor
  tool flange      the arm's half of the quick mount: a hub on J6's output with a wall in front, which has the seats for a tool's balls
  lock ring        behind that wall: turned, it runs up on the three pads and draws a tool's three shoulder screws back. Drawn shut, as far as it turns as a rule
  lock pad         POM, three alike in the wall's back. A frame of its own
  switch bridge    printed: it carries the switch that feels the ring
  tool plate       the tool's half, one on every tool. Drawn where it is with a tool on

J4 is held by the forearm's end wall (CAD/forearm/forearm_fusion.py).

How a joint is held and what bolts onto it (the same on all three wrist joints):
  held:    its Ø70 ring sits POCKET deep in a Ø70 pocket and against a wall SEAT thick; eight
           M3 screws go through the wall into the ring; the output stage passes through a bore
  carries: the next part sits flat on the output, centred by a turned plug through both bores while it is
           screwed on, and clamped by eight M3 screws whose heads are sunk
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


def pocket(solid, j6, angle, r0, r1, wide, low, high, corner, middle=0.0):
    """A straight pocket that points at J6's axis, with round corners; `middle` puts it off the line through the axis."""
    for more, less in ((0.0, 2 * corner), (corner, 0.0)):
        solid.cut_solid(spoke(j6, angle, r0 + more, r1 - more, wide - less, low, high, middle))
    for r in (r0 + corner, r1 - corner):
        for side in (-1, 1):
            solid.cut_solid(_rod(j6, angle, r, middle + side * (wide / 2 - corner), corner, low, high))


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


def beside_switch(j6, out, side, high):
    """A place in the frame of the lock's switch: outwards along its angle, to the side, and over J6's output."""
    return pf.add(on_mount(j6, out, SWITCH_AT, high), [q - p for p, q in zip(on_mount(j6, 0, 0, 0), on_mount(j6, 1, SWITCH_AT + 90, 0))], side)


def bridge_outline(j6, slides, more, low, high):
    """The bridge's outer shape, moved outwards and inwards by `slides` and larger by `more` all round: straight sides round four corners."""
    turn, r = math.radians(BRIDGE_SCREW[1] - SWITCH_AT), BRIDGE_ROUND + more
    x, y = BRIDGE_SCREW[0] * math.cos(turn), BRIDGE_SCREW[0] * math.sin(turn)
    far = x + BRIDGE_SLIDE
    corners = [(12.0 - slides, y), (far + slides, y), (far + slides, 0.0), (12.0 - slides, 0.0)]
    s, k = pf.Solid(), len(corners)
    outline = []
    for i, p in enumerate(corners):
        s.add_cyl(beside_switch(j6, *p, low), beside_switch(j6, *p, high), 2 * r)
        q = corners[(i + 1) % k]
        long = math.dist(p, q)
        off = ((q[1] - p[1]) / long * r, (p[0] - q[0]) / long * r)
        outline += [(p[0] + off[0], p[1] + off[1]), (q[0] + off[0], q[1] + off[1])]
    s.add_solid(pf.prism([beside_switch(j6, *p, low) for p in outline], j6["axis"], high - low))
    return s, (x, y)


def switch_bridge(j6):
    low, high = BRIDGE_AT, BRIDGE_AT + BRIDGE
    s, (x, y) = bridge_outline(j6, 0.0, 0.0, low, high)
    (end, r), half, side, mill = BRIDGE_TONGUE, (SWITCH_BAY[1] - BRIDGE_PLAY) / 2, x + BRIDGE_SLIDE + BRIDGE_ROUND, 2.0
    at = lambda *p: beside_switch(j6, *p)
    block = lambda x0, x1, y0, y1, z=low: pf.prism([at(x0, y0, z), at(x1, y0, z), at(x1, y1, z), at(x0, y1, z)], j6["axis"], high + 1 - z if z > low else BRIDGE)
    s.add_solid(block(12.0, end - r, -half, half))                                             # the tongue, between the bay's walls
    s.add_solid(block(12.0, end, r - half, half - r))
    for k in (-1, 1):
        s.add_cyl(at(end - r, k * (half - r), low), at(end - r, k * (half - r), high), 2 * r)
    corner = block(side - 1, side + mill, -half - mill, 1 - half)
    corner.cut_cyl(at(side + mill, -half - mill, low - 1), at(side + mill, -half - mill, high + 1), 2 * mill)
    s.add_solid(corner)
    s.cut_cyl(on_mount(j6, 0, 0, low - 1), on_mount(j6, 0, 0, high + 1), 2 * BRIDGE_INNER)
    ends = [(x + k * BRIDGE_SLIDE, y) for k in (-1, 1)]
    for p in ends:
        s.cut_cyl(at(*p, low - 1), at(*p, high + 1), M3_HOLE)
    slot = [M3_HOLE / 2 * k for k in (-1, 1)]
    s.cut_solid(pf.prism([at(ends[a][0], y + slot[b], low - 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], j6["axis"], BRIDGE + 2))
    s.cut_solid(block(0.0, 40.0, y - 10.0, y + M3_HEAD_BORE / 2, low + BRIDGE_HEAD))         # lower where its M3's head slides
    for p in SWITCH_HOLES:                                  # the switch's own screws cut their thread here, hang down into its case and hold it where it is
        s.cut_cyl(at(*p, low - 1), at(*p, high + 1), M2_PLASTIC)
    return s


def tool_flange(j6, p6):
    c, a = j6["output_face"], j6["axis"]
    top, s = FLANGE + 1, pf.Solid()
    s.add_cyl(c, pf.add(c, a, FLANGE), FLANGE_HUB)
    s.add_cyl(pf.add(c, a, FLANGE_WALL), pf.add(c, a, FLANGE), FLANGE_D)
    wall = pf.add(c, a, FLANGE_WALL)
    camera_ear(s, j6, wall)
    for angle in RESTS:
        pf.lobe(s, wall, a, FLANGE - FLANGE_WALL, FLANGE_D / 2, on_mount(j6, REST[0] - REST[1] / 2, angle, FLANGE_WALL), REST[1] / 2, MOUNT_ROOT)
        tip = pf.Solid()
        tip.add_cyl(on_mount(j6, REST[0], angle, FLANGE_WALL - 1), on_mount(j6, REST[0], angle, top), 2 * REST[1])
        tip.cut_cyl(on_mount(j6, 0, 0, FLANGE_WALL - 2), on_mount(j6, 0, 0, top + 1), 2 * REST_END)
        s.cut_solid(tip)
    ring_stop(s, j6)
    carry(s, j6, p6["output"], FLANGE)
    # the middle, and the pockets round it
    s.cut_cyl(pf.add(c, a, MIDDLE_FLOOR), pf.add(c, a, top), MIDDLE)
    pf.bevel(s, pf.add(c, a, MIDDLE_FLOOR), a, CABLE_HOLE)
    for (r, angle), wide, floor in [((MIDDLE_EAR_AT, q), MIDDLE_EAR, MIDDLE_EAR_FLOOR) for q in MIDDLE_EARS] + [(EARTH_AT, EARTH_POCKET, EARTH_FLOOR)]:
        s.cut_solid(finger(j6, angle, 10.0, r + wide / 2, wide, floor, top))
    pocket(s, j6, SWITCH_AT, 5.0, *SWITCH_BAY, SWITCH_FLOOR, top, SEAT_CORNER)
    for angle in p6["output"]:                              # its side just touches the recess of a screw: that runs out into it, or the wall between them would end in two feather edges
        at = [q - p for p, q in zip(c, pf.around(c, a, WRIST_OUT / 2, angle))]
        out, side = (sum(v * (q - p) for v, p, q in zip(at, on_mount(j6, 0, 0, 0), on_mount(j6, 1, SWITCH_AT + k, 0))) for k in (0, 90))
        if out > 0 and 0 < abs(side) - SWITCH_BAY[1] / 2 < M3_HEAD_BORE / 2:
            corners = [(out + i * M3_HEAD_BORE / 2, side if j else math.copysign(SWITCH_BAY[1] / 2 - 1, side)) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
            s.cut_solid(pf.prism([beside_switch(j6, *p, M3_UNDER_HEAD) for p in corners], a, top - M3_UNDER_HEAD))
    s.cut_solid(bridge_outline(j6, BRIDGE_SLIDE, BRIDGE_AIR, BRIDGE_AT, top)[0])         # the bridge's shelf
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
    for angle in MOUNT_PADS:                                # in its back, for the pads that the ring's ramps run up on
        wide, long, corner = PAD_POCKET
        pocket(s, j6, angle, PAD_AT - long / 2, PAD_AT + long / 2, wide, FLANGE_WALL - 1, FLANGE_WALL + PAD_DEEP, corner)
    pf.mounts(s, "tool flange")
    pf.zero_slot(s, j6, c[0] + FLANGE_WALL - 1, c[0] + top)     # J6's zero pin goes through wall and ring into bracket 2
    return s


def ring_stop(solid, j6):
    """What stops the open ring: the last of the RESTS, filled up to a flat side that lies along a lever's neck, and going on behind the wall."""
    neck = RING_LEVERS[0] - MOUNT_TURN                      # a lever's angle with the ring open
    middle = -(RING_LEVER[1] + REST[1]) / 2                 # beside that line, and the rest's own middle lies on this one too
    turn = math.degrees(math.asin(-middle / (REST[0] - REST[1] / 2)))
    if abs((neck - turn - RESTS[2] + 180) % 360 - 180) > 0.05:
        raise ValueError(f"dims.RESTS: the third has to stand at {(neck - turn) % 360:.1f} degrees, or its side does not lie along the open ring's lever")
    tip = pf.Solid()
    tip.add_solid(spoke(j6, neck, (REST[0] - REST[1] / 2) * math.cos(math.radians(turn)), REST[0], REST[1], FLANGE_WALL, FLANGE, middle))
    tip.add_solid(spoke(j6, neck, RING_STOP[0], REST[0], RING_STOP[2], RING_STOP[1], FLANGE_WALL + 1, -(RING_LEVER[1] + RING_STOP[2]) / 2))
    r, rim, side = RING_STOP_ROOT, FLANGE_D / 2, RING_LEVER[1] / 2                 # a curve from that side into the wall's rim
    long = math.sqrt((rim + r) ** 2 - (side - r) ** 2)
    at = lambda u, v: on_mount(j6, math.hypot(u, v), neck + math.degrees(math.atan2(v, u)), FLANGE_WALL)
    root = pf.prism([at(u, v) for u, v in ((long, -side - 1), (long, -side), (long, r - side), (long * rim / (rim + r), (r - side) * rim / (rim + r)), (rim - 4, (r - side) * rim / (rim + r)), (rim - 4, -side - 1))],
                    j6["axis"], FLANGE - FLANGE_WALL)
    solid.add_solid(root)
    low, high, turn = FLANGE_WALL - 1, FLANGE + 1, math.degrees(math.atan2(r - side, long))
    free = sector(j6, rim, REST[0] + 5, neck + turn, neck + 8, low, high)       # beside that side nothing of the rest's own curve stays
    free.add_cyl(on_mount(j6, rim + r, neck + turn, low), on_mount(j6, rim + r, neck + turn, high), 2 * r)
    free.add_solid(pf.prism([pf.add(at(u, v), j6["axis"], -1) for u, v in ((long, r - side), (long, -side), (2 * long, -side), (2 * long, 2 * (r - side)))], j6["axis"], high - low))
    under = pf.Solid()                                      # what goes on behind the wall is cut to that side already
    under.add_cyl(on_mount(j6, 0, 0, FLANGE_WALL), on_mount(j6, 0, 0, high), 2 * REST[0] + 20)
    free.keep_inside(under)
    solid.cut_solid(free)
    round_ = pf.Solid()
    round_.add_cyl(on_mount(j6, 0, 0, 0), on_mount(j6, 0, 0, FLANGE), 2 * REST_END)
    tip.keep_inside(round_)
    solid.add_solid(tip)


def flank(j6, r0, r1, a0, a1, at, high, above):
    """What lies up to `above` in front of a screw thread's flank, between two distances and two angles less than half a turn apart: the flank is `high` over J6's output at the angle
    `at`, and falls by RAMP_RISE for each degree towards larger angles."""
    s = pf.Solid()
    s.add_flank(lambda r, a: on_mount(j6, r, a, high - RAMP_RISE * (a - at)), (r0, r1), (a0, a1), pf.add([0, 0, 0], j6["axis"], above))
    return s


def ramp_groove(j6, angle, back):
    """The way of one pad in the ring's front, whose back is at `back`: `angle` is the pad's with the ring open."""
    r0, r1, deep = RAMP_GROOVE
    top, a0, a1 = back + RING, angle - RAMP_ENDS - 2, angle + RAMP_BEYOND
    low, high, c = top - deep, top + 1, RAMP_CORNER
    near, far = r0 + c, r1 - c                              # as round as its cutter at its end, whose side is straight between the two corners
    s = sector(j6, r0, r1, a0, a1 - math.degrees(math.asin(c / near)), low, high)
    s.add_solid(sector(j6, near, r1, a0, a1 - math.degrees(math.asin(c / far)), low, high))
    ends = [math.sqrt(r * r - c * c) for r in (near, far)]
    for r in ends:
        s.add_solid(_rod(j6, a1, r, -c, c, low, high))
    s.add_solid(spoke(j6, a1, *ends, 2 * c, low, high, -c))
    s.keep_inside(flank(j6, r0 - 5, r1 + 5, a0 - 1, a1 + 8, angle - RAMP_ENDS, top, 10.0))
    return s


def lock_ring(j6, turn=0.0):
    """`turn` = 0 shut, as far as the lock turns as a rule; -MOUNT_TURN open."""
    back, turn = RING_BACK, turn + MOUNT_TURN               # its angles in dims.py are counted with the ring open
    top = back + RING
    low, high, s = back - 1, top + 1, pf.Solid()
    s.add_cyl(on_mount(j6, 0, 0, back), on_mount(j6, 0, 0, top), RING_D)
    for angle in RING_LEVERS:
        pf.lobe(s, on_mount(j6, 0, 0, back), j6["axis"], RING, RING_D / 2, on_mount(j6, RING_LEVER[0] - RING_LEVER[1] / 2, angle + turn - MOUNT_TURN, back), RING_LEVER[1] / 2, RING_ROOT)
    s.cut_cyl(on_mount(j6, 0, 0, low), on_mount(j6, 0, 0, high), RING_BORE)
    for angle in MOUNT_STUDS:                               # the way of each head, and the slot of its neck, which goes on until the lock is shut
        s.cut_cyl(on_mount(j6, MOUNT_AT, angle + turn, low), on_mount(j6, MOUNT_AT, angle + turn, high), STUD_WAY)
        curved_slot(s, j6, MOUNT_AT, RING_NECK, angle - RING_NECK_TURN + turn, angle + turn, low, high)
    for angle in MOUNT_PADS:
        s.cut_solid(ramp_groove(j6, angle + turn, back))
        wide, deep = RING_MAGNET
        s.cut_cyl(on_mount(j6, PAD_SCREW_AT, angle + turn, top - RAMP_GROOVE[2] - deep), on_mount(j6, PAD_SCREW_AT, angle + turn, high), wide)
    s.cut_solid(switch_bay(j6, turn, low, high))
    angle, wide, out = RING_PIN
    s.cut_solid(finger(j6, angle + turn, 20.0, out, wide, low, high))
    s.cut_solid(climb(j6, RING_BAY[0], angle + turn, RING_PIN_FLANK + turn, low, high))
    return s


def switch_bay(j6, turn, low, high):
    """Where the switch's lever comes out of the ring's bore, and the straight flank that presses it in as the ring shuts. Its two corners are as round as the cutter."""
    out, a1, a0, end = RING_BAY
    c, far = RING_BAY_CORNER, out - RING_BAY_CORNER
    spot = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    (ax, ay), (bx, by) = spot(out, a0), spot(RING_BORE / 2, end)
    long = math.hypot(ax - bx, ay - by)
    nx, ny = (ay - by) / long, (bx - ax) / long             # square to the flank, towards the axis
    if nx * ax + ny * ay > 0:
        nx, ny = -nx, -ny
    level = nx * ax + ny * ay + c                           # the corner's middle lies on this line, and `far` from the axis
    along = math.sqrt(far ** 2 - level ** 2)
    x, y = max(((nx * level - s * ny * along, ny * level + s * nx * along) for s in (1, -1)), key=lambda p: (p[0] - bx) * (ax - bx) + (p[1] - by) * (ay - by))
    middle = math.degrees(math.atan2(y, x))
    s = sector(j6, 20.0, out, middle + turn, a1 + turn - math.degrees(math.asin(c / far)), low, high)
    for r, a in ((far, middle), (far, a1 - math.degrees(math.asin(c / far)))):
        s.add_cyl(on_mount(j6, r, a + turn, low), on_mount(j6, r, a + turn, high), 2 * c)
    s.add_solid(spoke(j6, a1 + turn, 20.0, math.sqrt(far ** 2 - c ** 2), c, low, high, -c / 2))
    to = [(x, y), (x - c * nx, y - c * ny), (bx, by), spot(20.0, end), spot(20.0, middle)]
    s.add_solid(pf.prism([on_mount(j6, math.hypot(*p), math.degrees(math.atan2(p[1], p[0])) + turn, low) for p in to], j6["axis"], high - low))
    return s


def climb(j6, out, a0, a1, low, high):
    """A straight flank in the ring's bore, from `out` at one angle to the bore at another."""
    a, b = on_mount(j6, out, a0, low), on_mount(j6, RING_BORE / 2, a1, low)
    return pf.prism([a, b, on_mount(j6, 20.0, a1, low), on_mount(j6, 20.0, a0, low)], j6["axis"], high - low)


def lock_pad(j6=None):
    """One of the three pads, in a frame of its own (arm/bought.toml, "lock pad 1"): x outwards, z towards the tool, 0 on J6's axis in the tool face. Its face is the ramps' own flank."""
    wide, long, corner = PAD
    floor, out = FLANGE_WALL + PAD_DEEP - FLANGE - MOUNT_GAP, FLANGE_WALL - PAD_OUT - FLANGE - MOUNT_GAP          # what lies in its pocket, and the middle of its face
    s = pf.rounded([PAD_AT - long / 2, -wide / 2, out - 2], [PAD_AT + long / 2, wide / 2, floor], 2, corner)
    behind = pf.Solid()                                     # it stands out more on the side of larger angles
    behind.add_flank(lambda r, a: [r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), out - RAMP_RISE * a], (PAD_AT - 8, PAD_AT + 8), (-12, 12), [0, 0, -8.0])
    s.cut_solid(behind)
    s.cut_cyl([PAD_SCREW_AT, 0, out - 4], [PAD_SCREW_AT, 0, floor + 1], PAD_HOLE)
    s.cut_cyl([PAD_SCREW_AT, 0, out - 4], [PAD_SCREW_AT, 0, out + PAD_SINK + PAD_HEAD[1]], PAD_HEAD[0])
    return s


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
    for x, y in [(i * TOOL_FRONT[0], j * TOOL_FRONT[1]) for i in (1, -1) for j in (1, -1)]:
        r, angle = math.hypot(x, y), math.degrees(math.atan2(y, x))
        s.cut_cyl(on_mount(j6, r, angle, low), on_mount(j6, r, angle, top), M3_TAP)
    tip = ball_centre() + BALL / 2 * math.sqrt(2)           # where the 90 degree bottom would end
    for angle in MOUNT_SEATS:
        r, wide, deep = PIN_ROOM
        pocket(s, j6, angle, r, MOUNT_AT + 14, wide, low, back + deep, SEAT_CORNER)
        for quarter in range(4):                            # on round a bought tool's thread that stands too near for a wall between them
            aside = (ISO_AT + 90 * quarter - angle + 180) % 360 - 180
            if abs(aside) < 30:
                out, off = (ISO_CIRCLE / 2 * f(math.radians(aside)) for f in (math.cos, math.sin))
                near, far = abs(off) - 3 - ISO_AIR, max(abs(off) + 3 + ISO_AIR, wide / 2)
                pocket(s, j6, angle, out - 3 - ISO_AIR, MOUNT_AT + 14, far - near, low, back + deep, SEAT_CORNER, math.copysign((far + near) / 2, off))
        at = lambda z: on_mount(j6, MOUNT_AT, angle, z)
        s.cut_cyl(at(low), at(tip - BALL_HOLE / 2), BALL_HOLE)
        s.cut_cone(at(tip - BALL_HOLE / 2), BALL_HOLE, at(tip - BALL_CONE_END / 2), BALL_CONE_END)
    return s


def ball_centre():
    """How high the seated balls' middles are over J6's output."""
    return FLANGE - SEAT_DEEP + SEAT_PIN / 2 + (BALL + SEAT_PIN) / 2 * math.cos(math.radians(45))
