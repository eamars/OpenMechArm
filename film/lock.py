"""How a tool is locked in and out at its holder, seen close: the drawn parts, moved as the simulated arm moves them. For docs/tool-change.md.

    python film/lock.py run             the arm puts a tool back and takes it, in the simulator with its control board: every movement at the holder is written down. The page's pictures have the hotend's, the films the touch probe's
    python film/lock.py scene           the parts as blocks for Fusion, whole and cut open, and where each stands in every picture; film/film_fusion.py draws them
    python film/lock.py pictures        the page's pictures out of Fusion's, with names, to docs/pictures/tool-change/
    python film/lock.py films           two films, to out/film/

Left out, so that something can be seen: J6 and the wrist above the flange, the tool itself under its plate, the wires, the holder's posts and foot. The films leave out as well what arm/ready.toml does not call ready.
Cut open means: in front, all that lies further out than the middle of the screws, balls and pads is taken away, and the front half of the holder.
Everything stands where the simulator has it (sim/holders.py). It turns the ring but does not move it to and fro: how far back its ramps have brought it comes from the drawn ramps here, `lift`.
A shut ring is bent by the 0.2 mm that the heads pull it off its pads. As a block it cannot be: it is drawn on the heads, and in the view of a ramp on its pad.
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
SEAT, BACK = D.STUD_SEAT, D.RING_BACK               # there the heads bear on the ring; and the back of the shut ring on its pads
STEEL, RING, TOOL_BLUE, HEAD, PAD, MAGNET = (0.80, 0.81, 0.83), (0.95, 0.57, 0.12), (0.36, 0.56, 0.80), (0.20, 0.21, 0.24), (0.25, 0.68, 0.32), (0.10, 0.12, 0.45)
ROLLER, BALL, DARK, SWITCH, HOLDER = (0.62, 0.64, 0.68), (0.86, 0.20, 0.20), (0.34, 0.35, 0.40), (0.66, 0.30, 0.78), (0.52, 0.54, 0.57)
GOLD, BOARD = (0.83, 0.68, 0.30), (0.31, 0.49, 0.41)
BESIDE = 2.95                                       # mm further out than the screws' middle: here the ring is cut along the slot for their necks, just beside it
LEVER = D.RING_LEVERS[1]                            # degrees: the lever end whose studs are seen on the left from the arm, on the shut ring
ARM_SIDE = LEVER - 90.0                             # and what then looks towards the arm, with the tool shut in at its holder
FRONT = (ARM_SIDE - 76.0, ARM_SIDE + 76.0)          # degrees in the frame of the locked tool at its holder, the arm's side in the middle: here it is cut open


def lift(turned, held=False):
    """mm the ring lies further towards the tool than the shut one on its pads, so many degrees from shut (open: -21): on its ramps, or on the flange's wall. held: no further back than a sitting
    tool's heads let it."""
    front = min(D.FLANGE_WALL, D.FLANGE_WALL - D.PAD_OUT + max(D.RAMP_ENDS - D.MOUNT_TURN - turned, 0.0) * D.RAMP_RISE)
    return max(front - BACK - D.RING, SEAT - BACK if held else -9.0)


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
                         "tells": bool(there.tells), "power": bool(there.board.own.mount.supplied), "j6": there.arm.angles()[5]})
    there.arm.clock.every(0.005, look)
    while not (change.done or change.failed):
        change.tick()
        there.arm.clock.run(0.005)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(OUT / f"{tool}, {way}.npz", **{k: np.array([r[k] for r in rows]) for k in rows[0]})
    return f"{tool}, {way}: {'done' if change.done else change.failed}, {len(rows)} rows"


def run():
    from workers import side_by_side
    with side_by_side(4) as pool:
        print("\n".join(pool.map(_runs, *zip(*[(way, tool) for tool in (TOOL, FILMED) for way in FILMS]))))
    return 0


class Run:
    """One way of a change, by the moments that matter in it."""

    def __init__(self, way, tool=TOOL):
        rows = np.load(OUT / f"{tool}, {way}.npz")
        self.way, self.rows = way, {k: rows[k] for k in rows.files}
        self.t, self.ring = self.rows["t"], self.rows["ring"]
        self.at, self.up = self.rows["flange"][:, :3, 3], self.rows["flange"][:, 2, 3] - D.HOLDER_FACE      # the flange; how far it is over where it is on a tool that lies
        self.sits = np.linalg.norm(self.at - self.rows["tool"][:, :3, 3], axis=1) < 0.5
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


def piece(looks, middle, half, r, inner=0.0):
    """What of these shapes lies between two angles, further in than r and further out than `inner`."""
    offs = [outside(0, 360, r), outside(middle + half, middle + 360 - half, 0.0), *([solids.cylinder((0, 0, -61), (0, 0, 61), 2 * inner)] if inner else [])]
    out = {}
    for colour, shapes in looks.items():
        for shape in shapes:
            left = [shape]
            for off in offs:
                left = [p for q in left for p in solids.pieces(solids.cut(q, off))]
            out.setdefault(colour, []).extend(left)
    return {colour: shapes for colour, shapes in out.items() if shapes}


