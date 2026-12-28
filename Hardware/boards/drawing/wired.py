"""Draws a board's schematic for reading: the parts of one circuit wired to each other, a name only where a signal leaves or where the board needs it.

The parts come out of the schematic that is kept: symbol, value, order number and link to the board stay, only place and wires are new. So a
redrawing cannot change a part, and `same.py` shows that it changed no net. Measures are in steps of 2.54 mm, the distance of two pins; A3 is 165 x 117 of them.

    old = Kept("board.kicad_sch")
    p = Page(old, "T board", 1)
    u = p.part("U3", 84, 24)                 a chip by its middle; u["1"] is where pin 1 ends
    a, b = p.v("R9", 70, 20)                 a part with two pins, standing: its upper end here, the lower 3 below. top="2" turns it over
    a, b = p.h("R1", 68, 26)                 lying: its left end here, the right one 3 further
    p.w(u["1"], (70, 24), b)                 a wire over these points; between two that are not in line it goes across first, then up or down
    p.gnd(x, y), p.up("+5V", x, y)           supply symbols; to="left" or "right" lays them down
    p.name("CAN_TX", x, y, "left")           a name on a wire, level, reading away to that side
Dots are set where three ends meet. `Page.odd()` lists what is hard to read: words over words or parts or wires, wires through parts, wires over one another."""
import math, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sch import Q, dump, kids, parse
S = 2.54
f = lambda v: f"{round(v, 4):g}"
wide = lambda t: sum(.8 if c.islower() or c == " " else .95 for c in t)      # of KiCad's letters, against their height
FONT = ["font", ["size", "1.27", "1.27"]]

class Kept:
    def __init__(s, *files):
        s.parts, s.symbols, s.root, s.project = {}, {}, None, Path(files[0]).stem.removesuffix("-kept")
        for file in files:
            t = parse(Path(file).read_text(encoding="utf-8")); s.root = s.root or str(kids(t, "uuid")[0][1])
            for k in kids(kids(t, "lib_symbols")[0], "symbol"): s.symbols[str(k[1])] = k
            for k in kids(t, "symbol"):
                ref = next(str(p[2]) for p in kids(k, "property") if p[1] == "Reference")
                if not ref.startswith("#"): s.parts[ref] = k
        s.ours = {}                                             # our own supply symbols, each good for one page
        for k in kids(parse((Path(__file__).parents[1] / "lib/openmecharm.kicad_sym").read_text(encoding="utf-8")), "symbol"):
            if kids(k, "power"): s.ours[str(k[1])] = lib = f"openmecharm:{k[1]}"; s.symbols[lib] = [k[0], Q(lib), *k[2:]]
    def pins(s, lib):
        return {str(kids(p, "number")[0][1]): (float(kids(p, "at")[0][1]), float(kids(p, "at")[0][2])) for sub in kids(s.symbols[lib], "symbol") for p in kids(sub, "pin")}
    def body(s, lib):
        xs, ys = [], []
        for sub in kids(s.symbols[lib], "symbol"):
            for g in sub:
                if not isinstance(g, list): continue
                if g[0] == "rectangle": pts = [kids(g, "start")[0], kids(g, "end")[0]]
                elif g[0] == "polyline": pts = kids(kids(g, "pts")[0], "xy")
                elif g[0] == "circle": c, r = kids(g, "center")[0], float(kids(g, "radius")[0][1]); pts = [["", float(c[1]) - r, float(c[2]) - r], ["", float(c[1]) + r, float(c[2]) + r]]
                else: continue
                xs += [float(q[1]) for q in pts]; ys += [float(q[2]) for q in pts]
        return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

