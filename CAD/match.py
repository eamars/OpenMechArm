"""Is the arm in the simulator the arm that is drawn, and are the STEP files up to date?

Run:  python CAD/match.py           (some seconds)

The simulator takes every part from its STEP file by itself (meshes.py). This looks at what came out, in the model as MuJoCo has it:
1. Every STEP file is the one its script exported, from today's sizes (stamp.py).
2. Every drawn part is listed in arm.toml and is there once, with its weight, and each link balances where the CAD says.
3. The convex pieces that MuJoCo tests for touching follow the part: no metal stands out of them, and they take little air for metal.
   Screw holes count as filled.
4. EYOU's own 3D models stay inside the cylinders that stand for the joints, where their files are there.
"""

from __future__ import annotations

import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco
import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent / "trials"))
import meshes
import outside
import solids
import stamp

sys.path.insert(0, str(solids.REPO / "sim"))
import model as arm_model  # noqa: E402

LIGHT, ASIDE = 0.001, 0.05          # share of a link's weight; mm its balance may be off
OUT, AIR, JOINT_OUT = 0.3, 3.0, 0.3  # mm: metal outside the pieces; air inside them; a joint's model outside its cylinders
SAMPLES = 500


def corners(m, d, geom):
    """A mesh's corners where MuJoCo has them in the zero pose, mm."""
    i = m.geom_dataid[geom]
    v = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]]
    return (v @ d.geom_xmat[geom].reshape(3, 3).T + d.geom_xpos[geom]) * 1000


def in_the_simulator():
    m, d = arm_model.load_model()
    mujoco.mj_forward(m, d)
    pieces, looks = {}, {}
    for g in range(m.ngeom):
        name = m.geom(g).name
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
            (pieces if ", piece " in name else looks).setdefault(arm_model.thing(name), []).append(corners(m, d, g))
    return m, d, pieces, looks


