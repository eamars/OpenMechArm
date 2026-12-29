"""The film of a print: base, shoulder and elbow find their zeros by their magnet marks, the touch probe sets them fine on the base plate, the arm takes the hot tool, and prints.

    python film/print_job.py run                the simulator runs it, with the control board's own program and what a person asks for on the arm's page, to out/software/film/print/<piece>/path.npz
    python film/print_job.py pipe               the pipe's path from toolpath/pipe.py, cut into the print's pieces, and the pipe itself in bands that appear one after the other
    python film/print_job.py try                a sheet of coarse pictures without Fusion, to see what each view shows; to out/software/film/print/try.png
    python film/print_job.py things             the arm with its skin, its two tools and the bench as blocks for Fusion
    python film/print_job.py scene [<piece>]    where everything stands in each piece's pictures. Fusion draws them: use("out/software/film/print/<piece>"), all pieces in one document
    python film/print_job.py film <file.mp4>    the pieces joined, each with its title; and beside it a folder with each view as a film of its own. With 4 at the end only the print's pieces
    python film/print_job.py older              which pieces, and which of their views, show something that is drawn otherwise by now. Without Fusion, a few minutes; writes only beside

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
    "4 to the print": ("It goes to the hot plate", "", 1),
    "4 the pipe grows": ("It prints a pipe that bends by 90°", "Each layer lies square to the bend: the nozzle leans along", "One picture a layer, 200 times as fast as the arm"),
    "4 the last layers": ("At the end the nozzle lies level", "", 4),
    "4 from the print": ("The pipe is printed", "", 1),
    "4 put the hot tool back": ("The hot tool goes back into its holder", "", 1),
}
PIPE = REPO / "out" / "toolpath" / "pipe"
WHOLE, DONE = "pipe, whole", ("4 from the print", "4 put the hot tool back")         # the finished pipe, and the pieces that show it
LAST, STAYS = 32.0, 1.5         # seconds: of the print that are shown as they run, at its end; and that the last picture stays
OTHER = {"J1": (170.0, 3.5), "J2": (25.0, -3.5), "J3": (33.0, -3.5)}         # what the joint that came says more than where it stands, and how far beside its mark it stands: degrees
EYE = (240.0, 220.0, 415.0), 1900.0, 140.0, -20.0, 32.0        # outside: what it looks at, from how far, MuJoCo's azimuth and elevation, the angle from the picture's top to its bottom.
#                         The arm stands left of the middle: the cameras' pictures are at the right
CLOSE = (365.0, -15.0, 125.0), 680.0, 168.0, -14.0        # and at the print: closer, and from the side, so that the pipe is seen to bend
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


# ---- the pipe
def smooth(deg, layer, first, last):
    """One row of each layer, between these two rows, so that the arm turns as little as can be from each to the next: otherwise it would jump about in a time lapse."""
    tries = [np.array([first]), *(r[::max(1, len(r) // 40)] for k in np.unique(layer[first:last]) if len(r := first + 1 + np.nonzero(layer[first + 1:last] == k)[0])), np.array([last])]
    cost, ways = np.zeros(1), []
    for one, other in zip(tries, tries[1:]):
        whole = cost[:, None] + ((deg[one][:, None] - deg[other][None]) ** 2).sum(axis=2)
        ways.append(whole.argmin(axis=0))
        cost = whole.min(axis=0)
    at = [0]
    for way in reversed(ways):
        at.append(way[at[-1]])
    return np.array([rows[i] for rows, i in zip(tries, reversed(at))])


def pipe():
    import job
    import scene
    import solids
    job.python("sim/apps/tool_change.py", "put back hotend", "--skin", f"--out={FILM / 'planned'}")
    path, joints = np.load(PIPE / "path.npz"), [f"J{k}_deg" for k in range(1, 7)]
    there, back = (np.load(PIPE / "ways" / f"{way} the print" / "path.npz") for way in ("to", "from"))
    angles = lambda rows: np.column_stack([rows[j] for j in joints])
    put = np.load(FILM / "planned" / "put back hotend" / "path.npz")
    t, deg = path["t_s"], angles(path)
    end = int(np.searchsorted(t, t[-1] - LAST))
    chosen = smooth(deg, path["layer"], 0, end)
    stays = lambda a, more: np.concatenate([a, a[-1:] + more])
    stood = lambda rows: (stays(rows["t_s"], STAYS), stays(angles(rows), 0), np.full(len(rows["t_s"]) + 1, t[-1]))
    for piece, seconds, stands, printed in (("4 to the print", there["t_s"], angles(there), np.full(len(there["t_s"]), -1.0)), ("4 the pipe grows", np.arange(len(chosen)) / FPS, deg[chosen], t[chosen]),
                                            ("4 the last layers", t[end:] - t[end], deg[end:], t[end:]), ("4 from the print", *stood(back)), ("4 put the hot tool back", *stood(put))):
        (FILM / piece).mkdir(parents=True, exist_ok=True)
        n = len(seconds)
        tool, ring = (stays(put["tool"], 0), stays(put["ring_deg"], 0)) if piece == "4 put the hot tool back" else (np.ones(n, int), np.zeros(n))
        np.savez(FILM / piece / "path.npz", t_s=seconds - seconds[0], **dict(zip(joints, stands.T)), tool=tool, ring_deg=ring, printed_s=printed)
        print(f"\n{piece:24} {n:6} rows, {seconds[-1] - seconds[0]:6.1f} s, a joint turns by up to {np.abs(np.diff(stands, axis=0)).max():.1f} degrees from one to the next")
    (FILM / "things").mkdir(parents=True, exist_ok=True)
    shapes = {}
    for name, (_, file) in bands().items():
        shapes[name] = solids.pieces(solids.step(PIPE / file))
    shapes[WHOLE] = whole([s for band in shapes.values() for s in band])
    for name, its in shapes.items():
        scene.write(FILM / "things" / f"{name}.step", name, {scene.drawn_film.PLASTIC: its})
    print(f"{len(bands())} bands of the pipe")


def whole(bands):
    """The pipe without a seam: from afar the bands' edges would lie so close that it is black. Its end is swept back round the bend, onto the foot."""
    import scene
    import solids
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
    from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Torus
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopoDS import TopoDS
    faces = lambda band, kind: [f for f in scene.shapes_in(band, TopAbs_FACE) if BRepAdaptor_Surface(TopoDS.Face(f)).GetType() == kind]
    middle = lambda shape: scene.corners(shape).mean(axis=0)
    bent = [b for b in bands if faces(b, GeomAbs_Torus)]
    axis = BRepAdaptor_Surface(TopoDS.Face(faces(bent[-1], GeomAbs_Torus)[0])).Torus().Axis()
    end = max(faces(bent[-1], GeomAbs_Plane), key=lambda f: np.linalg.norm(middle(f) - middle(bent[-2])))
    o, along = (np.array([p.X(), p.Y(), p.Z()]) for p in (axis.Location(), axis.Direction()))
    back = np.sign(along @ np.cross(middle(end) - o, middle(bent[-2]) - o))
    part = BRepPrimAPI_MakeRevol(end, axis, float(back) * np.pi / 2).Shape()
    for b in bands:
        if not faces(b, GeomAbs_Torus):
            part = BRepAlgoAPI_Fuse(part, b).Shape()
    smoothed = ShapeUpgrade_UnifySameDomain(part, True, True, True)
    smoothed.Build()
    return solids.pieces(smoothed.Shape())


