"""The Fusion drawing scripts, run without Fusion: the same calls build the same solids with OpenCascade, so that a part can be
tried with other sizes in seconds. The parts as drawn come out with the volumes of the STEP files, to 1 mm³ in 100,000.

    outside.sizes(UPPER_WIDE=56.0); shape = outside.part("upper arm").shape()

The joints' bolt patterns (bolt-patterns.json, degrees) are EYOU's models', as parts_fusion.phu_patterns reads them.
"""
import json
import sys
import tomllib
import types
from pathlib import Path

CAD = Path(__file__).resolve().parents[1]
for q in ("", "base", "shoulder", "forearm", "wrist", "rack", "probe", "skin", "carriers"):
    sys.path.insert(0, str(CAD / q))
sys.path.insert(0, str(CAD.parent / "arm"))
for n in ("adsk", "adsk.core", "adsk.fusion"):
    sys.modules.setdefault(n, types.ModuleType(n))
sys.modules["adsk"].core, sys.modules["adsk"].fusion = sys.modules["adsk.core"], sys.modules["adsk.fusion"]
import numpy as np  # noqa
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse  # noqa
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface  # noqa
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace  # noqa
from OCP.BRepCheck import BRepCheck_Analyzer  # noqa
from OCP.BRepClass3d import BRepClass3d_SolidClassifier  # noqa
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet  # noqa
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism  # noqa
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface  # noqa
from OCP.collections import Array2_gp_Pnt, IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher  # noqa
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec  # noqa
from OCP.GeomAbs import GeomAbs_C2, GeomAbs_Cylinder, GeomAbs_Line, GeomAbs_Plane  # noqa
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_REVERSED  # noqa
from OCP.TopExp import TopExp  # noqa
from OCP.TopoDS import TopoDS  # noqa
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain  # noqa
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer  # noqa
from OCP.Interface import Interface_Static  # noqa
from OCP.Message import Message, Message_PrinterOStream  # noqa
import dims, parts_fusion as pf, solids  # noqa

Message.DefaultMessenger_s().RemovePrinters(Message_PrinterOStream.get_type_descriptor_s())       # or the STEP writer tells of every file at length


