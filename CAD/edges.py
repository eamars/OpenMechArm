"""Does the arm still go together and turn when every part is as far off as its drawing lets it be? A sum over the drawn parts (STEP files).

Run:  python CAD/edges.py            (some minutes)
      python CAD/edges.py all        every near place, not only the tightest, and every wrong arm, not only two

What may be off, and by how much, is read from arm/tolerance.py, which has it from docs/accuracy.md; where a drawing names nothing, the general class counts.

The arm is taken as a chain, from the bench to the tool flange: base plate, base top, J1, shoulder bracket ... Between any two neighbours stands an error: a
joint lies aside in its pocket, a part's second seat is shifted and leans, a zero is off. Then every place where two things come near each other is looked for on the
drawn arm: at rest, and as each joint turns from stop to stop, the others as in CAD/travel.py. An error as small as these moves such a place in proportion.
So each error is taken alone, what it takes from the air there is added up with the worst signs, and no combination has to be tried.

  bound    all errors at their worst at once. No arm will be that bad; if it still holds, every arm does
  arms     how many of 10,000 made at random, each error anywhere inside its limits, come short there

A sum may be wrong or miss a place. So the arms that are worst for the tightest places are also put together from the solids and turned (CAD/wrong_arms.py).

FILED names the places that are known to come short, and what one would notice. Anything else that comes short fails this check, and so does a filed place that no longer does.
Not in it: wires, which bend; the printed skin (CAD/skin/try_skin.py asks 1.5 mm for it); the tool lock, which CAD/tool_mount.py makes by the hundred thousand.
"""

from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Shape

import dims as D
import fit
import screws
import solids
import tolerance as T
import travel
import wrong_arms

sys.path.append(str(solids.REPO / "sim"))
import dynamics  # noqa: E402
from workers import side_by_side  # noqa: E402

ARMS = 10_000
NEAR = 2.0                  # mm: what is further apart than that on the drawn arm is not looked at
HERE, TOUCHES = 1.2, 0.02   # the same for two parts that are screwed together, face by face; and nearer than that they are meant to touch
JOINT_IS = 0.2              # mm: how far a joint's own body may be off its drawing. EYOU names nothing: assumed
AIR = {"M3": 0.2, "M8": 0.5}            # mm to each side of a screw in its hole
BOLTED = "a thing bolted on: its threads' place and its screws' air", T.general(100) + AIR["M3"]      # what is bolted on: its threads' place and the air round its screws. Its own size is taken as drawn
METAL = {1: ("shoulder bracket",), 2: ("upper arm",), 3: ("forearm", "forearm end wall"), 4: ("wrist bracket 1",), 5: ("wrist bracket 2",), 6: ("tool flange",)}
PIN_IN = 9.0                # mm of a zero pin that lie in each of its two holes, at the most
LONG = 0.42                 # mm: a screw of 25 to 30 longer or shorter than its name (ISO 4762)
RUBBER = 0.25               # mm: a stop's rubber ring under or over its name, to each side (assumed)
APART_STOPS = 0.5           # mm by which the shoulder's two rings may be met one after the other (docs/accuracy.md)
FILED = {
    **{f"J{i}'s zero pin": "a pin of full size does not go through two holes of the least size. Seen as the joint is set: another pin of the pack, or a hand reamer Ø4" for i in range(1, 7)},
    "upper arm and screws, shoulder joint to bracket, J2": "steel heads scrape along the arm's face. Heard as the shoulder is first turned by hand, before any power",
    "its two rings, one met before the other": "the manual tries both rings with a strip 0.5 thick as the shoulder is put together. Up to 1 mm the joint's bearing carries it",
    **{f"J1's stop at {way}157.6° and 2° past its limit": "its ring is met 1.3° past the limit at the least, not 2. Inside the travel nothing changes" for way in "+-"},
    **{f"J3's stop at {way}152.6° and 2° past its limit": "its ring is met 1.3° past the limit at the least, not 2. Inside the travel nothing changes" for way in "+-"},
}


# ---- the chain
class Error:
    """What may be off between two neighbours of the chain. ways = [(shift or None, axis of a turn or None)], all moving what comes after; round_ = the ways share one limit, as a pin in a hole
    does; else each has its own. most = mm, or rad. sizes: what a round play is made of, each from .. to, as diameters."""
    def __init__(self, kind, name, link, at, ways, most, round_=False, sizes=None):
        self.kind, self.name, self.link, self.at, self.ways, self.most, self.round_, self.sizes = kind, name, link, np.array(at, float), ways, most, round_, sizes


