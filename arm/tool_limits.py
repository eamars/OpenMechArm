"""How heavy may a tool be, for how far out its weight sits?

For a tool whose centre of mass is a given distance beyond the tool face, this finds the heaviest
tool that keeps every joint inside its ratings in the worst pose (arm stretched out level), using
the same sums as arm/sizing.py: holding torque against rated torque, torque with acceleration
against peak torque, and the tilting moment against the output bearing's.

Run:  python arm/tool_limits.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import sizing  # noqa: E402

DISTANCES = [50, 100, 150, 200, 250, 300, 400]   # tool's centre of mass beyond the tool face, mm


def worst(rows):
    """(largest use of any rating as a fraction, what it is)."""
    best = (0.0, "")
    for r in rows:
        for used, limit, what in ((r["drive"], r["rated"], "holding torque"),
                                  (r["with_accel"], r["peak"], "peak torque"),
                                  (r["tilt"], r["tilt_allowed"], "bearing moment")):
            if used / limit > best[0]:
                best = (used / limit, f"{r['name']} {what}")
    return best


def heaviest(distance):
    arm, joints, masses = sizing.load(HERE / "arm.toml", HERE / "joints.toml")
    face, out = arm["tool_face"]["centre"], arm["tool_face"]["out"]
    centre = [face[i] + out[i] * distance for i in range(3)]

    def use(mass):
        return worst(sizing.check(joints, masses[:-1] + [("tool", mass, centre, len(joints) - 1)]))

    lo, hi = 0.0, 50.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if use(mid)[0] <= 1.0 else (lo, mid)
    return lo, use(lo)[1]


def main() -> int:
    print("Heaviest tool that keeps every joint inside its ratings, arm stretched out level:")
    print("  centre of mass beyond the tool face   heaviest tool   what limits it")
    for d in DISTANCES:
        mass, what = heaviest(d)
        print(f"  {d:5d} mm                              {mass:5.2f} kg        {what}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
