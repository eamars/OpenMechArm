"""Cameras on the arm's base: what each candidate set sees, and what its mount costs the arm (docs/015).

    python docs/015/camera_study.py score  <path.npz> <scene folder> [set+set ...]   the table
    python docs/015/camera_study.py figure <path.npz> <scene folder> <out.png>       the picture of three sets
    python docs/015/camera_study.py film   <path.npz> <scene folder> <out.webp>      the whole print as three of the cameras see it

<path.npz> is what sim/apps/benchy.py saved for the boat; <scene folder> is what sim/apps/film/scene.py wrote (the boat's bands).
Places are in mm in the bench's frame (origin under J1, x forward, z up); those on "link1" turn with the base joint and are given
in the zero pose. Every camera looks at LOOK unless its place names another point, and has the lens of HFOV. The arm's true shapes are meshed once into a folder
"mesh" beside the scene folder.

A target counts as seen when it is inside the picture and nothing of the arm, the tool or the boat lies on the line to it.
"Thing held" is a point 150 mm beyond the tool face with the gripper pointing down, at 268 places over the bench in front, and at the same places a quarter turn to either side;
"gripper" is 60 mm beyond the tool face; "nozzle" is the tip at every 40th point of the boat's path. "Poses lost" are random
poses with the tool in front of the arm, touching nothing else, in which the arm meets a camera or its mount.
"""
import re
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PATH = SCENE = MESH = None          # set from the command line
sys.path[:0] = [str(REPO / p) for p in ("CAD/bought", "CAD", "arm", "sim", "sim/apps", "sim/apps/film")]

import cameras as arm_cameras  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402
import scene as film_scene  # noqa: E402
import solids  # noqa: E402
import write_steps as ws  # noqa: E402

W, H, HFOV = 1280, 800, 90.0
FOVY = float(np.degrees(2 * np.arctan(np.tan(np.radians(HFOV / 2)) * H / W)))
LOOK = np.array([330.0, 0.0, 110.0])        # the middle of the work: over the plate, a hand's height up
TOOL_OUT = 150.0                            # a held thing's middle, beyond the tool face
COLOURS = film_scene.COLOURS + ws.COLOURS

# name: (what it rides on, the cameras' places). "link1" turns with the base joint; its places are in the zero pose
def both(x, y, z):
    return [(x, -y, z), (x, y, z)]


PLACES = {
    "A. on the shoulder, one each side": ("link1", [(-60, -120, 300), (-60, 190, 300)]),
    "A2. on the shoulder, both on the open side, 80 apart": ("link1", [(-60, -100, 300), (-60, -180, 300)]),
    "B. low, base plate's front corners": ("bench", both(150, 150, 70)),
    "C. raised on booms behind the base": ("bench", both(-150, 300, 400)),
    "C2. raised on booms at the sides": ("bench", both(0, 350, 400)),
    "D. one on a bench mast, far corner (today's plan)": ("bench", [(960, 630, 820)]),
    # one camera each, to build sets from
    "shoulder, open side": ("link1", [(-60, -120, 300)]),
    "shoulder, upper arm's side": ("link1", [(-60, 190, 300)]),
    "low front, open side": ("bench", [(150, -150, 70)]),
    "low front, upper arm's side": ("bench", [(150, 150, 70)]),
    "low rear, open side": ("bench", [(-150, -150, 70)], (0.0, -330.0, 110.0)),             # these two look at the work a quarter turn
    "low rear, upper arm's side": ("bench", [(-150, 150, 70)], (0.0, 330.0, 110.0)),       # to their own side of the arm
    "boom behind, open side": ("bench", [(-150, -300, 400)]),
    "boom behind, upper arm's side": ("bench", [(-150, 300, 400)]),
}
SETS = {        # name: the single cameras in it
    "1: shoulder, open side": ["shoulder, open side"],
    "2: both on the shoulder": ["shoulder, open side", "shoulder, upper arm's side"],
    "2: both low in front": ["low front, open side", "low front, upper arm's side"],
    "3: shoulder's open side, both low in front": ["shoulder, open side", "low front, open side", "low front, upper arm's side"],
    "4: both on the shoulder, both low in front": ["shoulder, open side", "shoulder, upper arm's side", "low front, open side", "low front, upper arm's side"],
    "5: shoulder's open side, low at all four corners": ["shoulder, open side", "low front, open side", "low front, upper arm's side", "low rear, open side", "low rear, upper arm's side"],
    "6: both on the shoulder, low at all four corners": ["shoulder, open side", "shoulder, upper arm's side", "low front, open side", "low front, upper arm's side",
                                                         "low rear, open side", "low rear, upper arm's side"],
    "6: both on the shoulder, both low in front, both booms": ["shoulder, open side", "shoulder, upper arm's side", "low front, open side", "low front, upper arm's side",
                                                              "boom behind, open side", "boom behind, upper arm's side"],
    "4: low at all four corners, none on the shoulder": ["low front, open side", "low front, upper arm's side", "low rear, open side", "low rear, upper arm's side"],
}


