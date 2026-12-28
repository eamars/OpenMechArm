"""The film of the arm's zeros: a new control board asks for all six pins; the power goes while the arm moves, and it goes on without a pin; a joint that wakes elsewhere is doubted.

    python film/zeroing_film.py run             the simulator runs it, with the control board's own program and the page's own steps, to out/software/film/zeroing/<piece>/path.npz
    python film/zeroing_film.py try             a sheet of coarse pictures without Fusion, to see whether both eyes are well placed; to out/software/film/zeroing/try.png
    python film/zeroing_film.py things          the arm, its bench and the pin as blocks for Fusion
    python film/zeroing_film.py scene           where everything stands in each piece's pictures. Fusion draws them: use("out/software/film/zeroing/<piece>"), all pieces in one document
    python film/zeroing_film.py film <file.mp4> the pieces joined, each with its title

Without the skin, as the zeros are taken before it goes on, and without what is on the bench later. A person's hand and the control box are not in it. docs/zeroing.md says what
is done and why; its pictures and the way each pin goes in come from film/zeroing.py.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("film", "sim", "sim/apps", "Software", "CAD", "arm")]

import dims  # noqa: E402
import fit  # noqa: E402
import zeroing as page  # noqa: E402

FILM = REPO / "out" / "software" / "film" / "zeroing"
FPS, FAST = 25, 4
START = np.array([20.0, -60.0, 90.0, -15.0, 45.0, 30.0])
ORDER = {"J2": "the shoulder", "J1": "the base", "J3": "the elbow", "J4": "the forearm", "J5": "the wrist", "J6": "the tool flange"}
WORDS = {"J2": "The control board is new and asks for all six pins. By 5\u00b0 at a time to the joint's own 0, then the brakes, then the pin",
         "J1": "From below, through the base's top plate", "J3": "The arm lies stretched out level", "J4": "From the front, with the wrist turned aside",
         "J5": "From the arm's left, below J6", "J6": "From the front, through the flange. After it the arm is switched on as usual"}
PIECES = {"0 the start": ("How the arm's zeros are taken, and how it keeps them", "In the simulator. Nothing here was tried on a real joint yet. The arm is bare, as this comes before its printed skin goes on")} | {f"1 {j}": (f"{k}. {part[0].upper()}{part[1:]}, {j}", f"{WORDS[j]}. Moves {FAST} times as fast") for k, (j, part) in enumerate(ORDER.items(), 1)} | {
    "2 the arm moves": ("The arm is on its way", "In a moment its power goes"),
    "2 the power goes": ("The power goes", "The brakes bite after about 0.15 s. Until then the joints run on"),
    "2 power back": ("Power back: every joint says where it stands now", "Nothing has to be zeroed, and no stop is looked for. The arm goes on"),
    "3 another joint": ("The wrist has got another joint, with the power off", "The control board remembers where the old one stood. This one wakes elsewhere, so it is in doubt"),
    "3 its pin": ("Its pin settles it", f"No job runs until it has been in. Then the arm goes on. Moves {FAST} times as fast")}
EYES = {"0 the start": (-62, -14, 1750, (0.16, 0, 0.36)), "1 J1": (120, -12, 1500, (0.12, 0, 0.24)), "1 J2": (-62, -14, 1750, (0.16, 0, 0.36)), "1 J3": (-62, -14, 1750, (0.25, 0, 0.26)), "1 J6": (62, -12, 1600, (0.30, 0, 0.16)),
        **dict.fromkeys(("1 J4", "1 J5"), (-62, -14, 1600, (0.30, 0, 0.16)))}       # azimuth, elevation, mm away, what it looks at, m
EYE = (-62, -14, 1750, (0.08, 0, 0.42))
NEAR = {"J1": (-60, 10, 420), "J2": (-115, -24, 430), "J3": (-150, -14, 430), "J4": (140, -18, 330), "J5": (-78, 28, 330), "J6": (215, 12, 330)}      # more from the pin's side than on the page
COLOUR = (0.93, 0.10, 0.72)     # the pin: nothing else on the arm has it
BENCH = (1500.0, 1000.0, 20.0)
PIN_FROM, PIN_IN, PIN_OUT = 110.0, 1.4, 0.8         # mm that it stands out as it comes into view; s in, and out


def side(joint):
    return page.POSES[joint][1]


def joint_of(piece):
    return piece[2:] if piece[0] == "1" else "J5"      # "0 the start" has no pin


def deep(m, d, joint):
    """Mm that the pin still stands out when it is in: 12 deep in the second part, or through it where that is thinner."""
    ends, other = page.pin(m, d, joint, side(joint), 0.0), m.geom(fit.HOLDS[joint][side(joint) < 0]).id
    way = (ends[0] - ends[1]) / np.linalg.norm(ends[0] - ends[1])
    across = np.cross(way, [0.3, 0.5, 0.8])
    beside = [turn * across / np.linalg.norm(across) * 0.0045 for turn in (1, -1)]
    near = min(1000 * k for k in (mujoco.mj_rayMesh(m, d, other, ends[0] + b, -way) for b in beside) if k > 0)
    far = min(200 - 1000 * k for k in (mujoco.mj_rayMesh(m, d, other, ends[0] - way * 0.2 + b, way) for b in beside) if k > 0)
    if not near < far < page.LONG:
        raise RuntimeError(f"{joint}: the second part from {near:.0f} to {far:.0f} mm at its zero pin?")
    return page.LONG - min(far, near + 12)


# ---- the run
def run():
    from limits_check import NEW, by_hand, goes, meanwhile, person_at, says, there, until
    import model as arm_model
    m, d = arm_model.load_model(skin="off")
    rows, now = [], {"piece": None}

    def begin(arm):
        at = [0]

        def look():
            at[0] += 1
            if now["piece"] and at[0] % now["fast"] == 0:
                rows.append((now["piece"], arm.clock.now, arm.angles().copy(), now["out"]))
        arm.clock.every(1 / FPS, look)

    def take(piece, fast=1):
        now.update(piece=piece, fast=fast, out=np.nan)

    def pin_goes(arm, joint, out):
        d.qpos[:6] = np.radians(arm.angles())
        mujoco.mj_forward(m, d)
        far = [PIN_FROM, deep(m, d, joint)][::-1 if out else 1]
        now["fast"], n = 1, round((PIN_OUT if out else PIN_IN) * FPS)
        for s in np.linspace(0, 1, n):
            now["out"] = far[0] + (far[1] - far[0]) * (3 * s * s - 2 * s ** 3)
            arm.clock.run(1 / FPS)
        if out:
            now["out"] = np.nan
        arm.clock.run(0.4)

    def its_pin(arm, hand, asks, joint):
        no, j = asks("switch on weak", tool_is_off=True), by_hand.NAMES.index(joint)
        while not no and abs(says(arm, j)) > 0.005:
            at = hand.state()["joints"][joint]["degrees"]
            no = asks("move", joint=joint, to=at - np.sign(at) * by_hand.BLIND if abs(at) > by_hand.BLIND else 0)
        no = no or asks("stop")
        now["fast"] = 1
        arm.clock.run(0.4)
        import situations
        if no or situations.to_the_pin(arm, joint):
            raise SystemExit(f"{joint}: its pin does not go in; {no}")
        pin_goes(arm, joint, False)
        no = asks("take zero", joint=joint, pin_is_in=True, looked_again=True)
        pin_goes(arm, joint, True)
        if no:
            raise SystemExit(f"{joint}: {no}")

    arm, board, hand, asks = person_at(0.0, START)
    board.memory = NEW
    arm.power(0.0)
    board.restart()
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(2.2)
    no = asks("set up")
    begin(arm)
    for joint in ORDER:
        take(f"1 {joint}", FAST)
        its_pin(arm, hand, asks, joint)
    no = no or asks("switch on")

    arm, board, hand, asks = person_at(0.0, np.array([-50.0, -80.0, 100.0, 0.0, 50.0, 0.0]))
    no = no or asks("set up") or asks("switch on")
    begin(arm)
    take("2 the arm moves")
    to = np.array([55.0, -45.0, 65.0, 0.0, 50.0, 0.0])
    arm.clock.run(0.6)
    goes(board, to)
    until(arm, lambda: arm.angles()[0] > 0, 5.0)
    before = arm.angles()
    take("2 the power goes")
    arm.power(0.0)
    arm.clock.run(2.4)
    print("the power goes, and the joints go on by", (arm.angles() - before).round(1))
    take("2 power back")
    arm.clock.run(0.4)
    arm.power(48.0)
    arm.clock.run(2.2)
    no = no or asks("set up") or asks("switch on")
    goes(board, to)
    there(board)
    arm.clock.run(1.0)

    pose = np.array([0.0, -70.0, 80.0, 0.0, 40.0, 0.0])
    arm, board, hand, asks = person_at(0.0, pose)
    no = no or asks("set up") or asks("switch on")
    begin(arm)
    take("3 another joint")
    arm.clock.run(1.0)
    no = no or asks("stop")
    arm.clock.run(1.0)
    now["piece"] = None
    meanwhile(arm, 4, turns=27.0)
    no = no or asks("set up")
    refused = asks("switch on")
    if list(board.link.doubts) != ["J5"] or not refused:
        raise SystemExit(f"the other joint is not in doubt: {board.link.doubts}")
    now["piece"] = "3 another joint"
    arm.clock.run(2.5)
    take("3 its pin", FAST)
    its_pin(arm, hand, asks, "J5")
    now["fast"] = FAST
    no = no or asks("switch on") or asks("move", joint="J5", to=40)
    now["fast"] = 1
    arm.clock.run(1.0)
    if no:
        raise SystemExit(no)
    rows += [("0 the start", *next(r for r in rows if r[0] == "1 J2")[1:])] * (4 * FPS)
    for piece in PIECES:
        its = [r for r in rows if r[0] == piece]
        (FILM / piece).mkdir(parents=True, exist_ok=True)
        np.savez(FILM / piece / "path.npz", t_s=[r[1] for r in its], deg=[r[2] for r in its], pin=[r[3] for r in its])
        print(f"{piece:18} {len(its) / FPS:5.1f} s")


# ---- where everything stands
def moments(piece):
    """For each picture: the model with the arm in its place, and the pin's two ends, or None."""
    import model as arm_model
    m, d = arm_model.load_model(skin="off")
    path, joint = np.load(FILM / piece / "path.npz"), joint_of(piece)
    for t, deg, out in zip(path["t_s"], path["deg"], path["pin"]):
        d.qpos[:6] = np.radians(deg)
        mujoco.mj_forward(m, d)
        yield float(t), m, d, None if np.isnan(out) else page.pin(m, d, joint, side(joint), out)


