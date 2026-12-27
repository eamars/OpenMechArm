"""How each section of the printed skin comes apart, and one shell of it from inside: the pictures of docs/skin.md, all from the parts as they are drawn.

Run:  python CAD/skin/pictures.py [base] [shoulder] [upper-arm] [forearm] [wrist]          writes docs/pictures/skin/<section>.png and <section>-inside.png, some seconds each

A label that points beside its thing after a part has changed has to be moved here by hand: so look at each picture that has changed.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / p) for p in ("CAD/skin", "CAD/trials", "CAD", "arm", "sim")]

import meshes  # noqa: E402
import outside  # noqa: E402
import solids  # noqa: E402
import try_skin  # noqa: E402

skin = outside.kf
METAL, MOTOR, WHITE, DARK, BLACK, BOARD = ".66 .68 .72 1", ".33 .34 .37 1", ".97 .97 .95 1", ".2 .21 .24 1", ".1 .1 .12 1", ".45 .58 .75 1"
THREAD, LAMP, FAN = ".12 .6 .3 1", "1 .83 .1 1", ".25 .5 .85 1"
MEANS = {"thread": ("#1f994d", "thread in the metal"), "light": ("#ffd41a", "light piece"), "fan": ("#4080d9", "fan"), "place": ("#4080d9", "place for a fan"), "off": ("#c0392b", "the way it comes off")}
WIDE, HIGH, SEES, BESIDE, UNDER = 1500, 900, 30.0, 330, 60      # the picture, the camera's angle, the room for words on both sides and for what the colours mean
FONT = ImageFont.truetype("arial.ttf", 25)


def piece(name, by=(0, 0, 0), colour=WHITE):
    return [(solids.moved(try_skin.pieces()[f"skin, {name}"][1], by), colour)]


def made(*names):
    return [(s, METAL) for n, s in solids.parts().items() if n.startswith(names)]


def joint(name):
    return [(s, MOTOR) for group in solids.joint_shapes(solids.joints()[name]).values() for s in group]


def bought(*names, by=(0, 0, 0), colour=BOARD):
    """What is bought and what our own boards are, by the beginnings of their names; not the room that is kept free for their plugs."""
    out = []
    for s, own in solids.bought({"boards"}):
        if s["name"].startswith(names) and "room for" not in s["name"]:
            out += [(solids.moved(p, by), colour) for p in ([solids.own_board(s)] if "board" in s and "printed" not in s else own)]
    return out


def lights(section, by=(0, 0, 0)):
    return bought(*(f"light {i}, {section}" for i in range(1, 5)), by=by, colour=LAMP)


def fan(wall, by=(0, 0, 0)):
    """A fan on its seat, drawn a little simpler than it is; or where one would sit."""
    pose = np.eye(4)
    pose[:3, :3] = np.column_stack([wall.along, np.cross(wall.out, wall.along), wall.out])
    pose[:3, 3] = np.array(wall.point(0, 0, skin.WALL + skin.FAN[1])) + by
    size = skin.FAN[0]
    frame = solids.cut(solids.block((0, 0, 5.0), np.eye(3), (size, size, 10.0)), solids.cylinder((0, 0, -1.0), (0, 0, 11.0), size - 2))
    return [(solids.placed(s, pose), FAN) for s in (frame, solids.cylinder((0, 0, .5), (0, 0, 9.5), 12.0))]


def thread(at, into):
    at, into = np.array(at, float), np.array(into, float)
    return [(solids.cylinder(at + .3 * into, at - 1.2 * into, 8.0), THREAD)]


def screw(at, into, back):
    into = np.array(into, float)
    tip = np.array(at, float) - back * into
    return [(solids.cylinder(tip, tip + 10 * into, 3.0), BLACK), (solids.cylinder(tip, tip - 3 * into, 5.5), BLACK)]


def seen(items, turn, lean, far, at):
    """The picture, and where in it a place is."""
    mesh, geom = [], []
    for i, (solid, colour) in enumerate(items):
        v, f = np.unique(meshes.triangles(solid, .08, .25).reshape(-1, 3).round(4), axis=0, return_inverse=True)
        f = f.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        mesh.append(f'<mesh name="m{i}" inertia="shell" vertex="{" ".join(f"{x:.3f}" for x in v.ravel())}" face="{" ".join(map(str, f.ravel()))}"/>')
        geom.append(f'<geom type="mesh" mesh="m{i}" rgba="{colour}" contype="0" conaffinity="0"/>')
    model = mujoco.MjModel.from_xml_string(f"""<mujoco><statistic extent="100" center="0 0 0"/><visual><global offwidth="{WIDE}" offheight="{HIGH}" fovy="{SEES}"/><quality offsamples="8"/>
        <headlight ambient=".5 .5 .5" diffuse=".5 .5 .5" specular=".05 .05 .05"/><map znear=".001" zfar="100"/></visual>
        <asset><texture type="skybox" builtin="flat" rgb1="1 1 1" rgb2="1 1 1" width="8" height="8"/>{"".join(mesh)}</asset><worldbody>{"".join(geom)}</worldbody></mujoco>""")
    data, camera = mujoco.MjData(model), mujoco.MjvCamera()
    mujoco.mj_forward(model, data)
    camera.azimuth, camera.elevation, camera.distance, camera.lookat[:] = turn, lean, far, at
    with mujoco.Renderer(model, HIGH, WIDE) as r:
        r.update_scene(data, camera)
        picture, eyes = Image.fromarray(r.render()), r.scene.camera
        eye, ahead, up = (np.array(eyes[0].pos) + np.array(eyes[1].pos)) / 2, np.array(eyes[0].forward), np.array(eyes[0].up)

    def where(p):
        v = np.array(p, float) - eye
        k = HIGH / 2 / math.tan(math.radians(SEES / 2)) / (v @ ahead)
        return WIDE / 2 + k * (v @ np.cross(ahead, up)), HIGH / 2 - k * (v @ up)
    return picture, where


def write(file, items, camera, words, means, arrows=()):
    """The picture with its words on both sides, each on the side its thing is on unless it says 0, left, or 1, right; and what the colours mean below."""
    picture, where = seen(items, *camera)
    full = (np.array(picture) < 250).any(2)
    rows, cols = np.flatnonzero(full.any(1)), np.flatnonzero(full.any(0))
    top, end = max(0, rows[0] - 25), min(HIGH, rows[-1] + 25)
    page = Image.new("RGB", (WIDE + 2 * BESIDE, end - top + UNDER), "white")
    page.paste(picture.crop((0, top, WIDE, end)), (BESIDE, 0))
    draw, put = ImageDraw.Draw(page), lambda p: (where(p)[0] + BESIDE, where(p)[1] - top)
    for a, b in arrows:
        a, b = np.array(put(a)), np.array(put(b))
        u = (b - a) / np.linalg.norm(b - a)
        side = np.array([-u[1], u[0]])
        draw.line((*a, *b), fill="#c0392b", width=6)
        draw.polygon([tuple(b + 18 * u), tuple(b + 11 * side), tuple(b - 11 * side)], fill="#c0392b")
    left, right, sides = cols[0] + BESIDE, cols[-1] + BESIDE, ([], [])
    for text, p, *side in words:
        x, y = put(p)
        sides[side[0] if side else int(x > WIDE / 2 + BESIDE)].append((y, x, text))
    for k, ones in enumerate(sides):                        # none lies on another, and none below the picture
        ones.sort()
        sizes = [draw.multiline_textbbox((0, 0), text, font=FONT)[2:] for *_, text in ones]
        ys, low = [], 8
        for (y, *_), (_, high) in zip(ones, sizes):
            ys.append(max(low, y - high / 2 - 8))
            low = ys[-1] + high + 16
        low = end - top
        for i in reversed(range(len(ys))):
            ys[i] = low = min(ys[i], low - sizes[i][1] - 16)
        for (y, x, text), at, (wide, high) in zip(ones, ys, sizes):
            tx = min(right + 60, page.width - wide - 8) if k else max(8, left - wide - 60)
            draw.line((tx - 8 if k else tx + wide + 8, at + high / 2 + 2, x, y), fill="#444", width=2)
            draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#222")
            draw.multiline_text((tx, at), text, font=FONT, fill="black")
    cols = np.flatnonzero((np.array(page) < 250).any((0, 2)))
    left = max(0, cols[0] - 15)
    page = page.crop((left, 0, max(cols[-1] + 15, left + 1330), page.height))
    draw, x = ImageDraw.Draw(page), 20
    for colour, text in (MEANS[m] for m in means):
        draw.ellipse((x, end - top + 18, x + 22, end - top + 40), fill=colour, outline="#555")
        draw.text((x + 30, end - top + 14), text, font=FONT, fill="black")
        x += 48 + draw.textlength(text, font=FONT)
    out = REPO / "docs" / "pictures" / "skin" / f"{file}.png"
    page.save(out)
    print(f"{out.relative_to(REPO).as_posix()}: {page.width} x {page.height}")


def base():
    front, back, corner = np.array([150, 0, 0]), np.array([-125, 0, 0]), np.array([-165, -75, 0])
    items = made("base plate", "base post", "base top") + joint("J1") + bought("control board", "T board, base", "wires, past the control", "wires, power box's")
    items += piece("base, front", front) + lights("base", front) + fan(skin.base_wall(90, skin.G_FAN), front) + piece("base, back", back) + piece("base, corner", corner)
    for i, (at, way) in enumerate(skin.base_screws()):
        items += screw(np.array(at) + (front if i < 4 else corner if at[1] < 0 else back), way, 0 if i < 4 else 25)
    for angle, along, out in skin.G_FEET:
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        items += thread((out * c - along * s, out * s + along * c, 12.0), (0, 0, -1))
    write("base", items, (62, -33, 1040, (12, 0, 55)), [
        ("front piece: three sides\nand the top", (222, -55, 110)), ("back cover, over the\ncontrol board", (-202, 25, 100)), ("its corner, first off: it\nlaps over the cover's lip", (-238, -140, 105)),
        ("flat top, low enough for\nthe camera yoke's boom;\nthe four M8 heads show", (212, 30, 128.4)), ("four screws from\nbehind", (-200, 67, 119)), ("two light pieces a side,\nseated from inside", (165, 82, 42), 1),
        ("slots and a seat\nfor a fan", (150, 80, 68), 1), ("four feet on the\nbase plate's threads", (167, -97, 18)), ("control board and its plugs:\nthe back stays open", (-120, -10, 25), 0)],
        ("thread", "light", "place", "off"), [((238, 0, 60), (268, 0, 60)), ((-205, 30, 75), (-245, 30, 75)), ((-243, -140, 75), (-275, -127, 75))])


def shoulder():
    up, at = np.array([0, 0, 130]), skin.shoulder_lights()
    items = made("shoulder bracket", "camera yoke") + joint("J2") + bought("T board, shoulder", "T board carrier, shoulder") + piece("shoulder, body", up) + lights("shoulder", up) + fan(skin.shoulder_fan(), up)
    for x, z in skin.H_FEET:
        items += thread((x, skin.H_UPRIGHT, z), (0, -1, 0))
    write("shoulder", items, (62, -14, 960, (0, -10, 250)), [
        ("one arch", (0, -40, 378)), ("holes for the lights,\ntwo pieces a side", at[2].point(0, 15, 0) + up), ("slots, the air's way out", (-58, 8, 292)), ("fan on the shoulder's motor", (-25, -70, 295)),
        ("two threads at the top", (19, 20.5, 238)), ("one thread low down", (-48, 20.5, 172)), ("shoulder's T board", (20, -62, 150)), ("camera yoke", (-85, -120, 138))],
        ("thread", "light", "fan", "off"), [((88, -20, 225), (88, -20, 300))])
    write("shoulder-inside", piece("shoulder, body") + lights("shoulder") + fan(skin.shoulder_fan()), (-118, -22, 480, (0, -15, 192)), [
        ("four light pieces,\none screw and\na ledge each", at[3].point(0, 0, 6.8)), ("fan, beside the\nT board", (-25, -58, 165)), ("feet on the upright,\nthe key comes in\nfrom behind", (-49, 20.5, 172)),
        ("room for the head of\nthe stop's screw", (-46, 30, 236)), ("eyes for the\nlights' cables", skin.shoulder_ties()[-1].point(0, 0, 7))], ("light", "fan"))


def upper_arm():
    out, at, air = np.array([0, 205, 0]), skin.body_lights(), skin.main_wall(*skin.U_FAN)
    items = made("upper arm") + joint("J3") + bought("T board, elbow", "T board carrier, elbow", "elbow bridge")
    for name, by, colour in (("band, shoulder end", (-8, 60, 0), WHITE), ("band, elbow end", (8, 60, 0), WHITE), ("frame, shoulder end", (-8, 115, 0), DARK), ("frame, elbow end", (8, 115, 0), DARK),
                             ("cap", out, WHITE), ("body", out, WHITE), ("drum", out, WHITE)):
        items += piece(f"upper arm, {name}", by, colour)
    items += lights("upper arm", out) + fan(air, out)
    for i, row in skin.FRAME_ROWS:
        items += thread((skin.dims.UPPER_ROW + i * skin.dims.UPPER_ROW_STEP, 77, skin.Z + row * skin.dims.UPPER_ROW_OFF), (0, -1, 0))
    write("upper-arm", items, (-128, -24, 1330, (150, 150, 185)), [
        ("cap", (0, 333, 215)), ("body, over wires\nand boards", (186, 305, 226)), ("drum", (300, 351, 200)), ("band, in two for\nthe printer's bed", (60, 137, 221)), ("frame, in two, its joint\nbeside the band's", (230, 190, 222)),
        ("bar, with the threads\nit has", (120, 77, 191)), ("holes for the lights", at[3].point(0, -15, 0) + out), ("slots before the fan", (221, 341.5, 188))], ("thread", "light", "fan", "off"), [((190, 235, 240), (190, 300, 240))])
    write("upper-arm-inside", piece("upper arm, body") + lights("upper arm") + fan(air), (72, 14, 560, (155, 115, 191)), [
        ("four light pieces,\none screw each", at[3].point(0, 0, 6)), ("fan, over the\nelbow's T board", air.point(0, 0, 8)), ("eyes for the\nlights' cables", skin.body_ties()[2].point(0, 0, 4)),
        ("slots, the air's\nway out", (84, 110, skin.Z - skin.half(84) + 1))], ("light", "fan"))


def forearm():
    out, at, air = np.array([0, -150, 0]), skin.fore_lights(), skin.fore_fan()
    items = made("forearm") + joint("J4") + bought("forearm board", "converter", "plug beside")
    items += piece("forearm, back", out) + lights("forearm", out) + fan(air, out) + piece("forearm, rim, upper", (-110, 0, 0)) + piece("forearm, rim, lower", (-110, 0, 0))
    items += piece("forearm, frame, upper", (0, 0, 80), DARK) + piece("forearm, frame, lower", (0, 0, -80), DARK) + piece("forearm, front", (0, 95, 0))
    for x, z in skin.F_FEET[1]:
        items += thread((x, 12.5, skin.Z + z), (0, 1, 0))
    write("forearm", items, (52, -20, 1330, (350, -15, 190)), [
        ("deep shell", (330, -201, 190)), ("rim round the elbow,\nin two halves", (150, 20, 215)), ("frame's upper half", (380, 22, 318)), ("frame's lower half", (333, 30, 66), 0), ("front", (430, 139, 215)),
        ("forearm's board", (300, -22, 205)), ("slots before the fan", (352, -201, 192)), ("holes for the lights", at[2].point(15, 0, 0) + out)],
        ("thread", "light", "fan", "off"), [((455, -60, 232), (455, -115, 232)), ((236, 15, 191), (222, 15, 191))])
    write("forearm-inside", piece("forearm, back") + lights("forearm") + fan(air), (-104, 38, 640, (365, -20, 191)), [
        ("four light pieces,\none screw and\na ledge each", at[0].point(0, 0, 6)), ("fan, over the\nforearm's board", air.point(0, 0, 12)), ("eyes for the\nlights' cables", skin.fore_ties()[1].point(0, 0, 6)),
        ("posts for its\nfour screws", (406.4, 10, 168)), ("slots, the air's\nway out", (288, -20, 144))], ("light", "fan"))


def wrist():
    out = np.array([0, -88, 0])
    items = made("wrist bracket") + joint("J5") + joint("J6") + piece("wrist 1, body", out) + fan(skin.wrist_fan(), out) + piece("wrist 1, seam", (0, -128, 0), DARK) + piece("wrist 1, cap", (0, -160, 0))
    items += piece("wrist 2, shell", (0, 100, 0))
    for x, z in skin.W_FEET:
        items += thread((x, skin.W_FACE, skin.Z + z), (0, -1, 0))
    for x, z, _ in skin.V_FEET:
        items += thread((x, skin.V_FACE, skin.Z + z), (0, 1, 0))
    write("wrist", items, (28, -22, 1080, (545, -45, 190)), [
        ("shell of the second half", (560, 130, 225)), ("two threads for the shell", (546, -38, 219)), ("two threads for the body,\nreached with the cap off", (518, -64, 220)), ("body", (560, -175, 229)),
        ("place for a fan", (494, -188, 205)), ("dark ring", (560, -260, 227)), ("cap", (560, -302, 222))], ("thread", "place", "off"), [((600, -60, 150), (600, -120, 150)), ((600, 40, 150), (600, 100, 150))])
    write("wrist-inside", piece("wrist 1, body") + fan(skin.wrist_fan()), (-60, 25, 420, (545, -92, 191)), [
        ("two feet on the metal,\nthe key goes in past the motor", (520, -64, 224)), ("corners for the\ncap's four screws", (571, -124, 212)), ("place for a fan", (503, -94, 197)), ("slots, the air's way out", (593, -84, 183))], ("place",))


SECTIONS = {"base": base, "shoulder": shoulder, "upper-arm": upper_arm, "forearm": forearm, "wrist": wrist}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name in sys.argv[1:] or SECTIONS:
        SECTIONS[name]()
