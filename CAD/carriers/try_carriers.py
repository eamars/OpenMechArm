"""Checks the printed carriers, camera mounts and spacers (carriers_fusion.py) as they are drawn.

Run:  python CAD/carriers/try_carriers.py          (half a minute)

1. Outlines: the boxes that arm/bought.toml has for them, against which everything else is checked, cover the drawn parts.
2. Screws: their holes lie on the metal's threads (CAD/mounts.py; the hotend's plate is not drawn yet) and under the holes of the real board, and the board
   lies on them alone.
3. Shaking: how fast a board with its plugs shakes on its carrier by itself, and for the hotend's, what its motion sensor reads too much. A motion sensor sits on it, which is to see shaking up to 50 a second
   (docs/developments_plans/ADR-001-hardware_stack): the slower the carrier, the more it adds to that.
   And how fast a camera shakes on its mount: well above the arm's own slowest shaking, so that the picture moves with what the mount stands on.

Stiffness of the print and what hangs on a board are assumed, see below. The board counts as stiff, the metal too.
"""

import math
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent / "trials"), str(REPO / "arm")]
import numpy as np  # noqa: E402
import outside  # noqa: E402  (first: it stands in for Fusion)
import bought  # noqa: E402
import carriers_fusion as cf  # noqa: E402
import fea  # noqa: E402
import loads  # noqa: E402
import mounts  # noqa: E402
import solids  # noqa: E402
from loads import ABS_E  # noqa: E402

HANGS = 0.030           # kg: a T board, its plugs and lugs (arm/bought.toml); their wires hang elsewhere
HOTEND = dict(kg=0.036, size=(46.0, 44.0, 14.0), middle=(0.0, 0.0, 3.0), sensor=(13.6, 18.0, 0.0))    # the hotend's board, plugs and wires' ends (assumed), as a plate; its motion sensor, on the board
SEEN, ADDS = 50.0, 0.05         # a second, and the share of such a shaking that the carrier may add (ADR-001, "How it is held"). It means 230 a second or more by itself
OVER = 0.1              # mm a drawn part may stand out of its boxes
SOLID = 1.05 * 0.8      # g/cm³ of a print, its hollows counted
# whose threads hold a carrier, by which things, and the boards on it: their name and place in OUTLINES, which rests of theirs it uses, and whether they shake with it
SCREWS = {"T board carrier shoulder": ("shoulder bracket", ("T board carrier, shoulder, foot",), [("T board", "shoulder", (1,))]),
          "T board carrier elbow": ("upper arm", ("T board carrier, elbow, side 1", "T board carrier, elbow, side 2"), [("T board", "elbow", ())]),
          "board tray base": ("base plate", ("board tray, floor",), [("T board", "base", (0, 1)), ("clamp", "base", ())]),
          "camera plug post": ("shoulder bracket", ("plug post, shoulder, foot",), [])}
LEANS, BACK_OF_J2, PRESSED = "T board carrier shoulder", -42.8, 3.0        # it leans on that joint's back; the least its pads have to press, N, new. The board pulls with a tenth of that in a knock that stops the arm (50 mm/s in 8 ms),
                        # and plastic lets go of half its press or more in time
SHAKEN = ("T board carrier shoulder", "T board carrier elbow")
OUTLINES = REPO / "docs" / "developments_plans" / "ADR-013-v2" / "boards.toml"       # v2's boards before their copper, as electronics gives them. Once their STEP files are there, those hold
THICK = 1.6             # a board

WRIST, WRIST_KG = "camera bracket", 0.018       # the small camera's bracket; what shakes on it, with the bracket's own weight, all of it taken as if it were at the head
# a camera's own mount on the bench: the camera, the way it is held, and where: a screw's place in its own frame, how wide its head or washer presses; how fine it is cut up
HEADS = {"camera head mast": ("bench mast", [(0.0, 0.0)], 20.0, 2.5), "camera post front": ("bench front", [(u * cf.FRONT["screws"][0], v * cf.FRONT["screws"][1]) for u in (-1, 1) for v in (-1, 1)], 10.0, 6.0)}
CAMERA = dict(kg=0.025, size=(38.0, 38.0, 15.0), middle=5.0)        # with its lens and plug (assumed), as a plate; its middle in front of the board's back
ARM_SHAKES, CAMERA_ADDS = 24.0, 0.10        # the arm's own shaking is 17 to 24 a second (ADR-001); the share of it that a camera's mount may add

SCREWS_IN = {part: things for part, things, _ in SCREWS.values()}
ON_TOOL_PLATE, WALLS = "hotend wedge", 1.9      # four walls of a print
ON_WEDGE = "Orbiter plate"
ON_BLOWER = "Orbiter duct"
FINGER_GIVES, FINGER_IN, STRETCHED = (2.6, 4.2), 3.3, 0.8       # the springy finger on the wedge: N/mm, between what holds the tube's twist and what J6 does not feel as a stop; how far its nose is pushed in as the
                        # arm puts the tool down, mm (sim/change_check.py); and % that printed ABS may be stretched along its layers for a moment, a third of where it yields
