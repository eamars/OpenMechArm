"""Lays every cable of the arm that has a drawn way, as it lies: each wire a rope that keeps clear of the parts and of the others, bends no tighter than its kind may, lies in the
strand and in its holds, and is as long as it is cut. What it finds goes into laid.json, from which arm/wiring.py takes the lengths to cut and draw.py the solids.

    lay.py          begins from what is laid. Where something is wrong, the wires near that place are moved, and one that does not come right that way, or has another way, is laid in again.
                    All others stay as they lie. Five to ten minutes
    lay.py anew     all of them from nothing. Not to be counted on: README.md. The first goes on to this when it cannot put right what is laid
"""
from __future__ import annotations
import hashlib, json, math, os, re, sys, time, tomllib
from concurrent.futures import as_completed
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import numpy as np
REPO = next(p for p in Path(__file__).resolve().parents if (p / "arm" / "cables.toml").exists())
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm")]
import cables, harness as H, holds, solids, wiring  # noqa: E402
from workers import enough, side_by_side  # noqa: E402
from holds import sampled, unit  # noqa: E402
HERE, FIELD = Path(__file__).resolve().parent, REPO / "out" / "electronics" / "cables" / "field.npz"
STEP = 1.5                              # mm between two points of a rope
GRID, FAR = 1.0, 6.0                    # mm: the field's grid, and how far from a part it still tells
ROUND = 16.0                            # mm round each drawn way in which the field is made
PLUG = {"GH": 8.0, "SH": 6.0, "Mini-Fit": 14.0, "M3": 10.0, "M4": 12.0, "hole": 2.0, "joint": 3.5}      # mm that a wire goes straight out of it
LUGS = {"earth lug, shoulder bracket": ((-.5, 0, .87), (0, 1.7, 0))}       # turned on its screw so that its wires clear what stands beside it, here the foot of the T board's carrier: which way they leave, and how far off the lug's middle its sleeve holds them
TURNED = math.radians(15)               # that a lug may be turned on its screw
CAMERA = 3.5                            # mm: a camera's own USB cable (assumed, its maker gives none)
KINDS, BENDS, LINES = wiring.load()["kind"], {n: (b["asks"], b["least"]) for n, b in wiring.load()["bend"].items()}, {w["name"]: w for w in wiring.load()["line"]}
SHAPES = H.outlines()
WIRES = {n: s for n, s in SHAPES.items() if solids.bought_items.is_wire(n)}
_SPARE = tomllib.loads((HERE / "spare.toml").read_text(encoding="utf-8")); BOWS, NEVER = _SPARE.get("bows", {}), _SPARE.get("never", {})      # {cable: [dict(of, mm, at, out, legs)]}; the ends that must not get one
SWITCH = "lock ring's switch"
SET = 1.5                                # mm by which the lock switch may be moved as it is set: its two wires have that much more, and no more
LEGS = {f"legs.{k + 1}": SHAPES["lock switch"]["legs"][leg] for k, leg in enumerate(next(s for s in cables.load()["socket"] if s["name"] == "lock switch")["labels"])}


