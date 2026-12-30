"""Does the printed skin keep clear of the arm it covers? Every piece (pieces.toml, their STEP files) against everything that is drawn: metal, joints,
screw heads, boards, plugs, wires, holds, cameras, tools and their holders. The arm as it is designed, with our own boards on it and each tool in turn.

Run:  python CAD/skin/try_skin.py                    (two minutes)
      python CAD/skin/try_skin.py "wrist 1" base     only the pieces with one of these words in their names

  still     what sits on the same link as a piece: nothing cuts into it, nor into the room a plug's wires need to turn away; 1.5 mm of air to our own boards;
            what gets hot keeps its distance; and where a hand has to get in once a piece is off (arm/bought.toml, "hand"), no other piece stands
  screws    each has the skin under its head and 3.5 mm of its thread in metal, in an insert's seat or in plastic, before its end; the light boards' and the fan's too. No head of a
            shell's screw stands in a wire or in anything else
  eyes      each eye for a cable tie is whole: a tie holds on to it
  inside    the light boards, the fan and the sensors with their plugs and wires lie in the skin, not on its outside, which nothing else here would notice
  edges     what shows on a flat face lies whole in it: a light's hole its own width from the face's edge, a slot too, a screw's or a pin's hole 3 mm, as the metal
            says where it is; in a strip too narrow for that, in its middle
  walls     none is thinner than it prints. So a hole that nobody meant is found as well: the wall round it runs out to nothing
  stands    on the printer, the way up that CAD/printing.toml gives, a tall piece has its weight over its foot; a low one may lean on its support
  turning   what a joint turns past a piece: 1.5 mm of air through the whole travel. One joint turns, the others stay in the zero pose (the elbow with
            the upper arm upright, as in CAD/travel.py). Each step is as long as the room that is left allows, so nothing slips through between two angles
  off       a piece comes off its link the way pieces.toml gives, past metal, boards, plugs in their places and holds, once what comes off before it is gone.
            Not wires, which bend, nor what stands on another link

Each place is given in the arm's frame and zero pose, as the piece is drawn. Not looked at: poses in which several joints are turned, where links that are not
neighbours can meet, nor the bench where only the arm's outer end comes to it. That is for the simulator, with load_model(skin="touched").
"""

from __future__ import annotations

import math
import sys
import tomllib
from collections import Counter
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FORWARD, TopAbs_REVERSED, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / p) for p in ("", "trials")]
import looked  # noqa: E402
import meshes  # noqa: E402
import mill  # noqa: E402
import outside  # noqa: E402
import room  # noqa: E402
import solids  # noqa: E402
import travel  # noqa: E402
from workers import side_by_side  # noqa: E402

AIR = 1.5                   # mm to what turns past, and to our own boards (docs/mechanics.md, "The skin")
CUTS = room.CUTS            # mm³: less is a touch
ROUNDING = .01              # mm: a gap drawn as 1.5 is one
FINE = 1.0                  # mm that anything moves between two looks where the room is nearly used up: a corner between them is at most 0.1 mm nearer
COARSE = 5.0                # degrees between two looks where it is too near already
IN_IT = ("light ", "fan", "temperature sensor", "wires, lights", "wires, fan", "wires, sensors")
ONE_LINE, TWO_LINES = 0.5, 0.95      # mm: a wall thinner than one line of the printer drops out; thinner than two (1.0) it is weak, and a large one breaks
MEANT = {"skin, forearm, front": (0.75, "four layers, on the bed, over the frame's strip")}     # a large thin place that is meant: how thin, and why it holds
SHOWS = {6.0: ("a light's hole", 6.0), 6.2: ("a screw's hole", 3.0), 10.0: ("a zero pin's hole", 3.0)}     # by its width, mm: what it is, and how far from the edge of its face. A slot: 3
TALL = 50.0                 # mm: a piece no higher than this on the printer may lean on its support
OPEN = .33                  # of all directions. From inside at most .23 are open, at the shoulder's edge over the gap to the base; from a wall's outside .45 or more
# what stands on the bench where only the arm's outer end comes, in poses with several joints turned: the bare metal can meet it as well
SIMULATED = (*travel.ON_THE_BENCH, *(f"holder of the {tool}" for tool in room.tool_change.HOLDERS["at"]))
FITTINGS = [f for f in solids.bought_items.FITTINGS if "boards" in f]


