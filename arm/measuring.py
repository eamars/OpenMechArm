"""How the finished arm is measured once, and what error is left: the sums of docs/accuracy.md.

Run:  python arm/measuring.py            (about a minute)   writes two pictures in out/

A steel ball on the arm touches steel balls on a plate. Both are metal, so the touch closes a circuit, and at that moment the
six joints' angles are read. The distance between the two centres is then known: the two radii. A few hundred such touches, taken from
many sides, leave only one arm that fits them all.

Many arms are "made" here with the errors of docs/accuracy.md (arm/tolerance.py), each measured that way on the computer, and then sent
to the poses a print uses. What the measuring does not know about is in the made arms too:
- each reading is one count of the output encoder coarse, and the touch is always noticed a little late, never early
- the output encoders run a little wrong round the turn, once and twice a turn. EYOU does not say how much: 10, 30 and 60 arc seconds are tried
- the encoders also run wrong five times a turn, and each output's bearing wanders twice a turn. The fit has no numbers for these two (sizes assumed)
- the arm sags in its bearings and metal, up to 30 % more or less than the sum of docs/accuracy.md says
- the two bars grow by 3 degrees of warmth while the measuring goes on

The fit starts from the drawn arm and knows how large each error may be (docs/accuracy.md). So it needs no choice of which lengths to fit: what the
touches do not show stays as drawn. Forty touches are kept out of the fit. How far those miss is the one figure the real arm can show too.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
for folder in ("CAD", "sim", "sim/apps", "arm"):
    sys.path.insert(0, str(REPO / folder))

import dynamics  # noqa: E402
import kinematics  # noqa: E402
import reach  # noqa: E402
import tolerance  # noqa: E402

ARC = math.radians(1 / 3600)
COUNT = 2.5 * ARC               # one count of an output encoder (docs/accuracy.md)
LATE = 0.005                    # mm: the arm creeps at 2 mm/s and its angles are read every 2 ms
RIPPLE, WANDER = 5 * ARC, 0.003 # what the fit does not know: the encoders five times a turn; mm over its seat that an output's bearing wanders twice a turn (assumed)
OUT = REPO / "out"
CHECKS = 40                     # touches kept out of the fit
RADII = 10.0                    # mm between the two centres when they touch: a Ø10 ball on the arm, Ø10 balls on the plate
STYLUS = (40.0, 0.0, 100.0)     # the arm's ball in the tool face's frame, mm: 100 out and 40 to the side, so that turning J6 moves it
MID = reach.PLATE_X             # the middle of the print plate
BALLS = {"one": [(MID, 0.0, 60.0)],
         "three": [(MID - 110, -100.0, 60.0), (MID - 110, 100.0, 60.0), (MID + 110, 0.0, 60.0)],
         "four": [(MID - 110, -100.0, 60.0), (MID - 110, 100.0, 60.0), (MID + 110, 0.0, 60.0), (MID, 0.0, 140.0)]}
CALLIPER, GAUGE = 0.03, 0.005   # mm: how well the distance between two balls is known
GROWS = 3.0 * 23.6e-6           # the bars, while measuring
ASK = tolerance.CLASSES[tolerance.ASKED]


class Shape:
    """The arm as numbers that can be a little off. For each joint, as in tolerance.made(): the axis leaning two ways, off its place two ways,
    what sits on its output leaning two ways, off along the axis, and the zero. Then the ball on the arm (3), the sag's share more or less (1), and the
    encoders' error once and twice a turn (4 a joint), and how much too near the balls are when the touch is noticed (1)."""
    N = 48 + 3 + 1 + 24 + 1

    def __init__(self):
        arm = kinematics.load()
        self.arm, self.home = arm, arm.home
        self.a = np.array(arm.axes, float)
        self.u = np.array([np.cross(a, [1, 0, 0] if abs(a[0]) < .9 else [0, 1, 0]) for a in self.a])
        self.u /= np.linalg.norm(self.u, axis=1)[:, None]
        self.v = np.cross(self.a, self.u)
        self.p = np.array(arm.points, float)
        size = []
        for name in arm.names:
            place, lean, after, along, zero = ASK(tolerance.SEATS[name])
            size += [lean, lean, place, place, after, after, math.hypot(along, tolerance.MAKER_ALONG[name]), zero]
        self.usual = np.array(size + [1.0] * 3 + [0.3] + [20 * ARC] * 24 + [0.01]) / math.sqrt(3)       # how large each may be, as a spread

    def tip(self, x, q, sag, ball=STYLUS, grown=None, turned=False, unknown=None):
        """Where the ball on the arm is, mm, for a row of joint angles as the encoders read them. grown: how far the bars have grown, 0 to 1.
        turned: also how the tool face is turned there. unknown: this made arm's phases of the errors that the fit has no numbers for."""
        n = len(q)
        rot, at = np.broadcast_to(np.eye(3), (n, 3, 3)), np.zeros((n, 3))
        wave = x[52:76].reshape(6, 4)
        for i in range(6):
            lean1, lean2, off1, off2, tilt1, tilt2, along, zero = x[8 * i:8 * i + 8]
            axis = np.broadcast_to(self.a[i] + lean1 * self.u[i] + lean2 * self.v[i], (n, 3))
            if unknown is not None:
                w = 2 * q[:, i] + unknown[i, 0]
                axis = axis + WANDER / tolerance.SEATS[self.arm.names[i]][0] * (np.outer(np.cos(w), self.u[i]) + np.outer(np.sin(w), self.v[i]))
            axis = axis / np.linalg.norm(axis, axis=1)[:, None]
            point = self.p[i] + off1 * self.u[i] + off2 * self.v[i]
            t = q[:, i] + zero + wave[i, 0] * np.sin(q[:, i]) + wave[i, 1] * np.cos(q[:, i]) + wave[i, 2] * np.sin(2 * q[:, i]) + wave[i, 3] * np.cos(2 * q[:, i])
            if unknown is not None:
                t = t + RIPPLE * np.sin(5 * q[:, i] + unknown[i, 1])
            k = np.zeros((n, 3, 3))
            k[:, 0, 1], k[:, 0, 2], k[:, 1, 2] = -axis[:, 2], axis[:, 1], -axis[:, 0]
            k = k - k.transpose(0, 2, 1)
            r = np.eye(3) + np.sin(t)[:, None, None] * k + (1 - np.cos(t))[:, None, None] * (k @ k)
            at = at + np.einsum("nij,nj->ni", rot, point - r @ point)
            rot = rot @ r
            lean = kinematics.rotation(self.u[i], tilt1) @ kinematics.rotation(self.v[i], tilt2)
            shift = np.broadcast_to(self.p[i] - lean @ self.p[i] + along * self.a[i], (n, 3))
            if grown is not None and i in (1, 2):
                shift = shift + np.outer(grown * GROWS * (300.0 if i == 1 else 232.0), [1.0, 0.0, 0.0])
            at = at + np.einsum("nij,nj->ni", rot, shift)
            rot = rot @ lean
        end = self.home[:3, 3] + self.home[:3, :3] @ (np.array(ball) + x[48:51])
        out = at + rot @ end + (1.0 + x[51]) * sag
        return (out, rot @ self.home[:3, :3]) if turned else out


