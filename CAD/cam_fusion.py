"""Makes the tool paths of the milled parts in Fusion's Manufacture workspace, from what CAD/cam.py planned.

Runs inside Fusion (its own Python). It works on the parts' STEP files, as a shop does, in a document of its own that is thrown away afterwards; the assembly is not touched.

  run("work", name)     does the next pieces of work on one part and comes back within about half a minute: sets it up, makes the tool paths, writes
                        them out as numbers (out/making/<part>/<clamping>-<step>.path) with Fusion's own times (times.json). Again until it says "finished"
  run("print", "prints")      brings each printed part of CAD/printing.toml in that has changed since, runs the checker of the owner's skill design-for-3dp on it as it
                        lies there, and takes it out again; the checker's words go to out/making/<part>/print.json. Again until it says "finished", then "close"
  run("pictures", "manual")   the assembly manual's pictures, from what CAD/manual.py model wrote. Again until it says "finished", then "close"
  run("close", name)    throws the part's document away. Again as long as it says "WAIT". Then the next part: one document at a time

What a call did, and which documents are open after it, is in out/making/fusion.txt; print() does not come back from Fusion.

One rule: nothing is undone, replaced or closed while Fusion still calculates from it. Its background work goes on after a script has ended, and broke
twice when a script took the part away (2026-12-25). So an error never leaves run(), as Fusion would then undo the whole script; a part is never
brought in twice into one document; and close() waits. One call at a time, and its result read before the next.

Fusion's API cannot run its own simulation of the cutting; CAD/cam.py check does that from the numbers.
"""

import contextlib
import hashlib
import io
import json
import math
import tempfile
import time
import tomllib
import traceback
from pathlib import Path

import adsk
import adsk.cam as K
import adsk.core as C
import adsk.fusion as F

OUT = Path(__file__).resolve().parents[1] / "out" / "making"
CHECKER = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "design-for-3dp" / "scripts" / "dfm_check.py"
CLAIM = OUT.parent / "fusion-in-use.txt"        # who has Fusion (AGENTS.md)
SECONDS = 20
QUIET = 15.0                # seconds since the last piece of leftover stock before a document may go. The longest pause between two pieces was 6
RIGHT_WAY = True            # Fusion clears what lies to the left of an outline; run the other way it mills everything else

# The post processor: every move as plain numbers, in the clamping's own axes. The free licence turns rapid moves into feed moves
POST = """description = "Plain numbers"; vendor = "OpenMechArm"; legal = ""; certificationLevel = 2; minimumRevision = 40783;
extension = "path"; programNameIsInteger = false; setCodePage("ascii"); capabilities = CAPABILITY_MILLING; tolerance = spatial(0.005, MM);
minimumChordLength = spatial(0.05, MM); minimumCircularRadius = spatial(0.01, MM); maximumCircularRadius = spatial(1000, MM);
minimumCircularSweep = toRad(0.01); maximumCircularSweep = toRad(180); allowHelicalMoves = false; allowedCircularPlanes = 0; unit = MM;
var n = createFormat({decimals:3, forceDecimal:false});
function out(x, y, z, f) { writeln(n.format(x) + " " + n.format(y) + " " + n.format(z) + " " + n.format(f)); }
function onSection() { var p = getFramePosition(currentSection.getInitialPosition()); out(p.x, p.y, p.z, 0); }
function onRapid(x, y, z) { out(x, y, z, 0); }
function onLinear(x, y, z, f) { out(x, y, z, f); }
function onCircular(clockwise, cx, cy, cz, x, y, z, f) { linearize(tolerance); }
function onCyclePoint(x, y, z) {
  out(x, y, cycle.clearance, 0); out(x, y, cycle.retract, 0); out(x, y, cycle.bottom, cycle.feedrate);
  out(x, y, cycle.retract, cycle.retractFeedrate ? cycle.retractFeedrate : cycle.feedrate); out(x, y, cycle.clearance, 0);
}
"""


def slug(name):
    return name.replace(" ", "-")


