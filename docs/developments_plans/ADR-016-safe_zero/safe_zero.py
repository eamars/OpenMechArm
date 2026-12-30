"""What the arm can know of its pose before any joint moves, and which first move is safe: counted on the simulated arm, on its bench as drawn.

    python docs/developments_plans/ADR-016-safe_zero/safe_zero.py lights [poses] [more] [less] [front]
                            in how many poses the bench's cameras see the lights in the skin, and how well these tell J1. more = "shoulder, open side": with one light board more,
                            there; less = "light 1, shoulder": without that one; front = 105: the front camera with a lens that sees so many degrees across
    ... places [poses]      the same with one camera more, for places all round the bench, and with one light board more
    ... mark [poses]        in how many poses the wrist's camera sees a mark on the base, as it stands and with the wrist alone turned
    ... ways [poses] [low]  how often the way up and the turn of J1 are free, by how well J1 is known before it, and how much of the room that the arm goes through on it the cameras
                            see. low: only poses that begin within 60 mm of something
    ... outline [poses]     how far a drawing of the arm laid over the picture is off when J1 is believed wrong
    ... hard [poses]        the same way up from the hard starts: lying low and stretched out, with each tool on, stopped in the middle of a job
    ... over [moments]      the same way up from the print of the bent pipe, with what stands of it by then
    ... circle              the smallest circle that the arm folds to, with each tool, and what is left beside it as J1 turns all round
    ... upright [poses] [tool]      whether anything touches when upper arm and forearm stand upright and all other joints anywhere
    ... picture             draws the way, way.png
    ... push                with what force the arm presses on something in its way

A pose is drawn evenly from each joint's whole travel and kept when nothing touches, the printed skin included; the flange is bare where no tool is named. Nothing here changes a file of the design.
"""
from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / p) for p in ("arm", "CAD", "sim", "sim/apps", "Software")]

import bought  # noqa: E402
import tool_change  # noqa: E402
import trickler  # noqa: E402
from workers import side_by_side  # noqa: E402

ARM = tomllib.loads((REPO / "arm/arm.toml").read_text(encoding="utf-8"))
LIMITS = np.array([j["limit"] for j in ARM["joint"]], float)
SEATS = tomllib.loads((REPO / "CAD/skin/seats.toml").read_text(encoding="utf-8"))["seat"]
LINK = {"bench": 0, "J1": 1, "J2": 2, "J3": 3}
ALONG, ASIDE = (-29.25, -9.75, 9.75, 29.25), (-4.0, 4.0, -4.0, 4.0)     # the four lights of a board, mm from its middle: where the skin has its holes
OUT = 1.6 + 3.2 + 2.0                       # mm from the back of the board to the outside of the skin before it
CONE = np.cos(np.radians(50))               # as far aside a light still shows half through its hole of 6 mm: its window is some 4 wide and 3.6 behind the skin's outside
FAR = np.degrees(np.arctan(3 / 3.6))
SEEN = np.array([1, 1, 1, 0, 0, 0], np.uint8)       # the drawn shapes, not the pieces the simulator tries for touching

# Light boards that are not there: more on the shoulder's shell, the link that turns with J1 and with nothing else. Middle of the board, the way it runs, the way it looks, in the zero pose
MORE = {"shoulder, open side": ([-20, 0, 205], [1, 0, 0], [0, -1, 0]), "shoulder, top": ([0, 0, 0], [0, 1, 0], [0, 0, 1])}


class Bench:
    def __init__(self, more="", less="", tool=""):
        """more = one of MORE: that light board is counted as if it were there. less = one that is there, as seats.toml names it: as if it were not.
        tool = what is on the flange. The gripper brings the powder job's bench with it, the others stand on the print's."""
        self.tool = tool_change.TOOLS.index(tool or "nothing")
        self.m, self.d = trickler.scene("touched") if tool == "gripper" else tool_change.scene(skin="touched")
        m = self.m
        self.names = [m.geom(g).name for g in range(m.ngeom)]
        for g, name in enumerate(self.names):
            if name.startswith("filament path"):
                m.geom_rgba[g, 3], m.geom_matid[g], m.geom_contype[g], m.geom_conaffinity[g] = 0, -1, 0, 0
        self.link = np.zeros(m.nbody, int)          # which joint's turning moves a body last; the bench and what waits on it are 0
        for b in range(m.nbody):
            name = m.body(b).name
            over = b
            while m.body_parentid[over] and m.body(over).name != tool:
                over = m.body_parentid[over]
            self.link[b] = int(name[4]) if name.startswith("link") else 6 if name in ("lock ring, turning", "tool") or tool and m.body(over).name == tool else 0
        self.body = [0] + [m.body(f"link{k}").id for k in range(1, 7)]
        self.pose([0] * 6)
        at, look, link = [], [], []
        for s in SEATS:
            if s["of"] == "light" and s["name"] != less:
                x, z, o = (np.array(s[k], float) for k in ("x", "z", "origin"))
                y = np.cross(z, x)
                at += [o + a * x + b * y + OUT * z for a, b in zip(ALONG, ASIDE)]
                look += [z] * 4
                link += [LINK[s["on"]]] * 4
        if more:
            p, z, _ = self.board(*MORE[more])
            at, look, link = [*at, *p], [*look, *[z] * 4], [*link, *[1] * 4]
        self.light_link = np.array(link)
        B = [self.frame(k) for k in range(7)]       # into the links' own frames
        self.light = np.array([B[k][0].T @ (p - B[k][1]) for p, k in zip(at, link)])
        self.looks = np.array([B[k][0].T @ v for v, k in zip(look, link)])

    def board(self, o, x, z):
        """A light board more, in the zero pose: where its lights come out of the shell, the way they look, and the piece they sit in."""
        o, x, z = (np.array(v, float) for v in (o, x, z))
        y, at, g = np.cross(z, x), [], np.zeros(1, np.int32)
        for a, b in zip(ALONG, ASIDE):                      # from outside onto the shell: there is the light's hole
            p = o + a * x + b * y
            far = p + z * (400 - p @ z)
            at.append(far - z * mujoco.mj_ray(self.m, self.d, far / 1000, -z, SEEN, 1, -1, g) * 1000)
        return np.array(at), z, self.names[g[0]]

    def pose(self, deg):
        tool_change.place(self.m, self.d, list(deg), self.tool, 0.0 if self.tool else -tool_change.dims.MOUNT_TURN)
        mujoco.mj_comPos(self.m, self.d)
        mujoco.mj_camlight(self.m, self.d)

    def frame(self, k):
        b = self.body[k]
        return (self.d.xmat[b].reshape(3, 3).copy(), self.d.xpos[b] * 1000) if k else (np.eye(3), np.zeros(3))

    def lights(self):
        """Where the 32 lights stand and look now, mm."""
        F = [self.frame(k) for k in range(7)]
        return (np.array([F[k][0] @ p + F[k][1] for p, k in zip(self.light, self.light_link)]), np.array([F[k][0] @ v for v, k in zip(self.looks, self.light_link)]))

    def touches(self):
        """What touches what now, but for neighbours in the arm and what always lies together on the bench."""
        m, d = self.m, self.d
        mujoco.mj_collision(m, d)
        out = set()
        for c in d.contact[:d.ncon]:
            a, b = sorted((self.link[m.geom_bodyid[c.geom1]], self.link[m.geom_bodyid[c.geom2]]))
            if a != b and b - a > 1 or a == 0 and b >= 2:
                if c.dist < 0:
                    out.add((self.names[c.geom1], self.names[c.geom2]))
        return out

    def free(self, start, end, short=0.0):
        """Whether nothing drawn stands between two points, mm. The last `short` mm do not count: that is the camera's own lens and board."""
        v = np.asarray(end, float) - start
        far = np.linalg.norm(v)
        g = np.zeros(1, np.int32)
        hit = mujoco.mj_ray(self.m, self.d, np.asarray(start) / 1000, v / far, SEEN, 1, -1, g)
        return hit < 0 or hit * 1000 > far - short