class Solid:
    def __init__(self):
        self.body = None

    def _put(self, tool, op):
        self.body = tool if self.body is None else op(self.body, tool).Shape()

    @staticmethod
    def _box(lo, hi):
        a, b = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
        return BRepPrimAPI_MakeBox(gp_Pnt(*a), gp_Pnt(*b)).Shape()

    @staticmethod
    def _slab(centre, along, across, l, w, h):
        x, y = np.array(along, float), np.array(across, float)
        x, y = x / np.linalg.norm(x), y / np.linalg.norm(y)
        z = np.cross(x, y)
        c = np.array(centre, float) - x * l / 2 - y * w / 2 - z * h / 2
        return BRepPrimAPI_MakeBox(gp_Ax2(gp_Pnt(*c), gp_Dir(*z), gp_Dir(*x)), l, w, h).Shape()

    @staticmethod
    def _cone(a, da, b, db):
        a, b = np.array(a, float), np.array(b, float)
        v = b - a
        ax, long = gp_Ax2(gp_Pnt(*a), gp_Dir(*v)), float(np.linalg.norm(v))
        return (BRepPrimAPI_MakeCylinder(ax, da / 2, long) if abs(da - db) < 1e-9 else BRepPrimAPI_MakeCone(ax, da / 2, db / 2, long)).Shape()

    def add_box(self, lo, hi): self._put(self._box(lo, hi), BRepAlgoAPI_Fuse)
    def cut_box(self, lo, hi): self._put(self._box(lo, hi), BRepAlgoAPI_Cut)
    def add_cyl(self, a, b, d): self._put(self._cone(a, d, b, d), BRepAlgoAPI_Fuse)
    def cut_cyl(self, a, b, d): self._put(self._cone(a, d, b, d), BRepAlgoAPI_Cut)
    def cut_cone(self, a, da, b, db): self._put(self._cone(a, da, b, db), BRepAlgoAPI_Cut)
    def add_solid(self, o): self._put(o.body, BRepAlgoAPI_Fuse)
    def cut_solid(self, o): self._put(o.body, BRepAlgoAPI_Cut)
    def keep_inside(self, o): self._put(o.body, BRepAlgoAPI_Common)
    def cut_slab(self, *a): self._put(self._slab(*a), BRepAlgoAPI_Cut)
    def add_slab(self, *a): self._put(self._slab(*a), BRepAlgoAPI_Fuse)

    def add_flank(self, place, radii, angles, up):
        """What lies between a screw thread's flank and the same flank moved by `up`: place(r, a) = where it is so far out at this angle, degrees."""
        rs, turns = np.linspace(*radii, 5), np.linspace(*angles, 2 + int((angles[1] - angles[0]) / 3))
        grid = Array2_gp_Pnt(1, len(rs), 1, len(turns))
        for i, r in enumerate(rs, 1):
            for k, a in enumerate(turns, 1):
                grid.SetValue(i, k, gp_Pnt(*(float(v) for v in place(r, a))))
        face = BRepBuilderAPI_MakeFace(GeomAPI_PointsToBSplineSurface(grid, 3, 8, GeomAbs_C2, 1e-5).Surface(), 1e-6).Face()
        self._put(BRepPrimAPI_MakePrism(face, gp_Vec(*(float(v) for v in up))).Shape(), BRepAlgoAPI_Fuse)

    @staticmethod
    def _out(face, surface, at):
        """The way out of the metal at a point of a flat or round face."""
        if surface.GetType() == GeomAbs_Plane:
            d = surface.Plane().Axis().Direction()
            n = np.array([d.X(), d.Y(), d.Z()])
        else:
            c, d = surface.Cylinder().Axis().Location(), surface.Cylinder().Axis().Direction()
            d, n = np.array([d.X(), d.Y(), d.Z()]), at - np.array([c.X(), c.Y(), c.Z()])
            n = (n - (n @ d) * d) / np.linalg.norm(n - (n @ d) * d) * (1 if surface.Cylinder().Direct() else -1)
        return -n if face.Orientation() == TopAbs_REVERSED else n

    def round_upright(self, axis, r, longer=2.0, within=(-1e3, 1e3)):
        """Round every outside edge that stands along this axis (0, 1, 2) where the metal turns by 45 degrees or more, and is longer than `longer`: a printer's nozzle bulges at a sharp one. Beside
        a hole only where it leaves a thin lip. Where there is no room for r it takes half of it, or leaves the edge. within = two corners of a box, for the edges in it alone. Returns where it left one."""
        shape, tried, left = self.shape(), set(), []
        while True:
            faces = IndexedDataMap_TopoDS_Shape_List_TopoDS_Shape_TopTools_ShapeMapHasher()
            TopExp.MapShapesAndAncestors_s(shape, TopAbs_EDGE, TopAbs_FACE, faces)
            for k in range(1, faces.Extent() + 1):
                edge, two = TopoDS.Edge(faces.FindKey(k)), [TopoDS.Face(f) for f in faces.FindFromIndex(k)]
                line, flat = BRepAdaptor_Curve(edge), [BRepAdaptor_Surface(f) for f in two]
                if line.GetType() != GeomAbs_Line or len(two) != 2 or any(f.GetType() not in (GeomAbs_Plane, GeomAbs_Cylinder) for f in flat):
                    continue
                a, b = (np.array([p.X(), p.Y(), p.Z()]) for p in (line.Value(line.FirstParameter()), line.Value(line.LastParameter())))
                middle, along = (a + b) / 2, np.abs(b - a)
                key = tuple(np.round(middle, 1))
                if key in tried or along.sum() - along[axis] > 1e-4 or along[axis] <= longer or not ((middle > within[0]) & (middle < within[1])).all():
                    continue
                n = [self._out(f, s, middle) for f, s in zip(two, flat)]
                if n[0] @ n[1] > (0.72 if all(f.GetType() == GeomAbs_Plane for f in flat) else -0.25):
                    continue
                out = (n[0] + n[1]) / np.linalg.norm(n[0] + n[1]) if n[0] @ n[1] > -0.99 else n[0]
                probe = BRepClass3d_SolidClassifier(shape, gp_Pnt(*(middle - out * 0.05)), 1e-6).State() == TopAbs_IN and BRepClass3d_SolidClassifier(shape, gp_Pnt(*(middle + out * 0.05)), 1e-6).State() != TopAbs_IN
                across = np.cross(out, np.eye(3)[axis])
                if not probe or BRepClass3d_SolidClassifier(shape, gp_Pnt(*(middle + across * 0.05 - out * 0.01)), 1e-6).State() == TopAbs_IN:       # an inside corner
                    continue
                tried.add(key)
                for size in (r, r / 2):
                    try:
                        fillet = BRepFilletAPI_MakeFillet(shape)
                        fillet.Add(size, edge)
                        fillet.Build()
                        new = fillet.Shape() if fillet.IsDone() else None
                    except Exception:  # noqa: BLE001  (OpenCascade has no kind of its own for "no room here")
                        new = None
                    if new is not None and BRepCheck_Analyzer(new).IsValid() and 0 < solids.volume(shape) - solids.volume(new) < 2 * size ** 2 * along[axis]:
                        break
                    new = None
                if new is not None:
                    shape = new
                    break
                left.append(key)
            else:
                self.body = shape
                return left

    def shape(self):
        u = ShapeUpgrade_UnifySameDomain(self.body, True, True, False)
        u.Build()
        return u.Shape()


