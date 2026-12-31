"""What becomes of a tool's lock when something is not as it should be: one picture for each case of docs/tool-change.md, "What if".

    python film/what_if.py run         every case in the simulator, up to the moment that shows it (film/what_if_cases.py); minutes, and every core
    python film/what_if.py scene       the parts that film/lock.py's scene does not have, cut open in other ways too, and where each stands in every picture
    python film/what_if.py frames      only where they stand and from where they are seen
    python film/what_if.py try         the same pictures drawn coarsely without Fusion, to see whether the eye is well placed; to out/software/lock/what-if/try/
    python film/what_if.py pictures    the page's pictures out of Fusion's, with names, and what happens beside them, to docs/pictures/tool-change/

film/film_fusion.py draws them, as film/README.md says. Left out as in film/lock.py: J6 and the wrist but for the one case they matter in, the tool under its plate, wires, the holder's posts.
"""

from __future__ import annotations

import json
import math
import pickle
import sys
from functools import lru_cache

import numpy as np

import lock as L
import what_if_cases as W
from what_if_cases import CASES, D, REPO

import solids  # noqa: E402

OUT = L.OUT / "what-if"
CHIP = (0.93, 0.13, 0.55)
LEVEL = 6.2                                         # mm over J6's output: across the ring, and across the lever of the switch under it
GRAIN = 0.3
BESIDE = L.BESIDE
HEAD_AT = L.HEAD_AT
PADS = {"ramp 2": 1, "ramp 3": 2}                   # which of the three pads these views show


# ---- the parts

def made():
    """The blocks beside film/lock.py's: those cut across, the ramps and pads that it does not show, and what only one case has."""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    from holders import tool_change
    drawn = solids.parts()
    whole = L.made()
    over = solids.box((-200, -200, LEVEL - L.FACE_UP), (200, 200, 200))
    cut = lambda looks, off: {c: got for c, shapes in looks.items() if (got := [p for s in shapes for p in solids.pieces(solids.cut(s, off))])}
    out = {f"{n}, across": cut(whole[n], over) for n in ("flange", "ring", "switch", "lever")}
    missing = L.outside(D.MOUNT_PADS[2] - 12, D.MOUNT_PADS[2] + 12, 0.0)                   # the third pad and its screw
    bare_flange = {c: shapes if c not in (L.PAD, L.HEAD) else [p for s in shapes for p in solids.pieces(solids.cut(s, missing))] for c, shapes in whole["flange"].items()}
    out["flange, no pad"] = bare_flange
    for view, k in PADS.items():
        for name, looks in L.ramp_pieces(whole["ring"], bare_flange, k).items():
            out[name.replace("ramp", view)] = looks
    out["chip on a ramp"] = {CHIP: [flake()]}

    front = solids.box((-200, 0, 0), (200, 200, 400))
    bare = solids.cut(whole["holder"][L.HOLDER][0], solids.box((-200, -200, D.HOLDER_FACE - D.TOOL_PLATE + D.HOLDER_WALL + 0.3), (200, 200, 400)))
    out["holder, no studs"], out["holder, no studs, cut"] = {L.HOLDER: [bare]}, cut({L.HOLDER: [bare]}, front)
    floor = D.HOLDER_FACE - D.TOOL_PLATE
    out["chip"] = {CHIP: [solids.cylinder(chip(0.0), chip(W.IN_THE_RECESS[1]), 4.0)]}
    out["things"] = {CHIP: [solids.cylinder((*at, floor), (*at, floor + 4.0), 5.0) for at in under_lobes()]}
    out["grain"] = {CHIP: [BRepPrimAPI_MakeSphere(solids.pnt(grain()), GRAIN / 2).Shape()]}
    out["another tool"], out["another tool, cut"] = whole["tool"], whole["tool, cut"]
    out["posts"] = {L.HOLDER: [solids.placed(solids.step(REPO / "CAD" / "rack" / f"{part.replace(' ', '-')}.step"), shifted(0, by)) for what, part, by in tool_change.holder_parts(W.TOOL)[0] if what != "plate"]}
    out["wrist"] = wrist(drawn)
    return out


def chip(high):
    """A place on the axis of the chip in the recess, so high over its floor."""
    angle, r = math.radians(W.IN_THE_RECESS[0]), D.MOUNT_AT + 3
    return np.array([-r * math.cos(angle), r * math.sin(angle), D.HOLDER_FACE - D.TOOL_PLATE + high])


