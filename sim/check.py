"""Check the kinematics against the MuJoCo model. Both are built from arm/arm.toml, by different
code, so agreement means neither misread it.

  1. The tool-face pose from arm/kinematics.py equals MuJoCo's, for random joint angles.
  2. In the zero pose nothing in the model touches anything else.

Run:  python sim/check.py          (add a file name to also save a picture of the zero pose)
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import kinematics  # noqa: E402
import model as arm_model  # noqa: E402


def tool_pose(model, data):
    """MuJoCo's tool-face pose, in mm."""
    site = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    pose = np.eye(4)
    pose[:3, :3] = data.site_xmat[site].reshape(3, 3)
    pose[:3, 3] = data.site_xpos[site] * 1000.0
    return pose


def touching(model, data):
    """Pairs of shapes that overlap in the pose now set in `data`."""
    pairs = []
    for c in data.contact[: data.ncon]:
        if c.dist < 0.0:
            pairs.append((arm_model.thing(model.geom(c.geom1).name), arm_model.thing(model.geom(c.geom2).name), c.dist * 1000.0))
    return pairs


def main() -> int:
    arm = kinematics.load()
    model, data = arm_model.load_model()
    rng = np.random.default_rng(2)

    worst_mm = worst_deg = 0.0
    for _ in range(1000):
        q = rng.uniform(arm.limits[:, 0], arm.limits[:, 1])
        data.qpos[:] = q
        mujoco.mj_forward(model, data)
        mm, deg = kinematics.pose_error(arm.fk(q), tool_pose(model, data))
        worst_mm, worst_deg = max(worst_mm, mm), max(worst_deg, deg)
    same = worst_mm < 1e-6 and worst_deg < 1e-6
    print(f"1. tool-face pose, kinematics.py against MuJoCo, 1000 random poses: "
          f"worst difference {worst_mm:.1e} mm, {worst_deg:.1e} deg: {'pass' if same else 'FAIL'}")

    data.qpos[:] = 0.0
    mujoco.mj_forward(model, data)
    pairs = touching(model, data)
    print(f"2. zero pose, shapes touching: {len(pairs)}: {'pass' if not pairs else 'FAIL'}")
    for a, b, depth in pairs:
        print(f"     {a}  /  {b}  ({depth:.1f} mm)")

    if len(sys.argv) > 1:
        from PIL import Image
        model, data = arm_model.load_model(fitted=("tool plate", "wired camera"))        # what the assembly in Fusion shows
        mujoco.mj_forward(model, data)
        renderer = mujoco.Renderer(model, height=1000, width=1600)
        camera = mujoco.MjvCamera()
        camera.lookat[:] = [0.3, 0.0, 0.15]
        camera.distance, camera.azimuth, camera.elevation = 1.4, 125.0, -25.0
        renderer.update_scene(data, camera)
        Image.fromarray(renderer.render()).save(sys.argv[1])
        print("picture saved:", sys.argv[1])

    ok = same and not pairs
    print("Verdict:", "pass" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
