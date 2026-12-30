"""Which errors of the milled parts does measuring the arm once take away, with the touch probe that v2 has?

Run:  python docs/developments_plans/ADR-018-v3/measuring/measure_once.py [arms]        some minutes; reach_more.py beside it first. arms: how many are made for each row, 300 if left out

By sum, nothing measured. Arms are made whose links each have their two joint seats off against each other, by up to SHIFT mm each way across the seat and leaning by up to LEAN each way, with every other error of
docs/accuracy.md on top (arm/tolerance.py, arm/measuring.py: flat faces, EYOU's lengths, zeros by their pins, encoders, bearings, sag, warmth, the probe's own). Each touches what the bench has, one fit takes the links'
numbers, the zeros and the places of the things touched together, and then the arm goes to work with what it found. Each touch gives one number: how far the ball is off a face, along that face's normal.

What is read at the end, each arm's worst place:
- over the printing plate: the nozzle, once the plate has been touched and the nozzle's own place on the arm found by leaning five ways over one point (arm/measuring.py), and how far the tool leans against the plate
- at the two holders on the bench: the tool face, once the probe has touched that holder at four places, and how far it is turned or leans against it
"""
import math
import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / "out" / "software" / "v3"                  # what one script makes for the next; not kept in git
OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(REPO / n) for n in ("docs/developments_plans/ADR-013-v2/research", "sim/apps", "sim", "CAD", "CAD/probe", "arm", "moves", "Software")]
import fine_zero as fz  # noqa: E402
import kinematics  # noqa: E402
import measuring as ms  # noqa: E402
import printer  # noqa: E402
import probe_touches as pt  # noqa: E402
import tolerance  # noqa: E402
from reach_more import BALLS, POST_R, RB, posts  # noqa: E402

SHIFT, LEAN = 0.1, 1e-3                     # mm and rad (0.1 mm over 100): a link's two seats against each other, each way
BALL, BEFORE = fz.BALL, fz.BEFORE           # the probe's ball, and its middle before the tool face
REPEATS = fz.REPEATS                        # mm the probe repeats to
ENCODER = 10.0                              # arc seconds the output encoders run wrong (arm/measuring.py)
CALLIPER = ms.CALLIPER                      # mm
SIGMA = 0.02                                # mm a touch is trusted to in the fit, as in arm/measuring.py
S3 = math.sqrt(3)
ARM = 77                                    # numbers of the arm (measuring.Shape)
BASE, EDGE, BED, POST, STEEL = 77, 83, 87, 90, 106              # where the numbers of the things touched begin
ROUND = 118                                 # each post's radius
THINGS = 122
POSTS = [(x, y) for _, x, y in posts()]
# how far each may be off, each way: the base plate against J1's seat (fine_zero.py), its two sides, the printing plate, a post on the bench, a ball on its plate, a post's radius: it is bar as
# supplied
SPREAD = np.array([0.7, 0.7, 0.5, 6e-4, 6e-4, math.radians(0.9)] + [0.5, 3e-4] * 2 + [1.0, 5e-3, 5e-3] + [1.0, 1.0, 5e-3, 5e-3] * 4 + [1.0] * 12 + [0.08] * 4) / S3
WAVY = {"top": 0.1, "edge": 0.02, "bed": 0.15, "posts": 0.03, "balls": 0.002}        # mm a place may be off its face, each way (assumed)
HALF = 150.0
KINDS = ("top", "edge", "bed", "posts", "balls")

shape = ms.Shape()
drawn_sizes = shape.usual.copy()


def seats(shift=SHIFT, lean=LEAN):
    """The spreads of the arm's numbers with the two seats of every link so far off against each other."""
    usual = drawn_sizes.copy()
    for i in range(6):
        usual[8 * i:8 * i + 2], usual[8 * i + 2:8 * i + 4] = lean / S3, shift / S3
    return usual


