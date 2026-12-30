"""The printed skin, drawn round the metal: the base's, the shoulder's, the upper arm's,
the forearm's and the wrist's.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes each part's STEP file beside its script.

The look follows the owner's reference picture: closed bodies with a few large flat faces, round at the joints, one dark groove where
two bodies meet. Nothing here carries load (docs/mechanics.md, "The skin"). How it is held, split, printed and cooled: docs/skin.md.
docs/skin.md also says which section has lights and a fan.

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

Where two sections meet, the white body ends flat, the metal shows with its black screws, and the next section begins. Dark pieces are only
there to hold white ones (owner, 2026-12-24).

The wrist's first half, round the wrist's bend:
  body      white, faceted like the elbow's drum, narrowing outwards
  cap       white, over the joint's plugs
  seam      dark, between body and cap, which screws into it

The wrist's second half, round the last joint's motor:
  shell     white, one closed piece, round about the bend's axis at the back. It is slimmer towards the front, where it passes the first half
            when the wrist is bent: 2 mm of air at 107 degrees, none left at 110

The base's skin, round the four posts:
  front     white, three sides and the top, eight-sided, steep above and wider below. Four feet on the base plate; seats for two light boards.
            It stays inside the bolts to the bench. The bench's wires come in at its rear corner on the open side
  back      white, the cover over the control board, with an opening under it. Four screws from behind, into the front

The shoulder's skin, over the bracket and the motor from behind:
  body      white, one closed arch. Round where it meets the upper arm, it turns into large flat faces towards the back. The metal's face
            towards the upper arm stays bare: the upper arm's stops pass it at 1.5 mm. At the back it goes round the corner with the upper stop screw

Every screw is M3 x 10. To run it through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import importlib
import math
import sys
import tomllib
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
WIDE = ((60.0, 45.8), (252.0, 34.0))     # half the body's width: x, and the width there
BAND = (53.0, 33.0, 55.0)   # the band's outline: it stands 3 mm proud of the shells, so that the groove's dark floor shows all round
FLOOR, LIP, OPEN = 79.6, 86.0, 90.0      # y: the groove's floor, where the shells begin, the top of the frame's rail inside them
INNER = 25.0                # the frame begins so far from the bar's middle
RAIL = (56.0, 0.6, 2.2, 89.4)       # the rail along the body's inside: x where it begins, its air to the body's wall, how thick, y of its top. The body's edge ends 3 mm below that, so nothing falls or looks straight in
PAST = (128.0, 186.0, 2.0, 3.6)     # beside the elbow's T board, from and to along x, everything in the frame stands so much further out below and above: it has to come off past that board
MARK_ROOM = (244.4, 264.8, 161.8, 172.8)    # round the ear that holds the elbow mark's sensor on the bar: from and to along x and z
HEAT_ROOM = (203.0, 220.2, 165.2, 172.0, 90.2)      # round the second temperature sensor and its wires: the same, and up to this y
BAND_SCREWS, BAND_AT = [70.0, 122.0, 144.5, 170.0, 230.0], (29.8, 31.3)     # x, and how far from the bar's middle: the second beside the T board above, where the frame stands further out
SPLIT = (137.0, 152.0, 0.1) # x where the frame is in two and where the band is, as neither fits the printer whole; half the gap. Between the two the frame's elbow half holds the band's
                            # shoulder half, so that each bridges the other's joint
GAP = 4.0                   # the groove between body and cap, and body and drum
DRUM, CAP, HIGH = 146.0, 128.0, 144.0    # y of the three outer faces
HOLE, TAP, HEAD, INSERT = 3.4, 2.8, 6.2, 4.7        # M3: free, screwed into plastic, its head, a heat-set insert
SEAT = 3.0                  # plastic under a screw's head
CAP_SCREWS = [(43.0, a) for a in (90, 210, 330)]    # radius and angle about the shoulder's axis
DRUM_SCREWS = [(44.7, a) for a in (60, 120, 240, 300)]
MOTOR = 40.9                # radius that stays clear of the elbow joint's body
TIE_ROOM = (88.5, 91.9, 200.0, 203.6)       # a notch in the foot at x 90, up into the room for its screw's head, past the tie round the camera's plug: from and to along x and z
FRAME_ROWS = [(1, 1), (1, -1), (2, 1), (7, 1), (7, -1), (8, 1)]        # steps along the bar's rows of threads, and which row: three for each half
PIN_ROOM = 4.0              # all round the middle of a zero pin
UNDER = 4.0                 # plastic under the heads that hold the frame on the bar: 6 mm of the screw are in the metal
SIDE = [103.0, 213.5]       # x of the body's screws, on both sides: past the T board's plugs
SIDE_Y = 95.0
TUNNEL = 91.0               # y of its roof: the wires come over the frame here, out from under the cap
U_LIGHTS = ((170.0, 114.0), (150.0, 191.0, -20.0), 94.2)         # the two light boards: in the lower side, x and y; in the main face, x, z and the degrees it lies askew. And y of the eye below the first, between the air's slots
U_SLOTS = [([84.0], [101.0, 106.6, 112.2, 117.8], 11.0), ([125.5, 158.5, 191.5], [98.5, 104.1], 14.5)]       # the air's ways through the lower side: x of their middles, y of each, half their length;
U_OUT = (212.0, [190.8, 196.4, 202.0, 207.6, 213.2], 20.0)      # and through the main face near the elbow: x, z of each. So there is a low and a high way however the arm stands, and none looks up
U_PIN = 10.0                # the way through the skin for a long zero pin: the cap for the shoulder's, the wrist's second half for J4's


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


def band_at(x, side):
    """How far from the bar's middle a screw of the band sits."""
    return BAND_AT[side > 0 and PAST[0] < x < PAST[1]]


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
            s.cut_cyl([at, FACE - 9.0, Z + side * band_at(at, side)], [at, FACE + 1, Z + side * band_at(at, side)], TAP)
    return halves("skin, upper arm, band", s, SPLIT[1])


def halves(name, s, x):
    """Cut in two across the arm: its end at the shoulder and its end at the elbow."""
    out = {}
    for end, lo, hi in (("shoulder end", -200.0, x - SPLIT[2]), ("elbow end", x + SPLIT[2], 500.0)):
        keep = pf.Solid()
        keep.add_box([lo, 0.0, 0.0], [hi, 200.0, 400.0])
        half_ = pf.Solid()
        half_.add_solid(s)
        half_.keep_inside(keep)
        out[f"{name}, {end}"] = half_
    return out


def frames():
    s = tapered(-1.0)(FACE, FLOOR)                            # the groove's floor
    s.cut_solid(plan((45.5, INNER, 62.5), 0.0, 200.0))
    s.cut_box([PAST[0], 0.0, Z - INNER - PAST[2]], [PAST[1], 200.0, Z + INNER + PAST[3]])
    start, air, thick, top_ = RAIL
    for side in (1, -1):
        rail = [half(x) - WALL - air - k for x, k in ((start, 0.0), (X1 - 44.0, 0.0), (X1 - 44.0, thick), (start, thick))]
        s.add_solid(pf.prism([[x, FACE, Z + side * z] for x, z in zip((start, X1 - 44.0, X1 - 44.0, start), rail)], [0.0, 1.0, 0.0], top_ - FACE))
    for x in (0.0, X1):                             # round the shoulder's screws and round the motor the rail goes on, as a full ring
        ring = disc(x, 47.4, FACE, OPEN)
        ring.cut_solid(disc(x, 45.5, 0.0, 200.0))
        s.add_solid(ring)
    s.add_box([44.0, FACE, Z - INNER - 2.2], [65.4, FLOOR, Z + INNER + 2.2])    # what shows between cap and body, with a tunnel for the wires
    s.add_box([44.0, FACE, Z - 12.0], [64.0, TUNNEL + 2.0, Z + 9.0])
    for step, side in FRAME_ROWS:                   # the feet on the bar
        x, z = dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, Z + side * dims.UPPER_ROW_OFF
        a, b = sorted((z - side * 4.5, Z + side * (INNER + 0.5)))
        s.add_box([x - 5.5, FACE, a], [x + 5.5, FACE + 9.0, b])
    s.cut_box([TIE_ROOM[0], 0.0, TIE_ROOM[2]], [TIE_ROOM[1], 200.0, TIE_ROOM[3]])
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
        s.cut_cyl([x, FACE + UNDER, z], [x, 200.0, z], HEAD)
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
            s.cut_cyl([at, FACE - 1, Z + side * band_at(at, side)], [at, FLOOR + 1, Z + side * band_at(at, side)], HOLE)
            s.cut_cyl([at, FLOOR, Z + side * band_at(at, side)], [at, 200.0, Z + side * band_at(at, side)], HEAD + 0.4)
    s.cut_box([MARK_ROOM[0], 0.0, MARK_ROOM[2]], [MARK_ROOM[1], 200.0, MARK_ROOM[3]])
    s.cut_box([HEAT_ROOM[0], 0.0, HEAT_ROOM[2]], [HEAT_ROOM[1], HEAT_ROOM[4], HEAT_ROOM[3]])
    s.cut_box([30.0, 0.0, Z - 10.0], [70.0, TUNNEL, Z + 7.0])           # the wires' way out from under the cap, and in under the drum
    s.cut_box([235.0, 0.0, Z - 22.5], [264.0, 200.0, Z + 24.4])
    s.cut_box([224.0, FLOOR, Z + 20.0], [266.0, 200.0, Z + 30.0])
    past = disc(0.0, dims.ZERO_AT["J2"][0] + PIN_ROOM, 0.0, 200.0)       # the zero pins of shoulder and elbow go in past the frame, with only cap or drum off
    past.cut_solid(disc(0.0, 47.4, 0.0, 200.0))
    for x, joint, notch in ((0.0, "J2", past), (X1, "J3", None)):
        at, way = spot(x, dims.ZERO_AT[joint]), pf.Solid()
        way.add_cyl([at[0], FACE - 1, at[1]], [at[0], OPEN + 1, at[1]], 2 * PIN_ROOM)
        if notch:
            way.keep_inside(notch)          # the ring under the cap stays whole
        s.cut_solid(way)
    return halves("skin, upper arm, frame", s, SPLIT[0])


def post(shell, x, place, top, inside):
    """A screw's way through a shell that is put on along the arm's Y: a post down to the frame, the head sunk in it."""
    at = spot(x, place)
    s = pf.Solid()
    s.add_cyl([at[0], OPEN + 0.2, at[1]], [at[0], top - 0.5, at[1]], 9.6)
    s.keep_inside(inside)
    shell.add_solid(s)
    return at


