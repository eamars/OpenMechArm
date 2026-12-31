"""Does measuring the arm once take away what its milled parts have wrong? With the boards' own firmware, the arm's own programs (Software/by_measure.py, measured.py), and an arm that is made wrong without its software knowing.

    python sim/measure_check.py                 all of it, some half an hour, as the arm itself takes that long: three arms side by side
    python sim/measure_check.py sum             only by sum, 300 arms, in a minute: how good it comes out
    python sim/measure_check.py usual           only this arm: usual, worst or drawn (any of them)

The arms: of 300 made by sum the one in the middle, the worst in twenty, and one exactly as drawn. What was found is kept in out/software/measure. In the simulator
- each link has its two seats off by up to 0.1 mm each way and leaning by up to 0.1 mm over 100, and every other error of docs/accuracy.md on top, with the zeros as their pins leave them;
- the arm sags in its bearings and metal, by up to 30 % more or less than its software thinks, its two bars grow by 3 degrees of warmth, and its encoders run wrong by 10 arc seconds round the turn and by 5 five times a turn;
- the probe's ball sits up to 1 mm beside its place, and the probe repeats to 0.015 mm once each place was felt three times;
- the base plate lies up to 0.5 mm higher or lower and leans, and is wavy; the holders' posts are bar as supplied, up to 1 mm beside their places, leaning, and not quite round.
Not in it: a joint or a probe that anybody has measured.
"""

from __future__ import annotations

import copy
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import mujoco
import numpy as np

import limits_check as limits
import by_hand
import change
import engine
import first_zeros
import kinematics
import measured
import measuring
import plate
import printer
import touched
from holders import AtHolder
from limits_check import arm_model, build, planner
from tool_change import FACE, REST_DEG
from workers import side_by_side

import traced

ALLOWED, KEPT_OUT = 0.1, 0.03   # mm: the nozzle over the printing plate, once the arm is measured; and what the touches that were kept out of the fit may miss by, as a rule
WORST = 0.13                    # mm: the same for the worst arm in twenty, which ends at 0.105 by sum. Such an arm gets its printing plate touched before a print (ADR-018, measuring)
REPO = Path(__file__).resolve().parents[1]
REPEATS = 0.015                 # mm the probe repeats to, each way, with each place felt three times
HOT = printer.tool_pose()[:3, 3]
ARMS = 300
KEEPS = REPO / "out" / "software" / "measure"
PIPE, LAYERS = REPO / "out" / "toolpath" / "pipe" / "path.npz", 3       # so many layers at each of three places
S3 = math.sqrt(3)
LEANING = [(0.0, 0.0)] + [(30.0, way) for way in (0.0, 90.0, 180.0, 270.0)]
shape = measured._shape()
its = touched.Touched()
said = []


def say(good, line):
    said.append((bool(good), line))


# ---- an arm that is made wrong
def made(seed):
    """Its numbers and the bench's (touched.py), and the phases of what no fit knows of. seed None: the arm and the bench are as drawn, but for the sag, the probe's play and nothing else."""
    if seed is None:
        return np.zeros(its.count), None
    rng = np.random.default_rng(seed)
    spreads = type("", (), {"N": shape.N, "usual": touched.seats(shape)})
    x, unknown = measuring.made(spreads, rng, 10.0)
    return np.concatenate([x, S3 * its.spread[touched.ARM:] * rng.uniform(-1, 1, its.count - touched.ARM)]), unknown


def waves(x, unknown, q):
    """rad by which each joint stands further than it says, q: its zero and its encoder's error."""
    by = x[52:76].reshape(6, 4)
    out = x[7:48:8] + by[:, 0] * np.sin(q) + by[:, 1] * np.cos(q) + by[:, 2] * np.sin(2 * q) + by[:, 3] * np.cos(2 * q)
    return out if unknown is None else out + measuring.RIPPLE * np.sin(5 * q + unknown[:, 1])