class Ways:
    """Every way to touch: place, face, which thing, joints."""

    def __init__(self):
        rows = []
        plate = pt.touches(0.0)
        for r in plate:
            rows.append((0 if r[5] > 0.5 else 1, 0, *r[:6], *r[9:15]))
        for kind, name in ((2, "bed"), (3, "posts"), (4, "balls")):
            for r in np.load(OUT / f"ways-{name}.npy"):
                rows.append((kind, int(r[6]), *r[:6], *r[7:13]))
        self.v2 = []
        for touch in tomllib.loads((REPO / "arm" / "touches.toml").read_text(encoding="utf-8"))["touch"]:
            self.v2.append(len(rows))
            rows.append((0 if touch["face"][2] else 1, 0, *touch["place"], *touch["face"], *np.radians(touch["joints"])))
        rows = np.array(rows)
        keep = np.abs(rows[:, 12]) > 0.15
        keep[self.v2] = True
        old = np.cumsum(keep) - 1
        self.v2 = [int(old[k]) for k in self.v2]
        rows = rows[keep]
        self.kind, self.body, self.place, self.face, self.q = rows[:, 0].astype(int), rows[:, 1].astype(int), rows[:, 2:5], rows[:, 5:8], rows[:, 8:14]
        _, self.spot = np.unique(np.column_stack([self.kind, self.body, self.place.round(2)]), axis=0, return_inverse=True)
        self.spot = self.spot.ravel()
        self.wavy = np.array([WAVY[KINDS[k]] for k in self.kind])

    def __len__(self):
        return len(self.kind)


def turn(v):
    a = np.linalg.norm(v)
    return np.eye(3) if a < 1e-12 else kinematics.rotation(v / a, a)


