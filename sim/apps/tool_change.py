"""The arm changes its tools by itself, and levels the bed with its touch probe.

    python sim/apps/tool_change.py                          plans every motion and checks it. Writes nothing
    python sim/apps/tool_change.py "take hotend" "level"    only these
    python sim/apps/tool_change.py --out=<folder>           writes them as well, each to <folder>/<motion>/path.npz
    python sim/apps/tool_change.py --print=<folder>         only the ways to and from a print, joined to <folder>/path.npz of toolpath/generate.py and checked
                                                            against the finished print. Again whenever that path was made again. Left out: out/toolpath/3DBenchy
    python sim/apps/tool_change.py --skin                   checks them with the arm's printed skin in the way as well
    python sim/apps/tool_change.py --view "take hotend"     shows one in MuJoCo's viewer, in real time

The holders, where they stand and how fast the arm moves are in tool_change.toml, next to this file. It is a proposal: see there.

How a tool is let go: the arm slides it into its holder from the side, a little high, and goes down. Four pins of the holder now stand beside the
lock ring's two lever ends. J6 turns by 30 degrees; the ring stands still, so it opens, and the tool stays lying in the holder's recess. Taking
it is the same backwards.

What is checked, at every step of 0.02 s: every joint inside its limits, slower than it may turn and gently enough, and nothing touching:
the arm, the holders, both tools, the hot plate and the bench. Not in it: forces, and parts that are a little off.

For other programs:
    m, d = scene(extra_world="")                    the arm with a bare tool flange, hot plate, holders, hotend and touch probe; extra_world = more of MuJoCo's XML
    m, d = scene(tools=("gripper",), plate=False)   the arm with only the gripper and its holder, no hot plate: powder and a hot hotend never share the bench
    place(m, d, q_deg, tool, ring_deg)              arm, lock ring and the tools where they are in one row of a motion; tool = 0 nothing, 1 hotend, 2 touch probe,
                                                    3 gripper. opening = how far each of its fingers stands off a cup's handle, mm
    REST_DEG                                        the pose in which every motion begins and ends

A motion's file has the columns of toolpath/generate.py and two more: tool (what is on the arm, see tool_names) and ring_deg (the lock ring against
the flange: 0 locked, -30 open). x, y, z and nozzle_x.. are the tool's tip and the way it points; without a tool, the tool face's middle.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import tomllib
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[2]
PARTS = REPO / "out" / "tool-change" / "parts"          # the proposed parts' shapes, kept
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "arm")]

import bought  # noqa: E402
import kinematics  # noqa: E402
import meshes  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import printer  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
HOLDERS, HOLDER, MOVE, REST, LEVEL = (CFG[k] for k in ("holders", "holder", "move", "rest", "level"))
DT = 0.02                       # seconds from row to row
TOOLS = ("nothing", "hotend", "touch probe", "gripper")
PRINTING = ("hotend", "touch probe")                    # the tools on the bench for a print
KINDS = ("travel", "take", "let go", "touch")
PROPOSED = dict(RING_LEVERS=[0.0, 180.0], RESTS=[13.5, 136.5, 193.5, 316.5])       # against CAD/dims.py: 45 degrees further round
LOBE = 5.0                      # the tool plate's one lobe more, degrees
METAL, STEEL, HOLD, DARK = "0.74 0.76 0.79 1", "0.15 0.15 0.17 1", "0.93 0.55 0.13 1", "0.12 0.12 0.14 1"
NOT_SHOWN = ("fixed camera", "filament path, spool", "forearm board")       # their place or shape is not settled: still in the way, not in the picture
FACE = np.eye(4)                # the tool face in the arm's zero pose
FACE[:3, 3], FACE[:3, :3] = (lambda f: (f[0], f[1]))(bought.all_frames()["tool face"])
TIP = {0: np.eye(4), 1: printer.tool_pose(), 2: kinematics.pose([1, 0, 0], [0, 0, 1], [0, 0, 75.0]),
       3: bought.on_tool_face("gripper")}
TIP[3][:3, 3] = [0, 0, bought.from_tool_face("gripper, finger +", {"gripper"})]


# ---- where things stand

def face_pose(at, radius, height, turn=0.0):
    """The tool face looking straight down at `radius` from J1, `at` degrees round it. The tool face's -y points outwards: that is how a tool slides in."""
    a, t = math.radians(at), math.radians(turn)
    y, out = np.array([-math.cos(a), -math.sin(a), 0.0]), np.array([0.0, 0.0, -1.0])
    up = np.cross(y, out)
    p = np.eye(4)
    p[:3, 0], p[:3, 1], p[:3, 2], p[:3, 3] = math.cos(t) * up + math.sin(t) * y, -math.sin(t) * up + math.cos(t) * y, out, [-radius * y[0], -radius * y[1], height]
    return p


