"""What the arm's own cameras see in a simulated job: a picture from each camera at each step kept, and the joint angles beside them.

    python sim/cameras.py <path.npz> <out folder> [every] [fitted,fitted]

<path.npz> is a job's path as planned: "q" holds one row of six joint angles in radians per step and "dt" the seconds from each
step to the next, as sim/apps/benchy.py saves it. It is the plan, not a simulated motion: the arm stands exactly where it was told.
`every` keeps each n-th step (default 400). `fitted` is what is on the arm, of arm/bought.toml's options (default: hotend).

The cameras are those of arm/bought.toml: where each stands, what it looks at, its lens. What they see is the simulator's own model,
which has the drawn parts as they are in the CAD.

Writes <out folder>/<step>, <camera>.png for every camera and step kept, and <out folder>/angles.csv: the step, the seconds since
the job began, then the six angles in degrees.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("CAD/bought", "CAD", "arm", "sim", "sim/apps")]

import bought  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402

NOT_SHOWN = ("filament path, spool",)        # its place is not settled: it would stand in the picture


def build(fitted):
    """The simulator's model with, for the hotend, its plate. Returns model, data."""
    xml = arm_model.build_xml(world=printer.world_xml() if "hotend" in fitted else "", fitted=fitted)
    wide, high = (max(c["pixels"][i] for c in bought.cameras(fitted)) for i in (0, 1))
    m = mujoco.MjModel.from_xml_string(xml.replace('offwidth="1600" offheight="1000"', f'offwidth="{wide}" offheight="{high}"'))
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(NOT_SHOWN):
            m.geom_rgba[g, 3] = 0.0
    return m, mujoco.MjData(m)


def job(path, out, every=400, fitted=("hotend",)):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    saved, fitted = np.load(path), set(fitted)
    m, d = build(fitted)
    cams = bought.cameras(fitted)
    draws = {size: mujoco.Renderer(m, height=size[1], width=size[0]) for size in {tuple(c["pixels"]) for c in cams}}       # each camera in its own size, or its picture is as wide as another's lens
    since = np.concatenate([[0.0], np.cumsum(saved["dt"])]) if "dt" in saved else np.full(len(saved["q"]), np.nan)
    lines = ["step,seconds,J1,J2,J3,J4,J5,J6"]
    for i in range(0, len(saved["q"]), every):
        d.qpos[:6] = saved["q"][i]
        mujoco.mj_forward(m, d)
        for c in cams:
            r = draws[tuple(c["pixels"])]
            r.update_scene(d, camera=c["name"])
            Image.fromarray(r.render()).save(out / f"{i:06d}, {c['name']}.png")
        lines.append(f"{i},{since[i]:.3f}," + ",".join(f"{a:.4f}" for a in np.degrees(saved["q"][i])))
    for r in draws.values():
        r.close()
    (out / "angles.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines) - 1} steps, {len(cams)} cameras: {', '.join(c['name'] for c in cams)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    job(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 400,
        tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("hotend",))
