"""The arm changes its tools by itself, and levels the bed with its touch probe.

    python sim/apps/tool_change.py                          plans every motion and checks it. Writes nothing
    python sim/apps/tool_change.py "take hotend" "level"    only these
    python sim/apps/tool_change.py --out=<folder>           writes them as well, each to <folder>/<motion>/path.npz
    python sim/apps/tool_change.py --print=<folder>         only the ways to and from a print, joined to <folder>/path.npz of toolpath/generate.py and checked
                                                            against the finished print. Again whenever that path was made again. Left out: out/toolpath/3DBenchy
    python sim/apps/tool_change.py --view "take hotend"     shows one in MuJoCo's viewer, in real time

Where the holders stand and how fast the arm moves is in tool_change.toml, next to this file. The holder, the lock ring, the flange and the tool plate
are the drawn parts (CAD/rack, CAD/wrist).

How a tool is let go: the arm slides it into its holder from the side, a little high, and goes down until the tool plate lies on the holder. Four studs of
the holder now stand beside the lock ring's two lever ends. J6 turns by 30 degrees; the ring stands still, so it opens, and the tool stays lying in the
holder's recess. Taking it is the same backwards. A lever end has some air between its studs: J6 turns that much further, and comes back by as much, so
that the ring stands free of the studs before the arm moves on.

The motions are made by moves/engine.py and tried by moves/trial.py: joints, torques, and nothing nearer than 1 mm of the arm in its skin with its camera, the holders, the
tools, the hot plate and the bench. Only what is meant to meet may touch: a tool's plate and its own holder, the lock ring and that holder's studs, the probe and the hot plate.
Not in it: forces, and parts that are a little off.

For other programs:
    m, d = scene(extra_world="")                    the arm with a bare tool flange, hot plate, holders, hotend and touch probe; extra_world = more of MuJoCo's XML
    m, d = scene(tools=("gripper",), plate=False)   the arm with only the gripper and its holder, no hot plate: powder and a hot hotend never share the bench
    place(m, d, q_deg, tool, ring_deg)              arm, lock ring and the tools where they are in one row of a motion; tool = 0 nothing, 1 hotend, 2 touch probe,
                                                    3 gripper. opening = how far each of its fingers stands off a cup's handle, mm
    begin(stands, tool)                             a motion of moves/engine.py from there, as slow as all of these, with this tool on the arm
    Room(tool)                                      that scene for moves/trial.py
    REST_DEG                                        the pose in which every motion begins and ends

A motion's file has a row every 0.02 s: t_s, J1_deg to J6_deg, tool (what is on the arm, a number) and ring_deg (the lock ring against the flange: 0 locked, -30 open).
"""

from __future__ import annotations

import math
import sys
import tomllib
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "arm", "moves")]

