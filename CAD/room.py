"""Has everything bought its place on the drawn parts? (arm/bought.toml against the STEP files, zero pose)

Run:  python CAD/room.py          (some minutes)

  place    nothing bought cuts into a drawn part, a joint, a screw head or another bought thing, and nothing hangs in the air.
           With each tool and camera. Wires too: they may only run into plugs, clamps and boards
  plugs    each plug on a joint's back comes straight out with the covers off, its neighbours still in; with the
           covers on, its wires have the room they need behind it to turn away. One without a latch has its wire held within 30 mm
  mount    with the lock ring turned open a tool comes straight off the flange; with it shut the ring holds all three screws
  heat     what gets hot keeps its distance from everything but its own mount
  sight    the wrist camera sees what the tool works on: nothing stands between, and it is well inside the picture
  edges    no wire lies against a sharp edge of the metal
  hands    nothing of the arm stands where a hand has to get in once the skin is off

Not looked at: whether fingers or a tool reach a plug, and how wires move when the joints turn (arm/wiring.py).
A plug may stand in its own joint's back, where its socket is.
"""

from __future__ import annotations

import re
import sys
import tomllib

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import dims
import looked
import solids
from screws import HEAD_HIGH, HOLDERS
import travel
from solids import bought_items

sys.path.append(str(solids.REPO / "sim" / "apps"))
import tool_change  # noqa: E402
from workers import side_by_side  # noqa: E402

# what the wrist camera has to see, in the frame of bought.toml: between the gripper's fingers and in front of them; and the line just printed, 3 mm from
# the nozzle's middle on the camera's side, from the tip of the nozzle that is fitted
SEE = {"gripper": ("gripper", [(0.0, 0.0, 121.0), (8.0, 0.0, 116.0), (0.0, 0.0, 154.0)]), "hotend": ("nozzle", [(2.1, 2.1, 0.0)])}
VIEW = .8               # of the way from the middle of the picture to its edge, sideways and upwards
CUTS = .5               # mm³: less is a touch
WIRES_ENTER = ("plug", "wire clamp", "wire saddle", "wire strap", "wire clip", "wire cradle", "earth lug", "forearm board", "contact block", "cable tie, ",
               "wires")      # by their names
