"""Pictures of the drawn metal for the pages in docs/, with a few words in them. All from the STEP files, so that they follow the parts.

Run:  python CAD/part_pictures.py [round-posts] [camera-yoke] [lock-switch] [tool-mount] [tool-holder] [touch-probe] [gripper] [hot-tool]          writes docs/pictures/<name>.png
"""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / p) for p in ("CAD", "arm", "sim", "sim/apps", "CAD/probe", "CAD/gripper", "CAD/trials")]

import dims as D  # noqa: E402
import fit  # noqa: E402
import meshes  # noqa: E402
import mounts  # noqa: E402
import probes  # noqa: E402
import room  # noqa: E402
import solids  # noqa: E402
import tool_change  # noqa: E402
import tool_mount  # noqa: E402

METAL, POST, SCREW, TOOL, RED, STEEL = ".72 .74 .78 1", ".93 .78 .5 1", ".2 .21 .24 1", ".45 .62 .85 1", ".85 .2 .14 1", ".5 .52 .57 1"
WIDE, HIGH, ABOVE, SEES = 860, 700, 90, 30.0        # one half of the picture, the room for its words, the camera's angle
BIG, SMALL = (ImageFont.truetype("arial.ttf", s) for s in (28, 22))


def seen(items, turn, lean, far, at):
    """These solids, [(solid, colour)], from there: the picture, and where in it a place is."""
    mesh, geom = [], []
    for i, (solid, colour) in enumerate(items):
        corners = meshes.triangles(solid, .05, .15).reshape(-1, 3)
        if not len(corners):                                # a cut took all of it
            continue
        v, f = np.unique(corners.round(4), axis=0, return_inverse=True)
        f = f.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        mesh.append(f'<mesh name="m{i}" inertia="shell" vertex="{" ".join(f"{x:.3f}" for x in v.ravel())}" face="{" ".join(map(str, f.ravel()))}"/>')
        geom.append(f'<geom type="mesh" mesh="m{i}" rgba="{colour}" contype="0" conaffinity="0"/>')
    model = mujoco.MjModel.from_xml_string(f"""<mujoco><statistic extent="400"/><visual><global offwidth="{WIDE}" offheight="{HIGH}" fovy="{SEES}"/><quality offsamples="8"/>
        <headlight ambient=".5 .5 .5" diffuse=".5 .5 .5" specular=".05 .05 .05"/></visual>
        <asset><texture type="skybox" builtin="flat" rgb1="1 1 1" rgb2="1 1 1" width="8" height="8"/>{"".join(mesh)}</asset><worldbody>{"".join(geom)}</worldbody></mujoco>""")
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    return look(model, data, turn, lean, far, at)


def look(model, data, turn, lean, far, at):
    """A model as it stands, from there: the picture, and where in it a place is, in the model's own unit."""
    camera, sees = mujoco.MjvCamera(), float(model.vis.global_.fovy)
    camera.azimuth, camera.elevation, camera.distance, camera.lookat[:] = turn, lean, far, at
    with mujoco.Renderer(model, HIGH, WIDE) as r:
        r.update_scene(data, camera)
        picture, eyes = Image.fromarray(r.render()), r.scene.camera
        eye, ahead, up = (np.array(eyes[0].pos) + np.array(eyes[1].pos)) / 2, np.array(eyes[0].forward), np.array(eyes[0].up)

    def where(p):
        v = np.array(p, float) - eye
        k = HIGH / 2 / math.tan(math.radians(sees / 2)) / (v @ ahead)
        return WIDE / 2 + k * (v @ np.cross(ahead, up)), HIGH / 2 - k * (v @ up)
    return picture, where


def ends(solid):
    """The lowest and the highest corner of the box round a solid."""
    v = meshes.triangles(solid, .3, .5).reshape(-1, 3)
    return v.min(0), v.max(0)