def ramp_pieces(ring, flange, k):
    """What the close view of a ramp on its pad shows, at the k-th of the three."""
    pad = D.MOUNT_PADS[k]
    return {"ring, ramp close": piece(ring, pad + D.MOUNT_TURN / 2, 24, D.PAD_SCREW_AT, D.RAMP_GROOVE[0]), "flange, ramp close": piece(flange, pad + 10, 16, D.PAD_SCREW_AT, D.RAMP_GROOVE[0])}


def made():
    """The blocks: name -> colour -> shapes. Those cut open have ", cut" in their name, those of the two close views ", head close" and ", ramp close"."""
    import tool_mount
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    drawn = solids.parts()
    of = {s["name"]: [_here(p) for p in pieces] for s, pieces in solids.bought({"tool plate"})}
    named = lambda *starts: [p for n, pieces in of.items() if n.startswith(starts) for p in pieces]
    pads = [_here(solids.own_board(s)) for s, _ in solids.bought(()) if s["name"].startswith("lock pad")]
    sunk = D.FLANGE_WALL - D.PAD_OUT + D.PAD_SINK                           # the head of a pad's screw, an M2, over J6's output
    screws = [solids.cylinder(on(D.PAD_SCREW_AT, a, sunk + low), on(D.PAD_SCREW_AT, a, sunk + top), wide) for a in D.MOUNT_PADS
              for low, top, wide in ((0.0, D.PAD_HEAD[1], 3.8), (D.PAD_HEAD[1], D.PAD_HEAD[1] + D.PAD_SCREW, D.M2_TAP))]
    flange = {STEEL: [_here(drawn["tool flange"])], ROLLER: named("tool mount, seat pin"), PAD: pads, HEAD: screws, **our_board("contact-block")}
    tool = {TOOL_BLUE: [_here(solids.tool_parts()["tool plate"])], HEAD: named("tool plate, shoulder screw"), GOLD: named("tool plate, washer"),
            BALL: [BRepPrimAPI_MakeSphere(solids.pnt(on(D.MOUNT_AT, a, tool_mount.BALL_UP)), D.BALL / 2).Shape() for a in D.MOUNT_SEATS]}
    for colour, shapes in our_board("pad-board").items():
        tool.setdefault(colour, []).extend(shapes)
    ring = {RING: [_here(drawn["lock ring"])], MAGNET: named("lock ring, magnet")}
    close = {"ring, head close": piece(ring, HEAD_MIDDLE, 50, D.MOUNT_AT + BESIDE), "tool, head close": piece({HEAD: named("tool plate, shoulder screw 1")}, HEAD_AT, 30, D.MOUNT_AT + BESIDE), **ramp_pieces(ring, flange, 0)}
    bridge = named("switch bridge")
    whole = {"flange": flange, "switch": {SWITCH: of["lock switch"], ROLLER: bridge}, "lever": {SWITCH: lever()}, "ring": ring, "tool": tool,
             "holder": {HOLDER: [solids.step(REPO / "CAD" / "rack" / "holder-plate.step")]}}
    turns, still = outside(FRONT[0] - D.MOUNT_TURN, FRONT[1]), outside(*FRONT)          # what turns with J6 is cut open further, so that it stays open in front
    front = solids.box((-200, 0, 0), (200, 200, 400))
    out = dict(whole)
    for name, looks in whole.items():
        off = front if name == "holder" else still if name == "ring" else turns
        out[f"{name}, cut"] = {c: got for c, shapes in looks.items() if (got := [p for s in shapes for p in solids.pieces(solids.cut(s, off))])}
    return out | close


# ---- the pictures: from where they are seen, and what stands where in each

ABOVE, OPEN, CLOSER, RING_FRONT, FLANGE_BACK, FLANGE_FRONT, TOOL_BACK, HOLDER_ALONE = "above", "cut open", "cut open, closer", "the ring's front", "the flange's back", "the flange's front", "the tool's back", "the holder alone"
HEAD_CLOSE, RAMP_CLOSE = "one head, close", "one ramp, close"
VIEWS = {       # what is looked at, from how far, degrees: round the holder from the arm's side on, and up; the angle from the picture's top to its bottom, its size
    ABOVE: ((0.0, 0.0, 176.0), 520.0, 0.0, 52.0, 17.0, (1200, 900)),
    OPEN: ((0.0, 0.0, 192.0), 520.0, 0.0, 7.0, 10.4, (1200, 760)),
    CLOSER: ((0.0, 0.0, 174.5), 520.0, 0.0, 4.0, 4.6, (1200, 760)),
    RING_FRONT: ((0.0, 0.0, 180.0), 520.0, 0.0, 58.0, 11.5, (1200, 900)),
    FLANGE_BACK: ((0.0, 0.0, 180.0), 520.0, 0.0, 58.0, 11.5, (1200, 900)),
    FLANGE_FRONT: ((0.0, 0.0, 180.0), 520.0, 0.0, 58.0, 11.5, (1200, 900)),
    TOOL_BACK: ((0.0, 0.0, 184.0), 520.0, 0.0, 52.0, 11.5, (1200, 900)),
    HOLDER_ALONE: ((0.0, -28.0, 170.0), 520.0, 0.0, 52.0, 14.5, (1200, 900)),
    HEAD_CLOSE: (None, 280.0, None, 9.0, 3.5, (900, 570)),                      # these two stand still beside the ring: beside_the_ring()
    RAMP_CLOSE: (None, 280.0, None, 3.0, 3.5, (900, 570)),
}
CUT = {OPEN: ", cut", CLOSER: ", cut", HEAD_CLOSE: ", head close", RAMP_CLOSE: ", ramp close"}       # which blocks a view has: all others the whole ones
HEAD_AT = D.MOUNT_STUDS[0]                                          # on the shut ring; its way through the ring lies MOUNT_TURN further round
HEAD_MIDDLE = HEAD_AT + D.MOUNT_TURN / 2
RAMP_MIDDLE = D.MOUNT_PADS[0] + D.MOUNT_TURN / 2


