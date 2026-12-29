"""Does the arm go together? Read from the drawn parts (STEP files).

Run:  python CAD/fit.py          (well under a minute)

  overlaps   no two parts, or a part and a joint, share space in the zero pose
  order      every part, joint, wire and bought thing is fitted in one step of arm/order.toml. The next three go by it
  screws     every screw's hole is there, the screw can be put in, and a straight key reaches its head past everything already fitted
  threads    every one ends in a thread that is drawn, in line with it, of its size and deep enough: in a joint, in our metal, in a holder's post, in a steel
             strip under the bench or in the mast
  turning    a part that is round about its screw, as a post is, turns along with it as it is tightened. So it stands in something that keeps it from turning, or it has two
             flats, and a spanner gets to them past everything already fitted. Or its other end's screw is in, glued, and at least three times as tight
  covers     a printed cover's screw holds the cover and nothing else: where it passes a metal part, that part's hole is wider than a screw's
  seats      every part is centred by the ground seats of the joints it touches, not by their end caps; the two bars by a plug that fits both bores
  again      what is tightened once more (screws.AGAIN) is still reached by a key then: after the first weeks, on the finished arm, or before something comes that covers it
  gaps       how wide the gap is at each turning joint's edge, where a finger could go
  mounts     what stands on the metal is bolted to it: every hole of mounts.py is drawn, with metal round it, a tap gets to it, the
             thing it is for covers it, a key gets to its screw, enough of the screw is in metal and its end meets nothing; and nothing
             stands on metal, or on a joint, that neither mounts.py nor arm/held.toml says how it is held
  zero pins  a pin finds its way through both sides of every joint, with only the tool and its camera taken off; and on the finished arm in its skin, with nothing more
             taken off than COVERS names
"""

from __future__ import annotations

import sys
import tomllib
from functools import lru_cache
from itertools import combinations

import numpy as np

import dims
import looked
import mounts
import order
import solids
from screws import AGAIN, AGAIN_BEFORE, HEAD_HIGH, HOLDERS, SCREWS, SHORT, WASHER

sys.path.append(str(solids.CAD / "skin"))
from workers import side_by_side  # noqa: E402

KEY_LONG = 90.0             # an ordinary hex key's long arm with the hand on it
KEY_ARM = {5.5: 56.0, 13.0: 90.0}   # mm, that arm by the screw's head: M3's key is 2.5 mm, M8's 6 (ISO 2936)
TAP = (28.0, 16.0)          # how far an ordinary short tap (M3: 56 mm in all) stands out of its hole, and the room its holder takes behind that
SPRUNG = {"mark's sensor": .3}         # stands off the metal so far until its screw bends it down: so the sensor is pressed against the end of its hole
STACK = 30.0                # how far out from the metal a thing may lie that such a screw still holds: a board on a spacer
IN_METAL = 1.5              # a screw goes at least this many of its diameters into metal
IN_STEEL = 1.0              # and into a steel strip
HELD_FAST, OTHER_END = 3.0, {"camera heads to their posts": "camera posts to yoke"}      # a post does not turn along with one end's screw if the other end's is in, glued, and so many times as tight
SPANNER, OPENS = (14.0, 58.0, 24.0, 200.0), 24.0     # the adjustable spanner on the parts list at its largest: how thick, its head's and its handle's width, how long; how far it opens
LOOSE = 4.0                 # degrees a part may turn before what it stands in stops it
ZERO_PIN_LONG = 60.0
ASIDE = {"J4": 45.0}         # degrees J5 is turned for J4's zero pin: with J5 at zero, J6's back is in the pin's way
# each joint: the part its ring sits in, and the part on its output
HOLDS = {"J1": ("base top", "shoulder bracket"), "J2": ("shoulder bracket", "upper arm"), "J3": ("upper arm", "forearm"),
         "J4": ("forearm end wall", "wrist bracket 1"), "J5": ("wrist bracket 1", "wrist bracket 2"), "J6": ("wrist bracket 2", "tool flange")}
GRIP = 2.0              # mm of a ground seat a part has to lie over
# all but the shoulder bracket lie flat, without a rim: a plug in both bores centres them while they are screwed on (dims.PLUGS, docs/mechanics.md)
GAPS = [("J1", "shoulder bracket", "base top", 48, 62), ("J2", "upper arm", "shoulder bracket", 44, 60),
        ("J3", "forearm", "upper arm", 39, 48), ("J4", "wrist bracket 1", "forearm end wall", 27, 46),
        ("J5", "wrist bracket 2", "wrist bracket 1", 27, 40), ("J6", "tool flange", "wrist bracket 2", 27, 40)]


def seats(shape, d, into, joint, radius):
    """Where the screw heads sit: the head's end of every hole of this size and direction."""
    into, out = np.array(into, float), []
    for h in solids.Probe(shape).rounds():
        if not h["whole"] or abs(2 * h["r"] - d) > .05 or abs(abs(h["axis"] @ into) - 1) > 1e-3:
            continue
        if joint is not None:
            v = h["at"] - joint["face"]
            if abs(np.linalg.norm(v - (v @ into) * into) - radius) > .3:
                continue
        out.append(h["at"] - into * h["height"] / 2)
    return out


