"""The printed skin, drawn into the Fusion assembly round the metal: the base's, the shoulder's, the upper arm's,
the forearm's and the wrist's.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before; build("forearm") only that section

The look follows the owner's reference picture: closed bodies with a few large flat faces, round at the joints, one dark groove where
two bodies meet. Nothing here carries load (docs/mechanics.md, "The skin"). This is the shape only: how it is
printed and cooled comes later.

The upper arm's skin, from the bar outwards:
  band      white, round the bar's edge, in one unbroken line
  frame     dark, on the bar's own rows of M3 threads. It holds the band down and carries the shells; what shows of it is the groove
  cap       over the shoulder joint's screws
  body      the faceted one, over wires and boards
  drum      over the elbow joint's motor and its plugs. Behind the body's end it is open: the wires come in there

The forearm's skin. The upper arm passes 4.5 mm over the metal on one side of it, so the shell there is thin and flat:
  front     white, over the side that faces the upper arm, 2 mm proud of the metal. Its edges stop short of where the elbow's rubber lands
  back      white, the deep one, over the motor, the boards and the wires. At the elbow it hooks over the metal's round end
  frame     dark, two halves, put on from the sides and screwed to the metal. Both shells screw into them; what shows is the groove
Put on in that order: the frame's halves, the front, then the back, held 4 mm towards the elbow and slid home under its hook.

Where two sections meet, a joint always looks the same: the white body ends flat, a dark band lies in the gap with the metal's screw heads sunk
in it, a line of air is left to turn in, and the next section begins.

The wrist's first half, round the wrist's bend:
  body      white, faceted like the elbow's drum, narrowing outwards
  cap       white, over the joint's plugs
  seam      dark, between body and cap, which screws into it
  joint     dark: the collar behind the forearm's end, and the band towards the wrist's second half

The wrist's second half, round the last joint's motor:
  shell     white, one closed piece, round about the bend's axis at the back. It is slimmer towards the front, where it passes the first half
            when the wrist is bent: 2 mm of air at 107 degrees, none left at 110
  collar    dark, over the bracket's head, behind the tool flange, with a slim neck that closes the gap to the shell

The base's skin, round the four posts:
  body      white, eight-sided, steep above and wider below. It stays inside the bolts to the bench and the clamp on the cable, which comes
            in through a notch at the back. Its top closes the gap to the shoulder: it covers the top plate's screw heads and leaves a round hole
            for the shoulder's stop, and a bay for the rubber it runs into
  ring      dark, round that hole
  foot      dark, the thin line above the base plate

The shoulder's skin, over the bracket and the motor from behind:
  body      white, one closed arch. Round where it meets the upper arm, it turns into large flat faces towards the back
  joint     dark: a rim round the metal's face towards the upper arm, and a foot above the base. The metal's face itself stays bare:
            the upper arm's stop passes it at 1.5 mm

Every screw is M3 x 10. To run it through the Fusion MCP, send a script whose run() loads this file and calls it.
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

WALL = 2.0                  # four lines of 0.5
AIR = 0.4                   # between a print and the metal it lies against
X1, Z = 300.0, 191.0        # the elbow's axis along the bar, and the height of the bar's middle
BAR = (dims.UPPER_END, dims.UPPER_WIDE / 2, dims.UPPER_NECK)        # an outline: round ends' radius, half the bar's width, the curves between
FACE = 77.0                 # the bar's outer face
OUT = 50.0                  # the shells' radius at the groove
CAP_OUT = 58.0              # the cap grows to this above the groove: the arm is heaviest at its foot
WIDE = ((60.0, 45.0), (252.0, 30.0))     # half the body's width: x, and the width there
BAND = (53.0, 33.0, 55.0)   # the band's outline: it stands 3 mm proud of the shells, so that the groove's dark floor shows all round
FLOOR, LIP, OPEN = 79.6, 86.0, 90.0      # y: the groove's floor, where the shells begin, the top of the frame's rail inside them
RAIL = (25.0, 27.2)         # the rail along the body's inside, from the bar's middle
BAND_SCREWS, BAND_AT = [70.0, 134.0, 170.0, 230.0], 29.8        # x, and how far from the bar's middle
GAP = 4.0                   # the groove between body and cap, and body and drum
DRUM, CAP, HIGH = 146.0, 128.0, 144.0    # y of the three outer faces
HOLE, TAP, HEAD, INSERT = 3.4, 2.8, 6.2, 4.7        # M3: free, screwed into plastic, its head, a heat-set insert
SEAT = 3.0                  # plastic under a screw's head
CAP_SCREWS = [(43.0, a) for a in (90, 210, 330)]    # radius and angle about the shoulder's axis
DRUM_SCREWS = [(44.7, a) for a in (60, 120, 240, 300)]
MOTOR = 40.9                # radius that stays clear of the elbow joint's body
FRAME_ROWS = [(1, 1), (1, -1), (3, 1), (3, -1), (4, 1), (4, -1), (5, 1), (5, -1), (8, -1)]      # steps along the bar's rows of threads, and which row
SIDE = [103.0, 157.0]       # x of the body's screws, on both sides
SIDE_Y = 95.0


def grown(outline, by):
    r, half, curve = outline
    return r + by, half + by, curve - by


def plan(outline, y0, y1):
    """The bar's kind of outline, from y0 to y1."""
    r, half, curve = outline
    s = pf.Solid()
    s.add_box([0, y0, Z - half], [X1, y1, Z + half])
    for x, to in ((0.0, 1), (X1, -1)):
        s.add_cyl([x, y0, Z], [x, y1, Z], 2 * r)
        s.add_solid(pf.neck(x, Z, r, half, to, y0, y1, curve))
    return s


def tapered(by=0.0):
    """The band's outline: from the shoulder's round end it narrows in a straight line towards the elbow."""
    def outline(y0, y1):
        s, wedge = plan(grown(BAND, by), y0, y1), pf.Solid()
        r, to = BAND[0] + by, (240.0, BAND[1] + by)
        lean = math.asin(r / math.hypot(*to)) - math.atan2(to[1], to[0])     # the line that touches the round end
        wedge.add_box([0.0, y0, Z - 80.0], [to[0], y1, Z + 80.0])
        for side in (1, -1):
            a = [r * math.sin(lean), y0, Z + side * r * math.cos(lean)]
            b = [to[0], y0, Z + side * to[1]]
            beyond(wedge, (a, b, [a[0], y1, a[2]]), [100.0, (y0 + y1) / 2, Z])
        s.add_solid(wedge)
        return s
    return outline


def half(x):
    """Half the body's width at x."""
    (a, wa), (b, wb) = WIDE
    return wa + (wb - wa) * (x - a) / (b - a)


