"""Draws the arm's printed covers in the Fusion document "OpenMechArm assembly".

Run from Fusion like the other *_fusion.py scripts here:
  build()   draws the covers as components of the assembly, replacing any drawn before
  report()  each cover's mass, centre of mass and size, and whether it cuts into anything
  export()  writes one STEP file per cover beside this script, to slice

The covers (docs/008-redraw-and-covers.md) hide the cable and the joints' plugs. They carry no
load: the arm runs without them.
  shoulder cover   behind the shoulder joint, between the bracket's ribs, screwed to the rear edge of its foot
  upper arm cover  over the upper arm's pocket, from the shoulder to the elbow cover
  elbow cover      over the elbow joint
  forearm cover    over the forearm's pocket and J4
  J5 cover         over J5's back and its plugs, on the leg of wrist bracket 1 that holds J5
  base covers      four flat panels round the base joint, each between two posts; the rear one has the cable's door

Each of the first five is a shell of one shape: a bar with one round end, and flat facets cut off it at 45 degrees.
Print it with its outer face on the bed. No support is needed. A base panel prints the same way: flat, foot and ribs up.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import dims
import parts_fusion as pf

importlib.reload(dims)
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

BASE = ["base front cover", "base left cover", "base rear cover", "base right cover"]       # a quarter turn on from each to the next
PARTS = ["shoulder cover", "upper arm cover", "elbow cover", "forearm cover", "J5 cover", *BASE]
JOINTS = ["J1", "J2", "J3", "J4", "J5"]


class Place:
    """Where a cover sits: `o`, the joint's axis on the face the cover lies on; u, along the bar
    away from the round end; v, across it; w, out from the metal."""

    def __init__(self, o, u, v, w):
        self.o, self.axes = o, (u, v, w)

    def direction(self, p):
        return [sum(p[n] * self.axes[n][k] for n in range(3)) for k in range(3)]

    def at(self, p):
        return pf.add(self.o, self.direction(p), 1)

    def box(self, lo, hi):
        a, b = self.at(lo), self.at(hi)
        return [min(x, y) for x, y in zip(a, b)], [max(x, y) for x, y in zip(a, b)]


def _facet(solid, place, heading, c):
    """Cut everything outside a 45 degree plane that faces `heading` (degrees from u towards v) and
    outwards: distance along the heading + height above the metal = c."""
    h = math.radians(heading)
    n = [math.cos(h) / math.sqrt(2), math.sin(h) / math.sqrt(2), 1 / math.sqrt(2)]
    side = [-math.sin(h), math.cos(h), 0.0]
    up = [n[1] * side[2] - n[2] * side[1], n[2] * side[0] - n[0] * side[2], n[0] * side[1] - n[1] * side[0]]
    size = 900.0
    middle = [k * (c / math.sqrt(2) + size / 2) for k in n]
    solid.cut_slab(place.at(middle), place.direction(side), place.direction(up), size, size, size)


def _shape(place, half, end, height, facets, inside, past=0.0):
    """The bar, `inside` mm in from the cover's outer face on every side."""
    s = pf.Solid()
    low = -1.0 if inside else 0.0
    s.add_box(*place.box([0, -half + inside, low], [end + past, half - inside, height - inside]))
    s.add_cyl(place.at([0, 0, low]), place.at([0, 0, height - inside]), 2 * (half - inside))
    s.cut_box(*place.box([end + past, -half - 1, low - 1], [end + past + half, half + 1, height + 1]))     # a short bar's round end
    for heading, c in facets:
        _facet(s, place, heading, c - inside * math.sqrt(2))
    return s


def _cover(place, half, end, height, facets, screws, open_end=True):
    s = _shape(place, half, end, height, facets, 0.0)
    s.cut_solid(_shape(place, half, end, height, facets, COVER_WALL, 1.0 if open_end else -COVER_WALL))
    if screws:
        posts = pf.Solid()
        for u, v in screws:
            posts.add_cyl(place.at([u, v, 0]), place.at([u, v, height]), COVER_BOSS)
        posts.keep_inside(_shape(place, half, end, height, facets, 0.0))
        s.add_solid(posts)
    for u, v in screws:
        s.cut_cyl(place.at([u, v, -1]), place.at([u, v, height + 1]), COVER_HOLE)
        s.cut_cyl(place.at([u, v, COVER_LAND]), place.at([u, v, height + 1]), COVER_HEAD)
        beyond = math.hypot(min(u, 0.0), v)                     # near the round edge the recess is open to the side
        if u < 0 and half - beyond - COVER_HEAD / 2 < 1.0:
            out, over, long = [u / beyond, v / beyond, 0.0], [-v / beyond, u / beyond, 0.0], 40.0
            s.cut_slab(place.at([u + out[0] * long / 2, v + out[1] * long / 2, COVER_LAND + height]),
                       place.direction(out), place.direction(over), long, COVER_HEAD, 2 * height)
        # the recess's end prints in the air: two stacked bridge layers carry it
        r = COVER_HOLE / 2
        reach = math.sqrt((COVER_HEAD / 2) ** 2 - r ** 2)
        s.cut_box(*place.box([u - reach, v - r, COVER_LAND - LAYER], [u + reach, v + r, COVER_LAND]))
        s.cut_box(*place.box([u - r, v - r, COVER_LAND - 2 * LAYER], [u + r, v + r, COVER_LAND]))
    return s