def sags(rows, points):
    """The arm's sag through its bearings and metal, which no encoder sees, at a point it carries: mm."""
    import printer
    m, d = dynamics.weighed_model(world=printer.world_xml(), fitted=printer.TOOL)
    joints = dynamics.loaded_model()[2]
    items = [s for s in dynamics.springs(joints) if s[1] != "gear"]
    out = []
    for q, p in zip(rows, points):
        s = dynamics.sag(m, d, dynamics.placed(m, d, q, items), p / 1000.0)
        out.append(s["bearing"] + s["parts"])
    return np.array(out)


class Sag:
    """The same as sags(), for many rows at once: a motion has thousands. tool: what is on the arm, a name of arm/bought.toml, or None.

    sag(rows, points)       mm, for joint angles in radians and the point that the arm carries there"""

    def __init__(self, tool=None):
        m, d = dynamics.weighed_model(fitted=(*dynamics.arm_model.bought.AS_DRAWN, *((tool,) if tool else ())))
        dynamics.placed(m, d, np.zeros(m.nq), [])
        arm = kinematics.load()
        self.axes, self.on = arm.axes, arm.points / 1000
        self.weighs, self.middle = np.zeros(7), np.zeros((7, 3))                    # N of each link with all that sits on it, and where its middle is with the arm at 0
        for b in range(1, m.nbody):
            link = b
            while link > 6:
                link = m.body_parentid[link]
            if link:
                self.weighs[link] += 9.81 * m.body_mass[b]
                self.middle[link] += 9.81 * m.body_mass[b] * d.xipos[b]
        self.middle[1:] /= self.weighs[1:, None]
        self.springs = [(body, at, c) for _, kind, body, at, c in dynamics.springs(dynamics.loaded_model()[2]) if kind != "gear"]

    def __call__(self, rows, points):
        rows, points = np.asarray(rows, float), np.asarray(points, float) / 1000
        n = len(rows)
        rot, at = [np.broadcast_to(np.eye(3), (n, 3, 3))], [np.zeros((n, 3))]
        for j in range(6):
            x, y, z = self.axes[j]
            k, q = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]]), rows[:, j, None, None]
            r = np.eye(3) + np.sin(q) * k + (1 - np.cos(q)) * (k @ k)
            at.append(at[-1] + np.einsum("nij,nj->ni", rot[-1], self.on[j] - r @ self.on[j]))
            rot.append(rot[-1] @ r)
        middles = [rot[b] @ self.middle[b] + at[b] for b in range(7)]
        out = np.zeros((n, 3))
        for body, p, c in self.springs:
            p, load = rot[body] @ p + at[body], np.zeros((n, 6))
            for link in range(max(body, 1), 7):                                     # everything from this spring outward hangs on it
                w = np.array([0.0, 0.0, -self.weighs[link]])
                load[:, :3] += w
                load[:, 3:] += np.cross(middles[link] - p, w)
            gives = np.concatenate([np.einsum("nji,nj->ni", rot[body], load[:, s]) for s in (slice(0, 3), slice(3, 6))], 1) @ c.T
            shift, turn = (np.einsum("nij,nj->ni", rot[body], gives[:, s]) for s in (slice(0, 3), slice(3, 6)))
            out += shift + np.cross(turn, points - p)
        return 1000 * out