def sunk(s, x, z):
    """A screw through a post, its head sunk from outside. It is printed with the outer face on the bed, so the seat closes over nothing: two layers of bridges, crosswise."""
    seat = OPEN + 0.2 + SEAT
    s.cut_cyl([x, 0.0, z], [x, 200.0, z], HOLE)
    s.cut_cyl([x, seat, z], [x, 200.0, z], HEAD)
    s.cut_box([x - HOLE / 2, seat - 0.2, z - HEAD / 2], [x + HOLE / 2, seat, z + HEAD / 2])
    s.cut_box([x - HOLE / 2, seat - 0.4, z - HOLE / 2], [x + HOLE / 2, seat - 0.2, z + HOLE / 2])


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
        s.add_solid(disc(0.0, CAP_OUT - by, start + grow, top))
        return s
    outer, inner, whole = flared(0.0, LIP + 0.01, LIP, CAP), flared(WALL, LIP + 0.8, LIP - 1, CAP - WALL), flared(0.5, LIP + 0.2, LIP, CAP)
    for f in faces:
        beyond(outer, f, middle)
        beyond(whole, f, middle, 0.5)
        beyond(inner, f, middle, WALL)
    outer.cut_solid(inner)
    ats = [post(outer, 0.0, p, CAP, whole) for p in CAP_SCREWS]
    for x, z in ats:
        sunk(outer, x, z)
    outer.cut_box([30.0, 0.0, Z - 12.6], [80.0, TUNNEL + 2.6, Z + 9.6])         # the wires' tunnel
    x, z = spot(0.0, dims.ZERO_AT["J2"])
    outer.cut_cyl([x, 0.0, z], [x, 200.0, z], U_PIN)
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
            side_wall(x, SIDE_Y, side).stands(s, (-4.9, 4.9), (-4.9, 4.9), 5.4)
            s.cut_cyl([x, SIDE_Y, Z + side * (half(x) - 10.0)], [x, SIDE_Y, Z + side * (half(x) + 10.0)], HOLE)
            s.cut_cyl([x, SIDE_Y, Z + side * (half(x) - 3.4)], [x, SIDE_Y, Z + side * (half(x) + 10.0)], HEAD)
    for wall, long in body_slots():
        wall.slot(s, 0.0, long)
    for wall in body_ties():
        wall.tie(s)
    for q in body_lights():
        q[0].light(s, q[1])
    s.keep_inside(block(0.0))                       # what stands on a wall near a corner ends there
    s.cut_solid(disc(0.0, CAP_OUT + GAP, 0.0, 200.0))
    s.cut_solid(disc(X1, OUT + GAP, 0.0, 200.0))
    return {"skin, upper arm, body": s}


# The body is printed standing on its end at the shoulder, so "up" on its walls, in the sense of Wall, is towards the shoulder. They lean inwards as they go up, by 4.5 degrees at most
STEEP = 1.2

def side_wall(x, y, side):
    """A place on one of the body's two sides."""
    (a, wa), (b, wb) = WIDE
    lean = (wb - wa) / (b - a)
    n = math.hypot(1.0, lean)
    return Wall([x, y, Z + side * half(x)], [-lean / n, 0.0, side / n], [-1.0 / n, 0.0, -side * lean / n], STEEP)


def main_wall(x, z, askew=0.0):
    """A place on its main face, `askew` degrees out of the arm's own way."""
    n = math.hypot(1.0, 0.068)
    out, way, across = [0.068 / n, 1.0 / n, 0.0], [-1.0 / n, 0.068 / n, 0.0], [0.0, 0.0, 1.0]
    c, d = math.cos(math.radians(askew)), math.sin(math.radians(askew))
    return Wall([x, top(x), z], out, [c * p + d * q for p, q in zip(way, across)], STEEP)


def body_slots():
    """The air's ways: the place of each slot, and half its length."""
    x, rows, long = U_OUT
    return [(side_wall(a, y, -1), half_) for xs, ys, half_ in U_SLOTS for a in xs for y in ys] + [(main_wall(x, z), long) for z in rows]


def body_lights():
    return [(main_wall(*U_LIGHTS[1]), "up"), (side_wall(*U_LIGHTS[0], -1), "up")]


def body_ties():
    """Eyes for the lights' cables, one beside each board's plugs."""
    first, second = (eye_by(*q) for q in body_lights())
    return [first, side_wall(second.at[0], U_LIGHTS[2], -1)]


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
        sunk(s, x, z)
    s.cut_box([240.0, 0.0, Z - 24.0], [266.0, 134.6, Z + 28.6])         # the wires and what holds them, behind the body's end
    s.cut_box([240.0, 0.0, Z - 28.5], [266.0, 89.5, Z])                 # and those to the mark's sensor, lower down
    return {"skin, upper arm, drum": s}


# ---------------------------------------------------------------- the forearm

F_HALF, F_END = 49.5, 484.7         # half the skin's width, and where it ends: flush with the metal's end wall
F_FACE, F_TOP = 42.5, 44.6          # y: the metal's face towards the upper arm, and the front shell's. The upper arm's metal begins at 47
F_BACK = -48.8                      # y of the back shell's outer face, from the wrist's end to here:
F_FALL, F_SLOPE = 384.0, math.tan(math.radians(17.0))       # x from which on it falls towards the elbow in one flat face, as there is nothing behind it there
F_TURN = ((180, 48.6), (135, 47.6), (-135, 47.6))       # three flat faces round the elbow: which way each looks, and how far it is from the axis. Their corners stay inside F_ELBOW
F_BEVEL = 40.0                      # half the width left of the falling face at the elbow, between the slanted ones along its edges
F_LOW, F_LIP = 25.1, 29.4           # y: the back shell's upper edge and the front shell's lower one, the groove between them
F_RIM = 41.0                        # the rim's face round the elbow
F_ELBOW, F_ARC = 52.6, 57.0         # radii about the elbow: where the rim ends, where the front one begins
F_FORK = 411.0                      # x where the metal widens to hold the motor and gets deeper
F_LAND = ((434.0, F_HALF), (446.0, 37.0))       # the front shell's edge turns in here, clear of the rubber
F_FRONT_X, F_FRONT_Y = [340.0, 376.0], 35.5     # the front shell's screws, on both sides, in the middle of the narrow strip that is flat there
F_HOOK = 8.0, 2.2                   # the back shell's two screws at the elbow, each in a slanted end face, into one half of the rim: y, and how far from the face's middle towards the end, clear of the
                                    # wires to the forearm board
F_SIDES = (412.5, 14.5)             # and of its two at the wrist, one in each side, into the frame between the board's end and the metal: x and y. So nothing crosses the room over the board, where the wires turn
F_RAIL = 21.6                       # y of the frame's underside: over the legs on the board
F_RIM_X, F_RIM_Y = [309.2, 318.4], 18.3         # the rim's screws into the frame's ends, on both sides, under the back shell
F_SKIRT = 19.0                      # y down to which the rim reaches into the back shell's edge
F_RIB = WALL                        # thickness of the rib inside the back shell, from its back to its flat end, across the middle
F_FEET = {1: [(430.0, 40.0), (449.0, 40.0)], -1: []}       # the frame's screws into the metal, whose face is at 12.5 there. The lower half has none: the earth wires lie over that thread, and front, rim and back shell tie it to the upper half, right round the metal
F_LIGHTS = [(439.3, -2.0, 1), (439.3, -2.0, -1)]        # the light boards in the back shell's sides: x, y, side. They just fit between the forearm board's edge, which would catch them as the shell comes off, and the metal's end wall
F_SLOTS = (364.0, -6.0, 10.0)       # the air's ways, along the arm, five in the lower side beside the board: x and y of their middle, half the length of each;
F_OUT = (447.0, 0.0, 10.0)          # and five in the back near the wrist, x and z of their middle above the arm's own. None looks up, and by the sum the board asks for no more (docs/accuracy.md, "Heat")
F_EYES = (26.0, 425.0)      # eyes for the lights' cables: how far up the slanted faces, beside each board's plugs, and x of the one in the back between the two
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


def seat(s, x, y, z, end, way):
    """A screw's way in from `end`, its head's seat at `y`. The seat closes over nothing in the print: two layers of bridges, crosswise. `way` is +1 or -1, the way the screw goes in along y."""
    s.cut_cyl([x, end, z], [x, y, z], HEAD)
    for thick, half_ in ((0.2, HEAD / 2), (0.4, HOLE / 2)):
        s.cut_box([x - HOLE / 2, min(y, y + way * thick), z - half_], [x + HOLE / 2, max(y, y + way * thick), z + half_])


def fore_turn(by, y0, y1, far):
    """A block round the elbow's flat end and on to x = `far`, `by` smaller."""
    s = pf.Solid()
    s.add_box([200.0, y0, Z - F_HALF + by], [far, y1, Z + F_HALF - by])
    for angle, edge in F_TURN:
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        q = pf.add([X1, y0, Z], out, edge)
        beyond(s, (q, pf.add(q, [-out[2], 0.0, out[0]], 10.0), pf.add(q, [0.0, 1.0, 0.0], 10.0)), [X1, y0, Z], by)
    return s


def fore_block(by, top):
    """The back shell's body, `by` smaller, up to one y."""
    middle, end = [390.0, 0.0, Z], X1 - F_TURN[0][1]
    s = fore_turn(by, F_BACK + by, top, F_END + (5.0 if by else 0.0))
    fall = F_BACK + (F_FALL - end) * F_SLOPE
    beyond(s, ((F_FALL, F_BACK, Z), (F_FALL, F_BACK, Z + 10.0), (end, fall, Z)), middle, by)
    for side in (1, -1):                                                        # along both edges, wider towards the wrist
        beyond(s, fore_slant(side), middle, by)
        a = fore_slant_at(F_FALL)
        beyond(s, ((F_FALL, F_BACK, Z + side * a), (F_FALL, F_BACK + 10.0, Z + side * (a + 10.0)), (end, fall, Z + side * F_BEVEL)), middle, by)
    return s


def fore_slant_at(x):
    """Half the width that the slanted faces leave of the back at x."""
    return 40.0 - (x - 300.0) / (F_END - 300.0) * 20.8


def fore_slant(side):
    """Three corners of the slanted face along one edge of the back shell."""
    a, b = fore_slant_at(300.0), fore_slant_at(F_END)
    return (300.0, F_BACK, Z + side * a), (F_END, F_BACK, Z + side * b), (F_END, F_BACK + 31.5, Z + side * (b + 31.5))


# The back shell is printed standing on its open end at the wrist, over which its weight lies, and every wall goes up from there at 45 degrees or steeper: "up" on a wall, in the sense of Wall, is towards the wrist.
# Only the flat end at the elbow is a bridge, between the two slanted faces beside it, and F_RIB halves it

def fore_side(x, y, side):
    """A place on one of the forearm's two sides."""
    return Wall([x, y, Z + side * F_HALF], [0.0, 0.0, float(side)], [1.0, 0.0, 0.0])


def fore_hook(side):
    """The place of a screw in one of the two slanted faces at the elbow's end."""
    k, (y, off) = math.sqrt(0.5), F_HOOK
    return Wall([X1 - k * (F_TURN[1][1] + off), y, Z + side * k * (F_TURN[1][1] - off)], [-k, 0.0, side * k], [k, 0.0, side * k])


def fore_slanted(x, up, side):
    """A place on the slanted face along one edge, `up` mm up the face from the back."""
    a, b, c = (list(q) for q in fore_slant(side))
    along, _ = pf._unit(a, b)
    out, _ = pf._unit([0.0, 0.0, 0.0], pf._cross(along, pf._unit(a, c)[0]))
    if out[1] > 0:
        out = [-v for v in out]
    down, _ = pf._unit([0.0, 0.0, 0.0], pf._cross(along, out))
    if down[1] > 0:
        down = [-v for v in down]
    wall = Wall(pf.add(pf.add(a, along, (x - a[0]) / along[0]), down, -up), out, along)
    wall.across = True
    return wall