def unit(side):
    v = [0.0, 0.0, 0.0]
    v["xyz".index(side[1])] = 1.0 if side[0] == "+" else -1.0
    return v


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def part_in(doc):
    """Which part's paths this document was opened for by document(); None for everybody else's."""
    a = doc.attributes.itemByName("OpenMechArm", "milling")
    return a.value if a else None


def document(name):
    """The part's own document. It is never saved: the paths are kept as numbers, and the plan makes it again at any time."""
    app = C.Application.get()
    d = next((d for d in app.documents if part_in(d) == name), None)
    if d:
        d.activate()
        return d
    others = [p for d in app.documents if (p := part_in(d))]
    if others:
        raise RuntimeError(f"close {others[0]} first: one document at a time")
    unsaved = [d.name for d in app.documents if d.isModified]
    if unsaved:                                 # if Fusion goes down, that work is lost
        raise RuntimeError(f"not started: {', '.join(unsaved)} has changes that are not saved, and is not ours")
    d = app.documents.add(C.DocumentTypes.FusionDesignDocumentType)
    d.attributes.add("OpenMechArm", "milling", name)
    return d


def cam_of(doc):
    has = lambda: next((p for p in doc.products if p.productType == "CAMProductType"), None)
    if not has():                               # it is there once the workspace has been opened
        C.Application.get().userInterface.workspaces.itemById("CAMEnvironment").activate()
    return K.CAM.cast(has())


def tool_json(t, number):
    g = dict(CSP=False, DC=t["d"], HAND=True, LB=t["reach"], LCF=t["flute"], NOF=t["flutes"], NT=1, OAL=t["reach"] + 35, RE=0, SFDM=t["d"], TA=0, TP=t.get("pitch", 0))
    g |= {"shoulder-diameter": t["d"], "shoulder-length": t["reach"], "thread-profile-angle": 60, "tip-diameter": t["d"], "tip-length": 0, "tip-offset": 0}
    if t["kind"] == "chamfer mill":
        g |= {"TA": 45, "tip-diameter": 0.5, "SFDM": t["d"]}
    elif t["tip"]:
        g |= {"SIG": t["tip"], "tip-diameter": 0}
    d = t["holder"]
    segments = [dict([("height", h), ("lower-diameter", a), ("upper-diameter", b)]) for h, a, b in t["chuck"]]
    turn, feed = t["rpm"], t["feed"]
    preset = dict(description="", name="6061", guid=f"preset {t['name']}", material={"category": "all", "query": "", "use-hardness": False}, n=turn, n_ramp=turn, v_f=feed,
                  v_f_leadIn=feed, v_f_leadOut=feed, v_f_plunge=feed if t["tip"] or "mill" not in t["kind"] else feed / 3, v_f_ramp=feed / 2, v_f_transition=feed, v_f_retract=feed,
                  v_c=math.pi * t["d"] * turn / 1000, f_z=feed / turn / t["flutes"], f_n=feed / turn)
    preset |= {"ramp-angle": 2, "tool-coolant": "flood", "use-stepdown": False, "use-stepover": False, "use-feed-per-revolution": False}
    return json.dumps({"BMC": "carbide", "GRADE": "generic", "description": t["name"], "guid": f"tool {t['name']}", "type": t["kind"], "unit": "millimeters", "vendor": "",
                       "product-id": "", "product-link": "", "geometry": g, "start-values": {"presets": [preset]},
                       "holder": dict(description=f"collet chuck {d}", guid="", gaugeLength=sum(h for h, a, b in t["chuck"]), type="holder", unit="millimeters", vendor="", segments=segments) | {"product-id": "", "product-link": ""},
                       "post-process": {"break-control": False, "comment": "", "diameter-offset": number, "length-offset": number, "live": True, "manual-tool-change": False, "number": number, "turret": 0}})


def put(parameters, **values):
    for name, text in values.items():
        q = parameters.itemByName(name)
        if q is None:
            raise KeyError(f"no parameter {name}")
        if q.isEditable:
            q.expression = text
        elif q.expression != text:
            raise RuntimeError(f"{name} cannot be set to {text} here")