def clear_model():
    """The arm with the ball on its stick and nothing else on the tool; the touched balls stand on posts on a plate."""
    import model as arm_model
    import mujoco
    x, _, z = np.array(STYLUS) / 1000
    tool = (f'<geom name="stylus plate" type="cylinder" fromto="0 0 0.001 0 0 0.011" size="0.04"/>'
            f'<geom name="stylus" type="capsule" fromto="{x} 0 0.012 {x} 0 {z - .009}" size="0.0025"/>')
    world = '<geom name="ball plate" type="box" pos="0.32 0 0.006" size="0.15 0.125 0.005"/>'
    for i, (bx, by, bz) in enumerate(BALLS["four"]):
        world += f'<geom name="post {i}" type="capsule" fromto="{bx / 1000} {by / 1000} 0.014 {bx / 1000} {by / 1000} {(bz - 8) / 1000}" size="0.003"/>'
    m, d = arm_model.load_model(tool=tool, world=world)

    def free(q):
        d.qpos[:6] = q
        mujoco.mj_kinematics(m, d)
        mujoco.mj_collision(m, d)
        return all(c.dist >= 0.0 for c in d.contact[:d.ncon])
    return free


def touches(shape, balls, count, rng, free):
    """Joint angles for touching the balls from many sides with the stick leaning many ways, in the working posture and clear of everything. Returns (angles, which ball)."""
    end = np.eye(4)
    end[:3, 3] = STYLUS
    arm = shape.arm.with_tool(end)
    rows, which = [], []
    while len(rows) < count:
        k = len(rows) % len(balls)
        lean, way, high, side, roll = math.radians(rng.uniform(0, 50)), rng.uniform(0, 2 * math.pi), math.radians(rng.uniform(5, 90)), rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)
        z = np.array([math.sin(lean) * math.cos(way), math.sin(lean) * math.sin(way), -math.cos(lean)])
        n = np.array([math.cos(high) * math.cos(side), math.cos(high) * math.sin(side), math.sin(high)])
        if n @ z > 0.3:                 # the ball on the arm would touch with the side its stick is on
            continue
        x = np.cross(z, [0.0, 1.0, 0.0])
        x = kinematics.rotation(z, roll) @ (x / np.linalg.norm(x))
        answers = [q for q in arm.ik(kinematics.pose(x, z, np.array(balls[k]) + RADII * n)) if arm.working(q) and free(q)]
        if answers:
            rows.append(answers[rng.integers(len(answers))])
            which.append(k)
    return np.array(rows), np.array(which)