def base():
    """The top plate upside down on the bench, as its posts are put in, one of them still above its groove."""
    over = np.diag([1.0, -1.0, -1.0, 1.0])
    made = {n: solids.placed(s, over) for n, s in solids.parts().items() if n == "base top" or n.startswith("base post")}
    up = max((n for n in made if n != "base top"), key=lambda n: sum(ends(made[n])) @ [1, 0, 0] - sum(ends(made[n])) @ [0, 1, 0])
    made[up] = solids.moved(made[up], (0, 0, 34))
    (low, high), face = ends(made[up]), ends(made["base top"])[1][2]
    x, y = (low + high)[:2] / 2
    out = np.array([x, y, 0]) / math.hypot(x, y)            # away from the plate's middle: one of the post's flats looks there
    picture, where = seen([(s, METAL if n == "base top" else POST) for n, s in made.items()], math.degrees(math.atan2(-y, -x)) + 24, -20, 520, (0, 0, face + 45))
    return picture, [((40, 620), "the groove across the corner holds\nthe post's flat end: no tool, no third hand", where((x, y, face - D.POST_GROOVE[1]))),
                     ((40, 30), f"two flats, {D.POST_FLATS[0]:.0f} mm across", where(np.array([x, y, low[2] + 9]) + out * D.POST_FLATS[0] / 2))], (where(np.array([x, y, low[2] - 1]) + out * 9), where(np.array([x, y, face + 1]) + out * 9))


def holder():
    """A tool's holder with the spanner on one post's flats, the key from above."""
    made = {n: s for n, s in room.holders() if n.startswith("holder of the hotend, ")}
    at = ends(solids.pieces(made["holder of the hotend, screw 2"])[0])
    (x, y, top), post = (at[0] + at[1]) / 2, next(s for n, s in made.items() if "post" in n and fit.round_about(s, np.array([*(at[0] + at[1])[:2] / 2, at[0][2]]), np.array([0, 0, -1.0])))
    across, out, low, high = next(f for f in fit.flats(post, np.array([x, y, ends(post)[1][2]]), np.array([0, 0, -1.0])) if abs(f[0] - D.HOLDER_POST_FLATS[0]) < .1)
    z = ends(post)[1][2] - (low + high) / 2
    along = np.cross(out, (0, 0, 1.0))
    middle, axes, thick = np.array([x, y, z]), np.column_stack([along, out, (0, 0, 1.0)]), 6.0
    spanner = solids.cylinder(middle - (0, 0, thick / 2), middle + (0, 0, thick / 2), 40.0)
    spanner = solids.cut(spanner, solids.block(middle - 14 * along, axes, (46.0, across, 20.0)))        # its mouth, open away from the handle
    handle = solids.block(middle + 78 * along, axes, (124.0, 15.0, thick - 1))
    items = [(s, POST if "post" in n else SCREW if "screw" in n else METAL) for n, s in made.items()] + [(spanner, TOOL), (handle, TOOL)]
    turn = math.degrees(math.atan2(out[1], out[0]))
    picture, where = seen(items, turn + 180 - 35, -16, 425, middle + 22 * along - (0, 0, 32))
    return picture, [((40, 30), f"two flats near the upper end,\n{across:.0f} mm across", where(middle + (0, 0, (high - low) / 2 - 2) + out * across / 2)),
                     ((40, 370), "a spanner holds the post\nwhile its screw turns", where(middle + 90 * along))], None


def yoke(lifted):
    """The camera yoke behind the shoulder bracket, as it stands or as it is set down."""
    parts, up = solids.parts(), 45.0 if lifted else 0.0
    drawn = {s["name"]: p for s, p in solids.bought(("boards",))}
    items = [(parts["shoulder bracket"], METAL)] + ([] if lifted else [(p, SCREW) for p in solids.joint_shapes(solids.joints()["J2"]).get("body", [])])
    back = (0, -14.0, up) if lifted else (0, 0, 0)
    items += [(solids.moved(parts["camera yoke"], back), TOOL)] + [(solids.moved(p, back), POST) for n, ps in drawn.items() if n.startswith("camera yoke, post") for p in ps]
    items += [(p, SCREW) for n, ps in drawn.items() if not lifted and n.startswith("shoulder camera") and "wires" not in n and "other way" not in n for p in ps]
    places = [p for m in mounts.MOUNTS if "camera yoke" in m[1] for p in m[6]]
    rear, side = sorted((p for p in places if p[1] < 0), key=lambda p: p[0]), next(p for p in places if p[1] > 0)
    for p in places:
        head = np.array([p[0], p[1] - D.YOKE_ROOT if p[1] < 0 else p[1] - D.YOKE_TONGUE[0], p[2]])
        items += [(solids.cylinder(head - (0, .8, 0), head, 9.0), SCREW), (solids.cylinder(head - (0, 3.8, 0), head - (0, .8, 0), 5.5), RED), (solids.cylinder(head, p, 3.0), RED)]
    if lifted:
        picture, where = seen(items, 38, -34, 720, (-50, 0, 170))
        a = np.array([-85.0, -60.0, 130.0])
        return picture, [((30, 600), "set down over the three screws from behind,\nthen pushed against the bracket", where(a + back)), ((560, 30), "an ear on the upright\nfor the third screw", where(np.array(side) + (0, 4, 0)))], (where(a + (73, -14, up - 2)), where(a + (73, -14, 14)))
    picture, where = seen(items, 48, -20, 900, (-50, 0, 205))
    return picture, [((30, 30), "each camera on a post of the touch\nprobe's kind, with a printed head", where((-85, 202, 240))), ((30, 610), "one flat plate, milled from below:\n16 thick, 440 g", where((-85, -120, 138))),
                     ((560, 610), "two M3 into the bracket's edge", where((rear[-1][0], rear[-1][1] - D.YOKE_ROOT - 3, rear[-1][2])))], None