joints = lru_cache(solids.joints)            # read once


@lru_cache
def pieces():
    """The skin: name -> (link, solid)."""
    listed = tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]
    return {p["name"]: (link(p["on"]), solids.step(solids.CAD / f"{p['step']}.step")) for p in listed}


def link(on):
    return 0 if on == "bench" else int(on[1])


def _same(s):
    """What tells two shapes of one name apart: a wire is thicker with a tool on."""
    return s["name"], s["kind"], *(np.round(s[k], 2).tobytes() for k in ("at", "size", "ends", "points", "d") if k in s)


@lru_cache
def things():
    """Everything the skin has to keep clear of: [(name, link, its solids, the board as drawn or None, mm it is hot for)]."""
    out, seen = [(n, travel.LINK[n], [s], None, 0.0) for n, s in solids.parts().items()], set()
    for i, (n, j) in enumerate(joints().items(), 1):
        shapes = solids.joint_shapes(j)
        out += [(f"{n}'s body", i - 1, shapes["body"], None, 0.0), (f"{n}'s output", i, shapes["output"], None, 0.0)]
    out += [(n, on, solids.pieces(group), None, 0.0) for n, on, group in travel.heads()]
    out += [(n, 0, [s], None, 0.0) for n, s in room.holders()]
    for fitted in FITTINGS:
        for s, own in solids.bought(fitted):
            if (key := _same(s)) in seen:
                continue
            seen.add(key)
            drawn = s if "board" in s and "printed" not in s and room.ROOM not in s["name"] else None        # what stands in its plugs is not on the drawn board: that room counts itself
            out.append((s["name"], link(s["on"]), own, drawn, s["hot"] or 0.0))
            if s.get("bend"):
                out.append((f"{s['name']}, its wires turning away", link(s["on"]), [room.turns_away(s)], None, 0.0))
    return out


@lru_cache
def hands():
    """Where a hand has to get in: [(its name, link, what of the skin is off then, the room it needs)]."""
    listed = tomllib.loads((solids.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))["hand"]
    return [(h["name"], link(h["on"]), h["off"], solids.block(np.mean(h["box"], axis=0), np.eye(3), np.subtract(h["box"][1], h["box"][0]))) for h in listed]


def one_shape(solids_):
    """Several as one, to measure how near they are. Not for a volume: the pieces of a wire lie in one another, and what they share with a third then comes out wrong."""
    if len(solids_) == 1:
        return solids_[0]
    out, build = TopoDS_Compound(), BRep_Builder()
    build.MakeCompound(out)
    for s in solids_:
        build.Add(out, s)
    return out


def box(shape):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    low, high = b.CornerMin(), b.CornerMax()
    return np.array([[low.X(), low.Y(), low.Z()], [high.X(), high.Y(), high.Z()]])


def corners(b):
    return np.array([[b[i][0], b[j][1], b[k][2], 1.0] for i in (0, 1) for j in (0, 1) for k in (0, 1)])


def between(a, b):
    """The room between two boxes: no two things in them are nearer."""
    return float(np.linalg.norm(np.maximum(0.0, np.maximum(a[0] - b[1], b[0] - a[1]))))


def reach(a, b):
    """How near two solids are, and the place of it on the first. Nought if one cuts into the other."""
    near = BRepExtrema_DistShapeShape(a, b)
    p = near.PointOnShape1(1)
    return near.Value(), np.array([p.X(), p.Y(), p.Z()])


def place(p):
    return ", ".join(f"{v:.0f}" for v in p)


def span(b):
    return ", ".join(f"{axis} {low:.0f} to {high:.0f}" for axis, low, high in zip("xyz", *b))