def crooked(model, x):
    """The links of a compiled model as these numbers have them."""
    for i in range(6):
        lean1, lean2, off1, off2, tilt1, tilt2, along, _ = x[8 * i:8 * i + 8]
        a, u, v, p = shape.a[i], shape.u[i], shape.v[i], shape.p[i]
        axis, point = a + lean1 * u + lean2 * v, p + off1 * u + off2 * v
        turn = kinematics.rotation(u, tilt1) @ kinematics.rotation(v, tilt2)            # of all that sits on the joint's output
        shift = p - turn @ p + along * a
        body, joint = model.body(f"link{i + 1}").id, model.joint(f"J{i + 1}").id
        model.body_pos[body] = shift / 1000
        mujoco.mju_mat2Quat(model.body_quat[body], turn.ravel())
        model.jnt_axis[joint], model.jnt_pos[joint] = turn.T @ axis / np.linalg.norm(axis), turn.T @ (point - shift) / 1000


class Given:
    """What gives in the arm, for a model whose links are crooked already: how far its last link stands beside where stiff ones would have it."""

    def __init__(self, model, x, unknown, tool):
        self.x, self.unknown, self.tool, self.link, self.stiff = x, unknown, tool, model.body("link6").id, model.body("link6").pos.copy()
        self.ball = HOT if tool == "hotend" else touched.MIDDLE[:3]
        self.links = np.where(np.arange(shape.N) == 51, 0.0, x[:shape.N])

    def __call__(self, model, data, q, grown):
        q = q[None]
        sag = measured._sag(self.tool)(q, shape.tip(np.zeros(shape.N), q, 0.0, self.ball))
        ripples, measuring.RIPPLE = measuring.RIPPLE, 0.0                               # the encoders' are in the joints already
        by = shape.tip(self.x, q, sag, self.ball, grown=np.array([grown]), unknown=self.unknown) - shape.tip(self.links, q, 0.0, self.ball)
        measuring.RIPPLE = ripples
        model.body_pos[self.link] = self.stiff + data.xmat[self.link - 1].reshape(3, 3).T @ by[0] / 1000


# ---- where its nozzle really is
def rigid(a, b):
    """r, s, so that r a + s lies on b as well as can be."""
    u, _, vt = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
    r = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return r, b.mean(0) - r @ a.mean(0)


def nozzle(model, x, unknown, arm, warm=0.0):
    """mm that the nozzle is off at most over the printing plate, and up to 150 mm over it leaning by 30 degrees, by the simulator's own truth; and what was found for that: once the plate was found and the nozzle's own place on the arm, by leaning five ways
    over one point. arm = the Measured that its paths go through. warm: whether its bars are still as warm as they got while it measured itself, 0 to 1."""
    m, gives = copy.copy(model), None
    d, rng = mujoco.MjData(m), np.random.default_rng(3)
    gives = Given(m, x, unknown, "hotend")
    beside = rng.uniform(-1, 1, 3) if unknown is not None else np.zeros(3)

    def goes(rows):
        """Where the nozzle comes when a job asks for these rows of the drawn arm's angles, radians, and how the tool is held there."""
        at, turned = [], []
        for own in planner.pulses(arm.own(np.degrees(rows), "hotend", HOT)) / limits.PULSES * 2 * math.pi:
            d.qpos[:6] = own + waves(x, unknown, own)
            m.body_pos[gives.link] = gives.stiff
            mujoco.mj_kinematics(m, d)
            gives(m, d, own, warm)
            mujoco.mj_kinematics(m, d)
            face = d.xmat[gives.link].reshape(3, 3) @ FACE[:3, :3]
            at.append(1000 * d.xpos[gives.link] + d.xmat[gives.link].reshape(3, 3) @ FACE[:3, 3] + face @ (HOT + beside))
            turned.append(face)
        return np.array(at), np.array(turned)

    q, goals = measuring.print_poses(0.0, (20.0,), LEANING, 1, 460.0)
    at, turned = goes(q)
    off = at - goals + rng.uniform(-0.01, 0.01, at.shape)
    own = np.linalg.lstsq(np.concatenate([turned, np.broadcast_to(np.eye(3), turned.shape)], 2).reshape(-1, 6), off.ravel(), rcond=None)[0][:3]
    out, found = [], None
    for q, goals in (measuring.print_poses(125.0, (0.2,), LEANING[:1]), measuring.print_poses(100.0, (60.0, 150.0), LEANING, 3)):
        at, turned = goes(q)
        r, s = rigid(at - turned @ own, goals)
        off = (at - turned @ own) @ r.T + s - goals
        out.append(np.linalg.norm(off, axis=1).max())
        found = found or (own - beside, r, s, np.column_stack([goals, off]))
    return *out, found