def print_poses(half, heights, leans, n=5, middle=MID):
    """Joint angles of the nozzle at n x n places over the plate, as the printing job takes them (sim/apps/printer.py)."""
    import printer
    from engine import answer
    arm = kinematics.load().with_tool(printer.tool_pose())
    top, rows, goals = printer.PLATE["top_z"], [], []
    for h in heights:
        for x in np.linspace(-half, half, n):
            for y in np.linspace(-half, half, n):
                for lean, way in leans:
                    at = [middle + x, y, top + h]
                    q = answer(printer.nozzle_pose(at, lean, way), printer.HOLDS, arm)
                    if q is not None:
                        rows.append(np.radians(q))
                        goals.append(at)
    return np.array(rows), np.array(goals)


def made(shape, rng, encoder):
    """One arm with its errors, in the numbers of Shape, and the phases of those the fit does not know. encoder: how far its encoders run wrong, arc seconds."""
    x = shape.usual * math.sqrt(3) * rng.uniform(-1, 1, shape.N)
    for i in range(6):
        for k, size in ((0, encoder), (2, encoder / 2)):
            phase = rng.uniform(0, 2 * math.pi)
            x[52 + 4 * i + k:54 + 4 * i + k] = size * ARC * math.cos(phase), size * ARC * math.sin(phase)
    return x, rng.uniform(0, 2 * math.pi, (6, 2))