def screw_places(group, drawn, joints):
    """The point under each head of one group of screws.SCREWS, and the way the screws go. A hole that another group's screw
    comes through from further out is that group's: a cover's screw through a part under it."""
    name, _, _, _, _, part, d, _, circle, into, *_ = group
    at, into = seats(drawn[part], d, into, joints[circle[0]] if circle else None, circle[1] if circle else 0), np.array(into, float)
    if circle is None:
        over = [p for g in SCREWS if g[8] is None and g[5] != part and np.array(g[9], float) @ into > 1 - 1e-3
                for p in seats(drawn[g[5]], g[6], g[9], None, 0)]
        at = [p for p in at if not any(np.linalg.norm(np.cross(q - p, into)) < .3 and (q - p) @ into < 0 for q in over)]
        ring = [p for g in SCREWS if g[8] and g[5:7] == (part, d) for p in seats(drawn[part], d, g[9], joints[g[8][0]], g[8][1])]
        at = [p for p in at if not any(np.linalg.norm(np.cross(q - p, into)) < .3 for q in ring)]      # screws on a circle of their own, where they are the same size
    return [p - WASHER.get(name, 0.0) * into for p in at], into


@lru_cache
def everything():
    """Every part, joint and bought thing with its solids, and which bought things are there with each set of options."""
    out = {n: [s] for n, s in solids.parts().items()} | {n: [s for g in solids.joint_shapes(j).values() for s in g] for n, j in solids.joints().items()}
    fits = []
    for fitted in solids.bought_items.FITTINGS:
        now = solids.bought(fitted)
        fits.append({s["name"] for s, _ in now})
        out |= {s["name"]: pieces for s, pieces in now}
    return out, fits


def names():
    """What the steps may call by its name. Not what only the hot tool's other printhead has: no step has that one."""
    all_, fits = everything()
    other = set().union(*fits) - set().union(*(on for f, on in zip(solids.bought_items.FITTINGS, fits) if "Rapido" not in f))
    return [n for n in all_ if n not in other]


def in_the_way(thing=None, screws=None, before=False):
    """What is already fitted then, by arm/order.toml: [(name, solid, box)]. Of the options only those that can be on with the thing.
    Without a thing and without screws: the finished arm with its boards, and the tools' holders on the bench."""
    all_, fits = everything()
    fixed = [*solids.parts(), *solids.joints()]
    if thing is None and screws is None:
        import room                                         # here, as it reads this file itself
        there = set(fixed).union(*(on for fitted, on in zip(solids.bought_items.FITTINGS, fits) if "boards" in fitted))
        return [(n, s, _box(s)) for n in sorted(there) if room.ROOM not in n for s in all_[n]] + [(n, s, _box(s)) for n, s in room.holders() if ", screw " not in n]
    names = order.there(tuple(all_), thing, screws, before) or set()
    together = set(fixed).union(*[f for f in fits if thing in f or thing in fixed or thing is None and not (f - fits[0])])
    return [(n, s, _box(s)) for n in sorted(names & together) for s in all_[n]]


def hits(tool, things):
    box = _box(tool)
    return sorted({n for n, s, b in things if not b.IsOut(box) and solids.common(tool, s) > .3})


def screw_group(i):
    name, size, long, head, key, part, d, count, circle, into = SCREWS[i]
    parts, joints = solids.parts(), solids.joints()
    out = -np.array(into, float)
    at, _ = screw_places(SCREWS[i], parts, joints)
    obstacles = in_the_way(screws=name)
    if part.endswith("cover"):
        at = [p + 2 * dims.LAYER * out for p in at]        # the two thin bridge layers printed under a sunk head
    blocked = []
    for p in at:
        room = solids.cylinder(p + .05 * out, p + (long + .6 * head) * out, head)
        shaft = solids.cylinder(p + .05 * out, p + KEY_LONG * out, key)
        for what, tool in (("cannot be put in", room), ("no key reaches it", shaft)):
            by = hits(tool, obstacles)
            if by:
                blocked.append((what, by, [round(float(c)) for c in p]))
                break
    return name, f"{size} x {long}", count, len(at), blocked


def again(name):
    """Whether a key still reaches the screws of one line of screws.AGAIN when they get their second round, and where the screw has to come out, whether it can: what is wrong,
    in words."""
    import fasteners
    import room
    group = next((g for g in SCREWS if g[0] == name), None)
    if group:
        at, into = screw_places(group, solids.parts(), solids.joints())
        places, long, head, own = [(p, into) for p in at], group[2], group[3], {group[5]}
    elif name in HOLDERS:
        places, long, head, own = room.holder_screws()[name], HOLDERS[name][0], 13.0, set()
    else:
        held = [m for m in fasteners.mount_screws() if m[0].startswith(name)]
        places, long, head, own = [(m[5], m[6]) for m in held], held[0][3] if held else 0, mounts.HEAD["M3"], {m[0] for m in held} | {name}
    if not places:
        return [f"{name}: to be tightened again, but there is no such screw"]
    key = {g[3]: g[4] for g in SCREWS}[head]
    own |= order.held_aside(name)
    cover = AGAIN_BEFORE.get(name)
    wrong, obstacles = [], [q for q in (in_the_way(cover, before=True) if cover else in_the_way()) if q[0] not in own]
    when = f"before this comes: {cover}" if cover else "on the finished arm"
    for p, into in places:
        out = -np.array(into, float)
        tools = [("no key reaches it", solids.cylinder(p + (HEAD_HIGH[head] + .05) * out, p + (HEAD_HIGH[head] + KEY_ARM[head]) * out, key))]
        if AGAIN[name]:
            tools.append(("it does not come out", solids.cylinder(p + .05 * out, p + (long + .6 * head) * out, head)))
        for what, tool in tools:
            if by := hits(tool, obstacles):
                wrong.append(f"{name}, tightened again {when}: {what} at {', '.join(f'{c:.0f}' for c in p)}: {', '.join(by)} in the way")
    return wrong


