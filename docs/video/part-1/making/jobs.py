"""The simulated jobs of out/software (film, lock): every block with its parts, names and colours, and where each stands at each picture."""
import json, pickle, sys, pathlib, numpy as np, vtk, draw as d, arm3d as A
from where import JOBS as S
def light(shape, off=.15, angle=34):
    """Triangles and only the sharp edges between them: for the large blocks, whose own edges take minutes."""
    import meshes; from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray; p = meshes.triangles(shape, off, .35).reshape(-1, 3); u, inv = np.unique(np.round(p, 3), axis=0, return_inverse=True); c = inv.reshape(-1, 3); c = c[(c[:, 0] != c[:, 1]) & (c[:, 1] != c[:, 2]) & (c[:, 0] != c[:, 2])]; m, q, k = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray(); q.SetData(numpy_to_vtk(u, deep=True)); m.SetPoints(q); k.SetCells(len(c), numpy_to_vtkIdTypeArray(np.c_[np.full(len(c), 3), c].ravel().astype(np.int64), deep=True)); m.SetPolys(k); e = vtk.vtkFeatureEdges(); e.SetInputData(m); e.SetFeatureAngle(angle); e.NonManifoldEdgesOff(); e.BoundaryEdgesOn(); e.ColoringOff(); e.Update(); return m, e.GetOutput()
def parts(step):
    """[(name, colour, mesh)] of a STEP file, each solid with its name and its colour."""
    step = pathlib.Path(step); f = A.KEPT / ("step " + "-".join(step.parts[-4:]).replace(" ", "_").replace(",", "") + ".pkl")
    if not f.exists() or f.stat().st_mtime < step.stat().st_mtime:
        from OCP.STEPCAFControl import STEPCAFControl_Reader; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString; from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf, XCAFDoc_ColorGen, XCAFDoc_ShapeTool; from OCP.TDataStd import TDataStd_Name; from OCP.Quantity import Quantity_Color; from OCP.TopLoc import TopLoc_Location
        import OCP.TDF as TDF; Seq = getattr(TDF, "TDF_LabelSequence", None)
        if Seq is None: from OCP.collections import Sequence_TDF_Label as Seq
        doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf")); r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True); r.ReadFile(str(step)); r.Transfer(doc); st, ct = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main()); out = []
        def name(l): a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"
        def colour(l, s):
            c = Quantity_Color()
            for k in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
                if ct.GetColor_s(l, k, c) if hasattr(ct, "GetColor_s") else ct.GetColor(l, k, c): return tuple(float(v) ** (1 / 2.2) for v in (c.Red(), c.Green(), c.Blue()))
                if s is not None and ct.GetColor(s, k, c): return tuple(float(v) ** (1 / 2.2) for v in (c.Red(), c.Green(), c.Blue()))
        def walk(l, loc, up):
            import OCP.TDF as T
            if XCAFDoc_ShapeTool.IsAssembly_s(l):
                q = Seq(); XCAFDoc_ShapeTool.GetComponents_s(l, q); [walk(q.Value(i), loc, up or colour(l, None)) for i in range(1, q.Length() + 1)]; return
            if XCAFDoc_ShapeTool.IsReference_s(l):
                ref = T.TDF_Label(); XCAFDoc_ShapeTool.GetReferredShape_s(l, ref); here = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); c = colour(l, None) or up
                if XCAFDoc_ShapeTool.IsAssembly_s(ref): q = Seq(); XCAFDoc_ShapeTool.GetComponents_s(ref, q); [walk(q.Value(i), here, c) for i in range(1, q.Length() + 1)]
                else: s = XCAFDoc_ShapeTool.GetShape_s(ref); out.append((name(ref), c or colour(ref, s), s.Moved(here)))
                return
            s = XCAFDoc_ShapeTool.GetShape_s(l); out.append((name(l), colour(l, s) or up, s.Moved(loc)))
        q = Seq(); st.GetFreeShapes(q); [walk(q.Value(i), TopLoc_Location(), None) for i in range(1, q.Length() + 1)]
        A.store(f, [(n, c, A._pack(light(s) if step.stat().st_size > 3e6 else d.solid(s))) for n, c, s in out])
    import re; told = lambda n: (lambda m: tuple(float(v) for v in m.groups()) if m else d.ALU if "metal" in n else (.24, .25, .28) if "screws" in n else None)(re.search(r"colour (\S+) (\S+) (\S+)", n))
    return [(n, told(n) or c or (.7, .7, .72), A._unpack(m)) for n, c, m in pickle.loads(f.read_bytes())]
BRASS = (.86, .66, .27)
CLEAR = lambda b, n: .42 if "lid" in n else .5 if b == "cup" else .6 if "brass" in n else None                    # funnels and cup one can see through, as in the film of the whole job
class Job:
    def __init__(self, folder, blocks=None, skip=lambda block, name: False):
        h = S / folder; s = json.loads((h / "scene.json").read_text(encoding="utf-8")); self.scene, self.frames = s, s["frames"]; self.it = [(f"{folder} {b} {i}", m, BRASS if "brass" in n else c, b, n) for b, f in s["blocks"].items() if blocks is None or b in blocks for i, (n, c, m) in enumerate(parts(h / f)) if not skip(b, n)]
    def middle(self, b, i, top=False):
        """The middle of a block where it stands at picture i."""
        B = np.array([m[0].GetBounds() for _, m, _, x, _ in self.it if x == b]); lo, hi = B[:, ::2].min(0), B[:, 1::2].max(0); return (self.place(b, i) @ np.r_[(lo + hi) / 2, 1])[:3]
    def place(self, b, i):
        i = min(max(i, 0), len(self.frames) - 1); a, e = self.frames[int(i)]["places"].get(b), self.frames[min(int(i) + 1, len(self.frames) - 1)]["places"].get(b)
        if a is None: return np.eye(4)
        k = i - int(i); M = np.eye(4); M[:3] = np.array(a) * (1 - k) + np.array(e or a) * k
        if k: u, _, v = np.linalg.svd(M[:3, :3]); M[:3, :3] = u @ v
        return M
    def put(self, stage, i, alpha=1., hide=lambda b, n: False, base=None, line=1.8, look=lambda b, n, c: c, show=lambda b, n: None):
        at = {}
        for k, m, c, b, n in self.it:
            if b not in at: at[b] = self.place(b, i) if base is None else base @ self.place(b, i)
            a = 0. if hide(b, n) else show(b, n); stage.put(k, m, look(b, n, c), at[b], alpha if a is None else a, line)
        return at
if __name__ == "__main__":
    import time
    for f in sys.argv[1:]:
        t = time.time(); p = parts(S / f); print(f, len(p), "parts", round(time.time() - t, 1), "s:", [(n, tuple(round(v, 2) for v in c)) for n, c, _ in p][:60])