class Plan:
    """The touches of one measuring: rows of Ways. known: the calliper is laid over the base plate's two sides and over two pairs of balls."""

    def __init__(self, ways, pick, known=False):
        self.w, self.pick, self.known = ways, np.array(pick), known
        for name in ("kind", "body", "place", "face", "q", "wavy"):
            setattr(self, name, getattr(ways, name)[self.pick])
        spots, self.spot = np.unique(ways.spot[self.pick], return_inverse=True)
        self.spot = self.spot.ravel()
        self.n = THINGS + len(spots)
        self.wave = np.array([self.wavy[self.spot == k][0] for k in range(len(spots))])
        self.sag = ms.sags(self.q, shape.tip(np.zeros(shape.N), self.q, 0.0, (0, 0, BEFORE)))
        x, base = np.zeros(ARM), shape.tip(np.zeros(ARM), self.q, self.sag, (0, 0, BEFORE))
        moves = []
        for i in range(ARM):
            step = x.copy()
            step[i] = 1e-4 * drawn_sizes[i]
            moves.append((shape.tip(step, self.q, self.sag, (0, 0, BEFORE)) - base) / step[i])
        self.moves = np.stack(moves, 2)

    def spread(self, usual):
        return np.concatenate([usual, SPREAD, self.wave / S3])

    def gap(self, X, q, grown=None, unknown=None, normals=False):
        """mm: how far the ball still is from what it touches, there; and the way it would go away from it."""
        tip = shape.tip(X[:ARM], q, self.sag, (0, 0, BEFORE), grown=grown, unknown=unknown)
        wave = X[THINGS:][self.spot]
        n, far = self.face.copy(), np.zeros(len(q))
        k = self.kind
        plate = k <= 1
        if plate.any():
            R, c = turn(X[BASE + 3:BASE + 6]), np.array([0, 0, 12.0])
            nn = self.face[plate] @ R.T
            p = (self.place[plate] - c) @ R.T + c + X[BASE:BASE + 3]
            side = np.where(self.face[plate][:, 1] > 0.5, 1, np.where(self.face[plate][:, 1] < -0.5, -1, 0))
            off = np.where(side > 0, X[EDGE] + X[EDGE + 1] * (self.place[plate][:, 0] - 75), np.where(side < 0, X[EDGE + 2] + X[EDGE + 3] * (self.place[plate][:, 0] - 75), 0.0))
            n[plate], far[plate] = nn, np.einsum("ni,ni->n", tip[plate] - p, nn) - off
        bed = k == 2
        if bed.any():
            R, c = turn(np.array([X[BED + 1], X[BED + 2], 0.0])), np.array([350.0, 0, 40.0])
            nn = self.face[bed] @ R.T
            p = (self.place[bed] - c) @ R.T + c + [0, 0, X[BED]]
            n[bed], far[bed] = nn, np.einsum("ni,ni->n", tip[bed] - p, nn)
        for b in range(4):
            m = (k == 3) & (self.body == b)
            if m.any():
                its = X[POST + 4 * b:POST + 4 * b + 4]
                u = np.array([its[2], its[3], 1.0])
                u /= np.linalg.norm(u)
                w = tip[m] - [POSTS[b][0] + its[0], POSTS[b][1] + its[1], 80.0]
                w = w - np.outer(w @ u, u)
                r = np.linalg.norm(w, axis=1)
                n[m], far[m] = w / r[:, None], r - POST_R - X[ROUND + b]
            m = (k == 4) & (self.body == b)
            if m.any():
                w = tip[m] - BALLS[b] - X[STEEL + 3 * b:STEEL + 3 * b + 3]
                r = np.linalg.norm(w, axis=1)
                n[m], far[m] = w / r[:, None], r - RB
        far = far - BALL - wave + X[76]
        return (far, n, tip) if normals else far

    def slope(self, X, q):
        """How each touch's miss changes with each number."""
        _, n, _ = self.gap(X, q, normals=True)
        out, rows = np.zeros((len(q), self.n)), np.arange(len(q))
        out[:, :ARM] = np.einsum("ni,nij->nj", n, self.moves)
        out[:, 76] = 1.0
        k = self.kind
        m = k <= 1
        out[np.ix_(m, range(BASE, BASE + 3))] = -n[m]
        out[np.ix_(m, range(BASE + 3, BASE + 6))] = np.cross(n[m], self.place[m] - [0, 0, 12.0] + self.face[m] * BALL)
        for sign, at in ((1, EDGE), (-1, EDGE + 2)):
            s = m & (self.face[:, 1] * sign > 0.5)
            out[s, at], out[s, at + 1] = -1.0, -(self.place[s][:, 0] - 75)
        m = k == 2
        out[m, BED] = -n[m, 2]
        out[np.ix_(m, [BED + 1, BED + 2])] = np.cross(n[m], self.place[m] - [350.0, 0, 40.0])[:, :2]
        for b in range(4):
            m = (k == 3) & (self.body == b)
            out[np.ix_(m, [POST + 4 * b, POST + 4 * b + 1])] = -n[m][:, :2]
            out[np.ix_(m, [POST + 4 * b + 2, POST + 4 * b + 3])] = -n[m][:, :2] * (self.place[m][:, 2:] - 80)
            out[m, ROUND + b] = -1.0
            m = (k == 4) & (self.body == b)
            out[np.ix_(m, range(STEEL + 3 * b, STEEL + 3 * b + 3))] = -n[m]
        out[rows, THINGS + self.spot] = -1.0
        return out

    def rulers(self, X):
        """The calliper's rows: how much longer each known distance is than drawn, and its slope."""
        rows, values = [], []
        if self.known and (self.kind == 1).any():
            r = np.zeros(self.n)
            r[EDGE], r[EDGE + 2] = 1.0, 1.0
            rows.append(r)
            values.append(X[EDGE] + X[EDGE + 2])
        for a, b in ((0, 1), (0, 2)):
            if self.known and {a, b} <= set(self.body[self.kind == 4]):
                pa, pb = np.array(BALLS[a]) + X[STEEL + 3 * a:STEEL + 3 * a + 3], np.array(BALLS[b]) + X[STEEL + 3 * b:STEEL + 3 * b + 3]
                way, r = (pa - pb) / np.linalg.norm(pa - pb), np.zeros(self.n)
                r[STEEL + 3 * a:STEEL + 3 * a + 3], r[STEEL + 3 * b:STEEL + 3 * b + 3] = way, -way
                rows.append(r)
                values.append(np.linalg.norm(pa - pb) - np.linalg.norm(np.array(BALLS[a]) - BALLS[b]))
        return np.array(rows).reshape(-1, self.n), np.array(values)

    def touched(self, X, unknown, rng, quiet=False, repeats=REPEATS):
        """The joints' angles as they are read, each place approached along its face's normal until the ball meets it."""
        q, grown = self.q.copy(), np.linspace(0, 1, len(self.q)) * (0 if quiet else 1)
        jac = None
        for _ in range(5):
            far, n, tip = self.gap(X, q, grown, unknown, normals=True)
            if jac is None:
                jac = np.stack([(shape.tip(X[:ARM], q + 1e-6 * np.eye(6)[i], self.sag, (0, 0, BEFORE)) - shape.tip(X[:ARM], q, self.sag, (0, 0, BEFORE))) / 1e-6 for i in range(6)], 2)
                back = np.linalg.pinv(jac)
            q = q - np.einsum("nij,nj->ni", back, n * far[:, None])
        if quiet:
            return q
        late = rng.uniform(-repeats, repeats, len(q)) - rng.uniform(0, ms.LATE, len(q))
        q = q + np.einsum("nij,nj->ni", back, n * late[:, None])
        return np.round(q / ms.COUNT) * ms.COUNT

    def fit(self, read, lengths, spread):
        X, w = np.zeros(self.n), 1 / SIGMA ** 2
        for _ in range(7):
            j, miss = self.slope(X, read), self.gap(X, read)
            rows, has = self.rulers(X)
            left = j.T @ j * w + np.diag(1 / spread ** 2) + rows.T @ rows * 3 / CALLIPER ** 2
            right = j.T @ miss * w + X / spread ** 2 + (rows.T @ (has - lengths) * 3 / CALLIPER ** 2 if len(rows) else 0)
            X = X - np.linalg.solve(left, right)
        return X

    def made(self, usual, rng, encoder=ENCODER):
        x, unknown = ms.made(shape_of(usual), rng, encoder)
        X = np.concatenate([x, SPREAD * S3 * rng.uniform(-1, 1, len(SPREAD)), self.wave * rng.uniform(-1, 1, len(self.wave))])
        return X, unknown

    def measure(self, X, unknown, rng, usual, quiet=False, repeats=REPEATS):
        read = self.touched(X, unknown, rng, quiet, repeats)
        lengths = self.rulers(X)[1]
        lengths = lengths + (0 if quiet else CALLIPER * rng.uniform(-1, 1, len(lengths)))
        return self.fit(read, lengths, self.spread(usual))


