"""Draws the gripper without Fusion, checks it, and writes the printed parts as STEP files.

Run:  python CAD/gripper/try_gripper.py            overlaps with the jaws at seven openings, a key's way to every screw, whether arm/bought.toml's
                                                   outlines cover the drawn parts, weights, strength (two minutes)
      python CAD/gripper/try_gripper.py write      the same, then the STEP files beside this script
"""

import math
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trials")]
import outside  # noqa: E402
import bought  # noqa: E402
import gripper_fusion as g  # noqa: E402
import numpy as np  # noqa: E402
import order  # noqa: E402
import stamp  # noqa: E402
from workers import side_by_side  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402
from OCP.TopAbs import TopAbs_SOLID  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec  # noqa: E402

g.pf.Solid = outside.Solid
OPEN = [0.0, 0.7, 5.0, 11.75, 21.5, 32.0, 43.0]         # each jaw's way from closed
ABS, FILL = 1.05e-6, 0.8                    # kg/mm³; what is left of a solid print at the owner's walls and 40 % infill (assumed)
BOUGHT = {"motor": 0.306, "rail": 0.38 * 0.090, "carriage": 0.030, "spring": 0.015, "rubber": 0.001, "board": 0.012, "supply": 0.027}    # kg: makers' sheets; the spring's rod, rubber and the boards reckoned, the converter's own 16.5 g its maker's
HOLD, PEAK = 40.0, 50.0                     # N on each side: as long as wanted, and for seconds
ALONG, ACROSS = 10.0, 5.0                   # MPa that a print may see along its layers and across them (design-for-3dp)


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


def common(a, b):
    return volume(BRepAlgoAPI_Common(a, b).Shape())[0]


def tool_plate():
    """As drawn (CAD/wrist), in the gripper's frame."""
    (o, r), (o1, r1) = bought.all_frames()["tool face"], (bought.on_tool_face("gripper")[:3, 3], bought.on_tool_face("gripper")[:3, :3])
    turn = (r @ r1).T
    t, at = gp_Trsf(), -turn @ (o + r @ o1)
    t.SetValues(*[float(v) for row, p in zip(turn, at) for v in (*row, p)])
    return BRepBuilderAPI_Transform(outside.part("tool plate").shape(), t, True).Shape()


def pieces(s):
    """Everything at one opening: name -> shape."""
    turn = math.degrees(s / g.PITCH_R)
    pad = outside.Solid()
    pad.add_cyl([0, 0, 1.0], [0, 0, 2.0], 39.6)             # as in arm/bought.toml
    out = {"tool plate": tool_plate(), "pad board": pad.shape(), "motor": g.motor(turn).shape(), "body": g.body().shape(), "pinion": g.pinion(turn).shape(),
           "rail +": g.rail(1).shape(), "rail -": g.rail(-1).shape(), "board": g.board().shape(), "supply": g.supply().shape()}
    jaw = {"jaw": g.jaw().shape(), "carriage": g.carriage().shape(), "rubber": g.rubber().shape()}
    for i, a in enumerate(g.jaw_screws()):
        jaw[f"jaw screw {i}"] = g.screw(*a).shape()
    spring = g.spring(s)                    # with its rod
    spring.add_solid(g.rod())
    for turned in (False, True):
        for n, x in jaw.items():
            out[f"{n} {'-' if turned else '+'}"] = moved(x, s, turned)
        out[f"spring {'-' if turned else '+'}"] = moved(spring.shape(), 0.0, turned)
    for i, a in enumerate(g.fixed_screws()):
        out[f"fixed screw {i}"] = g.screw(*a).shape()
    for i, a in enumerate(g.pinion_screws(turn)):
        out[f"pinion screw {i}"] = g.screw(*a).shape()
    return out



def with_the_plugs_place(s):
    """And the place that is kept for the motor's plug, both halves of it. The plug itself is drawn with the cables (Hardware/cables/ends.py)."""
    return pieces(s) | {"motor plug": g.motor_plug().shape()}


def meant(a, b):
    """Pairs that are meant to touch or to cut in: a screw with what it is screwed into or holds."""
    screws = [n for n in (a, b) if "screw" in n]
    if len(screws) != 1:
        return False
    other, (what, _, n) = b if screws[0] == a else a, screws[0].partition(" screw ")
    if what == "jaw":
        return other in (f"jaw {n[-1]}", f"carriage {n[-1]}")
    if what == "pinion":
        return other in ("pinion", "motor")
    n = int(n)
    return other in (("motor",) if n < 4 else ("body", "motor") if n < 8 else ("body", "rail +", "rail -") if n < 12 else ("body",) if n < 14 else ("body", "spring +", "spring -") if n < 16 else ("body", "board") if n < 18 else ("body", "supply"))