@lru_cache
def chain():
    """([errors], {body or frame: how many of them stand before it}, {that: its seat's middle in the zero pose})."""
    joints, out, before, seat = solids.joints(), [], {}, {}
    square = lambda a: [np.array(e) for e in np.eye(3) if abs(e @ a) < .5]
    shifts = lambda dirs: [(d, None) for d in dirs]
    turns = lambda dirs: [(None, d) for d in dirs]

    def stands(name, at):
        before[name], seat[name] = len(out), np.array(at, float)
    up, base = np.array([0, 0, 1.0]), np.array([0, 0, 12.0])
    stands("base plate", base)
    out.append(Error("the base top on its posts, by the air round their screws", "base", 0, base, shifts(square(up)), 2 * AIR["M8"], True))
    out.append(Error("the same air, the base top turned", "base", 0, base, turns([up]), 2 * AIR["M8"] / screws.POSTS[1]))
    out.append(Error("how long the base's posts are", "base", 0, base, shifts([up]), T.general(100)))
    out.append(Error("the base's posts and the floors they stand in, not alike", "base", 0, base, turns(square(up)), (T.POSTS + T.FLOORS) / (2 * D.POST_AT * math.sqrt(2)), True))
    stands("base top", joints["J1"]["ring"])
    for i, (name, j) in enumerate(joints.items(), 1):
        a, face = j["axis"], j["face"]
        out.append(Error("a joint aside in its pocket", name, i - 1, j["ring"], shifts(square(a)), (T.FIT + T.RING[name]) / 2, True, [(0, T.FIT), (0, T.RING[name])]))
        stands(f"{name}'s body", j["ring"])
        out.append(Error("how far out a joint's output stands, EYOU's", name, i - 1, face, shifts([a]), T.MAKER_ALONG[name]))
        stands(f"{name}'s output", face)
        first, *more = METAL[i]
        fits = [[(0, T.FIT), (0, T.OUTPUT)]] if name == "J1" else [[(0, T.FIT), (T.UNDER[name],) * 2], [(0, T.BORE), (T.UNDER[name],) * 2]]
        for k, sizes in enumerate(fits):
            out.append(Error(("a part aside on its pin, or on J1's output", "the pin aside in a joint's bore")[k], name, i, face, shifts(square(a)), sum(b for _, b in sizes) / 2, True, sizes))
        out.append(Error("the face on an output not flat", name, i, face, turns(square(a)), T.FLAT / T.SEATS[name][1], True))
        out.append(Error("a zero by its pin, both holes off their places", name, i, face, turns([a]), (T.FIT + T.ZERO_UNDER + 2 * T.PIN_PLACE) / D.ZERO_AT[name][0]))
        stands(first, face)
        if name == "J6":
            break
        after = joints[f"J{i + 1}"]
        if more:                                            # the forearm is two pieces: the bar, and the end wall on its tongue
            wall = np.array([after["ring"][0], face[1], face[2]])
            out += [Error("a part's two seats shifted", first, i, face, shifts(np.eye(3)), T.APART), Error("a part's two seats leaning", first, i, wall, turns(square(after["axis"])), T.SQUARE / T.SEATS[after["name"]][0], True),
                    Error("the forearm's end wall aside on its screws", first, i, wall, shifts(square(after["axis"])), AIR["M3"], True)]
            stands(f"{first}, far end", after["ring"])
            first = more[0]
            stands(first, after["ring"])
        out += [Error("a part's two seats shifted", first, i, after["ring"], shifts(np.eye(3)), T.APART),
                Error("a part's two seats leaning", first, i, after["ring"], turns(square(after["axis"])), T.SQUARE / T.SEATS[after["name"]][0], True)]
        stands(f"{first}, far end", after["ring"])
    return out, before, seat