def eye(view):
    at, far, round_, up, *_ = VIEWS[view]
    a, e = math.radians(round_), math.radians(up)
    return [(np.array(at) + far * np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])).tolist(), list(at), [0.0, 0.0, 1.0]]


def beside_the_ring(view, ring, lifted):
    """Straight from outside, a little from above, on the middle of the way that a head, or a pad, has along the ring. It does not go along when the ring moves to and fro: that is to be seen."""
    _, far, _, up, *_ = VIEWS[view]
    r, angle, high = (D.MOUNT_AT, HEAD_MIDDLE, 4.6) if view == HEAD_CLOSE else (D.PAD_SCREW_AT, RAMP_MIDDLE, 8.0)
    here = lambda r: (np.array(ring) @ [*(on(r, angle, high) - [0, 0, lifted]), 1.0])[:3]
    at, e = here(r), math.radians(up)
    away = here(r + 1) - at
    return [(at + far * (away * math.cos(e) + np.array([0, 0, math.sin(e)]))).tolist(), at.tolist(), [0.0, 0.0, 1.0]]


def pixels(view, points, frame=None):
    """Where places in the holder's frame, mm, are in that view's picture. frame: for a view that does not stand still."""
    (e, at, up), angle, (wide, high) = frame["eyes"][view] if frame else eye(view), VIEWS[view][4], VIEWS[view][5]
    e = np.array(e)
    ahead = np.array(at) - e
    ahead /= np.linalg.norm(ahead)
    right = np.cross(ahead, up)
    right /= np.linalg.norm(right)
    p = np.atleast_2d(points) - e
    f = high / 2 / math.tan(math.radians(angle) / 2)
    deep = p @ ahead
    return np.column_stack([wide / 2 + f * (p @ right) / deep, high / 2 - f * (p @ np.cross(right, ahead)) / deep])


def places(rows, i):
    """Where the blocks stand in this row of a run."""
    from scene import square
    ring, flange, tool = float(rows["ring"][i]), rows["flange"][i].copy(), rows["tool"][i].copy()
    sits = np.linalg.norm(flange[:3, 3] - tool[:3, 3]) < 0.5
    for p in (flange, tool):
        p[:3, :3] = square(p[:3, :3])
    a = math.radians(ring)
    turn = lambda up: np.array([[math.cos(a), -math.sin(a), 0, 0], [math.sin(a), math.cos(a), 0, 0], [0, 0, 1, up], [0, 0, 0, 1.0]])
    stands = {"flange": flange, "switch": flange, "lever": flange @ lever_turned(-ring), "ring": flange @ turn(lift(ring, sits)), "tool": tool, "holder": np.eye(4)}
    return {**{f"{n}{e}": p[:3].tolist() for n, p in stands.items() for e in ("", ", cut")}, "ring, head close": stands["ring"][:3].tolist(), "tool, head close": tool[:3].tolist(),
            "ring, ramp close": (flange @ turn(lift(ring)))[:3].tolist(), "flange, ramp close": flange[:3].tolist()}


def moments(run):
    """The steps of a change by name: at which time of the run each is shown."""
    import tool_mount
    r, tells = run, run.rows["tells"]
    if run.way == "back":
        down = r.when(~r.rows["power"] & r.before & (r.up < drop() + 0.1))             # with its power off, if it had any: the first thing the arm does there
        gone = r.when(~r.rows["locked"])
        return {"in": r.when(r.before & (r.at[:, 1] < 42.0)), "down": down, "loose": r.when(r.ring < tool_mount.begins() - D.MOUNT_TURN - 0.4), "ramp": r.when(~tells), "drop": r.when(r.ring < -20.9, gone),
                "free": r.when(r.up > drop() + 2.9, gone), "up": r.when(r.up > 22.0, gone)}
    sits = r.when(r.up < 0.0)
    tight = r.when(r.ring > r.ring.max() - 0.03)
    return {"over": r.when(r.up < 22.0), "sits": sits, "ramp": r.when(r.ring > -17.0, sits), "says": r.when(tells, sits), "tight": tight, "up": r.when(r.up > 5.3, tight), "out": r.when(r.at[:, 1] > 42.0, tight)}