FOOT = ", standoff"         # what a board stands on
ROOM, PINS = bought_items.ROOM, bought_items.PINS
UNDER = ("T board carrier", "board tray", "forearm board, standoff")        # the room for the pins below an outline, and what may stand in it: CAD/carriers/try_carriers.py looks how
HELD = .3               # mm: nearer than this counts as standing on it
TIED = 30.0             # mm along its wire: a plug without a latch, hung on more wire than this, shakes loose
SHARP, TOUCHES = 70.0, .6       # an edge whose faces turn by more than this many degrees; nearer than this, mm, a wire may rub on it
WAY_OUT, STEP = 16.0, 1.0       # mm a tool is drawn off, and how finely that is tried
ONE_PIECE = ("gripper, body",)   # a printed part of ours that is several boxes here, which may reach into each other
# what stands on or in one another by design
TOGETHER = [("extruder", "hotend, heater"), ("hotend, heater", "nozzle"), ("hotend, heater, lower", "nozzle"), *(("hotend, heater", f"hotend, wires, to the {n}") for n in ("heater", "sensor")),
            *(("tool plate", f"tool plate, lobe {i}") for i in range(1, 10)),
            *((f"tool plate, shoulder screw {i}, head", "lock ring") for i in (1, 2, 3)),            # they pull it back by 0.2 as it is shut, and it is drawn unbent
            *((f"lock pad {i}", "lock ring") for i in (1, 2, 3)),          # a pad's screw hole is taken as full, up to its slant's higher side. sim/shapes_check.py holds the ring against the drawn pads
            ("hotend, heater", "hotend, heater, lower"), ("hotend, heater, Rapido's", "hotend, heater, Rapido's, lower"), ("hotend, heater, Rapido's, lower", "nozzle"), ("hotend, heater, Rapido's", "nozzle"), ("hotend, heater, Rapido's", "hotend, Rapido, heatsink"),
            *(("hotend, heater, Rapido's", f"hotend, wires, to the Rapido's {n}") for n in ("heater", "sensor")), ("hotend, Rapido, heatsink", "hotend, Rapido, tube's coupling"), ("hotend, Rapido, heatsink", "hotend, Rapido block, shelf"),
            *(("hotend, Rapido, heatsink", f"hotend, Rapido block, {n}") for n in ("back", "front", "fan's side", "air's side")),        # it hangs in a round bore, which the walls' boxes do not show
            *((f"hotend, power board, room for its plugs, {side}", f"hotend, wires, {n}") for side, n in (("top", "24 V from the tube"), ("right", "to the Rapido's heater"), ("left", "to the Rapido's sensor"), ("left", "to the Rapido's fan"),
                                                                                                  ("left", "to the extruder on the mast"))),
            ("hotend, heatsink fan, Rapido's", "hotend, wires, to the Rapido's fan"),
            *((f"hotend, tube's cable tie {i}", n) for i in (1, 2) for n in ("filament path, tube at the extruder", "hotend, plate, tube's hold")), ("filament path, tube at the extruder, bare", "hotend, Rapido, tube's coupling"), ("filament path, spool holder, hold of the tube's end", "filament path, spool holder, tube's end"),
            *(("hotend, power board" + room, f"hotend, wires, {n}") for n, room in (("from the tool plate", ", room for its plugs, right"), ("to the heater", ", room for its plugs, right"),
              *((n, ", room for its plugs, left") for n in ("to the sensor", "to the motor", "to the heatsink fan", "to the cooling fan")))),
            ("hotend, cooling fan", "hotend, wires, to the cooling fan"),
            *(("gripper, body, board's tongue", f"gripper, {n}") for n in ("motor", "board")), *((f"gripper, body, {n} tongue, hold", "gripper, motor") for n in ("board's", "supply's")), *(("gripper, plug", f"gripper, {w}") for w in ("wires", "wires, to the motor", "wires, 24 V to the motor")), *(("gripper, body, supply's tongue", f"gripper, {n}") for n in ("motor", "supply board")),
            *((f"gripper, spring {k}, rod", n) for k in "+-" for n in (f"gripper, spring {k}", f"gripper, finger {k}, spring's lug")),
            *(("gripper, wires, to the motor", f"gripper, wires{w}") for w in ("", ", 48 V to its supply", ", 24 V to the motor")),             # out of one slot, and into one plug
            *(("gripper, supply board, room for its parts", f"gripper, wires, {w}") for w in ("48 V to its supply", "24 V to the motor")), *(("cable tie, gripper motor's 24 V", f"gripper, wires, {w}") for w in ("48 V to its supply", "24 V to the motor")), ("gripper, board, plug in", "gripper, wires"),
            ("wire strap, wrist bracket 1, tongue", "wire strap, wrist bracket 1, ties"),
            ("wire clamp, base, cheeks", "cable tie, J1's plug"), ("wire clamp, base, tongue", "cable tie, J1's plug"), ("wire cradle, wrist bracket 2, finger", "cable tie, J6's plug"),
            *(("cable tie, gripper motor's plug", f"gripper, {w}") for w in ("wires", "wires, to the motor")), ("cable tie, touch probe's cable", "touch probe, wires"), *((f"touch probe, foot, {a}", f"touch probe, {b}") for a in ("base", "core") for b in ("shank", "foot, its two side screws' heads")),
            ("touch probe, body", "touch probe, wires"), ("touch probe, plug", "touch probe, wires"), *(("clamp's resistor", f"clamp's resistor, tag {i}") for i in (1, 2)),
            ("wire saddle, shoulder bracket", "wire saddle, shoulder bracket, tail"), *((f"wire saddle, shoulder bracket{a}", "wire saddle, shoulder bracket, ears") for a in ("", ", tail")),
            ("tool plate", "pad board")]            # it lies in a recess that the plate's outline does not show


def bound(shape, more=0.0):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    b.Enlarge(more)
    return b


