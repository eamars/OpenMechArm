"""The drawn parts as solids, outside Fusion: read from their STEP files, for the checks.

Everything is in the arm's frame and zero pose, in millimetres, as the STEP files are.
"""

from __future__ import annotations

import math
import sys
import tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeSphere
from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
from OCP.GeomLProp import GeomLProp_SLProps
from OCP.IntTools import IntTools_FClass2d
from OCP.gp import gp_Ax2, gp_Dir, gp_Lin, gp_Pnt, gp_Trsf, gp_Vec, gp_Pnt2d
from OCP.GProp import GProp_GProps
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

CAD = Path(__file__).resolve().parent
REPO = CAD.parent
sys.path.append(str(REPO / "arm"))
import bought as bought_items  # noqa: E402


def pnt(v):
    return gp_Pnt(*(float(x) for x in v))


def direction(v):
    return gp_Dir(*(float(x) for x in v))


def step(path):
    reader = STEPControl_Reader()
    sys.audit("open", str(path), "r", 0)                 # for arm/noted.py: the library opens it past Python
    if int(reader.ReadFile(str(path))) != 1:
        raise FileNotFoundError(f"cannot read {path}")
    reader.TransferRoots()
    return reader.OneShape()


def box(low, high):
    return BRepPrimAPI_MakeBox(pnt(low), pnt(high)).Shape()


def cylinder(a, b, d):
    a, b = np.array(a, float), np.array(b, float)
    return BRepPrimAPI_MakeCylinder(gp_Ax2(pnt(a), direction(b - a)), d / 2, float(np.linalg.norm(b - a))).Shape()


def block(at, axes, size):
    """A box of any direction: its centre, its own x, y, z as columns, its size along them."""
    corner = np.array(at) - axes @ np.array(size) / 2
    return BRepPrimAPI_MakeBox(gp_Ax2(pnt(corner), direction(axes[:, 2]), direction(axes[:, 0])), *(float(v) for v in size)).Shape()


def wire(points, d):
    """A round wire along points, in pieces: its straight stretches, and a ball at each corner."""
    return [cylinder(a, b, d) for a, b in zip(points, points[1:])] + [BRepPrimAPI_MakeSphere(pnt(p), d / 2).Shape() for p in points[1:-1]]


def volume(shape):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    return g.Mass()


def common(a, b):
    """The volume two solids share, mm³."""
    return volume(BRepAlgoAPI_Common(a, b).Shape())


def cut(a, b):
    return BRepAlgoAPI_Cut(a, b).Shape()


def placed(shape, pose):
    """A shape drawn in a frame of its own, put where that frame lies: a 4 x 4 pose."""
    return BRepBuilderAPI_Transform(shape, move(pose), True).Shape()


def move(pose):
    t = gp_Trsf()
    t.SetValues(*(float(v) for v in pose[:3].ravel()))
    return t


def moved(shape, by):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(*(float(x) for x in by)))
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def faces(shape):
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        yield TopoDS.Face(e.Current())
        e.Next()


