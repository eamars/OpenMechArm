"""Stress and stiffness of the drawn parts, by finite elements on their STEP files.

Run:  python CAD/fea.py                          (all parts, some minutes; only if a part it bends, a
                                                  joint or this file changed since the last run)
      python CAD/fea.py --size 3 --no-save       (a finer mesh, to see whether the numbers settle)

Each part is held at the joint output it bolts onto and loaded at the ring seat of the joint it
holds. Both faces are taken as rigid, as if clamped all over, so the real part is a little softer.

  strength   the largest stress at the joints' own limits (arm/joints.toml), as in loads.py
  stiffness  how far the held joint's ring moves and tilts: a 6 x 6 compliance, saved to
             CAD/fea.json for sim/dynamics.py

Linear, 10-node tetrahedra, 6061-T6. A sharp inside corner has no true stress value, so the figure
given is the level that all but the worst 0.05 % of the part's volume stays under; the peak is shown too.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tomllib
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from pypardiso import PyPardisoSolver

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(HERE), str(HERE.parent / "arm")]

import dims as D  # noqa: E402
import looked  # noqa: E402
import stamp  # noqa: E402
from workers import side_by_side  # noqa: E402

E, NU, YIELD = 69000.0, 0.33, 275.0     # MPa, 6061-T6

# link: (STEP files, joint whose output it bolts onto, joint whose ring it holds). Parts of one link
# are taken as grown together where they touch: their bolts and pins are checked in loads.py.
LINKS = {
    "shoulder bracket": (["shoulder/shoulder-bracket.step"], "J1", "J2"),
    "upper arm": (["shoulder/upper-arm.step"], "J2", "J3"),
    "forearm": (["forearm/forearm.step", "forearm/forearm-end-wall.step"], "J3", "J4"),
    "wrist bracket 1": (["wrist/wrist-bracket-1.step"], "J4", "J5"),
    "wrist bracket 2": (["wrist/wrist-bracket-2.step"], "J5", "J6"),
    "tool flange": (["wrist/tool-flange.step"], "J6", "tool"),      # loaded where the tool's seat pins lie
}
READ = ("ring_to_output", "out_d", "ring_d", "seat_d", "bending_moment", "momentary_torque")      # of joints.toml. Nothing else there makes a result out of date
BENT = ["base/base-plate.step", "base/base-top.step", "base/base-post-1.step", *(s for steps, _, _ in LINKS.values() for s in steps)]


def joints():
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    cat = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    out = {}
    for j in arm["joint"]:
        spec = {k: cat[j["model"]][k] for k in READ}
        axis, face = np.array(j["axis"], float), np.array(j["output_face"], float)
        out[j["name"]] = {"spec": spec, "axis": axis, "face": face, "model": j["model"],
                          "ring": face - axis * spec["ring_to_output"]}
    return out


def mesh(steps, size, finest=5):
    """Nodes (mm) and 10-node tetrahedra of STEP files as one body, or of the shape already open in gmsh. Round holes and
    corners the elements become up to `finest` times smaller than `size`."""
    if steps:
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
        bodies = [gmsh.model.occ.importShapes(str(HERE / step)) for step in steps]
        for other in bodies[1:]:
            bodies[0] = gmsh.model.occ.fuse(bodies[0], other)[0]
        gmsh.model.occ.synchronize()
        if len(gmsh.model.getEntities(3)) != 1:
            raise RuntimeError(f"{steps} do not touch")
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", size / finest)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.option.setNumber("General.NumThreads", 1)          # with more, each run makes another mesh and the margins change with it
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    index = np.zeros(int(tags.max()) + 1, int)
    index[tags.astype(int)] = np.arange(len(tags))
    kinds, _, conn = gmsh.model.mesh.getElements(3)
    tets = index[conn[list(kinds).index(11)].astype(int)].reshape(-1, 10)
    gmsh.finalize()
    used = np.unique(tets)
    renumber = np.full(len(tags), -1)
    renumber[used] = np.arange(len(used))
    x, tets = xyz.reshape(-1, 3)[used], renumber[tets]
    for _ in range(5):          # following a tight curve turns a few elements inside out: those get straight edges
        bad = tets[(b_matrices(x, tets)[1] <= 0).any(1)]
        if not len(bad):
            return x, tets
        for middle, (i, j) in enumerate(EDGES, 4):
            x[bad[:, middle]] = (x[bad[:, i]] + x[bad[:, j]]) / 2
    raise RuntimeError(f"{len(bad)} elements stay inside out")


# 10-node tetrahedron, gmsh's node order; four Gauss points
A, B = 0.5854101966249685, 0.1381966011250105
GAUSS = np.array([[B, B, B], [A, B, B], [B, A, B], [B, B, A]])
EDGES = [(0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3)]        # the corners between which its nodes 4 to 9 lie


def _dshape(p):
    r, s, t = p
    u = 1 - r - s - t
    return np.array([
        [1 - 4 * u] * 3, [4 * r - 1, 0, 0], [0, 4 * s - 1, 0], [0, 0, 4 * t - 1],
        [4 * (u - r), -4 * r, -4 * r], [4 * s, 4 * r, 0], [-4 * s, 4 * (u - s), -4 * s],
        [-4 * t, -4 * t, 4 * (u - t)], [0, 4 * t, 4 * s], [4 * t, 0, 4 * r]])


def b_matrices(x, tets):
    """Strain matrices (elements, gauss, 6, 30) and volume weights (elements, gauss)."""
    xe = x[tets]
    bs, ws = [], []
    for g in GAUSS:
        d = _dshape(g)
        jac = np.einsum("ena,nb->eab", xe, d)
        det = np.linalg.det(jac)
        grad = np.einsum("nb,eba->ena", d, np.linalg.inv(jac))
        b = np.zeros((len(tets), 6, 30))
        for n in range(10):
            gx, gy, gz = grad[:, n, 0], grad[:, n, 1], grad[:, n, 2]
            b[:, 0, 3 * n], b[:, 1, 3 * n + 1], b[:, 2, 3 * n + 2] = gx, gy, gz
            b[:, 3, 3 * n], b[:, 3, 3 * n + 1] = gy, gx
            b[:, 4, 3 * n + 1], b[:, 4, 3 * n + 2] = gz, gy
            b[:, 5, 3 * n], b[:, 5, 3 * n + 2] = gz, gx
        bs.append(b)
        ws.append(det / 24.0)
    return np.stack(bs, 1), np.stack(ws, 1)


def elasticity():
    lam, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
    d = np.zeros((6, 6))
    d[:3, :3] = lam
    d[range(3), range(3)] += 2 * mu
    d[range(3, 6), range(3, 6)] = mu
    return d


def on_face(x, centre, axis, inner_d, outer_d, tol=0.02):
    rel = x - centre
    along = rel @ axis
    r = np.linalg.norm(rel - np.outer(along, axis), axis=1)
    return np.where((np.abs(along) < tol) & (r <= outer_d / 2 + tol) & (r >= inner_d / 2 - tol))[0]


def rigid(x, centre):
    """Rows that give a node's movement from a rigid face's three shifts and three turns."""
    t = np.zeros((3 * len(x), 6))
    for k in range(3):
        t[k::3, k] = 1.0
    r = x - centre
    t[0::3, 4], t[0::3, 5] = r[:, 2], -r[:, 1]
    t[1::3, 3], t[1::3, 5] = -r[:, 2], r[:, 0]
    t[2::3, 3], t[2::3, 4] = r[:, 1], -r[:, 0]
    return t


def stiffness(x, tets, share=1.0):
    """The body's stiffness, N per mm; and the strain matrices, their weights and the metal's elasticity. `share` = each element's part of that elasticity, for a softer stuff."""
    b, w = b_matrices(x, tets)
    d = elasticity()
    ke = np.einsum("egji,jk,egkl,eg->eil", b, d, b, w * np.reshape(share, (-1, 1)), optimize=True)
    dof = (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30).astype(np.int32)
    rows, cols = np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel()
    return sp.csr_matrix((ke.ravel(), (rows, cols)), shape=(3 * len(x),) * 2), b, w, d