# ---------------------------------------------------------------- the part, its block, its jaws

def bring_in(doc, job):
    """The part from its STEP file, and beside it a component with the block, the jaws and three lines that give directions."""
    app = C.Application.get()
    root = F.Design.cast(doc.products.itemByProductType("DesignProductType")).rootComponent
    app.importManager.importToTarget(app.importManager.createSTEPImportOptions(job["step"]), root)
    part = root.occurrences.item(root.occurrences.count - 1)
    part.attributes.add("OpenMechArm", "part", job["name"])
    around = root.occurrences.addNewComponent(C.Matrix3D.create())
    around.component.name = f"{job['name']}, block and jaws"
    around.attributes.add("OpenMechArm", "around", job["name"])
    comp, temporary = around.component, F.TemporaryBRepManager.get()
    base = comp.features.baseFeatures.add()
    base.startEdit()
    boxes = [("block", job["block"])] + [(f"{number} {kind} {i}", b) for number, c in enumerate(job["clampings"], 1) for kind in ("jaw", "rest", "board") for i, b in enumerate(c[kind], 1)]
    hollow = {f"{number} jaw": c for number, c in enumerate(job["clampings"], 1) if "bored" in c}
    for name, (low, high) in boxes:
        middle = C.Point3D.create(*[(a + b) / 20 for a, b in zip(low, high)])
        box = C.OrientedBoundingBox3D.create(middle, C.Vector3D.create(1, 0, 0), C.Vector3D.create(0, 1, 0), *[(b - a) / 10 for a, b in zip(low, high)])
        body = temporary.createBox(box)
        if name.rsplit(" ", 1)[0] in hollow:                                # a jaw bored round
            c = hollow[name.rsplit(" ", 1)[0]]
            *at, d = c["bored"]
            temporary.booleanOperation(body, rod(temporary, at, unit(c["up"]), -200.0, 200.0, d), F.BooleanTypes.DifferenceBooleanType)
        comp.bRepBodies.add(body, base).name = name
    for number, c in enumerate(job["clampings"], 1):
        for i, (*at, d, high) in enumerate(c.get("screw", []), 1):
            comp.bRepBodies.add(rod(temporary, at, unit(c["up"]), 0.0, high, d), base).name = f"{number} jaw, screw {i}"
    base.finishEdit()
    lines, o = comp.sketches.add(comp.xYConstructionPlane).sketchCurves.sketchLines, C.Point3D.create(0, 0, 0)
    for end in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        lines.addByTwoPoints(o, C.Point3D.create(*end))
    for c in job["clampings"]:                                              # openings a step keeps to that have no edge of their own on the part
        for r in [r for s in c["steps"] for r in s.get("inside", [])]:
            if not rims_at(body_of(part), r["at"], r["d"]) and not comp.sketches.itemByName(ring_name(r)):
                sketch = comp.sketches.add((comp.yZConstructionPlane, comp.xZConstructionPlane, comp.xYConstructionPlane)["xyz".index(c["up"][1])])
                sketch.name = ring_name(r)
                middle = sketch.modelToSketchSpace(C.Point3D.create(*[v / 10 for v in r["at"]]))
                sketch.sketchCurves.sketchCircles.addByCenterRadius(C.Point3D.create(middle.x, middle.y, 0), r["d"] / 20)
        for line in [line for s in c["steps"] for line in s.get("lines", [])]:      # and lines a bevel follows that end before the part's own edge does
            sketch = comp.sketches.add(comp.xYConstructionPlane)
            sketch.name = line_name(line)
            sketch.sketchCurves.sketchLines.addByTwoPoints(*[sketch.modelToSketchSpace(C.Point3D.create(*[v / 10 for v in end])) for end in line["ends"]])


def rod(temporary, at, up, low, high, d):
    ends = [C.Point3D.create(*[(p + u * h) / 10 for p, u in zip(at, up)]) for h in (low, high)]
    return temporary.createCylinderOrCone(ends[0], d / 20, ends[1], d / 20)


