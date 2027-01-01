"""The gripper: two jaws that slide apart on two short rails side by side, driven by a motor through a printed gear between their racks.

python CAD/gripper/try_gripper.py draws them, checks them and writes the STEP files.

Frame, in mm: the tool face is z = 0 and the jaws reach out along z; they open along y; x points to the wrist camera. The two jaws
are the same part, one turned by 180 degrees about z. `s` is how far each jaw stands from closed: 0 to 43, so the opening is 0 to 86.

Printed, three different parts, four pieces:
  body      on the motor's front, over the pinion. Carries both rails, the posts that the springs push against, the jaws' end stops, the gripper's
            two boards and a hold for the wires beside each. Printed with the rails' face on the bed, no support
  pinion    on the motor's output
  jaw       two alike: finger, plate on the carriage, rack and the lug its spring pushes on in one piece. Printed lying on the lug's outer face, its layers
            square to x, so that finger and plate bend along the layers. Support under rack and finger, from the bed
Bought: motor, two rails with a carriage each, two springs, a rod in each, screws M3 x 6, 10 and 20, threaded inserts, a strip of rubber. The boards are electronics'.

Why it is like this: "The gripper" in docs/mechanics.md. How it goes together: arm/order.toml.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

# ---------------------------------------------------------------- bought things, from their makers' drawings
TOOL_PLATE = dims.TOOL_PLATE        # the arm's tool plate, whose front the motor stands on
MOTOR_D, MOTOR_LONG, OUTPUT_D, OUTPUT_LONG = 57.0, 45.14, 35.0, 1.0         # Damiao DM-J4310-2EC, drawing and model of 2026-11-30
MOTOR_BACK, MOTOR_FRONT, OUTPUT_SCREWS = 19.0, 25.0, 13.5       # radii of its M3 threads: 4 deep in the back, 5 in the front, 5 in the output
MOTOR_SEAT = min(dims.TOOL_MOTOR[1].values())       # where the heads of the four in its back lie in the tool plate: 3.2 of an M3 x 6 is in the motor
FRONT_SCREWS = [60.0, 120.0, 240.0, 300.0]          # the four of the six in front that lie between the racks
MOTOR_PLUG = 180.0                  # the way its plug points: away from the camera, beside the slot for the tool plate's wires. A second, unused, is across.
                                    # The threads in front lie at 60 degrees' steps from it
RAIL_W, RAIL_H, RAIL_LONG = 9.0, 6.5, 90.0          # MGN9, holes every 20 mm, one in its middle; HIWIN's sheet
BLOCK_W, BLOCK_LONG, BLOCK_H, BLOCK_GAP = 20.0, 39.9, 10.0, 2.0         # MGN9H: its top stands 10 over the rail's foot
BLOCK_SCREWS = (7.5, 8.0)           # four M3, 3 deep, this far from its middle: across, along
SPRING_D, SPRING_WIRE, SPRING_FREE, SPRING_COILS = 11.0, 1.0, 81.5, 20.5     # Gutekunst VD-155, stainless, its ends ground flat; its maker's sheet
SPRING_RATE, SPRING_LEAST = 0.473, 25.13            # N/mm; how short it may be pressed
ROD_D, ROD_LONG = 8.0, 80.0         # the rod in it, which keeps it straight: a round post of aluminium, M3 in both ends, 6 deep. The spring's maker allows 8.5
PAD = 1.5                           # rubber on each finger

# ---------------------------------------------------------------- heights
FRONT = TOOL_PLATE + MOTOR_LONG     # the motor's front face, on which the body stands
OUTPUT = FRONT + OUTPUT_LONG
GEAR_HIGH, GEAR_UNDER_HEAD, GEAR_BORE = 9.6, 5.4, 14.0
ROOF = 1.8                          # the body over the pinion. It keeps its two halves together until the rails are on
TOP = FRONT + 12.8                  # the body's front, on which the rails lie: 0.4 between pinion and roof
BLOCK_TOP = TOP + BLOCK_H
UNDER_HEAD, HEAD_DEEP = 7.4, 3.2    # the jaw's plate: an M3 x 10 has 2.6 in the carriage's 3 deep thread, and its head is sunk
FOOT = BLOCK_TOP + UNDER_HEAD + HEAD_DEEP           # from here on there is nothing but the two fingers
AIR = 0.8                           # each finger passes so far over the other jaw's plate: at 50 N it bends by 0.2 towards it, and a print is off by 0.1 or so
TIP = FOOT + 50.0

# ---------------------------------------------------------------- gear: module 2, 20 degrees, shifted by half a module so that its teeth are thick at the root
MODULE, TEETH, SHIFT, PRESSURE = 2.0, 18, 0.5, math.radians(20)
PITCH_R = MODULE * TEETH / 2        # the jaws move 18 mm for each radian
GEAR_TIP, GEAR_ROOT = PITCH_R + (1 + SHIFT) * MODULE, PITCH_R - (1.25 - SHIFT) * MODULE
STEP = math.pi * MODULE
RACK_X = PITCH_R + SHIFT * MODULE + 0.35    # the racks' middle line; the 0.35 gives printed teeth 0.25 of play. The springs push them one way, so it is not felt
RACK_TIP, RACK_ROOT = RACK_X - MODULE, RACK_X + 1.3 * MODULE
RACK_LOW, RACK_HIGH = FRONT + 1.4, FRONT + 10.4
RACK_TEETH = range(-8, 1)           # these cover the whole travel

# ---------------------------------------------------------------- printed parts
STROKE = 43.0
RAIL_X = 10.5                       # the rails' middles, one on each side: 1 mm between the two carriages
RAIL_SCREWS = [40.0, -40.0]         # the rail's outer holes: over the pinion there is nothing to screw into
SHRINKS = 1.005                     # their threaded inserts are drawn so much farther apart, as the print shrinks when it cools
MOUTH = 0.5                         # bevel at a hole that begins on the bed beside a rail
ROUND = 0.8                         # every upright edge outside
HALF = 16.5                         # half the body's width: 0.85 from the racks' tips
END = 47.0                          # half its length
ROOM = 21.6                         # round the pinion
STOP = (3.0, 43.5)                  # an M3 x 20 up through the body beside the rail: the carriage meets it 0.5 after fully open
JAW_MID = -STROKE / 2               # the carriage's middle, behind the gripping face: so it stands as far over one end of the rail as over the other
JAW_REAR, JAW_FRONT = JAW_MID - BLOCK_LONG / 2, 15.9
SIDE_FRONT = 12.0                   # the side wall's front leans back to here: behind the finger
JAW_IN = RAIL_X - BLOCK_W / 2 + 0.05                # the plate's inner face
BED = RACK_ROOT + 5.0               # the jaw's outer face, on which it is printed
SIDE = 4.0                          # so far over the carriage its side wall reaches; from there the plate slopes in at 45 degrees: the camera looks over it
RACK_END = -49.8                    # the rack's rear end, jaw closed: as far out as the rack reaches
FINGER_WIDE = 22.0
FINGER_IN = BED - 38.0              # the finger's side away from the camera. All of the jaw's levels are whole layers from its bed
FINGER_BACK, TIP_BACK = 14.0, 7.0   # its back at the plate and at the tip, from the gripping face
ROOT_R = 5.0                        # the round in the corner between finger and plate: the jaw's highest stress
SPRING_X, SPRING_Z = BED + 6.25, 60.0               # a spring lies outside the rack, and no nearer to the bench: that costs grips between things that stand close
SEAT, LUG = END - 7.8, -29.8        # between the post on the body and the lug on the jaw it has 69 mm with the jaws closed, 26 fully open
SPRING_PUSH = (SPRING_RATE * (SPRING_FREE - SEAT + LUG), SPRING_RATE)       # N on each jaw closed, and N/mm more as it opens: 5.9, 11.5 on the powder cup's handle, 26.2 open
POST = (BED + 0.8, BED + 12.8)      # the post, outside the rack; the rack runs between it and the body. An M3 x 10 through it holds the rod
LUG_Z = (53.0, 67.0)                # the lug reaches as far out as the post: that is the face on which the jaw is printed
BORE = ROD_D + 1.4                  # the lug's hole, in which the rod slides
CORNER = 1.4                        # off the rack's front end
BAR = (46.54, TOP - 12.0)           # what joins the post to the body, under the rack: printed as a bridge of 11 mm
BOARD = (48.0, 26.0, 1.6, 5.0, 3.0)         # the gripper's board (Hardware/boards/gripper-board): wide, high, thick, its parts in front, and how far it stands off the tongue
BOARD_LOW = 19.0                    # its lower edge, beside the motor. The holder's plate is out of the way from 13 on
TONGUE = (MOTOR_D / 2 + 1.0, MOTOR_D / 2 + 3.8)     # the body's tongue that holds it, from the axis: 1 mm off the motor, 2.8 thick where it is thinnest
TONGUE_END = TOP - 46.0
BOARD_SCREWS = [(13.5, 32.5), (-13.5, 32.5)]        # M3 x 10 into two ribs that keep the board's back free: x, z
# The supply's board: it makes the motor's 24 V from the mount's 48. It hangs on a second tongue across from the first, as high, its screws beside the converter
SUPPLY = (-38.0, 20.0, 1.6)         # from and to along x, and its thickness; its wires leave at the end beside the motor's plug
CONVERTER = (25.4, 10.2)            # Traco THN 30-4815WI, its maker's sheet of 2026-10-08: square, and so high over the board
SUPPLY_SCREWS = [(16.5, 32.5), (-16.5, 32.5)]
RIB = 3.3                           # half a rib's width there: four walls round the screw. So this tongue is a little wider than the body, and spreads at 45 degrees
CLEAR, TAP, HEAD, INSERT, INSERT_DEEP = 3.4, 2.8, 6.0, 4.7, 5.0       # M3: free, cut straight into plastic, its head, a heat-set insert
LAYER = 0.2
# A hold for the wires on each tongue, on the motor's plug side: a cable tie goes in through the hole and comes out at the tongue's end, and the wires lie outside between the two
HOLD_X, HOLD_Y = 28.8, (12.6, 24.5)                 # its face, and from where to where it is flat
HOLD_TIE, HOLD_WEB = (17.6, 3.0, 27.4, 4.0), 3.0    # the tie's hole: its middle along y, wide, from here up, high; and the plastic the tie lies round. A new tie has to find the hole with the
                                    # motor there: from beside the motor a slope of 45 degrees leads its end out, and stands so far off the motor, or the tie would run on behind it:
HOLD_AIR = 0.5


def polar(r, angle, z):
    a = math.radians(angle)
    return [r * math.cos(a), r * math.sin(a), z]


def side(points, x0, x1):
    """A straight block over a convex outline in the y-z plane."""
    return pf.prism([[x0, y, z] for y, z in points], [1.0, 0.0, 0.0], x1 - x0)


def insert(solid, x, y, z, deep):
    """A seat for a heat-set insert, open at z, and below it the way for the screw's end."""
    solid.cut_cyl([x, y, z + 1], [x, y, z - INSERT_DEEP], INSERT)
    solid.cut_cyl([x, y, z], [x, y, z - deep], CLEAR)


