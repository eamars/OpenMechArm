"""The gripper: two jaws that slide apart on one rail, driven by a motor through a printed gear and two printed racks.

Runs inside Fusion (its own Python); draws into a design of its own, "OpenMechArm tool, gripper", not into the arm's assembly.

  build()   draws everything into the active design, in place of what was drawn before
  joints()  then lets the jaws slide: drag one, and the other and the pinion follow

Without Fusion: python CAD/gripper/try_gripper.py draws the same parts, checks them and writes the STEP files.

Frame, in mm: the tool face is z = 0 and the jaws reach out along z; they open along y; x points to the wrist camera. The jaws' two halves
are the same parts, one turned by 180 degrees about z. `s` is how far each jaw stands from closed: 0 to 43, so the opening is 0 to 86.

Printed, four different parts, six pieces:
  body      on the motor's front, between the racks. Carries the rail. Printed with the rail's face on the bed
  pinion    on the motor's output
  carrier   one for each jaw: a plate on the carriage, and down beside the body the rack. Printed with the plate on the bed; the rack's back
            needs a small support
  finger    one for each jaw, held by the same four screws that hold its carrier. Printed with its gripping face on the bed
Bought: motor, rail with two carriages, two springs, screws M3 x 6, 10 and 20, threaded inserts, a strip of rubber.

Why it is like this: "The gripper" in docs/mechanics.md. How it goes together: arm/order.toml.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

DESIGN = "OpenMechArm tool, gripper"

# ---------------------------------------------------------------- bought things, from their makers' drawings
TOOL_PLATE = dims.TOOL_PLATE        # the arm's tool plate, whose front the motor stands on
MOTOR_D, MOTOR_LONG, OUTPUT_D, OUTPUT_LONG = 57.0, 45.14, 35.0, 1.0         # Damiao DM-J4310-2EC, drawing and model of 2026-11-30
MOTOR_BACK, MOTOR_FRONT, OUTPUT_SCREWS = 19.0, 25.0, 13.5       # radii of its M3 threads: 4 deep in the back, 5 in the front, 5 in the output
FRONT_SCREWS = [60.0, 120.0, 240.0, 300.0]          # the four of the six in front that lie between the racks
MOTOR_PLUG = 180.0                  # the way its plug points: away from the camera, beside the slot for the tool plate's wires. A second, unused, is across.
                                    # The threads in front lie at 60 degrees' steps from it
RAIL_W, RAIL_H, RAIL_LONG = 9.0, 6.5, 170.0         # MGN9, holes every 20 mm, one in its middle; HIWIN's sheet
BLOCK_W, BLOCK_LONG, BLOCK_H, BLOCK_GAP = 20.0, 39.9, 10.0, 2.0         # MGN9H: its top stands 10 over the rail's foot
BLOCK_SCREWS = (7.5, 8.0)           # four M3, 3 deep, this far from its middle: across, along
RAIL_SCREWS = [0.0, 40.0, -40.0, 60.0, -60.0, 80.0, -80.0]      # not at 20: there the screws would reach the pinion
SPRING_D, SPRING_WIRE = 6.0, 0.8    # 90 long: 10 N on each jaw closed, 21 open
PAD = 1.5                           # rubber on each finger

# ---------------------------------------------------------------- heights
FRONT = TOOL_PLATE + MOTOR_LONG     # the motor's front face, on which the body stands
OUTPUT = FRONT + OUTPUT_LONG
TOP = FRONT + 16.8                  # the body's front, under the rail
PLATE = 5.2                         # the body over the pinion
BLOCK_TOP = TOP + BLOCK_H
BASE = 5.0                          # the carrier's plate
FOOT = 12.6                         # the finger's foot: an M3 x 20 through foot and plate then has 2.4 in the carriage's 3 deep thread
FINGER = BLOCK_TOP + BASE           # where the fingers begin
TIP = FINGER + 63.0

# ---------------------------------------------------------------- gear: module 2, 20 degrees, shifted by half a module so that its teeth are thick at the root
MODULE, TEETH, SHIFT, PRESSURE = 2.0, 18, 0.5, math.radians(20)
PITCH_R = MODULE * TEETH / 2        # the jaws move 18 mm for each radian
GEAR_TIP, GEAR_ROOT = PITCH_R + (1 + SHIFT) * MODULE, PITCH_R - (1.25 - SHIFT) * MODULE
GEAR_HIGH, GEAR_UNDER_HEAD, GEAR_BORE = 9.6, 5.4, 14.0
STEP = math.pi * MODULE
RACK_X = PITCH_R + SHIFT * MODULE + 0.35    # the racks' middle line; the 0.35 gives printed teeth 0.25 of play. The springs push them one way, so it is not felt
RACK_TIP, RACK_ROOT = RACK_X - MODULE, RACK_X + 1.25 * MODULE
RACK_LOW, RACK_HIGH = FRONT + 1.8, FRONT + 10.4
RACK_TEETH = range(-9, 2)           # these cover the whole travel

# ---------------------------------------------------------------- printed parts
STROKE = 43.0
HALF = 16.5                         # half the body's width: 0.85 from the racks' tips
END = 92.0                          # half its length
ROOM = 21.6                         # round the pinion
RIB, SPINE = 3.5, 4.4               # its wings from below: two ribs, and half a spine that takes the inserts
WING_LOW = FRONT + 7.0              # the wings' underside at their ends
STOP_AT = 87.6                      # M3 x 20 that stands in the carrier's way
SPRING_X, SPRING_JAW, SPRING_END = 15.5, 36.5, 87.0     # how far from the middle; its screw on the carrier, and on the body's far end
WEB = 7.5                           # the rack's back
RACK_END, BEAM = -56.2, FRONT + 15.0        # the rack's inner end; its back's front edge, low so that the camera sees past it
JAW_IN, JAW_OUT = 0.5, 41.0         # the carrier along y, with the jaw closed. The carriage ends 0.6 before it
FINGER_WIDE, TIP_WIDE = 22.0, 16.0
FINGER_THICK, TIP_THICK = 7.6, 4.0
CLEAR, TAP, HEAD, INSERT, INSERT_DEEP = 3.4, 2.8, 6.2, 4.7, 5.0       # M3: free, cut straight into plastic, its head, a heat-set insert
LAYER = 0.2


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
    s.add_box([-HALF, -END, TOP - PLATE], [HALF, END, TOP])
    for k in (1, -1):
        s.add_solid(side([(k * 13.0, FRONT), (k * 31.0, FRONT), (k * END, WING_LOW), (k * END, TOP), (k * 13.0, TOP)], -HALF, HALF))
    s.cut_cyl([0, 0, FRONT - 1], [0, 0, TOP - PLATE], 2 * ROOM)
    for k in (1, -1):
        for x0, x1 in ((SPINE, HALF - RIB), (RIB - HALF, -SPINE)):          # pockets from below
            s.cut_box([x0, k * 34.0, FRONT - 1], [x1, k * (END - 7.0), TOP - 4.0])
        s.add_box([k * 11.0, -k * (END - 10.0), WING_LOW], [k * (SPRING_X + 4.0), -k * END, TOP])       # a spring's far end
        s.cut_cyl([k * SPRING_X, -k * SPRING_END, TOP + 1], [k * SPRING_X, -k * SPRING_END, TOP - 8.0], TAP)
        insert(s, 0.0, k * STOP_AT, TOP, 14.0)
        for x, y in ((HALF, END), (SPRING_X + 4.0, -END), (SPRING_X + 4.0, 10.0 - END)):
            pf.round_edge(s, [k * x, k * y, (WING_LOW + TOP) / 2], [-k, 0, 0], [0, -k if y != -END else k, 0], 2.0, 40.0)
        for x, y0, y1 in ((HALF, 12.0 - END, END - 2.0), (-HALF, 2.0 - END, END - 12.0)):
            bed_edge(s, [k * x, k * y0, TOP], [k * x, k * y1, TOP], [-k * math.copysign(1, x), 0, 0], [0, 0, -1])
        bed_edge(s, [k * (SPRING_X + 4.0), k * (2.0 - END), TOP], [k * (SPRING_X + 4.0), k * (8.0 - END), TOP], [-k, 0, 0], [0, 0, -1])
        bed_edge(s, [2.0 - HALF if k > 0 else -14.5, k * END, TOP], [HALF - 2.0, k * END, TOP], [0, -k, 0], [0, 0, -1])
    for y in RAIL_SCREWS:
        insert(s, 0.0, y, TOP, 8.0)
    for angle in FRONT_SCREWS:              # their heads' way down is open on the pinion's side
        at, seat = polar(MOTOR_FRONT, angle, TOP + 1), FRONT + GEAR_UNDER_HEAD
        s.cut_cyl(at, [*at[:2], seat], HEAD)
        bridged(s, at, seat)
    for angle in (30.0, 150.0, 210.0, 330.0):       # a key's way to the pinion's screws, with the jaws open
        at = polar(OUTPUT_SCREWS, angle, TOP + 1)
        s.cut_cyl(at, [*at[:2], TOP - PLATE - 1], HEAD)
    return s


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


def carrier():
    """The jaw on the +y side, closed."""
    s, back = pf.Solid(), RACK_ROOT + WEB
    s.add_box([-BLOCK_W / 2 - 0.4, JAW_IN, BLOCK_TOP], [back, JAW_OUT, FINGER])
    s.add_box([RACK_ROOT, JAW_IN, RACK_LOW], [back, JAW_OUT, FINGER])
    s.add_box([RACK_ROOT, RACK_END, RACK_LOW], [back, JAW_IN + 1, BEAM])
    teeth = pf.Solid()
    top, root = (STEP / 4 - k * MODULE * math.tan(PRESSURE) for k in (1.0, -1.25))
    for i in RACK_TEETH:
        y = (i + 0.5) * STEP
        teeth.add_solid(pf.prism([[RACK_ROOT + 0.5, y - root, RACK_LOW], [RACK_ROOT, y - root, RACK_LOW], [RACK_TIP, y - top, RACK_LOW],
                                  [RACK_TIP, y + top, RACK_LOW], [RACK_ROOT, y + root, RACK_LOW], [RACK_ROOT + 0.5, y + root, RACK_LOW]],
                                 [0.0, 0.0, 1.0], BEAM - RACK_LOW))
    k = 1 / math.sqrt(2)                    # their front ends slope at 45 degrees, so that they print without support
    teeth.cut_slab([RACK_TIP - 20 * k, -20.0, RACK_HIGH + 20 * k], [0, 1, 0], [k, 0, k], 200.0, 100.0, 40.0)
    s.add_solid(teeth)
    for x in (BLOCK_SCREWS[0], -BLOCK_SCREWS[0]):
        for y in (BLOCK_SCREWS[1], -BLOCK_SCREWS[1]):
            at = [x, JAW_IN + BLOCK_LONG / 2 + y]
            s.cut_cyl([*at, BLOCK_TOP - 1], [*at, FINGER + 1], CLEAR)
    s.cut_cyl([SPRING_X, SPRING_JAW, BLOCK_TOP - 1], [SPRING_X, SPRING_JAW, BLOCK_TOP + 4.2], TAP)
    for at, a, b in (([back, JAW_OUT], [-1, 0, 0], [0, -1, 0]), ([-BLOCK_W / 2 - 0.4, JAW_OUT], [1, 0, 0], [0, -1, 0]),
                     ([back, RACK_END], [-1, 0, 0], [0, 1, 0])):
        pf.round_edge(s, [*at, (RACK_LOW + FINGER) / 2], a, b, 3.0, 60.0)
    pf.round_edge(s, [-BLOCK_W / 2 - 0.4, JAW_IN, BLOCK_TOP + BASE / 2], [1, 0, 0], [0, 1, 0], 1.0, 20.0)
    left, near, far = -BLOCK_W / 2 - 0.4, JAW_IN, JAW_OUT
    for a, b, inwards in (([back, near, FINGER], [back, far - 3.0, FINGER], [-1, 0, 0]), ([left, near + 1.0, FINGER], [left, far - 3.0, FINGER], [1, 0, 0]),
                          ([left + 1.0, near, FINGER], [back, near, FINGER], [0, 1, 0]), ([left + 3.0, far, FINGER], [back - 3.0, far, FINGER], [0, -1, 0])):
        bed_edge(s, a, b, inwards, [0, 0, -1])
    return s


def finger():
    """The finger on the +y side, closed. Its face stands off the middle by the rubber."""
    low, foot, half = PAD, FINGER + FOOT, FINGER_WIDE / 2
    s = side([(low, FINGER), (36.5, FINGER), (36.5, foot), (low, foot)], -half, half)
    s.add_solid(side([(low, FINGER), (low + FINGER_THICK, FINGER), (low + FINGER_THICK, TIP - 28.0), (low + TIP_THICK, TIP), (low, TIP)], -half, half))
    s.add_solid(side([(low + 2.0, foot - 2.0), (34.0, foot - 2.0), (34.0, foot), (low + FINGER_THICK - 1.0, TIP - 15.0), (low + 2.0, TIP - 15.0)], -4.0, 4.0))
    lean = math.atan2(half - TIP_WIDE / 2, 30.0)
    for k in (1, -1):                       # narrower towards the tip
        out, along = [k * math.cos(lean), 0.0, math.sin(lean)], [-k * math.sin(lean), 0.0, math.cos(lean)]
        far = pf.Solid()
        far.add_slab([k * half + 20 * out[0] + 40 * along[0], 10.0, TIP - 30.0 + 20 * out[2] + 40 * along[2]], along, [0, 1, 0], 80.0, 60.0, 40.0)
        s.cut_solid(far)
        pf.chamfer_edge(s, [k * TIP_WIDE / 2, 5.0, TIP], [-k, 0, 0], [0, 0, -1], 2.0, 30.0)
    pf.chamfer_edge(s, [0, low + TIP_THICK, TIP], [0, -1, 0], [0, 0, -1], 1.0, 40.0)
    pf.chamfer_edge(s, [0, 36.5, foot], [0, -1, 0], [0, 0, -1], 1.5, 40.0)
    for k in (1, -1):
        pf.round_edge(s, [k * half, low + FINGER_THICK + 15.0, foot], [-k, 0, 0], [0, 0, -1], 1.5, 30.0)
        pf.round_edge(s, [k * half, 36.5, FINGER + FOOT / 2], [-k, 0, 0], [0, -1, 0], 1.5, 30.0)
        bed_edge(s, [k * half, low, FINGER], [k * half, low, TIP - 30.0], [-k, 0, 0], [0, 1, 0])
        bed_edge(s, [k * half, low, TIP - 30.0], [k * TIP_WIDE / 2, low, TIP], [-k * math.cos(lean), 0, -math.sin(lean)], [0, 1, 0])
    bed_edge(s, [-half, low, FINGER], [half, low, FINGER], [0, 0, 1], [0, 1, 0])
    bed_edge(s, [-TIP_WIDE / 2, low, TIP], [TIP_WIDE / 2, low, TIP], [0, 0, -1], [0, 1, 0])
    for x in (BLOCK_SCREWS[0], -BLOCK_SCREWS[0]):
        for y in (BLOCK_SCREWS[1], -BLOCK_SCREWS[1]):
            at = [x, JAW_IN + BLOCK_LONG / 2 + y]
            s.cut_cyl([*at, FINGER - 1], [*at, foot + 1], CLEAR)
    return s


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


def rail():
    s = pf.Solid()
    s.add_box([-RAIL_W / 2, -RAIL_LONG / 2, TOP], [RAIL_W / 2, RAIL_LONG / 2, TOP + RAIL_H])
    for y in range(-80, 81, 20):
        s.cut_cyl([0, y, TOP - 1], [0, y, TOP + RAIL_H + 1], 3.5)
        s.cut_cyl([0, y, TOP + 3.0], [0, y, TOP + RAIL_H + 1], 6.0)
    return s


def carriage():
    s = pf.Solid()
    s.add_box([-BLOCK_W / 2, JAW_IN, TOP + BLOCK_GAP], [BLOCK_W / 2, JAW_IN + BLOCK_LONG, BLOCK_TOP])
    s.cut_box([-RAIL_W / 2 - 0.1, JAW_IN - 1, TOP - 1], [RAIL_W / 2 + 0.1, JAW_IN + BLOCK_LONG + 1, TOP + RAIL_H + 0.3])
    for x in (BLOCK_SCREWS[0], -BLOCK_SCREWS[0]):
        for y in (BLOCK_SCREWS[1], -BLOCK_SCREWS[1]):
            at = [x, JAW_IN + BLOCK_LONG / 2 + y]
            s.cut_cyl([*at, BLOCK_TOP - 3.0], [*at, BLOCK_TOP + 1], 2.5)
    return s


def rubber():
    s = pf.Solid()
    s.add_box([-TIP_WIDE / 2 + 0.5, 0.0, FINGER + 18.0], [TIP_WIDE / 2 - 0.5, PAD, TIP - 2.0])
    return s


def spring(s_=0.0):
    """The spring that pulls the +y jaw home, stretched to where that jaw stands."""
    s, a, b = pf.Solid(), [SPRING_X, SPRING_JAW + s_], [SPRING_X, -SPRING_END]
    z = TOP + 4.0
    s.add_cyl([a[0], a[1] - 5.0, z], [b[0], b[1] + 5.0, z], SPRING_D)
    s.cut_cyl([a[0], a[1], z], [b[0], b[1], z], SPRING_D - 2 * SPRING_WIRE)
    return s


# where every screw's head sits, the way it points, its length: on the jaws given for the +y one, closed
def fixed_screws():
    out = [(polar(MOTOR_BACK, MOTOR_PLUG + a, 5.2), [0, 0, 1], 6) for a in (45, 135, 225, 315)]
    out += [(polar(MOTOR_FRONT, a, FRONT + GEAR_UNDER_HEAD), [0, 0, -1], 10) for a in FRONT_SCREWS]
    out += [([0.0, y, TOP + 3.0], [0, 0, -1], 10) for y in RAIL_SCREWS]
    out += [([0.0, k * STOP_AT, TOP + 10.6], [0, 0, -1], 20) for k in (1, -1)]
    return out + [([k * SPRING_X, -k * SPRING_END, TOP + 5.0], [0, 0, -1], 10) for k in (1, -1)]


def pinion_screws(turn=0.0):
    return [(polar(OUTPUT_SCREWS, turn + 60 * i, OUTPUT + GEAR_UNDER_HEAD), [0, 0, -1], 10) for i in range(6)]


def jaw_screws():
    y = JAW_IN + BLOCK_LONG / 2
    out = [([i * BLOCK_SCREWS[0], y + j * BLOCK_SCREWS[1], FINGER + FOOT], [0, 0, -1], 20) for i in (1, -1) for j in (1, -1)]
    return out + [([SPRING_X, SPRING_JAW, BLOCK_TOP - 5.8], [0, 0, 1], 10)]


def screw(at, way, long):
    s = pf.Solid()
    s.add_cyl(at, pf.add(at, way, long), 3.0)
    s.add_cyl(at, pf.add(at, way, -3.0), 5.5)
    s.cut_cyl(pf.add(at, way, -4.0), pf.add(at, way, -1.6), 2.9)
    return s


PRINTED = {"gripper body": body, "gripper pinion": pinion, "gripper carrier": carrier, "gripper finger": finger}


# ---------------------------------------------------------------- Fusion

def _design():
    import adsk.core
    import adsk.fusion
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith(DESIGN):
        raise RuntimeError(f"the active document is {app.activeDocument.name!r}; make or open {DESIGN!r} first")
    return adsk.fusion.Design.cast(app.activeProduct)


def _put(parent, name, make, colour):
    """A component of these bodies, in the component `parent`."""
    import adsk.core
    occ = parent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    base = occ.component.features.baseFeatures.add()
    base.startEdit()
    for m in make:
        occ.component.bRepBodies.add(m().body, base)
    base.finishEdit()
    for b in occ.component.bRepBodies:
        b.name = name
        pf.looks.paint(parent.parentDesign, b, colour)
    return occ


def _placed(s, turned):
    """Where a jaw goes: s from closed, and the second one turned round."""
    import adsk.core
    m = adsk.core.Matrix3D.create()
    if turned:
        m.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    m.translation = adsk.core.Vector3D.create(0, (-s if turned else s) * pf.MM, 0)
    return m


def build(s=21.5):
    """Draw it all, each jaw `s` from closed, in place of what was drawn before. The jaws slide and turn the pinion with them:
    drag one. The springs are drawn as long as they are at `s` and stay so."""
    import adsk.core
    dsn = _design()
    root = dsn.rootComponent
    dsn.timeline.moveToBeginning()          # deleting the parts one by one would leave their names taken
    dsn.timeline.deleteAllAfterMarker()
    metal, black, turn = pf.looks.METAL, pf.looks.SCREW, math.degrees(s / PITCH_R)
    screws = lambda places: [(lambda a=a: screw(*a)) for a in places]
    fixed = [_put(root, "gripper body", [body], "White"), _put(root, "motor", [lambda: motor(turn), motor_plug], black), _put(root, "rail", [rail], metal),
             _put(root, "screws", screws(fixed_screws()), black),
             _put(root, "springs", [lambda: spring(s), lambda: turned_round(spring(s))], metal)]
    for occ in fixed:
        occ.isGroundToParent = True
    wheel = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    wheel.component.name = "pinion and its screws"
    _put(wheel.component, "gripper pinion", [lambda: pinion(turn)], "White")
    _put(wheel.component, "pinion screws", screws(pinion_screws(turn)), black)
    jaw = root.occurrences.addNewComponent(_placed(s, False))
    jaw.component.name = "jaw"
    for name, make, colour in (("gripper carrier", [carrier], "White"), ("gripper finger", [finger], "White"), ("carriage", [carriage], metal),
                               ("rubber", [rubber], "Black"), ("jaw screws", screws(jaw_screws()), black)):
        _put(jaw.component, name, make, colour)
    other = root.occurrences.addExistingComponent(jaw.component, _placed(s, True))
    for occ in (wheel, jaw, other):
        occ.isGroundToParent = False
    print("drew", root.allOccurrences.count, "components")
    return fixed[0], wheel, jaw, other


def turned_round(solid):
    """The same shape on the other side: turned by 180 degrees about z."""
    import adsk.core
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    solid.tm.transform(solid.body, m)
    return solid


def joints(s=21.5):
    """The jaws' two sliders and the pinion's turning, linked as the gear links them. Run once after build(), with the same `s`."""
    import adsk.core
    import adsk.fusion
    root = _design().rootComponent
    at = {o.name: o for o in root.occurrences}
    fixed, made = at["gripper body:1"], root.asBuiltJoints
    middle = adsk.fusion.JointGeometry.createByPoint(root.originConstructionPoint)
    out = []
    for name in ("jaw:1", "jaw:2"):
        ask = made.createInput(at[name], fixed, middle)
        ask.setAsSliderJointMotion(adsk.fusion.JointDirections.YAxisJointDirection)
        j = made.add(ask)
        j.name, limits, k = f"{name} slides", j.jointMotion.slideLimits, 1 if name == "jaw:1" else -1
        ends = sorted((-k * s * pf.MM, k * (STROKE - s) * pf.MM))
        limits.isMinimumValueEnabled = limits.isMaximumValueEnabled = True
        limits.minimumValue, limits.maximumValue = ends
        out.append(j)
    ask = made.createInput(at["pinion and its screws:1"], fixed, middle)
    ask.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
    out.append(made.add(ask))
    out[-1].name = "pinion turns"
    kinds, value = adsk.fusion.JointMotionTypes, adsk.core.ValueInput.createByReal
    way = PITCH_R * math.pi / 2 * pf.MM     # what the racks move in a quarter turn
    for one, two, first, second, turned in ((out[0], out[1], kinds.SliderJointSlideMotionType, way, True),
                                            (out[0], out[2], kinds.RevoluteJointRotateMotionType, math.pi / 2, False)):
        ask = root.motionLinks.createInput(one, two)
        ask.motionOne, ask.valueOne = kinds.SliderJointSlideMotionType, value(way)
        ask.motionTwo, ask.valueTwo, ask.isReversed = first, value(second), turned
        root.motionLinks.add(ask)
    return out