def alone(i):
    """A printed cover's screw holds the cover and nothing else. Plastic under a head creeps, so a metal part that such a screw
    also clamps would come loose with it: where the screw passes one on the way to its thread, the hole there is wider than a
    screw hole. The metal parts it passes in a hole of a screw's size."""
    name, _, long, _, _, part, d, _, _, into = SCREWS[i]
    if not part.endswith("cover"):
        return []
    parts = solids.parts()
    at, into = screw_places(SCREWS[i], parts, solids.joints())
    held = set()
    for other, shape in parts.items():
        if other.endswith("cover"):
            continue
        for h in solids.Probe(shape).rounds():
            if h["whole"] and abs(2 * h["r"] - d) < .05 and abs(abs(h["axis"] @ into) - 1) < 1e-3:
                v = [h["at"] - p for p in at]
                if any(0 < w @ into < long and np.linalg.norm(w - (w @ into) * into) < .3 for w in v):
                    held.add(other)
    return [f"{name}: its screws also hold the {other}, which then stands on creeping plastic" for other in sorted(held)]


@lru_cache
def holes(part):
    """The whole round holes of one drawn part, and the part to ask about its metal."""
    metal = solids.Probe(solids.parts()[part])
    return [h for h in metal.rounds() if h["whole"]], metal


@lru_cache
def beside_the_arm():
    """The same for what is no part of the arm and has threads for our M8: the holders' posts, the cameras' posts on the yoke, the strips under the bench, the camera's mast."""
    import room                                             # here, as it reads this file itself
    out = {}
    for n, s in (*room.holders(), *room.strips()):
        if ", screw " not in n:
            metal = solids.Probe(s)
            out[n] = [h for h in metal.rounds() if h["whole"]], metal
    for s in solids.bought_items.shapes():
        if s.get("printed") == "probe post":                    # the two on the camera yoke
            metal = solids.Probe(solids.own_board(s))
            out[s["name"]] = [h for h in metal.rounds() if h["whole"]], metal
        for thread, deep in s.get("tapped", {}).items():
            along = s["axes"][:, int(np.argmax(s["size"]))]
            out[s["name"]] = [dict(r=TAPPED[thread] / 2, at=s["at"] + way * (max(s["size"]) - deep) / 2 * along, axis=along, height=deep) for way in (1, -1)], solids.Probe(solids.block(s["at"], s["axes"], s["size"]))
    return out


TAPPED = {"M3": dims.M3_TAP, "M8": dims.M8_TAP}


def threads(p, into, size, ours):
    """The threads of this size in line with a screw whose head sits at p: [(where it begins, where it ends, mm from the head; whether it is closed there; how many diameters are asked; in which part)]."""
    found = []
    for name, (drawn, metal) in ours.items():
        for h in drawn:
            v = h["at"] - p
            if abs(2 * h["r"] - TAPPED[size]) < .05 and abs(abs(h["axis"] @ into) - 1) < 1e-3 and np.linalg.norm(np.cross(v, into)) < .05:
                low, high = v @ into - h["height"] / 2, v @ into + h["height"] / 2
                if high > 0:
                    found.append((low, high, metal.metal(p + (high + .5) * into), IN_STEEL if name.startswith("bench strip") else IN_METAL, name))
    return found


def grip(name, size, long, places, find):
    """How many mm of thread each screw of one group is in, the least of them, and what is wrong, in words. `find` gives the threads in line with one."""
    least, wrong, none = long, set(), []
    for p, into in places:
        found = find(p, into)
        if not found:
            none.append(", ".join(f"{c:.0f}" for c in p))
            continue
        low, high, closed, diameters, *_ = min(found)
        now, asked = min(long, high) - max(low, 0.0), SHORT.get(name, diameters * float(size[1:]))
        least = min(least, now)
        if now < asked - .05:
            wrong.add(f"{name}: {size} x {long} is only {max(now, 0.0):.1f} mm in its thread")
        if closed and long > high - .5:
            wrong.add(f"{name}: {size} x {long} goes {long - low:.1f} mm in, and its thread ends after {high - low:.1f}")
    if none:
        wrong.add(f"{name}: {len(none)} of {len(places)} have no {size} thread in line with them, at {'; '.join(none)}")
    return name, 0.0 if none else least, sorted(wrong)


