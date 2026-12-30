"""What the path has to get past: the arm, the toolhead, the plate, the obstacles and the print as it grows, all in the simulator's one model.

The print is a height map in that model: everything printed so far lies under the layer being printed, so one height over each x
and y says it all. The nozzle's own end is not tested against it, as it has to touch it.

A nozzle may turn about itself without changing the print. That turn, its "bearing", decides where the wrist sits, and it is the first
thing used to get round what is in the way. The second is a lean off square to the layer. Between two lines the arm may also leave the
print, go through the free air and come back held another way: such a detour is searched for in the joints' own space.
"""

from __future__ import annotations

import copy
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("arm", "sim", "sim/apps")) if p not in sys.path]

import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402
import shapes  # noqa: E402


def _shapes(things, text=""):
    for t in things:
        if "box" in t:
            text += shapes.box(t["name"], *t["box"], rgba="0.55 0.35 0.3 1")
        elif "cylinder" in t:
            text += shapes.cylinder(t["name"], *t["cylinder"], rgba="0.55 0.35 0.3 1")
        else:
            raise ValueError(f"{t.get('name', 'a shape')}: give it a box or a cylinder")
    return text


class Machine:
    def __init__(self, settings, grid, compiled=None):
        """compiled = the simulator's model as a file, from save(): much quicker and smaller than building it again.
        grid = (its first node in the part's frame, the step, the number of nodes) of the layers' field, which the height map shares."""
        self.search = settings["search"]
        low, step, n = grid
        cx, cy = printer.PLATE["centre"]
        self.origin = np.array([cx + settings["place"]["at"][0], cy + settings["place"]["at"][1], printer.PLATE["top_z"]])
        self.high = max(step * (n[2] - 1), 1.0)
        half = [step * (n[0] - 1) / 2, step * (n[1] - 1) / 2]
        middle = self.origin + [low[0] + half[0], low[1] + half[1], 0.0]
        clear = self.search["clear"]
        world = printer.world_xml()
        world += (f'<body name="print" pos="{middle[0] / 1000:.6g} {middle[1] / 1000:.6g} {middle[2] / 1000:.6g}">'
                  f'<geom name="print" type="hfield" hfield="print" margin="{clear / 1000:.6g}" rgba="0.95 0.55 0.15 1"/></body>\n')
        extra = (f'<asset><hfield name="print" nrow="{n[1]}" ncol="{n[0]}" size="{half[0] / 1000:.6g} {half[1] / 1000:.6g} '
                 f'{self.high / 1000:.6g} 0.001"/></asset>\n')
        self.obstacles = [o["name"] for o in settings.get("obstacle", [])]
        if self.obstacles:
            made = _shapes(settings["obstacle"]).replace("<geom ", f'<geom margin="{self.search["obstacle"] / 1000:.6g}" ')
            world += f'<body name="obstacles">\n{made}</body>\n'
        tool = settings.get("tool")
        if tool:
            a = math.radians(tool["angle"])
            along, side = [math.sin(a), 0.0, math.cos(a)], [-math.cos(a), 0.0, math.sin(a)]
            pose, fitted = kinematics.pose(side, along, tool["tip"]), set()
            y = np.cross(along, side)
            v = lambda p, s=1.0: " ".join(f"{c * s:.6g}" for c in p)
            text = f'<body name="nozzle side" gravcomp="1" pos="{v(tool["tip"], 0.001)}" xyaxes="{v(side)} {v(y)}">\n{_shapes(tool["shapes"])}</body>'
        else:
            printer.check_tool()
            pose, fitted, text = printer.tool_pose(), printer.TOOL, ""
        self.arm = kinematics.load().with_tool(pose)
        if compiled:
            self.model = mujoco.MjModel.from_binary_path(str(compiled))
            self.data = mujoco.MjData(self.model)
        else:
            skin = "touched" if self.search["skin"] else "off"
            self.model, self.data = arm_model.load_model(tool=text, world=world, extra=extra, fitted=fitted, skin=skin)
        self.names = [arm_model.thing(self.model.geom(i).name) for i in range(self.model.ngeom)]
        self.print = self.model.geom("print").id
        # the print meets everything but the nozzle's own end, which has to touch it
        m, body = self.model, self.model.geom_bodyid                # MuJoCo asks the body's flags first, then the shape's
        m.geom_contype[self.print] = m.body_contype[body[self.print]] = 2
        m.geom_conaffinity[self.print] = m.body_conaffinity[body[self.print]] = 0
        for i, name in enumerate(self.names):
            if i != self.print and m.geom_contype[i]:
                m.body_conaffinity[body[i]] |= 2
                if not name.startswith("nozzle"):
                    m.geom_conaffinity[i] |= 2
        self.need = np.zeros(self.model.ngeom)
        self.need[self.print] = clear / 1000
        for name in self.obstacles:
            self.need[self.model.geom(name).id] = self.search["obstacle"] / 1000
        # shapes that are round about the nozzle's axis: what they hit, they hit whichever way the nozzle is turned
        self.data.qpos[:6] = 0.0
        mujoco.mj_kinematics(self.model, self.data)
        end = self.arm.fk(np.zeros(6))
        self.round = np.zeros(self.model.ngeom, bool)
        for i in np.nonzero(m.geom_type == mujoco.mjtGeom.mjGEOM_CYLINDER)[0]:
            axis, away = self.data.geom_xmat[i].reshape(3, 3)[:, 2], self.data.geom_xpos[i] * 1000 - end[:3, 3]
            on_axis = np.linalg.norm(np.cross(away, end[:3, 2])) < 0.2 and abs(axis @ end[:3, 2]) > 0.9999
            self.round[i] = on_axis and np.linalg.norm(away) < 300
        self.end = [i for i, name in enumerate(self.names) if name.startswith("nozzle") and m.geom_contype[i]]
        self.fixed = m.body_weldid[m.geom_bodyid] == 0               # what stands on the bench
        self.printed(None)

    def save(self, path):
        mujoco.mj_saveModel(self.model, str(path))

    def printed(self, heights):
        """Put the print into the model: its height over each node of the grid, mm; None = nothing printed yet."""
        self.model.hfield_data[:] = 0.0 if heights is None else (np.asarray(heights).T / self.high).ravel()

    def becomes(self, row):
        """For moves/trial.py: which of its stages the print has reached, and whether the nozzle is on its way over it."""
        if row["grown"] >= 0:
            self.printed(self.stages[row["grown"]])
        self.nozzle_meets_print(bool(row.get("over", False)))

    def nozzle_meets_print(self, yes):
        """The nozzle's end has to touch the print where it lays a line, but not on a way through the air."""
        for i in self.end:
            self.model.geom_conaffinity[i] = self.model.geom_conaffinity[i] | 2 if yes else self.model.geom_conaffinity[i] & ~2

    def pose(self, point, up, bearing):
        """The nozzle's tip at a point of the part, pointing against `up`, the flange leaning as nearly as it can towards the bearing (radians)."""
        out = -np.asarray(up)
        side = np.array([math.cos(bearing), math.sin(bearing), 0.0])
        return kinematics.pose(side - out * (out @ side), out, self.origin + point)

    def joints(self, point, up, bearing):
        return printer.joints_for(self.arm, self.pose(point, up, bearing))

    def tips(self, q):
        """Where the nozzle's tip is, in the arm's frame, for many rows of joint angles at once."""
        p = np.tile(self.arm.home[:3, 3], (len(q), 1))
        for axis, point, angle in reversed(list(zip(self.arm.axes, self.arm.points, np.asarray(q).T))):
            axis, v = np.asarray(axis, float), p - point
            c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
            p = point + v * c + np.cross(axis, v) * s + axis * (v @ axis)[:, None] * (1 - c)
        return p

    def blocker(self, q, obstacles=True):
        """The first thing that is too near something it should not touch, in words, or None. Without obstacles: as if there were none.
        self.sure then says whether that holds for every turn of the nozzle about itself."""
        first, self.sure = None, False
        self.data.qpos[:6] = q
        mujoco.mj_kinematics(self.model, self.data)
        mujoco.mj_collision(self.model, self.data)
        for c in self.data.contact[: self.data.ncon]:
            a, b = int(c.geom1), int(c.geom2)
            if not obstacles and (self.names[a] in self.obstacles or self.names[b] in self.obstacles):
                continue
            if c.dist < max(self.need[a], self.need[b]):
                if (self.round[a] and self.fixed[b]) or (self.round[b] and self.fixed[a]):
                    self.sure = True
                if first is None or self.sure:
                    names = sorted((self.names[a], self.names[b]), key=lambda n: n in ("print", "hot plate", *self.obstacles))
                    first = f"{names[0]} / {names[1]}"
                if self.sure:
                    break
        return first