def disc(x, r, y0, y1):
    s = pf.Solid()
    s.add_cyl([x, y0, Z], [x, y1, Z], 2 * r)
    return s


def cone(a, da, b, db):
    """A solid cone between two points on one axis."""
    big = max(da, db) + 4.0
    s, hollow = pf.Solid(), pf.Solid()
    s.add_cyl(a, b, big)
    hollow.add_cyl(a, b, big)
    hollow.cut_cone(a, da, b, db)
    s.cut_solid(hollow)
    return s


def beyond(solid, points, inside, shift=0.0):
    """Cut off what lies beyond the plane through three points, moved `shift` towards the point `inside`."""
    a, b, c = points
    along, _ = pf._unit(a, b)
    n, _ = pf._unit([0, 0, 0], pf._cross(along, pf._unit(a, c)[0]))
    if sum(k * (q - p) for k, p, q in zip(n, a, inside)) > 0:
        n = [-k for k in n]
    solid.cut_slab(pf.add(a, n, 200.0 - shift), along, pf._cross(n, along), 1000.0, 1000.0, 400.0)


def spot(x, place):
    r, angle = place
    return x + r * math.cos(math.radians(angle)), Z + r * math.sin(math.radians(angle))


def bands():
    """The frame's edge lies on it and is screwed down into it."""
    s = tapered()(FACE - dims.UPPER_THICK + 1.6, FACE)
    s.cut_solid(plan(grown(BAR, AIR), 0.0, 200.0))
    for at in BAND_SCREWS:
        for side in (1, -1):
            s.cut_cyl([at, FACE - 9.0, Z + side * BAND_AT], [at, FACE + 1, Z + side * BAND_AT], TAP)
    return {"skin, upper arm, band": s}


def frames():
    s = tapered(-1.0)(FACE, FLOOR)                            # the groove's floor
    s.cut_solid(plan((45.5, RAIL[0], 62.5), 0.0, 200.0))
    for side in (1, -1):
        a, b = sorted((Z + side * RAIL[0], Z + side * RAIL[1]))
        s.add_box([60.0, FACE, a], [X1 - 44.0, OPEN, b])
    for x in (0.0, X1):                             # round the shoulder's screws and round the motor the rail goes on, as a full ring
        ring = disc(x, 47.4, FACE, OPEN)
        ring.cut_solid(disc(x, 45.5, 0.0, 200.0))
        s.add_solid(ring)
    s.add_box([44.0, FACE, Z - RAIL[1]], [65.4, FLOOR, Z + RAIL[1]])    # what shows between cap and body, with a tunnel for the wires
    s.add_box([44.0, FACE, Z - 12.0], [64.0, OPEN + 1.0, Z + 9.0])
    for step, side in FRAME_ROWS:                   # the feet on the bar
        x, z = dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, Z + side * dims.UPPER_ROW_OFF
        a, b = sorted((z - side * 4.5, Z + side * (RAIL[0] + 0.5)))
        s.add_box([x - 5.5, FACE, a], [x + 5.5, FACE + 9.0, b])
    for x in SIDE:                                  # what the body's screws go into
        for side in (1, -1):
            a, b = sorted((Z + side * (half(x) - 16.5), Z + side * (half(x) - 5.8)))
            s.add_box([x - 5.5, FACE, a], [x + 5.5, SIDE_Y + 4.6, b])
    for x, places in ((0.0, CAP_SCREWS), (X1, DRUM_SCREWS)):
        for p in places:
            at = spot(x, p)
            boss = pf.Solid()
            boss.add_cyl([at[0], FACE, at[1]], [at[0], OPEN, at[1]], 9.0)
            boss.keep_inside(disc(x, 47.4, 0, 200))
            s.add_solid(boss)
    s.cut_solid(disc(X1, MOTOR, 0.0, 200.0))
    for step, side in FRAME_ROWS:
        x, z = dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, Z + side * dims.UPPER_ROW_OFF
        s.cut_cyl([x, FACE - 1, z], [x, 200.0, z], HOLE)
        s.cut_cyl([x, FACE + 5.0, z], [x, 200.0, z], HEAD)              # 5 mm of the screw are in the bar
    for x in SIDE:
        for side in (1, -1):
            s.cut_cyl([x, SIDE_Y, Z + side * half(x)], [x, SIDE_Y, Z + side * (half(x) - 11.0)], INSERT)
            s.cut_cyl([x, SIDE_Y, Z + side * half(x)], [x, SIDE_Y, Z + side * (half(x) - 17.0)], HOLE)
    for x, places in ((0.0, CAP_SCREWS), (X1, DRUM_SCREWS)):
        for p in places:
            at = spot(x, p)
            s.cut_cyl([at[0], FACE + 1.0, at[1]], [at[0], OPEN + 1, at[1]], TAP)
    for at in BAND_SCREWS:
        for side in (1, -1):
            s.cut_cyl([at, FACE - 1, Z + side * BAND_AT], [at, FLOOR + 1, Z + side * BAND_AT], HOLE)
    s.cut_box([30.0, 0.0, Z - 10.0], [70.0, OPEN - 1.0, Z + 7.0])       # the wires' way out from under the cap, and in under the drum
    s.cut_box([235.0, 0.0, Z - 22.5], [264.0, 200.0, Z + 24.4])
    s.cut_box([224.0, FLOOR, Z + 20.0], [266.0, 200.0, Z + 30.0])
    return {"skin, upper arm, frame": s}


def post(shell, x, place, top, inside):
    """A screw's way through a shell that is put on along the arm's Y: a post down to the frame, the head sunk in it."""
    at = spot(x, place)
    s = pf.Solid()
    s.add_cyl([at[0], OPEN + 0.2, at[1]], [at[0], top - 0.5, at[1]], 9.6)
    s.keep_inside(inside)
    shell.add_solid(s)
    return at


def cut_corners(x, top, table):
    """Flat faces round a drum's outer edge, at 45 degrees: planes, by their direction about the
    drum's axis and how far from the axis each meets the outer face."""
    faces = []
    for angle, edge in table:
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        p = pf.add([x, top, Z], out, edge)
        faces.append((p, pf.add(p, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(p, out, 10.0), [0.0, -10.0, 0.0])))
    return faces


CAP_FACES = [(0, 42.0), (-58, 41.0), (58, 45.0), (122, 50.0), (-125, 47.0)]
DRUM_FACES = [(15, 36.0), (78, 41.0), (-52, 39.0), (-112, 43.0), (132, 45.5)]