def drop():
    """mm over its place at which a tool is let go."""
    import tool_change
    return tool_change.MOVE["drop"]


def film_times(run):
    """The film's pictures as times of the run, and how many times slower than it each goes: what decides is seen slowly."""
    t, m = run.t, moments(run)
    if run.way == "back":
        first, last = run.when(run.before & (run.at[:, 1] < 72.0)), run.when(run.up > 40.0, m["drop"])
        slow = [(m["down"] - 0.55, m["down"], 3.0), (run.when(run.ring < -0.05, m["down"]) - 0.2, m["drop"] + 0.1, 6.0)]
    else:
        first, last = run.when(run.up < 40.0), run.when(run.at[:, 1] > 72.0, m["tight"])
        slow = [(m["sits"] - 0.7, m["sits"], 3.0), (run.when(run.ring > -20.9, m["sits"] + 0.1) - 0.2, m["tight"] + 0.2, 4.0)]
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
    kind = lambda n: next((end for end in CUT.values() if n.endswith(end)), "")
    views = {v: {"folder": v.replace("'", "").replace(",", "").replace(" ", "-"), "angle": math.radians(VIEWS[v][4]), "size": list(VIEWS[v][5]), "without": [n for n in files if kind(n) != CUT.get(v, "")]} for v in VIEWS}
    unready = [f"{n}{e}" for n in ("switch", "lever") for e in ("", ", cut") if not ready.ready("lock switch")[0]]
    out, parts = [], {}

    def add(run, t, seen, without=(), **more):
        i = run.row(t)
        stands, turned = places(run.rows, i), float(run.ring[i])
        eyes = {v: beside_the_ring(v, stands[f"ring{CUT[v]}"], lift(turned) if v == RAMP_CLOSE else lift(turned, run.sits[i])) if VIEWS[v][0] is None else eye(v) for v in seen}
        out.append({"t": t, "places": stands, "without": list(without), "eyes": eyes, "way": run.way, **more})
    runs = {way: Run(way) for way in FILMS}
    for way, run in runs.items():
        parts[way] = len(out)
        for step, t in moments(run).items():
            add(run, t, (ABOVE, OPEN, CLOSER, HEAD_CLOSE, RAMP_CLOSE), step=step)
    run = runs["take"]
    parts["named"] = len(out)
    lies = {n: np.eye(4)[:3].tolist() for n in files}
    for only, view in (("ring", RING_FRONT), ("flange", FLANGE_BACK), ("flange", FLANGE_FRONT), ("tool", TOOL_BACK), ("holder", HOLDER_ALONE)):
        shown = ("flange", "switch", "lever") if only == "flange" else (only,)
        add(run, moments(run)["up"], (view,), [n for n in files if kind(n) == "" and n not in shown], step=view)
        up = np.eye(4)                                                      # as the arm looks at them, or turned over: the ring's front and the flange's look towards the tool, so down
        over = view in (RING_FRONT, FLANGE_FRONT)
        up[:3, :3], up[:3, 3] = np.diag([-1.0, -1.0, 1.0] if over else [-1.0, 1.0, -1.0]), [0, 0, 180.0 + (FACE_UP - BACK - D.RING if only == "ring" else 0)]
        out[-1]["places"] = lies if only == "holder" else {**lies, **{n: up[:3].tolist() for n in shown}}
    for way in FILMS:
        run = Run(way, FILMED)
        parts[f"{way}, film"] = len(out)
        for t, slower in film_times(run):
            add(run, t, (ABOVE, OPEN, HEAD_CLOSE, RAMP_CLOSE), unready, slower=slower)
    parts["end"] = len(out)
    old.write_text(json.dumps({"fps": FPS, "blocks": files, "views": views, "parts": parts, "frames": out}), encoding="utf-8")
    print(f"{len(files)} blocks; {parts}")
    return 0


# ---- names, drawn over Fusion's pictures