def holders():
    """Every tool's holder where it stands, on the bench and on the base plate: (name, solid)."""
    drawn = solids.tool_parts()
    for tool in (*tool_change.HOLDERS["at"], tool_change.HOLDERS["on_base"]):
        (made, posts, top), at = tool_change.holder_parts(tool), tool_change.holder_at(tool)
        for what, part, by in made:
            yield f"holder of the {tool}, {what}", solids.placed(solids.moved(drawn[part], by), at)
        for i, (x, y) in enumerate(posts, 1):
            yield f"holder of the {tool}, screw {i}", solids.placed(solids.cylinder([x, y, top], [x, y, top + HEAD_HIGH[13.0]], 13.0), at)


def strips():
    """The steel strips under the bench top, where they lie: (name, solid). Two under the base plate, one under the foot of each holder and under the mast's."""
    drawn, low = solids.tool_parts()["bench strip"], -dims.BENCH_TOP - dims.BENCH_STRIP[2]
    for side in (-1, 1):
        yield f"bench strip, base plate, {'open side' if side < 0 else "upper arm's side"}", solids.moved(drawn, (0, side * dims.HOLD_DOWN_NEAR, low))
    under = solids.moved(drawn, (*np.mean(dims.HOLDER_BOLTS, axis=0), low))
    for what, at in feet():
        yield f"bench strip, {what}", solids.placed(under, at)


def feet():
    """Where each foot of a holder stands on the bench: (what stands on it, its frame)."""
    yield from ((f"holder of the {tool}", tool_change.holder_at(tool)) for tool in tool_change.HOLDERS["at"])
    at, axes = bought_items.all_frames()["mast's foot"]
    yield "mast", np.block([[axes, at[:, None]], [0, 0, 0, 1]])


def holder_screws():
    """The M8 of screws.HOLDERS where they sit: name -> [(the point under its head, the way it goes in)]."""
    out, (_, _, _, _, thick) = {n: [] for n in HOLDERS}, dims.HOLDER_FOOT

    def add(name, at, places, high, way):
        out[name] += [(at[:3, :3] @ [x, y, high] + at[:3, 3], at[:3, :3] @ [0.0, 0.0, way]) for x, y in places]
    for tool in (*tool_change.HOLDERS["at"], tool_change.HOLDERS["on_base"]):
        (_, posts, top), at = tool_change.holder_parts(tool), tool_change.holder_at(tool)
        on_base = tool == tool_change.HOLDERS["on_base"]
        add("touch probe's holder, plate to its posts" if on_base else "tools' holders, plate and foot to the posts", at, posts, top, -1)
        if not on_base:
            add("tools' holders, plate and foot to the posts", at, posts, dims.POST_HEAD_SINK, 1)
            add("tools' holders to the bench", at, dims.HOLDER_BOLTS, thick, -1)
    at = dict(feet())["mast"]
    add("mast to its foot", at, [dims.MAST_HOLE], dims.POST_HEAD_SINK, 1)
    add("mast's foot to the bench", at, dims.HOLDER_BOLTS, thick, -1)
    head = next(s for s in bought_items.shapes() if s.get("printed") == "camera head mast")
    hole = next(h for h in solids.Probe(solids.own_board(head)).rounds() if abs(2 * h["r"] - dims.POST_SCREW_HOLE) < .05)
    out["mast's camera head to the mast"].append((hole["at"] + [0, 0, hole["height"] / 2], np.array([0.0, 0.0, -1.0])))
    return out


def fixed():
    """The drawn parts, the joints and the tools' holders: (name, solid, box)."""
    out = list(solids.parts().items())
    for n, j in solids.joints().items():
        out += [(n, s) for group in solids.joint_shapes(j).values() for s in group]
    out += [(n, one) for n, _, group in travel.heads() for one in solids.pieces(group)]
    out += list(holders())
    return [(n, s, bound(s)) for n, s in out]


