"""The arm's model in Fusion, brought up to date from STEP files: our own metal, the printed skin, the mock-ups of everything bought, every screw, and the cables as they lie. EYOU's joints are placed by
CAD/assembly/assembly_fusion.py.

Before it, outside Fusion: python CAD/assembly/write_model.py. It writes our own metal and skin; the bought things' files are next to this one, from write_steps.py,
and the cables' in Hardware/cables.
Runs inside Fusion with the arm's assembly open, "OpenMechArm assembly".

  sync()    takes in each file that is new or has changed since it was last taken in, in place of the old one, and takes out what no longer has a file. Each becomes one component; the
            shapes inside keep their names. A shape takes 13 to 18 seconds to come in and a file 50 more, as the design is one that is saved in the cloud, and a call has to be
            done within five minutes: so one file a call, only=(name,), three hours for the whole arm. A call that takes longer does its work, but its answer is lost
            and the connection waits up to half an hour for it. left() names those still to be taken in. Each goes into the group of its kind, KINDS,
            so that all skins or all cables are hidden or faded at once
  note()    after saving: writes down what the model holds, CAD/assembly/in-fusion.json, to be committed. write_model.py behind says from it what has changed since
  show()    shows what is always on the arm and the options named, and hides the other options with their screws, and what a shown option takes the place of. skin=False hides the skin
  holder()  with the design "OpenMechArm tool holder" open: draws it anew from its file
  check()   looks for overlaps with EYOU's real joint models. CAD/room.py knows the joints only as plain cylinders
"""

import json
import re
import sys
import tomllib
from pathlib import Path

import adsk.core
import adsk.fusion

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parent), str(HERE.parent / "assembly")]
import assembly_fusion as tree  # noqa: E402
import looks_fusion as looks  # noqa: E402
import parts_fusion as pf  # noqa: E402
import stamp  # noqa: E402

ATTR = "bought"
MODEL = HERE.parents[1] / "out" / "model"          # written by CAD/assembly/write_model.py
NOTE = HERE.parent / "assembly" / "in-fusion.json"  # what the model holds, for write_model.behind()
HOLDER = "tool holder"
OPTIONS = ("tool plate", "wired camera", "boards")
SKINS = "skins"
KINDS = (       # which files make a kind, and its group in the tree: the first that fits. What is fixed in the skin comes off with it, so it is hidden with it, but can stay as it is when only the shells are faded.
                # With our own boards goes what holds them and what is plugged into them
    (r"skin, ", (SKINS, "shells")), (r"in the skin |cables, .* skin$", (SKINS, "lights and fans in them")), (r"tool, |(metal, )?tool plate$", ("tools",)),
    (r"metal, ", ("metal",)), (r"cables, ", ("cables",)), (r"screws ", ("screws",)),
    (r"boards", ("boards",)), (r"wired camera", ("cameras",)), (r"", ("bought parts",)))


def _ours():
    """file -> its mark, and how each of its parts is painted."""
    return json.loads((MODEL / "looks.json").read_text(encoding="utf-8"))


def _kind(name):
    return next(kind for pattern, kind in KINDS if re.match(pattern, name))


def _files():
    """Every file that belongs on the arm: name -> (where it is, its mark)."""
    return stamp.in_the_model() | {n: (MODEL / f"{n}.step", f["mark"]) for n, f in _ours().items() if n != HOLDER}


def _take_in(root, path):
    """One file as one new component, or as several if it is a design of its own."""
    app, before = adsk.core.Application.get(), {o.entityToken for o in root.occurrences}
    options = app.importManager.createSTEPImportOptions(str(path))
    options.isViewFit = False
    app.importManager.importToTarget(options, root)
    new = [o for o in root.occurrences if o.entityToken not in before]
    if len(new) != 1:
        raise RuntimeError(f"{path.name} came in as {len(new)} components")
    new[0].isGroundToParent = True
    return new[0]


def _name(occ):
    """What a shape is called in its file. Fusion adds a number when an older one had that name."""
    return re.sub(r" \(\d+\)$", "", occ.component.name)


def _paint(dsn, occ, colours):
    for part in occ.childOccurrences:
        for body in part.component.bRepBodies:
            body.name = _name(part)
            looks.paint(dsn, body, colours[_name(part)])