class Probe:
    """Asks one solid where its metal is."""

    def __init__(self, shape):
        self.shape = shape
        self._inside = BRepClass3d_SolidClassifier(shape)
        self._ray = IntCurvesFace_ShapeIntersector()
        self._ray.Load(shape, 1e-6)

    def metal(self, p):
        self._inside.Perform(pnt(p), 1e-6)
        return self._inside.State() == TopAbs_IN

    def free(self, p, d):
        """Nothing of the solid lies from p outward along d."""
        self._ray.Perform(gp_Lin(pnt(p), direction(d)), 0, 1e4)
        return self._ray.NbPnt() == 0

    def beside(self, p, d, radius):
        """How far along d the solid still stands within `radius` of the line from p: what a tool holder of
        that radius has to stay clear of."""
        d = np.array(d, float) / np.linalg.norm(d)
        u = np.cross(d, [1, 0, 0] if abs(d[0]) < .9 else [0, 1, 0])
        u, far = u / np.linalg.norm(u), 0.0
        v = np.cross(d, u)
        for r in (radius / 3, radius * 2 / 3, radius):
            for k in range(16):
                a = 2 * math.pi * k / 16
                self._ray.Perform(gp_Lin(pnt(p + r * (u * math.cos(a) + v * math.sin(a)) + .01 * d), direction(d)), 0, 1e4)
                far = max([far] + [self._ray.WParameter(i) for i in range(1, self._ray.NbPnt() + 1)])
        return far

    def samples(self, face, nu=7, nv=5):
        """(point, outward direction) at a grid of places on a face."""
        s, surface, out = BRepAdaptor_Surface(face), BRep_Tool.Surface_s(face), []
        inside = IntTools_FClass2d(face, 1e-6)            # the grid covers the box round the face
        u0, u1, v0, v1 = s.FirstUParameter(), s.LastUParameter(), s.FirstVParameter(), s.LastVParameter()
        for i in range(nu):
            for k in range(nv):
                u, v = u0 + (u1 - u0) * (i + .5) / nu, v0 + (v1 - v0) * (k + .5) / nv
                props = GeomLProp_SLProps(surface, u, v, 1, 1e-6)
                if inside.Perform(gp_Pnt2d(u, v)) != TopAbs_IN or not props.IsNormalDefined():
                    continue
                n, p = props.Normal(), s.Value(u, v)
                normal = np.array([n.X(), n.Y(), n.Z()]) * (-1 if face.Orientation() == TopAbs_REVERSED else 1)
                point = np.array([p.X(), p.Y(), p.Z()])
                if self.metal(point - .05 * normal) and not self.metal(point + .05 * normal):
                    out.append((point, normal))
        return out

    def inside_edges(self):
        """Every sharp edge where two faces meet in an inside corner: (its middle, the two outward directions there, its length)."""
        shared, out = {}, []                                    # the faces at each edge, known by its middle and length
        for f in faces(self.shape):
            e = TopExp_Explorer(f, TopAbs_EDGE)
            while e.More():
                c = BRepAdaptor_Curve(TopoDS.Edge(e.Current()))
                e.Next()
                t0, t1 = c.FirstParameter(), c.LastParameter()
                along = [np.array([p.X(), p.Y(), p.Z()]) for p in (c.Value(t0 + (t1 - t0) * k / 8) for k in range(9))]
                long = sum(np.linalg.norm(b - a) for a, b in zip(along, along[1:]))
                shared.setdefault((*along[4].round(2), round(long, 1)), (along[4], long, []))[2].append(f)
        for p, long, two in shared.values():
            n = []
            if len(two) != 2 or long < 1.0:
                continue
            for f in two:
                surface = BRep_Tool.Surface_s(f)
                u, v = GeomAPI_ProjectPointOnSurf(pnt(p), surface).LowerDistanceParameters()
                q = GeomLProp_SLProps(surface, u, v, 1, 1e-6).Normal()
                n.append(np.array([q.X(), q.Y(), q.Z()]) * (-1 if f.Orientation() == TopAbs_REVERSED else 1))
            if abs(n[0] @ n[1]) < .98 and self.metal(p + .05 * (n[0] - n[1])) and self.metal(p + .05 * (n[1] - n[0])):
                out.append((p, n[0], n[1], long))
        return out

    def outside_edges(self, least):
        """Every edge that somewhere is an outside one whose two faces' directions differ by more than `least` degrees:
        (the edge, such a point on it, a function that says whether it is so at another point of it)."""
        shared, out = {}, []
        for f in faces(self.shape):
            e = TopExp_Explorer(f, TopAbs_EDGE)
            while e.More():
                edge = TopoDS.Edge(e.Current())
                e.Next()
                c = BRepAdaptor_Curve(edge)
                t0, t1 = c.FirstParameter(), c.LastParameter()
                along = [c.Value(t0 + (t1 - t0) * k / 8) for k in (4, 2, 6, 1, 7, 3, 5)]
                ends = tuple(sorted((round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2)) for p in (c.Value(t0), c.Value(t1), c.Value((t0 + t1) / 2))))
                shared.setdefault(ends, (edge, along, []))[2].append(f)

        def sharp(two, p):
            n = []
            for f in two:
                surface = BRep_Tool.Surface_s(f)
                u, v = GeomAPI_ProjectPointOnSurf(p, surface).LowerDistanceParameters()
                q = GeomLProp_SLProps(surface, u, v, 1, 1e-6).Normal()
                n.append(np.array([q.X(), q.Y(), q.Z()]) * (-1 if f.Orientation() == TopAbs_REVERSED else 1))
            at = np.array([p.X(), p.Y(), p.Z()])
            return n[0] @ n[1] < math.cos(math.radians(least)) and not self.metal(at + .05 * (n[0] - n[1])) and not self.metal(at + .05 * (n[1] - n[0]))
        for edge, along, two in shared.values():
            p = next((p for p in along if sharp(two, p)), None) if len(two) == 2 else None
            if p is not None:
                out.append((edge, np.array([p.X(), p.Y(), p.Z()]), lambda q, two=two: sharp(two, q)))
        return out

    def rounds(self):
        """Every cylindrical face the metal lies outside of: holes, and rounded inside corners.
        Each: radius, a point on the axis at mid height, the axis, height, whether it goes all round."""
        return [r for r in map(self.round, faces(self.shape)) if r]

    def round(self, face):
        """One face, as in rounds(); None if it is not a hole or a rounded inside corner."""
        s = BRepAdaptor_Surface(face)
        if not str(s.GetType()).endswith("Cylinder"):
            return None
        c = s.Cylinder()
        a, o, r = c.Axis().Direction(), c.Location(), c.Radius()
        axis, origin = np.array([a.X(), a.Y(), a.Z()]), np.array([o.X(), o.Y(), o.Z()])
        v0, v1 = s.FirstVParameter(), s.LastVParameter()
        p = s.Value((s.FirstUParameter() + s.LastUParameter()) / 2, (v0 + v1) / 2)
        middle = origin + axis * (v0 + v1) / 2
        toward = middle - np.array([p.X(), p.Y(), p.Z()])
        if self.metal(np.array([p.X(), p.Y(), p.Z()]) + .05 * toward / np.linalg.norm(toward)):
            return None                                                 # a boss or an outside corner
        round_ = s.LastUParameter() - s.FirstUParameter()
        return dict(r=r, at=middle, axis=axis, height=abs(v1 - v0), whole=round_ > 6.2, turn=round_)


