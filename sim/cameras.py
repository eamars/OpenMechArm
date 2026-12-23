"""What the arm's own cameras see in a simulated job: a picture from each camera at each step kept, and the joint angles beside them.

    python sim/cameras.py <path.npz> <out folder> [every] [fitted,fitted] [scene folder]

<path.npz> is a job's path as planned: "q" holds one row of six joint angles in radians per step and "dt" the seconds from each
step to the next, as sim/apps/benchy.py saves it. It is the plan, not a simulated motion: the arm stands exactly where it was told.
`every` keeps each n-th step (default 400). `fitted` is what is on the arm, of arm/bought.toml's options (default: hotend).
With a scene folder of sim/apps/film/scene.py, a print grows on the plate as the path's "rows" say.

The cameras are those of arm/bought.toml: where each stands, what it looks at, its lens. Their pictures show the arm's true
shapes: the drawn parts, the joints' models, the bought things and the screws, meshed once into <out folder>/mesh.

Writes <out folder>/<step>, <camera>.png for every camera and step kept, and <out folder>/angles.csv: the step, the seconds since
the job began, then the six angles in degrees.
"""
import json
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("CAD/bought", "CAD", "arm", "sim", "sim/apps", "sim/apps/film")]

import bought  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402
import scene as film_scene  # noqa: E402
import solids  # noqa: E402
import write_steps as ws  # noqa: E402
from OCP.BRep import BRep_Tool  # noqa: E402
from OCP.BRepMesh import BRepMesh_IncrementalMesh  # noqa: E402
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopLoc import TopLoc_Location  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402

COLOURS = film_scene.COLOURS + ws.COLOURS
SHOWN, PRINT = 2, 4             # MuJoCo's groups: the true shapes, and the print's bands
MOST = 190000                   # MuJoCo's limit on faces in one mesh


def triangles(shape, deflection=0.15):
    BRepMesh_IncrementalMesh(shape, deflection, False, 0.35, True)
    out, e = [], TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        face, loc = TopoDS.Face(e.Current()), TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            t = loc.Transformation()
            p = np.array([[v.X(), v.Y(), v.Z()] for v in (tri.Node(i + 1).Transformed(t) for i in range(tri.NbNodes()))])
            idx = np.array([tri.Triangle(i + 1).Get() for i in range(tri.NbTriangles())]) - 1
            if face.Orientation() == TopAbs_REVERSED:
                idx = idx[:, ::-1]
            out.append(p[idx])
        e.Next()
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def write_stl(path, tris):
    rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    rec["n"] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec["v"] = tris
    with open(path, "wb") as f:
        f.write(b"look".ljust(80, b" "))
        f.write(np.uint32(len(tris)).tobytes())
        f.write(rec.tobytes())


def looks(fitted, folder):
    """The arm's true shapes as meshes, one per link and colour: {link index: [(mesh name, file, rgb)]}. Kept in the folder, and
    made again when a drawn part or the list of bought things is newer."""
    folder = Path(folder)
    tag = "-".join(sorted(fitted)) or "bare"
    index = folder / f"{tag}.json"
    sources = [*(REPO / "CAD").glob("*/*.step"), REPO / "arm" / "bought.toml", REPO / "arm" / "arm.toml", REPO / "CAD" / "screws.py"]
    if index.exists() and index.stat().st_mtime > max(p.stat().st_mtime for p in sources):
        return {int(k): v for k, v in json.loads(index.read_text()).items()}
    folder.mkdir(parents=True, exist_ok=True)
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    moves = film_scene.Moves({p["name"]: p["moves_with"] for p in arm["part"]})
    order = ["bench"] + [j["name"] for j in arm["joint"]]
    held = {n: [] for n in order}
    for name, shape in solids.parts().items():
        held[moves[name]].append((name, [shape]))
    for i, (name, j) in enumerate(solids.joints().items()):
        groups = solids.joint_shapes(j)
        held[order[i]].append((f"joint {name} body", groups["body"]))
        held[order[i + 1]].append((f"joint {name} output", groups["output"]))
    for s, pieces in solids.bought(fitted):
        if not s["name"].startswith(("fixed camera", "filament path, spool")):
            held[s["on"]].append((s["name"], pieces))
    for group, pieces in ws.all_screws():
        part = next((g[5] for g in ws.screws.SCREWS if g[0] == group.removeprefix("screws, ")), None)
        if part:
            held[moves[part]].append((group, pieces))
    out = {}
    for i, n in enumerate(order):
        by_colour = {}
        for name, pieces in held[n]:
            colour = next(c for w, c in COLOURS if w in name)
            by_colour.setdefault(colour, []).extend(pieces)
        out[i] = []
        for k, (colour, pieces) in enumerate(by_colour.items()):
            tris = np.concatenate([triangles(p) for p in pieces])
            for part in range(0, len(tris), MOST):
                file = folder / f"{tag}-link{i}-{k}-{part // MOST}.stl"
                write_stl(file, tris[part:part + MOST])
                out[i].append((file.stem, str(file), colour))
    index.write_text(json.dumps(out))
    return out


