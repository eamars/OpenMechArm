"""The film of a print: base, shoulder and elbow find their zeros by their magnet marks, the touch probe sets them fine on the base plate, the arm takes the hot tool, and prints.

    python film/print_job.py run                the simulator runs it, with the control board's own program and what a person asks for on the arm's page, to out/software/film/print/<piece>/path.npz
    python film/print_job.py try                a sheet of coarse pictures without Fusion, to see what each view shows; to out/software/film/print/try.png
    python film/print_job.py things             the arm with its skin, its two tools and the bench as blocks for Fusion
    python film/print_job.py scene [<piece>]    where everything stands in each piece's pictures. Fusion draws them: use("out/software/film/print/<piece>"), all pieces in one document
    python film/print_job.py film <file.mp4>    the pieces joined, each with its title; and beside it a folder with each view as a film of its own

The simulated arm gets three other joints, one after the other, as its page takes one joint in doubt at a time. Before that it has learnt its marks and its base plate, which is not in the film.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("film", "sim", "sim/apps", "Software", "CAD", "arm")]

FILM = REPO / "out" / "software" / "film" / "print"
FPS = 25
# piece -> its title, the line under it, and how many times as fast as the arm
PIECES = {
    "1 base": ("The base finds its zero", "It is a new joint: a sensor feels the magnet that turns past it", 3),
    "1 shoulder": ("The shoulder finds its zero", "Elbow and base make room, then it turns to its true 0", 12),
    "1 elbow": ("The elbow finds its zero", "Forearm, wrist and tool flange have no mark: a pin sets their zero, once", 6),
    "2 take the probe": ("The touch probe, to set the zeros fine", "The arm feels its way down onto it, as its zeros are only roughly right yet", 2),
    "2 touches": ("It touches the base plate at 18 places", "From that the arm reckons how far each joint is still off", 10),
    "2 put the probe back": ("The probe goes back into its holder", "", 2),
    "2 fine": ("Each new joint turns to its fine zero", "From now on the arm may run jobs", 16),
    "3 take the hot tool": ("The arm takes the hot tool", "", 1),
}
OTHER = {"J1": (170.0, 3.5), "J2": (25.0, -3.5), "J3": (33.0, -3.5)}         # what the joint that came says more than where it stands, and how far beside its mark it stands: degrees
EYE = (240.0, 220.0, 415.0), 1900.0, 140.0, -20.0, 32.0        # outside: what it looks at, from how far, MuJoCo's azimuth and elevation, the angle from the picture's top to its bottom.
#                         The arm stands left of the middle: the cameras' pictures are at the right
JUMP = 0.5              # degrees: more than a joint is behind its plan as it comes to rest
AS_A_RULE = 0.4         # share of the most that another joint can sit beside the old one: three at their worst together would miss the probe's holder


# ---- the run
def run():
    from holders import AtHolder
    import by_hand
    import by_probe
    import first_zeros
    import limits_check as limits
    import marks_check as marks
    import planner
    import plate
    from tool_change import REST_DEG, TOOLS

    there = AtHolder("touch probe", beside=("hotend",))
    arm, board, rows, now = there.arm, there.board, [], {"piece": None}
    arm.power(48.0)
    arm.clock.run(2.2)
    link = board.link
    link.first_zeros = first_zeros.FirstZeros(None)
    hand = by_hand.ByHand(link, plate=plate.Plate(None))
    arm.clock.every(0.005, hand.tick)

    def look():
        if now["piece"]:
            its = hand.doing or ""
            rows.append((now["piece"](its) if callable(now["piece"]) else now["piece"], arm.clock.now, arm.angles().copy(), TOOLS.index(there.name) if there.locked else 0, there.ring, its))

    def asks(what, **how):
        no = hand.do(what, **how)
        limits.until(arm, lambda: no or not hand.busy, 1500.0)
        arm.clock.run(0.02)
        if no or hand.failed or hand.busy:
            raise SystemExit(f"{what} {how}: {no or hand.failed or 'it never ends'}")
        print(f"{arm.clock.now:7.0f} s  {what} {how}: {hand.came}", flush=True)

    def goes(to):
        """The bare arm to a pose: all joints at once, or one part before the others."""
        room, why = hand._room(None), ""
        for order in ((range(6),), ((1,), (0, 3, 4, 5), (2,)), ((1,), (2,), (0, 3, 4, 5)), ((1, 2), (0, 3, 4, 5)), ((0, 3, 4, 5), (1, 2))):
            stands, path = hand._stands(), []
            for part in order:
                end = stands.copy()
                end[list(part)] = np.array(to)[list(part)]
                if np.abs(end - stands).max() > 0.01:
                    path.append(planner.way(stands, end, 0.3))
                stands = end
            path = np.concatenate(path)
            verdict = planner.tried(path, room, stands=hand._stands())
            if verdict.ok:
                link.run(verdict.path)
                limits.until(arm, lambda: not link.running, 120.0)
                arm.clock.run(0.3)
                if np.abs(arm.angles() - to).max() > 1:
                    raise SystemExit(f"did not get to {np.round(to)}: {arm.angles().round(1)}")
                return
            why = why or verdict.words
        raise SystemExit(f"no way to {np.round(to)}: {why}")

    def beside_mark(joint):
        """At rest, but this joint where it stands before it looks for its mark."""
        to = REST_DEG.copy()
        to[by_hand.NAMES.index(joint)] = by_hand.MARKED[joint]["stands"] + OTHER[joint][1]
        return to

    asks("switch on")
    asks("learn marks")
    asks("set zeros fine")
    magnets = {b.magnet.joint: b.magnet for b in board.own.all if b.magnet}
    names = dict(zip(OTHER, ("1 base", "1 shoulder", "1 elbow")))
    goes(beside_mark("J1"))
    arm.clock.every(1 / FPS, look)
    for joint, after in zip(OTHER, [*list(OTHER)[1:], None]):
        j, (count, beside) = by_hand.NAMES.index(joint), OTHER[joint]
        asks("stop")
        limits.meanwhile(arm, j, zero=count, spare=True)
        magnets[joint].stray *= -1
        magnets[joint].stands += np.copysign(AS_A_RULE * marks.moved(joint, True), beside)
        asks("set up")
        if not hand.do("switch on"):
            raise SystemExit(f"{joint} is another one, and the arm does not see it")
        now["piece"] = names[joint]
        asks("find zero", joint=joint, tool_is_off=True)
        asks("switch on")
        goes(beside_mark(after) if after else REST_DEG)
        now["piece"] = None
    print("after the marks the joints are off by", (np.array([x.pulses() for x in arm.joints]) * 360 / by_hand.links.PULSES - arm.angles()).round(3))

    at = {"piece": "2 take the probe"}

    def stage(says):
        """The fine zero is one thing that is asked for; the film has it in four pieces."""
        if "touching the base plate" in says:
            at["piece"] = "2 touches"
        elif at["piece"] == "2 touches" and "touch" not in says.replace("touch probe", ""):
            at["piece"] = "2 put the probe back"
        elif "turns to its zero" in says or "make room" in says:
            at["piece"] = "2 fine"
        return at["piece"]
    now["piece"] = stage
    asks("set zeros fine")
    at["piece"] = "2 fine"
    if board.state != "on":
        asks("switch on")
    goes(REST_DEG)
    print("after the probe they are off by", (np.array([x.pulses() for x in arm.joints]) * 360 / by_hand.links.PULSES - arm.angles()).round(3))
    now["piece"] = "3 take the hot tool"
    asks("take tool", tool="hotend")
    arm.clock.run(0.5)
    for piece in dict.fromkeys(r[0] for r in rows):
        its = [r for r in rows if r[0] == piece]
        (FILM / piece).mkdir(parents=True, exist_ok=True)
        t, deg = np.array([r[1] for r in its]), np.array([r[2] for r in its])
        np.savez(FILM / piece / "path.npz", t_s=t - t[0], **{f"J{k + 1}_deg": deg[:, k] for k in range(6)}, tool=np.array([r[3] for r in its]), ring_deg=np.array([r[4] for r in its]), says=np.array([r[5] for r in its]))
        print(f"{piece:24} {t[-1] - t[0]:6.1f} s of the arm")


# ---- what is seen
def moments(piece):
    """The rows of the piece's motion that are shown, one a picture."""
    rows = np.load(FILM / piece / "path.npz")
    t = rows["t_s"]
    return rows, [int(np.abs(t - at).argmin()) for at in np.arange(0.0, t[-1] + 1e-9, PIECES[piece][2] / FPS)]


