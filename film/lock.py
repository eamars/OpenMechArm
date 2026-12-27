"""How a tool is locked in and out at its holder, seen close: the drawn parts, moved as the simulated arm moves them. For docs/tool-change.md.

    python film/lock.py run             the arm puts a tool back and takes it, in the simulator with its control board: every movement at the holder is written down. The page's pictures have the hotend's, the films the touch probe's
    python film/lock.py scene           the parts as blocks for Fusion, whole and cut open, and where each stands in every picture; film/film_fusion.py draws them
    python film/lock.py pictures        the page's pictures out of Fusion's, with names and figures, to docs/pictures/tool-change/
    python film/lock.py films           two films, to out/film/
    python film/lock.py ring            what the drawn ring does to the heads at each angle, from its STEP file
    python film/lock.py sums            two of the page's what-ifs that no check has: a grain under a ball, and springs that pull no more

Left out, so that something can be seen: J6 and the wrist above the flange, the tool itself under its plate, the wires, the holder's posts and foot. The films leave out as well what arm/ready.toml does not call ready.
Cut open means: in front, all that lies further out than the middle of the screws, balls and springs is taken away, and the front half of the holder.
Everything stands where the simulator has it (sim/holders.py). It turns the ring but does not lift it: how high the ring lies on the heads comes
from the drawn ring here, `lift`.
"""

from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("film", "sim/apps", "sim", "Software", "CAD", "CAD/bought", "arm")]

import dims as D  # noqa: E402
import mounts  # noqa: E402
import ready  # noqa: E402
import solids  # noqa: E402

OUT = REPO / "out" / "software" / "lock"
SCENE = OUT / "scene"
PICTURES = REPO / "docs" / "pictures" / "tool-change"
FILMS = {"back": REPO / "out" / "film" / "tool-change-putting-back.mp4", "take": REPO / "out" / "film" / "tool-change-taking.mp4"}
FPS = 25
TOOL, FILMED = "hotend", "touch probe"              # whose changes the page's pictures show, and whose the films
FACE_UP = D.FLANGE + D.MOUNT_GAP                    # mm over J6's output: the tool face, the frame everything is in here, z towards the tool
SEAT = FACE_UP - D.STUD_LONG                        # there the heads bear on the ring
BACK = SEAT - D.RING_SEAT                           # the locked ring's back
LOCKED_SPRINGS = D.FLANGE_WALL - BACK - D.RING
SPRINGS = (1.8, 1.55, 1.3, 1.1)                     # mm: how high a stack of three is drawn; each picture takes the nearest
STEEL, RING, TOOL_BLUE, HEAD, POST, SPRING = (0.80, 0.81, 0.83), (0.95, 0.57, 0.12), (0.36, 0.56, 0.80), (0.20, 0.21, 0.24), (0.70, 0.71, 0.74), (0.25, 0.68, 0.32)
ROLLER, BALL, DARK, SWITCH, HOLDER = (0.62, 0.64, 0.68), (0.86, 0.20, 0.20), (0.34, 0.35, 0.40), (0.66, 0.30, 0.78), (0.52, 0.54, 0.57)
GOLD, BOARD = (0.83, 0.68, 0.30), (0.31, 0.49, 0.41)
BESIDE = 2.95                                       # mm further out than the screws' middle: here the ring is cut along the slot for their necks, just beside it
FRONT = (14.0, 166.0)                               # degrees in the frame of the locked tool at its holder, the arm's side in the middle: here it is cut open


# ---- the drawn ring and the heads

@lru_cache
def _ring():
    from OCP.gp import gp_Lin
    probe = solids.Probe(solids.step(REPO / "CAD" / "wrist" / "lock-ring.step"))
    along = solids.direction(np.array(mounts.on_flange(0, 0, 1.0)) - np.array(mounts.on_flange(0, 0, 0.0)))

    def back(r, angle):
        """mm over J6's output: the locked ring's back at this place. None where it is open."""
        probe._ray.Perform(gp_Lin(solids.pnt(mounts.on_flange(r, angle, -5.0)), along), 0, 30)
        n = probe._ray.NbPnt()
        return min(probe._ray.WParameter(i) for i in range(1, n + 1)) - 5.0 if n else None
    return back


UNDER = [(r, a) for r in (2.95, 3.4, 3.9, 4.49) for a in np.radians(np.arange(0, 360, 5))]        # places under a head, beside the slot for its neck


def bears(turned, stud=D.MOUNT_STUDS[0]):
    """The highest place of the ring's back under this head, as if it were locked: mm over J6's output. None: nothing of the ring is under it, the head can leave."""
    under = []
    for r, a in UNDER:
        x, y = D.MOUNT_AT + r * math.cos(a), r * math.sin(a)
        under.append(_ring()(math.hypot(x, y), stud - turned + math.degrees(math.atan2(y, x))))
    under = [u for u in under if u is not None]
    return min(under) if under else None


@lru_cache
def _lifts():
    at = np.arange(-D.MOUNT_TURN - 0.5, 1.01, 0.25)
    rest = D.SPRING_POST_END - BACK                 # the washers stop it there
    return at, np.array([rest if (b := bears(t)) is None else max(SEAT - b, rest) for t in at])


def lift(turned):
    """mm the ring lies further towards the tool than when it is locked, on the heads of a tool that sits: against the springs above zero, on its washers at -0.5."""
    return float(np.interp(turned, *_lifts()))


# ---- the run

def _runs(way, tool):
    import change_check as checks
    from holders import tool_change
    there = checks.ready(tool, on=way == "back")
    home, d, rows = np.linalg.inv(tool_change.holder_at(tool)), there.data, []
    change = checks.changes.Change(there.board.link, None if way == "back" else tool)

    def pose(b):
        p = np.eye(4)
        p[:3, :3], p[:3, 3] = d.xmat[b].reshape(3, 3), d.xpos[b] * 1000
        return home @ p @ tool_change.FACE

    def look():
        flange = pose(there.link)
        if np.linalg.norm(flange[:3, 3] - [0, 0, D.HOLDER_FACE]) < 200:
            rows.append({"t": there.arm.clock.now, "flange": flange, "tool": pose(there.body), "ring": there.ring, "locked": there.locked, "torque": abs(there.arm.motors[5].torque),
                         "power": bool(there.board.own.mount.power), "j6": there.arm.angles()[5]})
    there.arm.clock.every(0.005, look)
    while not (change.done or change.failed):
        change.tick()
        there.arm.clock.run(0.005)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(OUT / f"{tool}, {way}.npz", **{k: np.array([r[k] for r in rows]) for k in rows[0]})
    return f"{tool}, {way}: {'done' if change.done else change.failed}, {len(rows)} rows"


def run():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        print("\n".join(pool.map(_runs, *zip(*[(way, tool) for tool in (TOOL, FILMED) for way in FILMS]))))
    return 0


class Run:
    """One way of a change, by the moments that matter in it."""

    def __init__(self, way, tool=TOOL):
        rows = np.load(OUT / f"{tool}, {way}.npz")
        self.way, self.rows = way, {k: rows[k] for k in rows.files}
        self.t, self.ring = self.rows["t"], self.rows["ring"]
        self.at, self.up = self.rows["flange"][:, :3, 3], self.rows["flange"][:, 2, 3] - D.HOLDER_FACE      # the flange; how far it is over where it is on a tool that lies
        self.before = np.abs(self.at[:, 0]) < 1.0                           # straight before the holder, on the way in or out

    def when(self, good, after=0.0):
        """The first moment from `after` on at which this is so."""
        return float(self.t[np.nonzero(good & (self.t >= after))[0][0]])

    def row(self, t):
        return int(np.abs(self.t - t).argmin())