def flake():
    """A flat chip on the second pad, between the ramp and it, in the tool face's frame: as slanted as they are."""
    middle = L.on(D.PAD_SCREW_AT - 1.6, D.MOUNT_PADS[1] + 3.6, D.FLANGE_WALL - D.PAD_OUT - 3.6 * D.RAMP_RISE)
    around = L.on(1.0, D.MOUNT_PADS[1] + 90, L.FACE_UP) * math.cos(math.radians(D.RAMP_SLOPE)) - np.array([0, 0, math.sin(math.radians(D.RAMP_SLOPE))])
    out = L.on(1.0, D.MOUNT_PADS[1], L.FACE_UP)
    up = np.cross(out, around)
    up = up if up[2] < 0 else -up                   # towards the ring
    return solids.cylinder(middle, middle + up * W.CHIP, 2.6)


@lru_cache
def under_lobes():
    """Where, on the recess's floor, the two lobes of a waiting tool stand that are furthest to its sides."""
    lobes = [(lying() @ [*L.on(D.MOUNT_AT + 3.5, a, L.FACE_UP), 1.0])[:2] for a in (*D.MOUNT_SEATS, *D.MOUNT_STUDS, *D.TOOL_RESTS)]
    return [tuple(min((p for p in lobes if p[0] * side > 0), key=lambda p: abs(p[1]))) for side in (-1, 1)]


@lru_cache
def on_heads(beside):
    """mm that the flange stands higher than on a tool that sits, when the tool is so far beside it, across the holder: the lowest place at which no screw's head is inside its metal."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    looks = L.made()
    flange, heads = looks["flange"][L.STEEL][0], looks["tool"][L.HEAD]
    turned = np.linalg.inv(lying())[:3, :3] @ [beside, 0, 0]
    low, high = 0.0, 15.0
    while high - low > 0.02:
        mid = (low + high) / 2
        there = [solids.placed(h, shifted(0, (*turned[:2], mid))) for h in heads]
        inside = any(solids.pieces(BRepAlgoAPI_Common(flange, h).Shape()) for h in there)
        low, high = (mid, high) if inside else (low, mid)
    return high


def shifted(up, by=None):
    p = np.eye(4)[:3]
    p[:, 3] = by if by is not None else (0, 0, up)
    return p


def grain():
    """Between a ball and one of its rollers, in the tool face's frame."""
    import tool_mount
    push, _ = list(tool_mount.pairs())[1]
    middle = np.array(L.mounts.on_flange(D.MOUNT_AT, D.MOUNT_SEATS[0], tool_mount.BALL_UP))
    from holders import tool_change
    return (np.linalg.inv(tool_change.FACE) @ [*(middle - np.array(push) * D.BALL / 2), 1.0])[:3]


def askew(thick):
    """How a tool stands with that grain under a ball: the other five contacts shut."""
    import tool_mount as T
    from holders import tool_change
    base = np.array(L.mounts.on_flange(0, 0, L.FACE_UP))
    moved = np.linalg.solve(T.ROWS, np.eye(6)[1]) * thick
    p = np.eye(4)
    x, y, z = moved[3:]
    p[:3, :3] = np.array([[1, -z, y], [z, 1, -x], [-y, x, 1]])
    p[:3, 3] = moved[:3] + base - p[:3, :3] @ base
    return np.linalg.inv(tool_change.FACE) @ p @ tool_change.FACE


def wrist(drawn):
    """What J5 turns, in the arm's zero pose: the wrist's second bracket and J6."""
    import scene as films
    blocks = films.Blocks()
    films.joints(blocks, ["world", *(f"link{k}" for k in range(1, 7))])
    looks = {films.JOINT if isinstance(films.JOINT, tuple) else L.DARK: [s for body in ("link5", "link6") for s in blocks.of[body].get(films.JOINT, [])]}
    return {L.STEEL: [drawn["wrist bracket 2"]], **looks}


# ---- where things stand, and from where they are seen

