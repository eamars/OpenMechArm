"""The shoulder bracket and the upper arm, drawn into the Fusion assembly around EYOU's real
base, shoulder and elbow joint models.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, whether any part cuts into a joint or
            into another part, and how far the elbow folds before the forearm meets the upper arm
  export()  writes one STEP file per part beside this script

The parts (docs/mechanics.md):
  shoulder bracket  one piece: a foot on the base joint's output, an upright that holds the shoulder
                    joint, which lies over the foot, and a rib at each edge
  upper arm         one solid bar, narrow between two round ends. One end bolts onto the shoulder joint's
                    output, on a round pad that stands out of its inner face, with the keys of the shoulder's stops on either side; the
                    other holds the elbow joint. Wires, boards and clips lie on its outer face
  camera yoke       a flat plate behind and beside the bracket, with a post for a camera at each end (the posts are those of the touch probe's
                    holder, CAD/rack). It hangs on two screws in the bracket's rear edge and one in the ear of its upright: its three slots are
                    open below, so it is set down onto them

To run one through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import importlib
import math
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import mounts  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)      # Fusion keeps modules loaded between runs
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

PARTS = ["shoulder bracket", "upper arm", "camera yoke"]
JOINTS = ["J1", "J2", "J3"]


def _check_axes(j1, j2, j3):
    if (j1["axis"], j2["axis"], j3["axis"]) != ([0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [0.0, -1.0, 0.0]):
        raise RuntimeError("these parts are drawn for J1 along +Z, J2 along +Y and J3 along -Y; arm.toml has changed")


def _stop_screws(c):
    """Where the shoulder's two stop screws stand about its axis (x, z): the front one below, the other straight opposite."""
    return [(c[0] + KEY_PIN_R * math.cos(t), c[2] + KEY_PIN_R * math.sin(t)) for t in (math.radians(-KEY_PIN_ANGLE), math.radians(180 - KEY_PIN_ANGLE))]