class Eye:
    """A camera on the bench: where its lens stands and which way it looks. Its picture in pixels."""

    def __init__(self, at, axes, hfov, pixels, name=""):
        self.at, (self.right, self.up, self.ahead), self.pixels, self.name = np.asarray(at, float), axes, pixels, name
        self.f = pixels[0] / 2 / np.tan(np.radians(hfov) / 2)

    @classmethod
    def looking(cls, at, to, hfov=70.0, pixels=(1280, 800), name=""):
        z = np.asarray(to, float) - at
        z /= np.linalg.norm(z)
        x = np.cross(z, [0, 0, 1.0])
        x /= np.linalg.norm(x)
        return cls(at, (x, np.cross(x, z), z), hfov, pixels, name)

    def picture(self, points):
        v = np.asarray(points) - self.at
        z = v @ self.ahead
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.stack([self.f * (v @ self.right) / z, self.f * (v @ self.up) / z], -1), z

    def within(self, points):
        p, z = self.picture(points)
        return (z > 30) & (np.abs(p[..., 0]) < self.pixels[0] / 2 - 4) & (np.abs(p[..., 1]) < self.pixels[1] / 2 - 4)


def drawn_eyes(bench, front=None):
    """The cameras as the arm's data have them: the bench's two, and the wrist's as it stands now. front = degrees across that the front one sees with another lens."""
    out = {}
    for c in bought.cameras(bought.AS_DRAWN):
        k = bench.m.cam(c["name"]).id
        X = bench.d.cam_xmat[k].reshape(3, 3)
        out[c["name"]] = Eye(bench.d.cam_xpos[k] * 1000, (X[:, 0], X[:, 1], -X[:, 2]), float(np.degrees(2 * np.arctan(np.tan(np.radians(bench.m.cam_fovy[k]) / 2) * c["pixels"][0] / c["pixels"][1]))), c["pixels"], c["name"])
    if front:
        e = out["bench front"]
        out["bench front"] = Eye(e.at, (e.right, e.up, e.ahead), front, e.pixels, e.name)
    return out


def poses(bench, many, seed):
    """Poses in which nothing touches, evenly over the joints' travel."""
    rng, out, tried = np.random.default_rng(seed), [], 0
    while len(out) < many:
        q = rng.uniform(LIMITS[:, 0], LIMITS[:, 1])
        tried += 1
        bench.pose(q)
        if not bench.touches():
            out.append(q)
    return np.array(out), tried


def shown(bench, eyes):
    """[camera][light]: whether that camera sees that light now."""
    at, look = bench.lights()
    see = np.zeros((len(eyes), len(at)), bool)
    for i, e in enumerate(eyes):
        way = e.at - at
        way /= np.linalg.norm(way, axis=1)[:, None]
        for k in np.flatnonzero(e.within(at) & ((way * look).sum(1) > CONE)):
            see[i, k] = bench.free(at[k] + look[k], e.at, 35.0)
    return see


