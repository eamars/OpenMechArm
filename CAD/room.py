"""Has everything bought its place on the drawn parts? (arm/bought.toml against the STEP files, zero pose)

Run:  python CAD/room.py          (well under a minute)

  place    nothing bought cuts into a drawn part, a joint, a screw head or another bought thing, and nothing hangs in the air.
           With each tool, camera and slip ring. Wires too: they may only run into plugs, clamps and boards
  plugs    each plug on a joint's back comes straight out with the covers off, its neighbours still in; with the
           covers on, its wires have the room they need behind it to turn away
  keys     a key gets onto each hand screw of the tool, with room to turn it and for the screw to come out
  heat     what gets hot keeps its distance from everything but its own mount
  sight    the wrist camera sees what the tool works on: nothing stands between, and it is well inside the picture
  edges    no wire lies against a sharp edge of the metal

Not looked at: whether fingers or a tool reach a plug, and how wires move when the joints turn (arm/wiring.py).
A plug may stand in its own joint's back, where its socket is.
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import solids
import travel
from solids import bought_items

# what the wrist camera has to see, in the frame of bought.toml: between the fingers' tips and a cup held in them;
# the line just printed, 3 mm from the nozzle's middle on the camera's side
SEE = {"gripper": ("gripper", [(0.0, 0.0, 105.0), (12.0, 0.0, 125.0), (0.0, 0.0, 165.0)]), "hotend": ("nozzle", [(2.1, 2.1, 52.5)])}
VIEW = 25.0             # degrees off the middle of the picture; the narrower camera's picture is about 60 degrees wide (assumed)
CUTS = .5               # mm³: less is a touch
WIRES_ENTER = ("plug", "trunk T", "wire clamp", "wire strap", "wire clip", "wire cradle", "earth lug", "forearm board", "T board", "supply board", "flange board",
               "slip ring", "wires")      # by their names
HELD = .3               # mm: nearer than this counts as standing on it
KEY = (6.0, 22.0, 5.0, 70.0)            # a 4 mm hex key (ISO 2936) with room round it: across, short arm above the head, across, long arm
SHARP, TOUCHES = 70.0, .6       # an edge whose faces turn by more than this many degrees; nearer than this, mm, a wire may rub on it
BACK_OUT = 9.0          # mm a hand screw rises when it is undone
# what stands on or in one another by design
TOGETHER = [("hotend", "hotend, heater"), ("hotend, heater", "nozzle"), ("camera, Wi-Fi", "camera bracket"), ("camera bracket", "camera bracket, web 1"), ("camera bracket", "camera bracket, web 2"), ("camera, wired", "camera bracket"), ("camera, wired", "camera, wired, USB plug"), ("hotend, frame", "hotend, frame, plate"),
            *((f"{t}, tool plate", f"{t}, tool plate, lobe {i}") for t in ("gripper", "hotend") for i in (1, 2, 3, 4)),
            *((f"{t}, tool plate, lobe 2", f"{t}, tool plate, lobe 4") for t in ("gripper", "hotend")),
            ("gripper, motor", "gripper, motor plug"),
            ("gripper, spring", "gripper, rails and racks"), ("gripper, finger +", "gripper, finger +, ledge"), ("converter", "forearm board, at the converter's pins"),
            ("wire saddle, shoulder bracket", "wire saddle, shoulder bracket, tail"),
            *((f"base camera, {s}, neck", f"base camera post, {s}, column") for s in ("open side", "upper arm's side")),
            *((f"shoulder camera, {s}, neck", f"camera yoke, post, {s}") for s in ("open side", "upper arm's side"))]


def bound(shape, more=0.0):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    b.Enlarge(more)
    return b


def fixed():
    """The drawn parts and the joints: (name, solid, box)."""
    out = list(solids.parts().items())
    for n, j in solids.joints().items():
        out += [(n, s) for group in solids.joint_shapes(j).values() for s in group]
    out += [(n, one) for n, _, group in travel.heads() for one in solids.pieces(group)]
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
    """What stands on nothing: not on a drawn part, a joint, the bench or another thing that does. Wires hold nothing."""
    firm = [(o, bound(o, HELD)) for _, o, _ in around] + [(b, bound(b, HELD)) for b in [solids.box([-2000, -2000, -20], [2000, 2000, 0])]]
    left = [(s["name"], pieces[0]) for s, pieces in items if not bought_items.is_wire(s["name"]) and s["kind"] != "wire"]
    while True:
        new = []
        for n, o in left:
            box = bound(o)
            if any(not b.IsOut(box) and BRepExtrema_DistShapeShape(o, f).Value() < HELD for f, b in firm):
                new.append((n, o))
        if not new:
            return [f"{n} hangs in the air" for n, _ in left]
        firm = [(o, bound(o, HELD)) for _, o in new]
        left = [q for q in left if q not in new]


def keys(items, around):
    """Hand screws no key can turn or that cannot come out."""
    wrong, all_ = [], around + [(s["name"], o, bound(o)) for s, pieces in items for o in pieces]
    wide, short, thick, long = KEY
    for s, _ in items:
        if "hand screw" not in s["name"]:
            continue
        a, b = s["ends"]
        out = (b - a) / np.linalg.norm(b - a)
        others = [q for q in all_ if q[0] != s["name"]]
        hit = cuts(solids.cylinder(b, b + out * BACK_OUT, s["d"]), others)
        if hit:
            wrong.append(f"{s['name']} cannot come out: {hit} is in the way")
            continue
        hit = cuts(solids.cylinder(b, b + out * short, wide), others)
        if hit:
            wrong.append(f"no key gets onto {s['name']}: {hit} is in the way")
            continue
        side = np.cross(out, [0, 0, 1.0]) if abs(out[2]) < .9 else np.cross(out, [1.0, 0, 0])
        side /= np.linalg.norm(side)
        across, top = np.cross(out, side), b + out * short
        free = [not cuts(solids.cylinder(top, top + (side * np.cos(w) + across * np.sin(w)) * long, thick), others) for w in np.radians(range(0, 360, 15))]
        if not any(all(free[(i + k) % 24] for k in range(5)) for i in range(24)):       # 60 degrees: from one flat to the next
            wrong.append(f"a key on {s['name']} has no room to turn")
    return wrong


def sight(fitted, items, around):
    """What the wrist camera cannot see with this fitted."""
    camera = next((s for s, _ in items if s["name"].startswith("camera, ")), None)
    if camera is None:
        return []
    frames, wrong = bought_items.all_frames(), []
    looks = camera["axes"][:, 2]
    lens = camera["at"] + looks * (camera["size"][2] / 2 + .5)
    for tool, (frame, points) in SEE.items():
        if tool not in fitted:
            continue
        o, r = frames[frame]
        for p in points:
            to = o + r @ np.array(p) - lens
            off = np.degrees(np.arccos(to @ looks / np.linalg.norm(to)))
            if off > VIEW:
                wrong.append(f"{camera['name']} sees a point of the {tool}'s work only {off:.0f}° off the middle of its picture")
            ray = solids.cylinder(lens, lens + to * .98, 1.0)
            hit = cuts(ray, around + [(s["name"], o_, bound(o_)) for s, pieces in items for o_ in pieces], .01)
            if hit:
                wrong.append(f"{camera['name']} cannot see the {tool}'s work at {p}: {hit.split(' (')[0]} is in the way")
    return wrong


def edges(_):
    """Sharp edges of the metal that a wire lies against: list of sentences."""
    metal = [(n, e, bound(e), sharp) for n, s in solids.parts().items() if not n.endswith("cover") for e, _, sharp in solids.Probe(s).outside_edges(SHARP)]
    wrong, seen = [], set()
    for fitted in ((), ("gripper", "wired camera")):
        for s, pieces in solids.bought(fitted):
            if not s["name"].startswith("wires") or s["name"] in seen:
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
    return wrong


def place(fitted):
    """Overlaps, keys, heat and sight with this fitted: a list of sentences."""
    around, items, wrong = fixed(), solids.bought(fitted), []
    together = {frozenset(p) for p in TOGETHER}
    for i, (s, pieces) in enumerate(items):
        own, solid = s.get("joint"), pieces[0]
        for piece in pieces:
            hit = cuts(piece, [f for f in around if f[0] != own])
            if hit:
                wrong.append(f"{s['name']} cuts into {hit}")
                break
        for t, others in items[i + 1:]:
            wires = [bought_items.is_wire(q["name"]) for q in (s, t)]
            if frozenset((s["name"], t["name"])) in together or (any(wires) and any(w in (s if wires[1] else t)["name"] for w in WIRES_ENTER)):
                continue
            for o in others:
                hit = next(filter(None, (cuts(piece, [(t["name"], o, bound(o))]) for piece in pieces)), None)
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
    return wrong + held(items, around) + keys(items, around) + sight(fitted, items, around)


def plugs():
    """Whether each plug comes out, and its wires' room: (plug, list of sentences)."""
    around, items = fixed(), [(s, pieces[0]) for s, pieces in solids.bought() if not bought_items.is_wire(s["name"])]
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
        room = solids.block(s["at"] + s["out"] * (s["size"][2] + s["bend"]) / 2, s["axes"], [s["size"][0], s["size"][1], s["bend"]])
        caps = [(t["name"], o, bound(o)) for t, o in items if t["name"].startswith("cap over")]
        hit = cuts(room, [f for f in around if f[0] != s["joint"]] + others + caps)
        if hit:
            wrong.append(f"no room for its wires to turn away: {hit}")
        yield s["name"], wrong


def plug_list(_):
    return list(plugs())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    with ProcessPoolExecutor(6) as pool:
        later, seen, sharp = pool.submit(plug_list, 0), set(), pool.submit(edges, 0)
        for fitted, wrong in zip(bought_items.FITTINGS, pool.map(place, bought_items.FITTINGS)):
            new = [w for w in wrong if w not in seen]       # each fault once, where it first shows
            seen |= set(wrong)
            bad += len(new)
            print(f"  {'FAIL' if new else 'pass'}  place, keys, heat and sight with {' and '.join(fitted) or 'nothing'} fitted" + ("" if new else ": all clear"))
            for w in new:
                print("        FAIL ", w)
        found = later.result()
        faults = [(n, w) for n, wrong in found for w in wrong]
        print(f"  {'FAIL' if faults else 'pass'}  {len(found)} plugs come out, and their wires have room")
        for n, w in faults:
            print(f"        FAIL  {n}: {w}")
        bad += len(faults) + len(sharp.result())
        print(f"  {'FAIL' if sharp.result() else 'pass'}  no wire lies against a sharp edge")
        for w in sharp.result():
            print(f"        FAIL  {w}")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