# ---- the same by sum
def feels(x, unknown, rng):
    """The joints' angles at each touch as an arm made so would say them, each place approached along its face."""
    q, sag, warm, back = np.radians(its.planned), its.sag(np.radians(its.planned)), np.linspace(0, 1, len(its)), None
    for _ in range(5):
        far, away = its.gap(x, q, sag, grown=warm, unknown=unknown)
        if back is None:
            ball = its.balls(x, q, sag)
            back = np.linalg.pinv(np.stack([(its.balls(x, q + 1e-6 * np.eye(6)[i], sag) - ball) / 1e-6 for i in range(6)], 2))
        q = q - np.einsum("nij,nj->ni", back, away * far[:, None])
    late = rng.uniform(-REPEATS, REPEATS, len(q)) - rng.uniform(0, measuring.LATE, len(q))
    return np.degrees(q + np.einsum("nij,nj->ni", back, away * late[:, None]))


def by_sum(seeds):
    """For each made arm: the nozzle over the plate before and after, and what the kept-out touches miss by."""
    model, out = arm_model.load_model()[0], []
    for seed in seeds:
        x, unknown = made(seed)
        m = copy.copy(model)
        crooked(m, x)
        numbers, misses = its.says(feels(x, unknown, np.random.default_rng(seed + 1000)))
        arm = measured.Measured()
        before = nozzle(m, x, unknown, arm)[:2]
        arm.learns(numbers[:touched.ARM], 0.0)
        out.append((seed, *before, *nozzle(m, x, unknown, arm)[:2], math.sqrt(np.mean(misses[its.kept_out] ** 2))))
    return out


def a_rest_is_taken_up():
    """A zero newly shown and found good enough by the probe stays as it is, a few hundredths of a degree off. What the arm knows of itself and of its base plate has to go along: the same way round, or the arm is off by twice that."""
    from change import TURN
    arm, its, by = measured.Measured(), plate.Plate(), 0.02 * np.eye(6)[2]
    arm.learns(made(1)[0][:touched.ARM], 0.0)
    its.learns(np.array([touch["joints"] for touch in plate.TOUCHES]), {1: 0.0, -1: -TURN})
    rows, felt = np.array([[0.0, -60.0, -100.0, 0.0, 50.0, 0.0], [20.0, -50.0, -90.0, 30.0, 40.0, 10.0]]), np.array(its.felt)
    asked = arm.own(rows, "hotend", HOT)
    arm.zero_moved("J3", by[2])
    its.zero_moved(2, by[2])
    say(np.abs(arm.own(rows, "hotend", HOT) - asked - by).max() < 1e-3 and np.abs(its.beside(felt + by)[0]).max() < 1e-4,
        "a joint that says 0.02 degrees more since its zero was newly shown is asked for 0.02 more, and the base plate is where it was")


