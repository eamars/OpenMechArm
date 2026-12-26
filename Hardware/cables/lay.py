"""Lays every cable of the arm that has a drawn way, as it lies: each wire a rope that keeps clear of the parts and of the others, bends no tighter than its kind may, lies in the
strand and in its holds, and is as long as it is cut. What it finds goes into laid.json, from which arm/wiring.py takes the lengths to cut and draw.py the solids.

    lay.py                  the room round the ways, then the cables; about four minutes
    lay.py --same-parts     the cables only, where no part has changed since the last time
"""
from __future__ import annotations
import json, math, re, sys, time
from functools import lru_cache
from pathlib import Path
import numpy as np
REPO = next(p for p in Path(__file__).resolve().parents if (p / "arm" / "cables.toml").exists())
sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm")]
import harness as H, solids, wiring  # noqa: E402
HERE, FIELD = Path(__file__).resolve().parent, REPO / "out" / "electronics" / "cables" / "field.npz"
STEP = 1.5                              # mm between two points of a rope
GRID, FAR = 1.0, 6.0                    # mm: the field's grid, and how far from a part it still tells
ROUND = 16.0                            # mm round each drawn way in which the field is made
PLUG = {"GH": 8.0, "Mini-Fit": 14.0, "M3": 10.0, "M4": 12.0, "hole": 3.0, "joint": 3.5}      # mm that a wire goes straight out of it
LUGS = {"earth lug, shoulder bracket": ((-.5, 0, .87), (0, 1.7, 0))}       # turned on its screw so that its wires clear what stands beside it, here the foot of the T board's carrier: which way they leave, and how far off the lug's middle its sleeve holds them
TURNED = math.radians(15)               # that a lug may be turned on its screw
CAMERA = 3.5                            # mm: a camera's own USB cable (assumed, its maker gives none)
KINDS, BENDS, LINES = wiring.load()["kind"], {n: (b["asks"], b["least"]) for n, b in wiring.load()["bend"].items()}, {w["name"]: w for w in wiring.load()["line"]}
SHAPES = H.outlines()
WIRES = {n: s for n, s in SHAPES.items() if solids.bought_items.is_wire(n)}
HOLDS, CHANNEL = {n: np.array(SHAPES[n]["at"], float) for pair in wiring.load()["bore"].values() for n in pair if "at" in SHAPES[n]}, 8.0      # the holds beside the joints' bores; a way that comes so near to the middle of one, mm, goes through it
NOT_FINAL = {**{n: "the drawn wires do not show its way in the forearm" for n in ("CAN B, to J4", "safety line, J3 to J4", "earth, to the forearm", "J4's CAN reference")},
             **{f"wrist camera's {n}": "the plug beside the forearm board has no place yet" for n in ("USB, to the forearm", "5 V, to the forearm", "USB", "5 V")}}
unit = lambda v: v / max(np.linalg.norm(v), 1e-12)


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
        kind = "GH" if "JST_GH" in full else "Mini-Fit" if "Mini-Fit" in full else full[-2:] if "Terminal_M" in full else "hole"
        out[ref] = [kind, turn(0, 1.0) if kind == "GH" else turn(0, -1.0) if kind == "Mini-Fit" else None, pins]; at[ref] = r @ np.array([x, -y, 0.0])
    normal = r @ np.array([0, 0, 1.0])
    for ref, row in out.items():
        if row[0] in ("M3", "M4"):      # a lug leaves square to the row its terminal stands in
            # and towards the edge
            near = min((q for o, q in at.items() if o != ref and out[o][0] == row[0]), key=lambda q: np.linalg.norm(q - at[ref]))
            row[1] = np.cross(normal, unit(near - at[ref]))
            row[1] = row[1] * math.copysign(1, row[1] @ (at[ref] - np.mean(list(at.values()), axis=0))); row[2] = float(np.linalg.norm(near - at[ref]))
        if row[0] == "hole": row[1] = normal
        if row[0] in ("GH", "Mini-Fit"):
            # its two rows of pins: one over the other
            long = unit(np.cross(normal, row[1])); mid = np.mean([v @ row[1] for v in row[2].values()])
            two = row[0] == "Mini-Fit"
            row[2] = {k: long * (v @ long) + (normal * math.copysign(2.1, mid - v @ row[1]) if two else 0) for k, v in row[2].items()}
    return out