def frame(name, link, at, normal):
    """The place in the chain that this point of a body goes with; and what is off about the body itself there, along the normal: (what, mm). Both in the zero pose."""
    _, before, seat = chain()
    if name in before and name.startswith("J"):
        return name, ("a joint's own body, assumed", JOINT_IS)
    if name[:2] in solids.joints() and name[2:8] == " plug,":
        return f"{name[:2]}'s body", BOLTED
    line = next((g for g in screws.SCREWS if name.endswith(f", {g[0]}")), None)
    own = [name] if name in before else [line[5]] if line else METAL.get(link, ("base plate", "base top"))[:1 if name.startswith("stop ring") and link else None]
    near = min((n for n in before if n in own or n.removesuffix(", far end") in own), key=lambda n: np.linalg.norm(seat[n] - at))
    if name in before:                                      # a face is measured from the nearer seat, square to itself; one in the seat's own plane is cut with it
        far = abs(normal @ (at - seat[near]))
        return near, ("a face of ours, the general class", T.general(far)) if far > .05 else ("a face in one plane with a seat", T.FLAT)
    if line and abs(normal @ np.array(line[9], float)) > .7:
        ends = line[0] in ("elbow's stop in the upper arm", "shoulder's stops in the bracket", "base turn's stop in the top plate")
        return near, ("how long an M8 is", LONG) if ends else ("how deep a screw's head lies", T.general(6))
    if line:
        return near, ("a screw aside in its hole", AIR[line[1]] + (T.PLACE if line[1] == "M3" else T.general(100)))
    if name.startswith("stop ring"):
        return near, ("a stop's rubber ring, assumed", RUBBER + T.general(D.STOP_RING["J1"][1]))
    return near, ("a mark's magnet in its hole", T.general(6) + T.general(3)) if name.startswith("mark's magnet") else BOLTED


def drawn():
    """Everything hard but the skin, as (name, link, solid): our metal, the joints, screw heads, plugs, boards and what is bolted on. Wires bend, and a plug's room is none."""
    out = [(n, travel.LINK[n], s) for n, s in solids.parts().items()]
    for i, (n, j) in enumerate(solids.joints().items(), 1):
        shapes = solids.joint_shapes(j)
        out += [(f"{n}'s body", i - 1, s) for s in shapes["body"]] + [(f"{n}'s output", i, s) for s in shapes["output"]]
    seen, items = set(), solids.bought_items
    for fitted in items.FITTINGS:
        for s in items.shapes(fitted):
            n, link = s["name"], 0 if s["on"] == "bench" else int(s["on"][1])
            if n in seen or s["kind"] in ("wire", "weight") or items.is_wire(n) or items.ROOM in n or items.PINS in n or n.startswith(travel.ON_THE_BENCH) or link == 6 and travel.TOOLS & set(fitted):
                continue
            seen.add(n)
            out += [(n, link, piece) for piece in solids.pieces_of(s)]
    return out + travel.heads()


@lru_cache
def hard():
    """The same, as the first program left it in a file: to work it out takes each of the others as long again."""
    if not os.environ.get("EDGES"):
        return drawn()
    folder, build = Path(os.environ["EDGES"]), BRep_Builder()
    out = []
    for i, (n, link) in enumerate(json.loads((folder / "names.json").read_text(encoding="utf-8"))):
        shape = TopoDS_Shape()
        BRepTools.Read_s(shape, str(folder / f"{i}.brep"), build)
        out.append((n, link, shape))
    return out


def keep(folder):
    for i, (_, _, s) in enumerate(all_ := drawn()):
        BRepTools.Write_s(s, str(Path(folder) / f"{i}.brep"))
    (Path(folder) / "names.json").write_text(json.dumps([(n, link) for n, link, _ in all_]), encoding="utf-8")
    os.environ["EDGES"] = str(folder)


# ---- what the errors take at one place
def takes(at, normal, a, b, pose):
    """mm that each error between two places of the chain may take from the air here, and its ways' shares: [(index, bound, shares)]. pose(link) = how that link stands."""
    errors, before, _ = chain()
    low, high = sorted((before[a], before[b]))
    out = []
    for k in range(low, high):
        e = errors[k]
        t = pose(e.link)
        point = (t @ [*e.at, 1.0])[:3]
        shares = np.array([normal @ t[:3, :3] @ d if d is not None else normal @ np.cross(t[:3, :3] @ w, at - point) for d, w in e.ways])
        out.append((k, e.most * float(np.linalg.norm(shares) if e.round_ else np.abs(shares).sum()), shares))
    return out


