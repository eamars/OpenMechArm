"""Build the arm's skeleton in Fusion from arm/arm.toml and arm/joints.toml.

Runs inside Fusion (its own Python). It draws, in the zero pose:
  - each joint as its measured outline: output stage, body, and the room kept free behind it;
  - each part we make as the plain shape the description gives it;
  - the payload's centre as a small ball.

To run it through the Fusion MCP, send a script whose run() loads this file and calls one of:
  build()   draws into a NEW, unsaved design. No other document is touched.
  redraw()  empties the open "OpenMechArm skeleton" document and draws again, after the
            description has changed. It does not save.
"""

import tomllib
from pathlib import Path

import adsk.core
import adsk.fusion

REPO = Path(__file__).resolve().parents[2]
MM = 0.1  # Fusion's API works in cm
DOCUMENT = "OpenMechArm skeleton"

COLOURS = {
    "joint": "Paint - Enamel Glossy (Green)",
    "part": "Paint - Enamel Glossy (Grey)",
    "payload": "Paint - Enamel Glossy (Red)",
}


def _pt(v):
    return adsk.core.Point3D.create(v[0] * MM, v[1] * MM, v[2] * MM)


def _along(point, axis, distance):
    return [point[i] + axis[i] * distance for i in range(3)]


def build():
    """Draw the skeleton in a new, unsaved design."""
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    _draw(app, design)


def redraw():
    """Empty the open skeleton document and draw the skeleton again. It does not save."""
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith(DOCUMENT):
        raise RuntimeError(f"open {DOCUMENT!r} and make it the active document first")
    design = adsk.fusion.Design.cast(app.activeProduct)
    occurrences = design.rootComponent.occurrences
    for i in range(occurrences.count - 1, -1, -1):
        occurrences.item(i).deleteMe()
    _draw(app, design)


def _draw(app, design):
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    root = design.rootComponent
    tmp = adsk.fusion.TemporaryBRepManager.get()

    library = None
    for lib_name in ("Fusion Appearance Library", "Fusion 360 Appearance Library"):
        library = app.materialLibraries.itemByName(lib_name)
        if library:
            break
    appearances = {}

    def appearance(kind):
        if kind not in appearances:
            look = design.appearances.itemByName("skeleton " + kind)
            if not look:
                source = library.appearances.itemByName(COLOURS[kind]) if library else None
                look = design.appearances.addByCopy(source, "skeleton " + kind) if source else None
            appearances[kind] = look
        return appearances[kind]

    def component(name):
        comp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
        comp.name = name
        return comp

    def add(comp, temp_body, name, kind, opacity=1.0):
        body = comp.bRepBodies.add(temp_body)
        body.name = name
        look = appearance(kind)
        if look:
            body.appearance = look
        body.opacity = opacity
        return body

    def cylinder(p_from, p_to, diameter):
        r = diameter / 2 * MM
        return tmp.createCylinderOrCone(_pt(p_from), r, _pt(p_to), r)

    def box(lo, hi):
        centre = [(lo[i] + hi[i]) / 2 for i in range(3)]
        obb = adsk.core.OrientedBoundingBox3D.create(
            _pt(centre),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            (hi[0] - lo[0]) * MM,
            (hi[1] - lo[1]) * MM,
            (hi[2] - lo[2]) * MM,
        )
        return tmp.createBox(obb)

    for j in arm["joint"]:
        spec = catalogue[j["model"]]
        face, axis = j["output_face"], j["axis"]
        back = [-a for a in axis]
        ring_front = _along(face, back, spec["ring_to_output"])
        rear = _along(ring_front, back, spec["body_len"])
        room_end = _along(rear, back, spec["rear_room"])
        comp = component(f"{j['name']} {j['role']} ({j['model']}{' B' if j['brake'] else ''})")
        add(comp, cylinder(face, ring_front, spec["out_d"]), "output stage", "joint")
        add(comp, cylinder(ring_front, rear, spec["body_d"]), "body", "joint")
        add(comp, cylinder(rear, room_end, spec["body_d"]), "room for connectors and cables", "joint", opacity=0.25)

    for p in arm["part"]:
        comp = component(p["name"])
        if p["shape"] == "box":
            add(comp, box(p["min"], p["max"]), p["name"], "part", opacity=0.6)
        elif p["shape"] == "cylinder":
            add(comp, cylinder(p["from"], p["to"], p["diameter"]), p["name"], "part", opacity=0.6)
        else:
            raise ValueError(f"part {p['name']!r}: unknown shape {p['shape']!r}")

    payload = arm["payload"]
    comp = component(f"payload centre ({payload['mass']} kg)")
    add(comp, tmp.createSphere(_pt(payload["centre"]), 12 * MM), "payload centre", "payload")

    app.activeViewport.fit()
    bb = root.boundingBox
    size = [round((bb.maxPoint.asArray()[i] - bb.minPoint.asArray()[i]) / MM, 1) for i in range(3)]
    print("skeleton built:", len(arm["joint"]), "joints,", len(arm["part"]), "parts")
    print("overall size mm (x, y, z):", size)
    print("colours applied:", {k: bool(v) for k, v in appearances.items()})