# ---- the parts

def _here(shape):
    from holders import tool_change
    return solids.placed(shape, np.linalg.inv(tool_change.FACE)[:3])


def on(r, angle, high):
    """A place at the mount, in the tool face's frame: high over J6's output."""
    a = math.radians(angle)
    return np.array([r * math.cos(a), r * math.sin(a), high - FACE_UP])


def outside(first, last, r=D.MOUNT_AT):
    """All that lies further out than r between two angles."""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax2
    a = math.radians(first)
    big = BRepPrimAPI_MakeCylinder(gp_Ax2(solids.pnt((0, 0, -60)), solids.direction((0, 0, 1)), solids.direction((math.cos(a), math.sin(a), 0))), 120.0, 120.0, math.radians(last - first)).Shape()
    return solids.cut(big, solids.cylinder((0, 0, -61), (0, 0, 61), 2 * r)) if r else big


def disc_springs(angle, high):
    """Three of them in a row, as high as asked, from the wall backwards: each a cone, its way round the other than its neighbour's."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
    from OCP.gp import gp_Ax1
    big, small, thick, _ = (12.5, 6.2, 0.35, 0.45)
    cone, middle, out = high / D.SPRINGS - thick, on(D.MOUNT_AT, angle, D.FLANGE_WALL), []
    for k in range(D.SPRINGS):
        top, flip = -k * high / D.SPRINGS, k % 2
        inner, outer = (top - cone, top) if flip else (top, top - cone)
        ring = BRepBuilderAPI_MakePolygon()
        for r, z in ((small / 2, inner), (big / 2, outer), (big / 2, outer - thick), (small / 2, inner - thick)):
            ring.Add(solids.pnt(middle + [r, 0, z]))
        ring.Close()
        out.append(BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(ring.Wire()).Face(), gp_Ax1(solids.pnt(middle), solids.direction((0, 0, 1)))).Shape())
    return out


def beside_the_switch(out, side, high):
    """A place in the frame of the switch's angle, out from J6's axis and to the side, in the tool face's frame."""
    a = math.radians(D.SWITCH_AT)
    return np.array([out * math.cos(a) - side * math.sin(a), out * math.sin(a) + side * math.cos(a), high - FACE_UP])


LEVER_TURNS, LEVER_HIGH = (23.6, 5.2), (4.75, 7.75)       # where the lever of the switch turns, in that frame, and between which heights it is (arm/bought.toml)


def lever_out(opened):
    """mm the round end of the switch's lever stands further out than on the ring's round bore, with the ring so many degrees open."""
    import tool_mount
    return float(tool_mount.lever(max(opened, 0.0), 0.0))


def lever_rests():
    """Out from J6's axis and to the side: the lever's round end on the ring's round bore."""
    import tool_mount
    tip, side, _ = tool_mount.SWITCH
    return math.sqrt((D.RING_BORE / 2 - tip) ** 2 - side ** 2), side


def lever():
    """As it stands on the round bore."""
    import tool_mount
    (out, side), (low, high) = lever_rests(), LEVER_HIGH
    a, b = np.array(LEVER_TURNS), np.array([out, side])
    along = (b - a) / np.linalg.norm(b - a)
    strip = solids.box((0, -0.2, 0), (float(np.linalg.norm(b - a)), 0.2, high - low))
    x, y, z = (beside_the_switch(*v, FACE_UP) for v in ((*along,), (-along[1], along[0]), (0, 0)))
    strip = solids.placed(strip, np.column_stack([x, y, (0, 0, 1), beside_the_switch(*a, low)]))
    return [strip, solids.cylinder(beside_the_switch(*b, low), beside_the_switch(*b, high), 2 * tool_mount.SWITCH[0])]


def lever_turned(opened, off=0.0):
    """How the lever has turned on its switch, which stands `off` mm further out than its key sets it."""
    (out, side), (at, beside) = lever_rests(), LEVER_TURNS
    long = math.hypot(out - at, side - beside)
    was, now = math.asin((out - at) / long), math.asin(min((out + lever_out(opened) - at - off) / long, 0.9))
    turn, middle = now - was, beside_the_switch(at, beside, FACE_UP)
    p = np.eye(4)
    p[:2, :2] = [[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]]
    p[:3, 3] = middle - p[:3, :3] @ middle
    return p


def our_board(name):
    """One of the mount's two boards as it is drawn, at its place: colour -> shapes. The pad board's STEP file has no copper, so its pads come from its layout."""
    import re
    import scene as films
    import stamp
    s = next(s for s, _ in solids.bought({"tool plate"}) if s.get("shown") and s["board"][0] == name)
    _, at, axes = s["board"]
    out = {}
    for _, piece, faces in films.leaves(stamp.board(name)):
        out.setdefault(films.main_colour(faces, DARK), []).append(piece)
    if name == "pad-board":
        text = (REPO / "Hardware" / "boards" / name / f"{name}.kicad_pcb").read_text(encoding="utf-8")
        zero = [float(v) for v in re.search(r"\(aux_axis_origin (\S+) (\S+)\)", text).groups()]
        front = max(films.corners(p)[:, 2].max() for pieces in out.values() for p in pieces)
        for wide, x, y in re.findall(r'\(footprint "openmecharm:Contact_(\d+)mm".*?\n\t\t\(at (\S+) (\S+?)\)', text, re.S):
            middle = np.array([float(x) - zero[0], zero[1] - float(y), front])
            out.setdefault(GOLD, []).append(solids.cylinder(middle, middle + [0, 0, 0.05], float(wide)))
    return {colour: [_here(solids.placed(p, np.column_stack([axes, at]))) for p in pieces] for colour, pieces in out.items()}


def made():
    """The blocks: name -> colour -> shapes. Those cut open have ", cut" in their name."""
    import tool_mount
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    drawn = solids.parts()
    of = {s["name"]: [_here(p) for p in pieces] for s, pieces in solids.bought({"tool plate"})}
    named = lambda *starts: [p for n, pieces in of.items() if n.startswith(starts) for p in pieces]
    flange = {STEEL: [_here(drawn["tool flange"])], ROLLER: named("tool mount, seat pin"),
              POST: named("tool mount, washer") + [solids.cylinder(on(D.MOUNT_AT, a, D.SPRING_POST_END - 0.5), on(D.MOUNT_AT, a, D.SPRING_POST_END - 3.0), 5.5) for a in D.MOUNT_SPRINGS], **our_board("contact-block")}
    tool = {TOOL_BLUE: [_here(solids.tool_parts()["tool plate"])], HEAD: named("tool plate, shoulder screw"),
            BALL: [BRepPrimAPI_MakeSphere(solids.pnt(on(D.MOUNT_AT, a, tool_mount.BALL_UP)), D.BALL / 2).Shape() for a in D.MOUNT_SEATS], **our_board("pad-board")}
    ring, screw = _here(drawn["lock ring"]), named("tool plate, shoulder screw 1")
    s = D.MOUNT_STUDS[0]
    beyond, rest = outside(0, 360, D.MOUNT_AT + BESIDE), outside(s + D.MOUNT_TURN / 2 + 50, s + D.MOUNT_TURN / 2 + 310, 0.0)       # of the ring, close: only the piece that one head goes along
    close = {"ring, close": {RING: solids.pieces(solids.cut(solids.cut(ring, beyond), rest))}, "head, close": {HEAD: [p for q in screw for p in solids.pieces(solids.cut(q, beyond))]}}
    whole = {"flange": flange, "bridge": {ROLLER: [_here(drawn["switch bridge"])]}, "switch": {SWITCH: [p for n, pieces in of.items() if n == "lock switch" for p in pieces], ROLLER: [_here(drawn["switch bridge"])]}, "lever": {SWITCH: lever()},
             "ring": {RING: [ring]}, "tool": tool,
             "holder": {HOLDER: [solids.step(REPO / "CAD" / "rack" / "holder-plate.step")]}}
    for high in SPRINGS:
        whole[f"springs {high}"] = {SPRING: [p for a in D.MOUNT_SPRINGS for p in disc_springs(a, high)]}
    turns, still = outside(FRONT[0] - D.MOUNT_TURN, FRONT[1]), outside(*FRONT)          # what turns with J6 is cut open further, so that it stays open in front
    front = solids.box((-200, 0, 0), (200, 200, 400))
    out = dict(whole)
    for name, looks in whole.items():
        off = front if name == "holder" else still if name == "ring" else turns
        out[f"{name}, cut"] = {c: [p for s in shapes for p in solids.pieces(solids.cut(s, off))] for c, shapes in looks.items()}
    return out | close