def boxes(shapes):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    out = {}
    for n, x in shapes.items():
        out[n] = Bnd_Box()
        BRepBndLib.Add_s(x, out[n], False)
    return out


def overlaps(s):
    all_, found = with_the_plugs_place(s), []
    around, names = boxes(all_), list(all_)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if not around[a].IsOut(around[b]) and not meant(a, b):
                v = common(all_[a], all_[b])
                if v > 0.05:
                    found.append((a, b, round(v, 2)))
    return s, found


def key_ways():
    """For each screw: what stands in the way of its head and of a straight key (2.5 across its flats, so 2.9 round) at the step where it goes in.
    What is on already, and where the jaws stand then: (screws, what is on, each jaw's way from closed)."""
    f, p = g.fixed_screws(), g.pinion_screws()
    first = ["tool plate"] + ["pad board"] * ("pad board" in order.there(("tool plate", "pad board", "gripper, motor"), "gripper, motor", before=True))      # it covers these screws
    on = ["tool plate", "motor", "motor plug"]
    steps = [("motor to the tool plate", f[:4], first, 0.0), ("pinion", p, on, 0.0), ("body", f[4:8], on + ["pinion", "body"], 0.0), ("stops", f[12:14], on + ["body"], 0.0)]
    on = on + ["pinion", "body"]
    steps += [("rails, one end", [f[8], f[11]], on + ["rail +", "rail -", "carriage +", "carriage -"], 0.0), ("rails, the other end", [f[9], f[10]], on + ["rail +", "rail -", "carriage +", "carriage -"], 43.0)]
    on = on + ["rail +", "rail -", "carriage +", "carriage -"]
    steps += [("jaws", g.jaw_screws(), on + ["jaw +", "jaw -", "rubber +", "rubber -"], 43.0)]
    on = on + ["jaw +", "jaw -", "rubber +", "rubber -"]
    steps += [("rails again, one end, with the jaws on", [f[8], f[11]], on, 0.0), ("rails again, the other end, with the jaws on", [f[9], f[10]], on, 10.0),
              ("the springs' rods", f[14:16], on + ["spring +", "spring -"], 0.0), ("board", f[16:18], on + ["board"], 0.0), ("supply", f[18:], on + ["supply"], 0.0)]
    out = []
    for name, screws, there, s in steps:
        shapes = with_the_plugs_place(s)
        for at, way, long in screws:
            at = [at[0], at[1] + (s if name == "jaws" else 0.0), at[2]]
            head, tool = outside.Solid(), outside.Solid()
            head.add_cyl(g.pf.add(at, way, -0.05), g.pf.add(at, way, -40.0), 5.5)
            tool.add_cyl(g.pf.add(at, way, -3.0), g.pf.add(at, way, -100.0), 2.9)
            for what, solid in (("its head", head), ("a key", tool)):
                for n in there:
                    v = common(solid.shape(), shapes[n])
                    if v > 0.05:
                        out.append(f"{name}: {n} is in the way of {what}, {v:.0f} mm³")
    return out


def jaw_goes_on():
    """A jaw goes on from the front, as its rack lies partly under its own carriage: that one is pushed to the far end of its rail first. What is in the way, with
    the jaws three millimetres further apart than they open."""
    s, end = g.STROKE + 3.0, (g.BLOCK_LONG - g.RAIL_LONG) / 2 - g.JAW_MID
    all_, out = pieces(s), []
    there = {n: x for n, x in all_.items() if n.split()[0] in ("body", "motor", "pinion", "rail", "board", "supply", "fixed")} | {"carriage +": moved(g.carriage().shape(), end), "jaw -": all_["jaw -"]}
    for up in (0.0, 2.0, 5.0, 9.0, 14.0, 22.0, 40.0):
        t = gp_Trsf()
        t.SetTranslation(gp_Vec(0, 0, up))
        jaw = BRepBuilderAPI_Transform(all_["jaw +"], t, True).Shape()
        out += [f"a jaw does not go on from the front: {up:.0f} mm off its place {n} is in the way, {v:.0f} mm³" for n, x in there.items() if (v := common(jaw, x)) > 0.05]
    return out


def outlines():
    """What of the printed parts sticks out of the outlines that the simulator has of the gripper (arm/bought.toml), by more than half a millimetre."""
    raw = [s for s in tomllib.loads((HERE.parents[1] / "arm" / "bought.toml").read_text(encoding="utf-8"))["shape"] if s["name"].startswith("gripper, ")]
    drawn_at = next(s["box"][0][1] for s in raw if s["name"] == "gripper, finger +")         # how far open the jaws stand there
    out = []
    for name, shape, those in (("body", g.body().shape(), ("gripper, body", "gripper, motor")), ("jaw", moved(g.jaw().shape(), drawn_at), ("gripper, finger +",))):
        for s in raw:
            if s["name"].startswith(those):
                tool = outside.Solid()
                if "box" in s:
                    tool.add_box([v - .5 for v in s["box"][0]], [v + .5 for v in s["box"][1]])
                else:
                    tool.add_cyl(*s["cylinder"])
                shape = BRepAlgoAPI_Cut(shape, tool.shape()).Shape()
        left, at = volume(shape)
        if left > 0.05:
            out.append(f"the drawn {name} sticks out of its outlines in arm/bought.toml by {left:.1f} mm³, at {[round(float(v), 1) for v in at]}")
    return out


