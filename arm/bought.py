"""Everything bought, as plain shapes in the arm's own frame (mm, kg, zero pose). Read from arm/bought.toml; the plugs on
the joints' backs from arm/joints.toml; the stops' pins and rings from CAD/dims.py; the screws from CAD/screws.py.

    shapes()                                  what is on every arm and bench
    shapes({"hotend"})                        and with this fitted
    OPTIONS                                   what can be fitted
    AS_DRAWN                                  what of that is on the arm as it is designed, whatever tool it holds: every sum of weights counts it

Each shape is a dict:
    name, on ("bench" or the last joint that moves it), mass, hot (mm to keep clear, or None), kind:
    "box"        at (its centre), axes (3 x 3, its own x, y, z as columns), size (along them)
    "cylinder"   ends (two points), d, bore (or 0)
    "wire"       points, d;  stretch: which bundle of arm/wiring.toml it is, whose thickness and weight it then has
    "strip"      a bundle laid flat: points (its two ends), and at, axes, size as a box; turn = radius its wires bend with at its start, out of a mouth = (the joint's bore, how high over it the corner is)
    a box may also have  board = (its folder's name in Hardware/boards, origin, axes): one of our own boards, drawn. The box is the room it stays inside (checked by
                 Hardware/boards/check.py) and what the checks here use; the board itself is what is seen, in the simulator and in Fusion
    "weight"     at: carries its weight only. The screws, whose places the checks take from the drawn parts' holes
    seat = what sits in the printed skin. CAD/skin/try_skin.py looks whether it fits there
    hangs = the name of the wire that alone holds it
    sensor = how the motion sensor lies on a board of ours of which only the room stands on the arm yet: its axes as columns, in the arm's frame
    a box may also have  tapped = {thread: how deep}: in the middle of both ends of its longest side
    plugs also have  joint, out (the way they come out), pull, bend;  stop rings  stops (the joint)
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE), str(HERE.parent / "CAD"), str(HERE.parent / "CAD" / "probe")]
import dims  # noqa: E402
import meshes  # noqa: E402
import placing  # noqa: E402
import probes  # noqa: E402
import screws  # noqa: E402
import wiring  # noqa: E402

OPTIONS = ("tool plate", "gripper", "moving fingers", "hotend", "touch probe", "wired camera", "boards", "Rapido")
HEAD = None         # "Rapido": wherever the hotend is fitted, that printhead in place of the Orbiter, for whoever tries it (CAD/carriers/try_heads.py)
AS_DRAWN = ("wired camera", "boards")
FITTINGS = ((), ("tool plate", "wired camera"), ("gripper", "wired camera"), ("hotend",), ("hotend", "wired camera"),
            ("boards",), ("boards", "gripper", "wired camera"), ("boards", "hotend", "wired camera"), ("boards", "hotend", "Rapido", "wired camera"), ("boards", "touch probe", "wired camera"))    # what is ever fitted together

# the first word that fits gives the colour, in Fusion and in the simulator
COLOURS = [("carrier", (.95, .85, .2)), ("cap over", (.75, .75, .78)), ("camera yoke", (.75, .75, .78)), ("camera", (.2, .45, .9)), ("sensor", (.3, .8, .3)), ("plug, cap", (.95, .85, .2)), ("plug", (.95, .55, .1)),
           ("earth", (.3, .8, .3)), ("clamp", (.95, .85, .2)), ("strap", (.95, .85, .2)), ("saddle", (.95, .85, .2)), ("wire clip", (.95, .85, .2)), ("cradle", (.95, .85, .2)), ("bridge", (.95, .85, .2)), ("trunk", (.95, .85, .2)), ("lead", (.85, .1, .1)), ("wires", (.85, .1, .1)),
           ("stop ring", (.9, .4, .1)), ("heater", (.9, .3, .1)), ("nozzle", (.85, .65, .2)), ("board", (.1, .55, .3)), ("contact block", (.1, .55, .3)), ("converter", (.1, .55, .3)),
           ("screw", (.6, .62, .66)), ("pin", (.6, .62, .66)), ("", (.35, .36, .4))]


def _axes(x, z):
    x, z = np.array(x, float), np.array(z, float)
    z = z / np.linalg.norm(z)
    x = x - (x @ z) * z
    x = x / np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])


def _back(joint, spec):
    """The frame of a joint's back, as joints.toml describes it."""
    model, arm = np.column_stack(placing.frame(spec["model_axis"])), np.column_stack(placing.stand(joint))
    axis = np.array(joint["axis"], float)
    rear = np.array(joint["output_face"], float) - axis * (spec["ring_to_output"] + spec["body_len"])
    return rear, _axes(arm @ model.T @ np.array(spec["back_x"], float), -axis)