def joints():
    """Each joint of arm.toml with the sheet of its model."""
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    sheet = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    out = {}
    for j in arm["joint"]:
        f, a, s = np.array(j["output_face"]), np.array(j["axis"]), sheet[j["model"]]
        ring = f - a * s["ring_to_output"]
        out[j["name"]] = dict(j, spec=s, face=f, axis=a, ring=ring, rear=ring - a * s["body_len"])
    return out


def joint_shapes(j):
    """A joint as plain cylinders with its bore: its body with the ring, and the part that turns."""
    s, a = j["spec"], j["axis"]
    bore = cylinder(j["face"] + a, j["rear"] - a, s["bore_d"])
    return {"body": [cut(cylinder(j["ring"], j["rear"], s["body_d"]), bore),
                     cut(cylinder(j["ring"], j["ring"] - a * s["ring_long"], s["ring_d"]), bore)],
            "output": [cut(cylinder(j["face"], j["ring"], s["out_d"]), bore)]}


def pieces(shape):
    """The solids in a shape, one by one."""
    out, e = [], TopExp_Explorer(shape, TopAbs_SOLID)
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def bought(fitted=()):
    """Everything bought (arm/bought.toml) with its solids: (shape, its pieces). Only a wire has more than one."""
    out = []
    for s in bought_items.shapes(fitted):
        if "printed" in s:              # the drawn part as far as it lies in this box
            _, at, axes = s["board"]
            box = (*s["at"], *np.ravel(s["axes"]), *s["size"]) if s["kind"] == "box" else (*np.ravel(s["ends"]), s["d"])
            pieces = [_limb(s["name"], s["printed"], *(tuple(map(float, v)) for v in (np.column_stack([axes, at]).ravel(), box)))]
        elif s["kind"] in ("box", "strip"):
            pieces = [block(s["at"], s["axes"], s["size"])]
        elif s["kind"] == "weight":
            continue
        elif s["kind"] == "wire":
            pieces = wire(s["points"], s["d"])
        else:
            a, b = s["ends"]
            pieces = [cylinder(a, b, s["d"])]
            if s["bore"]:
                pieces = [cut(pieces[0], cylinder(a - (b - a), b + (b - a), s["bore"]))]
        out.append((s, pieces))
    return out


