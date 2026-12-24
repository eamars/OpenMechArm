"""Ten shells in a printed block, each under its own funnel: where they stand, their shapes for the simulator, and what a kernel has fallen into.

    python sim/apps/shell_tray.py               pours a cup of powder over some of the funnels and counts where it ends. The cup moves as in trickler.py,
                                                but on its own, without the arm
    python sim/apps/shell_tray.py write         writes the two printed parts and a shell as STEP files to out/shells/parts

    python sim/apps/shell_tray.py find          finds the block by three touches, says how well, and checks the arm's motions for it
    python sim/apps/shell_tray.py find --out=out/shells     writes them for sim/apps/film.py as well, with the tool changes of the powder job

Sizes and place: shell_tray.toml, next to this file. It is a proposal: nothing of it is printed.

For other programs:
    assets()        meshes: MuJoCo's XML for the top level (tool_change.scene's and model.load_model's `extra`)
    xml(lid=True)   the block with its shells, to stand on the bench. What is seen are the drawn shapes; what touches are walls powder can run down
    found()         ten Shell(number, x, y, rim, mouth) as the arm found them by touch: the axis in the arm's frame, the height of the funnel's rim
                    and of the shell's mouth. What the arm does goes by these.
                    1 to 5 are the row nearer to the arm, 6 to 10 the one behind; 1 and 6 are at the smallest angle round J1
    SHELLS          the same ten where they really stand: only for looking and counting
    where(points)   for each point (n x 3, mm): 1 to 10 in that shell, 11 to 20 in the funnel over it, 0 elsewhere
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import tomllib
from collections import namedtuple
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import model as arm_model  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
PLACE, FIND, TRAY, FUNNEL, SHELL = (CFG[k] for k in ("place", "find", "tray", "funnel", "shell"))
PARTS = REPO / "out" / "shells" / "parts"
PRINT, BRASS = "0.30 0.33 0.38 1", "0.86 0.66 0.27 0.45"        # the shells can be looked into: their filling is what this is about
LID = "0.93 0.55 0.13 0.35"
MOUTH = TRAY["plate"] + SHELL["long"]                           # heights
THROAT = MOUTH + FUNNEL["over"]
RIM = THROAT + FUNNEL["high"]
SIDES = 16                      # flat pieces round a funnel
TOUCHED = 'group="3" mass="0"'

Shell = namedtuple("Shell", "number x y rim mouth")


def cells():
    """The ten axes in the block's own frame: x across the way the arm reaches, to its right; y away from it."""
    p = TRAY["pitch"]
    return [(((TRAY["in_a_row"] - 1) / 2 - k) * p, (r - (TRAY["rows"] - 1) / 2) * p) for r in range(TRAY["rows"]) for k in range(TRAY["in_a_row"])]


def expected():
    """The block's place on the bench as the arm expects it: (origin, its x and y in the arm's frame)."""
    a = math.radians(PLACE["bearing"])
    away, across = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
    return PLACE["radius"] * away, across, away


def frame():
    """The same as it really stands."""
    o, x, y = expected()
    t = math.radians(PLACE["turned"])
    return o + PLACE["off"][0] * x + PLACE["off"][1] * y, math.cos(t) * x + math.sin(t) * y, math.cos(t) * y - math.sin(t) * x


def _places(o, x, y):
    return [Shell(i, *(o + a * x + b * y).round(3).tolist(), RIM, MOUTH) for i, (a, b) in enumerate(cells(), 1)]


SHELLS = _places(*frame())


def where(points):
    p = np.atleast_2d(np.asarray(points, float))
    o, x, y = frame()
    flat = np.column_stack([(p[:, :2] - o) @ x, (p[:, :2] - o) @ y])
    out, half = np.zeros(len(p), int), TRAY["pitch"] / 2
    for i, c in enumerate(cells(), 1):
        off = np.abs(flat - c)
        inside = (np.hypot(*off.T) < SHELL["body"][0] / 2) & (p[:, 2] < MOUTH) & (p[:, 2] > TRAY["plate"])
        above = (off.max(axis=1) < half) & (p[:, 2] >= MOUTH) & (p[:, 2] < RIM + 1)
        out[inside], out[above] = i, 10 + i
    return out


