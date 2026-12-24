"""One picture of a path that generate.py wrote: the curved layers, one layer from above, and the arm at work on it.

    python toolpath/draw.py <folder>            writes <folder>/path.png
    python toolpath/draw.py <folder> --at=0.6   the arm and the layer at 60 % of the print; otherwise where the nozzle leans most
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(name, "1")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mujoco  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import machine  # noqa: E402

LEAN = LinearSegmentedColormap.from_list("lean", ["#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
KINDS = {"outer wall": "#257de0", "inner wall": "#f47230", "skin": "#00b894", "infill": "#f2a600"}
INK, SOFT = "#1b1b1b", "#6b6b6b"
STEP = 1.0              # mm: how finely the print beside the arm is drawn


def at_work(z, row, settings, origin):
    """The arm at this row of the path, with the obstacles and what is printed by then."""
    tip = np.column_stack([z[c + "_mm"] for c in "xyz"]) - origin
    printed = tip[z["plastic_mm3"] > 0]
    laid = np.nonzero(z["plastic_mm3"][:row] > 0)[0]
    low, high = printed[:, :2].min(0) - 5, printed[:, :2].max(0) + 5
    n = [int(np.ceil(v / STEP)) + 1 for v in (*(high - low), printed[:, 2].max() + 5)]
    m = machine.Machine(settings, ((*low, 0.0), STEP, n))
    heights = np.zeros(n[:2])
    i, j = np.round((tip[laid, :2] - low) / STEP).astype(int).T
    np.maximum.at(heights, (i, j), tip[laid, 2])
    m.printed(heights)
    m.model.body_pos[m.model.geom_bodyid[m.print]][2] -= 0.0005         # so that where nothing is printed yet the plate is seen
    m.data.qpos[:6] = np.radians([z[f"J{k}_deg"][row] for k in range(1, 7)])
    mujoco.mj_forward(m.model, m.data)
    look, out = mujoco.MjvOption(), []
    look.geomgroup[:] = [1, 1, 1, 0, 0, 0]
    wrist = m.data.site("tool_face").xpos * 1000 - tip[row] - m.origin              # looked at from the side on which the wrist is not
    towards = np.degrees(np.arctan2(wrist[1], wrist[0]))
    turn = min((towards - 50.0, towards + 50.0), key=lambda a: abs((a - 180.0 + 180.0) % 360.0 - 180.0))           # and rather from the front than over the arm's back
    views = ((np.array([*m.origin[:2] * [0.62, 1.0], 170.0]), 1050.0, 218.0 if np.sin(np.radians(turn)) < 0 else 142.0, -16.0, 1000, 760),
             (tip[row] + m.origin + [0, 0, 15], 260.0, turn, -14.0, 1000, 760))
    for target, away, turn, down, wide, tall in views:
        camera = mujoco.MjvCamera()
        camera.lookat[:], camera.distance, camera.azimuth, camera.elevation = target / 1000, away / 1000, turn, down
        with mujoco.Renderer(m.model, tall, wide) as renderer:
            renderer.update_scene(m.data, camera, look)
            out.append(renderer.render())
    return out


def main() -> int:
    folder = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), ""))
    if not (folder / "path.npz").exists():
        print(__doc__)
        return 2
    share = next((float(a[5:]) for a in sys.argv[1:] if a.startswith("--at=")), None)
    z, report = np.load(folder / "path.npz"), json.loads((folder / "report.json").read_text(encoding="utf-8"))
    names, laid = z["kind_names"][z["kind"]], z["plastic_mm3"] > 0
    lean = np.degrees(np.arccos(np.clip(-z["nozzle_z"], -1, 1)))
    cx, cy = machine.printer.PLATE["centre"]
    at = report["settings"]["place"]["at"]
    origin = np.array([cx + at[0], cy + at[1], machine.printer.PLATE["top_z"]])
    tip = np.column_stack([z[c + "_mm"] for c in "xyz"]) - origin
    row = int(np.argmax(np.where(laid, lean, -1))) if share is None else int(np.searchsorted(z["t_s"], share * z["t_s"][-1]))
    row = int(np.nonzero(laid)[0][np.searchsorted(np.nonzero(laid)[0], row).clip(0, laid.sum() - 1)])
    layer = int(z["layer"][row])

    plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.edgecolor": "#d0d0d0", "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    fig = plt.figure(figsize=(17, 11.5), facecolor="white")
    boxes = fig.add_gridspec(2, 6, height_ratios=(1.0, 1.1), left=0.045, right=0.985, top=0.9, bottom=0.04, hspace=0.27, wspace=0.5)

    side = fig.add_subplot(boxes[0, :3])                            # the walls on the side of the part that is looked at
    pick = laid & (names == "outer wall") & (z["layer"] % 3 == 0)
    pick[0] = False
    rows = np.nonzero(pick)[0]
    rows = rows[np.argsort(-tip[rows, 1])]                          # the far ones first
    deepest = max(float(lean[laid].max()), 5.0)
    drawn = LineCollection(np.stack([tip[rows - 1][:, [0, 2]], tip[rows][:, [0, 2]]], 1), array=lean[rows], cmap=LEAN, norm=plt.Normalize(0, deepest), linewidths=0.9)
    side.add_collection(drawn)
    side.set_title("Outer walls from the side, every third layer", loc="left", fontsize=12.5, color=INK)
    fig.colorbar(drawn, ax=side, shrink=0.75, pad=0.015, label="the nozzle's lean, degrees").outline.set_visible(False)

    top = fig.add_subplot(boxes[0, 3:])                             # one layer from above
    here = laid & (z["layer"] == layer)
    here[0] = False
    for kind, colour in KINDS.items():
        rows = np.nonzero(here & (names == kind))[0]
        if len(rows):
            top.add_collection(LineCollection(np.stack([tip[rows - 1, :2], tip[rows, :2]], 1), colors=colour, linewidths=1.1))
    present = [k for k in KINDS if (names[here] == k).any()]
    top.legend([Line2D([], [], color=KINDS[k], lw=2.5) for k in present], present, frameon=False, loc="upper right", ncols=4, bbox_to_anchor=(1.0, -0.09), fontsize=11)
    heights = tip[here, 2]
    top.set_title(f"Layer {layer + 1} of {report['layers']} from above, between {heights.min():.1f} and {heights.max():.1f} mm high", loc="left", fontsize=12.5, color=INK)
    for ax, points in ((side, tip[laid][:, [0, 2]]), (top, tip[here][:, :2])):
        ax.set_xlim(points[:, 0].min() - 1.5, points[:, 0].max() + 1.5)
        ax.set_ylim(points[:, 1].min() - 1.5, points[:, 1].max() + 1.5)
        ax.set_aspect("equal")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("mm")

    for picture, box, title in zip(at_work(z, row, report["settings"], origin), (boxes[1, :3], boxes[1, 3:]),
                                   (f"The arm at minute {z['t_s'][row] / 60:.0f} of {z['t_s'][-1] / 60:.0f}, leaning {lean[row]:.0f} degrees", "The same, close to the nozzle")):
        ax = fig.add_subplot(box)
        ax.imshow(picture)
        ax.axis("off")
        ax.set_title(title, loc="left", fontsize=12.5, color=INK)

    lost = sum(c["mm3"] for c in report["left_out"])
    fig.text(0.045, 0.962, f"{report['part']}: {report['layers']} curved layers, {report['metres_laid']:.0f} m of line, {report['minutes']:.0f} minutes", fontsize=16, weight="bold")
    fig.text(0.045, 0.935, "The whole part, nothing touches." if not lost else f"NOT the whole part: {lost / 1000:.2f} of {(lost + report['plastic_mm3']) / 1000:.2f} cm3 left out, blocked by "
             + ", ".join((c["in_the_way"] for c in report["left_out"] if c["mm3"] > 1)) + ".", fontsize=12.5, color=SOFT)
    fig.savefig(folder / "path.png", dpi=110)
    print(f"written: {folder / 'path.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
