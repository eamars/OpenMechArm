"""How far does each joint turn before something meets? On the drawn parts (STEP files).

Run:  python CAD/travel.py          (about half a minute)

One joint turns, the others stay in the zero pose (the elbow is tried with the upper arm upright). For the base,
shoulder and elbow the first thing to meet has to be the stop: its ring on its pin, 2 degrees or more past the joint's
limit in arm.toml. Everything else has to stay clear until the ring is squeezed as far as a runaway squeezes it (sim/dynamics.py stops):
screw heads, plugs, wires and all else bought included. The tools are turned by J6 only: past the other joints the
simulation watches them. A wire is tried as it lies in the zero pose, stiff;
how it moves in the bores, and wires against wires, is in arm/wiring.py.
The other joints have to be free up to their limits, and nothing may come nearer than half a millimetre there. They have no ring. Where
metal meets metal within 20 degrees past such a joint's limit (J5: its two brackets), that has to be 2 degrees or more past the limit too,
and a runaway into it at the speed the drive is limited to may not overload the joint's gear or its bearing (sim/dynamics.py, metal_hit), nor move it under its
screws (loads.py, at_a_stop).
Inside the limits the arm can still touch itself in mixed poses: the simulator tests every pose it uses for that.
"""

from __future__ import annotations

import math
import sys
import tomllib

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Ax1, gp_Trsf
from OCP.GProp import GProp_GProps
from OCP.TopoDS import TopoDS_Compound

import dims as D
import fit
import loads
import looked
import screws
import solids

sys.path.append(str(solids.REPO / "sim"))
import dynamics  # noqa: E402
from workers import side_by_side  # noqa: E402

# which joint each part turns with (0 = the bench)
LINK = {p["name"]: 0 if p["moves_with"] == "bench" else int(p["moves_with"][1])
        for p in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
NEAR = 1.0                  # mm a tool has to keep from everything it is turned past, as in the trial of every motion (moves/trial.py). The nearest are a tool's screw heads, which pass J6's own with 1.5
CLEAR = 0.5                 # mm everything else has to keep at a joint's limit
PAST = 2.0                  # degrees between a joint's limit and its stop
SEARCH = 20.0               # degrees past the limit of a joint without a ring, in which metal is looked for
TOGETHER = 0.1              # degrees apart that a joint's two rings may be met as drawn: 0.09 mm at the shoulder
TOUCH = 0.02                # mm: nearer than this, two pieces of metal have met
TOOLS = {"tool plate", "gripper", "hotend", "touch probe"}
# what stands on the bench where only the arm's end comes: the simulator watches it in every job
ON_THE_BENCH = ("fixed camera", "front camera", "power box", "emergency stop button", "hold-to-run button", "controller")


def rings(squeezed):
    """Each stop's ring as (the joint it stops, the link it sits on, its solid, its solid squeezed by that share)."""
    out = []
    for s in solids.bought_items.shapes():
        if s["name"].startswith("stop ring"):
            (a, b), outside, name = s["ends"], s["d"], s["stops"]
            thin = D.STOP_PIN + (outside - D.STOP_PIN) * (1 - squeezed)
            out.append((name, int(name[1]) - 1, solids.cylinder(a, b, outside), solids.cylinder(a, b, thin)))
    return out


def pin_missing(name):
    """Whether the drawn part has no thread for this stop's screw where its ring is taken to be."""
    part = solids.parts()[{"J1": "base top", "J2": "shoulder bracket", "J3": "upper arm"}[name]]
    holes = [h for h in solids.Probe(part).rounds() if h["whole"] and abs(2 * h["r"] - D.M8_TAP) < .02]
    for n, _, full, _ in rings(0):
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(full, g)
        c = np.array([g.CentreOfMass().X(), g.CentreOfMass().Y(), g.CentreOfMass().Z()])
        if n == name and not any(np.linalg.norm(np.cross(h["at"] - c, h["axis"])) < .05 for h in holes):
            return True
    return False


def heads():
    """The heads of all screws that stand on metal, one compound for each group: (name, link, compound). Of the stops' also the
    end that stands out."""
    out, drawn, joints = [], solids.parts(), solids.joints()
    for line in screws.SCREWS:
        name, head, part = line[0], line[3], line[5]
        if part.endswith("cover") or name == "base to bench":
            continue
        group, build = TopoDS_Compound(), BRep_Builder()
        build.MakeCompound(group)
        high = screws.HEAD_HIGH[head]
        at, into = fit.screw_places(line, drawn, joints)
        for p in at:
            build.Add(group, solids.cylinder(p, p - high * into, head))
            inside = {"elbow's stop in the upper arm": D.UPPER_THICK - D.FOLD_SINK, "shoulder's stops in the bracket": D.PHU20_SEAT + D.SHOULDER_COLLAR,
                      "base turn's stop in the top plate": D.BASE_SEAT + D.TOP_POCKET}.get(name)
            if inside:
                build.Add(group, solids.cylinder(p + inside * into, p + line[2] * into, D.STOP_PIN))
        out.append((f"screws, {name}", LINK[part], group))
    return out


def bound(shape, more=0.0):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b)
    b.Enlarge(more)
    return b