def cap():
    middle, faces = [0.0, LIP, Z], cut_corners(0.0, CAP, CAP_FACES)
    grow = CAP_OUT - OUT

    def flared(by, start, low, top):
        """Round, and wider above the groove: from OUT to CAP_OUT at 45 degrees."""
        s = disc(0.0, OUT - by, low, start + 0.01)
        s.add_solid(cone([0.0, start, Z], 2 * (OUT - by), [0.0, start + grow, Z], 2 * (CAP_OUT - by)))
        s.add_solid(disc(0.0, CAP_OUT - by, start + grow - 0.01, top))
        return s
    outer, inner, whole = flared(0.0, LIP + 0.01, LIP, CAP), flared(WALL, LIP + 0.8, LIP - 1, CAP - WALL), flared(0.5, LIP + 0.2, LIP, CAP)
    for f in faces:
        beyond(outer, f, middle)
        beyond(whole, f, middle, 0.5)
        beyond(inner, f, middle, WALL)
    outer.cut_solid(inner)
    ats = [post(outer, 0.0, p, CAP, whole) for p in CAP_SCREWS]
    for x, z in ats:
        outer.cut_cyl([x, 0.0, z], [x, 200.0, z], HOLE)
        outer.cut_cyl([x, OPEN + 0.2 + SEAT, z], [x, 200.0, z], HEAD)
    outer.cut_box([30.0, 0.0, Z - 12.6], [80.0, 91.6, Z + 9.6])         # the wires' tunnel
    return {"skin, upper arm, cap": outer}


def top(x):
    """y of the body's main face: highest near the shoulder, falling towards the elbow."""
    return HIGH - (x - 104.0) * 0.068


def body():
    middle = [150.0, LIP, Z]                            # its ends are cut flat at the corners: no points
    at = lambda x, z: (x, top(x), Z + z)
    low, up = (100.0, -half(100.0)), (126.0, half(126.0))       # where the face that rises from the shoulder ends: askew, as in the picture
    faces = [(at(104.0, 0.0), at(104.0, 20.0), at(230.0, 0.0)),                                 # the main face
             (at(*low), at(*up), (58.0, 121.0, Z)),                                             # rising from the shoulder
             (at(233.0, -30.0), at(239.0, 30.0), (253.0, 131.5, Z)),                            # falling to the drum
             (at(108.0, -20.0), at(186.0, -half(186.0)), (72.0, 108.0, Z - half(72.0))),        # the corners where the big faces meet
             (at(117.0, 12.0), at(206.0, half(206.0)), (84.0, 105.0, Z + half(84.0)))]
    for side, (x, _) in ((-1, low), (1, up)):           # the sides, and a sliver along each edge, from nothing to 8 mm
        faces.append(((60.0, LIP, Z + side * half(60.0)), (252.0, LIP, Z + side * half(252.0)), (60.0, HIGH, Z + side * half(60.0))))
        faces.append((at(x, side * (half(x) - 1.5)), at(246.0, side * 22.0), (246.0, 130.0, Z + side * half(246.0))))

    def block(by):
        s = pf.Solid()
        s.add_box([20.0 if by else 48.0, LIP - (1 if by else 0), Z - 60.0], [280.0 if by else 252.0, HIGH + 5.0, Z + 60.0])
        for f in faces:
            beyond(s, f, middle, by)
        return s
    s = block(0.0)
    s.cut_solid(block(WALL))
    for x in SIDE:                                  # pockets for the screws' heads, in both sides
        for side in (1, -1):
            a, b = Z + side * (half(x) - 5.4), Z + side * (half(x) - 1.0)
            s.add_cyl([x, SIDE_Y, a], [x, SIDE_Y, b], 9.8)
            s.cut_cyl([x, SIDE_Y, Z + side * (half(x) - 10.0)], [x, SIDE_Y, Z + side * (half(x) + 10.0)], HOLE)
            s.cut_cyl([x, SIDE_Y, Z + side * (half(x) - 3.4)], [x, SIDE_Y, Z + side * (half(x) + 10.0)], HEAD)
    s.cut_solid(disc(0.0, CAP_OUT + GAP, 0.0, 200.0))
    s.cut_solid(disc(X1, OUT + GAP, 0.0, 200.0))
    return {"skin, upper arm, body": s}


def drum():
    r, middle = OUT, [X1, LIP, Z]
    s, inner, whole = disc(X1, r, LIP, DRUM), disc(X1, r - WALL, LIP - 1, DRUM - WALL), disc(X1, r - 0.5, LIP, DRUM)
    for f in cut_corners(X1, DRUM, DRUM_FACES):
        beyond(s, f, middle)
        beyond(whole, f, middle, 0.5)
        beyond(inner, f, middle, WALL)
    s.cut_solid(inner)
    ring = whole
    ring.cut_solid(disc(X1, MOTOR, -1.0, 200.0))
    ats = [post(s, X1, p, DRUM, ring) for p in DRUM_SCREWS]
    for x, z in ats:
        s.cut_cyl([x, 0.0, z], [x, 200.0, z], HOLE)
        s.cut_cyl([x, OPEN + 0.2 + SEAT, z], [x, 200.0, z], HEAD)
    s.cut_box([240.0, 0.0, Z - 24.0], [266.0, 131.6, Z + 28.6])         # the wires and what holds them, behind the body's end
    return {"skin, upper arm, drum": s}


# ---------------------------------------------------------------- the forearm

F_HALF, F_END = 49.5, 484.7         # half the skin's width, and where it ends: flush with the metal's end wall
F_FACE, F_TOP = 42.5, 44.6          # y: the metal's face towards the upper arm, and the front shell's. The upper arm's metal begins at 47
F_BACK = -51.0                      # y of the back shell's outer face
F_LOW, F_LIP = 25.5, 29.5           # y: the back shell's upper edge and the front shell's lower one, the groove between them
F_RIM = 41.0                        # the back shell's edge round the elbow
F_ELBOW, F_ARC = 52.6, 57.0         # radii about the elbow: where the back shell ends, where the front one begins
F_FORK = 411.0                      # x where the metal widens to hold the motor and gets deeper
F_LAND = ((434.0, F_HALF), (446.0, 37.0))       # the front shell's edge turns in here, clear of the rubber
F_FRONT_X, F_FRONT_Y = [340.0, 376.0], 33.6     # the front shell's screws, on both sides
F_BACK_AT, F_FOOT_AT = (406.0, 42.9), (430.0, 40.0)     # the back shell's screws, and the frame's into the metal
F_RAIL = 7.5                        # y of the frame's underside
F_STRIP = (62.0, 27.0, F_FACE + 1.0)        # the frame's strip across the face reaches under the front shell: to this radius, this far to the sides, this high