ON_MAST, STRAP = "mast bracket", "mast strap"
RAPIDO, M25_THREAD = "Rapido block", 3.5      # how deep the four threads in the hotend's top are, by its maker's model
TUBE_PULLS, ACROSS = 30.0, 5.0         # N at the tube's hold: three times what the tube pulled there at the most in simulation, for a hand or a knot; MPa a print may see across its layers
M3_HEAD, M3_TURN, ORBITER_THREAD = (5.5, 3.0), 0.5, 4.6     # a screw's head, Ø and height; its thread's pitch; how deep the threads in the Orbiter's back are, by its maker's model
# wire holds: whose threads (None = it lies loose in the metal under a strap), the things of arm/bought.toml that lie on them; the line the wires take through it
# and their bundle; the ties, each as its middle, the way it goes through its slot, and the way the wires lie
HOLDS = {"wire clamp bench trunk": ("base plate", ("wire clamp, trunk past the control board, foot",), [[-145.0, -67.0, 19.6], [-110.0, -67.0, 19.6]], cf.BUNDLE["J1"],
                                    [leg for x in cf.TRUNK["ties"] for leg in (((x, -72.7, 24.2), (0, 0, 1), (1, 0, 0)), ((x, -61.4, 12.9), (0, 1, 0), (1, 0, 0)))]),
         "wire clamp bench cables": ("base plate", ("wire clamp, control board",), [[-155.0, 89.0, 21.6], [-128.0, 89.0, 21.6]], 4.5,
                                     [((x, 89.0, 17.1), (0, 1, 0), (1, 0, 0)) for x in cf.CABLES["ties"]]),
         "wire clamp base": ("base plate", ("wire clamp, base, tongue",), [[0.0, -70.0, 18.5], [0.0, -24.36, 18.5], *([0.0, x, z] for x, _, z in cf._arc(cf.DIP["over"], cf.DIP["r"], 90.0, 90.0 - cf.DIP["angle"])[1:]),
                             *([0.0, x, z] for x, _, z in cf._arc(cf.DIP["under"], cf.DIP["r"], 270.0 - cf.DIP["angle"], 360.0)[1:]), [0.0, cf.DIP["x"], 26.0]], cf.BUNDLE["J1"],
                             [((0.0, 14.2, z), (1, 0, 0), (0, 0, 1)) for z in cf.CLAMP_BASE["ties"]] + [((x, y, 14.0), (0, 0, 1), (0, 1, 0)) for y in cf.CLAMP_BASE["round"] for x in (-7.4, 7.4)]),
         "wire saddle shoulder": ("shoulder bracket", ("wire saddle, shoulder bracket, ears",), cf.saddle_way(3.0), cf.BUNDLE["J1"], []),
         "wire clamp shoulder": ("shoulder bracket", ("wire clamp, shoulder bracket, ear",), [[36.5, -8.0, 149.0], [36.5, -21.0, 149.0], [31.0, -43.0, 149.0]], cf.BUNDLE["J1"],
                                 [((36.5, y, 143.4), (1, 0, 0), (0, 1, 0)) for y in (-11.9, -16.3)]),
         "wire clamp elbow": ("upper arm", ("elbow bridge, foot 1", "elbow bridge, foot 2"), [[300.0, 100.0, 191.0], [300.0, 139.5, 191.0], [264.0, 139.5, 191.0]], cf.BUNDLE["J3"],
                              [((293.0, y, 191.0), (0, 0, 1), (0, 1, 0)) for y in (123.0, 127.4)]),
         "wire clamp upper arm": ("upper arm", ("wire clamp, upper arm's shoulder end, foot",), [[0.0, 70.0, 191.0], [0.0, 89.0, 191.0], [31.0, 89.0, 191.0]], cf.BUNDLE["J2"],
                                  [((x, 81.95, 191.0), (0, 0, 1), (1, 0, 0)) for x in (20.7, 25.1)]),
         "wire clamp forearm": ("forearm", ("wire clamp, forearm, foot",), [[305.0, 2.2, 191.0], [325.5, 2.2, 191.0], [325.5, 1.8, 215.0]], cf.BUNDLE["J3"],
                                [((x, 9.2, 191.0), (0, 0, 1), (1, 0, 0)) for x in (309.5, 313.9)]),
         "wire clamp behind J4": ("forearm end wall", ("wire clamp, J4's back, foot",), [[376.0, 0.0, 191.0], [414.0, 0.0, 191.0]], cf.BUNDLE["J4"],
                                  [((x, -5.16, 185.84), (0, 1, -1), (1, 0, 0)) for x in (382.9, 387.3)]),
         **{f"mark plug {j}": (part, (f"mark's sensor, {j}, ear",), [], 0.0, []) for j, part in (("J1", "base top"), ("J2", "shoulder bracket"), ("J3", "upper arm"))},
         "wire clamp wrist": ("wrist bracket 1", ("wire clamp, wrist bracket 1", "wire clamp, post"), [[508.5, -66.0, 190.0], [508.5, -133.5, 186.0], [545.0, -133.5, 186.0]], cf.BUNDLE["J5"],
                              [((x, -133.5, 178.7), (0, 1, 0), (1, 0, 0)) for x in (526.1, 530.5)]),
         "wire cradle wrist": ("wrist bracket 2", ("wire strap, wrist bracket 2, ear 1", "wire strap, wrist bracket 2, ear 2"), [[533.0, -27.0, 191.0], [533.0, -12.0, 191.0]], cf.BUNDLE["J5"],
                               [((540.3, y, 191.0), (0, 0, 1), (0, 1, 0)) for y in (-25.5, -21.1)]),
         "wire strap wrist": ("wrist bracket 1", ("wire strap, wrist bracket 1, ear 1", "wire strap, wrist bracket 1, ear 2"), [[505.4, -5.0, 191.0], [505.4, -20.2, 191.0], [503.2, -25.0, 191.0], [503.2, -41.0, 191.0]], 2.3,
                              [((502.6, y, 191.0), (0, 0, 1), (0, 1, 0)) for y in (-8.1, -11.7, -15.3)])}
TRAY, HUB = "Jetson tray", ((-333.0, -5.0, 3.0), (-288.0, 105.0, 23.0))      # and the room it keeps for a USB hub, which a fourth camera would bring


def rod(at, way, start, end, d):
    at, way = np.array(at, float), np.array(way, float)
    return solids.cylinder(at + start * way, at + end * way, d)


def on_arm(shape, s):
    """From the frame it is drawn in to where it is on the arm."""
    _, at, axes = s["board"]
    return solids.placed(shape, np.column_stack([axes, at]))


def outline(name, shape, there, copy=1):
    """What stands out of its boxes, mm³."""
    boxes = [s for s, _ in there.values() if s.get("printed") == name and s.get("copy", 1) == copy]
    shape = on_arm(shape, boxes[0])
    if name == LEANS:       # its pads are drawn a little into the joint they press on
        shape = solids.cut(shape, solids.block(np.array([0.0, BACK_OF_J2 + 50.0, 191.0]), np.eye(3), np.array([300.0, 100.0, 300.0])))
    for s in boxes:
        shape = solids.cut(shape, solids.block(s["at"], s["axes"], s["size"] + 2 * OVER) if s["kind"] == "box" else solids.cylinder(*s["ends"], s["d"] + 2 * OVER))
    left = solids.volume(shape)
    return [f"{left:.1f} mm³ of it stand out of its boxes in arm/bought.toml"] if left > 0.05 else []


def threads(shape, part, things):
    """Its holes against the threads they lead to."""
    wrong = []
    for m in mounts.of(part):
        if set(m[1]) & set(things):
            for at in m[6]:
                if solids.common(shape, rod(at, m[5], -40.0, 1.0, 3.0)) > 0.01 or solids.common(shape, rod(at, m[5], -4.0, 0.0, 5.0)) < 20.0:
                    wrong.append(f"no hole at the thread {at} of the {part}")
    return wrong


