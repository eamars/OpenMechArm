"""The pictures of docs/zeroing.md: for each joint, how the arm stands for its zero pin, and where the pin goes in. From the simulator's arm, so that they follow the drawn parts.

    python film/zeroing.py [J1] [J2] ...        writes docs/pictures/zeroing/<joint>.png
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("sim", "arm", "CAD")]

import dims  # noqa: E402
import fit  # noqa: E402
import model as arm_model  # noqa: E402
import solids  # noqa: E402

PICTURES = REPO / "docs" / "pictures" / "zeroing"
WIDE, HIGH, WORDS = 760, 640, 54                    # each half of a picture, and the room under it for its words
HOLDER, TURNS, PIN, REST, BOUGHT = (0.42, 0.58, 0.80), (0.95, 0.62, 0.22), (0.86, 0.10, 0.10), (0.74, 0.75, 0.78), (0.55, 0.56, 0.60)
INK, RED = (34, 36, 42), (206, 28, 28)
FONT = ImageFont.truetype("arial.ttf", 25)
OUT, LONG = 46.0, fit.ZERO_PIN_LONG                 # mm: how far the pin still stands out of its hole, and how long it is
# how the arm stands, degrees. From where the pin goes in: 1 = from beyond the part that turns, -1 = from the joint's own side. Then the close view: azimuth, elevation, how far
POSES = {"J1": ({"J2": -90, "J3": 90}, -1, (-60, 10, 420)), "J2": ({"J3": 90}, 1, (-62, -22, 460)), "J3": ({}, -1, (-115, -8, 420)),
         "J4": ({"J5": fit.ASIDE["J4"]}, 1, (140, -18, 330)), "J5": ({}, 1, (-112, 6, 340)), "J6": ({}, 1, (215, 12, 330))}
LEFT, RIGHT = (-62, -14, 1600), (62, -12, 1650)     # the whole arm from its own left, and from its right
WHOLE = {"J1": (120, -12, 1500, (0.10, 0, 0.32)), "J2": (*LEFT, (0.25, 0, 0.32)), "J3": (*LEFT, (0.32, 0, 0.18)), "J4": (*LEFT, (0.32, 0, 0.18)), "J5": (*LEFT, (0.32, 0, 0.18)),
         "J6": (*RIGHT, (0.30, 0, 0.20))}


def pin(m, d, joint, side, stands_out=OUT):
    """The pin on its way in: its two ends, m, as the arm stands now. stands_out = mm that it still stands out of its hole."""
    j = solids.joints()[joint]
    axis, (radius, angle) = np.array(j["axis"], float), dims.ZERO_AT[joint]
    u, v = (np.eye(3)[i] for i in range(3) if i != int(np.abs(axis).argmax()))      # angles are measured as in CAD/parts_fusion.py
    out = u * math.cos(math.radians(angle)) + v * math.sin(math.radians(angle))
    outer = m.geom(fit.HOLDS[joint][side > 0])                                      # the part whose hole it goes into first
    link = d.body(int(m.jnt_bodyid[m.joint(joint).id])) if side > 0 else d.body(int(outer.bodyid[0]))
    turned, moved = link.xmat.reshape(3, 3), link.xpos
    way = turned @ axis * side

    def there(p):
        return turned @ (np.array(p) / 1000) + moved
    hole, beside = there(j["face"] + out * radius), there(j["face"] + out * radius + np.cross(axis, out) * (dims.ZERO_PIN / 2 + 1.5))
    far = mujoco.mj_rayMesh(m, d, outer.id, beside + way * 0.2, -way)
    if far < 0:
        raise RuntimeError(f"{joint}: nothing of the {outer.name} beside its zero pin's hole")
    face = hole + way * (0.2 - far)
    return face + way * stands_out / 1000, face + way * (stands_out - LONG) / 1000


def seen(m, d, view, pin):
    azimuth, elevation, far, at = view
    camera = mujoco.MjvCamera()
    camera.azimuth, camera.elevation, camera.distance, camera.lookat[:] = azimuth, elevation, far / 1000, at
    with mujoco.Renderer(m, HIGH, WIDE, max_geom=20000) as r:
        r.update_scene(d, camera)
        g = r.scene.geoms[r.scene.ngeom]
        mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_CYLINDER, np.zeros(3), np.zeros(3), np.eye(3).ravel(), np.array([*PIN, 1], np.float32))
        mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_CYLINDER, dims.ZERO_PIN / 2000, pin[0], pin[1])
        r.scene.ngeom += 1
        picture, eyes = Image.fromarray(r.render()), r.scene.camera
        eye, ahead, up = (np.array(eyes[0].pos) + np.array(eyes[1].pos)) / 2, np.array(eyes[0].forward), np.array(eyes[0].up)
    k = HIGH / 2 / math.tan(math.radians(m.vis.global_.fovy / 2))

    def where(p):
        v = np.array(p) - eye
        return WIDE / 2 + k * (v @ np.cross(ahead, up)) / (v @ ahead), HIGH / 2 - k * (v @ up) / (v @ ahead)
    return picture, where


def draw(joint):
    pose, side, near = POSES[joint]
    m, d = arm_model.load_model(skin="off")
    m.vis.global_.fovy = 30
    m.vis.headlight.ambient[:], m.vis.headlight.diffuse[:] = 0.45, 0.45
    m.site_rgba[:, 3] = 0
    holder, turns = fit.HOLDS[joint]
    for g in range(m.ngeom):
        name = m.geom(g).name
        if m.geom_rgba[g][3] > 0 and m.geom_type[g] != mujoco.mjtGeom.mjGEOM_PLANE:
            m.geom_matid[g] = -1
            m.geom_rgba[g][:3] = HOLDER if name == holder else TURNS if name == turns else BOUGHT if " body" in name or " output" in name else REST
    for name, angle in pose.items():
        d.qpos[m.jnt_qposadr[m.joint(name).id]] = math.radians(angle)
    mujoco.mj_forward(m, d)
    ends = pin(m, d, joint, side)
    whole, where = seen(m, d, WHOLE[joint], ends)
    x, y = where((ends[0] + ends[1]) / 2)
    ImageDraw.Draw(whole).ellipse((x - 42, y - 42, x + 42, y + 42), outline=RED, width=5)
    close, _ = seen(m, d, (*near, ends[1]), ends)
    both = Image.new("RGB", (2 * WIDE + 8, HIGH + WORDS), "white")
    both.paste(whole, (0, 0))
    both.paste(close, (WIDE + 8, 0))
    pen, x = ImageDraw.Draw(both), WIDE + 20
    stands = ", ".join(f"{n} at {a}\u00b0" for n, a in ({joint: 0} | pose).items()) + (", all others at 0\u00b0" if joint not in ("J1",) else "")
    pen.text((12, HIGH + 12), stands, INK, FONT)
    for colour, name in ((HOLDER, holder), (TURNS, turns), (PIN, "zero pin")):
        pen.rectangle((x, HIGH + 16, x + 22, HIGH + 38), tuple(round(255 * c) for c in colour))
        pen.text((x + 30, HIGH + 12), name, INK, FONT)
        x += 56 + pen.textlength(name, FONT)
    both.save(PICTURES / f"{joint}.png", optimize=True)
    print(f"{joint}: {(PICTURES / f'{joint}.png').stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    PICTURES.mkdir(parents=True, exist_ok=True)
    for joint in sys.argv[1:] or POSES:
        draw(joint)