def leaves(end, places, mine, towards, thick):
    """Where a wire begins at this end and which way: (point, direction, how long straight), or None where nothing is drawn."""
    place = places[0]; at = H.spot(end, place)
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
            flat = unit(flat - (flat @ way) * way); return face + way * (.8 + side * (.9 + thick / 2)), flat, PLUG[kind], False
        off = np.mean([pins.get(m.split(".")[-1], np.zeros(3)) if "." in m else np.zeros(3) for m in mine], axis=0) if kind in ("GH", "Mini-Fit") else 0
        return at + off, way, PLUG[kind], kind in ("M3", "M4")
    shape = SHAPES[own]
    if end.startswith("plug behind the base"):
        way = np.array([1.0 if mine[0].startswith("on") else -1.0, 0, 0])      # "in" looks to the computer; return at + way * 15, way, 3.0, False
    if end in LUGS: way, off = unit(np.array(LUGS[end][0])), np.array(LUGS[end][1]); return at + off + way * 3, way, 6.0, True
    if end.startswith("earth lug"): return at + unit(towards - at) * 3, unit(towards - at), 0.0, True      # it can be turned on its screw to where its wire goes
    return None                         # a camera, or what stands outside: where the drawn way begins


# ---------------------------------------------------------------- the ropes
def ways(n):
    """A cable's way as the manual has it. Four of the forearm's it takes straight through the air: until it has them along the wires that are drawn there, they are laid so here."""
    second, lug = ([np.array(q, float) for q in WIRES[k]["points"]] for k in ("wires, on from J4's second plugs", "wires, earth on from the forearm's lug"))
    out = []
    row = lambda *points: [(np.array(q, float), "J3", True) for q in points]
    near = lambda w, q: next(i for i, a in enumerate(w) if np.linalg.norm(a[0] - q) < 1.5)
    for w in H.route(n):
        w = [(np.array(p, float), on, many) for p, on, many in w]
        if n in ("CAN B, to J4", "safety line, J3 to J4"): w = w[:near(w, (332.8, 0, 224)) + 1] + row(*second[:7][::-1]) + [w[-1]]
        if n == "earth, to the forearm": w = w[:near(w, (300, 2.2, 191)) + 1] + row((324.4, 2.2, 191), (325.5, 11, 172), *lug[:6][::-1]) + [w[-1]]
        if n == "J4's CAN reference": w = [w[0], *row((404, 3, 203), (401, 9, 192), (401, 9.5, 158), (409, 9.5, 151), (424, 9.5, 151), (443, 10.5, 151)), w[-1]]
        if n.startswith("wrist camera's") and n.endswith("to the forearm"):
            thin = WIRES["wires, thin, to the camera plugs, wrist"]["points"]
            w = [w[0], *[(np.array(q, float), "bench", True) for q in thin[::-1]], *w[near(w, (-54, -84, 18.5)):]]
        out.append(to_the_plug(w, H.harness()[n]["ends"][1]))
    return out


