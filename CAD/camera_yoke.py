"""How fast the two shoulder cameras shake on the camera yoke, and how hard a hand may push at one before the yoke moves in its place.

Run:  python CAD/camera_yoke.py          (a minute)

By finite elements, all in one piece: the shoulder bracket, held at the base joint's output; the yoke, which touches it only within 5 mm of its three screws;
its two posts; the printed heads; and each camera as a weight on the four bosses it is screwed to. A shaking camera sees a shaking picture, so it has to
stand well above the arm's own slowest shaking (CAD/carriers/try_carriers.py has the rule).

A push is reckoned at the height of the camera, in the worst direction: how much of it the friction and the pull of the three screws can take between them. Past
that the yoke still hangs there, but the cameras have to be measured again.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "carriers"), str(HERE / "trials"), str(REPO / "arm")]
import numpy as np  # noqa: E402
import outside  # noqa: E402  (first: it stands in for Fusion)
import scipy.sparse as sp  # noqa: E402
import scipy.sparse.linalg as sla  # noqa: E402
from pypardiso import PyPardisoSolver  # noqa: E402
from scipy.optimize import linprog  # noqa: E402
import bought  # noqa: E402
import carriers_fusion as cf  # noqa: E402
import dims  # noqa: E402
import fea  # noqa: E402
import mounts  # noqa: E402
import solids  # noqa: E402
import try_carriers as carriers  # noqa: E402

YOKE, HEAD = "camera yoke", "camera head"
POST = 20.0             # Ø of its posts
TOUCH = 5.0             # mm round a screw's axis within which the two parts press on each other
NM, NUT, RUBS = 1.2, 0.2, 0.15              # N·m on each M3 (arm/order.toml); share of torque x diameter that becomes pull; friction of the dry faces, as in CAD/loads.py
PUSH = 30.0             # N at a camera that must not move anything: a hand that brushes past, a cable that catches (assumed)
STRONG = 2.0            # times stronger than needed, as all of our metal
WEIGHS = {"metal": 2.70e-9, "print": carriers.SOLID * 1e-9}           # t/mm³: with N and mm, seconds come out


def places():
    """name of a camera -> (the top of its post, its head's directions, the camera's directions, the four holes, its middle)."""
    out, frames = {}, bought.all_frames()
    for whose in carriers.HEADS[HEAD]:
        (at, axes), (o, r) = frames[f"camera head, {whose}"], frames[f"camera, {whose}"]
        holes = [o + r @ [x, y, -cf.CAMERA_BOARD] for x in (-cf.CAMERA_HOLES, cf.CAMERA_HOLES) for y in (-cf.CAMERA_HOLES, cf.CAMERA_HOLES)]
        out[whose] = np.array(at, float), axes, r, holes, np.mean(holes, axis=0) + carriers.CAMERA["middle"] * r[:, 2]
    return out


def holds():
    """The three screws: (where each stands on the bracket's face, the way it goes in)."""
    return [(np.array(p, float), np.array(m[5], float)) for m in mounts.MOUNTS if YOKE in m[1] for p in m[6]]


def body(cameras):
    """All of it as one mesh: nodes, tetrahedra, and what each of these is: bracket, yoke, post or print."""
    folder = REPO / "out" / "yoke-check"
    folder.mkdir(parents=True, exist_ok=True)
    parts, long = solids.parts(), dims.PROBE_POST_LONG
    yoke = parts[YOKE]
    for face in {tuple(np.round(into * (p @ abs(into)) , 3)) for p, into in holds()}:              # a thin gap wherever a face of the yoke lies on the bracket, but near a screw
        n = np.array(face) / np.linalg.norm(face)
        near = [(p, into) for p, into in holds() if np.allclose(into * (p @ abs(into)), face, atol=1e-2)]
        p, into = near[0]
        side = np.linalg.qr(np.column_stack([into, np.eye(3)]))[0][:, :3]
        gap = solids.block(p - 0.05 * into, side, np.array([0.1, 60.0, 60.0]) if len(near) == 1 else np.array([0.1, 130.0, 130.0]))
        for q, _ in near:
            gap = solids.cut(gap, solids.cylinder(q - into, q + into, 2 * TOUCH))
        yoke = solids.cut(yoke, gap)
    shapes = {"bracket": parts["shoulder bracket"], "yoke": yoke}
    head = solids.step(HERE / "carriers" / "camera-head.step")
    for i, (at, axes, *_) in enumerate(cameras.values()):
        shapes[f"post {i}"] = solids.cylinder(at - [0, 0, long], at, POST)
        shapes[f"print {i}"] = solids.placed(head, np.column_stack([axes, at]))
    files = []
    for name, shape in shapes.items():
        files.append(folder / f"{name}.step")
        outside.write(shape, files[-1])
    x, tets = fea.mesh(files, 6.0, finest=4)
    middle = x[tets[:, :4]].mean(1)
    kind = np.full(len(tets), "bracket", object)
    probe = solids.Probe(yoke)
    kind[[k for k, p in enumerate(middle) if abs(p[2] - 138.0) < 9.0 and probe.metal(p)]] = "yoke"
    for at, *_ in cameras.values():
        near = np.hypot(*(middle - at)[:, :2].T) < 60
        kind[near & (middle[:, 2] > at[2])] = "print"
        kind[(np.hypot(*(middle - at)[:, :2].T) < POST / 2 + .01) & (middle[:, 2] < at[2]) & (middle[:, 2] > at[2] - long)] = "post"
    return x, tets, kind.astype(str)


def weights(x, tets, w, kind):
    """Each node's share of the mass, t, by element: as its shape function squared."""
    share = np.zeros((len(tets), 10))
    for g, (r, s, t) in enumerate(fea.GAUSS):
        u = 1 - r - s - t
        n = np.array([u * (2 * u - 1), r * (2 * r - 1), s * (2 * s - 1), t * (2 * t - 1), 4 * u * r, 4 * r * s, 4 * u * s, 4 * u * t, 4 * s * t, 4 * r * t])
        share += w[:, g, None] * n ** 2
    mass = w.sum(1) * np.where(kind == "print", WEIGHS["print"], WEIGHS["metal"])
    out = np.zeros(len(x))
    np.add.at(out, tets, share / share.sum(1, keepdims=True) * mass[:, None])
    return out


def reckon(soft=1.0):
    """The yoke with its cameras: how often a second each of the slowest ways of shaking comes, which camera moves most in it, MPa in the yoke for each N at a camera, the grams."""
    cameras = places()
    x, tets, kind = body(cameras)
    share = np.where(kind == "print", carriers.ABS_E / soft / fea.E, 1.0)
    k, b, w, d = fea.stiffness(x, tets, share)
    held = fea.on_face(x, *(lambda j: (j["face"], j["axis"], 0, j["spec"]["seat_d"]))(fea.joints()["J1"]))
    tied, middles = [], [c[4] for c in cameras.values()]
    for at, axes, r, holes, middle in cameras.values():
        tied.append(np.unique(np.concatenate([fea.on_face(x, h, r[:, 2], cf.TAP_CAMERA, 5.4, tol=0.1) for h in holes])))
    if len(held) < 20 or min(map(len, tied)) < 20:
        raise RuntimeError(f"faces not found: {len(held)}, {[len(t) for t in tied]} nodes")
    lost = np.zeros(3 * len(x), bool)
    for nodes in (held, *tied):
        lost[(3 * nodes[:, None] + np.arange(3)).ravel()] = True
    free = np.where(~lost)[0]
    n = len(free)
    cols = [sp.csr_matrix((np.ones(n), (free, np.arange(n))), shape=(3 * len(x), n))]
    for nodes, middle in zip(tied, middles):
        dof = (3 * nodes[:, None] + np.arange(3)).ravel()
        cols.append(sp.csr_matrix((np.ones(len(dof)), (dof, np.arange(len(dof)))), shape=(3 * len(x), len(dof))) @ sp.csr_matrix(fea.rigid(x[nodes], middle)))
    t = sp.hstack(cols).tocsr()
    kr = (t.T @ k @ t).tocsr()
    kr = (kr + kr.T) * 0.5
    masses = weights(x, tets, w, kind)
    mr = (t.T @ sp.diags(np.repeat(masses, 3)) @ t).tolil()
    for i, (_, _, r, _, _) in enumerate(cameras.values()):
        mr[n + 6 * i:n + 6 * i + 6, n + 6 * i:n + 6 * i + 6] += carriers.plate(carriers.CAMERA, r)
    mr = mr.tocsr()
    solver, up = PyPardisoSolver(mtype=2), sp.triu(kr, format="csr")
    solver.factorize(up)
    back = sla.LinearOperator(kr.shape, matvec=lambda f: solver.solve(up, np.asarray(f).reshape(-1, 1)).ravel(), dtype=float)
    square, ways = sla.eigsh(kr, k=4, M=mr, sigma=0, OPinv=back, which="LM")
    order = np.argsort(square)
    moves = [int(np.argmax([np.linalg.norm(ways[n + 6 * i:n + 6 * i + 3, j]) for i in range(len(cameras))])) for j in order]
    f = np.zeros((n + 6 * len(cameras), 3 * len(cameras)))
    for i in range(len(cameras)):
        f[range(n + 6 * i, n + 6 * i + 3), range(3 * i, 3 * i + 3)] = 1.0
    u = t @ solver.solve(up, f)
    solver.free_memory(everything=True)
    # what 1 N at a camera asks of the yoke's metal
    yoke = np.where(kind == "yoke")[0]
    e = b[yoke]
    moved = np.stack([u[(3 * tets[yoke][:, :, None] + np.arange(3)).reshape(len(yoke), 30), c] for c in range(f.shape[1])], -1)
    stress = np.einsum("jk,egkl,elc->egjc", d, e, moved, optimize=True)
    vm = np.sqrt(0.5 * ((stress[:, :, 0] - stress[:, :, 1]) ** 2 + (stress[:, :, 1] - stress[:, :, 2]) ** 2 + (stress[:, :, 2] - stress[:, :, 0]) ** 2) + 3 * (stress[:, :, 3:] ** 2).sum(2)).max(1)
    spots = x[tets[yoke][:, :4]].mean(1)
    away = np.min([np.linalg.norm(spots - p, axis=1) for p, _ in holds()], axis=0) > TOUCH + 4               # not where the glued-together faces make false peaks
    return dict(shakes=np.sqrt(square[order]) / 2 / math.pi, moves=[list(cameras)[m] for m in moves], cameras=list(cameras), nodes=len(x),
                stress={name: vm[away][:, 3 * i:3 * i + 3].max(0) for i, name in enumerate(cameras)},
                grams={what: 1e6 * float((w.sum(1) * np.where(kind == "print", WEIGHS["print"], WEIGHS["metal"]))[kind == what].sum()) for what in ("yoke", "post", "print")})


def stands(camera, ways=72):
    """N at this camera, in the worst direction, that the three places can still take between them. Each presses with its screw's pull; what it takes across, in turning and in tilting
    lessens what it can take of the others. Where one begins to slip the others take over, so this is where the yoke moves, not where it first gives by some thousandths."""
    pull = 1000 * NM / NUT / 3.0
    r0, r1 = dims.YOKE_SLOT / 2, TOUCH
    area = math.pi * (r1 ** 2 - r0 ** 2) - dims.YOKE_SLOT * (r1 - r0)                 # the slot is open below
    lift = 0.8 * math.pi / 4 * (r1 ** 4 - r0 ** 4) / r1 / area                        # mm: a tilt of so much for each N of pull opens an edge. The slot's part off, a fifth (assumed)
    middle, there = list(places().values())[camera][4], holds()
    round_ = [np.array([math.cos(a), math.sin(a)]) for a in np.radians(range(0, 360, 30))]
    equal, rows, most = np.zeros((6, 6 * len(there) + 1)), [], []
    for i, (p, into) in enumerate(there):
        s, t = np.linalg.svd(into[None])[2][1:]
        equal[:3, 6 * i:6 * i + 3] = np.eye(3)
        equal[3:, 6 * i:6 * i + 3] = [[0, -p[2], p[1]], [p[2], 0, -p[0]], [-p[1], p[0], 0]]
        equal[3:, 6 * i + 3:6 * i + 6] = np.eye(3)
        for c, k in round_:
            for sign in (-1, 1):                                # across and turning share the friction, and what pulls the two apart takes from it
                row = np.zeros(6 * len(there) + 1)
                row[6 * i:6 * i + 3] = (c * s + k * t) / RUBS + into
                row[6 * i + 3:6 * i + 6] = sign * into / RUBS / (0.7 * r1)
                rows.append(row)
                most.append(pull)
            row = np.zeros(6 * len(there) + 1)
            row[6 * i:6 * i + 3], row[6 * i + 3:6 * i + 6] = into, (c * s + k * t) / lift
            rows.append(row)
            most.append(pull)
    worst = math.inf
    luck = np.random.default_rng(1).normal(size=(ways, 3))
    for way in np.vstack([np.eye(3), -np.eye(3), luck / np.linalg.norm(luck, axis=1)[:, None]]):
        equal[:, -1] = np.concatenate([way, np.cross(middle, way)])
        found = linprog(-np.eye(6 * len(there) + 1)[-1], A_ub=np.array(rows), b_ub=most, A_eq=equal / np.r_[[1] * 3, [100] * 3][:, None], b_eq=np.zeros(6), bounds=[(None, None)] * 6 * len(there) + [(0, 1e5)])
        worst = min(worst, found.x[-1])
    return worst


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    metal = solids.Probe(solids.parts()[YOKE])
    for whose, (at, *_) in places().items():
        foot = at - [0, 0, dims.PROBE_POST_LONG]
        rim = [foot + (POST / 2 - 1) * np.array([math.cos(t), math.sin(t), 0]) for t in np.radians(range(0, 360, 30))]
        good = all(metal.metal(p - [0, 0, .2]) and not metal.metal(p + [0, 0, .2]) for p in rim)
        bad += not good
        print(f"  {'pass' if good else 'FAIL'}  the post of the camera at the {whose}: its foot lies flat on the yoke")
    for soft in (1.0, 1.25):
        found = reckon(soft)
        slowest = found["shakes"][0]
        adds = 1 / (1 - (carriers.ARM_SHAKES / slowest) ** 2) - 1
        good = slowest > 2 * carriers.ARM_SHAKES and adds <= carriers.CAMERA_ADDS
        bad += not good
        print(f"  {'pass' if good else 'FAIL'}  {'a print a fifth softer than reckoned' if soft > 1 else 'as drawn'}: the slowest shaking comes {slowest:.0f} times a second, at the camera at the {found['moves'][0]}; it adds {100 * adds:.0f} % to the arm's own, "
              f"{100 * carriers.CAMERA_ADDS:.0f} % at most. Next {', '.join(f'{v:.0f}' for v in found['shakes'][1:])}")
        if soft == 1.0:
            for i, whose in enumerate(found["cameras"]):
                n, mpa = stands(i), PUSH * float(np.linalg.norm(found["stress"][whose]))
                good = n >= STRONG * PUSH and fea.YIELD / mpa >= STRONG
                bad += not good
                print(f"  {'pass' if good else 'FAIL'}  a hand at the camera at the {whose}: the yoke moves in its place from {n:.0f} N on, {STRONG * PUSH:.0f} asked; at {PUSH:.0f} N its metal bears {mpa:.0f} of {fea.YIELD:.0f} MPa")
    print(f"  ({found['nodes']} nodes; yoke {found['grams']['yoke']:.0f} g, posts {found['grams']['post']:.0f} g, heads {found['grams']['print']:.0f} g)")
    print("Verdict:", "FAIL" if bad else "pass")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
