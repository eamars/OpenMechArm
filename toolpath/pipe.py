"""A pipe that bends from upright to level, printed in layers that lie square to its middle line: what the sheets of generate.py cannot do, as each of them has one height over a place.

    python toolpath/pipe.py                         the pipe of pipe.toml: its path, tried in the simulator, to out/toolpath/pipe. Some minutes
    python toolpath/pipe.py where                   only where on the plate it can stand, and which way it can bend, best first
    python toolpath/pipe.py --set=bend=60           one size of pipe.toml changed (any number of these)
    python toolpath/pipe.py --out=<folder>          where to write

It writes
    path.csv, path.npz, report.json     as toolpath/generate.py does, with the same columns
    bands/<number>.step, bands.json     for a film: the finished pipe cut across into bands, in the arm's frame, and from which second to which each is laid

Walls only: rings, the inner one first. Each ring lies in the plane of its layer and the nozzle points square into that plane, so the arm holds the tool still while it goes round and only
turns it from layer to layer. In the bend a layer is thicker outside than inside; how thick is what limits the bend.

The nozzle's turn about itself is free. It is chosen once for each layer: every turn is tried all round a ring, and out of those that are free a way is led through the layers that changes
gently and keeps the most room. Then every point of the path is tried, in the room that sim/apps/tool_change.py prints in: the arm in its skin with its camera and its wires, the hot plate, the
tools' holders, the mast, and the pipe as far as it stands by then. The way in and out: python sim/apps/tool_change.py --print=out/toolpath/pipe
"""

from __future__ import annotations

import itertools
import json
import math
import os
import sys
import time
import tomllib
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import mujoco  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [p for p in (str(HERE), *(str(REPO / n) for n in ("arm", "sim", "sim/apps", "moves"))) if p not in sys.path]

import engine  # noqa: E402
import generate  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import motion_plan  # noqa: E402
import printer  # noqa: E402
import slicing  # noqa: E402
import tool_change  # noqa: E402
from workers import side_by_side  # noqa: E402

HOTEND = tool_change.TOOLS.index("hotend")
TURNS = 36                      # ways the nozzle is tried turned about itself
STEP = 1.0                      # mm from point to point round a ring
LAST = 15.0                     # mm the nozzle draws back from the finished end
ROUND = 40                      # corners of the pipe where it stands in the way
SLAB = math.radians(3.0)        # the bend stands in the way in slabs of this angle


class Pipe:
    """The pipe on the plate. `at` = its foot's middle from the plate's middle, `towards` = the way it bends, degrees from the arm's x."""

    def __init__(self, sizes, line):
        self.outside, self.bend, self.foot = sizes["outside"] / 2, sizes["bend"], sizes["foot"]
        a = math.radians(sizes["towards"])
        self.ahead, self.aside, self.up = np.array([math.cos(a), math.sin(a), 0.0]), np.array([-math.sin(a), math.cos(a), 0.0]), np.array([0.0, 0.0, 1.0])
        self.stands = np.array([*(np.array(printer.PLATE["centre"]) + sizes["at"]), printer.PLATE["top_z"]])
        self.about = self.stands + self.ahead * self.bend + self.up * self.foot          # what it bends round
        self.upright = max(round(self.foot / line["height"]), 1)
        self.bent = max(math.ceil(self.bend * math.pi / 2 / line["height"]), 1)
        self.layers = self.upright + self.bent
        self.width, self.radii = line["width"], [self.outside - line["width"] * (i + 0.5) for i in reversed(range(line["walls"]))]
        self.inside = self.outside - line["width"] * line["walls"]

    def level(self, k):
        """The top of k layers: its middle, the way out of the pipe there, the way away from the bend's middle, and the angle it has turned by."""
        angle = max(k - self.upright, 0) / self.bent * math.pi / 2
        away = -self.ahead * math.cos(angle) + self.up * math.sin(angle)
        out = self.ahead * math.sin(angle) + self.up * math.cos(angle)
        middle = self.about + away * self.bend if k >= self.upright else self.stands + self.up * self.foot * k / self.upright
        return middle, out, away, angle

    def thick(self, k, turn, r):
        """How thick layer k (from 1) is, `turn` round from the bend's outside, r from the middle line."""
        return np.full(np.shape(turn), self.foot / self.upright) if k <= self.upright else (self.bend + r * np.cos(turn)) * math.pi / 2 / self.bent

    def ring(self, k, r, step=STEP):
        """The line at r in layer k: points, thickness. It begins and ends at the bend's inside, where the layer is thinnest and the seam hides."""
        middle, _, away, _ = self.level(k)
        turn = math.pi + np.linspace(0, 2 * math.pi, max(math.ceil(2 * math.pi * r / step), 12) + 1)
        return middle + r * (np.cos(turn)[:, None] * away + np.sin(turn)[:, None] * self.aside), self.thick(k, turn, r)

    def volume(self):
        return math.pi * (self.outside ** 2 - self.inside ** 2) * (self.foot + self.bend * math.pi / 2)

    def held(self, k, turn):
        """The nozzle in layer k, turned by `turn` about itself: its axes, the first the side the flange leans to. At 0 that is the bend's outside, which is up at the pipe's level end."""
        _, out, away, _ = self.level(k)
        side = math.cos(turn) * away + math.sin(turn) * self.aside
        return np.column_stack([side, np.cross(-out, side), -out])