def ring_name(r):
    return "ring " + " ".join(f"{v:g}" for v in [*r["at"], r["d"]])


def line_name(line):
    return "line " + " ".join(f"{v:g}" for end in line["ends"] for v in end)


def found(doc, what, name):
    root = F.Design.cast(doc.products.itemByProductType("DesignProductType")).rootComponent
    for o in root.occurrences:
        a = o.attributes.itemByName("OpenMechArm", what)
        if a and a.value == name:
            return o
    return None


def body_of(occ):
    if occ.bRepBodies.count:
        return occ.bRepBodies.item(0)
    return next(b for b in (body_of(c) for c in occ.childOccurrences) if b)


def setup(doc, cam, job, number):
    c = job["clampings"][number - 1]
    part, around = body_of(found(doc, "part", job["name"])), found(doc, "around", job["name"])
    bodies = {b.name: b for b in around.bRepBodies}
    lines = {k: around.component.sketches.item(0).sketchCurves.sketchLines.item(i).createForAssemblyContext(around) for i, k in enumerate("xyz")}
    given = cam.setups.createInput(K.OperationTypes.MillingOperation)
    given.name, given.models = c["name"], [part]
    if number == 1:
        given.stockMode, given.stockSolids = K.SetupStockModes.SolidStock, [bodies["block"]]
    else:
        given.stockMode = K.SetupStockModes.PreviousSetupStock
    s = cam.setups.add(given)
    fixtures = C.ObjectCollection.create()
    for n, b in bodies.items():
        if n.startswith((f"{number} jaw", f"{number} rest")):
            fixtures.add(b)
    s.fixtureEnabled = True
    s.fixtures = fixtures
    put(s.parameters, radialFixtureClearanceSetup="0.5mm", axialFixtureClearanceSetup="0.5mm")      # with Fusion's own 5 mm the metal beside a jaw stays standing
    put(s.parameters, wcs_orientation_mode="'axesZX'", wcs_origin_mode="'modelOrigin'")
    s.parameters.itemByName("wcs_orientation_axisZ").value.value = [lines[c["up"][1]]]
    s.parameters.itemByName("wcs_orientation_axisX").value.value = [lines[c["right"][1]]]
    column = lambda k: [s.workCoordinateSystem.getCell(r, k) for r in range(3)]
    for flip, k, want in (("wcs_orientation_flipZ", 2, unit(c["up"])), ("wcs_orientation_flipX", 0, unit(c["right"]))):
        if dot(column(k), want) < 0:
            s.parameters.itemByName(flip).expression = "true"
    if dot(column(2), unit(c["up"])) < .999 or dot(column(0), unit(c["right"])) < .999:
        raise RuntimeError(f"{c['name']}: its axes did not come out right")
    return s


# ---------------------------------------------------------------- the steps

def hole_faces(part, wanted):
    """The cylinder faces of the holes asked for: by radius, axis and middle."""
    cylinders = []
    for f in part.faces:
        g = f.geometry
        if g.surfaceType == C.SurfaceTypes.CylinderSurfaceType:
            low, high = f.boundingBox.minPoint, f.boundingBox.maxPoint
            cylinders.append((f, g.radius * 10, [g.axis.x, g.axis.y, g.axis.z], [g.origin.x * 10, g.origin.y * 10, g.origin.z * 10],
                              [(low.x + high.x) * 5, (low.y + high.y) * 5, (low.z + high.z) * 5]))
    out = []
    for h in wanted:
        hits = []
        for f, r, a, o, middle in cylinders:
            v = [p - q for p, q in zip(h["at"], o)]
            off = math.sqrt(max(0.0, dot(v, v) - dot(v, a) ** 2))
            if abs(r - h["r"]) < .01 and off < .05 and abs(dot([p - q for p, q in zip(middle, h["at"])], a)) < .6:
                hits.append(f)
        if not hits:
            raise RuntimeError(f"no hole Ø{2 * h['r']:.2f} at {h['at']}")
        out.append(hits[0])
    return out