def still(name):
    """What is wrong with a piece where it sits: sentences. And the names of what was looked at."""
    on, skin = pieces()[name]
    mine, cut, close, names = box(skin), {}, {}, set()
    for what, other, own, board, hot in things():
        if other != on:
            continue
        names.add(what)
        ask = max(hot, AIR if board and "seat" not in board else 0.0)          # what sits in the skin touches it
        for one in own:
            if between(mine, box(one)) >= max(ask, 1e-6):
                continue
            if board:
                one = solids.own_board(board)
            shared = BRepAlgoAPI_Common(skin, one).Shape()
            if (v := solids.volume(shared)) > CUTS:
                cut.setdefault(what, []).append((v, box(shared)))
            elif ask:
                d, p = reach(skin, one)
                if d < ask - ROUNDING:
                    close.setdefault(what, []).append((d, tuple(p), ask))
    for other, (at, s) in pieces().items():
        if at == on:
            names.add(other)
            if other > name and (v := solids.volume(shared := BRepAlgoAPI_Common(skin, s).Shape())) > CUTS:
                cut[other] = [(v, box(shared))]
    for what, at, off, one in hands():
        if at == on and name not in off and (v := solids.volume(shared := BRepAlgoAPI_Common(skin, one).Shape())) > CUTS:
            cut[f"the room of a hand at {what}"] = [(v, box(shared))]
    wrong = {}
    for what, found in close.items():
        d, p, ask = min(found)
        wrong[what] = f"{what} is {d:.2f} mm from it near {place(p)}; it needs {ask:g}"
    for what, found in cut.items():
        both = np.array([np.min([b[0] for _, b in found], 0), np.max([b[1] for _, b in found], 0)])
        wrong[what] = f"{sum(v for v, _ in found):.0f} mm³ of {what} in it: {span(both)}"
    return _once(wrong), names


def _once(found):
    """The blocks that keep a board's room all show the same board: one sentence for it."""
    out = {}
    for what, sentence in found.items():
        out.setdefault(sentence.replace(what, "it"), sentence)
    return list(out.values())


def turn(joint, degrees):
    """The 4 x 4 pose of a turn about a joint's axis, as it stands in the zero pose."""
    a, c = math.radians(degrees), np.array(joint["face"], float)
    x, y, z = np.array(joint["axis"], float)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    out = np.eye(4)
    out[:3, :3] = np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k
    out[:3, 3] = c - out[:3, :3] @ c
    return out


def seen_from(on, other, angles):
    """The pose of a link as one sees it who sits on another, with these joints turned."""
    out = np.eye(4)
    for n in range(min(on, other) + 1, max(on, other) + 1):
        out = out @ turn(joints()[f"J{n}"], angles.get(n, 0.0))
    return out if other > on else np.linalg.inv(out)


def rings(shape, pose, joint):
    """Each face of a solid, placed so, with the ring it sweeps round a joint's axis: (face, nearest and furthest from the axis, lowest and highest along it)."""
    along = int(np.argmax(np.abs(joint["axis"])))
    if abs(joint["axis"][along]) < 1 - 1e-9:
        raise ValueError(f"{joint['name']}'s axis lies along none of the arm's own")
    out, across = [], [i for i in range(3) if i != along]
    for face in solids.faces(shape):
        low, high = box(face.Moved(TopLoc_Location(solids.move(pose)))) - np.array(joint["face"], float)
        out.append((face, math.hypot(*(max(0.0, low[i], -high[i]) for i in across)), math.hypot(*(max(-low[i], high[i]) for i in across)), low[along], high[along]))
    return out


def facing(mine, theirs):
    """Of two solids' faces those that come near one of the other's somewhere in a turn, and how far from the axis the outermost of either is; None if none does."""
    ring = lambda faces: np.array([f[1:] for f in faces]).T[:, :, None]
    a, b = ring(mine), ring(theirs).transpose(0, 2, 1)
    gap = np.hypot(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1])), np.maximum(0, np.maximum(a[2] - b[3], b[2] - a[3])))
    near = gap < AIR + FINE
    if not near.any():
        return None
    a, b = ([f for f, any_ in zip(faces, near.any(k)) if any_] for faces, k in ((mine, 1), (theirs, 0)))
    return one_shape([f[0] for f in a]), one_shape([f[0] for f in b]), max(1.0, min(max(f[2] for f in a), max(f[2] for f in b)))