def body():
    s = pf.Solid()
    s.add_box([-HALF, -END, FRONT], [HALF, END, TOP])
    s.cut_cyl([0, 0, FRONT - 1], [0, 0, TOP - ROOF], 2 * ROOM)
    tongue(s, -1, BOARD_SCREWS, HALF, 6.0)
    tongue(s, 1, SUPPLY_SCREWS, SUPPLY_SCREWS[0][0] + RIB, 2 * RIB)
    for k in (1, -1):
        wire_hold(s, k)
    for k in (1, -1):
        spring_post(s, k)
        x, y = k * STOP[0], k * STOP[1]
        s.cut_cyl([x, y, FRONT - 1], [x, y, TOP + 1], TAP)
        pf.bevel(s, [x, y, TOP], [0.0, 0.0, 1.0], TAP, MOUTH)
        for y in RAIL_SCREWS:
            insert(s, k * RAIL_X, y * SHRINKS, TOP, 8.0)
            pf.bevel(s, [k * RAIL_X, y * SHRINKS, TOP], [0.0, 0.0, 1.0], INSERT, MOUTH)
    for angle in FRONT_SCREWS:              # their heads' way down is open on the pinion's side
        at, seat = polar(MOTOR_FRONT, angle, TOP + 1), FRONT + GEAR_UNDER_HEAD
        s.cut_cyl(at, [*at[:2], seat], HEAD)
        s.cut_slab(polar(MOTOR_FRONT - 2.5, angle, (seat + TOP - ROOF) / 2), polar(1.0, angle, 0.0), polar(1.0, angle + 90, 0.0), 3.0, 4.0, TOP - ROOF - seat)
        bridged(s, at, seat)
    for k in (1, -1):
        for y, z in ((-END, (FRONT + TOP) / 2), (END, (BAR[1] + TOP) / 2)):         # at the second one the bar of a post leaves
            pf.round_edge(s, [k * HALF, k * y, z], [-k, 0, 0], [0, -k * math.copysign(1, y), 0], 2.0, 2 * (TOP - z))
        bed_edge(s, [-HALF + 2, k * END, TOP], [HALF - 2, k * END, TOP], [0, -k, 0], [0, 0, -1])
        bed_edge(s, [k * HALF, 2 - END, TOP], [k * HALF, END - 2, TOP], [-k, 0, 0], [0, 0, -1])
    s.round_upright(2, ROUND)
    return s