def fore_metal(by):
    """The forearm's metal, grown by `by`."""
    y0, y1 = 22.5 - by, 100.0
    s = disc(X1, 40.0 + by, y0, y1)
    s.add_solid(pf.neck(X1, Z, 40.0 + by, 30.0 + by, 1, y0, y1, 40.0 - by))
    s.add_box([X1, y0, Z - 30.0 - by], [F_END + 9, y1, Z + 30.0 + by])
    for side in (1, -1):                            # the two curves that widen it to the fork
        one = pf.Solid()
        one.add_box([366.0, y0, Z], [390.0, y1, Z + side * (38.0 + by)])
        one.cut_cyl([366.0, y0 - 1, Z + side * 70.0], [366.0, y1 + 1, Z + side * 70.0], 2 * (40.0 - by))
        s.add_solid(one)
        one, keep = pf.Solid(), pf.Solid()
        one.add_cyl([414.0, y0, Z + side * 6.0], [414.0, y1, Z + side * 6.0], 2 * (40.0 + by))
        keep.add_box([389.9, y0 - 1, Z], [414.0, y1 + 1, Z + side * 60.0])
        one.keep_inside(keep)
        s.add_solid(one)
        s.add_box([389.9, y0, Z], [414.0, y1, Z + side * 38.0])
    s.add_box([414.0, y0, Z - 46.0 - by], [F_END + 9, y1, Z + 46.0 + by])
    s.add_box([F_FORK - by, 12.5 - by, Z - 46.0 - by], [F_END + 9, y1, Z + 46.0 + by])
    return s


def fore_back():
    middle = [390.0, 0.0, Z]
    faces = []
    for angle, edge in ((180, 25.0), (126, 33.0), (-120, 29.0)):                # round the elbow, at 45 degrees
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        q = pf.add([X1, F_BACK, Z], out, edge)
        faces.append((q, pf.add(q, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(q, out, 10.0), [0.0, 10.0, 0.0])))
    for side, a, b in ((1, 33.0, 17.0), (-1, 37.0, 17.0)):                      # along both edges, wider towards the wrist
        faces.append(((300.0, F_BACK, Z + side * a), (F_END, F_BACK, Z + side * b), (F_END, F_BACK + 31.5, Z + side * (b + 31.5))))

    def block(by, top):
        s = disc(X1, 50.0 - by, F_BACK + by, top)
        s.add_box([X1, F_BACK + by, Z - F_HALF + by], [F_END + (5.0 if by else 0.0), top, Z + F_HALF - by])
        for f in faces:
            beyond(s, f, middle, by)
        return s
    s = block(0.0, F_RIM)
    away = pf.Solid()                               # past the elbow it ends lower, at the groove
    away.add_box([200.0, F_LOW, Z - 60.0], [500.0, 60.0, Z + 60.0])
    away.cut_solid(disc(X1, F_ELBOW, 0.0, 100.0))
    s.cut_solid(away)
    s.cut_solid(block(WALL, 31.0))
    rim = cone([X1, 30.9, Z], 96.0, [X1, 38.3, Z], 2 * 40.6)                    # leaning inwards over the metal's round end
    s.cut_solid(rim)
    s.cut_box([X1, 30.0, Z - 40.6], [400.0, 60.0, Z + 40.6])
    s.cut_solid(disc(X1, 40.6, 30.0, 60.0))
    hook, keep = disc(X1, 42.0, 36.0, F_FACE + 1.7), pf.Solid()                 # a lip over the face, on the far side of the elbow
    hook.cut_solid(disc(X1, 40.6, 30.0, F_FACE + 0.2))
    hook.cut_solid(disc(X1, 36.5, 30.0, 60.0))
    keep.add_box([200.0, 30.0, Z - 18.0], [290.0, 60.0, Z + 18.0])
    hook.keep_inside(keep)
    s.add_solid(hook)
    x, z = F_BACK_AT
    inside = block(0.5, F_LOW)
    for side in (1, -1):
        post = pf.Solid()
        post.add_cyl([x, F_BACK, Z + side * z], [x, F_RAIL - 0.2, Z + side * z], 9.6)
        post.keep_inside(inside)
        s.add_solid(post)
        s.cut_cyl([x, -100.0, Z + side * z], [x, F_RAIL, Z + side * z], HOLE)
        s.cut_cyl([x, -100.0, Z + side * z], [x, F_RAIL - 0.2 - SEAT, Z + side * z], HEAD)
    return {"skin, forearm, back": s}


def fore_front():
    middle = [440.0, F_LIP, Z]
    faces = []
    for side, a in ((1, 34.0), (-1, 28.0)):         # one large face on each edge, where the metal is narrow, and a small bevel after it
        faces.append(((335.0, F_TOP, Z + side * a), (410.0, F_TOP, Z + side * 48.0), (335.0, 37.4, Z + side * F_HALF)))
        faces.append(((300.0, F_TOP, Z + side * 48.1), (400.0, F_TOP, Z + side * 48.1), (300.0, F_TOP - 1.4, Z + side * F_HALF)))

    def block(by):
        s = pf.Solid()
        s.add_box([310.0, F_LIP - (1.0 if by else 0.0), Z - F_HALF + by], [F_END + by, F_TOP - by, Z + F_HALF - by])
        for f in faces:
            beyond(s, f, middle, by)
        return s
    s = block(0.0)
    s.cut_solid(block(WALL))
    inside, low = block(0.5), pf.Solid()
    low.add_box([300.0, 0.0, 0.0], [500.0, F_LIP + 0.6, 400.0])                 # the frame's edge lies there
    inside.cut_solid(low)
    for x in F_FRONT_X:                             # pockets for the screws' heads
        for side in (1, -1):
            a, b = Z + side * (F_HALF - 5.4), Z + side * (F_HALF - 1.0)
            pocket = pf.Solid()
            pocket.add_cyl([x, F_FRONT_Y, a], [x, F_FRONT_Y, b], 9.8)
            pocket.keep_inside(inside)
            s.add_solid(pocket)
            s.cut_cyl([x, F_FRONT_Y, Z + side * 35.0], [x, F_FRONT_Y, Z + side * 60.0], HOLE)
            s.cut_cyl([x, F_FRONT_Y, Z + side * (F_HALF - 3.4)], [x, F_FRONT_Y, Z + side * 60.0], HEAD)
    (xa, za), (xb, zb) = F_LAND
    for side in (1, -1):
        land = pf.Solid()                           # bare metal where the rubber lands
        land.add_box([420.0, 0.0, Z + side * zb], [500.0, 100.0, Z + side * 60.0])
        beyond(land, ((xa, 0.0, Z + side * za), (xb, 0.0, Z + side * zb), (xa, 50.0, Z + side * za)), [480.0, 50.0, Z + side * 58.0])
        s.cut_solid(land)
    s.cut_solid(disc(X1, F_ARC, 0.0, 100.0))
    under, keep = disc(X1, F_STRIP[0] + 0.4, 0.0, F_STRIP[2] + 0.2), pf.Solid()                  # room for the frame's strip
    keep.add_box([X1, F_FACE - 5.0, Z - F_STRIP[1] - 0.4], [400.0, 100.0, Z + F_STRIP[1] + 0.4])
    under.keep_inside(keep)
    s.cut_solid(under)
    return {"skin, forearm, front": s}