def turned(points, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.stack([points[..., 0] * c - points[..., 1] * s, points[..., 0] * s + points[..., 1] * c, points[..., 2] + 0 * c], -1)


def told(bench, q, eyes, see, doubt, wrong=6.0):
    """The angles of J1, from the whole travel, that fit the picture: the places of the lights seen, within `wrong` pixels, when shoulder and elbow are known only to `doubt` degrees."""
    if not see[:, bench.light_link >= 1].any():
        return None
    pic = [(e, np.flatnonzero(see[i] & (bench.light_link >= 1))) for i, e in enumerate(eyes)]
    at, _ = bench.lights()
    saw = [e.picture(at[k])[0] for e, k in pic]
    angles = np.arange(-155.0, 155.1, 1.0)
    steps = np.arange(-doubt, doubt + 1e-9, max(0.5, doubt / 6))
    best = np.full(len(angles), np.inf)
    for a in steps:
        for b in steps if see[:, bench.light_link == 3].any() else (0.0,):
            bench.pose([0, q[1] + a, q[2] + b, *q[3:]])
            p0, l0 = bench.lights()
            worst = np.zeros(len(angles))
            for (e, k), was in zip(pic, saw):
                if len(k):
                    p, l = (np.stack([turned(v[k], j) for j in angles]) for v in (p0, l0))
                    where, z = e.picture(p)
                    way = e.at - p
                    away = np.linalg.norm(where - was, axis=-1).max(1)
                    away[((z < 30) | ((way * l).sum(-1) < 0.3 * np.linalg.norm(way, axis=-1))).any(1)] = np.inf
                    worst = np.maximum(worst, away)
            best = np.minimum(best, worst)
    bench.pose(q)
    # between two angles tried, and two of shoulder and elbow, a light moves by some pixels more: the finest step's worth is allowed
    reach = 0.4 * np.radians(max(1.0, steps[1] - steps[0])) * max(np.hypot(*(at[k] - [0, 0, 191]).T[:2]).max() for _, k in pic if len(k))
    near = min(np.linalg.norm(at[k] - e.at, axis=1).min() for e, k in pic if len(k))
    return angles[best < wrong + reach * eyes[0].f / near]


def _lights(job):
    seed, many, more, less, front = job
    bench = Bench(more, less)
    Q, tried = poses(bench, many, seed)
    rows = []
    for q in Q:
        bench.pose(q)
        eyes = [e for n, e in drawn_eyes(bench, front).items() if n != "wrist"]
        see = shown(bench, eyes)
        fits = {doubt: told(bench, q, eyes, see, doubt) for doubt in (1.0, 8.0)}
        rows.append(dict(q=q, see=see, off={d: None if f is None or not len(f) else float(np.abs(f - q[0]).max()) for d, f in fits.items()}))
    return rows, tried


def spread(work, many, *more):
    with side_by_side(8) as pool:
        return list(pool.map(work, [(s, int(many) // 8, *more) for s in range(8)]))


def say(name, of):
    print(f"  {name:78} {100 * np.mean(of):5.1f} of 100")


def lights(many=1600, more="", less="", front=0):
    parts = spread(_lights, many, more, less, float(front))
    rows = [r for part, _ in parts for r in part]
    link = Bench(more, less).light_link
    print(f"{len(rows)} poses, of {sum(t for _, t in parts)} drawn")
    for i, cam in enumerate(("bench front", "bench mast")):
        say(f"{cam}: a light that turns with J1", [r["see"][i, link >= 1].any() for r in rows])
    both = [r["see"].any(0) for r in rows]
    for k, name in ((0, "base, which tells nothing of J1"), (1, "shoulder"), (2, "upper arm"), (3, "forearm")):
        say(f"either: a light of the {name}", [b[link == k].any() for b in both])
    say("either: a light that turns with J1", [b[link >= 1].any() for b in both])
    for doubt in (1.0, 8.0):
        say(f"J1 told to 10 degrees, shoulder and elbow known to {doubt:.0f}", [r["off"][doubt] is not None and r["off"][doubt] <= 10 for r in rows])
        say("  a light seen, but J1 is not told by it", [b[link >= 1].any() and (r["off"][doubt] is None or r["off"][doubt] > 10) for r, b in zip(rows, both)])
    print("by where J1 stands: told, of 100")
    for lo in range(-155, 155, 31):
        its = [r["off"][8.0] is not None and r["off"][8.0] <= 10 for r in rows if lo <= r["q"][0] < lo + 31]
        print(f"  {lo:5} to {lo + 31:4}: {100 * np.mean(its):5.1f}")


def _places(job):
    """For each pose: which of the places tried sees a light that turns with J1, and whether today's two do; the same for each light board more."""
    seed, many = job
    bench = Bench()
    Q, _ = poses(bench, many, seed)
    (x0, y0), (x1, y1) = bought.bench(REPO / "arm")
    edge = [(x, y) for x in np.linspace(x0 + 30, x1 - 30, 9) for y in (y0 + 30, y1 - 30)] + [(x, y) for x in (x0 + 30, x1 - 30) for y in np.linspace(y0 + 30, y1 - 30, 5)[1:-1]]
    places = [(np.array([x, y, z]), np.array([0, 0, 260.0])) for x, y in edge for z in (200.0, 500.0, 800.0)]
    bench.pose([0] * 6)
    extra = {}
    for name, its in MORE.items():
        extra[name] = bench.board(*its)
    rows = []
    turns = bench.light_link >= 1
    for q in Q:
        bench.pose(q)
        eyes = [e for n, e in drawn_eyes(bench).items() if n != "wrist"]
        today = shown(bench, eyes)[:, turns].any()
        third = [] if today else [bool(shown(bench, [Eye.looking(*p)])[:, turns].any()) for p in places]
        more = {}
        for name, (at, z, _) in extra.items():
            p, v = turned(at, q[0]), turned(z, q[0])
            more[name] = today or any(e.within(p[k:k + 1])[0] and (e.at - p[k]) @ v > CONE * np.linalg.norm(e.at - p[k]) and bench.free(p[k] + v, e.at, 35.0) for e in eyes for k in range(4))
        rows.append((bool(today), third, more))
    return rows, places, {n: v[2] for n, v in extra.items()}, Q


def places(many=1600):
    parts = spread(_places, many)
    rows = [r for p in parts for r in p[0]]
    print(f"{len(rows)} poses. A light that turns with J1 is seen")
    say("by today's two cameras", [r[0] for r in rows])
    out = []
    for i, (at, _) in enumerate(parts[0][1]):
        out.append((np.mean([r[0] or r[1][i] for r in rows]), at.round().astype(int).tolist()))
    for share, at in sorted(out, key=lambda v: -v[0])[:8]:
        say(f"  with a third camera at {at}, looking at the shoulder", share)
    say("  with a third camera, the middling place of those tried", np.median([o[0] for o in out]))
    for name in MORE:
        say(f"  with one more light board: {name} ({parts[0][2][name]})", [r[2][name] for r in rows])


def _mark(job):
    """The wrist's camera on what stands still at the base: the eight lights there, and spots on the base plate's corners."""
    seed, many = job
    bench = Bench()
    rng = np.random.default_rng(seed)
    Q, _ = poses(bench, many, seed)
    bench.pose([0] * 6)
    base = bench.light_link == 0
    plate = [g for g, n in enumerate(bench.names) if n == "base plate"][0]
    m = bench.m
    a = m.geom_dataid[plate]
    v = m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]] * 1000 @ np.eye(3)
    X = np.zeros(9)
    mujoco.mju_quat2Mat(X, m.geom_quat[plate])
    v = v @ X.reshape(3, 3).T + m.geom_pos[plate] * 1000
    lo, hi = v.min(0), v.max(0)
    spots = np.array([[x, y, hi[2]] for x in (lo[0] + 20, 0, hi[0] - 20) for y in (lo[1] + 20, 0, hi[1] - 20) if x or y])

    def sees():
        e = drawn_eyes(bench)["wrist"]
        at, look = bench.lights()
        way = e.at - at
        lit = e.within(at) & base & ((way * look).sum(1) > CONE * np.linalg.norm(way, axis=1))
        flat = e.within(spots) & ((e.at - spots)[:, 2] > 0.35 * np.linalg.norm(e.at - spots, axis=1))
        return any(bench.free(at[k] + look[k], e.at, 20.0) for k in np.flatnonzero(lit)), any(bench.free(spots[k] + [0, 0, 1], e.at, 20.0) for k in np.flatnonzero(flat))
    rows = []
    for q in Q:
        bench.pose(q)
        now, tries = sees(), 0
        ever = list(now)
        while not (ever[0] and ever[1]) and tries < 60:
            tries += 1
            bench.pose([*q[:3], *rng.uniform(LIMITS[3:, 0], LIMITS[3:, 1])])
            s = sees()
            if (s[0] and not ever[0] or s[1] and not ever[1]) and not bench.touches():
                ever = [ever[0] or s[0], ever[1] or s[1]]
        rows.append((*now, *ever))
    return rows


def mark(many=800):
    rows = np.array([r for p in spread(_mark, many) for r in p])
    print(f"{len(rows)} poses. The wrist's camera sees")
    for name, k in (("a light of the base, as it stands", 0), ("a spot on the base plate's top, as it stands", 1), ("a light of the base, with the wrist alone turned, 60 tries", 2), ("a spot on the base plate, with the wrist alone turned, 60 tries", 3)):
        say(name, rows[:, k])
    say("a light or a spot, as it stands", rows[:, 0] | rows[:, 1])


# ---------------------------------------------------------------- the first moves
FOLDED = (*tool_change.REST_DEG[1:],)               # as the arm rests: shoulder and elbow stand at their marks there
UPRIGHT = (-90.0, 0.0, 0.0, 0.0, 0.0)
ROOM = 20.0                                         # mm that a way has to keep from what stands on the bench. A degree beside at shoulder and elbow is 11 mm at the wrist
CELL = 5.0                                          # mm, of the map of what stands there
STEP = 4.0                                          # degrees between two looks along a way
MARK_J1 = tool_change.dims.MARKS["J1"][0]
TRAVEL = np.arange(-155.0, 155.1, 5.0)


def on_shape(m, g, rng, apart):
    """Points on one of the simulator's shapes, in its body's frame, mm, about `apart` from each other."""
    G, kind, s = mujoco.mjtGeom, m.geom_type[g], m.geom_size[g] * 1000
    if kind == G.mjGEOM_MESH:
        a = m.geom_dataid[g]
        v = m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]] * 1000
        tri = v[m.mesh_face[m.mesh_faceadr[a]:m.mesh_faceadr[a] + m.mesh_facenum[a]]]
        area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
        n = int(np.clip(3 * area.sum() / apart ** 2, 20, 60000))
        x = np.vstack([(tri[rng.choice(len(tri), n, p=area / area.sum())] * rng.dirichlet((1, 1, 1), n)[..., None]).sum(1), v])
    else:
        half = s if kind == G.mjGEOM_BOX else np.array([s[0]] * 3) if kind == G.mjGEOM_SPHERE else np.array([s[0], s[0], s[1] + (s[0] if kind == G.mjGEOM_CAPSULE else 0)])
        n = [int(np.ceil(2 * h / apart) + 1) for h in half]
        x = np.stack(np.meshgrid(*[np.linspace(-h, h, max(2, c)) for h, c in zip(half, n)], indexing="ij"), -1).reshape(-1, 3)
        x = x[(np.abs(np.abs(x) - half) < 1e-6).any(1)]
        if kind != G.mjGEOM_BOX:                    # a round thing: nothing outside its own radius
            r = np.hypot(x[:, 0], x[:, 1])
            x[:, :2] *= np.minimum(1, s[0] / np.maximum(r, 1e-9))[:, None]
    X = np.zeros(9)
    mujoco.mju_quat2Mat(X, m.geom_quat[g])
    return x @ X.reshape(3, 3).T + m.geom_pos[g] * 1000


class Ways:
    """The arm as points, what stands on the bench as a map of distances, and ways between two poses."""

    def __init__(self, bench):
        self.bench, m = bench, bench.m
        rng, still = np.random.default_rng(0), []
        moving = {k: [] for k in range(2, 7)}
        bench.pose([0] * 6)
        for g in range(m.ngeom):
            b = m.geom_bodyid[g]
            k = bench.link[b]
            if not m.geom_contype[g] or m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE:
                continue
            if k == 0:
                still.append(on_shape(m, g, rng, 6.0) @ bench.d.xmat[b].reshape(3, 3).T + bench.d.xpos[b] * 1000)
            elif k >= 2:
                R, o = bench.frame(k)
                x = on_shape(m, g, rng, 9.0) @ bench.d.xmat[b].reshape(3, 3).T + bench.d.xpos[b] * 1000
                if k == 2:                          # the upper arm's round end turns about its own middle, 4 to 10 mm over the base's screws at every angle: it is drawn so
                    x = x[np.hypot(x[:, 0], x[:, 2] - ARM["arm"]["shoulder_height"]) > 70]
                moving[k].append((x - o) @ R)
        self.points = {}
        for k, v in moving.items():                 # one point in each cell of 14 mm is enough
            v = np.vstack(v)
            self.points[k] = v[np.unique((v // 14).astype(int), axis=0, return_index=True)[1]]
        still = np.vstack(still)
        self.lo = np.array([-900.0, -900.0, -25.0])
        size = np.array([361, 361, 187])
        full = np.ones(size, bool)
        at = ((still - self.lo) / CELL).round().astype(int)
        at = at[((at >= 0) & (at < size)).all(1)]
        full[tuple(at.T)] = False
        full[:, :, :6] = False                      # the bench goes on downwards
        self.map = (distance_transform_edt(full) * CELL).astype(np.float32)
        self.size = size

    def arm(self, five):
        """All of the arm beyond the shoulder joint, with J1 at 0."""
        self.bench.pose([0, *five])
        F = {k: self.bench.frame(k) for k in self.points}
        return np.vstack([p @ F[k][0].T + F[k][1] for k, p in self.points.items()])

    def room(self, points, j1):
        """How near the arm comes to what stands on the bench, mm, for each angle of J1."""
        at = ((turned(points, np.atleast_1d(j1)[:, None]) - self.lo) / CELL).round().astype(np.int32)
        np.clip(at, 0, self.size - 1, out=at)
        return self.map[at[..., 0], at[..., 1], at[..., 2]].min(-1)

    def alone(self, five):
        """Whether the arm does not touch itself. What it touches on the bench is asked of the map."""
        self.bench.pose([0, *five])
        m, d = self.bench.m, self.bench.d
        mujoco.mj_collision(m, d)
        for c in d.contact[:d.ncon]:
            a, b = sorted((self.bench.link[m.geom_bodyid[c.geom1]], self.bench.link[m.geom_bodyid[c.geom2]]))
            if a >= 1 and b - a > 1 and c.dist < 0:
                return False
        return True


def legs(start, goal):
    """Simple ways from one pose of J2 to J6 to another: the poses at which each piece ends."""
    s, g = np.array(start, float), np.array(goal, float)
    up = -90.0
    mix = lambda two, three, rest: np.array([two, three, *rest])
    return {
        "all together": [g],
        "shoulder, elbow, wrist": [mix(g[0], s[1], s[2:]), mix(g[0], g[1], s[2:]), g],
        "elbow, shoulder, wrist": [mix(s[0], g[1], s[2:]), mix(g[0], g[1], s[2:]), g],
        "wrist, then the two": [mix(s[0], s[1], g[2:]), g],
        "the two, then the wrist": [mix(g[0], g[1], s[2:]), g],
        "shoulder upright, elbow, down": [mix(up, s[1], s[2:]), mix(up, g[1], s[2:]), mix(g[0], g[1], s[2:]), g],
        "shoulder upright, elbow straight, down": [mix(up, s[1], s[2:]), mix(up, 0, s[2:]), mix(up, 0, g[2:]), g],
    }


def along(start, ends):
    out, at = [np.array(start, float)], np.array(start, float)
    for e in ends:
        n = int(np.ceil(np.abs(e - at).max() / STEP))
        out += [at + (e - at) * k / n for k in range(1, n + 1)]
        at = e
    return out


THIRD = {"a third at the bench's rear corner, 800 high": ((-350, -383, 800), 70.0), "a third there with a lens of 105 degrees": ((-350, -383, 800), 105.0),
         "a third at the middle of the long side, 800 high, 105 degrees": ((10, 457, 800), 105.0), "a lens of 105 degrees on the front camera": ((983, 109, 200), 105.0)}       # tried for it
ONE = "shoulder upright, elbow straight, down"      # the one order that is tried by itself


def _ways(job):
    seed, many, low = job
    bench, rng = Bench(), np.random.default_rng(seed + 100)
    w = Ways(bench)
    if low:                                         # only poses in which the arm stands near something on the bench, or near the bench itself
        near, _ = poses(bench, 60 * many, seed)
        Q = [q for q in near if w.room(w.arm(q[1:]), q[0])[0] < 60][:many]
    else:
        Q, _ = poses(bench, many, seed)
    rows = []
    for q in Q:
        first = w.arm(q[1:])
        could = np.unique(np.concatenate([TRAVEL, [q[0]], q[0] + np.arange(-10, 10.1, 2.5)]))
        could = could[np.abs(could) <= 155]
        stands = w.room(first, could)
        could, stands = (v[(stands > 4) | (could == q[0])] for v in (could, stands))    # the arm stands where it stands: the angles at which it would be inside something are out
        keep = np.where(stands > ROOM + CELL, ROOM, np.maximum(stands - CELL, CELL))      # one that starts nearer to something may stay as near, but never touch
        off = np.abs(could - q[0])
        found, went = {}, {}
        for goal, end in (("folded", FOLDED), ("upright", UPRIGHT)):
            for name, ends in legs(q[1:], end).items():
                path = along(q[1:], ends)
                if not all(w.alone(p) for p in path[1:]):
                    continue
                arms = [w.arm(p) for p in path[1:]]
                near = np.min([w.room(a, could) for a in arms], 0)
                went[goal, name] = arms
                found[goal, name] = near >= keep, near, sum(np.abs(b - a).max() for a, b in zip([np.array(q[1:])] + ends, ends))
        row = dict(q=q, any=len(found))
        for goal in ("folded", "upright", "either"):
            its = {n: v for n, v in found.items() if goal in ("either", n[0])}
            for band in (0, 10, 45, 90, 400):
                row[goal, band] = [n for n, v in its.items() if v[0][off <= band].all()]
        # sure that J1 stands elsewhere: the way that is free there, taken here
        for wrong in (45, 90, 180):
            hits = []
            for side in (-1, 1):
                there = np.abs(could - (q[0] + side * wrong)) <= 10
                if there.any():
                    ok = [v for v in found.values() if v[0][there].all()]
                    if ok:
                        hits.append(not min(ok, key=lambda v: v[2])[1][could == q[0]][0] >= CELL)
            row["wrong", wrong] = hits
        # what the cameras see, before the first move, of the room that the arm is about to go through: up the way that is chosen with J1 known to 10 degrees, then J1 to its mark
        best = min(row["either", 10], key=lambda n: found[n][2], default=None)
        if best:
            pick = lambda a: a[rng.choice(len(a), min(len(a), 40), replace=False)]
            up = np.vstack([turned(pick(a), q[0]) for a in went[best][::3]])
            end = went[best][-1]
            round_ = np.vstack([turned(pick(end), j) for j in np.arange(min(q[0], MARK_J1), max(q[0], MARK_J1) + 6, 6)])
            bench.pose(q)
            eyes = [e for n, e in drawn_eyes(bench).items() if n != "wrist"] + [Eye.looking(np.array(a, float), np.array([0, 0, 300.0]), lens) for a, lens in THIRD.values()]
            here = cKDTree(turned(first, q[0]))
            for name, x in (("up", up), ("round", round_)):
                x = x[here.query(x)[0] > 40]        # not where the arm itself stands now
                x = x[rng.choice(len(x), min(len(x), 250), replace=False)] if len(x) else x
                row["seen", name] = np.array([[bool(e.within(p[None])[0]) and bench.free(p, e.at, 35.0) for p in x] for e in eyes]) if len(x) else None
        # the one order, held against the simulator's own shapes, each 2 degrees
        at, row["one"] = np.array(q[1:], float), ("folded", ONE) in row["either", 400]
        row["met"] = set()
        for e in legs(q[1:], FOLDED)[ONE]:
            for p in np.linspace(at, e, max(2, int(np.abs(e - at).max() / 2) + 1))[1:]:
                bench.pose([q[0], *p])
                row["met"] |= bench.touches()
            at = e
        # J1 as the arm was found: the short way to its mark, and the whole travel
        turn = np.linspace(q[0], MARK_J1, max(2, int(abs(MARK_J1 - q[0]) / 3)))
        own = keep[could == q[0]][0]
        row["J1 to its mark"] = w.room(first, turn).min() >= own
        row["J1 all round"] = w.room(first, np.arange(-155, 155.1, 3)).min() >= own
        row["today"] = {}
        for name, order in (("J1, J2, J3", (0, 1, 2)), ("J3, J2, J1", (2, 1, 0))):
            at, ok, goal = np.array(q, float), True, (MARK_J1, *FOLDED[:2])
            for k in order:
                n = max(1, int(abs(goal[k] - at[k]) / STEP))
                for a in np.linspace(at[k], goal[k], n + 1)[1:]:
                    at[k] = a
                    ok = ok and (k == 0 or w.alone(at[1:])) and w.room(w.arm(at[1:]), at[0]).min() >= min(own, CELL)
            row["today"][name] = ok
        rows.append(row)
    ends = {n: float(w.room(w.arm(e), np.arange(-155, 155.1, 2)).min()) for n, e in (("folded", FOLDED), ("upright", UPRIGHT))}
    wide = {n: float(np.hypot(*w.arm(e)[:, :2].T).max()) for n, e in (("folded", FOLDED), ("upright", UPRIGHT))}
    return rows, ends, wide


def ways(many=320, low=""):
    parts = spread(_ways, many, bool(low))
    rows = [r for p in parts for r in p[0]]
    print(f"{len(rows)} poses. J1 turned through its whole travel, the arm comes to what stands on the bench within, mm: {parts[0][1]}; and reaches out from J1's axis, mm: {parts[0][2]}")
    print("As the arm was found:")
    say("  J1 turns the short way to its mark and meets nothing", [r["J1 to its mark"] for r in rows])
    say("  J1 turns through its whole travel and meets nothing", [r["J1 all round"] for r in rows])
    for n in rows[0]["today"]:
        say(f"  each joint straight to its mark, in the order {n}, meets nothing", [r["today"][n] for r in rows])
    print("First the arm to a pose in which J1 may turn all round, by one of 14 simple ways that is free for every angle at which J1 could stand:")
    for goal in ("folded", "upright", "either"):
        for band, name in ((0, "J1 known"), (10, "to 10 degrees"), (45, "to 45 degrees"), (90, "to 90 degrees"), (400, "J1 not known at all")):
            say(f"  {goal}, {name}", [bool(r[goal, band]) for r in rows])
    print(f"One order for all: {ONE}, to the folded pose, which is where the arm rests")
    say("  free for every angle at which J1 could stand", [r["one"] for r in rows])
    say("  as the arm stands, by the simulator's own shapes, nothing touched", [not r["met"] for r in rows])
    met = [tuple(sorted({n.split(",")[0].split(" ")[0] for pair in r["met"] for n in pair})) for r in rows if r["met"]]
    print("   what touched:", {m: met.count(m) for m in sorted(set(met), key=met.count, reverse=True)[:6]})
    print("The way chosen for a J1 that is believed and wrong meets something:")
    for wrong in (45, 90, 180):
        say(f"  by {wrong} degrees", [h for r in rows for h in r["wrong", wrong]])
    print("Of the room the arm goes through on that way, before it moves:")
    for name, what in (("up", "the way up"), ("round", "J1's turn to its mark")):
        x = np.concatenate([r["seen", name] for r in rows if r.get(("seen", name)) is not None], 1)
        for title, of in (("the front camera", x[0]), ("the mast's", x[1]), ("either", x[0] | x[1]), ("both", x[0] & x[1])):
            say(f"  {what}: seen by {title}", of)
        for k, title in enumerate(THIRD):
            say(f"  {what}: with {title}", x[0] | x[1] | x[2 + k])
    count = {}
    for r in rows:
        for n in r["either", 400]:
            count[n] = count.get(n, 0) + 1
    print("Which ways are free with J1 not known, of 100 poses:", {", ".join(n): round(100 * c / len(rows)) for n, c in sorted(count.items(), key=lambda v: -v[1])})


def _outline(job):
    """How far a drawing of the arm stands beside the arm in the bench cameras' pictures when J1 is believed 10 or 20 degrees off: every 20th pixel that shows a part that turns with J1."""
    seed, many = job
    bench = Bench()
    Q, _ = poses(bench, many, seed)
    x, y = (v.ravel() for v in np.meshgrid(np.arange(-630, 631, 20), np.arange(-390, 391, 20)))
    rows = []
    for q in Q:
        bench.pose(q)
        best = (0, 0.0, 0.0)
        for name, e in drawn_eyes(bench).items():
            if name == "wrist":
                continue
            way = (x[:, None] * e.right + y[:, None] * e.up) / e.f + e.ahead
            way /= np.linalg.norm(way, axis=1)[:, None]
            what, far = np.full(len(x), -1, np.int32), np.zeros(len(x))
            mujoco.mj_multiRay(bench.m, bench.d, (e.at + 30 * e.ahead) / 1000, way.ravel(), SEEN, 1, -1, what, far, None, len(x), 5.0)
            hit = what >= 0
            hit[hit] = bench.link[bench.m.geom_bodyid[what[hit]]] >= 1
            if hit.sum() >= 5:
                p = e.at + 30 * e.ahead + way[hit] * far[hit][:, None] * 1000
                was = e.picture(p)[0]
                off = [min(np.percentile(np.linalg.norm(e.picture(turned(p, s * a))[0] - was, axis=1), 75) for s in (-1, 1)) for a in (10, 20)]
                best = max(best, (int(hit.sum()), *off), key=lambda v: v[1])
        rows.append(best)
    return rows


def outline(many=800):
    rows = np.array([r for p in spread(_outline, many) for r in p])
    print(f"{len(rows)} poses, the better of the bench's two cameras, its picture 1280 wide")
    say("  a part that turns with J1 is in sight", rows[:, 0] > 0)
    for k, a in ((1, 10), (2, 20)):
        print(f"  J1 believed {a} degrees off, a quarter of what is seen is off by more than, pixels: in the middling pose {np.median(rows[:, k]):.0f}, in 5 of 100 less than {np.percentile(rows[:, k], 5):.0f}, in 1 of 100 less than {np.percentile(rows[:, k], 1):.0f}")


def _upright(job):
    seed, many, tool = job
    bench, rng = Bench(tool=tool), np.random.default_rng(seed)
    rows = []
    for _ in range(many):
        q = rng.uniform(LIMITS[:, 0], LIMITS[:, 1])
        lean = rng.uniform(-10, 10, 2)              # what gravity may be beside the truth, and some more
        bench.pose([q[0], max(-109.0, -90 + lean[0]), lean[1], *q[3:]])
        met = bench.touches()
        v = np.array([bench.d.geom_xpos[g] for g in range(bench.m.ngeom) if bench.link[bench.m.geom_bodyid[g]] >= 2 and bench.m.geom_contype[g]]) * 1000
        rows.append((not met, np.hypot(v[:, 0], v[:, 1]).max(), v[:, 2].max(), tuple(sorted({n.split(",")[0] for pair in met for n in pair}))[:4]))
    return rows


def upright(many=4000, tool=""):
    """Upper arm and forearm upright to within 10 degrees, all other joints anywhere in their travel."""
    rows = [r for p in spread(_upright, many, tool) for r in p]
    print(f"{len(rows)} poses, upright to 10 degrees, J1, J4, J5 and J6 anywhere")
    say("  nothing touched", [r[0] for r in rows])
    met = [r[3] for r in rows if not r[0]]
    print("   what touched:", {m: met.count(m) for m in sorted(set(met), key=met.count, reverse=True)[:5]})
    print(f"  reaches from J1's axis, mm: middling {np.median([r[1] for r in rows]):.0f}, at most {max(r[1] for r in rows):.0f}; up to {max(r[2] for r in rows):.0f} over the bench")


def picture():
    """way.png beside this script: an arm as it may be found, and the four moves to its zeros."""
    from PIL import Image, ImageDraw, ImageFont
    bench = Bench()
    m, d = bench.m, bench.d
    q = [55.0, -34.0, -55.0, 60.0, 50.0, 20.0]
    stages = [("1  As it was found", q), ("2  Shoulder, then elbow, until both links feel upright", [q[0], -90, 0, *q[3:]]), ("3  The base to its mark", [MARK_J1, -90, 0, *q[3:]]),
              ("4  Down to the resting place, past the marks of shoulder and elbow", [MARK_J1, *FOLDED])]
    m.vis.global_.offwidth, m.vis.global_.offheight = 1600, 1000
    r = mujoco.Renderer(m, 1000, 1600)
    look, opt = mujoco.MjvCamera(), mujoco.MjvOption()
    look.lookat[:], look.distance, look.azimuth, look.elevation = (0.17, 0.0, 0.40), 1.55, 200, -12
    opt.geomgroup[:] = SEEN
    sheet = Image.new("RGB", (1600, 1080), "white")
    font = ImageFont.load_default(24)
    for k, (title, at) in enumerate(stages):
        bench.pose(at)
        print(title, "touches:", len(bench.touches()))
        mujoco.mj_forward(m, d)
        r.update_scene(d, look, opt)
        x, y = 800 * (k % 2), 540 * (k // 2)
        sheet.paste(Image.fromarray(r.render()).resize((800, 500)), (x, y + 40))
        ImageDraw.Draw(sheet).text((x + 12, y + 6), title, fill="black", font=font)
    sheet.save(Path(__file__).with_name("way.png"), optimize=True)


ORDERS = {"shoulder, then elbow": (0, 1), "elbow, then shoulder": (1, 0), "both together": None}


def _hard(job):
    """Up from the poses given, or from drawn ones: which simple order meets nothing, and whether J1 may then turn blind with the wrist as it was found."""
    seed, many, tool, start = job
    bench, rng = Bench(tool=tool), np.random.default_rng(seed)
    w = Ways(bench)
    Q = []
    while isinstance(start, str) and len(Q) < many:
        q = rng.uniform(LIMITS[:, 0], LIMITS[:, 1])
        if start == "flat":
            q[1:3] = rng.uniform(-25, 3), rng.uniform(-40, 40)
        bench.pose(q)
        if not bench.touches() and (start == "flat" or w.room(w.arm(q[1:]), q[0])[0] < 60):
            Q.append(q)
    rows = []
    for q in Q if isinstance(start, str) else start[seed::8]:
        q = np.array(q, float)
        bench.pose(q)
        held = bench.touches()                      # what it holds or stands on as it is found is not met anew
        up = np.array([-90.0, 0.0, *q[3:]])
        row = {}
        for name, order in ORDERS.items():
            ends = [up] if order is None else [np.array([-90.0, q[2], *q[3:]]) if order[0] == 0 else np.array([q[1], 0.0, *q[3:]]), up]
            at, met = q[1:].copy(), set()
            for e in ends:
                for p in np.linspace(at, e, max(2, int(np.abs(e - at).max() / 2) + 1))[1:]:
                    bench.pose([q[0], *p])
                    met |= bench.touches() - held
                at = e
            row[name] = sorted({" ".join(sorted({a.split(",")[0], b.split(",")[0]})) for a, b in met})
        turn = w.room(w.arm(up), np.arange(-155, 155.1, 3)).min()
        rows.append((row, float(turn), q.round().tolist()))
    return rows


def _jobs():
    """Where the arm stands through the jobs of the print's film and of the powder's, evenly in time, by the tool that it wears: from the paths in out/, where they are."""
    film = REPO / "out/software/film"
    out = {}
    for path in [*sorted((film / "print").glob("*/path.npz")), *sorted((film / "job").glob("*/path.npz"))]:
        r = np.load(path, allow_pickle=True)
        if not path.parent.name.startswith("4 the") and "J1_deg" in r.files:
            t = r["t_s"]
            for s in np.arange(0.25, t[-1], 1.0):
                i = int(np.abs(t - s).argmin())
                kind = "at a holder" if any(k in path.parent.name for k in ("take", "put")) else "at work"
                out.setdefault((tool_change.TOOLS[int(r["tool"][i])], kind), []).append([float(r[f"J{k}_deg"][i]) for k in range(1, 7)])
    pipe = REPO / "out/toolpath/pipe/path.npz"
    pipe = np.load(pipe) if pipe.exists() else None
    if pipe is not None:
        for i in np.linspace(0, len(pipe["t_s"]) - 1, 200).astype(int):
            out.setdefault(("hotend", "at work"), []).append([float(pipe[f"J{k}_deg"][i]) for k in range(1, 7)])
    return out


def hard(many=240):
    cases = [("nothing", "flat"), ("nothing", "low"), ("hotend", "low"), ("touch probe", "low"), ("gripper", "low")]
    cases = [(f"{tool} on the flange, " + ("lying low and stretched out" if how == "flat" else "within 60 mm of something"), tool, how) for tool, how in cases]
    cases += [(f"{tool} on the flange, {kind}, {len(q)} moments of the jobs", tool, q) for (tool, kind), q in _jobs().items()]
    for title, tool, how in cases:
        rows = [r for p in spread(_hard, many, tool if tool != "nothing" else "", how) for r in p]
        print(f"{title}: {len(rows)} poses")
        for name in ORDERS:
            say(f"  {name}, upright: nothing met", [not r[0][name] for r in rows])
        say("  one of the three", [any(not v for v in r[0].values()) for r in rows])
        say("  then J1 all round with the wrist as it was found: 20 mm clear of everything", [r[1] >= ROOM for r in rows])
        met = [v for r in rows for v in r[0]["shoulder, then elbow"]]
        print("   what the first order met:", {m: met.count(m) for m in sorted(set(met), key=met.count, reverse=True)[:4]}, "| the least room as J1 turns, mm:", round(min(r[1] for r in rows)))


def circle():
    """The smallest circle round J1's axis that the arm folds to, with each tool and with none, and what stands nearest to it as J1 turns all round."""
    all_round = np.arange(-155, 155.1, 3)
    for tool in tool_change.TOOLS:
        bench = Bench(tool="" if tool == "nothing" else tool)
        w = Ways(bench)
        wide = lambda five: float(np.hypot(*w.arm(five)[:, :2].T).max())
        best = min(((wide((two, three, 0, five, 0)), two, three, five) for two in range(-105, -64, 5) for three in range(-150, 151, 10) for five in range(-100, 101, 20)), key=lambda v: v[0] if w.alone((*v[1:3], 0, v[3], 0)) else 9999)
        for name, five in (("smallest", (best[1], best[2], 0, best[3], 0)), ("upright, wrist straight", UPRIGHT), ("folded at rest", FOLDED)):
            p = w.arm(five)
            print(f"{tool:12} {name:24} J2 {five[0]:5.0f}, J3 {five[1]:5.0f}, J5 {five[3]:4.0f}: circle of {wide(five):4.0f} mm, up to {p[:, 2].max():4.0f} high; as J1 turns, {w.room(p, all_round).min():4.0f} mm left; touches itself: {not w.alone(five)}")


def _over(job):
    """Up from a print: whether the hot tool runs into the plastic that stands by then. Its points are tried against each convex piece of the arm and its tool."""
    many, part, parts, plastic = job
    bench = Bench(tool="hotend")
    m = bench.m
    pipe = np.load(REPO / "out/toolpath/pipe/path.npz")
    solid = [g for g in range(m.ngeom) if m.geom_contype[g] and bench.link[m.geom_bodyid[g]] >= 6 and m.geom_type[g] in (mujoco.mjtGeom.mjGEOM_MESH, mujoco.mjtGeom.mjGEOM_BOX, mujoco.mjtGeom.mjGEOM_CYLINDER)]
    planes = {}
    for g in solid:                                 # each piece as the planes that bound it, in its own frame, mm
        size = m.geom_size[g] * 1000
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
            a = m.geom_dataid[g]
            v = m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]] * 1000
            t = v[m.mesh_face[m.mesh_faceadr[a]:m.mesh_faceadr[a] + m.mesh_facenum[a]]]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            t, n = t[np.linalg.norm(n, axis=1) > 1e-6], n[np.linalg.norm(n, axis=1) > 1e-6]
            n /= np.linalg.norm(n, axis=1)[:, None]
            out = np.sign(((t[:, 0] - v.mean(0)) * n).sum(1))
            planes[g] = n * out[:, None], (t[:, 0] * n).sum(1) * out
        elif m.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            planes[g] = np.vstack([np.eye(3), -np.eye(3)]), np.concatenate([size, size])
        else:
            a = np.arange(0, 360, 15)
            n = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), 0 * a], -1)
            planes[g] = np.vstack([n, [[0, 0, 1], [0, 0, -1]]]), np.concatenate([np.full(len(a), size[0]), [size[1], size[1]]])

    def deepest(five, j1, stands):
        """How deep the plastic is inside the arm, mm, and in which piece."""
        bench.pose([j1, *five])
        best = 0.0, ""
        for g in solid:
            c = bench.d.geom_xpos[g] * 1000
            x = stands.data[stands.query_ball_point(c, m.geom_rbound[g] * 1000)]
            if len(x):
                n, o = planes[g]
                deep = (o - ((x - c) @ bench.d.geom_xmat[g].reshape(3, 3)) @ n.T).min(1).max()
                if deep > best[0]:
                    best = float(deep), bench.names[g]
        return best
    rows = []
    for i in np.linspace(len(pipe["t_s"]) * 0.05, len(pipe["t_s"]) - 1, many).astype(int)[part::parts]:
        q = np.array([pipe[f"J{k}_deg"][i] for k in range(1, 7)], float)
        stands = cKDTree(np.vstack([x for since, x in plastic if since <= pipe["t_s"][i]]))
        at0, way = deepest(q[1:], q[0], stands)[0], {}
        for name, ends in (("shoulder, then elbow", [[-90, q[2]], [-90, 0]]), ("elbow, then shoulder", [[q[1], 0], [-90, 0]])):
            at, worst = q[1:].copy(), (0.0, "")
            for two in ends:
                e = np.array([*two, *at[2:]], float)
                n = max(2, int(np.abs(e - at).max() / 0.25) + 1)
                for k, p in enumerate(np.linspace(at, e, n)[1:]):
                    if k < 60 and k % 2 == 0 or k % 12 == 0:
                        worst = max(worst, deepest(p, q[0], stands))
                at = e
            way[name] = worst
        way["to see that the count sees: J1 swung by 25 to either side"] = max(deepest(q[1:], q[0] + x, stands) for x in np.arange(-25, 25.1, 0.5))
        rows.append((float(pipe["t_s"][i]), at0, way))
    return rows