def spring_post(s, k):
    """What one jaw's spring pushes against: a post outside the rack, and under the rack the bar that joins it to the body. k = 1 for the +y jaw's, which
    stands at +y. Its rod is pulled against the post by an M3 x 10 from outside. The foot spreads at 45 degrees, so that the bar lies on it over its whole
    width when printed."""
    (low, high), y = BAR, lambda v: k * v
    x0, x1 = sorted(k * x for x in POST)
    s.add_solid(pf.rounded([x0, min(y(SEAT), y(END)), low], [x1, max(y(SEAT), y(END)), TOP], 2, 1.0))
    x0, x1 = sorted((k * 8.0, k * POST[1]))
    s.add_solid(side([(y(END), low), (y(END), high), (y(SEAT), high), (y(SEAT - high + low), low)], x0, x1))
    at = lambda v: [k * SPRING_X, y(v), SPRING_Z]
    s.cut_cyl(at(END + 1), at(END - HEAD_DEEP), HEAD)
    s.cut_cyl(at(END), at(SEAT - 1), CLEAR)


def wire_hold(s, k):
    """Beside the board on the side k: what the wires to that board and to the motor's plug are tied to. It grows out of the body at 45 degrees, as it is
    printed, and behind its face there is room to bend the tie."""
    at, wide, low, high = HOLD_TIE
    inner, outer = TONGUE
    t, c = pf.Solid(), 1 / math.sqrt(2)
    t.add_box([-HALF + 1, k * HOLD_Y[0], TONGUE_END], [-HOLD_X, k * outer, FRONT])
    t.cut_cyl([0, 0, TONGUE_END - 1], [0, 0, FRONT + 1], 2 * inner)
    way = [-c, -k * c, 0.0]                 # from the tongue on, round the motor
    for foot, out in (([-HALF, k * 20.0, FRONT], [-c, 0.0, c]), ([-HALF, k * (inner ** 2 - HALF ** 2) ** 0.5, FRONT], [way[0] * c, way[1] * c, c]),
                      ([-HOLD_X, k * HOLD_Y[1], 40.0], [-c, k * c, 0.0])):
        across = [0.0, 1.0, 0.0] if out[1] == 0 else [c, -k * c, 0.0] if out[2] else [0.0, 0.0, 1.0]
        t.cut_slab(pf.add(foot, out, 30.0), across, pf._cross(out, across), 200.0, 200.0, 60.0)
    web, top, y0, y1 = -HOLD_X + HOLD_WEB, low + high, *sorted((k * (at - wide / 2 - 0.2), k * (at + wide / 2 + 0.2)))
    past = lambda x, z: pf.prism([[u, y0, v] for u, v in ((web, top), (web + x, top - x), (web + x, z), (web, z))], [0.0, 1.0, 0.0], y1 - y0)        # what lies beyond the slope
    way, lead = pf.Solid(), past(10.0, top + 8.0)
    way.add_box([web, y0, TONGUE_END - 1], [-10.0, y1, top])
    way.cut_solid(past(20.0, top + 1.0))
    t.cut_solid(way)
    t.cut_box([-HOLD_X - 1, k * (at - wide / 2), low], [web + 0.01, k * (at + wide / 2), top])
    motor = MOTOR_D / 2 + HOLD_AIR
    lead.cut_cyl([0, 0, TONGUE_END - 1], [0, 0, FRONT + 1], 2 * motor)          # the slope's foot, nearer to the motor than the rest,
    out = polar(1.0, math.degrees(math.atan2(k * at, -(motor ** 2 - at ** 2) ** 0.5)), 0.0)
    lead.cut_slab(pf.add(pf.add([v * motor for v in out[:2]] + [top + 3.0], out, -30.0 * c), [0.0, 0.0, 1.0], 30.0 * c), [-out[1], out[0], 0.0], [out[0] * c, out[1] * c, c], 200.0, 200.0, 60.0)      # and that begins at 45 degrees too
    t.add_solid(lead)
    s.add_solid(t)