# ---- in the worker processes

_here = None
REACH = "out of the arm's reach"


def begin(settings, grid, compiled):
    global _here
    _here = Machine(copy.deepcopy(settings), grid, compiled)


def tilted(up, by):
    """`up` leaned by a small vector (its x and y are the tangent of the lean towards x and y)."""
    side = np.array([1.0, 0.0, 0.0]) - up * up[..., :1]
    side = side / np.linalg.norm(side, axis=-1, keepdims=True)
    out = up + by[..., :1] * side + by[..., 1:2] * np.cross(up, side)
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def options(job):
    """For places along the path of one layer: every way the arm can hold the nozzle there. A list, for each place, of
    (joint angles, bearing, lean off square x 2, how many turns to each side are free as well) and what was in the way. laying = where plastic is laid; elsewhere no lean is tried, as the way can go higher."""
    heights, points, ups, laying = job
    _here.printed(heights)
    turns = 2 * math.pi * np.arange(_here.search["turns"]) / _here.search["turns"]
    square = [np.zeros(2)]
    leans = [math.tan(math.radians(a)) * np.array([math.cos(b), math.sin(b)]) for a in _here.search["off_square"] for b in np.arange(8) * math.pi / 4]
    out = []
    for p, up, lays in zip(points, ups, laying):
        found, seen = [], {}
        for group in (square, leans) if lays else (square,):
            for by in group:
                way, mine, some = tilted(up, by), [], turns if group is square else turns[::3]
                for b in some:
                    q = _here.joints(p, way, b)
                    what = REACH if q is None else _here.blocker(q)
                    if what is None:
                        mine.append((q, b))
                    elif group is square:                           # what is in the way is told of the nozzle held square, as it was wanted
                        seen[what] = seen.get(what, 0) + 1
                    if what and q is not None and _here.sure:
                        break
                if mine:
                    free = np.isin(some, [b for _, b in mine])
                    room = [next((n for n in range(1, len(some)) if not (free[(i - n) % len(some)] and free[(i + n) % len(some)])), len(some))
                            for i in np.nonzero(free)[0]]
                    found += [np.concatenate([q, [b], by, [(n - 1) * len(turns) / len(some)]]) for (q, b), n in zip(mine, room)]
            if found:
                break
        things = {what: n for what, n in seen.items() if what != REACH} or seen
        out.append((np.array(found), None if found else max(things, key=things.get)))
    return out


