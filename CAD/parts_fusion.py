"""What every part-drawing script shares: building solids, finding the placed joints and their
bolt holes, putting parts into the assembly, checking and exporting them.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active. The scripts
that use it are one per group of parts, in CAD/wrist, CAD/forearm, CAD/shoulder and CAD/base.
Each has build(), report() and export().
"""

import importlib
import math
import tomllib
from pathlib import Path

import adsk.core
import adsk.fusion

import dims
import mounts as mounted
import stamp

importlib.reload(mounted)

REPO = Path(__file__).resolve().parents[1]
MM = 0.1                    # Fusion's API works in cm
ASSEMBLY_NAME = "OpenMechArm assembly"
ATTR_GROUP = "OpenMechArm"
ATTR_JOINT = "joint"
ATTR_PART = "part"
DENSITY = 2.70e-6           # kg per mm³, aluminium 6061
METAL = "Dark Grey"


# ---------------------------------------------------------------- geometry, in mm

def pt(v):
    return adsk.core.Point3D.create(v[0] * MM, v[1] * MM, v[2] * MM)


def add(a, b, k=1.0):
    return [a[i] + k * b[i] for i in range(3)]


def plane(axis):
    """The two directions across a joint's axis that angles are measured in: from u towards v."""
    k = max(range(3), key=lambda i: abs(axis[i]))
    others = [i for i in range(3) if i != k]
    u, v = [0.0] * 3, [0.0] * 3
    u[others[0]] = 1.0
    v[others[1]] = 1.0
    return k, others, u, v


def around(centre, axis, radius, angle):
    _, _, u, v = plane(axis)
    a = math.radians(angle)
    return add(add(centre, u, radius * math.cos(a)), v, radius * math.sin(a))