def turning(job):
    """What comes too near a piece as one joint turns: sentences. And the names of what was looked at."""
    name, n = job
    on, skin = pieces()[name]
    joint, wrong, names = joints()[f"J{n}"], {}, set()
    low, high = joint["limit"]
    also = {2: -90.0} if n == 3 else {}
    mine = rings(skin, seen_from(n - 1, on, also), joint)
    others = [(w, at, own, board) for w, at, own, board, _ in things()] + [(w, at, [s], None) for w, (at, s) in pieces().items()]
    for what, other, own, board in others:
        if (on < n) == (other < n) or (on and what.startswith(SIMULATED)):
            continue
        names.add(what)
        if what in pieces() and what < name:
            continue                                        # looked at from the other piece
        one = one_shape(own)
        if met := facing(mine, rings(one, seen_from(n - 1, other, also), joint)):
            a, b, far = met
            skin_box, edge = box(a), corners(box(b))
            angle, before, bad = low, False, []             # bad: stretches of the travel, each with its nearest look
            while True:
                pose = seen_from(on, other, {**also, n: angle})
                there, put = edge @ pose.T, TopLoc_Location(solids.move(pose))
                d = between(skin_box, np.array([there[:, :3].min(0), there[:, :3].max(0)]))
                if d < AIR + FINE or angle == low:          # at the start whole: whatever gets inside later goes through a face
                    d, p = reach(skin, one.Moved(put)) if angle == low else reach(a, b.Moved(put))
                    if board and d < AIR - ROUNDING:        # its room is touched: is the board itself?
                        d, p = reach(skin, solids.own_board(board).Moved(put))
                near = d < AIR - ROUNDING
                if near:
                    look = (d, angle, tuple(p))
                    bad = [*bad[:-1], (bad[-1][0], angle, min(bad[-1][2], look))] if before else [*bad, (angle, angle, look)]
                before = near
                if angle >= high:
                    break
                angle = min(high, angle + (COARSE if near else math.degrees(max(d - AIR, FINE) / far)))
            if bad:
                wrong[what] = bad
    out = []
    for what, found in wrong.items():
        d, at, p = min(f[2] for f in found)
        where = " and ".join(f"at {a:+.0f}°" if b - a < .5 else f"from {a:+.0f}° to {b:+.0f}°" for a, b, _ in found)
        out.append(f"J{n} turns {what} {'into it' if d < 1e-6 else f'past it at {d:.2f} mm'} at {at:+.0f}°, near {place(p)}; it needs {AIR:g} and has less {where}")
    return out, names


@lru_cache
def ways():
    """How each piece comes off: name -> (its moves one after the other, the beginnings of the names of what is off before it)."""
    listed = tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]
    return {p["name"]: (p["off"], tuple(p.get("after", ()))) for p in listed if "off" in p}


def coming_off(name):
    """What a piece meets on its way off: sentences. A ray goes out from every place of its surface that leads, as far as the move is long; it begins a little inside, so that what only slides past does not count."""
    if name not in ways():
        return []
    (on, skin), (moves, gone) = pieces()[name], ways()[name]
    others = [(w, one_shape([solids.own_board(board)] if board else own)) for w, at, own, board, _ in things() if at == on and not w.startswith(("wires", "light", "fan", *gone)) and "wires turning" not in w]
    others += [(w, s) for w, (at, s) in pieces().items() if at == on and w != name and not w.startswith(gone)]
    model, data = meshed([s for _, s in others])
    points, out, _ = _spread(np.array(mill.triangles(skin)), 1.0)
    moved, wrong, hit = points - 0.3 * out, {}, np.zeros(1, np.int32)
    for move in moves:
        far = float(np.linalg.norm(move))
        way = np.array(move, float) / far
        for p in moved[out @ way > 0.05]:
            if 0.3 < (d := mujoco.mj_ray(model, data, p, way, None, 1, -1, hit)) < far:           # nearer it lies on it, and "still" looks at that
                wrong.setdefault(others[hit[0]][0], []).append((d, tuple(p + d * way)))
        moved = moved + move
    return [f"it does not come off: it meets {what} after {min(met)[0]:.0f} mm, near {place(min(met)[1])}" for what, met in wrong.items()]


def ring(at, way, start, end, inner, outer):
    a, b = at + start * way, at + end * way
    return solids.cut(solids.cylinder(a, b, 2 * outer), solids.cylinder(a - way, b + way, 2 * inner))