def loop_at(part, at, up):
    """An edge of the small opening that goes round `at` in a flat face which looks up; where the opening is bevelled, the edge under the bevel."""
    for f in part.faces:
        g = f.geometry
        if g.surfaceType != C.SurfaceTypes.PlaneSurfaceType or abs(dot([g.normal.x, g.normal.y, g.normal.z], up)) < .999:
            continue
        for loop in f.loops:
            low, high = loop.boundingBox.minPoint, loop.boundingBox.maxPoint
            middle = [(low.x + high.x) * 5, (low.y + high.y) * 5, (low.z + high.z) * 5]
            if not loop.isOuter and math.dist(middle, at) < .5:
                return under_bevel(f, loop.edges.item(0), up)
    raise RuntimeError(f"no opening at {at}")


def under_bevel(face, edge, up):
    side = next(f for f in edge.faces if f.tempId != face.tempId)
    g = side.geometry
    if g.surfaceType == C.SurfaceTypes.PlaneSurfaceType:
        slanted = .02 < abs(dot([g.normal.x, g.normal.y, g.normal.z], up)) < .98
    else:
        slanted = g.surfaceType == C.SurfaceTypes.ConeSurfaceType
    if not slanted:
        return edge
    ends = {edge.startVertex.tempId, edge.endVertex.tempId}
    return next(e for e in side.edges if not ends & {e.startVertex.tempId, e.endVertex.tempId})


def rims_at(part, at, d, broken=False):
    """The lower edge of a bevel: the circle of this diameter about `at`, up to 3 mm under it. With `broken`, also the arcs where something breaks the circle."""
    rims, kinds = [], (C.Curve3DTypes.Circle3DCurveType, *([C.Curve3DTypes.Arc3DCurveType] if broken else []))
    for e in part.edges:
        g = e.geometry
        if g.curveType in kinds and abs(g.radius * 20 - d) < .02:
            far = math.dist([g.center.x * 10, g.center.y * 10, g.center.z * 10], at)
            if far < 3.0:
                rims.append((far, e))
    near = min((far for far, _ in rims), default=0)
    return [e for far, e in rims if far < near + .01]


def leftwards(edge, middle, up):
    """Whether an edge of a small opening runs round its middle to the left, seen from the tool's side."""
    e = edge.evaluator
    _, a, b = e.getParameterExtents()
    _, at = e.getPointAtParameter((a + b) / 2)
    _, along = e.getTangent((a + b) / 2)
    out = [at.x * 10 - middle[0], at.y * 10 - middle[1], at.z * 10 - middle[2]]
    t = [along.x, along.y, along.z]
    return dot([out[1] * t[2] - out[2] * t[1], out[2] * t[0] - out[0] * t[2], out[0] * t[1] - out[1] * t[0]], up) > 0


def chain(parameter, edges, back=False):
    v = parameter.value
    picked = v.getCurveSelections()
    one = picked.createNewChainSelection()
    one.isReverted = back
    one.inputGeometry = edges
    v.applyCurveSelections(picked)


