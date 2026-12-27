"""The README's first picture: the arm as drawn, without its skin, from both sides. From the simulator, so that it follows the drawn parts.

    python arm/noted.py film/arm_picture.py        writes docs/pictures/arm.png, half a minute
"""

import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("sim", "arm", "CAD")]

import model as arm_model  # noqa: E402

POSE = [0, -95, -110, 0, -30, 0]        # the tool's face and every board can be seen
EYES = ((132, -20), (-46, -20))
SIZE, GAP = (825, 765), 10


def main() -> int:
    m, _ = arm_model.load_model(fitted=("boards",), skin="off")
    m.vis.global_.offwidth, m.vis.global_.offheight = 2 * SIZE[0], 2 * SIZE[1]
    d = mujoco.MjData(m)
    d.qpos[:6] = np.radians(POSE)
    mujoco.mj_forward(m, d)
    draw, both = mujoco.Renderer(m, height=2 * SIZE[1], width=2 * SIZE[0]), Image.new("RGB", (2 * SIZE[0] + GAP, SIZE[1]), "white")
    for k, (azimuth, elevation) in enumerate(EYES):
        eye = mujoco.MjvCamera()
        eye.azimuth, eye.elevation, eye.distance, eye.lookat[:] = azimuth, elevation, 1.15, (0.06, 0, 0.245)
        draw.update_scene(d, eye)
        both.paste(Image.fromarray(draw.render()).resize(SIZE, Image.LANCZOS), ((SIZE[0] + GAP) * k, 0))
    both.save(REPO / "docs" / "pictures" / "arm.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