def _air(solid, place, gaps, deep, half, top=False):
    """Slots for air: through both long sides, or with `top` through the round end. `deep` = how far in from the side."""
    first, last, low, high = gaps
    for i in range(round((last - first) / AIR_EVERY) + 1):
        a, b = first + i * AIR_EVERY - AIR_WIDE / 2, first + i * AIR_EVERY + AIR_WIDE / 2
        if top:
            solid.cut_box(*place.box([-half - 1, a, low], [-half + deep, b, high]))
        else:
            for side in (-1, 1):
                solid.cut_box(*place.box([a, side * (half - deep), low], [b, side * (half + 1), high]))


def _round(away, side, c):
    """The facets of a cover: one along each long side, and two that share the round end."""
    return [(90, side), (-90, side), (180 - away, c), (180 + away, c)]


def shoulder_cover(j1, j2):
    """Hangs between the bracket's ribs, over the foot. A tab at each side hangs behind the foot
    and is screwed into its rear edge. Below, it is open over the foot's middle: the cable comes up there."""
    c, spec, base = j2["output_face"], j2["spec"], j1["output_face"]
    foot, foot_rear = base[2] + FOOT_SIDE, base[1] + FOOT_REAR
    back = c[1] - spec["ring_to_output"] - SHOULDER_COLLAR      # the upright's face behind the joint
    rear = c[1] - spec["ring_to_output"] - spec["body_len"]     # the joint's rear
    place = Place([c[0], back, c[2]], [0, 0, -1], [1, 0, 0], [0, -1, 0])
    height = round((back - rear + SHOULDER_COVER_BACK) / LAYER) * LAYER
    s = _cover(place, SHOULDER_COVER_R, c[2] - foot, height, _round(FACET_TURN, *SHOULDER_FACETS), [], open_end=False)
    s.cut_cyl([c[0], back + 1, c[2]], [c[0], rear - 1, c[2]], spec["body_d"] + 1.5)             # clear of the joint
    half = SHOULDER_COVER_DOOR
    # as far as the back wall: the cable turns up there
    s.cut_box([c[0] - half, rear - SHOULDER_COVER_BACK + 2 * COVER_WALL, foot - 1], [c[0] + half, back + 1, foot + COVER_WALL + 0.5])
    _air(s, place, SHOULDER_AIR, 12.5, SHOULDER_COVER_R, top=True)
    out, up = SHOULDER_COVER_AT[0], base[2] + SHOULDER_COVER_AT[1]
    low, k = base[2] + FOOT_RAISE, 1 / math.sqrt(2)             # no lower than the foot: the turn's stop passes under it
    for side in (-1, 1):                                        # its lower edges clear the round corners at the ribs
        s.cut_slab([c[0] + side * (SHOULDER_COVER_R - 0.75 + 5 * k), back - 100, foot + 0.75 - 5 * k], [0, 1, 0], [k, 0, side * k], 300, 20, 10)
    for side in (-1, 1):
        a, b = sorted((c[0] + side * (half + 1), c[0] + side * SHOULDER_COVER_R))
        tab = pf.Solid()
        tab.add_box([a, foot_rear - COVER_LAND - (foot - low), low], [b, foot_rear, foot + COVER_WALL])
        tab.cut_slab([c[0], foot_rear - COVER_LAND - k * 50, low - k * 50], [1, 0, 0], [0, -k, k], 300, 300, 100)      # leans 45 degrees
        tab.cut_cyl([c[0] + side * out, foot_rear - 60, up], [c[0] + side * out, foot_rear + 1, up], COVER_HOLE)
        tab.cut_cyl([c[0] + side * out, foot_rear - 60, up], [c[0] + side * out, foot_rear - COVER_LAND, up], COVER_HEAD)
        s.add_solid(tab)
    return s


def upper_arm_covers(j2, j3):
    c2, c3 = j2["output_face"], j3["output_face"]
    face = c3[1] + j3["spec"]["ring_to_output"] - PHU17_SEAT + UPPER_THICK + LID_THICK
    half = UPPER_WIDE / 2 - COVER_INSET
    low = _cover(Place([c2[0], face, c2[2]], [1, 0, 0], [0, 0, 1], [0, 1, 0]), half, c3[0] - c2[0] - COVER_SPLIT, UPPER_COVER_H,
                 _round(FACET_TURN, *UPPER_FACETS), UPPER_COVER_SCREWS)
    high = _cover(Place([c3[0], face, c3[2]], [-1, 0, 0], [0, 0, 1], [0, 1, 0]), half, COVER_SPLIT - COVER_GAP, ELBOW_COVER_H,
                  _round(FACET_TURN, *ELBOW_FACETS) + [(0, COVER_SPLIT + UPPER_COVER_H)],
                  [(-along, across) for along, across in ELBOW_COVER_SCREWS])
    high.cut_cyl([c3[0], face - 1, c3[2]], [c3[0], face + 60, c3[2]], j3["spec"]["body_d"] + 1.0)
    _air(high, Place([c3[0], face, c3[2]], [-1, 0, 0], [0, 0, 1], [0, 1, 0]), ELBOW_AIR, 16.0, half)
    return low, high