# ---- the pictures: from where they are seen, and what stands where in each

ABOVE, OPEN, RING_BACK, FLANGE_FRONT, TOOL_BACK, HOLDER_ALONE, HEAD_CLOSE = "above", "cut open", "the ring's back", "the flange's front", "the tool's back", "the holder alone", "one head, close"
VIEWS = {       # what is looked at, from how far, degrees: round the holder from the arm's side on, and up; the angle from the picture's top to its bottom, its size
    ABOVE: ((0.0, 0.0, 176.0), 520.0, 0.0, 52.0, 17.0, (1200, 900)),
    OPEN: ((0.0, 0.0, 192.0), 520.0, 0.0, 7.0, 10.4, (1200, 760)),
    RING_BACK: ((0.0, 0.0, 180.0), 520.0, 0.0, 58.0, 11.5, (1200, 900)),
    FLANGE_FRONT: ((0.0, 0.0, 180.0), 520.0, 0.0, 58.0, 11.5, (1200, 900)),
    TOOL_BACK: ((0.0, 0.0, 184.0), 520.0, 0.0, 52.0, 11.5, (1200, 900)),
    HOLDER_ALONE: ((0.0, -28.0, 170.0), 520.0, 0.0, 52.0, 14.5, (1200, 900)),
    HEAD_CLOSE: (None, 280.0, None, 9.0, 2.7, (1800, 570)),                     # it rides with the ring: beside_the_ring()
}


def eye(view):
    at, far, round_, up, *_ = VIEWS[view]
    a, e = math.radians(round_), math.radians(up)
    return [(np.array(at) + far * np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])).tolist(), list(at), [0.0, 0.0, 1.0]]


def beside_the_ring(ring, lifted):
    """Straight from outside, a little from above, on the middle of the way that a head has along the ring. It does not go along when the ring is lifted in the flange: that is to be seen."""
    _, far, _, up, *_ = VIEWS[HEAD_CLOSE]
    here = lambda r: (np.array(ring) @ [*(on(r, D.MOUNT_STUDS[0] + D.MOUNT_TURN / 2, 4.6) - [0, 0, lifted]), 1.0])[:3]
    at, e = here(D.MOUNT_AT), math.radians(up)
    away = here(D.MOUNT_AT + 1) - at
    return [(at + far * (away * math.cos(e) + np.array([0, 0, math.sin(e)]))).tolist(), at.tolist(), [0.0, 0.0, 1.0]]


def pixels(view, points):
    """Where places in the holder's frame, mm, are in that view's picture."""
    (e, at, up), angle, (wide, high) = eye(view), VIEWS[view][4], VIEWS[view][5]
    ahead = np.array(at) - e
    ahead /= np.linalg.norm(ahead)
    right = np.cross(ahead, up)
    right /= np.linalg.norm(right)
    p = np.atleast_2d(points) - e
    f = high / 2 / math.tan(math.radians(angle) / 2)
    deep = p @ ahead
    return np.column_stack([wide / 2 + f * (p @ right) / deep, high / 2 - f * (p @ np.cross(right, ahead)) / deep])


def places(rows, i):
    """Where the blocks stand in this row of a run, and which springs are seen."""
    from scene import square
    ring, flange = float(rows["ring"][i]), rows["flange"][i].copy()
    flange[:3, :3] = square(flange[:3, :3])
    tool = rows["tool"][i].copy()
    tool[:3, :3] = square(tool[:3, :3])
    a, up = math.radians(ring), lift(ring)
    turn = np.array([[math.cos(a), -math.sin(a), 0, 0], [math.sin(a), math.cos(a), 0, 0], [0, 0, 1, up], [0, 0, 0, 1.0]])
    stands = {"flange": flange, "bridge": flange, "switch": flange, "lever": flange @ lever_turned(-ring), "ring": flange @ turn, "tool": tool, "holder": np.eye(4), **{f"springs {h}": flange for h in SPRINGS}}
    shown = min(SPRINGS, key=lambda h: abs(h - (LOCKED_SPRINGS - up)))
    return ({**{f"{n}{e}": p[:3].tolist() for n, p in stands.items() for e in ("", ", cut")}, "ring, close": stands["ring"][:3].tolist(), "head, close": tool[:3].tolist()},
            [f"springs {h}{e}" for h in SPRINGS if h != shown for e in ("", ", cut")])


def moments(run):
    """The steps of a change by name: at which time of the run each is shown."""
    r, back, over = run, run.way == "back", holds()[0] + 1.1                 # degrees: there the heads are on the edge of their seats
    if back:
        down = r.when(~r.rows["power"] & (r.up < play()[3] + 0.1))          # with its 24 V off, if it had any: the first thing the arm does there
        gone = r.when(~r.rows["locked"])
        return {"in": r.when(r.before & (r.at[:, 1] < 42.0)), "down": down, "latch": r.when(r.ring < -over), "ramp": r.when(r.ring < -21.0), "drop": r.when(r.ring < -29.3, gone), "free": r.when(r.up > 4.7, gone), "up": r.when(r.up > 22.0, gone)}
    sits = r.when(r.up < 0.0)
    shut = r.when(r.ring > 0.3)
    return {"over": r.when(r.up < 22.0), "sits": sits, "ramp": r.when(r.ring > -21.0), "latch": r.when(r.ring > -over), "shut": shut, "up": r.when(r.up > 5.3, shut), "out": r.when(r.at[:, 1] > 42.0, shut)}


def film_times(run):
    """The film's pictures as times of the run, and how many times slower than it each goes: what decides is seen slowly."""
    t, m = run.t, moments(run)
    if run.way == "back":
        first, last = run.when(run.before & (run.at[:, 1] < 72.0)), run.when(run.up > 40.0, m["drop"])
        slow = [(m["down"] - 0.55, m["down"], 3.0), (run.when(run.ring < -0.05, m["down"] + 0.2) - 0.3, m["drop"] + 0.25, 6.0)]
    else:
        first, last = run.when(run.up < 40.0), run.when(run.at[:, 1] > 72.0, m["shut"])
        slow = [(m["sits"] - 0.7, m["sits"], 3.0), (run.when(run.ring > -29.9, m["sits"] + 0.1) - 0.3, m["shut"] + 0.15, 6.0)]
    out, now = [], first
    while now < last:
        times = next((s for a, b, s in slow if a <= now < b), 1.0)
        out.append((now, times))
        now += 1 / FPS / times
    return out


