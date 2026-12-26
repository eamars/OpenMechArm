"""The assembly manual's pictures as line drawings, from the drawn parts themselves: `python CAD/manual.py draw`. It takes no other program than the ones the checks need.

What is there already is white with black edges, what a step adds is blue. The camera is that of the step's view (`see` in arm/order.toml), without perspective.
"""

from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import vtk
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

FINE = .08, .15                         # mm and radians: how far the triangles may lie off a curved face
SHARP = 28.0                            # degrees: faces that meet at more than this have an edge between them
PAPER, WHITE, BLUE, INK = (1, 1, 1), (1, 1, 1), (.38, .66, 1), (0, 0, 0)
LINE = 1.6                              # px


@lru_cache(maxsize=None)
def _mesh(name):
    """A thing's surface in triangles, its corners shared, so that an edge is where two faces meet at an angle."""
    import manual
    points, triangles, k = [], [], 0
    for shape in manual.shapes_of(name):
        BRepMesh_IncrementalMesh(shape, FINE[0], False, FINE[1])
        faces = TopExp_Explorer(shape, TopAbs_FACE)
        while faces.More():
            at = TopLoc_Location()
            t = BRep_Tool.Triangulation_s(TopoDS.Face(faces.Current()), at)
            faces.Next()
            if t is None:
                continue
            points += [(p.X(), p.Y(), p.Z()) for p in (t.Node(i).Transformed(at.Transformation()) for i in range(1, t.NbNodes() + 1))]
            triangles += [tuple(k + i - 1 for i in t.Triangle(j).Get()) for j in range(1, t.NbTriangles() + 1)]
            k += t.NbNodes()
    data, cells, corners = vtk.vtkPolyData(), vtk.vtkCellArray(), vtk.vtkPoints()
    corners.SetData(numpy_to_vtk(np.array(points, float), deep=1))
    cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(np.column_stack([np.full(len(triangles), 3), np.array(triangles, np.int64)]).ravel().astype(np.int64), deep=1))
    data.SetPoints(corners)
    data.SetPolys(cells)
    clean = vtk.vtkCleanPolyData()
    clean.SetInputData(data)
    clean.ToleranceIsAbsoluteOn()
    clean.SetAbsoluteTolerance(1e-3)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(clean.GetOutputPort())
    normals.SplittingOff()
    normals.ConsistencyOn()
    normals.AutoOrientNormalsOn()
    normals.Update()
    return normals.GetOutput()


def _actors(name, off, blue, camera):
    """The faces of a thing, its edges, and its outline as it is seen from the camera."""
    move = vtk.vtkTransform()
    move.Translate(*off)
    moved = vtk.vtkTransformPolyDataFilter()
    moved.SetInputData(_mesh(name))
    moved.SetTransform(move)
    round_ = vtk.vtkPolyDataNormals()
    round_.SetInputConnection(moved.GetOutputPort())
    round_.SetFeatureAngle(SHARP)
    edges, outline = vtk.vtkFeatureEdges(), vtk.vtkPolyDataSilhouette()
    edges.SetInputConnection(moved.GetOutputPort())
    edges.SetFeatureAngle(SHARP)
    edges.BoundaryEdgesOff()
    edges.NonManifoldEdgesOff()
    outline.SetInputConnection(moved.GetOutputPort())
    outline.SetCamera(camera)
    outline.SetDirectionToCameraVector()
    outline.SetEnableFeatureAngle(0)
    for source, colour in ((round_, BLUE if blue else WHITE), (edges, INK), (outline, INK)):
        mapper, actor = vtk.vtkPolyDataMapper(), vtk.vtkActor()
        mapper.SetInputConnection(source.GetOutputPort())
        mapper.ScalarVisibilityOff()
        actor.SetMapper(mapper)
        look = actor.GetProperty()
        look.SetColor(*colour)
        flat = source is not round_ or not blue
        look.SetAmbient(1 if flat else .55)
        look.SetDiffuse(0 if flat else .5)
        look.SetLineWidth(LINE)
        if source is round_:                                                # the lines lie on the faces: these step back a little
            mapper.SetResolveCoincidentTopologyToPolygonOffset()
            mapper.SetRelativeCoincidentTopologyPolygonOffsetParameters(1.5, 1.5)
        yield actor


def draw(p, view, size, to):
    """One picture, and beside it where its camera stood."""
    away, up, middle, tall = np.array(view["direction"]), np.array(view["up"]), np.array(view["target_mm"]), view["extents"] * 10
    scene, camera, window = vtk.vtkRenderer(), vtk.vtkCamera(), vtk.vtkRenderWindow()
    scene.SetBackground(*PAPER)
    camera.ParallelProjectionOn()
    camera.SetFocalPoint(*middle)
    camera.SetPosition(*(middle + away * 3000))
    camera.SetViewUp(*up)
    camera.SetParallelScale(tall / 2)
    scene.SetActiveCamera(camera)
    for n in dict.fromkeys([*p["old"], *p["new"]]):
        for actor in _actors(n, p["new"].get(n, np.zeros(3)), n in p["blue"], camera):
            scene.AddActor(actor)
    window.SetOffScreenRendering(1)
    window.SetSize(*size)
    window.SetMultiSamples(8)
    window.AddRenderer(scene)
    scene.ResetCameraClippingRange()
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.ReadFrontBufferOff()
    grab.Update()
    image = grab.GetOutput()
    wide, high, _ = image.GetDimensions()
    deep = vtk.vtkWindowToImageFilter()                                     # how high above the point it looks at the foremost face stands, mm, at every other px
    deep.SetInput(window)
    deep.SetInputBufferTypeToZBuffer()
    deep.ReadFrontBufferOff()
    deep.Update()
    near, far = camera.GetClippingRange()
    z = vtk_to_numpy(deep.GetOutput().GetPointData().GetScalars()).reshape(high, wide)[::-1][::2, ::2]
    np.savez_compressed(to.with_name(to.name + ".npz"), above=np.where(z < 1, 3000 - near - z * (far - near), -9999).astype(np.float32))
    from PIL import Image
    Image.fromarray(vtk_to_numpy(image.GetPointData().GetScalars()).reshape(high, wide, -1)[::-1, :, :3]).save(to)
    window.Finalize()
    right = np.cross(up, away) / np.linalg.norm(np.cross(up, away))
    to.with_name(to.name + ".json").write_text(json.dumps(dict(target_mm=middle.tolist(), right=right.tolist(), up=np.cross(away, right).tolist(), px_per_mm=size[1] / tall, size=list(size))), encoding="utf-8")