class Page:
    def __init__(s, old, title, number, sheet=None, date="2026-12-26", paper="A3"):
        s.old, s.title, s.number, s.sheet, s.date, s.paper = old, title, number, sheet, date, paper
        s.items, s.lines, s.ends, s.dots, s.used, s.count, s.put_, s.words, s.bodies, s.power, s.blocks = [], [], [], [], {}, 0, [], [], [], 0, []
        s.id = old.root if number == 1 else s.uid("page")
        s.path = f"/{old.root}" + (f"/{sheet}" if sheet else "")
    def uid(s, *what):                                          # the same drawing gives the same file
        s.count += 1; return str(uuid.uuid5(uuid.NAMESPACE_URL, f"openmecharm/{s.old.project}/{s.number}/{s.count}/{what}"))
    # ---- parts
    def _turn(s, px, py, rot, mirror):
        a = math.radians(rot); x, y = px * math.cos(a) - py * math.sin(a), -(px * math.sin(a) + py * math.cos(a))
        return (-x if mirror == "y" else x, -y if mirror == "x" else y)
    def _place(s, lib, x, y, rot, mirror, ref, value, words, item, hide=()):
        pins = {n: (round(x + dx / S, 3), round(y + dy / S, 3)) for n, (px, py) in s.old.pins(lib).items() for dx, dy in [s._turn(px, py, rot, mirror)]}
        b = s.old.body(lib); c = [s._turn(q, r, rot, mirror) for q in b[::2] for r in b[1::2]]
        box = [x + min(q[0] for q in c) / S, y + min(q[1] for q in c) / S, x + max(q[0] for q in c) / S, y + max(q[1] for q in c) / S]
        s.bodies.append((ref, box)); s.used[lib] = s.old.symbols[lib]
        for p in kids(item, "property"):
            at, eff = kids(p, "at")[0], kids(p, "effects")[0]; eff[:] = [i for i in eff if not (isinstance(i, list) and i[0] == "justify")]
            if str(p[1]) in words:
                dx, dy, side = words[str(p[1])]; at[1:] = [f((x + dx) * S), f((y + dy) * S), "90" if rot % 180 else "0"]
                turned = rot in (90, 180) or mirror == "y"          # KiCad turns the side round with the part
                if side: eff.append(["justify", {"left": "right", "right": "left"}[side] if turned else side])
                if str(p[1]) not in hide: s.words.append((ref, str(p[2]), *s._word(str(p[2]), x + dx, y + dy, side)))
            else: at[1:] = [f(x * S), f(y * S), "0"]
        s.items.append(item); s.ends += pins.values(); return pins
    @staticmethod
    def _word(t, x, y, side="", size=1.27, bottom=False):
        w, h = max(map(wide, t.split("\n"))) * size / S, size * 1.05 / S + (t.count("\n")) * size * 1.62 / S
        x0 = x if side == "left" else x - w if side == "right" else x - w / 2
        return x0, y - h if bottom else y - h / 2, x0 + w, y if bottom else y + h / 2
    def part(s, ref, x, y, rot=0, mirror=None, name=None, value=None):
        """A part by its middle. name and value: where its number and its value stand from there, and "left" if they begin there."""
        k = parse(dump(s.old.parts[ref])); lib = str(kids(k, "lib_id")[0][1])
        kids(k, "at")[0][1:] = [f(x * S), f(y * S), str(rot)]
        k[:] = [i for i in k if not (isinstance(i, list) and i[0] == "mirror")]
        if mirror: k.insert(3, ["mirror", mirror])
        kids(k, "instances")[0][1:] = [["project", Q(s.old.project), ["path", Q(s.path), ["reference", Q(ref)], ["unit", "1"]]]]
        s.put_.append(ref)
        return s._place(lib, x, y, rot, mirror, ref, str(next(p[2] for p in kids(k, "property") if p[1] == "Value")), {"Reference": name or (0, -2, ""), "Value": value or (0, -1, "")}, k)
    def _two(s, ref, x, y, first, wants, words):
        lib = str(kids(s.old.parts[ref], "lib_id")[0][1]); p = s.old.pins(lib); other = next(n for n in p if n != first)
        for rot in (0, 90, 180, 270):
            a, b = s._turn(*p[first], rot, None), s._turn(*p[other], rot, None)
            if round((b[0] - a[0]) / S, 2) == wants[0] and round((b[1] - a[1]) / S, 2) == wants[1]: break
        else: raise ValueError(f"{ref} has no such way round")
        q = s.part(ref, x - a[0] / S, y - a[1] / S, rot, None, *words); return q[first], q[other]
    def v(s, ref, x, y, top="1", words=((1, -.5, "left"), (1, .5, "left"))): return s._two(ref, x, y, top, (0, 3), words)
    def h(s, ref, x, y, left="1", words="both"):
        """words: "both" = number above, value below; "above" or "below" = the two lines on that side."""
        b = s.old.body(str(kids(s.old.parts[ref], "lib_id")[0][1])); off = min(b[2] - b[0], b[3] - b[1]) / 2 / S + .5 if b[3] - b[1] > b[2] - b[0] or "C" not in ref[0] else max(b[2] - b[0], b[3] - b[1]) / 2 / S + .5
        off = max(off, 1.05)
        w = {"both": ((0, -off, ""), (0, off, "")), "above": ((0, -off - .8, ""), (0, -off, "")), "below": ((0, off, ""), (0, off + .8, ""))}[words]
        return s._two(ref, x, y, left, (3, 0), w)
    def _power(s, net, x, y, rot, dx, dy):
        lib = s.old.ours.get(net, f"power:{net}"); s.power += 1; ref = f"#{'FLG' if net == 'PWR_FLAG' else 'PWR'}{s.number}{s.power:02d}"
        prop = lambda n, v, hide: ["property", Q(n), Q(v), ["at", "0", "0", "0"], *([["hide", "yes"]] if hide else []), ["effects", FONT]]
        k = ["symbol", ["lib_id", Q(lib)], ["at", f(x * S), f(y * S), str(rot)], ["unit", "1"], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"], ["uuid", Q(s.uid(net, x, y))],
             prop("Reference", ref, True), prop("Value", net, False), prop("Footprint", "", True), prop("Datasheet", "", True), prop("Description", "", True), ["pin", Q("1"), ["uuid", Q(s.uid(net, x, y, "pin"))]],
             ["instances", ["project", Q(s.old.project), ["path", Q(s.path), ["reference", Q(ref)], ["unit", "1"]]]]]
        s._place(lib, x, y, rot, None, ref, net, {"Value": (dx, dy, "")}, k)
        if net in s.old.ours: b = s.words[-1]; s.words[-1] = (*b[:2], b[2] - .9, *b[3:])      # KiCad puts a mark before it
    def gnd(s, x, y, to="down", net="GND"):
        far = 1.15 + len(net) * .235 + (net in s.old.ours); s._power(net, x, y, {"down": 0, "right": 90, "left": 270}[to], *{"down": (0, 1.6), "right": (far, 0), "left": (-far, 0)}[to])
    def up(s, net, x, y, to="up"):
        far = 1.35 + len(net) * .23 + (net in s.old.ours); s._power(net, x, y, {"up": 0, "left": 90, "right": 270}[to], *{"up": (0, -1.5), "left": (-far, 0), "right": (far, 0)}[to])
    def flag(s, x, y): s._power("PWR_FLAG", x, y, 0, 0, -1.5)
    # ---- wires and words
    def w(s, *points, kind="wire"):
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            for a, b in ([((x1, y1), (x2, y2))] if x1 == x2 or y1 == y2 else [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2))]):
                if a != b: s.lines.append((kind, a, b))
    def name(s, net, x, y, side="right"):
        """side: which way it reads from the point on the wire."""
        s.words.append(("name", net, *s._word(net, x, y - .1, {"right": "left", "left": "right"}[side], bottom=True))); s.ends.append(None)
        s.items.append(["label", Q(net), ["at", f(x * S), f(y * S), "0" if side == "right" else "180"], ["effects", FONT, ["justify", "left" if side == "right" else "right", "bottom"]], ["uuid", Q(s.uid(net, x, y))]])
    def out(s, net, x, y, side="right", shape="output"):
        s.words.append(("name", net, *s._word("  " + net, x, y, {"right": "left", "left": "right"}[side])))
        s.items.append(["hierarchical_label", Q(net), ["shape", shape], ["at", f(x * S), f(y * S), "0" if side == "right" else "180"], ["effects", FONT, ["justify", "left" if side == "right" else "right"]], ["uuid", Q(s.uid(net, x, y))]])
    def nc(s, *points):
        for x, y in points: s.items.append(["no_connect", ["at", f(x * S), f(y * S)], ["uuid", Q(s.uid("nc", x, y))]])
    def say(s, t, x, y, size=1.4, bold=False):
        s.words.append(("text", t, x, y, x + max(map(wide, t.split("\n"))) * size / S, y + (size * 1.05 + t.count("\n") * size * 1.62) / S))
        s.items.append(["text", Q(t.replace("\n", "\\n").replace('"', '\\"')), ["exclude_from_sim", "no"], ["at", f(x * S), f(y * S), "0"], ["effects", ["font", ["size", f(size), f(size)], *([["bold", "yes"]] if bold else [])], ["justify", "left", "top"]], ["uuid", Q(s.uid(t, x, y))]])
    def block(s, title, x1, y1, x2, y2, why=""):
        s.items.append(["rectangle", ["start", f(x1 * S), f(y1 * S)], ["end", f(x2 * S), f(y2 * S)], ["stroke", ["width", "0.2"], ["type", "dash"]], ["fill", ["type", "none"]], ["uuid", Q(s.uid(title))]])
        s.blocks.append((x1, y1, x2, y2)); s.say(title, x1 + .8, y1 + .8, 3, True)
        if why: s.say(why, x1 + .8, y1 + 2.7, 1.5)
    def line(s, *points, color="0 0 255", width=.2, kind="dash"):
        s.items.append(["polyline", ["pts", *[["xy", f(x * S), f(y * S)] for x, y in points]], ["stroke", ["width", str(width)], ["type", kind], ["color", *color.split(), "1"]], ["fill", ["type", "none"]], ["uuid", Q(s.uid("line", points))]])
    def arrow(s, x1, x2, y, color="0 140 60"):
        """The way a current takes: a thick arrow along a wire, from x1 to x2."""
        d = 1 if x2 > x1 else -1; s.line((x1, y), (x2, y), color=color, width=.5, kind="solid"); s.line((x2 - d, y - .5), (x2, y), (x2 - d, y + .5), color=color, width=.5, kind="solid")
    def sheet_box(s, name, file, x, y, wide, high, pins, box, page=2):
        """Another page as a box: pins = (net, y, shape), all on its right side."""
        prop = lambda n, v, dy, side: ["property", Q(n), Q(v), ["at", f(x * S), f((y + dy) * S), "0"], ["effects", FONT, ["justify", "left", side]]]
        s.items.append(["sheet", ["at", f(x * S), f(y * S)], ["size", f(wide * S), f(high * S)], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"], ["stroke", ["width", "0.15"], ["type", "solid"]], ["fill", ["color", "0", "0", "0", "0"]], ["uuid", Q(box)],
            prop("Sheetname", name, -.3, "bottom"), prop("Sheetfile", file, high + .3, "top"),
            *[["pin", Q(n), shape, ["at", f((x + wide) * S), f((y + dy) * S), "0"], ["uuid", Q(s.uid(n, box))], ["effects", FONT, ["justify", "right"]]] for n, dy, shape in pins],
            ["instances", ["project", Q(s.old.project), ["path", Q(s.path), ["page", Q(str(page))]]]]])
        s.bodies.append((name, [x, y, x + wide, y + high])); s.ends += [(x + wide, y + dy) for _, dy, _ in pins]; return [(x + wide, y + dy) for _, dy, _ in pins]
    # ---- the end
    def _split(s):
        """Wires cut where another one ends on them, or a pin does; a dot where three ends meet."""
        on = lambda p, a, b: min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]) and (a[0] == b[0] == p[0] or a[1] == b[1] == p[1])
        pins = [p for p in s.ends if p]; stops = {q for k, a, b in s.lines if k == "wire" for q in (a, b)} | set(pins); cut = []
        for k, a, b in s.lines:
            if k != "wire": cut.append((k, a, b)); continue
            along = sorted({p for p in stops if on(p, a, b)}); cut += [(k, p, q) for p, q in zip(along, along[1:])]
        cut = list(dict.fromkeys(cut)); n = {}
        for k, a, b in cut:
            if k == "wire": n[a] = n.get(a, 0) + 1; n[b] = n.get(b, 0) + 1
        for p in pins: n[p] = n.get(p, 0) + 1
        return cut, [p for p, c in n.items() if c > 2]
    def odd(s):
        lines, _ = s._split(); out = []
        hit = lambda a, b, m=0.0: a[0] < b[2] - m and b[0] < a[2] - m and a[1] < b[3] - m and b[1] < a[3] - m
        for i, a in enumerate(s.words):
            out += [f"'{a[1]}' over '{b[1]}'" for b in s.words[i + 1:] if hit(a[2:], b[2:], .05)] + [f"'{a[1]}' over the body of {r}" for r, b in s.bodies if hit(a[2:], b, .05)]
            out += [f"'{a[1]}' over a wire at {p} {q}" for k, p, q in lines if hit(a[2:], (min(p[0], q[0]) - .01, min(p[1], q[1]) - .01, max(p[0], q[0]) + .01, max(p[1], q[1]) + .01), .02)]
        inside = lambda b: any(b[0] > k[0] + .2 and b[1] > k[1] + .2 and b[2] < k[2] - .2 and b[3] < k[3] - .2 for k in s.blocks)
        out += [f"'{t}' leaves its frame" for _, t, *b in s.words if not inside(b)] + [f"{r} leaves its frame" for r, b in s.bodies if not inside(b)]
        for r, b in s.bodies:
            out += [f"a wire through {r}: {p} {q}" for k, p, q in lines if hit(b, (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]) + .001, max(p[1], q[1]) + .001), .1)]
        for i, (r, a) in enumerate(s.bodies): out += [f"{r} over {t}" for t, b in s.bodies[i + 1:] if hit(a, b, .02)]
        ends = [p for p in s.ends if p]; stops = {q for _, a, b in lines for q in (a, b)}
        out += [f"a wire ends in the air at {p}" for p in stops if sum(p in (a, b) for k, a, b in lines if k == "wire") == 1 and p not in ends and not any(i[0] in ("label", "hierarchical_label") and kids(i, "at")[0][1:3] == [f(p[0] * S), f(p[1] * S)] for i in s.items)]
        return out
    def save(s, path):
        lines, dots = s._split()
        wires = [[k, ["pts", ["xy", f(a[0] * S), f(a[1] * S)], ["xy", f(b[0] * S), f(b[1] * S)]], ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Q(s.uid(k, a, b))]] for k, a, b in lines]
        marks = [["junction", ["at", f(x * S), f(y * S)], ["diameter", "0"], ["color", "0", "0", "0", "0"], ["uuid", Q(s.uid("dot", x, y))]] for x, y in dots]
        body = ["kicad_sch", ["version", "20250114"], ["generator", Q("eeschema")], ["generator_version", Q("9.0")], ["uuid", Q(s.id)], ["paper", Q(s.paper)], ["title_block", ["title", Q(s.title)], ["date", Q(s.date)], ["company", Q("OpenMechArm")]],
                ["lib_symbols", *[s.used[k] for k in sorted(s.used)]], *marks, *wires, *s.items, *([["sheet_instances", ["path", Q("/"), ["page", Q("1")]]]] if s.number == 1 else []), ["embedded_fonts", "no"]]
        Path(path).write_text(dump(body) + "\n", encoding="utf-8", newline="\n")
