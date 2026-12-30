"""The plugs on the wires' ends, each in its socket: at the joints, on our boards, between two wires, at the cameras and in the tools. A plug stands where its socket is and is as large as its maker says; the wires
do not move it. draw.py writes them as STEP files, no more than MOST in one, and check.py looks whether each lies inside the room that is kept for it.

    plugs()         every plug: its name, what it sits in, which cables end in it, on which part of the arm it is, its kind and its place
    solid(plug)     the plug as a solid in the arm's place at zero, and which of its faces have another colour
    files()         which plugs each STEP file holds

The housings are plain blocks: no latch, no window, no contacts. What goes on from a housing to where the laid wire begins, a sleeve over a soldered cup or the wires themselves, is a round rod.
"""
from __future__ import annotations
import math, re, sys
from functools import lru_cache
import numpy as np
import lay

H, solids, SHAPES = lay.H, lay.solids, lay.SHAPES
MOST = 13                               # plugs in one file, so that Fusion takes it in within the five minutes of one call
WHITE, AMBER, BLACK, GREY, METAL = (236, 234, 226), (237, 184, 26), (45, 45, 45), (90, 90, 95), (190, 190, 195)
# Each kind by its pins: blocks [width along the pins, height, from, to], mm from the socket's mouth, outwards. Behind it: how far its rods begin; the colour
GH = lambda n: ([[2.5 + 1.25 * (n - 1), 4.15, -2.6, 3.1]], 3.1, WHITE)          # JST eGH: GHR, 5.7 long; plugged in, 7.15 to 7.3 from the board or the header's back, which is 4.05 to 4.2 deep
SH = lambda n: ([[2.0 + 1.0 * (n - 1), 2.8, -3.0, 2.0]], 2.0, WHITE)            # JST eSH: SHR without ears, 5 long; plugged in, 6.25 with a header of 4.25
ZH = lambda n: ([[1.5 * (n + 1), 3.4, 0.0, 4.8]], 4.8, WHITE)                   # JST eZH: ZHR. How deep it sits in the camera is not published: shown just outside
XT30 = lambda n: ([[8.3, 3.5, -6.0, 0.0], [10.2, 5.2, 0.0, 3.4]], 3.4, AMBER)   # Amass XT30U-F, 9.4 without its cups. Its nose a hair thinner than it is, as our boards' sockets are drawn with a plain hole
XT30_PINS = lambda n: ([[10.2, 5.2, -6.0, 4.7]], 4.7, AMBER)                    # Amass XT30U-M: its shell goes over the socket's tongue
XT30_4 = lambda n: ([[12.0, 3.5, -6.0, 0.0], [13.9, 5.2, 0.0, 3.4]], 3.4, AMBER)          # Amass XT30(2+2)-F: as wide as the half it goes into, read off that one's drawing; as deep as the XT30U-F
SOCKETS = lambda n: ([[3.0 * (n / 2) + .85, 6.85, -8.0, 6.0]], 6.0, BLACK)      # Molex 43025, 14 long (its dealers). How deep it sits in its other half: assumed
PINS = lambda n: ([[3.0 * (n / 2) + .85, 6.85, 0.0, 16.9]], 16.9, BLACK)        # Molex 43020 without ears (its catalogue page)
USB_C = lambda n: ([[8.25, 2.4, -6.5, 0.0], [12.4, 6.5, 0.0, 25.0]], 25.0, GREY)          # a common cable's, as in Hardware/boards/plugs.py
KINDS = {"GH": GH, "SH": SH, "ZH": ZH, "XT30": XT30, "XT30 pins": XT30_PINS, "XT30(2+2)": XT30_4, "sockets' half": SOCKETS, "pins' half": PINS, "USB": USB_C}
DEEP = 10.8                             # mm that a joint's power socket is deep, from its board to its mouth: its plug then stands as high as arm/bought.toml has it
SMALL = 4.2                             # and one of its small ones
PAIRS = {"plug behind the base, wrist camera": 4, "camera's plug, shoulder": 4, "camera's plug, elbow": 4, "plug beside the forearm board": 4, "plug behind J6": 6, "touch probe's plug": 2}    # between two wires, and their pins
CAMERAS = {"wrist camera": "camera, wired", "front camera": "front camera", "mast's camera": "fixed camera"}
MOTOR = 26.6, 3.85, [(4.25, 0.0), (-0.75, 0.0)], [(-4.65, 1.0), (-4.65, -1.0)]         # the gripper motor's power socket, in its maker's model: its mouth from the axis, its middle over the motor's back; where its two thick pins and its two thin ones sit. Its other one is the same, turned by 180 degrees about the axis
TOOLS = {"gripper": ("gripper, board",), "touch probe": ()}           # with a file of its own each: the tool's boards whose plugs are in it