# ---- through the whole chain
class Bench:
    """The arm among the holders of the bench for a print, both tools in theirs, all of it made as x says. It is at rest and on, and has just been told its zeros by their pins."""

    def __init__(self, seed, folder, probe_on=False, tool="touch probe"):
        self.x, self.unknown = made(seed)
        other = "hotend" if tool == "touch probe" else "touch probe"
        self.there = there = AtHolder(tool, on=probe_on, beside=(other,))
        self.arm, self.model, self.data, m, x = there.arm, there.model, there.data, there.model, self.x
        crooked(m, x)
        self.stiff = arm_model.load_model()[0]
        crooked(self.stiff, x)
        self.given, self.began, self.noise, self.near = Given(m, x, self.unknown, tool), None, np.random.default_rng(7 if seed is None else seed), {}
        self._bench()
        self.tip = m.geom("touch probe, tip").id
        its_link = FACE[:3, :3] @ x[48:51] / 1000                                       # the ball beside its place, and what holds it along with it
        for part in ("touch probe, tip", "touch probe, stylus"):
            m.geom_pos[m.geom(part).id] += its_link if m.body(m.geom_bodyid[self.tip]).name == "touch probe, itself" else 0
        self.plays, self.touching = self.noise.uniform(-1, 1) * REPEATS * S3, False     # each of the three touches of a place for itself
        self.arm.clock.every(0.001, self._ball)
        self.arm.clock.every(0.005, self._encoders)
        self.arm.clock.every(0.02, self._gives)
        self._encoders()
        self._gives()
        if probe_on:
            mujoco.mj_kinematics(m, self.data)
            at = m.jnt_qposadr[m.joint(tool).id]
            self.data.qpos[at:at + 3], self.data.qpos[at + 3:at + 7] = self.data.xpos[self.given.link], self.data.xquat[self.given.link]
        self.arm.power(48.0)
        self.arm.clock.run(2.2)
        self.link, folder = there.board.link, Path(folder)
        self.link.first_zeros, self.link.measured = first_zeros.FirstZeros(folder / "first-zeros.json"), measured.Measured(folder / "measured.json")
        self.hand = by_hand.ByHand(self.link, plate=plate.Plate(folder / "plate.json"))
        self.arm.clock.every(0.005, self.hand.tick)

    def _bench(self):
        """The base plate and the posts, as x says. MuJoCo keeps boxes round its shapes, to look only at what is near: they get 3 mm more."""
        m, x = self.model, self.x
        m.bvh_aabb[:, 3:] += 0.003
        turn, middle = kinematics.rotation(np.array([1.0, 0, 0]), x[touched.FLAT + 1]) @ kinematics.rotation(np.array([0, 1.0, 0]), x[touched.FLAT + 2]), np.array([0, 0, touched.TOP / 1000])
        by, quat = np.zeros(4), np.zeros(4)
        mujoco.mju_mat2Quat(by, turn.ravel())
        for g in range(m.ngeom):
            name = m.geom(g).name
            if name.startswith(touched.PLATE):
                m.geom_pos[g] = turn @ (m.geom_pos[g] - middle) + middle + [0, 0, x[touched.FLAT] / 1000]
                mujoco.mju_mulQuat(quat, by, m.geom_quat[g].copy())
                m.geom_quat[g] = quat
        for k, (post, (px, py)) in enumerate(touched.POSTS.items()):
            pieces = [g for g in range(m.ngeom) if m.geom(g).name.startswith(f"{post}, piece")]
            g, body = pieces[0], m.geom_bodyid[pieces[0]]
            m.geom_contype[pieces[1:]] = m.geom_conaffinity[pieces[1:]] = 0
            dx, dy, *lean = x[touched.POST + 4 * k:touched.POST + 4 * k + 4]
            up, high = np.array([*lean, 1.0]) / np.linalg.norm([*lean, 1.0]), (touched.dims.HOLDER_FACE - touched.dims.TOOL_PLATE - touched.dims.HOLDER_FLOOR, touched.dims.TOOL_PLATE)
            at = np.array([px + dx, py + dy, touched.HIGH]) + up * (sum(high) / 2 - touched.HIGH)
            side = np.cross(up, [1.0, 0, 0]) / np.linalg.norm(np.cross(up, [1.0, 0, 0]))
            stands, turned = self.data.xmat[body].reshape(3, 3), np.column_stack([np.cross(side, up), side, up])
            r, half = (touched.ROUND + x[touched.RADII + k]) / 1000, (high[0] - high[1]) / 2000
            m.geom_type[g], m.geom_size[g], m.geom_pos[g] = mujoco.mjtGeom.mjGEOM_CYLINDER, [r, half, 0], stands.T @ (at / 1000 - self.data.xpos[body])
            mujoco.mju_mat2Quat(quat, (stands.T @ turned).ravel())
            m.geom_quat[g], m.geom_dataid[g], m.geom_rbound[g], m.geom_aabb[g] = quat, -1, math.hypot(r, half), [0, 0, 0, r, r, half]

    def says(self):
        """The six angles as the joints say them, radians, sharper than in their whole counts."""
        return self.data.qpos[:6] - [motor.zero for motor in self.arm.motors]

    def _encoders(self):
        for motor, by in zip(self.arm.motors, waves(self.x, self.unknown, self.says())):
            motor.zero = by

    def _gives(self):
        warm = 0.0 if self.began is None or self.unknown is None else min((self.arm.clock.now - self.began) / 1800, 1.0)
        self.given(self.model, self.data, self.says(), warm)

    def _ball(self):
        """How large the probe's ball seems: what the place is off its face, how much too near they are when it is felt, and what the probe itself plays."""
        touching = self.there.board.own.mount.touching
        if self.touching and not touching:
            self.plays = self.noise.uniform(-1, 1) * REPEATS * S3
        self.touching = touching
        ball = 1000 * self.data.geom_xpos[self.tip]
        spot = its.spot[np.linalg.norm(its.place + its.face * touched.BALL - ball, axis=1).argmin()]
        self.model.geom_size[self.tip, 0] = (touched.BALL + self.x[touched.SPOTS + spot] - self.x[76] + self.plays) / 1000

    def asks(self, what, **how):
        """"" when it was done, else why not."""
        no = self.hand.do(what, **how)
        limits.until(self.arm, lambda: no or not self.hand.busy, 4000.0)
        self.arm.clock.run(0.02)
        return no or self.hand.failed or ("it never ends" if self.hand.busy else "")