def in_thread(i):
    """One group of screws.SCREWS against its threads, as grip() says it."""
    name, size, long, _, _, part, _, _, circle, *_ = SCREWS[i]
    joints = solids.joints()
    at, into = screw_places(SCREWS[i], solids.parts(), joints)
    j = joints.get(circle[0]) if circle and size == "M3" else None
    side = "ring" if j and HOLDS[circle[0]][0] == part else "output" if j and HOLDS[circle[0]][1] == part else None
    if side and into @ j["axis"] < 0:                       # EYOU's thread, whose end is taken as closed
        low, high = j["spec"]["threads"][side]
        return grip(name, size, long, [(p, into) for p in at], lambda p, _: [(low - (sits := (j["face"] - p) @ j["axis"]), high - sits, True, IN_METAL)])
    ours = {n: holes(n) for n in solids.parts()} | (beside_the_arm() if part in ("base plate", "camera yoke") else {})
    return grip(name, size, long, [(p, into) for p in at], lambda p, way: threads(p, way, size, ours))


def in_holders(_):
    """The groups of screws.HOLDERS the same way, and whether there are as many as are bought."""
    import room
    tools = len(room.tool_change.HOLDERS["at"])
    out = []
    for name, places in room.holder_screws().items():
        long, each, at_every = HOLDERS[name]
        _, least, wrong = grip(name, "M8", long, places, lambda p, way: threads(p, way, "M8", beside_the_arm()))
        out.append((name, least, wrong + ([] if len(places) == each * (tools if at_every else 1) else [f"{name}: {len(places)} places, {each * (tools if at_every else 1)} screws"])))
    return out


def turned(shape, p, into, degrees):
    """A solid turned about a screw's axis."""
    a, t = np.radians(degrees), np.eye(4)
    k = np.cross(np.eye(3), into) * -1
    t[:3, :3] = np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k
    t[:3, 3] = p - t[:3, :3] @ p
    return solids.placed(shape, t)


def round_about(shape, p, into):
    """Whether a solid is round about this axis, so that no hand or vice finds a corner on it: turned, it still fills the same space, but for a flat or two."""
    middle = np.mean([_box(shape).CornerMin().Coord(), _box(shape).CornerMax().Coord()], axis=0) - p
    if np.linalg.norm(middle - (middle @ into) * into) > 1.0:
        return False
    return min(solids.common(shape, turned(shape, p, into, by)) for by in (30.0, 45.0)) > .95 * solids.volume(shape)


def flats(shape, p, into):
    """Pairs of flats on both sides of an axis: (how far across, the direction out of one of them, from where to where along the axis)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    one = []
    for f in solids.faces(shape):
        s = BRepAdaptor_Surface(f)
        if not str(s.GetType()).endswith("Plane"):
            continue
        n = np.array(s.Plane().Axis().Direction().Coord())
        if abs(n @ into) < 1e-3:
            box, at = _box(f), np.array(s.Plane().Location().Coord()) - p
            ends = sorted(np.array(c.Coord()) @ into - p @ into for c in (box.CornerMin(), box.CornerMax()))
            one.append((n * np.sign(at @ n), abs(at @ n), *ends))
    return [(a[1] + b[1], a[0], max(a[2], b[2]), min(a[3], b[3])) for a, b in combinations(one, 2) if a[0] @ b[0] < -.999 and min(a[3], b[3]) > max(a[2], b[2])]


def held_fast(name):
    """How many times as tight the screws at the part's other end are, if they are in before, glued and tight enough to keep it from turning. By arm/order.toml."""
    tight = order._order()["tight"]
    here, other = (tight.get(order.like(n, tight) or "", {}) for n in (name, OTHER_END.get(name, "")))
    times = other.get("nm", 0) / here["nm"] if "nm" in here else 0
    step = lambda screws: next((i for i, s in enumerate(order._order()["step"]) if screws in s.get("screws", [])), None)
    first, then = step(OTHER_END.get(name, "")), step(name)
    return times if other.get("glue") and times >= HELD_FAST and None not in (first, then) and first < then else None


def keeps_still(name, size, places, ours, there):
    """How each round part that these screws go into is kept from turning with them: ({part: by what}, what is wrong, in words). `there` = what a spanner has to get past."""
    by, wrong, (thick, head, wide, long) = {}, set(), SPANNER
    for p, into in places:
        found = threads(p, into, size, ours)
        part = min(found)[4] if found else None
        if part is None or not round_about(shape := ours[part][1].shape, p, into):
            continue
        near = [(n, s, b) for n, s, b in there if n != part]
        if times := held_fast(name):
            by[part] = f"its other screw, glued and {times:.0f} times as tight"
            continue
        stops = [set(hits(turned(shape, p, into, way * LOOSE), near)) - set(hits(shape, near)) for way in (1, -1)]
        if all(stops):
            by[part] = " and ".join(sorted(stops[0] & stops[1])) or "what it stands in"
            continue
        reached = False
        for across, out, low, high in flats(shape, p, into):
            if across > OPENS + .01 or abs(across - round(across)) > .05:
                continue
            for at in np.arange(low, high - thick + .01, 1.0):
                for along in (np.cross(into, out), np.cross(out, into)):
                    q, axes = p + at * into, np.column_stack([along, np.cross(into, along), into])
                    tool = solids.cylinder(q + .05 * into, q + (thick - .05) * into, head)
                    arm = solids.block(q + long / 2 * along + thick / 2 * into, axes, (long, wide, thick - .1))
                    reached = reached or not hits(tool, near) and not hits(arm, near)
        if reached:
            by[part] = "a spanner"
        else:
            wrong.add(f"{part} is round, and nothing keeps it from turning with its screws ({name})")
    return by, sorted(wrong)