def solve(x, tets, held, moved, centre, name="a part"):
    """Compliance (6 x 6, N and N.mm in, mm and rad out) and each unit load's node movements. If the solver gives up, the matrix stays in out/fea/ to be looked at."""
    k, b, w, d = stiffness(x, tets)
    fixed = np.zeros(3 * len(x), bool)
    fixed[(3 * held[:, None] + np.arange(3)).ravel()] = True
    tied = np.zeros(3 * len(x), bool)
    tied_dof = (3 * moved[:, None] + np.arange(3)).ravel()
    tied[tied_dof] = True
    free = np.where(~fixed & ~tied)[0]
    n = len(free)
    rig = sp.csr_matrix(rigid(x[moved], centre))
    t = sp.bmat([[sp.csr_matrix((np.ones(n), (free, np.arange(n))), shape=(3 * len(x), n)),
                  sp.csr_matrix((np.ones(len(tied_dof)), (tied_dof, np.arange(len(tied_dof)))),
                                shape=(3 * len(x), len(tied_dof))) @ rig]]).tocsr()
    kr = (t.T @ k @ t).tocsr()
    kr = (kr + kr.T) * 0.5
    f = np.zeros((n + 6, 6))
    f[n:, :] = np.eye(6)
    k = None
    solver = PyPardisoSolver(mtype=2)           # symmetric and positive: half the matrix is enough, for half the memory and time
    try:
        u = solver.solve(sp.triu(kr, format="csr"), f)
    except Exception as why:
        kept = REPO / "out" / "fea" / f"{name.replace(' ', '-')}.npz"
        kept.parent.mkdir(parents=True, exist_ok=True)
        sp.save_npz(kept, sp.triu(kr, format="csr"))
        raise RuntimeError(f"{name}, {len(x)} nodes, {n + 6} unknowns: {why}. Its matrix is kept in {kept.relative_to(REPO).as_posix()}") from why
    solver.free_memory(everything=True)
    return u[n:, :], t @ u, b, w, d


