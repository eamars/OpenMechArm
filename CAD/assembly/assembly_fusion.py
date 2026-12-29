"""The arm's assembly in Fusion: EYOU's real joint models at the six joint positions.

Runs inside Fusion (its own Python). It reads arm/arm.toml and arm/joints.toml.

  build()  creates the design ASSEMBLY_NAME in the Fusion project's OpenMechArm folder, then
           calls sync().
  sync()   makes the open assembly agree with the description: inserts any joint that is
           missing, as a linked copy of its vendor model, and removes and inserts again any
           joint whose position in arm.toml has changed. Run it again after editing arm.toml.
  check()  measures each placed joint along its axis and reports how far its front is from the
           joint's output_face. Expected: 0.

Each joint's occurrence carries two attributes in the group "OpenMechArm": "joint" holds the
joint's name, so the scripts find it whatever else is added to the assembly, and "placed" holds
the position it was inserted at, so sync() can tell when arm.toml has moved on. Everything else comes
in from STEP files: CAD/bought/bought_fusion.py.

The assembly's tree has a group for each kind of thing, so that the owner can hide or fade all skins,
or all cables, at once. A group's eye and its opacity act on all in it. A group is a component that
holds nothing but its members, and carries the attribute "kind". into() puts a thing in its group.

To run one through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import sys
import tomllib
from pathlib import Path

import adsk.core
import adsk.fusion

REPO = Path(__file__).resolve().parents[2]
sys.path.append(str(REPO / "arm"))
import placing  # noqa: E402

MM = 0.1  # Fusion's API works in cm
PROJECT_FOLDER = "OpenMechArm"
VENDOR_FOLDER = "vendor"
ASSEMBLY_NAME = "OpenMechArm assembly"
ATTR_GROUP = "OpenMechArm"
ATTR_JOINT = "joint"
ATTR_PLACED = "placed"
ATTR_KIND = "kind"
JOINTS = ("joints",)


def _vec(v):
    return adsk.core.Vector3D.create(v[0], v[1], v[2])


def _pt(v):
    return adsk.core.Point3D.create(v[0] * MM, v[1] * MM, v[2] * MM)


def _load():
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    return arm, catalogue


def _find_folder(app):
    for project in app.data.dataProjects:
        for folder in project.rootFolder.dataFolders:
            if folder.name == PROJECT_FOLDER:
                return folder
    raise RuntimeError(f"no folder named {PROJECT_FOLDER!r} in the Fusion projects of this hub")


def _vendor_files(folder):
    for f in folder.dataFolders:
        if f.name == VENDOR_FOLDER:
            return {d.name: d for d in f.dataFiles}
    raise RuntimeError(f"no {VENDOR_FOLDER!r} folder inside {PROJECT_FOLDER!r}")


def _matrix(spec, joint):
    fx, fy, fz = placing.frame(spec["model_axis"])
    tx, ty, tz = placing.stand(joint)
    m = adsk.core.Matrix3D.create()
    m.setToAlignCoordinateSystems(
        _pt(spec["model_output_face"]), _vec(fx), _vec(fy), _vec(fz),
        _pt(joint["output_face"]), _vec(tx), _vec(ty), _vec(tz),
    )
    return m


def _assembly(app):
    doc = app.activeDocument
    if not doc.name.startswith(ASSEMBLY_NAME):
        raise RuntimeError(f"the active document is {doc.name!r}; open and activate {ASSEMBLY_NAME!r} first")
    return adsk.fusion.Design.cast(app.activeProduct)


def _with_groups(occurrences):
    """What stands in the tree and in its groups, seen from the top: what we wrote on a member is
    found there, and not on the member as its group alone sees it."""
    for occ in occurrences:
        yield occ
        if occ.attributes.itemByName(ATTR_GROUP, ATTR_KIND):
            yield from _with_groups(occ.childOccurrences)


def tagged(root, attr):
    found = {}
    for occ in _with_groups(root.occurrences):
        a = occ.attributes.itemByName(ATTR_GROUP, attr)
        if a:
            found[a.value] = occ
    return found


def out(root, attr, name):
    """Takes a thing out of the tree. Deleting a member of a group only puts it back at the top, where it
    stood before it was moved into the group: deleted there as well, it is gone."""
    for _ in range(3):
        occ = tagged(root, attr).get(name)
        if occ is None:
            return
        occ.deleteMe()
    raise RuntimeError(f"{name} does not go out of the tree")


def into(root, occ, kind):
    """Moves a thing into its group, made if it is not there: ("skins", "shells") is one group inside
    another. Returns the thing where it stands now."""
    if tuple(step.rpartition(":")[0] for step in occ.fullPathName.split("+")[:-1]) == tuple(kind):
        return occ
    over = None
    for k in range(1, len(kind) + 1):
        path = "/".join(kind[:k])
        group = tagged(root, ATTR_KIND).get(path)
        if group is None:
            group = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            group.component.name = kind[k - 1]
            group.isGroundToParent = True
            group.attributes.add(ATTR_GROUP, ATTR_KIND, path)
            if over:
                group = group.moveToComponent(over)
        over = group
    return occ.moveToComponent(over)


def build():
    app = adsk.core.Application.get()
    folder = _find_folder(app)
    if any(f.name == ASSEMBLY_NAME for f in folder.dataFiles):
        raise RuntimeError(f"{ASSEMBLY_NAME!r} already exists in {PROJECT_FOLDER}: open it and call sync()")
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    if not doc.saveAs(ASSEMBLY_NAME, folder, "The arm's assembly: EYOU joint models placed from arm/arm.toml", ""):
        raise RuntimeError("the new assembly could not be saved, so linked models cannot be inserted")
    sync()


def sync():
    app = adsk.core.Application.get()
    design = _assembly(app)
    root = design.rootComponent
    arm, catalogue = _load()
    files = _vendor_files(_find_folder(app))
    placed = tagged(root, ATTR_JOINT)
    for j in arm["joint"]:
        spec = catalogue[j["model"]]
        want = _matrix(spec, j)
        want_text = ",".join(f"{v:.6f}" for v in want.asArray())
        occ = placed.get(j["name"])
        if occ is not None:
            was = occ.attributes.itemByName(ATTR_GROUP, ATTR_PLACED)
            if was and was.value == want_text:
                into(root, occ, JOINTS)
                print(j["name"], "already in place")
                continue
            # Moving a linked occurrence through the API did not hold (2026-12-21: transform2
            # and snapshots moved some joints and not others, and read back stale values). A
            # joint whose position changed is therefore removed and inserted again.
            out(root, ATTR_JOINT, j["name"])
            print(j["name"], "position changed: removed, to be inserted again.",
                  "Anything fixed to this joint's faces must be attached again.")
        if spec["fusion_model"] not in files:
            raise RuntimeError(f"{j['name']}: {spec['fusion_model']!r} is not in the {VENDOR_FOLDER} folder")
        occ = root.occurrences.addByInsert(files[spec["fusion_model"]], want, True)
        occ.attributes.add(ATTR_GROUP, ATTR_JOINT, j["name"])
        occ.attributes.add(ATTR_GROUP, ATTR_PLACED, want_text)
        occ.isGroundToParent = True
        into(root, occ, JOINTS)
        print(j["name"], "inserted")
    app.activeViewport.fit()


def check():
    app = adsk.core.Application.get()
    design = _assembly(app)
    arm, _ = _load()
    placed = tagged(design.rootComponent, ATTR_JOINT)
    worst = 0.0
    for j in arm["joint"]:
        occ = placed.get(j["name"])
        if occ is None:
            print(j["name"], "MISSING from the assembly")
            worst = float("inf")
            continue
        boxes = [c.boundingBox for c in occ.childOccurrences] or [occ.boundingBox]
        axis = j["axis"]
        k = max(range(3), key=lambda i: abs(axis[i]))
        if axis[k] > 0:
            front = max(b.maxPoint.asArray()[k] for b in boxes) / MM
        else:
            front = -min(b.minPoint.asArray()[k] for b in boxes) / MM
        gap = front - j["output_face"][k] * axis[k]
        worst = max(worst, abs(gap))
        print(f"{j['name']} {j['role']}: front is {gap:+.2f} mm from its output face")
    print("largest:", round(worst, 2), "mm")