def waiting(tool):
    """The tool face's pose for a tool that lies in its holder: turned by what opens the ring."""
    return face_pose(HOLDERS["at"][TOOLS[tool]], HOLDERS["radius"], HOLDERS["face"], MOVE["turn"])


# ---- shapes

@lru_cache
def proposed():
    """Lock ring, tool flange and tool plate as proposed: for each its triangles' file and its convex pieces. Drawn by the CAD's own scripts, and kept."""
    texts = [(REPO / "CAD" / f).read_bytes() for f in ("dims.py", "wrist/wrist_fusion.py", "parts_fusion.py", "mounts.py")]
    key = hashlib.sha256(b"".join(texts) + repr((PROPOSED, LOBE, HOLDER)).encode()).hexdigest()[:12]
    folder = PARTS
    index = folder / f"{key}.json"
    if not index.exists():
        folder.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(REPO / "CAD" / "trials"))
        import dims
        import mounts
        import outside
        import solids
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
        outside.sizes(**PROPOSED)
        shapes = {n: outside.part(n).shape() for n in ("lock ring", "tool flange", "tool plate")}
        high = dims.FLANGE + dims.MOUNT_GAP
        shapes["tool plate"] = BRepAlgoAPI_Fuse(shapes["tool plate"], solids.cylinder(mounts.on_flange(dims.MOUNT_AT, LOBE, high), mounts.on_flange(dims.MOUNT_AT, LOBE, high + dims.TOOL_PLATE), 2 * dims.TOOL_LOBE)).Shape()
        outside.sizes()
        h = HOLDER
        x0, x1, y0, y1 = h["size"]
        top, under, foot = high_of("wall"), high_of("under"), HOLDERS["face"]
        plate = solids.box([x0, y0, top], [x1, y1, under])
        for tool in (solids.box([h["mouth"][0], h["back"], top - 1], [h["mouth"][1], y1 + 1, under + 1]), solids.cylinder([0, 0, top - 1], [0, 0, top + h["wall"]], h["recess"])):
            plate = BRepAlgoAPI_Cut(plate, tool).Shape()
        for low, up in post_boxes(foot):
            plate = BRepAlgoAPI_Fuse(plate, solids.box(low, up)).Shape()
        shapes["holder"] = plate
        made = {}
        for n, s in shapes.items():
            file = folder / f"{key}, {n}.stl"
            meshes.write_stl(file, meshes.triangles(s, .1, .3))
            made[n] = dict(seen=str(file.name), pieces=meshes.pieces(s) if n in ("lock ring", "tool flange") else [])
        index.write_text(json.dumps(made), encoding="utf-8")
    return {n: dict(p, seen=folder / p["seen"]) for n, p in json.loads(index.read_text(encoding="utf-8")).items()}


def high_of(what):
    """The holder's levels, out from the tool face of a tool that lies in it."""
    floor = 8.0 + HOLDER["air"]
    return {"wall": floor - HOLDER["wall"], "floor": floor, "under": floor + HOLDER["floor"]}[what]


def post_boxes(foot):
    x0, x1, y0, _ = HOLDER["size"]
    for a, b in ((x0, x0 + HOLDER["post"]), (x1 - HOLDER["post"], x1)):
        yield [a, y0, high_of("under")], [b, y0 + 16, foot - 5]
    yield [x0 - 6, y0 - 26, foot - 5], [x1 + 6, y0 + 32, foot - .5]


def _v(values, scale=.001):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _box(name, low, high, colour, more=arm_model.TOUCHED):
    low, high = np.array(low, float), np.array(high, float)
    return f'<geom name="{name}" type="box" pos="{_v((low + high) / 2)}" size="{_v((high - low) / 2)}" rgba="{colour}" {more}/>'


def _at(p):
    """A pose as MuJoCo's attributes: x and y axes."""
    return f'pos="{_v(p[:3, 3])}" xyaxes="{_v(p[:3, 0], 1)} {_v(p[:3, 1], 1)}"'


def holder_xml(place_, at):
    """One holder: seen as drawn, touched as boxes. The round step is cut into strips."""
    name, h = f"holder, {place_}", HOLDER
    x0, x1, y0, y1 = h["size"]
    (left, right), r = h["mouth"], h["recess"] / 2
    geoms = [f'<geom name="{name}" type="mesh" mesh="holder" rgba="{HOLD}" mass="0" {arm_model.SEEN}/>']
    for i, (a, b) in enumerate(((x0, left), (right, x1))):
        geoms.append(_box(f"{name}, rail {i + 1}", [a, h["back"], high_of("floor")], [b, y1, high_of("under")], HOLD))
    geoms.append(_box(f"{name}, back", [x0, y0, high_of("wall")], [x1, h["back"], high_of("under")], HOLD))
    edges = np.append(np.arange(h["back"], y1, 4.0), y1)
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        near = 0.0 if a * b < 0 else min(abs(a), abs(b))
        out = math.sqrt(max(r * r - near * near, 0.0))
        geoms += [_box(f"{name}, wall {i + 1}{s}", [lo, a, high_of("wall")], [hi, b, high_of("floor")], HOLD) for s, lo, hi in (("a", x0, min(left, -out)), ("b", max(right, out), x1))]
    geoms += [_box(f"{name}, post {i + 1}", low, up, HOLD) for i, (low, up) in enumerate(post_boxes(HOLDERS["face"]))]
    out, side, thick = h["pins"]
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        x = sx * math.sqrt(out * out - side * side)
        geoms.append(f'<geom name="{name}, pin {i + 1}" type="cylinder" fromto="{_v([x, sy * side, -h["pin_tip"]])} {_v([x, sy * side, high_of("wall")])}" size="{thick / 2000:.6g}" rgba="{DARK}" mass="0"/>')
    return f'<body name="{name}" {_at(face_pose(at, HOLDERS["radius"], HOLDERS["face"]))}>' + "\n".join(geoms) + "</body>\n"


