"""Pictures of the laid cables in the pale arm, out of their STEP files: picture.py <folder> [name ...]. A bend tighter than its least has a black ring round it."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import draw, lay

# name: the place it looks at, how many mm it shows from top to bottom, from which side
VIEWS = {"arm": ((225, 0, 165), 560, (-.35, -1, .5)), "base": ((20, -10, 60), 200, (.6, -1, .9)), "shoulder": ((20, -50, 180), 130, (-.3, -1, .35)), "elbow": ((255, 110, 195), 130, (-.4, 1, .5)),
         "forearm": ((383, 0, 189), 158, (-.35, -1, .45)), "wrist": ((545, -60, 190), 200, (.3, -1, .7)), "tool-flange": ((632, -20, 192), 75, (-1, -.55, .35))}
SIZE = (1800, 1200)


def actor(corners, three, colour, clear=1.0):
    m, points, cells = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray(); points.SetData(numpy_to_vtk(corners, deep=1))
    cells.SetData(3, numpy_to_vtkIdTypeArray(three.ravel().astype(np.int64), deep=1))
    m.SetPoints(points); m.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(m); n.SetFeatureAngle(35); n.Update(); p = vtk.vtkPolyDataMapper()
    p.SetInputData(n.GetOutput()); p.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(p); q = a.GetProperty()
    q.SetColor(*(c / 255 for c in colour)); q.SetOpacity(clear); q.SetAmbient(.35); q.SetDiffuse(.7); q.SetSpecular(.12); return a


def main(folder, only):
    import solids
    laid = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")); ren, win = vtk.vtkRenderer(), vtk.vtkRenderWindow()
    ren.SetBackground(1, 1, 1); win.SetOffScreenRendering(1); win.SetSize(*SIZE); win.SetMultiSamples(8); win.AddRenderer(ren)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(12)
    named = lambda f: {s["name"] for s in solids.bought_items.shapes(f)}; tools = set().union(*(named(f) for f in solids.bought_items.FITTINGS)) - named(("boards", "wired camera"))
    for n, s, _ in lay.things():
        if n.startswith("skin") or n in tools: continue
        board, hold = "board" in n and "carrier" not in n or n.startswith("contact block"), n.startswith("wire ")
        if "screw" not in n: corners, three = lay.mesh(s, .2); ren.AddActor(actor(corners, three, (70, 140, 95) if board else (110, 116, 130) if hold else (190, 194, 200), .22 if board else .5 if hold else .14)) if len(three) else None
    for f, *_ in draw.SECTIONS:         # as they lie in the files, in the order they were written
        solid = iter(solids.pieces(solids.step(lay.HERE / f"{f}.step")))
        for n, c in laid.items():
            for w in c["wires"]:
                for k, _ in draw.cut(lay.curve(w["way"])[0][::2]):
                    if draw.SECTIONS[draw.begins(FIRST[n]) if k is None else k][0] == f: ren.AddActor(actor(*lay.mesh(next(solid), .04), lay.H.SHADE[lay.H.harness()[n]["drawn"]]))
    for s in lay.ropes():
        mine = laid[s["cable"]]["wires"][COUNT.setdefault(s["cable"], 0)]; COUNT[s["cable"]] += 1
        y, bend, u = lay.curve(mine["way"]); k = int(np.where((u > 2) & (u < u[-1] - 2), bend, 0).argmax())
        if 1 / bend[k] / s["wire"] < lay.BENDS[s["skin"]][1] * .98:
            ring = vtk.vtkParametricTorus(); ring.SetRingRadius(s["d"] / 2 + .5); ring.SetCrossSectionRadius(.45)
            g = vtk.vtkParametricFunctionSource(); g.SetParametricFunction(ring); e = lay.unit(y[k + 1] - y[k - 1])
            x = lay.unit(np.cross(e, [.3, .2, .93])); z = np.cross(e, x)
            t = vtk.vtkTransform(); t.SetMatrix([*[v for r in range(3) for v in (x[r], z[r], e[r], y[k][r])], 0, 0, 0, 1])
            h = vtk.vtkTransformPolyDataFilter(); h.SetInputConnection(g.GetOutputPort()); h.SetTransform(t)
            p = vtk.vtkPolyDataMapper(); p.SetInputConnection(h.GetOutputPort()); p.ScalarVisibilityOff(); a = vtk.vtkActor()
            a.SetMapper(p); a.GetProperty().SetColor(0, 0, 0); a.GetProperty().SetAmbient(1); ren.AddActor(a)
    for name in only or VIEWS:
        at, tall, side = VIEWS[name]; c = ren.GetActiveCamera(); c.ParallelProjectionOn(); c.SetFocalPoint(*at)
        c.SetPosition(*(np.array(at) + 1500 * lay.unit(np.array(side, float)))); c.SetViewUp(0, 0, 1)
        c.SetParallelScale(tall / 2); ren.ResetCameraClippingRange(); win.Render()
        g = vtk.vtkWindowToImageFilter(); g.SetInput(win); g.ReadFrontBufferOff(); g.Update(); w = vtk.vtkPNGWriter()
        w.SetFileName(str(Path(folder) / f"{name}.png")); w.SetInputConnection(g.GetOutputPort()); w.Write()


FIRST, COUNT = {s["cable"]: s["way"][0][1] for s in lay.ropes()}, {}
if __name__ == "__main__":
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True); main(sys.argv[1], sys.argv[2:])