# ---- the drawn shapes

def drawn():
    """Base, lid and one shell as solids of the CAD kernel, in the block's own frame; the shell on its own axis, standing on 0."""
    import solids
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    cyl, box = solids.cylinder, solids.box
    fuse, cut, both = (lambda a, b, f=f: f(a, b).Shape() for f in (BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut, BRepAlgoAPI_Common))
    cone = lambda x, y, z0, r0, z1, r1: BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r0, r1, z1 - z0).Shape()
    t, f, s = TRAY, FUNNEL, SHELL
    half = t["pitch"] / 2
    wide, deep = t["in_a_row"] * half + f["wall"] / 2, t["rows"] * half + f["wall"] / 2
    px, py, thick = t["posts"]
    posts = [(a * px, b * py) for a in (-1, 1) for b in (-1, 1)]
    top = THROAT + 20.0                                     # the posts end in sockets under the lid
    pocket = s["foot"] + t["air"]

    base = box([-px - 14, -py - 1, 0], [px + 14, py + 1, t["plate"]])
    for x, y in cells():
        base = fuse(base, cyl([x, y, 0], [x, y, t["plate"] + t["pocket"]], pocket + 2 * t["wall"]))
    base = fuse(base, box([-wide + 12, -half - 5, 0], [wide - 12, -half + 5, t["plate"]]))
    base = fuse(base, box([-wide + 12, half - 5, 0], [wide - 12, half + 5, t["plate"]]))
    for x, y in cells():
        base = cut(base, cyl([x, y, t["plate"]], [x, y, t["plate"] + t["pocket"] + 1], pocket))
    for x, y in posts:
        base = fuse(base, cyl([x, y, 0], [x, y, top], thick))

    steep = math.tan(math.radians(f["slope"]))
    far = half * math.sqrt(2) + 2
    out = f["wall"] / math.sin(math.radians(f["slope"]))     # the wall, measured level
    lid = None
    r0 = f["throat"] / 2
    z1 = THROAT + (far - r0) * steep
    block = box([-wide, -deep, THROAT - f["skirt"][1]], [wide, deep, RIM])
    for x, y in cells():
        cell = box([x - half - 1, y - half - 1, THROAT - f["skirt"][1]], [x + half + 1, y + half + 1, RIM])
        body = fuse(both(cone(x, y, THROAT, r0 + out, z1, far + out), cell), cyl([x, y, THROAT - f["skirt"][1]], [x, y, THROAT + 1], f["skirt"][0] + 2 * f["wall"]))
        lid = body if lid is None else fuse(lid, body)
    for x, y in posts:
        lid = fuse(lid, both(cyl([x, y, THROAT + 8], [x, y, RIM], thick + 6), block))
    inner = half - f["wall"] / 2
    for x, y in cells():
        lid = cut(lid, both(cone(x, y, THROAT, r0, z1, far), box([x - inner, y - inner, THROAT - 1], [x + inner, y + inner, RIM + 1])))
        lid = cut(lid, box([x - inner, y - inner, min(z1, RIM) - .01], [x + inner, y + inner, RIM + 1])) if z1 < RIM else lid
        lid = cut(lid, cyl([x, y, THROAT - 1], [x, y, THROAT + .1], f["throat"]))
        lid = cut(lid, cyl([x, y, THROAT - f["skirt"][1] - 1], [x, y, THROAT - f["over"]], f["skirt"][0]))
        lid = cut(lid, cone(x, y, THROAT - f["skirt"][1] - .01, f["skirt"][0] / 2 + f["skirt"][2], THROAT - f["skirt"][1] + f["skirt"][2], f["skirt"][0] / 2))
    for x, y in posts:
        lid = cut(lid, cyl([x, y, THROAT], [x, y, top], thick + 0.6))

    (d0, d1, z_sh), (neck, z_neck), (bore, mouth, floor) = s["body"], s["neck"], s["inside"]
    shell = fuse(fuse(cone(0, 0, 0, d0 / 2, z_sh, d1 / 2), cone(0, 0, z_sh, d1 / 2, z_neck, neck / 2)), cyl([0, 0, z_neck], [0, 0, s["long"]], neck))
    hollow = fuse(fuse(cyl([0, 0, floor], [0, 0, z_sh], bore), cone(0, 0, z_sh, bore / 2, z_neck, mouth / 2)), cyl([0, 0, z_neck], [0, 0, s["long"] + 1], mouth))
    return {"base": base, "lid": lid, "shell": cut(shell, hollow)}