def switch(front):
    """The switch that feels the lock ring: on its bridge in the flange, and as it is set."""
    parts, out = solids.parts(), np.array(mounts.on_flange(1, D.SWITCH_AT, 0.0)) - mounts.on_flange(0, 0, 0.0)
    here = lambda r, angle, high: np.array(mounts.on_flange(r, angle, high))
    items = [(parts["tool flange"], METAL), (parts["lock ring"], POST), (parts["switch bridge"], TOOL)]
    items += [(p, SCREW) for s, ps in solids.bought() if s["name"].startswith("lock switch") for p in ps]
    side = here(1, D.SWITCH_AT + 90, 0.0) - here(0, 0, 0.0)
    top = here(0, 0, D.BRIDGE_AT + D.BRIDGE)
    items += [(solids.cylinder(top + a * out + b * side, top + a * out + b * side + (1.9, 0, 0), 3.8), RED) for a, b in D.SWITCH_HOLES]
    m3 = here(*D.BRIDGE_SCREW, D.BRIDGE_AT + D.BRIDGE)
    items += [(solids.cylinder(m3, m3 + (3.0, 0, 0), 5.5), RED)]
    if front:
        picture, where = seen(items, 180 + 28, -24, 190, here(12, -2, 12.0))
        return picture, [((30, 30), "the switch hangs under its bridge\nby two M2 x 6", where(top + D.SWITCH_HOLES[1][0] * out + D.SWITCH_HOLES[1][1] * side + (2, 0, 0))),
                         ((30, 610), "one M3 in a slot: loosened,\nthe bridge slides out and in", where(m3 + (3, 0, 0))), ((520, 30), "the ring's bore presses the lever\nonly when the ring is shut", where(here(D.RING_BORE / 2 - 1.5, 1.0, D.SWITCH_FLOOR + 5)))], None
    turned = tool_mount.set_at()
    items[1] = (solids.placed(parts["lock ring"], spun(here(0, 0, 0.0), turned)), POST)
    lever, rest = (here(r - w / 2, a, 5.0) for (r, w), a in ((D.RING_LEVER, D.RING_LEVERS[0] - turned), (D.REST, D.RESTS[0])))
    lever, rest = np.array(lever), np.array(rest)
    middle, across = (lever + rest) / 2, (rest - lever) / np.linalg.norm(rest - lever)
    axes = np.column_stack([np.cross(across, (1, 0, 0)), across, (1, 0, 0)])
    key = solids.block(middle + (14, 0, 0), axes, (9.2, 8.0, 44.0))
    items += [(key, TOOL)]
    picture, where = seen(items, 180 + 24, -20, 270, here(6, -20, 14.0))
    return picture, [((30, 30), f"an 8 mm hex key between a lever end\nof the ring and the rest beside it:\nthe ring stands {tool_mount.set_at():.1f} degrees before locked", where(middle + (24, 0, 0))),
                     ((30, 600), "now the bridge is pushed outwards\nuntil the meter beeps, and tightened", where(m3 + (3, 0, 0)))], None