def _foot(name, colour, thick, mass):
    """A tool's square foot with its rounded corners, in the tool face's frame."""
    half, r = 24.0, 5.0
    turn = np.radians(np.arange(0, 91, 15))
    corner = np.column_stack([half - r + r * np.cos(turn), half - r + r * np.sin(turn)])
    ring = np.concatenate([corner @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) for a in np.radians([0, 90, 180, 270])])
    corners = np.concatenate([np.column_stack([ring, np.full(len(ring), z)]) for z in (8.0, 8.0 + thick)])
    slug = name.replace(" ", "_").replace(",", "")
    return f'<mesh name="{slug}" vertex="{_v(corners.ravel())}" inertia="convex"/>', f'<geom name="{name}" type="mesh" mesh="{slug}" rgba="{colour}" mass="{mass}"/>'


def _cornerless(s, near):
    """A box without the corner that would come nearer to the tool face than `near`: its mesh and its geom."""
    signs = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])
    corners = s["at"] + (signs * s["size"] / 2) @ s["axes"].T
    out = (corners - FACE[:3, 3]) @ FACE[:3, 2]
    kept = list(corners[out >= near])
    for i in range(8):
        for k in range(i):
            if abs(signs[i] - signs[k]).sum() == 2 and (out[i] - near) * (out[k] - near) < 0:
                kept.append(corners[i] + (near - out[i]) / (out[k] - out[i]) * (corners[k] - corners[i]))
    slug = s["name"].replace(" ", "_").replace(",", "")
    colour = "{:.3g} {:.3g} {:.3g} 1".format(*next(c for w, c in bought.COLOURS if w in s["name"]))
    return f'<mesh name="{slug}" vertex="{_v(np.ravel(kept))}" inertia="convex"/>', f'<geom name="{s["name"]}" type="mesh" mesh="{slug}" rgba="{colour}" mass="{s["mass"]:.6g}"/>'


def tool_xml(tool, assets):
    """One tool, free to be put anywhere. Its body's frame is the arm's own in the zero pose, as if it sat on the flange there."""
    there = {s["name"] for s in bought.shapes(())}
    geoms, bench = [], []
    if tool == 1:
        for s in bought.shapes({"hotend"}):
            if s["name"] == "hotend, frame":
                mesh, foot = _foot(s["name"], METAL, s["size"].min(), s["mass"])
                assets.append(mesh)
                geoms.append(f'<body name="hotend, foot" {_at(FACE)}>{foot}</body>')
            elif s["name"] in CFG["toolhead"]["starts"]:
                mesh, shape = _cornerless(s, CFG["toolhead"]["starts"][s["name"]])
                assets.append(mesh)
                geoms.append(shape)
            elif s["name"] not in there:
                (geoms if s["on"] == "J6" else bench).extend(arm_model._bought(s, assets))
    elif tool == 3:
        side = _v(FACE[:3, :3] @ bought.on_tool_face("gripper")[:3, 1], 1)
        fingers = {"+": [], "-": []}
        for s in bought.shapes({"gripper"}):
            if s["name"] not in there:
                name = f"gripper, {s['name']}" if s["name"].startswith("tool plate") else s["name"]
                made = arm_model._bought(dict(s, name=name), assets)
                (fingers[s["name"][16]] if s["name"].startswith("gripper, finger ") else geoms).extend(made)
        for sign, shapes_ in fingers.items():
            geoms.append(f'<body name="gripper, finger {sign}, itself"><joint name="gripper, finger {sign}" type="slide" axis="{side}"/>' + "\n".join(shapes_) + "</body>")
    else:
        for s in bought.shapes({"tool plate"}):
            if s["name"] not in there:
                geoms += [g.replace('name="', 'name="touch probe, ', 1) for g in arm_model._bought(s, assets)]
        inner = []
        for s in CFG["probe"]:
            if "foot" in s:
                mesh, foot = _foot(s["name"], s["colour"], s["foot"], 0.05)
                assets.append(mesh)
                inner.append(foot)
            elif "wire" in s:
                inner += [f'<geom name="{s["name"]}, stretch {i}" type="capsule" fromto="{_v(a)} {_v(b)}" size="{s["thick"] / 2000:.6g}" rgba="{s["colour"]}" mass="0.001"/>'
                          for i, (a, b) in enumerate(zip(s["wire"], s["wire"][1:]), 1)]
            elif "box" in s:
                inner.append(_box(s["name"], *s["box"], s["colour"], 'mass="0.01"'))
            elif "cylinder" in s:
                a, b, d = s["cylinder"]
                inner.append(f'<geom name="{s["name"]}" type="cylinder" fromto="{_v(a)} {_v(b)}" size="{d / 2000:.6g}" rgba="{s["colour"]}" mass="0.01"/>')
            else:
                inner.append(f'<geom name="{s["name"]}" type="sphere" pos="{_v(s["ball"][0])}" size="{s["ball"][1] / 2000:.6g}" rgba="{s["colour"]}" mass="0.001"/>')
        geoms.append(f'<body name="touch probe, itself" {_at(FACE)}>' + "\n".join(inner) + "</body>")
    # the drawn plate is what is seen; its outline is what touches
    geoms = [g.replace("/>", ' group="3"/>', 1) if 'group="' not in g and any(f'name="{p}tool plate{e}' in g for p in ("", "touch probe, ", "gripper, ") for e in ('"', ", lobe")) else g for g in geoms]
    geoms = [g for g in geoms if 'tool plate, look"' not in g]
    geoms.append(f'<geom name="{TOOLS[tool]}, its plate" type="mesh" mesh="proposed_tool_plate" rgba="{METAL}" mass="0" {arm_model.SEEN}/>')
    return f'<body name="{TOOLS[tool]}" gravcomp="1"><freejoint name="{TOOLS[tool]}"/>' + "\n".join(geoms) + "</body>\n", bench