def still(i):
    """keeps_still() for one group of screws.SCREWS, or for all of screws.HOLDERS."""
    if i is None:
        import room
        there, out = in_the_way(), ({}, [])
        for name, places in room.holder_screws().items():
            by, wrong = keeps_still(name, "M8", places, beside_the_arm(), there)
            out[0].update(by)
            out[1].extend(wrong)
        return out
    name, size, _, _, _, part, _, _, circle, *_ = SCREWS[i]
    at, into = screw_places(SCREWS[i], solids.parts(), solids.joints())
    ours = {n: holes(n) for n in solids.parts() if n != part} | (beside_the_arm() if part in ("base plate", "camera yoke") else {})
    # a part may also be laid there for this step alone, as the top plate under the base's posts
    return keeps_still(name, size, [(p, into) for p in at], ours, [*in_the_way(screws=name), *((n, s, _box(s)) for n, s in solids.parts().items() if n == "base top")])


def centred(name):
    """Whether the two parts at a joint are centred on its ground seats, measured on the drawn parts: the holding part's
    pocket round the ring, and the next part's bore for the plug, or its rim on the output. What is wrong, in words."""
    holds, carries = HOLDS[name]
    parts, j, wrong = solids.parts(), solids.joints()[name], []
    spec, a, face = j["spec"], j["axis"], j["face"]

    def grip(part, d, front, back):
        """How long this part's round hole of this diameter, on the joint's axis, lies over the seat between two depths."""
        best = 0.0
        for h in solids.Probe(parts[part]).rounds():
            v = h["at"] - face
            depth = -(v @ a)
            if abs(h["axis"] @ a) > .999 and np.linalg.norm(v + depth * a) < .02 and abs(2 * h["r"] - d) < .02:
                best = max(best, min(back, depth + h["height"] / 2) - max(front, depth - h["height"] / 2))
        return best
    ring = spec["ring_to_output"]
    if grip(holds, spec["ring_d"], ring, ring + spec["ring_long"]) < GRIP:
        wrong.append(f"{holds}: its pocket does not centre {name}'s ring")
    if name in dims.PLUGS:
        in_joint, in_bar = dims.PLUGS[name]
        if in_joint != spec["bore_d"] or grip(carries, in_bar, -99, 99) < GRIP:
            wrong.append(f"{carries}: the plug that centres it on {name} does not fit both bores")
    elif grip(carries, spec["seat_d"], spec["seat_from"], ring) < GRIP:
        wrong.append(f"{carries}: its rim does not reach {name}'s ground seat, {spec['seat_from']} mm behind the output's face")
    return wrong


def _box(shape, more=0.0):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    b.Enlarge(more)
    return b


def under_the_head(into, head):
    """Points round a screw, between its hole and its head's edge, as seen from its axis."""
    into = np.array(into, float)
    a = np.cross(into, [1, 0, 0] if abs(into[0]) < .9 else [0, 1, 0])
    a, b = a / np.linalg.norm(a), np.cross(into, a / np.linalg.norm(a))
    return [.45 * head * (a * np.cos(t) + b * np.sin(t)) for t in np.radians(range(0, 360, 15))]