INK, SOFT, PAPER = (28, 30, 34), (105, 110, 118), (255, 255, 255)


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
    own = [tuple(int(255 * c * light) for c in part) for part in (RING, TOOL_BLUE, HEAD, PAD, MAGNET, BALL, SWITCH, GOLD, BOARD) for light in (1.0, 0.8, 0.55)] + [INK, SOFT]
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
    k, n = scene_["parts"]["take"] + list(STEPS["take"]).index("tight"), scene_["parts"]["named"]
    sheet = Image.new("RGB", (2400, 3560), PAPER)
    pen = ImageDraw.Draw(sheet)
    cells = [(ABOVE, k, "Locked, in its holder. J6 is taken away"), (OPEN, k, "The same from the arm's side, cut open"), (CLOSER, k, "Its middle, closer: pad and ramp, ball and rollers, a screw's head"), (HOLDER_ALONE, n + 4, "The holder's plate alone"),
             (RING_FRONT, n, "The lock ring, turned over: this side goes towards the tool"), (FLANGE_BACK, n + 1, "The tool flange from J6's side: on this the ring lies"),
             (FLANGE_FRONT, n + 2, "The tool flange turned over: here the tool sits"), (TOOL_BACK, n + 3, "The tool's half, from the arm's side")]
    down = {v: 60 if v in (OPEN, CLOSER) else 30 for v, *_ in cells}
    corners = {v: (1200 * (i % 2), 60 + 890 * (i // 2)) for i, (v, *_) in enumerate(cells)}
    for view, at, text in cells:
        sheet.paste(seen(view, at).crop((0, down[view], 1200, 760 if view in (OPEN, CLOSER) else 850)), corners[view])
        words(pen, (corners[view][0] + 24, corners[view][1] - 46), text, 38, bold=True)
    frames_ = {view: scene_["frames"][at] for view, at, _ in cells}

    def name(view, text, at, block, *points, anchor="mm"):
        """at: from the left upper corner of this view's part of the sheet."""
        px = pixels(view, [where(frames_[view], block, p) for p in points]) + corners[view] - [0, down[view]]
        named(pen, text, (corners[view][0] + at[0], corners[view][1] + at[1]), [tuple(q) for q in px], anchor=anchor)
    left, right, top, low = 24, 1176, 30, 780
    s1, s2, s3 = D.MOUNT_STUDS
    opened, floor = D.MOUNT_TURN, D.HOLDER_FACE - D.TOOL_PLATE              # what is counted from the open ring stands so much further round on the drawn one
    name(ABOVE, "lock ring", (640, top), "ring", on(39.0, 262, BACK))
    name(ABOVE, "one of its two lever ends", (left, top), "ring", on(53, LEVER, BACK), anchor="lm")
    name(ABOVE, "studs, one piece with the plate", (right, top), "holder", (-60, -11, 180.5), (-60, 11, 180.5), anchor="rm")
    name(ABOVE, "head of a shoulder screw, behind the ring", (left, low), "tool", on(D.MOUNT_AT, s2, SEAT - 3.9), anchor="lm")
    name(ABOVE, "keyhole: here the head goes in and out", (right, low), "ring", on(D.MOUNT_AT, s1 + opened, BACK), anchor="rm")
    name(ABOVE, "tool flange, it turns with J6", (left, low - 56), "flange", on(17, 145, 0.0), anchor="lm")
    name(OPEN, "tool flange", (600, top), "flange", on(20, ARM_SIDE, 0.0))
    name(OPEN, "lever end", (left, top + 60), "ring", on(52, LEVER, BACK + 1.0), anchor="lm")
    name(OPEN, "lock ring", (right, top + 60), "ring", on(52, LEVER - 180, BACK + 1.0), anchor="rm")
    name(OPEN, "holder's plate", (left, 660), "holder", (60, 1, 164.6), anchor="lm")
    name(OPEN, "tool plate, the tool hangs under it", (right, 660), "tool", on(D.MOUNT_AT, 71, 20.0), anchor="rm")
    pad = D.MOUNT_PADS[0]
    name(CLOSER, "pad (POM)", (left, top), "flange", on(D.MOUNT_AT, pad + 4, D.FLANGE_WALL - 0.2), anchor="lm")
    name(CLOSER, "ramp in the ring", (430, top), "ring", on(D.MOUNT_AT, pad + 13, BACK + D.RING - 0.4))
    name(CLOSER, "lock ring", (700, top), "ring", on(D.MOUNT_AT, 84, BACK + 2.5))
    name(CLOSER, "head of a shoulder screw", (right, top), "tool", on(D.MOUNT_AT, s1 + 3, SEAT - 2.0), anchor="rm")
    name(CLOSER, "ball, in the tool", (300, 780), "tool", on(D.MOUNT_AT, D.MOUNT_SEATS[0], 17.5))
    name(CLOSER, "its two rollers, in the flange", (600, 726), "flange", on(D.MOUNT_AT, D.MOUNT_SEATS[0] - 7.6, 12.6), on(D.MOUNT_AT, D.MOUNT_SEATS[0] + 7.6, 12.6))
    name(CLOSER, "washer under its shoulder", (right, 780), "tool", on(D.MOUNT_AT, s1 + 5, 13.9), anchor="rm")
    ramp = D.MOUNT_PADS
    name(RING_FRONT, "three ramps", (left, top), "ring", on(37, ramp[0] + 12, BACK + D.RING - 0.5), on(37, ramp[1] + 10, BACK + D.RING - 0.5), anchor="lm")
    name(RING_FRONT, "a magnet in each: it holds the open ring", (right, top), "ring", on(D.PAD_SCREW_AT, ramp[2] + opened, BACK + D.RING - 1.2), anchor="rm")
    name(RING_FRONT, "keyhole", (left, low), "ring", on(D.MOUNT_AT, s2 + opened, BACK + D.RING), anchor="lm")
    name(RING_FRONT, "lever end", (right, low), "ring", on(53, LEVER - 180, BACK + D.RING), anchor="rm")
    name(FLANGE_BACK, "three pads (POM): on them the ramps run up", (left, top), "flange", on(D.PAD_AT, ramp[0], D.FLANGE_WALL - D.PAD_OUT), on(D.PAD_AT, ramp[1], D.FLANGE_WALL - D.PAD_OUT), anchor="lm")
    name(FLANGE_BACK, "way for a head", (right, top), "flange", on(D.MOUNT_AT, s1, D.FLANGE_WALL), anchor="rm")
    name(FLANGE_BACK, "stop of the open ring", (right, low), "flange", on((D.RING_STOP[0] + D.REST_END) / 2, D.RESTS[2], D.RING_STOP[1]), anchor="rm")
    name(FLANGE_BACK, "rest for a hand", (left, low), "flange", on(47, D.RESTS[1], D.FLANGE_WALL), anchor="lm")
    name(FLANGE_FRONT, "six hard rollers, two for each ball", (left, top), "flange", on(33, 209, 14), on(33, 97, 14), anchor="lm")
    name(FLANGE_FRONT, "the switch under its printed bridge", (right, top), "switch", on(19, 358, D.BRIDGE_AT + D.BRIDGE), anchor="rm")
    name(FLANGE_FRONT, "way for a head, its mouth bevelled", (right, low), "flange", on(38.7, s3, 14), anchor="rm")
    name(FLANGE_FRONT, "eleven spring pins", (left, low), "flange", pin(-9.2, -6.4), anchor="lm")
    name(TOOL_BACK, "under each head: here it bears on the ring", (right, top), "tool", on(D.MOUNT_AT + 3.6, s1, SEAT), anchor="rm")
    name(TOOL_BACK, "gold pads, for the spring pins", (left, top), "tool", pin(9.2, -6.4), anchor="lm")
    name(TOOL_BACK, "ball, one of three", (left, low), "tool", on(D.MOUNT_AT + 2.5, D.MOUNT_SEATS[0], 12.5), anchor="lm")
    name(TOOL_BACK, "washer under each screw's shoulder", (right, low), "tool", on(D.MOUNT_AT + 4.0, s1, 13.6), anchor="rm")
    studs, wall = D.HOLDER_STUDS[0], D.MOUNT_AT + D.TOOL_LOBE + D.HOLDER_AIR
    name(HOLDER_ALONE, "the lever ends press on these sides", (right, top), "holder", (-studs - 3, -6.2, 177), (-studs - 3, 6.2, 180), anchor="rm")
    name(HOLDER_ALONE, "recess: its floor carries the tool", (left, low), "holder", (wall - 2.0, 0, floor), anchor="lm")
    name(HOLDER_ALONE, "its wall, bevelled", (right, low), "holder", (-wall - 1.5, 0, floor + 2.5), anchor="rm")
    return sheet


def pin(x, y):
    """Where a contact of the mount's boards is, in the tool face's frame; x and y as the contact block's layout has them."""
    import bought
    from holders import tool_change
    middle, axes = bought.all_frames()["contact block"]
    return (np.linalg.inv(tool_change.FACE) @ [*(middle + axes @ [x, y, 1.0]), 1.0])[:3]


# each step's title; what is said in the picture is in step()
STEPS = {"back": {"in": "The tool slides in, a little higher than it will lie", "down": "Down: each lever end is between two studs", "loose": "J6 turns, the ring stands still: the pull is gone", "ramp": "The heads run on, and the switch says “open”",
                  "drop": "The heads are over the keyholes: the tool drops into its recess", "free": "J6 goes back a little, the arm looks whether the tool stayed", "up": "The arm goes up"},
         "take": {"over": "The arm comes down over the tool, its ring open", "sits": "The flange sits on the three balls", "ramp": "J6 turns the other way: the heads come behind the ring", "says": "The switch says “shut”, but nothing pulls yet",
                  "tight": "The ramps push the ring back, it pulls at the heads: tight", "up": "The tool gets its power, then up, out of the recess", "out": "And out over the studs"}}
HEAD_SAID, RAMP_SAID = "One screw's head on the ring", "One of the ring's three ramps on its pad"


def step(scene_, way_, name):
    from PIL import Image, ImageDraw
    number = list(STEPS[way_]).index(name)
    k = scene_["parts"][way_] + number
    f, run = scene_["frames"][k], Run(way_)
    i = run.row(f["t"])
    up, close = float(run.up[i]), bool(run.sits[i]) or name == "drop"                   # close: what the ring does is seen in the two close views
    sheet = Image.new("RGB", (2000, 910 if close else 820), PAPER)
    pen = ImageDraw.Draw(sheet)
    high = 70 if close else 150
    low = 100 if name in ("in", "out") else 50
    sheet.paste(seen(ABOVE, k).crop((60, low, 1140, low + 800)).resize((972, 720), Image.LANCZOS), (0, 80))
    sheet.paste(seen(OPEN, k).crop((40, 160, 1160, 700)).resize((1008, 486), Image.LANCZOS), (992, high))
    if close:
        for view, x, said in ((HEAD_CLOSE, 1010, HEAD_SAID), (RAMP_CLOSE, 1505, RAMP_SAID)):
            sheet.paste(seen(view, k).resize((482, 305), Image.LANCZOS), (x, 560))
            words(pen, (x, 872), said, 25, SOFT)
    a = lambda *p, block="holder": tuple((pixels(ABOVE, where(f, block, p))[0] - [60, low]) * 0.9 + [0, 80])
    b = lambda *p, block="holder": tuple((pixels(OPEN, where(f, block, p))[0] - [40, 160]) * 0.9 + [992, high])
    near = lambda view, x, *p, block: tuple(pixels(view, where(f, block, p), f)[0] * 482 / 900 + [x, 560])
    head = lambda *p, block="tool, head close": near(HEAD_CLOSE, 1010, *p, block=block)
    ramp = lambda *p, block="ring, ramp close": near(RAMP_CLOSE, 1505, *p, block=block)
    words(pen, (24, 14), f"{number + 1}  {STEPS[way_][name]}", 40, bold=True)
    if TOOL != "touch probe":
        words(pen, (24, sheet.height - 40), f"The tool's 48 V: {'on' if run.rows['power'][i] else 'off'}", 25, SOFT)
    over = D.HOLDER_FACE + up + FACE_UP                 # the flange's back, over the bench

    def turns(forth):
        rim = [a(*(np.array([-math.cos(math.radians(q)), math.sin(math.radians(q)), 0]) * 17 + [0, 0, over])) for q in np.linspace(40, 140, 20)]
        rim = rim if forth else rim[::-1]
        pen.line(rim[:-1], fill=INK, width=6, joint="curve")
        arrow(pen, rim[-3], rim[-1], width=6, tip=22)
        named(pen, "J6 turns the flange", (24, 790), a(*(np.array([0.62, 0.1, 0]) * 26 + [0, 0, over])), anchor="lm")
        named(pen, "the studs hold the ring", (948, 790), a(-50, 0, over - BACK), anchor="rm")
    slides = lambda ys: arrow(pen, *[a(0, y, D.HOLDER_FACE + 8) for y in ys], width=8, tip=26)
    edge, screw = b(*on(D.MOUNT_AT, 74, FACE_UP + 5), block="tool"), b(*on(D.MOUNT_AT, HEAD_AT, SEAT - 0.4), block="tool")
    if name in ("in", "out"):
        named(pen, "the lever ends pass over the studs", (1980, high + 30), b(-52, 4, over - BACK - D.RING), anchor="rm")
        named(pen, "higher than it will lie" if name == "in" else "higher than it lay", (1980, high + 470), edge, anchor="rm")
        slides((-12, -52) if name == "in" else (-52, -12))
    if name == "down":
        named(pen, "air to both studs", (948, 100), [a(-54, 6.1, over - 5.3), a(-54, -6.1, over - 5.3)], anchor="rm")
        named(pen, "a little is left to go", (1980, high + 470), b(-37.5, 6, D.HOLDER_FACE - D.TOOL_PLATE + 0.5), anchor="rm")
        named(pen, "tight", (1130, 590), head(*on(D.MOUNT_AT, HEAD_AT + 3, SEAT)))
    if name == "loose":
        turns(True)
        named(pen, "air: nothing pulls", (1150, 590), head(*on(D.MOUNT_AT + 2, HEAD_AT + 4, SEAT)))
        named(pen, "the ring sinks down its ramp", (1980, 590), ramp(*on(D.PAD_SCREW_AT, D.MOUNT_PADS[0], D.FLANGE_WALL - D.PAD_OUT), block="flange, ramp close"), anchor="rm")
    if name == "ramp":
        turns(way_ == "back")
        named(pen, "still behind the ring" if way_ == "back" else "it comes behind the ring", (1160, 590), head(*on(D.MOUNT_AT, HEAD_AT, 0.5)))
    if name == "drop":
        turns(True)
        named(pen, "it drops by its own weight", (1980, high + 470), edge, anchor="rm")
        named(pen, "the heads leave through the keyholes", (1980, high + 30), screw, anchor="rm")
        named(pen, "magnet: it holds the ring here", (1980, 590), ramp(*on(D.PAD_SCREW_AT, D.MOUNT_PADS[0] + D.MOUNT_TURN, BACK + D.RING - 2.0)), anchor="rm")
    if name == "free":
        named(pen, "free of the studs", (948, 100), [a(-54, 6.1, over - 5.3), a(-54, -6.1, over - 5.3)], anchor="rm")
        named(pen, "it stayed: the pins feel no tool", (1980, high + 470), b(*on(20, ARM_SIDE, FACE_UP), block="tool"), anchor="rm")
    if name == "up":
        named(pen, "the tool lies in its recess" if way_ == "back" else "out of its recess", (1980, high + 470), edge, anchor="rm")
    if name == "over":
        named(pen, "ways for the heads, their mouths bevelled", (1980, high + 20), b(*on(D.MOUNT_AT, HEAD_AT, D.FLANGE), block="flange"), anchor="rm")
        named(pen, "the tool lies by its own weight", (1980, high + 470), edge, anchor="rm")
    if name == "sits":
        named(pen, "a ball between its two rollers", (1980, high + 470), b(*on(D.MOUNT_AT, D.MOUNT_SEATS[0], 16.5), block="tool"), anchor="rm")
        named(pen, "in the keyhole", (1110, 590), head(*on(D.MOUNT_AT, HEAD_AT, 1.5)))
    if name == "says":
        turns(False)
        named(pen, "behind the ring, with air", (1170, 590), head(*on(D.MOUNT_AT + 2, HEAD_AT + 4, SEAT)))
    if name == "tight":
        turns(False)
        named(pen, "the ring pulls at the head", (1175, 590), head(*on(D.MOUNT_AT, HEAD_AT + 3, SEAT)))
        named(pen, "the ramp has run up on the pad", (1980, 590), ramp(*on(D.PAD_SCREW_AT, D.MOUNT_PADS[0], D.FLANGE_WALL - D.PAD_OUT), block="flange, ramp close"), anchor="rm")
    return sheet


def pictures():
    from PIL import Image
    PICTURES.mkdir(parents=True, exist_ok=True)
    scene_ = told()
    sheets = {"parts": parts_named(scene_), **{f"{w}-{n}": step(scene_, w, name) for w, steps in STEPS.items() for n, name in enumerate(steps, 1)}}
    for name, sheet in sheets.items():
        few(sheet).save(PICTURES / f"{name}.png", optimize=True)
        print(f"{name}: {(PICTURES / f'{name}.png').stat().st_size // 1000} kB")
    return 0


def begins(run):
    """From which time of the run on each step is told in the film."""
    r, m = run, moments(run)
    if run.way == "back":
        return dict(zip(m, (0.0, r.when(r.up < 5.3, m["in"]), r.when(r.ring < -0.05, m["down"]), m["ramp"] - 0.12, m["drop"] - 0.12, r.when(r.up > drop() + 0.1, m["drop"]), m["free"] + 0.6)))
    return dict(zip(m, (0.0, r.when(r.up < 0.9), r.when(r.ring > -20.9, m["sits"] + 0.1), m["says"] - 0.02, r.when(r.ring > -4.0, m["says"]), r.when(r.up > 0.1, m["tight"]), r.when(r.at[:, 1] > 0.5, m["up"]))))


def state(run, i):
    """What holds at this moment, in words."""
    import tool_mount
    ring, near = float(run.ring[i]), np.abs(run.t - run.t[i]) < 0.15
    if ring < 0.1 - D.MOUNT_TURN and run.rows["torque"][i] > 5.0:           # N·m: J6 at the open ring's stop. The gentle press, by which the arm knows where that is, is the weaker one
        return "J6 presses gently against the open ring's stop: here is open" if run.rows["torque"][near].max() < 8.0 else "J6 turns the ring to its open stop"
    if not run.sits[i] or ring < math.degrees((D.STUD_WAY - D.STUD_HEAD) / 2 / D.MOUNT_AT) - D.MOUNT_TURN:          # so far from open a head still passes its keyhole
        return "Nothing holds the tool"
    return "The ring pulls at the heads: the tool sits firmly" if ring > tool_mount.begins() - D.MOUNT_TURN else "The heads are behind the ring, but nothing pulls"


def film_picture(job):
    from PIL import Image, ImageDraw
    way_, k, n = job
    f, run = _cached()["frames"][k], _run(way_)
    i, m = run.row(f["t"]), _begins(way_)
    name = [s_ for s_, t in m.items() if t <= f["t"]][-1]
    sheet = Image.new("RGB", (1920, 1080), PAPER)
    pen = ImageDraw.Draw(sheet)
    sheet.paste(seen(ABOVE, k).resize((1100, 825), Image.LANCZOS), (-60, 120))
    sheet.paste(seen(OPEN, k).crop((40, 60, 1160, 720)).resize((900, 530), Image.LANCZOS), (1020, 100))
    for view, x, said in ((HEAD_CLOSE, 1000, HEAD_SAID), (RAMP_CLOSE, 1465, RAMP_SAID)):
        sheet.paste(seen(view, k).resize((445, 282), Image.LANCZOS), (x, 706))
        words(pen, (x, 668), said, 23, SOFT)
    words(pen, (48, 34), f"{list(m).index(name) + 1}  {STEPS[way_][name]}", 46, bold=True)
    words(pen, (1000, 1016), state(run, i), 30)
    words(pen, (48, 988), "The touch probe's plate at its holder. This tool needs no power, so that is not shown", 22, SOFT)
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
    from workers import side_by_side
    import imageio_ffmpeg
    parts = told()["parts"]
    spans = {"back": (parts["back, film"], parts["take, film"]), "take": (parts["take, film"], parts["end"])}
    with side_by_side(10) as pool:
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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in ("run", "scene", "frames", "pictures", "films"):
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(globals()[what]())
