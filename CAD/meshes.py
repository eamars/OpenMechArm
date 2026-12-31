"""The arm for the simulator, taken from the CAD: what is seen, what can be touched, and what it weighs.

    parts()         every drawn part: name -> dict(on, mass, centre, seen, pieces)
    looks(model)    a joint maker's own 3D model: dict(body, output), or None where its file is not there
    screws()        every screw: dict(name, on, holds, rods, mass)
    tools()         what is drawn but not on every arm, the tool plate and a tool's holder: name -> dict(mass, seen, pieces), in the frame it is drawn in
    board(name)     one of our own boards, or a printed part that carries one: dict(seen), in the frame its STEP file is in
    skin()          every piece of the printed skin: name -> dict(on, colour, mass, centre, seen, pieces)

Nothing here is typed in. Every part comes from its STEP file, and is made again by itself as soon as that file changes. That takes about
half a minute, and the results are kept in CAD/.meshes. To do it by hand:  python CAD/meshes.py

seen    an STL file with the part's true outside, to 0.1 mm. The simulator takes its weight and balance from it too
pieces  the corners of convex pieces, which is what a simulator can test for touching. They are cut so that together they follow the part;
        screw holes are filled first, as the screws are in them. CAD/match.py measures how well they do
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import tomllib
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [p for p in (str(HERE), str(REPO / "arm")) if p not in sys.path]
import stamp  # noqa: E402

KEPT = HERE / ".meshes"
VENDOR = REPO / "Hardware" / "vendor" / "models"
DENSITY = {"aluminium": 2.70e-6, "7075": 2.81e-6, "steel": 7.85e-6, "ABS": 1.05e-6}        # kg per mm³
PLASTIC = ("ABS", "POM")
COARSE = 2.5            # mm: how far a piece may stand off the part before it is cut again
HOLE = 10.0             # mm: round holes up to this wide are filled in the pieces
UNUSED = 24 * 3600.0   # s: how long after its last use a mesh is kept that no longer belongs to the CAD
MADE = "1"              # change it when this program makes something else from the same file


def _described():
    return tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]


def _tools_described():
    """The metal ones: a gripper's printed parts are plain boxes in the simulator (arm/bought.toml)."""
    return [p for p in tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["tool_part"] if p["material"] not in PLASTIC]


