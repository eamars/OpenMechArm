"""Draws the gripper without Fusion, checks it, and writes the printed parts as STEP files.

Run:  python CAD/gripper/try_gripper.py            overlaps with the jaws at five openings, weights, screws (half a minute)
      python CAD/gripper/try_gripper.py write      the same, then the STEP files beside this script
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trials")]
import outside  # noqa: E402
import gripper_fusion as g  # noqa: E402
import stamp  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402
from OCP.TopAbs import TopAbs_SOLID  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec  # noqa: E402

import math  # noqa: E402

g.pf.Solid = outside.Solid
OPEN = [0.0, 0.7, 11.75, 25.0, 43.0]        # each jaw's way from closed
ABS, FILL = 1.05e-6, 0.8                    # kg/mm³; what is left of a solid print at the owner's walls and 40 % infill (assumed)
BOUGHT = {"motor": 0.306, "rail": 0.38 * 0.170, "carriage": 0.030, "spring": 0.007, "rubber": 0.001}      # kg: makers' sheets; spring and rubber reckoned


def moved(shape, s=0.0, turned=False):
    t = gp_Trsf()
    if turned:
        t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.pi)
    way = gp_Trsf()
    way.SetTranslation(gp_Vec(0, -s if turned else s, 0))
    return BRepBuilderAPI_Transform(shape, way.Multiplied(t), True).Shape()


def volume(shape):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    c = p.CentreOfMass()
    return p.Mass(), [c.X(), c.Y(), c.Z()]


def pieces(s):
    """Everything at one opening: name -> shape. Screws are left with the thread's core, as they lie in metal and plastic."""
    turn = math.degrees(s / g.PITCH_R)
    out = {"motor": g.motor(turn).shape(), "motor plug": g.motor_plug().shape(), "body": g.body().shape(), "pinion": g.pinion(turn).shape(), "rail": g.rail().shape()}
    jaw = {"carrier": g.carrier().shape(), "finger": g.finger().shape(), "carriage": g.carriage().shape(), "rubber": g.rubber().shape()}
    for i, a in enumerate(g.jaw_screws()):
        jaw[f"jaw screw {i}"] = g.screw(*a).shape()
    for turned in (False, True):
        for n, x in jaw.items():
            out[f"{n} {'-' if turned else '+'}"] = moved(x, s, turned)
        out[f"spring {'-' if turned else '+'}"] = moved(g.spring(s).shape(), 0.0, turned)
    for i, a in enumerate(g.fixed_screws()):
        out[f"fixed screw {i}"] = g.screw(*a).shape()
    for i, a in enumerate(g.pinion_screws(turn)):
        out[f"pinion screw {i}"] = g.screw(*a).shape()
    return out


def meant(a, b):
    """Pairs that are meant to touch or to cut in: a screw with what it is screwed into."""
    screws = [n for n in (a, b) if "screw" in n]
    if len(screws) == 1:
        other = b if screws[0] == a else a
        what = screws[0].split(" screw")[0]
        side = screws[0][-1] if what == "jaw" else ""
        return {"jaw": other in (f"carrier {side}", f"finger {side}", f"carriage {side}", f"spring {side}"), "fixed": other in ("body", "motor", "rail") or other.startswith("spring"),
                "pinion": other in ("pinion", "motor")}[what]
    return False


def overlaps(s):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    all_, boxes, found = pieces(s), {}, []
    for n, x in all_.items():
        boxes[n] = Bnd_Box()
        BRepBndLib.Add_s(x, boxes[n], False)
    names = list(all_)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if boxes[a].IsOut(boxes[b]) or ("screw" in a and "screw" in b and a.split()[0] == b.split()[0] and a[-1] == b[-1] and a == b):
                continue
            v = volume(BRepAlgoAPI_Common(all_[a], all_[b]).Shape())[0]
            if v > 0.05 and not meant(a, b):
                found.append((a, b, round(v, 2)))
    return s, found


def lumps(shape):
    e, n = TopExp_Explorer(shape, TopAbs_SOLID), 0
    while e.More():
        n += 1
        e.Next()
    return n


def main():
    with ProcessPoolExecutor(5) as pool:
        jobs = [pool.submit(overlaps, s) for s in OPEN]
        total, moment = 0.0, 0.0
        for name, make in g.PRINTED.items():
            shape = make().shape()
            v, c = volume(shape)
            n = 2 if name.split()[-1] in ("carrier", "finger") else 1
            kg = v * ABS * FILL
            total, moment = total + n * kg, moment + n * kg * c[2]
            print(f"{name:<17}{n} x {1000 * kg:5.1f} g{'' if lumps(shape) == 1 else '   IN ' + str(lumps(shape)) + ' LUMPS'}")
            if "write" in sys.argv:
                outside.write(shape, HERE / (name.replace(" ", "-") + ".step"))
        for name, n, z in (("motor", 1, 31.0), ("rail", 1, g.TOP + 3), ("carriage", 2, g.TOP + 6), ("spring", 2, g.TOP + 4), ("rubber", 2, 125.0)):
            total, moment = total + n * BOUGHT[name], moment + n * BOUGHT[name] * z
        screws = g.fixed_screws() + g.pinion_screws() + 2 * g.jaw_screws()
        kinds = {k: sum(a[2] == k for a in screws) for k in (6, 10, 20)}
        kg = sum(n * (0.0003 + 0.00005 * k) for k, n in kinds.items())
        total, moment = total + kg, moment + kg * 65
        print("screws: " + ", ".join(f"{n} M3 x {k}" for k, n in kinds.items()) + f"; {len(g.RAIL_SCREWS) + 2} inserts")
        print(f"in all {total:.2f} kg without the tool plate, its middle {moment / total:.0f} mm from the tool face; opening 0 to {2 * g.STROKE:.0f} mm; "
              f"{g.TIP:.0f} mm long, {2 * g.END:.0f} wide")
        bad = 0
        for j in jobs:
            s, found = j.result()
            bad += len(found)
            print(f"open {2 * s:4.1f} mm: " + ("nothing overlaps" if not found else "; ".join(f"{a} / {b} {v} mm³" for a, b, v in found)))
    if "write" in sys.argv:
        stamp.write([f"gripper/{name.replace(' ', '-')}.step" for name in g.PRINTED])
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
