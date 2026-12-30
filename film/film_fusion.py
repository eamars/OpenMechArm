"""Draws a film's pictures in Fusion. Runs inside Fusion (its own Python), in a document of its own that is never saved; the arm's assembly is not touched.

Before the first call: python film/scene.py or film/lock.py writes the blocks, and Fusion is taken as AGENTS.md says; without that nothing happens here.
One short call at a time, and its result read before the next: what each call did is in <scene>/fusion.txt.

    use("out/software/lock/scene")      another scene than the powder job's, from now on
    new()               an empty document in which a thing stays where it is put: no history, no joints, nothing linked
    bring("link1")      one block from its STEP file. One block a call
    dress()             appearances, and as many kernels as this scene has. Again after use() of another motion with more
    shots()             the viewport's own pictures, each view's to <scene>/pictures/<view>/0000.png and so on; stops by itself after SECONDS, says how many
                        are left, and goes on from there in the next call. shots(100, 101) is one moment, in all views
    held()              where Fusion says that every block stands, against the simulator
    close()             throws the document away

Beside the pictures lies drawn.json: from which scene and which blocks each was drawn, by a mark of these files. arm/noted.py takes it over for the pages' pictures.

One rule, as in CAD/cam_fusion.py: no error leaves run(), as Fusion would undo the whole call; nothing is replaced; close() waits until nothing is being drawn.
"""

import hashlib
import json
import time
import traceback
from pathlib import Path

import adsk.core as C
import adsk.fusion as F

REPO = Path(__file__).resolve().parents[1]
CLAIM = REPO / "out" / "fusion-in-use.txt"
SCENE = REPO / "out" / "software" / "film" / "scene"
SECONDS = 80
MARK, KERNEL = ("OpenMechArm", "film"), "kernel:"
CLEAR = {"lid": 0.35, "brass": 0.55, "cup": 0.1}         # how much of a thing is seen that the powder has to be seen through

_kept = {}                      # scene.json, read once a session, and where the kernels lie


def use(folder):
    global SCENE
    SCENE = REPO / folder
    _kept.clear()
    return str(SCENE)


def _app():
    return C.Application.get()


def _told():
    if "scene" not in _kept:
        _kept["mark"], _kept["scene"] = _mark(SCENE / "scene.json"), json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    return _kept["scene"]


def _mark(file):
    """As content() in arm/noted.py."""
    return hashlib.sha256(file.read_bytes()).hexdigest()[:16]


def _drawn(folder, names, placed):
    """Writes down from what these pictures were drawn: the scene as it was read, and each block as it came in."""
    from_ = {(SCENE / "scene.json").relative_to(REPO).as_posix(): _kept["mark"]}
    for name, o in placed.items():
        a = o.attributes.itemByName(MARK[0], "file")
        from_[(SCENE / _told()["blocks"][name]).resolve().relative_to(REPO).as_posix()] = a.value if a else "came in before it was marked"
    file = folder / "drawn.json"
    told = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {"from": [], "pictures": {}}
    if from_ not in told["from"]:
        told["from"].append(from_)
    told["pictures"].update(dict.fromkeys(names, told["from"].index(from_)))
    file.write_text(json.dumps(told), encoding="utf-8")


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
    return {a.value: o for o in design.rootComponent.occurrences if not o.name.startswith(KERNEL) and (a := o.attributes.itemByName(*MARK))}


def _kernels(design):
    """In order. By their names: with hundreds of them Fusion takes 0.2 s to look up one's attribute."""
    return sorted((o for o in design.rootComponent.occurrences if o.name.startswith(KERNEL)), key=lambda o: int(o.name.partition(":")[2]))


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
    try:
        print(text)
    except RecursionError:                  # Fusion's own print can be stuck for a whole session: the text is in the file
        pass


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
        fresh[0].attributes.add(MARK[0], "file", _mark(SCENE / _told()["blocks"][name]))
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
    for o in _kernels(design)[:1]:
        for body in o.component.bRepBodies:
            looks.paint(design, body, "Black")
    return f"{n}; {text}"


def kernels(design):
    root, told = design.rootComponent, _told()
    there, needed = _kernels(design), max(len(f.get("powder", ())) for f in told["frames"])
    if len(there) >= needed:
        return f"{needed} kernels needed, {len(there)} there"
    if there:
        ball = there[0].component
    else:
        ball = root.occurrences.addNewComponent(C.Matrix3D.create()).component
        ball.name = KERNEL[:-1]
        ball.bRepBodies.add(F.TemporaryBRepManager.get().createSphere(C.Point3D.create(0, 0, 0), told["kernel"] / 20))
    for _ in range(len(there) or 1, needed):
        root.occurrences.addExistingComponent(ball, C.Matrix3D.create())
    return f"{needed} kernels"


def _matrix(p):
    m = C.Matrix3D.create()
    x, y, z = ([p[r][c] for r in range(3)] for c in range(3))
    m.setWithCoordinateSystem(C.Point3D.create(*(p[r][3] / 10 for r in range(3))), C.Vector3D.create(*x), C.Vector3D.create(*y), C.Vector3D.create(*z))
    return m