import bought  # noqa: E402
import dims  # noqa: E402
import engine  # noqa: E402
import kinematics  # noqa: E402
import looked  # noqa: E402
import meshes  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import printer  # noqa: E402
import trial  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
HOLDERS, MOVE, REST, LEVEL = (CFG[k] for k in ("holders", "move", "rest", "level"))
DT = 0.02                       # seconds from row to row
TOOLS = ("nothing", "hotend", "touch probe", "gripper")
PRINTING = ("hotend", "touch probe")                    # the tools on the bench for a print
METAL, STEEL, HOLD, DARK = "0.74 0.76 0.79 1", "0.15 0.15 0.17 1", "0.93 0.55 0.13 1", "0.12 0.12 0.14 1"
CAMERA = "wired camera"         # the one on the wrist: with its plug and cable it takes the most room
NOT_SHOWN = ("fixed camera", "front camera", "filament path, spool", "forearm board")       # their place or shape is not settled: still in the way, not in the picture
FACE = np.eye(4)                # the tool face in the arm's zero pose
FACE[:3, 3], FACE[:3, :3] = (lambda f: (f[0], f[1]))(bought.all_frames()["tool face"])
TIP = {0: np.eye(4), 1: printer.tool_pose(), 2: kinematics.pose([1, 0, 0], [0, 0, 1], [0, 0, bought.from_tool_face("touch probe, tip", {"touch probe"})]),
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


def stand(name):
    """Where this tool's holder stands: degrees round J1 and how far out, the waiting tool's face over the bench, and whether the holder is open towards
    the arm (1) or away from it (-1)."""
    if name == HOLDERS["on_base"]:
        return *dims.PROBE_HOLDER, dims.PROBE_HOLDER_FACE, -1
    return HOLDERS["at"][name], HOLDERS["radius"], dims.HOLDER_FACE, 1


def held(name, turn=0.0):
    """The tool face's pose in this tool's holder."""
    at, radius, face, towards = stand(name)
    return face_pose(at, radius, face, turn + (0.0 if towards > 0 else 180.0))


def waiting(tool):
    """The tool face's pose for a tool that lies in its holder: turned by what opens the ring."""
    return held(TOOLS[tool], dims.MOUNT_TURN)


# ---- shapes

def _v(values, scale=.001):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _box(name, low, high, colour, more=arm_model.TOUCHED):
    low, high = np.array(low, float), np.array(high, float)
    return f'<geom name="{name}" type="box" pos="{_v((low + high) / 2)}" size="{_v((high - low) / 2)}" rgba="{colour}" {more}/>'


def _at(p):
    """A pose as MuJoCo's attributes: x and y axes."""
    return f'pos="{_v(p[:3, 3])}" xyaxes="{_v(p[:3, 0], 1)} {_v(p[:3, 1], 1)}"'


def holder_parts(place_):
    """What this tool's holder is made of, in its own frame: (name, the drawn part, how far that is moved), where its posts' screws are, and how high their
    heads lie."""
    base = place_ == HOLDERS["on_base"]
    posts, post = (dims.PROBE_POSTS, "probe post") if base else (dims.HOLDER_POSTS, "holder post")
    (x0, y0), (x1, y1) = posts
    parts = [("plate", "holder plate", (0, 0, 0)), ("post 1", post, (0, 0, dims.HOLDER_FACE - dims.PROBE_HOLDER_FACE if base else 0)),
             ("post 2", post, (x1 - x0, y1 - y0, dims.HOLDER_FACE - dims.PROBE_HOLDER_FACE if base else 0))]
    return parts + ([] if base else [("foot", "holder foot", (0, 0, 0))]), posts, dims.HOLDER_FACE - dims.TOOL_PLATE + dims.HOLDER_WALL


def holder_at(place_):
    """Where this holder's own frame lies: x across, y towards its open side, z up, the waiting tool's face as high as in a holder on the bench."""
    tool, stands = held(place_), np.eye(4)
    stands[:3, 0], stands[:3, 1], stands[:3, 2], stands[:3, 3] = -tool[:3, 0], tool[:3, 1], -tool[:3, 2], tool[:3, 3] - [0, 0, dims.HOLDER_FACE]
    return stands


def holder_xml(place_):
    """One holder, as drawn, with the heads of the screws in its top."""
    name, geoms = f"holder, {place_}", []
    parts, posts, top = holder_parts(place_)
    for what, part, by in parts:
        slug = part.replace(" ", "_")
        geoms.append(f'<geom name="{name}, {what}" type="mesh" mesh="{slug}" pos="{_v(by)}" rgba="{HOLD}" mass="0" {arm_model.SEEN}/>')
        geoms += [f'<geom name="{name}, {what}, piece {i}" type="mesh" mesh="{slug}_{i}" pos="{_v(by)}" rgba="{HOLD}" {arm_model.TOUCHED}/>'
                  for i in range(1, len(meshes.tools()[part]["pieces"]) + 1)]
    geoms += [f'<geom name="{name}, screw {i}" type="cylinder" fromto="{_v([*p, top])} {_v([*p, top + 8.0])}" size="0.0065" rgba="{DARK}" mass="0"/>' for i, p in enumerate(posts, 1)]
    return f'<body name="{name}" {_at(holder_at(place_))}>' + "\n".join(geoms) + "</body>\n"


def _foot(name, colour, thick, mass, half, r):
    """A tool's foot with its rounded corners, in the tool face's frame. half = half its length and width."""
    turn = np.radians(np.arange(0, 91, 15))
    corner = np.column_stack([half[0] - r + r * np.cos(turn), half[1] - r + r * np.sin(turn)])
    ring = np.concatenate([corner * ways for ways in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    corners = np.concatenate([np.column_stack([ring, np.full(len(ring), z)]) for z in (8.0, 8.0 + thick)])
    slug = name.replace(" ", "_").replace(",", "")
    return f'<mesh name="{slug}" vertex="{_v(corners.ravel())}" inertia="convex"/>', f'<geom name="{name}" type="mesh" mesh="{slug}" rgba="{colour}" mass="{mass}"/>'


def tool_xml(tool, assets):
    """One tool, free to be put anywhere. Its body's frame is the arm's own in the zero pose, as if it sat on the flange there."""
    there = {s["name"] for s in bought.shapes(())}
    geoms, bench = [], []
    if tool == 1:
        for s in bought.shapes({"hotend"}):
            if s["name"] == "hotend, wedge":
                geoms.append(next(iter(arm_model._bought(s, assets))))          # as it is drawn, for the eye
                mesh, foot = _foot(s["name"], METAL, s["size"].min(), s["mass"], dims.HOTEND_FOOT, dims.HOTEND_FOOT_CORNER)
                assets.append(mesh)
                geoms.append(f'<body name="hotend, foot" {_at(FACE)}>{foot}</body>')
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
        inner = []
        for s in bought.shapes({"touch probe"}):
            if s["name"] == "touch probe, tip":                 # a ball, whose end is the tip
                a, b = s["ends"]
                inner.append(f'<geom name="{s["name"]}" type="sphere" pos="{_v((a + b) / 2)}" size="{s["d"] / 2000:.6g}" rgba="0.8 0.1 0.12 1" mass="{s["mass"]:.6g}"/>')
            elif s["name"].startswith("touch probe"):
                inner.extend(arm_model._bought(s, assets))
            elif s["name"] not in there:
                geoms += [g.replace('name="', 'name="touch probe, ', 1) for g in arm_model._bought(s, assets)]
        geoms.append('<body name="touch probe, itself">' + "\n".join(inner) + "</body>")
    # the drawn plate is what is seen; its outline is what touches
    geoms = [g.replace("/>", ' group="3"/>', 1) if 'group="' not in g and any(f'name="{p}tool plate{e}' in g for p in ("", "touch probe, ", "gripper, ") for e in ('"', ", lobe")) else g for g in geoms]
    geoms = [g for g in geoms if 'tool plate, look"' not in g]
    geoms.append(f'<geom name="{TOOLS[tool]}, its plate" type="mesh" mesh="its_plate" rgba="{METAL}" mass="0" {arm_model.SEEN}/>')
    return f'<body name="{TOOLS[tool]}" gravcomp="1"><freejoint name="{TOOLS[tool]}"/>' + "\n".join(geoms) + "</body>\n", bench


def scene_xml(extra_world="", skin="seen", tools=PRINTING, plate=True, extra=""):
    """extra_world stands on the bench; extra goes to the top level: meshes, options."""
    assets, loose, bench = [], "", []
    for n, p in meshes.tools().items():
        slug = "its_plate" if n == "tool plate" else n.replace(" ", "_")
        assets.append(f'<mesh name="{slug}" file="{(meshes.KEPT / p["seen"]).as_posix()}" scale=".001 .001 .001" inertia="shell"/>')
        assets += [f'<mesh name="{slug}_{i}" vertex="{_v(np.ravel(c))}" inertia="convex"/>' for i, c in enumerate(p["pieces"], 1)]
    for tool in tools:
        text, more = tool_xml(TOOLS.index(tool), assets)
        loose, bench = loose + text, bench + more
    assets = [a for a in dict.fromkeys(assets) if not a.startswith(('<mesh name="tool_plate"', '<mesh name="gripper_tool_plate"'))]        # the drawn one is shown instead
    stands = [*HOLDERS["at"], HOLDERS["on_base"]] if plate else tools
    world = (printer.world_xml() if plate else "") + "".join(map(holder_xml, stands)) + "\n".join(bench) + loose + extra_world
    lines = arm_model.build_xml(world=world, extra=extra, skin=skin, fitted=arm_model.bought.AS_DRAWN).splitlines()
    # the lock ring turns by itself here
    of_ring = lambda line: line.lstrip().startswith(('<geom name="lock ring"', '<geom name="lock ring, piece'))
    ring, lines = [line.replace(f'rgba="{arm_model.METAL}"', f'rgba="{STEEL}"') for line in lines if of_ring(line)], [line for line in lines if not of_ring(line)]
    at = next(i for i, line in enumerate(lines) if '<body name="tool"' in line)
    lines[at:at] = ['<body name="lock ring, turning" gravcomp="1">', f'<joint name="lock ring" type="hinge" pos="{_v(FACE[:3, 3])}" axis="{_v(FACE[:3, 2], 1)}"/>', *ring, "</body>"]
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
    place(m, d, REST_DEG, 0, -dims.MOUNT_TURN)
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
        self.rows, self.tool, self.ring = [np.array(start_deg, float)], tool, 0.0 if tool else -dims.MOUNT_TURN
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


def play():
    """How far J6 turns before a lever end has gone through the air to its stud, degrees."""
    out, side, _ = dims.HOLDER_STUDS
    middle, apart = dims.RING_LEVER[0] - dims.RING_LEVER[1] / 2, (dims.RING_LEVER[1] + dims.HOLDER_STUD) / 2
    turned = np.radians(np.linspace(0, 5, 5001))
    return float(np.degrees(turned[np.argmax(np.hypot(out - middle * np.cos(turned), side - middle * np.sin(turned)) < apart + .02)]))


def begin(stands, tool):
    """A motion from where the arm stands, with this tool on it, or 0: none."""
    return engine.Motion(stands, share=MOVE["share"], tool=tool, ring_deg=0.0 if tool else -float(dims.MOUNT_TURN))


def turn_ring(m, way):
    """J6 turns the flange against the ring: way = 1 opens it, -1 shuts it."""
    stood, ring = m.stands, m.now["ring_deg"]
    turned = lambda by: stood + [0, 0, 0, 0, 0, way * by]
    m.joints(turned(play()))                                # it goes along until its lever ends are at the studs
    held_, row = m.stands[5], len(m.rows)
    m.joints(turned(play() + dims.MOUNT_TURN), seconds=1.875 * dims.MOUNT_TURN / MOVE["ring"])
    m.columns["ring_deg"][row:] = [ring - (q[5] - held_) for q in m.rows[row:]]
    m.has(ring_deg=ring - way * dims.MOUNT_TURN).wait(MOVE["wait"]).joints(turned(dims.MOUNT_TURN))


def into(tool):
    """The way this tool slides into its holder."""
    return -held(TOOLS[tool])[:3, 1]


def take(tool):
    m = begin(REST_DEG, 0)
    over = waiting(tool)
    over[2, 3] += MOVE["above"]
    m.joints(over).line([0, 0, 15 - MOVE["above"]], MOVE["free"]).line([0, 0, -15], MOVE["seat"])
    m.has(tool=tool).wait(MOVE["wait"])                     # it sits on the flange: from here on it goes where the flange goes
    turn_ring(m, -1)
    return m.line([0, 0, MOVE["lift"]], MOVE["seat"]).line(-MOVE["draw"] * into(tool), MOVE["slide"]).joints(REST_DEG).path()


def let_go(tool):
    m = begin(REST_DEG, tool)
    before = held(TOOLS[tool])
    before[:3, 3] += [0, 0, MOVE["lift"]] - MOVE["draw"] * into(tool)
    m.joints(before).line(MOVE["draw"] * into(tool), MOVE["slide"]).line([0, 0, MOVE["drop"] - MOVE["lift"]], MOVE["seat"]).wait(MOVE["wait"])
    turn_ring(m, 1)
    m.has(tool=0)                                           # it falls the last bit
    return m.line([0, 0, 15], MOVE["seat"]).line([0, 0, MOVE["above"] - 15], MOVE["free"]).joints(REST_DEG).path()


def level():
    """A grid of touches over the hot plate, there and back in rows. The tool face keeps the same side to the arm, so that J6 stands still."""
    m, plate = begin(REST_DEG, 2), printer.PLATE
    long, over = TIP[2][2, 3], LEVEL["over"]
    axes = [np.linspace(c - s / 2 + LEVEL["edge"], c + s / 2 - LEVEL["edge"], n) for c, s, n in zip(plate["centre"], plate["size"], LEVEL["points"])]
    at = lambda x, y, z: face_pose(math.degrees(math.atan2(y, x)), math.hypot(x, y), plate["top_z"] + long + z)
    points = [(x, y) for i, y in enumerate(axes[1][::-1]) for x in (axes[0] if i % 2 == 0 else axes[0][::-1])]
    m.joints(at(*points[0], 40.0)).line([0, 0, over - 40.0], MOVE["free"])
    for here, there in zip([points[0], *points], points):
        if here != there:
            m.along([at(*p, over) for p in engine.between(here, there)], LEVEL["travel"])
        m.line([0, 0, -over], LEVEL["touch"]).wait(LEVEL["stay"]).line([0, 0, over], 4 * LEVEL["touch"])
    return m.line([0, 0, 40.0 - over], MOVE["free"]).joints(REST_DEG).path()


PRINTED = REPO / "out" / "toolpath" / "3DBenchy" / "path.npz"


def printed(folder):
    """From here on the print is the one in this folder."""
    global PRINTED
    PRINTED = Path(folder).resolve() / "path.npz"


def print_end(which):
    """The joints in degrees at the print's first or last row."""
    d = np.load(PRINTED)
    return np.array([d[f"J{i}_deg"][which] for i in range(1, 7)])


def drawn_back(q_deg, by):
    """The way straight back out of the nozzle, `by` mm long: up from a flat layer, away from the end of a pipe that lies level."""
    return -by * (ARM.fk(np.radians(q_deg)) @ TIP[1])[:3, 2]


def to_print(over=60.0):
    """From the rest pose to where the print begins."""
    end = print_end(0)
    back = begin(end, 1).line(drawn_back(end, over), MOVE["free"]).path()
    return begin(REST_DEG, 1).joints(back.angles[-1]).then(back.backwards()).path()


def from_print(over=60.0, higher=100.0):
    """And from its end to the rest pose. Where the nozzle ends lying rather than standing, the tool is beside the print, so it goes up as well before it turns away."""
    end = print_end(-1)
    back = drawn_back(end, over)
    m = begin(end, 1).line(back, MOVE["free"])
    if back[2] < over / 2:
        m.line([0, 0, higher], MOVE["free"])
    return m.joints(REST_DEG).path()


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


# ---- trying them

MEETS = 0.05                    # mm that two things which are meant to meet may go into each other


def meant(tool):
    """What this tool is meant to meet: its plate its own holder, the lock ring that holder's studs, and the probe what it feels. The beginning of one name, and what is in the other."""
    own = f"holder, {TOOLS[tool]}, plate"
    return [(own, "lock ring"), (own, "tool plate"), *([("hot plate", "touch probe")] if tool == 2 else [])]


class Room(trial.Scene):
    """The arm among the holders with this tool, on the arm or in its holder. What a path's columns `tool`, `ring_deg` and `opening_mm` say counts, once it is asked with one.
    of = what else gives the scene, as scene() does; may_touch = as meant() has it."""

    def __init__(self, tool, on=True, may_touch=(), of=None):
        super().__init__(fitted=(*arm_model.bought.AS_DRAWN, *((TOOLS[tool],) if on and tool else ())))     # its model has the weights
        self.room, self.there = of() if of else scene(skin="touched", tools=("gripper",) if tool == 3 else PRINTING, plate=tool != 3)
        self.room.geom_margin[:] = trial.NEAR / 1000
        self.names, self.may_touch = [self.room.geom(g).name for g in range(self.room.ngeom)], tuple(may_touch)
        of_ = self.room.body_rootid[self.room.geom_bodyid]
        self.arm = of_ == self.room.body("link1").id
        self.tools = {t: of_ == self.room.body(n).id for t, n in enumerate(TOOLS) if t and mujoco.mj_name2id(self.room, mujoco.mjtObj.mjOBJ_BODY, n) >= 0}
        self.becomes({"tool": tool if on else 0, "ring_deg": 0.0 if on and tool else -dims.MOUNT_TURN})

    def becomes(self, row):
        self.on, self.ring, self.opening = int(row["tool"]), float(row["ring_deg"]), float(row.get("opening_mm", 0.0))
        self.tool = self.tools[self.on] if self.on else np.zeros(self.room.ngeom, bool)

    def blocker(self, radians):
        m, d = self.room, self.there
        place(m, d, np.degrees(radians), self.on, self.ring, self.opening)
        mujoco.mj_collision(m, d)
        near = []
        for c in d.contact[: d.ncon]:
            g, dist = c.geom, c.dist * 1000
            if dist >= trial.NEAR or not (self.arm[g].any() or self.tool[g].any()) or self.tool[g].all():        # what stands does not come nearer to what stands, nor a tool to itself
                continue
            a, b = (self.names[i] for i in g)
            if dist > -MEETS and any((a.startswith(x) and y in b) or (b.startswith(x) and y in a) for x, y in self.may_touch):
                continue
            near.append((dist, " / ".join(sorted(map(arm_model.thing, (a, b))))))
        return min(near)[1] if near else None


def check(path, name="", of=None, may_touch=()):
    """Tries a motion. Returns (what is wrong, the trial's words)."""
    tool = int(path.columns["tool"].max())
    if name == "from the print":
        of = lambda: scene(finished_print(), "touched")
    verdict = trial.tried(path, Room(tool, may_touch=[*meant(tool), *may_touch], of=of))
    return [] if verdict.ok else [verdict.words], verdict.words


def save(path, name, folder, **more):
    """more = further columns, a row every DT, and keys that sim/apps/film.py knows."""
    folder = Path(folder).resolve() / name
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder / "path.npz", **path.every(DT).table(), **more)
    return folder / "path.npz"


def work(name, print_, out):
    printed(print_)
    path = MOTIONS[name]()
    wrong, words = check(path, name)
    return name, wrong, words, save(path, name, out) if out else ""


def view(name):
    import time
    import mujoco.viewer
    path = MOTIONS[name]().every(DT)
    m, d = scene(finished_print() if name == "from the print" else "")
    with mujoco.viewer.launch_passive(m, d) as v:
        start = time.time()
        while v.is_running():
            i = min(int((time.time() - start) / DT) % (len(path) + round(1 / DT)), len(path) - 1)
            place(m, d, path.angles[i], path.columns["tool"][i], path.columns["ring_deg"][i])
            v.sync()
            time.sleep(DT / 2)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    unknown = [n for n in names if n not in MOTIONS]
    folder, out = (next((a.partition("=")[2] for a in sys.argv[1:] if a.startswith(f"--{key}=")), None) for key in ("print", "out"))
    if unknown or [a for a in sys.argv[1:] if a.startswith("--") and a != "--view" and not a.startswith(("--print=", "--out="))]:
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
    from workers import side_by_side
    scene_xml()                         # whatever has to be taken in from the CAD is taken in once, before the others ask for it
    left = looked.Looked("moved by the arm", [f"{way} {t}" for t in looked.tools() for way in ("take", "put back")])
    left.at(*MOTIONS)
    bad = len(left.missing())
    print("\n".join(left.missing()), end="\n" * bool(bad))
    names = names or [n for n in MOTIONS if n not in JOINING or PRINTED.exists()]
    with side_by_side(min(4, len(names))) as pool:
        for name, wrong, words, file in pool.map(work, names, [PRINTED.parent] * len(names), [out] * len(names)):
            bad += bool(wrong)
            print(f"{name}: {'NOT GOOD, ' if wrong else ''}{words}. {file}")
    print(f"All of them begin and end at rest: J1 to J6 = {', '.join(f'{a:.1f}' for a in REST_DEG)} degrees, except where the print joins.")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