def close(piece):
    """Close by the pin's hole, as the arm stands for that pin: azimuth, elevation, mm away and what it looks at, m."""
    import model as arm_model
    m, d = arm_model.load_model(skin="off")
    joint, done = joint_of(piece), list(ORDER)
    at = START.copy() if piece[0] == "1" else np.array([0.0, -70.0, 80.0, 0.0, 0.0, 0.0])
    if piece[0] == "1":
        at[[int(j[1]) - 1 for j in done[: done.index(joint) + 1]]] = 0
    d.qpos[:6] = np.radians(at)
    mujoco.mj_forward(m, d)
    return (*NEAR[joint], tuple(page.pin(m, d, joint, side(joint))[1]))


def seen(piece):
    return {"outside": EYES.get(piece, EYE)} | ({} if piece[0] in "02" else {"at its zero pin": close(piece)})


def corner(piece):
    """Where the small picture stands: not on the arm's foot."""
    return "right" if EYES.get(piece, EYE)[0] > 0 else "left"


def try_it():
    from PIL import Image
    wide, high = 800, 450
    sheet = Image.new("RGB", (4 * wide, len(PIECES) * high), "white")
    for y, piece in enumerate(PIECES):
        all_, eyes, x = list(np.load(FILM / piece / "path.npz")["pin"]), seen(piece), 0
        pins, last = [k for k, o in enumerate(all_) if not np.isnan(o)], len(all_) - 1
        wanted = {0, pins[0] if pins else last // 3, pins[len(pins) // 6] if pins else last // 2, pins[len(pins) // 2] if pins else last}
        for k, (_, m, d, pin) in enumerate(moments(piece)):
            if k in wanted:
                whole, *small = [picture(m, d, eye, pin, *size) for eye, size in zip(eyes.values(), ((wide, high), (288, 180)))]
                for one in small:
                    whole.paste(one, (4 if corner(piece) == "left" else wide - 292, high - 184))
                sheet.paste(whole, (x * wide, y * high))
                x += 1
    sheet.save(FILM / "try.png")
    print(FILM / "try.png", sheet.size)


def picture(m, d, view, pin, wide, high):
    from PIL import Image
    azimuth, elevation, far, at = view
    camera = mujoco.MjvCamera()
    camera.azimuth, camera.elevation, camera.distance, camera.lookat[:] = azimuth, elevation, far / 1000, at
    m.site_rgba[:, 3], m.vis.global_.fovy = 0, 30
    with mujoco.Renderer(m, high, wide, max_geom=20000) as r:
        r.update_scene(d, camera)
        if pin:
            g = r.scene.geoms[r.scene.ngeom]
            mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_CYLINDER, np.zeros(3), np.zeros(3), np.eye(3).ravel(), np.array([*COLOUR, 1], np.float32))
            mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_CYLINDER, dims.ZERO_PIN / 2000, pin[0], pin[1])
            r.scene.ngeom += 1
        return Image.fromarray(r.render())