def plate_mesh(folder):
    """The print's plate on its stand, as printer.toml has it."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (cx, cy), (sx, sy) = printer.PLATE["centre"], printer.PLATE["size"]
    top, thick = printer.PLATE["top_z"], printer.PLATE["thickness"]
    a = solids.block(np.array([cx, cy, top - thick / 2]), np.eye(3), np.array([sx, sy, thick]))
    b = solids.block(np.array([cx, cy, (top - thick) / 2]), np.eye(3), np.array([sx - 40, sy - 40, top - thick]))
    write_stl(folder / "plate.stl", np.concatenate([triangles(a), triangles(b)]))
    return folder / "plate.stl"


def true_shapes(fitted, folder):
    """The true shapes as MuJoCo's XML: what goes into the world, into <asset>, and into each link's body. They are seen, and touch nothing."""
    world = f'<geom name="bench look" type="plane" size="1.5 1.5 0.01" pos="0 0 0.0002" rgba="0.80 0.72 0.60 1" group="{SHOWN}" contype="0" conaffinity="0"/>\n'
    assets, links = "", {}
    for i, meshes in looks(fitted, folder).items():
        for name, file, colour in meshes:
            assets += f'<mesh name="{name}" file="{file}" scale="0.001 0.001 0.001"/>\n'
            geom = (f'<geom name="look {name}" type="mesh" mesh="{name}" rgba="{colour[0]} {colour[1]} {colour[2]} 1" group="{SHOWN}" '
                    f'contype="0" conaffinity="0" mass="0"/>\n')
            if i == 0:
                world += geom
            else:
                links.setdefault(i, []).append(geom)
    if "hotend" in fitted:
        assets += f'<mesh name="plate" file="{plate_mesh(folder)}" scale="0.001 0.001 0.001"/>\n'
        world += f'<geom name="look plate" type="mesh" mesh="plate" rgba="0.16 0.17 0.2 1" group="{SHOWN}" contype="0" conaffinity="0"/>\n'
    return world, assets, links


def into_links(xml, links):
    for i, geoms in links.items():
        key = f'<body name="link{i}" gravcomp="1">'
        xml = xml.replace(key, key + "\n" + "".join(geoms), 1)
    return xml


def build(fitted, folder, scene=None):
    """The simulation with the true shapes to look at; with a scene folder, the print's bands too. Returns model, data, how many bands."""
    world, assets, links = true_shapes(fitted, folder)
    if "hotend" in fitted:
        world = printer.world_xml() + world
    bands = sorted(Path(scene).glob("band*.stl")) if scene else []
    for f in bands:
        assets += f'<mesh name="{f.stem}" file="{f}" scale="0.001 0.001 0.001"/>\n'
        world += f'<geom name="{f.stem}" type="mesh" mesh="{f.stem}" rgba="0.95 0.45 0.1 1" group="{PRINT}" contype="0" conaffinity="0"/>\n'
    xml = into_links(arm_model.build_xml(world=world, extra=f"<asset>\n{assets}</asset>", fitted=fitted), links)
    wide, high = bought.cameras(fitted)[0]["pixels"]
    xml = xml.replace('offwidth="1600" offheight="1000"', f'offwidth="{wide}" offheight="{high}"')
    m = mujoco.MjModel.from_xml_string(xml)
    return m, mujoco.MjData(m), len(bands)


def what_is_seen():
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = 0
    opt.geomgroup[SHOWN] = opt.geomgroup[PRINT] = 1
    return opt


def job(path, out, every=400, fitted=("hotend",), scene=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    saved, fitted = np.load(path), set(fitted)
    m, d, bands = build(fitted, out / "mesh", scene)
    cams = bought.cameras(fitted)
    wide, high = cams[0]["pixels"]
    r, opt = mujoco.Renderer(m, height=high, width=wide), what_is_seen()
    ids = [m.geom(f"band{b:03d}").id for b in range(bands)]
    since = np.concatenate([[0.0], np.cumsum(saved["dt"])]) if "dt" in saved else np.full(len(saved["q"]), np.nan)
    lines = ["step,seconds,J1,J2,J3,J4,J5,J6"]
    for i in range(0, len(saved["q"]), every):
        if bands:
            layer = int(saved["rows"][i, 5])
            for b, g in enumerate(ids):
                m.geom_rgba[g, 3] = 1.0 if b < int((layer + 1) * 0.2 // film_scene.BAND) else 0.0
        d.qpos[:6] = saved["q"][i]
        mujoco.mj_forward(m, d)
        for c in cams:
            r.update_scene(d, camera=c["name"], scene_option=opt)
            Image.fromarray(r.render()).save(out / f"{i:06d}, {c['name']}.png")
        lines.append(f"{i},{since[i]:.3f}," + ",".join(f"{a:.4f}" for a in np.degrees(saved["q"][i])))
    r.close()
    (out / "angles.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines) - 1} steps, {len(cams)} cameras: {', '.join(c['name'] for c in cams)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    job(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 400,
        tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("hotend",), sys.argv[5] if len(sys.argv) > 5 else None)