def fore_frame():
    s = pf.Solid()
    for side in (1, -1):
        span = lambda x0, x1, y0, y1, a, b: s.add_box([x0, y0, Z + side * a], [x1, y1, Z + side * b])
        span(330.0, 436.0, F_RAIL, F_LIP + 0.4, 38.6, F_HALF - WALL - 0.2)      # the rail, inside the back shell's edge
        span(424.0, 436.0, F_RAIL, 14.0, 35.8, 40.0)
        for x in F_FRONT_X:
            span(x - 6.0, x + 6.0, 23.5, 36.9, 31.0, F_HALF - 5.8)
    arc = disc(X1, F_ARC - 0.4, F_LOW - 2.0, F_STRIP[2])                      # the groove round the elbow, right across the face
    arc.cut_solid(disc(X1, F_ELBOW + 0.4, 0.0, 100.0))
    keep = pf.Solid()
    keep.add_box([X1, 0.0, Z - F_HALF + WALL + 0.2], [400.0, 100.0, Z + F_HALF - WALL - 0.2])
    arc.keep_inside(keep)
    s.add_solid(arc)
    strip, keep = disc(X1, F_STRIP[0], F_FACE + 0.1, F_STRIP[2]), pf.Solid()
    keep.add_box([X1, 0.0, Z - F_STRIP[1]], [400.0, 100.0, Z + F_STRIP[1]])
    strip.keep_inside(keep)
    s.add_solid(strip)
    s.cut_solid(disc(X1, F_ELBOW + 0.4, 0.0, 100.0))
    metal, over = fore_metal(AIR), pf.Solid()
    over.add_box([200.0, F_FACE + 0.1, 0.0], [600.0, 200.0, 400.0])
    metal.cut_solid(over)
    s.cut_solid(metal)
    for side in (1, -1):
        x, z = F_FOOT_AT
        s.cut_cyl([x, 0.0, Z + side * z], [x, 20.0, Z + side * z], HOLE)
        x, z = F_BACK_AT
        s.cut_cyl([x, 0.0, Z + side * z], [x, F_RAIL + 5.0, Z + side * z], INSERT)
        s.cut_cyl([x, 0.0, Z + side * z], [x, F_RAIL + 9.0, Z + side * z], HOLE)
        for x in F_FRONT_X:
            s.cut_cyl([x, F_FRONT_Y, Z + side * F_HALF], [x, F_FRONT_Y, Z + side * (F_HALF - 11.0)], INSERT)
            s.cut_cyl([x, F_FRONT_Y, Z + side * F_HALF], [x, F_FRONT_Y, Z + side * (F_HALF - 15.0)], HOLE)
    out = {}
    for name, a, b in (("upper", Z + 0.1, 400.0), ("lower", 0.0, Z - 0.1)):
        piece, keep = pf.Solid(), pf.Solid()
        keep.add_box([200.0, 0.0, a], [600.0, 200.0, b])
        piece.add_solid(s)
        piece.keep_inside(keep)
        out[f"skin, forearm, frame, {name}"] = piece
    return out


def fore_collar():
    """The forearm's half of the joint to the wrist: a dark plate over the end wall, with the wall's screw heads sunk in it."""
    s = pf.Solid()
    s.add_box([F_END + 0.3, F_BACK + 1.6, Z - F_HALF + 1.6], [J_FACE, F_FACE, Z + F_HALF - 1.6])
    middle = [486.0, 0.0, Z]
    for side, b in ((1, 17.0), (-1, 17.0)):         # the back shell's edges go on
        beyond(s, ((480.0, F_BACK, Z + side * b), (500.0, F_BACK, Z + side * b), (480.0, F_BACK + 31.5, Z + side * (b + 31.5))), middle, 1.4)
    for side in (1, -1):                            # beside the bare metal it keeps within that
        s.cut_box([480.0, F_LOW - 1.0, Z + side * 45.0], [500.0, 60.0, Z + side * 60.0])
    s.cut_cyl([400.0, 0.0, Z], [500.0, 0.0, Z], 2 * 36.0)
    for y, z in ((36.0, 41.0), (18.0, 41.0), (33.5, 31.5)):
        for side in (1, -1):
            s.cut_cyl([400.0, y, Z + side * z], [500.0, y, Z + side * z], 6.6)
    return {"skin, forearm, collar": s}


def fore_screws():
    out = []
    for side in (1, -1):
        out.append(([F_FOOT_AT[0], F_RAIL, Z + side * F_FOOT_AT[1]], [0.0, 1.0, 0.0]))
        out.append(([F_BACK_AT[0], F_RAIL - 0.2 - SEAT, Z + side * F_BACK_AT[1]], [0.0, 1.0, 0.0]))
        out += [([x, F_FRONT_Y, Z + side * (F_HALF - 3.4)], [0.0, 0.0, -float(side)]) for x in F_FRONT_X]
    return out


# ---------------------------------------------------------------- the wrist's first half

J_FACE = 488.4                      # x where the forearm's dark plate ends; the wrist begins 2 mm on
W_X, W_BACK = 552.0, 490.4          # the bend's axis, and where the wrist's skin begins
W_ROUND, W_HALF = 43.0, 41.5        # the body's radius round that axis, and half its width
W_TOP, W_BAND = -55.0, -49.2        # y: where the body begins, and the dark band before it ends. The second half's metal is at -47
W_SEAM, W_CAP, W_END = -126.0, -130.0, -147.0       # y: the body's outer end, the cap's beginning, its face
W_LEAN = 0.035                      # how much the flat sides lean in, for each mm outwards
W_CAP_SCREWS = [(571.0, 23.0), (524.0, 27.0)]       # x, and how far to both sides


