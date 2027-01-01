"""The whole arm as it is drawn today, in any pose, on a draw.Stage: metal, joints and printed skin, each from its CAD file. Shapes are kept in cache/ once they are triangles."""
import hashlib, os, pickle, subprocess, sys, tomllib
import numpy as np, draw as d, vtk
from vtk.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray
def store(f, what):
    """Several workers may make the same shape at once: each writes its own file and puts it in place whole, so that nobody reads half of one."""
    t = f.with_name(f"{f.name}.{os.getpid()}"); t.write_bytes(pickle.dumps(what))
    try: os.replace(t, f)
    except PermissionError: t.unlink()               # another one was faster, and is being read
def state():
    """The design these shapes were made from, as git has it: another design gets its shapes anew."""
    return hashlib.sha1(subprocess.run(["git", "rev-parse", "HEAD:CAD", "HEAD:arm", "HEAD:Hardware"], cwd=d.REPO, capture_output=True, check=True).stdout).hexdigest()[:10]
R = d.REPO; KEPT = d.WORK / "cache" / state(); KEPT.mkdir(parents=True, exist_ok=True); WHITE, BLACK, JOINT, METAL, BENCH = (.93, .92, .88), (.20, .20, .22), (.30, .31, .34), d.ALU, (.77, .75, .67)
def _pack(m): return [(vtk_to_numpy(p.GetPoints().GetData()), vtk_to_numpy(c.GetData())) for p, c in ((m[0], m[0].GetPolys()), (m[1], m[1].GetLines()))]
def _unpack(k):
    out = []
    for i, (pts, cells) in enumerate(k):
        p, v, c = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray(); v.SetData(numpy_to_vtk(pts, deep=True)); p.SetPoints(v); n = len(cells) // 4 if i == 0 else int(_count(cells)); c.SetCells(n, numpy_to_vtkIdTypeArray(cells.astype(np.int64), deep=True)); (p.SetPolys if i == 0 else p.SetLines)(c); out.append(p)
    return out
def _count(c):
    if len(c) % 3 == 0 and (c[::3] == 2).all(): return len(c) // 3
    n = i = 0
    while i < len(c): i += c[i] + 1; n += 1
    return n
def kept(name, make):
    f = KEPT / (name.replace("/", "_").replace(" ", "_").replace(",", "") + ".pkl")
    if not f.exists(): store(f, _pack(make()))
    return _unpack(pickle.loads(f.read_bytes()))
def stl(path, angle=32):
    r = vtk.vtkSTLReader(); r.SetFileName(str(path)); r.Update(); e = vtk.vtkFeatureEdges(); e.SetInputConnection(r.GetOutputPort()); e.SetFeatureAngle(angle); e.NonManifoldEdgesOff(); e.BoundaryEdgesOn(); e.ColoringOff(); e.Update(); return r.GetOutput(), e.GetOutput()
ARM = tomllib.loads((R / "arm/arm.toml").read_text(encoding="utf-8")); J = ARM["joint"]
def links(q):
    """The pose of what each joint carries, for six angles in degrees."""
    out, M = {"bench": np.eye(4)}, np.eye(4)
    for j, a in zip(J, q): M = M @ d.turn(j["axis"], a, j["output_face"]); out[j["name"]] = M
    return out
def board(thing, fitted=("boards",)):
    """One of our own boards where it lies in the zero pose: its mesh, and that place."""
    import meshes; sys.path.insert(0, str(R / "arm")); import bought as B; x = next(x for x in B.shapes(set(fitted)) if x["name"] == thing); n, at, axes = x["board"]; M = np.eye(4); M[:3] = np.column_stack([axes, at]); m = meshes.board(n); m = m["seen"] if isinstance(m, dict) else m
    return stl(meshes.KEPT / m, 40), M
class Arm:
    def __init__(self, skin=True, metal=True):
        import meshes; S = d.solids; self.things = []; carries = {p["name"]: p["moves_with"] for p in ARM["part"]}; before = dict(zip([j["name"] for j in J], ["bench"] + [j["name"] for j in J]))
        if metal:
            made = None
            for n, on in carries.items():
                def make(n=n):
                    nonlocal made; made = made or S.parts(); return d.solid(made[n])
                self.things.append((n, kept("metal " + n, make), METAL, on, "metal"))
        js = None
        for j in J:
            def make(half, j=j): return lambda: d.solid(S.joint_shapes(S.joints()[j["name"]])[half][0])
            for half, on in (("body", before[j["name"]]), ("output", j["name"])): self.things.append((f"{j['name']} {half}", kept(f"joint {j['name']} {half}", make(half)), JOINT, on, "joint"))
        if skin:
            for p in tomllib.loads((R / "CAD/skin/pieces.toml").read_text(encoding="utf-8"))["piece"]: self.things.append((p["name"], kept(p["step"], lambda p=p: d.load(R / "CAD" / f"{p['step']}.step")), WHITE if p["colour"] == "white" else BLACK, p["on"], "skin"))
    def put(self, stage, q, alpha=1., name="arm", kinds=("metal", "joint", "skin"), colour=None, line=2., base=None):
        at = links(q); at = at if base is None else {k: base @ v for k, v in at.items()}
        for n, mesh, c, on, kind in self.things: stage.put(f"{name} {n}", mesh, colour or c, at[on], alpha if kind in kinds else 0., line)
        return at
def bench(stage, alpha=1., low=(-330, -520), high=(820, 520)): stage.put("bench", kept(f"bench {low} {high}".replace("(", "").replace(")", ""), lambda: d.solid(d.solids.box((*low, -28), (*high, -.5)))), BENCH, None, alpha)
if __name__ == "__main__":
    import time; from PIL import Image; t = time.time(); a = Arm(); print(len(a.things), "things", round(time.time() - t, 1), "s"); s = d.Stage(960, 720); W = Image.new("RGB", (1920, 1440))
    for k, (q, kinds) in enumerate((((-20, -60, -75, 0, 40, 0), ("metal", "joint", "skin")), ((-20, -60, -75, 0, 40, 0), ("metal", "joint")), ((0, -3, 0, 0, 0, 0), ("metal", "joint", "skin")), ((-40, -40, 60, 0, 60, 0), ("metal", "joint", "skin")))):
        t = time.time(); bench(s); a.put(s, q, kinds=kinds); s.look((200, 0, 250), (1, -.9, .6), high=900); W.paste(Image.fromarray(s.shot()), (960 * (k % 2), 720 * (k // 2))); print(round(time.time() - t, 2), "s")
    W.save(d.WORK / "look-arm.png")