def over(many=96):
    import meshes
    import solids
    bands = json.loads((REPO / "out/toolpath/pipe/bands.json").read_text(encoding="utf-8"))["bands"]
    rng, plastic = np.random.default_rng(0), []
    for b in bands:                                 # where the bent pipe stands, layer band by layer band, as points some 1.5 mm apart
        t = np.asarray(meshes.triangles(solids.step(REPO / "out/toolpath/pipe" / b["file"]), 0.3, 0.4), float).reshape(-1, 3, 3)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        n = int(area.sum() * 0.5)
        plastic.append(((b["from_s"] + b["to_s"]) / 2, (t[rng.choice(len(t), n, p=area / area.sum())] * rng.dirichlet((1, 1, 1), n)[..., None]).sum(1)))
    with side_by_side(8) as pool:
        rows = [r for part in pool.map(_over, [(int(many), k, 8, plastic) for k in range(8)]) for r in part]
    print(f"{len(rows)} moments of printing the bent pipe. In the print itself the plastic is up to {max(r[1] for r in rows):.1f} mm inside the nozzle's drawn shape, middling {np.median([r[1] for r in rows]):.1f}: that is not counted as met")
    for name in rows[0][2]:
        deep = np.array([r[2][name][0] - r[1] for r in rows])
        say(f"  {name}: the plastic no more than 0.5 mm further inside", deep <= 0.5)
        met = [r[2][name][1].split(",")[0] for r, x in zip(rows, deep) if x > 0.5]
        print(f"     deepest {deep.max():.1f} mm, middling {np.median(deep):.1f};", {m: met.count(m) for m in set(met)}, "from second", round(min([r[0] for r, x in zip(rows, deep) if x > 0.5], default=0)))


