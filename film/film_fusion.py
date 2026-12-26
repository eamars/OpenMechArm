"""Draws a film's pictures in Fusion. Runs inside Fusion (its own Python), in a document of its own that is never saved; the arm's assembly is not touched.

Before the first call: python film/scene.py writes the blocks, and Fusion is taken as AGENTS.md says; without that nothing happens here.
One short call at a time, and its result read before the next: what each call did is in <scene>/fusion.txt.

    new()               an empty document in which a thing stays where it is put: no history, no joints, nothing linked
    bring("link1")      one block from its STEP file. One block a call
    dress()             appearances, the kernels, the camera
    shots(0, 125)       the viewport's own picture of these pictures, to <scene>/viewport/0000.png and so on; stops by itself after SECONDS and says how far it came
    canvas(0, 125)      Fusion's ray tracer in its own window, the same way, to <scene>/canvas: as large as the window
    render(0, 125)      the ray tracer as a program of its own beside Fusion, any size, to <scene>/render: far slower, as each picture takes the whole scene over
    held()              where Fusion says that every block stands, against the simulator
    close()             throws the document away

One rule, as in CAD/cam_fusion.py: no error leaves run(), as Fusion would undo the whole call; nothing is replaced; close() waits until nothing is being drawn.
"""

import json
import math
import time
import traceback
from pathlib import Path

import adsk
import adsk.core as C
import adsk.fusion as F

REPO = Path(__file__).resolve().parents[1]
CLAIM = REPO / "out" / "fusion-in-use.txt"
SCENE = REPO / "out" / "software" / "film" / "scene"
SECONDS = 40
SIZE = (1920, 1080)
MARK = ("OpenMechArm", "film")
CLEAR = {"lid": 0.35, "brass": 0.55, "cup": 0.45}         # how much of a thing is seen that the powder has to be seen through

_kept = {}


def _app():
    return C.Application.get()


def _told():
    if "scene" not in _kept:
        _kept["scene"] = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    return _kept["scene"]


def _doc():
    return next((d for d in _app().documents if d.attributes.itemByName(*MARK)), None)


def _design():
    doc = _doc()
    if doc is None:
        raise RuntimeError("the film's document is not open: new() first")
    if _app().activeDocument != doc:
        doc.activate()
    return F.Design.cast(doc.products.itemByProductType("DesignProductType"))


def _placed(design):
    """Our occurrences by the simulator's name of the body."""
    return {a.value: o for o in design.rootComponent.occurrences if (a := o.attributes.itemByName(*MARK))}


