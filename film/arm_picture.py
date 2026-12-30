"""The README's first picture: the arm as drawn, with its printed skin and nothing on its flange, from both sides. Fusion draws it from the same solids as the films.

    python arm/noted.py film/arm_picture.py scene        the arm as blocks for Fusion, and how it stands, in out/software/film/arm. Two minutes
    in Fusion, by film_fusion.py: use("out/software/film/arm"), new, bring for each block, dress, shots, close
    python arm/noted.py film/arm_picture.py              puts the two together, docs/pictures/arm.png

What arm/ready.toml does not call ready is left out, as in the films.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("film", "sim/apps", "sim", "arm", "CAD")]

OUT = REPO / "out" / "software" / "film" / "arm"
POSE = [0, -105, -70, 0, -5, 0]         # the arm's whole shape, the tool's face and the boards behind the base can be seen
SIDES = {"tool": ((48.0, -56.0, 300.0), 132, -18), "computer": ((25.0, -82.0, 285.0), -46, -18)}          # what the eye looks at, mm, and the way it looks: the simulator's azimuth and elevation
FAR, ANGLE = 2000.0, 30.0               # mm from there, and the angle from the picture's top to its bottom
SIZE, GAP = (600, 800), 10


def scene():
    import mujoco
    import scene as films
    import tool_change
    order, blocks = ["world", *(f"link{k}" for k in range(1, 7))], films.Blocks()
    films.laid(blocks, order, films.arm(blocks, order))
    films.joints(blocks, order)
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for body, groups in blocks.of.items():
        files[body] = body.replace(", ", "-").replace(" ", "-") + ".step"
        films.write(OUT / files[body], body, films.nearly(groups))
    m, d = tool_change.scene()
    tool_change.place(m, d, POSE, 0, -tool_change.dims.MOUNT_TURN)
    mujoco.mj_comPos(m, d)
    places = {b: np.column_stack([films.square(d.xmat[m.body(b).id].reshape(3, 3)), d.xpos[m.body(b).id] * 1000]).tolist() for b in files if b != "world"}
    eyes = {side: [(np.array(at) - FAR * films.ahead(*way)).tolist(), list(at), [0.0, 0.0, 1.0]] for side, (at, *way) in SIDES.items()}
    views = {side: {"folder": side, "angle": float(np.radians(ANGLE)), "size": [2 * SIZE[0], 2 * SIZE[1]]} for side in SIDES}
    (OUT / "scene.json").write_text(json.dumps({"blocks": files, "kernel": None, "views": views, "frames": [{"places": places, "eyes": eyes}]}), encoding="utf-8")


def picture():
    both = Image.new("RGB", (2 * SIZE[0] + GAP, SIZE[1]), "white")
    for k, side in enumerate(SIDES):
        one = Image.open(OUT / "pictures" / side / "0000.png").convert("RGB").resize(SIZE, Image.LANCZOS)
        both.paste(one.point(lambda v: 255 if v > 247 else v), ((SIZE[0] + GAP) * k, 0))           # the ground's faint shine goes, so that the picture has no edge on a white page
    both.save(REPO / "docs" / "pictures" / "arm.png")


if __name__ == "__main__":
    scene() if sys.argv[1:] == ["scene"] else picture()