def add_step(s, job, part, around, up, step, numbers):
    given = s.operations.createInput(step["strategy"])
    t = job["tools"][step["tool"]]
    given.displayName = step["name"]
    given.tool = K.Tool.createFromJson(tool_json(t, numbers[step["tool"]]))
    strategy, expr = step["strategy"], dict(step["expr"])
    if strategy == "drill":
        put(given.parameters, holeMode="'selection-faces'")
        given.parameters.itemByName("holeFaces").value.value = hole_faces(part, step["faces"])
    elif strategy == "bore":
        put(given.parameters, holeMode="'selection-faces'")
        given.parameters.itemByName("circularFaces").value.value = hole_faces(part, step["faces"])
    elif strategy == "pocket2d":
        edge = loop_at(part, step["loops"][0], up)                                      # one edge: Fusion follows the rest
        chain(given.parameters.itemByName("pockets"), [edge], back=RIGHT_WAY != leftwards(edge, step["loops"][0], up))
    elif strategy == "chamfer2d" and "lines" in step:
        for line in step["lines"]:
            (a, b), air = line["ends"], line["air"]
            drawn = around.component.sketches.itemByName(line_name(line)).sketchCurves.sketchLines.item(0).createForAssemblyContext(around)
            t = [q - p for p, q in zip(a, b)]
            left = dot([up[1] * t[2] - up[2] * t[1], up[2] * t[0] - up[0] * t[2], up[0] * t[1] - up[1] * t[0]], air) > 0       # the tool's side lies to the left of the way
            chain(given.parameters.itemByName("contours"), [drawn], back=RIGHT_WAY != left)
    elif strategy == "chamfer2d" and "loops" in step:
        edge = loop_at(part, step["loops"][0], up)
        chain(given.parameters.itemByName("contours"), [edge], back=RIGHT_WAY != leftwards(edge, step["loops"][0], up))
    elif strategy == "chamfer2d":
        rims, middle = rims_at(part, step["rim"]["at"], step["rim"]["d"], broken=True), step["rim"]["at"]
        if not rims:
            raise RuntimeError(f"no edge Ø{step['rim']['d']} at {middle}")
        for e in rims:                                                                  # each runs the right way round, a whole circle too
            chain(given.parameters.itemByName("contours"), [e], back=RIGHT_WAY != leftwards(e, middle, up))
    first = [k for k in expr if k.startswith(("use", "do", "cycle", "boundaryMode"))]
    put(given.parameters, **{k: expr[k] for k in first})
    put(given.parameters, **{k: v for k, v in expr.items() if k not in first})
    if "inside" in step:
        v = given.parameters.itemByName("machiningBoundarySel").value
        picked = v.getCurveSelections()
        for r in step["inside"]:
            drawn = lambda: [around.component.sketches.itemByName(ring_name(r)).sketchCurves.sketchCircles.item(0).createForAssemblyContext(around)]
            picked.createNewChainSelection().inputGeometry = rims_at(part, r["at"], r["d"]) or drawn()
        v.applyCurveSelections(picked)
    return s.operations.add(given)


# ---------------------------------------------------------------- one call after the other

def run(what, name):
    """The one way in: what = "work", "print", "pictures" or "close". No error gets out of here."""
    lines, began, said = [], time.time(), ""
    log = lambda *words: lines.append(" ".join(str(w) for w in words))
    try:
        ours = CLAIM.exists() and CLAIM.read_text(encoding="utf-8").strip() == "making"
        if not ours:
            log("not started: Fusion is not taken for making (AGENTS.md)")
        while ours and not (said.startswith(("NEW CALL", "STOP", "finished")) or "going on" in said or time.time() - began > SECONDS or (said and what != "work")):
            said = dict(work=work, print=prints, pictures=pictures, close=close)[what](name, log)
            log(f"{name}: {said} ({time.time() - began:.0f} s)")
    except Exception:
        log(f"{name}: ERROR\n{traceback.format_exc()}")
    try:
        log("open now:", ", ".join(d.name + (f" (ours: {part_in(d)})" if part_in(d) else "") for d in C.Application.get().documents) or "nothing")
    except Exception:
        log("which documents are open cannot be read")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fusion.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def quiet():
    """Seconds since Fusion last wrote down a piece of leftover stock. It goes on with that after the tool paths are made, and says nowhere we know
    of when it is through."""
    folder = Path(tempfile.gettempdir()) / "Fusion360CAM" / "meshes"
    if not folder.is_dir():
        raise RuntimeError(f"{folder} is not there: no way to see whether Fusion still calculates")
    return time.time() - max((f.stat().st_mtime for f in folder.rglob("*.json")), default=0.0)


