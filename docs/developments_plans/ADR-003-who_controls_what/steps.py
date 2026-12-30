"""How far the nozzle leaves its path when some joints get their targets a little later than the others: when more than one board speaks to the joints. For ADR-003.

Run:  python docs/developments_plans/ADR-003-who_controls_what/steps.py        some seconds

The path is the hardest print of the simulator: rings with the nozzle leaning as far as printing asks, where the wrist turns fast while the nozzle hardly moves.
Geometry only: every joint is taken to be exactly where its target was a moment ago.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "arm"), str(REPO / "sim" / "apps")]

import kinematics  # noqa: E402
import printer  # noqa: E402
from engine import answer  # noqa: E402


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm = kinematics.load().with_tool(printer.tool_pose())
    paths = []
    each = printer.SPACING / printer.PRINT["speed"]         # s from point to point
    for name, poses in printer.lean_rings(printer.SPACING):
        q = [answer(p, printer.HOLDS, arm) for p in poses]
        if all(x is not None for x in q):
            paths.append(np.unwrap(np.radians(q), axis=0))
    t = [np.arange(len(q)) * each for q in paths]
    speed = max(np.degrees(np.abs(np.diff(q, axis=0)).max(axis=0) / each).max() for q in paths)
    print(f"{len(paths)} rings at {printer.PRINT['speed']:.0f} mm/s, the fastest joint at {speed:.0f} degrees a second. The nozzle beside its path, at most:")
    for who, late in (("J4 to J6 late (the forearm board speaks to them)", [0, 0, 0, 1, 1, 1]), ("every joint by another share of it (a board at each joint)", [0, .2, .4, .6, .8, 1])):
        for ms in (0.14, 0.5, 2.0):
            worst = 0.0
            for q, at in zip(paths, t):
                shifted = np.column_stack([np.interp(at - ms / 1000 * k, at, q[:, j]) for j, k in enumerate(late)])
                for k in range(5, len(q), 4):
                    away = arm.fk(shifted[k])[:3, 3] - arm.fk(q[k])[:3, 3]
                    along = arm.fk(q[k])[:3, 3] - arm.fk(q[k - 1])[:3, 3]
                    along = along / (np.linalg.norm(along) + 1e-12)
                    worst = max(worst, np.linalg.norm(away - along * (away @ along)))
            print(f"  {who}, {ms:.2f} ms: {worst:.3f} mm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
