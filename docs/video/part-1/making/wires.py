"""The arm's real cables as they are laid (Hardware/cables/laid.json), each piece on the link that carries it, in the manual's colours; and our boards on the arm."""
import pathlib, pickle, sys, numpy as np, vtk, draw as d, arm3d as A; from vtk.util.numpy_support import numpy_to_vtk
KEPT = A.KEPT / "wires.pkl"; BOARDS = (("control board", "bench"), ("T board, base", "bench"), ("T board, shoulder", "J1"), ("T board, elbow", "J2"), ("forearm board", "J3"), ("clamp board", "bench"))
def pieces():
    if not KEPT.exists():
        sys.path[:0] = [str(d.REPO / p) for p in ("Hardware/cables", "arm", "CAD", "sim")]; import importlib.util as u
        def load(n, f): s = u.spec_from_file_location(n, d.REPO / f); m = u.module_from_spec(s); s.loader.exec_module(m); return m
        D, C = load("cabledraw", "Hardware/cables/draw.py"), load("cablelist", "arm/cables.py"); on = dict(D.SECTIONS); text, there = C.load() if hasattr(C, "load") else __import__("tomllib").loads((d.REPO / "arm/cables.toml").read_text(encoding="utf-8")), None; import wiring
        try: looks = C.looks(text, wiring.load(), C.places(text, C.sorts(text, lambda *_: None)))
        except Exception as e: print("colours by name only:", type(e).__name__, e); looks = None
        by = lambda n: looks[n][1] if looks else "#c0392b" if "48 V" in n or n.startswith(("trunk", "tap", "clamp")) else "#2e8b57" if "CAN" in n else "#e0b020" if n.startswith("earth") else "#3a6fb0" if "camera" in n else "#8a8d96"
        out = []
        for f, L in D.files().items():
            base = f.replace("-skin", "").replace("-more", ""); out += [(on[base], n, t, np.array(p, float), by(n), "-skin" in f) for n, t, p in L]
        A.store(KEPT, out)
    return pickle.loads(KEPT.read_bytes())
def tube(p, r, sides=10):
    v, c, q = vtk.vtkPoints(), vtk.vtkCellArray(), vtk.vtkPolyData(); v.SetData(numpy_to_vtk(np.ascontiguousarray(p), deep=True)); c.InsertNextCell(len(p)); [c.InsertCellPoint(i) for i in range(len(p))]; q.SetPoints(v); q.SetLines(c); f = vtk.vtkTubeFilter(); f.SetInputData(q); f.SetRadius(r); f.SetNumberOfSides(sides); f.CappingOn(); f.Update(); return f.GetOutput(), vtk.vtkPolyData()
NAMED = dict(red=(.80, .20, .17), blue=(.20, .42, .74), green=(.18, .56, .32), yellow=(.90, .74, .16), orange=(.90, .50, .14), violet=(.50, .34, .74), purple=(.50, .34, .74), grey=(.56, .58, .62), black=(.16, .16, .18), white=(.90, .90, .90), brown=(.50, .34, .22), pink=(.88, .52, .66))
def rgb(c): return next((v for k, v in NAMED.items() if k in str(c).lower()), (.45, .47, .52))
GREY, PLUG, HOT = (.63, .64, .67), (.94, .92, .84), (.10, .78, .36)
def plugs():
    """Every plug on those cables as Hardware/cables/ends.py makes it: [(link, name, its cables, mesh)]; those of the tools and of the printed skin left out."""
    f = A.KEPT / "plugs.pkl"
    if not f.exists():
        sys.path[:0] = [str(d.REPO / q) for q in ("Hardware/cables", "arm", "CAD", "sim")]; import ends; A.store(f, [(q["on"], q["name"], [c for c, _ in q["cables"]], A._pack(d.solid(ends.solid(q)[0]))) for q in ends.plugs() if not q["tool"] and not q["skin"]])
    return [(on, n, c, A._unpack(m)) for on, n, c, m in pickle.loads(f.read_bytes()) if not n.startswith(("front camera", "fixed camera"))]          # those two cameras are not in the picture