def cuts(solid, others, least=CUTS):
    """The first of these a solid cuts into, with the volume and the middle of the solid; None if it is clear."""
    box = bound(solid)
    for name, s, b in others:
        if not box.IsOut(b):
            v = solids.common(solid, s)
            if v > least:
                low, high = box.CornerMin(), box.CornerMax()
                return f"{name} ({v:.0f} mm³, near {(low.X() + high.X()) / 2:.0f}, {(low.Y() + high.Y()) / 2:.0f}, {(low.Z() + high.Z()) / 2:.0f})"
    return None


def held(items, around):
    """What stands on nothing: not on a drawn part, a joint, the bench or another thing that does. Wires hold nothing but what says that it hangs on one, nor does room
    that is only kept free."""
    rear, front = bought_items.bench()
    firm = [(o, bound(o, HELD)) for _, o, _ in around] + [(b, bound(b, HELD)) for b in [solids.box([*rear, -dims.BENCH_TOP], [*front, 0])]]
    left = [(s["name"], solids.own_board(s) if "board" in s else pieces[0]) for s, pieces in items if not bought_items.is_wire(s["name"]) and s["kind"] != "wire" and ROOM not in s["name"]
            and not s["name"].startswith("cable tie, ") and "seat" not in s and "hangs" not in s]   # they sit on wires, or in the skin, which skin/try_skin.py looks at
    wires = {(s["name"], s["on"]): pieces for s, pieces in items if s["kind"] == "wire"}
    loose = [s["name"] for s, pieces in items if "hangs" in s and not any(BRepExtrema_DistShapeShape(pieces[0], w).Value() < HELD for w in wires.get((s["hangs"], s["on"]), []))]
    while True:
        new = []
        for n, o in left:
            box = bound(o)
            if any(not b.IsOut(box) and BRepExtrema_DistShapeShape(o, f).Value() < HELD for f, b in firm):
                new.append((n, o))
        if not new:
            return [f"{n} hangs in the air" for n in [n for n, _ in left] + loose]
        firm = [(o, bound(o, HELD)) for _, o in new]
        left = [q for q in left if q not in new]


def mount(fitted, items):
    """Whether the lock ring lets a tool go when it is open, and holds it when it is shut."""
    own = [(s["name"], pieces[0]) for s, pieces in items if "shoulder screw" in s["name"]]
    if not travel.TOOLS & set(fitted):
        return []
    if (heads := sum(n.endswith("head") for n, _ in own)) != 3:
        return [f"the tool has {heads} shoulder screws for the lock ring, not three"]
    parts, j6 = solids.parts(), solids.joints()["J6"]
    flange, ring = parts["tool flange"], parts["lock ring"]
    metal = [(n, s, bound(s)) for n, s in (("the tool flange", flange), ("the open lock ring", travel.turned(ring, j6, -dims.MOUNT_TURN)))]
    wrong = []
    for name, shape in own:
        off = lambda way, to=metal: cuts(solids.moved(shape, way * j6["axis"]), to, .01)
        hit = next(filter(None, (off(way) for way in np.arange(0.0, WAY_OUT + STEP, STEP))), None)
        if hit:
            wrong.append(f"{name} does not come off: {hit} is in the way")
        if name.endswith("head") and not off(1.0, [("the lock ring", ring, bound(ring))]):
            wrong.append(f"the lock ring does not hold {name}")
    return wrong


def sight(fitted, items, around):
    """What the wrist camera cannot see with this fitted."""
    camera = next((c for c in bought_items.cameras(fitted) if c["name"] == "wrist"), None)
    if camera is None:
        return []
    frames, wrong = bought_items.all_frames(), []
    lens = camera["at"] + .5 * camera["look"]
    for tool, (frame, points) in SEE.items():
        if tool not in fitted:
            continue
        o, r = frames[frame]
        o = next((s["ends"][1] for s, _ in items if s["name"] == frame), o)
        for p in points:
            to = o + r @ np.array(p) - lens
            up = np.tan(np.radians(camera["fovy"] / 2)) * (to @ camera["look"])
            off = max(abs(to @ camera["up"]) / up, abs(to @ camera["right"]) / (up * camera["pixels"][0] / camera["pixels"][1])) if up > 0 else np.inf
            if off > VIEW:
                wrong.append(f"the wrist camera has a point of the {tool}'s work {100 * off:.0f} % of the way to its picture's edge or beyond")
            ray = solids.cylinder(lens, lens + to * .98, 1.0)
            hit = cuts(ray, around + [(s["name"], o_, bound(o_)) for s, pieces in items for o_ in pieces], .01)
            if hit:
                wrong.append(f"the wrist camera cannot see the {tool}'s work at {p}: {hit.split(' (')[0]} is in the way")
    return wrong