KINDS = {"cut": ", cut", "across": ", across", "whole": "", "no pad": ", no pad", "head": ", head close", **{v: f", {v} close" for v in PADS}}
VIEWS = {       # what is cut away; how many mm of height the picture shows; from which side: degrees round the holder from the arm's side on, and up, or along the lock's own parts
    "above": ("whole", 150.0, (0, 52)), "open": ("cut", 100.0, (0, 15)), "above, wide": ("whole", 220.0, (0, 52)), "head": ("head", 21.0, "head"), "mouth": ("cut", 30.0, "mouth"), "switch": ("across", 27.0, "switch"),
    "behind": ("no pad", 108.0, (0, 58)), **{v: (v, 15.0, "ramp") for v in PADS}, "above, close": ("whole", 112.0, (0, 52)), "ball": ("cut", 9.0, (0, 4)), "ball, wide": ("cut", 26.0, (0, 4)), "stud": ("cut", 34.0, (0, 5)), "stud on": ("whole", 46.0, (28, 22)), "levers": ("whole", 44.0, (0, 89.9)),
    "recess": ("cut", 26.0, (0, 6)), "recess, chip": ("cut", 26.0, (0, 6)), "knock": ("whole", 60.0, (55, 16)), "from below": ("whole", 60.0, (20, -35)),
    "side": ("whole", 250.0, (62, 10)), "side, close": ("whole", 80.0, (62, 10))}
LIT = {"switch": 2.0, "from below": 1.6}            # Fusion's light comes from above: what is seen from below is shown so many times brighter
AWAY, LEAST, SIZE = 520.0, math.radians(2.5), (1320, 1056)        # mm to the eye, or nearer, as Fusion has no lens narrower than about 2 degrees
ON_LEVER = 53.0                                     # mm from the axis: the middle of a lever end


def unit(v):
    return np.array(v, float) / np.linalg.norm(v)


def stands(case, m):
    """Where each block is in this moment: name -> 4 x 4."""
    from scene import square
    flange, tool, holder, link = (np.array(m[n]) for n in ("flange", "tool", "holder", "wrist"))
    if m.get("seat"):                               # it was taken well, and is shown where it lies in its holder
        to = seat() @ np.linalg.inv(flange)
        flange, tool, link = to @ flange, to @ tool, to @ link
    if m.get("grain"):
        tool = flange @ askew(m["grain"])
    if case.get("on_heads"):                        # nor has it the ways for the screws' heads
        flange = flange.copy()
        flange[2, 3] = tool[2, 3] + on_heads(float(np.round(np.hypot(*(tool - flange)[:2, 3]), 1)))
    if "under" in case:                             # the simulator has the whole holder higher by that
        holder = holder @ np.vstack([shifted(-case["under"]), [0, 0, 0, 1]])
    sits = np.linalg.norm(flange[:3, 3] - tool[:3, 3]) < 0.5
    ring = tilted([L.lift(m["ring"]) + more for more in m["tilts"]]) if m.get("tilts") else shifted4(L.lift(m["ring"], sits))
    ring = ring @ turned(m["ring"])
    slid = np.eye(4)
    slid[:3, 3] = L.beside_the_switch(case.get("off", 0.0), 0.0, L.FACE_UP)
    out = {"flange": flange, "ring": flange @ ring, "tool": tool, "holder": holder, "holder, no studs": holder, "switch": flange @ slid, "lever": flange @ slid @ L.lever_turned(-m["ring"], case.get("off", 0.0)),
           "chip": holder, "things": holder, "grain": flange, "chip on a ramp": flange, "posts": holder, "another tool": lying(), "wrist": link}
    if case.get("low_head"):                        # it bears on the ring already, where that has stopped
        out["tool, head close"] = tool @ shifted4(L.lift(m["ring"]) - (L.SEAT - L.BACK))
    for p in out.values():
        p[:3, :3] = square(p[:3, :3])
    return out


def shifted4(up):
    return np.vstack([shifted(up), [0, 0, 0, 1]])