def frames(text, arm, catalogue):
    (_, left), (front, right) = text["bench"]["top"]
    out = {None: (np.zeros(3), np.eye(3)), "bench, front edge": (np.array([front, (left + right) / 2, 0.0]), np.eye(3))}
    for j in arm["joint"]:
        if "back_x" in catalogue[j["model"]]:
            out[f"{j['name']} rear"] = _back(j, catalogue[j["model"]])
    for f in _seats():
        out[f["name"]] = (np.array(f["origin"], float), _axes(f["x"], f["z"]))
    for name, f in text["frame"].items():
        o, r = out[f.get("in")]
        out[name] = (o + r @ np.array(f["origin"], float), r @ _axes(f["x"], f["z"]))
    for name, c in text.get("camera", {}).items():          # a camera that is given by where it stands and what it looks at
        if "stands_on" in c:                                # or by the top of its post, whereto it looks from above, and how far down
            (o, r), (back, below) = out[c["in"]], c["head"]
            top = o + r @ np.array(c["stands_on"], float)
            way = np.array(c["towards"], float) - top[:2]
            way /= np.linalg.norm(way)
            at = top + [*(back * way), below]
            c = c | {"at": at, "looks_at": at + [*way, -np.tan(np.radians(c["down"]))]}
        if "at" in c:
            at, look = np.array(c["at"], float), np.array(c["looks_at"], float) - np.array(c["at"], float)
            level = np.cross(look, [0.0, 0.0, 1.0])
            if np.linalg.norm(level) < 1e-6 * np.linalg.norm(look):
                raise ValueError(f"camera {name} looks straight up or down, so its picture has no level: give it a frame instead")
            out[f"camera, {name}"] = (at, _axes(level, look))
            if "head" in c:                                 # its printed head stands on a post, whose top is so far behind the camera's middle, level, and below it
                ahead, up = np.array([look[0], look[1], 0.0]) / np.hypot(*look[:2]), np.array([0.0, 0.0, 1.0])
                top, axes = at - c["head"][0] * ahead - c["head"][1] * up, _axes(ahead, up)
                out[f"camera head, {name}"] = (top, axes)
                foot = [*dims.PROBE_POSTS[0], dims.BASE_PLATE[2] + dims.PROBE_POST_LONG]       # the post's top, where it is drawn: the touch probe's
                out[f"camera post, {name}"] = (top - axes @ foot, axes)
    return out


def _seats():
    """Where something sits in the printed skin, as its drawing says."""
    return tomllib.loads((HERE.parent / "CAD" / "skin" / "seats.toml").read_text(encoding="utf-8"))["seat"]


def described(text):
    """Every shape of bought.toml, one for each of the skin's seats where it asks for a kind of them, and those of the touch probe that is fitted (CAD/probe/probes.toml)."""
    for s in text["shape"]:
        yield from [s] if "seat" not in s else [s | dict(name=s["name"].replace("*", f["name"]), on=f["on"], frame=f["name"]) for f in _seats() if f["of"] == s["seat"]]
    yield from probes.shapes()


def bench(folder=HERE):
    """The bench's top from above: its two corners, in the arm's own frame."""
    return tomllib.loads((Path(folder) / "bought.toml").read_text(encoding="utf-8"))["bench"]["top"]