def base(size):
    """The base as one body (plate, posts, top), held under its four hold-down bolts only: a
    wooden bench is too soft to count on between them. Loaded at the base joint's ring."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
    occ = gmsh.model.occ
    plate = occ.importShapes(str(HERE / "base/base-plate.step"))
    top = occ.importShapes(str(HERE / "base/base-top.step"))
    posts = []
    for sx in (1, -1):
        for sy in (1, -1):
            post = occ.importShapes(str(HERE / "base/base-post-1.step"))
            if sx != sy:                    # its flats lie across the plate's corner
                occ.rotate(post, -D.POST_AT, -D.POST_AT, 0, 0, 0, 1, np.pi / 2)
            occ.translate(post, (sx + 1) * D.POST_AT, (sy + 1) * D.POST_AT, 0)
            posts += post
    occ.fuse(plate, top + posts)
    occ.synchronize()
    x, tets = mesh(None, size * 1.5, finest=2)      # only its stiffness is asked: the plate's many small threads need no fine mesh
    ring = joints()["J1"]
    moved = on_face(x, ring["ring"], ring["axis"], ring["spec"]["out_d"], ring["spec"]["ring_d"])
    held = np.concatenate([on_face(x, np.array([sx * d, sy * d, 0.0]), np.array([0, 0, 1.0]), 0, 24.0)
                           for d in (D.HOLD_DOWN_NEAR,) for sx in (1, -1) for sy in (1, -1)])
    c, *_ = solve(x, tets, held, moved, ring["ring"], "base")
    line = (f"{'base':<17} {len(x):>7}  tilt stiffness at the base joint's ring {1e-3 / c[3, 3] / 1000:.0f} kN·m/rad, "
            f"twist {1e-3 / c[5, 5] / 1000:.0f} kN·m/rad")
    return line, float("inf"), {"from": "bench", "holds": "J1", "at": ring["ring"].tolist(), "compliance": c.tolist()}


def link(name, size):
    """One link's stiffness and its worst stress. Returns (line to print, margin, entry to save)."""
    js = joints()
    j6 = js["J6"]
    js["tool"] = {"ring": j6["face"] + (D.FLANGE - D.SEAT_DEEP) * j6["axis"], "axis": j6["axis"],      # the floors of the pins' pockets, loaded up to J6's own limits
                  "spec": {"out_d": 2 * D.SEAT_POCKET[0], "ring_d": 2 * D.SEAT_POCKET[1]} | {k: j6["spec"][k] for k in ("bending_moment", "momentary_torque")}}
    steps, a, b_ = LINKS[name]
    ja, jb = js[a], js[b_]
    x, tets = mesh(steps, size)
    held = on_face(x, ja["face"], ja["axis"], 0, ja["spec"]["seat_d"])    # the output's face
    moved = on_face(x, jb["ring"], jb["axis"], jb["spec"]["out_d"], jb["spec"]["ring_d"])
    if len(held) < 20 or len(moved) < 20:
        raise RuntimeError(f"{name}: faces not found ({len(held)} and {len(moved)} nodes)")
    c, u, b, w, d = solve(x, tets, held, moved, jb["ring"], name)
    # loads at the held joint's ring: that joint's limits, and the limit of the joint the part hangs on
    p, q = np.linalg.svd(jb["axis"][None])[2][1:]
    lim_b, lim_a = jb["spec"], ja["spec"]
    cases = {f"{b_} bearing limit, {lim_b['bending_moment']:.0f} N·m, one way": p * lim_b["bending_moment"],
             f"{b_} bearing limit, {lim_b['bending_moment']:.0f} N·m, the other way": q * lim_b["bending_moment"],
             f"{b_} momentary torque, {lim_b['momentary_torque']:.0f} N·m": jb["axis"] * lim_b["momentary_torque"],
             f"{a} momentary torque, {lim_a['momentary_torque']:.0f} N·m": ja["axis"] * lim_a["momentary_torque"]}
    near = np.zeros(len(x), bool)
    near[held] = near[moved] = True
    keep = ~near[tets].any(1)               # the rigid faces themselves make false peaks
    vol = w.sum(1)[keep]
    spots = x[tets[keep][:, :4]].mean(1)     # the middle of each element
    rows = []
    for label, moment in cases.items():
        move = (u[:, 3:] @ (moment * 1000.0)).reshape(-1, 3)
        s = np.einsum("jk,egkl,el->egj", d, b, move[tets].reshape(len(tets), 30), optimize=True)
        vm = np.sqrt(0.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2)
                     + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)[keep]
        order = np.argsort(vm)
        level = vm[order][np.searchsorted(np.cumsum(vol[order]), 0.9995 * vol.sum())]
        rows.append((level, vm.max(), label, spots[vm.argmax()]))
    level, peak, label, at = max(rows, key=lambda row: row[0])
    line = f"{name:<17} {len(x):>7}  {label:<42} {level:6.0f}MPa {peak:5.0f}MPa  x{YIELD / level:<5.2f} at {[round(float(v)) for v in at]}"
    return line, YIELD / level, {"from": a, "holds": b_, "at": jb["ring"].tolist(), "compliance": c.tolist()}