def joins():
    """Stops where the arm would jump from one piece to the next."""
    rows = {n: np.load(FILM / n / "path.npz") for n in PIECES}
    ends = lambda n, row: np.array([rows[n][f"J{k}_deg"][row] for k in range(1, 7)])
    for one, other in zip(PIECES, list(PIECES)[1:]):
        jump = np.abs(ends(one, -1) - ends(other, 0)).max()
        if jump > JUMP:
            raise SystemExit(f'between "{one}" and "{other}" a joint jumps by {jump:.1f} degrees')


def things():
    import printer
    import scene
    import solids
    order, blocks = ["world", *(f"link{k}" for k in range(1, 7))], scene.Blocks()
    scene.laid(blocks, order, scene.arm(blocks, order))
    scene.joints(blocks, order)
    scene.hot_tool(blocks)
    scene.probe(blocks, "touch probe")
    scene.holders(blocks, ("touch probe", "hotend", "gripper"))
    (x, y), (wide, deep), top, thick = (printer.PLATE[k] for k in ("centre", "size", "top_z", "thickness"))
    slab = lambda less, low, high: solids.box((x - wide / 2 + less, y - deep / 2 + less, low), (x + wide / 2 - less, y + deep / 2 - less, high))
    blocks.add("world", (0.17, 0.17, 0.19), [slab(0, top - thick, top)], "hot plate", False, "sim/apps/printer.toml, a slab in the size it is laid out with; none is chosen")
    blocks.add("world", (0.5, 0.5, 0.5), [slab(20, 0.0, top - thick)])
    for what, kind, source in dict.fromkeys(blocks.told):
        print(f"{kind:9} {what}: {source}")
    out, files = FILM / "things", {}
    out.mkdir(parents=True, exist_ok=True)
    for body, groups in blocks.of.items():
        groups, files[body] = scene.nearly(groups), body.replace(", ", "-").replace(" ", "-") + ".step"
        scene.write(out / files[body], body, groups)
        print(f"{body:22} {len(groups):3} looks, {sum(len(s) for s in groups.values()):5} shapes, {(out / files[body]).stat().st_size / 1e6:.1f} MB", flush=True)
    (out / "files.json").write_text(json.dumps(files), encoding="utf-8")