def about(joint, degrees):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(solids.pnt(joint["face"]), solids.direction(joint["axis"])), math.radians(degrees))
    return t


def turned(shape, joint, degrees):
    return BRepBuilderAPI_Transform(shape, about(joint, degrees), True).Shape()


def upright(joints):
    """The elbow joint as it stands with the upper arm turned upright."""
    t, elbow = about(joints["J2"], -90), joints["J3"]
    return dict(elbow, face=np.array(solids.pnt(elbow["face"]).Transformed(t).Coord()), axis=np.array(solids.direction(elbow["axis"]).Transformed(t).Coord()))


def bodies(fitted=()):
    """Everything that can meet: (name, link, solid)."""
    out = [(n, LINK[n], s) for n, s in solids.parts().items()]
    for i, (n, j) in enumerate(solids.joints().items(), 1):
        shapes = solids.joint_shapes(j)
        out += [(f"{n}'s body", i - 1, s) for s in shapes["body"]] + [(f"{n}'s output", i, s) for s in shapes["output"]]
    for b, pieces in solids.bought(fitted):
        if not b["name"].startswith(("stop ring", *ON_THE_BENCH)):
            out += [(b["name"], 0 if b["on"] == "bench" else int(b["on"][1]), s) for s in pieces]
    return out + heads()


def without_a_tool():
    """All that can meet and is no tool on J6, whatever else is fitted: our own boards as well as what is there without them, and what a tool has further down."""
    out, names = [], set()
    for fitted in solids.bought_items.FITTINGS:
        out += [b for b in bodies(fitted) if b[0] not in names and (b[1] < 6 or not TOOLS & set(fitted))]
        names = {n for n, _, _ in out}
    return out


def tool_turns(fitted):
    """The least room between a tool, turned by J6, and what does not turn with it: (mm, which, angle), and the names of what turned."""
    joint, all_, best = solids.joints()["J6"], bodies(fitted), (99.0, "", 0)
    bare = {n for n, _, _ in bodies()}
    still = [(n, s, bound(s, NEAR)) for n, link, s in all_ if link < 6 and n != "J6's body"]
    tool = [(n, s) for n, link, s in all_ if link == 6 and n not in bare]
    for angle in range(-170, 171, 10):
        for n, s in tool:
            t = turned(s, joint, angle)
            box = bound(t)
            for m, f, fbox in still:
                if not fbox.IsOut(box):
                    d = BRepExtrema_DistShapeShape(t, f).Value()
                    if d < best[0]:
                        best = d, f"{m} and {n}", angle
    return best, {n for n, _ in tool}


