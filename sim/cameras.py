"""What the arm's own cameras see in a simulated job: a picture from each camera at each step kept, and the joint angles beside them.

    python sim/cameras.py <path.npz> <out folder> [every] [fitted,fitted] [scene folder]

<path.npz> is a job's path as planned: "q" holds one row of six joint angles in radians per step and "dt" the seconds from each
step to the next, as sim/apps/benchy.py saves it. It is the plan, not a simulated motion: the arm stands exactly where it was told.
`every` keeps each n-th step (default 400). `fitted` is what is on the arm, of arm/bought.toml's options (default: hotend).
With a scene folder of sim/apps/film/scene.py, a print grows on the plate as the path's "rows" say.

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
sys.path[:0] = [str(REPO / p) for p in ("CAD/bought", "CAD", "arm", "sim", "sim/apps", "sim/apps/film")]

import bought  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402
import scene as film_scene  # noqa: E402

PRINT = 4                                                   # MuJoCo's group for the print's bands
NOT_SHOWN = ("fixed camera", "filament path, spool")        # boxes for things on the bench whose place is not settled: they would stand in the picture


def build(fitted, scene=None):
    """The simulator's model with, for the hotend, its plate, and with a scene folder the print's bands. Returns model, data, how many bands."""
    world, assets = printer.world_xml() if "hotend" in fitted else "", ""
    bands = sorted(Path(scene).glob("band*.stl")) if scene else []
    for f in bands:
        assets += f'<mesh name="{f.stem}" file="{f}" scale="0.001 0.001 0.001"/>\n'
        world += f'<geom name="{f.stem}" type="mesh" mesh="{f.stem}" rgba="0.95 0.45 0.1 1" group="{PRINT}" contype="0" conaffinity="0"/>\n'
    xml = arm_model.build_xml(world=world, extra=f"<asset>\n{assets}</asset>", fitted=fitted)
    wide, high = bought.cameras(fitted)[0]["pixels"]
    m = mujoco.MjModel.from_xml_string(xml.replace('offwidth="1600" offheight="1000"', f'offwidth="{wide}" offheight="{high}"'))
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(NOT_SHOWN):
            m.geom_rgba[g, 3] = 0.0
    return m, mujoco.MjData(m), len(bands)


def what_is_seen():
    opt = mujoco.MjvOption()
    opt.geomgroup[PRINT] = 1
    return opt


def job(path, out, every=400, fitted=("hotend",), scene=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    saved, fitted = np.load(path), set(fitted)
    m, d, bands = build(fitted, scene)
    cams = bought.cameras(fitted)
    wide, high = cams[0]["pixels"]
    r, opt = mujoco.Renderer(m, height=high, width=wide), what_is_seen()
    ids = [m.geom(f"band{b:03d}").id for b in range(bands)]
    since = np.concatenate([[0.0], np.cumsum(saved["dt"])]) if "dt" in saved else np.full(len(saved["q"]), np.nan)
    lines = ["step,seconds,J1,J2,J3,J4,J5,J6"]
    for i in range(0, len(saved["q"]), every):
        if bands:
            layer = int(saved["rows"][i, 5])
            for b, g in enumerate(ids):
                m.geom_rgba[g, 3] = 1.0 if b < int((layer + 1) * 0.2 // film_scene.BAND) else 0.0
        d.qpos[:6] = saved["q"][i]
        mujoco.mj_forward(m, d)
        for c in cams:
            r.update_scene(d, camera=c["name"], scene_option=opt)
            Image.fromarray(r.render()).save(out / f"{i:06d}, {c['name']}.png")
        lines.append(f"{i},{since[i]:.3f}," + ",".join(f"{a:.4f}" for a in np.degrees(saved["q"][i])))
    r.close()
    (out / "angles.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines) - 1} steps, {len(cams)} cameras: {', '.join(c['name'] for c in cams)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    job(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 400,
        tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("hotend",), sys.argv[5] if len(sys.argv) > 5 else None)