def bands():
    """The pipe's bands: name -> the second of the print from which it is seen, the middle of the time it takes, and its file."""
    return {f"pipe {k:03}": ((b["from_s"] + b["to_s"]) / 2, b["file"]) for k, b in enumerate(json.loads((PIPE / "bands.json").read_text(encoding="utf-8"))["bands"])}


# ---- what is seen
def moments(piece):
    """The rows of the piece's motion that are shown, one a picture."""
    rows, fast = np.load(FILM / piece / "path.npz"), PIECES[piece][2]
    t = rows["t_s"]
    return rows, [int(np.abs(t - at).argmin()) for at in np.arange(0.0, t[-1] + 1e-9, (1 if isinstance(fast, str) else fast) / FPS)]


def joins():
    """Stops where the arm would jump from one piece to the next."""
    rows = {n: np.load(FILM / n / "path.npz") for n in PIECES}
    ends = lambda n, row: np.array([rows[n][f"J{k}_deg"][row] for k in range(1, 7)])
    for one, other in zip(PIECES, list(PIECES)[1:]):
        jump = np.abs(ends(one, -1) - ends(other, 0)).max()
        if jump > JUMP:
            raise SystemExit(f'between "{one}" and "{other}" a joint jumps by {jump:.1f} degrees')


def things(out=FILM / "things"):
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
    files = {}
    out.mkdir(parents=True, exist_ok=True)
    for body, groups in blocks.of.items():
        groups, files[body] = scene.nearly(groups), body.replace(", ", "-").replace(" ", "-") + ".step"
        scene.write(out / files[body], body, groups)
        print(f"{body:22} {len(groups):3} looks, {sum(len(s) for s in groups.values()):5} shapes, {(out / files[body]).stat().st_size / 1e6:.1f} MB", flush=True)
    (out / "files.json").write_text(json.dumps(files), encoding="utf-8")