def confirm(job):
    """Every point of a stretch of the finished path, with the print as it is then: joint angles (nan where there are none) and what is in the way."""
    heights, points, ups, bearings = job
    _here.printed(heights)
    q, seen = np.full((len(points), 6), np.nan), {}
    for i, (p, up, b) in enumerate(zip(points, ups, bearings)):
        got = _here.joints(p, up, b)
        what = REACH if got is None else _here.blocker(got)
        if got is not None:
            q[i] = got
        if what:
            seen[i] = what
    return q, seen


LEVERS = np.array([700.0, 700.0, 500.0, 250.0, 250.0, 200.0])       # mm the farthest part of the arm moves, at most, for each radian of a joint
LIFTS = (5.0, 2.0)              # mm: a detour starts and ends straight over its line, this high
NEAR = 2.0                      # mm: on a detour nothing moves farther between two postures that were looked at
LOOKS = 30000                   # how many postures are looked at before a detour is given up


def _between(a, b, step):
    n = max(int(math.ceil((LEVERS * np.abs(b - a)).max() / step)), 1)
    return a + (b - a) * np.linspace(0, 1, n + 1)[1:, None]


class _Air:
    """The search for a way from one posture to another."""

    def __init__(self, a, b, rng):
        self.a, self.b, self.rng, self.looks = a, b, rng, 0
        limits = _here.arm.limits
        reach = np.radians([40.0, 40.0, 40.0, 360.0, 360.0, 360.0])
        self.low = np.maximum(np.minimum(a, b) - reach, limits[:, 0])
        self.high = np.minimum(np.maximum(a, b) + reach, limits[:, 1])

    def free(self, a, b):
        between = _between(a, b, NEAR)
        for first in (3, 1, 0, 2):                              # every fourth of them first: what is blocked shows sooner
            for q in between[first::4]:
                self.looks += 1
                if _here.blocker(q) is not None:
                    return False
        return True

    def search(self, rises):
        """Two trees of free postures, grown towards each other. The way, or None and which end has less room."""
        trees = [[self.a], [self.b]]
        parents = [[-1], [-1]]
        for side, rise in enumerate(rises):                     # straight up is most often the way out
            for q in rise:
                trees[side].append(q)
                parents[side].append(len(trees[side]) - 2)

        def grow(side, aim):
            have = np.array(trees[side])
            near = int((LEVERS * np.abs(have - aim)).max(1).argmin())
            far = (LEVERS * np.abs(aim - have[near])).max()
            q = aim if far <= 80.0 else have[near] + (aim - have[near]) * 80.0 / far
            if not self.free(have[near], q):
                return None, False
            trees[side].append(q)
            parents[side].append(near)
            return q, far <= 80.0

        turn = 0
        while self.looks < LOOKS:
            turn += 1
            side = turn % 2
            q, _ = grow(side, self.rng.uniform(self.low, self.high))
            while q is not None:
                got, there = grow(1 - side, q)
                if got is None:
                    break
                if there:
                    ends = []
                    for s in (0, 1):
                        i, chain = len(trees[s]) - 1, []
                        while i >= 0:
                            chain.append(trees[s][i])
                            i = parents[s][i]
                        ends.append(chain)
                    return ends[0][::-1] + ends[1][1:], None
        return None, 0 if len(trees[0]) - len(rises[0]) <= len(trees[1]) - len(rises[1]) else 1

    def shorter(self, way):
        for _ in range(40):
            if len(way) < 3:
                break
            i, j = sorted(self.rng.choice(len(way), 2, replace=False))
            if j - i > 1 and self.free(way[i], way[j]):
                way = way[:i + 1] + way[j:]
        return way