def filled(where, among):
    """Which of these takes the most of a ring, and what share of it."""
    around, whole = box(where), solids.volume(where)
    return max(((solids.volume(BRepAlgoAPI_Common(where, s).Shape()) / whole, n) for n, s in among if between(around, box(s)) <= 0), default=(0.0, None))


def holds(section):
    """What is wrong with the screws of a section: (the piece under the head, sentence); how many there are; and how many heads and inserts each piece has, by ("screws" or "inserts", piece)."""
    kf = outside.kf
    skin, metal = [(n, s) for n, (_, s) in pieces().items()], list(solids.parts().items())
    if section == "seats":
        all_, seat = [(name, np.array(p, float), np.array(w, float), long) for name, p, w, long in kf.seat_screws()], False
    else:
        all_, seat = [(None, np.array(p, float), np.array(w, float), 10.0) for p, w in kf.SECTIONS[section][2]()], True
    wrong, count = [], Counter()
    fitted = [(n, s, room.bound(s)) for n, _, own, *_ in things() for s in own if room.ROOM not in n and "wires turning" not in n]
    for name, at, way, long in all_:
        way = way / np.linalg.norm(way)
        if seat and (hit := room.cuts(solids.cylinder(at - 3.0 * way, at, 5.5), fitted)):
            wrong.append((f"skin, {section}", f"the head of the screw at {place(at)} stands in {hit}"))
        share, under = filled(ring(at, way, 0.0, 0.8, 1.8, 2.9), skin) if seat else (1.0, None)
        if share < .7:
            wrong.append((under, f"nothing under the head of the screw at {place(at)}"))
        others = [(n, s) for n, s in skin + metal if n != under]
        takes = lambda inner, outer: next((n for start in np.arange(2.0, long - 3.4, .5) for share, n in [filled(ring(at, way, start, start + 3.5, inner, outer), others)] if share >= .8), None)
        thread, insert = takes(1.5, 2.2), takes(2.4, 3.4)
        if seat:
            count.update([("screws", under)] + [("inserts", insert)] * (not thread and insert is not None))
        if not (thread or insert):
            wrong.append((under or name, f"the screw at {place(at)} bites into nothing"))
    return wrong, len(all_), count


def eyes():
    """The eyes for cable ties of which something is cut away: list of sentences, and how many there are."""
    of, wrong, many = outside.kf, [], 0
    for section, walls in (("base", of.base_ties()), ("shoulder", of.shoulder_ties()), ("upper arm", of.body_ties()), ("forearm", of.fore_ties())):
        shells = [s for n, (_, s) in pieces().items() if n.startswith(f"skin, {section}")]
        for w in walls:
            many += 1
            there = [max(solids.volume(BRepAlgoAPI_Common(s, part.shape()).Shape()) for s in shells) / solids.volume(part.shape()) for part in w.eye()]
            if min(there) < .95:
                wrong.append(f"skin, {section}: of the eye for a tie at {place(w.at)} only {min(there):.0%} of its bar or of what carries it is there")
    return wrong, many


@lru_cache
def scene():
    """All of the skin and the metal in the zero pose."""
    return meshed([s for _, s in pieces().values()] + list(solids.parts().values()))


def meshed(shapes):
    """Solids as MuJoCo has them, each with its number: the model and its data."""
    mesh, geom = [], []
    for i, solid in enumerate(shapes):
        v, f = np.unique(meshes.triangles(solid, .2, .4).reshape(-1, 3).round(3), axis=0, return_inverse=True)
        f = f.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        mesh.append(f'<mesh name="m{i}" inertia="shell" vertex="{" ".join(f"{x:.3f}" for x in v.ravel())}" face="{" ".join(map(str, f.ravel()))}"/>')
        geom.append(f'<geom type="mesh" mesh="m{i}"/>')
    model = mujoco.MjModel.from_xml_string(f'<mujoco><asset>{"".join(mesh)}</asset><worldbody>{"".join(geom)}</worldbody></mujoco>')
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    return model, data


def open_at(points):
    """For each of these points, [(x, y, z)] in the arm's zero pose, the share of all directions in which neither skin nor metal is in the way, 0 to 1. What lies in the skin stays under OPEN."""
    model, data = scene()
    i = np.arange(300) + .5                             # directions evenly all round
    down, round_ = 1 - 2 * i / len(i), math.pi * (1 + 5 ** .5) * i
    ways = np.stack([np.cos(round_) * np.sqrt(1 - down ** 2), np.sin(round_) * np.sqrt(1 - down ** 2), down], 1)
    hit = np.zeros(1, np.int32)
    return [sum(mujoco.mj_ray(model, data, np.array(p, float), w, None, 1, -1, hit) < 0 for w in ways) / len(ways) for p in points]