@lru_cache
def _kept():
    """The drawn shapes as triangles' files, made again when the sizes change."""
    import meshes
    key = hashlib.sha256((repr(CFG) + Path(__file__).read_text(encoding="utf-8").split("def drawn")[1].split("@lru_cache")[0]).encode()).hexdigest()[:12]
    files = {n: PARTS / f"{key}, {n}.stl" for n in ("base", "lid", "shell")}
    if not all(f.exists() for f in files.values()):
        PARTS.mkdir(parents=True, exist_ok=True)
        for n, s in drawn().items():
            meshes.write_stl(files[n], meshes.triangles(s, .08, .25))
    return files


# ---- for the simulator

def _v(values, scale=.001):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _funnel_pieces():
    """The flat pieces round one funnel, about its axis, each as the corners of a convex plate: from the throat up its slope to the square's edge.
    Each reaches a little past its neighbours, behind their faces: a kernel squeezes in between plates that only meet."""
    r0, half, steep = FUNNEL["throat"] / 2, TRAY["pitch"] / 2 - FUNNEL["wall"] / 2, math.tan(math.radians(FUNNEL["slope"]))
    for k in range(SIDES):
        ends = [2 * math.pi * (k + e) / SIDES for e in (0, 1)]
        corners = []
        for low, deep in ((True, FUNNEL["over"] - 0.1), (False, 8.0)):
            a, b = (np.array([r * math.cos(e), r * math.sin(e), (r - r0) * steep]) for e in ends
                    for r in [r0 if low else half / max(abs(math.cos(e)), abs(math.sin(e)))])
            past = 1.5 * (b - a) / np.linalg.norm(b - a)
            corners += [a - past, b + past, a - past - [0, 0, deep], b + past - [0, 0, deep]]
        yield np.array(corners)


def assets():
    text = "".join(f'<mesh name="tray_{n}" file="{f.as_posix()}" scale=".001 .001 .001" inertia="shell"/>\n' for n, f in _kept().items())
    text += "".join(f'<mesh name="funnel_{k}" vertex="{_v(c.ravel())}" inertia="convex"/>\n' for k, c in enumerate(_funnel_pieces()))
    return f"<asset>\n{text}</asset>\n"


def _tube(name, z0, z1, inside, thick=2.5, sides=12):
    """A round wall for powder: thicker than it is drawn, so that no kernel goes through it in one step."""
    r = inside / 2 + thick / 2
    wide = (inside / 2 + thick) * math.tan(math.pi / sides)
    return "".join(f'<geom name="{name} {k}" type="box" pos="{_v([r * math.cos(a), r * math.sin(a), (z0 + z1) / 2])}" euler="0 0 {a:.6f}" '
                   f'size="{_v([thick / 2, wide, (z1 - z0) / 2])}" {TOUCHED}/>\n' for k, a in enumerate(2 * math.pi * k / sides for k in range(sides)))