def scene():
    import scene as films
    SCENE.mkdir(parents=True, exist_ok=True)
    blocks, files = made(), {}
    for name, looks in blocks.items():
        files[name] = name.replace(", ", "-").replace(" ", "-") + ".step"
        films.write(SCENE / files[name], name, looks)
    return frames(files)


def frames(files=None):
    """Only where everything stands, for other pictures of the same blocks."""
    old = SCENE / "scene.json"
    files = files or json.loads(old.read_text(encoding="utf-8"))["blocks"]
    kind = lambda n: next((v for v, end in ((OPEN, ", cut"), (HEAD_CLOSE, ", close")) if n.endswith(end)), ABOVE)
    uncut = [n for n in files if kind(n) == ABOVE]
    views = {v: {"folder": v.replace("'", "").replace(",", "").replace(" ", "-"), "angle": math.radians(VIEWS[v][4]), "size": list(VIEWS[v][5]),
                 "without": [n for n in files if kind(n) != (v if v in (OPEN, HEAD_CLOSE) else ABOVE)]} for v in VIEWS}
    twice, unready = ["bridge", "bridge, cut"], [f"{n}{e}" for n in ("switch", "lever") for e in ("", ", cut") if not ready.ready("lock switch")[0]]      # the switch's block has its bridge too
    out, parts = [], {}

    def add(run, t, seen, without=(), **more):
        stands, hidden = places(run.rows, run.row(t))
        close = beside_the_ring(stands["ring"], lift(float(run.ring[run.row(t)])))
        out.append({"t": t, "places": stands, "without": [*hidden, *without], "eyes": {v: close if v == HEAD_CLOSE else eye(v) for v in seen}, "way": run.way, **more})
    runs = {way: Run(way) for way in FILMS}
    for way, run in runs.items():
        parts[way] = len(out)
        for step, t in moments(run).items():
            add(run, t, (ABOVE, OPEN), twice, step=step)
    run = runs["take"]
    parts["named"] = len(out)
    sits = moments(run)["up"]                                               # locked, and up out of the recess
    lies = {n: np.eye(4)[:3].tolist() for n in files}
    for only, view in (("ring", RING_BACK), ("flange", FLANGE_FRONT), ("tool", TOOL_BACK), ("holder", HOLDER_ALONE)):
        shown = ("flange", "switch", "lever") if only == "flange" else (only,)
        add(run, sits, (view,), [n for n in uncut if n not in shown], step=only)
        up = np.eye(4)                                                      # ring and tool as they lie in the holder, their backs up; the flange turned over
        up[:3, :3], up[:3, 3] = np.diag([-1.0, -1.0, 1.0] if only == "flange" else [-1.0, 1.0, -1.0]), [0, 0, 180.0 - (FACE_UP - BACK if only == "ring" else 0)]
        out[-1]["places"] = lies if only == "holder" else {**lies, **{n: up[:3].tolist() for n in shown}}
    for way in FILMS:
        run = Run(way, FILMED)
        parts[f"{way}, film"] = len(out)
        for t, slower in film_times(run):
            add(run, t, (ABOVE, OPEN, HEAD_CLOSE), unready, slower=slower)
    parts["end"] = len(out)
    old.write_text(json.dumps({"fps": FPS, "blocks": files, "views": views, "parts": parts, "frames": out}), encoding="utf-8")
    print(f"{len(files)} blocks; {parts}")
    return 0


# ---- names, figures and the way of a head, drawn over Fusion's pictures

INK, SOFT, PAPER = (28, 30, 34), (105, 110, 118), (255, 255, 255)
LATCHED, HELD, LOOSE, FREE = (70, 160, 90), (170, 210, 150), (246, 190, 70), (215, 219, 225)

def play():
    """mm of air between a lever end and a stud, degrees J6 turns through it, mm the lever ends pass over the studs as a tool slides in, and mm over its place at which it is let go."""
    import tool_change
    middle = D.RING_LEVER[0] - D.RING_LEVER[1] / 2
    air = math.hypot(D.HOLDER_STUDS[0] - middle, D.HOLDER_STUDS[1]) - (D.RING_LEVER[1] + D.HOLDER_STUD) / 2
    return air, tool_change.play(), tool_change.MOVE["lift"] - (D.HOLDER_STUD_TOP - (FACE_UP - BACK - D.RING)), tool_change.MOVE["drop"]



@lru_cache
def holds():
    """What the drawn ring does with the heads as it opens, degrees from locked: they lie in their seats until the first, are pulled until the second, cannot leave until the third."""
    fine = np.arange(0.0, D.MOUNT_TURN, 0.05)
    first = next(t for t in fine if lift(-t) > 0.002)
    rests = next(t for t in fine if t > 10 and lift(-t) <= D.SPRING_POST_END - BACK + 0.003)
    leaves = next(t for t in fine if t > 10 and bears(-t) is None)
    return first, rests, leaves


def pull(turned):
    """N at the three heads together."""
    import tool_mount
    return 3 * tool_mount.spring(LOCKED_SPRINGS - lift(turned)) if -turned < holds()[1] else 0.0


@lru_cache
def font(size, name="Regular"):
    from PIL import ImageFont
    f = ImageFont.truetype(str(REPO / "tools" / "fonts" / "Nunito[wght].ttf"), size)
    f.set_variation_by_name(name)
    return f


def words(pen, at, text, size=30, colour=INK, anchor="la", bold=False, back=None):
    f = font(size, "Bold" if bold else "Regular")
    if back:
        x0, y0, x1, y1 = pen.textbbox(at, text, font=f, anchor=anchor)
        pen.rounded_rectangle((x0 - 7, y0 - 4, x1 + 7, y1 + 5), 6, fill=back)
    pen.text(at, text, font=f, fill=colour, anchor=anchor)


def named(pen, text, at, to, size=30, anchor="mm"):
    """A name with a line to the thing: `at` is the text's middle or side, by its anchor."""
    x0, y0, x1, y1 = pen.textbbox(at, text, font=font(size), anchor=anchor)
    for one in to if isinstance(to[0], (tuple, list, np.ndarray)) else [to]:
        start = (min(max(one[0], x0), x1), min(max(one[1], y0 - 4), y1 + 6))
        pen.line((*start, *one), fill=PAPER, width=6)
        pen.line((*start, *one), fill=INK, width=2)
        pen.ellipse((one[0] - 5, one[1] - 5, one[0] + 5, one[1] + 5), fill=INK, outline=PAPER)
    words(pen, at, text, size, anchor=anchor, back=PAPER)


def arrow(pen, a, b, colour=INK, width=4, both=False, tip=14):
    a, b = np.array(a, float), np.array(b, float)
    along = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    side = np.array([-along[1], along[0]])
    pen.line((*a, *(b - along * tip * 0.7)), fill=colour, width=width)
    for end, way in ((b, along), (a, -along)) if both else ((b, along),):
        pen.polygon([tuple(end), tuple(end - way * tip + side * tip * 0.5), tuple(end - way * tip - side * tip * 0.5)], fill=colour)