def eye(piece, share):
    """What the eye outside looks at, from how far, and its two angles, when this share of the piece has passed: it goes to the print and back with the arm."""
    near = {"4 to the print": share, "4 the pipe grows": 1.0, "4 the last layers": 1.0, "4 from the print": 1 - share}.get(piece, 0.0)
    near = near * near * (3 - 2 * near)
    return [np.array(a) * (1 - near) + np.array(b) * near for a, b in zip(EYE[:4], CLOSE)]


def eye_outside(piece, share):
    from scene import ahead
    target, far, azimuth, elevation = eye(piece, share)
    return [(np.array(target) - far * ahead(azimuth, elevation)).tolist(), list(target), [0.0, 0.0, 1.0]]


def frames(only=None):
    joins()
    for piece, told in scenes([only] if only else PIECES):
        (FILM / piece / "scene.json").write_text(json.dumps(told), encoding="utf-8")
        shown, views = len(told["frames"]), len(told["views"])
        print(f"{piece:24} {shown} moments, {shown / FPS:.1f} s, {shown * views} pictures")


def scenes(pieces):
    """Each piece with what Fusion needs to know to draw it."""
    import mujoco
    import scene
    from tool_change import place, scene as room
    m, d = room(skin="off")
    files = {b: f"../things/{f}" for b, f in json.loads((FILM / "things" / "files.json").read_text(encoding="utf-8")).items()}
    from_where = scene.views(m)
    from_where[scene.OUTSIDE]["angle"] = float(np.radians(EYE[4]))
    for piece in pieces:
        rows, shown = moments(piece), []
        plastic = {} if "printed_s" not in rows[0] else {WHOLE: (0.0, "")} if piece in DONE else bands()
        for i in rows[1]:
            share = len(shown) / max(1, len(rows[1]) - 1)
            place(m, d, [rows[0][f"J{k}_deg"][i] for k in range(1, 7)], int(rows[0]["tool"][i]), float(rows[0]["ring_deg"][i]))
            mujoco.mj_comPos(m, d)
            mujoco.mj_camlight(m, d)
            places = {b: np.column_stack([scene.square(d.xmat[m.body(b).id].reshape(3, 3)), d.xpos[m.body(b).id] * 1000]).tolist() for b in files if b != "world"}
            shown.append({"t": float(rows[0]["t_s"][i]), "places": places, "powder": [], "without": [b for b, (since, _) in plastic.items() if since > rows[0]["printed_s"][i]],
                          "eyes": {v: eye_outside(piece, share) if v == scene.OUTSIDE else scene.seen_from(m, d, v) for v in from_where}})
        yield piece, {"fps": FPS, "motion": str(FILM / piece / "path.npz"), "bare": False, "upright": True, "blocks": files | {b: f"../things/{b}.step" for b in plastic}, "kernel": None, "views": from_where, "frames": shown}


def older():
    """Makes the blocks and the scenes anew, beside the old ones, and holds them against those that the pictures were drawn from. The motions are taken as they were run."""
    import contextlib
    import io
    import scene
    from noted import content
    now, there, again = FILM / "now", [p for p in PIECES if (FILM / p / "pictures").exists()], 0
    with contextlib.redirect_stdout(io.StringIO()):
        things(now)
    text = lambda file: scene._same(file.read_text(encoding="utf-8"))
    files = json.loads((now / "files.json").read_text(encoding="utf-8"))
    others = {b for b, f in files.items() if not (FILM / "things" / f).exists() or text(now / f) != text(FILM / "things" / f)}
    marks = {}
    for piece, told in scenes(there):
        was, says, views = json.loads((FILM / piece / "scene.json").read_text(encoding="utf-8")), [], set()
        for v in was["views"].values():
            for source in json.loads((FILM / piece / "pictures" / v["folder"] / "drawn.json").read_text(encoding="utf-8"))["from"]:
                for f, mark in source.items():
                    if marks.setdefault(f, content(REPO / f)) != mark:
                        says.append(f"{f} is not the one that they were drawn from")
        if gone := others & set(told["blocks"]) | set(told["blocks"]) ^ set(was["blocks"]):
            says.append(f"drawn otherwise by now: {', '.join(sorted(gone))}")
        if len(told["frames"]) != len(was["frames"]) or set(told["views"]) != set(was["views"]):
            says.append("other moments, or other views")
        else:
            far = lambda a, b: np.abs(np.array(a, float) - np.array(b, float)).max() > 0.01
            stand = {b for one, other in zip(told["frames"], was["frames"]) for b in one["places"] if b not in other["places"] or far(one["places"][b], other["places"][b])}
            if stand:
                says.append(f"stands elsewhere: {', '.join(sorted(stand))}")
            views = {v for v in told["views"] if told["views"][v] != was["views"][v] or any(far(one["eyes"][v], other["eyes"][v]) for one, other in zip(told["frames"], was["frames"]))}
        says = list(dict.fromkeys(says))
        again += bool(says or views)
        print(f"{piece:24} " + (f"again, all views: {'; '.join(says)}" if says else f"again, only the view of: {', '.join(sorted(views))}" if views else "as it would be drawn now"))
    print(f"{again} of {len(there)} pieces have to be drawn again. Not told here: a motion that would run otherwise by now, after a change of the programs, a holder or the base plate")
    return again


