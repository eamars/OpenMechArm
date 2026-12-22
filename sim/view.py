"""See the arm move, in MuJoCo's viewer.

    python sim/view.py            drive it yourself: in the viewer's right-hand panel, "Control"
                                  has one slider per joint (J1..J6 target)
    python sim/view.py --trace    watch it trace the edge of the 250 mm work area with the tool
                                  pointing down, at 100 mm and at 300 mm above the bench

Close the window to stop.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import mujoco
import mujoco.viewer
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import reach  # noqa: E402

CENTRE_X = 290.0     # the work area's centre in front of J1, from sim/reach.py
SPACING = 2.0        # mm between points of the traced path


def work_area_path(arm):
    """Joint angles that take the tool face round the work area's edge at two heights.
    Returns (list of q, largest joint step between neighbouring points in degrees)."""
    half = reach.AREA / 2
    corners = [(CENTRE_X - half, -half), (CENTRE_X + half, -half), (CENTRE_X + half, half),
               (CENTRE_X - half, half), (CENTRE_X - half, -half)]
    points = []
    for z in (reach.HEIGHTS[0], reach.HEIGHTS[-1]):
        for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
            n = int(round(max(abs(x1 - x0), abs(y1 - y0)) / SPACING))
            points += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z) for i in range(n)]
    path, previous, largest = [], None, 0.0
    for x, y, z in points:
        answers = [q for q in arm.ik(reach.down_pose(x, y, z, 0.0)) if arm.working(q)]
        if not answers:
            raise RuntimeError(f"no answer at ({x:.0f}, {y:.0f}, {z:.0f})")
        if previous is None:
            q = min(answers, key=lambda a: float(np.abs(a).max()))
        else:
            q = min(answers, key=lambda a: float(np.abs(a - previous).max()))
            if z == path_z:
                largest = max(largest, float(np.degrees(np.abs(q - previous).max())))
        path.append(q)
        previous, path_z = q, z
    return path, largest


def main() -> int:
    model, data = arm_model.load_model()
    if "--trace" not in sys.argv:
        mujoco.viewer.launch(model, data)
        return 0

    arm = kinematics.load()
    path, largest = work_area_path(arm)
    print(f"{len(path)} points, {SPACING:.0f} mm apart; largest joint step between neighbours: {largest:.2f} deg")
    with mujoco.viewer.launch_passive(model, data) as viewer:
        i = 0
        while viewer.is_running():
            data.qpos[:] = path[i % len(path)]
            mujoco.mj_forward(model, data)
            viewer.sync()
            time.sleep(0.01)
            i += 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