def inputs():
    """A fingerprint of everything the result depends on."""
    text = stamp._text(HERE / "fea.py")
    said = "\n".join([text, stamp._sizes([text]), repr(joints())])
    return hashlib.sha256(b"".join([said.encode(), *((HERE / s).read_bytes().replace(b"\r\n", b"\n") for s in BENT)])).hexdigest()


def left_out():
    """Metal that is neither bent here nor said to be summed elsewhere."""
    left = looked.Looked("bent under its loads", [s for s in looked.steps() if not s.startswith("skin/")], {
        "wrist/lock-ring.step": "CAD/ring.py", "wrist/lock-pad.step": "CAD/tool_mount.py: it is only pressed", "wrist/switch-bridge.step": "it carries a switch of one gram",
        "wrist/tool-plate.step": "CAD/tool_mount.py", "rack/*": "CAD/loads.py: the holders carry a waiting tool",
        "probe/probe-foot.step": "a block 20 mm thick for a probe that gives way at 5 N"})
    left.at(*BENT)
    return left.missing()


def verdict(worst):
    """Metal must be twice as strong as needed (docs/mechanics.md), and none of it left out."""
    if missing := left_out():
        print("\n".join(f"FAIL  {w}" for w in missing))
        return 1
    print("Verdict:", "pass" if worst >= 2 else "FAIL", f"(smallest margin against yield x{worst:.2f}, x2 asked)")
    return 0 if worst >= 2 else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--size", type=float, default=4.0, help="largest element, mm")
    ap.add_argument("--no-save", action="store_true", help="do not write CAD/fea.json")
    args = ap.parse_args()
    now, saved = inputs(), HERE / "fea.json"
    last = json.loads(saved.read_text(encoding="utf-8")).get("last run", {}) if saved.exists() else {}
    if last.get("inputs") == now and last.get("size") == args.size and not args.no_save:
        print("Nothing changed since the last run, which gave:")
        print("\n".join(last["lines"]))
        return verdict(last["worst"])
    print(f"{'part':<17} {'nodes':>7}  {'worst load':<42} {'stress':>8} {'peak':>8}  margin  the peak's place, mm")
    os.environ.setdefault("MKL_NUM_THREADS", str(max(1, (os.cpu_count() or 4) // 4)))    # shared by two at a time
    with side_by_side(2) as pool:            # together they take up to 25 GB
        jobs = {name: pool.submit(link, name, args.size) for name in sorted(LINKS, key=lambda n: n != "forearm")}      # the biggest first
        jobs["base"] = pool.submit(base, args.size)
        results = {name: jobs[name].result() for name in (*LINKS, "base")}
    for line, _, _ in results.values():
        print(line)
    if not args.no_save:
        run = {"inputs": now, "size": args.size, "worst": min(r[1] for r in results.values()), "lines": [r[0] for r in results.values()]}
        saved.write_text(json.dumps({n: r[2] for n, r in results.items()} | {"last run": run}, indent=1), encoding="utf-8")
        print("compliances saved: CAD/fea.json")
    return verdict(min(r[1] for r in results.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