def follows(job):
    """How far one part's metal stands out of its pieces, and how much air they take for metal, mm, with the worst place of each."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    name, pieces = job
    part, rng = solids.parts()[name], np.random.default_rng(1)
    hulls = [ConvexHull(p) for p in pieces]
    probe = solids.Probe(part)
    points = np.array([p for face in solids.faces(part) for p, _ in probe.samples(face, 9, 7)])
    out = np.min([(points @ h.equations[:, :3].T + h.equations[:, 3]).max(axis=1) for h in hulls], axis=0)
    whole = meshes.filled(part)
    metal = solids.Probe(whole)
    tris = np.concatenate([h.points[h.simplices] for h in hulls])
    area = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    share = rng.dirichlet((1, 1, 1), SAMPLES)
    on = np.einsum("nk,nkj->nj", share, tris[rng.choice(len(tris), SAMPLES, p=area / area.sum())])
    air = [0.0 if metal.metal(p) else BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(solids.pnt(p)).Vertex(), whole).Value() for p in on]
    return name, float(out.max()), points[out.argmax()], max(air), on[int(np.argmax(air))], len(pieces)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    wrong = list(stamp.stale())
    if (meshes.HERE / "skin" / "seats.toml").read_text(encoding="utf-8") != outside.kf.seats_text():
        wrong.append("CAD/skin/seats.toml is not what the skin's drawing gives: python CAD/trials/trials.py draw")
    m, d, pieces, looks = in_the_simulator()
    drawn = solids.parts()

    listed = {p["step"] for p in [*meshes._described(), *meshes._skin_described(), *tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["tool_part"]]}
    for f in sorted(meshes.HERE.glob("*/*.step")):
        if f.parent.name != "bought" and f"{f.parent.name}/{f.stem}" not in listed:
            wrong.append(f"{f.parent.name}/{f.name} is drawn, but arm/arm.toml (the skin: CAD/skin/pieces.toml) does not list it: the simulator does not have it")
    order = ["bench"] + [j.name for j in map(m.joint, range(6))]
    for name in sorted(set(drawn) ^ {p for p in pieces}):
        wrong.append(f"{name} is in only one of the two, CAD and simulator")
    for name in drawn:
        if len(looks.get(name, [])) != 1:
            wrong.append(f"{name} is seen {len(looks.get(name, []))} times in the simulator, not once")
    # each link without what is not drawn: the difference between the model with and without our parts' weight
    bare, kept = np.zeros((7, 4)), np.zeros((7, 4))
    for name, shape in drawn.items():
        g = solids.GProp_GProps()
        solids.BRepGProp.VolumeProperties_s(shape, g)
        c, p = g.CentreOfMass(), meshes.parts()[name]
        kg = g.Mass() * meshes.DENSITY[p["material"]]
        bare[order.index(p["on"])] += [kg, kg * c.X(), kg * c.Y(), kg * c.Z()]
        geom = m.geom(name).id
        i = m.geom_dataid[geom]
        volume = abs(np.einsum("ij,ij->i", *(lambda t: (np.cross(t[:, 0], t[:, 1]), t[:, 2]))(
            corners(m, d, geom)[m.mesh_face[m.mesh_faceadr[i]:m.mesh_faceadr[i] + m.mesh_facenum[i]]])).sum() / 6)
        kg = volume * meshes.DENSITY[p["material"]]
        kept[m.geom_bodyid[geom]] += [kg, *(kg * d.geom_xpos[geom] * 1000)]        # MuJoCo puts a mesh's own place at its balance point
    for i, link in enumerate(order):
        if abs(kept[i, 0] / bare[i, 0] - 1) > LIGHT:
            wrong.append(f"our parts on {link} weigh {bare[i, 0]:.3f} kg as drawn, {kept[i, 0]:.3f} in the simulator")
        off = np.linalg.norm(kept[i, 1:] / kept[i, 0] - bare[i, 1:] / bare[i, 0])
        if off > ASIDE:
            wrong.append(f"our parts on {link} balance {off:.2f} mm off the place the CAD has")

    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(follows, [(n, pieces[n]) for n in drawn if n in pieces]))
    for name, out, at, air, there, _ in rows:
        if out > OUT:
            wrong.append(f"{name} stands {out:.1f} mm out of its pieces at {at.round().tolist()}")
        if air > AIR:
            wrong.append(f"{name}'s pieces take {air:.1f} mm of air for metal at {there.round().tolist()}")
    worst = max(rows, key=lambda r: r[3])
    print(f"{len(rows)} parts in {sum(r[5] for r in rows)} pieces. Metal outside them: {max(r[1] for r in rows):.2f} mm at most. Air inside them: {worst[3]:.1f} mm at most, on the {worst[0]}")

    seen = 0
    for name, j in solids.joints().items():
        s, axis = j["spec"], np.array(j["axis"], float)
        for p in looks.get(f"{name} body, look", []) + looks.get(f"{name} output, look", []):
            seen += 1
            back = (j["face"] - p) @ axis
            wide = np.linalg.norm(p - j["face"] + np.outer(back, axis), axis=1)
            deep, end = s["ring_to_output"] - .05, s["ring_to_output"] + s["body_len"] + s.get("back_out", 0)
            allowed = np.where(back < deep, s["out_d"], np.where(back < deep + s["ring_long"] + .1, s["ring_d"], s["body_d"])) / 2
            if (over := max((wide - allowed).max(), back.max() - end)) > JOINT_OUT:
                wrong.append(f"EYOU's model of {name} stands {over:.1f} mm out of its cylinders")
    print(f"EYOU's own models: {seen // 2} of {len(solids.joints())} joints" + ("" if seen else ", their files are not here"))

    for w in wrong:
        print(f"FAIL  {w}")
    print("Verdict:", f"FAIL, {len(wrong)} differences" if wrong else "pass, the simulator has the arm that is drawn")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
