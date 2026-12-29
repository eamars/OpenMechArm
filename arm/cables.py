"""Does every cable of the arm join what belongs together, and does no plug do harm in a wrong socket? From arm/cables.toml, with the pins of our
own boards read from their KiCad files.

Run:  python arm/cables.py          the checks, one line each
      python arm/cables.py list     every cable, from pin to pin, with what each wire carries and its colour
      python arm/cables.py colours  the sorts of signal with their colours, and every cable with its sort: what the assembly manual draws it in,
                                    and where its wires go on one by one, which colour goes on what
      python arm/cables.py plugs    every plug in every socket it fits, and what happens then

Looked at: that both ends of every wire exist, on a pin that nobody else has; that it joins like to like, and never the Jetson's side to the arm's;
that a person can tell the places on each thing apart by what is written there, and that the words are really printed on our boards; that every socket and every pin of our boards and of the joints has its wire,
or a word on why it has none; that
arm/wiring.toml, which has the wires that pass a joint, says the same: the same number, between the same parts of the arm, the
same sort of signal; and that BOM.csv has each of those wires in its colour, as many metres as are cut.
Then every plug in every socket it fits, as if all of them lay side by side, for on the bench they do: does something die there, and if not, how
does it show? And single wires, under a screw or soldered, changed over among themselves.
"""

from __future__ import annotations

import re
import sys
import tomllib
from functools import lru_cache
from itertools import combinations
from math import dist
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
KINDS = {"JST_GH_": "GH 1.25", "JST_SH_": "SH 1.0", "JST_ZH_": "ZH 1.5", "JST_XH_": "XH 2.5", "Molex_Mini-Fit_Jr_": "Mini-Fit 4.2", "Molex_Micro-Fit_": "Micro-Fit 3.0",
         "Terminal_M3": "lug M3", "Terminal_M4": "lug M4", "Wire_": "soldered", "AMASS_XT30APW-M": "XT30", "AMASS_XT30AW-M": "XT30", "AMASS_XT30PW-F": "XT30, sockets on the board", "AMASS_XT30UPB30-F": "XT30, sockets on the board", "AMASS_MR30PW-M": "MR30",
         "SolderWire-": "soldered", "SolderJumper": "soldered"}       # KiCad's name for each kind
JOINT = {"power": ("power", "joint's power"), "cap": ("power", "joint's power"), "CAN": ("CAN", "joint's CAN"), "safety": ("safety", "joint's safe-stop socket"),
         "empty": ("empty", None)}                     # joints.toml's name for a socket -> ours, and its sort


def load(folder=HERE):
    return tomllib.loads((Path(folder) / "cables.toml").read_text(encoding="utf-8"))