def fore_slots():
    """The air's ways: the place of each slot, and half its length."""
    (x, y, long), (x_, z, long_), row = F_SLOTS, F_OUT, [5.6 * k for k in (-2, -1, 0, 1, 2)]
    return [(fore_side(x, y + d, -1), long) for d in row] + [(Wall([x_, F_BACK, Z + z + d], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0]), long_) for d in row]


def fore_lights():
    return [(fore_side(*q), "up" if q[2] > 0 else "down") for q in F_LIGHTS]


def fore_ties():
    """The eyes for the lights' cables."""
    (up, x), back = F_EYES, Wall([F_EYES[1], F_BACK, Z], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0])
    back.across = True
    return [fore_slanted(eye_by(*q).at[0], up, side) for q, (*_, side) in zip(fore_lights(), F_LIGHTS)] + [back]


def fore_back():
    s = fore_block(0.0, F_LOW)
    s.cut_solid(fore_block(WALL, 31.0))
    for wall, long in fore_slots():
        wall.slot(s, 0.0, long)
    for wall in fore_ties():
        wall.tie(s)
    for q in fore_lights():
        q[0].light(s, q[1])
    x, y = F_SIDES
    for side in (1, -1):                            # pockets for the heads of its screws
        hook, wall = fore_hook(side), fore_side(x, y, side)
        s.add_solid(hook.slab((-4.9, 4.9), (-4.4, 4.4), (1.0, 5.4)))
        wall.stands(s, (-4.9, 4.9), (-4.9, 4.3), 5.4)
        for w in (hook, wall):
            w.hole(s, 0.0, 0.0, (-10.0, 14.0), HOLE)
            w.hole(s, 0.0, 0.0, (-10.0, 3.4), HEAD)
    x = X1 - F_TURN[0][1] + WALL
    s.add_solid(pf.prism([[x - 1.0, F_LOW, Z - F_RIB / 2], [x, F_LOW, Z - F_RIB / 2], [x + 60.0, F_LOW - 60.0, Z - F_RIB / 2], [x - 1.0, F_LOW - 60.0, Z - F_RIB / 2]], [0.0, 0.0, 1.0], F_RIB))
    s.keep_inside(fore_block(0.0, F_LOW))
    return {"skin, forearm, back": s}


def fore_rim():
    """What closes the shell round the elbow, between the back shell and the metal's face, in two halves. Printed on that face."""
    low, end, thick = F_LOW + 0.2, F_RIM_X[-1] + 4.2, WALL + 2.4
    s = fore_turn(0.0, low, F_RIM, 400.0)
    s.keep_inside(disc(X1, F_ELBOW, 0.0, 100.0))
    s.add_solid(fore_turn(WALL + 0.4, F_SKIRT, low + 1.0, end))                 # inside the back shell's edge
    s.cut_solid(fore_turn(thick, 0.0, F_RIM - 8.0, X1 + 0.01))
    s.cut_box([X1 - F_TURN[0][1], 0.0, Z - F_RIB / 2 - 0.6], [X1 - F_TURN[0][1] + thick + 1.0, low, Z + F_RIB / 2 + 0.6])         # past the back shell's rib
    r_ = F_TURN[1][1] - thick
    s.cut_solid(cone([X1, F_RIM - 2.6 - (r_ - 40.6), Z], 2 * r_, [X1, F_RIM - 2.6, Z], 2 * 40.6))         # leaning inwards over the metal's round end
    s.cut_solid(disc(X1, 40.6, 30.0, 60.0))
    s.cut_solid(disc(X1, r_, 0.0, F_RIM - 2.6 - (r_ - 40.6)))
    s.cut_box([X1, 30.0, Z - 40.6], [400.0, 60.0, Z + 40.6])
    half_ = F_HALF - thick
    s.cut_box([X1, 0.0, Z - half_], [400.0, F_RIM - 2.6 - (half_ - 40.6), Z + half_])
    for side in (1, -1):
        s.cut_solid(pf.prism([[X1, 30.0, Z + side * half_], [X1, 30.0, Z + side * 40.6], [X1, F_RIM - 2.6, Z + side * 40.6], [X1, F_RIM - 2.6 - (half_ - 40.6), Z + side * half_]], [1.0, 0.0, 0.0], 100.0))
        inner = F_HALF - WALL - 5.6                 # thicker where it screws into the frame's end, but clear of the metal's temperature sensor as it comes off
        s.add_solid(pf.prism([[F_RIM_X[0] - 4.4, F_RIM_Y - 4.8, Z + side * inner], [F_RIM_X[0] - 4.4, F_RIM_Y - 4.8, Z + side * (F_HALF - WALL - 0.4)], [F_RIM_X[0] - 4.4, 27.6, Z + side * (F_HALF - WALL - 0.4)],
                              [F_RIM_X[0] - 4.4, 27.6, Z + side * half_], [F_RIM_X[0] - 4.4, 27.6 - (half_ - inner), Z + side * inner]], [1.0, 0.0, 0.0], end - F_RIM_X[0] + 4.4))
        # what the back shell's elbow end screws into: it hangs from the rim behind the metal's round end, past the shell's pocket
        wall, hook = fore_hook(side), pf.Solid()
        band = lambda y0, y1, a, b: wall.slab(tuple(sorted((wall.along[1] * (y0 - F_HOOK[0]), wall.along[1] * (y1 - F_HOOK[0])))), (-4.4, 4.4), (a, b))
        hook.add_solid(band(F_HOOK[0] - 4.4, 22.5 - AIR, 5.8, 15.4))
        p = lambda y, a: wall.point(wall.along[1] * (y - F_HOOK[0]), 0.0, a)
        a = p(22.5 - AIR, 6.6)
        beyond(hook, (a, pf.add(a, wall.up, 10.0), p(22.5 - AIR - 8.8, 15.4)), p(F_HOOK[0], 6.0))
        hook.add_solid(band(F_HOOK[0] + 5.5, F_RIM - 3.0, WALL + 0.4, 6.6))
        s.add_solid(hook)
        wall.hole(s, 0.0, 0.0, (5.0, 11.0), INSERT)
        wall.hole(s, 0.0, 0.0, (5.0, 14.2), HOLE)
        for x in F_RIM_X:
            q = fore_side(x, F_RIM_Y, side)
            q.hole(s, 0.0, 0.0, (0.0, 14.0), HOLE)
            q.hole(s, 0.0, 0.0, (0.0, 5.6), HEAD)
    return fore_halves("skin, forearm, rim", s)


def fore_halves(name, s):
    out = {}
    for which, a, b in (("upper", Z + 0.1, 400.0), ("lower", 0.0, Z - 0.1)):
        piece, keep = pf.Solid(), pf.Solid()
        keep.add_box([200.0, -20.0, a], [600.0, 200.0, b])
        piece.add_solid(s)
        piece.keep_inside(keep)
        out[f"{name}, {which}"] = piece
    return out


def fore_front():
    middle = [440.0, F_LIP, Z]
    faces = []
    for side in (1, -1):                            # a face on each edge, where the metal is narrow, at 45 degrees as it prints with the large face on the bed, and a small bevel after it
        faces.append(((335.0, F_TOP, Z + side * 45.5), (410.0, F_TOP, Z + side * 48.0), (335.0, F_TOP - 4.0, Z + side * F_HALF)))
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
    low.add_box([300.0, 0.0, 0.0], [500.0, F_LIP + 0.8, 400.0])                 # the frame's edge lies there
    inside.cut_solid(low)
    for x in F_FRONT_X:                             # pockets for the screws' heads
        for side in (1, -1):
            pocket = pf.Solid()
            Wall([x, F_FRONT_Y, Z + side * F_HALF], [0.0, 0.0, float(side)], [0.0, 1.0, 0.0]).stands(pocket, (-4.9, 4.9), (-4.9, 4.9), 5.4)
            pocket.keep_inside(inside)
            s.add_solid(pocket)
            s.cut_cyl([x, F_FRONT_Y, Z + side * 35.0], [x, F_FRONT_Y, Z + side * 60.0], HOLE)
            s.cut_cyl([x, F_FRONT_Y, Z + side * (F_HALF - 3.4)], [x, F_FRONT_Y, Z + side * 60.0], HEAD)
            s.cut_box([x - 2.3, F_LIP, Z + side * (F_HALF - 3.4)], [x + 2.3, F_FRONT_Y - 2.0, Z + side * (F_HALF - WALL)])            # behind the outer wall 0.3 mm would be left under it
    (xa, za), (xb, zb) = F_LAND
    for side in (1, -1):
        land = pf.Solid()                           # bare metal where the rubber lands
        land.add_box([420.0, 0.0, Z + side * zb], [500.0, 100.0, Z + side * 60.0])
        beyond(land, ((xa, 0.0, Z + side * za), (xb, 0.0, Z + side * zb), (xa, 50.0, Z + side * za)), [480.0, 50.0, Z + side * 58.0])
        s.cut_solid(land)
    s.cut_solid(disc(X1, F_ARC, 0.0, 100.0))
    under, keep = disc(X1, F_STRIP[0] + 0.4, 0.0, F_STRIP[2] + 0.3), pf.Solid()                  # room for the frame's strip
    keep.add_box([X1, F_FACE - 5.0, Z - F_STRIP[1] - 0.4], [400.0, 100.0, Z + F_STRIP[1] + 0.4])
    under.keep_inside(keep)
    s.cut_solid(under)
    return {"skin, forearm, front": s}