# ---- the room it is printed in

_room = None


class Room:
    """The printing bench with the arm, and the pipe as it grows: slabs that are switched on once they stand, and one more that is moved to end at the layer being laid."""

    def __init__(self, pipe, clear):
        self.pipe, self.clear = pipe, clear
        corners = np.linspace(0, 2 * math.pi, ROUND, endpoint=False)
        # as wide as laid, and out to the corners between
        rim = lambda away, r: r / math.cos(math.pi / ROUND) * (np.cos(corners)[:, None] * away + np.sin(corners)[:, None] * pipe.aside)
        across = lambda angle: (lambda away: away * pipe.bend + rim(away, pipe.outside))(-pipe.ahead * math.cos(angle) + pipe.up * math.sin(angle))
        self.slabs = math.floor(math.pi / 2 / SLAB + 1e-9)
        v = lambda p: " ".join(f"{x / 1000:.7g}" for x in np.ravel(p))
        meshes = [f'<mesh name="print_{i}" vertex="{v(np.vstack([across(i * SLAB), across((i + 1) * SLAB)]))}" inertia="convex"/>' for i in range(self.slabs)]
        look = 'rgba="0.95 0.55 0.15 1" mass="0"'
        geoms = "".join(f'<geom name="print, slab {i}" type="mesh" mesh="print_{i}" {look}/>' for i in range(self.slabs))
        world = f'<body name="print, bent" pos="{v(pipe.about)}">{geoms}</body>' \
                f'<body name="print, end" mocap="true" pos="{v(pipe.about)}"><geom name="print, end" type="mesh" mesh="print_0" {look}/></body>' \
                f'<body name="print, foot" mocap="true" pos="{v(pipe.stands)}"><geom name="print, foot" type="cylinder" size="{pipe.outside / 1000:.6g} {pipe.foot / 2000:.6g}" {look}/></body>'
        self.m, self.d = tool_change.scene(world, skin="touched", extra="<asset>" + "".join(meshes) + "</asset>")
        m = self.m
        self.names = [m.geom(i).name for i in range(m.ngeom)]
        self.arm = kinematics.load().with_tool(printer.tool_pose())
        its = lambda what: np.array([n.startswith(what) for n in self.names])
        self.print, self.nozzle = its("print, "), its("nozzle")
        still = m.body_weldid[m.geom_bodyid] == 0
        waits = np.zeros(m.ngeom, bool)
        for t in tool_change.PRINTING:
            if t != "hotend":
                b = m.body(t).id
                waits |= np.array([b == m.body_rootid[x] for x in m.geom_bodyid])
        self.still = still | waits | self.print
        m.geom_margin[:] = 0.0
        m.geom_margin[self.print] = clear / 1000
        self.on = m.geom_contype.copy(), m.geom_conaffinity.copy()
        # what stands still need not be tried against what waits
        for kind in (m.geom_contype, m.geom_conaffinity):
            kind[waits] = 0
        m.geom_contype[waits & (self.on[0] > 0)] = 4
        for i in np.nonzero(~self.still & (self.on[1] > 0))[0]:
            m.geom_conaffinity[i] |= 4
        m.body_contype[:] = -1
        m.body_conaffinity[:] = -1
        self.grown(0)

    def grown(self, k):
        """The pipe with k layers laid."""
        p, m = self.pipe, self.m
        angle = p.level(k)[3]
        for i in range(self.slabs):
            self._there(f"print, slab {i}", (i + 1) * SLAB <= angle + 1e-9)
        self._there("print, end", angle > 0)
        if angle > 0:                                           # its far side at the layer, its near one inside what stands already, or in the foot
            back = (angle - SLAB) / 2
            axis = p.aside * -1.0
            self.d.mocap_quat[self._mocap("print, end")] = [math.cos(back), *(self._sense() * math.sin(back) * axis)]
        high = p.foot * min(k / p.upright, 1.0)
        self._there("print, foot", k > 0)
        g = m.geom("print, foot").id
        m.geom_size[g, 1] = max(high, 0.01) / 2000
        m.geom_rbound[g] = math.hypot(*m.geom_size[g, :2])
        m.geom_aabb[g, 3:] = [m.geom_size[g, 0], m.geom_size[g, 0], m.geom_size[g, 1]]
        self.d.mocap_pos[self._mocap("print, foot")] = (p.stands + p.up * high / 2) / 1000

    def _sense(self):
        """Which way round `aside` the bend goes: turned by the right hand about it, `up` goes towards `ahead`, or against it."""
        return -1.0 if np.cross(self.pipe.aside, self.pipe.up) @ self.pipe.ahead > 0 else 1.0

    def _mocap(self, body):
        return self.m.body_mocapid[self.m.body(body).id]

    def _there(self, name, yes):
        g = self.m.geom(name).id
        self.m.geom_contype[g] = self.on[0][g] if yes else 0
        self.m.geom_conaffinity[g] = self.on[1][g] if yes else 0

    def meets(self, q, laying=True):
        """What touches with the arm like this, or comes nearer to the print than `clear`: (what, how far apart), or None. The nozzle may touch the print where it lays."""
        tool_change.place(self.m, self.d, np.degrees(q), HOTEND, 0.0)
        mujoco.mj_collision(self.m, self.d)
        for c in self.d.contact[:self.d.ncon]:
            a, b = c.geom1, c.geom2
            if self.still[a] and self.still[b]:
                continue
            if self.print[a] or self.print[b]:
                if laying and (self.nozzle[a] or self.nozzle[b]):
                    continue
            elif c.dist > 0:
                continue
            return " / ".join(sorted(arm_model.thing(self.names[g]) for g in (a, b))), c.dist * 1000
        return None

    def angles(self, point, held, near=None):
        pose = np.eye(4)
        pose[:3, :3], pose[:3, 3] = held, point
        if near is None:
            return printer.joints_for(self.arm, pose)
        found = engine.answer(pose, np.degrees(near), self.arm, engine.OVER)
        return None if found is None else np.radians(found)