def try_it(only=None):
    """Each piece in a row, four moments of it, with the cameras' pictures where the film has them."""
    import mujoco
    from PIL import Image
    import compose
    import meshes
    import scene
    import solids
    from tool_change import place, scene as room
    m, d = room()
    wide, high = 960, 540
    m.vis.global_.offwidth, m.vis.global_.offheight = wide, high
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(("fixed camera", "front camera", "filament path")):
            m.geom_rgba[g, 3] = 0.0
    pieces = [p for p in PIECES if not only or p.startswith(only)]
    sheet, views = Image.new("RGB", (4 * wide, len(pieces) * high), "white"), scene.views(m)
    laid = [(since, meshes.triangles(solids.step(PIPE / file), 0.5, 0.6).reshape(-1, 3).mean(axis=0)) for since, file in bands().values()] if (PIPE / "bands.json").exists() else []

    def plastic(renderer, rows, i):
        """The bands that are there by then, as plain balls."""
        for since, middle in laid if "printed_s" in rows else ():
            if since <= rows["printed_s"][i]:
                g = renderer.scene.geoms[renderer.scene.ngeom]
                mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_SPHERE, np.full(3, 0.02), middle / 1000, np.eye(3).ravel(), np.array([.95, .42, .08, 1], np.float32))
                renderer.scene.ngeom += 1
    w, hs, places = compose.small([q["size"] for v, q in views.items() if v != scene.OUTSIDE], wide, high, True)
    big, small = mujoco.Renderer(m, high, wide, max_geom=20000), {h: mujoco.Renderer(m, h, w, max_geom=20000) for h in set(hs)}
    for y, piece in enumerate(pieces):
        rows, shown = moments(piece)
        for x, k in enumerate(np.linspace(0, len(shown) - 1, 5).astype(int)[[0, 1, 2, 3]] if len(shown) > 4 else shown):
            i = shown[k]
            place(m, d, [rows[f"J{n}_deg"][i] for n in range(1, 7)], int(rows["tool"][i]), float(rows["ring_deg"][i]))
            mujoco.mj_comPos(m, d)
            mujoco.mj_camlight(m, d)
            m.vis.global_.fovy = EYE[4]
            big.update_scene(d, scene.drawn_film.camera(*eye(piece, k / max(1, len(shown) - 1))))
            plastic(big, rows, i)
            whole = Image.fromarray(big.render())
            for at, h, view in zip(places, hs, [v for v in views if v != scene.OUTSIDE]):
                small[h].update_scene(d, view)
                plastic(small[h], rows, i)
                whole.paste(Image.fromarray(small[h].render()), at)
            sheet.paste(whole, (x * wide, y * high))
    sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
    sheet.save(FILM / "try.png")
    print(FILM / "try.png", sheet.size)


def said(fast):
    return fast if isinstance(fast, str) else "At the arm's own speed" if fast == 1 else f"{fast} times as fast as the arm"


def film(out, only=""):
    """The pieces joined, and beside that a film from each view alone."""
    import subprocess
    import imageio_ffmpeg
    import compose
    import job
    joins()
    there = [p for p in PIECES if p.startswith(only) and (FILM / p / "pictures").exists()]
    job.joined({FILM / p: (PIECES[p][0], PIECES[p][1] + (". " if PIECES[p][1] else "") + said(PIECES[p][2])) for p in there}, FILM, out)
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
    if what in ("run", "pipe", "things"):
        {"run": run, "pipe": pipe, "things": things}[what]()
    elif what == "try":
        try_it(*more[:1])
    elif what == "scene":
        frames(*more[:1])
    elif what == "older":
        return 1 if older() else 0
    elif what == "film" and more:
        film(Path(more[0]).resolve(), *more[1:2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