@lru_cache(maxsize=None)
def _limb(name, part, pose, box):
    """What of a printed part lies in this box, or in this cylinder. Kept, as every set of tools asks for it again."""
    # a hair more: with a side in the plane of the part's own the common can come out empty
    around = block(box[:3], np.reshape(box[3:12], (3, 3)), np.array(box[12:]) + .002) if len(box) == 15 else cylinder(np.array(box[:3]), np.array(box[3:6]), box[6])
    limb = BRepAlgoAPI_Common(placed(_printed(part), np.reshape(pose, (3, 4))), around).Shape()
    if volume(limb) < 1.0:
        raise ValueError(f"arm/bought.toml: nothing of the printed part {part} lies in the box of {name}")
    return limb


@lru_cache
def _printed(name):
    """A printed part that carries a board, in the frame it is drawn in, its round holes filled: a screw through it counts as metal in plastic."""
    import meshes
    return meshes.filled(_own_board(name))


@lru_cache
def _own_board(name):
    import stamp
    return step(stamp.board(name))


def own_board(s):
    """One of our own boards, or a printed part that carries one, as drawn, where it lies on the arm, for a shape of bought() that is the room kept for it."""
    name, at, axes = s["board"]
    return _where_it_lies(name, *np.column_stack([axes, at]).ravel().tolist())


@lru_cache
def _where_it_lies(name, *pose):
    return placed(_own_board(name), np.array(pose).reshape(3, 4))         # a board has thousands of faces, and is asked for once for each thing beside it


def tool_parts():
    """The metal parts that are only there with a tool on. Those of plastic lie in a frame of their own."""
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    return {p["name"]: step(CAD / f"{p['step']}.step") for p in arm["tool_part"] if p["material"] not in ("ABS", "POM")}


def parts():
    """Every drawn part on the arm by name, as arm.toml lists them, the base post copied to its four places, each turned so that its flats lie across the plate's corner."""
    import dims
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    out = {p["name"]: step(CAD / f"{p['step']}.step") for p in arm["part"] if not p["name"].startswith("base post")}
    post = step(CAD / "base/base-post-1.step")
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(post, g)
    c = g.CentreOfMass()
    for i, (x, y) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)), 1):
        turned = np.eye(4)
        if x != y:
            turned[:2, :2] = [[0, -1], [1, 0]]
        out[f"base post {i}"] = moved(placed(moved(post, (-c.X(), -c.Y(), 0)), turned), (x * dims.POST_AT, y * dims.POST_AT, 0))
    return out


def around(axis, degrees):
    """The unit vector at an angle about an axis that lies along X, Y or Z."""
    k = int(np.argmax(np.abs(axis)))
    v = np.zeros(3)
    v[(k + 1) % 3], v[(k + 2) % 3] = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return v