def work(name, log):
    """The next piece of work. After "NEW CALL" the script has to end before it goes on."""
    began, folder = time.time(), OUT / slug(name)
    job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
    mark = job["mark"]
    doc = document(name)
    cam = cam_of(doc)
    here = [s for s in cam.setups if s.name.startswith(name + " ") and s.name[len(name) + 1:len(name) + 2].isdigit()]
    if any(not (a := s.attributes.itemByName("OpenMechArm", "job")) or a.value != mark for s in here) or len(here) > len(job["clampings"]):
        return "STOP  the plan has changed: close this document, then start again"
    if not found(doc, "part", name):
        bring_in(doc, job)
        return "NEW CALL  part, block and jaws are in"
    part = body_of(found(doc, "part", name))
    numbers = {t: i for i, t in enumerate(job["tools"], 1)}
    for number, c in enumerate(job["clampings"], 1):
        s = next((x for x in here if x.name == c["name"]), None)
        if s is None:
            s = setup(doc, cam, job, number)
            s.attributes.add("OpenMechArm", "job", mark)
            return f"{c['name']}: set up"
        if s.operations.count < len(c["steps"]):
            for step in c["steps"][s.operations.count:]:
                try:
                    add_step(s, job, part, found(doc, "around", name), unit(c["up"]), step, numbers)
                except Exception as e:
                    return f"STOP  {c['name']}, {step['name']}: {e}"
                if time.time() - began > SECONDS:
                    break
            return f"{c['name']}: {s.operations.count} of {len(c['steps'])} steps are in"
        if not s.attributes.itemByName("OpenMechArm", "made"):
            todo = C.ObjectCollection.create()
            for o in s.operations:
                if not o.hasToolpath and not o.hasError and not o.hasWarning and not o.isGenerating:      # with a warning and no path it came out empty: that stays so
                    todo.add(o)
            if todo.count:                          # what is already on its way goes on between two calls
                cam.generateToolpath(todo)
            while any(o.isGenerating or (not o.hasToolpath and not o.hasError and not o.hasWarning) for o in s.operations):
                adsk.doEvents()
                time.sleep(.05)
                if time.time() - began > SECONDS:
                    return f"{c['name']}: {sum(o.hasToolpath for o in s.operations)} of {s.operations.count} tool paths made, going on"
            s.attributes.add("OpenMechArm", "made", "yes")
            for o in s.operations:
                if o.hasError or not o.hasToolpath:
                    log("FAIL ", c["name"], o.name, "|", o.error)
                elif o.hasWarning:
                    log("note ", c["name"], o.name, "|", o.warning)
            return f"{c['name']}: tool paths made"
    return write_out(cam, job, folder, began, log)


def prints(name, log):
    """The checker's words on each printed part, kept with the mark of the STEP file they are about."""
    here, began = Path(__file__).resolve().parent, time.time()
    parts = [p for p in tomllib.loads((here / "printing.toml").read_text(encoding="utf-8")).values() if "name" in p]
    arm = tomllib.loads((OUT.parents[1] / "arm" / "arm.toml").read_text(encoding="utf-8"))
    files = {p["name"]: here / (p["step"] + ".step") for p in arm["part"] + arm["tool_part"]}
    root, app = F.Design.cast(document(name).products.itemByProductType("DesignProductType")).rootComponent, C.Application.get()
    for part in parts:
        file, kept = files[part["name"]], OUT / slug(part["name"]) / "print.json"
        now = dict(print=hashlib.md5(file.read_bytes()).hexdigest(), up=part["up"])
        if kept.exists() and {k: v for k, v in json.loads(kept.read_text(encoding="utf-8")).items() if k != "said"} == now:
            continue
        if time.time() - began > SECONDS:
            return "NEW CALL  more parts to check"
        while root.occurrences.count:                       # one part at a time: the checker looks at all that is in
            root.occurrences.item(0).deleteMe()
        app.importManager.importToTarget(app.importManager.createSTEPImportOptions(str(file)), root)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            checker = {"__name__": "dfm_check", "UP": tuple(unit(part["up"])), "INCLUDE_COMPONENTS": True}
            exec(CHECKER.read_text(encoding="utf-8"), checker)
            checker["run"]("")
        if said.getvalue().count("VERDICT") != 1:
            return f"STOP  {part['name']}: the checker should see one body, and says: {said.getvalue()}"
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps(now | {"said": said.getvalue().splitlines()}, indent=1), encoding="utf-8")
        log(part["name"], next(line for line in said.getvalue().splitlines() if "VERDICT" in line))
    return "finished"