@lru_cache
def on_boards():
    """Every place for a wire on our own boards: {"t-board J1": (kind, [the net on each pin], (x, y))}."""
    out = {}
    for path in sorted((HERE.parent / "Hardware" / "boards").glob("*/*.kicad_pcb")):
        for name, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', path.read_text(encoding="utf-8"), re.S):
            label = re.search(r'"Reference" "([^"]+)"', body)[1]
            pins = dict(re.findall(r'\(pad "(\d+)" .*?\(net "([^"]*)"\)', body, re.S))
            kind = next((k for start, k in KINDS.items() if name.split(":")[-1].startswith(start)), None)
            if pins and (kind or re.fullmatch(r"J\d+", label)):
                out[f"{path.stem} {label}"] = (kind, [pins[str(i + 1)].lstrip("/") for i in range(len(pins))], tuple(map(float, re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)", body).groups())))
    return out


@lru_cache
def on_print():
    """What is printed on each of our own boards, without arrows: {"t-board": {"CAN in": [(x, y), ...]}}."""
    out = {}
    for path in sorted((HERE.parent / "Hardware" / "boards").glob("*/*.kicad_pcb")):
        for words, x, y in re.findall(r'\n\t\(gr_text "([^"]*)"\n\t\t\(at ([-\d.]+) ([-\d.]+)[^\n]*\n\t\t\(layer "[FB]\.SilkS', path.read_text(encoding="utf-8")):
            out.setdefault(path.stem, {}).setdefault(words.strip(" ^<>"), []).append((float(x), float(y)))
    return out


def printed(text, board, place):
    """The words printed beside a place for a wire on one of our boards; [] where there are none."""
    words = text["printed"].get(board, {}).get(place, [])
    return [words] if isinstance(words, str) else words


def print_fits(text, say):
    """Is every word there, and beside the right socket? The nearest word may be the next socket's, so: no two sockets may lie closer to each other's words than to their own."""
    for board, places_ in text["printed"].items():
        there, far = on_print().get(board, {}), {}
        for place in places_:
            words, at = printed(text, board, place), on_boards().get(f"{board} {place}")
            for w in words:
                if w not in there:
                    say(False, "print", f"{board} {place}: \"{w}\" is not printed on that board")
            if at and all(w in there for w in words):
                far[place] = lambda words, at=at[2]: sum(min(dist(at, p) for p in there[w]) for w in words) / len(words)
        for p, q in combinations(far, 2):
            a, b = printed(text, board, p), printed(text, board, q)
            if a != b and far[p](b) + far[q](a) < far[p](a) + far[q](b):
                say(False, "print", f"{board}: {p} and {q} lie closer to each other's words than to their own, \"{' '.join(a)}\" and \"{' '.join(b)}\"")
    for at in on_boards():
        if re.search(r" J\d", at) and not printed(text, *at.split()):
            say(False, "print", f"{at}: nobody has said what is printed beside it")


def sorts(text, say):
    """What each socket is for and what its pins carry: {"t-board J1": (sort, kind, [carried, ...])} for our boards, {sort: (sort, kind, [...])} for the rest."""
    found, out = dict(on_boards()), {}
    net = {n: name for name, c in text["carries"].items() for n in c.get("nets", [])}
    for s in text["socket"]:
        for at in s.get("on", []):
            kind, nets, _ = found.pop(at, (None, [], ""))
            if not kind:
                say(False, "missing", f"{s['name']}: there is no {at} on our boards, or it is of a kind that nobody has named")
                continue
            pins = [net.get(f"{at.split()[0]} {n}", net.get(n, "" if n.startswith(("unconnected-", "FREE_")) else None)) for n in nets]
            for n, p in zip(nets, pins):
                if p is None:
                    say(False, "missing", f"{at}: nobody has said what {n} carries")
            out[at] = (s["name"], kind, [p or "" for p in pins])
        if "plug" in s:
            out[s["name"]] = (s["name"], s["plug"], s["pins"])
            if len(s.get("labels", s["pins"])) != len(s["pins"]):
                say(False, "missing", f"{s['name']}: {len(s['pins'])} pins and {len(s['labels'])} labels")
    for at in found:
        if not re.search(r" JP\d", at):
            say(False, "missing", f"{at}: nobody has said what this plug is for")
    return out


def places(text, sort):
    """{what stands there: {its place: (sort, kind, [carried, ...])}}"""
    joints = tomllib.loads((HERE / "joints.toml").read_text(encoding="utf-8"))
    out = {}
    for name, has in text["thing"].items():
        out[name] = {at.split()[1]: s for at, s in sort.items() if at.split()[0] == has.get("board") and re.search(r" JP?\d+$", at)}
        out[name] |= {place: sort[s] for place, s in has.items() if place not in ("board", "at")}
    for j in tomllib.loads((HERE / "arm.toml").read_text(encoding="utf-8"))["joint"]:
        out[j["name"]], count = {}, {}
        for kind, *_ in joints[j["model"]]["plugs"]:
            name, what = JOINT[kind]
            count[name] = count.get(name, 0) + 1
            out[j["name"]][f"{name} {count[name]}"] = sort[what] if what else (None, "GH 1.25", ["", "", "", ""])
    return out


def stands(text, thing):
    """The part of the arm a thing stands on: by its name, how it begins, or its last words (", base", " at J1")."""
    fits = [(len(n), part) for part, names in text["stands"].items() for n in names
            if thing == n or thing.startswith((n + ",", n + "'s", n + " ")) or thing.endswith((", " + n, " at " + n))]
    return max(fits)[1] if fits else None


def pin(there, thing, at):
    """(its place, its number, what it carries) of "J1.2" on a thing, or why there is none."""
    place, _, number = at.rpartition(".") if re.search(r"\.\d+$", at) else (at, "", "")
    if thing not in there:
        return f"there is no {thing}"
    if place not in there[thing]:
        return f"{thing} has no {place}"
    pins = there[thing][place][2]
    if not number and len(pins) > 1:
        return f"{thing}, {place} has {len(pins)} pins: which one?"
    if number and not 1 <= int(number) <= len(pins):
        return f"{thing}, {place} has no pin {number}"
    return place, int(number or 1), pins[int(number or 1) - 1]


def reads(text, there, thing, at):
    """What a person reads where a wire ends: (at which plug, or "" where the wires go on one by one, what tells this wire's place there)"""
    (place, number, _), has = pin(there, thing, at), text["thing"].get(thing, {})
    where = has[place].split() if re.search(r" J\d+$", has.get(place, "")) else (has.get("board"), place)        # a board of which only some places are named here has its print all the same
    s, words = next(s for s in text["socket"] if s["name"] == there[thing][place][0]), " ".join(printed(text, *where))
    if "single" in s:
        return "", words or dict(enumerate(s.get("labels", s.get("pins", [])), 1)).get(number, "")
    return words or place, f"pin {number}"


def alike(text, there):
    """[(thing, what is written there, the two places, the cables there)]: where two wires end on places of a thing that read the same, and it matters which goes where. It does not where our
    board joins the two, or where the two wires of a cable may go either way round at one of its ends (`either` in cables.toml)."""
    ends, out = {}, []
    for c in text["cable"]:
        for side, thing in enumerate(c["ends"]):
            for i, w in enumerate(c["wires"]):
                if not isinstance(p := pin(there, thing, w[side]), str):
                    ends.setdefault((thing, reads(text, there, thing, w[side])), {}).setdefault(p[:2], (c, i))

    def joined(thing, spots):
        copper = [on_boards().get(f"{text['thing'].get(thing, {}).get('board')} {place}") for place, _ in spots]
        return all(copper) and len({nets[1][n - 1] for nets, (_, n) in zip(copper, spots)}) == 1

    def either(c, i, j):
        for side, thing in enumerate(c["ends"]):
            p, q = (pin(there, thing, c["wires"][k][side]) for k in (i, j))
            if not isinstance(p, str) and not isinstance(q, str) and there[thing][p[0]][0] == there[thing][q[0]][0]:
                s = next(s for s in text["socket"] if s["name"] == there[thing][p[0]][0])
                if s.get("either") == "all" or p[0] == q[0] and sorted((p[1], q[1])) in s.get("either", []):
                    return True
        return False

    for (thing, seen), spots in ends.items():
        for (p, (c, i)), (q, (d, j)) in combinations(spots.items(), 2):
            if not joined(thing, (p, q)) and not (c is d and either(c, i, j)):
                out.append((thing, " ".join(filter(None, seen)), [f"{at}.{n}" for at, n in (p, q)], list(dict.fromkeys((c["name"], d["name"])))))
    return out


def sort_by_pins(c, there, sorts):
    """The sort of signal that a cable's own pins tell: the first of arm/wiring.toml's of which a wire has both its ends, or None."""
    a, b = c["ends"]
    ends = [(pin(there, a, x), pin(there, b, y)) for x, y in c["wires"]]
    joins = [{p[2], q[2]} for p, q in ends if not isinstance(p, str) and not isinstance(q, str)]
    return next((n for n, s in sorts.items() if any(both <= set(s.get("carries", [])) for both in joins)), None)


def looks(text, wires, there):
    """What each cable looks like: {its name: (its sort of signal, the colour the manual draws it in, [the colour of each wire, or None where it does not matter])}"""
    import wiring
    sorts, line, out = wires["signal"], {w["name"]: w for w in wires["line"]}, {}
    for c in text["cable"]:
        w = line.get(c.get("line"))
        sort = w["signal"] if w else c.get("signal") or sort_by_pins(c, there, sorts) or "other"
        side = min(zip(*c["wires"]), key=lambda s: len(set(s)))                 # a wire that forks is one
        have = c.get("colours") or (wiring.colours(wires, w) if w else sorts[sort].get("colours", []))
        side = range(len(side)) if len(have) == len(side) else side             # two in one terminal, each with its colour, are two
        order = list(dict.fromkeys(side))
        out[c["name"]] = sort, sorts[sort]["drawn"], [have[order.index(p)] for p in side] if len(have) == len(order) else [None] * len(side)
    return out


def check(folder=HERE):
    """[(passes, what was looked at, sentence)]"""
    import bom
    import bought
    import wiring
    text, out = load(folder), []
    say = lambda ok, what, more: out.append((bool(ok), what, more))
    there = places(text, sorts(text, say))
    meets = {frozenset((a, b)) for a, many in text["meets"].items() for b in many}
    side = {s["name"]: s.get("side") for s in text["socket"]}
    taken, runs = {}, {}
    for c in text["cable"]:
        a, b = c["ends"]
        for x, y in c["wires"]:
            p, q = pin(there, a, x), pin(there, b, y)
            for wrong in (p, q):
                if isinstance(wrong, str):
                    say(False, "ends on nothing", f"{c['name']}: {wrong}")
            if isinstance(p, str) or isinstance(q, str):
                continue
            if not p[2] or not q[2]:
                say(False, "ends on nothing", f"{c['name']}: {a if not p[2] else b}, {x if not p[2] else y} is not connected to anything")
            elif p[2] != q[2] and frozenset((p[2], q[2])) not in meets:
                say(False, "joins", f"{c['name']}: {a} {x} carries {p[2]}, {b} {y} {q[2]}")
            if side.get(there[a][p[0]][0]) != side.get(there[b][q[0]][0]):
                say(False, "joins the sides", f"{c['name']}: of {a} {x} and {b} {y} one is the Jetson's side, the other the arm's")
            for thing, (place, number, _) in ((a, p), (b, q)):
                taken.setdefault((thing, place, number), []).append(c)
        parts = [stands(text, n) for n in (a, b)]
        for thing, part in zip((a, b), parts):
            if not part:
                say(False, "missing", f"{thing}: nobody has said on which part of the arm it stands")
        if "line" in c:
            runs.setdefault(c["line"], []).append(c)
        elif parts[0] != parts[1]:
            say(False, "wiring.toml", f"{c['name']} goes from the {parts[0]} to the {parts[1]} and has no line in wiring.toml")
        elif "is" not in c:
            say(False, "missing", f"{c['name']}: neither a line of wiring.toml nor what the cable is")
    for (thing, place, number), cables in taken.items():
        if len(cables) > 1 and not all("forks" in c for c in cables) and there[thing][place][0] != "earth lug":
            say(False, "two on one pin", f"{thing}, {place}, pin {number}: {', '.join(dict.fromkeys(c['name'] for c in cables))}")

    print_fits(text, say)
    for thing, what, spots, names in alike(text, there):
        say(False, "reads the same", f"{thing}: {' and '.join(spots)} both read \"{what}\", and nobody can tell which wire goes where: {', '.join(names)}")
    free = set()
    for f in text["free"]:
        for thing in [f["at"]] if isinstance(f["at"], str) else f["at"]:
            for at in f["places"]:
                place, _, number = at.rpartition(".") if re.search(r"\.\d+$", at) else (at, "", "")
                if place not in there.get(thing, {}):
                    say(False, "free", f"{thing} has no {place}")
                    continue
                for k in [int(number)] if number else range(1, len(there[thing][place][2]) + 1):
                    free.add((thing, place, k))
                    if (thing, place, k) in taken:
                        say(False, "free", f"{thing}, {place}, pin {k} is said to be free and has a wire: {taken[thing, place, k][0]['name']}")
    ours = [n for n, has in text["thing"].items() if "board" in has] + [n for n in there if n not in text["thing"]]
    for thing in ours:
        for place, (_, _, pins) in there[thing].items():
            bare = [k for k, p in enumerate(pins, 1) if (p or place.startswith("empty") or len(pins) == 1) and (thing, place, k) not in taken and (thing, place, k) not in free]
            if bare:
                say(False, "no wire", f"{thing}, {place}" + (f", pin {', '.join(map(str, bare))}" if len(bare) < len(pins) else "") + ": no wire goes there, and nobody says that it is free")

    wires, items, metres = wiring.load(folder), bought.shapes(()), {}
    for c in text["cable"]:
        w, told = next((w for w in wires["line"] if w["name"] == c.get("line")), None), sort_by_pins(c, there, wires["signal"])
        if w and told and told != w["signal"]:
            say(False, "colours", f"{c['name']}: by its pins it is {told}, by wiring.toml {w['signal']}")
    number = lambda c, w: len(c["wires"]) if len(wiring.colours(wires, w)) == len(c["wires"]) else min(len(set(side)) for side in zip(*c["wires"]))         # a wire that forks is one
    for w in wiring.lines(wires):
        if "sleeve" in w.get("kind", ""):
            continue
        mine = runs.pop(w["name"], [])
        pieces = wiring.pieces(w, wires, items)
        want = w["count"] * len(pieces) if "count" in w else 2
        for colour in wiring.colours(wires, w) if pieces else ():
            metres[w["kind"], colour] = metres.get((w["kind"], colour), 0) + sum(mm for *_, mm in pieces) / 1000
        have = len(mine) if w.get("sheathed") else sum(number(c, w) for c in mine)
        for n in sorted({n for c in mine for n in c["ends"] if "camera" in n and "plug" not in n} - {w.get("to")}):
            say(False, "wiring.toml", f"{w['name']} goes on to the {n}, and its length does not: it needs `to` and `along`")
        if have != want:
            say(False, "wiring.toml", f"{w['name']}: {want} wires in it, {have} in the cables")
        if pieces:
            asked = sorted({tuple(stands(text, "plug beside the forearm board" if n == "plug at the forearm" else n) for n in piece[:2]) for piece in pieces}, key=str)
            drawn = sorted({tuple(stands(text, n) for n in c["ends"]) for c in mine}, key=str)
            if asked != drawn:
                say(False, "wiring.toml", f"{w['name']}: in it " + ", ".join(f"{p} to {q}" for p, q in asked) + "; in the cables " + ", ".join(f"{p} to {q}" for p, q in drawn))
    for name in runs:
        say(False, "wiring.toml", f"there is no line {name}")
    stock = {(n[6:], r["what it is"].rsplit(", ", 1)[1]): r for r in bom.lines() for n in bom.drawn_as(r) if n.startswith("wire: ") and n[6:] in {k for k, _ in metres}}
    for (kind, colour), m in metres.items():
        r = stock.pop((kind, colour), None)
        if r is None or not m - .05 <= float(r["on the arm"]) <= m + .15 or bom.comes(r) < bom.SPARE * m:
            say(False, "BOM.csv", f"{kind}, {colour}: {m:.1f} m on the arm, " + (f"the BOM says {r['on the arm']} and {bom.comes(r):g} to buy" if r else "and the BOM has none"))
    for kind, colour in stock:
        say(False, "BOM.csv", f"{kind}, {colour}, is on the BOM, and no line has it")
    if all(ok for ok, *_ in out):
        say(True, "every cable", f"{len(text['cable'])} cables, {sum(len(c['wires']) for c in text['cable'])} wires, each from a pin to one it belongs to")
        say(True, "every socket", f"of our boards and of the joints has its cable, or stands among the free ones: {len(free)} pins")
    return out


def swapped(folder=HERE):
    """[(what happens, plug, socket, sentence)] for every plug in every socket it fits. What happens: "dies", "excused", "noticed", "nothing", "not
    noticed"; or "missing", when cables.toml does not say enough."""
    text, out, known = load(folder), [], {}
    carries, fit = text["carries"], text["fit"]
    for name, kind, pins in sorts(text, lambda *_: None).values():
        if (kind, pins) not in known.setdefault(name, []):
            known[name].append((kind, pins))

    volts = lambda pin, end: carries[pin][end] if pin else (0, 99)
    feeds = lambda pin, end: pin and carries[pin].get("supply") and carries[pin][end][0] > 0
    low = lambda pin: pin and carries[pin].get("low")

    def harm(plug, socket):
        """What dies when these pins meet, in order."""
        found = []
        for brings, has in zip(plug, socket):
            (gives, takes), (puts, stands) = volts(brings, "there"), volts(has, "here")
            found += [f"{gives:g} V of the {brings} on the {has}, which takes {stands:g}"] if gives > stands else []
            found += [f"{puts:g} V of the {has} on the plug's {brings}, which takes {takes:g}"] if puts > takes else []
            found += [f"{gives:g} V of the {brings} on the {has}"] if feeds(brings, "there") and low(has) else []
            found += [f"{puts:g} V of the {has} on the plug's {brings}"] if feeds(has, "here") and low(brings) else []
        return list(dict.fromkeys(found))

    excuse = {(e["plug"], e["socket"]): e["why"] for e in text.get("excused", [])}
    for a in text["socket"]:
        name = a["name"]
        if "single" in a:                                       # one wire at a time, changed over among its own
            pins = sorted({p for _, ps in known[name] for p in ps if p})
            bad = list(dict.fromkeys(h for p, q in combinations(pins, 2) for h in harm([p], [q]) + harm([q], [p])))
            out.append(("excused" if bad else "nothing", name, name, "; ".join(bad) + f". What keeps them apart: {a['single']}" if bad else f"nothing: {a['single']}"))
            continue
        if "used" in a:                                         # a strip of bare pins: turned round, or beside by a row or a column
            pins, put = known[name][0][1], {k - 1: known[name][0][1][k - 1] for k in a["used"]}
            rows, found = len(pins) // 2, []
            for turned in (False, True):
                for down in range(-rows + 1, rows):
                    for over in (-1, 0, 1):
                        at = {(rows - 1 - k // 2, 1 - k % 2) if turned else (k // 2, k % 2): p for k, p in put.items()}
                        met = [(p, pins[2 * (r + down) + c + over]) for (r, c), p in at.items() if 0 <= r + down < rows and 0 <= c + over < 2]
                        if (turned or down or over) and met:
                            found += harm(*zip(*met))
            out.append(("excused" if found else "nothing", name, name, "; ".join(dict.fromkeys(found)) + f". What keeps it from that: {a['beside']}" if found else "nothing"))
            continue
        for b in text["socket"]:
            if a.get("unused") or "covered" in b or "single" in b or "used" in b:
                continue
            fits, bad = False, []
            for kind, plug in known[name]:
                for other, socket in known[b["name"]]:
                    spare = len(socket) - len(plug)
                    if kind == other and (spare == 0 or spare > 0 and kind in fit["narrower"]) or fit["into"].get(kind) == other:
                        fits = True
                        for shift in range(spare + 1 if kind == other else 1):
                            bad += harm(plug, socket[shift:])
            pair, across = (name, b["name"]), "" if a.get("side") == b.get("side") or a.get("isolated") else ". And it joins the two sides: the control board sees that and the arm does not start"
            if a is b:
                what = a.get("alike") or ("nothing: there is only one" if len(a.get("on", [])) == 1 else "missing: nobody has said what happens when two of them are changed over")
                out.append((re.match("not noticed|[a-z]+", what)[0], *pair, what))
            elif fits and bad:
                why = excuse.pop(pair, None)
                out.append(("excused" if why else "dies", *pair, "; ".join(dict.fromkeys(bad)) + (f". But {why}" if why else "")))
            elif fits:
                out.append(("noticed" if "missed" in a else "missing", *pair, a.get("missed", "nobody has said how it shows") + across))
    return out + [("missing", *pair, "is excused, but does no harm or does not fit") for pair in excuse]


def colour_table():
    import wiring
    text, wires = load(), wiring.load()
    there = places(text, sorts(text, lambda *_: None))
    look = looks(text, wires, there)
    print(f"{'signal':<16}{'drawn in':<10}{'its wires':<30}")
    for name, s in wires["signal"].items():
        print(f"{name:<16}{s['drawn']:<10}{', '.join(s.get('colours', [])) or '-':<30}")
    print(f"\n{'cable':<48}{'signal':<16}{'drawn in':<10}{'its wires':<38}{'from':<62}to")
    for c in text["cable"]:
        sort, drawn, each = look[c["name"]]
        ends = [[reads(text, there, thing, w[side]) for w in c["wires"]] for side, thing in enumerate(c["ends"])]
        said = [thing + "".join(f', "{plug}"' for plug in dict.fromkeys(p for p, _ in end) if plug) for thing, end in zip(c["ends"], ends)]
        print(f"{c['name']:<48}{sort:<16}{drawn:<10}{', '.join(dict.fromkeys(filter(None, each))) or '-':<38}{said[0]:<62}{said[1]}")
        if any(not plug for end in ends for plug, _ in end):
            for colour, (_, a), (_, b) in zip(each, *ends):
                print(f"{'':<74}{colour or '-':<38}{a:<62}{b}")


def table():
    import wiring
    text = load()
    there = places(text, sorts(text, lambda *_: None))
    look = looks(text, wiring.load(), there)
    for c in text["cable"]:
        a, b = c["ends"]
        print(f"{c['name']}: {a} to {b}. {c.get('is') or 'cut from: ' + c['line'] + ' (python arm/wiring.py list)'}" + (f". {c['forks'][0].upper()}{c['forks'][1:]}" if "forks" in c else ""))
        for (x, y), colour in zip(c["wires"], look[c["name"]][2]):
            print(f"    {x:<18} {y:<18} {pin(there, a, x)[2]:<28}{colour or ''}".rstrip())
    for f in text["free"]:
        print(f"free: {f['at'] if isinstance(f['at'], str) else ', '.join(f['at'])}: {', '.join(f['places'])}. {f['why'][0].upper()}{f['why'][1:]}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if "list" in sys.argv[1:]:
        table()
        return 0
    if "colours" in sys.argv[1:]:
        colour_table()
        return 0
    if "plugs" in sys.argv[1:]:
        for what, plug, socket, more in sorted(swapped()):
            print(f"{what:<13}{plug:<32}{'in: ' + socket:<36}{more}")
        return 0
    failed = 0
    for ok, what, more in check():
        failed += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<18}{more}")
    found = swapped()
    for want, sign in (("dies", "FAIL"), ("missing", "FAIL"), ("excused", "    "), ("not noticed", "    ")):
        for plug, socket, more in sorted(row[1:] for row in found if row[0] == want):
            print(f"  {sign}  {want:<18}{plug}" + (f", in {socket}" if socket != plug else ", among themselves") + f": {more}")
            failed += sign == "FAIL"
    if not any(row[0] in ("dies", "missing") for row in found):
        print(f"  pass  {'swapped plugs':<18}{len(found)} ways to put one in wrong; nothing dies, but for what is excused")
    print("Verdict:", "pass" if not failed else f"FAIL, {failed}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
