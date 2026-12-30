"""Every cable on the drawn arm: from which socket to which, along which wires, and which step lays it and plugs it in. For the assembly manual (CAD/manual.py).

Ends and pins stand in arm/cables.toml, colours and lines in arm/wiring.toml, the wires' way in arm/bought.toml, how each lies in Hardware/cables/laid.json, the sockets in the boards' KiCad files, the steps in arm/order.toml.

    python CAD/harness.py            every cable is laid in one step and each of its ends plugged in one; run by CAD/manual.py ways
"""
from __future__ import annotations

import heapq
import json
import math
import re
import sys
import tomllib
from collections import Counter
from functools import lru_cache

import numpy as np

import order
import solids

FITTED = ("boards", "gripper", "wired camera")
# what a colour of arm/wiring.toml is on paper
SHADE = dict(red=(210, 50, 45), black=(40, 40, 40), blue=(50, 110, 200), white=(205, 205, 205), green=(60, 160, 80), yellow=(238, 190, 30), grey=(140, 140, 140), purple=(130, 80, 170), orange=(235, 130, 40), brown=(125, 80, 45))
OWN = {"T board at J1": "T board, base", "T board at J2": "T board, shoulder", "T board at J3": "T board, elbow", "clamp": "clamp board"}      # an end in arm/cables.toml: our board in arm/bought.toml, where the names differ
LINKS = ("bench", "J1", "J2", "J3", "J4", "J5", "J6")       # as arm/bought.toml says what a thing stands on
JOINTS = dict(J1="the base joint", J2="the shoulder joint", J3="the elbow joint", J4="J4", J5="J5", J6="J6")
OUTSIDE = 60.0                          # mm: so far off the base plate a cable from the bench begins in a picture
FINE = 3.0                              # mm between two points of a wire when a way is looked for
REACH = 60.0                            # mm: so far a wire goes through the air from a socket, or from one drawn wire to the next, where a nearer one is drawn
TWINS = 15.0                            # mm: wires whose ends lie nearer together than this at both ends are one line
AT_IT = 20.0                            # mm: a wire whose end is drawn so near a socket is the one that goes into it
LONG = {"AMASS_XT30APW-M": 25.8, "AMASS_XT30PW-F30": 20.8}      # mm from the middle of such a socket's pins to where the wires come out of its plug: 13 past the board's edge
UPRIGHT = {"AMASS_XT30AW-M": 21.6, "AMASS_XT30UPB30-F": 14.7}        # the same for one that stands up: mm above the height at which a socket is taken, 4 over the board's underside
LEAP = 3.0                              # what a mm through the air costs, from a socket to the wires or from one wire to the next, against one along a wire


@lru_cache
def data(name):
    """arm/cables.toml or arm/wiring.toml, read once."""
    import cables
    import wiring
    return dict(cables=cables, wiring=wiring)[name].load()


@lru_cache
def harness():
    """Every cable by its name: its ends, pins, signal and colours, and the length to cut, mm (None: not counted anywhere)."""
    import bought
    import cables
    import wiring
    text, wires, items = data("cables"), data("wiring"), bought.shapes(("boards",))
    looks, cut = cables.looks(text, wires, cables.places(text, cables.sorts(text, lambda *_: None))), {}
    for w in wiring.lines(wires, fitted=("boards", "wired camera")):
        those = [c["name"] for c in text["cable"] if c.get("line") == w["name"]]
        if those:
            pieces = wiring.pieces(w, wires, items)
            if pieces and len(pieces) != len(those):                        # none for a line that is copper on a board
                raise SystemExit(f"{w['name']}: {len(those)} cables in arm/cables.toml, {len(pieces)} pieces in arm/wiring.toml")
            cut |= {n: math.ceil(mm / 10) * 10 for n, (_, _, mm) in zip(those, pieces)}
    return {c["name"]: c | dict(signal=looks[c["name"]][0], drawn=looks[c["name"]][1], colours=looks[c["name"]][2], mm=cut.get(c["name"])) for c in text["cable"]}


@lru_cache
def outlines():
    """What arm/bought.toml says of each thing: its numbers, not its solids."""
    return {s["name"]: s for s in solids.bought_items.shapes(FITTED)}