def eye_outside():
    from scene import ahead
    target, far, azimuth, elevation, _ = EYE
    return [(np.array(target) - far * ahead(azimuth, elevation)).tolist(), list(target), [0.0, 0.0, 1.0]]


def frames(only=None):
    import mujoco
    import scene
    from tool_change import place, scene as room
    joins()
    m, d = room(skin="off")
    files = {b: f"../things/{f}" for b, f in json.loads((FILM / "things" / "files.json").read_text(encoding="utf-8")).items()}
    from_where = scene.views(m)
    from_where[scene.OUTSIDE]["angle"] = float(np.radians(EYE[4]))
    for piece in [only] if only else PIECES:
        rows, shown = moments(piece), []
        for i in rows[1]:
            place(m, d, [rows[0][f"J{k}_deg"][i] for k in range(1, 7)], int(rows[0]["tool"][i]), float(rows[0]["ring_deg"][i]))
            mujoco.mj_comPos(m, d)
            mujoco.mj_camlight(m, d)
            places = {b: np.column_stack([scene.square(d.xmat[m.body(b).id].reshape(3, 3)), d.xpos[m.body(b).id] * 1000]).tolist() for b in files if b != "world"}
            shown.append({"t": float(rows[0]["t_s"][i]), "places": places, "powder": [], "eyes": {v: eye_outside() if v == scene.OUTSIDE else scene.seen_from(m, d, v) for v in from_where}})
        told = {"fps": FPS, "motion": str(FILM / piece / "path.npz"), "bare": False, "upright": True, "blocks": files, "kernel": None, "views": from_where, "frames": shown}
        (FILM / piece / "scene.json").write_text(json.dumps(told), encoding="utf-8")
        print(f"{piece:24} {len(shown)} moments, {len(shown) / FPS:.1f} s, {len(shown) * len(from_where)} pictures")