def tongue(s, k, screws, half, rib):
    """For a board: down beside the motor, from the body's underside, on the side k. Two ribs keep the parts on the board's back clear of it.
    One wider than the body grows out of it at 45 degrees, as it is printed."""
    inner, outer = TONGUE
    t, back = pf.Solid(), outer + BOARD[4]
    t.add_box([-half, k * 0.8 * inner, TONGUE_END], [half, k * outer, FRONT])
    for i in (1, -1):
        t.add_box([i * (half - rib), k * outer, TONGUE_END], [i * half, k * back, FRONT])
        if half > HALF:
            out = half - HALF + 1
            t.cut_solid(pf.prism([[i * x, k * 20.0, z] for x, z in ((HALF, FRONT), (HALF + out, FRONT), (HALF + out, FRONT - out))], [0.0, k * 1.0, 0.0], 20.0))
    t.cut_cyl([0, 0, TONGUE_END - 1], [0, 0, FRONT + 1], 2 * inner)
    for x, z in screws:
        t.cut_cyl([x, k * (back + 1), z], [x, k * 20.0, z], TAP)
    s.add_solid(t)


def bed_edge(solid, a, b, inwards, up):
    """Break an edge that lies on the printer's bed, 0.4 mm at 45 degrees, from a to b."""
    middle = [(p + q) / 2 for p, q in zip(a, b)]
    pf.chamfer_edge(solid, middle, inwards, up, 0.4, math.dist(a, b))


