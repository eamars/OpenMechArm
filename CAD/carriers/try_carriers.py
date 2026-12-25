"""Checks the printed carriers and spacers (carriers_fusion.py) as they are drawn.

Run:  python CAD/carriers/try_carriers.py          (half a minute)

1. Outlines: the boxes that arm/bought.toml has for them, against which everything else is checked, cover the drawn parts.
2. Screws: their holes lie on the metal's threads (CAD/mounts.py; the hotend's plate is not drawn yet) and under the holes of the real board, and the board
   lies on them alone.
3. Shaking: how fast a board with its plugs shakes on its carrier by itself, and for the hotend's, what its motion sensor reads too much. A motion sensor sits on it, which is to see shaking up to 50 a second
   (docs/developments_plans/ADR-001-hardware_stack): the slower the carrier, the more it adds to that.

Stiffness of the print and what hangs on a board are assumed, see below. The board counts as stiff, the metal too.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE), str(HERE.parent / "trials")]
import numpy as np  # noqa: E402
import outside  # noqa: E402  (first: it stands in for Fusion)
import carriers_fusion as cf  # noqa: E402
import fea  # noqa: E402
import mounts  # noqa: E402
import solids  # noqa: E402

ABS_E = 1800.0          # MPa, printed ABS (assumed; the moulded one has 2200)
HANGS = 0.030           # kg: a T board, its plugs and lugs (arm/bought.toml); their wires hang elsewhere
HOTEND = dict(kg=0.036, size=(46.0, 44.0, 14.0), middle=(0.0, 0.0, 3.0), sensor=(13.6, 18.0, 0.0))    # the hotend's board, plugs and wires' ends (assumed), as a plate; its motion sensor, on the board
SEEN, ADDS = 50.0, 0.05         # a second, and the share of such a shaking that the carrier may add (ADR-001, "How it is held"). It means 230 a second or more by itself
OVER = 0.1              # mm a drawn part may stand out of its boxes
SCREWS = {"T board carrier shoulder": ("shoulder bracket", ("wire clamp, shoulder bracket's foot", "T board carrier, shoulder, foot"), "T board, shoulder"),
          "T board carrier elbow": ("upper arm", ("T board carrier, elbow, side 1", "T board carrier, elbow, side 2"), "T board, elbow")}


SCREWS_IN = {part: things for part, things, _ in SCREWS.values()}
ON_FAN = "hotend board holder"


def rod(at, way, start, end, d):
    at, way = np.array(at, float), np.array(way, float)
    return solids.cylinder(at + start * way, at + end * way, d)


def on_arm(shape, s):
    """From the frame it is drawn in to where it is on the arm."""
    _, at, axes = s["board"]
    return solids.placed(shape, np.column_stack([axes, at]))


def outline(name, shape, there):
    """What stands out of its boxes, mm³."""
    boxes = [s for s, _ in there.values() if s.get("printed") == name]
    shape = on_arm(shape, boxes[0])
    for s in boxes:
        shape = solids.cut(shape, solids.block(s["at"], s["axes"], s["size"] + 2 * OVER) if s["kind"] == "box" else solids.cylinder(*s["ends"], s["d"] + 2 * OVER))
    left = solids.volume(shape)
    return [f"{left:.1f} mm³ of it stand out of its boxes in arm/bought.toml"] if left > 0.05 else []


def screws(shape, part, things, board):
    """Its holes against the threads they lead to, and the board on it."""
    wrong = []
    for m in mounts.of(part):
        if set(m[1]) & set(things):
            for at in m[6]:
                if solids.common(shape, rod(at, m[5], -40.0, 1.0, 3.0)) > 0.01 or solids.common(shape, rod(at, m[5], -4.0, 0.0, 5.0)) < 20.0:
                    wrong.append(f"no hole at the thread {at} of the {part}")
    return wrong + lies_on(shape, board, cf.HOLES_IN_BOARD)


def lies_on(shape, board, holes):
    """The board's holes over those for its screws, and the board on the rings round them alone."""
    wrong, lies = [], solids.own_board(board)
    name, at, axes = board["board"]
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


def shaking(name, part, things, board):
    """Sag of the board under its own weight in the worst direction, mm. Held where each screw presses it on the metal: a cone from under its head, 10 wide."""
    x, tets = fea.mesh([f"carriers/{name.replace(' ', '-')}.step"], 3.0, finest=3)
    _, at, axes = board["board"]
    held = np.concatenate([fea.on_face(x, np.array(p, float), np.array(m[5], float), 0, 10.0, tol=0.05) for m in mounts.of(part) if set(m[1]) & set(things) for p in m[6]])
    held = held[solid_metal(part, x[held])]
    moved = np.concatenate([fea.on_face(x, at + axes @ [u, v, 0.0], axes[:, 2], cf.TAP, cf.BOSS, tol=0.15) for u, v in cf.HOLES_IN_BOARD])
    if len(held) < 20 or len(moved) < 20:
        raise RuntimeError(f"{name}: faces not found ({len(held)} and {len(moved)} nodes)")
    give = fea.solve(x, tets, held, moved, at + axes @ [0.0, 0.0, 4.0])[0][:3, :3] * fea.E / ABS_E         # its weight pulls at its middle, 4 in front of its back
    return float(np.linalg.eigvalsh((give + give.T) / 2).max()) * HANGS * 9.81