def mount(half):
    """The tool mount: the arm's half, every tool's half, and the two locked, cut through a shoulder screw."""
    here = lambda r, angle, high: np.array(mounts.on_flange(r, angle, high))
    parts, bought = solids.parts(), [(s["name"], p) for s, ps in solids.bought({"tool plate"}) for p in ps]
    named = lambda colour, *starts: [(p, colour) for n, p in bought if n.startswith(starts)]
    face, back = D.FLANGE, D.FLANGE + D.MOUNT_GAP
    arm = [(parts["tool flange"], METAL), (parts["lock ring"], POST), (parts["switch bridge"], STEEL), *named(STEEL, "tool mount, seat pin", "tool mount, washer"),
           *named(RED, "tool mount, disc"), *named(SCREW, "contact block", "lock switch")]
    balls = [solids.BRepPrimAPI_MakeSphere(solids.pnt(here(D.MOUNT_AT, a, tool_mount.BALL_UP)), D.BALL / 2).Shape() for a in D.MOUNT_SEATS]
    tool = [(solids.tool_parts()["tool plate"], TOOL), *named(STEEL, "tool plate, shoulder screw"), *((b, STEEL) for b in balls)]
    if half == "arm":
        picture, where = seen(arm, 215, -25, 280, here(0, 0, face))
        rest, lever = D.RESTS[1], D.RING_LEVERS[1]
        return picture, [((30, 10), "the wrist camera's place", where(here(D.CAMERA_EAR[1] - 3, D.CAMERA_EAR[0], face - 1))), ((500, 10), "three seats, two hard rollers each", where(here(33, 333, face))),
                         ((30, 560), "contacts: 24 V, CAN, tool present", where(here(5, 180, face))), ((600, 600), "ways in for the screws", where(here(34, 293, face - 4))),
                         ((30, 650), "lock ring, two lever ends", where(here(D.RING_LEVER[0] - 3, lever, face - 7))), ((380, 650), "a rest, to squeeze a lever against", where(here(D.REST[0] - 3, rest, face)))], None
    if half == "tool":
        picture, where = seen(tool, 35, -22, 280, here(0, 0, back))
        return picture, [((30, 10), "three balls place it", where(here(34, 333, tool_mount.BALL_UP - 3))), ((330, 10), "two plain lobes: with them it lies in its holder", where(here(35, D.TOOL_RESTS[0], back))),
                         ((560, 70), "three shoulder screws hold it", where(here(34, D.MOUNT_STUDS[0], back - 13))), ((30, 550), "the tool's wires leave here", where(here(32, D.TOOL_WIRES[0], back))),
                         ((30, 650), "ledge for the board with the pads", where(here(18, 205, back + 1))), ((560, 620), "four M6 for a bought tool", where(here(25, 135, back)))], None
    middle, angle = here(0, 0, face), D.MOUNT_STUDS[0]
    out = here(1, angle, face) - middle
    turned = np.eye(4)                                      # so that the cut's plane stands upright and the screw is at the top
    turned[:3, :3] = np.array([(1.0, 0, 0), np.cross(out, (1.0, 0, 0)), out])
    away = solids.block(middle - (0, 150, 0), np.eye(3), (300.0, 300.0, 300.0))
    turned[:3, 3] = middle - turned[:3, :3] @ middle
    j6 = [(p, SCREW) for ps in solids.joint_shapes(solids.joints()["J6"]).values() for p in ps]
    picture, where = seen([(solids.cut(solids.placed(p, turned), away), c) for p, c in arm + tool + j6], 90, 0, 250, middle - (4, 0, 0))
    there = lambda x, r: middle + (x, 0, r)
    spring = turned[:3, :3] @ here(34, 237.5, D.FLANGE_WALL - tool_mount.LOCKED / 2) + turned[:3, 3]
    return picture, [((30, 10), "the ring pulls at the screw's head", where(there(-12, 38))), ((520, 10), "flange", where(there(-3, 40.5))), ((670, 90), "tool plate", where(there(4, 36))),
                     ((670, 380), "contacts", where(there(-4, 0))), ((30, 550), "J6", where(there(-24, -20))), ((180, 610), "lock ring", where(there(tool_mount.BACK + D.RING / 2 - face, -38))),
                     ((560, 640), "disc springs", where(spring))], None