def strength(force, tooth):
    """The jaw by finite elements, gripping with `force` at the very tip, pushed by its spring, held by its carriage and by one tooth alone: {where: MPa along the
    print's layers, pulling them apart, shearing between them}, how far open the jaw is, and how far the tip gives. Layers lie square to x."""
    import fea
    import scipy.sparse as sp
    from pypardiso import PyPardisoSolver
    slope, middle = math.tan(g.PRESSURE), (tooth + 0.5) * g.STEP
    base, reach = g.PITCH_R * math.cos(g.PRESSURE), (g.PITCH_R - g.RACK_TIP) / math.sin(g.PRESSURE)
    path = math.sqrt(g.GEAR_TIP ** 2 - base ** 2) - g.PITCH_R * math.sin(g.PRESSURE) + reach                # along which two teeth touch
    touches = lambda s: (middle + s + g.STEP / 4 + (g.PITCH_R - g.RACK_X) * slope) / (1 + slope ** 2)       # how far beside the middle they do, at this opening
    alone = (path - g.STEP * math.cos(g.PRESSURE) - reach) * math.sin(g.PRESSURE)                            # nearest to its tip that a tooth is without its neighbour's help
    s = min(max(-alone / slope * (1 + slope ** 2) - touches(0.0) * (1 + slope ** 2), 0.0), g.STROKE)
    level = g.PITCH_R - slope * touches(s)
    push = g.SPRING_PUSH[0] + g.SPRING_PUSH[1] * s
    with tempfile.TemporaryDirectory() as home:
        outside.write(g.jaw().shape(), Path(home) / "jaw.step")
        x, tets = fea.mesh([Path(home) / "jaw.step"], 2.0, 6)
    fea.E, fea.NU = 2000.0, 0.35
    b, w = fea.b_matrices(x, tets)
    d, dof = fea.elasticity(), (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30)
    ke = np.einsum("egji,jk,egkl,eg->eil", b, d, b, w, optimize=True)
    k = sp.csr_matrix((ke.ravel(), (np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel())), shape=(3 * len(x),) * 2)
    X, Y, Z = x.T
    heads = [(g.RAIL_X + i * g.BLOCK_SCREWS[0], g.JAW_MID + j * g.BLOCK_SCREWS[1]) for i in (1, -1) for j in (1, -1)]
    held = np.any([(abs(Z - g.BLOCK_TOP) < .02) & (np.hypot(X - a, Y - c) < 4.2) | (abs(Z - g.BLOCK_TOP - g.UNDER_HEAD) < .02) & (np.hypot(X - a, Y - c) < 2.8) for a, c in heads], axis=0)
    f = np.zeros((len(x), 3))
    flank = (abs(X - level) < .55) & (abs(Y - middle - g.STEP / 4 - (X - g.RACK_X) * slope) < .05) & (Z > g.OUTPUT) & (Z < g.RACK_HIGH)
    for where, load in (((abs(Y - g.PAD) < .02) & (Z > g.TIP - 9), (0, force, 0)), (flank, ((force - push) * slope, push - force, 0)),
                        ((abs(Y - g.LUG) < .02) & (np.hypot(X - g.SPRING_X, Z - g.SPRING_Z) < g.SPRING_D / 2), (0, -push, 0))):
        assert where.any(), "a load of the jaw's sum falls on nothing"
        f[where] += np.array(load) / where.sum()
    free = np.where(~np.repeat(held, 3))[0]
    part, u = k[free][:, free], np.zeros(3 * len(x))
    u[free] = PyPardisoSolver(mtype=2).solve(sp.triu((part + part.T) / 2, format="csr"), f.ravel()[free])
    s_ = np.einsum("jk,egkl,el->egj", d, b, u[dof], optimize=True).reshape(-1, 6)           # xx yy zz xy yz xz
    at, vol = np.repeat(x[tets[:, :4]].mean(1), 4, 0), w.ravel()
    along = (s_[:, 1] + s_[:, 2]) / 2 + np.hypot((s_[:, 1] - s_[:, 2]) / 2, s_[:, 4])
    X, Y, Z = at.T
    clear = np.all([np.hypot(X - a, Y - c) > 4.6 for a, c in heads], axis=0)                # where the heads clamp, the held faces make a peak that is not there
    zones = {"tooth": (X < g.RACK_ROOT + 2) & (Z < g.RACK_HIGH) & (abs(Y - middle) < 5) & (Y < 6), "plate": (Z > g.BLOCK_TOP) & (Z < g.FOOT) & (Y < g.PAD - g.ROOT_R) & clear,
             "corner": (Z > g.BLOCK_TOP) & (Z < g.FOOT + g.ROOT_R) & (Y >= g.PAD - g.ROOT_R), "finger": (Z >= g.FOOT + g.ROOT_R) & (Z < g.TIP - 14)}
    out = {}
    for name, zone in zones.items():
        found = []
        for stress in (along, s_[:, 0], np.hypot(s_[:, 3], s_[:, 5])):
            order = np.argsort(-stress[zone])           # the level that all but 0.6 mm³ stays under, about one crossing of two beads: a sharp corner has no true value
            found.append(float(stress[zone][order][np.searchsorted(np.cumsum(vol[zone][order]), 0.6)]))
        out[name] = found
    tip = (x[:, 2] > g.TIP - 3) & (abs(x[:, 1] - g.PAD) < 1.1)
    return out, s, float(u[1::3][tip].mean())