def edges(_):
    """Sharp edges of the metal that a wire lies against: list of sentences, and the names of the wires."""
    metal = [(n, e, bound(e), sharp) for n, s in solids.parts().items() if not n.endswith("cover") for e, _, sharp in solids.Probe(s).outside_edges(SHARP)]
    wrong, seen = [], set()
    for fitted in bought_items.FITTINGS:
        for s, pieces in solids.bought(fitted):
            if "wires" not in s["name"] or s["name"] in seen:
                continue
            seen.add(s["name"])
            for n in sorted({m[0] for m in metal}):
                near = []
                for p in pieces:
                    box = bound(p, TOUCHES)
                    for m, e, b, sharp in metal:
                        if m == n and not box.IsOut(b):
                            x = BRepExtrema_DistShapeShape(p, e)
                            q = x.PointOnShape2(1)
                            if x.Value() < TOUCHES and sharp(q):
                                near.append((x.Value(), f"{q.X():.0f}, {q.Y():.0f}, {q.Z():.0f}"))
                if near:
                    wrong.append(f"{s['name']} lies against a sharp edge of the {n}, near {min(near)[1]}")
    return wrong, seen


def hands():
    """What stands in the way of a hand (arm/bought.toml, "hand"): how many places were looked at, and the faults. The skin that stays on is its own check's."""
    around = fixed() + [(s["name"], p, bound(p)) for s, pieces in solids.bought({"boards"}) for p in pieces]
    places = tomllib.loads((solids.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))["hand"]
    met = [(h["name"], cuts(solids.block(np.mean(h["box"], axis=0), np.eye(3), np.subtract(h["box"][1], h["box"][0])), around)) for h in places]
    return len(places), [f"{name}: a hand meets {what}" for name, what in met if what]


def _board(name):
    """Whose room it is."""
    return "forearm board" if name.startswith("forearm board") else name.split(ROOM)[0].split(PINS)[0]


def ends_in(wire, others):
    """Whether one of a wire's two ends sits in this, as in the plug on a board that it goes to. How it lies there is Hardware/cables/check.py's."""
    return any(BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(solids.pnt(wire["points"][k])).Vertex(), o).Value() < HELD for k in (0, -1) for o in others)