# ---------------------------------------------------------------- the ends
@lru_cache
def footprints(board):
    """Each socket of a board: (its kind, the way its wires leave it, None for a lug or a hole; {pin: how far it is off the middle}, or for a lug how far the next one stands)."""
    name, _, r = SHAPES[board]["board"][:3]; r = np.array(r); out, at = {}, {}
    text = (REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    for full, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', text, re.S):
        ref = re.search(r'"Reference" "([^"]*)"', body)[1]
        if not re.fullmatch(r"J\d+", ref): continue
        x, y, *a = [float(v) for v in re.search(r"\n\t\t\(at ([-\d. ]+)\)", body)[1].split()]; a = math.radians(a[0] if a else 0)
        turn = lambda u, v: r @ np.array([u * math.cos(a) + v * math.sin(a), -(-u * math.sin(a) + v * math.cos(a)), 0.0])
        pins = {}
        for num, u, v in re.findall(r'\(pad "(\d+)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)', body): pins.setdefault(num, turn(float(u), float(v)))
        kind = "GH" if "JST_GH" in full else "SH" if "JST_SH" in full else "Mini-Fit" if "Mini-Fit" in full else full[-2:] if "Terminal_M" in full else "hole"
        out[ref] = [kind, turn(0, 1.0) if kind in ("GH", "SH") else turn(0, -1.0) if kind == "Mini-Fit" else None, pins]; at[ref] = r @ np.array([x, -y, 0.0])
    normal = r @ np.array([0, 0, 1.0])
    for ref, row in out.items():
        if row[0] in ("M3", "M4"):      # a lug leaves square to the row its terminal stands in
            # and towards the edge
            near = min((q for o, q in at.items() if o != ref and out[o][0] == row[0]), key=lambda q: np.linalg.norm(q - at[ref]))
            row[1] = np.cross(normal, unit(near - at[ref]))
            row[1] = row[1] * math.copysign(1, row[1] @ (at[ref] - np.mean(list(at.values()), axis=0))); row[2] = float(np.linalg.norm(near - at[ref]))
        if row[0] == "hole": row[1] = normal
        if row[0] in ("GH", "SH", "Mini-Fit"):
            # its two rows of pins: one over the other
            long = unit(np.cross(normal, row[1])); mid = np.mean([v @ row[1] for v in row[2].values()])
            two = row[0] == "Mini-Fit"
            row[2] = {k: long * (v @ long) + (normal * math.copysign(2.1, mid - v @ row[1]) if two else normal * -.9 if row[0] == "SH" else 0) for k, v in row[2].items()}         # an SH plug is lower than the others
    return out


def leaves(cable, end, places, mine, towards, thick):
    """Where a wire begins at this end and which way: (point, direction, how long straight), or None where nothing is drawn."""
    place = places[0]
    if end == SWITCH: return LEGS[mine[0]], SHAPES["lock switch"]["legs_look"], 1.0, False
    at = H.spot(end, place)
    if at is None: return None
    at, own = at[0], H.owner(end)
    if re.fullmatch(r"J\d", end):
        plug = min((s for n, s in SHAPES.items() if n.startswith(f"{end} plug") and s["kind"] == "box"), key=lambda s: np.linalg.norm(np.array(s["at"]) - at))
        size = np.array(plug["size"], float); axes, out = np.array(plug["axes"]), np.array(plug["out"], float)
        long = axes[:, int(np.argmax(size[:2]))]; many = {"power": 2, "CAN": 3, "safety": 4}[place.split()[0]]; pitch = 5.0 if many == 2 else 1.25
        off = np.mean([int(m.split(".")[1]) for m in mine]) - (many + 1) / 2
        return np.array(plug["at"]) + out * size[2] / 2 + long * off * pitch, out, PLUG["joint"], False
    if own in SHAPES and SHAPES[own].get("board") and re.fullmatch(r"J\d+", place):
        kind, way, pins = footprints(own)[place]
        tip = min((q for s in WIRES.values() for q in (s["points"][0], s["points"][-1])), key=lambda q: np.linalg.norm(q - at))
        if kind in ("M3", "M4") and np.linalg.norm(tip - at) < 9 and way @ (towards - at) < 0: way = -way         # a wire that is drawn from this very lug says which way it leaves
        if kind in ("M3", "M4") and pins >= 10:     # with room beside it, it is turned a little on its screw to where its wire goes
            normal = np.array(SHAPES[own]["axes"])[:, int(np.argmin(SHAPES[own]["size"]))]; aside = np.cross(normal, way); to = towards - at - way * PLUG[kind]
            a = np.clip(math.atan2(to @ aside, max(to @ way, 1e-6)), -TURNED, TURNED); way = way * math.cos(a) + aside * math.sin(a)
        if kind == "hole":              # soldered from the side its wire comes from: it lies flat on the board there, and only its bare end turns into the hole
            face = at - way * 4.0; side = 1.0 if way @ (towards - face) > 0 else -1.0; flat = towards - at
            flat = flat - (flat @ way) * way; far = np.linalg.norm(flat); return face + way * (.8 + side * (.9 + thick / 2)), flat / far, min(PLUG[kind], far / 4), False
        off = np.mean([pins.get(m.split(".")[-1], np.zeros(3)) if "." in m else np.zeros(3) for m in mine], axis=0) if kind in ("GH", "SH", "Mini-Fit") else 0
        twins = [n for n, c in H.harness().items() if H.route(n) and any(c["ends"][k] == end and [w[k] for w in c["wires"]] == mine for k in (0, 1))]
        if len(twins) > 1: off = off + unit(pins["1"] - pins["2"]) * (twins.index(cable) - (len(twins) - 1) / 2) * thick * 1.05        # two wires in each contact: the two cables leave side by side
        return at + off, way, PLUG[kind], kind in ("M3", "M4")
    if end in LUGS: way, off = unit(np.array(LUGS[end][0])), np.array(LUGS[end][1]); return at + off + way * 3, way, 6.0, True
    if end.startswith("earth lug"): return at + unit(towards - at) * 3, unit(towards - at), 0.0, True      # it can be turned on its screw to where its wire goes
    return None                         # a camera or its plug, or what stands outside: where the drawn way begins


# ---------------------------------------------------------------- the ropes
def ways(n):
    """A cable's way as the manual has it, on to where its wires end at a camera; and the lock switch's two wires, which the manual does not draw."""
    c = H.harness()[n]
    if c["ends"][1] == SWITCH: return [[(H.spot(c["ends"][0], hole)[0], "J6", False), (LEGS[leg], "J6", False)] for hole, leg in c["wires"]]
    run = H.order._order().get("runs", {}).get(n)
    if isinstance(run, str) and "own wires" in c.get("is", "") and all(e in SHAPES for e in c["ends"]):        # a bought thing's own wires to a plug close by: the whole of what is drawn for them
        s = WIRES[run]; return [[(np.array(p, float), s["on"], False) for p in (SHAPES[c["ends"][0]]["at"], *s["points"], SHAPES[c["ends"][1]]["at"])]]
    if bought(c) and "camera" not in n: s = WIRES[run]; return [[(np.array(p, float), s["on"], False) for p in (*s["points"], SHAPES[c["ends"][1]]["at"])]]         # to a plug on a module, which has no place of its own in the board's drawing
    return [to_the_camera([(np.array(p, float), on, many) for p, on, many in w], n, c["ends"][1]) for w in H.route(n)]


def bought(c):
    """Whether this cable is bought whole, in one jacket."""
    return c.get("is", "").startswith(("the camera's own cable", "USB A to USB C"))


def to_the_camera(way, n, end):
    """A camera's cable goes on to the plug, where the wire that is drawn there ends. The manual's way leaves that wire at the camera's mount, for the camera's middle."""
    if "camera" not in end or end.startswith("plug"): return way
    if "trigger" in n and end.startswith("shoulder"):
        # soldered into its board, as at the base camera, on a head of the same kind: round the plate's side to the hole, before the drawn wire goes over the top to the plug
        here, there = (SHAPES[k] for k in (end, "base camera, open side")); turn = np.array(here["axes"]) @ np.array(there["axes"]).T
        hole, beside = (np.array(here["at"]) + turn @ (np.array(q) - there["at"]) for q in WIRES["wires, trigger of the base camera, open side"]["points"][:2])
        up = -np.array(here["axes"])[:, 1]; k = next(i for i, (p, *_) in enumerate(way) if (p - hole) @ up > 0 and np.linalg.norm(p - hole) < 60)
        return [*way[:k], (beside, way[-1][1], False), (hole, way[-1][1], False), way[-1]]
    last, middle, tips = way[-2][0], way[-1][0], []
    for w in WIRES.values():
        points = np.array(w["points"], float); a, e = points[:-1], np.diff(points, axis=0)
        on = a + np.clip(((last - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1)[:, None] * e
        if np.linalg.norm(on - last, axis=1).min() < 2: tips += [points[0], points[-1]]
    tip = min(tips, key=lambda q: np.linalg.norm(q - middle))
    return way if np.linalg.norm(tip - last) < 2 else [*way[:-1], (tip, way[-1][1], False), way[-1]]


@lru_cache
def ropes():
    """Every rope: thick wires each by itself, a pair or four of thin ones as one, as they are twisted."""
    out = []
    for n, c in H.harness().items():
        if not (lie := ways(n)): continue
        line = LINES.get(c.get("line")); line = line if line and "kind" in line else None; count = line.get("count", 1) if line else len(c["wires"])
        own = "lead" in n or bought(c)
        kinds = ["USB"] if own else [line["kind"]] * count if line else ["18 AWG soft"] * 4 + ["28 AWG Teflon"] if n.startswith("24 V, from") else ["28 AWG Teflon" if any(k in c.get("is", "") for k in ("28 AWG Teflon", "JST SH", "own wires")) else "16 AWG soft"] * count
        where = [tuple(re.sub(r"\.\d+$", "", e) for e in w) for w in c["wires"]]; parts = list(dict.fromkeys(where))      # wires that part go each its own way: to two lugs, or a sensor and a fan out of one plug
        for i, way in enumerate(lie):
            mine = [k for k, w in enumerate(where) if w == parts[i]] if len(parts) == len(lie) and len(kinds) == len(where) else range(i, len(kinds), len(lie))
            of = [kinds[k] for k in mine]; wires = [c["wires"][k] for k in mine] if len(lie) > 1 else c["wires"]
            thick = [k for k in of if k != "USB" and KINDS[k]["outside"] > 1.5]; thin = [k for k in of if k not in thick]
            sets = [(KINDS[k]["outside"], KINDS[k]["outside"], KINDS[k]["skin"], wires[j * len(wires) // len(of):(j + 1) * len(wires) // len(of)] or wires) for j, k in enumerate(thick)]
            if own: sets.append((CAMERA, CAMERA, "USB", c["wires"]))
            elif thin: d = KINDS[thin[0]]["outside"]; sets.append((d * (1 if len(thin) == 1 else math.sqrt(len(thin) / .75)), d, KINDS[thin[0]]["skin"], wires[len(thick):] or wires))
            for d, wire, skin, mine in sets: out.append(dict(cable=n, d=d, wire=wire, skin=skin, turns=line.get("turns", 0) if line else 0, wires=mine, way=[(np.array(p, float), on, many) for p, on, many in way], ends=c["ends"]))
    for k, s in enumerate(out): s["i"], s["n"], s["more"] = k, sum(q["cable"] == s["cable"] for q in out[:k]), 5.0 if SWITCH not in s["ends"] else SET
    rows = holds.in_rows({(s["cable"], s["n"]): s["d"] for s in out})
    for s in out: s["row"] = rows.get((s["cable"], s["n"]), {}); begin(s)
    return out


def bowed(P, bow):
    """The way with a bow in it: near `at` it goes out, `out`, and comes back, and is `mm` longer for it."""
    P = np.array(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at, w = np.array(bow["at"], float), bow.get("legs", 10.0) / 2; fine = np.arange(0, u[-1], .25)
    on = lambda s: np.column_stack([np.interp(s, u, q) for q in P.T]); c = float(np.clip(fine[np.linalg.norm(on(fine) - at, axis=1).argmin()], w + .1, u[-1] - w - .1))
    a, b = on(np.array([c - w, c + w])); h = unit(np.array(bow["out"], float)) * bow["mm"] / 2
    return [*P[u < c - w - .5], a, a + h, b + h, b, *P[u > c + w + .5]]


def bowed_all(P, bows):
    for b in bows: P = bowed(P, b)
    return P


def begin(s):
    """The corners from pin to pin, and at each end how long the wire is held straight."""
    links = [on for _, on, _ in s["way"]]; P = holds.beside(holds.led([p for p, *_ in s["way"]], links, s["cable"], s["row"]), links); s["held"], s["lug"] = [0.0, 0.0], [False, False]
    for side in (0, 1):
        line = P if side == 0 else P[::-1]; on = next((q for q in line[1:] if np.linalg.norm(q - line[0]) > 12), line[-1])
        mine = [w[side] for w in s["wires"]]; got = leaves(s["cable"], s["ends"][side], [re.sub(r"\.\d+$", "", m) for m in mine], mine, on, s["d"])
        if got:
            at, way, long, s["lug"][side] = got; new = [at, at + way * long] if long else [at]
            if long > 2 and way @ unit(on - new[-1]) < .5: new.append(at + way * (long + 2.6 * s["wire"]))      # it goes on a little before it turns round
            s["held"][side] = long
            P = new + P[1:] if side == 0 else P[:-1] + new[::-1]
        elif (bead := H.data("cables")["thing"].get(s["ends"][side], {}).get("at", {}).get(re.sub(r"\.\d+$", "", mine[0]))) and max(SHAPES[bead]["size"]) < 5:       # a sensor's bead: up to its side
            Q = P if side == 0 else P[::-1]; far = [q for q in Q[1:] if np.linalg.norm(q - Q[0]) > 4]; Q = [Q[0] + unit(on - Q[0]) * (max(SHAPES[bead]["size"]) / 2 + .8), *far]; P = Q if side == 0 else Q[::-1]; s["held"][side] = 1.0
        elif H.spot(s["ends"][side], re.sub(r"\.\d+$", "", mine[0])) is not None: P = P[1:] if side == 0 else P[:-1]; s["held"][side] = 8.0 if s["skin"] == "USB" else 2.0; q = P[0] if side == 0 else P[-1]; o = P[1] if side == 0 else P[-2]; aside = unit(np.cross(o - q, [.3, .5, .8])) * (.8 if "5 V" in s["cable"] else -.8 if "USB" in s["cable"] and s["skin"] != "USB" else 0); P = [p + aside if p is q else p for p in P]      # a camera: from where its wire is drawn. The last of its own thick cable is the plug
        else: s["held"][side] = -1.0    # it goes on outside the picture
    for side in (0, 1):                 # the drawn bundle often ends past its sockets: what doubles back there is left out
        if s["held"][side] <= 2: continue
        Q = P if side == 0 else P[::-1]
        while len(Q) > 4 and np.linalg.norm(Q[2] - Q[1]) < 30 and unit(Q[2] - Q[3]) @ unit(Q[1] - Q[2]) < -.1: del Q[2]
        P = Q if side == 0 else Q[::-1]
    s["bows"], s["bare"] = [b for b in BOWS.get(s["cable"], []) if b.get("of", 0) == s["n"]], np.array(P)
    P = bowed_all(P, s["bows"]); s["ties"] = holds.ties(P, links, s["cable"], s["row"]); s["corners"] = np.array(P); s["drawn"] = s["corners"].round(1).tolist(); s["cut"] = H.harness()[s["cable"]]["mm"]
    s["plugs"] = plug_ties(s)
    q = sampled(s["bare"], .5); s["first"] = [None, None]          # from each end, the tie that it comes to first: (its place, how far along the drawn way)
    for grip in ([near, far][k] for _, _, k, near, far in s["ties"]):
        i = int(np.linalg.norm(q - grip, axis=1).argmin()) * .5
        for side, along in ((0, i), (1, len(q) * .5 - i)):
            if along > 8 and (s["first"][side] is None or along < s["first"][side][1]): s["first"][side] = (grip, along)


def plug_ties(s):
    """[(which end, the tie's name, its outline)]: a joint's power plug has no latch, so a tie close behind it takes the wires' pull. The tie's name says for which of the joint's plugs it is."""
    out = []
    for side, end in enumerate(s["ends"]):
        if not re.fullmatch(r"J\d", end) or not (socket := re.match(r"power (\d)", s["wires"][0][side])): continue
        out += [(side, tie, SHAPES[tie]) for tie in (f"cable tie, {end}'s plug", f"cable tie, {end}'s two plugs", *([f"cable tie, {end}'s first plug"] if socket[1] == "1" else [])) if tie in SHAPES]
    return out


def beside(box, y):
    """mm from each point to an outline."""
    return np.linalg.norm(np.maximum(np.abs((y - np.array(box["at"])) @ np.array(box["axes"])) - np.array(box["size"]) / 2, 0), axis=1)


def untied(s, y, u):
    """The ties close behind its plugs that a wire does not pass: [(tie, mm beside it, mm of wire from the plug to there, where)]"""
    out = []
    for side, tie, box in s["plugs"]:
        far = u[-1] - u if side else u; d = np.where(far < PLUG_TIE, beside(box, y), 1e3); k = int(d.argmin())
        if d[k] > TIED: out.append((tie, float(d[k]), float(far[k]), y[k].tolist()))
    return out


def reaches(s, side, y, u):
    """mm of a laid wire, its line and how far along that is, from this end to its first tie; its whole length where it is tied down nowhere."""
    if s["first"][side] is None: return float(u[-1])
    grip, along = s["first"][side]; f = u[-1] - u if side else u
    return float(f[(np.linalg.norm(y - grip, axis=1) + .1 * np.abs(f - along)).argmin()])


def spared(s, y, u):
    """[(its bow, mm by which the wire is longer there than when it was laid without it)]. Two bows of a wire that is tied down nowhere share what it is longer."""
    mine = [b for b in s["bows"] if "was" in b]
    return [(b, (reaches(s, k, y, u) - b["was"]) * (b["mm"] / sum(q["mm"] for q in mine) if s["first"][k] is None else 1)) for b in mine for k in [s["ends"].index(b["end"])]]


def drawn_way(points):
    """For each point the drawn wire it lies on: its line there (a, b), its half width across (inf: round) and across which way it is flat; nan where it goes through the air."""
    A, B, W, X, Z, T = [], [], [], [], [], []
    for s in WIRES.values():
        for a, b in zip(s["points"], s["points"][1:]):
            A.append(a); B.append(b); T.append(s["size"][2] / 2 if s["kind"] == "strip" else 0.0)
            W.append(s["size"][1] / 2 if s["kind"] == "strip" else np.inf)
            X.append(np.array(s["axes"])[:, 1] if s["kind"] == "strip" else np.zeros(3))
            Z.append(np.array(s["axes"])[:, 2] if s["kind"] == "strip" else np.zeros(3))
    A, B = np.array(A), np.array(B); v = B - A; t = np.clip(((points[:, None] - A) * v).sum(2) / (v * v).sum(1), 0, 1)
    d = np.linalg.norm(points[:, None] - A - t[..., None] * v, axis=2); k = d.argmin(1); ok = d[np.arange(len(k)), k] < 1.0
    return ok, np.array(W)[k], np.array(X)[k], np.array(Z)[k], np.array(T)[k]


# ---------------------------------------------------------------- the parts, as a field of distances
SKIP = ("cable tie", ", room for", "power box", "filament", "controller", "fixed camera", "emergency", "hold-to-run", "earth lug", "contact block, room", ", ties", ", the other way")          # of the two places kept for a camera's plug only one is used; a light's plugs are in no other cable's way
def things():
    """All that a wire has to keep clear of, whichever tool is on: [(name, solid, how many joints turn it)]."""
    import travel
    link, B = lambda on: 0 if on == "bench" else int(on[1]), solids.bought_items
    out = [(n, s, travel.LINK[n]) for n, s in solids.parts().items()] + [(n, s, k) for n, k, heads in travel.heads() for s in solids.pieces(heads)]
    for k, (n, j) in enumerate(solids.joints().items()):
        shapes = solids.joint_shapes(j); out += [(n, s, k) for s in shapes["body"]] + [(n, s, k + 1) for s in shapes["output"]]
    seen = set()
    for s, pieces in (q for f in B.FITTINGS if "boards" in f for q in solids.bought(f)):
        if s["name"] in WIRES or s["name"] in seen or any(k in s["name"] for k in SKIP) and not s["name"].startswith("light "): continue
        seen.add(s["name"])
        if s.get("board") and "printed" not in s and s["board"][0] in ("t-board", "forearm-board", "control", "contact-block", "converter-board"):
            if s["name"] in ("T board, base", "T board, shoulder", "T board, elbow", "forearm board", "control board", "contact block", "converter board"): out += [(s["name"], q, link(s["on"])) for q in solids.pieces(solids.own_board(s))]
            elif ", legs " in s["name"]: out.append((s["name"], solids.block(s["at"], s["axes"], np.array(s["size"])), link(s["on"])))        # soldered ends behind a board, with room for the solder
            continue
        if "printed" not in s and s["name"].startswith("wire ") and "board" not in s: continue      # a hold that is only a block so far: its channel is not drawn
        if "printed" in s:              # as drawn, with the channels its wires lie in: solids.bought() fills round holes
            _, at, axes = s["board"]
            room = solids.block(s["at"], s["axes"], np.array(s["size"]) + .002) if s["kind"] == "box" else solids.cylinder(*s["ends"], s["d"])
            pieces = solids.pieces(_common(solids.placed(solids._own_board(s["printed"]), np.column_stack([axes, at])), room))
        out += [(s["name"], one, link(s["on"])) for q in pieces for one in solids.pieces(q)]
    skin = tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]
    return out + [(p["name"], one, link(p["on"])) for p in skin for one in solids.pieces(solids.step(solids.CAD / f"{p['step']}.step"))]


def _common(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    return BRepAlgoAPI_Common(a, b).Shape()


def _keys():
    """The grid's points round every drawn way."""
    from scipy.ndimage import binary_dilation
    far = lambda s: any(e.startswith("mast's camera") for e in s["ends"])        # these two leave the arm for the mast: where no other cable goes, only the bench is beside them, and they are not measured
    P, Q = (np.vstack([sampled(s["corners"], 1.0) for s in ropes() if far(s) == off] or [np.zeros((0, 3))]) for off in (False, True)); low = np.floor(P.min(0) - ROUND - 2)
    P = np.vstack([P, Q[((Q > P.min(0) - ROUND) & (Q < P.max(0) + ROUND)).all(1)]]); low = np.floor(np.minimum(low, P.min(0) - 2))
    size = (np.ceil(P.max(0) + ROUND + 2) - low).astype(int) + 1
    coarse = np.zeros(size // 4 + 2, bool); c = ((P - low) // 4).astype(int); coarse[tuple(c.T)] = True; n = int(ROUND // 4)
    g = np.mgrid[-n:n+1, -n:n+1, -n:n+1]; coarse = binary_dilation(coarse, (g ** 2).sum(0) <= n * n + 1)
    return low, size, coarse


@lru_cache
def _once():
    return *_keys(), things()


def _one(job):
    """What the parts with these numbers add to the field."""
    which, of = job; low, size, coarse, all_ = _once(); out = []
    for i, (name, solid, _) in enumerate(all_):
        if i % of != which or _off(solid, low, size): continue
        corners, three = mesh(solid, .08)
        if not len(three): continue
        b = np.array([corners.min(0), corners.max(0)])
        lo, hi = np.maximum(np.floor(b[0] - FAR - low), 0).astype(int), np.minimum(np.ceil(b[1] + FAR - low), size - 1).astype(int)
        if (hi < lo).any(): continue
        g = np.stack(np.meshgrid(*[np.arange(a, z + 1) for a, z in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3); g = g[coarse[tuple((g // 4).T)]]
        if not len(g): continue
        d = np.maximum(distance(corners, three, (g + low).astype(float)), -(b[1] - b[0]).min() / 2); near = d < FAR      # no deeper than it is thick
        out.append((name, g[near].astype(np.int16), d[near].astype(np.float32)))
    return out


def distance(corners, three, x):
    """How far each point of a grid of 1 mm is from a closed surface of triangles, less than nothing inside it; at most FAR. (VTK's own function for it, 9.6.2, crashes now and then.)"""
    from scipy.ndimage import label
    from scipy.spatial import cKDTree
    # a needle of a triangle has no direction
    every = three; a, b, c = (corners[three[:, k]] for k in range(3)); n = np.cross(b - a, c - a); big = np.linalg.norm(n, axis=1)
    keep = big > 1e-3 * np.max([np.linalg.norm(q - p, axis=1) for p, q in ((a, b), (b, c), (c, a))], axis=0)
    three, a, b, c, n = three[keep], a[keep], b[keep], c[keep], n[keep] / big[keep][:, None]
    # which way is out at a corner and along an edge: the faces there, each by its angle
    out = np.zeros_like(corners); edges = {}
    for k in range(3):
        p, q, r = (corners[three[:, (k + m) % 3]] for m in range(3)); u, v = q - p, r - p
        np.add.at(out, three[:, k], n * np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1))[:, None])
    pair = np.sort(np.vstack([three[:, [k, (k + 1) % 3]] for k in range(3)]), axis=1)
    _, same = np.unique(pair, axis=0, return_inverse=True); along = np.zeros((same.max() + 1, 3))
    np.add.at(along, same.ravel(), np.tile(n, (3, 1))); along = along[same.ravel()].reshape(3, -1, 3)
    # points strewn over every triangle, half a mm apart, find the triangles that may be the nearest
    long = np.max([np.linalg.norm(q - p, axis=1) for p, q in ((a, b), (b, c), (c, a))], axis=0)
    parts = np.maximum(1, np.ceil(long / .5)).astype(int); spots, whose = [], []
    for m in np.unique(parts):
        k = np.flatnonzero(parts == m); i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij")
        w = np.column_stack([i[i + j <= m], j[i + j <= m]]) / m
        for k in np.array_split(k, max(1, len(k) * len(w) // 2000000)): spots.append((a[k][:, None] + w[:, :1] * (b - a)[k][:, None] + w[:, 1:] * (c - a)[k][:, None]).reshape(-1, 3)); whose.append(np.repeat(k, len(w)))
    spots, whose = np.vstack(spots), np.concatenate(whose); done = np.full(len(x), FAR)
    tree = cKDTree(spots); far, near = tree.query(x, k=8, distance_upper_bound=FAR + .5)
    hit = np.flatnonzero(np.isfinite(far[:, 0])); best, side = np.full(len(hit), np.inf), np.ones(len(hit))
    for m in range(8):
        ok = np.isfinite(far[hit, m]); h = np.flatnonzero(ok); t = whose[near[hit[h], m]]
        d, s = _to_triangle(x[hit[h]], a[t], b[t], c[t], n[t], along[:, t], out[three[t]]); less = d < best[h] - 1e-7
        best[h[less]], side[h[less]] = d[less], s[less]
    done[hit] = np.minimum(best, FAR); skin = hit[best <= .6]; low = np.abs(side[best <= .6]) < .5
    way = np.where(side[best <= .6] >= 0, 1, -1); way[low] = np.where(_inside(x[skin[low]], corners[every]), -1, 1)
    # two neighbours that are both more than 0.6 mm away are on one side of it: of all that hangs together so, one place is looked at
    rest = np.flatnonzero(done > .6); done[skin] *= way
    if len(rest):
        q = np.round(x[rest] - x[rest].min(0)).astype(int); block = np.zeros(q.max(0) + 1, bool); block[tuple(q.T)] = True
        _, one, piece = np.unique(label(block)[0][tuple(q.T)], return_index=True, return_inverse=True)
        done[rest] *= np.where(_inside(x[rest[one]], corners[every]), -1, 1)[piece.ravel()]
    return done


def _inside(x, t, only=None):
    """Whether points are inside a closed surface: whether its triangles, seen from there, cover the whole sphere."""
    out = np.zeros(len(x), bool); k = np.arange(len(x)) if only is None else np.flatnonzero(only)
    for k in np.array_split(k, len(k) * len(t) // 3000000 + 1):
        a, b, c = (t[None, :, m] - x[k][:, None] for m in range(3)); u, v, w = (np.linalg.norm(q, axis=2) for q in (a, b, c))
        dot = lambda p, q: (p * q).sum(2)
        out[k] = np.arctan2(dot(a, np.cross(b, c)), u * v * w + dot(a, b) * w + dot(b, c) * u + dot(c, a) * v).sum(1) > math.pi
    return out


def _to_triangle(x, a, b, c, n, along, out):
    """From each point to its triangle: how far, and how clearly it is outside (to 1) or inside (to -1), by what of the triangle is nearest: its face, an edge or a corner."""
    v = x - a; high = (v * n).sum(1); corner = (a, b, c); inside = np.ones(len(x), bool); best, way = np.full(len(x), np.inf), np.zeros(len(x))
    for k in range(3):
        p, q = corner[k], corner[(k + 1) % 3]; e = q - p; w = x - p; inside &= (np.cross(n, e) * w).sum(1) >= 0
        t = (w * e).sum(1) / (e * e).sum(1); r = w - np.clip(t, 0, 1)[:, None] * e; d = np.linalg.norm(r, axis=1)
        normal = np.where((t <= 0)[:, None], out[:, k], np.where((t >= 1)[:, None], out[:, (k + 1) % 3], along[k]))
        less = d < best; best = np.where(less, d, best)
        way = np.where(less, (r * normal).sum(1) / np.maximum(d * np.linalg.norm(normal, axis=1), 1e-12), way)
    return np.where(inside, np.abs(high), best), np.where(inside, np.where(high >= 0, 1.0, -1.0), way)


def _off(solid, low, size):
    import room
    b = room.bound(solid); lo, hi = b.CornerMin(), b.CornerMax(); lo, hi = np.array([lo.X(), lo.Y(), lo.Z()]), np.array([hi.X(), hi.Y(), hi.Z()])
    return (hi < low - FAR).any() or (lo > low + size + FAR).any() or (hi - lo).max() < 1.0


def mesh(shape, fine):
    """A solid's faces as triangles: (corners, which three of them each has)."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    made = BRepMesh_IncrementalMesh(shape, fine, False, .25); points, three, first, x = [], [], 0, TopExp_Explorer(shape, TopAbs_FACE)
    while x.More():
        at, face = TopLoc_Location(), TopoDS.Face(x.Current()); t = BRep_Tool.Triangulation_s(face, at); x.Next()
        if t is None: continue
        move = at.Transformation(); turn = np.array([[move.Value(i, k) for k in range(1, 5)] for i in range(1, 4)])
        q = np.array([[p.X(), p.Y(), p.Z()] for p in (t.Node(i) for i in range(1, t.NbNodes() + 1))])
        k = np.array([t.Triangle(i).Get() for i in range(1, t.NbTriangles() + 1)]).reshape(-1, 3) - 1
        points.append(q @ turn[:, :3].T + turn[:, 3])
        three.append((k[:, ::-1] if face.Orientation() == TopAbs_REVERSED else k) + first); first += len(q)
    if not points: return np.zeros((0, 3)), np.zeros((0, 3), int)
    points, three = np.vstack(points), np.vstack(three)
    _, one, same = np.unique(points.round(5), axis=0, return_index=True, return_inverse=True)
    return points[one], same.ravel()[three]


def _sources():
    """A sum over every file that the parts and the drawn ways come from, and more than those: all of CAD/ and arm/, our own boards, and this script."""
    files = [Path(__file__), HERE / "spare.toml", *(f for d in ("CAD", "arm", "Hardware/boards") for f in sorted((REPO / d).rglob("*")) if f.suffix in (".step", ".toml", ".py", ".json", ".kicad_pcb"))]; s = hashlib.sha256()
    for f in files: s.update(f.relative_to(REPO).as_posix().encode()); s.update(f.read_bytes())
    return s.hexdigest()


def _put(new, to):
    """In the old one's place; another program may be reading that just now."""
    for k in range(50):
        try: os.replace(new, to); return
        except PermissionError: time.sleep(.2)
    os.replace(new, to)


def field():
    """Measures the parts round the drawn ways, a minute and a half. Not again while no file has changed that they come from."""
    mark = _sources()
    if FIELD.exists():
        with np.load(FIELD) as z:
            if str(z.get("mark", "")) == mark: return z["f"].shape
    low, size, coarse = _keys(); f = np.full(size, FAR, np.float32); who = np.zeros(size, np.int16); names = [""]
    with side_by_side(8) as pool:
        for rows in pool.map(_one, [(k, 20) for k in range(20)]):
            for name, g, d in rows:
                names.append(name); k = tuple(g.T); less = d < f[k]; k = tuple(q[less] for q in k); f[k] = d[less]; who[k] = len(names) - 1
    FIELD.parent.mkdir(parents=True, exist_ok=True); new = FIELD.with_suffix(f".{os.getpid()}.npz"); np.savez(new, low=low, f=f.astype(np.float16), who=who, names=np.array(names), mark=mark); _put(new, FIELD); air.cache_clear(); return f.shape


class Room:
    def __init__(self):
        with np.load(FIELD) as z: self.low, self.f, self.who, self.names = z["low"], z["f"].astype(np.float32), z["who"], z["names"]
    def __call__(self, x):
        """How far each point is from the nearest part, and which way is out."""
        q = np.clip((x - self.low) / GRID, 0, np.array(self.f.shape) - 1.001); i = q.astype(int); u, v, w = (q - i).T; i, j, k = i.T; f = self.f
        c = {(a, b, d): f[i + a, j + b, k + d] for a in (0, 1) for b in (0, 1) for d in (0, 1)}
        x0 = {(b, d): c[0, b, d] * (1 - u) + c[1, b, d] * u for b in (0, 1) for d in (0, 1)}
        y0 = {d: x0[0, d] * (1 - v) + x0[1, d] * v for d in (0, 1)}
        gx = sum((c[1, b, d] - c[0, b, d]) * (v if b else 1 - v) * (w if d else 1 - w) for b in (0, 1) for d in (0, 1))
        gy = (x0[1, 0] - x0[0, 0]) * (1 - w) + (x0[1, 1] - x0[0, 1]) * w; gz = y0[1] - y0[0]
        g = np.stack([gx, gy, gz], 1); off = ((x < self.low - 1) | (x > self.low + GRID * np.array(f.shape))).any(1)         # beyond what is measured nothing is in the way
        return np.where(off, FAR, y0[0] * (1 - w) + y0[1] * w), np.where(off[:, None], 0, g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None])



@lru_cache
def air():
    return Room()


@lru_cache
def guides():
    return tracks(ropes())


def around(a, b, r, room, known):
    """The shortest way from one point to another that a wire of this radius has, over the field's grid; through a wall only where there is no other."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    ends = np.round((np.array([a, b]) - room.low) / GRID).astype(int); lo = np.maximum(ends.min(0) - 16, 0)
    hi = np.minimum(ends.max(0) + 17, room.f.shape); size = hi - lo; box = tuple(slice(*q) for q in zip(lo, hi))
    price = 1 + 40 * np.clip(r + .4 - room.f[box], 0, 3); g = np.indices(size).reshape(3, -1)
    seen = known[tuple((g + lo[:, None]) // 4)].reshape(size); price[~seen] = 1e3; number = np.arange(price.size).reshape(size)
    I, J, V = [], [], []
    for d in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
        one, two = (tuple(slice(max(0, s * q), size[m] + min(0, s * q)) for m, q in enumerate(d)) for s in (-1, 1))
        I.append(number[one].ravel()); J.append(number[two].ravel())
        V.append((math.sqrt(sum(q * q for q in d)) * (price[one] + price[two]) / 2).ravel())
    I, J, V = map(np.concatenate, (I, J, V)); s, z = (number[tuple(e - lo)] for e in ends)
    _, back = dijkstra(coo_matrix((V, (I, J)), (price.size,) * 2).tocsr(), directed=False, indices=s, return_predecessors=True)
    way = [z]
    while way[-1] != s: way.append(back[way[-1]])
    q = np.column_stack(np.unravel_index(way[::-1], size)) + lo; return np.vstack([a, (q * GRID + room.low)[2:-2:2], b])


def clear():
    """Where a way goes through a wall, on its last bit from the bundle to a socket mostly, it is led round it."""
    room, known = air(), _keys()[2]
    for s in ropes():
        p = sampled(s["corners"], .5); f, _ = room(p); far = np.arange(len(p)) * np.linalg.norm(p[1] - p[0])
        lo, hi = max(s["held"][0], 0) + 3, far[-1] - max(s["held"][1], 0) - 3
        bad = np.flatnonzero((f < .2) & (far > lo) & (far < hi) & ~drawn_way(p)[0])
        if not len(bad): continue
        out, done = [], 0
        for run in np.split(bad, np.flatnonzero(np.diff(bad) > 24) + 1):
            a, b = max(int(np.searchsorted(far, lo - 2)), run[0] - 12), min(int(np.searchsorted(far, hi + 2)), run[-1] + 12)
            out += [p[done:a], around(p[a], p[b], s["d"] / 2, room, known)]; done = b + 1
        s["corners"] = np.vstack([*out, p[done:]])


# ---------------------------------------------------------------- laying them
STAY, PULL, KEPT, IN_ROW, BEND, LONG, WALL, HOLD = .5, .3, 40.0, 120.0, 3000.0, 3000.0, 80.0, 1e6    # how hard each rule pulls
NEAR = 1.25                              # times its least: what is asked of a wire within 30 mm of its end where others or a wall are beside it. In the open it bends as wide as anywhere
FLOOR = 1.12
GROWS, TRIMS, RESTS, WIDE, ROUNDER, FIRM = 3, 6, 60, 1.04, .08, 250.0     # how often a wire may take more, and be made shorter again; how often what is still wrong is tried again; from how many times its least on a bend is wide enough; what is added to `sharp` each time; WALL for the last steps
BESIDE = 80.0                            # mm from its end: a bend there gets more wire where it is too tight
REACH = 90.0                             # mm round a wrong place within which wires are moved at most: what lies farther off stays as it is
HOLDS_GOOD = .7                         # the share of the length asked for a bow that has to be there when the wire is laid
TOGETHER, APART, ENDS = 6.0, 1.6, 8.0    # how hard two cables in one sleeve are drawn to each other; mm that may be between them there, where no thick wire fits in; mm from a hold within which they come out of it
STUBBY = 110.0                          # mm: a wire no longer than this, without a bow, stays where it lies right, and the others go round it
TIED, PLUG_TIE = 2.0, 40.0               # mm that a wire may lie beside the tie that holds it behind its plug, as the tie pulls it in; mm of wire from the plug within which that has to be, before any bow
SHARP = 1.15                             # times its least: a bend beside a plug that is tighter gets more wire, and no more than that
TOUCHES = 14.0                          # mm from the middle of the bundle at a hold's edge, within which a wire is one of those that go through it
MOVED = .3                              # mm by which a part beside a wire may differ from the one it was laid against
PATIENT, STARTS = 3, 4                   # nudges that do not help before a wire is laid in again; starts at one time, each on a core or two and in 2 GB
TIGHT, PART, WIRE = .98, .5, .3          # what passes: a bend of so many times its least; and mm that a wire may stand in a part, or in another wire: its skin is soft, a hold is there to press it, and the room is reckoned on a grid of 1 mm
PACKED = .66                            # of a bundle is wire
STRAIGHT, STRETCHED = 20.0, 20.0        # mm of straight way on both sides, and the round in times its thickness that a wire then keeps
TAUT, SLACK, SPARED = 1.0, 4.0, 200.0    # how hard a rope is drawn while it is laid taut, and pushed at the most while it takes up its slack; and where an end lacks length to spare: else the wish for a wider bend presses its bow flat


def tracks(R):
    """Every rope's drawn way in fine steps, one after the other, with what lies there: its direction, whether a wire is drawn, and the bundle's own shape and thickness."""
    from scipy.spatial import cKDTree
    P = [sampled(s["corners"], .5) for s in R]; first = np.r_[0, np.cumsum([len(p) for p in P])]; T = dict(first=first, p=np.vstack(P)); e = []
    for p in P: q = np.gradient(p, axis=0); e.append(q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None])
    T["e"] = np.vstack(e); parts = [drawn_way(T["p"][k:k + 4000]) for k in range(0, len(T["p"]), 4000)]
    for k, name in enumerate(("ok", "half", "across", "through", "layer")): T[name] = np.concatenate([q[k] for q in parts])
    T["straight"] = np.zeros(len(T["p"]), bool)         # where the drawn way is straight for STRAIGHT mm each way: there a wire is drawn straight, and its slack goes to the loops
    for a, b in zip(first, first[1:]):
        k, e = int(2 * STRAIGHT), T["e"][a:b]
        if b - a > 2 * k: T["straight"][a + k:b - k] = ((e[:-2 * k] * e[k:-k]).sum(1) > .985) & ((e[2 * k:] * e[k:-k]).sum(1) > .985)
    T["kept"], T["cuts"] = [], {}
    for r, (a, b) in enumerate(zip(first, first[1:])):      # (rope, where on its way) it goes through a hold's tie
        for _, hold, k, *grip in R[r]["ties"]:
            to = np.linalg.norm(T["p"][a:b] - grip[k], axis=1); T["kept"].append((r, a + int(to.argmin()), IN_ROW if hold in R[r]["row"] else KEPT))
            for side in (0, 1):
                if any("was" in b and b["end"] == R[r]["ends"][side] for b in R[r]["bows"]) and R[r]["first"][side] and np.allclose(R[r]["first"][side][0], grip[k]): T["cuts"][r, a + int(to.argmin())] = side
    T["sleeve"] = {r: [(a + k, a + m) for *_, k, m in turned(T["p"][a:first[r + 1]])] for q in mates() for r in q for a in [first[r]]}          # where on its way each of them lies in a sleeve
    owner = np.repeat(np.arange(len(R)), np.diff(first)); area = np.array([s["d"] ** 2 for s in R]); tree = cKDTree(T["p"])
    some = tree.query_ball_point(T["p"][::4], 1.2)
    T["thick"] = np.repeat([math.sqrt(area[np.unique(owner[m])].sum() / PACKED) / 2 for m in some], 4)[:len(T["p"])]     # half as thick as the bundle here: whoever lies within that is where it belongs
    return T


def lay(steps=900, seed=0, say=print, begun=None, longer=None, feed=.03, sharp=None, firm=None, strict=False, wider=0.0, anew=None, only=None, ends=None, stays=None):
    """All ropes at once. In each step every rule says where it would have each point, and one solution of all ropes together goes between them. First each rope is drawn taut; with
    `longer`, mm for each rope, it takes up its slack from there. `begun`: what an earlier call gave, to go on from. Between walls it may bend down to its least. `feed`: how fast more wire comes to a bend near an end that is
    too tight, as a share of the wire there in each step; `sharp`, for each rope: from how many times its least on a bend counts as that; `strict`: only as long as its
    rope is no longer than is wanted; `wider`, mm for each point: how much further than its own round it is held off what it touches; `anew`, for each
    rope: whether it is taken out and laid in again; `only`, [(a place, mm)]: all that is further than that from each of these places stays as it lies;
    `ends`, mm for each rope's two ends: how long it is to be from there to its first tie, nan where that is left to it. Else it slides through its ties, and the length to spare with it;
    `stays`, for each rope: whether it stays as it lies."""
    from scipy.interpolate import CubicSpline
    from scipy.linalg import solveh_banded
    from scipy.ndimage import maximum_filter1d
    from scipy.spatial import cKDTree
    R, luck, room = ropes(), np.random.default_rng(seed), air(); T = guides(); start = [sampled(s["corners"]) for s in R]
    first = np.r_[0, np.cumsum([len(p) for p in start])]; guide = np.vstack(start)
    n, last = len(guide), first[1:] - 1; rope = np.repeat(np.arange(len(R)), np.diff(first)); per = lambda v: np.array(v)[rope]
    number = np.arange(n) - first[rope]
    rad, wire, held, lug = per([s["d"] / 2 for s in R]), per([s["wire"] for s in R]), np.array([s["held"] for s in R]), per([s["lug"] for s in R])
    many = per([(max(asks, 1.15 * least), least) for asks, least in (BENDS[s["skin"]] for s in R)])
    eager = np.minimum(many[:, 1] * (SHARP if sharp is None else np.asarray(sharp)[rope]), many[:, 0] * .95)
    pins = [(s["corners"][0], unit(s["corners"][1] - s["corners"][0]), s["corners"][-1], unit(s["corners"][-2] - s["corners"][-1])) for s in R]
    inner = np.ones(n, bool); inner[last] = inner[first[:-1]] = False; mid = np.flatnonzero(inner)
    seg = np.setdiff1d(np.arange(n), last); count = np.diff(first) - 1
    new = np.ones(n, bool) if begun is None else np.zeros(n, bool) if anew is None else np.asarray(anew, bool)[rope]
    a, b = _frames(guide, first); spot = luck.normal(0, .5, (len(R), 2)); spot[[j for _, j in mates()]] = spot[[i for i, _ in mates()]] + .4; near = np.minimum(number, last[rope] - np.arange(n)) * STEP       # begun close to the middle of its way, each at its own place, the same all along
    x = guide + (spot[rope, :1] * a + spot[rope, 1:] * b) * np.clip((near - 12) / 25, 0, 1)[:, None]
    if begun: x = np.where(new[:, None], x, begun["x"])
    round_off = rad + wider; free = room(T["p"])[0] > .5; asks = floor = None; least = begun.get("least") if begun else None; want = None if longer is None else np.asarray(longer, float)
    t0 = time.time(); before = last_x = x.copy(); part_of, many_of = 3 * rope, None        # each rope in up to three parts: its middle, and its two ends up to their first ties
    for step in range(steps):
        part = min(1, step / (.4 * steps)) if new.any() else 1.0; grow = np.where(new, .3 + .7 * part, 1.0)
        if step % 20 == 0:              # its points are set evenly along it again, and each finds its place on the drawn way
            rests = np.zeros(n, bool) if only is None else ~(new | np.any([np.linalg.norm(x - c, axis=1) < far for c, far in only], axis=0))
            if stays is not None: rests |= ~new & np.asarray(stays)[rope]
            for r in np.flatnonzero(~np.logical_and.reduceat(rests, first[:-1])):
                # by a smooth line: straight ones cut every bend a little, each time
                q = x[first[r]:last[r] + 1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; even = far.copy()
                still = np.r_[0, np.flatnonzero(rests[first[r]:last[r] + 1][1:-1]) + 1, len(q) - 1]          # what rests keeps its points: set anew each time, it would creep away
                for a_, z_ in zip(still[:-1], still[1:]):
                    if z_ > a_ + 1: even[a_:z_ + 1] = np.linspace(far[a_], far[z_], z_ - a_ + 1)
                x[first[r]:last[r] + 1] = CubicSpline(far, q)(even)
            h = np.zeros(n); h[seg] = np.linalg.norm(x[seg + 1] - x[seg], axis=1); now = np.bincount(rope, h, len(R))
            each = (now / count)[rope]; s0 = number * each; s1 = now[rope] - s0; end = np.minimum(s0, s1)
            fixed = (held[rope, 0] >= 0) & (s0 <= held[rope, 0] + .1) | (held[rope, 1] >= 0) & (s1 <= held[rope, 1] + .1); stand = x.copy()
            for r, (p, u, q, w) in enumerate(pins):
                k = np.arange(first[r], last[r] + 1); f = k[fixed[k] & (s0[k] <= s1[k])]; stand[f] = p + u * s0[f][:, None]
                f = k[fixed[k] & (s0[k] > s1[k])]; stand[f] = q + w * s1[f][:, None]
            fixed |= rests; stand[rests] = x[rests]            # at its ends as well: set back onto its pin by a tenth of a mm, it would bend sharply beside it
            enters = (held[rope, 0] >= 0) & (s0 < held[rope, 0] + 3) | (held[rope, 1] >= 0) & (s1 < held[rope, 1] + 3)
            quiet = lug[:, 0] & (s0 < 14) | lug[:, 1] & (s1 < 14)
            at, held_ = np.zeros(n, int), np.zeros(n, bool)
            for r in range(len(R)):
                k = np.arange(first[r], last[r] + 1); a, z = T["first"][r], T["first"][r + 1]; p = T["p"][a:z]
                far = np.abs(np.linspace(0, 1, len(k))[:, None] - np.linspace(0, 1, z - a)) * now[r]
                d = np.linalg.norm(x[k][:, None] - p, axis=2) + np.where(far > 35, 1e3, .15 * far); at[k] = a + d.argmin(1)
            firmly = np.zeros(n); part_of = 3 * rope
            for r, c, how in T["kept"]:      # what is nearest to a hold's channel belongs there; not another leg of the wire that passes by
                k = np.arange(first[r], last[r] + 1); a, z = T["first"][r], T["first"][r + 1]; whole = k
                k = k[(np.linalg.norm(x[k] - T["p"][c], axis=1) + .3 * np.abs(s0[k] - now[r] * (c - a) / (z - a - 1))).argmin()]
                m = np.arange(max(first[r], k - 2), min(last[r], k + 2) + 1); at[m] = np.clip(c + 3 * (m - k), a, z - 1); held_[m] = True; firmly[m] = how         # its neighbours beside it, not on it
                if ends is not None and (r, c) in T["cuts"]: part_of[whole[whole < k] if T["cuts"][r, c] == 0 else whole[whole >= k]] = 3 * r + 1 + T["cuts"][r, c]
            many_of = np.maximum(np.bincount(part_of[seg], minlength=3 * len(R)), 1); tied = []
            for s in R:                      # and through the tie close behind its plug, wherever in it: which points, and its outline
                for side, _, box in s["plugs"]:
                    k = np.arange(first[s["i"]], last[s["i"]] + 1); k = k[(s1 if side else s0)[k] < PLUG_TIE]; j = k[beside(box, x[k]).argmin()]
                    tied.append((np.arange(max(j - 1, k[0]), min(j + 1, k[-1]) + 1), np.array(box["at"]), np.array(box["axes"]), np.array(box["size"]) / 2))
            pals = [(k[np.any([(at[k] >= a) & (at[k] <= b) for a, b in T["sleeve"][i]], axis=0)] if T["sleeve"][i] else k[:0], np.arange(first[j], last[j] + 1)) for p in mates() for i, j in (p, p[::-1]) for k in [np.arange(first[i], last[i] + 1)]]
            ok, half, across, through, layer, thick, e, line = (T[q][at] for q in ("ok", "half", "across", "through", "layer", "thick", "e", "p"))
            flat = np.isfinite(half) & ok; high = np.maximum(layer + .8 - rad, 0)
            # near its plug a wire goes its own way
            loose = (held[rope, 0] < 0) & (s0 < 1) | (held[rope, 1] < 0) & (s1 < 1)
            pull = np.where(ok, PULL, PULL / 60) * np.where(held[rope].min(1) < 0, 1, np.clip((end - 12) / 28, .02, 1))
            pull[held_ & ~fixed] = firmly[held_ & ~fixed]; pull[loose] = 20.0
            for k, *_ in tied: pull[k] = np.where(fixed[k], pull[k], KEPT)
            asks = many[:, 0] * wire; crowded = np.where(end < 30, np.minimum(many[:, 0], many[:, 1] * NEAR), many[:, 0]) * wire
            floor = many[:, 1] * FLOOR * wire; lies = T["straight"][at] & (end > 25); asks[lies] = floor[lies] = STRETCHED * wire[lies]
            least = np.where(lies | (new & (step == 0)), np.where(lies, asks, crowded), asks if least is None else np.minimum(least, asks))
            A0, A1, A2 = np.zeros(n), np.zeros(n), np.zeros(n); A0[mid - 1] += BEND; A0[mid] += 4 * BEND; A0[mid + 1] += BEND
            A1[mid] -= 2 * BEND; A1[mid + 1] -= 2 * BEND; A2[mid + 1] += BEND; A0[seg] += LONG; A0[seg + 1] += LONG
            A1[seg + 1] -= LONG; A0 += STAY + pull + HOLD * fixed
        if step % 5 == 0:
            p = cKDTree(x).query_pairs(2 * rad.max() + 2.2, output_type="ndarray")
            p = p[~((rope[p[:, 0]] == rope[p[:, 1]]) & (np.abs(p[:, 0] - p[:, 1]) * STEP < 14))]
            p = p[~(quiet[p[:, 0]] & quiet[p[:, 1]]) & ~(fixed[p[:, 0]] & fixed[p[:, 1]])]
            pairs = p[np.linalg.norm(x[p[:, 0]] - x[p[:, 1]], axis=1) < rad[p[:, 0]] + rad[p[:, 1]] + 1.6]
        # off the others
        i, j = pairs.T; t = np.zeros((n, 3)); t[mid] = x[mid + 1] - x[mid - 1]; t[first[:-1]] = x[first[:-1] + 1] - x[first[:-1]]
        t[last] = x[last] - x[last - 1]; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
        v, _, _ = _between(x[i], t[i], x[j], t[j], .75 * STEP); L = np.linalg.norm(v, axis=1)
        deep = round_off[i] * grow[i] + round_off[j] * grow[j] + .05 - L; go = deep > 0; push, touch = np.zeros((n, 3)), np.zeros(n)
        if go.any():
            i, j, v, L, deep = i[go], j[go], v[go], L[go], deep[go]
            q = np.where(L[:, None] > 1e-6, v / np.maximum(L, 1e-6)[:, None], unit(luck.normal(0, 1, 3))) * deep[:, None] * .5
            np.add.at(push, i, -q * (1 + fixed[j])[:, None]); np.add.at(push, j, q * (1 + fixed[i])[:, None])
            np.add.at(touch, i, 1); np.add.at(touch, j, 1); push /= np.maximum(np.sqrt(touch), 1)[:, None]
        # off the parts; whose middle is inside one goes back to its way, so that it comes out on the right side
        f, g = room(x); deep = round_off * grow + .05 - f; wall = (deep > 0) & ~enters; lost = wall & (f < 0) & free[at]; back = line - x
        push[wall] += np.where(lost[wall, None], back[wall] * np.minimum(1, 1.2 / np.maximum(np.linalg.norm(back[wall], axis=1), 1e-6))[:, None], g[wall] * np.minimum(deep[wall], 1.0)[:, None])
        hard = (firm or WALL) * ((touch > 0) | wall); close, pal = np.zeros((n, 3)), np.zeros(n)
        for k, others in pals:          # what shares a sleeve is drawn together
            if len(k): q = x[others]; v = q[np.linalg.norm(x[k][:, None] - q, axis=2).argmin(1)] - x[k]; w = np.linalg.norm(v, axis=1); close[k] = v * (np.clip((w - rad[k] - rad[others[0]] - .1) / 2, 0, 1.0) / np.maximum(w, 1e-6))[:, None]; pal[k] = TOGETHER
        if step % 10 == 0 and part > .3:        # where walls leave no room for the round its kind asks for, it bends as little as it can
            tight = maximum_filter1d(np.where(wall, deep, 0), 17) > .2
            among = maximum_filter1d(wall | (touch > 0), 17)
            least = np.where(tight, np.maximum(least * .96, floor), np.where(among, np.where(least > crowded, np.maximum(least * .98, crowded), np.minimum(least * 1.004, crowded)), np.minimum(least * 1.004, asks)))
        # into its drawn way: a round bundle to its middle, a flat one to its layer and between its edges
        v = line - x; v -= np.where(loose[:, None], 0, (v * e).sum(1)[:, None] * e)
        side, over, far = (v * across).sum(1), (v * through).sum(1), np.linalg.norm(v, axis=1)
        round_ = v * np.where(ok, np.maximum(1 - np.maximum(thick - rad, 0) / np.maximum(far, 1e-6), 0), 1)[:, None]
        layer_ = (np.sign(over) * np.maximum(np.abs(over) - high, 0))[:, None] * through + (np.sign(side) * np.maximum(np.abs(side) - np.maximum(half - rad, 0), 0) * 4 + .1 * side)[:, None] * across if flat.any() else 0
        # a steady pull, not a spring: else it bends the wire over its length
        v = np.where(flat[:, None], layer_, round_); v = np.where(loose[:, None], ((line - x) * e).sum(1)[:, None] * e, v)
        into = line - x
        v[held_] = (into * np.maximum(1 - np.maximum(thick - rad, 0) / np.maximum(np.linalg.norm(into, axis=1), 1e-6), 0)[:, None])[held_]
        for k, c, axes, half_ in tied: q = (x[k] - c) @ axes; q = np.clip(q, -half_, half_) - q; v[k] = q * (np.linalg.norm(q, axis=1) > .5 * TIED)[:, None] @ axes.T
        v *= np.minimum(1, 1.5 / np.maximum(np.linalg.norm(v, axis=1), 1e-6))[:, None]
        # its bends and its length: taut by a light, even draw, or as long as is wanted
        b = x[mid + 1] - 2 * x[mid] + x[mid - 1]; d = x[seg + 1] - x[seg]; h = np.linalg.norm(d, axis=1)
        k = np.linalg.norm(b, axis=1); hp = np.zeros(n); hp[seg] = h
        most = (.5 * (hp[mid] + hp[mid - 1])) ** 2 / least[mid] * .93; b *= np.minimum(1, most / np.maximum(k, 1e-9))[:, None]
        # more wire is fed in where a bend beside a plug is too tight
        now = np.bincount(part_of[seg], h, 3 * len(R)); has = np.bincount(part_of[seg], minlength=3 * len(R)) > 0
        if want is not None:
            asked = np.zeros((len(R), 3)) if ends is None else np.column_stack([np.zeros(len(R)), ends]); asked = np.where(has.reshape(-1, 3), np.where(np.isnan(asked), now.reshape(-1, 3), asked), 0); asked[:, 0] = want - asked[:, 1:].sum(1); asked = asked.ravel()
        short = now < asked + 1 if strict else np.ones(3 * len(R), bool)
        d *= (.5 * h + .5 * (now / many_of)[part_of[seg]] + (-TAUT / LONG if want is None else (np.clip((asked - now) / many_of * LONG, -SLACK, np.where(np.arange(len(now)) % 3 > 0, SPARED, SLACK)) / LONG * np.maximum(1, 100 / many_of))[part_of[seg]]))[:, None] / np.maximum(h, 1e-6)[:, None]
        bent = np.zeros(n, bool); bent[mid[(k > (.5 * (hp[mid] + hp[mid - 1])) ** 2 / (eager[mid] * wire[mid])) & (end[mid] < BESIDE)]] = True
        d *= 1 + feed * ((bent[seg] | bent[seg + 1]) & short[part_of[seg]])[:, None]
        # what touches is held off, not held back: along itself it goes on as it went
        slide = x - last_x; slide *= np.minimum(1, .3 / np.maximum(np.linalg.norm(slide, axis=1), 1e-9))[:, None]
        slide = .9 * (slide * t).sum(1)[:, None] * t; last_x = x
        rhs = STAY * (x + slide) + pull[:, None] * (x + v) + hard[:, None] * (x + push + slide) + pal[:, None] * (x + close) + HOLD * fixed[:, None] * stand
        rhs[mid - 1] += BEND * b; rhs[mid] -= 2 * BEND * b; rhs[mid + 1] += BEND * b; rhs[seg + 1] += LONG * d; rhs[seg] -= LONG * d
        x = solveh_banded(np.vstack([A2, A1, A0 + hard + pal]), rhs, check_finite=False); x[rests] = stand[rests]
        if say and (step + 1) % max(1, steps // 4) == 0: say(f"  step {step + 1}: {time.time() - t0:.0f} s, moves {np.sort(np.linalg.norm(x - before, axis=1))[[-1, -200, -2000] if n > 2000 else [-1]].round(2)}, into parts {np.maximum(np.where(enters, 0, rad - room(x)[0]) - .3, 0).sum():.0f}")
        before = x
    i, j = pairs.T; v, _, _ = _between(x[i], t[i], x[j], t[j], .75 * STEP); deep = rad[i] + rad[j] - np.linalg.norm(v, axis=1); into = np.zeros(n)
    np.maximum.at(into, i, deep); np.maximum.at(into, j, deep)
    return dict(x=x, first=first, rope=rope, rad=rad, least=least, into=into, inside=np.where(enters, 0, rad - room(x)[0]))


def lengths(L):
    return [float(np.linalg.norm(np.diff(L["x"][a:b], axis=0), axis=1).sum()) for a, b in zip(L["first"], L["first"][1:])]


def _frames(p, first):
    a = np.zeros_like(p); b = np.zeros_like(p)
    for s, t in zip(first[:-1], first[1:]):
        q = p[s:t]; e = np.gradient(q, axis=0); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; u = unit(np.cross(e[0], [.3, .2, .93]))
        for k in range(len(q)): u = unit(u - (u @ e[k]) * e[k]); a[s + k] = u; b[s + k] = np.cross(e[k], u)
    return a, b


def _between(p, t, q, s, half):
    """The shortest way from one short straight piece to another, each `half` to both sides of its point."""
    w = p - q; b = (t * s).sum(1); d = (t * w).sum(1); f = (s * w).sum(1); c = 1 - b * b
    u = np.where(c > 1e-3, (b * f - d) / np.maximum(c, 1e-3), 0); u = np.clip(u, -half, half); v = np.clip(b * u + f, -half, half)
    u = np.clip(b * v - d, -half, half)
    return (q + s * v[:, None]) - (p + t * u[:, None]), u, v


def respaced(way, n):
    """A wire's points set anew, n of them evenly along the same smooth line. Between straight pieces they would stand some thousandths of a millimetre off it, which already counts as a tighter bend."""
    from scipy.interpolate import CubicSpline
    way = np.asarray(way, float); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]; line = CubicSpline(far, way); u = np.linspace(0, far[-1], 8 * n); y = line(u)
    v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]; return line(np.interp(np.linspace(0, v[-1], n), v, u))


def curve(points):
    """The smooth line through a wire's points: every half mm a place, how sharply it bends there (1/mm), and how far along that is."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points, float); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    line = CubicSpline(far, p); u = np.linspace(0, far[-1], max(8, int(far[-1] / .5))); one, two = line(u, 1), line(u, 2)
    return line(u), np.linalg.norm(np.cross(one, two), axis=1) / np.maximum(np.linalg.norm(one, axis=1), 1e-9) ** 3, u


def points(L, loose=None):
    """Each rope as its file keeps it: a point about every 2 mm, made smooth; where `loose`, 0 to 1 for each point, says that it has rested, as it lay: else a wire that is moved in one place would change a little all along, and get
    faults where nobody touched it."""
    from scipy.interpolate import CubicSpline
    for a, b in zip(L["first"], L["first"][1:]):
        p = L["x"][a:b]; q = np.vstack([p[:1], (p[:-2] + 2 * p[1:-1] + p[2:]) / 4, p[-1:]]); p = q if loose is None else p + (q - p) * loose[a:b, None]
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        yield CubicSpline(far, p)(np.linspace(0, far[-1], max(5, int(far[-1] / 2)))).round(4)


def judge(lines):
    """How each wire lies, from its points: its tightest bend, in times its thickness, and where; how deep it stands in a part; its length. And which two stand in each other."""
    from scipy.spatial import cKDTree
    R, room, rows, cross = ropes(), air(), [], []
    for s, p in zip(R, lines):
        y, bend, u = curve(p); lo, hi = max(s["held"][0], 0) + 3, u[-1] - max(s["held"][1], 0) - 3
        k = int(np.where((u > 2) & (u < u[-1] - 2), bend, 0).argmax())
        f, _ = room(y); deep = np.where((u > lo) & (u < hi), s["d"] / 2 - f, 0); g = int(deep.argmax())
        cell = np.clip(np.round((y[g] - room.low) / GRID).astype(int), 0, np.array(room.f.shape) - 1)
        rows.append(dict(s=s, y=y, long=float(np.linalg.norm(np.diff(y, axis=0), axis=1).sum()), tight=float(1 / max(bend[k], 1e-9) / s["wire"]), at=y[k].round().tolist(), deep=float(deep[g]), into=str(room.names[room.who[tuple(cell)]]), where=y[g].round().tolist(), near=np.minimum(u, u[-1] - u)))
    trees = [cKDTree(r["y"]) for r in rows]
    for i, a in enumerate(rows):
        for j, b in enumerate(rows[:i]):
            # two lugs on one screw lie on each other
            d, k = trees[j].query(a["y"], distance_upper_bound=4)
            lugs = (a["near"] < 14) & (b["near"][np.minimum(k, len(b["y"]) - 1)] < 14) & any(a["s"]["lug"]) & any(b["s"]["lug"])
            v = np.where(lugs, 0, (a["s"]["d"] + b["s"]["d"]) / 2 - d); m = int(v.argmax())
            if v[m] > .1: cross.append((float(v[m]), a["s"]["cable"], b["s"]["cable"], a["y"][m].round().tolist(), (i, j)))
    return rows, sorted(cross, reverse=True)


@lru_cache
def stretches():
    """Where wires turn with a joint: [(joint, the middle of the strand at its two holds, half its travel in degrees)]."""
    w, text, items = wiring, wiring.load(), solids.bought_items.shapes(("wired camera", "boards")); runs = w.runs(items); out = []
    walk, names = w.track([s for n in w.STRETCHES for s in runs.get(n, [])]), {s["name"]: s for s in items}
    limits = {j["name"]: j["limit"] for j in tomllib.loads((w.HERE / "arm.toml").read_text(encoding="utf-8"))["joint"]}
    for joint, both in text["bore"].items():
        behind, before = (w.held(walk, names[h], w.reach_of(joint)) for h in both); behind = max(behind); before = min(s for s in before if s > behind); (low, high), at = limits[joint], text["laid"]["at"][joint]
        out.append((joint, [np.array(min(walk, key=lambda q: abs(q[0] - s))[1]) for s in (behind, before)], max(high - at, at - low)))
    return out


def turned(y):
    """The pieces of a line that turn with a joint: [(joint, half its travel, from which point, to which)]."""
    out = []
    for joint, ends, half in stretches():
        near = [np.linalg.norm(y - e, axis=1) for e in ends]
        if max(d.min() for d in near) <= TOUCHES: out.append((joint, half, *sorted(int(d.argmin()) for d in near)))
    return out


def turning(rows):
    """Where the wires turn with a joint, between its two holds: how many full swings the finest strands last, by arm/wiring.py's sum, with each wire's own bends. [(swings, joint, cable, where, rope)]"""
    w, text, out = wiring, wiring.load(), []
    for r in rows:
        y, bend, u = curve(r["line"])
        for joint, half, a, b in turned(y):
            free = u[b] - u[a]
            if free < 60: continue                                      # it ends at this joint, beside the hold
            kind = next(k for k in text["kind"].values() if "strand" in k and "copper" in k and abs(k["outside"] - r["s"]["wire"]) < .06)
            away = np.minimum(u[a:b + 1] - u[a], u[b] - u[a:b + 1]); k = int((bend[a:b + 1] * np.sin(np.radians(half) * away / free / 2)).argmax())
            out.append((w.swings(w.strain(kind, half, free, [(1 / max(bend[a + k], 1e-9), away[k])])), joint, r["s"]["cable"], y[a + k].round().tolist(), r["s"]["i"]))
    return sorted(out)


@lru_cache
def mates():
    """The ropes that share a sleeve wherever a joint turns: a camera's data and its 5 V. [(one, the other)]"""
    name = {s["cable"]: s["i"] for s in ropes()}; return [(i, name[n.replace("'s USB", "'s 5 V")]) for n, i in name.items() if "'s USB" in n and n.replace("'s USB", "'s 5 V") in name]


def missed(s, y):
    """The ties that a rope which lies along y is not under: [(joint, hold, which, mm beside the middle, where)]. In a groove it may lie anywhere in the bundle; in a row each has its own place."""
    way, out = guides(), []; a, b = way["first"][s["i"]], way["first"][s["i"] + 1]
    for joint, hold, k, *grip in s["ties"]:
        if hold in s["row"]:
            if not holds.in_row(y, hold, s["row"][hold], k, *grip, s["d"] / 2): out.append((joint, hold, k, holds.off(y, k, *grip), grip[k]))
            continue
        may = way["thick"][a:b][int(np.linalg.norm(way["p"][a:b] - grip[k], axis=1).argmin())] + 1.5
        if (far := holds.off(y, k, *grip)) > may: out.append((joint, hold, k, far, grip[k]))
    return out


def unordered(rows):
    """The holds into whose groove these wires cannot be laid one after the other, by the rule of the assembly manual (CAD/harness.py, in_order): [(in words, the ropes that it names, where)]."""
    bad, was, now = [], H.laid, {}
    for r in rows: now.setdefault(r["s"]["cable"], []).append((r["s"]["d"], [(None, r["y"][::2])]))
    H.laid = lambda: now
    try:
        for step in H.order.steps():
            for where, (hold, open_) in step.get("groove", {}).items():
                its = step["holds"][where] if isinstance(step["holds"], dict) else step["holds"]; H.groove.cache_clear()
                try: H.in_order([tuple(e) if isinstance(e, list) else (e,) for e in its], hold, open_)
                except SystemExit as why: bad.append((str(why), tuple(r["s"]["i"] for r in rows if r["s"]["cable"] in str(why)), H._middle(hold).tolist()))
    finally: H.laid = was; H.groove.cache_clear()
    return bad


def wrong(lines, rows=None, cross=None):
    """What is not right with the wires that lie so, [(in words, the ropes that it is about, where)]; and what turning() says."""
    from scipy.spatial import cKDTree
    if rows is None: rows, cross = judge(lines)
    bad, way, R = [], guides(), ropes()
    for r, line in zip(rows, lines):
        r["line"] = line; s, n = r["s"], r["s"]["cable"]; least = BENDS[s["skin"]][1]
        if r["tight"] < least * TIGHT: bad.append((f"{n}: bends at {r['tight']:.1f} times its thickness at {r['at']}, {least:g} is the least", (s["i"],), r["at"]))
        if r["deep"] > PART: bad.append((f"{n}: {r['deep']:.1f} mm in the {r['into']} at {r['where']}", (s["i"],), r["where"]))
        for end, k in zip(s["ends"], (0, -1)):
            off = np.linalg.norm(line[k] - s["corners"][k])
            if s["held"][k] >= 0 and off > .5: bad.append((f"{n}: ends {off:.1f} mm beside its place at {end}", (s["i"],), s["corners"][k]))
        a, b = way["first"][s["i"]], way["first"][s["i"] + 1]; ok = way["ok"][a:b]; drawn = way["p"][a:b][ok]
        for hold in holds.strange(r["y"], [on for _, on, _ in s["way"]]): bad.append((f"{n}: lies in the {hold}, which has no room for it", (s["i"],), holds.box(hold)))
        y, _, u = curve(line)
        for b, mm in spared(s, y, u):
            if mm < HOLDS_GOOD * b["mm"]: bad.append((f"{n}: has only {mm:.0f} mm to spare at {b['end']}, {b['mm']:g} are asked", (s["i"],), b["at"]))
        for tie, off, long, at in untied(s, r["y"], curve(r["line"])[2]): bad.append((f"{n}: lies {off:.0f} mm beside the {tie}, {long:.0f} mm of wire behind the plug: it has no latch, and that tie holds it in", (s["i"],), at))
        for joint, hold, k, far, at in missed(s, r["y"]): bad.append((f"{n}: is not under {('the nearer', 'the farther')[k]} tie of the {hold}, beside {joint}" + (f", {far:.0f} mm off" if far < 90 else ""), (s["i"],), at))
    bad += [(f"{a} and {b}: {deep:.1f} mm in each other at {at}", pair, at) for deep, a, b, at, pair in cross if deep > WIRE]
    for i, j in mates():
        y, other = curve(lines[i])[0], cKDTree(curve(lines[j])[0])
        for joint, _, a, b in turned(y):
            d = other.query(y[a + int(2 * ENDS):b - int(2 * ENDS)])[0] - (R[i]["d"] + R[j]["d"]) / 2; k = int(d.argmax())
            if d[k] > APART: bad.append((f"{R[i]['cable']} and {R[j]['cable']}: {d[k]:.1f} mm apart in {joint}, where one sleeve holds both", (i, j), y[a + int(2 * ENDS) + k].round().tolist()))
    bad += unordered(rows)
    lasts = turning(rows); return bad + [(f"{n}: lasts about {k:,.0f} full swings of {j}, by its bend at {at}; {wiring.WANTED:,} are wanted", (i,), at) for k, j, n, at, i in lasts if k < wiring.WANTED], lasts


def whole(seed=0, say=None):
    """All ropes from the start: taut, then with their slack, 3 % and 5 mm. A wire that still bends too tightly takes as much more as it needs for a rounder bend. Then each that is longer than its slack
    is made shorter again, step by step, as long as that makes no bend too tight: so no loop is larger than it has to be. At last all come to rest."""
    luck = np.random.default_rng(seed); L = lay(900, seed); R = ropes(); least = np.array([BENDS[s["skin"]][1] for s in R]); more = np.array([s["more"] for s in R])
    slack = 1.03 * np.minimum(lengths(L), [np.linalg.norm(np.diff(s["corners"], axis=0), axis=1).sum() for s in R]) + more; want, sharp = slack.copy(), np.full(len(R), SHARP); wide = lambda: np.array([r["tight"] for r in judge(points(L))[0]]) / least
    for _ in range(GROWS):
        now = wide(); late = now < 1.02; want = want + more * late * np.clip((1.02 - now) * 20, 1, 5); sharp = sharp + ROUNDER * late; L = lay(300, begun=L, longer=want, say=None, feed=.05, sharp=sharp)
    at, best = np.array(lengths(L)), np.minimum(wide(), WIDE); step = np.where(at > slack + 3, np.maximum((at - slack) / 3, 3), 0)
    for _ in range(TRIMS):
        want = np.maximum(at - step, np.minimum(at, slack)); L = lay(200, begun=L, longer=want, say=None, feed=.03, sharp=sharp, strict=True); now = wide(); good = now > best - .015
        if say: say([(R[i]["cable"][:14], R[i]["wires"][0][0], round(at[i]), round(want[i]), round(best[i], 2), round(now[i], 2)) for i in np.flatnonzero(step > .5)])
        at = np.where(good, want, at); best = np.where(good, np.minimum(np.maximum(now, best), WIDE), best); step = np.where(good, np.minimum(step, np.maximum(at - slack, 0)), step * .5)
    return settle(L, at, sharp, luck)


def again(seed):
    """All ropes from where they lie in laid.json. Only what is new there or has another way, and what is wrong by now, is laid in again."""
    from scipy.spatial import cKDTree
    R, x, at, anew, lines = ropes(), [], [], [], []; laid = json.loads((HERE / "laid.json").read_text(encoding="utf-8")); mine = {n: [s for s in R if s["cable"] == n] for n in {s["cable"] for s in R}}
    for s in R:
        old, k = laid.get(s["cable"], dict(wires=[]))["wires"], mine[s["cable"]].index(s); q = sampled(s["corners"]); w = old[k] if len(old) == len(mine[s["cable"]]) else {}
        like = lambda way: abs(w.get("thick", 0) - s["d"]) < .01 and len(w.get("drawn", ())) == len(way) and np.abs(np.array(w["drawn"]) - way).max() < .15
        if not (same := like(s["drawn"])) and w:         # nothing new but some of its bows: they go into the wire as it lies
            had = next((had for n in range(len(s["bows"])) for had in combinations(s["bows"], n) if like(bowed_all(s["bare"], had))), None)
            if had is not None: w["way"], same = np.array(bowed_all(curve(w["way"])[0], [b for b in s["bows"] if b not in had])), True
        if same: q = np.array(w["way"]) if len(w["way"]) == len(q) else respaced(w["way"], len(q))
        if same and (missed(s, curve(w["way"])[0]) or untied(s, *curve(w["way"])[::2])): same = False          # one that goes past its hold does not find into it by being nudged
        long = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        if not same:            # what it had been given for its bends it gets again
            long = 1.03 * long + s["more"]
            if w.get("way") and w.get("drawn"): long += max(curve(w["way"])[2][-1] - 1.03 * np.linalg.norm(np.diff(w["drawn"], axis=0), axis=1).sum() - s["more"], 0)
        if same:
            y, _, u = curve(q); lack = [(b, b["mm"] - mm) for b, mm in spared(s, y, u) if mm < HOLDS_GOOD * b["mm"]]
            if lack:
                for b, mm in lack: y = np.array(bowed(y, dict(b, mm=mm)))
                far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]; w["way"], long = np.column_stack([np.interp(np.linspace(0, far[-1], int(far[-1] / 1.5) + 1), far, v) for v in y.T]), far[-1]
                q = np.column_stack([np.interp(np.linspace(0, far[-1], len(q)), far, v) for v in y.T])
        x.append(q); anew.append(not same); lines.append(np.array(w["way"]) if same else None); at.append(long)
    for i, j in mates():
        if lines[i] is None or lines[j] is None: continue
        y, near = curve(lines[i])[0], cKDTree(curve(lines[j])[0])
        if any(near.query(y[a + int(2 * ENDS):b - int(2 * ENDS)])[0].max() > (R[i]["d"] + R[j]["d"]) / 2 + 1.5 * APART for _, _, a, b in turned(y)):
            for k in (i, j): anew[k], lines[k], x[k] = True, None, sampled(R[k]["corners"]); at[k] = max(at[k], np.linalg.norm(np.diff(x[k], axis=0), axis=1).sum())
    if not any(anew) and not wrong(lines)[0]: return lines, []
    return settle(dict(x=np.vstack(x)), np.array(at), np.full(len(R), SHARP), np.random.default_rng(seed), np.array(anew) if any(anew) else None, lines)


def settle(L, at, sharp, luck, anew=None, kept=None):
    """At rest, and then put right wire by wire. One that is wrong is nudged: shaken, made a little longer or shorter, and held off by a little more where it stands in another or in a part. When that no longer helps, one or
    two of them are taken out and laid in again, as by hand, longer perhaps. What has not come out better after a few nudges is not kept. `anew`, for each rope: laid in
    again before anything else. `kept`, a line or None for each rope: what lies so already. Of that only what is near a wrong place moves; more round it when that is not enough."""
    from scipy.ndimage import maximum_filter1d
    R = ropes(); least, wider, best, idle, only, far = np.array([BENDS[s["skin"]][1] for s in R]), np.zeros(len(L["x"])), None, 0, None, 18.0
    share = np.ones((len(R), 2)); was, extra = np.full((len(R), 2), np.nan), np.zeros((len(R), 2))         # each end with a bow holds its own length up to its first tie, else it slips through there; where something is wrong it may be somewhat less or more
    for s in R:
        for b in s["bows"]:
            if "was" in b and s["first"][k := s["ends"].index(b["end"])]: was[s["i"], k], extra[s["i"], k] = b["was"], b["mm"]
    go = lambda steps, L, at, wider, anew=None: lay(steps, seed=int(luck.integers(1 << 30)), begun=L, longer=at, say=None, sharp=sharp, firm=FIRM, strict=True, wider=wider, anew=anew, only=only, ends=was + share * extra, stays=stubby & ~off if kept else None)
    moved, off = np.zeros(len(R), bool), np.zeros(len(R), bool); stubby = np.array([not s["bows"] for s in R]) & (at < STUBBY)
    if kept:
        only = [(q, 12.0) for s, old in zip(R, kept) if old is None for q in sampled(s["corners"], 10.0)] + [(np.array(q, float), far) for _, of, q in wrong([sampled(s["corners"]) if q is None else q for s, q in zip(R, kept)])[0] if all(kept[i] is not None for i in of)]
        off[[i for _, of, _ in wrong([sampled(s["corners"]) if q is None else q for s, q in zip(R, kept)])[0] for i in of]] = True
    L = go(200 if kept else 600, L, at, wider, anew)
    for k in range(1 + RESTS):
        if only: moved |= np.logical_or.reduceat(np.any([np.linalg.norm(L["x"] - c, axis=1) < r + 5 for c, r in only], axis=0), L["first"][:-1])
        loose = np.max([np.clip((r - np.linalg.norm(L["x"] - c, axis=1)) / 10 + 1, 0, 1) for c, r in only], axis=0) if only else None
        lines = [kept[i] if kept and kept[i] is not None and not moved[i] else p for i, p in enumerate(points(L, loose))]; rows, cross = judge(lines); bad = wrong(lines, rows, cross)[0]
        much = len(bad) + 5 * sum(max(TIGHT - r["tight"] / m, 0) for r, m in zip(rows, least)) + sum(max(r["deep"] - PART, 0) for r in rows) + sum(max(c[0] - WIRE, 0) for c in cross)
        idle = 0 if best is None or much < best[0] else idle + 1
        if not idle: best = much, L, lines, bad, at, wider, share
        if not best[3]: break
        again = idle > PATIENT
        if again: _, L, _, bad, at, wider, share = best; idle = 0
        off = np.zeros(len(R), bool); off[[i for _, of, _ in bad for i in of]] = True
        if again: far = min(far * 1.3, REACH)
        share = np.where(off[:, None] & (luck.random(share.shape) < .5), luck.uniform(HOLDS_GOOD + .08, 1.1, share.shape), share)
        if only: only += [(np.array(q, float), far) for _, _, q in bad]
        if again:
            some = np.isin(np.arange(len(R)), luck.choice(np.flatnonzero(off), min(off.sum(), luck.integers(1, 3)), replace=False))
            at = at + some * luck.choice([0.0, 5.0, 12.0, 20.0], len(R)); L = go(200, L, at, wider, some)
        more = (np.where(L["into"] > .8 * WIRE, .05, 0) + np.where(L["inside"] > .8 * PART, .1, 0)) * off[L["rope"]]
        wider = np.minimum(wider + maximum_filter1d(more, 5) * luck.integers(0, 2), .4); at = at + off * luck.choice([-2.0, 0.0, 2.0, 4.0], len(R))
        free = np.any([np.linalg.norm(L["x"] - c, axis=1) < r for c, r in only], axis=0) if only else np.ones(len(L["x"]), bool)          # what rests is not shaken either: it would wander off
        L = go(60, dict(L, x=L["x"] + (luck.normal(0, .25, (len(R), 3)) * off[:, None])[L["rope"]] * free[:, None]), at, wider)
    return best[2], [text for text, *_ in best[3]]


def changed(wires):
    """What is no longer as it was when these wires, one of laid.json for each rope, were laid: in words."""
    room, out = air(), []
    for s, w in zip(ropes(), wires):
        way, was = np.array(w["way"]), np.array(w["drawn"])
        if abs(s["d"] - w["thick"]) > .01: out.append(f"{s['cable']}: out of date, its wire has another thickness since it was laid")
        if was.shape != (len(s["drawn"]), 3) or np.abs(was - s["drawn"]).max() > .15: out.append(f"{s['cable']}: out of date, its drawn way or one of its ends has changed since it was laid"); continue
        by = np.abs(room(way)[0] - w["beside"]); k = int(by.argmax()); cell = tuple(np.clip(np.round((way[k] - room.low) / GRID).astype(int), 0, np.array(room.f.shape) - 1))
        if by[k] > MOVED: out.append(f"{s['cable']}: out of date, beside it at {way[k].round().tolist()} the {room.names[room.who[cell]] or 'part that stood there'} has changed by {by[k]:.1f} mm since it was laid")
    return out


def to_cut(s, long):
    """mm that this rope's wires are cut to when it is drawn so long: a wire that is twisted goes round, then come its two ends, and what lies between the edge of the picture and the power box."""
    text = wiring.load(); loose = lambda e, held: held < 0 or any(k in e for k in ("camera", "contact block", "converter"))
    if "ready-made" in H.harness()[s["cable"]].get("is", ""): return long + 2.0         # bought with its plugs on
    ends = sum(text["tails"] if loose(e, h) else text["spare"] for e, h in zip(s["ends"], s["held"]))
    return (long + (wiring.BENCH_TAIL - H.OUTSIDE if s["ends"][0] == "power box" else 0.0)) * math.hypot(1, math.pi * s["wire"] * s["turns"] / 100) + ends


def write(lines):
    """laid.json, from every rope's points. With each wire stands what it was laid by: its drawn way with both ends, and how far the nearest part was from each of its points."""
    out = {}
    for s, p in zip(ropes(), lines):
        y = curve(p)[0]; long = float(np.linalg.norm(np.diff(y, axis=0), axis=1).sum())
        one = out.setdefault(s["cable"], dict(cut=0, wires=[]))
        one["cut"] = max(one["cut"], math.ceil(to_cut(s, long) / 10) * 10)
        one["wires"].append(dict(thick=round(s["d"], 2), way=p.tolist(), drawn=s["drawn"], beside=air()(p)[0].round(1).tolist()))
    text = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"')
    (HERE / "laid.json").write_text(text + "\n", encoding="utf-8", newline="\n"); return out


def start(job):
    how, seed = job; clear(); return how, seed, *(again(seed) if how == "from what is laid" else whole(seed))


if __name__ == "__main__":
    t, best = time.time(), None
    print("the parts round the cables:", field(), f"{time.time() - t:.0f} s", flush=True)
    for how in ("from what is laid", "anew") if (HERE / "laid.json").exists() and "anew" not in sys.argv else ("anew",):
        if best and not best[1]: break
        with side_by_side(STARTS) as pool:      # where each wire lies in its strand is luck at first, and not every start comes out right
            for job in as_completed([pool.submit(start, (how, k)) for k in range(STARTS if how != "anew" else 3 * STARTS)]):
                _, seed, lines, bad = job.result(); print(f"{how}, start {seed + 1}, {time.time() - t:.0f} s:", "; ".join(bad) or "nothing wrong", flush=True)
                if best is None or len(bad) < len(best[1]): best = lines, bad
                if not bad: enough(pool); break
    clear(); out = write(best[0])
    print(f"{len(out)} cables, {len(ropes())} ropes: laid.json, {time.time() - t:.0f} s"); sys.exit(bool(best[1]))
