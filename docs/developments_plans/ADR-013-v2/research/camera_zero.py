"""How far off may all six zeros be for the wrist camera to find them by itself, from four dots on the touch probe's holder, and how near does the arm then come down to the probe?

Run:  python docs/developments_plans/ADR-013-v2/research/camera_zero.py        about a minute

By sum, not on a picture. The arm looks four times: at 200 mm over the holder and, once that has put it right, at 100 mm, each time straight and with J6 turned by -90 degrees. Its joints really stand
where it believes, plus an error. A dot is told to half a pixel, and the camera sits up to 2 degrees and 2 mm beside its drawing. Joints and camera are fitted to the dots.
Not in it: the lens's own errors, how sharp it sees so near, and finding a dot in a real picture.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

REPO = Path(__file__).resolve().parents[4]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import bought  # noqa: E402
import tool_change as t  # noqa: E402

DOTS = [(-42.0, -26.0), (72.0, -26.0), (-24.0, -80.0), (-66.0, -44.0)]       # mm, on the holder's plate, from the probe's axis: where the arm's looks see them best
HIGH, LOW, TURNED = 200, 100, -90                                           # mm over the waiting probe, and degrees of J6
PIXEL, EDGE = 0.5, 15                                                       # how exactly a dot is told, and how far from the picture's edge it has to be
BRACKET = np.array([np.radians(2)] * 3 + [2.0] * 3)                         # how far the camera may sit beside its drawing
NEEDED = 5                                                                  # dots seen, all looks together. With fewer the arm stops
PROBE = 2                                                                   # in t.TOOLS
CASES = {"links that slipped on their joints": [0.64, 0.64, 0.73, 0.88, 0.88, 0.88], "all zeros wrong by up to 5 degrees": [5.0] * 6,
         "by up to 10, and 12 at J2 and J3, the most that nothing else notices": [10.0, 12.0, 12.0, 10.0, 10.0, 10.0]}

camera = next(c for c in bought.cameras(t.arm_model.bought.AS_DRAWN) if c["name"] == "wrist")
WIDE, TALL = camera["pixels"]
LENS = TALL / 2 / np.tan(np.radians(camera["fovy"]) / 2)
HOLDER, TOP = t.holder_at("touch probe"), t.dims.HOLDER_FACE - t.dims.TOOL_PLATE + t.dims.HOLDER_WALL
PLACES = (np.array([[*dot, TOP, 1] for dot in DOTS]) @ HOLDER.T)[:, :3]
DRAWN = np.linalg.inv(t.ARM.fk(np.zeros(6)))


def over(height):
    pose = t.waiting(PROBE)
    pose[2, 3] += height
    return np.degrees(t.solve(pose))


LOOKS = {(height, turn): over(height) + np.array([0, 0, 0, 0, 0, turn]) for height in (HIGH, LOW) for turn in (0, TURNED)}
DOWN = over(0)


def seen(look, wrong, bracket, chance=None):
    """Where the dots come to lie in the picture, and which of them it holds."""
    pose = t.ARM.fk(np.radians(LOOKS[look] + wrong)) @ DRAWN
    eye, at = pose[:3, :3] @ np.column_stack([camera["right"], -np.asarray(camera["up"]), camera["look"]]), pose[:3, :3] @ camera["at"] + pose[:3, 3]
    a = bracket[:3]
    points = (PLACES - at) @ eye @ (np.eye(3) + np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])).T + bracket[3:]
    x, y = WIDE / 2 + LENS * points[:, 0] / points[:, 2], TALL / 2 + LENS * points[:, 1] / points[:, 2]
    dots = np.column_stack([x, y]) + (chance.normal(size=(len(DOTS), 2)) * PIXEL if chance else 0)
    return dots, (points[:, 2] > 20) & (dots > EDGE).all(1) & (dots[:, 0] < WIDE - EDGE) & (dots[:, 1] < TALL - EDGE)


def found(looks, wrong, bracket, chance):
    """The six errors in degrees, or None when too few dots are seen."""
    pictures = [(look, *seen(look, wrong, bracket, chance)) for look in looks]
    if sum(int(there.sum()) for _, _, there in pictures) < NEEDED:
        return None
    wide = np.concatenate([[10.0] * 6, BRACKET])
    misses = lambda x: np.concatenate([((seen(look, x[:6] * wide[:6], x[6:] * wide[6:])[0] - dots)[there] / PIXEL).ravel() for look, dots, there in pictures] + [x])
    return least_squares(misses, np.zeros(12), max_nfev=60).x[:6] * wide[:6]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    chance, lands = np.random.default_rng(5), lambda wrong: t.ARM.fk(np.radians(DOWN + wrong))[:2, 3]
    for name, most in CASES.items():
        stops, off, left = 0, [], []
        for _ in range(150):
            wrong, bracket = chance.uniform(-1, 1, 6) * most, np.concatenate([np.radians(chance.uniform(-2, 2, 3)), chance.uniform(-2, 2, 3)])
            for looks in ([look for look in LOOKS if look[0] == HIGH], list(LOOKS)):        # high up first, and all four together once that has put it right
                its = found(looks, wrong, bracket, chance)
                if its is None:
                    stops += 1
                    break
                wrong = wrong - its
            else:
                off.append(np.linalg.norm(lands(wrong) - lands(np.zeros(6))))
                left.append(np.abs(wrong))
        print(f"{name}: {stops} of 150 see too few dots and stop. The others come down {np.quantile(off, 0.95):.2f} mm beside the probe in 95 of 100, {max(off):.2f} at worst; "
              f"degrees left at J1 to J6: {' '.join(f'{v:.2f}' for v in np.quantile(left, 0.95, axis=0))}")


if __name__ == "__main__":
    main()