def fore_frame():
    s = pf.Solid()
    outer, rim = F_HALF - 5.8, F_HALF - WALL - 6.0          # so far out goes what stands inwards of the back shell's screw pockets, as they slide past it, and of the rim
    for side in (1, -1):
        span = lambda x0, x1, y0, y1, a, b: s.add_box([x0, y0, Z + side * a], [x1, y1, Z + side * b])
        span(F_RIM_X[-1] + 4.8, F_SIDES[0] + 4.5, F_RAIL, F_LIP + 0.4, 38.7, F_HALF - WALL - 0.2)            # the rail, inside the back shell's edge
        for x in F_FRONT_X:
            span(x - 6.0, x + 6.0, 23.5, F_FRONT_Y + 4.5, 31.0, outer)
    arc = disc(X1, F_ARC - 0.4, F_LOW - 1.8, F_STRIP[2])                      # the groove round the elbow, right across the face
    arc.cut_solid(disc(X1, F_ELBOW + 0.4, 0.0, 100.0))
    keep = pf.Solid()
    keep.add_box([X1, 0.0, Z - F_HALF + WALL + 0.2], [400.0, 100.0, Z + F_HALF - WALL - 0.2])
    arc.keep_inside(keep)
    s.add_solid(arc)
    strip, keep = disc(X1, F_STRIP[0], F_FACE, F_STRIP[2]), pf.Solid()
    keep.add_box([X1, 0.0, Z - F_STRIP[1]], [400.0, 100.0, Z + F_STRIP[1]])
    strip.keep_inside(keep)
    s.add_solid(strip)
    s.cut_solid(disc(X1, F_ELBOW + 0.4, 0.0, 100.0))
    for side in (1, -1):                            # the rail's ends go on inside the rim, which screws into them
        s.add_box([F_RIM_X[0] - 4.4, F_RIM_Y - 4.0, Z + side * 33.0], [F_RIM_X[-1] + 9.0, F_LIP + 0.4, Z + side * rim])
        s.add_box([F_RIM_X[-1] + 4.8, F_RAIL, Z + side * 33.0], [F_RIM_X[-1] + 16.0, F_LIP + 0.4, Z + side * outer])
    metal, over = fore_metal(AIR), pf.Solid()
    over.add_box([200.0, F_FACE, 0.0], [600.0, 200.0, 400.0])
    metal.cut_solid(over)
    s.cut_solid(metal)
    x, y = F_SIDES
    for side in (1, -1):                            # at the rail's end a lug goes down past the board, before the metal's round edge, which fore_metal() has as a straight one: here the back shell's side screws
        span = lambda y0, y1, a, b: s.add_box([x - 4.5, y0, Z + side * a], [x + 4.5, y1, Z + side * b])                                                                         # hold, and below begin the feet
        span(12.5 - UNDER, 22.5 - AIR, 37.7, outer)
        span(y + 5.3, 22.5 - AIR, 37.7, F_HALF - WALL - 0.2)            # what ties it to the rail, over the screw's pocket
    for side, feet in F_FEET.items():               # its feet
        if feet:
            s.add_box([F_SIDES[0], 12.5 - UNDER, Z + side * 36.0], [max(x for x, _ in feet) + 6.0, 12.5, Z + side * outer])
    for side, feet in F_FEET.items():
        for x, z in feet:
            s.cut_cyl([x, 0.0, Z + side * z], [x, 30.0, Z + side * z], HOLE)
        for x, y, at in [*((x, F_FRONT_Y, outer) for x in F_FRONT_X), *((x, F_RIM_Y, rim) for x in F_RIM_X)]:
            s.cut_cyl([x, y, Z + side * F_HALF], [x, y, Z + side * (at - 5.2)], INSERT)
            s.cut_cyl([x, y, Z + side * F_HALF], [x, y, Z + side * (at - 9.2)], HOLE)
        x, y = F_SIDES
        s.cut_cyl([x, y, Z + side * outer], [x, y, Z + side * (outer - 4.4)], INSERT)
        s.cut_cyl([x, y, Z + side * outer], [x, y, Z + side * 30.0], HOLE)
    return fore_halves("skin, forearm, frame", s)


def fore_screws():
    out, inwards = [], [0.0, 1.0, 0.0]
    for side, feet in F_FEET.items():
        out += [([x, 12.5 - UNDER, Z + side * z], inwards) for x, z in feet]
        out += [([x, F_FRONT_Y, Z + side * (F_HALF - 3.4)], [0.0, 0.0, -float(side)]) for x in F_FRONT_X]
        out += [([x, F_RIM_Y, Z + side * (F_HALF - 5.6)], [0.0, 0.0, -float(side)]) for x in F_RIM_X]
        out += [(w.point(0.0, 0.0, 3.4), [-v for v in w.out]) for w in (fore_side(*F_SIDES, side), fore_hook(side))]
    return out


# ---------------------------------------------------------------- the wrist's first half

W_X, W_BACK = 552.0, 490.4          # the bend's axis, and where the wrist's skin begins
W_ROUND, W_HALF = 43.0, 41.5        # the body's radius round that axis, and half its width
W_TOP = -55.0                       # y where the body begins
W_SEAM, W_CAP, W_END = -130.0, -134.0, -149.0       # y: the body's outer end, the cap's beginning, its face
W_LEAN = 0.035                      # how much the flat sides lean in, for each mm outwards
W_CORNERS = [(571.0, 23.0, 566.4, 575.6), (571.0, -23.0, 566.4, 575.6), (507.0, 23.5, 480.0, 511.6), (508.0, -28.8, 480.0, 512.6)]       # the cap's screws, behind the motor: x, how far from the
                                    # middle, and from where to where along x the body's corner is filled for each
W_CORNER = -124.0                   # y: so far in the corners go, 1.6 mm from the motor's back
W_FEET = [(518.0, 29.0), (518.0, -31.0)]        # the body's screws into the bracket, beside the motor, reached with the cap off
W_FACE = -64.0                      # y of the metal they stand on
W_FAN = (-99.9, 9.5)               # a place for a fan over the motor, in the wall towards the forearm: y, and how far from the middle, clear of the wires' post
W_SLOTS = (-84.0, 10.0)             # the way out for the air, in the round end: y of the slots' middle, half their length


def wrist_block(by, y0, y1, lean=W_LEAN):
    """The body's outline, `by` smaller, between two levels: a round end, a neck back to the forearm, and flat faces that lean in."""
    s = pf.Solid()
    s.add_cyl([W_X, y0, Z], [W_X, y1, Z], 2 * (W_ROUND - by))
    s.add_box([W_BACK + by, y0, Z - W_HALF + by], [W_X, y1, Z + W_HALF - by])
    middle = [W_X - 10.0, -60.0, Z]
    for angle, far, more in ((90, W_HALF, 1.0), (-90, W_HALF, 1.0), (32, 41.6, 1.3), (-32, 41.6, 1.3), (180, W_X - W_BACK, 1.0)):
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


def wrist_corners(y0, y1, more=0.0):
    """What fills the body's corners round the cap's four screws, `more` larger."""
    s = pf.Solid()
    for x, z, x0, x1 in W_CORNERS:
        side = math.copysign(1.0, z)
        s.add_cyl([x, y0, Z + z], [x, y1, Z + z], 2 * (4.6 + more))
        s.add_box([x0 - more, y0, Z + z - (side * (4.6 + more) if x0 < 500.0 else 0.0)], [x1 + more, y1, Z + side * 60.0])
    return s


def wrist_fan():
    y, z = W_FAN
    (up, _), (out, _) = pf._unit([0.0, 0.0, 0.0], [W_LEAN, -1.0, 0.0]), pf._unit([0.0, 0.0, 0.0], [-1.0, -W_LEAN, 0.0])        # the wall leans in
    return Wall([W_BACK + W_LEAN * (W_TOP - y), y, Z + z], out, up)


def wrist_body():
    s = wrist_block(0.0, W_SEAM, W_TOP)
    s.cut_solid(wrist_block(WALL, W_SEAM - 1.0, W_TOP + 1.0))
    corners, feet, inside = wrist_corners(W_SEAM, W_CORNER), pf.Solid(), wrist_block(0.5, W_SEAM, W_TOP)
    corners.keep_inside(inside)
    s.add_solid(corners)
    wrist_fan().fan(s)
    y, high = W_SLOTS
    end = Wall([W_X + W_ROUND, y, Z], [1.0, 0.0, 0.0], [0.0, -1.0, 0.0])
    for z in (-8.4, -2.8, 2.8, 8.4):
        end.slot(s, z, high, 1.5)
    s.cut_solid(wrist_metal())
    s.cut_box([491.7, -69.0, Z - 15.6], [501.0, -64.0, Z - 6.4])        # the earth lug
    for x, z in W_FEET:                                                 # its feet, printed on the slope below them
        side = math.copysign(1.0, z)
        Wall([x, W_FACE - UNDER / 2, Z + side * W_HALF], [0.0, 0.0, side], [0.0, -1.0, 0.0], 1.1).stands(feet, (-5.5, 5.5), (-UNDER / 2, UNDER / 2), W_HALF - abs(z) + 4.7)
    feet.keep_inside(inside)
    s.add_solid(feet)
    for x, z in W_FEET:
        seat(s, x, W_FACE - UNDER, Z + z, -200.0, 1)
        s.cut_cyl([x, -200.0, Z + z], [x, W_FACE + 1, Z + z], HOLE)
    for x, z, *_ in W_CORNERS:
        s.cut_cyl([x, W_SEAM - 1, Z + z], [x, W_SEAM + 5.0, Z + z], INSERT)
        s.cut_cyl([x, W_SEAM - 1, Z + z], [x, W_CORNER + 1, Z + z], HOLE)
    return {"skin, wrist 1, body": s}


def wrist_cap():
    middle, faces = [W_X - 10.0, W_CAP, Z], []
    for angle, edge in ((180, 54.0), (0, 27.0), (62, 31.0), (-62, 28.0), (118, 39.0), (-118, 41.0)):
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
    inside, end = shape(0.5, W_END + 0.5, W_CAP), W_SEAM - 0.2          # its posts go through the ring to the body's corners
    for x, z, *_ in W_CORNERS:
        post = pf.Solid()
        post.add_cyl([x, W_END, Z + z], [x, W_CAP, Z + z], 9.2)
        post.keep_inside(inside)
        post.add_cyl([x, W_CAP - 0.5, Z + z], [x, end, Z + z], 6.8)     # slimmer there, so that the ring stays whole
        s.add_solid(post)
        s.cut_cyl([x, W_END - 1, Z + z], [x, end + 1, Z + z], HOLE)
        seat(s, x, end - UNDER, Z + z, W_END - 1, 1)
    return {"skin, wrist 1, cap": s}


def wrist_seam():
    """The dark ring between body and cap. The cap's screws press it between their edges; its lip inside the body keeps it in place."""
    s = wrist_block(1.4, W_CAP, W_SEAM)
    lip = wrist_block(WALL + 0.4, W_SEAM - 0.1, W_SEAM + 2.6)
    lip.cut_solid(wrist_corners(W_SEAM, W_SEAM + 5.0, 0.4))
    s.add_solid(lip)
    s.cut_solid(wrist_block(4.4, W_CAP - 1.0, W_SEAM + 4.0))
    for x, z, *_ in W_CORNERS:
        s.cut_cyl([x, W_CAP - 1.0, Z + z], [x, W_SEAM + 4.0, Z + z], 7.6)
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


def wrist_screws():
    inwards = [0.0, 1.0, 0.0]
    return [([x, W_SEAM - 0.2 - UNDER, Z + z], inwards) for x, z, *_ in W_CORNERS] + [([x, W_FACE - UNDER, Z + z], inwards) for x, z in W_FEET]


# ---------------------------------------------------------------- the wrist's second half

V_ROUND, V_TOP, V_LOW = 39.0, 41.6, -46.8       # radius about the bend's axis: the tool's 24 V wire passes at 40.7; y of the shell's top and of its lower edge
V_FRONT = 600.0                                 # x where the shell ends, against the bracket's head
V_WAIST = ((568.0, 38.6), (600.0, 36.5))        # half its width: x, and the width there. At the full bend the first half passes the front end
V_MOTOR = 35.0                                  # the motor's radius
V_PIN = 30.0                                   # degrees J5 is turned back in the shell's own sight as J4's zero pin goes in (CAD/fit.py, ASIDE)
V_FLOOR = ((524.2, 23.5), (536.3, 32.8))        # the bevelled corners of the bracket's floor: x, and half its width there
V_FEET = [(546.0, -25.0, 4.1), (546.0, 28.0, 3.7)]       # its screws into the bracket's floor: x, how far from the middle, and how far each foot reaches past them, clear of the motor's plugs and of the earth wire
V_FACE = -38.0                                  # y of the metal they stand on
V_HEADS = ((566.0, 588.0), (-21.0, -3.0), 0.5)  # here the heads of the wires' ties pass at the full bend: from and to along x and y, and so much is cut back