def shoulder_bracket(j1, p1, j2, p2):
    c1, c2 = j1["output_face"], j2["output_face"]
    x, y, half = c1[0], c1[1], SHOULDER_WIDE / 2
    z0, z1, z2 = c1[2], c1[2] + FOOT, c1[2] + FOOT_SIDE     # the foot's underside, and the tops of its middle and its sides
    ring = c2[1] - j2["spec"]["ring_to_output"]             # the shoulder joint's ring face
    y0, y1 = ring - SHOULDER_COLLAR, ring + PHU20_SEAT   # the upright's back and front
    rear = y + FOOT_REAR
    s = pf.rounded([x - FOOT_HALF, rear, z0], [x + FOOT_HALF, y1 + 10.0, z2], 2, RIB)                # foot
    s.cut_box([x - FOOT_HALF - 1, y1, z0 - 1], [x + FOOT_HALF + 1, y1 + 20, z2 + 1])
    inner, r = half - RIB, FOOT_CORNER                      # between its two walls the foot is low, with a round corner up into each
    s.cut_box([x - inner, rear - 1, z1], [x + inner, y0, z2 + 1])

    def corner(side, back, low, high):
        a, b = sorted((x + side * (inner - r), x + side * inner))
        c = pf.Solid()
        c.add_box([a, back, low], [b, y0, high])
        c.cut_cyl([x + side * (inner - r), back - 1, z1 + r], [x + side * (inner - r), y0 + 1, z1 + r], 2 * r)
        return c
    for side in (-1, 1):
        s.add_solid(corner(side, rear, z1, min(z2, z1 + r)))
    # the underside: what lies on the output and the rim stay low, the rest is raised, but for the stop's lug
    raised = pf.Solid()
    raised.add_box([x - FOOT_HALF - 1, rear - 1, z0 - 1], [x + FOOT_HALF + 1, y1 + 1, z0 + FOOT_RAISE])
    raised.cut_cyl([x, y, z0 - 2], [x, y, z0 + FOOT_RAISE + 1], j1["spec"]["out_d"] + 2 * RIM_WALL)
    s.cut_solid(raised)
    top = c1[2] - j1["spec"]["ring_to_output"] + BASE_SEAT                                          # the base's top plate
    near, far, wide = TURN_LUG
    s.add_box([x - far, y - wide, top + TURN_LUG_CLEAR], [x - near, y + wide, z0 + FOOT_RAISE + 1])
    pf.rim(s, j1, RIM_PHU20, 1.0)
    s.cut_box([x - FOOT_HALF, y1, z0 - 20], [x + FOOT_HALF, y1 + 10, z2])       # the front is one flat face, on which the part lies
    # the upright, round on top
    s.add_box([c2[0] - half, y0, z2 - 1], [c2[0] + half, y1, c2[2]])
    head = pf.Solid()
    head.add_cyl([c2[0], y0, c2[2]], [c2[0], y1, c2[2]], SHOULDER_WIDE)
    head.cut_box([c2[0] - half - 1, y0 - 1, c2[2] - half - 1], [c2[0] + half + 1, y1 + 1, c2[2] - 1])      # only its upper half
    s.add_solid(head)
    out, up = FOOT_EAR                                      # the camera yoke's third hold
    s.add_solid(pf.rounded([x - half - out, y0, z0 + FOOT_RAISE], [x - half + 5, y1, up], 1, 3.0))
    fill = pf.Solid()                                       # round where it meets the upright's side, for a Ø10 cutter from the front
    fill.add_box([x - half - FOOT_EAR_IN, y0, up - 1], [x - half + 1, y1, up + FOOT_EAR_IN])
    fill.cut_cyl([x - half - FOOT_EAR_IN, y0 - 1, up + FOOT_EAR_IN], [x - half - FOOT_EAR_IN, y1 + 1, up + FOOT_EAR_IN], 2 * FOOT_EAR_IN)
    s.add_solid(fill)
    px, pz = _stop_screws(c2)[1]                            # the upper stop screw stands past the round: straight sides run from there to an ear about it
    lean = math.acos((half - KEY_PIN_EAR) / KEY_PIN_R)
    middle = math.atan2(pz - c2[2], px - c2[0])
    sides = [(math.cos(middle + t), math.sin(middle + t)) for t in (-lean, lean)]
    corners = [[c2[0], y0, c2[2]], *([c2[0] + half * u, y0, c2[2] + half * v] for u, v in sides[:1]), *([px + KEY_PIN_EAR * u, y0, pz + KEY_PIN_EAR * v] for u, v in sides),
               *([c2[0] + half * u, y0, c2[2] + half * v] for u, v in sides[1:])]
    s.add_solid(pf.prism(corners, [0, 1, 0], y1 - y0))
    s.add_cyl([px, y0, pz], [px, y1, pz], 2 * KEY_PIN_EAR)
    for side in (-1, 1):                                    # its two front edges, which sweep over the base, are cut off as far as they are straight
        end = c2[2] - BLUNT
        low = z0 if side > 0 else up + FOOT_EAR_IN
        pf.chamfer_edge(s, [x + side * half, y1, (low + end) / 2], [-side, 0, 0], [0, -1, 0], BLUNT, end - low)
        s.cut_cone([x + side * half, y1 + .5, end], 2 * BLUNT + 1, [x + side * half, y1 - BLUNT, end], 0.01)
    # below the shoulder joint's ring the collar is open, from the foot's middle up into the ring's pocket
    r, back = FOOT_WINDOW_R, ring                           # level with the seat, one face with it
    window = pf.Solid()
    window.add_box([x - FOOT_WINDOW, y0 - 1, z1 + r], [x + FOOT_WINDOW, back, c2[2]])
    window.add_box([x - FOOT_WINDOW + r, y0 - 1, z1], [x + FOOT_WINDOW - r, back, z1 + r + 1])
    for side in (-1, 1):
        at = x + side * (FOOT_WINDOW - r)
        window.add_cyl([at, y0 - 1, z1 + r], [at, back, z1 + r], 2 * r)
    s.cut_solid(window)
    # what bolts and turns: the foot's screws, the cable's hole and slot, the shoulder joint's ring
    used = [a for a in p1["output"]
            if not (math.sin(math.radians(a)) > 0 and abs(31.0 * math.cos(math.radians(a))) < FOOT_TOO_NEAR)]
    print("shoulder bracket: uses", len(used), "of the base joint's 16 output holes")
    for angle in used:
        at = pf.around(c1, j1["axis"], 31.0, angle)
        s.cut_cyl([at[0], at[1], z0 - 1], [at[0], at[1], z1 + 1], M3_HOLE)
    wide, long = SLOT_OUT
    s.cut_box([x, y - wide / 2, z0 - 1], [x + long - wide / 2, y + wide / 2, z1 + 1])
    for at in (x, x + long - wide / 2):
        s.cut_cyl([at, y, z0 - 1], [at, y, z1 + 1], wide)
    pf.hold(s, j2, p2["ring"], 84.0, PHU20_SEAT, SHOULDER_COLLAR, M3_HOLE, PHU_BORE_EXTRA, M3_HEAD_BORE, SHOULDER_UNDER_HEAD)
    # the zero pins: through the foot, in a slot, into the base's top plate; and through the upper arm into the upright
    pf.zero_slot(s, j1, z0 - 1, z2 + 1)
    at = pf.zero_at(j2, y1)
    s.cut_cyl(pf.add(at, [0, 1, 0], 1), pf.add(at, [0, -1, 0], y1 - y0 + 1), ZERO_PIN)
    for px, pz in _stop_screws(c2):                         # from behind
        s.cut_cyl([px, y0 - 1, pz], [px, y1 + 1, pz], M8_TAP)
        s.cut_cyl([px, y0 - 1, pz], [px, y0 + KEY_FREE, pz], FOLD_HOLE)
    pf.mounts(s, "shoulder bracket")
    for m in mounts.MOUNTS:                                 # the ear's thread is drilled and cut from the front: from behind, the bracket's side leaves no room for a tap's holder
        if "camera yoke" in m[1] and m[6][0][1] > rear:
            (ex, ey, ez), = m[6]
            s.cut_cyl([ex, ey + m[3], ez], [ex, y1 + 1, ez], M3_HOLE)
    return s