def begin(pipe, clear):
    global _room
    _room = Room(pipe, clear)


def turns_free(k, every=1, points=12):
    """For layer k: each turn of the nozzle about itself -> the arm's angles where the ring begins, or what is in the way somewhere round it."""
    _room.grown(k)
    out, ring = [], _room.pipe.ring(k, _room.pipe.radii[-1], 2 * math.pi * _room.pipe.radii[-1] / points)[0][:-1]
    for turn in range(0, TURNS, every):
        held, first, near, what = _room.pipe.held(k, 2 * math.pi * turn / TURNS), None, None, None
        for p in ring:
            q = _room.angles(p, held)
            if q is None:
                what = "out of the arm's reach"
            elif near is not None and np.abs(q - near).max() > math.radians(60):
                what = "the wrist would turn over"
            else:
                hit = _room.meets(q)
                what = hit and hit[0]
            if what:
                break
            first, near = q if first is None else first, q
        out.append(what or first)
    return out


def led(found, every, layers):
    """The turns, one for each layer in `layers`, that lead from the first to the last without a jump, as far from what is blocked as they can and as still: indices into found's, or None and how far it gets."""
    n, speed = len(found[0]), engine.SPEEDS
    free = np.array([[not isinstance(o, str) for o in row] for row in found])
    room = np.array([[next((d for d in range(n // 2) if not (row[(i - d) % n] and row[(i + d) % n])), n // 2) for i in range(n)] for row in free])
    cost, back = np.where(free[0], 6.0 / np.maximum(room[0], 1), np.inf), []
    for a, b in zip(range(len(found)), range(1, len(found))):
        new, way = np.full(n, np.inf), np.zeros(n, int)
        for i in np.nonzero(free[b])[0]:
            for s in (0, -1, 1, -2, 2):
                j = (i + s) % n
                if np.isfinite(cost[j]):
                    turned = np.degrees(np.abs(found[b][i] - found[a][j]))
                    c = cost[j] + 0.5 * abs(s) + (turned / speed).max() + 6.0 / room[b][i]
                    if turned.max() < 45 and c < new[i]:
                        new[i], way[i] = c, j
        if not np.isfinite(new).any():
            return None, layers[a]
        cost = new
        back.append(way)
    i = int(cost.argmin())
    out = [i]
    for way in reversed(back):
        out.append(int(way[out[-1]]))
    return out[::-1], float(cost.min())


# ---- where it can stand

def at_a_place(job):
    sizes, line, clear = job
    begin(Pipe(sizes, line), clear)
    p = _room.pipe
    layers = [1, p.upright // 2, *np.linspace(p.upright, p.layers, 10).astype(int).tolist()]
    found = [turns_free(k, 2, 8) for k in layers]
    way, how = led(found, 2, layers)
    seen = {}
    for row in found:
        for o in row:
            if isinstance(o, str):
                seen[o] = seen.get(o, 0) + 1
    return sizes["at"], sizes["towards"], way is not None, how, [sum(not isinstance(o, str) for o in row) for row in found], sorted(seen, key=seen.get, reverse=True)[:3]


def where(sizes, line, clear, say=print):
    far = [int(p / 2 - sizes["outside"] / 2 - 5.0) for p in printer.PLATE["size"][:2]]
    spots = [(float(x), float(y)) for x in np.linspace(-far[0], far[0], 5) for y in np.linspace(-far[1], far[1], 5)]
    jobs = [({**sizes, "at": spot, "towards": float(t)}, line, clear) for spot in spots for t in range(0, 360, 45)]
    with side_by_side(min(max((os.cpu_count() or 4) // 2, 1), 16)) as pool:
        got = list(pool.map(at_a_place, jobs))
    good = sorted((g for g in got if g[2]), key=lambda g: (-min(g[4]), g[3]))
    say(f"It can stand and bend at {len(good)} of {len(got)} places and ways tried.")
    return good, got


def fits(sizes):
    """Is its foot on the plate? The rest hangs in the air, over the plate or beside it."""
    return bool((np.abs(np.array(sizes["at"])) + sizes["outside"] / 2 + 5.0 <= np.array(printer.PLATE["size"][:2]) / 2).all())


# ---- the path

def laid(job):
    """The rows of layers a to b: points, held, angles, and what touches."""
    a, b, turns, points, places, laying = job
    q, wrong, near = np.zeros((len(points), 6)), {}, None
    k = None
    for i, (p, layer, turn, lays) in enumerate(zip(points, places, turns, laying)):
        if layer != k:
            k = layer
            _room.grown(k)
        got = _room.angles(p, _held(layer, turn), near)
        if got is None and near is not None:
            got = _room.angles(p, _held(layer, turn))
        if got is None:
            wrong[i] = "out of the arm's reach", 0.0
            continue
        q[i] = near = got
        if hit := _room.meets(got, lays):
            wrong[i] = hit
    return q, wrong


def _held(layer, turn):
    return _room.pipe.held(layer, turn)


def rows_of(pipe, turn_of):
    """Every point of the print, in order: x, y, z, the layer (from 1), the turn of the nozzle, plastic, width, thickness, kind."""
    out, travel = [], slicing.KINDS.index("travel")
    kinds = [slicing.KINDS.index("inner wall")] * (len(pipe.radii) - 1) + [slicing.KINDS.index("outer wall")]
    for k in range(1, pipe.layers + 1):
        for r, kind in zip(pipe.radii, kinds):
            p, thick = pipe.ring(k, r)
            run = np.linalg.norm(np.diff(p, axis=0), axis=1)
            plastic = np.concatenate([[0.0], run * pipe.width * (thick[1:] + thick[:-1]) / 2])
            what = np.full(len(p), kind)
            what[0] = travel
            out.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), turn_of[k - 1]), plastic, np.full(len(p), pipe.width), thick, what]))
    middle, away, *_ = pipe.level(pipe.layers)
    back = np.repeat(out[-1][-1:], int(LAST), 0)
    back[:, :3] += np.arange(1, len(back) + 1)[:, None] * away
    back[:, 5], back[:, 8] = 0.0, travel
    return np.concatenate([*out, back])


def path_of(pipe, set_, pool, say):
    every = max(pipe.layers // 90, 1)
    layers = sorted({1, *range(1, pipe.layers, every), pipe.upright, pipe.layers})
    found = list(pool.map(turns_free, layers))
    way, how = led(found, 1, layers)
    if way is None:
        blocked = {}
        for o in found[layers.index(how) + 1]:
            blocked[o if isinstance(o, str) else "no gentle way on"] = blocked.get(o if isinstance(o, str) else "no gentle way on", 0) + 1
        raise RuntimeError(f"no way past layer {how} of {pipe.layers}, {math.degrees(pipe.level(how)[3]):.0f} degrees into the bend. In the way: {', '.join(blocked)}")
    turned = np.unwrap(np.array(way) * 2 * math.pi / TURNS)
    turned = motion_plan.smoothed(turned, 40)
    turn_of = np.interp(np.arange(1, pipe.layers + 1), layers, turned)
    say(f"the nozzle turns about itself from {math.degrees(turn_of[0]):.0f} to {math.degrees(turn_of[-1]):.0f} degrees; free turns in the narrowest layer: "
        f"{min(sum(not isinstance(o, str) for o in row) for row in found)} of {TURNS}")
    rows = rows_of(pipe, turn_of)
    cuts = np.searchsorted(rows[:, 3], np.arange(1, pipe.layers + 2, 4))
    cuts = np.unique(np.append(cuts, len(rows)))
    travel = slicing.KINDS.index("travel")
    leaves = np.arange(len(rows)) > len(rows) - int(LAST) + set_["search"]["clear"]                # until then the nozzle is still nearer to the end it leaves
    jobs = [(a, b, rows[a:b, 4], rows[a:b, :3], rows[a:b, 3].astype(int), ~leaves[a:b]) for a, b in zip(cuts, cuts[1:])]
    q, wrong = [], {}
    for (a, *_), (angles, bad) in zip(jobs, pool.map(laid, jobs)):
        q.append(angles)
        wrong |= {a + i: w for i, w in bad.items()}
    q = np.concatenate(q)
    say(f"{len(rows)} points, each tried with the pipe as far as it stands by then: {'nothing touches' if not wrong else f'{len(wrong)} touch'}")
    # what the joints do from row to row
    step = np.degrees(np.abs(np.diff(q, axis=0)).max(1))
    if step.max() > 10 and not wrong:
        raise RuntimeError(f"a joint jumps by {step.max():.0f} degrees at row {int(step.argmax())}, layer {rows[int(step.argmax()), 3]:.0f}")
    sp = set_["speed"]
    wanted = np.array([sp["travel"], sp["outer"], sp["inner"], sp["skin"], sp["infill"]])[rows[:, 8].astype(int)]
    wanted = np.where((rows[:, 3] == 1) & (rows[:, 8] != travel), np.minimum(wanted, sp["first"]), wanted)
    dt = engine.timed(np.degrees(q), rows[:, :3], wanted[1:], engine.SPEEDS, engine.HARDEST, sp["acceleration"])[0]
    layer = rows[1:, 3].astype(int)
    spent = np.bincount(layer, dt)
    dt *= np.maximum(sp["layer_time"] / np.maximum(spent, 1e-9), 1.0)[layer]
    return rows, q, np.concatenate([[0.0], np.cumsum(dt)]), wrong


# ---- for a film

def bands(pipe, rows, t, folder, each=math.radians(1.5)):
    """The finished pipe cut across into bands, whole solids, and when each is laid."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol
    from OCP.gp import gp_Ax1, gp_Ax2, gp_Circ, gp_Dir, gp_Pnt, gp_Vec
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer

    def across(k):
        middle, out, *_ = pipe.level(k)
        wire = lambda r, way: BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*middle), gp_Dir(*(way * out))), r)).Edge()).Wire()
        face = BRepBuilderAPI_MakeFace(wire(pipe.outside, 1.0))
        face.Add(wire(pipe.inside, -1.0))
        return face.Face()

    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.step"):
        old.unlink()
    upright = np.linspace(0, pipe.upright, max(round(pipe.foot / 1.2), 1) + 1).round().astype(int)
    bent = np.linspace(pipe.upright, pipe.layers, max(round(math.pi / 2 / each), 1) + 1).round().astype(int)
    ends, told = np.unique([*upright, *bent]).tolist(), []
    axis = gp_Ax1(gp_Pnt(*pipe.about), gp_Dir(*(np.cross(-pipe.ahead, pipe.up))))
    lays = rows[1:, 5] > 0
    for i, (a, b) in enumerate(zip(ends, ends[1:])):
        if b <= pipe.upright:
            shape = BRepPrimAPI_MakePrism(across(a), gp_Vec(*(pipe.level(b)[0] - pipe.level(a)[0]))).Shape()
        else:
            shape = BRepPrimAPI_MakeRevol(across(a), axis, pipe.level(b)[3] - pipe.level(a)[3]).Shape()
        writer = STEPControl_Writer()
        Interface_Static.SetCVal_s("write.step.unit", "MM")
        writer.Transfer(shape, STEPControl_AsIs)
        file = f"{i:03}.step"
        if writer.Write(str(folder / file)) != IFSelect_RetDone:
            raise RuntimeError(f"cannot write {folder / file}")
        mine = np.nonzero(lays & (rows[1:, 3] > a) & (rows[1:, 3] <= b))[0]
        told.append({"file": f"{folder.name}/{file}", "from_s": round(float(t[mine[0]]), 3), "to_s": round(float(t[mine[-1] + 1]), 3), "layers": [a, b - 1]})
    return told


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    began = time.time()
    say = lambda text: print(f"{time.time() - began:6.1f} s  {text}", flush=True)
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = [a[2:].partition("=")[::2] for a in sys.argv[1:] if a.startswith("--")]
    sizes = tomllib.loads((HERE / "pipe.toml").read_text(encoding="utf-8"))
    changes = [v.partition("=")[::2] for k, v in options if k == "set"]
    if set(words) - {"where"} or {k for k, _ in options} - {"set", "out"} or {k for k, _ in changes} - set(sizes):
        print(__doc__)
        return 2
    sizes |= {k: tomllib.loads(f"v = {v}")["v"] for k, v in changes}
    set_ = generate.settings_of()
    line, clear = set_["line"], set_["search"]["clear"]
    pipe = Pipe(sizes, line)
    thin, thick = (float(pipe.thick(pipe.layers, np.array(turn), pipe.radii[-1])) for turn in (math.pi, 0.0))
    say(f"a pipe of {2 * pipe.outside:.0f} mm, its wall {pipe.outside - pipe.inside:.2f}, {pipe.foot:.0f} mm upright, then bent by 90 degrees at {pipe.bend:.0f}: {pipe.layers} layers, "
        f"in the bend from {thin:.2f} to {thick:.2f} mm thick")
    if thin < line["thinnest"] or thick > line["thickest"]:
        print(f"No path: a layer has to be {line['thinnest']} to {line['thickest']} mm thick (toolpath/settings.toml). A wider bend helps")
        return 1
    if words:
        good, _ = where(sizes, line, clear, say)
        for at, towards, _, cost, free, seen in good[:12]:
            print(f"  at {at} from the plate's middle, bending towards {towards:.0f} degrees: at least {min(free)} of {TURNS // 2} turns are free. In the way of others: {', '.join(seen)}")
        return 0 if good else 1
    if not fits(sizes):
        print("No path: the pipe's foot does not lie on the plate")
        return 1
    tool_change.scene_xml()                                     # whatever has to be taken in from the CAD is taken in once, before the others ask for it
    with side_by_side(min(max((os.cpu_count() or 4) // 2, 1), 16), initializer=begin, initargs=(pipe, clear)) as pool:
        try:
            rows, q, t, wrong = path_of(pipe, set_, pool, say)
        except RuntimeError as e:
            print(f"No path: {e}")
            return 1
    share = rows[:, 5].sum() / pipe.volume()
    run, lays = np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1), rows[1:, 5] > 0
    seen = {}
    for i, (what, far) in wrong.items():
        n, near, first = seen.get(what, (0, 9.0, i))
        seen[what] = n + 1, min(near, far), first
    out = Path(dict(options).get("out", REPO / "out" / "toolpath" / "pipe"))
    nozzle = np.array([-pipe.level(int(k))[1] for k in range(1, pipe.layers + 1)])[rows[:, 3].astype(int) - 1]
    report = {"part": "pipe", "sizes": sizes, "layers": pipe.layers, "points": len(rows), "plastic_mm3": round(float(rows[:, 5].sum()), 1), "volume_mm3": round(pipe.volume(), 1),
              "metres_laid": round(float(run[lays].sum()) / 1000, 2), "minutes": round(float(t[-1]) / 60, 1), "mm_s_while_laying": round(float(run[lays].sum() / np.diff(t)[lays].sum()), 1),
              "thickness_mm": [round(thin, 3), round(thick, 3)], "lean_deg": round(float(np.degrees(np.arccos(np.clip(-nozzle[:, 2], -1, 1))).max()), 1),
              "joints_deg": {f"J{j + 1}": [round(float(v), 1) for v in np.degrees([q[:, j].min(), q[:, j].max()])] for j in range(6)},
              "touching": [{"what": w, "points": n, "nearest_mm": round(near, 2), "first_in_layer": int(rows[i, 3]) - 1} for w, (n, near, i) in seen.items()]}
    generate.write(out, t, rows[:, :3], nozzle, q, rows[:, 5], rows[:, 6], rows[:, 7], rows[:, 3] - 1, rows[:, 8].astype(int), report, set_)
    told = bands(pipe, rows, t, out / "bands")
    (out / "bands.json").write_text(json.dumps({"frame": "the arm's: origin on the bench under J1, z up, mm", "seconds": "from the start of path.npz", "bands": told}, indent=1), encoding="utf-8")
    say(f"{report['metres_laid']} m of line, {report['plastic_mm3'] / 1000:.2f} cm3 of plastic ({100 * share:.1f} % of the pipe), {report['minutes']:.0f} minutes at {report['mm_s_while_laying']:.0f} mm/s on average; "
        f"the nozzle leans up to {report['lean_deg']:.0f} degrees; {len(told)} bands")
    print(f"  Joints, degrees: {', '.join(f'{n} {a:.0f} to {b:.0f}' for n, (a, b) in report['joints_deg'].items())}")
    for w, (n, near, i) in seen.items():
        print(f"  TOUCHES: {w}, at {n} points, first in layer {int(rows[i, 3]) - 1}, by {near:.2f} mm")
    good = not wrong and 0.99 < share < 1.01
    print(f"  Verdict: {'pass, the whole pipe, nothing touches' if good else 'FAIL'}. Written to {out}")
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
