"""Draws solids of the arm as the film's trial scene looks: flat colours, dark edges, white ground. Needs no Fusion.

A picture is a list of things: (mesh, colour, 4 x 4 pose). A mesh comes from load(STEP) or solid(shape); its edges are the CAD's own.
"""
import sys
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from where import KEEP, PARTS, REPO, WORK
sys.path.insert(0, str(REPO / "CAD"))
import solids, meshes                                           # noqa: E402
from OCP.BRep import BRep_Tool                                  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve                   # noqa: E402
from OCP.GCPnts import GCPnts_TangentialDeflection              # noqa: E402
from OCP.TopAbs import TopAbs_EDGE                              # noqa: E402
from OCP.TopExp import TopExp_Explorer                          # noqa: E402
from OCP.TopoDS import TopoDS                                   # noqa: E402
ALU, DARK, ORANGE, BLUE, GREEN, RED, STEEL = (.80, .82, .85), (.16, .17, .20), (.92, .52, .16), (.20, .42, .70), (.17, .58, .30), (.84, .20, .18), (.62, .65, .69)


def solid(shape, off=0.06):
    """A shape as triangles with its own edges as lines."""
    tri = meshes.triangles(shape, off, 0.2); p = tri.reshape(-1, 3)
    u, inv = np.unique(np.round(p, 4), axis=0, return_inverse=True); cells = inv.reshape(-1, 3)
    pd = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(u, deep=True)); pd.SetPoints(pts)
    ca = vtk.vtkCellArray(); ca.SetCells(len(cells), numpy_to_vtkIdTypeArray(np.c_[np.full(len(cells), 3), cells].ravel().astype(np.int64), deep=True)); pd.SetPolys(ca)
    lines, lp = vtk.vtkCellArray(), vtk.vtkPoints()
    x, had = TopExp_Explorer(shape, TopAbs_EDGE), []
    for f in solids.faces(shape):                    # a round face's own seam is no edge of the part
        y = TopExp_Explorer(f, TopAbs_EDGE)
        while y.More():
            e = TopoDS.Edge(y.Current()); y.Next()
            if BRep_Tool.IsClosed_s(e, f): had.append(e)
    while x.More():
        e = TopoDS.Edge(x.Current()); x.Next()
        if BRep_Tool.Degenerated_s(e) or any(e.IsSame(o) for o in had): continue
        had.append(e)
        c = GCPnts_TangentialDeflection(BRepAdaptor_Curve(e), 0.15, 0.05); n = c.NbPoints()
        lines.InsertNextCell(n)
        for k in range(1, n + 1): q = c.Value(k); lines.InsertCellPoint(lp.InsertNextPoint(q.X(), q.Y(), q.Z()))
    ed = vtk.vtkPolyData(); ed.SetPoints(lp); ed.SetLines(lines)
    return pd, ed


def load(path): return solid(solids.step(path))


class Stage:
    def __init__(self, w=1920, h=1080, ground=(1, 1, 1)):
        self.r, self.w = vtk.vtkRenderer(), vtk.vtkRenderWindow(); self.r.SetBackground(*ground)
        self.w.SetOffScreenRendering(1); self.w.SetSize(w, h); self.w.SetMultiSamples(8); self.w.AddRenderer(self.r)
        self.r.RemoveAllLights(); self.r.AutomaticLightCreationOff()
        for at, k in (((-.5, .9, 1.2), .62), ((.9, .1, .6), .22)):
            l = vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetPosition(*at); l.SetFocalPoint(0, 0, 0); l.SetIntensity(k); self.r.AddLight(l)
        self.seen = {}

    def put(self, name, mesh, colour, pose=None, alpha=1.0, line=2.2):
        """A thing in the picture; the same name again moves it."""
        if name not in self.seen:
            acts = []
            for pd, edge in ((mesh[0], False), (mesh[1], True)):
                if edge: m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
                else:
                    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(25); n.SplittingOn(); m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort())
                    m.SetResolveCoincidentTopologyToPolygonOffset(); m.SetRelativeCoincidentTopologyPolygonOffsetParameters(1.5, 1.5)
                a = vtk.vtkActor(); a.SetMapper(m); self.r.AddActor(a); acts.append(a)
            sil = vtk.vtkPolyDataSilhouette(); sil.SetInputData(mesh[0]); sil.SetCamera(self.r.GetActiveCamera()); sil.SetEnableFeatureAngle(0)
            sm = vtk.vtkPolyDataMapper(); sm.SetInputConnection(sil.GetOutputPort()); sa = vtk.vtkActor(); sa.SetMapper(sm); self.r.AddActor(sa); acts.append(sa)
            self.seen[name] = acts + [sil]
        f, e, s, sil = self.seen[name]; p = f.GetProperty(); p.SetColor(*colour); flat = getattr(self, "flat", 0.); p.SetAmbient(.42 + .58 * flat); p.SetDiffuse(.72 * (1 - flat)); p.SetSpecular(.0); p.SetOpacity(alpha)
        for a, k in ((e, line * .6), (s, line)): q = a.GetProperty(); q.SetColor(.10, .10, .12); q.SetLineWidth(k); q.LightingOff(); q.SetOpacity(alpha)
        t = vtk.vtkMatrix4x4(); M = np.eye(4) if pose is None else pose
        [t.SetElement(i, j, M[i, j]) for i in range(4) for j in range(4)]
        for a in (f, e, s): a.SetUserMatrix(t); a.SetVisibility(alpha > 0 and (line > 0 or a is f))
        tr = vtk.vtkTransform(); tr.SetMatrix(t); sil.SetProp3D(f)

    def look(self, at, frm, up=(0, 0, 1), high=150):
        c = self.r.GetActiveCamera(); c.ParallelProjectionOn(); c.SetFocalPoint(*at); c.SetPosition(*(np.array(at) + max(800, 2.2 * high) * np.array(frm) / np.linalg.norm(frm))); c.SetViewUp(*up); c.SetParallelScale(high / 2)

    def shot(self):
        self.r.ResetCameraClippingRange(); self.w.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(self.w); g.ReadFrontBufferOff(); g.Update(); i = g.GetOutput(); x, y, _ = i.GetDimensions()
        from vtk.util.numpy_support import vtk_to_numpy
        return vtk_to_numpy(i.GetPointData().GetScalars()).reshape(y, x, -1)[::-1, :, :3]

    def where(self, p):
        """Where a point of space lies in the picture, in pixels from the upper left."""
        c = vtk.vtkCoordinate(); c.SetCoordinateSystemToWorld(); c.SetValue(*p); x, y = c.GetComputedDoubleDisplayValue(self.r); return x, self.w.GetSize()[1] - y


def turn(axis, deg, at=(0, 0, 0)):
    a = np.array(axis, float); a /= np.linalg.norm(a); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); t = np.radians(deg)
    R = np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array(at) - R @ np.array(at); return M


def shift(x, y, z): M = np.eye(4); M[:3, 3] = (x, y, z); return M