def inside():
    """The skin's own electrics that can be seen from too many directions: list of sentences, and how many were looked at."""
    wrong, many = [], 0
    for s in solids.bought_items.shapes({"boards"}):
        if not s["name"].startswith(IN_IT):
            continue
        many += 1
        at = [a + (b - a) * t for a, b in zip(s["points"], s["points"][1:]) for t in (0, .33, .67, 1)] if s["kind"] == "wire" else [s["at"] if "at" in s else sum(s["ends"]) / 2]
        open_, k = max((v, k) for k, v in enumerate(open_at(at)))
        if open_ > OPEN:
            wrong.append(f"{s['name']} lies outside the skin at {place(at[k])}: {open_:.0%} of all directions are open")
    return wrong, many


def _parts(shape, kind):
    e, out = TopExp_Explorer(shape, kind), []
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def _line(edge):
    """Points along an edge, half a millimetre apart."""
    c = BRepAdaptor_Curve(TopoDS.Edge(edge))
    along = lambda n: np.array([(p.X(), p.Y(), p.Z()) for p in (c.Value(t) for t in np.linspace(c.FirstParameter(), c.LastParameter(), n))])
    return along(max(3, int(np.linalg.norm(np.diff(along(9), axis=0), axis=1).sum() / .5)))


def edges(name):
    """What shows on a piece's flat faces too near to an edge of its face, or across it: sentences, and how many were looked at."""
    skin, wrong, many, beside, across = pieces()[name][1], [], 0, {}, []
    faces = [(TopoDS.Face(f), BRepAdaptor_Surface(TopoDS.Face(f))) for f in solids.faces(skin)]
    which = lambda e: hash(e.Oriented(TopAbs_FORWARD))
    for f, a in faces:
        wide = round(2 * a.Cylinder().Radius(), 1) if a.GetType() == GeomAbs_Cylinder else None
        for e in _parts(f, TopAbs_EDGE):
            beside.setdefault(which(e), set()).update([wide] if wide in SHOWS else [])
    for f, a in faces:
        if a.GetType() != GeomAbs_Plane or not (mine := [w for w in _parts(f, TopAbs_WIRE)]):
            continue
        outer = BRepTools.OuterWire_s(f)
        rim = [(_line(e), beside[which(e)]) for e in _parts(outer, TopAbs_EDGE)]
        def notch(p):                                                   # open to the edge on purpose: its two sides lead straight out from the round end
            chord, sides = p[-1] - p[0], [q[-1] - q[0] for q, w in rim if not w and min(np.linalg.norm(q[i] - p[j]) for i in (0, -1) for j in (0, -1)) < .01]
            return len(sides) == 2 and all(abs(v @ chord) < .05 * np.linalg.norm(v) * np.linalg.norm(chord) for v in sides)
        found = [(p, min(w), 0.0, 0.0) for p, w in rim if w and np.ptp(p, axis=0).max() < 13 and not notch(p)]                  # cut through by the face's own edge
        edge = np.vstack([p for p, _ in rim])
        for w in mine:
            lines = _parts(w, TopAbs_EDGE)
            p = np.vstack([_line(e) for e in lines])
            if w.IsSame(outer) or np.ptp(p, axis=0).max() > 45:
                continue
            wide, d = min((k for e in lines for k in beside[which(e)]), default=None), np.linalg.norm(p[:, None] - edge[None], axis=2)
            i, j = np.unravel_index(d.argmin(), d.shape)
            to = (edge[j] - p[i]) / max(d[i, j], 1e-9)                  # and how much room there is on the side opposite
            q = edge - (p.max(0) + p.min(0)) / 2
            other = q[np.linalg.norm(q - np.outer(q @ to, to), axis=1) < 2.0] @ -to
            found.append((p, wide, float(d[i, j]), float(other[other > 0].min(initial=99.0) + (p @ to).min() - (p.max(0) + p.min(0)) / 2 @ to)))
        n = a.Plane().Axis().Direction()
        n = np.array([n.X(), n.Y(), n.Z()]) * (-1 if f.Orientation() == TopAbs_REVERSED else 1)
        for p, wide, near, far in found:
            if open_at([p.mean(0) + n])[0] < OPEN or (not near and any(np.linalg.norm(p.mean(0) - q) < 12 for q in across)):
                continue
            many, across = many + 1, across + [p.mean(0)] * (not near)
            what, ask = SHOWS.get(wide, ("a slot", 3.0))
            if near < ask - .05 and not (near and near + far < 2 * ask and abs(near - far) < 1.0):
                wrong.append(f"{what} near {place(p.mean(0))} " + (f"is {near:.1f} mm from the edge of its face; it needs {ask:g}" if near else "cuts the edge of its face"))
    return wrong, many