def _pad_and_keys(j2, y1):
    """What stands out of the upper arm's inner face (y1): the round pad on the shoulder joint's output, the two keys of the shoulder's stops
    on either side of it, and the web between them."""
    c, a = j2["output_face"], j2["axis"]
    x0, x1, up = KEY                                        # the key, from the shoulder's axis
    front = c[1] - j2["spec"]["ring_to_output"] + PHU20_SEAT + KEY_CLEAR
    if abs(y1 - front - KEY_THICK) > 1e-6:
        raise RuntimeError(f"the key has {y1 - front:.2f} mm of room, it is {KEY_THICK} thick")
    t, r = math.radians(-KEY_BELOW), j2["spec"]["out_d"] / 2
    along, square = [math.cos(t), 0.0, math.sin(t)], [-math.sin(t), 0.0, math.cos(t)]
    at = lambda u, v, y: [c[0] + u * along[0] + v * square[0], y, c[2] + u * along[2] + v * square[2]]
    s = pf.Solid()
    s.add_slab(at(0, 0, (front + y1) / 2), along, [0, 1, 0], 2 * x1 + 10, KEY_THICK, 2 * up)       # one bar through both, then its two round ends
    s.cut_cyl([c[0], front - 1, c[2]], [c[0], y1 + 1, c[2]], 2 * x0)
    ends = pf.Solid()
    ends.add_cyl([c[0], front, c[2]], [c[0], y1, c[2]], 2 * x1)
    s.keep_inside(ends)
    # the web, and the curves where it leaves the pad's round
    out = up + KEY_CORNER
    far = math.sqrt((r + KEY_CORNER) ** 2 - out ** 2)
    web = pf.Solid()
    web.add_slab(at(0, 0, (c[1] + y1) / 2), along, [0, 1, 0], 2 * far, y1 - c[1], 2 * out * r / (r + KEY_CORNER))       # up to where the curves touch the round
    for u in (-far, far):
        for v in (-out, out):
            web.cut_cyl(at(u, v, c[1] - 1), at(u, v, y1 + 1), 2 * KEY_CORNER)
    s.add_solid(web)
    s.add_slab(at(0, 0, (c[1] + y1) / 2), along, [0, 1, 0], 2 * x0 + 2, y1 - c[1], 2 * up)
    s.add_cyl(c, pf.add(c, a, UPPER_PAD), 2 * r)
    return s