@lru_cache
def mouths(name):
    """The places for plugs and lugs on one of our boards, out of its KiCad file: [(its number, what it is for, "GH", "SH", "XT30", "XT30 pins" where the plug has the bare pins, "M3", "M4" or "USB", its pins, the middle of
    its mouth or of its screw, the way out, square off the board)], in the board's own frame."""
    text = (lay.REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    zero, up, out = np.array([float(v) for v in re.search(r"\(aux_axis_origin ([-\d.]+) ([-\d.]+)\)", text).groups()]), np.array([0, 0, 1.0]), []
    for full, body in re.findall(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', text, re.S):
        ref, what = (re.search(rf'"{k}" "([^"]*)"', body)[1] for k in ("Reference", "Value"))
        if not (re.fullmatch(r"J\d+", ref) or "RP2350" in full): continue
        x, y, *a = [float(v) for v in re.search(r"\n\t\t\(at ([-\d. ]+)\)", body)[1].split()]; a = math.radians(a[0] if a else 0.0)
        there = lambda u, v, h: np.array([x - zero[0] + u * math.cos(a) + v * math.sin(a), -(y - zero[1] - u * math.sin(a) + v * math.cos(a)), 1.6 + h])
        way = lay.unit(there(0, 1, 0) - there(0, 0, 0)); pins = len(set(re.findall(r'\(pad "(\d+)"', body)))
        edge = [float(v) for k in re.findall(r"\(fp_(?:line|rect|poly)(.*?)\n\t\t\)", body, re.S) if 'Fab"' in k for v in re.findall(r"\((?:start|end|xy) [-\d.]+ ([-\d.]+)\)", k)]
        if "RP2350" in full: out.append((f"USB of {ref}", "its processor", "USB", 0, there(0, -12.8, 7.68 if "on_two_strips" in body else 6.49 if "in_low_socket" in full else 5.14 if "on_pins" in full else 2.6), -way, up))
        elif "JST" in full and "Vertical" in full: small = "_GH_" in full; out.append((ref, what, "GH" if small else "SH", pins, there(0, (min(edge) + max(edge)) / 2, 4.2 if small else 4.4), up, way))
        elif "JST" in full: small = "_GH_" in full; out.append((ref, what, "GH" if small else "SH", pins, there(0, max(edge), 2.15 if small else 1.5), way, up))
        elif "XT30UPB" in full or "XT30AW" in full: out.append((ref, what, "XT30 pins" if "-F" in full else "XT30", pins, there(0, 0, 9.4 if "-F" in full else 10.7), up, way))
        elif "XT30" in full: out.append((ref, what, "XT30 pins" if "PW-F" in full else "XT30", pins, there(0, min(edge), 2.55), -way, up))
        elif "Terminal" in full: out.append((ref, what, full[-2:], 1, there(0, 0, 6.0), up, way))
    return sorted(out, key=lambda s: (s[2] == "USB", int(re.search(r"\d+", s[0])[0])))


@lru_cache
def _ends():
    """{(what a cable ends on, its socket): [(the cable, which of its ends)]}, and where the laid wires begin there: [(point, thickness)]."""
    who, where, turn, laid = {}, {}, {}, H._laid_file()
    for n, c in H.harness().items():
        for w in c["wires"]:
            for k in (0, 1): who.setdefault((c["ends"][k], re.sub(r"\.\d+$", "", w[k])), {})[n, k] = None
    for s in lay.ropes():
        way = laid[s["cable"]]["wires"][s["n"]]["way"]
        for k in (0, 1): where.setdefault((s["ends"][k], re.sub(r"\.\d+$", "", s["wires"][0][k])), []).append((np.array(way[-k], float), s["d"]))
    return {k: list(v) for k, v in who.items()}, where


def _frame(at, way, up):
    """x along the pins, y its height, z the way its wires leave."""
    way, up = lay.unit(np.array(way, float)), np.array(up, float); up = lay.unit(up - (up @ way) * way); return np.column_stack([np.cross(up, way), up, way, at])


@lru_cache
def plugs():
    """Every plug, in the order of the list of cables' things; one that a box of arm/bought.toml keeps the place for has that box's name: [dict(name, thing and place as in arm/cables.toml, cables = [(name, which end)], on, kind, pins, pose, rods = [(point, thickness, and from which pin where that is known)], skin, tool, rooms)]."""
    who, where = _ends(); out = []
    def add(name, thing, place, on, kind, pins, pose, rooms, tool="", empty=False, **more):
        cables = who.get((thing, place), []); out.append(dict(name=name, thing=thing, place=place, cables=cables, on=on, kind=kind, pins=pins, pose=pose, rods=[] if empty else where.get((thing, place), []), tool=tool,
                                                               rooms=rooms, skin=bool(cables) and all(n.startswith(("lights, ", "fan, ")) for n, _ in cables), **more))
    # the joints: every socket has one, some of them empty
    for name, s in SHAPES.items():
        if not (m := re.fullmatch(r"(J\d) plug, (power|cap|CAN|safety|empty)( 2)?", name)): continue
        size, axes, way = np.array(s["size"]), np.array(s["axes"]), np.array(s["out"], float); long = int(np.argmax(size[:2])); foot = np.array(s["at"]) - way * size[2] / 2
        kind, pins, deep = ("XT30", 2, DEEP) if m[2] in ("power", "cap") else ("GH", 3 if m[2] == "CAN" else 4, SMALL)
        add(name, m[1], {"power": "power 1", "cap": "power 2", "CAN": "CAN 2" if m[3] else "CAN 1"}.get(m[2], ""), s["on"], kind, pins, _frame(foot + way * deep, way, axes[:, 1 - long]), [s], empty=m[2] in ("cap", "safety", "empty"))
    # our boards
    own = {t: H.owner(t) for t, _ in who}
    for thing in dict.fromkeys(t for t, _ in who):
        board = own[thing]; s = SHAPES.get(board)
        if not s or not s.get("board"): continue
        name, o, r = s["board"][:3]; o, r = np.array(o, float), np.array(r, float); rooms = [q for n, q in SHAPES.items() if n == board or n.startswith((f"{board}, room for", f"{board}, plug in"))]
        tool = next((t for t, boards in TOOLS.items() if board in boards), "")
        for ref, _, kind, pins, at, way, up in mouths(name):
            place = "watch's USB" if ref == "USB of U3" and board == "control board" else ref
            if (thing, place) in who and kind in KINDS: add(f"{board}, plug in {'the ' if ' ' in place else ''}{place}", thing, place, s["on"], kind, pins, _frame(o + r @ at, r @ way, r @ up), rooms, tool)
    # between two wires: the half with the sockets on the side that the wires come from
    probe = {s["name"]: s for s in solids.bought_items.shapes(("boards", "touch probe", "wired camera"))}
    for thing, pins in PAIRS.items():
        s = SHAPES.get(own[thing]) or probe["touch probe, plug"]; size, axes = np.array(s["size"]), np.array(s["axes"]); order = np.argsort(size)[::-1]; long, wide = axes[:, order[0]], axes[:, order[1]]
        begins = where.get((thing, "in"), []); way = long if not begins or (begins[0][0] - s["at"]) @ long > 0 else -long; tool = "touch probe" if thing.startswith("touch probe") else ""
        middle = np.array(s["at"], float) + way * (16.9 - 6.0) / 2      # so that both halves together lie in the middle of the room
        up = np.cross(way, wide)
        for place, kind, out_ in (("in", "sockets' half", way), ("on", "pins' half", -way)): add(f"{s['name']}, {kind}", thing, place, s["on"], kind, pins, _frame(middle, out_, up), [s], tool)
    # the cameras' own
    for thing, camera in CAMERAS.items():
        s, body = SHAPES[f"{camera}, USB plug"], SHAPES[camera]; axes, size = np.array(s["axes"]), np.array(s["size"]); off = (np.array(s["at"]) - body["at"]) @ axes; k = int(np.abs(off).argmax()); way = axes[:, k] * np.sign(off[k])       # it lies beside its camera, on the side where its wires leave
        add(s["name"], thing, "USB", s["on"], "ZH", 4, _frame(np.array(s["at"]) - way * size[k] / 2, way, axes[:, int(np.argmin(size))]), [s])
    # the gripper's motor: its own half lies in the motor. Where its wires begin arm/bought.toml says: they are not laid
    s, motor = SHAPES["gripper, plug"], SHAPES["gripper, motor"]; back, front = (np.array(q, float) for q in motor["ends"]); axis = lay.unit(front - back); mouth, high, thick, thin = MOTOR
    way = np.array(s["at"]) - back; way = lay.unit(way - (way @ axis) * axis); begin = lambda n: (np.array(SHAPES[f"gripper, wires, {n}"]["points"][-1], float), SHAPES[f"gripper, wires, {n}"]["d"] / 2)
    add(s["name"], "gripper's motor", "in", s["on"], "XT30(2+2)", 4, _frame(back + axis * high + way * mouth, way, axis), [s, motor], "gripper")
    out[-1]["rods"] = [(*begin(n), pin) for n, pins in (("24 V to the motor", thick), ("to the motor", thin)) for pin in pins]
    s, pose = SHAPES["gripper, empty plug"], _frame(back + axis * high - way * mouth, -way, axis); pose[:, 3] += pose[:, 0] * np.mean([x for x, _ in thick])        # a common one with two pins, over the thick ones
    add(s["name"], "gripper's motor", "on", s["on"], "XT30", 2, pose, [s, motor], "gripper", empty=True)
    return out


def solid(p):
    """(The plug as one solid in the arm's place at zero, its colour, [(face, its other colour)])."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    blocks, back, colour = KINDS[p["kind"]](p["pins"]); r, o = p["pose"][:, :3], p["pose"][:, 3]; out = None
    parts = [solids.block(o + r[:, 2] * (a + b) / 2, r, np.array([w, h, b - a])) for w, h, a, b in blocks]
    for q, thick, *pin in p["rods"]:
        x, y, z = r.T @ (q - o)
        if z < back + .05: continue                     # the laid wire begins inside the housing
        wide, high = blocks[-1][0] / 2 - thick / 2, blocks[-1][1] / 2 - thick / 2; cup = p["kind"].startswith("XT30")
        foot = np.array(pin[0] if pin else [math.copysign(2.5, x), 0] if cup else [np.clip(x, -wide, wide), np.clip(y, -high, high)]); a, b = o + r @ np.array([*foot, back - .5]), q + r[:, 0] * math.copysign(thick / 2, foot[0]) * bool(pin)
        parts.append(solids.cylinder(a, b, thick + .5 if cup else thick))
    for q in parts: out = q if out is None else BRepAlgoAPI_Fuse(out, q).Shape()
    one = solids.pieces(out)
    if len(one) != 1: raise SystemExit(f"{p['name']}: drawn in {len(one)} pieces")
    other, e = [], TopExp_Explorer(one[0], TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current())
        if BRepAdaptor_Surface(f).GetType() == GeomAbs_Cylinder: other.append((f, BLACK))
        e.Next()
    return one[0], colour, other


@lru_cache
def files():
    """{a STEP file's name: its plugs}: those of a section of the arm, of what lies in its skin and comes off with that, and of each tool. No more than MOST in one, and those of one thing together where they fit."""
    from draw import SECTIONS
    by, out = {}, {}
    for p in plugs():
        section = next(name for name, on in SECTIONS if on == p["on"]); by.setdefault(f"tools/{p['tool'].replace(' ', '-')}" if p["tool"] else section + "-skin" * p["skin"], []).append(p)
    for name, mine in by.items():
        things, rows = {}, [[]]
        for p in mine: things.setdefault(p["name"].split(", plug in")[0].split(" plug, ")[0] if p["thing"] not in PAIRS else "pairs", []).append(p)
        for group in things.values():
            if len(rows[-1]) + len(group) > MOST: rows.append([])
            rows[-1] += group
        for k, row in enumerate(filter(None, rows), 1): out[f"{name}-plugs" + f"-{k}" * (k > 1)] = row
    return out


def said(row):
    """What a file of plugs is made of, in figures."""
    return [(p["name"], p["kind"], p["pins"], KINDS[p["kind"]](p["pins"]), np.round(p["pose"], 2).tolist(), [(np.round(q, 2).tolist(), d, *pin) for q, d, *pin in p["rods"]]) for p in row]


def beside_their_rooms():
    """The plugs that do not lie inside the room kept for them, in words: a joint's in its box, one of our boards' in the board's room or in one kept for its plugs, the gripper motor's in its box or, straight in, in the motor. Up to .1 mm beside it passes. What a rod does on its way to its wire is the wire's."""
    out = []
    for p in plugs():
        blocks, *_ = KINDS[p["kind"]](p["pins"]); r, o = p["pose"][:, :3], p["pose"][:, 3]; rooms = [solids.block(s["at"], np.array(s["axes"]), np.array(s["size"]) + .2) if s["kind"] == "box" else solids.block(np.mean(s["ends"], axis=0), r, np.array([s["d"], math.dist(*s["ends"]), s["d"]])) for s in p["rooms"]]
        left = 0.0
        for w, h, a, b in blocks:
            rest = solids.block(o + r[:, 2] * (a + b) / 2, r, np.array([w, h, b - a]))
            for room in rooms: rest = solids.cut(rest, room)
            left += solids.volume(rest) if solids.pieces(rest) else 0
        if left > .5: out.append(f"{p['name']}: {left:.0f} mm3 of it stand outside the room kept for it")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name, row in files().items():
        print(f"{name}: {len(row)}")
        for p in row: print(f"    {p['name']:52} {p['kind']:14}{p['pins']}  {', '.join(n for n, _ in p['cables']) or 'empty'}")