def turned(by):
    a, p = math.radians(by), np.eye(4)
    p[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return p


def tilted(heights):
    """How a ring lies that is so many mm further towards the tool at each of the three pads."""
    from scene import square
    pads = np.array([[*L.on(D.PAD_AT, a, L.FACE_UP)[:2], 1.0] for a in D.MOUNT_PADS])
    x, y, up = np.linalg.solve(pads, heights)
    p = shifted4(up)
    p[:3, :3] = square(np.array([[1, 0, -x], [0, 1, -y], [x, y, 1]]))
    return p


@lru_cache
def seat():
    from holders import tool_change
    return np.linalg.inv(tool_change.holder_at(W.TOOL)) @ tool_change.held(W.TOOL)


@lru_cache
def lying():
    from holders import tool_change
    return np.linalg.inv(tool_change.holder_at(W.TOOL)) @ tool_change.waiting(tool_change.TOOLS.index(W.TOOL))


def shown(case, m, view, files):
    """The blocks that this view has."""
    kind = KINDS[VIEWS[view][0]]
    only = {", across": ("flange", "ring", "switch", "lever"), ", no pad": ("flange",), ", head close": ("ring", "tool"), **{KINDS[v]: ("ring", "flange") for v in PADS}}
    if kind in only:
        return {f"{n}{kind}" for n in only[kind]} | ({"chip on a ramp"} & set(case.get("more", ())) if view in PADS else set())
    names = {"flange", "ring", "tool", "holder", "switch", "lever"} | set(case.get("more", ()))
    names -= set(case.get("hide", ())) | ({"switch", "lever"} if "flange" in case.get("hide", ()) else set())
    names = {case.get("instead", {}).get(n, n) for n in names}
    return {f"{n}{kind}" if f"{n}{kind}" in files else n for n in names}


def point(name, case, m, at):
    """A named place in the holder's frame."""
    here = lambda block, p: (at[block] @ [*p, 1.0])[:3]
    side = np.sign((np.linalg.inv(at["holder"]) @ [*(m.get("touching") or (0, 0, 0)), 1.0])[0]) or 1.0
    floor, wall = D.HOLDER_FACE - D.TOOL_PLATE, D.MOUNT_AT + D.TOOL_LOBE + D.HOLDER_AIR
    chip_x, thick = chip(0.0)[0], W.IN_THE_RECESS[1]
    shut, beside = L.lever_rests()
    out = L.lever_out(-m["ring"])
    studs = {s: here("holder", (-ON_LEVER, s * (D.HOLDER_STUDS[1] - D.HOLDER_STUD / 2), 180.5)) for s in (-1, 1)}
    near = L.LEVER if here("ring", L.on(ON_LEVER, L.LEVER, L.BACK))[0] < 0 else L.LEVER - 180       # the lever end on that side on which the studs are looked at
    empty = D.MOUNT_PADS[2]
    lever = here("ring", L.on(ON_LEVER, near, L.BACK))
    air = sorted((-1, 1), key=lambda s: abs(studs[s][1] - lever[1]))
    places = {
        "head foot": lambda: here("tool", L.on(D.MOUNT_AT + BESIDE, HEAD_AT, L.SEAT - 0.1)), "head top": lambda: here("tool", L.on(D.MOUNT_AT, HEAD_AT, L.SEAT - D.STUD_HEAD_HIGH + 0.4)),
        "ring lever": lambda: here("ring", L.on(ON_LEVER, L.LEVER - 180, L.BACK)), "hand": lambda: hand(at)[0],
        "pocket": lambda: here("flange", L.on(D.PAD_AT, empty, D.FLANGE_WALL + 1.0)), "pocket, cut": lambda: here("flange", L.on(D.PAD_SCREW_AT, empty - 2.0, D.FLANGE_WALL + 1.6)),
        "ring on the wall": lambda: here("flange", L.on(D.PAD_SCREW_AT, empty - 5.6, D.FLANGE_WALL)),
        "chip on a ramp": lambda: here("flange", L.on(D.PAD_SCREW_AT, D.MOUNT_PADS[1] + 3.6, D.FLANGE_WALL - D.PAD_OUT - 3.6 * D.RAMP_RISE - W.CHIP / 2)), "pad 2": lambda: here("flange", L.on(D.PAD_SCREW_AT, D.MOUNT_PADS[1] + 5.0, D.FLANGE_WALL + 0.8)),
        "flange top": lambda: here("flange", L.on(18.0, 100, 0.0)), "mouth": lambda: here("flange", L.on(D.MOUNT_AT, HEAD_AT - 7.0, D.FLANGE)),
        "flange face": lambda: here("flange", L.on(D.MOUNT_AT, 73, D.FLANGE)),
        "tool edge": lambda: here("tool", L.on(D.MOUNT_AT, 74, L.FACE_UP + 5)), "lobe": lambda: here("tool", (side_x("tool", at) * (D.MOUNT_AT + D.TOOL_LOBE - 1.5), 0, D.TOOL_PLATE - 1.0)),
        "lobe over the chip": lambda: here("holder", (chip_x - 3.0 * np.sign(chip_x), 0.0, floor + thick + 3.0)), "chip": lambda: here("holder", (chip_x, 0.0, floor + thick / 2)),
        "thing": lambda: here("holder", (*under_lobes()[1], floor + 2.0)), "holder edge": lambda: here("holder", (52.0, 0.0, 161.0)), "plate, this side": lambda: here("holder", (68.0 * side, -30.0, 164.0)), "recess floor": lambda: here("holder", (wall - 2.5, 0.0, floor)),
        "wrist edge": lambda: at["wrist"][:3, :3] @ wrist_edge() + at["wrist"][:3, 3], "landed": lambda: np.array(m["touching"]), "touching": lambda: np.array(m["touching"]), "on the stud": lambda: np.array(m["touching"]),
        "another": lambda: (lying() @ [*L.on(D.MOUNT_AT, 74, L.FACE_UP + 5), 1.0])[:3],
        "switch": lambda: here("switch", L.beside_the_switch(20.0, 2.5, LEVEL)), "lever tip": lambda: here("flange", L.beside_the_switch(shut + out, beside, LEVEL)),
        "ball": lambda: here("tool", L.on(D.MOUNT_AT, D.MOUNT_SEATS[0], 18.0)),
        "grain": lambda: here("flange", grain()), "roller": lambda: here("flange", L.on(D.MOUNT_AT, D.MOUNT_SEATS[0] - 10.0, 12.6)),
        "air, less": lambda: (studs[air[0]] + [0, lever[1] + (1 if studs[air[0]][1] > lever[1] else -1) * D.RING_LEVER[1] / 2 - studs[air[0]][1], 0] + studs[air[0]]) / 2,
        "air, more": lambda: (studs[air[1]] + [0, lever[1] + (1 if studs[air[1]][1] > lever[1] else -1) * D.RING_LEVER[1] / 2 - studs[air[1]][1], 0] + studs[air[1]]) / 2}
    return places[name]()


def hand(at):
    """Where a hand pushes at a lever end to open the ring: from here to there."""
    lever, r = L.LEVER - 180, ON_LEVER - 2.0
    return [(at["ring"] @ [*(L.on(r, lever + 6.5, L.BACK + 1.0) + by * L.on(1.0, lever + 90.0, L.FACE_UP)), 1.0])[:3] for by in (30.0, 0.0)]


def side_x(block, at):
    return 1.0 if at[block][0, 0] > 0 else -1.0


@lru_cache
def wrist_edge():
    import scene as films
    c = films.corners(solids.parts()["wrist bracket 2"])
    return c[c[:, 0].argmin()]


def eye(view, case, m, at):
    """From where it is looked at, what is in the middle, and which way is up."""
    here = lambda block, p: (at[block] @ [*p, 1.0])[:3]
    _, _, way = VIEWS[view]
    up = np.array([0.0, 0.0, 1.0])
    if way == "switch":                             # from the tool's side, the way out from J6's axis to the top
        target = here("flange", L.beside_the_switch(21.5, -1.0, LEVEL))
        return target + from_(view) * at["flange"][:3, 2], target, at["flange"][:3, :3] @ (L.beside_the_switch(1, 0, L.FACE_UP))
    if way in ("head", "ramp", "mouth"):            # straight from outside, a little from above, on the middle of the way that a head, or a pad, has along the ring
        r, angle, high = {"head": (D.MOUNT_AT, L.HEAD_MIDDLE + m["ring"], 4.6), "mouth": (D.MOUNT_AT, HEAD_AT, 9.0),
                          "ramp": (D.PAD_SCREW_AT, D.MOUNT_PADS[PADS.get(view, 0)] + 4.5, 7.8)}[way]
        target = here("flange", L.on(r, angle, high))
        away = unit(unit(here("flange", L.on(r + 1, angle, high)) - target) + math.tan(math.radians(3.0 if way == "ramp" else 9.0)) * up)
        return target + from_(view) * away, target, up
    around, high = (math.radians(q) for q in way)
    away = np.array([math.sin(around) * math.cos(high), math.cos(around) * math.cos(high), math.sin(high)])
    lever = here("ring", L.on(ON_LEVER, L.LEVER, L.BACK + 1.5))
    lever = lever if lever[0] < 0 else here("ring", L.on(ON_LEVER, L.LEVER - 180, L.BACK + 1.5))
    chip_x = chip(0.0)[0]
    floor = D.HOLDER_FACE - D.TOOL_PLATE
    target = {"above": lambda: np.array([0, 0, 176.0]), "above, close": lambda: np.array([0, 0, 180.0]), "above, wide": lambda: np.array([0, 40.0, 176.0]), "open": lambda: np.array([0, 0, 181.0]), "behind": lambda: here("flange", (0, 0, -6.0)), "ball, wide": lambda: here("flange", L.on(D.MOUNT_AT, D.MOUNT_SEATS[0], 14.0)), "ball": lambda: here("flange", grain()), "stud": lambda: lever,
              "stud on": lambda: np.array(m["touching"]), "levers": lambda: np.array([-ON_LEVER, 0.0, 180.0]), "recess": lambda: np.array([40.0, 0.0, floor + 4.0]),
              "recess, chip": lambda: np.array([chip_x, 0.0, floor + 4.0]), "knock": lambda: np.array(m["touching"]), "from below": lambda: np.array(m["touching"]),
              "side": lambda: np.array([0, 30.0, 205.0]), "side, close": lambda: np.array(m["touching"])}[view]()
    if view in ("knock", "side", "side, close", "stud on") and m.get("touching") and m["touching"][0] < -1:       # from the side on which it happens
        away[0] = -away[0]
    if view == "levers":
        up = np.array([0.0, -1.0, 0.0])
    return target + from_(view) * away, target, up


def from_(view):
    return min(AWAY, VIEWS[view][1] / 2 / math.tan(LEAST / 2))


def angle(view):
    return 2 * math.atan(VIEWS[view][1] / 2 / from_(view))


def pixels(view, seen_from, points):
    eye_, target, up = (np.array(v, float) for v in seen_from)
    ahead = unit(target - eye_)
    right = unit(np.cross(ahead, up))
    p = np.atleast_2d(points) - eye_
    f = SIZE[1] / 2 / math.tan(angle(view) / 2)
    deep = p @ ahead
    return np.column_stack([SIZE[0] / 2 + f * (p @ right) / deep, SIZE[1] / 2 - f * (p @ np.cross(right, ahead)) / deep])


# ---- what can be asked for

def _one(name):
    return name, CASES[name]["get"]()


def run(only=()):
    from workers import side_by_side
    OUT.mkdir(parents=True, exist_ok=True)
    file = OUT / "moments.pkl"
    got = pickle.loads(file.read_bytes()) if only and file.exists() else {}
    with side_by_side(7) as pool:
        for name, m in pool.map(_one, only or CASES):
            got[name] = m
            print(f"{name}: ring {m['ring']:.1f}, {'held' if m['locked'] else 'free'}, {m['gap']:.2f} mm between tool and flange, {m.get('most', m['press']):.0f} N. {m['said']}")
    file.write_bytes(pickle.dumps(got))
    return 0


def moments():
    return pickle.loads((OUT / "moments.pkl").read_bytes())


def scene():
    import scene as films
    OUT.mkdir(parents=True, exist_ok=True)
    for name, looks in made().items():
        films.write(OUT / f"{name.replace(', ', '-').replace(' ', '-')}.step", name, looks)
    return frames()


def frames():
    first = json.loads((L.SCENE / "scene.json").read_text(encoding="utf-8"))["blocks"]
    mine = [*(f"{n}, across" for n in ("flange", "ring", "switch", "lever")), "flange, no pad", *(f"{n}{KINDS[v]}" for v in PADS for n in ("ring", "flange")), "chip on a ramp",
            "holder, no studs", "holder, no studs, cut", "chip", "things", "grain", "another tool", "another tool, cut", "posts", "wrist"]
    files = {**{n: f"../scene/{f}" for n, f in first.items() if not n.endswith(", ramp close")}, **{n: f"{n.replace(', ', '-').replace(' ', '-')}.step" for n in mine}}
    views = {v: {"folder": v.replace(", ", "-").replace(" ", "-"), "angle": angle(v), "size": list(SIZE), "without": []} for v in VIEWS}
    out, got = [], moments()
    for name, case in CASES.items():
        m = got[name]
        at = stands(case, m)
        places = {n: at.get(n, at[base(n)])[:3].tolist() for n in files}
        for view, _ in case["shows"]:
            there = shown(case, m, view, files)
            out.append({"t": 0.0, "case": name, "places": places, "without": [n for n in files if n not in there], "eyes": {view: [np.array(v).tolist() for v in eye(view, case, m, at)]}})
    (OUT / "scene.json").write_text(json.dumps({"fps": 1, "blocks": files, "views": views, "frames": out}), encoding="utf-8")
    print(f"{len(files)} blocks, {len(CASES)} cases, {len(out)} pictures")
    return 0


def base(name):
    for kind in KINDS.values():
        if kind and name.endswith(kind):
            return name[: -len(kind)]
    return name


def told():
    return json.loads((OUT / "scene.json").read_text(encoding="utf-8"))


def coarse():
    """Every picture as MuJoCo draws it, in Fusion's place."""
    import meshes
    import mujoco
    import scene as films
    from PIL import Image
    told_, kept = told(), OUT / "coarse.pkl"
    have = pickle.loads(kept.read_bytes()) if kept.exists() else {}
    for name, file in told_["blocks"].items():
        path = (OUT / file).resolve()
        mark = path.stat().st_mtime
        if have.get(name, (0,))[0] == mark:
            continue
        looks = {}
        for _, piece, faces in films.leaves(path):
            looks.setdefault(films.main_colour(faces, L.DARK), []).append(meshes.triangles(piece, 0.08, 0.3))
        have[name] = mark, {c: np.concatenate(t) for c, t in looks.items()}
    kept.write_bytes(pickle.dumps(have))
    spec = mujoco.MjSpec()
    spec.visual.global_.offwidth, spec.visual.global_.offheight = SIZE
    spec.visual.map.znear, spec.visual.map.zfar = 0.01, 100
    spec.visual.headlight.ambient, spec.visual.headlight.diffuse = [.45] * 3, [.6] * 3
    spec.worldbody.add_camera(name="eye")
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=[1, 1, 1], rgb2=[1, 1, 1], width=64, height=64)
    for name in told_["blocks"]:
        body = spec.worldbody.add_body(name=name, mocap=True)
        for i, (colour, tri) in enumerate(have[name][1].items()):
            mesh = spec.add_mesh(name=f"{name} {i}")
            points = tri.reshape(-1, 3) / 100
            mesh.uservert, mesh.userface = points.ravel(), np.arange(len(points)).ravel()
            mesh.inertia = mujoco.mjtMeshInertia.mjMESH_INERTIA_SHELL
            body.add_geom(name=f"{name} {i}", type=mujoco.mjtGeom.mjGEOM_MESH, meshname=mesh.name, rgba=[*colour, 1], contype=0, conaffinity=0)
    model = spec.compile()
    data, look = mujoco.MjData(model), model.geom_rgba[:, 3].copy()
    folder = OUT / "try"
    folder.mkdir(exist_ok=True)
    with mujoco.Renderer(model, SIZE[1], SIZE[0]) as drawer:
        for k, f in enumerate(told_["frames"]):
            for name, p in f["places"].items():
                b, p = model.body(name).mocapid[0], np.array(p)
                data.mocap_pos[b] = p[:, 3] / 100
                mujoco.mju_mat2Quat(data.mocap_quat[b], p[:, :3].ravel())
            for g in range(model.ngeom):
                model.geom_rgba[g, 3] = 0.0 if model.body(model.geom_bodyid[g]).name in f["without"] else look[g]
            (view, (eye_, target, up)), = f["eyes"].items()
            ahead = unit(np.array(target) - eye_)
            right = unit(np.cross(ahead, up))
            model.cam_pos[0], model.cam_fovy[0] = np.array(eye_) / 100, math.degrees(told_["views"][view]["angle"])
            mujoco.mju_mat2Quat(model.cam_quat[0], np.column_stack([right, np.cross(right, ahead), -ahead]).ravel())
            mujoco.mj_forward(model, data)
            drawer.update_scene(data, camera="eye")
            Image.fromarray(drawer.render()).save(folder / f"{k:04d}.png")
    return sheets(lambda k, view: Image.open(folder / f"{k:04d}.png"), OUT / "try", "sheet-")