def sweep(job):
    """One joint one way: the angles at which its stop is met and its ring squeezed, the first other meeting, and the names of all that was looked at."""
    name, sign, squeezed = job
    joint, number = solids.joints()[name], int(name[1])
    low, high = joint["limit"]
    limit = high if sign > 0 else -low
    stops = [(link, full, flat) for n, link, full, flat in rings(squeezed) if n == name]
    everything = without_a_tool()
    names = {n for n, _, _ in everything} | {s["name"] for s in solids.bought_items.shapes() if s.get("stops") == name}
    if name == "J3":            # the elbow folds with the upper arm upright: with it level the wrist reaches the base first
        shoulder = solids.joints()["J2"]
        up = lambda s: turned(s, shoulder, -90)
        everything = [(n, link, up(s) if link >= 2 else s) for n, link, s in everything]
        stops = [(link, up(full), up(flat)) for link, full, flat in stops]
        joint = upright(solids.joints())
    all_ = [(n, link, s, bound(s)) for n, link, s in everything]
    fixed, moving = [b for b in all_ if b[1] < number], [b for b in all_ if b[1] >= number]
    own = {f"{name}'s body", f"{name}'s output"}
    runs = {s["name"] for f in solids.bought_items.FITTINGS for s in solids.bought_items.shapes(f) if s["kind"] == "wire"}

    def meets(angle):
        for n, _, s, _ in moving:
            t = turned(s, joint, sign * angle)
            box = bound(t)
            for m, _, f, fbox in fixed:
                if n in own or m in own or fbox.IsOut(box) or (solids.bought_items.is_wire(n) and solids.bought_items.is_wire(m)):
                    continue
                if solids.common(f, t) > .5:
                    return f"{m} and {n}"
        return None

    def too_near(angle):
        """What comes nearer than CLEAR. Not wires that run from one link to the next, nor what stands on the joint itself."""
        for n, _, s, _ in moving:
            t = turned(s, joint, sign * angle)
            box = bound(t, CLEAR)
            for m, _, f, fbox in fixed:
                if n in own or m in own or fbox.IsOut(box) or {n, m} & runs or n.startswith("stop") or m.startswith("stop"):
                    continue
                d = BRepExtrema_DistShapeShape(t, f).Value()
                if d < CLEAR:
                    return f"{m} and {n} come within {d:.2f} mm"
        return None

    def ring_met(angle, flat):
        for _, full, thin in stops:
            for _, link, s, box in moving:
                if link == number and solids.common(thin if flat else full, turned(s, joint, sign * angle)) > .05:
                    return True
        return False

    def apart(angle):
        """Degrees between the first and the last of a joint's rings to be met: the shoulder's two have to be met together."""
        each = [first(lambda a, one=full, on=link: any(l == number and solids.common(one, turned(s, joint, sign * a)) > .05 for _, l, s, _ in moving), angle - 1, angle + 3, .25, .01)
                for link, full, _ in stops]
        return max(each) - min(each) if all(each) else 99.0

    def first(test, a, b, step, fine):
        while a <= b and not test(a):
            a += step
        if a > b:
            return None
        lo, hi = a - step, a
        while hi - lo > fine:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if test(mid) else (mid, hi)
        return hi
    def hard(n):
        return n in LINK or n.endswith(("'s body", "'s output")) or n.startswith("screws, ")

    def metal(angle):
        """The two pieces of metal that are nearest each other at this angle, if they have met: (their names, the place)."""
        for n, _, s, _ in moving:
            if not hard(n) or n in own:
                continue
            t = turned(s, joint, sign * angle)
            box = bound(t, TOUCH)
            for m, _, f, fbox in fixed:
                if hard(m) and m not in own and not fbox.IsOut(box):
                    near = BRepExtrema_DistShapeShape(t, f)
                    if near.Value() < TOUCH:
                        p = near.PointOnShape1(1)
                        return f"{m} and {n}", np.array([p.X(), p.Y(), p.Z()])
        return None

    stop = first(lambda a: ring_met(a, False), limit - 6, limit + 25, 2.0, .1) if stops else None
    flat = first(lambda a: ring_met(a, True), stop, stop + 20, 1.0, .1) if stop else None
    met = None
    if not stops:               # no ring: where does metal meet metal past the limit, and how far from the axis?
        angle = first(lambda a: metal(a) is not None, limit, min(limit + SEARCH, 180.0), 1.0, .1)
        if angle is not None:
            what, place = metal(angle)
            v = place - joint["face"]
            met = (angle, what, float(np.linalg.norm(v - (v @ joint["axis"]) * joint["axis"])))
    if stop and len(stops) > 1 and (off := apart(stop)) > TOGETHER:
        return name, sign, limit, stop, flat, (stop, f"its two rings are met {off:.2f}° apart"), met, names
    end = min(flat or limit, 180.0)
    # everything else: every 15 degrees on the way, then close steps at the end
    for a in [*np.arange(15.0, end, 15.0), limit, (limit + end) / 2, end]:
        by = meets(float(a))
        if by:
            return name, sign, limit, stop, flat, (float(a), f"{by} meet"), met, names
    by = too_near(limit)
    return name, sign, limit, stop, flat, (limit, by) if by else None, met, names


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    hits = dynamics.stop_hits()
    jobs, bad = [(f"J{i}", s, hits.get(f"J{i}", {}).get("squeeze", 0)) for i in range(1, 7) for s in (1, -1)], 0
    tools = [f for f in solids.bought_items.FITTINGS if TOOLS & set(f)]
    left = looked.Looked("turned with the joints", looked.things(), {f"{n}*": "on the bench, watched by the simulator" for n in ON_THE_BENCH})
    with side_by_side(8) as pool:
        turning = pool.map(tool_turns, tools)
        for name, sign, limit, stop, flat, other, met, names in pool.map(sweep, jobs):
            wrong, hit = [], ""
            left.at(*names)
            if name in D.STOP_RING:
                if pin_missing(name):
                    wrong.append("the drawn part has no hole for its stop's pin")
                if stop is None:
                    wrong.append("its stop is never met")
                elif stop < limit + PAST:
                    wrong.append(f"its stop is less than {PAST:.0f}° past the limit")
            if other:
                wrong.append(f"{other[1]} at {sign * other[0]:+.0f}°")
            if met:
                angle, what, lever = met
                joint = solids.joints()[name]
                gear, force = dynamics.metal_hit(int(name[1]) - 1, lever)
                hit = (f", but {what} meet at {sign * angle:+.1f}°, metal on metal, {lever:.0f} mm from the axis: a runaway at {joint['speed_limit']:.0f}°/s winds its "
                       f"gear to {gear:.0f} of {joint['spec']['momentary_torque']:.0f} N·m and presses its bearing sideways with {force:.0f} of {joint['spec']['radial_load']:.0f} N")
                screws = {what: stands / twist for what, twist, stands in loads.at_a_stop(name, [(gear, force)])}
                hit += "".join(f"; {k}: x{v:.2f}" for v, k in sorted((v, k) for k, v in screws.items())[:2])
                if weak := [k for k, v in screws.items() if v < loads.asked(k)]:
                    wrong.append(f"a runaway into the metal is too much for its screws, less than x{loads.ASKED:g} or, with one missing, x{loads.ASKED_MISSING:g}: {'; '.join(weak)}")
                if angle < limit + PAST:
                    wrong.append(f"metal meets less than {PAST:.0f}° past the limit")
                if gear > joint["spec"]["momentary_torque"] or force > joint["spec"]["radial_load"]:
                    wrong.append("a runaway into the metal is too much for the joint: lower its speed limit in arm/arm.toml")
            bad += bool(wrong)
            where = f"stop met at {sign * stop:+.1f}°, after a runaway hits it {sign * flat:+.1f}°" if stop and flat else f"no stop, free up to the limit{hit}" if not other else ""
            print(f"  {'FAIL' if wrong else 'pass'}  {name} to {sign * limit:+.0f}°: {'; '.join([where] * bool(where) + wrong)}")
        for fitted, ((d, which, angle), names) in zip(tools, turning):
            left.at(*names)
            bad += d < NEAR
            print(f"  {'FAIL' if d < NEAR else 'pass'}  J6 turns {' and '.join(fitted)} past everything" + (f": {which} come within {d:.1f} mm at {angle:+d}°" if d < NEAR else f" with {NEAR:.0f} mm to spare"))
    for w in left.missing():
        print(f"  FAIL  {w}")
    bad += len(left.missing())
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