def outlined(kind, where):
    """A board by its outline: the middle of its back on the arm and its three directions, itself, the room behind it, and its holes and rests from that middle."""
    b = tomllib.loads(OUTLINES.read_text(encoding="utf-8"))[kind]
    place = next(p for p in b["place"] if p["where"] == where)
    x, y = (np.array(place[k], float) for k in ("x", "y"))
    axes, half = np.column_stack([x, y, np.cross(x, y)]), np.array(b["size"]) / 2
    at = np.array(place["corner"], float) + axes @ [*half, -THICK]
    holes, rests = (np.array(b.get(k, []), float).reshape(-1, 2) - half for k in ("holes", "rests"))
    lies = solids.block(at + axes @ [0.0, 0.0, THICK / 2], axes, np.array([*b["size"], THICK]))
    for h in holes:
        lies = solids.cut(lies, solids.cylinder(at + axes @ [*h, -1.0], at + axes @ [*h, THICK + 1], cf.CLEAR))
    behind = solids.block(at - axes @ [0.0, 0.0, b["under"] / 2 + .05], axes, np.array([*b["size"], b["under"] - .1]))
    return at, axes, lies, behind, holes, rests


def lies_on(shape, name, at, axes, lies, behind, holes, rests):
    """The board's holes over those for its screws, the board on the rings round them and on its rests alone, and nothing else where pins stand out behind it."""
    wrong = []
    for h in [*holes, *rests]:
        behind = solids.cut(behind, solids.cylinder(at + axes @ [*h, 1.0], at + axes @ [*h, -20.0], cf.BOSS + .1))
    for x, y in rests:
        if solids.common(shape, solids.cylinder(at + axes @ [x, y, -.25], at + axes @ [x, y, -.15], 5.8)) < .9 * .1 * math.pi / 4 * 5.8 ** 2:
            wrong.append(f"the {name} has no rest at {(at + axes @ [x, y, 0.0]).round(1).tolist()}")
    if (v := solids.common(shape, behind)) > .5:
        wrong.append(f"{v:.1f} mm³ of it stand where the pins of the {name} are")
    for x, y in holes:
        hole, into = at + axes @ [x, y, 0.0], -axes[:, 2]
        if solids.common(lies, rod(hole, into, -9.0, 1.0, 3.0)) > 0.01 or solids.common(lies, rod(hole, into, -1.0, 0.0, 5.0)) < 5.0:
            wrong.append(f"the {name} has no hole at {hole.round(1).tolist()}")
        if solids.common(shape, rod(hole, into, 0.0, 8.6, cf.TAP - 0.1)) > 0.01:
            wrong.append(f"no way for the board's screw at {hole.round(1).tolist()}")
        ring = solids.cut(rod(hole, into, 0.15, 0.25, 6.6), rod(hole, into, 0.0, 1.0, 3.4))
        if solids.common(shape, ring) < 0.9 * solids.volume(ring):
            wrong.append(f"the board does not lie on it at {hole.round(1).tolist()}")
    if (v := solids.common(shape, lies)) > 0.01:
        wrong.append(f"the board cuts into it by {v:.2f} mm³")
    return wrong


def solid_metal(part, points):
    """Which of these points on a carrier's foot have the part's metal behind them: the bracket's edge is lower than the foot."""
    metal = solids.Probe(solids.parts()[part])
    into = np.array(next(m[5] for m in mounts.of(part) if any(t in m[1] for t in SCREWS_IN[part])), float)
    return np.array([metal.metal(p + 0.2 * into) for p in points])


def on_spacers(shape, board, holes, high):
    """The board's holes over those for its screws, a spacer between them, and nothing of the board in what carries it."""
    wrong, lies = [], solids.own_board(board)
    _, at, axes = board["board"]
    for x, y in holes:
        p, out = at + axes @ [x, y, 0.0], axes[:, 2]
        if solids.common(lies, solids.cylinder(p - out, p + 3 * out, 3.0)) > 0.01 or solids.common(shape, solids.cylinder(p - (high + 14.0) * out, p, 2.5)) > 0.01:
            wrong.append(f"no way for the board's screw at {x:.1f}, {y:.1f}")
        if solids.common(shape, solids.cylinder(p - (high + .5) * out, p - (high + .1) * out, cf.BOSS)) < .4 * .95 * math.pi / 4 * (cf.BOSS ** 2 - cf.CLEAR ** 2):
            wrong.append(f"the spacer at {x:.1f}, {y:.1f} does not stand on it")
    if (v := solids.common(shape, lies)) > 0.01:
        wrong.append(f"the board cuts into it by {v:.2f} mm³")
    return wrong


def shaking(name, part, things, at, axes, holes):
    """Sag of the board on it under its own weight in the worst direction, mm. Held where each screw presses it on the metal: a cone from under its head, 10 wide."""
    x, tets = fea.mesh([f"carriers/{name.replace(' ', '-')}.step"], 3.0, finest=3)
    held = np.concatenate([fea.on_face(x, np.array(p, float), np.array(m[5], float), 0, 10.0, tol=0.05) for m in mounts.of(part) if set(m[1]) & set(things) for p in m[6]])
    held = held[solid_metal(part, x[held])]
    moved = np.concatenate([fea.on_face(x, at + axes @ [u, v, 0.0], axes[:, 2], cf.TAP, cf.BOSS, tol=0.15) for u, v in holes])
    presses = None
    if name == LEANS:
        pads = np.concatenate([fea.on_face(x, np.array([px, cf.PAD_TIP, pz]), np.array([0.0, 1.0, 0.0]), 0, cf.PAD, tol=0.05) for px, pz in cf.PADS])
        give = fea.solve(x, tets, held, pads, x[pads].mean(axis=0))[0][1, 1] * fea.E / ABS_E
        presses, held = (cf.PAD_TIP - BACK_OF_J2) / give, np.concatenate([held, pads])
    if len(held) < 20 or len(moved) < 20:
        raise RuntimeError(f"{name}: faces not found ({len(held)} and {len(moved)} nodes)")
    give = fea.solve(x, tets, held, moved, at + axes @ [0.0, 0.0, 4.0])[0][:3, :3] * fea.E / ABS_E         # its weight pulls at its middle, 4 in front of its back
    return float(np.linalg.eigvalsh((give + give.T) / 2).max()) * HANGS * 9.81, presses