def xml(lid=True):
    o, x, y = frame()
    t, half = TRAY, TRAY["pitch"] / 2
    px, py, thick = t["posts"]
    text = f'<geom name="shell tray, base" type="mesh" mesh="tray_base" rgba="{PRINT}" {arm_model.SEEN}/>\n'
    wide, deep = t["in_a_row"] * half, t["rows"] * half
    text += f'<geom name="shell tray, floor" type="box" pos="{_v([0, 0, t["plate"] / 2])}" size="{_v([wide - 11, py + 1, t["plate"] / 2])}" {TOUCHED}/>\n'
    text += "".join(f'<geom name="shell tray, post {i}" type="cylinder" fromto="{_v([a * px, b * py, 0])} {_v([a * px, b * py, THROAT + 20])}" size="{thick / 2000:.6g}" {TOUCHED}/>\n'
                    for i, (a, b) in enumerate(((a, b) for a in (-1, 1) for b in (-1, 1)), 1))
    if lid:
        text += f'<geom name="shell tray, lid" type="mesh" mesh="tray_lid" rgba="{LID}" {arm_model.SEEN}/>\n'
        w = FUNNEL["wall"] / 2
        low = THROAT + (half - FUNNEL["throat"] / 2) * math.tan(math.radians(FUNNEL["slope"])) - 4
        for k in range(t["in_a_row"] + 1):
            text += f'<geom name="shell tray, wall across {k}" type="box" pos="{_v([(k * 2 * half) - wide, 0, (low + RIM) / 2])}" size="{_v([w, deep + w, (RIM - low) / 2])}" {TOUCHED}/>\n'
        for k in range(t["rows"] + 1):
            text += f'<geom name="shell tray, wall along {k}" type="box" pos="{_v([0, (k * 2 * half) - deep, (low + RIM) / 2])}" size="{_v([wide + w, w, (RIM - low) / 2])}" {TOUCHED}/>\n'
    (bore, mouth, floor), stands = SHELL["inside"], t["plate"]
    for i, (a, b) in enumerate(cells(), 1):
        text += f'<body name="shell {i}" pos="{_v([a, b, 0])}">\n'
        text += f'<geom name="shell {i}" type="mesh" mesh="tray_shell" pos="{_v([0, 0, stands])}" rgba="{BRASS}" {arm_model.SEEN}/>\n'
        text += f'<geom name="shell {i}, floor" type="cylinder" fromto="{_v([0, 0, stands])} {_v([0, 0, stands + floor])}" size="{SHELL["foot"] / 2000:.6g}" {TOUCHED}/>\n'
        text += _tube(f"shell {i}, body", stands + 1, stands + SHELL["body"][2], bore) + _tube(f"shell {i}, neck", stands + SHELL["body"][2], MOUTH, mouth)
        if lid:
            text += _tube(f"funnel {i}, skirt", THROAT - FUNNEL["skirt"][1], THROAT, FUNNEL["skirt"][0])
            text += "".join(f'<geom name="funnel {i}, side {k}" type="mesh" mesh="funnel_{k}" pos="{_v([0, 0, THROAT])}" {TOUCHED}/>\n' for k in range(SIDES))
        text += "</body>\n"
    return f'<body name="shell tray" pos="{_v([*o, 0])}" xyaxes="{x[0]:.6f} {x[1]:.6f} 0 {y[0]:.6f} {y[1]:.6f} 0">\n{text}</body>\n'


def outline_xml():
    """Where the arm expects the block, as a line on the bench. Only to be seen."""
    o, x, y = expected()
    wide, deep, line = TRAY["in_a_row"] * TRAY["pitch"] / 2, TRAY["rows"] * TRAY["pitch"] / 2, 1.0
    sides = [([0, s * deep, 0.3], [wide + line, line, 0.3]) for s in (-1, 1)] + [([s * wide, 0, 0.3], [line, deep + line, 0.3]) for s in (-1, 1)]
    text = "".join(f'<geom name="expected place, side {i}" type="box" pos="{_v(p)}" size="{_v(h)}" rgba="0.15 0.45 0.85 1" mass="0" {arm_model.SEEN}/>\n' for i, (p, h) in enumerate(sides, 1))
    return f'<body name="expected place" pos="{_v([*o, 0])}" xyaxes="{_v([*x, 0, *y, 0], 1)}">\n{text}</body>\n'


# ---- finding it by touch

BALL = 1.0                      # the touch probe's ball, its radius


def touches():
    """The three ways on which the ball looks for the lid: (its middle at the beginning, the direction), in the arm's frame."""
    o, x, y = expected()
    half, wide, deep = TRAY["pitch"] / 2, TRAY["in_a_row"] * TRAY["pitch"] / 2 + FUNNEL["wall"] / 2, TRAY["rows"] * TRAY["pitch"] / 2 + FUNNEL["wall"] / 2
    far = [-deep - BALL - FIND["from"], wide + BALL + FIND["from"]]
    ends = [(-(wide - half), far[0], y), (wide - half, far[0], y), (far[1], -half, -x)]
    return [(np.array([*(o + a * x + b * y), RIM - FIND["below_rim"]]), np.array([*way, 0.0])) for a, b, way in ends]