def mounted(i):
    """What is wrong with one line of mounts.py, in words."""
    part, things, thread, deep, long, into, places = mounts.MOUNTS[i]
    all_, _ = everything()
    into, wrong, spare, pin = np.array(into, float), [], things[0].startswith("spare"), thread.startswith("pin")
    metal = solids.Probe(solids.parts()[part])
    holes, own_metal = [h for h in metal.rounds() if h["whole"]], [(part, metal.shape, _box(metal.shape))]
    around = np.cross(into, [1, 0, 0] if abs(into[0]) < .9 else [0, 1, 0])
    beside = np.cross(into, around)
    unknown = [n for n in things if not spare and n not in all_]
    if unknown:
        return [f"{part}: {', '.join(unknown)} is not in arm/bought.toml"]
    there = [q for t in ([part] if spare else things) for q in in_the_way(t)]
    ours = [t for t in things if t in solids.parts()]           # a part of our own metal, held by screws of this list
    there = [q for q in there if q[0] != part and q[0] not in things and q[0] not in [f"{t}, neck" for t in things] and not solids.bought_items.is_room(q[0])]       # a lug and its neck are one piece
    behind = [(n, s, _box(s)) for n in [*solids.parts(), *solids.joints()] if n != part for s in all_[n]]
    size = 0.0 if pin else float(thread.split()[0][1:])
    for at in (np.array(p, float) for p in places):
        where = f"{part}, {thread} at {', '.join(f'{c:g}' for c in at)}"
        hole = [h for h in holes if abs(abs(h["axis"] @ into) - 1) < 1e-3 and abs(2 * h["r"] - mounts.DRILL[thread]) < .05
                and np.linalg.norm(np.cross(h["at"] - at, into)) < .05 and abs((h["at"] - at) @ into - h["height"] / 2) < .3]
        if not hole:
            wrong.append(f"{where}: no such hole is drawn")
            continue
        high = hole[0]["height"]
        through = not metal.metal(at + (high + .5) * into)
        if high < deep - .3 and not through:
            wrong.append(f"{where}: drawn {high:.1f} mm deep, {deep:g} asked")
        r = mounts.THREAD[thread] / 2 + max(.8, .25 * size)         # metal outside the thread, over its whole length
        bare = [d for d in np.arange(.5, high - .2, .5) for w in np.radians(range(0, 360, 30))
                if not metal.metal(at + d * into + r * (around * np.cos(w) + beside * np.sin(w)))]
        if bare:
            wrong.append(f"{where}: too little metal round it, {min(bare):.1f} mm in")
        if size and min(long, high) < IN_METAL * size:
            wrong.append(f"{where}: only {min(long, high):.1f} mm of thread")
        if long > high - .5 and not through:
            wrong.append(f"{where}: the screw goes {long:g} mm in and meets the end of its hole")
        end = hits(solids.cylinder(at + min(high, long) * into, at + (long + .3) * into, mounts.THREAD[thread]), behind) if long + .3 > high else []
        if end:
            wrong.append(f"{where}: the screw goes {long:g} mm in and its end meets {', '.join(end)}")
        end = at + high * into                                 # a hole that goes through may get its thread from its other end
        if size and hits(solids.cylinder(at - TAP[0] * into, at - KEY_LONG * into, TAP[1]), own_metal) and (
                not through or hits(solids.cylinder(end + TAP[0] * into, end + KEY_LONG * into, TAP[1]), own_metal)):
            wrong.append(f"{where}: no room for a tap's holder")
        if ours:                                               # open for the screw, and metal under most of its head's rim, right through the pile
            pile = [solids.Probe(s) for t in things for s in all_[t]]
            rim = lambda d: sum(any(p.metal(at - d * into + b) for p in pile) for b in under_the_head(into, mounts.HEAD[thread]))
            up = max((d for d in np.arange(.13, 40, .2) if rim(d)), default=0.0)
            if any(p.metal(at - d * into) for p in pile for d in np.arange(.5, up, 1.0)) or rim(up) < 12 or min(rim(d) for d in np.arange(.13, up, .2)) < 9:         # half of it: a head over a slot of its own screw's width
                wrong.append(f"{where}: {', '.join(ours)} has no hole there, or too little under the screw's head")
        if not spare and not ours:
            left, up = list(things), next((d for n, d in SPRUNG.items() if things[0].startswith(n)), 0.0)
            while left and up < STACK:                              # from the metal outwards: each lies on it or on another that this screw holds
                pad = solids.cylinder(at - (up + .1) * into, at - (up + .3) * into, mounts.THREAD[thread] + (0 if pin else 1))
                over = [t for t in things if sum(solids.common(pad, s) for s in all_[t]) >= .95 * solids.volume(pad)]
                left, up = [t for t in left if t not in over], up + .5 if over else STACK
            wrong += [f"{where}: {t} does not cover it" for t in left]
            tops = [d for t in things for s in all_[t] for d in np.arange(up, 13, .5) if solids.common(s, solids.cylinder(at - (d + .1) * into, at - (d + .3) * into, 2.0)) > .3]
            up = 0.0 if left else max(tops, default=up) + .5
        if pin:
            continue
        up = 0.0 if spare else up                               # its head lies on what it holds
        head = solids.cylinder(at - (up + .5) * into, at - (up + 12) * into, mounts.HEAD[thread])
        shaft = solids.cylinder(at - (up + .5) * into, at - (up + KEY_LONG) * into, mounts.KEY[thread])
        by = sorted({*hits(head, there), *hits(shaft, there)})
        if by:
            wrong.append(f"{where}: no way in for the screw of {things[0]}, {', '.join(by)} in the way")
    return wrong