def tip_shell():
    middle, (xa, wa), (xb, wb) = [570.0, 0.0, Z], *V_WAIST
    faces = []
    for side in (1, -1):
        faces.append(((xa, V_LOW, Z + side * wa), (xb, V_LOW, Z + side * wb), (xa, V_TOP, Z + side * wa)))
        faces.append(((580.0, V_LOW, Z + side * 37.4), (xb, V_LOW, Z + side * 34.0), (xb, -22.0, Z + side * wb)))           # and slimmer still low down
        faces.append(((563.5, -15.0, Z + side * 37.3), (xb, -15.0, Z + side * 36.3), (563.5, 0.0, Z + side * 38.6)))        # and where the tool's 24 V wire passes at the full bend
    for side, a, b, d in ((1, 26.0, 28.7, 16.0), (-1, 20.0, 22.6, 14.0)):                                                   # large faces along the top, just steep enough to print lying on it
        faces.append(((530.0, V_TOP, Z + side * a), (530.0, b, Z + side * 38.6), (xb, V_TOP, Z + side * d)))
    for angle, edge, drop in ((180, 33.0, 6.0), (128, 29.0, 12.0), (-128, 29.0, 12.0)):                                      # and round the back, past the plug behind J6 and the bow of its wires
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
    for side in (1, -1):                                                                                                    # below here the way in for the motor leaves the wall less than 1 mm
        s.cut_solid(pf.prism([[553.0, V_LOW - 2, Z + side * 30.0], [553.0, -29.0, Z + side * 30.0], [V_FRONT + 1, -14.7, Z + side * 30.0], [V_FRONT + 1, V_LOW - 2, Z + side * 30.0]], [0.0, 0.0, float(side)], 20.0))
    (xa, wa), (xb, wb) = V_FLOOR                                                                                            # the bracket's floor
    floor = pf.Solid()
    floor.add_box([xa, V_LOW - 1, Z - wb], [V_FRONT + 1, -37.0, Z + wb])
    for side in (1, -1):
        beyond(floor, ((xa, -40.0, Z + side * wa), (xb, -40.0, Z + side * wb), (xa, -50.0, Z + side * wa)), middle)
    s.cut_solid(floor)
    (x0, x1), (y0, y1), deep = V_HEADS
    for side in (1, -1):
        at = lambda x: Z + side * (wa + (wb - wa) * (x - xa) / (xb - xa) - deep)
        (xa, wa), (xb, wb) = V_WAIST
        s.cut_solid(pf.prism([[x0, y0, at(x0)], [x1, y0, at(x1)], [x1, y0, at(x1) + side * 5.0], [x0, y0, at(x0) + side * 5.0]], [0.0, 1.0, 0.0], y1 - y0))
    feet = pf.Solid()                                                                                                       # its feet, printed on the slope above them
    for x, z, more in V_FEET:
        side = math.copysign(1.0, z)
        Wall([x, V_FACE + UNDER / 2, Z + side * 39.0], [0.0, 0.0, side], [0.0, 1.0, 0.0]).stands(feet, (-4.6, 4.6), (-UNDER / 2, UNDER / 2), 39.0 - abs(z) + more)
    feet.keep_inside(block(0.5))
    s.add_solid(feet)
    r, angle = dims.ZERO_AT["J4"]                                                                                            # J4's zero pin goes in through two holes, once J5 is turned out of its way
    y, up, turn = r * math.cos(math.radians(angle)), r * math.sin(math.radians(angle)), math.radians(V_PIN)
    way, foot = [math.cos(turn), 0.0, math.sin(turn)], [W_X - up * math.sin(turn), y, Z + up * math.cos(turn)]
    s.cut_cyl(pf.add(foot, way, -60.0), pf.add(foot, way, 60.0), U_PIN)
    for x, z, _ in V_FEET:
        seat(s, x, V_FACE + UNDER, Z + z, 60.0, -1)
        s.cut_cyl([x, V_FACE - 1, Z + z], [x, 60.0, Z + z], HOLE)
    return {"skin, wrist 2, shell": s}


def tip_screws():
    return [([x, V_FACE + UNDER, Z + z], [0.0, -1.0, 0.0]) for x, z, _ in V_FEET]


# ---------------------------------------------------------------- the shoulder

H_OUT = 58.0                                    # half the body's width, and the arch's radius about the shoulder's axis
H_BACK, H_FRONT = -78.1, 36.9                   # y: the body's back and its front edge, just behind the metal's face. From the back its feet are at whole layers
H_LOW = 137.5                                   # z of the body's lower edge: the base's screws reach 135.3
H_METAL = 55.0 + AIR                            # the bracket: half its width, and its round top
H_UPRIGHT = 20.5                                # y of its upright's back
# flat faces towards the back: direction about the shoulder's axis, distance from it at the back, and how much it grows per mm forwards
H_FACES = [(28.0, 54.0, 0.030), (68.0, 54.2, 0.050), (112.0, 54.2, 0.050), (152.0, 53.5, 0.050),       # long ones, out of the arch
           (0.0, 49.0, 0.60), (180.0, 49.0, 0.60), (46.0, 50.0, 0.70), (92.0, 44.0, 0.80), (134.0, 50.0, 0.70)]    # round the back
H_BAY = ([(0.0, 49.0), (28.0, 54.0), (68.0, 54.2), (90.0, 59.0), (135.0, 78.5), (180.0, 78.5)], -23.5, 4.0)     # behind the motor the T board, its plugs and the wires' loops reach past the arch to the rear, into a bay: which way each of its
                                                # faces looks about the shoulder's axis, and how far out it is; y where they begin to slope back to the arch, at 45 degrees as it is printed; the bevel along its back
H_STOP = 9.0                                    # y where the bulge round the upper stop's screw begins: its end sticks out behind the upright, to 12.5
H_FEET = [(-19.0, 238.0), (19.0, 238.0), (-60.5, 141.0)]        # its screws into the upright, from behind: x and z. The low one goes into the spare ear at the bracket's rear corner, past the T board and its plugs
H_LOBE = (65.0, 137.5, 145.6)                   # the foot for that one stands out of the wall: how far, and z from and to
H_EAR = 153.8            # up to there the open side's wall goes round the ear on the bracket's upright
H_FAN = (32.0, 184.0)                           # the fan's middle in the back wall, x and z, over the sockets of the shoulder's motor; one of its screws above it, one below, where no wire lies deep
H_SLOTS = (8.0, {0.0: [159.4, 165.0, 170.6, 176.2, 181.8], 180.0: [159.4, 165.0, 170.6, 176.2, 181.8]}, 8.0)       # the way out for the air, in both sides beside the motor's front: y of their middle, z of each, half their length
H_LIGHTS = (187.0, -31.0), (28.0, None, -13.5, -4.5)   # the light boards: z and y of the one in the bay's rear face, which stands upright beside the motor, with its plugs in front of the T board's corner, so that
                                                # the shell goes up past it; the other's wall, by its direction about the shoulder's axis, y of its middle, and how far along the wall that lies from the wall's own
H_EYES = [(20.0, 208.0)]                         # eyes for ties in the back wall, x and z: the one for the plug in the fan's wires
H_TIES = (196.0, -43.3), [(52.0, -4.75), (90.0, -10.0)]         # and those for the lights' cables, which run across them: above the first board's plugs, z and y; and on the arch beside the second's and at the very top,
                                                # direction about the shoulder's axis and y


def shoulder_ear(r, back, front):
    """Round the bracket's corner with the upper stop screw, `r` about that screw: with straight sides from the arch to it, as the metal has them."""
    t, half_, far = math.radians(180 - dims.KEY_PIN_ANGLE), H_METAL - dims.KEY_PIN_EAR - AIR + r, dims.KEY_PIN_R      # half_: the arch it leaves, as far outside the metal's as r is
    at = lambda u, along, d: [far * along * math.cos(t) + d * math.cos(t + u), back, Z + far * along * math.sin(t) + d * math.sin(t + u)]
    lean = math.acos((half_ - r) / far)
    s = pf.prism([[0.0, back, Z], at(-lean, 0, half_), at(-lean, 1, r), at(lean, 1, r), at(lean, 0, half_)], [0.0, 1.0, 0.0], front - back)
    s.add_cyl(at(0, 1, 0), pf.add(at(0, 1, 0), [0.0, 1.0, 0.0], front - back), 2 * r)
    return s


def shoulder_bulge(by, front):
    """The same as the shell has it, `by` smaller: over the end of the stop's screw as well, and sloping back to the arch at 45 degrees, as it is printed standing on the back wall."""
    r, t = dims.KEY_PIN_EAR + AIR + WALL - by, math.radians(180 - dims.KEY_PIN_ANGLE)
    s, out = shoulder_ear(r, H_STOP + by - 25.0, front), [math.cos(t), 0.0, math.sin(t)]
    q = pf.add([0.0, H_STOP + by * math.sqrt(2) - by, Z], out, dims.KEY_PIN_R + r)
    beyond(s, (q, pf.add(q, [-out[2], 0.0, out[0]], 10.0), pf.add(pf.add(q, out, -10.0), [0.0, -10.0, 0.0])), [0.0, 30.0, Z])
    return s


def shoulder_wall(angle, z, y, askew=0.0):
    """A place on one of the long flat faces, or on an upright side at the height z. `up` is towards the back, on which it is printed, turned by `askew` degrees in the wall."""
    a = math.radians(angle)
    out, edge, grows = [math.cos(a), 0.0, math.sin(a)], H_OUT, 0.0
    if z is None:
        edge, grows = next((e + g * (y - H_BACK), g) for d, e, g in H_FACES if d == angle)
    at = pf.add([0.0, y, Z if z is None else z], out, edge)
    normal, _ = pf._unit([0.0, 0.0, 0.0], [out[0], -grows, out[2]])
    back, _ = pf._unit([0.0, 0.0, 0.0], [-grows * out[0], -1.0, -grows * out[2]])
    side, turn = pf._cross(back, normal), math.radians(askew)
    return Wall(at, normal, pf.add([math.cos(turn) * v for v in back], side, math.sin(turn)), 1.3)


def shoulder_rear(y, z):
    """A place on the bay's rear face, which stands upright."""
    return Wall([-H_BAY[0][-1][1], y, z], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0])


def shoulder_lights():
    (z, y), (*wall, along) = H_LIGHTS
    second = shoulder_wall(*wall)
    second.at = pf.add(second.at, second.along, along)
    return [(shoulder_rear(y, z), "back"), (second, "up")]


def shoulder_fan():
    return Wall([H_FAN[0], H_BACK, H_FAN[1]], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0])


def shoulder_ties():
    (z, first), arch = H_TIES
    outs = [([math.cos(math.radians(a)), 0.0, math.sin(math.radians(a))], y) for a, y in arch]
    across = [shoulder_rear(first, z)] + [Wall(pf.add([0.0, y, Z], out, H_OUT), out, [0.0, -1.0, 0.0]) for out, y in outs]
    for w in across:
        w.across = True
    return [Wall([x, H_BACK, z], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]) for x, z in H_EYES] + across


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
    s.add_solid(shoulder_bulge(by, front))
    faces, y, bevel = H_BAY
    bay, near, far = pf.Solid(), [0.0, -60.0, Z], max(d for _, d in faces)
    bay.add_box([-far, H_BACK + by, low], [far, y + far, Z + far])
    for angle, d in faces:
        out = [math.cos(math.radians(angle)), 0.0, math.sin(math.radians(angle))]
        round_ = [-out[2], 0.0, out[0]]
        for at, more in (([0.0, y, Z], 0.0), ([0.0, y, Z], -1.0), ([0.0, H_BACK, Z], 0.6)):      # as far out as it stands, back to the arch, and along its back, as the arch has it
            q = pf.add(at, out, d - (bevel if more > 0 else 0.0))
            beyond(bay, (q, pf.add(q, round_, 10.0), pf.add(pf.add(q, out, 10.0 * more), [0.0, 10.0, 0.0])), near, by)
    s.add_solid(bay)
    return s