def scene_xml(extra_world="", skin="seen", tools=PRINTING, plate=True, extra=""):
    """extra_world stands on the bench; extra goes to the top level: meshes, options."""
    made, assets, loose, bench = proposed(), [], "", []
    for n, p in made.items():
        slug = "holder" if n == "holder" else "proposed_" + n.replace(" ", "_")
        assets.append(f'<mesh name="{slug}" file="{p["seen"].as_posix()}" scale=".001 .001 .001" inertia="shell"/>')
        assets += [f'<mesh name="{slug}_{i}" vertex="{_v(np.ravel(c))}" inertia="convex"/>' for i, c in enumerate(p["pieces"], 1)]
    for tool in tools:
        text, more = tool_xml(TOOLS.index(tool), assets)
        loose, bench = loose + text, bench + more
    assets = [a for a in dict.fromkeys(assets) if not a.startswith(('<mesh name="tool_plate"', '<mesh name="gripper_tool_plate"'))]        # the proposed one is shown instead
    stands = HOLDERS["at"] if plate else {n: HOLDERS["at"][n] for n in tools}
    world = (printer.world_xml() if plate else "") + "".join(holder_xml(n, a) for n, a in stands.items()) + "\n".join(bench) + loose + extra_world
    lines = arm_model.build_xml(world=world, extra=extra, skin=skin).splitlines()
    drawn = lambda line, part: line.lstrip().startswith((f'<geom name="{part}"', f'<geom name="{part}, piece'))
    lines = [line for line in lines if not drawn(line, "lock ring") and not drawn(line, "tool flange")]
    def geoms(part, colour):
        slug = "proposed_" + part.replace(" ", "_")
        yield f'<geom name="{part}" type="mesh" mesh="{slug}" rgba="{colour}" mass="0.05" {arm_model.SEEN}/>'
        for i in range(1, len(made[part]["pieces"]) + 1):
            yield f'<geom name="{part}, piece {i}" type="mesh" mesh="{slug}_{i}" rgba="{colour}" {arm_model.TOUCHED}/>'
    at = next(i for i, line in enumerate(lines) if '<body name="tool"' in line)
    lines[at:at] = [*geoms("tool flange", arm_model.METAL), '<body name="lock ring, turning" gravcomp="1">', f'<joint name="lock ring" type="hinge" pos="{_v(FACE[:3, 3])}" axis="{_v(FACE[:3, 2], 1)}"/>',
                    *geoms("lock ring", STEEL), "</body>"]
    text = "\n".join(lines)
    text = text.replace("  <asset>\n", "  <asset>\n" + "\n".join(assets) + "\n", 1)
    # a tool on the flange sits in it: room.py checks that it comes off, the CAD checks the seat
    itself = {"hotend": ("hotend, foot",), "touch probe": ("touch probe, itself",), "gripper": ("gripper, finger +, itself", "gripper, finger -, itself")}
    apart = "".join(f'<exclude body1="{t}" body2="{b}"/>' for n in tools for t in (n, *itself[n]) for b in ("link6", "lock ring, turning", "tool"))
    apart += '<exclude body1="link6" body2="lock ring, turning"/><exclude body1="link5" body2="lock ring, turning"/>'
    return text.replace("</contact>", apart + "</contact>", 1)