def lumps(shape):
    e, n = TopExp_Explorer(shape, TopAbs_SOLID), 0
    while e.More():
        n += 1
        e.Next()
    return n


def main():
    bad = 0
    with side_by_side(7) as pool:
        jobs, ways, on = [pool.submit(overlaps, s) for s in OPEN], pool.submit(key_ways), pool.submit(jaw_goes_on)
        total, moment = 0.0, 0.0
        for name, make in g.PRINTED.items():
            shape = make().shape()
            v, c = volume(shape)
            n = 2 if name == "gripper jaw" else 1
            kg = v * ABS * FILL
            total, moment = total + n * kg, moment + n * kg * c[2]
            print(f"{name:<17}{n} x {1000 * kg:5.1f} g{'' if lumps(shape) == 1 else '   IN ' + str(lumps(shape)) + ' LUMPS'}")
            if "write" in sys.argv:
                outside.write(shape, HERE / (name.replace(" ", "-") + ".step"))
        for name, n, z in (("motor", 1, 31.0), ("rail", 2, g.TOP + 3), ("carriage", 2, g.TOP + 6), ("spring", 2, g.SPRING_Z), ("rubber", 2, 112.0), ("board", 1, 32.5), ("supply", 1, 32.0)):
            total, moment = total + n * BOUGHT[name], moment + n * BOUGHT[name] * z
        screws = g.fixed_screws() + g.pinion_screws() + 2 * g.jaw_screws()
        kinds = {k: sum(a[2] == k for a in screws) for k in (6, 10, 20)}
        kg = sum(n * (0.0003 + 0.00005 * k) for k, n in kinds.items())
        total, moment = total + kg, moment + kg * 65
        print("screws: " + ", ".join(f"{n} M3 x {k}" for k, n in kinds.items()) + f"; {2 * len(g.RAIL_SCREWS)} inserts")
        print(f"in all {total:.2f} kg with its two boards, without plug, wires and the tool plate; its middle {moment / total:.0f} mm from the tool face; opening 0 to {2 * g.STROKE:.0f} mm; {g.TIP:.1f} mm long")
        for j in jobs:
            s, found = j.result()
            bad += len(found)
            print(f"open {2 * s:4.1f} mm: " + ("nothing overlaps" if not found else "; ".join(f"{a} / {b} {v} mm³" for a, b, v in found)))
        found = ways.result()
        bad += len(found)
        print("a straight key gets to every screw" if not found else "\n".join(found))
        found = on.result()
        bad += len(found)
        print("each jaw goes on from the front" if not found else "\n".join(found))
        found = outlines()
        bad += len(found)
        for tooth in (-1, -4, -7, -8):          # the first that grips, one in the middle, the last two
            stress, s, gives = strength(PEAK, tooth)
            over = any(a > ALONG or max(b, c) > ACROSS for a, b, c in stress.values())
            bad += over
            print(f"{PEAK:.0f} N at the tips, {2 * s:2.0f} mm open: " + "; ".join(f"{n} {a:.1f} MPa along, {b:.1f} across, {c:.1f} in shear" for n, (a, b, c) in stress.items())
                  + f"; the tip gives {gives:.1f} mm" + (f"   OVER {ALONG:.0f} along or {ACROSS:.0f} across" if over else ""))
        print("the drawn parts lie inside the simulator's outlines" if not found else "\n".join(found))
    if "write" in sys.argv:
        stamp.write([f"gripper/{name.replace(' ', '-')}.step" for name in g.PRINTED])
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