def shoulder_metal():
    s = pf.Solid()
    s.add_box([-H_METAL, -41.0 - AIR, 100.0], [H_METAL, 60.0, 156.3 + AIR])
    s.add_box([-H_METAL, 20.5 - AIR, 100.0], [H_METAL, 60.0, Z])
    s.add_cyl([0.0, 20.5 - AIR, Z], [0.0, 60.0, Z], 2 * H_METAL)
    s.add_solid(shoulder_ear(dims.KEY_PIN_EAR + AIR, H_UPRIGHT - AIR, 60.0))
    return s


def shoulder_slots():
    """The air's ways out: the place of each slot, and half its length."""
    y, heights, high = H_SLOTS
    return [(shoulder_wall(angle, z, y), high) for angle, those in heights.items() for z in those]


def shoulder_body():
    s = shoulder_block(0.0, H_FRONT, H_LOW)
    s.cut_solid(shoulder_block(WALL, H_FRONT + 1.0, H_LOW - 1.0))
    inner = pf.Solid()                              # what stands inside, kept within the shell
    shoulder_fan().fan(s)
    for wall, long in shoulder_slots():
        wall.slot(s, 0.0, long)
    for wall in shoulder_ties():
        wall.tie(s)
    for q in shoulder_lights():
        q[0].light(s, q[1])
    s.keep_inside(shoulder_block(0.0, H_FRONT, H_LOW))                      # what stands on a wall near a corner ends there
    for x, z in H_FEET[:2]:                         # its feet, printed on the slope behind them
        far = math.hypot(x, z - Z)
        out = [x / far, 0.0, (z - Z) / far]
        Wall(pf.add([0.0, H_UPRIGHT - UNDER / 2, Z], out, H_OUT), out, [0.0, -1.0, 0.0], 1.0).stands(inner, (-5.0, 5.0), (-UNDER / 2, UNDER / 2), H_OUT - far + 4.0)
    inner.keep_inside(shoulder_block(0.5, H_FRONT, H_LOW))
    s.add_solid(inner)
    (out, low, high), y = H_LOBE, H_UPRIGHT - AIR   # the low one outside, on a slope as well
    s.add_solid(pf.prism([[-H_OUT + 1.0, y, low], [-out, y, low], [-out, y - UNDER, low], [-H_OUT + 1.0, y - UNDER - out + H_OUT - 1.0, low]], [0.0, 0.0, 1.0], high - low))
    metal = shoulder_metal()
    s.cut_solid(metal)
    feet = pf.Solid()                               # but the feet touch the upright
    for x, z in H_FEET:
        feet.add_cyl([x, H_UPRIGHT - UNDER, z], [x, H_UPRIGHT, z], 8.0)
    s.add_solid(feet)
    x, z = H_FEET[2]
    s.cut_box([x - HEAD / 2, -100.0, 100.0], [x + HEAD / 2, H_UPRIGHT - UNDER, z])          # its key's way is open below: no thin strip under it
    for x, z in H_FEET:
        seat(s, x, H_UPRIGHT - UNDER, z, -100.0, 1)
        s.cut_cyl([x, -100.0, z], [x, H_UPRIGHT + 1, z], HOLE)
    s.cut_box([-4.5, 15.9, 230.0], [14.8, 21.1, 245.6])                     # the ear that holds the shoulder mark's sensor, and its way out below as the shell goes up
    s.cut_box([-100.0, H_UPRIGHT - AIR, 100.0], [-50.0, 60.0, H_EAR])
    return {"skin, shoulder, body": s}


def shoulder_screws():
    return [([x, H_UPRIGHT - UNDER, z], [0.0, 1.0, 0.0]) for x, z in H_FEET]


# ---------------------------------------------------------------- the base

G_SHAPE = [(12.4, 85.6, 91.2), (36.0, 86.0, 91.2), (84.0, 76.4, 85.4), (128.4, 74.2, 84.1)]       # z, half the width, and from the axis to a corner's face. The post of the wrist
                                                # camera's plug turns over the top at 134.6
G_HOLE, G_BAY = 57.5, (55.0, 16.0)              # radius of the hole for the stop's key; the bay round the rubber: x and radius
G_HEADS = 15.0                                  # the holes round the top plate's four screw heads
G_BACK, G_OPEN = -44.5, (63.0, 70.0)            # x where the two pieces meet, along two edges of the shape; the opening for the control board: half its width, its height
G_JOIN = 0.1                                    # half the gap between them
G_CORNER, G_LAP = -45.0, (6.0, 72.0)            # y where the cover's corner beside the touch probe's holder is parted from it; how far the cover reaches behind the corner's wall, and from which height up
G_PAST = (-12.0, 57.0)                          # the front's top is open up to here, x and y: the shoulder bracket's foot stands there with the base turned to one side
G_FEET = [(45, -25.46, 106.07), (90, -17.0, 95.0), (90, 21.0, 95.0)]        # on the base plate's threads: the side it stands on, how far along it, how far out
G_CUT = (-30.0, 24.0, 50.4, 39.0)               # over the two boards the front piece ends higher up: from this x on and up to this y, at the first z; behind them, where the bench's wires come in, at the second, as it
                                                # comes off forwards over the T board
# the cover over the T board and the clamp: its outline on the plate, corner by corner; how much its walls lean in for each mm up; its top and the bevel on each side, wide enough for the
# touch probe beside it in the plate's reference hole; narrower behind, where the front piece's wall reaches down only to 39
B_LINE, B_LEAN, B_TOP, B_BEVEL = [(-30.0, -40.0), (-30.0, -114.0), (-12.0, -131.6), (47.3, -131.6), (122.0, -68.5), (122.0, 27.0), (40.0, 27.0)], 0.035, 54.0, (12.0, 20.0, 20.0, 20.0, 20.0, 20.0)
B_FEET = [(-21.0, -133.0, 1), (55.0, -133.0, 3), (131.0, -19.0, 4), (131.0, 19.0, 4)]       # its feet on the plate's threads: x and y, and which of its sides each stands before
B_WAY = (-104.0, 34.0)                          # the wires' way in behind: from this y on, so high
B_SLOTS = (2, 8, 5.6, 24.4, 7.0)                # the air's way in: which side, how many slots, from one to the next, z of their middle, half their length
G_LUGS = (67.0, (80.0, 119.0), -47.7)           # the back cover's four screws: how far to either side, how high, and x under their heads
G_LIGHTS = [(0, 104.0), (90, 104.0)]            # the light boards: which side, and how high: those that the cameras on the bench see
G_TIES = [(-90, 25.0, 62.0, False), (-45, -14.0, 72.0, True), (0, None, 78.0, False), (45, 14.0, 72.0, True), (90, None, 78.0, False)]         # eyes for their cables, in the order they come: which side, how far along it, or beside
                                                # its board's plugs, how high, and whether the cable runs along the side there
LAMP = (65.0, 15.0, 1.6, 3.2)                   # a light board, one a side: long, wide, thick; how far it stands off the wall for its plugs
LAMP_LIGHTS, LAMP_SCREWS, LAMP_EYE = [(-29.25, -4.0), (-9.75, 4.0), (9.75, -4.0), (29.25, 4.0)], [-22.35, 16.65], -8.75         # its four lights, not in one row, and its two M3 x 6, from its middle. Its plugs open over its lower
                                                # edge, at -14.5 and -3, and between the two cables stands an eye. A screw's post ends short of the next light's hole also where the board lies along the way it is printed
FAN, FAN_SCREW = (25.0, 10.0), 15.8             # a fan: wide, thick; its two screws from its middle, a wide washer under each head reaches over its edge


def tower(shape, by):
    """Eight-sided, from one height to the next; `by` inside the shape, level across, so that its slopes meet without a ledge, and then open below."""
    s = pf.Solid()
    for k, ((z0, w0, c0), (z1, w1, c1)) in enumerate(zip(shape, shape[1:])):
        low, high = z0 - (1.0 if by and not k else 0.0), z1 - (by if k == len(shape) - 2 else 0.0)
        part = pf.Solid()
        part.add_box([-100.0, -100.0, low], [100.0, 100.0, high])
        for i in range(8):
            a, b = (c0 - by, c1 - by) if i % 2 else (w0 - by, w1 - by)
            out = [math.cos(math.pi * i / 4), math.sin(math.pi * i / 4), 0.0]
            q = pf.add([0.0, 0.0, z0], out, a)
            beyond(part, (q, pf.add(q, [-out[1], out[0], 0.0], 10.0), pf.add([0.0, 0.0, z1], out, b)), [0.0, 0.0, (z0 + z1) / 2])
        s.add_solid(part)
    return s