def wrist_block(by, y0, y1, lean=W_LEAN):
    """The body's outline, `by` smaller, between two levels: a round end, a neck back to the forearm, and flat faces that lean in."""
    s = pf.Solid()
    s.add_cyl([W_X, y0, Z], [W_X, y1, Z], 2 * (W_ROUND - by))
    s.add_box([W_BACK + by, y0, Z - W_HALF + by], [W_X, y1, Z + W_HALF - by])
    middle = [W_X - 10.0, -60.0, Z]
    for angle, far, more in ((90, W_HALF, 1.0), (-90, W_HALF, 1.0), (32, 41.6, 1.3), (-32, 41.6, 1.3), (180, W_X - W_BACK, 2.6)):
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        p = pf.add([W_X, W_TOP, Z], out, far)
        beyond(s, (p, pf.add(p, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(p, out, -50.0 * lean * more), [0.0, -50.0, 0.0])), middle, by)
    for side, a, b in ((1, 530.0, 23.0), (-1, 528.0, 30.0)):            # large corner faces on the neck, from nothing at the joint
        beyond(s, ((W_BACK, -62.0, Z + side * W_HALF), (a, W_END, Z + side * 38.3), (W_BACK + 4.0, W_END, Z + side * b)), middle, by)
    return s


def wrist_metal():
    """The bracket, grown by AIR."""
    r, wide = dims.J4_LEG_END + AIR, dims.LEG / 2 + AIR
    s = tongue(r, wide, -44.0, W_BACK - 5.0, 502.0 + AIR)
    s.add_box([W_BACK - 5.0, -64.0 - AIR, Z - wide], [W_X, -40.0, Z + wide])
    s.add_cyl([W_X, -64.0 - AIR, Z], [W_X, -40.0, Z], 2 * wide)
    return s


def wrist_body():
    s = wrist_block(0.0, W_SEAM, W_TOP)
    s.cut_solid(wrist_block(WALL, W_SEAM - 1.0, W_TOP + 1.0))
    s.cut_solid(wrist_metal())
    s.cut_box([491.7, -69.0, Z - 15.6], [501.0, -64.0, Z - 6.4])        # the earth lug
    return {"skin, wrist 1, body": s}


def wrist_cap():
    middle, faces = [W_X - 10.0, W_CAP, Z], []
    for angle, edge in ((180, 49.0), (0, 27.0), (62, 31.0), (-62, 28.0), (118, 36.0), (-118, 41.0)):
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        p = pf.add([W_X, W_END, Z], out, edge)
        faces.append((p, pf.add(p, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(p, out, 10.0), [0.0, 10.0, 0.0])))

    def shape(by, y0, y1):
        s = wrist_block(by, y0, y1)
        for f in faces:
            beyond(s, f, middle, by)
        return s
    s = shape(0.0, W_END, W_CAP)
    s.cut_solid(shape(WALL, W_END + WALL, W_CAP + 1.0))
    inside = shape(0.5, W_END + 0.5, W_CAP)
    for x, z in W_CAP_SCREWS:
        for side in (1, -1):
            post = pf.Solid()
            post.add_cyl([x, W_END, Z + side * z], [x, W_CAP - 0.2, Z + side * z], 9.6)
            post.keep_inside(inside)
            s.add_solid(post)
            s.cut_cyl([x, W_END - 1, Z + side * z], [x, W_CAP, Z + side * z], HOLE)
            s.cut_cyl([x, W_END - 1, Z + side * z], [x, W_CAP - 1.0 - SEAT, Z + side * z], HEAD)
    return {"skin, wrist 1, cap": s}


def wrist_seam():
    s = wrist_block(1.4, W_CAP, W_SEAM)
    s.add_solid(wrist_block(WALL + 0.2, W_SEAM - 0.1, W_SEAM + 2.6))                # goes up inside the body
    s.cut_solid(wrist_block(6.0, W_CAP - 1.0, W_SEAM + 4.0))
    keep = wrist_block(WALL + 0.2, W_CAP, W_SEAM + 2.6)
    for x, z in W_CAP_SCREWS:
        for side in (1, -1):
            boss = pf.Solid()
            boss.add_cyl([x, W_CAP, Z + side * z], [x, W_SEAM + 2.6, Z + side * z], 9.0)
            boss.add_box([x - 4.5, W_CAP, Z + side * z], [x + 4.5, W_SEAM + 2.6, Z + side * 45.0])
            boss.keep_inside(keep)
            s.add_solid(boss)
    for x, z in W_CAP_SCREWS:
        for side in (1, -1):
            s.cut_cyl([x, W_CAP - 1.0, Z + side * z], [x, W_SEAM + 4.0, Z + side * z], TAP)
    s.cut_box([502.0, W_CAP - 1.0, Z - 24.5], [515.0, 0.0, Z + 21.5])               # the wires' clamp
    return {"skin, wrist 1, seam": s}


def tongue(r, wide, start, x0, x1):
    """The bracket's leg on the forearm: from a width it narrows to a round end about the forearm's axis."""
    way = math.atan2(wide, start) - math.acos(r / math.hypot(start, wide))
    s = pf.Solid()
    s.add_box([x0, start, Z - wide], [x1, r * math.cos(way), Z + wide])
    for side in (1, -1):
        a, b = [x0, r * math.cos(way), Z + side * r * math.sin(way)], [x0, start, Z + side * wide]
        beyond(s, (a, b, [x1, a[1], a[2]]), [(x0 + x1) / 2, start / 2, Z])
    s.add_cyl([x0, 0.0, Z], [x1, 0.0, Z], 2 * r)
    s.add_box([x0, W_TOP, Z - wide], [x1, start + 0.01, Z + wide])
    return s


def wrist_joint():
    r, wide, start = dims.J4_LEG_END, dims.LEG / 2, -44.0
    s = tongue(r + 8.0, W_HALF - 1.4, start, W_BACK, W_BACK + 4.0)                  # the collar, in two steps
    s.add_solid(tongue(r + 3.4, W_HALF - 2.4, start, W_BACK, 499.4))
    band = wrist_block(1.4, W_TOP, W_BAND, 0.0)
    band.cut_solid(wrist_block(3.6, W_TOP - 1.0, W_BAND + 1.0, 0.0))
    clear = pf.Solid()                              # beside the collar only
    clear.add_box([480.0, -80.0, 0.0], [497.0, 0.0, 400.0])
    band.cut_solid(clear)
    s.add_solid(band)
    metal = wrist_metal()
    s.cut_solid(metal)
    return {"skin, wrist 1, joint": s}


def wrist_screws():
    return [([x, W_CAP - 1.0 - SEAT, Z + side * z], [0.0, 1.0, 0.0]) for x, z in W_CAP_SCREWS for side in (1, -1)]


# ---------------------------------------------------------------- the wrist's second half