class shape_of:
    """What measuring.made() asks of a shape, with other spreads."""
    N = ms.Shape.N

    def __init__(self, usual):
        self.usual = usual


# ---- the work
UPRIGHT, LEANING = [(0.0, 0.0)], [(0.0, 0.0)] + [(30.0, w) for w in (0.0, 90.0, 180.0, 270.0)]
NOZZLE = printer.tool_pose()[:3, 3]
TIP = (0.0, 0.0, BEFORE + BALL)


class Work:
    """Where the arm works, and what is left there for an arm `true` that believes it is `found`."""

    def __init__(self):
        sets = {"plate": ms.print_poses(125.0, (0.2,), UPRIGHT), "leaning": ms.print_poses(100.0, (60.0, 150.0), LEANING, 3)}
        self.sets = {k: (q, goals, ms.sags(q, goals)) for k, (q, goals) in sets.items()}
        q, goals = ms.print_poses(0.0, (20.0,), LEANING, 1, 460.0)
        self.lean = q, goals, ms.sags(q, goals)
        self.holders = []
        arm = pt.t.ARM
        for name in ("hotend", "gripper"):
            face = pt.t.held(name)
            down = np.eye(4)
            down[:3, 3] = TIP
            probe = arm.with_tool(down)
            q0 = min((q for q in map(np.asarray, arm.ik(face)) if arm.working(q)), key=lambda q: np.abs(q).sum())
            qs = []
            for x, y in ((-60, -40), (60, -40), (-60, 25), (60, 25)):
                pose = face.copy()
                pose[:3, 3] = face[:3, 3] + face[:3, 0] * x + face[:3, 1] * -y - [0, 0, 8.0]
                ways = [q for q in map(np.asarray, probe.ik(pose)) if arm.working(q)]
                qs.append(min(ways, key=lambda q: np.abs(q - q0).sum()))
            qs, one = np.array(qs), q0[None]
            self.holders.append((name, qs, ms.sags(qs, shape.tip(np.zeros(ARM), qs, 0.0, TIP)), one, ms.sags(one, face[None, :3, 3])))

    @staticmethod
    def own_place(at_true, known, touched, tool, rng, unknown):
        """Where the tool's tip sits on the arm: found by leaning five ways over one point. Each touch good to 0.01 mm."""
        q, _, sag = touched
        there, turned = shape.tip(known, q, sag, tool, turned=True)
        off = shape.tip(at_true, q, sag, tool, unknown=unknown) - there + (rng.uniform(-.01, .01, there.shape) if rng else 0)
        rows = np.concatenate([turned, np.broadcast_to(np.eye(3), turned.shape)], axis=2).reshape(-1, 6)
        return np.linalg.lstsq(rows, off.reshape(-1), rcond=None)[0][:3]

    def left(self, true, unknown, found, rng, measured=True):
        """(mm over the plate, mm over it leaning, degrees against the plate; mm at a holder, degrees at a holder): each the worst place."""
        at_true = np.concatenate([true[:48], rng.uniform(-1, 1, 3) if rng else np.zeros(3), true[51:76], [0]])
        known = np.concatenate([found[:48], np.zeros(3), found[51:76], [0]])
        known[48:51] = self.own_place(at_true, known, self.lean, NOZZLE, rng, unknown)
        out, angle = [], 0.0
        for q, goals, sag in self.sets.values():
            a, ra = shape.tip(at_true, q, sag, NOZZLE, unknown=unknown, turned=True)
            b, rb = shape.tip(known, q, sag, NOZZLE, turned=True)
            r, s = rigid(goals + a - b, goals)
            out.append(np.linalg.norm((goals + a - b) @ r.T + s - goals, axis=1).max())
            angle = max(angle, lean_of(r @ ra, rb))
        probe, his = found[:ARM].copy(), true[:ARM].copy()
        if not measured:
            probe[48:51] = self.own_place(his, probe, self.lean, TIP, rng, unknown)
        far, turned = 0.0, 0.0
        for _, qs, sags, one, sag in self.holders:
            a, b = shape.tip(his, qs, sags, TIP, unknown=unknown), shape.tip(probe, qs, sags, TIP)
            r, s = rigid(b + (rng.uniform(-.015, .015, b.shape) if rng else 0), a)              # from what the arm believes to what is
            bare_true, bare = his.copy(), probe.copy()
            bare_true[48:51] = bare[48:51] = 0
            a, ra = shape.tip(bare_true, one, sag, (0, 0, 0), unknown=unknown, turned=True)
            b, rb = shape.tip(bare, one, sag, (0, 0, 0), turned=True)
            far, turned = max(far, float(np.linalg.norm(b @ r.T + s - a))), max(turned, lean_of(ra, r @ rb))
        return out[0], out[1], angle, far, turned