def try_it():
    """Each piece in a row, four moments of it, with the cameras' pictures where the film has them."""
    import mujoco
    from PIL import Image
    import compose
    import scene
    from tool_change import place, scene as room
    m, d = room()
    wide, high = 960, 540
    m.vis.global_.offwidth, m.vis.global_.offheight = wide, high
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(("fixed camera", "front camera", "filament path")):
            m.geom_rgba[g, 3] = 0.0
    sheet, views = Image.new("RGB", (4 * wide, len(PIECES) * high), "white"), scene.views(m)
    w, h, places = compose.small(len(views) - 1, wide, high, True)
    big, small = mujoco.Renderer(m, high, wide, max_geom=20000), mujoco.Renderer(m, h, w, max_geom=20000)
    for y, piece in enumerate(PIECES):
        rows, shown = moments(piece)
        for x, k in enumerate(np.linspace(0, len(shown) - 1, 5).astype(int)[[0, 1, 2, 3]] if len(shown) > 4 else shown):
            i = shown[k]
            place(m, d, [rows[f"J{n}_deg"][i] for n in range(1, 7)], int(rows["tool"][i]), float(rows["ring_deg"][i]))
            mujoco.mj_comPos(m, d)
            mujoco.mj_camlight(m, d)
            m.vis.global_.fovy = EYE[4]
            big.update_scene(d, scene.drawn_film.camera(*EYE[:4]))
            whole = Image.fromarray(big.render())
            for at, view in zip(places, [v for v in views if v != scene.OUTSIDE]):
                small.update_scene(d, view)
                whole.paste(Image.fromarray(small.render()), at)
            sheet.paste(whole, (x * wide, y * high))
    sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
    sheet.save(FILM / "try.png")
    print(FILM / "try.png", sheet.size)


def film(out):
    """The pieces joined, and beside that a film from each view alone."""
    import subprocess
    import imageio_ffmpeg
    import compose
    import job
    joins()
    there = [p for p in PIECES if (FILM / p / "pictures").exists()]
    job.joined({FILM / p: (PIECES[p][0], PIECES[p][1] + (". " if PIECES[p][1] else "") + ("At the arm's own speed" if PIECES[p][2] == 1 else f"{PIECES[p][2]} times as fast as the arm")) for p in there}, FILM, out)
    views = json.loads((FILM / there[0] / "scene.json").read_text(encoding="utf-8"))["views"]
    for piece in there:
        job.python("film/compose.py", "films", FILM / piece / "views", f"--scene={FILM / piece}")
    for v in views.values():
        listed = FILM / "parts.txt"
        listed.write_text("".join(f"file '{(FILM / p / 'views' / (v['folder'] + '.mp4')).as_posix()}'\n" for p in there), encoding="utf-8")
        to = out.with_suffix("") / f"{v['folder']}.mp4"
        to.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listed), "-c", "copy", "-movflags", "+faststart", str(to)], check=True)
        print(to)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    what, more = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what in ("run", "try", "things"):
        {"run": run, "try": try_it, "things": things}[what]()
    elif what == "scene":
        frames(*more[:1])
    elif what == "film" and more:
        film(Path(more[0]).resolve())
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