def scene(extra_world="", skin="seen", tools=PRINTING, plate=True, extra=""):
    m = mujoco.MjModel.from_xml_string(scene_xml(extra_world, skin, tools, plate, extra))
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(NOT_SHOWN):
            m.geom_rgba[g, 3] = 0.0
    d = mujoco.MjData(m)
    place(m, d, REST_DEG, 0, -MOVE["turn"])
    return m, d


@lru_cache
def _resting():
    """Each tool's free pose while it waits: (x, y, z, quaternion)."""
    out = {}
    for tool in (1, 2, 3):
        p, quat = waiting(tool) @ np.linalg.inv(FACE), np.zeros(4)
        mujoco.mju_mat2Quat(quat, p[:3, :3].ravel())
        out[tool] = np.concatenate([p[:3, 3] / 1000, quat])
    return out


def place(m, d, q_deg, tool, ring_deg, opening=0.0):
    """Arm, lock ring and the tools as they are in one row of a motion."""
    joint = lambda n: m.jnt_qposadr[m.joint(n).id]
    d.qpos[:6] = np.radians(q_deg)
    d.qpos[joint("lock ring")] = math.radians(ring_deg) * RING_WAY
    there = {m.joint(j).name for j in range(m.njnt)}
    for sign in (1, -1):
        if (finger := f"gripper, finger {'+' if sign > 0 else '-'}") in there:
            d.qpos[joint(finger)] = sign * opening / 1000
    for t, p in _resting().items():
        if TOOLS[t] in there:
            d.qpos[joint(TOOLS[t]):joint(TOOLS[t]) + 7] = p
    mujoco.mj_kinematics(m, d)
    if tool:
        b, at = m.body("link6").id, joint(TOOLS[tool])
        d.qpos[at:at + 3], d.qpos[at + 3:at + 7] = d.xpos[b], d.xquat[b]
        mujoco.mj_kinematics(m, d)


# the tool face's angles run from up towards its y; seen along the hinge's axis, which points out, that is the positive way
RING_WAY = 1.0
ARM = kinematics.load()


def solve(pose, near=None, arm=None):
    """The arm's angles for a pose: the nearest to those before, or, to begin with, elbow up with the wrist on the side the printing job keeps."""
    found = [np.asarray(q) for q in (arm or ARM).ik(pose)]
    if near is None:
        found = [q for q in found if ARM.working(q) and q[4] * printer.PRINT["wrist"] > 0]
        return min(found, key=lambda q: abs(q[5])) if found else None
    found = [q for q in found if np.abs(q - near).max() < math.radians(12)]
    return min(found, key=lambda q: np.abs(q - near).max()) if found else None


REST_DEG = np.degrees(solve(face_pose(REST["at"], REST["radius"], REST["face"], REST["turn"]))).round(3)


# ---- motions

ALLOWED = motion.allowed_speeds()


def smooth(u):
    """0 to 1, starting and stopping without a jerk."""
    return u ** 3 * (10 - 15 * u + 6 * u * u)