def bridged(s, at, seat):
    """A screw's hole below the seat of its head, where the print bridges the seat in the air: first a slot, then a square, then the hole."""
    x, y = at[:2]
    s.cut_box([x - HEAD / 2 + 0.2, y - CLEAR / 2, seat - LAYER], [x + HEAD / 2 - 0.2, y + CLEAR / 2, seat])
    s.cut_box([x - CLEAR / 2, y - CLEAR / 2, seat - 2 * LAYER], [x + CLEAR / 2, y + CLEAR / 2, seat - LAYER])
    s.cut_cyl([x, y, seat], [x, y, FRONT - 1], CLEAR)


def tooth():
    """One tooth's outline, pointing along x: an involute in six straight pieces a side."""
    inv = lambda a: math.tan(a) - a
    base = PITCH_R * math.cos(PRESSURE)
    half = MODULE * (math.pi / 2 + 2 * SHIFT * math.tan(PRESSURE)) / (2 * PITCH_R) + inv(PRESSURE)      # half its angle at the base circle
    flank = [(GEAR_ROOT - 1.0, half)] + [(r, half - inv(math.acos(base / r))) for r in (base + (GEAR_TIP - base) * (i / 6) ** 1.5 for i in range(7))]
    up = [(r * math.cos(a), r * math.sin(a)) for r, a in flank]
    return [(x, -y) for x, y in up] + up[::-1]


def pinion(turn=0.0):
    """`turn` in degrees: how far the motor has gone from closed."""
    s, foot, high = pf.Solid(), OUTPUT, OUTPUT + GEAR_HIGH
    s.add_cyl([0, 0, foot], [0, 0, high], 2 * GEAR_ROOT)
    outline = tooth()
    for i in range(TEETH):
        a = math.radians(turn + 360.0 / TEETH * i)
        c, n = math.cos(a), math.sin(a)
        s.add_solid(pf.prism([[c * x - n * y, n * x + c * y, foot] for x, y in outline], [0.0, 0.0, 1.0], GEAR_HIGH))
    ring = pf.Solid()                       # the bed's edge broken
    ring.add_cyl([0, 0, foot], [0, 0, foot + 0.4], 60.0)
    ring.cut_cone([0, 0, foot - 0.1], 2 * GEAR_TIP - 1.0, [0, 0, foot + 0.4], 2 * GEAR_TIP)
    s.cut_solid(ring)
    s.cut_cyl([0, 0, foot - 1], [0, 0, high + 1], GEAR_BORE)
    for i in range(6):
        at = polar(OUTPUT_SCREWS, turn + 60.0 * i, foot - 1)
        s.cut_cyl(at, [*at[:2], high + 1], CLEAR)
        s.cut_cyl([*at[:2], foot + GEAR_UNDER_HEAD], [*at[:2], high + 1], HEAD)
    return s