def plate(thing, axes):
    """The mass of a flat thing, in tons and about its middle, against moving and turning; `axes` = its three directions."""
    tons, (a, b, c) = thing["kg"] * 1e-3, np.array(thing["size"]) ** 2
    turn = axes @ np.diag([b + c, a + c, a + b]) @ axes.T * tons / 12
    return np.block([[np.eye(3) * tons, np.zeros((3, 3))], [np.zeros((3, 3)), turn]])


def slowest(give, mass, soft):
    """How often a second it shakes in the slowest way, with a print that gives `soft` times as much."""
    return np.sqrt(np.linalg.eigvals(np.linalg.solve(mass, np.linalg.inv((give + give.T) / 2 * soft))).real.min()) / (2 * math.pi)


def seat(shape, r, own, back):
    """Does the camera fit onto its four bosses? What is wrong, its holes and the way it looks, in the mount's own frame. `r` = its directions there, `own` = from its frame."""
    wrong, look, holes = [], r[:, 2], [own([x, y, back]) for x in (-cf.CAMERA_HOLES, cf.CAMERA_HOLES) for y in (-cf.CAMERA_HOLES, cf.CAMERA_HOLES)]
    for hole in holes:
        if solids.common(shape, rod(hole, -look, 0.0, 6.9, cf.TAP_CAMERA - 0.1)) > 0.01:
            wrong.append(f"no way for the camera's screw at {hole.round(1).tolist()}")
        ring = solids.cut(rod(hole, -look, 0.15, 0.25, 5.0), rod(hole, -look, 0.0, 1.0, 3.0))
        if solids.common(shape, ring) < 0.95 * solids.volume(ring):
            wrong.append(f"the camera does not lie on it at {hole.round(1).tolist()}")
    board = solids.block(np.mean(holes, axis=0) + 0.8 * look, r, np.array([38.0, 38.0, 1.6]))
    if (v := solids.common(shape, board)) > 0.01:
        wrong.append(f"the camera's board cuts into it by {v:.2f} mm³")
    return wrong, holes, look


def wrist(name, shape, there):
    """The wrist camera's bracket: list of what is wrong, and how often a second the camera's head shakes on it, also with a print a fifth softer. It is held where its screws
    press it on the metal, 10 wide; the metal and the head count as stiff."""
    _, at, axes = next(s for s, _ in there.values() if s.get("printed") == name)["board"]
    o, r = bought.all_frames()["camera"]
    own, up = (lambda p: axes.T @ (np.array(p, float) - at)), np.array([0.0, 0.0, 1.0])
    look, side = axes.T @ r[:, 2], axes.T @ r[:, 0]
    wrong = outline(name, shape, there) + threads(on_arm(shape, {"board": (name, at, axes)}), "tool flange", ("camera bracket, foot",))
    here = on_arm(shape, {"board": (name, at, axes)})
    for what in ("camera, wired", "wires, through the mount's foot"):
        found = {n: pieces for n, (_, pieces) in there.items() if n.startswith(what)}
        wrong += [f"the {n} cuts into it by {v:.2f} mm³" for n, pieces in found.items() if (v := sum(solids.common(here, p) for p in pieces)) > 0.01] if found else [f"nothing drawn is called '{what}', so nobody looked whether it cuts into it"]
    for x, y in cf.WRIST_BOARD:                 # its own board under four bosses
        hole = np.array([x, y, cf.STALK["boss"]])
        ring = solids.cut(rod(hole, up, 0.15, 0.25, 4.6), rod(hole, up, 0.0, 1.0, 2.6))
        if solids.common(shape, rod(hole, up, 0.0, 4.6, cf.TAP_M2 - 0.1)) > 0.01 or solids.common(shape, ring) < 0.95 * solids.volume(ring):
            wrong.append(f"no place for the board's screw at {hole.round(1).tolist()}")
    floor = own(o + r @ [0.0, 0.0, cf.SEAT_FROM])
    under = solids.block(floor - 0.2 * look, axes.T @ r, np.array([9.0, 9.0, 0.1]))
    if solids.common(shape, under) < 0.95 * solids.volume(under):
        wrong.append("the camera's head does not lie on its seat")
    far, _, z = cf.SEAT_SCREW
    if solids.common(shape, rod(own(o + r @ [far, 0.0, z]), -side, 0.0, 6.0, cf.TAP_M2 - 0.1)) > 0.01:
        wrong.append("no way for the screw that holds the camera's head")
    x, tets = fea.mesh([f"carriers/{name.replace(' ', '-')}.step"], 2.5, finest=3)
    held = np.concatenate([fea.on_face(x, own(p), axes.T @ np.array(m[5], float), 0, 10.0, tol=0.35) for m in mounts.of("tool flange") if "camera bracket, foot" in m[1] for p in m[6]])
    moved = fea.on_face(x, floor, look, 0, 9.0, tol=0.1)
    if len(held) < 20 or len(moved) < 10:
        raise RuntimeError(f"{name}: faces not found ({len(held)} and {len(moved)} nodes)")
    give = fea.solve(x, tets, held, moved, floor + 3.5 * look)[0] * fea.E / ABS_E
    mass = plate(dict(kg=WRIST_KG, size=(9.0, 9.0, 7.0)), axes.T @ r)
    return wrong, slowest(give, mass, 1.0), slowest(give, mass, 1.25)


def head(name, shape, there):
    """The same for a camera on the bench: what is wrong, and how often a second it shakes on its mount. The mast and the bench count as stiff."""
    (whose, screws, wide, fine), frames = HEADS[name], bought.all_frames()
    x, tets = fea.mesh([f"carriers/{name.replace(' ', '-')}.step"], fine, finest=6 if fine > 3 else 3)
    held = np.concatenate([fea.on_face(x, np.array([*p, 0.0]), np.array([0.0, 0.0, 1.0]), 0, wide, tol=0.05) for p in screws])
    (at, axes), (o, r) = frames[f"camera head, {whose}"], frames[f"camera, {whose}"]
    wrong, holes, look = seat(shape, axes.T @ r, lambda p: axes.T @ (o + r @ p - at), -cf.CAMERA_BOARD)
    wrong += outline(name, shape, there)
    if name == "camera head mast":
        for what, a, b, d in (("its screw", -1.0, 100.0, 8.0), ("the screw's head", cf.HEAD_FOOT, 100.0, 13.0), ("a key", cf.HEAD_FOOT, 100.0, 8.0)):
            if (v := solids.common(shape, solids.cylinder(np.array([0.0, 0.0, a]), np.array([0.0, 0.0, b]), d))) > 0.01:
                wrong.append(f"no way for {what}: {v:.1f} mm³ are in it")
    moved = np.concatenate([fea.on_face(x, h, look, cf.TAP_CAMERA, 5.4, tol=0.1) for h in holes])
    if len(held) < 20 or len(moved) < 20:
        raise RuntimeError(f"{name}: faces not found ({len(held)} and {len(moved)} nodes)")
    give = fea.solve(x, tets, held, moved, np.mean(holes, axis=0) + CAMERA["middle"] * look)[0] * fea.E / ABS_E
    mass = plate(CAMERA, axes.T @ r)
    return wrong, slowest(give, mass, 1.0), slowest(give, mass, 1.25)