def on_the_fan(shape, holder, board):
    """The hotend's: how fast the slowest way is in which its board shakes, a second, and how much too much its motion sensor reads at SEEN a second, in the worst
    direction. The fan and what it is screwed to count as stiff; the holder is held where its two screws press it on the fan, 7 wide: the fan has
    only a small lug there."""
    x, tets = fea.mesh([f"carriers/{ON_FAN.replace(' ', '-')}.step"], 2.0, finest=3)
    out = np.array([0.0, 1.0, 0.0])
    held = np.concatenate([fea.on_face(x, np.array([u, cf.FAN, w]), out, 0, 7.0, tol=0.05) for u, w in cf.FAN_SCREWS])
    moved = np.concatenate([fea.on_face(x, np.array([u, cf.HOTEND_BACK, w]), out, cf.TAP, cf.LEG, tol=0.1) for u, w in cf.HOTEND_HOLES])
    if len(held) < 20 or len(moved) < 20:
        raise RuntimeError(f"{ON_FAN}: faces not found ({len(held)} and {len(moved)} nodes)")
    (_, o, r), (_, o1, r1) = holder["board"], board["board"]
    here = lambda p: r.T @ (o1 + r1 @ np.array(p, float) - o)           # from the board's frame to the holder's
    middle, sensor = here(HOTEND["middle"]), here(HOTEND["sensor"])
    give = fea.solve(x, tets, held, moved, middle)[0] * fea.E / ABS_E
    tons, (a, b, c) = HOTEND["kg"] * 1e-3, np.array(HOTEND["size"]) ** 2
    turn = r.T @ r1 @ np.diag([b + c, a + c, a + b]) @ r1.T @ r * tons / 12
    mass = np.block([[np.eye(3) * tons, np.zeros((3, 3))], [np.zeros((3, 3)), turn]])

    def shakes(soft):
        stiff, w = np.linalg.inv((give + give.T) / 2 * soft), 2 * math.pi * SEEN
        own = np.sqrt(np.linalg.eigvals(np.linalg.solve(mass, stiff)).real.min()) / (2 * math.pi)
        moves = np.linalg.solve(stiff - w ** 2 * mass, w ** 2 * mass[:, :3])            # against its foot, which moves by 1 in x, y or z
        reads = [np.linalg.norm(np.eye(3)[k] + moves[:3, k] + np.cross(moves[3:, k], sensor - middle)) for k in range(3)]
        return own, max(reads) - 1
    return shakes(1.0), shakes(1.25)


def by_itself(sag):
    """How often a second a board shakes by itself that sags so many mm, and the share that adds to a shaking of SEEN a second."""
    shakes = math.sqrt(9810.0 / sag) / (2 * math.pi)
    return shakes, 1 / (1 - (SEEN / shakes) ** 2) - 1


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    there, bad = {s["name"]: (s, p) for s, p in solids.bought({"boards", "hotend"})}, 0
    for name in cf.PARTS:
        shape = solids.step(HERE / f"{name.replace(' ', '-')}.step")
        wrong = [] if len(solids.pieces(shape)) == 1 else [f"it is in {len(solids.pieces(shape))} pieces"]
        line = f"{name}: {solids.volume(shape) * 1.05e-3 * 0.8:.1f} g"
        if name in SCREWS:
            part, things, board = SCREWS[name]
            board = there[board][0]
            wrong += outline(name, shape, there) + screws(shape, part, things, board)
            sag = shaking(name, part, things, board)
            shakes, adds = by_itself(sag)
            line += f"; its board sags {1000 * sag:.1f} µm and shakes at {shakes:.0f} a second by itself, which adds {100 * adds:.1f} % to a shaking of {SEEN:.0f} a second. " \
                    "With a print a fifth softer than reckoned: {:.0f} a second and {:.1f} %".format(*(k * v for k, v in zip((1, 100), by_itself(sag / 0.8))))
            if adds > ADDS:
                wrong.append(f"it is too soft: {100 * ADDS:.0f} % at most")
        elif name == ON_FAN:
            holder, board = there["hotend, power board, holder"][0], there["hotend, power board"][0]
            (_, o, r), (_, o1, r1) = holder["board"], board["board"]
            holes = [(r1.T @ (o + r @ np.array([x, cf.HOTEND_BACK, z]) - o1))[:2] for x, z in cf.HOTEND_HOLES]
            wrong += outline(name, shape, there) + lies_on(on_arm(shape, holder), board, holes)
            (shakes, adds), (soft, soft_adds) = on_the_fan(shape, holder, board)
            line += f"; its board shakes at {shakes:.0f} a second by itself, and its motion sensor reads {100 * adds:.1f} % too much at {SEEN:.0f} a second. " \
                    f"With a print a fifth softer than reckoned: {soft:.0f} a second and {100 * soft_adds:.1f} %"
            if soft_adds > ADDS:
                wrong.append(f"it is too soft: {100 * ADDS:.0f} % at most")
        else:
            high = float(name.split()[-1])
            for s, _ in there.values():
                if ", standoff" in s["name"] and s["name"].startswith(cf.UNDER[name]) and abs(np.linalg.norm(s["ends"][1] - s["ends"][0]) - high) > 0.01:
                    wrong.append(f"{s['name']} is not {high:.0f} high")
        print(line + "".join(f"\nFAIL  {w}" for w in wrong))
        bad += len(wrong)
    print("Verdict:", "FAIL" if bad else "pass, the boards sit where they should, and stiffly enough")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