class Plan:
    """A way of measuring: which balls, how many touches, how well one distance is known, and whether the encoders' waves are fitted too."""

    def __init__(self, shape, balls, count, rng, free, known=CALLIPER, waves=True):
        self.s, self.known = shape, known
        self.balls = np.array(BALLS[balls])
        self.used, count = count, count + CHECKS
        self.q, self.k = touches(shape, self.balls, count, rng, free)
        self.sag = sags(self.q, shape.tip(np.zeros(shape.N), self.q, 0.0))
        self.grown = np.linspace(0, 1, count)
        self.spread = np.concatenate([shape.usual, np.full(self.balls.size, 3.0)])
        self.sigma = 0.02 if waves else 0.03
        if not waves:
            self.spread[52:76] = 1e-12
        x = np.zeros(shape.N)
        base, moves = shape.tip(x, self.q, self.sag), []
        for i in range(shape.N):        # how the ball on the arm moves with each number: the same for every made arm, as their errors are small
            step = np.zeros(shape.N)
            step[i] = 1e-4 * shape.usual[i]
            moves.append((shape.tip(step, self.q, self.sag) - base) / step[i])
        self.moves = np.stack(moves, axis=2)
        self.weight = np.where(np.arange(count) < self.used, 1 / self.sigma ** 2, 0.0)
        if known and len(self.balls) > 1:
            self.weight = np.append(self.weight, 3 / known ** 2)

    def slope(self, x, read):
        """How each touch's miss changes with each number, at x: the way from ball to ball turns as the fit moves, so this is worked out anew each time."""
        n = len(self.q)
        balls = self.balls + x[Shape.N:].reshape(-1, 3)
        way = self.s.tip(x, read, self.sag) - balls[self.k]
        way /= np.linalg.norm(way, axis=1)[:, None]
        out = np.zeros((len(self.weight), len(self.spread)))
        out[:n, :Shape.N] = np.einsum("ni,nij->nj", way, self.moves)
        out[:n, 76] = 1.0
        for c in range(3):
            out[np.arange(n), Shape.N + 3 * self.k + c] = -way[:, c]
        if len(self.weight) > n:
            between = (balls[0] - balls[1]) / np.linalg.norm(balls[0] - balls[1])
            out[n, Shape.N:Shape.N + 3], out[n, Shape.N + 3:Shape.N + 6] = between, -between
        return out

    def miss(self, x, read=None, between=0.0):
        """How far each touch is from fitting: the distance of the two centres, less the two radii. Then the one known distance."""
        read = self.q if read is None else read
        balls = self.balls + x[Shape.N:].reshape(-1, 3)
        apart = np.linalg.norm(self.s.tip(x, read, self.sag) - balls[self.k], axis=1) - RADII + x[76]
        if self.known and len(balls) > 1:
            apart = np.append(apart, np.linalg.norm(balls[0] - balls[1]) - np.linalg.norm(self.balls[0] - self.balls[1]) - between)
        return apart

    def measure(self, true, unknown, rng):
        """Measures the arm `true`. Returns the numbers that fit best, how far the touches kept out of the fit miss, and how far the fit has the last ball from where it is."""
        balls = self.balls + rng.uniform(-1, 1, self.balls.shape)
        q = self.q.copy()
        for _ in range(6):              # the arm creeps along its way until the two balls touch: along the line between them
            tip = self.s.tip(true, q, self.sag, grown=self.grown, unknown=unknown)
            gap = tip - balls[self.k]
            far = np.linalg.norm(gap, axis=1)
            want = -(far - RADII)[:, None] * gap / far[:, None]
            jac = np.stack([(self.s.tip(true, q + 1e-6 * np.eye(6)[i], self.sag, grown=self.grown, unknown=unknown) - tip) / 1e-6 for i in range(6)], axis=2)
            q = q + np.einsum("nij,nj->ni", np.linalg.pinv(jac), want)
        jac_far = np.einsum("nij,ni->nj", jac, gap / far[:, None])
        late = -LATE * rng.uniform(0, 1, len(q))[:, None] * jac_far / (jac_far ** 2).sum(1)[:, None]
        read = np.round((q + late) / COUNT) * COUNT
        between = np.linalg.norm(balls[0] - balls[1]) - np.linalg.norm(self.balls[0] - self.balls[1]) + (self.known or 0) * rng.uniform(-1, 1) if len(balls) > 1 else 0.0
        x = np.zeros(len(self.spread))
        for _ in range(7):
            j = self.slope(x, read)
            x = x - np.linalg.solve(j.T * self.weight @ j + np.diag(1 / self.spread ** 2), j.T @ (self.weight * self.miss(x, read, between)) + x / self.spread ** 2)
        return x, self.miss(x, read, between)[self.used:len(q)], balls[-1] - (self.balls[-1] + x[-3:])


def left(shape, true, unknown, found, ball_off, poses, touched, nozzle, rng):
    """What the nozzle is still off by, at each pose, once the plate has been found: mm. Before that the nozzle's own place on the arm is found: it touches
    the last ball in the poses `touched`, each good to 0.01 mm. ball_off: how far the fit has that ball from where it is; None if nothing was
    measured: then the nozzle touches one point leaning five ways, and its place is what makes the five agree.
    poses, touched: (joint angles, places, sags)."""
    at_true = np.concatenate([true[:48], rng.uniform(-1, 1, 3), true[51:]])        # the nozzle is up to 1 mm from where it is drawn
    known = np.concatenate([found[:48], np.zeros(3), found[51:]])
    q, _, sag = touched
    there, turned = shape.tip(known, q, sag, nozzle, turned=True)
    off = shape.tip(at_true, q, sag, nozzle, unknown=unknown) - there + rng.uniform(-.01, .01, there.shape)
    if ball_off is None:
        rows = np.concatenate([turned, np.broadcast_to(np.eye(3), turned.shape)], axis=2).reshape(-1, 6)
        known[48:51] = np.linalg.lstsq(rows, off.reshape(-1), rcond=None)[0][:3]
    else:
        known[48:51] = np.einsum("nji,nj->ni", turned, off - ball_off).mean(axis=0)
    q, goals, sag = poses
    return tolerance.fitted(goals + shape.tip(at_true, q, sag, nozzle, unknown=unknown) - shape.tip(known, q, sag, nozzle), goals)