def jaw():
    """The jaw on the +y side, closed. Printed with the lug's outer face down: the slopes on its outer side are at 45 degrees for that."""
    s, across = pf.Solid(), lambda points, y0, y1: pf.prism([[x, y0, z] for x, z in points], [0.0, 1.0, 0.0], y1 - y0)
    top = BLOCK_TOP + SIDE                  # of the side wall's outer face
    slope = lambda z: BED - (z - top)       # and from there inwards
    s.add_solid(across([(JAW_IN, BLOCK_TOP), (BED, BLOCK_TOP), (BED, top), (slope(FOOT), FOOT), (JAW_IN, FOOT)], JAW_REAR, FINGER_BACK))
    s.add_solid(side([(RACK_END, RACK_HIGH - 1), (JAW_FRONT, RACK_HIGH - 1), (JAW_FRONT, BLOCK_TOP - 4.0), (SIDE_FRONT, top), (JAW_REAR, top), (RACK_END, top - JAW_REAR + RACK_END)], RACK_ROOT, BED))     # to the last tooth, or that would break off
    s.add_solid(side([(RACK_END, RACK_LOW), (JAW_FRONT - CORNER, RACK_LOW), (JAW_FRONT, RACK_LOW + CORNER), (JAW_FRONT, RACK_HIGH), (RACK_END, RACK_HIGH)], RACK_ROOT, BED))
    s.add_solid(across([(RACK_ROOT - 1.2, BLOCK_TOP + 1), (RACK_ROOT - 1.2, BLOCK_TOP), (RACK_ROOT, BLOCK_TOP - 1.2), (RACK_ROOT + 1, BLOCK_TOP - 1.2), (RACK_ROOT + 1, BLOCK_TOP + 1)],
                       JAW_REAR, FINGER_BACK))      # the corner beside the carriage, where the wall hangs from the plate
    teeth(s)
    out, z = FINGER_IN + FINGER_WIDE, FOOT + AIR
    s.add_solid(side([(PAD, z), (FINGER_BACK, z), (TIP_BACK, TIP), (PAD, TIP)], FINGER_IN, out))
    pf.chamfer_edge(s, [(FINGER_IN + JAW_IN) / 2, PAD, z], [0, 1, 0], [0, 0, 1], 1.0, JAW_IN - FINGER_IN)       # it passes over the other jaw's round corner
    s.add_box([JAW_IN, PAD, FOOT - 1], [out, FINGER_BACK, z + 0.5])
    corner = pf.Solid()                     # the round between finger and plate, up to the slope
    corner.add_box([JAW_IN, PAD - ROOT_R, FOOT - 1], [slope(FOOT), PAD + 0.5, FOOT + ROOT_R])
    corner.cut_cyl([JAW_IN - 1, PAD - ROOT_R, FOOT + ROOT_R], [BED, PAD - ROOT_R, FOOT + ROOT_R], 2 * ROOT_R)
    k = 1 / math.sqrt(2)
    corner.cut_slab([slope(FOOT) + 20 * k, 0.0, FOOT + 20 * k], [k, 0, k], [0, 1, 0], 40.0, 60.0, 80.0)
    s.add_solid(corner)
    s.add_solid(across([(out - 1, FOOT), (slope(FOOT), FOOT), (out, FOOT + slope(FOOT) - out), (out - 1, FOOT + slope(FOOT) - out)], PAD, FINGER_BACK - 1.1))
    for x in (RAIL_X + BLOCK_SCREWS[0], RAIL_X - BLOCK_SCREWS[0]):
        for y in (JAW_MID + BLOCK_SCREWS[1], JAW_MID - BLOCK_SCREWS[1]):
            s.cut_cyl([x, y, BLOCK_TOP - 1], [x, y, FOOT + 1], CLEAR)
            s.cut_cyl([x, y, BLOCK_TOP + UNDER_HEAD], [x, y, FOOT + 1], HEAD)
    middle = (JAW_IN + BED) / 2
    for y, z, b, c, r in ((JAW_REAR, FOOT, 1, -1, 3.0), (RACK_END, RACK_LOW, 1, 1, 2.0)):
        pf.round_edge(s, [middle, y, z], [0, b, 0], [0, 0, c], r, 100.0)
    s.round_upright(0, 2.0, within=([-99.0, TIP_BACK - 1, TIP - 1], [99.0, TIP_BACK + 1, TIP + 1]))
    pf.chamfer_edge(s, [middle, PAD, TIP], [0, 1, 0], [0, 0, -1], 1.0, 100.0)
    bed_edge(s, [BED, RACK_END + 2, RACK_LOW], [BED, JAW_FRONT - 2, RACK_LOW], [0, 0, 1], [-1, 0, 0])
    bed_edge(s, [BED, RACK_END, RACK_LOW + 2], [BED, RACK_END, RACK_HIGH + 6], [0, 1, 0], [-1, 0, 0])
    bed_edge(s, [BED, JAW_FRONT, RACK_LOW + CORNER], [BED, JAW_FRONT, BLOCK_TOP - 4.0], [0, -1, 0], [-1, 0, 0])
    for x, a in ((FINGER_IN, 1), (out, -1)):
        bed_edge(s, [x, PAD, FOOT + 9.0], [x, PAD, TIP - 1.0], [0, 1, 0], [a, 0, 0])
    lug(s)
    s.round_upright(0, ROUND)
    return s