V_ROUND, V_TOP, V_LOW = 40.0, 38.6, -46.8       # radius about the bend's axis; y of the shell's top and of its lower edge
V_FRONT = 600.0                                 # x where the shell ends, against the bracket's head
V_WAIST = ((568.0, 38.6), (600.0, 36.5))        # half its width: x, and the width there. At the full bend the first half passes the front end
V_HEAD, V_MOTOR = 37.5, 35.0                    # the bracket's head and the motor: radii
V_COLLAR = (607.5, 626.6, 39.2)                 # the collar: from x to x, and its radius
V_NECK = (600.6, 36.6)                          # its neck: from this x, and its radius
V_FLOOR = ((524.2, 23.5), (536.3, 32.8))        # the bevelled corners of the bracket's floor: x, and half its width there


def tip_shell():
    middle, (xa, wa), (xb, wb) = [570.0, 0.0, Z], *V_WAIST
    faces = []
    for side in (1, -1):
        faces.append(((xa, V_LOW, Z + side * wa), (xb, V_LOW, Z + side * wb), (xa, V_TOP, Z + side * wa)))
        faces.append(((580.0, V_LOW, Z + side * 37.4), (xb, V_LOW, Z + side * 34.0), (xb, -22.0, Z + side * wb)))           # and slimmer still low down
    for side, a, b, c, d in ((1, 26.0, 27.0, 19.0, 16.0), (-1, 20.0, 21.0, 23.0, 14.0)):                                    # large faces along the top
        faces.append(((530.0, V_TOP, Z + side * a), (530.0, b, Z + side * 38.6), (xb, V_TOP, Z + side * d)))
    for angle, edge, drop in ((180, 17.0, 26.0), (128, 27.0, 14.0), (-128, 24.0, 17.0)):                                    # and round the back
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        q = pf.add([W_X, V_TOP, Z], out, edge)
        faces.append((q, pf.add(q, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add([W_X, V_TOP - drop, Z], out, V_ROUND), [0.0, 0.0, 0.0])))

    def block(by):
        s = pf.Solid()
        s.add_cyl([W_X, V_LOW - (1.0 if by else 0.0), Z], [W_X, V_TOP - by, Z], 2 * (V_ROUND - by))
        s.add_box([W_X, V_LOW - (1.0 if by else 0.0), Z - wa + by], [V_FRONT + (1.0 if by else 0.0), V_TOP - by, Z + wa - by])
        for f in faces:
            beyond(s, f, middle, by)
        return s
    s = block(0.0)
    s.cut_solid(block(WALL))
    s.cut_cyl([553.0, 0.0, Z], [V_FRONT + 1, 0.0, Z], 2 * (V_MOTOR + 0.3))                                                  # the motor, and its way in
    s.cut_box([553.0, V_LOW - 1, Z - V_MOTOR - 0.3], [V_FRONT + 1, 0.0, Z + V_MOTOR + 0.3])
    (xa, wa), (xb, wb) = V_FLOOR                                                                                            # the bracket's floor
    floor = pf.Solid()
    floor.add_box([xa, V_LOW - 1, Z - wb], [V_FRONT + 1, -37.0, Z + wb])
    for side in (1, -1):
        beyond(floor, ((xa, -40.0, Z + side * wa), (xb, -40.0, Z + side * wb), (xa, -50.0, Z + side * wa)), middle)
    s.cut_solid(floor)
    return {"skin, wrist 2, shell": s}


def tip_head(r, wide, x0, x1, low):
    """The outline of the bracket's head: round, narrowing downwards to the floor's width."""
    start = -47.0
    way = math.atan2(wide, start) - math.acos(r / math.hypot(start, wide))
    s = pf.Solid()
    s.add_box([x0, start, Z - r - 5.0], [x1, r * math.cos(way), Z + r + 5.0])
    for side in (1, -1):
        a, b = [x0, r * math.cos(way), Z + side * r * math.sin(way)], [x0, start, Z + side * wide]
        beyond(s, (a, b, [x1, a[1], a[2]]), [(x0 + x1) / 2, start / 2, Z])
    s.add_cyl([x0, 0.0, Z], [x1, 0.0, Z], 2 * r)
    s.cut_box([x0 - 1, -100.0, Z - 100.0], [x1 + 1, low, Z + 100.0])
    return s


def tip_collar():
    x0, x1, r = V_COLLAR
    s = tip_head(r, 34.2, x0, x1, V_LOW)
    s.add_solid(tip_head(V_NECK[1], 34.0, V_NECK[0], x0 + 1.0, V_LOW))
    metal = tip_head(V_HEAD + 0.3, 32.8, 609.2, 624.2, -60.0)
    metal.add_box([V_NECK[0] - 1, -60.0, Z - 32.8], [624.2, -30.0, Z + 32.8])
    s.cut_solid(metal)
    s.cut_cyl([V_NECK[0] - 1, 0.0, Z], [x1 + 1, 0.0, Z], 2 * (V_MOTOR + 0.3))
    return {"skin, wrist 2, collar": s}


# ---------------------------------------------------------------- the shoulder

H_OUT = 58.0                                    # half the body's width, and the arch's radius about the shoulder's axis
H_BACK, H_FRONT, H_RIM = -70.0, 32.0, 37.0      # y: the body's back, its front edge, and the dark rim's
H_LOW, H_FOOT = 142.0, 137.5                    # z: the body's lower edge, and the dark foot's: the base's screws reach 135.3
H_METAL = 55.0 + AIR                            # the bracket: half its width, and its round top
# flat faces towards the back: direction about the shoulder's axis, distance from it at the back, and how much it grows per mm forwards
H_FACES = [(28.0, 51.0, 0.085), (68.0, 50.2, 0.095), (112.0, 50.6, 0.090), (152.0, 50.2, 0.095),       # long ones, out of the arch
           (0.0, 49.0, 0.60), (180.0, 47.5, 0.65), (46.0, 43.5, 0.70), (92.0, 40.5, 0.80), (136.0, 42.0, 0.74)]    # round the back


def shoulder_block(by, front, low):
    middle = [0.0, 0.0, Z]
    s = pf.Solid()
    s.add_cyl([0.0, H_BACK + by, Z], [0.0, front, Z], 2 * (H_OUT - by))
    s.add_box([-H_OUT + by, H_BACK + by, low], [H_OUT - by, front, Z])
    s.cut_box([-100.0, -100.0, low - 100.0], [100.0, 100.0, low])
    for angle, edge, grows in H_FACES:
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        q = pf.add([0.0, H_BACK, Z], out, edge)
        beyond(s, (q, pf.add(q, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(q, out, 10.0 * grows), [0.0, 10.0, 0.0])), middle, by)
    return s