def measures(seed, folder, by_hand=False):
    """A new arm: it feels its base plate and then measures itself, each from its button on the page. Its numbers are kept in the folder. by_hand: somebody has put the probe on, for both."""
    bench = Bench(seed, folder, probe_on=by_hand)
    no, clock, hits = bench.asks("switch on") or bench.asks("set zeros fine"), bench.arm.clock, []
    if by_hand and not no:                                                              # it lies in its holder again
        bench = Bench(seed, folder, probe_on=True)
        no, clock = bench.asks("switch on"), bench.arm.clock
    began = bench.began = clock.now
    met = bench.arm.hit

    def looks():
        if (bench.hand.doing or "").startswith("touching the bench"):
            hits.extend(sorted(met))
        met.clear()
    clock.every(0.05, looks)
    says, kept = touched.Touched.says, []

    def keeps(self, felt):
        numbers, misses = says(self, felt)
        kept.append((np.array(felt), misses))
        return numbers, misses
    touched.Touched.says = keeps
    no = no or bench.asks("measure arm")
    touched.Touched.says = says
    seconds = clock.now - began
    no = no or bench.asks("take tool", tool="touch probe")                              # and it looks at its plate, which it felt before it knew itself
    besides = sorted({pair for pair in hits if not any(thing.startswith("ball ") for thing in pair) and not ("touch probe, tip" in pair and any(thing.startswith(("base plate", "holder, ")) for thing in pair))})
    return no, seconds, besides, *(kept[0] if kept else (None, None))