@lru_cache
def touched():
    """How far the ball goes on each of the three ways until it meets the lid as it really stands, mm."""
    import mujoco
    text = f"""<mujoco><compiler angle="radian"/>{assets()}<worldbody>{xml()}
<body name="ball"><freejoint/><geom name="ball" type="sphere" size="{BALL / 1000}"/></body></worldbody></mujoco>"""
    m = mujoco.MjModel.from_xml_string(text)
    d = mujoco.MjData(m)

    def meets(p):
        d.qpos[:3] = p / 1000
        mujoco.mj_kinematics(m, d)
        mujoco.mj_collision(m, d)
        return any(c.dist < 0 for c in d.contact[:d.ncon])
    out = []
    for start, way in touches():
        free = next((s for s in np.arange(0, FIND["within"], 0.5) if meets(start + (s + 0.5) * way)), None)
        if free is None or meets(start):
            raise RuntimeError(f"the probe does not find the block on its way from {start.round()} mm")
        hit = free + 0.5
        while hit - free > 0.001:
            middle = (free + hit) / 2
            free, hit = (free, middle) if meets(start + middle * way) else (middle, hit)
        out.append(hit)
    return out


@lru_cache
def found_frame():
    """The block's place worked out from the three touches alone, and from the lid's size: as frame()."""
    a, b, c = (start[:2] + s * way[:2] for (start, way), s in zip(touches(), touched()))
    x = (b - a) / np.linalg.norm(b - a)
    y = np.array([-x[1], x[0]])
    wide, deep = TRAY["in_a_row"] * TRAY["pitch"] / 2 + FUNNEL["wall"] / 2 + BALL, TRAY["rows"] * TRAY["pitch"] / 2 + FUNNEL["wall"] / 2 + BALL
    return (c @ x - wide) * x + (a @ y + deep) * y, x, y


def found():
    return _places(*found_frame())


def find():
    """The arm's motion for it, and what the film looks at: to each side until it touches; then the probe points into the funnels of shells 1 and 10."""
    import tool_change as tc
    long, high = tc.TIP[2][2, 3] - BALL, RIM + FIND["over"]
    at = lambda p: tc.face_pose(math.degrees(math.atan2(p[1], p[0])), math.hypot(p[0], p[1]), p[2] + long)
    m = tc.Motion(tc.REST_DEG, 2)

    def to(point, speed, kind="travel", even=False):
        a = (m.pose @ [0, 0, long, 1])[:3]
        m.way(lambda s: at(a + s * (np.asarray(point, float) - a)), float(np.linalg.norm(point - a)), speed, kind, even)
    first = True
    for (start, way), far in zip(touches(), touched()):
        over = np.array([*start[:2], high])
        if first:
            m.joints(np.degrees(tc.solve(at(over))))
        else:
            to(over, tc.LEVEL["travel"])
        first = False
        to(start, tc.MOVE["slide"])
        to(start + far * way, FIND["speed"], "touch", even=True)
        m.wait(tc.LEVEL["stay"], "touch")
        off = start + (far - FIND["back"]) * way
        to(off, FIND["away"], "touch")
        to(np.array([*off[:2], high]), tc.MOVE["slide"])
    for number in (10, 1):
        s = found()[number - 1]
        to(np.array([s.x, s.y, high]), tc.LEVEL["travel"])
        to(np.array([s.x, s.y, s.rim + 2]), tc.MOVE["slide"])
        m.wait(0.6)
        to(np.array([s.x, s.y, high]), tc.MOVE["slide"])
    return m.joints(tc.REST_DEG)


def look_over(seconds=10.0):
    """The arm at rest, and the point the film looks at: along the front row and back along the other."""
    import tool_change as tc
    m = tc.Motion(tc.REST_DEG, 0).wait(seconds)
    way = np.array([[s.x, s.y, s.mouth] for s in (SHELLS[0], SHELLS[4], SHELLS[9], SHELLS[5])])
    share = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    where_ = tc.smooth(np.linspace(0, 1, len(m.rows))) * share[-1]
    return m, np.column_stack([np.interp(where_, share, way[:, k]) for k in range(3)])