def rigid(a, b):
    """r, s so that r a + s lies on b best."""
    ma, mb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ma).T @ (b - mb))
    r = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return r, mb - r @ ma


def lean_of(a, b):
    e = np.einsum("nij,nkj->nik", a, b)
    v = np.stack([e[:, 2, 1] - e[:, 1, 2], e[:, 0, 2] - e[:, 2, 0], e[:, 1, 0] - e[:, 0, 1]], 1) / 2
    return float(np.degrees(np.linalg.norm(v, axis=1).max()))


def asks(work):
    """What the choice of the touches goes by: how the nozzle over the plate, and the tool face at the holders, move with each of the arm's numbers, less what touching the plate and the holder takes away anyway. mm; angles
    as mm over 100."""
    def by(f):
        base, cols = f(np.zeros(ARM)), []
        for i in range(ARM):
            step = np.zeros(ARM)
            step[i] = 1e-4 * drawn_sizes[i]
            cols.append((f(step) - base).reshape(-1) / step[i])
        return np.stack(cols, 1)
    turned = lambda p: np.vstack([np.hstack([np.eye(3), -np.cross(np.eye(3), v)]) for v in p])
    rows = []
    for q, goals, sag in work.sets.values():
        j = by(lambda x: shape.tip(x, q, sag, NOZZLE))
        rid = np.hstack([turned(goals - goals.mean(0)), j[:, 48:51]])
        rows.append((j - rid @ np.linalg.lstsq(rid, j, rcond=None)[0]) / math.sqrt(len(q)))
    for _, qs, sags, one, sag in work.holders:
        j = by(lambda x: shape.tip(x, qs, sags, TIP))
        at = shape.tip(np.zeros(ARM), qs, sags, TIP)
        face, r0 = shape.tip(np.zeros(ARM), one, sag, (0, 0, 0), turned=True)
        moved = np.linalg.lstsq(turned(at - face[0]), j, rcond=None)[0]
        def pose(x):
            y = x.copy()
            y[48:51] = 0
            p, r = shape.tip(y, one, sag, (0, 0, 0), turned=True)
            e = r[0] @ r0[0].T
            return np.array([*p[0], 100 * e[2, 1], 100 * e[0, 2], 100 * e[1, 0]])
        k = by(pose)
        k[:, 48:51] = 0
        rows.append(k - np.vstack([moved[:3], 100 * moved[3:]]))
    return np.vstack(rows)