def all_frames(folder=HERE):
    """Every frame in the arm's own: name -> (origin, axes as columns)."""
    arm, catalogue, text = (tomllib.loads((Path(folder) / f"{n}.toml").read_text(encoding="utf-8")) for n in ("arm", "joints", "bought"))
    return frames(text, arm, catalogue)


def _plugs(kinds, joint, spec, frame):
    link = {"J1": "bench"}.get(joint["name"], f"J{int(joint['name'][1]) - 1}")
    o, r = frame
    count = {}
    for what, x, y, turned in spec.get("plugs", []):
        count[what] = count.get(what, 0) + 1
        kind, called = kinds[what], what + (f" {count[what]}" if count[what] > 1 else "")
        if called in joint.get("caps", []):
            kind, called = (kinds["cap"], "cap") if what == "power" else (kinds["empty"], called)
        a, b, c = kind["size"]
        size = np.array([b, a, c] if turned else [a, b, c], float)
        yield dict(name=f"{joint['name']} plug, {called}", on=link, mass=kind["mass"],
                   hot=None, kind="box", at=o + r @ np.array([x, y, c / 2 - spec["board"]]), axes=r, size=size,
                   joint=joint["name"], out=r[:, 2], pull=kind["pull"], bend=kind["bend"])


def _stops(joints):
    """The hard stops' rings, from the sizes in dims.py. They sit on screws of CAD/screws.py."""
    at = {n: (np.array(j["output_face"], float), np.array(j["axis"], float), j["spec"]) for n, j in joints.items()}
    ring = {n: c - a * s["ring_to_output"] for n, (c, a, s) in at.items()}
    D, places = dims, []
    c = at["J1"][0]
    places.append(("J1", "bench", [c[0] + D.TURN_PIN_AT, c[1], ring["J1"][2] + D.BASE_SEAT], [0, 0, 1]))
    c = at["J2"][0]
    for turn in np.radians([-D.KEY_PIN_ANGLE, 180 - D.KEY_PIN_ANGLE]):
        places.append(("J2", "J1", [c[0] + D.KEY_PIN_R * np.cos(turn), ring["J2"][1] + D.PHU20_SEAT, c[2] + D.KEY_PIN_R * np.sin(turn)], [0, 1, 0]))
    c = at["J3"][0]
    places.append(("J3", "J2", [c[0] - D.FOLD_AT, ring["J3"][1] - D.PHU17_SEAT, c[2]], [0, -1, 0]))
    for i, (name, on, foot, along) in enumerate(places, 1):
        foot, along, (d, high, _) = np.array(foot, float), np.array(along, float), D.STOP_RING[name]
        rod = lambda n, a, b, d, bore, density, **more: dict(
            name=n, on=on, hot=None, kind="cylinder", ends=(foot + a * along, foot + b * along), d=d, bore=bore,
            mass=density * np.pi / 4 * (d ** 2 - bore ** 2) * (b - a), **more)
        low = D.STOP_RING_OFF[name]
        yield rod(f"stop ring {i}", low, low + high, d, D.STOP_PIN, 1.2e-6, stops=name)


def _board(name, room, places):
    """Where one of our own boards lies in the room kept for it, from the place.toml beside it, and whether it is shown with this box: once, however many it has."""
    home = HERE.parent / "Hardware" / "boards" / name
    if not (home / f"{name}.step").is_file():
        raise ValueError(f"arm/bought.toml has the board {name} in {room!r}, and there is no {name}.step in Hardware/boards/{name}")
    found = [p for p in tomllib.loads((home / "place.toml").read_text(encoding="utf-8"))["place"] if room in p["room"]]
    if len(found) != 1:
        raise ValueError(f"Hardware/boards/{name}/place.toml has {len(found)} places for {room!r}")
    o, r = places[found[0].get("frame")]
    return name, o + r @ np.array(found[0]["origin"], float), r @ _axes(found[0]["x"], found[0]["z"]), room == found[0]["room"][0]