def run(what, *args, **more):
    """The one way in from outside: does it, and writes down what came of it."""
    began, said = time.time(), []
    try:
        if not CLAIM.exists() or CLAIM.read_text(encoding="utf-8").strip() != "software":
            raise RuntimeError("Fusion is not taken for software (out/fusion-in-use.txt)")
        said.append(str(globals()[what](*args, **more)))
    except Exception:                       # an error that left here would make Fusion undo the whole call
        said.append("ERROR\n" + traceback.format_exc())
    said.append(f"{what}{args}: {time.time() - began:.1f} s; open: " + ", ".join(f"{d.name}{'*' if d.isModified else ''}" for d in _app().documents))
    text = "\n".join(said)
    with open(SCENE / "fusion.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)


def new():
    if _doc():
        return "already there"
    others = [d.name for d in _app().documents if d.isModified]
    if others:
        raise RuntimeError(f"not started: {', '.join(others)} has changes that are not saved, and is not ours")
    doc = _app().documents.add(C.DocumentTypes.FusionDesignDocumentType)
    doc.attributes.add(*MARK, "trial")
    _design().designType = F.DesignTypes.DirectDesignType
    return "new document"


def bring(*names):
    design, out = _design(), []
    root, there, manager = design.rootComponent, _placed(design), _app().importManager
    for name in names:
        if name in there:
            out.append(f"{name}: already there")
            continue
        began, before = time.time(), {o.entityToken for o in root.occurrences}
        options = manager.createSTEPImportOptions(str(SCENE / _told()["blocks"][name]))
        options.isViewFit = False
        manager.importToTarget(options, root)
        fresh = [o for o in root.occurrences if o.entityToken not in before]
        if len(fresh) != 1:
            raise RuntimeError(f"{name} came in as {len(fresh)} things")
        fresh[0].attributes.add(*MARK, name)
        out.append(f"{name}: {fresh[0].childOccurrences.count} looks, {sum(o.bRepBodies.count for o in fresh[0].childOccurrences)} bodies, {time.time() - began:.0f} s")
    return "\n".join(out)


def dress():
    """Metal and screws as in the arm's assembly; what powder is seen through, see-through; and the kernels, one thing put in 200 places."""
    import sys
    sys.path[:0] = [p for p in (str(REPO / "CAD"),) if p not in sys.path]
    import looks_fusion as looks
    design, n = _design(), {}
    for name, block in _placed(design).items():
        for part in block.childOccurrences:
            look = part.component.name.rpartition(", ")[2].split(":")[0].strip()
            look = look.split(" (")[0]
            for body in part.component.bRepBodies:
                if look.startswith(("metal", "screws")):
                    looks.paint(design, body, looks.METAL if look.startswith("metal") else looks.SCREW)
                    n[look] = n.get(look, 0) + 1
            clear = CLEAR.get("cup" if name == "cup" else look.split()[0])
            if clear:
                part.component.opacity = clear
                n["see-through"] = n.get("see-through", 0) + 1
    text = kernels(design)
    for body in next(o for o in design.rootComponent.occurrences if o.attributes.itemByName(MARK[0], "kernel")).component.bRepBodies:
        looks.paint(design, body, "Black")
    return f"{n}; {text}"


def kernels(design):
    root, told = design.rootComponent, _told()
    if any(o.attributes.itemByName(MARK[0], "kernel") for o in root.occurrences):
        return "kernels already there"
    at = told["frames"][0]["powder"]
    first = root.occurrences.addNewComponent(C.Matrix3D.create())
    first.component.name = "kernel"
    ball = F.TemporaryBRepManager.get().createSphere(C.Point3D.create(0, 0, 0), told["kernel"] / 20)
    first.component.bRepBodies.add(ball)
    first.attributes.add(MARK[0], "kernel", "0")
    for i in range(1, len(at)):
        root.occurrences.addExistingComponent(first.component, C.Matrix3D.create()).attributes.add(MARK[0], "kernel", str(i))
    return f"{len(at)} kernels"


def _matrix(p):
    m = C.Matrix3D.create()
    x, y, z = ([p[r][c] for r in range(3)] for c in range(3))
    m.setWithCoordinateSystem(C.Point3D.create(*(p[r][3] / 10 for r in range(3))), C.Vector3D.create(*x), C.Vector3D.create(*y), C.Vector3D.create(*z))
    return m


def _things(design):
    """What moves, looked up once a call: the blocks' names with their occurrences, and the kernels' in order."""
    blocks = {n: o for n, o in _placed(design).items() if n != "world"}
    kernels_ = sorted((int(a.value), o) for o in design.rootComponent.occurrences if (a := o.attributes.itemByName(MARK[0], "kernel")))
    return blocks, [o for _, o in kernels_]


def pose(design, things, k):
    """Everything where the simulator has it in picture k, in one step."""
    (blocks, kernels_), frame = things, _told()["frames"][k]
    turns = [_matrix(frame["places"][n]) for n in blocks]
    for at in frame["powder"]:
        m = C.Matrix3D.create()
        m.translation = C.Vector3D.create(*(v / 10 for v in at))
        turns.append(m)
    if not design.rootComponent.transformOccurrences([*blocks.values(), *kernels_], turns[:len(blocks) + len(kernels_)], True):
        raise RuntimeError(f"picture {k}: Fusion did not move the blocks")


def look(viewport, size=None):
    """The camera of scene.json. A ray-traced picture keeps the window's width and cuts or adds above and below: with `size` the angle makes up for it."""
    v, camera = _told()["view"], viewport.camera
    wider = (size[0] / size[1]) / (viewport.width / viewport.height) if size else 1.0
    camera.isSmoothTransition = False
    camera.cameraType = C.CameraTypes.PerspectiveCameraType
    camera.perspectiveAngle = 2 * math.atan(math.tan(v["angle"] / 2) * wider)
    viewport.camera = camera                # the angle on its own first: Fusion moves the eye along its line of sight when the angle changes
    camera = viewport.camera
    camera.isSmoothTransition = False
    camera.eye, camera.target = (C.Point3D.create(*(q / 10 for q in v[n])) for n in ("eye", "target"))
    camera.upVector = C.Vector3D.create(0, 0, 1)
    viewport.camera = camera


def shots(first, last, folder="viewport", edges=True, size=SIZE):
    design, out, began = _design(), SCENE / folder, time.time()
    out.mkdir(exist_ok=True)
    _app().userInterface.workspaces.itemById("FusionSolidEnvironment").activate()
    things, viewport = _things(design), _app().activeViewport           # a change of workspace gives a new one
    styles = C.VisualStyles
    viewport.visualStyle = styles.ShadedWithVisibleEdgesOnlyVisualStyle if edges else styles.ShadedVisualStyle
    look(viewport)
    k, moved, drawn = first, 0.0, 0.0
    while k < min(last, len(_told()["frames"])) and time.time() - began < SECONDS:
        a = time.time()
        pose(design, things, k)
        b = time.time()
        viewport.refresh()
        if not viewport.saveAsImageFile(str(out / f"{k:04d}.png"), *size):
            raise RuntimeError(f"picture {k} was not written")
        k, moved, drawn = k + 1, moved + b - a, drawn + time.time() - b
    n = max(1, k - first)
    return f"next {k}; {n} pictures, {moved / n:.2f} s to pose and {drawn / n:.2f} s to draw each"


def scene_settings(design):
    """A plain light background, no floor of Fusion's own: the bench is ours."""
    settings = design.renderManager.sceneSettings
    settings.backgroundSolidColor = C.Color.create(236, 239, 243, 255)
    settings.isGroundDisplayed = False
    return settings


def render(first, last, quality=75, size=SIZE, folder="render", at_once=1):
    """Goes on where the last call stopped: a picture that is being drawn stays in _kept between two calls, and what is written is not drawn again.
    The file's name must always be given: without one Fusion sends the picture to Autodesk's cloud."""
    design, out, began = _design(), SCENE / folder, time.time()
    out.mkdir(exist_ok=True)
    waiting, times = _kept.setdefault("futures", []), _kept.setdefault("times", {})
    things, drawing = _things(design), design.renderManager.rendering
    scene_settings(design)
    look(_app().activeViewport, size)
    drawing.aspectRatio = F.RenderAspectRatios.CustomRenderAspectRatio
    drawing.resolutionWidth, drawing.resolutionHeight, drawing.renderQuality = *size, quality
    said, states = [], F.LocalRenderStates
    left = [k for k in range(first, min(last, len(_told()["frames"]))) if not (out / f"{k:04d}.png").exists() and k not in [w[0] for w in waiting]]
    while time.time() - began < SECONDS:
        for w in list(waiting):
            k, future, since = w
            if future.renderState == states.FinishedLocalRenderState:
                times[k] = time.time() - since
                waiting.remove(w)
            elif future.renderState == states.FailedLocalRenderState:
                waiting.remove(w)
                raise RuntimeError(f"picture {k}: Fusion says that the render failed")
        if left and len(waiting) < at_once:
            k, a = left.pop(0), time.time()
            pose(design, things, k)
            adsk.doEvents()
            future = drawing.startLocalRender(str(out / f"{k:04d}.png"), _app().activeViewport.camera)
            if not future:
                raise RuntimeError(f"picture {k}: Fusion did not start a render")
            waiting.append((k, future, a))
            said.append(f"{k} handed over in {time.time() - a:.1f} s")
        if not waiting and not left:
            break
        adsk.doEvents()
        time.sleep(0.1)
    said += [f"{k} at {f.progress:.2f} after {time.time() - since:.0f} s" for k, f, since in waiting]
    return f"{len(left)} to begin, {len(waiting)} being drawn; " + "; ".join(said) + "; done, s each: " + ", ".join(f"{k}: {t:.0f}" for k, t in times.items())


def canvas(first, last, quality=0.5, seconds=40.0, folder="canvas", at_most=SECONDS):
    """The ray tracer inside Fusion's own window: the picture is as large as the window. Goes on where the last call stopped."""
    design, out, began = _design(), SCENE / folder, time.time()
    out.mkdir(exist_ok=True)
    things, manager = _things(design), design.renderManager
    if not manager.isRenderWorkspaceActive:
        manager.activateRenderWorkspace()
        scene_settings(design)
    look(_app().activeViewport)
    inside, said = manager.inCanvasRendering, []
    inside.isAdvanced = True
    done = []

    class Done(F.RenderEventHandler):
        def notify(self, args):
            done.append(time.time())
    handler = Done()
    inside.renderComplete.add(handler)
    try:
        left = [k for k in range(first, min(last, len(_told()["frames"]))) if not (out / f"{k:04d}.png").exists()]
        while left and time.time() - began < at_most:
            k = left.pop(0)
            done.clear()
            a = time.time()
            pose(design, things, k)
            started = inside.start(quality)
            b = time.time()
            while not done and time.time() - b < seconds:
                adsk.doEvents()
                time.sleep(0.02)
            c = time.time()
            if not started or not done or not inside.saveImage(str(out / f"{k:04d}.png")):
                raise RuntimeError(f"picture {k}: started {started}, complete {bool(done)} after {c - b:.0f} s")
            said.append((time.time() - a, inside.iterations))
            inside.stop()
    finally:
        inside.renderComplete.remove(handler)
    n = max(1, len(said))
    return f"{len(left)} left; {len(said)} pictures, {sum(s for s, _ in said) / n:.1f} s and {sum(r for _, r in said) / n:.0f} rounds each ({' '.join(f'{s:.0f}' for s, _ in said)}), {time.time() - began:.0f} s in all"


def held():
    """How far each block stands from where the simulator has it, by what Fusion itself says: mm at a point 200 mm out on each axis."""
    design = _design()
    blocks, kernels_ = _things(design)
    worst = {}
    for k in (0, len(_told()["frames"]) // 2, len(_told()["frames"]) - 1):
        pose(design, (blocks, kernels_), k)
        for n, o in blocks.items():
            want, have = _matrix(_told()["frames"][k]["places"][n]), o.transform2
            for p in ((20, 0, 0), (0, 20, 0), (0, 0, 20)):
                a, b = C.Point3D.create(*p), C.Point3D.create(*p)
                a.transformBy(want)
                b.transformBy(have)
                worst[n] = max(worst.get(n, 0.0), a.distanceTo(b) * 10)
        for o, at in zip(kernels_, _told()["frames"][k]["powder"]):
            t = o.transform2.translation
            worst["kernels"] = max(worst.get("kernels", 0.0), max(abs(v * 10 - w) for v, w in zip(t.asArray(), at)))
    return "off by, mm: " + ", ".join(f"{n} {v:.4f}" for n, v in worst.items())


def close():
    doc = _doc()
    if doc is None:
        return "nothing of ours is open"
    if any(f.renderState in (F.LocalRenderStates.QueuedLocalRenderState, F.LocalRenderStates.ProcessingLocalRenderState) for f in _kept.get("futures", ())):
        return "WAIT: a picture is still being drawn"
    _kept.clear()
    doc.close(False)
    return "closed, nothing saved"