def pieces():
    """The powder job's motions that are not the powder's: name -> (motion, further columns and keys for the film)."""
    import tool_change as tc
    film = lambda caption, **more: dict(scene=np.array("trickler"), caption=np.array(caption), **more)
    (seen, look), finding = look_over(), find()
    ball = np.array([(tc.ARM.fk(np.radians(q)) @ tc.TIP[2])[:3, 3] for q in finding.rows])
    return {"take touch probe": (tc.take(2), film("The arm takes the touch probe")),
            "find the block": (finding, film("Three touches tell where the shells stand. Blue: where they were expected", look_at_mm=ball)),
            "put back touch probe": (tc.let_go(2), film("The probe goes back")),
            "take gripper": (tc.take(3), film("The arm takes the gripper")),
            "put back gripper": (tc.let_go(3), film("The gripper goes back")),
            "the filled shells": (seen, film("Ten shells charged", look_at_mm=look, view=np.array("close")))}


def _piece(name, skin, out):
    import tool_change as tc
    import trickler
    motion_, film = pieces()[name]
    ball = {tuple(sorted(("touch probe, tip", f"shell tray, wall {w}"))) for w in ("along 0", f"across {TRAY['in_a_row']}", "across 0")}
    wrong, facts = tc.check(motion_, name, skin, trickler.scene, ball)
    return name, wrong, facts, tc.save(motion_, name, {**facts, "wrong": wrong}, out, **film) if out else ""


def find_all(skin="seen", out=None):
    from concurrent.futures import ProcessPoolExecutor
    (o, x, _), (o1, x1, _), (o2, _, _) = frame(), found_frame(), expected()
    turn = lambda a, b: math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b))
    miss = max(math.dist(a[1:3], b[1:3]) for a, b in zip(found(), SHELLS))
    print(f"Found by touch: the block stands {math.dist(o1, o2):.1f} mm from where the arm expected it and is turned by {turn(expected()[1], x1):.1f} degrees. "
          f"The worst of the ten shells is found to {miss:.2f} mm; without looking for them it would have been "
          f"{max(math.dist(a[1:3], b[1:3]) for a, b in zip(_places(*expected()), SHELLS)):.0f}")
    names, bad = list(pieces()), miss > 0.5
    import trickler
    trickler.scene()                                    # makes the shapes' files once, before several want them
    with ProcessPoolExecutor(5) as pool:
        for name, wrong, facts, file in pool.map(_piece, names, [skin] * len(names), [out] * len(names)):
            bad = bad or bool(wrong)
            print(f"{name}: {facts['seconds']} s. {'; '.join(wrong) or 'Nothing touches'}; nearest {facts['nearest_mm']} mm"
                  f"{' (' + facts['nearest'] + ')' if facts['nearest'] else ''}. {file}", flush=True)
    return 1 if bad else 0


# ---- trying it

