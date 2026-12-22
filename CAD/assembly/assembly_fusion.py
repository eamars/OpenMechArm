"""The arm's assembly in Fusion: EYOU's real joint models at the six joint positions.

Runs inside Fusion (its own Python). It reads arm/arm.toml and arm/joints.toml.

  build()  creates the design ASSEMBLY_NAME in the Fusion project's OpenMechArm folder, then
           calls sync().
  sync()   makes the open assembly agree with the description: inserts any joint that is
           missing, as a linked copy of its vendor model, and removes and inserts again any
           joint whose position in arm.toml has changed. Run it again after editing arm.toml.
           It also hides the loose power leads in EYOU's wrist models (hide_leads()).
  check()  measures each placed joint along its axis and reports how far its front is from the
           joint's output_face. Expected: 0 for the PHU models, +3 mm for the RHU, whose two Ø2
           dowel pins stand 3 mm proud of its output face. The RHU's two power leads are left
           out of the measurement.

Each joint's occurrence carries two attributes in the group "OpenMechArm": "joint" holds the
joint's name, so the scripts find it whatever else is added to the assembly, and "placed" holds
the position it was inserted at, so sync() can tell when arm.toml has moved on. The parts we make
are designed into this assembly afterwards.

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
CABLE_MARK = "带线缆"  # in the names of the vendor model's power-lead sub-assemblies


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
    tx, ty, tz = placing.frame(joint["axis"])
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


def _joint_occurrences(root):
    found = {}
    for occ in root.occurrences:
        attr = occ.attributes.itemByName(ATTR_GROUP, ATTR_JOINT)
        if attr:
            found[attr.value] = occ
    return found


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
    placed = _joint_occurrences(root)
    for j in arm["joint"]:
        spec = catalogue[j["model"]]
        want = _matrix(spec, j)
        want_text = ",".join(f"{v:.6f}" for v in want.asArray())
        occ = placed.get(j["name"])
        if occ is not None:
            was = occ.attributes.itemByName(ATTR_GROUP, ATTR_PLACED)
            if was and was.value == want_text:
                print(j["name"], "already in place")
                continue
            # Moving a linked occurrence through the API did not hold (2026-12-21: transform2
            # and snapshots moved some joints and not others, and read back stale values). A
            # joint whose position changed is therefore removed and inserted again.
            occ.deleteMe()
            print(j["name"], "position changed: removed, to be inserted again.",
                  "Anything fixed to this joint's faces must be attached again.")
        if spec["fusion_model"] not in files:
            raise RuntimeError(f"{j['name']}: {spec['fusion_model']!r} is not in the {VENDOR_FOLDER} folder")
        occ = root.occurrences.addByInsert(files[spec["fusion_model"]], want, True)
        occ.attributes.add(ATTR_GROUP, ATTR_JOINT, j["name"])
        occ.attributes.add(ATTR_GROUP, ATTR_PLACED, want_text)
        occ.isGroundToParent = True
        print(j["name"], "inserted")
    hide_leads()
    app.activeViewport.fit()


def hide_leads():
    """Hides the two power leads of each wrist joint. EYOU draws them hanging straight out; where they really run is in
    arm/bought.toml, and drawn from there. The vendor's own file stays as it is."""
    for name, occ in _joint_occurrences(_assembly(adsk.core.Application.get()).rootComponent).items():
        for part in occ.childOccurrences:
            if CABLE_MARK in part.name:
                part.isLightBulbOn = False


def check():
    app = adsk.core.Application.get()
    design = _assembly(app)
    arm, _ = _load()
    placed = _joint_occurrences(design.rootComponent)
    worst = 0.0
    for j in arm["joint"]:
        occ = placed.get(j["name"])
        if occ is None:
            print(j["name"], "MISSING from the assembly")
            worst = float("inf")
            continue
        boxes = [c.boundingBox for c in occ.childOccurrences if CABLE_MARK not in c.name] or [occ.boundingBox]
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