def place(fitted):
    """Overlaps, the tool mount, heat and sight with this fitted: a list of sentences, and the names of all that was looked at."""
    around, items, wrong = fixed(), solids.bought(fitted), []
    together = {frozenset(p) for p in TOGETHER}
    boxes = {s["name"]: [bound(p) for p in pieces] for s, pieces in items}
    for i, (s, pieces) in enumerate(items):
        own, solid = s.get("joint"), pieces[0]
        for piece in pieces:
            hit = cuts(piece, [f for f in around if f[0] != own and frozenset((s["name"], f[0])) not in together])
            if hit:
                wrong.append(f"{s['name']} cuts into {hit}")
                break
        for t, others in items[i + 1:]:
            if all(a.IsOut(b) for a in boxes[s["name"]] for b in boxes[t["name"]]):
                continue
            wires = [bought_items.is_wire(q["name"]) for q in (s, t)]
            if frozenset((s["name"], t["name"])) in together or (any(wires) and any(w in (s if wires[1] else t)["name"] for w in WIRES_ENTER)):
                continue
            if any(q["kind"] == "wire" and ends_in(q, p) for q, p in ((s, others), (t, pieces))):
                continue
            rooms = [q["name"] for q in (s, t) if ROOM in q["name"] or PINS in q["name"]]
            if rooms and (_board(s["name"]) == _board(t["name"]) or any(PINS in n for n in rooms) and any(q["name"].startswith(UNDER) for q in (s, t))):
                continue                                    # rooms of one board, or the pins' and what the board stands on
            if all(q["name"].startswith(ONE_PIECE) for q in (s, t)):
                continue
            if "board" in s and "board" in t and s["board"][0] == t["board"][0] and np.allclose(s["board"][1], t["board"][1]):
                continue                                    # two boxes of one board
            mine = pieces
            if (FOOT in s["name"] + t["name"] or "printed" in s or "printed" in t or "seat" in s or "seat" in t) and ("board" in s or "board" in t):     # what a board of ours stands on reaches into its room, up to the board, and so does what sits in the skin beside it
                mine, others = ([solids.own_board(q)] if "board" in q and "printed" not in q else p for q, p in ((s, pieces), (t, others)))
            for o in others:
                hit = next(filter(None, (cuts(piece, [(t["name"], o, bound(o))]) for piece in mine)), None)
                if hit:
                    wrong.append(f"{s['name']} cuts into {hit}")
                    break
        if s["hot"]:
            near = [(n, o) for n, o, _ in around if n.endswith("cover")]
            near += [(t["name"], o) for t, others in items if t is not s and frozenset((s["name"], t["name"])) not in together for o in others]
            reach = bound(solid, s["hot"])
            for n, o in near:
                d = s["hot"] if reach.IsOut(bound(o)) else BRepExtrema_DistShapeShape(solid, o).Value()
                if d < s["hot"]:
                    wrong.append(f"{s['name']} gets hot and is {d:.1f} mm from {n}; it needs {s['hot']:.0f}")
    return wrong + held(items, around) + mount(fitted, items) + sight(fitted, items, around), {s["name"] for s, _ in items}


def turns_away(s):
    """The room behind a plug in which its wires turn away."""
    return solids.block(s["at"] + s["out"] * (s["size"][2] + s["bend"]) / 2, s["axes"], [s["size"][0], s["size"][1], s["bend"]])


def plugs():
    """Whether each plug comes out, and its wires' room: (plug, list of sentences)."""
    around, items = fixed(), [(s, solids.own_board(s) if "board" in s and "printed" not in s else pieces[0]) for s, pieces in solids.bought() if not bought_items.is_wire(s["name"])]
    bare = [f for f in around if not f[0].endswith("cover")]
    for s, solid in items:
        if "joint" not in s:
            continue
        others = [(t["name"], o, bound(o)) for t, o in items if t is not s and not t["name"].startswith("cap over")]
        wrong = []
        out = solids.block(s["at"] + s["out"] * s["pull"] / 2, s["axes"], s["size"] + np.array([0, 0, s["pull"]]))
        hit = cuts(out, [f for f in bare if f[0] != s["joint"]] + others)
        if hit:
            wrong.append(f"cannot come out: {hit} is in the way")
        if not s["bend"]:           # an empty plug has no wires
            yield s["name"], wrong
            continue
        room = turns_away(s)
        caps = [(t["name"], o, bound(o)) for t, o in items if t["name"].startswith("cap over")]
        hit = cuts(room, [f for f in around if f[0] != s["joint"]] + others + caps)
        if hit:
            wrong.append(f"no room for its wires to turn away: {hit}")
        yield s["name"], wrong