class Solid:
    """A body being built from boxes and cylinders."""

    def __init__(self):
        self.tm = adsk.fusion.TemporaryBRepManager.get()
        self.body = None

    def _box(self, lo, hi):
        lo, hi = [min(p) for p in zip(lo, hi)], [max(p) for p in zip(lo, hi)]      # any two opposite corners
        centre = [(lo[i] + hi[i]) / 2 for i in range(3)]
        size = [(hi[i] - lo[i]) * MM for i in range(3)]
        obb = adsk.core.OrientedBoundingBox3D.create(
            pt(centre), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), *size)
        return self.tm.createBox(obb)

    def _cyl(self, a, b, d):
        return self.tm.createCylinderOrCone(pt(a), d / 2 * MM, pt(b), d / 2 * MM)

    def _cone(self, a, da, b, db):
        return self.tm.createCylinderOrCone(pt(a), da / 2 * MM, pt(b), db / 2 * MM)

    def _apply(self, tool, kind):
        if self.body is None:
            self.body = tool
        else:
            self.tm.booleanOperation(self.body, tool, kind)

    def add_box(self, lo, hi):
        self._apply(self._box(lo, hi), adsk.fusion.BooleanTypes.UnionBooleanType)

    def add_cyl(self, a, b, d):
        self._apply(self._cyl(a, b, d), adsk.fusion.BooleanTypes.UnionBooleanType)

    def add_solid(self, other):
        self._apply(self.tm.copy(other.body), adsk.fusion.BooleanTypes.UnionBooleanType)     # a copy: an empty solid takes the body over

    def cut_box(self, lo, hi):
        self._apply(self._box(lo, hi), adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def cut_cyl(self, a, b, d):
        self._apply(self._cyl(a, b, d), adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def cut_cone(self, a, da, b, db):
        self._apply(self._cone(a, da, b, db), adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def cut_solid(self, other):
        self._apply(other.body, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def cut_slab(self, centre, along, across, length, width, height):
        """Cut a box that lies any way round: `length` along `along`, `width` along `across`,
        `height` along the direction square to both; `centre` is its middle."""
        obb = adsk.core.OrientedBoundingBox3D.create(
            pt(centre), adsk.core.Vector3D.create(*along), adsk.core.Vector3D.create(*across),
            length * MM, width * MM, height * MM)
        self._apply(self.tm.createBox(obb), adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def add_slab(self, centre, along, across, length, width, height):
        """The same box as cut_slab's, added."""
        obb = adsk.core.OrientedBoundingBox3D.create(
            pt(centre), adsk.core.Vector3D.create(*along), adsk.core.Vector3D.create(*across),
            length * MM, width * MM, height * MM)
        self._apply(self.tm.createBox(obb), adsk.fusion.BooleanTypes.UnionBooleanType)

    def keep_inside(self, other):
        self.tm.booleanOperation(self.body, other.body, adsk.fusion.BooleanTypes.IntersectionBooleanType)


def rounded(lo, hi, k, r):
    """A box whose four edges along axis k (0, 1 or 2) are round: what a cutter coming along k
    leaves of a pocket, or a plate with round corners."""
    i, j = [n for n in range(3) if n != k]
    s = Solid()
    for a in (i, j):
        p, q = list(lo), list(hi)
        p[a], q[a] = lo[a] + r, hi[a] - r
        s.add_box(p, q)
    for u in (lo[i] + r, hi[i] - r):
        for v in (lo[j] + r, hi[j] - r):
            p, q = list(lo), list(hi)
            p[i] = q[i] = u
            p[j] = q[j] = v
            s.add_cyl(p, q, 2 * r)
    return s


def neck(x, z, r, half, to, y0, y1, curve):
    """What fills the corner between a round end (radius r about x, z) and the bar that leaves it towards `to`: a curve
    of that radius, which touches both."""
    s = Solid()
    out = half + curve
    far = math.sqrt((r + curve) ** 2 - out ** 2)
    a, b = sorted((x, x + to * far))
    s.add_box([a, y0, z - out], [b, y1, z + out])
    for side in (-1, 1):
        s.cut_cyl([x + to * far, y0 - 1, z + side * out], [x + to * far, y1 + 1, z + side * out], 2 * curve)
        # outside the line from the end's middle to the curve's nothing is wanted: the end is round there already
        k = [to * far, side * out]
        n = [-side * to * k[1] / math.hypot(*k), side * to * k[0] / math.hypot(*k)]
        s.cut_slab([x + n[0] * 100, (y0 + y1) / 2, z + n[1] * 100], [k[0], 0, k[1]], [0, 1, 0], 400, 2 * (y1 - y0), 200)
    return s


def drill(solid, at, into, deep, d):
    """A hole from the point `at` on a face, `deep` into the part along the direction `into`."""
    solid.cut_cyl(add(at, into, -1), add(at, into, deep), d)


def round_edge(solid, at, a, b, r, length):
    """Round a square outside edge. `at` is its middle; a and b are the two directions square to it that lead from it
    into the metal, each along one of its faces; `length` of the edge is rounded."""
    e = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    tool = Solid()
    tool.add_slab(add(add(at, a, (r - .5) / 2), b, (r - .5) / 2), e, a, length, r + .5, r + .5)
    axis = add(add(at, a, r), b, r)
    tool.cut_cyl(add(axis, e, -length / 2 - 1), add(axis, e, length / 2 + 1), 2 * r)
    solid.cut_solid(tool)


def chamfer_edge(solid, at, a, b, size, length):
    """Cut a square outside edge off at 45 degrees, `size` along each face; at, a, b and length as in round_edge."""
    k = 1 / math.sqrt(2)
    e = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    out = [-(p + q) * k for p, q in zip(a, b)]
    middle = add(add(at, a, size / 2), b, size / 2)
    solid.cut_slab(add(middle, out, size), e, [(p - q) * k for p, q in zip(a, b)], length, 3 * size, 2 * size)


def bevel(solid, at, out, d, leg=None):
    """Take the sharp edge off a hole's mouth: `at` its centre on the face, `out` the way out of the metal."""
    leg = leg or dims.WIRE_EDGE
    solid.cut_cone(add(at, out, 0.5), d + 2 * leg + 1.0, add(at, out, -leg), d)


def _unit(a, b):
    v = [q - p for p, q in zip(a, b)]
    long = math.sqrt(sum(k * k for k in v))
    return [k / long for k in v], long


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def groove(solid, points, out, wide, deep):
    """A slot of one width along points on a face, round at every point: what one cutter leaves."""
    for p in points:
        solid.cut_cyl(add(p, out, -deep), add(p, out, 1), wide)
    for a, b in zip(points, points[1:]):
        along, long = _unit(a, b)
        solid.cut_slab(add(add(a, along, long / 2), out, (1 - deep) / 2), along, _cross(out, along), long, wide, deep + 1)


def bevel_slot(solid, a, b, out, wide, leg):
    """Take the sharp edge off a straight slot with round ends: a and b are the ends' centres on the face."""
    for p in (a, b):
        bevel(solid, p, out, wide, leg)
    along, long = _unit(a, b)
    side, tool, over = _cross(out, along), Solid(), 0.5
    middle, k = add(a, along, long / 2), 1 / math.sqrt(2)
    tool.add_slab(add(middle, out, (over - leg) / 2), along, side, long, wide + 2 * (leg + over), leg + over)
    for s in (1, -1):               # its two flanks lean outwards at 45 degrees
        away = [k * s * p - k * q for p, q in zip(side, out)]
        foot = add(add(middle, side, s * wide / 2), out, -leg)
        tool.cut_slab(add(foot, away, 20.0), along, _cross(away, along), long + 2, 100.0, 40.0)
    solid.cut_solid(tool)


def lobe_centres(foot, axis, r, at, wide, root):
    """A round lobe on a round plate's rim: its own centre in the plane of `foot`, and those of its two roundings into the rim."""
    out, far = _unit(foot, [p - axis[k] * sum(a * (q - f) for a, q, f in zip(axis, at, foot)) for k, p in enumerate(at)])
    side = _cross(axis, out)
    turn = math.acos(((r + root) ** 2 + far ** 2 - (wide + root) ** 2) / (2 * (r + root) * far))
    return add(foot, out, far), [add(foot, [math.cos(turn) * o + s * math.sin(turn) * q for o, q in zip(out, side)], r + root) for s in (-1, 1)]


def lobe(solid, foot, axis, thick, r, at, wide, root):
    """A round lobe on a round plate's rim (radius r), of radius `wide` about `at`, and `root` the radius where it runs into the rim."""
    spot, middles = lobe_centres(foot, axis, r, at, wide, root)
    solid.add_cyl(spot, add(spot, axis, thick), 2 * wide)
    for middle in middles:              # the rounding's centre; where it touches the rim, and the lobe
        way = _unit(foot, middle)[0]
        on_rim, on_lobe = add(foot, way, r), add(middle, _unit(middle, spot)[0], root)
        along, long = _unit(on_rim, on_lobe)
        inwards, web = _cross(axis, along), Solid()
        if sum(p * q for p, q in zip(inwards, way)) > 0:
            inwards = [-v for v in inwards]
        web.add_slab(add(add(add(on_rim, along, long / 2), inwards, 2.0), axis, thick / 2), along, inwards, long, 4.0, thick)
        web.cut_cyl(add(middle, axis, -1), add(middle, axis, thick + 1), 2 * root)
        solid.add_solid(web)


def slot_corners(solid, a, b, out, wide, deep, ends, r):
    """Round the two upright corners where a straight slot from a to b (on the face) runs out at b: what the cutter leaves when it goes round
    them. `ends` is the outline there, one for each side of the slot or one for both: (centre on the face, radius, whether the metal is inside it)."""
    along, _ = _unit(a, b)
    side, half = _cross(out, along), wide / 2
    where = lambda p, way: sum((q - o) * w for q, o, w in zip(p, a, way))
    at = lambda x, y, z: add(add(add(a, along, x), side, y), out, z)
    ends = sorted(ends, key=lambda e: where(e[0], side))
    for s, (q, R, inside) in ((-1, ends[0]), (1, ends[-1])):
        x, y, reach = where(q, along), s * where(q, side), R - r if inside else R + r
        up = math.sqrt(reach ** 2 - (half + r - y) ** 2)
        middle, touch = x + up, y + (half + r - y) * R / reach          # the rounding's centre, and how far out it touches the outline
        lo, hi = (middle, x + R + 2.0) if inside else (x + up * R / reach - 0.5, middle)
        tool = Solid()
        tool.add_slab(at((lo + hi) / 2, s * (half - 0.2 + touch) / 2, (1 - deep) / 2), along, side, hi - lo, touch - half + 0.2, deep + 1)
        tool.cut_cyl(at(middle, s * (half + r), -deep - 1), at(middle, s * (half + r), 2), 2 * r)
        solid.cut_solid(tool)


def quarter_turns(p, k):
    """A point of the XY plane, turned k quarter turns about Z."""
    x, y = p[0], p[1]
    for _ in range(k % 4):
        x, y = -y, x
    return [x, y, *p[2:]]


def mounts(solid, part):
    """Drill every hole that mounts.py lists for this part."""
    for _, _, thread, deep, _, into, places in mounted.of(part):
        for at in places:
            drill(solid, at, into, deep, mounted.DRILL[thread])


def rim(solid, joint, reach, base):
    """The rim that centres a part on a PHU's output: it reaches `reach` back from the output face, past the end
    cap onto the ground diameter. `base` is how far in front of the output face its foot stands in the part."""
    c, a, d = joint["output_face"], joint["axis"], joint["spec"]["out_d"]
    solid.add_cyl(add(c, a, -reach), add(c, a, base), d + 2 * dims.RIM_WALL)
    solid.cut_cyl(add(c, a, -reach - 1), c, d)


def zero_at(joint, level):
    """The centre of a joint's zero pin (dims.ZERO_AT), on the face at `level` along its axis."""
    k = plane(joint["axis"])[0]
    at = around(joint["output_face"], joint["axis"], *dims.ZERO_AT[joint["name"]])
    at[k] = level
    return at


def zero_slot(solid, joint, low, high):
    """A joint's zero pin's slot, between two levels along its axis: as wide as the pin, dims.ZERO_SLOT long, pointing at the axis."""
    k = plane(joint["axis"])[0]
    r, angle = dims.ZERO_AT[joint["name"]]
    more = (dims.ZERO_SLOT - dims.ZERO_PIN) / 2
    ends = [around(joint["output_face"], joint["axis"], r + side * more, angle) for side in (-1, 1)]
    for p in ends:
        a, b = list(p), list(p)
        a[k], b[k] = low, high
        solid.cut_cyl(a, b, dims.ZERO_PIN)
    middle = [(p + q) / 2 for p, q in zip(*ends)]
    middle[k] = (low + high) / 2
    out = [q - p for p, q in zip(*ends)]
    out[k] = 0.0
    solid.cut_slab(middle, [float(i == k) for i in range(3)], out, abs(high - low), 2 * more, dims.ZERO_PIN)


# ---------------------------------------------------------------- the assembly and its joints

def joints():
    """The joints of arm/arm.toml by name, each with its catalogue entry as "spec"."""
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    return {j["name"]: dict(j, spec=catalogue[j["model"]]) for j in arm["joint"]}


def design():
    app = adsk.core.Application.get()
    doc = app.activeDocument
    if not doc.name.startswith(ASSEMBLY_NAME):
        raise RuntimeError(f"the active document is {doc.name!r}; open and activate {ASSEMBLY_NAME!r} first")
    return adsk.fusion.Design.cast(app.activeProduct)


def tagged(root, attr):
    found = {}
    for occ in root.occurrences:
        a = occ.attributes.itemByName(ATTR_GROUP, attr)
        if a:
            found[a.value] = occ
    return found


def _bodies(occ):
    for b in occ.bRepBodies:
        yield occ, b
    for c in occ.childOccurrences:
        yield from _bodies(c)


def holes(occ, joint, max_radius=2.0):
    """Every small round hole or pin in a placed joint model that runs along the joint's axis.

    Each is a dict: r (its radius), across (its distance from the axis), angle (degrees, see
    plane()), lo and hi (where it starts and ends along the axis, from the output face; in front
    of the face is positive).
    """
    c, axis = joint["output_face"], joint["axis"]
    k, others, _, _ = plane(axis)
    sign = axis[k]
    found = []
    for o, body in _bodies(occ):
        for f in body.faces:
            g = f.geometry
            if g.surfaceType != adsk.core.SurfaceTypes.CylinderSurfaceType or g.radius / MM > max_radius:
                continue
            if abs(g.axis.asArray()[k]) < 0.999:
                continue
            origin = [v / MM for v in g.origin.asArray()]
            u, v = origin[others[0]] - c[others[0]], origin[others[1]] - c[others[1]]
            box = f.boundingBox
            ends = sorted(((box.minPoint.asArray()[k] / MM - c[k]) * sign, (box.maxPoint.asArray()[k] / MM - c[k]) * sign))
            found.append({"r": g.radius / MM, "across": math.hypot(u, v), "lo": ends[0], "hi": ends[1],
                          "angle": round(math.degrees(math.atan2(v, u)) % 360, 1)})
    return found


def angles(found, joint_name, what, count):
    """The distinct angles of the holes found, checked against how many the drawing shows."""
    result = sorted({h["angle"] for h in found})
    if len(result) != count:
        raise RuntimeError(f"{joint_name}: found {len(result)} {what} in the model, expected {count}")
    return result


def phu_patterns(occ, joint, output_circle, ring_circle, output=16, ring=12):
    """A joint model's bolt patterns as it stands in the assembly, as angles in degrees.

    output: its output holes, each a Ø3.5 clearance with the M3 thread below it (EYOU's own screws beside them sit deeper).
    ring: the M3 threads in its housing ring that are ours to use.
    """
    found = holes(occ, joint, 2.0)
    ring_face = -joint["spec"]["ring_to_output"]
    outs = [h for h in found if abs(h["across"] - output_circle / 2) < 0.1 and abs(h["r"] - 1.75) < 0.06
            and abs(h["hi"]) < 0.5 and h["lo"] < -2.5]
    rings = [h for h in found if abs(h["across"] - ring_circle / 2) < 0.1 and abs(h["r"] - 1.25) < 0.06
             and abs(h["hi"] - ring_face) < 1.0]
    name = joint["name"]
    return {"output": angles(outs, name, "output bolt holes", output), "ring": angles(rings, name, "ring threads", ring)}


def hold(solid, joint, ring_angles, circle, seat, pocket, hole, bore_extra, head_bore=None, under_head=None):
    """Cut what holding a joint needs into a wall that spans its ring face - pocket to + seat:
    the pocket that centres the ring, the bore its output stage turns in, and the screw holes on
    `circle`. With head_bore, each screw's head is sunk to leave under_head of wall under it."""
    c, a, spec = joint["output_face"], joint["axis"], joint["spec"]
    face = add(c, a, -spec["ring_to_output"])
    solid.cut_cyl(add(face, a, -pocket - 1), face, spec["ring_d"])
    solid.cut_cyl(add(face, a, -1), add(face, a, seat + 1), spec["out_d"] + bore_extra)
    for angle in ring_angles:
        at = around(face, a, circle / 2, angle)
        solid.cut_cyl(add(at, a, -1), add(at, a, seat + 1), hole)
        if head_bore:
            solid.cut_cyl(add(at, a, under_head), add(at, a, seat + 1), head_bore)


def carry(solid, joint, output_angles, circle, thickness, hole, head_bore, under_head, centre_hole):
    """Cut what bolting onto a joint's output needs into a plate `thickness` thick on it: the
    screw holes on `circle` with their heads sunk, and the cable's hole at the bore."""
    c, a = joint["output_face"], joint["axis"]
    solid.cut_cyl(add(c, a, -1), add(c, a, thickness + 1), centre_hole)
    for angle in output_angles:
        at = around(c, a, circle / 2, angle)
        solid.cut_cyl(add(at, a, -1), add(at, a, thickness + 1), hole)
        solid.cut_cyl(add(at, a, under_head), add(at, a, thickness + 1), head_bore)


# ---------------------------------------------------------------- putting parts into the assembly

def _colour(dsn, body, colour):
    name = "part " + colour
    look = dsn.appearances.itemByName(name)
    if not look:
        libraries = adsk.core.Application.get().materialLibraries
        for lib_name in ("Fusion Appearance Library", "Fusion 360 Appearance Library"):
            library = libraries.itemByName(lib_name)
            source = library.appearances.itemByName(f"Paint - Enamel Glossy ({colour})") if library else None
            if source:
                look = dsn.appearances.addByCopy(source, name)
                break
    if look:
        body.appearance = look


def remove(names):
    """Take drawn parts of these names out of the assembly: parts a redesign no longer has."""
    for name, occ in tagged(design().rootComponent, ATTR_PART).items():
        if name in names:
            occ.deleteMe()
            print("removed", name)


def draw(solids, colour=METAL):
    """Put each solid into the assembly as a component of its name, replacing one drawn before."""
    dsn = design()
    root = dsn.rootComponent
    for name, occ in tagged(root, ATTR_PART).items():
        if name in solids:
            occ.deleteMe()
    parametric = dsn.designType == adsk.fusion.DesignTypes.ParametricDesignType
    for name, solid in solids.items():
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        occ.attributes.add(ATTR_GROUP, ATTR_PART, name)
        if parametric:
            base = occ.component.features.baseFeatures.add()
            base.startEdit()
            occ.component.bRepBodies.add(solid.body, base)
            base.finishEdit()
        else:
            occ.component.bRepBodies.add(solid.body)
        body = occ.component.bRepBodies.item(0)
        body.name = name
        _colour(dsn, body, colour)
        occ.isGroundToParent = True
        print("drew", name)
    adsk.core.Application.get().activeViewport.fit()


def report(names, joint_names, density=DENSITY):
    """Each part's mass, centre of mass and size; then whether any of them cuts into one of the
    named joints or into another drawn part."""
    dsn = design()
    root = dsn.rootComponent
    parts = tagged(root, ATTR_PART)
    for name in names:
        body = parts[name].component.bRepBodies.item(0)
        box = body.boundingBox
        lo = [v / MM for v in box.minPoint.asArray()]
        hi = [v / MM for v in box.maxPoint.asArray()]
        com = [v / MM for v in body.physicalProperties.centerOfMass.asArray()]
        mass = body.volume / MM ** 3 * density
        print(f"{name}: {mass:.3f} kg, centre of mass [{com[0]:.1f}, {com[1]:.1f}, {com[2]:.1f}], "
              f"from [{lo[0]:.1f}, {lo[1]:.1f}, {lo[2]:.1f}] to [{hi[0]:.1f}, {hi[1]:.1f}, {hi[2]:.1f}]")
    things = adsk.core.ObjectCollection.create()
    for occ in parts.values():
        things.add(occ)
    for jname, occ in tagged(root, ATTR_JOINT).items():
        if jname in joint_names:
            things.add(occ)
    found = dsn.analyzeInterference(dsn.createInterferenceInput(things))
    # The analysis names the two bodies by their components. A vendor model overlaps itself in
    # many places (its screws are drawn solid in their holes); only overlaps with the
    # named parts count.
    worst = {}
    for r in found:
        a, b = (e.parentComponent.name for e in (r.entityOne, r.entityTwo))
        if not (a in names or b in names):
            continue
        key = tuple(sorted((a, b), key=lambda n: n not in names))
        worst[key] = max(worst.get(key, 0.0), r.interferenceBody.volume / MM ** 3)
    print(f"overlap check: {found.count} overlaps in all, {len(worst)} of them with these parts")
    clean = True
    for (a, b), vol in sorted(worst.items()):
        if vol < 0.1:
            print(f"  size for size: {a} / {b} ({vol:.2f} mm³)")
        else:
            clean = False
            print(f"  OVERLAP {a} / {b}: {vol:.2f} mm³")
    if clean:
        print("no part cuts into a joint or another part")


def export(names, folder):
    dsn = design()
    parts = tagged(dsn.rootComponent, ATTR_PART)
    for name in names:
        path = Path(folder) / (name.replace(" ", "-") + ".step")
        dsn.exportManager.execute(dsn.exportManager.createSTEPExportOptions(str(path), parts[name].component))
        print("wrote", path.name)
    importlib.reload(stamp)
    stamp.write([f"{Path(folder).name}/{name.replace(' ', '-')}.step" for name in names])


def swing(moving, joint, angle_list, against):
    """Turn the named drawn parts about a joint's axis and report, for each angle in degrees, how
    much of them then lies inside the parts named in `against`. Nothing in the design is changed."""
    dsn = design()
    parts = tagged(dsn.rootComponent, ATTR_PART)
    tm = adsk.fusion.TemporaryBRepManager.get()
    axis_point = pt(joint["output_face"])
    axis = adsk.core.Vector3D.create(*joint["axis"])
    for angle in angle_list:
        turn = adsk.core.Matrix3D.create()
        turn.setToRotation(math.radians(angle), axis, axis_point)
        hits = []
        for m in moving:
            for a in against:
                moved = tm.copy(parts[m].bRepBodies.item(0))
                tm.transform(moved, turn)
                fixed = tm.copy(parts[a].bRepBodies.item(0))
                tm.booleanOperation(moved, fixed, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                vol = moved.volume / MM ** 3 if moved.faces.count else 0.0
                if vol > 0.01:
                    hits.append(f"{m} in {a}: {vol:.0f} mm³")
        print(f"{joint['name']} at {angle:+.0f} deg:", "; ".join(hits) if hits else "clear")