def on_the_head(there):
    """The Orbiter's plate as it carries the tool's board and the cooling fan: how often a second each shakes by itself in its slowest way, and how much too much the board's
    motion sensor reads at SEEN a second, in the worst direction; the same with a print a fifth softer than reckoned. The wedge counts as stiff, and so does the printhead: it
    is held where its four screws press it on the wedge, 7 wide."""
    x, tets = fea.mesh([f"carriers/{ON_WEDGE.replace(' ', '-')}.step"], 3.0, finest=3)
    at_x, out = cf.WING["screw"], np.array([0.0, 1.0, 0.0])
    held = np.concatenate([fea.on_face(x, np.array([(np.array(a) - cf.slope()[0]) @ cf.slope()[1], a[1], 0.0]), np.array([0.0, 0.0, 1.0]), 0, 7.0, tol=0.05) for a, _ in cf.wedge_inserts()[:4]])
    (_, o, r), (_, o1, r1) = there["hotend, plate"][0]["board"], there["hotend, power board"][0]["board"]
    here = lambda p: r.T @ (o1 + r1 @ np.array(p, float) - o)           # from the board's frame to the plate's
    fan, rows, w = there["hotend, cooling fan"][0], [], 2 * math.pi * SEEN
    for post, faces, middle, thing, axes in ((cf.BOARD_POST, (cf.BOARD_POST["y"][1],) * 2, here(HOTEND["middle"]), HOTEND, r.T @ r1),
                                             (cf.BLOWER_POST, (cf.BLOWER_POST["y"][1], cf.BLOWER_POST["y"][1] + cf.BLOWER_POST["pad"]), r.T @ (fan["at"] - o), dict(kg=fan["mass"], size=fan["size"]), r.T @ fan["axes"])):
        moved = np.concatenate([fea.on_face(x, np.array([at_x, y, z]), out, cf.TAP, cf.LEG, tol=0.1) for y, z in zip(faces, post["holes"])])
        if len(held) < 20 or len(moved) < 20:
            raise RuntimeError(f"{ON_WEDGE}: faces not found ({len(held)} and {len(moved)} nodes)")
        give, mass = fea.solve(x, tets, held, moved, middle)[0] * fea.E / ABS_E, plate(thing, axes)
        for soft in (1.0, 1.25):
            moves = np.linalg.solve(np.linalg.inv((give + give.T) / 2 * soft) - w ** 2 * mass, w ** 2 * mass[:, :3])     # against its foot, which moves by 1 in x, y or z
            away = here(HOTEND["sensor"]) - middle if thing is HOTEND else np.zeros(3)
            rows.append((slowest(give, mass, soft), max(np.linalg.norm(np.eye(3)[k] + moves[:3, k] + np.cross(moves[3:, k], away)) for k in range(3)) - 1))
    return rows


def hold(shape, part, things, line, wide, ties):
    """A wire hold: its screws over their threads, a way for the wires and for each tie, and metal nowhere in it."""
    wrong = threads(shape, part, things) if part else []
    line = [np.array(p, float) for p in line]
    if (v := sum(solids.common(shape, solids.cylinder(a, b, wide)) for a, b in zip(line, line[1:]))) > 0.05:
        wrong.append(f"the wires cut into it by {v:.2f} mm³")
    for at, through, along in ties:
        at, through, along = (np.array(v, float) for v in (at, through, along))
        through /= np.linalg.norm(through)
        band = solids.block(at, np.column_stack([through, along, np.cross(through, along)]), np.array([24.0, 2.6, 1.2]))
        if (v := solids.common(shape, band)) > 0.01:
            wrong.append(f"no way for the tie at {at.round(1).tolist()}: {v:.2f} mm³ are in it")
    return wrong + [f"the {n} cuts into it by {v:.2f} mm³" for n, m in solids.parts().items() if (v := solids.common(shape, m)) > 0.01]


def on_the_plate(shape):
    """The plug plate: its screws over their threads, and a way for each tie, down on one side of what it holds, across below and up on the other."""
    wrong, floor = threads(shape, "base plate", ("plug plate",)), cf.PLUG_PLATE["z"][0]
    for x, y, out in (tie for row in cf.PLUG_ROWS for tie in row):
        way = [((x - 1.8, y - out - .8, floor + .05), (x + 1.8, y + out + .8, floor + 1.2)), *(((x - 1.8, y + e - .8, floor), (x + 1.8, y + e + .8, floor + 9.0)) for e in (-out, out))]
        if any(solids.common(shape, solids.box(*b)) > 0.01 for b in way):
            wrong.append(f"no way for a tie at {x:g}, {y:g}")
    return wrong


def on_the_tray(shape, there):
    """What stands on it: does all of it lie flat on the floor and clear of the rims, does the room kept for a hub stay free, and does a tie go round it?"""
    wrong = []
    for n, (s, pieces) in there.items():
        if n.startswith("Jetson") and not n.startswith(TRAY) and (v := sum(solids.common(shape, p) for p in pieces)) > 0.01:
            wrong.append(f"{n} cuts into it by {v:.1f} mm³")
    room, isolator = solids.box(*HUB), there["Jetson, isolator"][0]
    wrong += [f"{n} stands in the room for a hub" for n, pieces in [(TRAY, [shape]), *((n, p) for n, (_, p) in there.items() if not n.startswith(TRAY))] if sum(solids.common(room, p) for p in pieces) > 0.01]
    lo, hi = np.array(HUB)
    for n, at, size, ties, across, enough in (("a hub", (lo + hi) / 2, hi - lo, cf.HUB_TIES, 0, 2), ("Jetson, isolator", isolator["at"], isolator["size"], cf.ISOLATOR_TIES, 1, 1)):
        half, xy = size / 2, ("x", "y")
        ends, rows = ties[xy[across]], ties[xy[1 - across]]
        k = 1 - across
        if not (min(ends) < at[across] - half[across] and max(ends) > at[across] + half[across]):
            wrong.append(f"no slots for a tie on both sides of {n}")
        if sum(abs(r - at[k]) < half[k] - 5 for r in rows) < enough:
            wrong.append(f"{n} is not held by {enough} of its ties")
        for r in rows:
            for e in (min(ends), max(ends)):
                p = np.array([e, r] if across == 0 else [r, e])
                if solids.common(shape, solids.box((*(p - 0.8), -1.0), (*(p + 0.8), 4.0))) > 0.01:
                    wrong.append(f"no way for a tie at {p.tolist()}")
    return wrong