def _spread(triangles, step=0.35):
    """Points about `step` apart on a mesh, the way out at each, and the area each stands for."""
    n = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    area = np.linalg.norm(n, axis=1)
    t, n, area = triangles[area > 1e-9], n[area > 1e-9] / area[area > 1e-9, None], area[area > 1e-9] / 2
    many, dice = np.maximum(1, np.ceil(area / step ** 2)).astype(int), np.random.default_rng(1)
    i, (u, v) = np.repeat(np.arange(len(t)), many), dice.random((2, many.sum()))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    return t[i, 0] + u[:, None] * (t[i, 1] - t[i, 0]) + v[:, None] * (t[i, 2] - t[i, 0]), n[i], (area / many)[i]


def walls(name):
    """Where a piece is thinner than it prints. A hole that nobody meant has a wall round it that runs out to nothing, so this finds it: a hole that is meant has whole walls."""
    at, out, area = _spread(np.array(mill.triangles(pieces()[name][1])))
    near, thick = cKDTree(at), np.full(len(at), 9.0)
    for k in range(0, len(at), 100_000):
        across = near.query_ball_point(at[k:k + 100_000] - out[k:k + 100_000] * TWO_LINES / 2, TWO_LINES / 2 + 0.15)
        i, j = np.repeat(np.arange(len(across)), [len(a) for a in across]) + k, np.concatenate([np.array(a, int) for a in across])
        d = at[j] - at[i]
        through = -(d * out[i]).sum(1)
        facing_ = (through > 0.005) & (through < TWO_LINES) & (np.linalg.norm(d + through[:, None] * out[i], axis=1) < 0.35) & ((out[i] * out[j]).sum(1) < -0.9)
        np.minimum.at(thick, i[facing_], through[facing_])
    thin, wrong = np.flatnonzero(thick < TWO_LINES), []
    if len(thin):
        pairs = cKDTree(at[thin]).query_pairs(1.0, output_type="ndarray")
        spots = connected_components(csr_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(thin),) * 2), directed=False)[1]
        for k in range(spots.max() + 1):
            those = thin[spots == k]
            for limit, most, what in ((ONE_LINE, 1.5, "drops out of the print, or is a hole nobody meant"), (TWO_LINES, 200.0, "breaks off")):
                size = area[those[thick[those] < limit]].sum() / 2
                if size > most and not (limit == TWO_LINES and thick[those].min() > MEANT.get(name, (9.0,))[0]):
                    wrong.append(f"{size:.0f} mm² of its wall near {', '.join(f'{v:.0f}' for v in at[those].mean(0))} are thinner than {limit} mm: that {what}")
    return wrong