def aim(at, to):
    f = (np.asarray(to, float) - at) / np.linalg.norm(np.asarray(to, float) - at)
    right = np.cross(f, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    return right, np.cross(right, f), f


def cams_of(name):
    on, at = PLACES[name][:2]
    return on, [np.array(p, float) for p in at]


def look_of(name):
    return np.array(PLACES[name][2], float) if len(PLACES[name]) > 2 else LOOK


def build(fitted, names, bands=False, true_shapes=True):
    """The model with the named cameras and their mounts."""
    world, assets, on_link1 = printer.world_xml() if "hotend" in fitted else "", "", ""
    v = arm_model._v
    for name in names:
        on, places = cams_of(name)
        for k, at in enumerate(places):
            r, u, _ = aim(at, look_of(name))
            cam = f"{name}, {k}"
            more = 'group="3" rgba="0.2 0.2 0.22 1"'
            text = f'<camera name="{cam}" pos="{v(at)}" xyaxes="{v(r, 1)} {v(u, 1)}" fovy="{FOVY:.3f}"/>\n'
            if on == "bench":
                foot = np.array([np.clip(at[0], -140, 140), np.clip(at[1], -140, 140), 12.0])
                post = np.array([at[0], at[1], 12.0])
                if abs(at[0]) < 400:
                    text += f'<geom name="mount {cam}, post" type="cylinder" fromto="{v(post)} {v(at - [0, 0, 20])}" size="0.0125" {more}/>\n'
                    if np.linalg.norm(post - foot) > 1:
                        text += f'<geom name="mount {cam}, boom" type="capsule" fromto="{v(foot + [0, 0, 12])} {v(post + [0, 0, 12])}" size="0.0125" {more}/>\n'
                else:
                    text += f'<geom name="mount {cam}, post" type="cylinder" fromto="{v([at[0], at[1] + 35, 0])} {v([at[0], at[1] + 35, at[2]])}" size="0.015" {more}/>\n'
            else:               # from the shoulder bracket's rear edge, beside the shoulder joint
                # a yoke from the foot's rear edge: out under the upper arm's round end, then up outside its sweep
                root, out = np.array([-48.0, np.sign(at[1]) * 45.0, 132.0]), np.array([at[0], at[1], 132.0])
                text += f'<geom name="mount {cam}, boom" type="capsule" fromto="{v(root)} {v(out)}" size="0.008" {more}/>\n'
                text += f'<geom name="mount {cam}, post" type="capsule" fromto="{v(out)} {v(at - [0, 0, 15])}" size="0.008" {more}/>\n'
            text += f'<geom name="mount {cam}, camera" type="box" pos="{v(at)}" xyaxes="{v(r, 1)} {v(u, 1)}" size="0.02 0.02 0.015" {more}/>\n'
            if on == "bench":
                world += text
            else:
                on_link1 += text
    world += '<geom name="bench look" type="plane" size="1.5 1.5 0.01" pos="0 0 0.0002" rgba="0.80 0.72 0.60 1" group="2" contype="0" conaffinity="0"/>\n'
    xml_links = {1: [on_link1]} if on_link1 else {}
    if true_shapes:
        for i, meshes in arm_cameras.looks(fitted, MESH).items():
            for name, file, colour in meshes:
                assets += f'<mesh name="{name}" file="{file}" scale="0.001 0.001 0.001"/>\n'
                geom = (f'<geom name="look {name}" type="mesh" mesh="{name}" rgba="{colour[0]} {colour[1]} {colour[2]} 1" group="2" contype="0" conaffinity="0" mass="0"/>\n')
                if i == 0:
                    world += geom
                else:
                    xml_links.setdefault(i, []).append(geom)
        if "hotend" in fitted:
            assets += f'<mesh name="plate" file="{MESH / "plate.stl"}" scale="0.001 0.001 0.001"/>\n'
            world += '<geom name="look plate" type="mesh" mesh="plate" rgba="0.16 0.17 0.2 1" group="2" contype="0" conaffinity="0"/>\n'
    count = 0
    if bands:
        for f in sorted(SCENE.glob("band*.stl")):
            assets += f'<mesh name="{f.stem}" file="{f}" scale="0.001 0.001 0.001"/>\n'
            world += f'<geom name="{f.stem}" type="mesh" mesh="{f.stem}" rgba="0.95 0.45 0.1 1" group="4" contype="0" conaffinity="0"/>\n'
            count += 1
    xml = arm_model.build_xml(world=world, extra=f"<asset>\n{assets}</asset>" if assets else "", fitted=fitted)
    xml = re.sub(r'<geom name="(?:base camera|shoulder camera|camera yoke)[^>]*/>\n?', "", xml)      # the study has its own mounts, as rods
    for i, geoms in xml_links.items():
        key = f'<body name="link{i}" gravcomp="1">'
        xml = xml.replace(key, key + "\n" + "".join(geoms), 1)
    xml = xml.replace('offwidth="1600" offheight="1000"', f'offwidth="{W}" offheight="{H}"')
    # a mount on the shoulder bracket rides on link 1 and may lie against the base: only the arm beyond counts
    m = mujoco.MjModel.from_xml_string(xml)
    return m, mujoco.MjData(m), count


def sees(m, d, cam, target, groups, slack):
    """Is the target in this camera's picture, and is the first thing on the line to it the target itself (within slack, mm)?"""
    c = m.camera(cam).id
    at, axes = d.cam_xpos[c] * 1000, d.cam_xmat[c].reshape(3, 3)
    gap = target - at
    depth = -(gap @ axes[:, 2])
    half = np.tan(np.radians(HFOV / 2))
    if depth <= 0 or abs(gap @ axes[:, 0]) / depth > half or abs(gap @ axes[:, 1]) / depth > half * H / W:
        return False
    far = float(np.linalg.norm(gap))
    hit = np.zeros(1, np.int32)
    start = 60.0                        # past the camera's own body
    got = mujoco.mj_ray(m, d, (at + gap / far * start) / 1000, gap / far, groups, 1, -1, hit)
    return got < 0 or got * 1000 > far - start - slack


def touching(m, d, prefix="mount "):
    """Names of the camera sets whose mount something touches, and whether anything else touches."""
    mounts, other = set(), False
    for c in d.contact[:d.ncon]:
        if c.dist > -0.0002:
            continue
        a, b = m.geom(c.geom1).name, m.geom(c.geom2).name
        hit = [n for n in (a, b) if n.startswith(prefix)]
        if len(hit) == 2:
            continue
        if hit:
            mounts.add(hit[0].removeprefix(prefix).rsplit(", ", 2)[0])
        else:
            other = True
    # MuJoCo does not test a link against the one it hangs from: a mount on the shoulder against the upper arm is measured here
    arm2 = [g for g in range(m.ngeom) if m.geom_bodyid[g] == m.body("link2").id and m.geom_group[g] == 0]
    for g in range(m.ngeom):
        name = m.geom(g).name
        if name.startswith(prefix) and m.geom_bodyid[g] == m.body("link1").id:
            if any(mujoco.mj_geomDistance(m, d, g, h, 0.01, None) < 0 for h in arm2):
                mounts.add(name.removeprefix(prefix).rsplit(", ", 2)[0])
    return mounts, other


def count(m, d, names, target, groups, slack):
    return {n: sum(sees(m, d, f"{n}, {k}", target, groups, slack) for k in range(len(PLACES[n][1]))) for n in names}


def score(sets=()):
    rng = np.random.default_rng(3)
    arm = kinematics.load()
    names = list(PLACES)
    ray_arm = np.array([1, 0, 0, 0, 0, 0], np.uint8)
    ray_print = np.array([1, 0, 0, 0, 1, 0], np.uint8)
    sets = [tuple(s) for s in sets] + [tuple(v) for v in SETS.values()]
    label = {tuple(v): k for k, v in SETS.items()}
    tally = {n: {} for n in names + [" + ".join(s) for s in sets]}

    def add(n, key, value):
        tally[n][key] = tally[n].get(key, 0) + value

    def note(job, got, mounts):
        for n in names:
            add(n, job + " n", 1)
            add(n, job + " one", got[n] >= 1)
            add(n, job + " two", got[n] >= 2)
            add(n, job + " three", got[n] >= 3)
            add(n, job + " hit", n in mounts)
        for s in sets:
            total = sum(got[n] for n in s)
            add(" + ".join(s), job + " n", 1)
            add(" + ".join(s), job + " one", total >= 1)
            add(" + ".join(s), job + " two", total >= 2)
            add(" + ".join(s), job + " three", total >= 3)
            add(" + ".join(s), job + " hit", any(n in mounts for n in s))

    # 1. the hand over the work area: the gripper pointing down, a held thing 150 mm beyond the tool face
    m, d, _ = build({"gripper", "camera"}, names, true_shapes=False)
    hand = arm.with_tool(kinematics.pose([1, 0, 0], [0, 0, 1], [0, 0, TOOL_OUT]))
    poses = []
    for x in range(200, 601, 50):
        for y in range(-300, 301, 50):
            for z in (30, 110, 200, 300):
                target = np.array([x, y, z], float)
                answers = [q for q in hand.ik(kinematics.pose([1, 0, 0], [0, 0, -1], target)) if hand.working(q)]
                if answers:
                    poses.append((min(answers, key=lambda a: float(np.abs(a).max())), target))
    for q, target in poses:
        d.qpos[:6] = q
        mujoco.mj_forward(m, d)
        mounts, other = touching(m, d)
        if other:
            continue
        note("thing", count(m, d, names, target, ray_arm, 30.0), mounts)
        note("grip", count(m, d, names, target + [0, 0, TOOL_OUT - 60.0], ray_arm, 45.0), mounts)
    # the same places a quarter turn to each side of the arm: fixed cameras do not turn with it
    for q, target in poses:
        for turn in (-np.pi / 2, np.pi / 2):
            if not arm.limits[0, 0] <= q[0] + turn <= arm.limits[0, 1]:
                continue
            c, sn = np.cos(turn), np.sin(turn)
            d.qpos[:6] = q + [turn, 0, 0, 0, 0, 0]
            mujoco.mj_forward(m, d)
            mounts, other = touching(m, d)
            if not other:
                note("side", count(m, d, names, np.array([c * target[0] - sn * target[1], sn * target[0] + c * target[1], target[2]]), ray_arm, 30.0), mounts)

    # 2. the joint space a mount takes away: random poses with the tool in front that touch nothing else
    tried = 0
    for _ in range(8000):
        q = rng.uniform(arm.limits[:, 0], arm.limits[:, 1])
        d.qpos[:6] = q
        mujoco.mj_forward(m, d)
        mounts, other = touching(m, d)
        front = (arm.fk(q)[:3, 3] @ np.array([np.cos(q[0]), np.sin(q[0]), 0.0])) > 100
        if other or not front:
            continue
        tried += 1
        for n in names:
            add(n, "lost", n in mounts)
        for s in sets:
            add(" + ".join(s), "lost", any(n in mounts for n in s))

    # 3. the nozzle while the boat is printed
    mp, dp, bands = build({"hotend"}, names, bands=True, true_shapes=False)
    tip = arm.with_tool(printer.tool_pose())
    saved = np.load(PATH)
    qs, layer = saved["q"][::40], saved["rows"][::40, 5]
    band_ids = [mp.geom(f"band{b:03d}").id for b in range(bands)]
    for q, lay in zip(qs, layer):
        upto = int((lay + 1) * 0.2 // film_scene.BAND)
        for b, g in enumerate(band_ids):
            mp.geom_rgba[g, 3] = 1.0 if b < upto else 0.0
        dp.qpos[:6] = q
        mujoco.mj_forward(mp, dp)
        mounts, _ = touching(mp, dp)
        note("nozzle", count(mp, dp, names, tip.fk(q)[:3, 3], ray_print, 5.0), mounts)

    print(f"{len(poses)} places of the hand, {len(qs)} points of the boat, {tried} random poses with the tool in front\n")
    pc = lambda t, job, k: f"{100 * t[job + ' ' + k] / t[job + ' n']:.0f} %"       # noqa: E731
    print("| Where the cameras are | mm per pixel | Thing held: one sees it / two | Gripper: one / two | Nozzle: one / two | Mount in the way: hand, print | Poses lost |")
    print("|---|---|---|---|---|---|---|")
    for n, t in tally.items():
        if n in PLACES and len(PLACES[n][1]) > 1 or n[:1] == "D":
            on, at = cams_of(n)
            px = f"{np.linalg.norm(LOOK - at[0]) * 2 * np.tan(np.radians(HFOV / 2)) / W:.2f}"
            print(f"| {n} | {px} | {pc(t, 'thing', 'one')} / {pc(t, 'thing', 'two')} | {pc(t, 'grip', 'one')} / {pc(t, 'grip', 'two')} | "
                  f"{pc(t, 'nozzle', 'one')} / {pc(t, 'nozzle', 'two')} | {t['thing hit']}, {t['nozzle hit']} | {100 * t['lost'] / tried:.1f} % |")
    print("\n| Cameras | Thing held, in front: one sees it / two / three | The same, arm turned a quarter to either side | Gripper: one / two / three | Nozzle: one / two / three | Poses lost |")
    print("|---|---|---|---|---|---|")
    for s in sets:
        t = tally[" + ".join(s)]
        three = lambda job: " / ".join(pc(t, job, k) for k in ("one", "two", "three"))       # noqa: E731
        print(f"| {label.get(s, ' + '.join(s))} | {three('thing')} | {three('side')} | {three('grip')} | {three('nozzle')} | {100 * t['lost'] / tried:.1f} % |")


def figure(out):
    """What three sets see: at one moment of the print, and with the gripper low over the bench."""
    rows = [("A. on the shoulder, one each side", "A. On the shoulder, turning with the base joint"),
            ("B. low, base plate's front corners", "B. Low on the base plate's front corners"),
            ("C. raised on booms behind the base", "C. Raised on booms behind the base")]
    w, h, pad, head = 420, 262, 8, 34
    font, small = ImageFont.truetype("arial.ttf", 19), ImageFont.truetype("arial.ttf", 15)
    arm_cameras.plate_mesh(MESH)
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = 0
    opt.geomgroup[2] = opt.geomgroup[3] = opt.geomgroup[4] = 1
    arm = kinematics.load()
    saved = np.load(PATH)
    i = int(np.searchsorted(saved["rows"][:, 5], 150))
    upto = int(151 * 0.2 // film_scene.BAND)
    hand = arm.with_tool(kinematics.pose([1, 0, 0], [0, 0, 1], [0, 0, TOOL_OUT]))
    q_hand = min((q for q in hand.ik(kinematics.pose([1, 0, 0], [0, 0, -1], [450.0, 150.0, 60.0])) if hand.working(q)), key=lambda a: float(np.abs(a).max()))
    sheet = Image.new("RGB", (4 * (w + pad) + pad, len(rows) * (h + head + pad) + pad + 24), "white")
    draw = ImageDraw.Draw(sheet)
    for row, (name, title) in enumerate(rows):
        y = pad + row * (h + head + pad)
        draw.text((pad, y + 6), title, fill="black", font=font)
        col = 0
        for job, fitted, q in (("print", {"hotend"}, saved["q"][i]), ("hand", {"gripper", "camera"}, q_hand)):
            m, d, bands = build(fitted, [name], bands=job == "print")
            for b in range(bands):
                m.geom_rgba[m.geom(f"band{b:03d}").id, 3] = 1.0 if b < upto else 0.0
            d.qpos[:6] = q
            mujoco.mj_forward(m, d)
            r = mujoco.Renderer(m, height=H, width=W)
            for k in range(2):
                r.update_scene(d, camera=f"{name}, {k}", scene_option=opt)
                sheet.paste(Image.fromarray(r.render()).resize((w, h), Image.LANCZOS), (pad + col * (w + pad), y + head))
                col += 1
            r.close()
    draw.text((pad, len(rows) * (h + head + pad) + pad), "Left two: printing the boat, layer 151.   Right two: the gripper low over the bench, 450 mm out.   "
              "In each pair: the camera on the open side, then the one on the upper arm's side.", fill="black", font=small)
    sheet.save(out)


def film(out, frames=240, size=(480, 300)):
    """The boat's print, speeded up, from the shoulder camera on the open side and the two low ones."""
    sets = ["A. on the shoulder, one each side", "B. low, base plate's front corners"]
    views = [(sets[0], 0, "on the shoulder"), (sets[1], 0, "low, open side"), (sets[1], 1, "low, upper arm's side")]
    arm_cameras.plate_mesh(MESH)
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = 0
    opt.geomgroup[2] = opt.geomgroup[3] = opt.geomgroup[4] = 1
    saved = np.load(PATH)
    m, d, bands = build({"hotend"}, sets, bands=True)
    ids = [m.geom(f"band{b:03d}").id for b in range(bands)]
    r = mujoco.Renderer(m, height=H, width=W)
    font = ImageFont.truetype("arial.ttf", 16)
    shown = []
    for i in np.linspace(0, len(saved["q"]) - 1, frames).round().astype(int):
        layer = int(saved["rows"][i, 5])
        for b, g in enumerate(ids):
            m.geom_rgba[g, 3] = 1.0 if b < int((layer + 1) * 0.2 // film_scene.BAND) else 0.0
        d.qpos[:6] = saved["q"][i]
        mujoco.mj_forward(m, d)
        strip = Image.new("RGB", (len(views) * size[0], size[1]))
        draw = ImageDraw.Draw(strip)
        for k, (name, cam, label) in enumerate(views):
            r.update_scene(d, camera=f"{name}, {cam}", scene_option=opt)
            strip.paste(Image.fromarray(r.render()).resize(size, Image.LANCZOS), (k * size[0], 0))
            draw.text((k * size[0] + 8, 6), label, fill="white", font=font)
        draw.text((8, size[1] - 24), f"layer {layer + 1}", fill="white", font=font)
        shown.append(strip)
    r.close()
    shown[0].save(out, save_all=True, append_images=shown[1:], duration=80, loop=0, quality=70, method=4)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 4 or sys.argv[1] not in ("score", "figure", "film"):
        print(__doc__)
        raise SystemExit(2)
    PATH, SCENE = Path(sys.argv[2]), Path(sys.argv[3])
    MESH = SCENE.parent / "mesh"
    if sys.argv[1] == "score":
        score([tuple(a.split("+")) for a in sys.argv[4:]])
    elif sys.argv[1] == "figure":
        figure(sys.argv[4])
    else:
        film(sys.argv[4])
