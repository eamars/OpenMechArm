"""What do the planned jobs ask of the joints that could turn without limit? Counted on paths that were already planned.

Run:  python docs/developments_plans/ADR-004-slip_rings/jobs.py <folder> ...          a few seconds each

Each folder holds a path.npz as toolpath/generate.py, sim/apps/tool_change.py --out=<folder> and the shell job write it. Printed for J1, J4, J5
and J6: how far the joint turns, how much is left to its limit in arm/arm.toml, and how many such jobs its wires last. For a print also: how often
J4 or J6 is turned a whole turn back through the air, which a joint without a limit would not need, and how long that takes.

The wires' life is the rule of arm/wiring.py, which is good to a factor of ten at best: its strain for a full swing, taken in proportion for each
smaller swing of the job, and the swings added up as shares of a life (Miner's rule). Swings of less than one degree each way are left out.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.append(str(REPO / "arm"))
import wiring  # noqa: E402

JOINTS = ("J1", "J4", "J5", "J6")
BACK = 270.0            # degrees in one way through the air: more is a whole turn back
BIG = 50.0              # degrees: the planner's own mark for a change of posture (toolpath/motion_plan.py)


def full_swings():
    """Each joint's full swings as arm/wiring.py prints them, and the strain it finds for one, %."""
    out = {}
    for ok, what, more in wiring.check():
        if what == "turning" and "lasts about" in more:
            swings = float(more.split("lasts about ")[1].split(" full")[0].replace(",", ""))
            low, high = 1e-4, 50.0
            for _ in range(80):
                mid = (low * high) ** 0.5
                low, high = (mid, high) if wiring.swings(mid) > swings else (low, mid)
            out[more[:2]] = (swings, low)
    return out


def swings_of(angles):
    """A job's swings, largest first: (degrees from end to end, how many), counted as fatigue tests count them (rainflow)."""
    step = np.diff(angles)
    turns = angles[np.r_[True, step[1:] * step[:-1] < 0, True]] if len(step) > 1 else angles
    stack, out = [], []
    for v in turns:
        stack.append(v)
        while len(stack) >= 3:
            first, second = abs(stack[-2] - stack[-3]), abs(stack[-1] - stack[-2])
            if second < first:
                break
            if len(stack) == 3:
                out.append((first, 0.5))
                stack.pop(0)
            else:
                out.append((first, 1.0))
                del stack[-3:-1]
    return out + [(abs(b - a), 0.5) for a, b in zip(stack, stack[1:])]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    folders = [Path(a) for a in sys.argv[1:]]
    missing = [str(f) for f in folders if not (f / "path.npz").exists()]
    if not folders or missing:
        print(__doc__ if not folders else f"no path.npz in: {', '.join(missing)}")
        return 1
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    limit = {j["name"]: j["limit"] for j in arm["joint"]}
    life = full_swings()
    for folder in folders:
        z = np.load(folder / "path.npz", allow_pickle=True)
        t = z["t_s"]
        q = {j: z[f"{j}_deg"].astype(float) for j in JOINTS}
        print(f"{folder.name}: {(t[-1] - t[0]) / 60:.1f} min")
        for j in JOINTS:
            low, high = limit[j]
            half = (high - low) / 2
            used = sum(n / wiring.swings(life[j][1] * span / 2 / half) for span, n in swings_of(q[j]) if span >= 2.0)
            lasts = f"{1 / used:,.0f} such jobs" if used > 1e-6 else "more than a million such jobs"
            print(f"  {j}  {q[j].min():7.1f} to {q[j].max():6.1f}°   {min(q[j].min() - low, high - q[j].max()):5.1f}° left to a limit   {np.abs(np.diff(q[j])).sum() / 360:6.1f} turns in all   wires: {lasts}")
        if "kind" in z.files and "travel" in list(z["kind_names"]):
            air = z["kind"] == list(z["kind_names"]).index("travel")
            edges = np.flatnonzero(np.diff(np.r_[0, air.astype(int), 0]))
            ways = [(max(a - 1, 0), b - 1) for a, b in zip(edges[::2], edges[1::2])]
            for j in ("J4", "J6"):
                back = [(a, b) for a, b in ways if abs(q[j][b] - q[j][a]) > BACK]
                print(f"  {j} is turned a whole turn back {len(back)} times, {sum(t[b] - t[a] for a, b in back) / 60:.1f} min")
            other = [(a, b) for a, b in ways if max(abs(q[j][b] - q[j][a]) for j in JOINTS) > BIG and all(abs(q[j][b] - q[j][a]) <= BACK for j in ("J4", "J6"))]
            usual = f"; J4 turns {np.median([abs(q['J4'][b] - q['J4'][a]) for a, b in other]):.0f}° on the middle one" if other else ""
            print(f"  other ways through the air on which a joint turns more than {BIG:.0f}°: {len(other)}, {sum(t[b] - t[a] for a, b in other) / 60:.1f} min{usual}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