def upper_arm(j2, p2, j3, p3):
    c2, c3 = j2["output_face"], j3["output_face"]
    ring = c3[1] + j3["spec"]["ring_to_output"]         # the elbow joint's ring face (its axis is -Y)
    y0 = ring - PHU17_SEAT                              # the inner face; the elbow joint is held against it
    y1, floor = y0 + UPPER_THICK, y0 + UPPER_FLOOR      # the outer face, and the floor of what is sunk from there
    if abs(y0 - c2[1] - UPPER_PAD) > 1e-6:
        raise RuntimeError(f"between the shoulder joint and the upper arm's inner face there are {y0 - c2[1]:.2f} mm, the pad is {UPPER_PAD}")
    zc, half = c2[2], UPPER_WIDE / 2
    s = pf.Solid()
    s.add_box([c2[0], y0, zc - half], [c3[0], y1, zc + half])
    for c, to in ((c2, 1), (c3, -1)):
        s.add_cyl([c[0], y0, zc], [c[0], y1, zc], 2 * UPPER_END)
        s.add_solid(pf.neck(c[0], zc, UPPER_END, half, to, y0, y1, UPPER_NECK))
    s.add_solid(_pad_and_keys(j2, y0))
    pf.carry(s, j2, p2["output"], 62.0, y1 - c2[1], M3_HOLE, M3_HEAD_BORE, floor - c2[1], PHU20_CABLE_HOLE)
    pf.hold(s, j3, p3["ring"], 74.0, PHU17_SEAT, PHU_POCKET, M3_HOLE, PHU_BORE_EXTRA, M3_HEAD_BORE, ELBOW_UNDER_HEAD)
    s.cut_cyl([c3[0], ring + PHU_POCKET, zc], [c3[0], y1 + 1, zc], j3["spec"]["ring_d"] + 1.0)      # clear of its body
    x = c3[0] - FOLD_AT                                 # the elbow's stop screw: its thread, the wide part of its hole, its head's recess
    for low, d in ((y0 - 1, M8_TAP), (y0 + FOLD_THREAD, FOLD_HOLE), (y1 - FOLD_SINK, FOLD_HEAD_BORE)):
        s.cut_cyl([x, low, zc], [x, y1 + 1, zc], d)
    # the zero pins. The shoulder's goes through this part into the bracket: one more recess like the screws', with a slot in its floor.
    # The elbow's goes through the other end into the forearm
    pf.zero_slot(s, j2, y0 - 1, floor + 1)
    z = pf.zero_at(j2, floor)
    s.cut_cyl(z, pf.add(z, [0, 1, 0], y1 - floor + 1), M3_HEAD_BORE)
    z = pf.zero_at(j3, y0)
    s.cut_cyl(pf.add(z, [0, -1, 0], 1), pf.add(z, [0, 1, 0], UPPER_THICK + 1), ZERO_PIN)
    pf.bevel(s, [c2[0], y1, zc], [0, 1, 0], PHU20_CABLE_HOLE)
    pf.mounts(s, "upper arm")
    return s


def _camera_posts():
    """The top of each post on the yoke, from where its camera is: arm/bought.toml, `head`."""
    text = tomllib.loads((pf.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))["camera"]
    out = []
    for c in (c for c in text.values() if "head" in c and c["on"] == "J1"):
        level, (back, high) = [q - p for p, q in zip(c["at"][:2], c["looks_at"])], c["head"]
        out.append([*(p - back * v / math.hypot(*level) for p, v in zip(c["at"], level)), c["at"][2] - high])
    return sorted(out, key=lambda p: p[1])


def _round_inside(s, corner, a, b, r, low, thick):
    """Fills an upright inside corner to a radius: a and b lead from it along its two sides."""
    a, b = ([v / math.hypot(*w) for v in w] for w in (a, b))
    half = math.acos(a[0] * b[0] + a[1] * b[1]) / 2
    middle = [p + (u + v) / (2 * math.cos(half)) * r / math.sin(half) for p, u, v in zip(corner, a, b)]
    along = r / math.tan(half)
    fill = pf.prism([[*p, low] for p in (corner, [p + along * v for p, v in zip(corner, a)], middle, [p + along * v for p, v in zip(corner, b)])], [0, 0, 1], thick)
    fill.cut_cyl([*middle, low - 1], [*middle, low + thick + 1], 2 * r)
    s.add_solid(fill)