def sync(only=None):
    dsn = pf.design()
    root, ours = dsn.rootComponent, _ours()
    for name, occ in tree.tagged(root, pf.ATTR_PART).items():        # drawn inside Fusion, as it was done until 2026-12-25
        occ.deleteMe()
        print(name, "comes from its file now: the old one taken out")
    placed, files = tree.tagged(root, ATTR), _files()
    for name in placed.keys() - files.keys():
        tree.out(root, ATTR, name)
        print(name, "has no file any more: taken out")
    for name, (path, mark) in files.items():
        if only and name not in only:
            continue
        old = placed.get(name)
        if old is not None:
            if old.attributes.itemByName(pf.ATTR_GROUP, "file").value == mark:
                tree.into(root, old, _kind(name))
                print(name, "is up to date")
                continue
            tree.out(root, ATTR, name)
        new = _take_in(root, path)
        new.component.name = name if name in ours or name.startswith("cables, ") else f"bought, {name}"
        new.attributes.add(pf.ATTR_GROUP, ATTR, name)
        new.attributes.add(pf.ATTR_GROUP, "file", mark)
        if name in ours:
            _paint(dsn, new, ours[name]["looks"])
        elif not name.startswith("cables, "):       # those have the colours of the assembly manual
            _blacken(dsn, new)
        shapes = new.childOccurrences.count
        tree.into(root, new, _kind(name))
        print(name, "taken in:", shapes, "shapes")


def _marks():
    """What the open design holds: name -> its file's mark."""
    return {n: occ.attributes.itemByName(pf.ATTR_GROUP, "file").value for n, occ in sorted(tree.tagged(pf.design().rootComponent, ATTR).items())}


def left():
    there = _marks()
    return [n for n, (_, mark) in _files().items() if there.get(n) != mark]


def note():
    """Writes down what the design holds, for those who ask without Fusion. Call it when the design has been saved, and commit the file."""
    NOTE.write_text(json.dumps(_marks(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def holder():
    dsn = pf.own_design("OpenMechArm tool holder")
    pf.clear(dsn)
    _paint(dsn, _take_in(dsn.rootComponent, MODEL / f"{HOLDER}.step"), _ours()[HOLDER]["looks"])


def _blacken(dsn, group):
    """Every screw in black: the STEP files give a screw the colour of what it holds."""
    for occ in group.childOccurrences:
        name = _name(occ)
        if name.startswith("screws, ") or "shoulder screw" in name:
            for body in occ.component.bRepBodies:
                looks.paint(dsn, body, looks.SCREW)


def show(options=("tool plate", "wired camera"), skin=True):
    root = pf.design().rootComponent
    groups, there, hidden = tree.tagged(root, ATTR), set(), set()
    for kind, occ in tree.tagged(root, tree.ATTR_KIND).items():
        occ.isLightBulbOn = skin or kind != SKINS
    for name, occ in groups.items():
        kind = re.sub(r" more( \d+)?$", "", name).removeprefix("metal, ")
        occ.isLightBulbOn = kind not in OPTIONS or kind in options
        (there if occ.isLightBulbOn else hidden).update(_name(c) for c in occ.childOccurrences)
    instead = {s["name"] for s in tomllib.loads((HERE.parents[1] / "arm" / "bought.toml").read_text(encoding="utf-8"))["shape"] if s.get("not_with") in options}
    for occ in groups.values():
        for c in occ.childOccurrences:
            c.isLightBulbOn = _name(c) not in instead
    there, hidden = there - instead, hidden | instead
    for name, occ in groups.items():            # the screws of a hidden thing would stand there alone
        for c in occ.childOccurrences if name.startswith("screws") else ():
            c.isLightBulbOn = _name(c).removeprefix("screws, ") not in hidden - there


def _boxed(occ):
    """Each body in the arm's own frame, with its box: (name of its component, body, low corner, high corner)."""
    for o, body in pf._bodies(occ):
        b = body.boundingBox
        yield o.component.name, body, b.minPoint.asArray(), b.maxPoint.asArray()


def check(name, joints=("J1", "J2", "J3", "J4", "J5", "J6")):
    """Where one group's bodies meet the joints' real models: the volume in mm³ for solids. EYOU's boards and sockets are
    only surfaces: for those, whether they meet at all."""
    app = adsk.core.Application.get()
    root, solid = pf.design().rootComponent, adsk.fusion.TemporaryBRepManager.get()
    models, tried = tree.tagged(root, pf.ATTR_JOINT), 0
    group = list(_boxed(tree.tagged(root, ATTR)[name]))
    for j in joints:
        found, theirs = {}, list(_boxed(models[j]))
        for ours, a, low, high in group:
            for part, b, low2, high2 in theirs:
                if any(low[k] > high2[k] or low2[k] > high[k] for k in range(3)):
                    continue
                tried += 1
                if b.isSolid:
                    both = solid.copy(a)
                    solid.booleanOperation(both, solid.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    v = both.volume * 1000 if both.faces.count else 0
                    if v > 10:           # less is one resting on the other
                        found[ours, part] = found.get((ours, part), 0) + v
                elif app.measureManager.measureMinimumDistance(a, b).value < 1e-6:
                    found.setdefault((ours, "a board or socket"), 0)
        for (ours, part), v in sorted(found.items()):
            print(f"{j}: {ours} meets {part}" + (f", {v:.0f} mm³" if v else ""))
    print(f"{name}: {len(group)} bodies against {', '.join(joints)}, {tried} pairs near each other")