class Wall:
    """A place on a flat wall of a shell, and what stands on its inside there. `up` is the way in the wall that points at the printer's bed: whatever stands out has a slope on
    that side, on which it is printed: 45 degrees, or `rise` mm for each mm out where the wall leans inwards as it is printed."""

    def __init__(self, at, out, up, rise=1.0):
        self.at, self.out, self.up, self.along, self.rise, self.across = at, out, up, pf._cross(up, out), rise, False

    def point(self, along, up, deep):
        """`deep` from the outer face inwards."""
        return pf.add(pf.add(pf.add(self.at, self.along, along), self.up, up), self.out, -deep)

    def slab(self, along, up, deep):
        """A block, from and to in each of the three ways."""
        s = pf.Solid()
        s.add_slab(self.point(*(sum(v) / 2 for v in (along, up, deep))), self.along, self.up, *(v[1] - v[0] for v in (along, up, deep)))
        return s

    def stands(self, s, along, up, deep):
        """A block on the wall, `deep` from the outer face, with the slope over it."""
        end = up[1] + (deep - 1.0) * self.rise
        block = self.slab(along, (up[0], end), (1.0, deep))
        a = self.point(0.0, up[1], deep)
        beyond(block, (a, pf.add(a, self.along, 10.0), self.point(0.0, end, 1.0)), self.point(0.0, up[0], 1.0))
        s.add_solid(block)

    def hole(self, s, along, up, deep, d):
        s.cut_cyl(self.point(along, up, deep[0]), self.point(along, up, deep[1]), d)

    def light(self, s, way):
        """A light board's seat: two posts for its screws, and a hole before each light. `way` is how its long side runs: "along" the wall, "back" the other way round, or "up" and "down", the way it is printed."""
        *_, off = LAMP
        put = {"along": lambda x, y: (x, y), "back": lambda x, y: (-x, -y), "up": lambda x, y: (-y, x), "down": lambda x, y: (y, -x)}[way]
        for x in LAMP_SCREWS:
            a, b = put(x, 0.0)
            self.stands(s, (a - 3.4, a + 3.4), (b - 3.4, b + (2.4 if way == "down" else 3.4)), WALL + off)          # "down", its slope would reach the board's parts
            self.hole(s, a, b, (0.6, WALL + off + 1.0), TAP)
        for x, y in LAMP_LIGHTS:
            self.hole(s, *put(x, y), (-1.0, WALL + 1.0), 6.0)

    def light_way(self, way):
        return {"along": self.along, "back": [-v for v in self.along], "up": self.up, "down": [-v for v in self.up]}[way]

    def slot(self, s, x, high, more=0.0):
        """A slot for air, 3 mm wide, so that no finger gets in: pointed at both ends, as they close over nothing in the print. In a round wall it goes `more` deeper."""
        s.cut_solid(self.slab((x - 1.5, x + 1.5), (-high, high), (-1.0, WALL + 0.5 + more)))
        for end in (-high, high):
            a, b = pf.add([0.0, 0.0, 0.0], self.along, math.sqrt(0.5)), pf.add([0.0, 0.0, 0.0], self.up, math.sqrt(0.5))
            s.cut_slab(self.point(x, end, (WALL - 0.5 + more) / 2), pf.add(a, b), pf.add(a, b, -1.0), 1.5 * math.sqrt(2), 1.5 * math.sqrt(2), WALL + 1.5 + more)

    def fan(self, s):
        """A fan's seat against the wall, with the slots it draws through."""
        half_, thick = FAN[0] / 2 + 0.2, FAN[1]
        for side in (-1, 1):
            self.stands(s, tuple(sorted((side * half_, side * (FAN_SCREW + 3.3)))), (-3.3, 3.3), WALL + thick - 0.2)
            self.hole(s, side * FAN_SCREW, 0.0, (WALL + 0.4, WALL + thick + 1.0), TAP)
        self.stands(s, (-half_, half_), (half_, half_ + 2.0), WALL + 4.0)
        for x in (-8.4, -2.8, 2.8, 8.4):
            self.slot(s, x, math.sqrt(11.0 ** 2 - x * x))

    def tie(self, s):
        """An eye for a cable tie, for a wire that runs the way the wall is printed, or `across` it."""
        near, far = WALL + 1.4, WALL + 3.6
        if self.across:
            self.stands(s, (-4.4, 4.4), (-1.3, 1.3), WALL + 6.0)
            s.cut_solid(self.slab((-2.8, 2.8), (-2.0, 12.0), (near, far)))
            return
        self.stands(s, (-1.3, 1.3), (-5.0, 4.0), WALL + 6.0)
        low = -1.0 - (far - near) * self.rise
        eye, a = self.slab((-5.0, 5.0), (low, 1.8), (near, far)), self.point(0.0, -1.0, near)
        beyond(eye, (a, pf.add(a, self.along, 10.0), self.point(0.0, low, far)), self.point(0.0, 1.0, near))
        s.cut_solid(eye)

    def eye(self):
        """What of an eye has to be there for a tie to hold on to: its bar and, at both ends, what carries it."""
        if self.across:
            return [self.slab(a, (-1.2, 1.2), d) for a, d in (((-4.3, 4.3), (WALL + 4.0, WALL + 5.7)), ((-4.3, -2.9), (WALL + .3, WALL + 5.0)), ((2.9, 4.3), (WALL + .3, WALL + 5.0)))]
        return [self.slab((-1.2, 1.2), *q) for q in (((-4.0, 3.5), (WALL + 4.0, WALL + 5.7)), ((-4.3, -3.6), (WALL + .3, WALL + 5.0)), ((2.6, 3.7), (WALL + .3, WALL + 5.0)))]


def eye_by(wall, way, far=22.5):
    """The eye that holds a light board's two plugs, for which they have no latch: between their cables, `far` from the board's middle."""
    x, y = {"along": (LAMP_EYE, -far), "back": (-LAMP_EYE, far), "up": (far, LAMP_EYE), "down": (-far, -LAMP_EYE)}[way]
    return Wall(wall.point(x, y, 0.0), wall.out, wall.up, wall.rise)


def base_wall(angle, z):
    """A place on one of the base's eight sides. Both its pieces are printed upside down."""
    k = next(i for i in range(len(G_SHAPE) - 1) if z <= G_SHAPE[i + 1][0])
    (z0, *low), (z1, *high) = G_SHAPE[k:k + 2]
    a, b = (low[1], high[1]) if angle % 90 else (low[0], high[0])
    lean, e = (b - a) / (z1 - z0), [math.cos(math.radians(angle)), math.sin(math.radians(angle))]
    n = math.hypot(1.0, lean)
    return Wall([(a + lean * (z - z0)) * e[0], (a + lean * (z - z0)) * e[1], z], [e[0] / n, e[1] / n, -lean / n], [e[0] * lean / n, e[1] * lean / n, 1.0 / n])


def base_foot(s, angle, along, far, wall=G_SHAPE[0][1]):
    """A foot outside the wall, on the base plate: 4 mm under the screw's head, and a rib on either side of it, on whose slope it is printed."""
    e, t = [math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0.0], [-math.sin(math.radians(angle)), math.cos(math.radians(angle)), 0.0]
    at = lambda out, side, z: pf.add(pf.add([0.0, 0.0, z], e, out), t, along + side)
    z, end, root = dims.BASE_PLATE[2], far + 6.0, wall - 1.0
    foot = pf.Solid()
    foot.add_slab(at((root + end) / 2, 0.0, z + 2.0), e, t, end - root, 12.0, 4.0)
    for side in (-1, 1):
        rib = pf.Solid()
        high = end - root + 2.0
        rib.add_slab(at((root + end) / 2, side * 4.7, z + 4.0 + high / 2), e, t, end - root, 2.6, high)
        beyond(rib, (at(end, 0.0, z + 4.0), at(end, 10.0, z + 4.0), at(root, 0.0, z + 4.0 + end - root)), at(root, 0.0, z + 4.0))
        foot.add_solid(rib)
    round_ = pf.Solid()
    round_.add_slab(at((root + far) / 2, 0.0, z + 20.0), e, t, far - root, 12.0, 40.0)
    round_.add_cyl(at(far, 0.0, z), at(far, 0.0, z + 40.0), 12.0)
    foot.keep_inside(round_)
    s.add_solid(foot)
    s.cut_cyl(at(far, 0.0, z - 1.0), at(far, 0.0, z + 3.7), HOLE)
    s.cut_slab(at(far, 0.0, z + 3.7), e, t, HOLE, HOLE, 0.2)                # it is printed over the gap between the ribs, upside down: two layers of bridges, crosswise
    s.cut_slab(at(far, 0.0, z + 3.9), e, t, HOLE, 6.8, 0.2)


def base_ties():
    beside, out = {angle: eye_by(base_wall(angle, z), "along") for angle, z in G_LIGHTS}, []
    for angle, along, z, across in G_TIES:
        w = base_wall(angle, z)
        w.at, w.across = pf.add(w.at, w.along, sum(p * q for p, q in zip(beside[angle].at, w.along)) if along is None else along), across
        out.append(w)
    return out


def base_pieces():
    """The front with three sides and the top, and the cover over the control board. The arm stands on the base, so neither can come off upwards: the cover goes backwards, the front
    forwards, past the posts. So nothing of the front reaches further in than the posts' outside. The touch probe's holder stands behind one corner of the cover: that corner is a piece of its own
    and goes off first: back, and out between the holder's post and the control board. So the board in the base comes out at every angle of the base, too."""
    z, w, c = G_SHAPE[-1]
    shell = tower([*G_SHAPE[:-1], (z - 0.4, w, c), (z, w - 0.4, c - 0.4)], 0.0)          # the edge on the printer's bed
    shell.cut_solid(tower(G_SHAPE, WALL))
    shell.cut_cyl([0.0, 0.0, 120.0], [0.0, 0.0, 140.0], 2 * G_HOLE)
    shell.cut_cyl([G_BAY[0], 0.0, 120.0], [G_BAY[0], 0.0, 140.0], 2 * G_BAY[1])
    for y in (-45.0, 45.0):
        for x in (-45.0, 45.0):
            shell.cut_cyl([x, y, 120.0], [x, y, 140.0], G_HEADS)
        for x in (-45.0, 21.0):                                 # and open towards the middle: the front slides forwards past the heads in front
            shell.cut_box([x, y - G_HEADS / 2, 120.0], [x + 24.0, y + G_HEADS / 2, 140.0])
    wide, high = G_OPEN
    front, back = pf.Solid(), pf.Solid()
    for piece, gap in ((front, -G_JOIN), (back, G_JOIN)):       # `behind` the joint is the cover's. On the slanted sides the joint runs down at 45 degrees to the opening, or the
        behind = pf.Solid()                                     # front's two rear corners would begin in the air as it is printed
        behind.add_box([-120.0, -120.0, 0.0], [G_BACK - gap, 120.0, 200.0])
        for way in (-1, 1):
            corner = [G_BACK, way * (G_SHAPE[2][2] * math.sqrt(2) + G_BACK), high]
            low = pf.Solid()
            low.add_box([-120.0, min(way * (wide - G_JOIN + gap), way * 120.0), 0.0], [G_BACK - gap, max(way * (wide - G_JOIN + gap), way * 120.0), high + 20.0])
            beyond(low, (corner, pf.add(corner, [-1.0, way, 0.0], 10.0), pf.add(corner, [-1.0, -way, -math.sqrt(2)], 10.0)), [0.0, 0.0, -1e4], -gap)
            behind.cut_solid(low)
        behind.cut_box([-120.0, -wide, 0.0], [G_BACK + 10.0, wide, high]) if piece is back else None
        piece.add_solid(shell)
        piece.keep_inside(behind) if piece is back else piece.cut_solid(behind)
    front.cut_box([-120.0, -wide, 0.0], [G_BACK + 10.0, wide, high])
    x, y, high_, low_ = G_CUT
    front.cut_box([x, -120.0, 0.0], [120.0, 0.0, high_])
    front.cut_box([40.0, -1.0, 0.0], [120.0, y, high_])
    front.cut_box([-80.0, -120.0, 0.0], [x + 1.0, -60.0, low_])
    for piece in (front, back):                                         # the joint's edges on the printer's bed
        piece.cut_slab([G_BACK, 0.0, G_SHAPE[-1][0]], [0.0, 1.0, 0.0], [math.sqrt(0.5), 0.0, math.sqrt(0.5)], 200.0, 0.5 * math.sqrt(2), 0.5 * math.sqrt(2))
    front.cut_box([G_BACK, -45.0, 120.0], [-40.0, 45.0, 140.0])         # no thin tips between the holes
    back.cut_box([-48.0, -45.0, 120.0], [-40.0, 45.0, 140.0])
    for way in (-1, 1):
        front.cut_box([G_BACK, min(way * 40.0, way * G_PAST[1]), 120.0], [G_PAST[0], max(way * 40.0, way * G_PAST[1]), 140.0])
    back.cut_box([-120.0, -120.0, 0.0], [0.0, 120.0, 54.0])             # nor a point at the cover's two lower ends, and the corner goes off level, over the control board's upper edge

    for foot in G_FEET:
        base_foot(front, *foot)
    for w in base_ties():
        w.tie(front)
    for q in G_LIGHTS:
        base_wall(*q).light(front, "along")

    # the cover's screws: from behind, 4 mm of the cover under each head, then the front's lug with its insert. The upper lugs hang from the top, the lower ones have the slope
    side_, heights, seat = G_LUGS
    inside, floor = tower(G_SHAPE, 1.0), seat + 4.0
    for y in (-side_, side_):
        way = 1 if y > 0 else -1
        for z in heights:
            top = 200.0 if z > 100 else z + 4.4
            lug, boss = pf.Solid(), pf.Solid()
            lug.add_box([floor + 0.2, min(way * 62.6, way * 90.0), z - 4.4], [floor + 6.2, max(way * 62.6, way * 90.0), min(top + 14.0, 200.0)])
            boss.add_box([-90.0, min(way * 62.6, way * 71.4), z - 4.4], [floor, max(way * 62.6, way * 71.4), min(top + 14.0, 200.0)])
            if top < 200.0:
                a, b = [0.0, way * 62.6, top], [floor, way * 62.6, top]
                beyond(lug, (a, pf.add(a, [10.0, 0.0, 0.0]), [0.0, way * 72.6, top + 10.0]), [0.0, way * 62.6, z])
                beyond(boss, (b, pf.add(b, [1.0, way * 1.0, 0.0], 5.0), pf.add(b, [-1.0 / math.sqrt(2), way / math.sqrt(2), 1.0], 5.0)), [floor, way * 62.6, z])
            else:
                a = [G_BACK - G_JOIN, 0.0, G_SHAPE[-1][0] - WALL - 0.2]
                over = pf.Solid()
                over.add_box([a[0], -90.0, a[2] - 5.0], [0.0, 90.0, 200.0])
                beyond(over, (a, pf.add(a, [0.0, 1.0, 0.0]), pf.add(a, [1.0, 0.0, -1.0])), [0.0, 0.0, 1e4])
                boss.cut_solid(over)                            # under the front's top there
            for piece, block in ((front, lug), (back, boss)):
                block.keep_inside(inside)
                piece.add_solid(block)
            front.cut_cyl([floor, y, z], [floor + 5.4, y, z], INSERT)
            front.cut_cyl([floor, y, z], [floor + 8.0, y, z], HOLE)
            back.cut_cyl([seat, y, z], [floor + 1.0, y, z], HOLE)
            back.cut_cyl([-100.0, y, z], [seat, y, z], HEAD)
    # the cover in two: the corner's two screws hold it, and its wall lies over a lip of the cover, whose own two screws are on the far side
    corner = pf.Solid()
    corner.add_solid(back)
    corner.cut_box([-150.0, G_CORNER - G_JOIN, 0.0], [50.0, 150.0, 200.0])
    back.cut_box([-150.0, -150.0, 0.0], [50.0, G_CORNER + G_JOIN, 200.0])
    reach, low = G_LAP
    top = G_SHAPE[-1][0] - WALL
    for y0, y1, skin in ((G_CORNER + G_JOIN, G_CORNER + reach + 1.0, 1.0), (G_CORNER - reach, G_CORNER + reach + 1.0, WALL + 0.2)):       # its root in the wall, and the lip, clear of the corner
        lip = pf.Solid()
        lip.add_box([-90.0, y0, low], [-63.5, y1, top + (0.5 if skin < WALL else -0.4)])
        lip.keep_inside(tower(G_SHAPE, skin))
        lip.cut_solid(tower(G_SHAPE, WALL + 0.2 + WALL))
        if skin > WALL:                                         # it is printed upside down, and grows out of the root at 45 degrees
            a = [0.0, G_CORNER, top - 0.4]
            beyond(lip, (a, pf.add(a, [10.0, 0.0, 0.0]), pf.add(a, [0.0, -10.0, -10.0])), [0.0, G_CORNER + 5.0, 0.0])
        back.add_solid(lip)
    return {"skin, base, front": front, "skin, base, back": back, "skin, base, corner": corner, "skin, base, board cover": board_cover()}