def place(what, where, air, at, normal, sides, pose):
    """One near place with its sum. sides = ((name, link, point in the zero pose), the other)."""
    frames, before = [frame(n, link, x, pose(link)[:3, :3].T @ normal) for n, link, x in sides], chain()[1]
    each = takes(at, normal, frames[0][0], frames[1][0], pose)
    own = [its for _, its in frames]
    more = [(n, sign * pose(link)[:3, :3].T @ normal, mm) for (n, link, _), (_, mm), sign in zip(sides, own, (-1, 1)) if n not in before]       # what is off about a loose thing can be done to it: that way, so far
    return dict(what=what, where=where, air=air, own=own, each=each, takes=sum(b for _, b, _ in each) + sum(mm for _, mm in own), more=more, way=later(*frames))


def later(one, other):
    """1 if the errors between two places of the chain move the first of them, -1 if they move the other."""
    before = chain()[1]
    return 1 if before[one[0]] > before[other[0]] else -1


def closest(a, b):
    """(mm, the two points)."""
    d = BRepExtrema_DistShapeShape(a, b)
    p, q = d.PointOnShape1(1), d.PointOnShape2(1)
    return d.Value(), np.array([p.X(), p.Y(), p.Z()]), np.array([q.X(), q.Y(), q.Z()])