def pour(number, count=200):
    """One cup poured over one funnel: where its powder ends, as {place of where(): kernels}, with -1 for what stayed in the cup;
    and how near the stream came to the funnel's edge where it fell past the rim, mm: on the far side, on the near side, sideways."""
    import motion
    import mujoco
    import shapes
    import trickler as job
    shell = SHELLS[number - 1]
    centre, bearing = np.array([shell.x, shell.y]), math.degrees(math.atan2(shell.y, shell.x))
    side = job.POUR["side"] * np.array([math.sin(math.radians(bearing)), -math.cos(math.radians(bearing))])
    rim = centre - (job.POUR["lead"] + job.CUP_R) * side
    upright = motion.upright_poses([[*rim, job.pour_start_z(shell.rim)]], [bearing])[0]

    def cup_pose(angle):
        p = job.tilted(upright, angle)
        turn = np.column_stack([p[:3, 2], -p[:3, 1], p[:3, 0]])                 # the cup's own axes: up its height is z
        quat = np.zeros(4)
        mujoco.mju_mat2Quat(quat, turn.ravel())
        return (p[:3, 3] - job.CUP["height"] * p[:3, 0]) / 1000, quat

    size, low = job.POWDER["diameter"], upright[:3, 3] - [0, 0, job.CUP["height"] - job.CUP["wall"] - 0.5]
    reach, pitch, grains = job.CUP_R - job.CUP["wall"] - size, size * 1.15, []
    for layer in range(99):
        for a in np.arange(-reach, reach, pitch):
            grains += [low + [a, b, size * (0.7 + 1.1 * layer)] for b in np.arange(-reach, reach, pitch) if math.hypot(a, b) < reach]
    text = f"""<mujoco><compiler angle="radian"/><option timestep="{job.SIM_STEP}" integrator="implicitfast" solver="CG" cone="elliptic" impratio="10"/>
{assets()}<worldbody><geom name="bench" type="plane" size="2 2 .1"/>{xml()}<body name="cup" mocap="true">{job.cup_shapes([0, 0, 0], [0, 0, 1], [-1, 0, 0])}</body>
{shapes.loose_balls("powder", grains[:count], size)}</worldbody></mujoco>"""
    m = mujoco.MjModel.from_xml_string(text)
    d = mujoco.MjData(m)
    powder = np.array([b for b in range(m.nbody) if m.body(b).name.startswith("powder")])
    for g in range(m.ngeom):
        if m.geom_bodyid[g] in powder:
            m.geom_solref[g], m.geom_priority[g] = [4 * job.SIM_STEP, 1.0], 1
    settle, hold, after = 0.3, job.POUR["hold_seconds"], 1.0
    steps = int((settle + job.POUR["tilt_seconds"] + hold + after) / job.SIM_STEP)
    passed = []
    for i in range(steps):
        part = np.clip((i * job.SIM_STEP - settle) / job.POUR["tilt_seconds"], 0, 1)
        d.mocap_pos[0], d.mocap_quat[0] = cup_pose(job.POUR["tilt"] * (3 * part ** 2 - 2 * part ** 3))
        above = d.xpos[powder, 2] * 1000 > shell.rim
        mujoco.mj_step(m, d)
        for p in d.xpos[powder[above & (d.xpos[powder, 2] * 1000 <= shell.rim)]] * 1000:
            off = p[:2] - centre
            passed.append([off @ side, off @ [-side[1], side[0]]])
    edge, passed = TRAY["pitch"] / 2 - FUNNEL["wall"] / 2, np.array(passed)
    air = [float(v) for v in (edge - passed[:, 0].max(), edge + passed[:, 0].min(), edge - np.abs(passed[:, 1]).max())]
    at = d.xpos[powder] * 1000
    turn, home = d.xmat[m.body("cup").id].reshape(3, 3), d.xpos[m.body("cup").id] * 1000
    own = (at - home) @ turn
    kept = (np.hypot(own[:, 0], own[:, 1]) < job.CUP_R) & (own[:, 2] > 0) & (own[:, 2] < job.CUP["height"])
    ends = np.where(kept, -1, where(at))
    return number, {int(k): int((ends == k).sum()) for k in np.unique(ends)}, air


def main():
    if sys.argv[1:2] == ["find"]:
        return find_all("touched" if "--skin" in sys.argv else "seen", next((a.partition("=")[2] for a in sys.argv if a.startswith("--out=")), None))
    if sys.argv[1:2] == ["write"]:
        from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
        PARTS.mkdir(parents=True, exist_ok=True)
        for n, s in drawn().items():
            file = STEPControl_Writer()
            file.Transfer(s, STEPControl_AsIs)
            file.Write(str(PARTS / f"{n}.step"))
            print(PARTS / f"{n}.step")
        return 0
    from concurrent.futures import ProcessPoolExecutor
    _kept()                                             # made once, before several read it
    bad = 0
    with ProcessPoolExecutor(4) as pool:
        for number, ends, air in pool.map(pour, (1, 3, 5, 8)):
            wrong = sum(n for k, n in ends.items() if 1 <= k <= 10 and k != number)
            bad += wrong
            print(f"shell {number}: {ends.get(number, 0)} kernels in it, {ends.get(10 + number, 0)} left in its funnel, {wrong} in another shell, "
                  f"{sum(n for k, n in ends.items() if k > 10 and k != 10 + number)} in another funnel, {ends.get(0, 0)} beside, {ends.get(-1, 0)} still in the cup; "
                  f"the stream kept {min(air):.0f} mm from the funnel's edge", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