def cover_side(k):
    """One of the board cover's sides: a corner of it on the plate, the way along it, the way out."""
    a, b = B_LINE[k], B_LINE[k + 1]
    along, _ = pf._unit([*a, 0.0], [*b, 0.0])
    return [*a, G_SHAPE[0][0]], along, [along[1], -along[0], 0.0]


def cover_wall(k, z):
    """The middle of one of its sides, at a height."""
    (a, along, out), b = cover_side(k), B_LINE[k + 1]
    at, n = pf.add([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z], out, -B_LEAN * (z - a[2])), math.hypot(1.0, B_LEAN)
    return Wall(at, [out[0] / n, out[1] / n, B_LEAN / n], [-out[0] * B_LEAN / n, -out[1] * B_LEAN / n, 1.0 / n])


def board_cover():
    """Over the T board and the clamp, which stand outside the front piece, and over the clamp's resistor. It stands on its own feet and lifts off, past the front piece, whose wall leans away from it.
    The front piece ends above the boards and hangs behind the cover's edge there."""
    def block(by):
        s = pf.Solid()
        s.add_box([-60.0, -160.0, G_SHAPE[0][0] - (1.0 if by else 0.0)], [160.0, 60.0, B_TOP - by])
        for k in range(len(B_LINE) - 1):
            a, along, out = cover_side(k)
            up, middle = B_TOP - a[2], [40.0, -40.0, 30.0]
            beyond(s, (a, pf.add(a, along, 10.0), pf.add(pf.add(a, out, -B_LEAN * up), [0.0, 0.0, 1.0], up)), middle, by)
            q = pf.add([a[0], a[1], B_TOP], out, -B_LEAN * up - B_BEVEL[k])
            beyond(s, (q, pf.add(q, along, 10.0), pf.add(pf.add(q, out, 10.0), [0.0, 0.0, -10.0])), middle, by)
        return s
    s = block(0.0)
    s.cut_solid(block(WALL))
    s.cut_solid(tower(G_SHAPE, -0.2))
    s.cut_box([B_LINE[0][0] - 5.0, B_WAY[0], 0.0], [B_LINE[0][0] + 5.0, 0.0, B_WAY[1]])
    k, many, step, z, high = B_SLOTS
    for i in range(many):
        cover_wall(k, z).slot(s, step * (i - (many - 1) / 2), high)
    for x, y, k in B_FEET:
        a, along, out = cover_side(k)
        base_foot(s, math.degrees(math.atan2(out[1], out[0])), -x * out[1] + y * out[0], x * out[0] + y * out[1], a[0] * out[0] + a[1] * out[1])
    return s


def base_screws():
    """The base's own, M3 x 10: (the point under its head, the way it goes in)."""
    out = [(pf.add([far * math.cos(math.radians(a)) - along * math.sin(math.radians(a)), far * math.sin(math.radians(a)) + along * math.cos(math.radians(a)), dims.BASE_PLATE[2]], [0.0, 0.0, 4.0]), [0.0, 0.0, -1.0])
           for a, along, far in G_FEET] + [([x, y, dims.BASE_PLATE[2] + 4.0], [0.0, 0.0, -1.0]) for x, y, _ in B_FEET]
    side_, heights, seat = G_LUGS
    return out + [([seat, y, z], [1.0, 0.0, 0.0]) for y in (-side_, side_) for z in heights]


# ---------------------------------------------------------------- all of it

def airways(section):
    """The openings through which a section without a fan breathes: [(mm² of each, z of its middle)], the arm stretched out level. What only a joint's gap lets through is left out."""
    if section == "base":               # where the bench's wires come in, the cover's slots, and the opening for the control board, whose half that board and its plugs leave free. The top's open corners lie over the metal plate
        (_, many, _, z, high), (y, tall), (half_, top), low = B_SLOTS, B_WAY, G_OPEN, G_SHAPE[0][0]
        strips = lambda wide, end, n: [(wide * (end - low) / n, low + (end - low) * (i + .5) / n) for i in range(n)]       # a high opening lets air in below and out above
        return strips(B_LINE[0][1] - y, tall, 4) + [(6.0 * high + 4.5, z)] * many + strips(half_, top, 12)
    return [(6.0 * long + 4.5, wall.at[2]) for wall, long in {"shoulder": shoulder_slots, "upper arm": body_slots, "forearm": fore_slots}[section]()]


def screws():
    """Every screw of the upper arm's skin, M3 x 10: (the point under its head, the way it goes in)."""
    out, down = [], [0.0, -1.0, 0.0]
    for step, side in FRAME_ROWS:
        out.append(([dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, FACE + UNDER, Z + side * dims.UPPER_ROW_OFF], down))
    out += [([x, FLOOR, Z + side * band_at(x, side)], down) for x in BAND_SCREWS for side in (1, -1)]
    out += [([x, SIDE_Y, Z + side * (half(x) - 3.4)], [0.0, 0.0, -float(side)]) for x in SIDE for side in (1, -1)]
    for x, places in ((0.0, CAP_SCREWS), (X1, DRUM_SCREWS)):
        out += [([spot(x, p)[0], OPEN + 0.2 + SEAT, spot(x, p)[1]], down) for p in places]
    return out


def seats():
    """What sits in the skin: (its name, what it is, the joint whose output carries it, the middle of its back, the way its long side runs, the way it looks). A section's light boards are
    numbered as their cable goes, from the board on."""
    out, deep = [], WALL + LAMP[3] + LAMP[2]
    for section, on, those in (("base", "bench", [(base_wall(*q), "along") for q in G_LIGHTS]), ("shoulder", "J1", shoulder_lights()), ("upper arm", "J2", body_lights()), ("forearm", "J3", fore_lights())):
        out += [(f"light {i}, {section}", "light", on, wall.point(0.0, 0.0, deep), wall.light_way(way), wall.out) for i, (wall, way) in enumerate(those, 1)]
    return out + [(f"fan, {section}", "fan", on, wall.point(0.0, 0.0, WALL + FAN[1]), wall.along, wall.out) for section, on, wall in (("shoulder", "J1", shoulder_fan()),)]


def seat_screws():
    """What holds the light boards and the fan in their shells: (its name, the point under its head, the way it goes in, how long). Under each of a fan's lies a wide washer, 0.8 thick: the heads
    alone do not reach over its edge."""
    out = []
    for name, of, _, at, x, z in seats():
        out += [(name, pf.add(pf.add(at, x, side), z, 0.0 if of == "light" else -0.8), z, 6.0 if of == "light" else 10.0) for side in (LAMP_SCREWS if of == "light" else (-FAN_SCREW, FAN_SCREW))]
    return out


def seats_text():
    row = lambda v: "[" + ", ".join(f"{x + 0.0:.4f}" for x in v) + "]"
    return "# Written by python CAD/trials/trials.py draw, from skin_fusion.py: where the light boards and the fan sit in the skin. arm/bought.toml says what they are.\n" \
           "# origin = the middle of its back, x = the way its long side runs, z = the way it looks, out of the skin; in the arm's own frame\n" + "".join(
        f'\n[[seat]]\nname = "{n}"\nof = "{of}"\non = "{on}"\norigin = {row(at)}\nx = {row(x)}\nz = {row(z)}\n' for n, of, on, at, x, z in seats())


SECTIONS = {        # what each section's skin is drawn by: the white parts, the dark ones, the screws
    "upper arm": (lambda: {**bands(), **cap(), **body(), **drum()}, frames, screws),
    "forearm": (lambda: {**fore_front(), **fore_back(), **fore_rim()}, fore_frame, fore_screws),
    "wrist 1": (lambda: {**wrist_body(), **wrist_cap()}, wrist_seam, wrist_screws),
    "wrist 2": (tip_shell, dict, tip_screws),
    "shoulder": (shoulder_body, dict, shoulder_screws),
    "base": (base_pieces, dict, base_screws),
}