class Motion:
    """Rows of a motion, put together piece by piece. Every piece starts and ends at rest."""

    def __init__(self, start_deg, tool):
        self.rows, self.tool, self.ring = [np.array(start_deg, float)], tool, 0.0 if tool else -MOVE["turn"]
        self.tools, self.rings, self.kinds = [tool], [self.ring], ["travel"]

    @property
    def q(self):
        return np.radians(self.rows[-1])

    @property
    def pose(self):
        return ARM.fk(self.q)

    def _add(self, rows, kind, rings=None):
        self.rows += list(rows)
        self.tools += [self.tool] * len(rows)
        self.rings += list(rings) if rings is not None else [self.ring] * len(rows)
        self.kinds += [kind] * len(rows)

    def _timed(self, at, seconds):
        """How long a piece has to take: `at` gives the joints in degrees for shares from 0 to 1 of the way."""
        n = 200
        q = at(smooth(np.linspace(0, 1, n + 1)))
        speed = (np.abs(np.diff(q, axis=0)).max(axis=0) * n / (MOVE["share"] * ALLOWED)).max()
        hard = math.sqrt(np.abs(np.diff(q, 2, axis=0)).max() * n * n / MOVE["hardest"])
        return max(seconds, speed, hard, DT)

    def _go(self, at, seconds, kind, ring_by=0.0, even=False):
        n = max(1, math.ceil(self._timed(at, seconds) / DT))
        s = np.arange(1, n + 1) / n if even else smooth(np.arange(1, n + 1) / n)
        self._add(at(s), kind, self.ring + ring_by * s if ring_by else None)
        self.ring += ring_by

    def joints(self, to_deg, kind="travel", seconds=0.0, ring_by=0.0):
        a, b = self.rows[-1], np.asarray(to_deg, float)
        self._go(lambda s: a + np.outer(s, b - a), seconds, kind, ring_by)
        return self

    def way(self, pose_at, long, speed, kind="travel", even=False):
        """Along poses of the tool face: pose_at(share), `long` mm, no faster than `speed` at its fastest. even = at that speed all the way: for a slow
        search that ends at a touch."""
        near = [self.q]
        for s in np.linspace(0, 1, max(8, math.ceil(long / 2)) + 1)[1:]:
            q = solve(pose_at(s), near[-1])
            if q is None:
                raise RuntimeError(f"the arm cannot follow a straight way at {pose_at(s)[:3, 3].round()} mm")
            near.append(q)
        shares, coarse = np.linspace(0, 1, len(near)), np.array(near)

        def at(share):
            out = []
            for s in share:
                guess = np.array([np.interp(s, shares, c) for c in coarse.T])
                out.append(solve(pose_at(s), guess))
            return np.degrees(out)
        self._go(at, (1.0 if even else 1.875) * long / speed, kind, even=even)
        return self

    def line(self, by, speed, kind="travel"):
        """Straight, by so many millimetres in the arm's frame, the tool face keeping its direction."""
        start, by = self.pose, np.array(by, float)

        def pose_at(s):
            p = start.copy()
            p[:3, 3] += s * by
            return p
        return self.way(pose_at, float(np.linalg.norm(by)), speed, kind)

    def wait(self, seconds, kind="travel"):
        self._add([self.rows[-1]] * round(seconds / DT), kind)
        return self


def outwards(tool):
    a = math.radians(HOLDERS["at"][TOOLS[tool]])
    return np.array([math.cos(a), math.sin(a), 0.0])


def take(tool):
    m, name = Motion(REST_DEG, 0), "take"
    over = waiting(tool)
    over[2, 3] += MOVE["above"]
    m.joints(np.degrees(solve(over)))
    m.line([0, 0, 15 - MOVE["above"]], MOVE["free"], name).line([0, 0, -15], MOVE["seat"], name)
    m.tool = tool                       # it sits on the flange: from here on it goes where the flange goes
    m.wait(MOVE["wait"], name)
    q = m.rows[-1].copy()
    q[5] -= MOVE["turn"]
    m.joints(q, name, 1.875 * MOVE["turn"] / MOVE["ring"], ring_by=MOVE["turn"]).wait(MOVE["wait"], name)
    m.line([0, 0, MOVE["lift"]], MOVE["seat"], name).line(-MOVE["draw"] * outwards(tool), MOVE["slide"], name)
    return m.joints(REST_DEG)


def let_go(tool):
    m, name = Motion(REST_DEG, tool), "let go"
    before = face_pose(HOLDERS["at"][TOOLS[tool]], HOLDERS["radius"] - MOVE["draw"], HOLDERS["face"] + MOVE["lift"])
    m.joints(np.degrees(solve(before)))
    m.line(MOVE["draw"] * outwards(tool), MOVE["slide"], name).line([0, 0, -MOVE["lift"]], MOVE["seat"], name).wait(MOVE["wait"], name)
    q = m.rows[-1].copy()
    q[5] += MOVE["turn"]
    m.joints(q, name, 1.875 * MOVE["turn"] / MOVE["ring"], ring_by=-MOVE["turn"]).wait(MOVE["wait"], name)
    m.tool = 0
    m.line([0, 0, 15], MOVE["seat"], name).line([0, 0, MOVE["above"] - 15], MOVE["free"], name)
    return m.joints(REST_DEG)


def level():
    """A grid of touches over the hot plate, there and back in rows. The tool face keeps the same side to the arm, so that J6 stands still."""
    m, plate = Motion(REST_DEG, 2), printer.PLATE
    long, over = TIP[2][2, 3], LEVEL["over"]
    axes = [np.linspace(c - s / 2 + LEVEL["edge"], c + s / 2 - LEVEL["edge"], n) for c, s, n in zip(plate["centre"], plate["size"], LEVEL["points"])]
    at = lambda x, y, z: face_pose(math.degrees(math.atan2(y, x)), math.hypot(x, y), plate["top_z"] + long + z)
    points = [(x, y) for i, y in enumerate(axes[1][::-1]) for x in (axes[0] if i % 2 == 0 else axes[0][::-1])]
    start = at(*points[0], 40.0)
    m.joints(np.degrees(solve(start))).line([0, 0, over - 40.0], MOVE["free"])
    here = np.array(points[0])
    for there in map(np.array, points):
        if np.linalg.norm(there - here) > 0:
            m.way(lambda s, a=here, b=there: at(*(a + s * (b - a)), over), float(np.linalg.norm(there - here)), LEVEL["travel"])
        m.line([0, 0, -over], LEVEL["touch"], "touch").wait(LEVEL["stay"], "touch").line([0, 0, over], 4 * LEVEL["touch"], "touch")
        here = there
    m.line([0, 0, 40.0 - over], MOVE["free"])
    return m.joints(REST_DEG)