def push():
    """What a hand in the way gets: the knock as the arm comes, and what the joint presses with if nobody stops it, at the far end of what it turns. One joint at a time, the others on their brakes and stiff.
    A limit is told to the motor, before the gear, and is reckoned for a gear that passes `passes` of it (arm/buses.toml). One that loses nothing presses harder by that. Down, the weight presses as well."""
    import buses
    import dynamics
    m, d, _ = dynamics.loaded_model(False)
    text = buses.load()
    passes, spare = text["joint"]["passes"], text["push"]["spare"]
    HAND = 75000.0                                  # N/m, the back of a hand (ISO/TS 15066, as a paper quotes it)
    now = [22.0, 33.0, 27.0]                        # N·m, what each joint may do when the arm is switched on weak: arm.toml, the shoulder at its low limit
    most = {}
    print("pose, joint: inertia it turns, kg·m² | knock on a hand at 5 and at 20 degrees a second, N | weight it holds, N·m | its reach, mm | presses, N, lifting or across at the loss we assume and at none, then going down the same: "
          "with today's limits | with 5 N·m over what it holds")
    for name, five in (("folded", FOLDED), ("upright", UPRIGHT), ("stretched out", (0, 0, 0, 0, 0)), ("forearm level", (-90, 90, 0, 0, 0)), ("shoulder at its 0", (0, 120, 0, 50.2, 90))):
        d.qpos[:6] = np.radians([0, *five])
        d.qvel[:] = 0
        mujoco.mj_forward(m, d)
        turns = np.zeros((m.nv, m.nv))
        for i in range(m.nv):
            mujoco.mj_mulM(m, d, turns[i], np.eye(m.nv)[i])
        for i in range(3):
            axis, at = d.xaxis[i], d.xanchor[i]
            v = np.concatenate([d.geom_xpos[g][None] for g in range(m.ngeom) if m.geom_bodyid[g] > i + 1 or m.body(m.geom_bodyid[g]).name == f"link{i + 1}"]) - at
            reach = np.linalg.norm(v - np.outer(v @ axis, axis), axis=1).max()
            knock = [np.radians(w) * np.sqrt(HAND * turns[i, i]) for w in (5, 20)]
            holds = abs(d.qfrc_bias[i])
            columns = []
            for which, up, down in (("today", now[i], now[i]), ("up first", holds + spare, spare)):
                four = [max(0.0, up / loses - holds) / reach for loses in (1, passes)] + [(down / loses + holds) / reach for loses in (1, passes)]
                columns.append(" ".join(f"{n:4.0f}" for n in four))
                for k, n in enumerate(four):
                    if k < 2 or i and (which, name) != ("up first", "stretched out"):       # the base goes down nowhere, and up first the arm only rises from there
                        most.setdefault((which, k), []).append(n)
            print(f"  {name:17} J{i + 1}: {turns[i, i]:5.2f} | {knock[0]:4.0f} {knock[1]:5.0f} | {holds:5.1f} | {reach * 1000:4.0f} | {columns[0]} | {columns[1]}")
    for (which, k), all_ in most.items():
        print(f"  {which:9} {('lifting or across', 'going down')[k // 2]}, {(f'{1 - passes:.0%} lost', 'none lost')[k % 2]}: {min(all_):.0f} to {max(all_):.0f} N")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    does = {"lights": lights, "places": places, "mark": mark, "ways": ways, "push": push, "outline": outline, "upright": upright, "picture": picture, "hard": hard, "circle": circle, "over": over}
    if len(sys.argv) < 2 or sys.argv[1] not in does:
        print(__doc__)
        raise SystemExit(2)
    does[sys.argv[1]](*sys.argv[2:])
