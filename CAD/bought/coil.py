"""A push spring as it looks, for the whole arm's STEP file and for pictures: its wire wound round, the two end turns closed and ground flat. The checks take a plain tube instead."""
import math

from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire
from OCP.BRepLib import BRepLib
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.Geom import Geom_CylindricalSurface
from OCP.Geom2d import Geom2d_Line
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Ax2, gp_Ax3, gp_Circ, gp_Dir, gp_Dir2d, gp_Pnt, gp_Pnt2d


def grippers(g, s=0.0):
    """The one on the gripper's +y jaw where that stands s from closed. g = CAD/gripper/gripper_fusion.py."""
    return coil([g.SPRING_X, g.LUG + s, g.SPRING_Z], [g.SPRING_X, g.SEAT, g.SPRING_Z], g.SPRING_D, g.SPRING_WIRE, g.SPRING_COILS)


def coil(a, b, outside, wire, turns):
    """From a to b, in mm: `outside` its diameter, `wire` its wire's, `turns` with the two closed ones. Three pieces that touch, the end turns and what is
    between them: the kernel makes one of them only sometimes."""
    long, r = math.dist(a, b), (outside - wire) / 2
    at = gp_Ax3(gp_Pnt(*map(float, a)), gp_Dir(*((q - p) / long for p, q in zip(a, b))))
    o, x, y, along = (v.Coord() for v in (at.Location(), at.XDirection(), at.YDirection(), at.Direction()))
    between = BRepPrimAPI_MakeCylinder(at.Ax2(), outside, long).Shape()
    made, spring = BRep_Builder(), TopoDS_Compound()
    made.MakeCompound(spring)
    for t0, t1, z0, z1 in ((0.0, 1.0, 0.0, wire), (1.0, turns - 1, wire, long - wire), (turns - 1, turns, long - wire, long)):
        u, turned, up = 2 * math.pi * t0, 2 * math.pi * (t1 - t0), z1 - z0
        edge = BRepBuilderAPI_MakeEdge(Geom2d_Line(gp_Pnt2d(u, z0), gp_Dir2d(turned, up)), Geom_CylindricalSurface(at, r), 0.0, math.hypot(turned, up)).Edge()
        BRepLib.BuildCurves3d_s(edge)
        c, s = math.cos(u), math.sin(u)
        start = gp_Pnt(*(p + r * (c * i + s * j) + z0 * k for p, i, j, k in zip(o, x, y, along)))
        way = gp_Dir(*(r * turned * (c * j - s * i) + up * k for i, j, k in zip(x, y, along)))
        ring = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(start, way), wire / 2)).Edge()).Wire()
        piece = BRepOffsetAPI_MakePipe(BRepBuilderAPI_MakeWire(edge).Wire(), BRepBuilderAPI_MakeFace(ring).Face()).Shape()
        made.Add(spring, piece if t1 - t0 > 1 else BRepAlgoAPI_Common(piece, between).Shape())
    return spring