@lru_cache
def sockets(board):
    """The places for wires on one of our boards: {"J6": (what it is for, not what is printed beside it; where it is on the arm; how far from there and which way the wires come out of a long plug)}. Out of
    its KiCad file."""
    name, o, r = outlines()[board]["board"][:3]
    text = (solids.REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    zero = np.array([float(v) for v in re.search(r"\(aux_axis_origin ([-\d.]+) ([-\d.]+)\)", text).groups()])
    out = {}
    for kind, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', text, re.S):
        ref, what = (re.search(rf'"{k}" "([^"]*)"', body)[1] for k in ("Reference", "Value"))
        if re.fullmatch(r"J\d+", ref):
            x, y = np.array([float(v) for v in re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)", body).groups()]) - zero
            turned = math.radians(float(re.search(r"\n\t\t\(at [-\d.]+ [-\d.]+ ?([-\d.]*)\)", body)[1] or 0)); long = next((mm for k, mm in LONG.items() if k in kind), 0.0)
            up = next((mm for k, mm in UPRIGHT.items() if k in kind), 0.0)
            out[ref] = (what, np.array(o) + np.array(r) @ (x, -y, 4.0), np.array(r) @ (-math.sin(turned) * long, math.cos(turned) * long, up))
    return out


def holes(board):
    """The holes for the M3 screws that hold one of our boards: [(a point on its upper face, the way the screw goes in)]. Out of its KiCad file."""
    name, o, r = outlines()[board]["board"][:3]
    text = (solids.REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    zero = np.array([float(v) for v in re.search(r"\(aux_axis_origin ([-\d.]+) ([-\d.]+)\)", text).groups()])
    at = [np.array([float(v) for v in xy]) - zero for xy in re.findall(r'\n\t\(footprint "[^"]*Hole_M3"(?:(?!\n\t\)).)*?\n\t\t\(at ([-\d.]+) ([-\d.]+)', text, re.S)]
    return [(np.array(o) + np.array(r) @ (x, -y, 1.6), -np.array(r)[:, 2]) for x, y in at]


def owner(end):
    """The thing of the arm that an end in arm/cables.toml stands on, by its name in the order of assembly."""
    if end.startswith("plug behind the base, "):
        return "camera plugs, " + end[22:].replace(" camera", "")
    return {"wrist camera": "camera, wired"}.get(end, OWN.get(end, end))


def places(names, side):
    """The sockets, lugs or holes in which the wires of a cable, or of two that share a plug, end: without their pins."""
    return list(dict.fromkeys(re.sub(r"\.\d+$", "", w[side]) for n in names for w in harness()[n]["wires"]))


def marks(name, side):
    """What is printed beside the hole or socket of each wire of a cable, at one of its ends: [the words, "" where there are none]."""
    import cables
    text = data("cables")
    board = text["thing"].get(harness()[name]["ends"][side], {}).get("board")
    return [" ".join(cables.printed(text, board, re.sub(r"\.\d+$", "", w[side]))) if board else "" for w in harness()[name]["wires"]]


def spot(thing, place):
    """Where a socket is on the arm, and on which link: (point, link); None if it is not drawn."""
    middle = lambda s: (np.array(s["at"] if "at" in s else np.mean(s["ends"], axis=0), float), s["on"])
    shapes, own = outlines(), data("cables")["thing"].get(thing, {}).get("at", {}).get(place) or owner(thing)
    if re.fullmatch(r"J\d", thing):
        kind, number = place.split()
        plug = next((p for p in ([f"{thing} plug, cap"] if (kind, number) == ("power", "2") else []) + [f"{thing} plug, {kind}" + (" 2" if number == "2" else "")] if p in shapes), None)
        return middle(shapes[plug]) if plug else None
    if own in shapes and shapes[own].get("board") and re.fullmatch(r"J\d+", place):
        return sockets(own)[place][1], shapes[own]["on"]
    if thing in ("power box", "Jetson"):                                    # they stand behind the base: a wire to them leaves the picture
        return None
    return middle(shapes[own]) if own in shapes else None


def mouth(thing, place):
    """Where the wires come out of the plug there, and on which link: the same as spot(), but for a long plug on one of our boards."""
    at, own = spot(thing, place), owner(thing)
    return (at[0] + sockets(own)[place][2], at[1]) if at and own in outlines() and outlines()[own].get("board") and re.fullmatch(r"J\d+", place) else at


def words(names, side):
    """One end of a cable in words: what it ends at, and where on it."""
    c = harness()[names[0]]
    thing, there = c["ends"][side], places(names, side)
    goes = {}                                                               # where its wires part: which colours go where
    for n in names:
        for w, colour in zip(harness()[n]["wires"], harness()[n]["colours"]):
            goes.setdefault(re.sub(r"\.\d+$", "", w[side]) if thing != "power box" else w[side], {}).setdefault(colour)
    goes = {p: " and ".join(filter(None, colours)) for p, colours in goes.items()}
    if thing == "power box":
        label = next(x["labels"] for x in data("cables")["socket"] if x["name"] == "power box's terminals")
        ends = [(label[int(p.split(".")[1]) - 1], colour) for p, colour in goes.items()]
        return "the power box", ", ".join(f'{colour} on "{what}"' if colour else f'"{what}"' for what, colour in ends)
    if re.fullmatch(r"J\d", thing):
        kind, number = there[0].split()
        return thing, f"its {('first', 'second')[int(number) - 1]} {kind} socket"
    import cables
    text = data("cables")
    if there[0] and (board := text["thing"].get(thing, {}).get("board")) and cables.printed(text, board, there[0]):
        marked = {p: '"' + " ".join(cables.printed(text, board, p)) + '"' for p in there}
        name = thing.partition(",")[0] if thing.startswith("light ") else "the " + thing.replace(", ", "'s ")
        if len(there) == 1 and len(goes) == 1 and len(c["wires"]) > 1:
            return name, f"its socket {marked[there[0]]}"
        return name, ", ".join(dict.fromkeys(f"{goes[p]} on {marked[p]}" if goes.get(p) else marked[p] for p in there))
    if thing.startswith("earth lug, "):
        return f"the earth lug on {'' if thing[-1].isdigit() else 'the '}{thing[11:]}", ""
    if thing == "joint on the bench lead" and there == ["lug"]:
        return "the lead's ring lug, on the joint's bare metal", ""
    if thing.startswith("plug behind the base, "):
        return "its plug behind the base", ""
    if " camera" in thing:
        return "the camera", ""
    if thing.startswith("sensors"):
        return "the two temperature sensors", ""
    if thing.startswith("a "):
        return thing, ""
    what, _, at = thing.partition(", ")
    if at == "earth lug":
        return f"the earth lug on the {what}'s plate", ""
    if re.fullmatch("J[1-6]|base|shoulder|elbow|upper arm|forearm", at):
        return f"the {what} at {'' if at[0] == 'J' else 'the '}{at}", ""
    return f"the {thing}", ""


def title(names):
    """A cable's name in a picture and a list; two that share a plug have one."""
    return names[0] if len(names) == 1 else names[0].replace("USB", "USB and 5 V", 1)


# ---------------------------------------------------------------- the way of a cable along the drawn wires

@lru_cache
def bundle():
    """The bundle through the whole arm: ({a drawn wire of it: how far along it begins, mm}, {a link: from where to where along it a wire may leave it or join it there: between the hold behind the
    joint before and the hold in front of the next})."""
    import wiring
    text, shapes = data("wiring"), outlines()
    ways = wiring.runs(list(shapes.values()))
    every = [s for n in wiring.STRETCHES for s in ways.get(n, [])]
    begins, s, last = {}, 0.0, every[0]["points"][0]
    for shape in every:
        s, last = s + float(np.linalg.norm(shape["points"][0] - last)), shape["points"][-1]
        begins[shape["name"]] = s
        s += float(np.linalg.norm(np.diff(shape["points"], axis=0), axis=1).sum())
    walk = wiring.track(every)
    grip = {n: [wiring.held(walk, shapes[hold], wiring.reach_of(n)) for hold in pair] for n, pair in text["bore"].items()}
    windows = {on: sorted((0.0 if on == "bench" else max(grip[on][1]), s if on == "J6" else min(grip[LINKS[i + 1]][0]))) for i, on in enumerate(LINKS)}
    return begins, windows

def _runs(name):
    """The drawn wires that a cable may follow: [(points, link, how far along the bundle it begins, or None beside it, the way it is: ("enters", "J4") or None)]."""
    import wiring
    text, c, shapes = data("wiring"), harness()[name], outlines()
    w = next((w for w in text["line"] if w["name"] == c.get("line")), {})
    own = order._order().get("runs", {}).get(name, [])
    own = {own} if isinstance(own, str) else set(own)
    on = [(spot(e, p) or (None, "bench" if side == 0 else "J6"))[1] for side, (e, p) in enumerate(zip(c["ends"], (places([name], 0)[0], places([name], 1)[0])))]
    passes = LINKS[LINKS.index(min(on, key=LINKS.index)) + 1:LINKS.index(max(on, key=LINKS.index)) + 1]
    own |= {run for table in (text["enters"], text["leaves"]) for joint, rows in table.items() if joint in passes for run, who in rows.items() if w.get("name") in who}
    if "taps" in w:
        own |= {f"wires, tap to {e}" for e in c["ends"]}
    lug = shapes[next(e for e in c["ends"] if e.startswith("earth lug"))]["on"] if w.get("to_its_lug") else None
    way = {run: (kind, joint) for kind in ("enters", "leaves") for joint, rows in text[kind].items() for run in rows}
    out = [(np.array(s["points"], float), s["on"], bundle()[0].get(n), way.get(n)) for n, s in shapes.items()
           if "points" in s and solids.bought_items.is_wire(n) and (n in own or n in w.get("along", ()) or s.get("stretch") and (s["stretch"] in w.get("through", ()) or s["on"] == lug))]
    return out


def _shortest(runs, a, b, begins, ends):
    """The shortest way from a to b along these wires: [(point, link, shared)]. An end that is not drawn is where the wires themselves begin or end."""
    at, link, shared, near, far = [], [], [], [], []
    for points, on, start, _ in runs:
        first = len(at)
        for p, q in zip(points, points[1:]):
            n = max(1, math.ceil(np.linalg.norm(q - p) / FINE))
            at += [p + (q - p) * i / n for i in range(n)]
        at.append(points[-1])
        link += [on] * (len(at) - first)
        shared += [start is not None] * (len(at) - first)
        far += [np.nan if start is None else start + s for s in np.concatenate([[0], np.linalg.norm(np.diff(at[first:], axis=0), axis=1).cumsum()])]
        near.append((first, len(at) - 1))
    at, far = np.array(at), np.array(far)
    to = [[] for _ in range(len(at) + 2)]
    A, B = len(at), len(at) + 1

    def join(i, j, cost):
        to[i].append((j, cost))
        to[j].append((i, cost))

    along = sorted((run[2], first, last) for (first, last), run in zip(near, runs) if run[2] is not None)      # the bundle's pieces follow each other: from J4's bore no wire leaps into J5's, though that is near
    for (_, one, end), (_, start, last) in zip(along, along[1:]):
        off = np.linalg.norm(at[one:end + 1, None] - at[None, start:last + 1], axis=2)
        i, j = np.unravel_index(int(off.argmin()), off.shape) if off[-1, 0] > FINE else (end - one, 0)      # at the forearm board one piece ends and the next begins beside it: what goes on changes over where they are nearest
        join(one + int(i), start + int(j), LEAP * float(off[i, j]) + .01)
    whole = {first for _, first, _ in along}
    private = {node: [(first, last, tip) for (first, last), run in zip(near, runs) if run[2] is None and last - first > 3 for tip in [min((first, last), key=lambda k: np.linalg.norm(at[k] - place[0]))] if np.linalg.norm(at[tip] - place[0]) < AT_IT]
               for node, place in ((A, a), (B, b)) if place is not None}      # a wire drawn from this very socket is this cable's: it is followed from there, never left at once for a nearer one
    begun = {tip for them in private.values() for *_, tip in them}
    for (first, last), run in zip(near, runs):
        for i in range(first, last):
            join(i, i + 1, float(np.linalg.norm(at[i + 1] - at[i])))
        for tip in {first, last} - begun:
            for (other, end), beside in zip(near, runs):
                if other != first and not {first, other} <= whole and (run[3] is beside[3] is None or beside[1] == run[1]):      # one that enters a joint or leaves one meets the others on its own side of it
                    off = np.linalg.norm(at[other:end + 1] - at[tip], axis=1)
                    if begun & {other, end}:                                # such a wire is met at its other end only
                        off[[k for k in range(len(off)) if other + k in begun or other + k not in (other, end)]] = np.inf
                    if off.min() < REACH or other == last + 1 or end == first - 1:
                        join(tip, other + int(off.argmin()), LEAP * float(off.min()) + .01)
    for node, place, tip in ((A, a, begins), (B, b, ends)):
        if place is not None:                                               # into the bundle only where a wire of this link may join it
            low, high = bundle()[1][place[1]]
            off = np.linalg.norm(at - place[0], axis=1) + np.where((far < low - 1) | (far > high + 1), np.inf, 0)
            i = LINKS.index(place[1])                                       # by its own way into the next joint, or out of the last one, where one is drawn
            own = ("enters", LINKS[i + 1]) if node == A and i + 1 < len(LINKS) else ("leaves", place[1]) if node == B else None
            if private[node]:
                for *_, tip in private[node]:
                    join(node, tip, LEAP * float(off[tip]))
                continue
            must = [n for n, run in zip(near, runs) if run[3] and run[3] == own]
            each = [(float(off[first:last + 1].min()), first + int(off[first:last + 1].argmin())) for first, last in must or [n for n, run in zip(near, runs) if run[3] is None or run[1] == place[1]]]
            for mm, i in each:
                if mm <= max(REACH, min(each)[0]) and mm < np.inf:
                    join(node, i, LEAP * mm)
        else:
            join(node, int(np.linalg.norm(at - tip, axis=1).argmin()), 0.0)
    best, back, queue = {A: 0.0}, {}, [(0.0, A)]
    while queue:
        cost, i = heapq.heappop(queue)
        if i == B:
            break
        if cost <= best[i]:
            for j, more in to[i]:
                if cost + more < best.get(j, math.inf):
                    best[j], back[j] = cost + more, i
                    heapq.heappush(queue, (cost + more, j))
    way, i = [], B
    while i != A:
        i = back[i]
        if i != A:
            way.append((at[i], link[i], shared[i]))
    way = way[::-1]
    return ([(a[0], a[1], False)] if a else []) + way + ([(b[0], b[1], False)] if b else [])


def _corners(way):
    """The same way without the points that lie straight between their neighbours."""
    out = [way[0]]
    for i in range(1, len(way) - 1):
        p, q, r = out[-1][0], way[i][0], way[i + 1][0]
        go, on = q - p, r - q
        if np.linalg.norm(go) < 1.0:          # where one drawn wire meets another, it would go back a little
            continue
        if way[i][1:] != out[-1][1:] or way[i + 1][1:] != way[i][1:] or np.linalg.norm(np.cross(go, on)) > .02 * np.linalg.norm(go) * max(np.linalg.norm(on), 1e-9):
            out.append(way[i])
    return [*out, way[-1]] if len(way) > 1 else out


@lru_cache
def route(name):
    """The way of a cable over the whole arm, once for each place where its wires part: [[(point, link, shared)]]. Nothing if none of its wires is drawn."""
    runs, c = _runs(name), harness()[name]
    if not runs:
        return []
    pairs = dict.fromkeys(tuple(re.sub(r"\.\d+$", "", p) for p in w) for w in c["wires"])
    ends = [tuple(mouth(e, p) for e, p in zip(c["ends"], pair)) for pair in pairs]
    order_ = [i for i, _ in sorted(enumerate(runs), key=lambda r: LINKS.index(r[1][1]))]        # from the bench outwards
    out, seen = [], []
    for a, b in ends:
        if any(all(p is None or q is None or np.linalg.norm(p[0] - q[0]) < TWINS for p, q in zip((a, b), other)) for other in seen):
            continue
        seen.append((a, b))
        tips = np.array([t for i in order_ for t in (runs[i][0][0], runs[i][0][-1])])
        begins = tips[np.linalg.norm(tips - b[0], axis=1).argmax()] if len(runs) == 1 and b else runs[order_[0]][0][0]
        far = tips[np.linalg.norm(tips - a[0], axis=1).argmax()] if len(runs) == 1 and a else runs[order_[-1]][0][-1]
        way = _corners(_shortest(runs, a, b, begins, far))
        if a is None and c["ends"][0] == "power box":                       # from beside the base plate
            way.insert(0, (way[0][0] - (OUTSIDE, 0, 0), "bench", True))
        out.append(way)
    return out


# ---------------------------------------------------------------- what a step lays and plugs in

@lru_cache
def _laid_file():
    return json.loads((solids.REPO / "Hardware" / "cables" / "laid.json").read_text(encoding="utf-8"))


@lru_cache
def laid():
    """The cables as they lie (Hardware/cables/laid.json): {cable: [(a wire's thickness, [(link, its line there)] from the first end to the second)]}. A twisted pair or four is one round."""
    sys.path.append(str(solids.REPO / "Hardware" / "cables"))
    import draw
    import lay
    first = {s["cable"]: s["way"][0][1] for s in reversed(lay.ropes())}
    return {n: [(w["thick"], [(first[n] if k is None else LINKS[k], line) for k, line in draw.cut(lay.curve(w["way"])[0][::2])]) for w in c["wires"]]
            for n, c in _laid_file().items()}


def spare():
    """The ends without the usual length to spare: {cable: [where]}, and of those the one that is never to get any: {cable: (where, why)}."""
    it = tomllib.loads((solids.REPO / "Hardware" / "cables" / "spare.toml").read_text(encoding="utf-8"))
    return it.get("none", {}), {n: (e["end"], e["why"]) for n, e in it["never"].items()}


def row(hold):
    """The places side by side in a hold where the wires lie in a row, from the lowest up: [[(cable, the colour of the one wire that lies there, or None for all of it)], what lies on the hold first]."""
    sys.path.append(str(solids.REPO / "Hardware" / "cables"))
    from holds import ROW
    own = {n: list(dict.fromkeys(q for q in harness()[n]["colours"] if q)) for at in ROW[hold]["places"] for n, _ in at}
    many = {n: sum(m == n for at in ROW[hold]["places"] for m, _ in at) for n in own}
    if ROW[hold]["across"] != (0, 0, 1):
        raise SystemExit(f"{hold}: its row does not go straight up any more")
    return [[(n, own[n][i] if many[n] > 1 else None) for n, i in at] for at in ROW[hold]["places"]]


def cut(name):
    """What a cable is cut to, mm, by the way it is laid (Hardware/cables); None if it is not drawn."""
    return _laid_file().get(name, {}).get("cut")


def colours(name):
    """The colour of each wire as it lies: its own, where the wires of a cable lie one by one; the signal's for a twisted pair, and for wires that are bought as they come."""
    c, n = harness()[name], len(laid().get(name, []))
    own = [q for q in c["colours"] if q]
    each = next((q for q in (own, list(dict.fromkeys(own))) if n > 1 and len(q) == n), [c["drawn"]] * n)
    return [SHADE[q] for q in each]


def shown(names, number):
    """The wires of some cables as they lie, as far as they are on the links that the picture of a step shows: [(thickness, points, the joints through which it goes on at its two ends, its colour, its cable)]. Beyond a joint
    through which a later step brings them (`through` in arm/order.toml) they are not there yet."""
    out, links, steps_ = [], linked()[number - 1], order.steps()
    shut = set() if steps_[number - 1].get("whole") else {LINKS.index(s["through"]) for s in steps_[number:] if "through" in s}      # from the link before it to its own no wire goes yet
    for n in names:
        home = LINKS.index(linked()[history()[0][n][0]][0])                  # where it was laid
        here = [on for i, on in enumerate(LINKS) if on in links and not any(min(home, i) < j <= max(home, i) for j in shut)]
        for (thick, parts), colour in zip(laid().get(n, []), colours(n)):
            inside = [k for k, (on, _) in enumerate(parts) if on in here]
            if inside:
                a, b = inside[0], inside[-1]
                on = lambda k, m: max(parts[k][0], parts[m][0], key=LINKS.index) if 0 <= m < len(parts) else None
                out.append((thick, np.concatenate([line[bool(k > a):] for k, (_, line) in enumerate(parts[a:b + 1], a)]), (on(a, a - 1), on(b, b + 1)), colour, n))
    return out


def _middle(hold):
    s = outlines()[hold]
    return np.array(s["at"], float) if "at" in s else np.mean(s["ends"], axis=0)


@lru_cache
def groove(hold, open_):
    """What lies in a hold's groove: ({(cable, which of its wires): (thickness, points there)}, {(a wire, a wire that lies on it)}). `hold` is its name in arm/bought.toml, `open_` the side to which its
    groove is open. One wire lies on another if it is nearer to that side, both at the same place along the groove, and less than their two halves aside."""
    at, up = _middle(hold), np.array(open_, float)
    flat, near = [k for k in range(3) if abs(up[k]) < .5], {}
    for n, c in laid().items():
        for i, (thick, parts) in enumerate(c):
            p = np.concatenate([line for _, line in parts])
            p = p[((p - at) @ up > -3) & ((p - at) @ up < 22) & (np.abs((p - at)[:, flat]) < 9).all(axis=1)]
            if len(p) > 2:
                near[n, i] = (thick, p)
    along = np.eye(3)[max(flat, key=lambda k: sum(abs(p[-1, k] - p[0, k]) for _, p in near.values()))]
    wires = {w: (thick, p[np.abs((p - at) @ along) < 5]) for w, (thick, p) in near.items()}
    wires, side, on = {w: q for w, q in wires.items() if len(q[1]) > 2}, np.cross(along, up), set()
    for a, (ta, pa) in wires.items():
        for b, (tb, pb) in wires.items():
            off = pb[np.abs(pb @ along - (pa @ along)[:, None]).argmin(axis=1)] - pa
            if a[0] != b[0] and ((np.abs(off @ along) < 1) & (np.abs(off @ side) < .4 * (ta + tb)) & (off @ up > .35 * (ta + tb))).any():
                on.add((a, b))
    return wires, on


def in_order(entries, hold, open_):
    """The cables of a hold in the order in which they go into its groove, what lies under others first; and the pairs of which each lies on the other, so that the lines do not say which goes first:
    these, and those that do not touch, keep the order they have in arm/order.toml."""
    wires, on = groove(hold, tuple(open_))
    if lost := [n for e in entries for n in e if n not in {w for w, _ in wires}]:
        raise SystemExit(f"arm/order.toml, holds: {', '.join(lost)} does not lie in the {hold}")
    of = {n: e for e in entries for n in e}
    on = {(of[a], of[b]) for (a, _), (b, _) in on if a in of and b in of and of[a] != of[b]}
    either, left, out = {(a, b) for a, b in on if (b, a) in on}, list(entries), []
    while left:
        free = [e for e in left if not any((q, e) in on and (q, e) not in either for q in left)]
        if not free:
            raise SystemExit(f"{hold}: {', '.join(e[0] for e in left)} lie on one another in a ring, so none can go in first")
        out.append(free[0])
        left.remove(free[0])
    return out, sorted({tuple(sorted(p)) for p in either})


@lru_cache
def strand(through):
    """The cables that go through a joint together, laid out flat (`strand` in arm/order.toml: the holds before and behind the joint): (mm between the two holds, [dict(name, the step that lays it, wires:
    [(thickness, mm from its first end to the first hold, mm from the second hold to its second end)])]), in the order in which they go into the second hold."""
    laid_, holds = laid(), next(s["strand"]["holds"] for s in order.steps() if s.get("strand", {}).get("through") == through)
    at, out, between = [_middle(h) for h in holds], [], []
    before, behind = LINKS[LINKS.index(through) - 1], through
    for n, c in laid_.items():
        wires = []
        for thick, parts in c:
            on = np.concatenate([[link] * len(line) for link, line in parts])
            if not {before, behind} <= set(on):
                continue
            p = np.concatenate([line for _, line in parts])
            far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            a, b = (far[np.where(on == link, np.linalg.norm(p - q, axis=1), np.inf).argmin()] for link, q in zip((before, behind), at))
            wires.append((thick, float(a), float(far[-1] - b)))
            between.append(b - a)
        if wires:
            out.append(dict(name=n, step=history()[0][n][0] + 1, wires=wires))
    if open_ := next((tuple(o) for s in order.steps() for h, o in s.get("groove", {}).values() if h == holds[1]), None):
        out.sort(key=lambda c: sum(1 for a, b in groove(holds[1], open_)[1] if b[0] == c["name"]))
    return float(np.mean(between)), out


def pairs():
    """The cables that share a plug, as the steps list them together."""
    return {names[0]: tuple(names) for s in order.steps() for names in s.get("cables", []) if isinstance(names, list)}


def _goes_in(entry, thing, place):
    """Whether an entry of a step's `plugs` means this place of this thing: "J4", "J4, its first sockets", "forearm board: J1, J4"."""
    half = re.fullmatch(r"(J\d), its (first|second) sockets", entry)
    if half:
        return half[1] == thing and place.endswith({"first": " 1", "second": " 2"}[half[2]])
    name, _, those = entry.partition(": ")
    return name == thing and (not those or place in those.split(", "))


@lru_cache
def history():
    """Every cable: {name: (the step that lays it, (the step that plugs its first end, its second end))}, and what is wrong. An end is plugged by the step that names its thing under `plugs`,
    from the laying on; without one, when it is laid, if its thing is there."""
    import fit
    known, steps_, there, units, wrong = list(fit.everything()[0]), order.steps(), [], {}, []
    for s in steps_:                                                        # what is there at the end of each step, on the same unit or on the arm
        unit = units.setdefault(s.get("apart", "arm"), set())
        for t in s.get("takes", []):
            unit |= units.pop(t)
        unit |= set(order._names(s, known))
        there.append(set(unit))
    laid, out = {}, {}
    for i, s in enumerate(steps_):
        for entry in s.get("cables", []):
            for n in entry if isinstance(entry, list) else [entry]:
                if n not in harness():
                    wrong.append(f"step {i + 1} lays {n!r}, and arm/cables.toml has no such cable")
                elif n in laid:
                    wrong.append(f"{n}: laid in step {laid[n] + 1} and in step {i + 1}")
                else:
                    laid[n] = i
    used = Counter()
    for n, i in laid.items():
        plugged = []
        for side, thing in enumerate(harness()[n]["ends"]):
            place = places([n], side)[0]
            at = [(k, e) for k, s in enumerate(steps_) for e in s.get("plugs", []) if k >= i and _goes_in(e, thing, place)]
            used.update(at)
            if len(at) > 1:
                wrong.append(f"{n}: its end at {thing} is plugged in steps {', '.join(str(k + 1) for k, _ in at)}")
            if at:
                if owner(thing) in known and owner(thing) not in there[at[0][0]] and not re.fullmatch(r"J\d", thing):
                    wrong.append(f"{n}: step {at[0][0] + 1} plugs it into {thing}, which is not there yet")
                plugged.append(at[0][0])
            elif owner(thing) in there[i] or re.fullmatch(r"J\d", thing) and thing in there[i] or owner(thing) not in known and not re.fullmatch(r"J\d", thing):
                plugged.append(i)
            else:
                wrong.append(f"{n}: laid in step {i + 1}, and no step plugs its end at {thing}")
                plugged.append(None)
        out[n] = (i, tuple(plugged))
    wrong += [f"step {k + 1} plugs {e}, and no cable ends there" for k, s in enumerate(steps_) for e in s.get("plugs", []) if not used[k, e]]
    apart = order._order().get("not_laid", {})
    names = {n: why for why, those in apart.items() for n in harness() if any(n == t or t.endswith("*") and n.startswith(t[:-1]) for t in those)}
    wrong += [f"{n}: no step lays it" for n in harness() if n not in laid and n not in names]
    wrong += [f"{n}: a step lays it, and it stands under [not_laid]" for n in laid if n in names]
    return out, wrong, there


def lines(number):
    """The cables of a step as its picture and its text show them: [dict(names, title, colour, laid: whether this step lays it, or only plugs it in, strands: [the points of each wire as it lies],
    ends: [dict(said, at, points, state)])]. The state of an end: "here", "later" (its thing comes in a later step), "waits" (its thing is there, a later step plugs it), "through J2" (it goes on to another link)."""
    (all_, _, there), step, out = history(), order.steps()[number - 1], []
    links = linked()[number - 1]
    entries = [(tuple(e) if isinstance(e, list) else (e,), True) for e in step.get("cables", [])]
    lie = step.get("holds", {})                                             # laid before, and gripped here: {cable or cables: in which hold}
    held = {tuple(e) if isinstance(e, list) else (e,): where for where, those in (lie if isinstance(lie, dict) else {"In this hold": lie}).items() for e in those}
    for where, (hold, open_) in step.get("groove", {}).items():
        its = in_order([e for e, w in held.items() if w == where], hold, open_)[0]
        held = {e: w for e, w in held.items() if w != where} | dict.fromkeys(its, where)
    held = {e: w for title_ in (lie if isinstance(lie, dict) else ["In this hold"]) for e, w in held.items() if w == title_}
    if lost := [e[0] for e in held if e[0] not in all_ or all_[e[0]][0] >= number - 1]:
        raise SystemExit(f"arm/order.toml, step {number}, holds: not laid before it: {', '.join(lost)}")
    coiled = set(step.get("coiled", []))
    if lost := coiled - {n for e, _ in entries for n in e}:
        raise SystemExit(f"arm/order.toml, step {number}, coiled: not laid in it: {', '.join(sorted(lost))}")
    entries += [(e, True) for e in held]
    second = {n for group in pairs().values() for n in group[1:]}
    for n, (i, plugged) in all_.items():
        if i != number - 1 and number - 1 in plugged and n not in second:
            entries.append((pairs().get(n, (n,)), False))
    for names, laid in entries:
        c, strands, ends = harness()[names[0]], [], [[], []]
        wires = [] if coiled & set(names) else shown(names, number)
        apart = [{}, {}]                                                    # the wires in the same plug that end on another thing: {their cable: [where]}
        for _, line, on, _, n in wires:
            strands.append(line)
            for side in (0, 1):
                if harness()[n]["ends"][side] == c["ends"][side]:
                    ends[side].append((line[-side], on[side]))
                else:
                    apart[side].setdefault(n, []).append(line[-side])
        told = []
        for side in (0, 1):
            said, at = words(names, side)
            joint = next((j for _, j in ends[side] if j), None)
            when = all_[names[0]][1][side]
            open_ = when is None or when > number - 1
            state = f"through {joint}" if joint else ("waits" if owner(c["ends"][side]) in there[number - 1] else "later") if open_ else "here"
            told.append(dict(said=said, at=at, points=[p for p, _ in ends[side]], state=state, now=when == number - 1, thing=c["ends"][side], apart=[(n, words((n,), side)[0], points) for n, points in apart[side].items()]))
        out.append(dict(names=names, title=title(names), colour=SHADE[c["drawn"]], colours=list(dict.fromkeys(w[3] for w in wires if w[4] == names[0])) or [SHADE[c["drawn"]]], laid=laid, held=held.get(names) if laid else None, strands=strands, ends=told, wires=wires))
    return out


@lru_cache
def linked():
    """The links whose wires the picture of each step shows: a step says so (`links`), or it is as in the step before."""
    out, now = [], ["bench"]
    for s in order.steps():
        now = s.get("links", now)
        out.append(tuple(now))
    return out


def check():
    out, wrong, _ = history()
    print(f"Cables: {len(out)} laid, each in one step and plugged at both ends" if not wrong else f"Cables: {len(out)} laid")
    for w in wrong:
        print(f"FAIL  {w}")
    for number, step in enumerate(order.steps(), 1):
        for where, (hold, open_) in step.get("groove", {}).items():
            its, either = in_order([tuple(e) if isinstance(e, list) else (e,) for e in (step["holds"][where] if isinstance(step["holds"], dict) else step["holds"])], hold, open_)
            print(f"Step {number}, the {hold}: {len(its)} cables, their order from how they lie" + (f"; open between {' and '.join(', '.join(a) + ' / ' + ', '.join(b) for a, b in either)}" if either else ""))
    return not wrong


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ok = check()
    print(f"Verdict: {'pass' if ok else 'FAIL'}")
    sys.exit(not ok)