PRINTED = REPO / "out" / "toolpath" / "3DBenchy" / "path.npz"


def printed(folder):
    """From here on the print is the one in this folder."""
    global PRINTED
    PRINTED = Path(folder).resolve() / "path.npz"


def print_end(which):
    """The joints in degrees at the print's first or last row."""
    d = np.load(PRINTED)
    return np.array([d[f"J{i}_deg"][which] for i in range(1, 7)])


def to_print(over=60.0):
    """From the rest pose to where the print begins."""
    end = print_end(0)
    back = Motion(end, 1).line([0, 0, over], MOVE["free"])
    m = Motion(REST_DEG, 1).joints(back.rows[-1])
    m._add(back.rows[-2::-1], "travel")
    return m


def from_print(over=60.0):
    return Motion(print_end(-1), 1).line([0, 0, over], MOVE["free"]).joints(REST_DEG)


def finished_print():
    """The finished print as a block in the way: MuJoCo's XML."""
    d = np.load(PRINTED)
    laid = d["plastic_mm3"] > 0
    low, high = ([f(d[c][laid]) for c in ("x_mm", "y_mm", "z_mm")] for f in (np.min, np.max))
    return _box("finished print", [low[0], low[1], printer.PLATE["top_z"]], [high[0], high[1], high[2] - 1.0], "0.9 0.5 0.2 1", "")


MOTIONS = {                     # in the order of the film; the gripper's are for the powder bench
    "take gripper": lambda: take(3), "put back gripper": lambda: let_go(3),
    "take touch probe": lambda: take(2), "level": level, "put back touch probe": lambda: let_go(2),
    "take hotend": lambda: take(1), "to the print": to_print, "from the print": from_print, "put back hotend": lambda: let_go(1)}
JOINING = ["to the print", "from the print"]


# ---- checks

MAY_TOUCH = {("hot plate", "touch probe, tip")}         # that is what it is for


def check(motion_, name, skin="seen", room=None, may_touch=()):
    """Runs a motion through the simulator. Returns (what is wrong, what is worth knowing).
    room(skin) -> model, data: another scene than the printer's. may_touch = pairs that meet on purpose, besides MAY_TOUCH."""
    m, d = room(skin) if room else scene(finished_print() if name == "from the print" else "", skin, *((("gripper",), False) if 3 in motion_.tools else ()))
    names, may_touch = [m.geom(g).name for g in range(m.ngeom)], MAY_TOUCH | set(may_touch)
    stands = {names[g] for g in range(m.ngeom) if m.body_weldid[m.geom_bodyid[g]] == 0 and m.geom_bodyid[g]}         # all of the arm that does not move is in the world itself
    m.geom_margin[:] = 0.001            # contacts are told from 2 mm on
    tools, rings, rows = np.array(motion_.tools), np.array(motion_.rings), np.array(motion_.rows)
    things = ("holder", "hot plate", "plate stand", "finished print", "bench", "skin, base", "cup")
    owner = lambda n: next((t for t in TOOLS[1:] if n.startswith(t) or (t == "hotend" and n.startswith(("tool plate", "extruder", "nozzle", "filament path, tube at")))), None)
    touching, near = {}, (9.0, "")
    for i, (q, tool, ring) in enumerate(zip(rows, tools, rings)):
        place(m, d, q, tool, ring)
        mujoco.mj_collision(m, d)
        for c in d.contact[:d.ncon]:
            pair = tuple(sorted((names[c.geom1], names[c.geom2])))
            who, dist = [owner(n) for n in pair], c.dist * 1000
            still = [n.startswith(things) or n in stands or (o is not None and o != TOOLS[tool]) for n, o in zip(pair, who)]
            if all(still) or pair in may_touch and dist > -.05:
                continue
            if dist < 0:
                touching.setdefault(tuple(map(arm_model.thing, pair)), [i * DT, i * DT, 0.0])
                seen = touching[tuple(map(arm_model.thing, pair))]
                seen[1], seen[2] = i * DT, min(seen[2], dist)
            elif any(still) and dist < near[0]:
                near = (dist, f"{pair[0]} - {pair[1]}, at {i * DT:.1f} s")
    speed, hard = np.abs(np.diff(rows, axis=0)) / DT, np.abs(np.diff(rows, 2, axis=0)) / DT ** 2
    wrong = [f"{a} touches {b} by {-w:.2f} mm, {s:.1f} to {e:.1f} s" for (a, b), (s, e, w) in touching.items()]
    wrong += [f"{n} leaves its limits" for n, lo, hi, l in zip(ARM.names, rows.min(0), rows.max(0), np.degrees(ARM.limits)) if lo < l[0] or hi > l[1]]
    wrong += [f"{n} turns at {s:.0f} deg/s of {a:.0f}" for n, s, a in zip(ARM.names, speed.max(0), ALLOWED) if s > a]
    if hard.max() > 1.3 * MOVE["hardest"]:
        wrong.append(f"{ARM.names[hard.max(0).argmax()]} speeds up at {hard.max():.0f} deg/s2")
    return wrong, dict(seconds=round((len(rows) - 1) * DT, 2), nearest_mm=round(near[0], 2) if near[1] else "over 1", nearest=near[1],
                       joint_speed_share=round(float((speed.max(0) / ALLOWED).max()), 2), hardest_deg_s2=round(float(hard.max())), rows=len(rows))