def lug(s):
    """On the rack's rear end, outside: the spring pushes on its front face, and its rod slides through it. Over the motor it is open for that."""
    (low, high), x1, r = LUG_Z, POST[1], BORE / 2
    t, turn = pf.Solid(), math.sqrt(2)
    t.add_box([RACK_ROOT + 1, RACK_END, RACK_LOW], [x1, LUG, high])
    t.add_solid(pf.prism([[x, RACK_END, z] for x, z in ((BED + 1, RACK_LOW + 0.5), (BED + 1, RACK_LOW), (BED + 1 + RACK_LOW - low, low), (x1, low), (x1, RACK_LOW + 0.5))], [0.0, 1.0, 0.0], LUG - RACK_END))
    for y, b in ((RACK_END, 1), (LUG, -1)):
        pf.round_edge(t, [x1, y, high], [0, b, 0], [0, 0, -1], 1.2, 100.0)
        pf.round_edge(t, [x1, y, low], [0, b, 0], [0, 0, 1], 1.2, 2 * (x1 - BED - 2.6))
        bed_edge(t, [x1, y, low + 1], [x1, y, high - 1], [0, b, 0], [-1, 0, 0])
    for z, c in ((low, 1), (high, -1)):
        bed_edge(t, [x1, RACK_END + 1, z], [x1, LUG - 1, z], [0, 0, c], [-1, 0, 0])
    s.add_solid(t)
    s.cut_cyl([SPRING_X, RACK_END - 1, SPRING_Z], [SPRING_X, LUG + 1, SPRING_Z], BORE)
    s.cut_solid(pf.prism([[SPRING_X + x, RACK_END - 1, SPRING_Z + z] for x, z in ((-r / turn, r / turn), (-r, r * (turn - 1)), (-r, -r * (turn - 1)), (-r / turn, -r / turn))], [0.0, 1.0, 0.0], LUG - RACK_END + 2))      # its roof, as it is printed: at 45 degrees, then a bridge of 4


def teeth(s):
    t = pf.Solid()
    top, root = (STEP / 4 - k * MODULE * math.tan(PRESSURE) for k in (1.0, (RACK_X - RACK_ROOT) / MODULE))
    outline = lambda y: [(RACK_ROOT + 0.5, y - root), (RACK_ROOT, y - root), (RACK_TIP, y - top), (RACK_TIP, y + top), (RACK_ROOT, y + root), (RACK_ROOT + 0.5, y + root)]
    for i in RACK_TEETH:
        t.add_solid(pf.prism([[x, y, RACK_LOW] for x, y in outline((i + 0.5) * STEP)], [0.0, 0.0, 1.0], RACK_HIGH - RACK_LOW))
    s.add_solid(t)


# ---------------------------------------------------------------- bought things, as plain shapes of the right size

def motor(turn=0.0):
    s = pf.Solid()
    s.add_cyl([0, 0, TOOL_PLATE], [0, 0, FRONT], MOTOR_D)
    s.add_cyl([0, 0, FRONT], [0, 0, OUTPUT], OUTPUT_D)
    for r, angles, z, deep in ((MOTOR_BACK, [MOTOR_PLUG + a for a in (45, 135, 225, 315)], TOOL_PLATE, 4.0),
                               (MOTOR_FRONT, range(0, 360, 60), FRONT, -5.0), (OUTPUT_SCREWS, [turn + a for a in range(0, 360, 60)], OUTPUT, -5.0)):
        for a in angles:
            at = polar(r, a, z)
            s.cut_cyl([*at[:2], z - math.copysign(1, deep)], [*at[:2], z + deep], 2.5)
    return s


def motor_plug():
    out = polar(1.0, MOTOR_PLUG, 0.0)
    s = pf.Solid()
    s.add_slab([39.5 * out[0], 39.5 * out[1], 12.75], out, [-out[1], out[0], 0.0], 22.0, 16.0, 8.5)
    return s


def rail(k=1):
    """k = 1: the one on the camera's side, under the +y jaw."""
    s, x = pf.Solid(), k * RAIL_X
    s.add_box([x - RAIL_W / 2, -RAIL_LONG / 2, TOP], [x + RAIL_W / 2, RAIL_LONG / 2, TOP + RAIL_H])
    for y in range(-40, 41, 20):
        s.cut_cyl([x, y, TOP - 1], [x, y, TOP + RAIL_H + 1], 3.5)
        s.cut_cyl([x, y, TOP + 3.0], [x, y, TOP + RAIL_H + 1], 6.0)
    return s


def carriage():
    s = pf.Solid()
    s.add_box([RAIL_X - BLOCK_W / 2, JAW_REAR, TOP + BLOCK_GAP], [RAIL_X + BLOCK_W / 2, JAW_REAR + BLOCK_LONG, BLOCK_TOP])
    s.cut_box([RAIL_X - RAIL_W / 2 - 0.1, JAW_REAR - 1, TOP - 1], [RAIL_X + RAIL_W / 2 + 0.1, JAW_REAR + BLOCK_LONG + 1, TOP + RAIL_H + 0.3])
    for x in (RAIL_X + BLOCK_SCREWS[0], RAIL_X - BLOCK_SCREWS[0]):
        for y in (JAW_MID + BLOCK_SCREWS[1], JAW_MID - BLOCK_SCREWS[1]):
            s.cut_cyl([x, y, BLOCK_TOP - 3.0], [x, y, BLOCK_TOP + 1], 2.5)
    return s