def things():
    import scene
    import solids
    order, blocks = ["world", *(f"link{k}" for k in range(1, 7))], scene.Blocks(bare=True)
    scene.laid(blocks, order, scene.arm(blocks, order))
    scene.joints(blocks, order)
    for look, shapes in blocks.of.pop("lock ring, turning").items():        # nothing turns it here
        blocks.of["link6"][look] += shapes
    x, y, z = BENCH
    blocks.add("world", (0.90, 0.88, 0.84), [solids.box((-0.3 * x, -y / 2, -z), (0.7 * x, y / 2, 0.0))])
    blocks.add("zero pin", COLOUR, [solids.cylinder(np.zeros(3), np.array([0.0, 0.0, -page.LONG]), dims.ZERO_PIN)])
    out, files = FILM / "things", {}
    out.mkdir(parents=True, exist_ok=True)
    for body, groups in blocks.of.items():
        groups, files[body] = scene.nearly(groups), body.replace(", ", "-").replace(" ", "-") + ".step"
        scene.write(out / files[body], body, groups)
        print(f"{body:22} {len(groups):3} looks, {(out / files[body]).stat().st_size / 1e6:.1f} MB", flush=True)
    (out / "files.json").write_text(json.dumps(files), encoding="utf-8")


def frames():
    import scene
    files = {b: f"../things/{f}" for b, f in json.loads((FILM / "things" / "files.json").read_text(encoding="utf-8")).items()}
    for piece in PIECES:
        eyes = {}
        for name, (azimuth, elevation, far, at) in seen(piece).items():
            target = np.array(at) * 1000
            eyes[name] = [(target - far * scene.ahead(azimuth, elevation)).tolist(), target.tolist(), [0.0, 0.0, 1.0]]
        views, shown = {n: {"folder": n.replace(" ", "-"), "angle": math.radians(30), "size": [1920, 1080] if n == "outside" else [1280, 800], "corner": corner(piece)} for n in eyes}, []
        for t, m, d, pin in moments(piece):
            places = {b: np.column_stack([scene.square(d.xmat[m.body(b).id].reshape(3, 3)), d.xpos[m.body(b).id] * 1000]).tolist() for b in files if b not in ("world", "zero pin")}
            if pin:
                way = (pin[0] - pin[1]) / np.linalg.norm(pin[0] - pin[1])
                across = np.cross(way, np.eye(3)[np.abs(way).argmin()])
                across /= np.linalg.norm(across)
                places["zero pin"] = np.column_stack([scene.square(np.column_stack([across, np.cross(way, across), way])), pin[0] * 1000]).tolist()
            shown.append({"t": t, "places": places if pin else places | {"zero pin": np.eye(4)[:3].tolist()}, "eyes": eyes, "powder": [], "without": [] if pin else ["zero pin"]})
        told = {"fps": FPS, "motion": str(FILM / piece / "path.npz"), "bare": True, "blocks": files, "kernel": None, "views": views, "frames": shown}
        (FILM / piece / "scene.json").write_text(json.dumps(told), encoding="utf-8")
        print(f"{piece:18} {len(shown)} moments, {len(shown) * len(views)} pictures")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    what, more = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "film" and more:
        import job
        job.joined({FILM / p: words for p, words in PIECES.items()}, FILM, Path(more[0]).resolve())
    elif what in ("run", "try", "things", "scene"):
        {"run": run, "try": try_it, "things": things, "scene": frames}[what]()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