def way(*names, laid={}):
    """One wire's way through several cables, one after the other, in the arm's place at zero."""
    import json; laid = laid or json.loads((d.REPO / "Hardware/cables/laid.json").read_text(encoding="utf-8")); return np.concatenate([np.array(laid[n]["wires"][0]["way"], float) for n in names])
ROUTE = ("CAN A, to J1", "CAN A, J1 to J2", "J2's CAN")                    # from the control board by the base's and the shoulder's board into the shoulder's motor
class Loom:
    """All the arm's cables with their plugs and our boards, as they are laid. One way through them stands out, in colour and with its plugs white; everything else is grey."""
    def __init__(self, route=ROUTE):
        self.route = route; self.it = [(f"wire {i}", tube(q, t / 2), on, n) for i, (on, n, t, q, c, skin) in enumerate(pieces()) if not skin]; self.hot = [(f"hot {i}", tube(q, 2.1), on, n) for i, (on, n, t, q, c, skin) in enumerate(pieces()) if n in route]
        self.plugs = [(f"plug {i}", m, on, c) for i, (on, n, c, m) in enumerate(plugs())]; self.boards = [(n, *A.board(n), on) for n, on in BOARDS]; self.way = way(*route); own = [(on, q) for on, n, t, q, c, skin in pieces() if n in route]; self.on = [own[int(np.argmin([np.linalg.norm(q - v, axis=1).min() for _, q in own]))][0] for v in self.way]; self.far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.way, axis=0), axis=1))]
    def put(self, s, at, alpha=1., colour=HOT, lit=True, links=("bench", "J1", "J2", "J3", "J4", "J5", "J6"), only=lambda n: True):
        a = lambda on, n="": alpha if on in links and only(n) else 0.
        for k, m, on, n in self.it: s.put(k, m, GREY, at[on], 0. if lit and n in self.route else a(on, n), .9)
        for k, m, on, n in self.hot: s.put(k, m, colour, at[on], a(on) if lit else 0., 1.2)
        for k, m, on, c in self.plugs: s.put(k, m, PLUG if lit and any(x in self.route for x in c) else GREY, at[on], a(on, c[0] if c else ""), 1.1)
        for n, m, M, on in self.boards: s.put("b " + n, m, (.16, .44, .26), at[on] @ M, a(on), 1.)
    def computer(self, s, alpha): s.put("computer", A.kept("computer", lambda: d.solid(d.solids.box((-280, 0, 3), (-177, 90.5, 38)))), (.30, .33, .40), None, alpha, 2.)
    def where(self, v, at=None):
        z = np.clip(v, 0, 1) * self.far[-1]; q = np.array([np.interp(z, self.far, self.way[:, i]) for i in range(3)]); return q if at is None else (at[self.on[min(int(np.searchsorted(self.far, z)), len(self.on) - 1)]] @ np.r_[q, 1])[:3]
Beat = Loom
def cam_back(k): a = np.radians(84 + 134 * k); return np.array([np.cos(a), np.sin(a), .16 + .36 * k])      # round the arm to where board, cable and motor are all in sight
if __name__ == "__main__":
    from PIL import Image; s = d.Stage(1920, 1080); a = A.Arm(skin=False); L = Loom(); at = A.links((0, -70, -66, 0, 30, 0)); W = Image.new("RGB", (1920, 2160)); A.bench(s)
    for n, m, c, on, kind in a.things: s.put(n, m, c, at[on], .25 if on in ("bench", "J1") and "J2" not in n else 1.)
    L.put(s, at)
    for k, (c, f, h) in enumerate((((-45, 0, 118), cam_back(1), 400), ((-20, -60, 30), (-.5, -1, .7), 190))): s.look(c, f, high=h); W.paste(Image.fromarray(s.shot()), (0, 1080 * k))
    W.save("look-wires.png")