def save(motion_, name, facts, folder, **more):
    """more = further columns and keys that sim/apps/film.py knows."""
    folder = Path(folder).resolve() / name
    folder.mkdir(parents=True, exist_ok=True)
    rows = np.array(motion_.rows)
    tips = np.array([ARM.fk(np.radians(q)) @ TIP[t] for q, t in zip(rows, motion_.tools)])
    none = np.zeros(len(rows))
    np.savez_compressed(folder / "path.npz", t_s=np.arange(len(rows)) * DT, x_mm=tips[:, 0, 3], y_mm=tips[:, 1, 3], z_mm=tips[:, 2, 3],
                        nozzle_x=tips[:, 0, 2], nozzle_y=tips[:, 1, 2], nozzle_z=tips[:, 2, 2], **{f"J{i + 1}_deg": rows[:, i] for i in range(6)},
                        plastic_mm3=none, width_mm=none, thickness_mm=none, layer=none, kind=np.array([KINDS.index(k) for k in motion_.kinds]), kind_names=np.array(KINDS),
                        tool=np.array(motion_.tools), tool_names=np.array(TOOLS), ring_deg=np.array(motion_.rings), **more)
    (folder / "report.json").write_text(json.dumps({**facts, "rest_deg": REST_DEG.tolist(), "settings": CFG}, indent=1), encoding="utf-8")
    return folder / "path.npz"


def work(name, print_, skin, out):
    printed(print_)
    motion_ = MOTIONS[name]()
    wrong, facts = check(motion_, name, skin)
    return name, wrong, facts, save(motion_, name, {**facts, "wrong": wrong}, out) if out else ""


def view(name):
    import time
    import mujoco.viewer
    motion_ = MOTIONS[name]()
    m, d = scene(finished_print() if name == "from the print" else "")
    with mujoco.viewer.launch_passive(m, d) as v:
        start = time.time()
        while v.is_running():
            i = int((time.time() - start) / DT) % (len(motion_.rows) + round(1 / DT))
            i = min(i, len(motion_.rows) - 1)
            place(m, d, motion_.rows[i], motion_.tools[i], motion_.rings[i])
            v.sync()
            time.sleep(DT / 2)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    unknown = [n for n in names if n not in MOTIONS]
    folder, out = (next((a.partition("=")[2] for a in sys.argv[1:] if a.startswith(f"--{key}=")), None) for key in ("print", "out"))
    if unknown or [a for a in sys.argv[1:] if a.startswith("--") and a not in ("--view", "--skin") and not a.startswith(("--print=", "--out="))]:
        print(f"The motions are: {', '.join(MOTIONS)}\n\n{__doc__}")
        return 2
    if folder is not None:
        printed(folder)
        names = names or JOINING
    if set(names) & set(JOINING) and not PRINTED.exists():
        print(f"There is no print to join to: {PRINTED} is missing. python toolpath/generate.py makes it")
        return 2
    if "--view" in sys.argv:
        view((names or ["take hotend"])[0])
        return 0
    from concurrent.futures import ProcessPoolExecutor
    scene_xml()                         # whatever has to be taken in from the CAD is taken in once, before the others ask for it
    names, bad = names or [n for n in MOTIONS if n not in JOINING or PRINTED.exists()], 0
    with ProcessPoolExecutor(min(4, len(names))) as pool:
        for name, wrong, facts, file in pool.map(work, names, [PRINTED.parent] * len(names), ["touched" if "--skin" in sys.argv else "seen"] * len(names), [out] * len(names)):
            bad += bool(wrong)
            print(f"{name}: {facts['seconds']} s. {'NOT GOOD' if wrong else 'Nothing touches'}; nearest {facts['nearest_mm']} mm"
                  f"{' (' + facts['nearest'] + ')' if facts['nearest'] else ''}; joints up to {100 * facts['joint_speed_share']:.0f} % of their speed. {file}")
            for w in wrong:
                print(f"    {w}")
    print(f"All of them begin and end at rest: J1 to J6 = {', '.join(f'{a:.1f}' for a in REST_DEG)} degrees, except where the print joins.")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