def works(seed, folder):
    """The arm goes to work with its numbers: it fetches the hotend from its holder, and goes along some layers of the bent pipe, at its foot, in its bend and at its level end. "" or why not; mm that its nozzle is beside its
    lines at most in each, once the plate and the nozzle's own place were found as nozzle() has it; and whether the numbers are gone once somebody asks for a joint's pin."""
    bench = Bench(seed, folder, tool="hotend")
    data, link, clock, rows = bench.data, bench.link, bench.arm.clock, []
    no = bench.asks("switch on") or bench.asks("take tool", tool="hotend")
    if no:
        return no, [], False
    with np.load(PIPE) as its_:
        angles, t, layer = np.column_stack([its_[f"J{j + 1}_deg"] for j in range(6)]), its_["t_s"], its_["layer"]
    room, tip, out = change.Room("hotend", True), printer.tool_pose(), []
    drawn = lambda q: engine.points(np.atleast_2d(q), engine.ARM.with_tool(tip))

    def looks():
        report = link.report
        if report["path"] == link.number and report["holds"]:
            face = data.xmat[bench.given.link].reshape(3, 3) @ FACE[:3, :3]
            rows.append((report["reached"], *(1000 * data.xpos[bench.given.link] + data.xmat[bench.given.link].reshape(3, 3) @ FACE[:3, 3] + face @ HOT), *face.ravel()))
    clock.every(0.01, looks)
    own, r, s = nozzle(bench.stiff, bench.x, bench.unknown, link.measured)[2][:3]
    for middle in (0.03, 0.5, 0.97):
        first = round(layer.max() * middle)
        some = np.flatnonzero((layer >= first) & (layer < first + LAYERS))
        way = engine.Path(t[some], angles[some])
        on, away = planner.off(way.angles[0], tip, 40.0).path().backwards(), planner.off(way.angles[-1], tip, 40.0).path()
        motion = engine.Motion(REST_DEG, tip, 0.6).joints(on.angles[0]).then(on).mark("begins")
        motion = motion.along(way.angles, 40.0, gentle=1000.0).mark("ends").then(away).joints(REST_DEG)
        path, off = motion.path().every(planner.PERIOD), 0.0
        verdict = planner.tried(path, room, stands=REST_DEG)
        if not verdict.ok:
            return f"the way to layer {first} is refused: {verdict.words}", out, False
        with tempfile.TemporaryDirectory() as where:
            limits.jobs.Job.kept(where, verdict.path, HOT, tool="hotend")
            runner = limits.jobs.Runner(link, where, lambda *_: None)
            rows.clear()
            tick = [runner]
            clock.every(0.005, lambda: tick and tick[0].tick())
            limits.until(bench.arm, lambda: runner.done, 300.0)
            tick.clear()
            if not runner.done:
                return f"the layers from {first} on: {runner.says}", out, False
        seen, line = np.array([r[1:] for r in rows if path.marks["begins"] <= r[0] < path.marks["ends"] - 5]), drawn(path.angles[path.marks["begins"]:path.marks["ends"]])
        at = (seen[:, :3] - seen[:, 3:].reshape(-1, 3, 3) @ own) @ r.T + s
        a, b = line[:-1], line[1:] - line[:-1]
        for some in np.array_split(at, max(len(at) // 200, 1)):                         # how far from the nearest stretch of its line
            along = np.clip(np.einsum("nki,ki->nk", some[:, None] - a, b) / np.maximum((b * b).sum(1), 1e-9), 0, 1)
            off = max(off, np.linalg.norm(a + along[..., None] * b - some[:, None], axis=2).min(1).max())
        out.append(off)
    had = link.measured.known
    bench.hand.do("stop")
    clock.run(2.0)
    no = bench.hand.do("ask for pin", joint="J5")
    clock.run(1.0)
    return no, out, had and not measured.Measured(Path(folder) / "measured.json").known


def not_measured(seed):
    """The same work of an arm that goes by the drawing."""
    with tempfile.TemporaryDirectory() as folder:
        no, beside, _ = works(seed, folder)
    return no or ", ".join(f"{off:.2f}" for off in beside)


def from_end_to_end(name, seed):
    """One arm: it measures itself, and goes to work with that. The lines about it."""
    said.clear()
    folder = KEEPS / name
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.json"):
        old.unlink()
    x, unknown = made(seed)
    model = arm_model.load_model()[0]
    crooked(model, x)
    *before, found = nozzle(model, x, unknown, measured.Measured())
    was = found[3]
    no, seconds, besides, felt, misses = measures(seed, folder)
    if "still in its holder" in no:
        print(f"      {name}: it comes too far beside its probe to take it: {no}. So somebody puts it on by hand", flush=True)
        no, seconds, besides, felt, misses = measures(seed, folder, True)
        how = "with the probe put on by hand, as it came too far beside that to take it itself, and putting it back"
    else:
        how = "with fetching the probe and putting it back"
    say(not no, f"{name}: the arm measures itself from its page's button, {seconds / 60:.0f} minutes {how}. " + (f"It says: {no}" if no else "The base plate that it felt before still fits as it takes the probe again"))
    if no:
        return list(said)
    say(not besides, f"{name}: nothing but the probe's ball touches anything" + (f": {besides}" if besides else ""))
    usual, most = math.sqrt(np.mean(misses[its.kept_out] ** 2)), np.abs(misses[its.kept_out]).max()
    say(usual < KEPT_OUT, f"{name}: the {int(its.kept_out.sum())} touches kept out of the fit miss by {usual:.3f} mm as a rule, {KEPT_OUT} allowed, and one by {most:.3f}")
    knows = measured.Measured(folder / "measured.json")                                 # as its computer does once it was off
    *after, found = nozzle(model, x, unknown, knows)
    allowed = WORST if name == "worst" else ALLOWED
    say(after[0] < allowed, f"{name}: the nozzle over the printing plate is {after[0]:.3f} mm off at most, {allowed} allowed; {before[0]:.2f} before. Leaning by 30 degrees, up to 150 mm over it: {after[1]:.3f}, {before[1]:.2f} before")
    (folder / "found.json").write_text(json.dumps({"seconds": seconds, "before": was.tolist(), "after": found[3].tolist(), "felt": felt.tolist(), "misses": misses.tolist(), "leaning": [before[1], after[1]]}), encoding="utf-8")
    no, beside, gone = works(seed, folder)
    say(not no, f"{name}: with its numbers it fetches the hotend from its holder and goes along {LAYERS} layers of the bent pipe at the foot, in the bend and at the end" +
        (f". It says: {no}" if no else f": its nozzle is {', '.join(f'{off:.3f}' for off in beside)} mm beside its lines at most, with what it lags behind on its way"))
    say(gone, f"{name}: once a joint's pin is asked for, the numbers are gone")
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words = sys.argv[1:]
    arm_model.meshes.parts()
    if not PIPE.exists() and words != ["sum"]:
        print("the bent pipe has no path yet, it is made first", flush=True)
        subprocess.run([sys.executable, str(REPO / "toolpath" / "pipe.py")], check=True)
    for program in build.PROGRAMS:
        build.pc(program)
    with side_by_side(12) as pool:
        rows = np.array([row for some in pool.map(by_sum, np.array_split(np.arange(ARMS), 48)) for row in some])
        usual, worst = np.median(rows[:, 1:], axis=0), np.percentile(rows[:, 1:], 95, axis=0)
        print(f"By sum, {ARMS} arms, the usual one and the worst in twenty. The nozzle over the printing plate: {usual[2]:.3f} and {worst[2]:.3f} mm off, {usual[0]:.2f} and {worst[0]:.2f} before; "
              f"leaning: {usual[3]:.3f} and {worst[3]:.3f}, {usual[1]:.2f} and {worst[1]:.2f} before. {(rows[:, 3] < ALLOWED).mean():.0%} of them stay under {ALLOWED} over the plate. The touches kept out miss by {usual[4]:.3f} and {worst[4]:.3f} as a rule", flush=True)
        if words == ["sum"]:
            return 0
        by = rows[np.argsort(rows[:, 3]), 0].astype(int)
        arms = {"usual": int(by[ARMS // 2]), "worst": int(by[round(ARMS * 0.95) - 1]), "drawn": None}
        a_rest_is_taken_up()
        good, line = said[-1]
        print(("pass  " if good else "FAIL  ") + line, flush=True)
        before = pool.submit(not_measured, arms["usual"]) if "usual" in (words or arms) else None
        for lines in pool.map(from_end_to_end, *zip(*((name, seed) for name, seed in arms.items() if name in (words or arms)))):
            for well, line in lines:
                good &= well
                print(("pass  " if well else "FAIL  ") + line, flush=True)
        if before:
            print(f"      the usual arm at the same work before it was measured: {before.result()} mm beside its lines")
    print("Verdict:", "pass" if good else "FAIL")
    return int(not good)


if __name__ == "__main__":
    traced.run(main)
