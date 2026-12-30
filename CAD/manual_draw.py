"""The assembly manual's pictures as line drawings, from the drawn parts themselves: `python CAD/manual.py draw`. It takes no other program than the ones the checks need.

What is there already is white with black edges, what a step adds is blue. Every border between two faces of a part is a line, a thin one where they pass into each other smoothly, as at a rounded rim. The camera is that of the step's view (`see` in arm/order.toml), without perspective.
"""

from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import vtk
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GeomAbs import GeomAbs_SurfaceType as KIND
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.collections import IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher as FacesOf
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

FINE = .08, .15                         # mm and radians: how far the triangles may lie off a curved face
SHARP = 28.0                            # degrees: faces that meet at more than this have an edge between them
PAPER, WHITE, BLUE, INK = (1, 1, 1), (1, 1, 1), (.38, .66, 1), (0, 0, 0)
GREY = (.42, .42, .42)                  # a border where one face passes smoothly into the next
LINE, THIN = 1.6, 1.0                   # px
OVER = 3                                # a picture is drawn so many times as large and then made smaller: a face steps back by less, so no hidden line shines through beside a round side
PALE, HIDDEN = .3, .6                   # how much of a wire's colour is left where something stands before it; mm: so far before its foremost side
LATER = .32                             # how dark the outline is of what is not there yet
LOST, NEAR, STEEP = 8, .02, 3                     # px: so much of a border without a line is a fault; mm: a face so little before it does not hide it; what slopes more is taken for a step from one face to another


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


def _one_surface(a, b):
    """Are two faces pieces of the same plane, cylinder, cone, ball or ring? Then their border is none that one could see."""
    if a.GetType() != b.GetType():
        return False
    near = lambda p, q: p.Distance(q) < 1e-3
    along = lambda p, q: p.IsParallel(q, 1e-3)
    match a.GetType():
        case KIND.GeomAbs_Plane:
            p, q = a.Plane(), b.Plane()
            return along(p.Axis().Direction(), q.Axis().Direction()) and p.Distance(q.Location()) < 1e-3
        case KIND.GeomAbs_Cylinder:
            p, q = a.Cylinder(), b.Cylinder()
            return abs(p.Radius() - q.Radius()) < 1e-3 and along(p.Axis().Direction(), q.Axis().Direction()) and line_off(p.Axis(), q.Location()) < 1e-3
        case KIND.GeomAbs_Cone:
            p, q = a.Cone(), b.Cone()
            return abs(abs(p.SemiAngle()) - abs(q.SemiAngle())) < 1e-4 and near(p.Apex(), q.Apex()) and along(p.Axis().Direction(), q.Axis().Direction())
        case KIND.GeomAbs_Sphere:
            p, q = a.Sphere(), b.Sphere()
            return abs(p.Radius() - q.Radius()) < 1e-3 and near(p.Location(), q.Location())
        case KIND.GeomAbs_Torus:
            p, q = a.Torus(), b.Torus()
            return max(abs(p.MajorRadius() - q.MajorRadius()), abs(p.MinorRadius() - q.MinorRadius())) < 1e-3 and near(p.Location(), q.Location()) and along(p.Axis().Direction(), q.Axis().Direction())
    return False


def line_off(axis, point):
    """How far a point lies beside an axis."""
    d, v = axis.Direction(), np.array([getattr(point, k)() - getattr(axis.Location(), k)() for k in "XYZ"])
    return float(np.linalg.norm(np.cross(v, (d.X(), d.Y(), d.Z()))))