def _screws(joints):
    """Each group's weight, at its joint's face or at the middle of the part its heads sit on. Where each one is: CAD/fasteners.py."""
    drawn = meshes.parts()
    for group, size, long, head, _, part, _, count, circle, *_ in screws.SCREWS:
        at = np.array(joints[circle[0]]["output_face"] if circle else drawn[part]["centre"], float)
        yield dict(name=f"screws, {group}", on=drawn[part]["on"], hot=None, kind="weight", at=at, mass=count * screws.weight(size, long, head))


def _fitted(what, fitted):
    """Which of the options a thing asks for are fitted: None = it is there without any, [] = it is not there."""
    if "fitted" not in what:
        return None
    needs = [what["fitted"]] if isinstance(what["fitted"], str) else what["fitted"]
    if set(needs) - set(OPTIONS):
        raise ValueError(f"arm/bought.toml asks for {set(needs) - set(OPTIONS)}; there is {OPTIONS}")
    return [n for n in needs if n in fitted]


def shapes(fitted=(), folder=HERE):
    """The shapes of what is fitted. `folder` holds arm.toml, joints.toml and bought.toml."""
    fitted, folder = set(fitted), Path(folder)
    if fitted - set(OPTIONS):
        raise ValueError(f"cannot fit {fitted - set(OPTIONS)}; there is {OPTIONS}")
    fitted |= {HEAD} if HEAD and "hotend" in fitted else set()
    arm, catalogue, text = (tomllib.loads((folder / f"{n}.toml").read_text(encoding="utf-8")) for n in ("arm", "joints", "bought"))
    joints = {j["name"]: dict(j, spec=catalogue[j["model"]]) for j in arm["joint"]}
    places, out = frames(text, arm, catalogue), [*_stops(joints), *_screws(joints)]
    for j in arm["joint"]:
        if f"{j['name']} rear" in places:
            out += _plugs(text["plug"], j, catalogue[j["model"]], places[f"{j['name']} rear"])
    for s in described(text):
        if _fitted(s, fitted) == []:
            continue
        if s.get("not_with") in fitted or s.get("frame") not in places:
            continue
        o, r = places[s.get("frame")]
        put = lambda p: o + r @ np.array(p, float)
        shape = dict(name=s["name"], on=s["on"], mass=s.get("mass", 0.0), hot=s.get("hot"))
        if "box" in s:
            low, high = (np.array(v, float) for v in s["box"])
            if not (low < high).all():
                raise ValueError(f"{s['name']}: its low corner is not below its high one")
            shape.update(kind="box", at=put((low + high) / 2), axes=r, size=high - low, **({"tapped": s["tapped"]} if "tapped" in s else {}),
                         **({"legs": {n: put(p) for n, p in s["legs"].items()}, "legs_look": r @ np.array(s["legs_look"])} if "legs" in s else {}))
        elif "cylinder" in s:
            a, b, d = s["cylinder"]
            shape.update(kind="cylinder", ends=(put(a), put(b)), d=d, bore=s.get("bore", 0.0))
        else:
            points = [put(p) for p in s.get("wire", s.get("strip"))]
            d, grams = wiring.bundle(s["stretch"], fitted, folder) if "stretch" in s else (s["thick"], s.get("per_metre", 0.0))
            long = sum(np.linalg.norm(b - a) for a, b in zip(points, points[1:]))
            shape.update(kind="wire", points=points, d=d, mass=grams * long * 1e-6, stretch=s.get("stretch"))
            if "strip" in s:
                wide, high = s["size"]
                along = (points[1] - points[0]) / long                  # the way it runs is exact; `up` gives way
                up = r @ np.array(s["up"], float)
                shape.update(kind="strip", at=(points[0] + points[1]) / 2, axes=_axes(along, up - (up @ along) * along),
                             size=np.array([long, wide, high]), turn=s.get("turn"),
                             mouth=(joints[s["mouth"]]["spec"]["bore_d"], np.linalg.norm(points[0] - joints[s["mouth"]]["output_face"])) if "mouth" in s else None)
        shape.update({k: s[k] for k in ("seat", "hangs") if k in s})
        if "sensor" in s:
            shape["sensor"] = np.array(s["sensor"], float)
        if "board" in s and "seat" in s:          # it lies in its seat as it lies in its own file
            shape["board"], shape["shown"] = (s["board"], o, r), True
        elif "board" in s:
            *shape["board"], shape["shown"] = _board(s["board"], s["name"], places)
        if "printed" in s:              # drawn in the frame its first box is given in, and shown with that one. `copy`: which one, if there are several
            shape["copy"] = s.get("copy", 1)
            first = next((q for q in out if (q.get("printed"), q.get("copy")) == (s["printed"], shape["copy"])), None)
            shape["printed"], shape["board"], shape["shown"] = s["printed"], first["board"] if first else (s["printed"], o, r), first is None
        out.append(shape)
    return out