def holding(used):
    """A tool's holder, and the arm as it lets the hotend go in it."""
    stands = tool_change.holder_at("hotend")
    there = lambda *p: stands[:3, :3] @ np.array(p, float) + stands[:3, 3]
    turn = math.degrees(math.atan2(stands[1, 0], stands[0, 0]))
    if not used:
        items = [(s, SCREW if ", screw" in n else POST if "post" in n else METAL) for n, s in room.holders() if n.startswith("holder of the hotend, ")]
        picture, where = seen(items, turn - 125, -32, 520, there(3.5, -30, 88))
        (o, s, _), (x, y) = D.HOLDER_STUDS, D.HOLDER_POSTS[0]
        return picture, [((30, 10), "four studs hold the lock ring's lever ends", where(there(o + 4, -s - 4, D.HOLDER_FACE + D.HOLDER_STUD_TOP))),
                         ((500, 10), "the tool plate lies in this recess", where(there(-39.5, -6, D.HOLDER_FACE - D.TOOL_PLATE + 1.5))), ((600, 480), "two posts, turned", where(there(x, y + 10, 70))),
                         ((300, 660), "foot, two bolts through the bench", where(there(10, -107, 6)))], None
    model, data = tool_change.scene()
    for g in range(model.ngeom):
        if ", piece" in model.geom(g).name:
            model.geom_rgba[g][3] = 0
    model.vis.global_.offwidth, model.vis.global_.offheight, model.vis.quality.offsamples = WIDE, HIGH, 8
    way = tool_change.let_go(tool_change.TOOLS.index("hotend"))
    turning = [i for i, k in enumerate(way.kinds) if k == "let go"]
    i = turning[len(turning) // 2]
    tool_change.place(model, data, way.rows[i], way.tools[i], way.rings[i])
    mujoco.mj_forward(model, data)
    return look(model, data, turn - 60, -18, .47, there(0, -10, 172) / 1000)[0], [], None


def spun(middle, degrees):
    """A turn about J6's axis towards smaller angles, as the ring opens."""
    a, t = math.radians(degrees), np.eye(4)
    far, near = np.array(mounts.on_flange(1, -degrees, 0.0)) - middle, np.array(mounts.on_flange(1, 0, 0.0)) - middle
    way = np.sign(np.cross(near, far)[0])
    t[1:3, 1:3] = [[math.cos(a), -way * math.sin(a)], [way * math.sin(a), math.cos(a)]]
    t[:3, 3] = middle - t[:3, :3] @ middle
    return t


HANGS = np.diag([1.0, -1.0, -1.0, 1.0])         # a tool's own frame, as the arm holds it: the tool face up


def probe_on(name, aside=0.0, wires=False):
    """One touch probe of CAD/probe/probes.toml on its foot, from sizes alone: solids with their colours, hanging."""
    import outside  # noqa: F401  (it stands in for Fusion, so it comes first)
    import probe_fusion
    r, out = probes.table()[name], [(probe_fusion.foot(probes.table()[name]).shape(), TOOL)]
    for s in probes.shapes(name):
        n = s["name"].removeprefix("touch probe, ")
        colour = METAL if n.startswith(("foot", "nut")) else RED if n == "tip" else POST if "plug" in n or "cable tie" in n else SCREW
        if "wire" in s and wires:
            out += [(solids.cylinder(a, b, s["thick"]), SCREW) for a, b in zip(np.array(s["wire"]), np.array(s["wire"])[1:])] + [(solids.cylinder(p - (0, 0, .01), p, s["thick"]), SCREW) for p in np.array(s["wire"])]
        elif "cylinder" in s:
            a, b, d = s["cylinder"]
            out.append((solids.cylinder(np.array(a), np.array(b), d), colour))
        elif "box" in s and (wires or n.startswith("foot, its")) and n not in ("foot, base", "foot, core"):
            a, b = np.array(s["box"])
            out.append((solids.block((a + b) / 2, np.eye(3), b - a), colour))
    return [(solids.moved(solids.placed(s, HANGS), (aside, 0, 0)), c) for s, c in out], probes.follows(r)


def probe():
    """The probe that is drawn on the arm, on its tool plate."""
    items, f = probe_on(probes.fitted(), wires=True)
    face = np.eye(4)            # the tool plate is drawn in the arm's frame: back to the tool's own
    face[:3, :3], face[:3, 3] = [[0, 0, 1], [0, -1, 0], [1, 0, 0]], [-191.0, 0, -643.2]
    items.append((solids.placed(solids.placed(solids.tool_parts()["tool plate"], face), HANGS), METAL))
    picture, where = seen(items, -62, -16, 330, (0, 0, -48))
    x, y = D.TOOL_FRONT
    return picture, [((30, 30), "screwed on from the front,\nfour M3 x 20", where((-x, y, -D.TOOL_PLATE - probes.BASE[1] - 1.5))), ((30, 600), "the probe's cable ends in a small plug,\ntied to the foot", where((12, f["half"] + 9, -probes.PLUG_AT))),
                     ((560, 600), f"the tip, {f['tip']:.0f} from the tool face,\non J6's axis", where((0, 0, -f["tip"])))], None


def feet():
    """The same foot for every probe of the table."""
    names, items, tips = list(probes.table()), [], []
    for i, n in enumerate(names):
        made, f = probe_on(n, aside=(i - (len(names) - 1) / 2) * 62)
        items += made
        tips.append(((i - (len(names) - 1) / 2) * 62, -f["end"] + 12))
    picture, where = seen(items, 90, -14, 400, (0, 0, -52))
    return picture, [((90 + 260 * i, 600), n, where((x, 0, z))) for i, (n, (x, z)) in enumerate(zip(names, tips))], None


def pipes(shapes, colour):
    """The wires among these outlines, as they are entered: round pieces from point to point."""
    out = []
    for s in shapes:
        p = np.array(s["wire"], float)
        out += [(solids.cylinder(a, b, s["thick"]), colour) for a, b in zip(p, p[1:])] + [(solids.cylinder(a - (0, 0, .01), a, s["thick"]), colour) for a in p[1:-1]]
    return out


def gripper(view):
    """The gripper as it is drawn, with its two boards, hanging from the arm."""
    import try_gripper                       # first: with it the drawing scripts run without Fusion
    import gripper_fusion as g
    apart = {"converter": 23.5, "board": 76.0, "below": 86.0}[view]
    paint = {"tool plate": METAL, "pad": METAL, "motor": SCREW, "body": "0.93 0.93 0.95 1", "pinion": POST, "rail": STEEL, "carriage": STEEL, "jaw": TOOL, "rubber": ".08 .08 .08 1", "spring": RED, "board": ".12 .55 .3 1", "supply": ".12 .55 .3 1"}
    items = [(s, SCREW if "screw" in n else next(c for k, c in paint.items() if n.startswith(k))) for n, s in try_gripper.pieces(apart / 2).items()]
    items += pipes([s for s in tomllib.loads((ROOT / "arm" / "bought.toml").read_text(encoding="utf-8"))["shape"] if s["name"].startswith("gripper, wires")], POST)
    items = [(solids.placed(s, HANGS), c) for s, c in items]
    turn, lean, far = {"converter": (62, -14, 430), "board": (-120, -12, 430), "below": (-120, 38, 430)}[view]
    picture, where = seen(items, turn, lean, far, (0, 0, -66))
    at = lambda x, y, z: where((x, -y, -z))
    low, high = ends(try_gripper.moved(g.spring(apart / 2).shape(), 0.0, view != "below"))
    rubber = sum(ends(try_gripper.moved(g.rubber().shape(), apart / 2, False))) / 2
    return picture, {"converter": [((560, 30), "a converter makes the motor's\n24 V from the mount's 48", at(0, 47.6, 32)), ((30, 30), "48 V in, 24 V back\nto the motor's plug", at(-46, 35, 26))],
                     "board": [((560, 30), "its board, with\nthe motion sensor", at(12, -44, 32)), ((560, 610), "rubber on\nboth fingers", at(*rubber))],
                     "below": [((30, 30), "two springs close the jaws\nwhen the power goes", at(*(low + high) / 2))]}[view], None


def hot_tool(head):
    """The hot tool with one of its two printheads, nozzle down: our prints from their STEP files, what is bought as outlines."""
    import bought
    fitted = {"boards", "hotend"} | ({head} if head in bought.OPTIONS else set())
    o, r = bought.all_frames()["nozzle"]
    here = np.eye(4)
    here[:3, :3], here[:3, 3] = np.diag([1.0, -1.0, -1.0]) @ r.T, -np.diag([1.0, -1.0, -1.0]) @ r.T @ o       # the nozzle's own frame, upside down: its tip at 0, the tool above it
    items, prints = [], {"Orbiter plate": "Orbiter-plate", "Orbiter duct": "Orbiter-duct", "hotend wedge": "hotend-wedge", "Rapido block": "Rapido-block"}
    done = set()
    for s, pieces in solids.bought(fitted):
        n = s["name"]
        if s["on"] != "J6" or not n.startswith(("hotend", "nozzle", "extruder", "filament path")):
            continue
        if (what := s.get("printed")) in prints:
            if what not in done:
                done.add(what)
                _, at, axes = s["board"]
                items.append((solids.placed(solids.step(ROOT / "CAD" / "carriers" / f"{prints[what]}.step"), np.column_stack([axes, at])), POST if what == "Rapido block" else TOOL))
            continue
        if "room for" in n:
            continue
        colour = ("0.93 0.93 0.95 1" if "filament path" in n else RED if "wires" not in n and ("nozzle" in n or "heater" in n) else ".12 .55 .3 1" if "power board" in n else METAL if "heatsink" in n and "fan" not in n and "wires" not in n
                  else POST if "wires" in n else SCREW)
        items += [(p, colour) for p in pieces]
    items.append((solids.tool_parts()["tool plate"], METAL))
    picture, where = seen([(solids.placed(s, here), c) for s, c in items], -32, -10, 380, (14, -8, 46))
    up = lambda x, y, z: where((x, -y, -z))
    words = [((30, 30), "the tube and the tool's 24 V\ncome in here, tied to the plate", up(0, 0, -92))]
    words += [((40, 600), "a printed block carries\nthe Rapido on the same plate", up(-15, 10, -50))] if head == "Rapido" else [((40, 600), "extruder and hotend\nin one piece", up(-14, 6, -45))]
    return picture, words, None


PICTURES = {"round-posts": (("The base's four: the top plate lies upside down", base), ("A tool holder's two, and the touch probe's", holder)),
            "camera-yoke": (("The yoke with the shoulder's two cameras, from behind", lambda: yoke(False)), ("How it goes on", lambda: yoke(True))),
            "lock-switch": (("The switch under the lock ring, on its bridge", lambda: switch(True)), ("How it is set", lambda: switch(False))),
            "tool-mount": (("The arm's half: tool flange and lock ring", lambda: mount("arm")), ("Every tool's half: the tool plate", lambda: mount("tool")), ("On and locked, cut through a screw", lambda: mount("cut"))),
            "tool-holder": (("A tool's holder", lambda: holding(False)), ("Letting the hotend go: J6 turns, the ring stands still", lambda: holding(True))),
            "touch-probe": (("The touch probe on its tool plate", probe), ("One foot for any probe: a shank, a neck, a thread", feet)),
            "gripper": (("The gripper, closed on a handle of 23.5 mm", lambda: gripper("converter")), ("Open by 76 mm, from the other side", lambda: gripper("board")), ("From below", lambda: gripper("below"))),
            "hot-tool": (("The hot tool with the Orbiter", lambda: hot_tool("Orbiter")), ("The same with the Rapido", lambda: hot_tool("Rapido")))}


def main() -> int:
    for name in sys.argv[1:] or PICTURES:
        whole = Image.new("RGB", (len(PICTURES[name]) * WIDE, HIGH + ABOVE), "white")
        draw = ImageDraw.Draw(whole)
        for i, (title, half) in enumerate(PICTURES[name]):
            picture, words, way = half()
            whole.paste(picture, (i * WIDE, ABOVE))
            draw.text((i * WIDE + 20, 20), title, font=BIG, fill="black")
            for (x, y), text, (tx, ty) in words:
                x, y, tx, ty = x + i * WIDE, y + ABOVE, tx + i * WIDE, ty + ABOVE
                left, top, right, bottom = draw.multiline_textbbox((x, y), text, font=SMALL)
                start = min(max(tx, left), right), (bottom + 6 if ty > bottom else top - 6)
                draw.line((*start, tx, ty), fill="#222", width=2)
                draw.ellipse((tx - 5, ty - 5, tx + 5, ty + 5), fill="#222")
                draw.multiline_text((x, y), text, font=SMALL, fill="black")
            if way:                                         # which way a lifted part goes down
                (x, y), (tx, ty) = ((x + i * WIDE, y + ABOVE) for x, y in way)
                draw.line((x, y, tx, ty - 12), fill="#c0392b", width=5)
                draw.polygon([(tx, ty), (tx - 11, ty - 18), (tx + 11, ty - 18)], fill="#c0392b")
        file = ROOT / "docs" / "pictures" / f"{name}.png"
        whole.save(file)
        print(f"{file.relative_to(ROOT)}: {whole.size[0]} x {whole.size[1]}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