def to_the_plug(way, end):
    """A camera's cable goes on to the plug, where the wire that is drawn there ends. The manual's way leaves that wire at the camera's mount, for the camera's middle."""
    if "camera" not in end or end.startswith("plug"): return way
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
        if not H.route(n): continue
        lie = ways(n)
        line = LINES.get(c.get("line")); line = line if line and "kind" in line else None; count = line.get("count", 1) if line else len(c["wires"])
        own = "lead" in n or n.startswith("base camera's USB")
        kinds = ["USB"] if own else [line["kind"]] * count if line else ["18 AWG soft"] * 4 + ["28 AWG Teflon"] if n.startswith("24 V, from") else ["28 AWG Teflon" if "trigger" in n else "16 AWG soft"] * count
        for i, way in enumerate(lie):
            of = [kinds[k] for k in range(i, len(kinds), len(lie))]; wires = c["wires"][i::len(lie)] if len(lie) > 1 else c["wires"]
            thick = [k for k in of if k != "USB" and KINDS[k]["outside"] > 1.5]; thin = [k for k in of if k not in thick]
            sets = [(KINDS[k]["outside"], KINDS[k]["outside"], KINDS[k]["skin"], wires[j * len(wires) // len(of):(j + 1) * len(wires) // len(of)] or wires) for j, k in enumerate(thick)]
            if own: sets.append((CAMERA, CAMERA, "USB", c["wires"]))
            elif thin: d = KINDS[thin[0]]["outside"]; sets.append((d * (1 if len(thin) == 1 else math.sqrt(len(thin) / .75)), d, KINDS[thin[0]]["skin"], wires[len(thick):] or wires))
            for d, wire, skin, mine in sets: out.append(dict(cable=n, d=d, wire=wire, skin=skin, turns=line.get("turns", 0) if line else 0, wires=mine, way=[(np.array(p, float), on, many) for p, on, many in way], ends=c["ends"]))
    for k, s in enumerate(out): s["i"] = k; begin(s)
    return out


def begin(s):
    """The corners from pin to pin, and at each end how long the wire is held straight."""
    P = [p for p, *_ in s["way"]]; s["held"], s["lug"] = [0.0, 0.0], [False, False]
    for side in (0, 1):
        line = P if side == 0 else P[::-1]; on = next((q for q in line[1:] if np.linalg.norm(q - line[0]) > 12), line[-1])
        mine = [w[side] for w in s["wires"]]; got = leaves(s["ends"][side], [re.sub(r"\.\d+$", "", m) for m in mine], mine, on, s["d"])
        if got:
            at, way, long, s["lug"][side] = got; new = [at, at + way * long] if long else [at]
            if long > 2 and way @ unit(on - new[-1]) < .5: new.append(at + way * (long + 2.6 * s["wire"]))      # it goes on a little before it turns round
            s["held"][side] = long
            P = new + P[1:] if side == 0 else P[:-1] + new[::-1]
        elif H.spot(s["ends"][side], re.sub(r"\.\d+$", "", mine[0])) is not None: P = P[1:] if side == 0 else P[:-1]; s["held"][side] = 8.0 if s["skin"] == "USB" else 2.0; q = P[0] if side == 0 else P[-1]; o = P[1] if side == 0 else P[-2]; aside = unit(np.cross(o - q, [.3, .5, .8])) * (.8 if "5 V" in s["cable"] else -.8 if "USB" in s["cable"] and s["skin"] != "USB" else 0); P = [p + aside if p is q else p for p in P]      # a camera: from where its wire is drawn. The last of its own thick cable is the plug
        else: s["held"][side] = -1.0    # it goes on outside the picture
    for side in (0, 1):                 # the drawn bundle often ends past its sockets: what doubles back there is left out
        if s["held"][side] <= 2: continue
        Q = P if side == 0 else P[::-1]
        while len(Q) > 4 and np.linalg.norm(Q[2] - Q[1]) < 30 and unit(Q[2] - Q[3]) @ unit(Q[1] - Q[2]) < -.1: del Q[2]
        P = Q if side == 0 else Q[::-1]
    s["corners"] = np.array(P); s["cut"] = H.harness()[s["cable"]]["mm"]


def sampled(p, h=STEP):
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); keep = np.r_[True, seg > 1e-6]; p = p[keep]
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(8, int(round(far[-1] / h)))
    t = np.linspace(0, far[-1], n + 1); return np.column_stack([np.interp(t, far, p[:, k]) for k in range(3)])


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
SKIP = ("cable tie", ", room for", "tool plate", "gripper", "hotend", "powder", "power box", "filament", "controller", "fixed camera", "emergency", "hold-to-run", "earth lug", "contact block, room", ", ties", ", the other way")          # of the two places kept for a camera's plug only one is used
def things():
    out = [(n, s, None) for n, s in solids.parts().items()] + [(n, s, None) for n, j in solids.joints().items() for g in solids.joint_shapes(j).values() for s in g]
    for s, pieces in solids.bought(("boards", "wired camera")):
        if s["name"] in WIRES or any(k in s["name"] for k in SKIP): continue
        if s.get("board") and "printed" not in s and s["board"][0] in ("t-board", "forearm-board", "control", "contact-block", "converter-board"):
            if s["name"] in ("T board, base", "T board, shoulder", "T board, elbow", "forearm board", "control board", "contact block", "converter board"): out += [(s["name"], q, None) for q in solids.pieces(solids.own_board(s))]
            continue
        if "printed" not in s and s["name"].startswith("wire ") and "board" not in s: continue      # a hold that is only a block so far: its channel is not drawn
        if "printed" in s:              # as drawn, with the channels its wires lie in: solids.bought() fills round holes
            _, at, axes = s["board"]
            room = solids.block(s["at"], s["axes"], np.array(s["size"]) + .002) if s["kind"] == "box" else solids.cylinder(*s["ends"], s["d"])
            pieces = solids.pieces(_common(solids.placed(solids._own_board(s["printed"]), np.column_stack([axes, at])), room))
        out += [(s["name"], one, None) for q in pieces for one in solids.pieces(q)]
    return out


def _common(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    return BRepAlgoAPI_Common(a, b).Shape()


def _keys():
    """The grid's points round every drawn way."""
    from scipy.ndimage import binary_dilation
    P = np.vstack([sampled(s["corners"], 1.0) for s in ropes()]); low = np.floor(P.min(0) - ROUND - 2)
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


def field():
    from concurrent.futures import ProcessPoolExecutor
    low, size, coarse = _keys(); f = np.full(size, FAR, np.float32); who = np.zeros(size, np.int16); names = [""]
    with ProcessPoolExecutor(8) as pool:
        for rows in pool.map(_one, [(k, 20) for k in range(20)]):
            for name, g, d in rows:
                names.append(name); k = tuple(g.T); less = d < f[k]; k = tuple(q[less] for q in k); f[k] = d[less]; who[k] = len(names) - 1
    FIELD.parent.mkdir(parents=True, exist_ok=True); np.savez(FIELD, low=low, f=f.astype(np.float16), who=who, names=np.array(names)); return f.shape


class Room:
    def __init__(self):
        z = np.load(FIELD); self.low, self.f, self.who, self.names = z["low"], z["f"].astype(np.float32), z["who"], z["names"]
    def __call__(self, x):
        """How far each point is from the nearest part, and which way is out."""
        q = np.clip((x - self.low) / GRID, 0, np.array(self.f.shape) - 1.001); i = q.astype(int); u, v, w = (q - i).T; i, j, k = i.T; f = self.f
        c = {(a, b, d): f[i + a, j + b, k + d] for a in (0, 1) for b in (0, 1) for d in (0, 1)}
        x0 = {(b, d): c[0, b, d] * (1 - u) + c[1, b, d] * u for b in (0, 1) for d in (0, 1)}
        y0 = {d: x0[0, d] * (1 - v) + x0[1, d] * v for d in (0, 1)}
        gx = sum((c[1, b, d] - c[0, b, d]) * (v if b else 1 - v) * (w if d else 1 - w) for b in (0, 1) for d in (0, 1))
        gy = (x0[1, 0] - x0[0, 0]) * (1 - w) + (x0[1, 1] - x0[0, 1]) * w; gz = y0[1] - y0[0]
        g = np.stack([gx, gy, gz], 1); return y0[0] * (1 - w) + y0[1] * w, g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]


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
    room, known = Room(), _keys()[2]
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
STAY, PULL, KEPT, BEND, LONG, WALL, HOLD = .5, .3, 8.0, 3000.0, 3000.0, 80.0, 1e6    # how hard each rule pulls
SHARP = 1.15                             # times its least: a bend beside a plug that is tighter gets more wire, and no more than that
STRAIGHT, STRETCHED = 20.0, 20.0        # mm of straight way on both sides, and the round in times its thickness that a wire then keeps
TAUT, SLACK = 1.0, 4.0                   # how hard a rope is drawn while it is laid taut, and pushed at the most while it takes up its slack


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
    T["kept"] = []
    for r, (a, b) in enumerate(zip(first, first[1:])):      # (rope, where on its way) it passes a hold
        for at in HOLDS.values():
            to = np.where(T["ok"][a:b], np.linalg.norm(T["p"][a:b] - at, axis=1), 99); k = int(to.argmin())
            if to[k] < CHANNEL: T["kept"].append((r, a + k))
    owner = np.repeat(np.arange(len(R)), np.diff(first)); area = np.array([s["d"] ** 2 for s in R]); tree = cKDTree(T["p"])
    some = tree.query_ball_point(T["p"][::4], 1.2)
    T["thick"] = np.repeat([math.sqrt(area[np.unique(owner[m])].sum() / .74) / 2 for m in some], 4)[:len(T["p"])]     # half as thick as the bundle here: whoever lies within that is where it belongs
    return T


def lay(steps=900, seed=0, say=print, begun=None, longer=None, feed=.03):
    """All ropes at once. In each step every rule says where it would have each point, and one solution of all ropes together goes between them. First each rope is drawn taut; with
    `longer`, mm for each rope, it takes up its slack from there. Between walls it may bend down to its least. `feed`: how fast more wire comes to a bend beside a plug that is
    too tight, as a share of the wire there in each step."""
    from scipy.interpolate import CubicSpline
    from scipy.linalg import solveh_banded
    from scipy.ndimage import maximum_filter1d
    from scipy.spatial import cKDTree
    R, luck, room = ropes(), np.random.default_rng(seed), Room(); T = tracks(R); start = [sampled(s["corners"]) for s in R]
    first = np.r_[0, np.cumsum([len(p) for p in start])]; guide = np.vstack(start)
    n, last = len(guide), first[1:] - 1; rope = np.repeat(np.arange(len(R)), np.diff(first)); per = lambda v: np.array(v)[rope]
    number = np.arange(n) - first[rope]
    rad, wire, held, lug = per([s["d"] / 2 for s in R]), per([s["wire"] for s in R]), np.array([s["held"] for s in R]), per([s["lug"] for s in R])
    many = per([(max(asks, 1.15 * least), least) for asks, least in (BENDS[s["skin"]] for s in R)])
    pins = [(s["corners"][0], unit(s["corners"][1] - s["corners"][0]), s["corners"][-1], unit(s["corners"][-2] - s["corners"][-1])) for s in R]
    inner = np.ones(n, bool); inner[last] = inner[first[:-1]] = False; mid = np.flatnonzero(inner)
    seg = np.setdiff1d(np.arange(n), last); count = np.diff(first) - 1
    if begun is None:                   # begun close to the middle of its way, each at its own place, the same all along
        a, b = _frames(guide, first); spot = luck.normal(0, .5, (len(R), 2))
        near = np.minimum(number, last[rope] - np.arange(n)) * STEP
        x = guide + (spot[rope, :1] * a + spot[rope, 1:] * b) * np.clip((near - 12) / 25, 0, 1)[:, None]
    else: x = begun.copy()
    free = room(T["p"])[0] > .5; asks = floor = least = None; want = None if longer is None else np.asarray(longer, float)
    t0 = time.time(); before = last_x = x.copy()
    for step in range(steps):
        part = 1.0 if begun is not None else min(1, step / (.4 * steps)); grow = .3 + .7 * part
        if step % 20 == 0:              # its points are set evenly along it again, and each finds its place on the drawn way
            for r in range(len(R)):
                # by a smooth line: straight ones cut every bend a little, each time
                q = x[first[r]:last[r] + 1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
                even = np.linspace(0, far[-1], len(q)); x[first[r]:last[r] + 1] = CubicSpline(far, q)(even)
            h = np.zeros(n); h[seg] = np.linalg.norm(x[seg + 1] - x[seg], axis=1); now = np.bincount(rope, h, len(R))
            each = (now / count)[rope]; s0 = number * each; s1 = now[rope] - s0; end = np.minimum(s0, s1)
            fixed = (held[rope, 0] >= 0) & (s0 <= held[rope, 0] + .1) | (held[rope, 1] >= 0) & (s1 <= held[rope, 1] + .1); stand = x.copy()
            for r, (p, u, q, w) in enumerate(pins):
                k = np.arange(first[r], last[r] + 1); f = k[fixed[k] & (s0[k] <= s1[k])]; stand[f] = p + u * s0[f][:, None]
                f = k[fixed[k] & (s0[k] > s1[k])]; stand[f] = q + w * s1[f][:, None]
            enters = (held[rope, 0] >= 0) & (s0 < held[rope, 0] + 3) | (held[rope, 1] >= 0) & (s1 < held[rope, 1] + 3)
            quiet = lug[:, 0] & (s0 < 14) | lug[:, 1] & (s1 < 14)
            at, held_ = np.zeros(n, int), np.zeros(n, bool)
            for r in range(len(R)):
                k = np.arange(first[r], last[r] + 1); a, z = T["first"][r], T["first"][r + 1]; p = T["p"][a:z]
                far = np.abs(np.linspace(0, 1, len(k))[:, None] - np.linspace(0, 1, z - a)) * now[r]
                d = np.linalg.norm(x[k][:, None] - p, axis=2) + np.where(far > 35, 1e3, .15 * far); at[k] = a + d.argmin(1)
            for r, c in T["kept"]:      # what is nearest to a hold's channel belongs there, wherever it has gone
                k = first[r] + np.linalg.norm(x[first[r]:last[r] + 1] - T["p"][c], axis=1).argmin()
                k = np.arange(max(first[r], k - 2), min(last[r], k + 2) + 1); at[k] = c; held_[k] = True
            ok, half, across, through, layer, thick, e, line = (T[q][at] for q in ("ok", "half", "across", "through", "layer", "thick", "e", "p"))
            flat = np.isfinite(half) & ok; high = np.maximum(layer + .8 - rad, 0)
            # near its plug a wire goes its own way
            loose = (held[rope, 0] < 0) & (s0 < 1) | (held[rope, 1] < 0) & (s1 < 1)
            pull = np.where(ok, PULL, PULL / 60) * np.where(held[rope].min(1) < 0, 1, np.clip((end - 12) / 28, .02, 1))
            pull[held_ & ~fixed] = KEPT; pull[loose] = 20.0
            asks = np.where(end < 30, np.minimum(many[:, 0], many[:, 1] * 1.25), many[:, 0]) * wire
            floor = many[:, 1] * 1.05 * wire; lies = T["straight"][at] & (end > 25); asks[lies] = floor[lies] = STRETCHED * wire[lies]
            least = asks.copy() if least is None else np.where(lies, asks, np.minimum(least, asks))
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
        deep = (rad[i] + rad[j]) * grow + .05 - L; go = deep > 0; push, touch = np.zeros((n, 3)), np.zeros(n)
        if go.any():
            i, j, v, L, deep = i[go], j[go], v[go], L[go], deep[go]
            q = np.where(L[:, None] > 1e-6, v / np.maximum(L, 1e-6)[:, None], unit(luck.normal(0, 1, 3))) * deep[:, None] * .5
            np.add.at(push, i, -q * (1 + fixed[j])[:, None]); np.add.at(push, j, q * (1 + fixed[i])[:, None])
            np.add.at(touch, i, 1); np.add.at(touch, j, 1); push /= np.maximum(np.sqrt(touch), 1)[:, None]
        # off the parts; whose middle is inside one goes back to its way, so that it comes out on the right side
        f, g = room(x); deep = rad * grow + .05 - f; wall = (deep > 0) & ~enters; lost = wall & (f < 0) & free[at]; back = line - x
        push[wall] += np.where(lost[wall, None], back[wall] * np.minimum(1, 1.2 / np.maximum(np.linalg.norm(back[wall], axis=1), 1e-6))[:, None], g[wall] * np.minimum(deep[wall], 1.0)[:, None])
        hard = WALL * ((touch > 0) | wall)
        if step % 10 == 0 and part > .3:        # where walls leave no room for the round its kind asks for, it bends as little as it can
            tight = maximum_filter1d(np.where(wall, deep, 0), 17) > .2
            least = np.where(tight, np.maximum(least * .96, floor), np.minimum(least * 1.004, asks))
        # into its drawn way: a round bundle to its middle, a flat one to its layer and between its edges
        v = line - x; v -= np.where(loose[:, None], 0, (v * e).sum(1)[:, None] * e)
        side, over, far = (v * across).sum(1), (v * through).sum(1), np.linalg.norm(v, axis=1)
        round_ = v * np.where(ok, np.maximum(1 - np.maximum(thick - rad, 0) / np.maximum(far, 1e-6), 0), 1)[:, None]
        layer_ = (np.sign(over) * np.maximum(np.abs(over) - high, 0))[:, None] * through + (np.sign(side) * np.maximum(np.abs(side) - np.maximum(half - rad, 0), 0) * 4 + .1 * side)[:, None] * across if flat.any() else 0
        # a steady pull, not a spring: else it bends the wire over its length
        v = np.where(flat[:, None], layer_, round_); v = np.where(loose[:, None], ((line - x) * e).sum(1)[:, None] * e, v)
        into = line - x
        v[held_] = (into * np.maximum(1 - np.maximum(thick - rad, 0) / np.maximum(np.linalg.norm(into, axis=1), 1e-6), 0)[:, None])[held_]
        v *= np.minimum(1, 1.5 / np.maximum(np.linalg.norm(v, axis=1), 1e-6))[:, None]
        # its bends and its length: taut by a light, even draw, or as long as is wanted
        b = x[mid + 1] - 2 * x[mid] + x[mid - 1]; d = x[seg + 1] - x[seg]; h = np.linalg.norm(d, axis=1)
        k = np.linalg.norm(b, axis=1); hp = np.zeros(n); hp[seg] = h
        most = (.5 * (hp[mid] + hp[mid - 1])) ** 2 / least[mid] * .93; b *= np.minimum(1, most / np.maximum(k, 1e-9))[:, None]
        # more wire is fed in where a bend beside a plug is too tight
        now = np.bincount(rope[seg], h, len(R))
        d *= (.5 * h + .5 * (now / count)[rope[seg]] + (-TAUT / LONG if want is None else (np.clip((want - now) / count * LONG / SLACK, -1, 1) * SLACK / LONG * np.maximum(1, 100 / count))[rope[seg]]))[:, None] / np.maximum(h, 1e-6)[:, None]
        sharp = np.zeros(n, bool); sharp[mid[(k > (.5 * (hp[mid] + hp[mid - 1])) ** 2 / (np.minimum(many[mid, 1] * SHARP, many[mid, 0] * .95) * wire[mid])) & (end[mid] < 45)]] = True
        d *= 1 + feed * (sharp[seg] | sharp[seg + 1])[:, None]
        # what touches is held off, not held back: along itself it goes on as it went
        slide = x - last_x; slide *= np.minimum(1, .3 / np.maximum(np.linalg.norm(slide, axis=1), 1e-9))[:, None]
        slide = .9 * (slide * t).sum(1)[:, None] * t; last_x = x
        rhs = STAY * (x + slide) + pull[:, None] * (x + v) + hard[:, None] * (x + push + slide) + HOLD * fixed[:, None] * stand
        rhs[mid - 1] += BEND * b; rhs[mid] -= 2 * BEND * b; rhs[mid + 1] += BEND * b; rhs[seg + 1] += LONG * d; rhs[seg] -= LONG * d
        x = solveh_banded(np.vstack([A2, A1, A0 + hard]), rhs, check_finite=False)
        if say and (step + 1) % max(1, steps // 4) == 0: say(f"  step {step + 1}: {time.time() - t0:.0f} s, moves {np.sort(np.linalg.norm(x - before, axis=1))[[-1, -200, -2000] if n > 2000 else [-1]].round(2)}, into parts {np.maximum(np.where(enters, 0, rad - room(x)[0]) - .3, 0).sum():.0f}")
        before = x
    return dict(x=x, first=first, rope=rope, rad=rad)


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


def curve(points):
    """The smooth line through a wire's points: every half mm a place, how sharply it bends there (1/mm), and how far along that is."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points, float); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    line = CubicSpline(far, p); u = np.linspace(0, far[-1], max(8, int(far[-1] / .5))); one, two = line(u, 1), line(u, 2)
    return line(u), np.linalg.norm(np.cross(one, two), axis=1) / np.maximum(np.linalg.norm(one, axis=1), 1e-9) ** 3, u


def points(L):
    """Each rope as its file keeps it: a point about every 2 mm."""
    from scipy.interpolate import CubicSpline
    for a, b in zip(L["first"], L["first"][1:]):
        p = L["x"][a:b]; p = np.vstack([p[:1], (p[:-2] + 2 * p[1:-1] + p[2:]) / 4, p[-1:]])
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        yield CubicSpline(far, p)(np.linspace(0, far[-1], max(5, int(far[-1] / 2)))).round(4)


def judge(lines):
    """How each wire lies, from its points: its tightest bend, in times its thickness, and where; how deep it stands in a part; its length. And which two stand in each other."""
    from scipy.spatial import cKDTree
    R, room, rows, cross = ropes(), Room(), [], []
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
            if v[m] > .1: cross.append((float(v[m]), a["s"]["cable"], b["s"]["cable"], a["y"][m].round().tolist()))
    return rows, sorted(cross, reverse=True)


def tight(L):
    """The ropes that bend tighter than their least."""
    return np.array([r["tight"] < BENDS[r["s"]["skin"]][1] * 1.02 for r in judge(points(L))[0]])


def to_cut(s, long):
    """mm that this rope's wires are cut to when it is drawn so long: a wire that is twisted goes round, then come its two ends, and what lies between the edge of the picture and the power box."""
    text = wiring.load(); loose = lambda e, held: held < 0 or any(k in e for k in ("camera", "contact block", "converter"))
    ends = sum(text["tails"] if loose(e, h) else text["spare"] for e, h in zip(s["ends"], s["held"]))
    return (long + (wiring.BENCH_TAIL - H.OUTSIDE if s["ends"][0] == "power box" else 0.0)) * math.hypot(1, math.pi * s["wire"] * s["turns"] / 100) + ends


def write(lines):
    """laid.json, from every rope's points."""
    out = {}
    for s, p in zip(ropes(), lines):
        y = curve(p)[0]; long = float(np.linalg.norm(np.diff(y, axis=0), axis=1).sum())
        one = out.setdefault(s["cable"], dict(cut=0, **({"not final": NOT_FINAL[s["cable"]]} if s["cable"] in NOT_FINAL else {}), wires=[]))
        one["cut"] = max(one["cut"], math.ceil(to_cut(s, long) / 10) * 10)
        one["wires"].append(dict(thick=round(s["d"], 2), way=p.tolist()))
    text = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"')
    (HERE / "laid.json").write_text(text + "\n", encoding="utf-8", newline="\n"); return out


if __name__ == "__main__":
    t = time.time()
    if "--same-parts" not in sys.argv: print("the parts round the cables:", field(), f"{time.time() - t:.0f} s")
    clear(); L = lay(900); want = 1.03 * np.array(lengths(L)) + 5
    # each takes up its slack, 3 % and 5 mm; what still bends too tightly has more, and comes to rest at the end
    for more, steps, feed in ((5, 300, .05), (5, 300, .05), (5, 300, .05), (0, 500, .03)):
        want = want + more * tight(L); L = lay(steps, begun=L["x"], longer=want, say=None, feed=feed)
    out = write(points(L))
    print(f"{len(out)} cables, {len(ropes())} ropes: laid.json, {time.time() - t:.0f} s")