def track(wide, high, turned, fallen=0.0, size=24, figures=False):
    """One head on its way along the ring, true to scale: cut just beside the slot for the screw's neck. The ring stands still, as at the holder. fallen: mm the tool
    has come off. Below it, what each place means for the tool."""
    from PIL import Image, ImageDraw
    big = 2
    im = Image.new("RGB", (wide * big, high * big), PAPER)
    pen, (first, rests, leaves), beside, lifts = ImageDraw.Draw(im), holds(), BESIDE, lift(turned)
    scale, r = wide * big / 34.0, D.MOUNT_AT + beside
    x = lambda opened: wide * big - (math.radians(opened) * D.MOUNT_AT + 7.0) * scale          # it opens to the left, as seen from the arm
    y = lambda up: (up + 0.4) * scale
    pieces = [[]]
    for a in np.arange(-13.0, 46.0, 0.1):
        up = _ring()(r, D.MOUNT_STUDS[0] + a)
        pieces = [*pieces, []] if up is None and pieces[-1] else pieces
        if up is not None:
            pieces[-1].append((a, up))
    for piece in filter(None, pieces):
        pen.polygon([(x(a), y(up + lifts)) for a, up in piece] + [(x(a), y(BACK + D.RING + lifts)) for a, _ in reversed(piece)], fill=tuple(int(255 * c) for c in RING), outline=INK)
    half = math.degrees(math.sqrt((D.STUD_HEAD / 2) ** 2 - beside ** 2) / D.MOUNT_AT)
    pen.rectangle((x(-turned + half), y(SEAT - D.STUD_HEAD_HIGH + fallen), x(-turned - half), y(SEAT + fallen)), fill=tuple(int(255 * c) for c in HEAD))
    middle, top = x(-turned), y(BACK + D.RING + 0.75)
    low = top + 0.9 * scale
    words(pen, (middle, y(SEAT - D.STUD_HEAD_HIGH / 2 + fallen)), "head", size * big, PAPER, "mm")
    words(pen, (x(-8.0), y(BACK + 1.7 + lifts)), "ring", size * big, INK, "mm")
    pen.line((middle, y(SEAT + fallen), middle, top - 4), fill=INK, width=2 * big)
    pen.polygon([(middle, top - 2), (middle - 0.3 * scale, top - 0.55 * scale), (middle + 0.3 * scale, top - 0.55 * scale)], fill=INK)
    for a, b, colour, said, anchor, at in ((-1.0, first, LATCHED, "in its seat", "ra", -1.0), (first, rests, HELD, "held", "ma", (first + rests) / 2), (rests, leaves, LOOSE, "loose", "la", rests + 1.5), (leaves, 31.0, FREE, "free", "ra", 31.0)):
        pen.rectangle((x(b), top, x(a), low), fill=colour)
        words(pen, (x(at), low + 6), said, size * big, anchor=anchor)
    if figures:
        for a in (0, 5, 10, 15, 20, 25, 30):
            words(pen, (x(a), (top + low) / 2), f"{a}°", int(size * 0.9) * big, anchor="mm")
    return im.resize((wide, high), Image.LANCZOS)


def seen(view, k):
    from PIL import Image
    folder = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))["views"][view]["folder"]
    return Image.open(SCENE / "pictures" / folder / f"{k:04d}.png").convert("RGB")