def _skin_described():
    return tomllib.loads((HERE / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]


def _key(*sources):
    h = hashlib.sha256(f"{MADE} {COARSE} {HOLE}".encode())
    for s in sources:
        h.update(s if isinstance(s, bytes) else str(s).encode())
    return h.hexdigest()[:12]


def _wanted():
    """What has to be there: the start of its files' names -> how to make it. The key in it changes with the CAD file."""
    out = {}
    for p in _described():
        out[f"{p['name'].replace(' ', '-')}.{_key((HERE / (p['step'] + '.step')).read_bytes(), p['name'], p['material'])}"] = ("part", p["name"])
    for p in _tools_described():
        out[f"{p['name'].replace(' ', '-')}.{_key((HERE / (p['step'] + '.step')).read_bytes(), p['name'], p['material'])}"] = ("tool", p["name"])
    for p in _skin_described():
        out[f"{p['step'].replace('/', '-')}.{_key((HERE / (p['step'] + '.step')).read_bytes(), 'ABS')}"] = ("skin", p["name"])
    for model, s in tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8")).items():
        file = VENDOR / s.get("vendor_file", "none")
        if file.is_file():
            out[f"joint-{model}.{_key(file.read_bytes(), s['model_axis'], s['model_output_face'], s['ring_to_output'], s['out_d'])}"] = ("joint", model)
    for name in stamp.boards():
        out[f"board-{name.replace(' ', '-')}.{_key(stamp.board(name).read_bytes())}"] = ("board", name)
    out[f"screws.{_key(stamp.sources('bought/'))}"] = ("screws", "")
    return out


def _into_place(new, to):
    """The finished file under its own name. Windows refuses while another program reads the one that is there: that program has made the same."""
    try:
        new.replace(to)
    except PermissionError:
        if not to.exists():
            raise
        new.unlink(missing_ok=True)


@contextmanager
def alone(folder):
    """One program works in a folder at a time; the others wait. The system lets go of the file by itself if that program dies."""
    with open(folder / "lock", "a+b") as file:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    file.seek(0)
                    msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                time.sleep(.5)
        yield


def _of(names, do, others=False):
    """Does something with every file of these things, or of all others."""
    starts = tuple(f"{n}." for n in names)
    for file in KEPT.iterdir():
        if file.name != "lock" and file.name.startswith(starts) != others:
            try:
                do(file)
            except (FileNotFoundError, PermissionError):
                pass                    # another program has just taken it away, or reads it


@lru_cache
def _made(kind):
    """All of one kind, made. Whoever asks first after a change has what is missing made, in a program of its own."""
    wanted = {name: what for name, what in _wanted().items() if what[0] == kind}
    if missing := [name for name in wanted if not (KEPT / f"{name}.json").exists()]:
        print(f"The CAD has changed: taking {len(missing)} things into the simulator, about half a minute.", file=sys.stderr, flush=True)
        done = subprocess.run([sys.executable, str(HERE / "meshes.py")], capture_output=True, text=True, encoding="utf-8", errors="replace",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if done.returncode or any(not (KEPT / f"{name}.json").exists() for name in missing):
            raise RuntimeError(f"CAD/meshes.py could not take in the CAD:\n{done.stdout[-1500:]}{done.stderr[-1500:]}")
    _of(wanted, os.utime)               # used now: whoever clears up leaves them for this program, also after the CAD has changed
    return {what: json.loads((KEPT / f"{name}.json").read_text(encoding="utf-8")) for name, (_, what) in wanted.items()}


@lru_cache
def parts():
    made = _made("part")
    return {p["name"]: dict(made[p["name"]], on=p["moves_with"], material=p["material"]) for p in _described()}


@lru_cache
def tools():
    return dict(_made("tool"))


def looks(model):
    return _made("joint").get(model)


def board(name):
    return _made("board")[name]


@lru_cache
def skin():
    made = _made("skin")
    return {p["name"]: dict(made[p["name"]], on=p["on"], colour=p["colour"]) for p in _skin_described()}


@lru_cache
def screws():
    on = {p["name"]: p["moves_with"] for p in _described()}
    return [dict(s, on=on[s["part"]]) for s in _made("screws")[""]]


# ---- making them. Everything below needs the CAD kernel

def triangles(shape, off=0.1, turn=0.35):
    """A solid's outside as triangles, no farther than `off` mm from it."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_REVERSED
    from OCP.TopLoc import TopLoc_Location
    import solids
    BRepMesh_IncrementalMesh(shape, off, False, turn, True)
    out = []
    for face in solids.faces(shape):
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            t = loc.Transformation()
            p = np.array([[v.X(), v.Y(), v.Z()] for v in (tri.Node(i + 1).Transformed(t) for i in range(tri.NbNodes()))])
            idx = np.array([tri.Triangle(i + 1).Get() for i in range(tri.NbTriangles())]) - 1
            out.append(p[idx[:, ::-1] if face.Orientation() == TopAbs_REVERSED else idx])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def write_stl(path, tris):
    rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    rec["n"] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec["v"] = tris
    new = path.with_suffix(f".{os.getpid()}")
    new.write_bytes(b"arm".ljust(80, b" ") + np.uint32(len(tris)).tobytes() + rec.tobytes())
    _into_place(new, path)


def filled(part):
    """The part with its round holes filled."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    import solids
    for h in [h for h in solids.Probe(part).rounds() if h["whole"] and 2 * h["r"] <= HOLE]:
        half = h["axis"] * h["height"] / 2
        part = BRepAlgoAPI_Fuse(part, solids.cylinder(h["at"] - half, h["at"] + half, 2 * h["r"] + .02)).Shape()
    whole = ShapeUpgrade_UnifySameDomain(part, True, True, True)
    whole.Build()
    return whole.Shape()


def pieces(part):
    """The part cut into convex pieces: the corners of each."""
    import coacd
    coacd.set_log_level("error")
    corners, at = np.unique(triangles(filled(part)).reshape(-1, 3).round(3), axis=0, return_inverse=True)
    f = at.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    _, sides = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0, return_counts=True)
    cut = coacd.run_coacd(coacd.Mesh(corners, f), threshold=min(1.0, max(0.01, 2 * COARSE / np.ptp(corners, axis=0).max())), seed=1,
                          preprocess_mode="off" if (sides == 2).all() else "on", mcts_nodes=12, mcts_iterations=40, mcts_max_depth=2, resolution=1000)
    return [np.round(v, 3).tolist() for v, _ in cut]


def _weighed(shape, material):
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    c = g.CentreOfMass()
    return dict(mass=g.Mass() * DENSITY[material], centre=[c.X(), c.Y(), c.Z()])


def _part(name, to):
    import solids
    shape = solids.parts()[name]
    write_stl(to.with_name(to.name + ".stl"), triangles(shape))
    return dict(_weighed(shape, next(p["material"] for p in _described() if p["name"] == name)), seen=to.name + ".stl", pieces=pieces(shape))


def layers(part, off=0.02):
    """A plate cut into convex pieces that follow it to `off` mm, for places with less air than pieces() leaves: a tool in its holder. The part has only level
    faces and upright walls; a bevel counts as if it were not there."""
    import shapely
    import solids
    whole = filled(part)
    tris, metal = triangles(whole, off / 2, .1), solids.Probe(whole).metal
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    level = np.abs(n[:, 2]) > .9999 * np.linalg.norm(n, axis=1)
    heights = np.unique(tris[level][:, 0, 2].round(3))
    out = []
    for low, high in zip(heights, heights[1:]):
        at = low + min(.01, (high - low) / 2)
        below = tris[:, :, 2] < at
        lines = []
        for t, b in zip(tris[below.any(1) & ~below.all(1)], below[below.any(1) & ~below.all(1)]):
            lone = np.flatnonzero(b == (b.sum() == 1))[0]
            ends = [t[lone] + (at - t[lone][2]) / (t[k][2] - t[lone][2]) * (t[k] - t[lone]) for k in range(3) if k != lone]
            lines.append(shapely.LineString(np.round([e[:2] for e in ends], 4)))
        for area in shapely.get_parts(shapely.polygonize(shapely.get_parts(shapely.node(shapely.MultiLineString([s for s in lines if s.length > 0]))))):
            inside = shapely.get_coordinates(area.representative_point())[0] + [.00137, .00071]        # not on an edge between two triangles
            if not metal(np.append(inside, at)):
                continue                    # a hole in it
            area = area.simplify(off)
            cuts = [area] if area.convex_hull.area - area.area < .01 else []
            if not cuts:                    # strips from corner to corner
                x0, _, x1, _ = area.bounds
                ys = np.unique(np.round(shapely.get_coordinates(area)[:, 1], 3))
                cuts = [g for a, b in zip(ys, ys[1:]) for g in shapely.get_parts(area.intersection(shapely.box(x0, a, x1, b))) if g.area > .01]
            for g in cuts:
                ring = shapely.get_coordinates(g.convex_hull)[:-1]
                out.append(np.round([[x, y, z] for z in (low, high) for x, y in ring], 3).tolist())
    return out


def _tool(name, to):
    import solids
    described = next(p for p in _tools_described() if p["name"] == name)
    shape = solids.step(HERE / (described["step"] + ".step"))
    write_stl(to.with_name(to.name + ".stl"), triangles(shape))
    return dict(mass=solids.volume(shape) * DENSITY[described["material"]], seen=to.name + ".stl", pieces=layers(shape) if described["step"].startswith("rack/") else [])


def _board(name, to):
    import solids
    write_stl(to.with_name(to.name + ".stl"), triangles(solids.step(stamp.board(name))))
    return dict(seen=to.name + ".stl")


def _skin(name, to):
    import solids
    shape = solids.step(HERE / (next(p["step"] for p in _skin_described() if p["name"] == name) + ".step"))
    write_stl(to.with_name(to.name + ".stl"), triangles(shape))
    return dict(_weighed(shape, "ABS"), seen=to.name + ".stl", pieces=pieces(shape))


def _joint(model, to):
    """The maker's model in a frame of its own: x along the axis out of the output face, which is at 0. What turns is told from what stands
    still by where it is: in front of the ring and within the output's width."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDF import TDF_ChildIterator, TDF_Label
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopLoc import TopLoc_Location
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
    import placing
    s = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))[model]
    doc, reader = TDocStd_Document(TCollection_ExtendedString("XmlOcaf")), STEPCAFControl_Reader()
    reader.ReadFile(str(VENDOR / s["vendor_file"]))
    reader.Transfer(doc)
    tool, found = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), []

    def under(label):
        children, out = TDF_ChildIterator(label), []
        while children.More():
            out.append(children.Value())
            children.Next()
        return out

    def walk(label, where):
        real = TDF_Label()
        placed = XCAFDoc_ShapeTool.GetReferredShape_s(label, real)
        real = real if placed else label
        where = where.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(label)) if placed else where
        inside = [c for c in under(real) if XCAFDoc_ShapeTool.IsComponent_s(c)]
        for c in inside:
            walk(c, where)
        if not inside:
            found.append(XCAFDoc_ShapeTool.GetShape_s(real).Moved(where, False))

    for label in under(tool.Label()):
        if XCAFDoc_ShapeTool.IsFree_s(label):
            walk(label, TopLoc_Location())
    tris = np.concatenate([triangles(f, 0.2, 0.5) for f in found])
    tris = (tris - np.array(s["model_output_face"])) @ np.array(placing.frame(s["model_axis"])).T
    middle = tris.mean(axis=1)
    turns = (middle[:, 0] > -s["ring_to_output"] + .05) & (np.hypot(middle[:, 1], middle[:, 2]) < s["out_d"] / 2 + .3)
    out = {}
    for half, which in (("body", ~turns), ("output", turns)):
        out[half] = f"{to.name}.{half}.stl"
        write_stl(to.with_name(out[half]), tris[which])
    return out


def _screws(_, to):
    import fasteners
    return [dict(g, name=f"screws, {g['name']}", rods=[[list(map(float, a)), list(map(float, b)), d] for a, b, d in g["rods"]]) for g in fasteners.rods()]


def _make(name, what):
    """Makes one thing: the files it needs, and last its own, so that it counts as there only when it is whole."""
    to = KEPT / name
    text = json.dumps({"part": _part, "tool": _tool, "skin": _skin, "joint": _joint, "board": _board, "screws": _screws}[what[0]](what[1], to))
    new = to.with_name(f"{name}.{os.getpid()}.new")
    new.write_text(text, encoding="utf-8")
    _into_place(new, to.with_name(f"{name}.json"))
    return name


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    KEPT.mkdir(exist_ok=True)
    with alone(KEPT):
        return _all()


def _all():
    from workers import side_by_side
    wanted = _wanted()
    missing = {n: w for n, w in wanted.items() if not (KEPT / f"{n}.json").exists()}
    with side_by_side(min(12, os.cpu_count() or 4)) as pool:
        for last in (False, True):      # the screws last: where they sit is read off the parts
            for job in [pool.submit(_make, n, w) for n, w in missing.items() if (w[0] == "screws") == last]:
                print("taken in:", job.result().rsplit(".", 1)[0], flush=True)
    # What was made from files that have changed since. A program that began before the change still asks for it, so it stays for a day after its last use
    _of(wanted, lambda old: old.unlink() if time.time() - old.stat().st_mtime > UNUSED else None, others=True)
    print(f"{len(missing)} things taken in from the CAD, {len(wanted) - len(missing)} had not changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