def chosen(ways, kinds, count, usual, ask, known=False, begin=(), most=2500, seed=1):
    """`count` touches of these kinds, one after the other, each the one that leaves least at the tool."""
    pool = np.concatenate([(lambda k: k if len(k) <= most else np.sort(np.random.default_rng(seed).choice(k, most, replace=False)))(np.flatnonzero(ways.kind == KINDS.index(kind))) for kind in kinds])
    pool = np.unique(np.concatenate([pool, np.array(begin, int)])).astype(int)
    plan = Plan(ways, pool, known)
    a, spread = plan.slope(np.zeros(plan.n), plan.q), plan.spread(usual)
    p = np.diag(spread ** 2)
    rows, _ = plan.rulers(np.zeros(plan.n))
    for r in rows:
        v = p @ r
        p = p - np.outer(v, v) / (r @ v + CALLIPER ** 2 / 3)
    ap, pick, open_ = a @ p, [], np.ones(len(pool), bool)
    index = {int(k): i for i, k in enumerate(pool)}
    for step in range(count):
        if step < len(begin):
            k = index[int(begin[step])]
        else:
            var = np.einsum("ni,ni->n", ap, a) + SIGMA ** 2
            gain = ((ap[:, :ARM] @ ask.T) ** 2).sum(1) / var
            k = int(np.argmax(np.where(open_, gain, -1)))
        v = ap[k].copy()
        s = v @ a[k] + SIGMA ** 2
        p -= np.outer(v, v) / s
        ap -= np.outer(a @ v, v) / s
        pick.append(int(pool[k]))
        open_[k] = False
    return pick


HEAD = f"  {'':<58}{'over the plate, mm':>20}{'leaning, mm':>16}{'lean, degrees':>16}{'at a holder, mm':>18}{'turned, degrees':>18}"


def say(label, rows):
    rows = np.array(rows)
    m, w = np.median(rows, 0), np.percentile(rows, 95, 0)
    print(f"  {label:<58}" + "".join(f"{f'{m[k]:.{d}f}, {w[k]:.{d}f}':>{n}}" for k, (n, d) in enumerate(((20, 2), (16, 2), (16, 3), (18, 2), (18, 3)))), flush=True)
    return m, w


def tried(plan, work, usual, arms, measured=True, truth=None, seed=5, **how):
    rng, rows, encoder = np.random.default_rng(seed), [], how.pop("encoder", ENCODER)
    for _ in range(arms):
        X, unknown = plan.made(usual if truth is None else truth, rng, encoder)
        found = plan.measure(X, unknown, rng, usual, **how) if measured else np.zeros(plan.n)
        rows.append(work.left(X, unknown, found, rng, measured))
    return rows