pf.Solid = Solid
P = json.loads((Path(__file__).parent / "bolt-patterns.json").read_text())
import base_fusion as bf, carriers_fusion as cf, forearm_fusion as ff, probe_fusion as of, rack_fusion as rf, shoulder_fusion as sf, skin_fusion as kf, wrist_fusion as wf  # noqa
MODS = (bf, sf, ff, wf, rf, of)
for m in MODS:
    m.pf.Solid = Solid
FRESH = {k: v for k, v in vars(dims).items() if k.isupper()}


def sizes(**new):
    """Set sizes of dims.py for the next parts; whatever is not named goes back to the drawn one."""
    for m in (dims, pf.dims, *MODS):
        for k, v in {**FRESH, **new}.items():
            setattr(m, k, v)


def part(name):
    j = pf.joints()
    pf.Solid = Solid
    a = [j[f"J{i}"] for i in range(1, 7)]
    make = {
        "base plate": lambda: bf.base_plate(a[0]), "base top": lambda: bf.base_top(a[0], P["J1"]),
        "shoulder bracket": lambda: sf.shoulder_bracket(a[0], P["J1"], a[1], P["J2"]),
        "upper arm": lambda: sf.upper_arm(a[1], P["J2"], a[2], P["J3"]),
        "base post 1": lambda: bf.base_post(a[0], (-45.0, -45.0)),
        "forearm": lambda: ff.forearm(a[2], P["J3"], a[3]), "forearm end wall": lambda: ff.end_wall(a[2], a[3], P["J4"]),
        "wrist bracket 1": lambda: wf.bracket_1(a[3], P["J4"], a[4], P["J5"]), "wrist bracket 2": lambda: wf.bracket_2(a[4], P["J5"], a[5], P["J6"]),
        "tool flange": lambda: wf.tool_flange(a[5], P["J6"]), "lock ring": lambda: wf.lock_ring(a[5]), "switch bridge": lambda: wf.switch_bridge(a[5]), "lock pad": wf.lock_pad, "tool plate": lambda: wf.tool_plate(a[5]), **rf.MAKE, **of.MAKE, **cf.MAKE}
    return make[name]()


def skin(section):
    """The pieces of one section of the printed skin: file and shape of each."""
    kf.pf.Solid = Solid
    light, dark, _ = kf.SECTIONS[section]
    files = {p["name"]: p["step"] + ".step" for p in tomllib.loads((CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]}
    return {files[n]: s.shape() for n, s in {**light(), **dark()}.items()}


FOLDER = {"base": ["base plate", "base top", "base post 1"], "shoulder": ["shoulder bracket", "upper arm"],
          "forearm": ["forearm", "forearm end wall"], "wrist": ["wrist bracket 1", "wrist bracket 2", "tool flange", "lock ring", "lock pad", "switch bridge", "tool plate"],
          "rack": rf.PARTS, "probe": of.PARTS, "carriers": cf.PARTS}
NAMES = [n for names in FOLDER.values() for n in names]


def write(shape, path):
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    w = STEPControl_Writer()
    w.Transfer(shape, STEPControl_AsIs)
    w.Write(str(path))