def by_itself(sag):
    """How often a second a board shakes by itself that sags so many mm, and the share that adds to a shaking of SEEN a second."""
    shakes = math.sqrt(9810.0 / sag) / (2 * math.pi)
    return shakes, 1 / (1 - (SEEN / shakes) ** 2) - 1


def on_the_tool_plate(shape):
    """The hotend's wedge: four walls of plastic round every hole, nuts and screws below the slope, and all of it goes through a holder's mouth."""
    D, wrong, up = cf.pf.dims, [], np.array([0.0, 0.0, 1.0])
    out = cf.slope()[2]
    foot = D.TOOL_PLATE
    corner, holes = 2 * cf.WEDGE_NUT / math.sqrt(3), []
    for a, deep in zip(np.array(cf.wedge_nuts()), D.TOOL_MOTOR[1].values()):
        slope = cf.WEDGE_MIDDLE - (a[0] + corner / 2) * out[0] / out[2]          # its lowest place over the pocket
        nut, tip = foot + cf.WEDGE_FLOOR + 4.0, deep + 10.0                       # a lock nut is 4 high; the screw is an M3 x 10
        if not nut + 0.5 < tip < slope:
            wrong.append(f"the nut at {a[0]:.0f}, {a[1]:.0f} ends at {nut:.1f}, its screw at {tip:.1f}, the slope over them at {slope:.1f}")
        holes.append((a + up * cf.WEDGE_FLOOR, up, slope - WALLS * out[0] / out[2] - foot - cf.WEDGE_FLOOR, corner, cf.WEDGE_NUT ** 2 * math.sqrt(3) / 2))
    holes += [(np.array(a), np.array(v), cf.INSERT_DEEP, cf.INSERT, math.pi / 4 * cf.INSERT ** 2) for a, v in cf.wedge_inserts()]
    return wrong + thin_round(shape, holes)


def thin_round(shape, holes):
    """Where less than four walls are left round a hole: from a point the way in, how deep, how wide, and the hole's own area."""
    wrong = []
    for a, way, deep, d, gone in holes:
        round_it = d + 2 * WALLS
        missing = (deep - 0.2) * (math.pi / 4 * round_it ** 2 - gone) - solids.common(shape, solids.cylinder(a + way * 0.1, a + way * (deep - 0.1), round_it))
        if missing > 1.0:
            wrong.append(f"round the hole at {a[0]:.0f}, {a[1]:.0f}, {a[2]:.0f} less than {WALLS} mm of plastic is left: {missing:.1f} mm³ are missing")
    return wrong


def without_its_finger(shape):
    """The wedge without the springy finger, which goes through the mouth outside that circle: sim/change_check.py takes it there and puts it down with it."""
    way, far = math.radians(cf.pf.dims.HOTEND_FINGER["way"]), np.array([0.0, 0.0, 1.0])
    along = np.array([math.cos(way), math.sin(way), 0.0])
    return solids.cut(shape, solids.block(along * 48.0 + np.cross(far, along) * 27.0, np.column_stack([along, np.cross(far, along), far]), np.array([80.0, 14.0, 60.0])))


def the_finger():
    """Whether it gives as much as it has to, and its plastic stands that."""
    gives, stretched = loads.finger()
    most, (least, hardest) = 100 * stretched * FINGER_IN, FINGER_GIVES
    return [] if least <= gives <= hardest and most <= STRETCHED else [f"its finger gives with {gives:.1f} N/mm and is stretched by {most:.2f} %: {least:g} to {hardest:g} and {STRETCHED:g} at most"], gives, most


def on_the_mast(shape, strap):
    """The mast's bracket and its strap, in their own frame: a way for the four screws through both, long enough for the lock nuts; the nuts beside the cheeks; the tube and its sleeve free in their grooves and
    a way for every tie. And MPa where a hold grows out of the bracket, across its layers, pulled there with TUBE_PULLS in the worse direction."""
    b, m, wrong = cf.MAST_BRACKET, cf.MAST_STRAP, []
    empty = lambda s, what: solids.common(s, what) < 0.01
    foot = -m["gap"] - m["flange"]
    for x in (b["screws"][0], -b["screws"][0]):
        for y in (b["screws"][1], -b["screws"][1]):
            rod, nut = solids.cylinder(np.array([x, y, b["thick"] + 1]), np.array([x, y, b["thick"] - 20.0]), 3.2), solids.cylinder(np.array([x, y, foot]), np.array([x, y, foot - 5.0]), 5.4)
            if not (empty(shape, rod) and empty(strap, rod) and empty(strap, nut)):
                wrong.append(f"no way for the screw at {x:g}, {y:g} or its nut")
    if 20.0 - b["thick"] + foot < 4.0 + 0.5:
        wrong.append("an M3 x 20 does not come through its lock nut")
    if solids.common(shape, strap) > 0.01 or not empty(strap, solids.block(np.array([0.0, 0.0, -15.0]), np.eye(3), np.array([30.0, 52.0, 30.0]))):
        wrong.append("the strap meets the bracket, or has no room for the mast")
    worst = 0.0
    for ((x, y), lean, r, (long, across), ties), wide in ((b["sleeve"], 9.0), (b["tube"], 4.0)):
        way = np.array([lean, 1.0, 0.0]) / math.hypot(1.0, lean)
        beside, at = np.array([way[1], -way[0], 0.0]), np.array([x, y, b["axis"]])
        if not empty(shape, solids.cylinder(at - way * 20, at + way * 20, wide - 0.02)):
            wrong.append(f"the thing {wide:g} thick does not lie in its groove")
        under = math.floor((b["axis"] - r * math.sqrt(2) - 5.0) / cf.LAYER) * cf.LAYER + 1.0
        if any(not empty(shape, solids.block(np.array([x, y, under]) + way * u, np.column_stack([beside, way, [0.0, 0.0, 1.0]]), np.array([30.0, 2.6, 1.2]))) for u in ties):
            wrong.append(f"no way for a tie under the thing {wide:g} thick")
        worst = max(worst, TUBE_PULLS * (b["axis"] - b["thick"]) * 6 / (long * across * min(long, across)))
    if worst > ACROSS:
        wrong.append(f"a hold breaks with {worst:.1f} MPa: {ACROSS:g} at most")
    return wrong, worst