def few(sheet):
    """The same in 256 colours, a third of the size: with every part's own colour among them, however small the part is."""
    from PIL import Image, ImageDraw
    most = sheet.resize((800, 800 * sheet.height // sheet.width))
    with_own = Image.new("RGB", (800, most.height + 200))
    with_own.paste(most, (0, 0))
    own = [tuple(int(255 * c * light) for c in part) for part in (RING, TOOL_BLUE, HEAD, SPRING, BALL, SWITCH, GOLD, BOARD) for light in (1.0, 0.8, 0.55)] + [LATCHED, HELD, LOOSE, FREE, INK, SOFT]
    for i, colour in enumerate(own):
        ImageDraw.Draw(with_own).rectangle((i * 800 // len(own), most.height, (i + 1) * 800 // len(own), with_own.height), fill=colour)
    return sheet.quantize(palette=with_own.quantize(256), dither=Image.Dither.NONE)


def told():
    return json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))


def where(frame, block, point):
    """A place on a block in this picture, in the holder's frame."""
    return np.array(frame["places"][block]) @ [*point, 1.0]


def parts_named(scene_):
    """The sheet with every part's name."""
    from PIL import Image, ImageDraw
    k = scene_["parts"]["take"] + list(STEPS["take"]).index("shut")
    f, n = scene_["frames"][k], scene_["parts"]["named"]
    sheet = Image.new("RGB", (2400, 2750), PAPER)
    pen = ImageDraw.Draw(sheet)
    corners = {ABOVE: (0, 60), OPEN: (1200, 60), RING_BACK: (0, 980), FLANGE_FRONT: (1200, 980), TOOL_BACK: (0, 1900), HOLDER_ALONE: (1200, 1900)}
    sheet.paste(seen(ABOVE, k), corners[ABOVE])
    sheet.paste(seen(OPEN, k).crop((0, 60, 1200, 760)), corners[OPEN])
    alone = (RING_BACK, FLANGE_FRONT, TOOL_BACK, HOLDER_ALONE)
    for k_, view in enumerate(alone):
        sheet.paste(seen(view, n + k_).crop((0, 30, 1200, 880)), corners[view])
    down = {ABOVE: 0, OPEN: 60, **dict.fromkeys(alone, 30)}

    def to(view, frame, block, *points):
        px = pixels(view, [where(frame, block, p) for p in points]) + corners[view] - [0, down[view]]
        return [tuple(q) for q in px]
    for view, text in ((ABOVE, "Locked, in its holder. J6 is taken away"), (OPEN, "The same from the arm's side, cut open"), (RING_BACK, "The lock ring alone, from J6's side"),
                       (FLANGE_FRONT, "The arm's half turned over: here the tool sits"), (TOOL_BACK, "The tool's half alone, from the arm's side"), (HOLDER_ALONE, "The holder's plate alone")):
        words(pen, (corners[view][0] + 24, corners[view][1] - 46), text, 38, bold=True)
    s1, s2, s3 = D.MOUNT_STUDS
    x, top = corners[ABOVE]
    named(pen, "lock ring", (x + 660, top + 60), to(ABOVE, f, "ring", on(39.0, 262, BACK)))
    named(pen, "one of its two lever ends", (x + 24, top + 60), to(ABOVE, f, "ring", on(53, 180, BACK)), anchor="lm")
    named(pen, "studs, one piece with the plate", (x + 1180, top + 60), to(ABOVE, f, "holder", (-60, -11, 180.5), (-60, 11, 180.5)), anchor="rm")
    named(pen, "head of a shoulder screw, in its seat", (x + 24, top + 840), to(ABOVE, f, "tool", on(D.MOUNT_AT, s2, SEAT - 3.9)), anchor="lm")
    named(pen, "keyhole: here the head goes in and out", (x + 1180, top + 840), to(ABOVE, f, "ring", on(D.MOUNT_AT, s1 + 30, BACK)), anchor="rm")
    named(pen, "tool flange, it turns with J6", (x + 24, top + 790), to(ABOVE, f, "flange", on(17, 145, 0.0)), anchor="lm")
    named(pen, "holder's plate", (x + 1180, top + 790), to(ABOVE, f, "holder", (-66, 21, 166)), anchor="rm")
    x, top = corners[OPEN]
    named(pen, "flange", (x + 640, top + 60), to(OPEN, f, "flange", on(20, 90, 0.0)))
    named(pen, "shoulder screw, in the tool", (x + 1180, top + 130), to(OPEN, f, "tool", on(D.MOUNT_AT, s1, 2.0)), anchor="rm")
    named(pen, "lock ring", (x + 830, top + 60), to(OPEN, f, "ring", on(30.5, 70, BACK + 0.2)), anchor="lm")
    named(pen, "disc springs", (x + 20, top + 130), to(OPEN, f, "flange", on(D.MOUNT_AT, 125.5, 7.8)), anchor="lm")
    named(pen, "lever end", (x + 20, top + 200), to(OPEN, f, "ring", on(52, 180, BACK + 1.0)), anchor="lm")
    named(pen, "ball, in the tool", (x + 440, top + 690), to(OPEN, f, "tool", on(D.MOUNT_AT, 93, 18.5)), anchor="mm")
    named(pen, "two rollers, in the flange", (x + 480, top + 740), to(OPEN, f, "flange", on(D.MOUNT_AT, 85, 13.2)), anchor="mm")
    named(pen, "tool plate, the tool hangs under it", (x + 1180, top + 740), to(OPEN, f, "tool", on(D.MOUNT_AT, 71, 19.0)), anchor="rm")
    named(pen, "recess, tight only at its floor", (x + 1180, top + 690), to(OPEN, f, "holder", (-41.5, 1, 164.6)), anchor="rm")
    x, top = corners[RING_BACK]
    f = scene_["frames"][n]
    named(pen, "seat, 0.2 deep", (x + 1180, top + 30), to(RING_BACK, f, "ring", on(38.5, s3 - 2, SEAT)), anchor="rm")
    named(pen, "edge", (x + 1180, top + 90), to(RING_BACK, f, "ring", on(38.5, s3 + 10.4, BACK)), anchor="rm")
    named(pen, "ramp", (x + 1180, top + 150), to(RING_BACK, f, "ring", on(38.5, s3 + 16, BACK + 0.4)), anchor="rm")
    named(pen, "keyhole", (x + 1180, top + 210), to(RING_BACK, f, "ring", on(37, s3 + 32, BACK + 1)), anchor="rm")
    named(pen, "slots for the springs' posts", (x + 24, top + 30), to(RING_BACK, f, "ring", on(D.MOUNT_AT, 252, BACK + 1)), anchor="lm")
    named(pen, "lever end", (x + 24, top + 820), to(RING_BACK, f, "ring", on(53, 180, BACK)), anchor="lm")
    named(pen, "the switch feels this rim", (x + 1180, top + 820), to(RING_BACK, f, "ring", on(26.9, 0.0, BACK + 1.5)), anchor="rm")
    x, top = corners[FLANGE_FRONT]
    f = scene_["frames"][n + 1]
    named(pen, "six hard rollers, two for each ball", (x + 24, top + 30), to(FLANGE_FRONT, f, "flange", on(33, 209, 14), on(33, 97, 14)), anchor="lm")
    named(pen, "switch", (x + 1180, top + 30), to(FLANGE_FRONT, f, "flange", on(19, 9, 8.5)), anchor="rm")
    named(pen, "way for a head, its mouth bevelled", (x + 1180, top + 820), to(FLANGE_FRONT, f, "flange", on(38.7, s3, 14)), anchor="rm")
    named(pen, "eleven spring pins", (x + 340, top + 820), to(FLANGE_FRONT, f, "flange", pin(-9.2, -6.4)), anchor="lm")
    named(pen, "rest for a hand", (x + 24, top + 820), to(FLANGE_FRONT, f, "flange", on(47, 200, 14)), anchor="lm")
    x, top = corners[TOOL_BACK]
    f = scene_["frames"][n + 2]
    named(pen, "under each head: here it bears on the ring", (x + 1180, top + 30), to(TOOL_BACK, f, "tool", on(D.MOUNT_AT + 3.6, s1, SEAT)), anchor="rm")
    named(pen, "ball, one of three", (x + 24, top + 820), to(TOOL_BACK, f, "tool", on(D.MOUNT_AT + 2.5, D.MOUNT_SEATS[0], 12.5)), anchor="lm")
    named(pen, "gold pads, for the spring pins", (x + 24, top + 30), to(TOOL_BACK, f, "tool", pin(9.2, -6.4)), anchor="lm")
    named(pen, "lobe: its rim lies in the recess", (x + 1180, top + 820), to(TOOL_BACK, f, "tool", on(D.MOUNT_AT + 5.5, s1, FACE_UP + 1)), anchor="rm")
    x, top = corners[HOLDER_ALONE]
    f = scene_["frames"][n + 3]
    studs, wall = D.HOLDER_STUDS[0], D.MOUNT_AT + D.TOOL_LOBE + D.HOLDER_AIR
    named(pen, "the lever ends press on these sides", (x + 1180, top + 30), to(HOLDER_ALONE, f, "holder", (-studs - 3, -6.2, 177), (-studs - 3, 6.2, 180)), anchor="rm")
    named(pen, "recess: its floor carries the tool", (x + 24, top + 820), to(HOLDER_ALONE, f, "holder", (wall - 2.0, 0, D.HOLDER_FACE - D.TOOL_PLATE)), anchor="lm")
    named(pen, "its wall, bevelled 45°", (x + 1180, top + 820), to(HOLDER_ALONE, f, "holder", (-wall - 1.5, 0, D.HOLDER_FACE - D.TOOL_PLATE + 2.5)), anchor="rm")
    return sheet


def pin(x, y):
    """Where a contact of the mount's boards is, in the tool face's frame; x and y as the contact block's layout has them."""
    import bought
    from holders import tool_change
    middle, axes = bought.all_frames()["contact block"]
    return (np.linalg.inv(tool_change.FACE) @ [*(middle + axes @ [x, y, 1.0]), 1.0])[:3]


def way():
    """What holds the tool at each angle of the ring, with the figures."""
    import tool_mount
    from PIL import Image, ImageDraw
    wide, over, scale = 1800, 200, 1800 / 34.0
    first, rests, leaves = holds()
    sheet = Image.new("RGB", (wide, 1010), PAPER)
    sheet.paste(track(wide, 560, 0.0, size=30, figures=True), (0, over))
    pen = ImageDraw.Draw(sheet)
    x, y = lambda a: wide - (math.radians(a) * D.MOUNT_AT + 7.0) * scale, lambda up: over + (up + 0.4) * scale
    words(pen, (24, 14), "One of the three heads on the ring, cut along its way, true to scale", 38, bold=True)
    named(pen, "seat, 0.2 mm deep", (1776, 110), (x(-6.5), y(SEAT)), anchor="rm")
    named(pen, "edge", (1180, 110), (x(10.4), y(BACK)))
    named(pen, "ramp, 0.9 mm down", (900, 110), (x(16.5), y(BACK + 0.42)))
    named(pen, "keyhole", (430, 110), (x(D.MOUNT_TURN), y(BACK + 1.0)))
    arrow(pen, (x(6.2), y(2.6)), (x(9.6), y(2.6)))
    words(pen, (x(7.9), y(2.0)), "opens", 30, anchor="mm")
    rows = [(LATCHED, f"0 to {first:.0f}°", f"The head lies in its seat. {pull(0):.0f} N hold the tool. To open, the ring has to be pressed over the edge: that is the latch."),
            (HELD, f"{first:.0f} to {rests:.0f}°", f"Held with {pull(-rests + 0.2):.0f} to {pull(-10):.0f} N, but nothing keeps the ring from turning but friction. Past {tool_mount.switch_tells()[3]:.0f}° the 24 V are off."),
            (LOOSE, f"{rests:.0f} to {leaves:.0f}°", "The springs reach the heads no more. The tool hangs on them, 0.2 mm loose."),
            (FREE, f"from {leaves:.0f}° on", "The head goes through the keyhole. The tool is free.")]
    for i, (colour, angle, text) in enumerate(rows):
        top = 790 + i * 52
        pen.rectangle((24, top, 64, top + 36), fill=colour)
        words(pen, (84, top + 18), angle, 28, anchor="lm", bold=True)
        words(pen, (290, top + 18), text, 28, anchor="lm")
    return sheet


# each step's title; what is said in the picture is in step()
STEPS = {"back": {"in": "The tool slides in, 5.5 mm high", "down": "Down: each lever end is between two studs", "latch": "J6 turns, the ring stands still: over the edge", "ramp": "The heads run down the ramps",
                  "drop": "The heads are free: the tool drops into its recess", "free": "J6 goes back a little, the arm looks whether the tool stayed", "up": "The arm goes up"},
         "take": {"over": "The arm comes down over the tool", "sits": "The flange sits on the three balls", "ramp": "J6 turns back: the ramps pull at the heads", "latch": "Up to the edge", "shut": "The heads drop into their seats",
                  "up": "Up, out of the recess", "out": "And out, 5.5 mm high"}}


def step(scene_, way_, name):
    from PIL import Image, ImageDraw
    number = list(STEPS[way_]).index(name)
    k = scene_["parts"][way_] + number
    f, run = scene_["frames"][k], Run(way_)
    i = run.row(f["t"])
    turned, up, gap = float(run.ring[i]), float(run.up[i]), float(run.at[i][2] - run.rows["tool"][i][2, 3])
    sheet = Image.new("RGB", (2000, 910), PAPER)
    pen = ImageDraw.Draw(sheet)
    left, right = seen(ABOVE, k).crop((60, 50, 1140, 850)).resize((972, 720), Image.LANCZOS), seen(OPEN, k).crop((40, 160, 1160, 700)).resize((1008, 486), Image.LANCZOS)
    sheet.paste(left, (0, 80))
    sheet.paste(right, (992, 70))
    if gap < 2.0:
        sheet.paste(track(980, 305, turned, max(gap, 0.0) if not run.rows["locked"][i] else 0.0), (1010, 560))
    a = lambda *p, block="holder": tuple((pixels(ABOVE, where(f, block, p))[0] - [60, 50]) * 0.9 + [0, 80])
    b = lambda *p, block="holder": tuple((pixels(OPEN, where(f, block, p))[0] - [40, 160]) * 0.9 + [992, 70])
    words(pen, (24, 14), f"{number + 1}  {STEPS[way_][name]}", 40, bold=True)
    words(pen, (1010, 872), f"ring open by {max(-turned, 0):.0f}°     pull at the heads {pull(turned) if run.rows['locked'][i] else 0:.0f} N     24 V {'on' if run.rows['power'][i] else 'off'}", 27, SOFT)

    def turns(forth):
        rim = [a(*(np.array([-math.cos(math.radians(q)), math.sin(math.radians(q)), 0]) * 17 + [0, 0, D.HOLDER_FACE + up + FACE_UP])) for q in np.linspace(40, 140, 20)]
        rim = rim if forth else rim[::-1]
        pen.line(rim[:-1], fill=INK, width=6, joint="curve")
        arrow(pen, rim[-3], rim[-1], width=6, tip=22)
        named(pen, "J6 turns the flange", (24, 800), a(*(np.array([0.62, 0.1, 0]) * 26 + [0, 0, D.HOLDER_FACE + up + FACE_UP])), anchor="lm")
        named(pen, "the ring cannot turn", (948, 800), a(-50, 0, D.HOLDER_FACE + up + FACE_UP - BACK), anchor="rm")
    floor = D.HOLDER_FACE - D.TOOL_PLATE
    if name in ("in", "out"):
        named(pen, f"5.5 mm higher than it {'will lie' if name == 'in' else 'lay'}", (1980, 540), b(*on(D.MOUNT_AT, 74, FACE_UP + 7.5), block="tool"), anchor="rm")
        named(pen, f"the lever ends pass {play()[2]:.1f} mm over the studs", (1980, 100), b(-52, 4, D.HOLDER_FACE + up + FACE_UP - BACK - D.RING), anchor="rm")
        arrow(pen, *[a(0, y, D.HOLDER_FACE + 8) for y in ((-12, -52) if name == "in" else (-52, -12))], width=8, tip=26)
    if name == "down":
        named(pen, f"{play()[0]:.1f} mm of air to each stud", (948, 100), [a(-51, 5.8, D.HOLDER_FACE + up + 9), a(-51, -5.8, D.HOLDER_FACE + up + 9)], anchor="rm")
        named(pen, f"{play()[3]:.1f} mm to go", (1980, 540), b(-37.5, 6, floor + 0.8), anchor="rm")
    if name in ("latch", "ramp"):
        turns(way_ == "back")
    if name == "latch":
        named(pen, "0.2 mm up and over: the latch" if way_ == "back" else "over the edge, then 0.2 mm down: the latch", (1980, 100), b(*on(D.MOUNT_AT, D.MOUNT_STUDS[0], SEAT - 0.3), block="tool"), anchor="rm")
    if name == "ramp":
        named(pen, "the springs still pull: the tool sits firm" if way_ == "back" else "the ramps pull the tool onto its balls", (1980, 100), b(*on(D.MOUNT_AT, D.MOUNT_STUDS[0], SEAT - 0.3), block="tool"), anchor="rm")
    if name == "drop":
        turns(True)
        named(pen, f"{play()[3]:.1f} mm down, by its own weight", (1980, 540), b(*on(D.MOUNT_AT, 74, FACE_UP + 2), block="tool"), anchor="rm")
        named(pen, "the heads leave through the keyholes", (1980, 100), b(*on(D.MOUNT_AT, D.MOUNT_STUDS[0], SEAT - 3), block="tool"), anchor="rm")
    if name == "free":
        named(pen, f"back by {play()[1]:.1f}°: free of the studs", (948, 100), [a(-51, 5.8, D.HOLDER_FACE + up + 9), a(-51, -5.8, D.HOLDER_FACE + up + 9)], anchor="rm")
        named(pen, "3 mm up. More than 0.9 mm apart, the wire says: no tool", (1980, 540), b(*on(20, 90, FACE_UP), block="tool"), anchor="rm")
    if name == "over":
        named(pen, "ways with bevelled mouths: they find heads up to 1.75 mm off", (1980, 90), b(*on(D.MOUNT_AT, D.MOUNT_STUDS[0], D.FLANGE), block="flange"), anchor="rm")
        named(pen, "the tool lies by its own weight", (1980, 540), b(*on(D.MOUNT_AT, 74, FACE_UP + 5), block="tool"), anchor="rm")
    if name == "sits":
        named(pen, "0.2 mm further down than it needs: the balls lie in their seats", (1980, 540), b(*on(D.MOUNT_AT, 93, 17.0), block="tool"), anchor="rm")
        named(pen, "felt 0.9 mm before it sits", (1980, 100), b(*on(16, 60, 12), block="flange"), anchor="rm")
    if name == "shut":
        named(pen, "0.2 mm down into the seats", (1980, 100), b(*on(D.MOUNT_AT, D.MOUNT_STUDS[0], SEAT - 0.3), block="tool"), anchor="rm")
        named(pen, f"J6 feels the end, then goes back by {play()[1]:.1f}°", (948, 800), a(*on(17, 60, 0.0), block="flange"), anchor="rm")
    if name == "up" and way_ == "take":
        named(pen, "first the 24 V, then 5.5 mm up", (1980, 540), b(*on(D.MOUNT_AT, 74, FACE_UP + 5), block="tool"), anchor="rm")
    return sheet


def pictures():
    from PIL import Image
    PICTURES.mkdir(parents=True, exist_ok=True)
    scene_ = told()
    sheets = {"parts": parts_named(scene_), "way-of-a-head": way(), **{f"{w}-{n}": step(scene_, w, name) for w, steps in STEPS.items() for n, name in enumerate(steps, 1)}}
    for name, sheet in sheets.items():
        few(sheet).save(PICTURES / f"{name}.png", optimize=True)
        print(f"{name}: {(PICTURES / f'{name}.png').stat().st_size // 1000} kB")
    return 0


def begins(run):
    """From which time of the run on each step is told in the film."""
    r, m = run, moments(run)
    if run.way == "back":
        turns = r.when(r.ring < -0.05, m["down"] + 0.05)
        ends = r.when(r.ring < -29.9)
        return dict(zip(m, (0.0, r.when(r.up < 5.3, m["in"]), turns, r.when(r.ring < -16.0), m["drop"] - 0.03, ends + 0.25, m["free"] + 0.6)))
    return dict(zip(m, (0.0, r.when(r.up < 0.9), r.when(r.ring > -29.9, m["sits"] + 0.1), r.when(r.ring > -16.0), r.when(r.ring > -holds()[0]), r.when(r.up > 0.1, m["shut"]), r.when(r.at[:, 1] > 0.5, m["up"]))))


def film_picture(job):
    from PIL import Image, ImageDraw
    way_, k, n = job
    f, run = _cached()["frames"][k], _run(way_)
    i, m = run.row(f["t"]), _begins(way_)
    turned = float(run.ring[i])
    name = [s_ for s_, t in m.items() if t <= f["t"]][-1]
    sheet = Image.new("RGB", (1920, 1080), PAPER)
    pen = ImageDraw.Draw(sheet)
    sheet.paste(seen(ABOVE, k).resize((1100, 825), Image.LANCZOS), (-60, 120))
    sheet.paste(seen(OPEN, k).crop((40, 60, 1160, 720)).resize((900, 530), Image.LANCZOS), (1020, 100))
    sheet.paste(seen(HEAD_CLOSE, k).resize((900, 285), Image.LANCZOS), (1000, 712))
    words(pen, (1000, 668), "One of the three heads on the ring, cut along the ring's slot", 26, SOFT)
    state = next((said for until, said in zip(holds(), ("the heads lie in their seats", "the heads are held", "the heads are loose")) if -turned < until), "the heads are free")
    words(pen, (48, 34), f"{list(m).index(name) + 1}  {STEPS[way_][name]}", 46, bold=True)
    words(pen, (1000, 1020), f"ring open by {max(-turned, 0):.0f}°: {state}", 30)
    words(pen, (1880, 1020), f"pull {pull(turned) if run.rows['locked'][i] else 0:.0f} N", 30, anchor="ra")
    words(pen, (48, 988), "The touch probe's plate at its holder. This tool needs no 24 V, so they are not shown", 22, SOFT)
    words(pen, (48, 1020), "J6, the wrist, the tool under its plate, the holder's posts, the switch and the wires are left out", 22, SOFT)
    words(pen, (1880, 44), {1.0: "as fast as it goes"}.get(f["slower"], f"{f['slower']:.0f} times slower"), 30, SOFT, "ra")
    sheet.save(OUT / "film" / way_ / f"{n:04d}.png", compress_level=1)


@lru_cache
def _cached():
    return told()


@lru_cache
def _run(way_):
    return Run(way_, FILMED)


@lru_cache
def _begins(way_):
    return begins(_run(way_))


def films():
    import subprocess
    from concurrent.futures import ProcessPoolExecutor
    import imageio_ffmpeg
    parts = told()["parts"]
    spans = {"back": (parts["back, film"], parts["take, film"]), "take": (parts["take, film"], parts["end"])}
    with ProcessPoolExecutor(10) as pool:
        for way_, (a, b) in spans.items():
            folder = OUT / "film" / way_
            folder.mkdir(parents=True, exist_ok=True)
            for old in folder.glob("*.png"):
                old.unlink()
            list(pool.map(film_picture, [(way_, k, n) for n, k in enumerate(range(a, b))], chunksize=8))
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-framerate", str(FPS), "-i", str(folder / "%04d.png"), "-vf", "tpad=stop_mode=clone:stop_duration=1,format=yuv420p",
                            "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", str(FILMS[way_])], check=True)
            print(f"{FILMS[way_]}: {(b - a) / FPS + 1:.0f} s, {FILMS[way_].stat().st_size / 1e6:.1f} MB")
    return 0