def drawn_by_fusion(k, view):
    from PIL import Image
    drawn = Image.open(OUT / "pictures" / told_cached()["views"][view]["folder"] / f"{k:04d}.png").convert("RGB")
    return drawn.point(lambda v: min(int(v * LIT[view]), 255)) if view in LIT else drawn


@lru_cache
def told_cached():
    return told()


# ---- the sheets

WIDE, SEEN, EDGE, TEXT = 2000, (670, 536), 24, 560


def sheets(picture, folder, before=""):
    folder.mkdir(parents=True, exist_ok=True)
    k = 0
    for name, case in CASES.items():
        views = [v for v, _ in case["shows"]]
        sheet = one_sheet(name, case, [picture(k + i, v) for i, v in enumerate(views)])
        k += len(views)
        L.few(sheet).save(folder / f"{before}{name.replace('_', '-')}.png", optimize=True)
    print(f"{len(CASES)} sheets in {folder}")
    return 0


def one_sheet(name, case, pictures):
    from PIL import Image, ImageDraw
    m, scale = moments()[name], SEEN[0] / SIZE[0]
    at = stands(case, m)
    sheet = Image.new("RGB", (WIDE, 660), L.PAPER)
    pen = ImageDraw.Draw(sheet)
    L.words(pen, (EDGE, 14), f"{case['number']}  {case['title']}", 38, bold=True)
    for i, (im, (view, names)) in enumerate(zip(pictures, case["shows"])):
        x0, y0 = i * (SEEN[0] + 12), 110
        sheet.paste(im.resize(SEEN, Image.LANCZOS), (x0, y0))
        if case.get("off") and view == "switch":      # where its key would have set it
            dashed(pen, pixels(view, eye(view, case, m, at), [(at["flange"] @ [*L.beside_the_switch(o, s, LEVEL), 1.0])[:3] for o, s in ((16.9, -6.4), (23.4, -6.4), (23.4, 6.4), (16.9, 6.4))]) * scale + [x0, y0])
        if case.get("pushed") and view.startswith("above"):
            a, b = pixels(view, eye(view, case, m, at), hand(at)) * scale + [x0, y0]
            L.arrow(pen, a, b, L.PAPER, 16, tip=36)
            L.arrow(pen, a, b, L.INK, 9, tip=28)
        for said, place, *where_ in names:
            to = pixels(view, eye(view, case, m, at), point(place, case, m, at))[0] * scale + [x0, y0]
            # a name stands above or below the picture's middle, on the side its place is on
            high = y0 + (SEEN[1] - 24 if where_ else 22)
            wide = pen.textlength(said, font=L.font(28))
            middle = min(max(to[0], x0 + wide / 2 + 14), x0 + SEEN[0] - wide / 2 - 14)
            L.named(pen, said, (middle, high), tuple(to), 28)
    x, y = 2 * (SEEN[0] + 12) + 24, 104
    for head, text in (("What happens", case["happens"]), ("What the arm notices", case["notices"]), ("What it does", case["does"])):
        if not text:
            continue
        L.words(pen, (x, y), head, 27, L.SOFT)
        y += 36
        for line in lines(pen, text, WIDE - x - EDGE, 29):
            L.words(pen, (x, y), line, 29)
            y += 37
        y += 18
    if y > 660:
        print(f"{name}: its text is {y - 660} too long")
    return sheet


def dashed(pen, corners):
    for a, b in zip(corners, np.roll(corners, -1, axis=0)):
        n = max(int(np.linalg.norm(b - a) // 14), 1)
        for i in range(n):
            pen.line((*(a + (b - a) * i / n), *(a + (b - a) * (i + 0.55) / n)), fill=L.INK, width=2)


def lines(pen, text, wide, size):
    out = [""]
    for word in text.split():
        longer = f"{out[-1]} {word}".strip()
        if pen.textlength(longer, font=L.font(size)) > wide:
            out.append(word)
        else:
            out[-1] = longer
    return out


def pictures():
    return sheets(drawn_by_fusion, L.PICTURES / "what-if")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    asked = {"run": run, "scene": scene, "frames": frames, "try": coarse, "pictures": pictures}
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in asked:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(run(sys.argv[2:]) if what == "run" else asked[what]())