def pictures(name, log):
    """The assembly manual's pictures (CAD/manual.py): its model once, then one picture after the other, until the time of this call is over."""
    folder, began = OUT / name, time.time()
    data = (folder / "arm.step").read_bytes().split(b"DATA;", 1)[1] + (folder / "views.json").read_bytes()
    mark = hashlib.md5(data).hexdigest()
    doc = document(name)
    root, app = F.Design.cast(doc.products.itemByProductType("DesignProductType")).rootComponent, C.Application.get()
    if not root.occurrences.count:
        app.importManager.importToTarget(app.importManager.createSTEPImportOptions(str(folder / "arm.step")), root)
        doc.attributes.add("OpenMechArm", "pictures of", mark)
        for old in [*folder.glob("[0-9]*.png*"), folder / "drawn.json"]:
            old.unlink(missing_ok=True)
        return "NEW CALL  the model is in"
    if doc.attributes.itemByName("OpenMechArm", "pictures of").value != mark:
        return "STOP  the model or the views were made again since: close this document, then start again"
    tool = {"__name__": "fusion_manual_view"}               # read anew each time: Fusion keeps what it once imported, also from another folder
    exec((OUT.parents[1] / "tools" / "fusion_manual_view.py").read_text(encoding="utf-8"), tool)
    for view in json.loads((folder / "views.json").read_text(encoding="utf-8"))["views"]:
        to = folder / f"{view['name']}.png"
        if to.exists():
            continue
        if time.time() - began > SECONDS:
            return "NEW CALL  more pictures to draw"
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            tool["render"](str(folder / "views.json"), view["name"], str(to))
        log(said.getvalue())
    (folder / "drawn.json").write_text(json.dumps(mark), encoding="utf-8")
    return "finished"


def write_out(cam, job, folder, began, log):
    post, mark = folder / "numbers.cps", job["mark"]
    post.write_text(POST, encoding="ascii")
    kept = folder / "times.json"
    times = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    if times.get("job") != mark:
        for old in folder.glob("*.path"):
            old.unlink()
        times = dict(job=mark, steps={})
    for number, c in enumerate(job["clampings"], 1):
        s = next(x for x in cam.setups if x.name == c["name"])
        for i in range(s.operations.count):
            key, o = f"{number}-{i + 1}", s.operations.item(i)
            if key in times["steps"] or not o.hasToolpath:
                continue
            took = cam.getMachiningTime(o, 100, 40, 0)
            given = K.PostProcessInput.create(key, str(post), str(folder), K.PostOutputUnitOptions.MillimetersOutput)
            given.isOpenInEditor = False
            cam.postProcess(o, given)
            times["steps"][key] = dict(name=c["steps"][i]["name"], seconds=took.machiningTime, cutting=took.totalFeedTime, warning=o.warning)
            kept.write_text(json.dumps(times, indent=1), encoding="utf-8")
            if time.time() - began > SECONDS:
                return "more to write out"
    return "finished"


def close(name, log):
    """Throws the part's document away, once Fusion has done with it. Never any other document."""
    doc = next((d for d in C.Application.get().documents if part_in(d) == name), None)
    if doc is None:
        return "no document of ours is open for it"
    cam = next((K.CAM.cast(p) for p in doc.products if p.productType == "CAMProductType"), None)
    if cam and any(o.isGenerating for s in cam.setups for o in s.operations):
        return "WAIT  tool paths are still being made"
    if (since := quiet()) < QUIET:
        return f"WAIT  Fusion still calculates leftover stock, the last piece {since:.0f} s ago"
    doc.close(False)
    return "closed"