@lru_cache(maxsize=None)
def borders(name):
    """The borders between the faces of a thing, each a row of points, and whether the two meet at an angle there or pass smoothly into each other.
    Left out is what no drawing shows: the seam of a round face, and a border inside one and the same surface. A wire is one round thing, however many pieces its bends have."""
    import manual
    import solids
    _mesh(name)                                                             # the triangles the points are taken from
    out = []
    for shape in manual.shapes_of(name):
        beside, seen = FacesOf(), {}
        TopExp.MapShapesAndAncestors_s(shape, TopAbs_EDGE, TopAbs_FACE, beside)
        for i in range(1, beside.Extent() + 1):
            edge, faces = TopoDS.Edge(beside.FindKey(i)), [TopoDS.Face(f) for f in beside.FindFromIndex(i)]
            if BRep_Tool.Degenerated_s(edge) or len(faces) == 2 and faces[0].IsSame(faces[1]):
                continue
            points, leans = None, []
            for f in faces:
                if hash(f) not in seen:
                    seen[hash(f)] = _face(f)
                t, at, corners, normals = seen[hash(f)]
                if t is None or not (row := BRep_Tool.PolygonOnTriangulation_s(edge, t, at)):
                    continue
                nodes = [row.Node(k) - 1 for k in range(1, row.NbNodes() + 1)]
                points = corners[nodes]
                leans.append([normals.get(p if p[0] < p[1] else p[::-1]) for p in zip(nodes, nodes[1:])])
            if points is None:
                continue
            turns = [abs(x @ y) for x, y in zip(*leans) if x is not None and y is not None] if len(leans) == 2 else []
            if not turns or np.degrees(np.arccos(min(min(turns), 1))) > SHARP:
                out.append((points, True))
            elif not solids.bought_items.is_wire(name) and not _one_surface(*map(BRepAdaptor_Surface, faces)):
                out.append((points, False))
    return out