def through_a_mouth(shape):
    """What of a tool's part, where it lies on the arm, stands outside the circle that goes through a holder's mouth, and too near the tool plate."""
    (o, r), foot = bought.all_frames()["tool face"], cf.pf.dims.TOOL_PLATE
    a, b = o + r @ np.array([0.0, 0.0, foot]), o + r @ np.array([0.0, 0.0, foot + 11.0])
    low = solids.common(shape, solids.cylinder(a, b, 200.0)) - solids.common(shape, solids.cylinder(a, b, 64.0))
    return [f"{low:.1f} mm³ of it stand outside the circle that goes through a holder's mouth"] if low > 0.01 else []


def on_the_wedge(shape):
    """The Orbiter's plate, all its eight screws M3 x 10: its own four over the wedge's inserts, the head's four sunk so far that the wedge keeps them from turning back, both long enough."""
    wrong, up, holes = [], np.array([0.0, 0.0, 1.0]), []
    middle, along, out = (np.array(v) for v in cf.slope())
    (wide, high), free, area = M3_HEAD, lambda a, b, d: solids.common(shape, solids.cylinder(a, b, d)) < 0.01, math.pi / 4 * cf.CLEAR ** 2
    own = [np.array([(np.array(a) - middle) @ along, a[1], 0.0]) for a, _ in cf.wedge_inserts()[:4]]
    head = [np.array([x, y, 0.0]) for x in cf.ORBITER_HOLES[0] for y in cf.ORBITER_HOLES[1]]
    for what, places, seat, face, thread in (("its own", own, cf.ORBITER_SHELF, 0.0, 4.0), ("the head's", head, cf.ORBITER_HEADS, cf.ORBITER, ORBITER_THREAD)):
        way = 1 if face else -1                             # the way the screw goes
        inside = 10.0 - abs(face - seat)
        if not 1.2 * 3 <= inside <= thread + 0.01:
            wrong.append(f"{what} screws are {inside:.1f} in a thread {thread:g} deep")
        for a in places:
            if not free(a - up, a + up * (cf.ORBITER + 1), 3.2) or not free(a + up * seat, a + up * (seat - way * (cf.ORBITER if way < 0 else seat + 1)), wide):
                wrong.append(f"no way for {what} screw at {a[0]:.1f}, {a[1]:.1f}")
            bears = solids.common(shape, solids.cylinder(a + up * (seat + way * 2 * cf.LAYER), a + up * (seat + way * 1.0), wide)) / (1.0 - 2 * cf.LAYER)
            if bears < 0.98 * (math.pi / 4 * wide ** 2 - area):
                wrong.append(f"{what} screw at {a[0]:.1f}, {a[1]:.1f} bears on {bears:.1f} mm² only")
            low = min(seat, face) + (2 * cf.LAYER if way > 0 else cf.BED)           # past the two layers that bridge a seat, or the bevel on the bed
            holes.append((a + up * low, up, max(seat, face) - low, cf.CLEAR, area))
    holes += [(a + up * cf.BED, up, cf.ORBITER_HEADS - cf.BED, cf.HEAD, math.pi / 4 * cf.HEAD ** 2) for a in head]
    if not 0.0 < cf.ORBITER_HEADS - high < M3_TURN:
        wrong.append(f"the head's screws can turn back by {cf.ORBITER_HEADS - high:.1f} mm before the wedge stops them; one turn is {M3_TURN}")
    return wrong + thin_round(shape, holes)


def on_the_plate_s_holes(shape, there):
    """The Rapido's block: its inserts over the holes of the Orbiter's plate, plastic round every hole, the screws long enough, and nothing of the hotend, its fan or the plate in it."""
    b, r, f, wrong = cf.RAPIDO_BLOCK, cf.RAPIDO, cf.RAPIDO_FAN, []
    back = [(np.array([b["x"][1], -y, -(cf.ORBITER_TIP + x)]), np.array([-1.0, 0.0, 0.0])) for x in cf.ORBITER_HOLES[0] for y in cf.ORBITER_HOLES[1]]
    holes = [(a, way, cf.INSERT_DEEP, cf.INSERT, math.pi / 4 * cf.INSERT ** 2) for a, way in back]
    y = b["wing"][1][1]
    holes += [(np.array([f["x"] + i * f["pitch"] / 2, y, f["z"] + j * f["pitch"] / 2]), np.array([0.0, -1.0, 0.0]), 20.0 - f["size"][1] - 1.8, cf.TAP, math.pi / 4 * cf.TAP ** 2) for i in (1, -1) for j in (1, -1)]
    if not 1.0 * 2.5 <= (inside := 8.0 - b["under"]) <= M25_THREAD:
        wrong.append(f"the hotend's screws are {inside:.1f} in a thread {M25_THREAD:g} deep")
    if not 0.0 < f["deep"] - (20.0 - f["size"][1]) < 1.0:
        wrong.append("the fan's M3 x 20 do not fit their holes")
    on = on_arm(shape, there["hotend, Rapido block, shelf"][0])
    for n in ("hotend, Rapido, heatsink", "hotend, Rapido, tube's coupling", "hotend, heatsink fan, Rapido's"):
        if (v := sum(solids.common(on, p) for p in there[n][1])) > 0.01:
            wrong.append(f"{n} cuts into it by {v:.1f} mm³")
    plate = on_arm(solids.step(HERE / f"{ON_WEDGE.replace(' ', '-')}.step"), there["hotend, plate"][0])
    if (v := solids.common(on, plate)) > 0.01 or (v := sum(solids.common(plate, p) for p in there["hotend, heatsink fan, Rapido's"][1])) > 0.01:
        wrong.append(f"the plate cuts into it, or into its fan, by {v:.1f} mm³")
    return wrong + thin_round(shape, holes)