def loose(_):
    """Things that stand on our metal or on a joint, and that nothing is said to hold; and what is wrong with the order."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    listed = tomllib.loads((solids.REPO / "arm" / "held.toml").read_text(encoding="utf-8"))["held"]
    all_, _ = everything()
    bolted, said = {n for m in mounts.MOUNTS for n in m[1]}, [n for h in listed for n in h["things"]]
    kinds = {s["name"]: s["kind"] for f in solids.bought_items.FITTINGS for s in solids.bought_items.shapes(f) if "seat" not in s}       # what sits in the skin is held by the skin
    firm = [(n, s, _box(s, .3)) for n in [*solids.parts(), *solids.joints()] if not n.endswith("cover") for s in all_[n]]
    wrong = order.faults(names(), [*(g[0] for g in SCREWS), *HOLDERS])
    for name, kind in kinds.items():
        if kind not in ("box", "cylinder") or name in bolted or name in said:
            continue
        on = sorted({n for n, f, b in firm if not b.IsOut(_box(all_[name][0])) and BRepExtrema_DistShapeShape(all_[name][0], f).Value() < .3})
        if on:
            wrong.append(f"{name} stands on {', '.join(on)}, and nothing holds it")
    return wrong + [f"{n} is held by arm/held.toml, but " + ("CAD/mounts.py has its screws" if n in bolted else "arm/bought.toml has no such thing") for n in said if n in bolted or n not in kinds]


COVERS = {"J1": ("skin, base, corner", "skin, base, back"), "J2": ("skin, upper arm, cap",), "J4": ("skin, wrist 2, shell",)}
# what of the skin comes off before a joint's zero pin goes in, in this order. The base's is not in the pin's way: behind it a hand gets to the hole


def zero_pin(name):
    """What keeps a joint's zero pin out, in words: "" if one side is free."""
    parts, j = solids.parts(), solids.joints()[name]
    a, d, found = j["axis"], dims.ZERO_PIN, {}
    across, more = dims.ZERO_AT[name][0], (dims.ZERO_SLOT - dims.ZERO_PIN) / 2
    for part in HOLDS[name]:
        ends = {}                                           # the two round ends of a slot, each perhaps in several faces
        for h in solids.Probe(parts[part]).rounds():
            v = h["at"] - j["face"]
            if abs(2 * h["r"] - d) > .02 or abs(h["axis"] @ a) < .999:
                continue
            off = np.linalg.norm(v - (v @ a) * a) - across
            at, low, high = h["at"] - (v @ a) * a, v @ a - h["height"] / 2, v @ a + h["height"] / 2
            if h["whole"] and abs(off) < .05:
                found.setdefault(part, []).append((at, low, high))
            elif not h["whole"] and abs(abs(off) - more) < .05:
                end = ends.setdefault(tuple(np.round(at, 1)), [at, low, high])
                end[1], end[2] = min(end[1], low), max(end[2], high)
        if len(ends) == 2:
            p, q = ends.values()
            found.setdefault(part, []).append(((p[0] + q[0]) / 2, max(p[1], q[1]), min(p[2], q[2])))
    holder, on_output = HOLDS[name]
    both = [(p[0], min(p[1], q[1]), max(p[2], q[2])) for p in found.get(holder, []) for q in found.get(on_output, []) if np.linalg.norm(p[0] - q[0]) < .05]
    if not both:
        return f"{name}: its two sides have no zero pin's hole in line"
    foot, low, high = both[0]
    all_ = everything()[0]
    things = [(n, s, _box(s)) for n in order.there(tuple(all_), "camera bracket", None, True) for s in all_[n]]
    if name in ASIDE:
        import travel                                       # here, as it reads this file itself
        things = [(n, s, _box(s)) for n, s in ((n, travel.turned(s, solids.joints()["J5"], ASIDE[name]) if link >= 5 else s) for n, link, s in travel.bodies())]
    ways = [hits(solids.cylinder(foot + p * a, foot + q * a, d - .1), things) for p, q in ((low + .2, high + ZERO_PIN_LONG), (low - ZERO_PIN_LONG, high - .2))]
    if all(ways):
        return f"{name}: its zero pin cannot be put in: {', '.join(ways[0])} on one side, {', '.join(ways[1])} on the other"
    side = 0 if not ways[0] else 1
    way = solids.cylinder(*((foot + (low + .2) * a, foot + (high + ZERO_PIN_LONG) * a) if side == 0 else (foot + (low - ZERO_PIN_LONG) * a, foot + (high - .2) * a)), d - .1)
    import room                                             # here, as they read this file themselves
    import travel
    import try_skin
    tools = {s["name"] for s in solids.bought_items.shapes(travel.TOOLS)} - {s["name"] for s in solids.bought_items.shapes()}
    finished = [(n, link, s) for n, link, pieces, *_ in try_skin.things() if room.ROOM not in n and not n.endswith("turning away") and n not in tools and n.split(", ")[0] not in travel.TOOLS
                for s in pieces]
    finished += [(n, link, s) for n, (link, s) in try_skin.pieces().items()]
    in_it = hits(way, [(n, s, _box(s)) for n, s in ((n, travel.turned(s, solids.joints()["J5"], ASIDE[name]) if name in ASIDE and link >= 5 else s) for n, link, s in finished)])
    off = COVERS.get(name, ())
    more = [n for n in in_it if n not in off]
    if more:
        return f"{name}: on the finished arm its zero pin meets {', '.join(more)}" + (f" with {' and '.join(off)} taken off" if off else "")
    return "" if not off or set(off) & set(in_it) or name == "J1" else f"{name}: {' and '.join(off)} is not in its zero pin's way any more: COVERS names it for nothing"


def overlap(names):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    parts, joints = solids.parts(), solids.joints()
    shapes = [(n, [s]) for n, s in parts.items()] + [(n, [s for g in solids.joint_shapes(j).values() for s in g]) for n, j in joints.items()]

    def bound(s):
        b = Bnd_Box()
        BRepBndLib.Add_s(s, b)
        return b
    boxes = {n: [(s, bound(s)) for s in ss] for n, ss in shapes}
    found = []
    for (a, _), (b, _) in list(combinations(shapes, 2))[names[0]::names[1]]:
        v = max((solids.common(s, t) for s, p in boxes[a] for t, q in boxes[b] if not p.IsOut(q)), default=0)
        if v > 1.0:
            found.append((a, b, round(v)))
    return found