# ---- as a joint turns
def sweep(job):
    """One joint, one way: the nearest that each two things come to each other on the way."""
    name, sign, stop = job
    joints, number = solids.joints(), int(name[1])
    joint, up = joints[name], T.about(joints["J2"]["axis"], joints["J2"]["face"], math.radians(-90)) if name == "J3" else np.eye(4)
    low, high = joint["limit"]
    whole = stop or (high if sign > 0 else -low) + travel.PAST
    axis, face = up[:3, :3] @ joint["axis"], (up @ [*joint["face"], 1.0])[:3]
    here = dict(joint, axis=axis, face=face)
    stood = lambda link: up if link >= 2 else np.eye(4)
    things = [(n, link, solids.placed(s, stood(link)[:3]) if name == "J3" and link >= 2 else s) for n, link, s in hard()]
    fixed = [(n, link, s, travel.bound(s, NEAR)) for n, link, s in things if link < number]
    out = {}
    for n, link, s in things:
        if link < number:
            continue
        box = travel.bound(s)
        x = np.array([box.CornerMin().Coord(), box.CornerMax().Coord()])
        corners = np.array([[x[i, 0], x[j, 1], x[k, 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) - face
        along, far = corners @ axis, np.linalg.norm(corners - np.outer(corners @ axis, axis), axis=1).max()
        ring = travel.bound(solids.cylinder(face + (along.min() - .01) * axis, face + (along.max() + .01) * axis, 2 * far))          # all it can sweep over
        for m, other, f, fbox in fixed:
            if fbox.IsOut(ring) or {n, m} == {f"{name}'s body", f"{name}'s output"}:
                continue
            step, angle, best = math.degrees(NEAR / far), 0.0, None
            end = whole if "stop ring" not in n + m else high if sign > 0 else -low          # up to there a ring may meet nothing at all
            while angle <= end:
                t = travel.turned(s, here, sign * angle)
                if fbox.IsOut(travel.bound(t)):
                    angle += max(step, 1.0)
                    continue
                d = closest(t, f)
                if d[0] < NEAR and (best is None or d[0] < best[0][0]):
                    best = d, angle
                if d[0] < TOUCHES:
                    break
                angle = min(angle + max(math.degrees((d[0] - (best[0][0] if best else NEAR)) / far), 2.0), end) if angle < end else end + 1       # it cannot come nearer sooner
            if best is None:
                continue
            for fine in (1.0, .5, .25):                     # the nearest lies between two looks
                for a in (best[1] - fine, best[1] + fine):
                    if 0 <= a <= end and (d := closest(travel.turned(s, here, sign * a), f))[0] < best[0][0]:
                        best = d, a
            key = (n, m)
            if key not in out or best[0][0] < out[key][0][0]:
                out[key] = best[0], best[1], link, other, end
    found = []
    for (n, m), ((air, p, q), angle, link, other, end) in out.items():
        turn = T.about(axis, face, math.radians(sign * angle))
        pose = lambda link: turn @ up if link >= number else stood(link)
        back = lambda x, link: (np.linalg.inv(pose(link)) @ [*x, 1.0])[:3]
        if air < TOUCHES:
            found.append(dict(what=(n, m), where=f"{name} at {sign * angle:+.0f}°", air=air, own=[], each=[], takes=math.inf))
            continue
        found.append(dict(place((n, m), f"{name} at {sign * angle:+.0f}°", air, (p + q) / 2, (p - q) / air, ((n, link, back(p, link)), (m, other, back(q, other))), pose), turned=(name, sign * angle, end)))
    return found


# ---- as it is put together
def surfaces(shape):
    out, e = [], TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        out.append((e.Current(), travel.bound(e.Current(), HERE)))
        e.Next()
    return out


def side_by(job):
    """Two bodies of our metal or joints on one link: the two faces that come nearest to each other and are not meant to touch. A face that touches the other body anywhere is a seat or a fit, and
    those have sizes of their own."""
    (n, i, s), (m, k, f) = (hard()[x] for x in job)
    near = [(x, y, *closest(a, b)) for x, (a, abox) in enumerate(surfaces(s)) for y, (b, bbox) in enumerate(surfaces(f)) if not abox.IsOut(bbox)]
    fits = {(0, x) for x, _, air, *_ in near if air < TOUCHES} | {(1, y) for _, y, air, *_ in near if air < TOUCHES}
    found = [place((n, m), "at rest", air, (p + q) / 2, (p - q) / air, ((n, i, p), (m, k, q)), lambda _: np.eye(4))
             for x, y, air, p, q in near if TOUCHES < air < HERE and not {(0, x), (1, y)} & fits]
    return sorted(found, key=lambda its: its["air"] - its["takes"])[:1]


def way_in(i):
    """The way of a screw's head to its seat: the nearest that anything fitted by then comes to it. A key leans where it has to; its straight way is in CAD/fit.py."""
    line, out = screws.SCREWS[i], {}
    name, size, long, head, _, part, _, _, _, into = line
    at, _ = fit.screw_places(line, solids.parts(), solids.joints())
    into, link = np.array(into, float), travel.LINK[part]
    links = {n: k for n, k, _ in hard()}
    there = [(n, s, b) for n, s, b in fit.in_the_way(screws=name) if n in links]
    for p in at:
        tool = solids.cylinder(p - HERE * into, p - (long + .6 * head) * into, head)
        box = travel.bound(tool, HERE)
        for n, s, b in there:
            if box.IsOut(b):
                continue
            air, a, b_ = closest(tool, s)
            if air >= HERE or n in out and out[n]["air"] <= air:
                continue
            what = (f"screws, {name}", n)
            if air < 1e-3:
                out[n] = dict(what=what, where="as they go in", air=air, own=[], each=[], takes=math.inf)
                continue
            out[n] = place(what, "as they go in", air, (a + b_) / 2, (a - b_) / air, ((what[0], link, a), (n, links[n], b_)), lambda _: np.eye(4))
            if n == part and air < 1.1:                     # its own sunk hole: cut with the hole for the screw, in one go
                out[n].update(own=[("a screw aside in its hole", AIR[size]), ("a hole sunk for a head, to the hole itself", T.PLACE + T.general(head) / 2)], each=[], takes=AIR[size] + T.PLACE + T.general(head) / 2)
    return list(out.values())


# ---- what is no place on the drawn arm, but a sum of sizes
def goes_in():
    """Screws and pins in their holes: [(what, mm of air at the least, mm that the errors take of it at the most, in how many arms it does not go in)]."""
    luck, out = np.random.default_rng(2), []
    aside = lambda r, n: (r * np.sqrt(luck.uniform(0, 1, (ARMS, n))))[..., None] * np.stack([np.cos(w := luck.uniform(0, 2 * np.pi, (ARMS, n))), np.sin(w)], -1)
    for name, size, *_, part, d, count, circle, _ in screws.SCREWS:
        air, hole = d / 2 - float(size[1:]) / 2, T.PLACE if size == "M3" else T.general(D.POST_AT)
        thread = (T.THEIRS if circle else T.PLACE) if size == "M3" else T.STOP_AT if "stop" in name else 0.0
        if name == "end wall to forearm":                   # the tongue holds the wall so far up or down, before a screw is in
            off = luck.uniform(-T.PLACE, T.PLACE, ARMS)
            play = D.WALL_TONGUE[2] + luck.uniform(-T.TONGUE, T.TONGUE, ARMS)
            gap = aside(hole, count) + aside(thread, count)
            gap[..., 0] -= (gap[..., 0].max(1) + gap[..., 0].min(1))[:, None] / 2                               # sideways the wall goes where the screws want it
            fits = np.any([np.hypot(gap[..., 0], gap[..., 1] + (off + share * play)[:, None]).max(1) < air for share in np.linspace(-1, 1, 21)], 0)
            out.append((f"{count} screws, {name}, its tongue in the fork", air, hole + thread + T.PLACE - (D.WALL_TONGUE[2] - T.TONGUE), int((~fits).sum())))
        else:
            out.append((f"{count} screws, {name}", air, hole + thread, int((np.linalg.norm(aside(hole, count) + aside(thread, count), axis=2).max(1) > air).sum())))
    out.append(("the forearm's tongue in its slot", D.WALL_TONGUE[2], T.TONGUE, 0))
    out.append(("a base post's flats in their groove", (D.POST_GROOVE[0] - D.POST_FLATS[0]) / 2, T.general(D.POST_FLATS[0]) / 2, 0))
    for name in D.ZERO_AT:                                  # the pin leans by as much as its two holes let it, over their lengths
        lean = T.FLAT / T.SEATS[name][0] + T.FLAT / T.SEATS[name][1]
        lets = sum((luck.uniform(0, T.FIT, ARMS) + luck.uniform(0, T.ZERO_UNDER, ARMS)) / PIN_IN for _ in range(2))
        out.append((f"{name}'s zero pin", 0.0, lean * PIN_IN, int((lets < lean * np.sqrt(luck.uniform(0, 1, ARMS))).sum())))
    return out


# ---- the stops
def stop_angles(k):
    """Where one rubber ring is met on the drawn arm, each way, and by how many degrees the errors move that: [as from place(), in degrees over what is asked]."""
    (name, link, ring, _), joints, out = travel.rings(0)[k], solids.joints(), []
    joint, number = joints[name], int(name[1])
    goes = link >= number                                   # whether the ring turns, or what it meets
    other = METAL[number if not goes else number - 1][0]
    shape, own_part = solids.parts()[other], {0: "base top"}.get(link) or METAL[link][0]
    axis, (low, high) = joint["axis"], joint["limit"]
    ways = [np.array(e) for e in np.eye(3) if abs(e @ axis) < .5]
    for sign, limit in ((1, high), (-1, -low)):
        def met(by):
            """Degrees at which it is met with the ring moved by so many mm, or None; and the place."""
            r, lo, hi = solids.moved(ring, by), limit - 1.0, limit + 8.0
            look = lambda a: closest(travel.turned(r, joint, sign * a), shape) if goes else closest(r, travel.turned(shape, joint, sign * a))
            if look(hi)[0] > 1e-6:
                return None
            while hi - lo > .01:
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if look(mid)[0] < 1e-6 else (mid, hi)
            return hi, look(hi)[1]
        first = met(0 * axis)
        if first is None:
            continue                                        # the other of the shoulder's two rings stops this way
        a, at = first
        slope = np.array([(met(.2 * e)[0] - met(-.2 * e)[0]) / .4 for e in ways]) @ np.array(ways)          # degrees for each mm that the ring stands aside
        per, turn = float(np.linalg.norm(slope)), T.about(axis, joint["face"], math.radians(sign * a))
        pose = lambda k: turn if k >= number else np.eye(4)
        back = lambda x, k: (np.linalg.inv(pose(k)) @ [*x, 1.0])[:3]
        normal = slope / per
        its = [frame(n, k, back(at, k), normal) for n, k in ((other, number if not goes else number - 1), (own_part, link))]
        each = takes(at, pose(link)[:3, :3] @ normal, its[0][0], its[1][0], pose)
        own = [T.STOP_FACE, T.STOP_AT + RUBBER] if name == "J2" else [T.general(30), T.general(100) + RUBBER]
        out.append(dict(what=(f"{name}'s stop at {sign * a:+.1f}°", f"{travel.PAST:.0f}° past its limit"), where="degrees", stop=(name, sign, a), more=[], way=later(its[1], its[0]), air=a - limit - travel.PAST, own=[("", v * per) for v in own],
                        each=[(k, b * per, s * per) for k, b, s in each], takes=(sum(b for _, b, _ in each) + sum(own)) * per))
    return out


def two_stops():
    """mm by which the shoulder's two rings are met one before the other: (at the worst, by random arms). What sets the arm aside counts twice, as the one ring comes nearer and the other goes off."""
    luck = np.random.default_rng(3)
    plays = [((0, T.FIT), (0, T.RING["J2"])), ((0, T.FIT), (T.UNDER["J2"],) * 2), ((0, T.BORE), (T.UNDER["J2"],) * 2)]
    one_way = lambda r: r * np.sqrt(luck.uniform(0, 1, ARMS)) * np.cos(luck.uniform(0, 2 * np.pi, ARMS))
    off = sum(one_way(np.full(ARMS, T.STOP_AT)) + luck.uniform(-T.STOP_FACE, T.STOP_FACE, ARMS) for _ in range(2)) + sum(2 * one_way(sum(luck.uniform(a, b, ARMS) for a, b in p) / 2) for p in plays)
    return 2 * T.STOP_AT + 2 * T.STOP_FACE + sum(b for p in plays for _, b in p), np.abs(off)


# ---- many arms
def lots():
    """For each error of the chain what it is in each of the arms, a column for each of its ways."""
    luck, out = np.random.default_rng(1), []
    for e in chain()[0]:
        if e.round_:
            most = sum(luck.uniform(a, b, ARMS) for a, b in e.sizes) / 2 if e.sizes else np.full(ARMS, e.most)
            far, way = most * np.sqrt(luck.uniform(0, 1, ARMS)), luck.uniform(0, 2 * np.pi, ARMS)
            out.append(np.stack([far * np.cos(way), far * np.sin(way)], 1))
        else:
            out.append(luck.uniform(-e.most, e.most, (ARMS, len(e.ways))))
    return out


def short(its, made, luck):
    """In which of the arms this place comes short."""
    left = np.full(ARMS, its["air"]) + sum(made[k] @ shares for k, _, shares in its["each"]) + sum(luck.uniform(-v, v, ARMS) for _, v in its["own"])
    return left < 0


def tool_off():
    """mm that each error alone puts the tool off its place, at the most, tool down over the printing plate, before the arm has measured itself."""
    import kinematics
    arm, out = kinematics.load(), np.zeros(len(chain()[0]))
    for q in T.poses(arm, 125.0, 3):
        pose, tip = [np.eye(4)], arm.fk(q)[:3, 3]
        for a, p, angle in zip(arm.axes, arm.points, q):
            pose.append(pose[-1] @ T.about(np.array(a, float), np.array(p, float), angle))
        for k, e in enumerate(chain()[0]):
            t = pose[e.link]
            ways = np.array([t[:3, :3] @ d if d is not None else np.cross(t[:3, :3] @ w, tip - (t @ [*e.at, 1.0])[:3]) for d, w in e.ways])
            out[k] = max(out[k], e.most * (np.linalg.norm(ways, 2) if e.round_ else np.linalg.norm(np.abs(ways).sum(0))))
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        keep(folder)
        return tried("all" in sys.argv[1:])


def tried(everything):
    errors = chain()[0]
    with side_by_side(6) as pool:
        stops = pool.map(stop_angles, range(len(travel.rings(0))))
        around = {n for n, *_ in hard()}
        jobs = [(f"J{i}", s) for i in range(1, 7) for s in (1, -1)]
        ways = [pool.submit(way_in, i) for i in range(len(screws.SCREWS))]
        metal = [i for i, (n, _, _) in enumerate(hard()) if n in chain()[1]]
        beside = [pool.submit(side_by, (i, k)) for x, i in enumerate(metal) for k in metal[x + 1:]
                  if hard()[i][1] == hard()[k][1] and hard()[i][0] != hard()[k][0] and "output" not in hard()[i][0] + hard()[k][0] and {hard()[i][0], hard()[k][0]} != {"forearm", "forearm end wall"} and not travel.bound(hard()[i][2], HERE).IsOut(travel.bound(hard()[k][2]))]
        stops = [s for found in stops for s in found]
        ends = {}
        for name, sign, a in (s["stop"] for s in stops):
            ends[name, sign] = min(a, ends.get((name, sign), 999.0))
        turning = pool.map(sweep, [(n, s, ends.get((n, s))) for n, s in jobs])
        rest, turns = [p for f in [*beside, *ways] for p in f.result()], [p for found in turning for p in found]
    made, luck, bad = lots(), np.random.default_rng(2), []
    print(f"{len(around)} hard things of the arm, {len(errors)} errors between the bench and the tool flange, {len(rest)} near places at rest and {len(turns)} on the way of a joint, by the drawn parts\n")

    print(f"{'Screws and pins, mm':<92}{'air':>7}{'taken':>8}{'left':>8}{'of 10,000':>11}")
    for what, air, most, arms in goes_in():
        show(what, air, most, arms, bad)
    for title, places in (("Near places as the arm is put together, mm", rest), ("Near places as a joint turns, mm", turns), ("The stops, degrees over the 2 they have to come after the limit", stops)):
        print(f"\n{title:<92}{'air':>7}{'taken':>8}{'left':>8}{'of 10,000':>11}")
        named = {}
        for p in sorted(places, key=lambda p: p["air"] - p["takes"]):
            named.setdefault(f"{p['what'][0]} and {p['what'][1]}, {p['where'].split(' at ')[0]}".removesuffix(", degrees"), p)      # the worse of a joint's two ways
        for what, p in named.items():
            if everything or p["air"] - p["takes"] < .3:
                show(what, p["air"], p["takes"], int(short(p, made, luck).sum()) if p["each"] or p["own"] else ARMS, bad)
    most, differ = two_stops()
    print(f"\n{'The shoulder, mm':<92}")
    show("its two rings, one met before the other", APART_STOPS, most, int((differ > APART_STOPS).sum()), bad)

    print(f"\n{'Each error alone, the worst of its kind':<62}{'at most':>9}{'takes, mm':>11}{'the stops, mm':>15}{'tool off, mm':>14}   where it takes the most")
    off, places = tool_off(), [p for p in rest + turns if p["takes"] < math.inf]
    said = lambda p: f"{p['what'][0]} and {p['what'][1]}"
    for kind in dict.fromkeys(e.kind for e in errors):
        its = [k for k, e in enumerate(errors) if e.kind == kind]
        took, where = max(((b, said(p)) for p in places for k, b, _ in p["each"] if k in its and b > .005), default=(0.0, "nowhere near"))
        most = max(errors[k].most for k in its)
        amount = f"{most:.2f} mm" if errors[its[0]].ways[0][0] is not None else f"{math.degrees(most):.2f}°"
        twice = max((2 * e.most for e in errors if e.kind == kind and e.name.startswith("J2") and e.sizes), default=0.0)
        print(f"{kind:<62}{amount:>9}{took:11.2f}{twice:15.2f}{max(off[k] for k in its):14.2f}   {where}")
    for kind in sorted({what for p in places for what, _ in p["own"]}):
        took, where = max((v, said(p)) for p in places for what, v in p["own"] if what == kind)
        print(f"{kind:<62}{took:6.2f} mm{took:11.2f}{0:15.2f}{0:14.2f}   {where}")
    print(f"{'the threads of the shoulder stops, and the faces that meet them':<62}{T.STOP_AT:6.2f} mm{0:11.2f}{2 * T.STOP_AT + 2 * T.STOP_FACE:15.2f}{0:14.2f}")
    print("\n" * bool(FILED) + "\n".join(f"  {n}: {words}" for n, words in FILED.items()) + "\n")
    tight = {}
    for p in sorted((p for p in rest + turns if p["each"]), key=lambda p: p["air"] - p["takes"]) + sorted(stops, key=lambda p: p["air"] - p["takes"]):
        tight.setdefault((p["where"].split(" at ")[0], "stop" in p and p["stop"][0]), p)
    arms = [(f"{p['what'][0]} and {p['what'][1]}, {p['where']}".removesuffix(", degrees"), p) for p in list(tight.values())[:None if everything else 2]]
    print("Arms put together wrong, from the solids:")
    wrong = wrong_arms.tried(arms, {n: its.get("squeeze", 0) for n, its in dynamics.stop_hits().items()})
    print()
    left = [n for n in FILED if n not in bad]
    new = [n for n in bad if n not in FILED]
    for n in new:
        print(f"  FAIL  {n} comes short, and FILED does not name it")
    for n in left:
        print(f"  FAIL  {n} does not come short any more: out of FILED with it")
    bad_, short_ = len(new) + len(left) + wrong, f"{len(bad)} places come short at the worst, each of them known; {len(arms)} wrong arms go together and turn"
    print("Verdict:", f"FAIL, {bad_}" if bad_ else f"pass, {short_}")
    return 1 if bad_ else 0


def show(what, air, taken, arms, bad):
    red = air - taken < -5e-4
    if red:
        bad.append(what)
    print(f"{'  * ' if red else '    '}{what:<88}{air:7.2f}{taken:8.2f}{air - taken:8.2f}{arms:11d}")


if __name__ == "__main__":
    sys.exit(main())