def camera_yoke(j1):
    places = sorted(at for m in mounts.MOUNTS if "camera yoke" in m[1] for at in m[6])
    screws, side = [p for p in places if p[1] == min(q[1] for q in places)], max(places, key=lambda p: p[1])
    posts = _camera_posts()
    if len(posts) != 2 or abs(posts[0][2] - posts[1][2]) > 1e-6:
        raise RuntimeError("the camera yoke is drawn for two posts of one height")
    z1 = posts[0][2] - PROBE_POST_LONG
    z0, face, r = z1 - YOKE_THICK, screws[0][1], YOKE_PAD / 2
    rear, inner, outer, end = face - YOKE_ROOT, YOKE_INNER, YOKE_INNER - YOKE_WIDE, screws[-1][0] + YOKE_END
    plate = lambda *corners: pf.prism([[*c, z0] for c in corners], [0, 0, 1], YOKE_THICK)
    s = plate((end, face), (end, rear), (outer, rear), (outer, face))
    for (px, py, _), y in zip(posts, (rear, face)):          # each arm runs from the foot to the circle under its post, its sides touching it
        way, sides = 1 if py > y else -1, []
        for x, out in ((inner, 1), (outer, -1)):
            dx, dy = px - x, py - y
            far = math.hypot(dx, dy)
            turn = math.atan2(dy, dx) + out * way * -1 * math.asin(r / far)
            long = math.sqrt(far ** 2 - r ** 2)
            sides.append((x + long * math.cos(turn), y + long * math.sin(turn)))
        s.add_solid(plate((inner, y), (outer, y), sides[1], sides[0]))
        side_end = sides[0]                                 # of the long arm, which comes last
        s.add_cyl([px, py, z0], [px, py, z1], YOKE_PAD)
        _round_inside(s, (inner, y), (1, 0), (sides[0][0] - inner, sides[0][1] - y), YOKE_CORNERS[0 if way > 0 else 1], z0, YOKE_THICK)
        s.cut_cyl([px, py, z0 - 1], [px, py, z1 + 1], POST_SCREW_HOLE)
        s.cut_cyl([px, py, z0 - 1], [px, py, z1 - YOKE_FLOOR], POST_HEAD_BORE)
    # its second hold, beside the bracket: a tongue behind the ear on the bracket's upright
    (long_, gap), (sx, sy, _) = YOKE_TONGUE, side
    x1 = -FOOT_HALF - gap
    s.add_solid(plate((inner - 1, sy - long_), (x1, sy - long_), (x1, sy), (inner - 1, sy)))
    lean = (side_end[0] - inner) / (side_end[1] - face)     # the beam's side runs a little aslant to its post
    for y, way, r_in in ((sy - long_, -1, YOKE_CORNERS[0]), (sy, 1, YOKE_CORNERS[2])):
        _round_inside(s, (inner + lean * (y - face), y), (1, 0), (way * lean, way), r_in, z0, YOKE_THICK)
    near, thick, half = *YOKE_NEAR, YOKE_SLOT / 2
    s.cut_cyl([*j1["output_face"][:2], z0 - 1], [*j1["output_face"][:2], z1 - thick], 2 * near)
    for x, _, z in screws:                                  # open below, and flat above the screw, as the cutter leaves it
        s.cut_box([x - half, rear - 1, z0 - 1], [x + half, face + 1, z + half])
    first = screws[0][0] + half                             # and nothing is left standing between the first slot and the round cut
    s.cut_box([first - .1, rear - 1, z0 - 1], [first + 9.0, -math.sqrt(near ** 2 - first ** 2) + .5, z1 - thick])
    s.cut_box([sx - half, sy - long_ - 1, z0 - 1], [sx + half, sy + 1, side[2] + half])
    return s


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j1, j2, j3 = (joints[n] for n in JOINTS)
    _check_axes(j1, j2, j3)
    p1 = pf.phu_patterns(placed["J1"], j1, 62.0, 84.0)
    p2 = pf.phu_patterns(placed["J2"], j2, 62.0, 84.0)
    p3 = pf.phu_patterns(placed["J3"], j3, 54.0, 74.0)
    pf.draw({
        "shoulder bracket": shoulder_bracket(j1, p1, j2, p2),
        "upper arm": upper_arm(j2, p2, j3, p3),
        "camera yoke": camera_yoke(j1),
    })


def report():
    pf.report(PARTS, JOINTS)
    drawn = pf.tagged(pf.design().rootComponent, pf.ATTR_PART)
    if "forearm" in drawn:
        pf.swing(["forearm", "forearm end wall"], pf.joints()["J3"], [150, 158, 165, -150, -158, -165], ["upper arm", "shoulder bracket"])


def export():
    pf.export(PARTS, HERE)
