"""The arm of 23 December 2026, as it was drawn and as the simulator had it typed in: boxes and cylinders. From the commit that threw the boxes away, and the one before it."""
import numpy as np, tomllib, pathlib, draw as d, arm3d as A
D = d.PARTS / "day"; S = d.solids; DRAWN, TYPED, SHEET = (tomllib.loads((D / f).read_text(encoding="utf-8")) for f in ("arm.toml", "arm-boxes.toml", "joints.toml")); J = DRAWN["joint"]; BEFORE = dict(zip([j["name"] for j in J], ["bench"] + [j["name"] for j in J]))
def links(q, longer=0.):
    out, M = {"bench": np.eye(4)}, np.eye(4)
    for j, a in zip(J, q):
        if j["name"] == "J3": M = M @ d.shift(longer, 0, 0)
        M = M @ d.turn(j["axis"], a, j["output_face"]); out[j["name"]] = M
    return out
def joints():
    for j in J:
        s, a, f = SHEET[j["model"]], np.array(j["axis"]), np.array(j["output_face"]); ring = f - a * s["ring_to_output"]; rear = ring - a * s["body_len"]
        yield j["name"] + " body", lambda ring=ring, rear=rear, s=s: S.cylinder(ring, rear, s["body_d"]), BEFORE[j["name"]]; yield j["name"] + " out", lambda f=f, ring=ring, s=s: S.cylinder(f, ring, s["out_d"]), j["name"]
def drawn():
    import importlib; posts = {1: (-45, -45), 2: (-45, 45), 3: (45, -45), 4: (45, 45)}
    for p in DRAWN["part"]:
        f = D / (p["step"].split("/")[-1] + ".step")
        def make(f=f, p=p):
            x = S.step(f)
            if "post" in p["name"]: b = d.solid(x)[0].GetBounds(); k = posts[int(p["name"][-1])]; x = S.moved(x, (k[0] - (b[0] + b[1]) / 2, k[1] - (b[2] + b[3]) / 2, 0))
            return x
        yield p["name"], make, p["moves_with"], p.get("material", "")
def typed():
    for p in TYPED["part"]:
        if p["shape"] == "box": yield p["name"], lambda p=p: S.box(tuple(p["min"]), tuple(p["max"])), p["moves_with"]
        elif p["shape"] == "cylinder": yield p["name"], lambda p=p: S.cylinder(tuple(p["from"]), tuple(p["to"]), p["diameter"]), p["moves_with"]
class Day:
    def __init__(self):
        self.metal = [(n, A.kept("day " + n, lambda m=m: d.solid(m())), A.METAL if "cover" not in n else A.WHITE, on) for n, m, on, mat in drawn()]; self.joint = [(n, A.kept("dayjoint " + n, lambda m=m: d.solid(m())), A.JOINT, on) for n, m, on in joints()]
        self.boxes = [(n, A.kept("daybox " + n, lambda m=m: d.solid(m())), on) for n, m, on in typed()]
if __name__ == "__main__":
    import time; from PIL import Image; from scipy.spatial import cKDTree; from vtk.util.numpy_support import vtk_to_numpy; t = time.time(); y = Day(); print(len(y.metal), len(y.boxes), round(time.time() - t, 1), "s")
    rng = np.random.default_rng(1)
    def points(m, n=6000):
        p = vtk_to_numpy(m[0].GetPoints().GetData()); c = vtk_to_numpy(m[0].GetPolys().GetData()).reshape(-1, 4)[:, 1:]; a, b, e = p[c[:, 0]], p[c[:, 1]], p[c[:, 2]]; w = np.linalg.norm(np.cross(b - a, e - a), axis=1); i = rng.choice(len(c), n, p=w / w.sum()); u, v = rng.random((2, n, 1)); f = u + v > 1; u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v); return a[i] + u * (b[i] - a[i]) + v * (e[i] - a[i])
    for on in ("bench", "J1", "J2", "J3", "J4", "J5", "J6"):
        M = [(n, points(m)) for n, m, c, o in y.metal if o == on]; B = [(n, points(m)) for n, m, o in y.boxes if o == on]
        if not M or not B: continue
        T, U = cKDTree(np.concatenate([p for _, p in M])), cKDTree(np.concatenate([p for _, p in B])); worst = sorted(((float(T.query(p)[0].max()), n, p[T.query(p)[0].argmax()].round(0).tolist()) for n, p in B), reverse=True)[:3]; print(on, "air:", [(round(a, 1), n, p) for a, n, p in worst])
    s = d.Stage(960, 540); W = Image.new("RGB", (1920, 540)); at = links((0, -70, -65, 0, 30, 0))
    for k in (0, 1):
        for n, m, c, o in y.metal + y.joint: s.put("m" + n, m, c, at[o], 1. if k == 0 or n[:1] == "J" and "cover" not in n else 0.)
        for n, m, o in y.boxes: s.put("b" + n, m, (.60, .72, .86), at[o], float(k))
        s.look((60, 0, 290), (.5, 1, .35), high=720); W.paste(Image.fromarray(s.shot()), (960 * k, 0))
    W.save("look-day.png")
