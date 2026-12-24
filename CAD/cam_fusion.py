"""Makes the tool paths of the milled parts in Fusion's Manufacture workspace, from what CAD/cam.py planned.

Runs inside Fusion (its own Python). It works on the parts' STEP files, as a shop does, in a document of its own; the assembly is not touched.

  work(name, log)       does the next piece of work on one part and comes back within about 20 seconds: sets it up, makes the tool paths, writes
                        them out as numbers (out/making/<part>/<clamping>-<step>.path) with Fusion's own times (times.json). Call it until it
                        returns "finished"
  picture(name, log)    a picture of each clamping with its tool paths

Fusion's API cannot run its own simulation of the cutting; CAD/cam.py check does that from the numbers.
"""

import json
import math
import time
from pathlib import Path

import adsk
import adsk.cam as K
import adsk.core as C
import adsk.fusion as F

OUT = Path(__file__).resolve().parents[1] / "out" / "making"
DOCUMENT = "OpenMechArm milling"
SECONDS = 20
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


def document():
    app = C.Application.get()
    for d in app.documents:
        if d.name.startswith(DOCUMENT) or d.attributes.itemByName("OpenMechArm", "milling"):
            d.activate()
            return d
    d = app.documents.add(C.DocumentTypes.FusionDesignDocumentType)
    d.attributes.add("OpenMechArm", "milling", "yes")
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
    segments = [dict([("height", h), ("lower-diameter", a), ("upper-diameter", b)]) for h, a, b in ((3.0, d - 4.0, d), (57.0, d, d), (30.0, 63.0, 63.0))]
    turn, feed = t["rpm"], t["feed"]
    preset = dict(description="", name="6061", guid=f"preset {t['name']}", material={"category": "all", "query": "", "use-hardness": False}, n=turn, n_ramp=turn, v_f=feed,
                  v_f_leadIn=feed, v_f_leadOut=feed, v_f_plunge=feed if t["tip"] or "mill" not in t["kind"] else feed / 3, v_f_ramp=feed / 2, v_f_transition=feed, v_f_retract=feed,
                  v_c=math.pi * t["d"] * turn / 1000, f_z=feed / turn / t["flutes"], f_n=feed / turn)
    preset |= {"ramp-angle": 2, "tool-coolant": "flood", "use-stepdown": False, "use-stepover": False, "use-feed-per-revolution": False}
    return json.dumps({"BMC": "carbide", "GRADE": "generic", "description": t["name"], "guid": f"tool {t['name']}", "type": t["kind"], "unit": "millimeters", "vendor": "",
                       "product-id": "", "product-link": "", "geometry": g, "start-values": {"presets": [preset]},
                       "holder": dict(description=f"collet chuck {d}", guid="", gaugeLength=90, type="holder", unit="millimeters", vendor="", segments=segments) | {"product-id": "", "product-link": ""},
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
    boxes = [("block", job["block"])] + [(f"{number} {kind} {i}", b) for number, c in enumerate(job["clampings"], 1) for kind in ("jaw", "rest") for i, b in enumerate(c[kind], 1)]
    for name, (low, high) in boxes:
        middle = C.Point3D.create(*[(a + b) / 20 for a, b in zip(low, high)])
        box = C.OrientedBoundingBox3D.create(middle, C.Vector3D.create(1, 0, 0), C.Vector3D.create(0, 1, 0), *[(b - a) / 10 for a, b in zip(low, high)])
        comp.bRepBodies.add(temporary.createBox(box), base).name = name
    base.finishEdit()
    lines, o = comp.sketches.add(comp.xYConstructionPlane).sketchCurves.sketchLines, C.Point3D.create(0, 0, 0)
    for end in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        lines.addByTwoPoints(o, C.Point3D.create(*end))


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
        if n.startswith(f"{number} "):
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
    """The edges of the small opening that goes round `at` in a flat face which looks up."""
    for f in part.faces:
        g = f.geometry
        if g.surfaceType != C.SurfaceTypes.PlaneSurfaceType or abs(dot([g.normal.x, g.normal.y, g.normal.z], up)) < .999:
            continue
        for loop in f.loops:
            low, high = loop.boundingBox.minPoint, loop.boundingBox.maxPoint
            middle = [(low.x + high.x) * 5, (low.y + high.y) * 5, (low.z + high.z) * 5]
            if not loop.isOuter and math.dist(middle, at) < .5:
                return list(loop.edges)
    raise RuntimeError(f"no opening at {at}")


def rim_at(part, at, d):
    """The lower edge of a bevel: the circle of this diameter about `at`, up to 3 mm under it."""
    rims = []
    for e in part.edges:
        g = e.geometry
        if g.curveType == C.Curve3DTypes.Circle3DCurveType and abs(g.radius * 20 - d) < .02:
            far = math.dist([g.center.x * 10, g.center.y * 10, g.center.z * 10], at)
            if far < 3.0:
                rims.append((far, e))
    if not rims:
        raise RuntimeError(f"no edge Ø{d} at {at}")
    return min(rims, key=lambda r: r[0])[1]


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


def add_step(s, job, part, up, step, numbers):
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
        edge = loop_at(part, step["loops"][0], up)[0]                                   # one edge: Fusion follows the rest
        chain(given.parameters.itemByName("pockets"), [edge], back=RIGHT_WAY != leftwards(edge, step["loops"][0], up))
    elif strategy == "chamfer2d":
        chain(given.parameters.itemByName("contours"), [rim_at(part, step["rim"]["at"], step["rim"]["d"])])
    first = [k for k in expr if k.startswith(("use", "do", "cycle"))]
    put(given.parameters, **{k: expr[k] for k in first})
    put(given.parameters, **{k: v for k, v in expr.items() if k not in first})
    return s.operations.add(given)


# ---------------------------------------------------------------- one call after the other

def work(name, log):
    """The next piece of work. After "NEW CALL" the script has to end before it goes on. A plan that has changed starts a fresh document: in one
    where bodies were deleted, or a failed script was undone, the tool paths fail ("the block is not defined"), and Fusion crashed once."""
    began, folder = time.time(), OUT / slug(name)
    job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
    mark = hashlib_of(job)
    doc = document()
    cam = cam_of(doc)
    here = [s for s in cam.setups if s.name.startswith(name + " ") and s.name[len(name) + 1:len(name) + 2].isdigit()]
    if any(not (a := s.attributes.itemByName("OpenMechArm", "job")) or a.value != mark for s in here) or len(here) > len(job["clampings"]):
        doc.close(False)
        return "NEW CALL  the plan has changed: a fresh document"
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
                    add_step(s, job, part, unit(c["up"]), step, numbers)
                except Exception as e:
                    return f"STOP  {c['name']}, {step['name']}: {e}"
                if time.time() - began > SECONDS:
                    break
            return f"{c['name']}: {s.operations.count} of {len(c['steps'])} steps are in"
        if any(not o.hasToolpath and not o.hasError for o in s.operations) and not s.attributes.itemByName("OpenMechArm", "made"):
            future = cam.generateToolpath(s)
            while not future.isGenerationCompleted:
                adsk.doEvents()
                time.sleep(.05)
                if time.time() - began > SECONDS:
                    return f"{c['name']}: {future.numberOfCompleted} of {future.numberOfOperations} tool paths made"
            s.attributes.add("OpenMechArm", "made", "yes")
            for o in s.operations:
                if o.hasError or not o.hasToolpath:
                    log("FAIL ", c["name"], o.name, "|", o.error)
                elif o.hasWarning:
                    log("note ", c["name"], o.name, "|", o.warning)
            return f"{c['name']}: tool paths made"
    return write_out(cam, job, folder, began, log)


def hashlib_of(job):
    import hashlib
    return hashlib.md5(json.dumps(job, sort_keys=True).encode()).hexdigest()


def write_out(cam, job, folder, began, log):
    post, mark = folder / "numbers.cps", hashlib_of(job)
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


def picture(name, log, size=(1400, 1000)):
    """One picture a clamping: the part, the jaws and the tool paths, seen from the front with the tool's side up."""
    folder = OUT / slug(name)
    job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
    app, doc = C.Application.get(), document()
    cam, view = cam_of(doc), app.activeViewport
    around = found(doc, "around", name)
    for o in F.Design.cast(doc.products.itemByProductType("DesignProductType")).rootComponent.occurrences:
        o.isLightBulbOn = bool((a := o.attributes.itemByName("OpenMechArm", "part") or o.attributes.itemByName("OpenMechArm", "around")) and a.value == name)
    for number, c in enumerate(job["clampings"], 1):
        for b in around.bRepBodies:
            b.isLightBulbOn = b.name.startswith(f"{number} ")
        s = next(x for x in cam.setups if x.name == c["name"])
        s.activate()
        for x in cam.setups:
            for o in x.operations:
                o.isLightBulbOn = x.name == s.name
        up, right = unit(c["up"]), unit(c["right"])
        back = [up[1] * right[2] - up[2] * right[1], up[2] * right[0] - up[0] * right[2], up[0] * right[1] - up[1] * right[0]]
        camera = view.camera
        camera.isSmoothTransition = False
        middle = [(a + b) / 20 for a, b in zip(*job["block"])]
        eye = [m + 60 * (.55 * r - .75 * b + .75 * u) for m, r, b, u in zip(middle, right, back, up)]
        camera.target, camera.eye, camera.upVector = C.Point3D.create(*middle), C.Point3D.create(*eye), C.Vector3D.create(*up)
        camera.isFitView = True
        view.camera = camera
        adsk.doEvents()
        view.saveAsImageFile(str(folder / f"fusion-{number}.png"), *size)
        log("drawn", c["name"])