def friction(fitted):
    """Every plug without a latch, and how far along its wire that is held: by a tie, or by what its other end is fixed in. [(plug, mm or None)]
    A tie round the wires of a joint's two plugs holds the second one to the first, and not the first."""
    items = solids.bought(fitted)
    wires = [s for s, _ in items if s["kind"] == "wire"]
    ties = [(s["name"], p) for s, pieces in items if s["name"].startswith("cable tie, ") for p in pieces]
    ends = [p for s, pieces in items if s["name"].startswith(("T board", "forearm board")) for p in pieces]
    off = lambda p, solid: BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(solids.pnt(p)).Vertex(), solid).Value()
    out = []
    for s, _ in items:
        if s["name"] == "gripper, plug":
            start = next(w["points"][-1] for w in wires if w["name"] == "gripper, wires, 24 V to the motor")
        elif re.fullmatch(r"J\d plug, power( 2)?", s["name"]):
            start = s["at"] + s["out"] * s["size"][2] / 2
        else:
            continue
        way = [p if np.linalg.norm(p[0] - start) < np.linalg.norm(p[-1] - start) else p[::-1] for p in (w["points"] for w in wires)]
        mine = min(way, key=lambda p: np.linalg.norm(p[0] - start))
        gone, found = 0.0, None
        if np.linalg.norm(mine[0] - start) < 3.0:
            for a, b in zip(mine, mine[1:]):
                long = float(np.linalg.norm(b - a))
                at = next((k for k in np.arange(0.0, long, 1.0) if any(off(a + (b - a) * k / long, t) < .1 for n, t in ties if s["name"].endswith("2") or "two plugs" not in n)), None)
                if at is not None:
                    found = gone + at
                    break
                gone += long
            if found is None and any(off(mine[-1], e) < 3.0 for e in ends):
                found = gone
        out.append((s["name"], found))
    return out


def every_friction(_):
    return [friction(("boards", "gripper", "wired camera"))]


def plug_list(_):
    return list(plugs())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    with side_by_side(6) as pool:
        later, seen, sharp, friction_of = pool.submit(plug_list, 0), set(), pool.submit(edges, 0), pool.submit(every_friction, 0)
        placed, out, along = (looked.Looked(what, wanted) for what, wanted in (("has its place", looked.things()), (
            "comes out of its socket", [n for n in looked.things(" plug, ") if n.split()[0] in looked.joints()]), ("lies on no sharp edge", looked.things("wires"))))
        sees = looked.Looked("the wrist camera sees its work", looked.tools(), {"touch probe": "it finds things by touch"})
        for fitted, (wrong, names) in zip(bought_items.FITTINGS, pool.map(place, bought_items.FITTINGS)):
            placed.at(*names)
            if "wired camera" in fitted:
                sees.at(*set(SEE) & set(fitted))
            new = [w for w in wrong if w not in seen]       # each fault once, where it first shows
            seen |= set(wrong)
            bad += len(new)
            print(f"  {'FAIL' if new else 'pass'}  place, mount, heat and sight with {' and '.join(fitted) or 'nothing'} fitted" + ("" if new else ": all clear"))
            for w in new:
                print("        FAIL ", w)
        found = later.result()
        faults = [(n, w) for n, wrong in found for w in wrong]
        print(f"  {'FAIL' if faults else 'pass'}  {len(found)} plugs come out, and their wires have room")
        for n, w in faults:
            print(f"        FAIL  {n}: {w}")
        far = {}
        for n, mm in [f for one in friction_of.result() for f in one]:
            far[n] = max(far.get(n, 0.0), 999.0 if mm is None else mm)
        loose = [f"{n}: its wire is held {f'only after {mm:.0f} mm' if mm < 999 else 'nowhere near'}; {TIED:.0f} at most" for n, mm in far.items() if mm > TIED]
        print(f"  {'FAIL' if loose or not far else 'pass'}  {len(far)} plugs without a latch have their wire held within {TIED:.0f} mm" + ("" if loose else f"; the furthest after {max(far.values(), default=0):.0f}"))
        on_edges, wires = sharp.result()
        print(f"  {'FAIL' if on_edges else 'pass'}  no wire lies against a sharp edge")
        many, shut = hands()
        print(f"  {'FAIL' if shut else 'pass'}  a hand gets in at {many} place{'s' * (many > 1)}")
        out.at(*(n for n, _ in found))
        along.at(*wires)
        passed_by = [w for one in (placed, out, along, sees) for w in one.missing()]
        bad += len(faults) + len(on_edges) + len(passed_by) + len(loose) + (not far) + len(shut)
        for w in loose + on_edges + passed_by + shut:
            print(f"        FAIL  {w}")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