def _risen(point, up, bearing):
    """The posture straight over a line's end and those up from there, as far as nothing touches; and what is in the way at once."""
    what = None
    for lift in LIFTS:
        out = []
        for h in (0.0, *range(15, 301, 15)):
            q = _here.joints(point + [0.0, 0.0, lift + h], up, bearing)
            seen = REACH if q is None else _here.blocker(q)
            if seen or (out and any(_here.blocker(v) for v in _between(out[-1], q, NEAR))):
                what = what or seen
                break
            out.append(q)
        if out:
            return lift, out, None
    return 0.0, [], what


def detour(job):
    """A way through the air from the end of one line to the start of another, each given as (point, up, bearing): the joint angles along it, close enough
    together that nothing can be passed unseen, with the tip's place and `up` for each. Or None, which end is shut in (0 or 1), and by what."""
    heights, start, goal = job
    _here.printed(heights)
    _here.nozzle_meets_print(True)
    try:
        ends = []
        for side, end in enumerate((start, goal)):
            lift, rise, what = _risen(*end)
            if not rise:
                return None, side, what
            ends.append((lift, rise))
        (lift_a, rise_a), (lift_b, rise_b) = ends
        air, way = _Air(rise_a[0], rise_b[0], np.random.default_rng(0)), None
        for h in (0, 1, 2, 4, 8, 12, 20):                       # as low as it goes: straight over, else from higher up
            if h < min(len(rise_a), len(rise_b)) and air.free(rise_a[h], rise_b[h]):
                way = rise_a[:h + 1] + rise_b[h::-1]
                break
        else:
            way, shut = air.search((rise_a[1:], rise_b[1:]))
            if way is None:
                return None, shut, "no way out through the air"
        way = air.shorter(way)
        fine = np.concatenate([way[0][None], *(_between(a, b, NEAR) for a, b in zip(way, way[1:]))])
        _here.nozzle_meets_print(False)
        steps = lambda end, lift: [_here.joints(end[0] + [0.0, 0.0, z], *end[1:]) for z in np.arange(1.0, lift)]
        up, down = steps(start, lift_a), steps(goal, lift_b)[::-1]
        for side, some in enumerate((up, down)):
            for q in some:
                what = REACH if q is None else _here.blocker(q)
                if what:
                    return None, side, what
        fine = np.array([*up, *fine, *down])
        poses = [_here.arm.fk(q) for q in fine]
        return fine, np.array([p[:3, 3] for p in poses]) - _here.origin, np.array([-p[:3, 2] for p in poses])
    finally:
        _here.nozzle_meets_print(False)


def room(job):
    """Is a lean possible at a height, whichever way it goes, over the part's middle and its corners? On the bare plate and without the obstacles,
    which are only in the way in places."""
    height, lean, spots = job
    _here.printed(None)
    turns = 2 * math.pi * np.arange(_here.search["turns"]) / _here.search["turns"]
    worst = None
    for x, y in spots:
        for towards in (np.arange(8) * math.pi / 4 if lean else [0.0]):
            up = np.array([math.sin(math.radians(lean)) * math.cos(towards), math.sin(math.radians(lean)) * math.sin(towards), math.cos(math.radians(lean))])
            for b in turns:
                q = _here.joints(np.array([x, y, height]), up, b)
                what = REACH if q is None else _here.blocker(q, obstacles=False)
                if what is None:
                    break
                worst = what
                if q is not None and _here.sure:
                    return worst
            else:
                return worst
    return None
