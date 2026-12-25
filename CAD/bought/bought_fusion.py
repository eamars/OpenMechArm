"""The mock-ups of everything bought, and every screw, in the arm's assembly in Fusion.

Runs inside Fusion with the assembly open. write_steps.py has written the STEP files next to this one.

  sync()    takes in each file that is new or has changed since it was last taken in, in place of the old one,
            and takes out what no longer has a file. Each becomes one component; the shapes inside keep their names from
            arm/bought.toml. One to four minutes for each; only=(names) takes in just those
  show()    shows what is always on the arm and the options named, and hides the other options with their screws, and what a shown option takes the place of
  check()   looks for overlaps with EYOU's real joint models. CAD/room.py knows the joints only as plain cylinders
"""

import json
import sys
import tomllib
from pathlib import Path

import adsk.core
import adsk.fusion

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parent), str(HERE.parent / "assembly")]
import looks_fusion as looks  # noqa: E402
import parts_fusion as pf  # noqa: E402

ATTR = "bought"
OPTIONS = ("tool plate", "wired camera", "slip ring", "boards")


def _files():
    known = json.loads((HERE.parent / "drawn.json").read_text(encoding="utf-8"))
    return {p.stem.replace("-", " "): (p, known[f"bought/{p.name}"]["file"]) for p in sorted(HERE.glob("*.step"))}


def sync(only=None):
    app = adsk.core.Application.get()
    root = pf.design().rootComponent
    placed, files = pf.tagged(root, ATTR), _files()
    for name in placed.keys() - files.keys():
        placed[name].deleteMe()
        print(name, "has no file any more: taken out")
    for name, (path, mark) in files.items():
        if only and name not in only:
            continue
        old = placed.get(name)
        if old is not None:
            if old.attributes.itemByName(pf.ATTR_GROUP, "file").value == mark:
                print(name, "is up to date")
                continue
            old.deleteMe()
        before = {o.entityToken for o in root.occurrences}
        options = app.importManager.createSTEPImportOptions(str(path))
        options.isViewFit = False
        app.importManager.importToTarget(options, root)
        new = [o for o in root.occurrences if o.entityToken not in before]
        if len(new) != 1:
            raise RuntimeError(f"{path.name} came in as {len(new)} components")
        new[0].component.name = f"bought, {name}"
        new[0].attributes.add(pf.ATTR_GROUP, ATTR, name)
        new[0].attributes.add(pf.ATTR_GROUP, "file", mark)
        new[0].isGroundToParent = True
        print(name, "taken in:", new[0].childOccurrences.count, "shapes")
    blacken()


def blacken():
    """Every screw in black: the STEP files give a screw the colour of what it holds."""
    dsn, seen = pf.design(), set()
    for group in pf.tagged(dsn.rootComponent, ATTR).values():
        for occ in group.childOccurrences:
            name = occ.component.name
            if name.startswith("screws, ") or "shoulder screw" in name:
                for body in occ.component.bRepBodies:
                    looks.paint(dsn, body, looks.SCREW)
                seen.add(name)
    print(len(seen), "kinds of place with black screws")


def show(options=("tool plate", "wired camera")):
    groups, there, hidden = pf.tagged(pf.design().rootComponent, ATTR), set(), set()
    for name, occ in groups.items():
        occ.isLightBulbOn = (kind := name.removesuffix(" more")) not in OPTIONS or kind in options
        (there if occ.isLightBulbOn else hidden).update(c.component.name for c in occ.childOccurrences)
    instead = {s["name"] for s in tomllib.loads((HERE.parents[1] / "arm" / "bought.toml").read_text(encoding="utf-8"))["shape"] if s.get("not_with") in options}
    for occ in groups.values():
        for c in occ.childOccurrences:
            c.isLightBulbOn = c.component.name not in instead
    there, hidden = there - instead, hidden | instead
    for name, occ in groups.items():            # the screws of a hidden thing would stand there alone
        for c in occ.childOccurrences if name.startswith("screws") else ():
            c.isLightBulbOn = c.component.name.removeprefix("screws, ") not in hidden - there
    for name, occ in pf.tagged(pf.design().rootComponent, pf.ATTR_PART).items():
        if name == "tool plate":                # drawn once, on the arm only with a tool
            occ.isLightBulbOn = name in options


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
    models, tried = pf.tagged(root, pf.ATTR_JOINT), 0
    group = list(_boxed(pf.tagged(root, ATTR)[name]))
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