def _things(design):
    """What moves, looked up once a call: the blocks' names with their occurrences, and the kernels' in order."""
    blocks = {n: o for n, o in _placed(design).items() if n in _told()["frames"][0]["places"]}
    return blocks, _kernels(design)


def pose(design, things, k):
    """Everything where the simulator has it in picture k, in one step."""
    (blocks, kernels_), frame = things, _told()["frames"][k]
    if len(frame.get("powder", ())) > len(kernels_):
        raise RuntimeError(f"picture {k} has {len(frame['powder'])} kernels, here are {len(kernels_)}: dress() first")
    for i, o in enumerate(kernels_):                    # those of another motion are not seen
        if o.isLightBulbOn != (i < len(frame.get("powder", ()))):
            o.isLightBulbOn = not o.isLightBulbOn
    powder = frame.get("powder", ())
    moved = [i for i, at in enumerate(powder) if _kept.get("lying", {}).get(i) != at]          # most lie still, and each costs time
    _kept["lying"] = dict(enumerate(powder))
    kernels_ = [kernels_[i] for i in moved]
    turns = [_matrix(frame["places"][n]) for n in blocks]
    for at in (powder[i] for i in moved):
        m = C.Matrix3D.create()
        m.translation = C.Vector3D.create(*(v / 10 for v in at))
        turns.append(m)
    if not design.rootComponent.transformOccurrences([*blocks.values(), *kernels_], turns, True):
        raise RuntimeError(f"picture {k}: Fusion did not move the blocks")


def look(viewport, view, k):
    """What this view sees in picture k. The angle is set on its own and first: when it changes, Fusion moves the eye along its line of sight."""
    angle, (eye, target, up), camera = _told()["views"][view]["angle"], _told()["frames"][k]["eyes"][view], viewport.camera
    if abs(camera.perspectiveAngle - angle) > 1e-6 or camera.cameraType != C.CameraTypes.PerspectiveCameraType:
        camera.isSmoothTransition = False
        camera.cameraType = C.CameraTypes.PerspectiveCameraType
        camera.perspectiveAngle = angle
        viewport.camera = camera
        camera = viewport.camera
    camera.isSmoothTransition = False
    camera.eye, camera.target = (C.Point3D.create(*(q / 10 for q in p)) for p in (eye, target))
    camera.upVector = C.Vector3D.create(*up)
    viewport.camera = camera


def shots(first=0, last=10 ** 6, step=1, views=None):
    """Goes on where the last call stopped: what is written is not drawn again. Views that leave out the same blocks are taken together."""
    design, began, told = _design(), time.time(), _told()
    things, viewport, placed, lit = _things(design), _app().activeViewport, _placed(design), {}
    viewport.visualStyle = C.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
    asked, file = list(views or told["views"]), lambda v, k: SCENE / "pictures" / told["views"][v]["folder"] / f"{k:04d}.png"
    without = {v: tuple(told["views"][v].get("without", ())) for v in asked}
    for v in asked:
        file(v, 0).parent.mkdir(parents=True, exist_ok=True)
    frames = {k: told["frames"][k] for k in range(first, min(last, len(told["frames"])), step)}
    left = {k: missing for k, f in frames.items() if (missing := [v for v in asked if v in f["eyes"] and not file(v, k).exists()])}
    drawn, posed, spent, new_ = 0, 0, [0.0, 0.0], {}
    for out in dict.fromkeys(without.values()):
        for k in list(left):
            now = [v for v in left[k] if without[v] == out]
            if not now:
                continue
            if time.time() - began > SECONDS:
                break
            a = time.time()
            for name, block in placed.items():
                on = name in told["blocks"] and name not in out and name not in frames[k].get("without", ())          # a block of another scene in the same document is never seen
                if lit.get(name) != on:
                    block.isLightBulbOn = lit[name] = on
            pose(design, things, k)
            b = time.time()
            for v in now:
                look(viewport, v, k)
                viewport.refresh()
                if not viewport.saveAsImageFile(str(file(v, k)), *told["views"][v]["size"]):
                    raise RuntimeError(f"picture {k}, {v}, was not written")
                left[k].remove(v)
                new_.setdefault(file(v, k).parent, []).append(file(v, k).name)
            drawn, posed, spent = drawn + len(now), posed + 1, [spent[0] + b - a, spent[1] + time.time() - b]
    for folder, names in new_.items():
        _drawn(folder, names, {n: o for n, o in placed.items() if n in told["blocks"]})
    return f"{sum(map(len, left.values()))} left; {drawn} pictures of {posed} moments: {spent[0] / max(1, posed):.2f} s to pose, {spent[1] / max(1, drawn):.2f} s to draw each"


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
        for o, at in zip(kernels_, _told()["frames"][k].get("powder", ())):
            t = o.transform2.translation
            worst["kernels"] = max(worst.get("kernels", 0.0), max(abs(v * 10 - w) for v, w in zip(t.asArray(), at)))
    return "off by, mm: " + ", ".join(f"{n} {v:.4f}" for n, v in worst.items())


def close():
    doc = _doc()
    if doc is None:
        return "nothing of ours is open"
    _kept.clear()
    doc.close(False)
    return "closed, nothing saved"