def shoulder_metal():
    s = pf.Solid()
    s.add_box([-H_METAL, -41.0 - AIR, 100.0], [H_METAL, 60.0, 156.3 + AIR])
    s.add_box([-H_METAL, 20.5 - AIR, 100.0], [H_METAL, 60.0, Z])
    s.add_cyl([0.0, 20.5 - AIR, Z], [0.0, 60.0, Z], 2 * H_METAL)
    return s


def shoulder_body():
    s = shoulder_block(0.0, H_FRONT, H_LOW)
    s.cut_solid(shoulder_block(WALL, H_FRONT + 1.0, H_LOW - 1.0))
    s.cut_solid(shoulder_metal())
    return {"skin, shoulder, body": s}


def shoulder_joint():
    s = shoulder_block(1.0, H_RIM, H_FOOT)                  # the rim and the foot, 1 mm behind the body's face
    upper = shoulder_block(-5.0, H_FRONT + 0.3, H_LOW - 0.3)
    s.cut_solid(upper)
    s.cut_solid(shoulder_block(1.0 + WALL, H_RIM + 1.0, H_FOOT - 1.0))
    s.cut_solid(shoulder_metal())
    return {"skin, shoulder, joint": s}


# ---------------------------------------------------------------- the base

G_SHAPE = [(15.0, 83.4, 90.2), (36.0, 85.0, 91.2), (84.0, 76.4, 85.4), (131.8, 74.0, 84.0), (134.8, 62.0, 72.5)]      # z, half the width, and from the axis to a
                                                # corner's face. The upper arm passes the top at 136.4
G_HEADS = 133.6                                 # the top's underside over the screw heads
G_HOLE, G_RING, G_BAY = 57.5, 60.5, (55.0, 16.0)        # radii of the hole for the stop's key and of the ring round it; the bay round the rubber: x and radius
G_WIRE = (18.5, 5.6)                            # the cable: z, and the notch's radius


def tower(shape, by):
    """Eight-sided, from one height to the next; `by` inside the shape, and then open below."""
    s = pf.Solid()
    for k, ((z0, w0, c0), (z1, w1, c1)) in enumerate(zip(shape, shape[1:])):
        low, high = z0 - (1.0 if by and not k else 0.0), z1 - (by if k == len(shape) - 2 else 0.0)
        part = pf.Solid()
        part.add_box([-100.0, -100.0, low], [100.0, 100.0, high])
        for i in range(8):
            a, b = (c0, c1) if i % 2 else (w0, w1)
            out = [math.cos(math.pi * i / 4), math.sin(math.pi * i / 4), 0.0]
            q = pf.add([0.0, 0.0, z0], out, a)
            beyond(part, (q, pf.add(q, [-out[1], out[0], 0.0], 10.0), pf.add([0.0, 0.0, z1], out, b)), [0.0, 0.0, (z0 + z1) / 2], by)
        s.add_solid(part)
    return s


def notch(s):
    z, r = G_WIRE
    s.cut_cyl([-110.0, 0.0, z], [-60.0, 0.0, z], 2 * r)
    s.cut_box([-110.0, -r, 0.0], [-60.0, r, z])


def base_top(s):
    """What the top leaves free: the screw heads under it, the hole, the bay."""
    for x in (-1, 1):
        for y in (-1, 1):
            s.cut_cyl([45.0 * x, 45.0 * y, 120.0], [45.0 * x, 45.0 * y, G_HEADS], 15.0)
    s.cut_cyl([G_BAY[0], 0.0, 120.0], [G_BAY[0], 0.0, 140.0], 2 * G_BAY[1])


def base_body():
    s = tower(G_SHAPE, 0.0)
    s.cut_solid(tower(G_SHAPE, WALL))
    s.cut_cyl([0.0, 0.0, 120.0], [0.0, 0.0, 140.0], 2 * G_RING + 0.4)
    base_top(s)
    notch(s)
    return {"skin, base, body": s}


def base_dark():
    top = G_SHAPE[-1][0]
    ring = pf.Solid()
    ring.add_cyl([0.0, 0.0, top - WALL], [0.0, 0.0, top], 2 * G_RING)
    ring.cut_cyl([0.0, 0.0, 120.0], [0.0, 0.0, 140.0], 2 * G_HOLE)
    base_top(ring)
    z, w, c = G_SHAPE[0]
    foot = tower([(12.0, w - 1.5, c - 1.5), (z - 0.2, w - 1.5, c - 1.5)], 0.0)
    foot.cut_solid(tower([(12.0, w - 1.5, c - 1.5), (z + 3.0, w - 1.5, c - 1.5)], WALL))
    notch(foot)
    return {"skin, base, ring": ring, "skin, base, foot": foot}


# ---------------------------------------------------------------- all of it

def screws():
    """Every screw of the upper arm's skin, M3 x 10: (the point under its head, the way it goes in)."""
    out, down = [], [0.0, -1.0, 0.0]
    for step, side in FRAME_ROWS:
        out.append(([dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, FACE + 5.0, Z + side * dims.UPPER_ROW_OFF], down))
    out += [([x, FLOOR, Z + side * BAND_AT], down) for x in BAND_SCREWS for side in (1, -1)]
    out += [([x, SIDE_Y, Z + side * (half(x) - 3.4)], [0.0, 0.0, -float(side)]) for x in SIDE for side in (1, -1)]
    for x, places in ((0.0, CAP_SCREWS), (X1, DRUM_SCREWS)):
        out += [([spot(x, p)[0], OPEN + 0.2 + SEAT, spot(x, p)[1]], down) for p in places]
    return out


def screw_bodies(places):
    s = {}
    for i, (at, into) in enumerate(places, 1):
        s[i] = pf.Solid()
        s[i].add_cyl(pf.add(at, into, -3.0), at, 5.5)
        s[i].add_cyl(at, pf.add(at, into, 10.0), 3.0)
    return s


SECTIONS = {        # what each section's skin is drawn by: the white parts, the dark ones, the screws
    "upper arm": (lambda: {**bands(), **cap(), **body(), **drum()}, frames, screws),
    "forearm": (lambda: {**fore_front(), **fore_back()}, lambda: {**fore_frame(), **fore_collar()}, fore_screws),
    "wrist 1": (lambda: {**wrist_body(), **wrist_cap()}, lambda: {**wrist_seam(), **wrist_joint()}, wrist_screws),
    "wrist 2": (tip_shell, tip_collar, lambda: []),
    "shoulder": (shoulder_body, shoulder_joint, lambda: []),
    "base": (base_body, base_dark, lambda: []),
}


def build(*sections):
    """Draw the named sections, or all of them."""
    for name in sections or SECTIONS:
        light, dark, _ = SECTIONS[name]
        pf.draw(light(), "White")
        pf.draw(dark(), "Black")
