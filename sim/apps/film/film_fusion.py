"""The print animation's scene in Fusion: the arm as seven rigid links, the hot plate, and the boat in bands that are switched
on as the print grows. Runs inside Fusion, in a document of its own; the arm's assembly is not touched.

Each call is short, so that none can hang Fusion for long. The first call puts this folder on sys.path and imports the module;
Fusion keeps it, so later calls `import film_fusion as f` and find its state (S) as it was. After changing this file:
`old = dict(f.S); importlib.reload(f); f.S.update(old)`. In order, with scene = the folder scene.py wrote:

    new(scene)                              a new document
    add_links(["plate", "link0", "link1"])  and so on up to "link6", two or three to a call
    add_bands(0, 20)                        and so on until all bands are in. If a call fails, Fusion undoes all it added:
                                            clear_bands() and add them again
    colour()
    k = run(0, 1439, frames_folder)         frames to PNG files, two views each; stops after 45 s and returns the next frame,
                                            so call it again from there until it returns the number of frames

compose.py makes the animation from the PNG files. Frames are drawn one after the other inside each call: driven by Fusion's
own events instead, the drawing stalls whenever Fusion's window is not in front.
"""
import json
import math
import time
from pathlib import Path

import adsk.core
import adsk.fusion

VIEWS = {"wide": ((1071.3, -914.5, 579.8), (230.0, 0.0, 150.0), 24.0), "near": ((467.4, -207.4, 134.0), (322.0, -4.0, 64.0), 22.0)}   # eye, target (mm), angle
SIZE = (800, 600)
BOAT = ("Plastic - Matte (Yellow)",)
S = {"doc": None, "scene": None, "frames": None, "occ": {}}


def _app():
    return adsk.core.Application.get()


def _design():
    doc = S["doc"]
    if doc is None or not doc.isValid:
        raise RuntimeError("the animation's document is not open")
    if _app().activeDocument != doc:
        doc.activate()
    return adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))


def new(scene):
    S["scene"] = Path(scene)
    S["doc"] = _app().documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = _design()
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    boat = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    boat.component.name = "boat"
    S["occ"] = {"boat": boat}
    S["frames"] = json.loads((S["scene"] / "frames.json").read_text(encoding="utf-8"))["frames"]
    print(len(S["frames"]), "frames known")


def add_links(names):
    app, root = _app(), _design().rootComponent
    for name in names:
        before = {o.entityToken for o in root.occurrences}
        options = app.importManager.createSTEPImportOptions(str(S["scene"] / f"{name}.step"))
        options.isViewFit = False
        app.importManager.importToTarget(options, root)
        fresh = [o for o in root.occurrences if o.entityToken not in before]
        if len(fresh) != 1:
            raise RuntimeError(f"{name} came in as {len(fresh)} components")
        fresh[0].component.name = name
        S["occ"][name] = fresh[0]
        print(name, fresh[0].childOccurrences.count, "shapes")


def clear_bands():
    _design()
    bodies = S["occ"]["boat"].component.meshBodies
    for i in range(bodies.count - 1, -1, -1):
        bodies.item(i).deleteMe()


def add_bands(first, last):
    _design()
    bodies = S["occ"]["boat"].component.meshBodies
    for b in range(first, last):
        path = S["scene"] / f"band{b:03d}.stl"
        if not path.exists():
            break
        got = bodies.add(str(path), adsk.fusion.MeshUnits.MillimeterMeshUnit)
        for i in range(got.count):
            got.item(i).name = f"band{b:03d}"
            got.item(i).isLightBulbOn = False
    print(bodies.count, "bands in")


def colour(words=BOAT):
    """Give the boat the first appearance of Fusion's own library whose name has one of the words."""
    app, design = _app(), _design()
    for lib in app.materialLibraries:
        for i in range(lib.appearances.count):
            a = lib.appearances.item(i)
            if any(w in a.name for w in words):
                mine = design.appearances.addByCopy(a, "boat " + a.name)
                bodies = S["occ"]["boat"].component.meshBodies
                for k in range(bodies.count):
                    bodies.item(k).appearance = mine
                print("boat:", a.name)
                return
    print("no such appearance")


def pose(k):
    frame = S["frames"][k]
    for i, mat in enumerate(frame["links"], start=1):
        x = [mat[0][0], mat[1][0], mat[2][0]]           # the turned x and y directions, made exactly square again: Fusion refuses less
        y = [mat[0][1], mat[1][1], mat[2][1]]
        n = math.sqrt(sum(v * v for v in x))
        x = [v / n for v in x]
        d = sum(p * q for p, q in zip(x, y))
        y = [q - d * p for p, q in zip(x, y)]
        n = math.sqrt(sum(v * v for v in y))
        y = [v / n for v in y]
        z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
        m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(adsk.core.Point3D.create(mat[0][3] / 10, mat[1][3] / 10, mat[2][3] / 10),
                                  adsk.core.Vector3D.create(*x), adsk.core.Vector3D.create(*y), adsk.core.Vector3D.create(*z))
        occ = S["occ"][f"link{i}"]
        if occ.isGroundToParent:
            occ.isGroundToParent = False
        occ.transform2 = m
    bodies = S["occ"]["boat"].component.meshBodies
    for i in range(bodies.count):
        body = bodies.item(i)
        want = int(body.name[4:7]) < frame["bands"]
        if body.isLightBulbOn != want:
            body.isLightBulbOn = want


def look(view):
    eye, target, angle = VIEWS[view]
    vp = _app().activeViewport
    if vp.visualStyle != adsk.core.VisualStyles.ShadedVisualStyle:      # without the meshes' edges
        vp.visualStyle = adsk.core.VisualStyles.ShadedVisualStyle
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.perspectiveAngle = math.radians(angle)
    vp.camera = cam             # the angle on its own first: Fusion moves the eye along its line of sight when the angle changes
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye])
    cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
    cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
    vp.camera = cam
    adsk.doEvents()
    vp.refresh()
    return vp


def shoot(k, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    _design()
    pose(k)
    for view in VIEWS:
        if not look(view).saveAsImageFile(str(out / f"{view}-{k:04d}.png"), *SIZE):
            raise RuntimeError(f"frame {k}, {view}: no picture written")


def run(first, last, out, seconds=45):
    """Frames first..last-1, stopping early when `seconds` are up. Returns the next frame to do."""
    began, k = time.time(), first
    while k < min(last, len(S["frames"])) and time.time() - began < seconds:
        shoot(k, out)
        k += 1
    print("frames", first, "to", k - 1, "in", round(time.time() - began, 1), "s")
    return k
