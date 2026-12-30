"""How far does each joint turn in each job? For the wires, which twist with it.

Run:  python sim/turns.py                 plans and runs every job anew and prints the table; three minutes. The angles go to out/software/turns/<job>/path.npz
      python sim/turns.py <folder> ...    the table of paths that are already there, one line for each folder with a path.npz

For each joint and job: its smallest angle, its largest, and how many degrees it turns in all, to and fro added up. 0 is where the zero pin holds the joint.
How long wires last in such a job: python docs/developments_plans/ADR-004-slip_rings/jobs.py <folder> ...

The jobs are those of sim/apps and toolpath/. The powder jobs are what the simulated joints did, the others what was planned for them. The Benchy stands in the middle of the
plate and takes hours; the three test paths of sim/apps/printer.py go over the whole plate, once.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")]
OUT, STL = REPO / "out/software/turns", REPO / "out/benchy/3DBenchy.stl"
JOINTS = [f"J{k}" for k in range(1, 7)]
MAKES = [["sim/apps/tool_change.py", "take hotend", "put back hotend", "take touch probe", "put back touch probe", "level", f"--out={OUT}"],
         ["sim/apps/shell_tray.py", "find", f"--out={OUT}"], ["sim/apps/trickler.py", "ten", f"--out={OUT}"], ["sim/apps/trickler.py", "hopper", f"--out={OUT}"]]
PRINTS = [["toolpath/generate.py", str(STL), f"--out={OUT / '3DBenchy'}"], ["sim/apps/tool_change.py", f"--print={OUT / '3DBenchy'}", f"--out={OUT}"]]
JOBS = {"print, a 3DBenchy": ["3DBenchy"], "print, first layer, whole plate": 0, "print, top layer, whole plate": 1, "print, a dome": 2, "to the print": ["to the print"], "from the print": ["from the print"],
        "take the hotend": ["take hotend"], "put back the hotend": ["put back hotend"], "take the touch probe": ["take touch probe"], "put back the touch probe": ["put back touch probe"],
        "level the bed": ["level"], "find the shells' block": ["find the block"], "take the gripper": ["take gripper"], "put back the gripper": ["put back gripper"],
        "powder into ten shells": [f"charge shell {k}" for k in range(1, 11)], "powder into the hopper": ["overcharge"]}


def path(folder):
    with np.load(folder / "path.npz", allow_pickle=True) as z:
        return np.column_stack([z[f"{j}_deg"].astype(float) for j in JOINTS]), float(z["t_s"][-1] - z["t_s"][0])


def makes(what):
    ran = subprocess.run([sys.executable, *what], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if ran.returncode:
        raise SystemExit(f"{' '.join(what[:2])} did not pass, so there is no table:\n{(ran.stdout + ran.stderr)[-1500:]}")


def over_the_plate():
    """The three test paths of the printing job, degrees, each with its seconds at an even speed."""
    import kinematics
    import printer
    from engine import answer
    arm, each = kinematics.load().with_tool(printer.tool_pose()), printer.SPACING
    points = (printer.layer_points(printer.PLATE["top_z"] + printer.GAP, each), printer.layer_points(printer.PLATE["top_z"] + printer.PRINT["height"], each), printer.dome_points(each))
    return [(np.unwrap(np.array([answer(pose, printer.HOLDS, arm) for pose in poses]), period=360, axis=0), len(poses) * each / printer.PRINT["speed"]) for poses in points]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    folders = [Path(a) for a in sys.argv[1:]]
    missing = [str(f) for f in folders if not (f / "path.npz").exists()]
    if missing:
        print(f"no path.npz in: {', '.join(missing)}\n\n{__doc__}")
        return 2
    rows = {f.name: [path(f)] for f in folders}
    if not folders:
        shutil.rmtree(OUT, ignore_errors=True)          # so that nothing old is taken for new
        for what in MAKES + (PRINTS if STL.exists() else []):
            makes(what)
        plate = over_the_plate()
        rows = {job: [plate[its]] if isinstance(its, int) else [path(OUT / f) for f in its] for job, its in JOBS.items() if isinstance(its, int) or (OUT / its[0] / "path.npz").exists()}
        if not STL.exists():
            print(f"Left out: the Benchy and the ways to and from it, as there is no {STL.relative_to(REPO)}. It is the well-known test part, to be fetched by hand.\n")
    for j, joint in enumerate(JOINTS):
        print(f"{joint}{'smallest':>41}{'largest':>10}{'turned in all':>16}{'in':>12}")
        for job, runs in rows.items():
            low, high = min(q[:, j].min() for q, _ in runs), max(q[:, j].max() for q, _ in runs)
            print(f"  {job:32}{low:8.1f}°{high:9.1f}°{sum(np.abs(np.diff(q[:, j])).sum() for q, _ in runs):15,.0f}°{sum(s for _, s in runs) / 60:9.1f} min")
        print(f"  {'all of them':32}{min(q[:, j].min() for r in rows.values() for q, _ in r):8.1f}°{max(q[:, j].max() for r in rows.values() for q, _ in r):9.1f}°\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