def figure(rows):
    """What is left over the whole plate, for the ways of measuring in rows: (label, usual, worst in twenty)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 3.4))
    for y, (label, usual, worst) in enumerate(reversed(rows)):
        ax.barh(y, usual, color="#2c6fbb", height=0.5, zorder=2)
        ax.plot([usual, worst], [y, y], color="#1b3f6b", lw=1.6, zorder=3)
        ax.plot([worst] * 2, [y - 0.14, y + 0.14], color="#1b3f6b", lw=1.6, zorder=3)
        ax.text(worst + 0.012, y, f"{usual:.2f} mm, at worst {worst:.2f}", va="center", fontsize=9.5, color="#333")
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_xlim(0, 1.3)
    ax.set_xlabel("the farthest the nozzle is off over the 250 mm plate, mm", fontsize=9.5)
    ax.set_title("What measuring the arm once leaves. Bar: the usual arm. Whisker: the worst arm in twenty", loc="left", fontsize=12, color="#333")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999")
    ax.tick_params(labelsize=9.5, colors="#444")
    fig.tight_layout()
    fig.savefig(OUT / "what-is-left.png", dpi=110)


def picture(shape, free):
    """The arm touching one of the three balls, from the side and close up, with the parts as they are in the CAD."""
    import model as arm_model
    import mujoco
    from PIL import Image
    x, _, z = np.array(STYLUS) / 1000
    steel, plate = 'rgba="0.85 0.3 0.15 1"', 'rgba="0.45 0.55 0.65 1"'
    tool = (f'<geom type="cylinder" fromto="0 0 0.001 0 0 0.011" size="0.04" {plate}/><geom type="capsule" fromto="0 0 0.011 {x} 0 0.03" size="0.004" {plate}/>'
            f'<geom type="capsule" fromto="{x} 0 0.03 {x} 0 {z}" size="0.0025" {plate}/><geom type="sphere" pos="{x} 0 {z}" size="0.005" {steel}/>')
    world = f'<geom type="box" pos="0.32 0 0.017" size="0.14 0.125 0.005" {plate}/>'
    for bx, by, bz in np.array(BALLS["three"]) / 1000:
        world += f'<geom type="cylinder" fromto="{bx} {by} 0.022 {bx} {by} {bz - .003}" size="0.004" {plate}/><geom type="sphere" pos="{bx} {by} {bz}" size="0.005" {steel}/>'
    m, d = arm_model.load_model(tool=tool, world=world)
    q, _ = touches(shape, BALLS["three"][2:], 12, np.random.default_rng(4), free)
    d.qpos[:6] = q[int(np.argmin(np.abs(q[:, 5]) + np.abs(q[:, 3])))]
    mujoco.mj_forward(m, d)
    shots = []
    with mujoco.Renderer(m, 760, 860) as draw:
        for at, far, round_, down in (((0.28, 0.0, 0.17), 1.05, 128, -18), ((0.37, 0.0, 0.085), 0.36, 150, -14)):
            cam = mujoco.MjvCamera()
            cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = at, far, round_, down
            draw.update_scene(d, cam)
            shots.append(draw.render())
    Image.fromarray(np.concatenate([shots[0], np.full((760, 12, 3), 255, np.uint8), shots[1]], axis=1)).save(OUT / "touching.png")


def main() -> int:
    import printer
    sys.stdout.reconfigure(encoding="utf-8")
    shape, free = Shape(), clear_model()
    nozzle = printer.tool_pose()[:3, 3]
    upright, leaning = [(0.0, 0.0)], [(0.0, 0.0)] + [(30.0, w) for w in (0.0, 90.0, 180.0, 270.0)]
    where = {"a 60 mm print": print_poses(30.0, (0.2, 48.0), upright), "the whole plate": print_poses(125.0, (0.2,), upright),
             "over it, leaning": print_poses(100.0, (60.0, 150.0), leaning, 3)}
    q, goals = where["over it, leaning"]
    round_ = q - np.radians([110.0, 0, 0, 0, 0, 0])
    where["a third of a turn aside"] = round_, shape.tip(np.zeros(shape.N), round_, 0.0, nozzle)
    where = {name: (q, goals, sags(q, goals)) for name, (q, goals) in where.items()}
    touched = {}
    for balls in BALLS.values():        # the nozzle on the last ball of each set, upright and leaning
        q, goals = print_poses(0.0, (balls[-1][2] - printer.PLATE["top_z"],), leaning, 1, balls[-1][0])
        touched[balls[-1]] = q, goals, sags(q, goals)

    def tried(plan, encoder, arms=60, seed=5):
        rng = np.random.default_rng(seed)
        rows, misses = {name: [] for name in where}, []
        for _ in range(arms):
            true, unknown = made(shape, rng, encoder)
            found, miss, ball_off = plan.measure(true, unknown, rng) if plan else (np.zeros(shape.N), np.zeros(1), None)
            ball = tuple(plan.balls[-1]) if plan else BALLS["four"][-1]
            misses.append(np.sqrt(np.mean(miss ** 2)))
            for name, poses in where.items():
                rows[name].append(left(shape, true, unknown, found, ball_off, poses, touched[ball], nozzle, rng).max())
        return {name: (np.median(v), np.percentile(v, 95)) for name, v in rows.items()}, (np.median(misses), np.percentile(misses, 95))

    def plan(balls="three", count=200, **more):
        return Plan(shape, balls, count, np.random.default_rng(2), free, **more)

    print("The farthest the nozzle is still off once the plate has been found, mm: the usual arm, and the worst in twenty. Encoders 10 arc seconds wrong unless said.")
    print("Last: how far the forty touches miss that were kept out of the fit\n")
    print(f"  {'':<52}" + "".join(f"{n:>24}" for n in where) + f"{'the check':>18}")

    def show(label, result):
        r, miss = result
        print(f"  {label:<52}" + "".join(f"{r[n][0]:17.3f}, {r[n][1]:.3f}" for n in where) + (f"{miss[0]:11.3f}, {miss[1]:.3f}" if miss[0] else ""), flush=True)
        return r

    chosen = plan()
    rows = [("not measured", show("not measured", tried(None, 10)))]
    best = show("three balls, 200 touches, a calliper", tried(chosen, 10))
    print()
    rows += [("one ball", show("one ball", tried(plan("one"), 10)))]
    show("four balls, one of them higher", tried(plan("four"), 10))
    rows += [("three balls,\nno distance known", show("three balls, no distance known", tried(plan(known=0), 10))), ("three balls, one distance\ntaken with a calliper", best)]
    show("three balls, the distance known to 0.005", tried(plan(known=GAUGE), 10))
    print()
    for count in (50, 100):
        show(f"{count} touches", tried(plan(count=count), 10))
    print()
    for encoder in (30, 60):
        show(f"encoders {encoder} arc seconds wrong", tried(chosen, encoder))
    for encoder in (30, 60):
        show(f"encoders {encoder}, and that not fitted", tried(plan(waves=False), encoder))
    print()
    for label, name, value in (("the touch noticed up to 0.05 mm late", "LATE", 0.05), ("encoders 20 arc seconds wrong five times a turn", "RIPPLE", 20 * ARC),
                               ("the bearings wander 0.01 mm over their seats", "WANDER", 0.01), ("the arm warms by 10 degrees meanwhile", "GROWS", 10 * 23.6e-6)):
        usual, globals()[name] = globals()[name], value
        show(label, tried(chosen, 10))
        globals()[name] = usual
    OUT.mkdir(exist_ok=True)
    figure([(label, *r["the whole plate"]) for label, r in rows])
    picture(shape, free)
    return 0


if __name__ == "__main__":
    sys.exit(main())