def tube_s_hold():
    """MPa at the foot of the post to which the tube is tied, pulled along the tube and to the side. Its layers lie across it."""
    h = cf.TUBE_HOLD
    long, wide, arm = h["x"][1] - h["x"][0], 2 * h["y"], h["axis"] - cf.ORBITER_SHELF
    return max(TUBE_PULLS * arm * 6 / (wide * long ** 2), TUBE_PULLS * arm * 6 / (long * wide ** 2))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    there, bad = {s["name"]: (s, p) for s, p in solids.bought({"boards", "hotend", "wired camera"})}, 0
    rapido = {s["name"]: (s, p) for s, p in solids.bought({"boards", "hotend", "Rapido", "wired camera"})}
    for name in cf.PARTS:
        shape = solids.step(HERE / f"{name.replace(' ', '-')}.step")
        wrong = [] if len(solids.pieces(shape)) == 1 else [f"it is in {len(solids.pieces(shape))} pieces"]
        line = f"{name}: {solids.volume(shape) * SOLID * 1e-3:.1f} g"
        if name in SCREWS:
            part, things, boards = SCREWS[name]
            wrong += outline(name, shape, there) + threads(shape, part, things)
            for kind, where, on in boards:
                at, axes, lies, behind, holes, rests = outlined(kind, where)
                wrong += lies_on(shape, f"{kind}, {where}", at, axes, lies, behind, holes, rests[list(on)])
            if name not in SHAKEN:
                print(line + "".join(f"\nFAIL  {w}" for w in wrong))
                bad += len(wrong)
                continue
            sag, presses = shaking(name, part, things, at, axes, holes)
            if presses is not None:
                line += f"; its pads press on the joint's back with {presses:.1f} N"
                if presses < PRESSED:
                    wrong.append(f"they come off it when the arm shakes: {PRESSED:.0f} N at least")
            shakes, adds = by_itself(sag)
            line += f"; its board sags {1000 * sag:.1f} µm and shakes at {shakes:.0f} a second by itself, which adds {100 * adds:.1f} % to a shaking of {SEEN:.0f} a second. " \
                    "With a print a fifth softer than reckoned: {:.0f} a second and {:.1f} %".format(*(k * v for k, v in zip((1, 100), by_itself(sag / 0.8))))
            if adds > ADDS:
                wrong.append(f"it is too soft: {100 * ADDS:.0f} % at most")
        elif name == "plug plate":
            wrong += outline(name, shape, there) + on_the_plate(shape)
        elif name in HOLDS:
            wrong += outline(name, shape, there) + hold(on_arm(shape, next(s for s, _ in there.values() if s.get("printed") == name)), *HOLDS[name])
        elif name == TRAY:
            wrong += outline(name, shape, there) + threads(shape, "base plate", (f"{TRAY}, tongue",)) + on_the_tray(shape, there)
            if (v := solids.common(shape, solids.parts()["base plate"])) > 0.01:
                wrong.append(f"the base plate cuts into it by {v:.1f} mm³")
        elif name == ON_TOOL_PLATE:
            bad_finger, gives, most = the_finger()
            wrong += outline(name, shape, there) + on_the_tool_plate(shape) + bad_finger + through_a_mouth(on_arm(without_its_finger(shape), there["hotend, wedge"][0]))
            line += f"; its finger gives with {gives:.1f} N/mm, and {FINGER_IN:g} mm stretch it by {most:.2f} %"
        elif name == ON_WEDGE:
            board, (_, o, r) = there["hotend, power board"][0], there["hotend, plate"][0]["board"]
            _, o1, r1 = board["board"]
            holes, there_it_is = [(r1.T @ (o + r @ np.array([cf.WING["screw"], cf.BOARD_POST["y"][1], z]) - o1))[:2] for z in cf.BOARD_POST["holes"]], on_arm(shape, there["hotend, plate"][0])
            wrong += outline(name, shape, there) + on_the_wedge(shape) + through_a_mouth(there_it_is) + on_spacers(there_it_is, board, holes, 4.0)
            (shakes, adds), (soft, soft_adds), (fan, _), (soft_fan, _) = on_the_head(there)
            line += f"; its board shakes at {shakes:.0f} a second by itself, and its motion sensor reads {100 * adds:.1f} % too much at {SEEN:.0f} a second. " \
                    f"With a print a fifth softer than reckoned: {soft:.0f} a second and {100 * soft_adds:.1f} %. The cooling fan shakes at {fan:.0f} and {soft_fan:.0f}"
            line += f". The tube's hold: {tube_s_hold():.1f} MPa with {TUBE_PULLS:.0f} N on the tube"
            if tube_s_hold() > ACROSS:
                wrong.append(f"the tube's hold breaks: {ACROSS:g} MPa at most")
            if soft_adds > ADDS:
                wrong.append(f"it is too soft: {100 * ADDS:.0f} % at most")
        elif name in (ON_MAST, STRAP):
            wrong += outline(name, shape, there)
            if name == ON_MAST:
                found, worst = on_the_mast(shape, solids.step(HERE / f"{STRAP.replace(' ', '-')}.step"))
                wrong += found
                line += f"; {TUBE_PULLS:.0f} N at a hold put {worst:.1f} MPa across its layers"
        elif name == ON_BLOWER:
            wrong += outline(name, shape, there)
        elif name == RAPIDO:
            wrong += outline(name, shape, rapido) + on_the_plate_s_holes(shape, rapido)
        elif name == WRIST or name in HEADS:
            found, shakes, soft = (head if name in HEADS else wrist)(name, shape, there)
            wrong += found
            line += f"; its camera shakes at {shakes:.0f} a second by itself, with a print a fifth softer than reckoned at {soft:.0f}"
            if (adds := 1 / (1 - (ARM_SHAKES / soft) ** 2) - 1) > CAMERA_ADDS or soft < 2 * ARM_SHAKES:
                wrong.append(f"it is too soft: it adds {100 * adds:.0f} % to the arm's own shaking, {100 * CAMERA_ADDS:.0f} % at most")
        else:
            high = float(name.split()[-1])
            for s, _ in there.values():
                if ", standoff" in s["name"] and s["name"].startswith(cf.UNDER[name]) and abs(np.linalg.norm(s["ends"][1] - s["ends"][0]) - high) > 0.01:
                    wrong.append(f"{s['name']} is not {high:.0f} high")
        print(line + "".join(f"\nFAIL  {w}" for w in wrong))
        bad += len(wrong)
    print("Verdict:", "FAIL" if bad else "pass, boards and cameras sit where they should, and stiffly enough")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