def rubber():
    s = pf.Solid()
    s.add_box([FINGER_IN + 0.5, 0.0, FOOT + 5.0], [FINGER_IN + FINGER_WIDE - 0.5, PAD, TIP - 1.5])
    return s


def spring(s_=0.0):
    """The +y jaw's spring as a tube, pressed together to where that jaw stands. As it looks: CAD/bought/coil.py."""
    s, a, b = pf.Solid(), [SPRING_X, LUG + s_, SPRING_Z], [SPRING_X, SEAT, SPRING_Z]
    s.add_cyl(a, b, SPRING_D)
    s.cut_cyl(pf.add(a, [0, -1, 0]), pf.add(b, [0, 1, 0]), SPRING_D - 2 * SPRING_WIRE)
    return s


def rod():
    """The rod in it, which stands still while the jaw's lug slides along it."""
    s, at = pf.Solid(), lambda y: [SPRING_X, y, SPRING_Z]
    s.add_cyl(at(SEAT), at(SEAT - ROD_LONG), ROD_D)
    for y, k in ((SEAT, 1), (SEAT - ROD_LONG, -1)):
        s.cut_cyl(at(y + k), at(y - 7.5 * k), 2.5)
    return s


def board():
    """The gripper's board with its parts, as a block."""
    s, back = pf.Solid(), -TONGUE[1] - BOARD[4]
    wide, high, thick, front, _ = BOARD
    s.add_box([-wide / 2, back - thick - front, BOARD_LOW], [wide / 2, back, BOARD_LOW + high])
    for x, z in BOARD_SCREWS:
        s.cut_cyl([x, back + 1, z], [x, back - 20, z], 3.2)
        s.cut_cyl([x, back - thick, z], [x, back - 20, z], 6.5)
    return s


def supply():
    """The board with the converter, as blocks: the converter in its middle, and beside it the end with its small parts and wires."""
    s, back = pf.Solid(), TONGUE[1] + BOARD[4]
    x0, x1, thick = SUPPLY
    s.add_box([x0, back, BOARD_LOW], [x1, back + thick, BOARD_LOW + BOARD[1]])
    s.add_box([-CONVERTER[0] / 2, back + thick, BOARD_LOW + 0.3], [CONVERTER[0] / 2, back + thick + CONVERTER[1], BOARD_LOW + 0.3 + CONVERTER[0]])
    for x, z in SUPPLY_SCREWS:
        s.cut_cyl([x, back - 1, z], [x, back + 20, z], 3.2)
    return s


# where every screw's head sits, the way it points, its length: on the jaws given for the +y one, closed
def fixed_screws():
    out = [(polar(MOTOR_BACK, MOTOR_PLUG + a, MOTOR_SEAT), [0, 0, 1], 6) for a in (45, 135, 225, 315)]      # the first through the gripper's earth lug
    out += [(polar(MOTOR_FRONT, a, FRONT + GEAR_UNDER_HEAD), [0, 0, -1], 10) for a in FRONT_SCREWS]
    out += [([k * RAIL_X, y, TOP + 3.0], [0, 0, -1], 10) for k in (1, -1) for y in RAIL_SCREWS]
    out += [([k * STOP[0], k * STOP[1], FRONT], [0, 0, 1], 20) for k in (1, -1)]
    out += [([k * SPRING_X, k * (END - HEAD_DEEP), SPRING_Z], [0, -k, 0], 10) for k in (1, -1)]        # into the springs' rods
    out += [([x, -TONGUE[1] - BOARD[4] - BOARD[2], z], [0, 1, 0], 10) for x, z in BOARD_SCREWS]
    return out + [([x, TONGUE[1] + BOARD[4] + SUPPLY[2], z], [0, -1, 0], 10) for x, z in SUPPLY_SCREWS]


def pinion_screws(turn=0.0):
    return [(polar(OUTPUT_SCREWS, turn + 60 * i, OUTPUT + GEAR_UNDER_HEAD), [0, 0, -1], 10) for i in range(6)]


def jaw_screws():
    return [([RAIL_X + i * BLOCK_SCREWS[0], JAW_MID + j * BLOCK_SCREWS[1], BLOCK_TOP + UNDER_HEAD], [0, 0, -1], 10) for i in (1, -1) for j in (1, -1)]


def screw(at, way, long):
    s = pf.Solid()
    s.add_cyl(at, pf.add(at, way, long), 3.0)
    s.add_cyl(at, pf.add(at, way, -3.0), 5.5)
    s.cut_cyl(pf.add(at, way, -4.0), pf.add(at, way, -1.6), 2.9)
    return s


PRINTED = {"gripper body": body, "gripper pinion": pinion, "gripper jaw": jaw}