def gap(i):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    name, a, b, inner, outer = GAPS[i]
    parts, j = solids.parts(), solids.joints()[name]
    low, high = j["face"] - 30 * j["axis"], j["face"] + 30 * j["axis"]
    ring = solids.cut(solids.cylinder(low, high, 2 * outer), solids.cylinder(low - j["axis"], high + j["axis"], 2 * inner))
    x, y = (BRepAlgoAPI_Common(parts[n], ring).Shape() for n in (a, b))
    return name, a, b, BRepExtrema_DistShapeShape(x, y).Value()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = []
    with side_by_side(8) as pool:
        screws = pool.map(screw_group, range(len(SCREWS)))
        overlaps = pool.map(overlap, [(k, 4) for k in range(4)])
        gaps = pool.map(gap, range(len(GAPS)))
        seats_ = pool.map(centred, HOLDS)
        bolted, free = pool.map(mounted, range(len(mounts.MOUNTS))), pool.submit(loose, 0)
        zeros = pool.map(zero_pin, HOLDS)
        held, more, left = pool.map(in_thread, range(len(SCREWS))), pool.submit(in_holders, 0), looked.Looked("a screw's length against its thread", [*(g[0] for g in SCREWS), *HOLDERS])
        shares = pool.map(alone, range(len(SCREWS)))
        firm = pool.map(still, [*range(len(SCREWS)), None])
        later = pool.map(again, AGAIN)
        shared = [o for part in overlaps for o in part]
        print("Overlaps in the zero pose:", "none" if not shared else "")
        for a, b, v in shared:
            bad.append(f"{a} and {b} share {v} mm³")
        print(f"\n{'screws, in the order they go in':<34}{'size':<12}{'holes':<8}can be fitted")
        total = 0
        for name, size, count, holes, blocked in screws:
            total += count
            print(f"{name:<34}{size:<12}{holes:<8}{'all' if not blocked else f'{holes - len(blocked)} of {holes}'}")
            if holes != count:
                bad.append(f"{name}: {holes} holes drawn, {count} screws expected")
            for what in sorted({b[0] for b in blocked}):
                hit = [b for b in blocked if b[0] == what]
                bad.append(f"{name}: {len(hit)} screws, {what}: {', '.join(hit[0][1])} in the way, at {[h[2] for h in hit]}")
        print(f"{total} screws in {len(SCREWS)} groups")
        deep = []
        for name, mm, wrong in (*held, *more.result()):
            left.at(name)
            deep.append(mm)
            bad += wrong
        bad += left.missing()
        print(f"Each, the {len(HOLDERS)} groups at the holders and the mast too, is {IN_METAL:g} of its diameters or more in its thread, {IN_STEEL:g} in steel ({', '.join(f"{n}: {mm:g} mm" for n, mm in SHORT.items())}), {min(deep):.1f} mm at the least, and ends before the thread does")
        print("\nGap at each joint's edge, mm:", ", ".join(f"{n} {g:.1f}" for n, _, _, g in gaps))
        off = [w for ws in seats_ for w in ws]
        bad += off
        print("Every part centred on its joints' ground seats:", "no" if off else f"yes, by {GRIP:.0f} mm or more; but the upper arm, the forearm and the wrist's parts have no seat on the output they sit on: only a plug centres them there, while they are screwed on")
        wrong = [w for ws in bolted for w in ws] + free.result()
        bad += wrong
        print(f"What stands on the metal: {sum(len(m[6]) for m in mounts.MOUNTS)} holes in {len(mounts.MOUNTS)} groups,", "with faults" if wrong else "all drawn, each under its thing and in reach of tap and key; nothing else stands loose")
        kept = list(firm)
        bad += [w for _, ws in kept for w in ws]
        what = {}
        for by, _ in kept:
            for part, how in by.items():
                what.setdefault(how, set()).add(part.split(", ")[-1].rstrip(" 1234"))
        print("Round parts that would turn with their screws:", "; ".join(f"{', '.join(sorted(p))}: kept still by {how}" for how, p in what.items()) or "none is kept still")
        both = [w for ws in shares for w in ws]
        bad += both
        if any(g[5].endswith("cover") for g in SCREWS):
            print("Covers' screws:", "with faults" if both else "each holds its cover and nothing else")
        late = [w for ws in later for w in ws]
        bad += late
        print(f"Tightened again: {len(AGAIN)} groups,", "with faults" if late else "a key reaches every screw then, on the finished arm" + "".join(f"; {n}: before this comes: {c}" for n, c in AGAIN_BEFORE.items()))
        shut = [z for z in zeros if z]
        bad += shut
        print("Zero pins:", "with faults" if shut else "all six go in with only the tool and its camera taken off; in the skin, after "
              + ", ".join(f"{n}: {' and '.join(c.removeprefix('skin, ') for c in off)}" for n, off in COVERS.items()))
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", f"FAIL, {len(bad)} faults" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