def forearm_cover(j3, j4):
    c3, spec = j3["output_face"], j4["spec"]
    face = c3[1] - FOREARM_THICK
    wall = j4["output_face"][0] - spec["ring_to_output"] + SEAT - WALL_THICK
    place, half = Place([c3[0], face, c3[2]], [1, 0, 0], [0, 0, 1], [0, -1, 0]), FOREARM_WIDE / 2 - COVER_INSET
    s = _cover(place, half, wall - c3[0] - COVER_GAP, FOREARM_COVER_H, _round(FACET_TURN, *FOREARM_FACETS), FOREARM_COVER_SCREWS)
    _air(s, place, FOREARM_AIR, 20.0, half)             # beside the converter
    return s


def j5_cover(j4, j5):
    """Over J5's back, on the outer face of the leg that holds it. Closed towards J4: the wires come up through the leg's slot,
    under it. Its four screws stand between J4 and J5, where the leg has metal."""
    c4, c5 = j4["output_face"], j5["output_face"]
    face = c5[1] - j5["spec"]["ring_to_output"] - J5_POCKET
    place, half = Place([c5[0], face, c5[2]], [-1, 0, 0], [0, 0, -1], [0, -1, 0]), LEG / 2 + J5_COVER_OUT
    s = _cover(place, half, c5[0] - c4[0], J5_COVER_H, _round(FACET_TURN, *J5_FACETS),
               [(along, -up) for along, up in J5_COVER_SCREWS], open_end=False)
    _air(s, place, J5_AIR, 8.0, half)
    return s


def base_cover(j1, turn, door):
    """One panel, `turn` quarter turns round from the front one."""
    c = j1["output_face"]
    low = BASE_PLATE[2]
    high = c[2] - j1["spec"]["ring_to_output"] - TOP_POCKET - COVER_GAP        # just under the top plate
    near, far, half = BASE_COVER_AT, BASE_COVER_AT + COVER_WALL, BASE_COVER_HALF
    rib, deep = BASE_COVER_RIB

    def box(a, b):
        p, q = pf.quarter_turns(a, turn), pf.quarter_turns(b, turn)
        return [c[0] + min(p[0], q[0]), c[1] + min(p[1], q[1]), min(p[2], q[2])], [c[0] + max(p[0], q[0]), c[1] + max(p[1], q[1]), max(p[2], q[2])]

    s = pf.Solid()
    s.add_box(*box([near, -half, low], [far, half, high]))
    s.add_box(*box([far, -half, low], [far + BASE_COVER_FOOT, half, low + COVER_LAND]))
    for side in (-1, 1):
        s.add_box(*box([near - deep, side * rib - COVER_WALL / 2, low], [near, side * rib + COVER_WALL / 2, high]))
    first, last, *bands = BASE_AIR
    for i in range(round((last - first) / AIR_EVERY) + 1):
        at = first + i * AIR_EVERY
        for a, b in bands:
            if not (door and a < BASE_COVER_DOOR[1] + 2 * COVER_WALL):         # the door lets the air in there
                s.cut_box(*box([near - 1, at - AIR_WIDE / 2, low + a], [far + 1, at + AIR_WIDE / 2, low + b]))
    if door:
        wide, tall = BASE_COVER_DOOR
        s.cut_box(*box([near - 1, -wide, low - 1], [far + BASE_COVER_FOOT + 1, wide, low + tall]))
    for side in (-1, 1):
        p = pf.quarter_turns([BASE_COVER_SCREWS[0], side * BASE_COVER_SCREWS[1]], turn)
        s.cut_cyl([c[0] + p[0], c[1] + p[1], low - 1], [c[0] + p[0], c[1] + p[1], low + COVER_LAND + 1], COVER_HOLE)
    return s


def build():
    j = pf.joints()
    low, high = upper_arm_covers(j["J2"], j["J3"])
    solids = {"shoulder cover": shoulder_cover(j["J1"], j["J2"]), "upper arm cover": low, "elbow cover": high,
              "forearm cover": forearm_cover(j["J3"], j["J4"]), "J5 cover": j5_cover(j["J4"], j["J5"])}
    for turn, name in enumerate(BASE):
        solids[name] = base_cover(j["J1"], turn, name == "base rear cover")
    pf.draw(solids, pf.COVER)


def report():
    pf.report(PARTS, JOINTS, pf.COVER_DENSITY)


def export():
    pf.export(PARTS, HERE)