def sums():
    """With CAD/tool_mount.py's formulas and springs as they are meant."""
    import ring as lock_ring
    import tool_mount as T
    base = np.array(mounts.on_flange(0, 0, FACE_UP))
    heads = [np.array(mounts.on_flange(D.MOUNT_AT, a, FACE_UP)) - base for a in D.MOUNT_STUDS]
    bend = float(np.mean(lock_ring.one((lock_ring.RIDGE, T.spring(T.RIDGE)))[1]))
    spare = T.RIDGE + bend - D.SPRINGS * T.SPRING[2]
    rise, beside = 0.0, 0.0                             # for each mm of a grain between a ball and one of its rollers, the other five contacts shut
    for k in range(6):
        moved = np.linalg.solve(T.ROWS, np.eye(6)[k])
        at = lambda p: moved[:3] + np.cross(moved[3:], p)
        rise, beside = max(rise, *(at(h)[0] for h in heads)), max(beside, float(np.linalg.norm(at(np.array([100.0, 0, 0]))[1:])))
    most = spare / rise
    print(f"A grain between a ball and a roller: each 0.1 mm of it moves the tool's end, 100 mm out, by {beside / 10:.2f} mm and lifts a head by {rise / 10:.2f}. "
          f"Up to {most:.2f} mm thick the ring still shuts over it; the tool's end is then {most * beside:.1f} mm off. Thicker, the springs are flat and the ring does not pass its edge")
    share = lambda angles: np.array([[1, math.cos(math.radians(a)), math.sin(math.radians(a))] for a in angles]).T
    for name, pulls in [("all three stacks", (1, 1, 1)), ("one of them a third weaker", (2 / 3, 1, 1))] + [(f"the stack at {a:.0f} degrees pulls no more", tuple(float(b != a) for b in D.MOUNT_SPRINGS)) for a in D.MOUNT_SPRINGS]:
        each = np.linalg.solve(share(D.MOUNT_STUDS), share(D.MOUNT_SPRINGS) @ (np.array(pulls) * T.spring(T.LOCKED)))        # the ring lies on three heads: what each of them gets

        def on_contacts(moment, roll):
            down = np.array([0.0, math.sin(math.radians(roll)), math.cos(math.radians(roll))])
            load = np.concatenate([10 * moment * down, 1000 * moment * np.cross([1.0, 0, 0], down)])
            return np.linalg.solve(T.ROWS.T, -load - sum(np.concatenate([[-n, 0, 0], np.cross(h, [-n, 0, 0])]) for n, h in zip(each, heads)))
        rest = on_contacts(0.0, 0)
        lifts = min(-rest[i] / d for a in T.ROUND for i, d in enumerate(on_contacts(1.0, a) - rest) if d < -1e-9)
        print(f"{name}: the six contacts are pressed with {rest.min():.0f} to {rest.max():.0f} N. " + (f"One lifts at {lifts:.1f} N·m; the heaviest tool asks {T.HOLDS}" if rest.min() > 0 else "One is not pressed at all"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "ring":
        for turned in np.arange(1.0, -D.MOUNT_TURN - 0.1, -1.0):
            print(f"{turned:5.0f} degrees: " + ("the head is free" if bears(turned) is None else f"the ring lies {lift(turned):+.2f} mm from where it is locked"))
        raise SystemExit(0)
    if what not in ("run", "scene", "frames", "pictures", "films", "sums"):
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(globals()[what]())
