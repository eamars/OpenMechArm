"""Puts the pictures Fusion drew together to a film, and holds them against the simulator's.

    python film/compose.py <film.mp4> [viewport | canvas | render]     the film from <scene>/<that folder>, the grain of the ray tracer taken out
    python film/compose.py check [viewport | canvas | render]          whether every thing stands in Fusion's pictures where the simulator has it

The check draws the simulator's own arm from the same place and lays the outlines of its milled parts, which are the same files there and here, over
Fusion's picture. Of the simulator's poses from half a second before to half a second after, the one of this very moment has to fit best, and it has to
fit best where it lies, not a few pixels beside it. Five pictures of the film.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCENE = REPO / "out" / "software" / "film" / "scene"
GRAIN = "nlmeans=s=3:p=5:r=11,hqdn3d=0:0:3:3"           # each picture for itself, then a little from one to the next
HIGH = {"viewport": 1080, "canvas": 720, "render": 1080}


AROUND = (-12, -6, -3, -2, -1, 0, 1, 2, 3, 6, 12)       # pictures before and after that are tried
SHIFTS = 4                      # pixels to each side that are tried
OFF = 1                         # what the best may be off, in pictures and in pixels


def outlines(m, d, renderer, camera, row, names):
    """The outlines of the milled parts as the simulator sees them: a picture, true where one ends."""
    import mujoco
    import trickler
    trickler.place(m, d, row)
    renderer.update_scene(d, camera)
    ids = renderer.render()
    milled = np.isin(ids[..., 0], names) & (ids[..., 1] == mujoco.mjtObj.mjOBJ_GEOM)
    edge = np.zeros(milled.shape, bool)
    edge[:, 1:] |= milled[:, 1:] != milled[:, :-1]
    edge[1:] |= milled[1:] != milled[:-1]
    edge[[0, -1]] = edge[:, [0, -1]] = False
    return edge


def check(folder):
    import mujoco
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    sys.path[:0] = [str(REPO / "film")]
    import scene
    import trickler
    told = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    rows = np.load(told["motion"])
    columns = {k: rows[k] for k in rows.files if rows[k].ndim and len(rows[k]) == len(rows["t_s"]) and k != "powder_mm"}
    row = lambda k: {n: v[int(np.abs(rows["t_s"] - told["frames"][k]["t"]).argmin())] for n, v in columns.items()}
    there = [k for k in range(len(told["frames"])) if (SCENE / folder / f"{k:04d}.png").exists()]
    picked = [there[i] for i in np.linspace(0, len(there) - 1, 5).round().astype(int)]
    wide, high = Image.open(SCENE / folder / f"{picked[0]:04d}.png").size
    m, d = trickler.scene("off")
    m.vis.global_.fovy, m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.quality.offsamples = scene.VIEW[4], wide, high, 0
    milled = set(scene.meshes.parts())
    names = [g for g in range(m.ngeom) if m.geom(g).name in milled and m.geom_bodyid[g]]           # what stands on the bench would always fit
    camera = mujoco.MjvCamera()
    camera.lookat[:], camera.distance, camera.azimuth, camera.elevation = np.array(scene.VIEW[0]) / 1000, scene.VIEW[1] / 1000, scene.VIEW[2], scene.VIEW[3]
    renderer, bad = mujoco.Renderer(m, high, wide), 0
    renderer.enable_segmentation_rendering()
    ways = [(x, y) for x in range(-SHIFTS, SHIFTS + 1) for y in range(-SHIFTS, SHIFTS + 1)]
    for k in picked:
        steep = np.hypot(*np.gradient(gaussian_filter(np.asarray(Image.open(SCENE / folder / f"{k:04d}.png").convert("L"), float), 1.0)))
        steep = np.minimum(steep, np.percentile(steep, 98))
        fit = lambda edge: float(steep[edge].mean())
        near = [k + a for a in AROUND if 0 <= k + a < len(told["frames"])]
        fits = {i: fit(outlines(m, d, renderer, camera, row(i), names)) for i in near}
        own = outlines(m, d, renderer, camera, row(k), names)
        shifted = {w: fit(np.roll(own, w, (1, 0))) for w in ways}
        when = max(fits, key=fits.get)
        still = fits[k] > 0.99 * fits[when]             # as good as the best: the best itself, or the arm hardly moves
        where = max(shifted, key=shifted.get)
        wrong = abs(when - k) > OFF and not still or max(map(abs, where)) > OFF
        bad += wrong
        print(f"picture {k}: {'FAIL' if wrong else 'pass'}: the simulator's pose of picture {when} fits best, {fits[when]:.1f}; its own {fits[k]:.1f}, the worst of {len(near)} {min(fits.values()):.1f}; "
              f"{where[0]:+d} and {where[1]:+d} pixels beside where it lies")
    print(f"Verdict: {'FAIL' if bad else 'pass'}: {folder}, {len(picked)} pictures of {len(there)}")
    return 1 if bad else 0


def film(out, folder):
    import imageio_ffmpeg
    told = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    there = sorted((SCENE / folder).glob("*.png"))
    if len(there) != len(told["frames"]):
        raise SystemExit(f"{folder} has {len(there)} pictures of {len(told['frames'])}: go on in Fusion first")
    high = HIGH[folder]
    steps = ([] if folder == "viewport" else [GRAIN]) + ["crop='min(iw,ih*16/9)':'min(ih,iw*9/16)'", f"scale={high * 16 // 9}:{high}:flags=lanczos", "format=yuv420p"]
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-framerate", str(told["fps"]), "-i", str(SCENE / folder / "%04d.png"), "-vf", ",".join(steps),
                    "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    print(f"{out}: {len(there) / told['fps']:.1f} s, {out.stat().st_size / 1e6:.1f} MB")


def main() -> int:
    words = sys.argv[1:]
    if not words:
        print(__doc__)
        return 2
    folder = words[1] if len(words) > 1 else "canvas"
    if words[0] == "check":
        return check(folder)
    film(Path(words[0]).resolve(), folder)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