def _face(f):
    """A face's triangles: they themselves, where they are, their corners in mm, and for each of their sides (the lower number first) the way the triangle at it looks."""
    at = TopLoc_Location()
    t = BRep_Tool.Triangulation_s(f, at)
    if t is None:
        return None, at, None, None
    corners = np.array([(p.X(), p.Y(), p.Z()) for p in (t.Node(k).Transformed(at.Transformation()) for k in range(1, t.NbNodes() + 1))])
    three = np.array([t.Triangle(j).Get() for j in range(1, t.NbTriangles() + 1)]) - 1
    n = np.cross(corners[three[:, 1]] - corners[three[:, 0]], corners[three[:, 2]] - corners[three[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return t, at, corners, {(a, b) if a < b else (b, a): n[j] for j, (p, q, r) in enumerate(three.tolist()) for a, b in ((p, q), (q, r), (r, p))}


def _lines(rows):
    """Rows of points as lines to draw."""
    data, points, cells = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
    if rows:
        points.SetData(numpy_to_vtk(np.concatenate(rows), deep=1))
        k = 0
        for r in rows:
            cells.InsertNextCell(len(r))
            for i in range(len(r)):
                cells.InsertCellPoint(k + i)
            k += len(r)
    data.SetPoints(points)
    data.SetLines(cells)
    return data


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
    edges, smooth, outline = vtk.vtkTransformPolyDataFilter(), vtk.vtkTransformPolyDataFilter(), vtk.vtkPolyDataSilhouette()
    for source, kind in ((edges, True), (smooth, False)):
        source.SetInputData(_lines([row for row, sharp in borders(name) if sharp == kind]))
        source.SetTransform(move)
    outline.SetInputConnection(moved.GetOutputPort())
    outline.SetCamera(camera)
    outline.SetDirectionToCameraVector()
    outline.SetEnableFeatureAngle(0)
    for source, colour in ((round_, BLUE if blue else WHITE), (smooth, GREY), (edges, INK), (outline, INK)):
        mapper, actor = vtk.vtkPolyDataMapper(), vtk.vtkActor()
        mapper.SetInputConnection(source.GetOutputPort())
        mapper.ScalarVisibilityOff()
        actor.SetMapper(mapper)
        look = actor.GetProperty()
        look.SetColor(*colour)
        flat = source is not round_ or not blue
        look.SetAmbient(1 if flat else .55)
        look.SetDiffuse(0 if flat else .5)
        look.SetLineWidth(OVER * (THIN if source is smooth else LINE))
        if source is round_:                                                # the lines lie on the faces: these step back a little
            mapper.SetResolveCoincidentTopologyToPolygonOffset()
            mapper.SetRelativeCoincidentTopologyPolygonOffsetParameters(1, 1)
        yield "face" if source is round_ else "grey" if source is smooth else "ink", actor


def _tube(line, thick, colour, camera):
    """A wire as it lies: its round side and its outline."""
    tube, around, outline = vtk.vtkTubeFilter(), vtk.vtkTriangleFilter(), vtk.vtkPolyDataSilhouette()
    tube.SetInputData(_lines([line]))
    tube.SetRadius(thick / 2)
    tube.SetNumberOfSides(20)
    tube.CappingOn()
    around.SetInputConnection(tube.GetOutputPort())                         # it comes in strips, and an outline is looked for between triangles
    outline.SetInputConnection(around.GetOutputPort())
    outline.SetCamera(camera)
    outline.SetDirectionToCameraVector()
    outline.SetEnableFeatureAngle(0)
    for source, paint, wide in ((around, colour, 0), (outline, GREY if min(colour) == 1 else INK, THIN if min(colour) == 1 else LINE)):
        mapper, actor = vtk.vtkPolyDataMapper(), vtk.vtkActor()
        mapper.SetInputConnection(source.GetOutputPort())
        mapper.ScalarVisibilityOff()
        actor.SetMapper(mapper)
        look = actor.GetProperty()
        look.SetColor(*paint)
        look.SetAmbient(1 if wide or min(colour) == 1 else .7)
        look.SetDiffuse(0 if wide or min(colour) == 1 else .4)
        look.SetLineWidth(OVER * max(wide, .1))
        if source is around:
            mapper.SetResolveCoincidentTopologyToPolygonOffset()
            mapper.SetRelativeCoincidentTopologyPolygonOffsetParameters(1, 1)
        yield actor


def draw(p, view, size, to):
    """One picture, and beside it where its camera stood. The wires that the step is about come into a picture of their own, clear where none is and pale where something hides one."""
    away, up, middle, tall = np.array(view["direction"]), np.array(view["up"]), np.array(view["target_mm"]), view["extents"] * 10
    scene, camera, window = vtk.vtkRenderer(), vtk.vtkCamera(), vtk.vtkRenderWindow()
    scene.SetBackground(*PAPER)
    camera.ParallelProjectionOn()
    camera.SetFocalPoint(*middle)
    camera.SetPosition(*(middle + away * 3000))
    camera.SetViewUp(*up)
    camera.SetParallelScale(tall / 2)
    scene.SetActiveCamera(camera)
    actors = []
    for n in dict.fromkeys([*p["old"], *p["new"]]):
        for kind, actor in _actors(n, p["new"].get(n, np.zeros(3)), n in p["blue"], camera):
            scene.AddActor(actor)
            actors.append((kind, actor))
    for n in p["ghost"]:                                                    # what comes later and takes the wires' ends
        for kind, actor in _actors(n, np.zeros(3), False, camera):
            scene.AddActor(actor)
            actors.append(("later " + kind, actor))
    for colour, thick, line in p["wires"]:                                  # those of earlier steps are white, with an outline, and hide none that the step is about
        for kind, actor in zip(("wire", "wire ink") if colour else ("laid", "laid ink"), _tube(line, thick, [c / 255 for c in colour] if colour else WHITE, camera)):
            scene.AddActor(actor)
            actors.append((kind, actor))
    window.SetOffScreenRendering(1)
    window.SetSize(*(OVER * k for k in size))
    window.SetMultiSamples(0)
    window.AddRenderer(scene)
    scene.ResetCameraClippingRange()
    near, far = camera.GetClippingRange()

    def shot(*kinds):
        """The picture with these kinds of actors only, and how high above the point it looks at the foremost of them stands at each px, mm."""
        for kind, actor in actors:
            actor.SetVisibility(kind in kinds)
        window.Render()
        out = []
        for depth in (False, True):
            grab = vtk.vtkWindowToImageFilter()
            grab.SetInput(window)
            if depth:
                grab.SetInputBufferTypeToZBuffer()
            grab.ReadFrontBufferOff()
            grab.Update()
            wide, high, _ = grab.GetOutput().GetDimensions()
            out.append(vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(high, wide, -1)[::-1])
        z = out[1][:, :, 0]
        return out[0][:, :, :3].astype(np.uint8), np.where(z < 1, 3000 - near - z * (far - near), -9999).astype(np.float32)

    bare, above = shot("face")
    image = np.minimum(shot("face", "laid", "ink")[0], shot("face", "laid", "grey", "laid ink")[0])     # apart, or a grey line covers the black one it runs beside
    from PIL import Image
    if p["ghost"]:                                                          # its lines lie over the picture, pale, and hide nothing of it
        lines, high = shot("later face", "later ink")
        ink = (255 - lines.min(axis=2)) / 255.0 * LATER * (high > above - HIDDEN)
        image = (image * (1 - ink[..., None])).astype(np.uint8)
    Image.fromarray(image).reduce(OVER).save(to)
    if any(colour for colour, *_ in p["wires"]):
        wires, high = shot("wire", "wire ink")
        clear = np.where(high < -9000, 0.0, np.where(above > high + HIDDEN, PALE, 1.0))[..., None]
        clear[(high < -9000) & (wires.max(axis=2) < 200)] = 1.0             # its outline
        Image.fromarray(np.concatenate([wires, (clear * 255).astype(np.uint8)], axis=2), "RGBA").convert("RGBa").reduce(OVER).convert("RGBA").save(to.with_name(to.name + ".wires.png"))
    right = np.cross(up, away) / np.linalg.norm(np.cross(up, away))
    if lost := _lost(p, shot("face", "laid")[0], image, np.maximum(above, shot("laid")[1]), np.array([right, np.cross(away, right), away]), middle, OVER * size[1] / tall):
        raise SystemExit(f"{p['name']}: a border that can be seen has no line: " + "; ".join(lost))
    window.Finalize()
    to.with_name(to.name + ".json").write_text(json.dumps(dict(target_mm=middle.tolist(), right=right.tolist(), up=np.cross(away, right).tolist(), px_per_mm=size[1] / tall, size=list(size))), encoding="utf-8")


def _lost(p, bare, image, above, axes, middle, scale):
    """The borders that can be seen in a picture, still at its large size, and have no line there, in words. Seen: no face stands before the border, at its px or at one beside it; on a face that slopes away the px beside it stand higher
    by as much as it slopes. A line: the picture is darker there than without lines."""
    from scipy import ndimage
    high, wide = above.shape
    inked = ndimage.maximum_filter((bare.astype(int) - image).max(axis=2) > 25, 2 * OVER + 1)
    front, back = ndimage.maximum_filter(above, 3), ndimage.minimum_filter(above, 3)
    before = np.where(front - back < STEEP * 2 / scale, back, front)        # one face, or the rim of one before another
    out = []
    for n in dict.fromkeys([*p["old"], *p["new"]]):
        for row, _ in borders(n):
            q = (row + p["new"].get(n, np.zeros(3)) - middle) @ axes.T
            at = np.column_stack([wide / 2 + q[:, 0] * scale, high / 2 - q[:, 1] * scale, q[:, 2]])
            far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(at[:, :2], axis=0).T))])
            if far[-1] < LOST * OVER:
                continue
            at = np.column_stack([np.interp(np.arange(0, far[-1], .5), far, k) for k in at.T])
            x, y = at[:, 0].astype(int), at[:, 1].astype(int)
            inside = (x > 2) & (x < wide - 3) & (y > 2) & (y < high - 3)
            x, y, z = x[inside], y[inside], at[inside, 2]
            gone = (z > before[y, x] - NEAR) & (back[y, x] > -9000) & ~inked[y, x]
            longest = _longest(gone) / 2 / OVER
            if longest >= LOST:
                k = int(np.argmax(gone))
                out.append(f"{n}, {longest:.0f} px at {x[k] // OVER}, {y[k] // OVER}")
    return out


def _longest(row):
    """The longest run of trues."""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
    return int((edge[1::2] - edge[::2]).max(initial=0))