def cameras(fitted=(), folder=HERE):
    """The arm's cameras that are fitted: name, on, where its lens's front is, the way its picture's right and up point and the way
    it looks; its lens as the angle from top to bottom, and its picture's size."""
    folder = Path(folder)
    arm, catalogue, text = (tomllib.loads((folder / f"{n}.toml").read_text(encoding="utf-8")) for n in ("arm", "joints", "bought"))
    places, lens, out = frames(text, arm, catalogue), text["lens"], []
    wide, high = lens["pixels"]
    for name, c in text.get("camera", {}).items():
        on_now = _fitted(c, fitted)
        if on_now == []:
            continue
        o, r = places[c["frame"] if "frame" in c else f"camera, {name}"]
        right, look = r[:, 0], r[:, 2]
        front = c.get("front", lens["front"])
        front = front[on_now[0]] if isinstance(front, dict) else front
        out.append(dict(name=name, on=c["on"], at=o + front * look, right=right, up=np.cross(right, look), look=look, pixels=(wide, high),
                        fovy=float(np.degrees(2 * np.arctan(np.tan(np.radians(c.get("hfov", lens["hfov"]) / 2)) * high / wide)))))
    return out


def on_tool_face(name, folder=HERE):
    """A frame of bought.toml as a 4 x 4 pose in the tool face's own frame, mm."""
    places, out = all_frames(folder), np.eye(4)
    (o, r), (o1, r1) = places["tool face"], places[name]
    out[:3, :3], out[:3, 3] = r.T @ r1, r.T @ (o1 - o)
    return out


def from_tool_face(name, fitted, folder=HERE):
    """How far a shape's far end stands out from the tool face, mm."""
    text = tomllib.loads((Path(folder) / "bought.toml").read_text(encoding="utf-8"))["frame"]["tool face"]
    s, z = next(s for s in shapes(fitted, folder) if s["name"] == name), np.array(text["z"], float)
    far = (s["at"] @ z + np.abs(s["axes"].T @ z) @ s["size"] / 2) if s["kind"] == "box" else max(p @ z for p in s["ends"])
    return float(far - np.array(text["origin"], float) @ z)


def boxes(start, folder=HERE):
    """The boxes whose names start like this, in the frame they are described in: name -> (low corner, high corner, mass)."""
    text = tomllib.loads((Path(folder) / "bought.toml").read_text(encoding="utf-8"))["shape"]
    return {s["name"]: (np.array(s["box"][0], float), np.array(s["box"][1], float), s["mass"]) for s in text if s["name"].startswith(start) and "box" in s}


ROOM, PINS = ", room for ", ", pins"       # in the names of what is only kept free until the board is drawn


def is_wire(name):
    return name.startswith("wires")


def is_room(name):
    return ROOM in name or PINS in name


def centre(s):
    if s["kind"] in ("box", "strip", "weight"):
        return s["at"]
    if s["kind"] == "cylinder":
        return (s["ends"][0] + s["ends"][1]) / 2
    legs = [(np.linalg.norm(b - a), (a + b) / 2) for a, b in zip(s["points"], s["points"][1:])]
    return sum(n * m for n, m in legs) / sum(n for n, _ in legs)


if __name__ == "__main__":
    for f in FITTINGS:
        kept = [s for s in shapes(f) if s["on"] != "bench"]
        print(f"{' + '.join(f) or 'nothing fitted':<26}{len(shapes(f)):3} shapes, {sum(s['mass'] for s in kept):.3f} kg on the arm")