def stands(name):
    """How far a tall piece's weight lies inside its foot on the printer, mm, less than nought outside it. None for a low one."""
    way = next((p["up"] for p in tomllib.loads((solids.CAD / "printing.toml").read_text(encoding="utf-8")).values() if p.get("name") == name), None)
    if way is None:
        return -math.inf
    k, side, shape = "xyz".index(way[1]), 1 if way[0] == "+" else -1, pieces()[name][1]
    t, flat, of = mill.triangles(shape), [i for i in range(3) if i != k], GProp_GProps()
    up = t[..., k] * side
    if up.max() - up.min() < TALL:
        return None
    BRepGProp.VolumeProperties_s(shape, of)
    middle = np.array(of.CentreOfMass().Coord())[flat]
    foot = ConvexHull(t[up.max(1) < up.min() + 0.02].reshape(-1, 3)[:, flat])
    return float(-(foot.equations[:, :2] @ middle + foot.equations[:, 2]).max())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words, bad = sys.argv[1:], 0
    listed = [n for n in pieces() if not words or any(w in n for w in words)]
    there = lambda boards: {s["name"] for f in solids.bought_items.FITTINGS if ("boards" in f) == boards for s in solids.bought_items.shapes(f)}
    without = {n: "only there without our boards" for n in (there(False) - there(True)) & set(looked.things())}
    numbers = range(1, len(joints()) + 1)
    with side_by_side(8) as pool:
        sits = {n: pool.submit(still, n) for n in listed}
        turns = {(n, j): pool.submit(turning, (n, j)) for j in numbers for n in listed}
        screws = {k: pool.submit(holds, k) for k in ([*outside.kf.SECTIONS, "seats"] if not words else [])}
        thin = {n: pool.submit(walls, n) for n in listed}
        offs = {n: pool.submit(coming_off, n) for n in listed}
        near = {n: pool.submit(edges, n) for n in listed}
        foot = {n: pool.submit(stands, n) for n in listed}
        whole = [(pool.submit(eyes), "eyes for cable ties", "whole"), (pool.submit(inside), "light boards, fan, sensors, their plugs and wires", "inside the skin")] if not words else []
        for n in listed:
            bench = {m for m in SIMULATED if pieces()[n][0] and any(w.startswith(m) for w in looked.things()) and not any(w.startswith(m) for w in without)}
            but = without | {f"{m}*": "on the bench, for the simulator" for m in bench}
            left = looked.Looked("held against it", {*looked.things(), *looked.parts(), *(f"{j}'s {k}" for j in looked.joints() for k in ("body", "output")), *(m for m in pieces() if m != n)}, but)
            wrong, names = sits[n].result()
            left.at(*names)
            for j in numbers:
                more, names = turns[n, j].result()
                wrong = wrong + more
                left.at(*names)
            wrong = wrong + left.missing() + thin[n].result() + offs[n].result() + near[n].result()[0]
            bad += len(wrong)
            print(f"  {'FAIL' if wrong else 'pass'}  {n}" + ("" if wrong else ": clear of everything, still, turning and coming off, no wall too thin"), flush=True)
            for w in wrong:
                print(f"        FAIL  {n}: {w}")
    print(f"  look  {sum(near[n].result()[1] for n in listed)} holes and slots that show, {sum(len(near[n].result()[0]) for n in listed)} of them too near an edge of their face")
    tall = {n: d for n in listed if (d := foot[n].result()) is not None}
    if tall:
        tips, least = [n for n, d in tall.items() if d < 0], min(tall, key=tall.get)
        bad += len(tips)
        print(f"  {'FAIL' if tips else 'pass'}  {len(tall)} tall pieces on the printer" + ("" if tips else f": each has its weight over its foot, the nearest to its edge {least}, {tall[least]:.1f} mm"))
        for n in tips:
            print(f"        FAIL  {n}: " + ("CAD/printing.toml does not say how it lies" if tall[n] == -math.inf else f"its weight lies {-tall[n]:.0f} mm outside its foot, as CAD/printing.toml lays it"))
    if screws:
        found = [s.result() for s in screws.values()]
        loose = [w for wrong, *_ in found for w in wrong]
        drawn = sum((c for *_, c in found), Counter())
        for p in tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
            loose += [(p["name"], f"pieces.toml says {p[what]} {what}, drawn are {drawn[what, p['name']]}") for what in ("screws", "inserts") if p[what] != drawn[what, p["name"]]]
        bad += len(loose)
        print(f"  {'FAIL' if loose else 'pass'}  {sum(n for _, n, _ in found)} screws of the skin, its light boards and its fan" + ("" if loose else ": each has its seat and bites"))
        for n, w in loose:
            print(f"        FAIL  {n}: {w}")
    for job, what, good in whole:
        out, many = job.result()
        bad += len(out)
        print(f"  {'FAIL' if out else 'pass'}  {many} {what}" + ("" if out else f": all {good}"))
        for w in out:
            print(f"        FAIL  {w}")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
