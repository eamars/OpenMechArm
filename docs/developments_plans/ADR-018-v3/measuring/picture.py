"""Where the arm touches to measure itself, and how far its nozzle is off over the printing plate before and after: docs/developments_plans/ADR-018-v3/measuring/measured.png, from arm/measures.toml and from what
sim/measure_check.py has kept of its usual arm. python docs/developments_plans/ADR-018-v3/measuring/picture.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / "Software")]
import measured  # noqa: E402
import touched  # noqa: E402

FIT, KEPT, INK, SOFT, LINE = "#257de0", "#f47230", "#191919", "#666666", "#c2c2c2"
MORE = LinearSegmentedColormap.from_list("mm", ["#e9f2fd", "#9dc8f7", "#519ced", "#1b64be", "#0e3d7e"])
its, found = touched.Touched(), json.loads((REPO / "out" / "software" / "measure" / "usual" / "found.json").read_text(encoding="utf-8"))
before, after = (np.array(found[k]) for k in ("before", "after"))
off = lambda rows: np.linalg.norm(rows[:, 3:], axis=1)
fig = plt.figure(figsize=(13.5, 5.6), facecolor="white")

ax = fig.add_axes([0.0, 0.0, 0.52, 0.93], projection="3d", computed_zorder=False)
x0, y0, _ = touched.dims.BASE_PLATE
box = np.array([[-x0 / 2, -y0 / 2], [x0 / 2, -y0 / 2], [x0 / 2, y0 / 2], [-x0 / 2, y0 / 2], [-x0 / 2, -y0 / 2]])
ax.plot(*box.T, touched.TOP, color=SOFT, lw=1.2)
ax.plot(*box.T, 0, color=LINE, lw=1.0)
around = np.linspace(0, 2 * np.pi, 40)
for x, y in touched.POSTS.values():
    for z in (0, 139):
        ax.plot(x + touched.ROUND * np.cos(around), y + touched.ROUND * np.sin(around), z, color=SOFT, lw=1.0)
    for side in (-1, 1):
        ax.plot([x + side * touched.ROUND * 0.7] * 2, [y + side * -touched.ROUND * 0.7] * 2, [0, 139], color=LINE, lw=1.0)
balls = its.place + its.face * touched.BALL
back = balls - 70 * np.array([measured._shape().arm.fk(q)[:3, 2] for q in np.radians(its.planned)])           # along the probe's stem, towards the arm
for kept, color in ((False, FIT), (True, KEPT)):
    m = its.kept_out == kept
    for a, b in zip(balls[m], back[m]):
        ax.plot(*zip(a, b), color=color, lw=0.9, alpha=0.75)
    ax.plot([], [], color=color, lw=2, label=f"{m.sum()} touches {'kept out, to see how well it came out' if kept else 'it reckons with'}")
places = np.unique(balls.round(1), axis=0)
ax.scatter(*places.T, s=20, color=INK, edgecolor="white", linewidth=0.6, depthshade=False, zorder=9)
ax.text(-20, 0, touched.TOP, "the arm\nstands here", color=SOFT, fontsize=10, ha="center", va="center")
for name in ("hotend", "gripper"):
    x, y = np.mean([at for post, at in touched.POSTS.items() if name in post], 0)
    ax.text(x, y, -45 if name == "hotend" else -18, f"the {name}'s holder", color=SOFT, fontsize=10, ha="center", va="top")
ax.view_init(28, -58)
ax.set_box_aspect((1, 1, 1))
low, high = balls.min(0), balls.max(0)
mid, half = (low + high) / 2, max((high - low).max() / 2, x0 / 2) * 0.74
ax.set_xlim(mid[0] - half * 0.85, mid[0] + half * 1.15), ax.set_ylim(mid[1] - half, mid[1] + half), ax.set_zlim(-0.6 * half, 1.4 * half)
ax.set_axis_off()
ax.legend(loc="lower left", bbox_to_anchor=(0.06, 0.03), frameon=False, fontsize=10.5, labelcolor=INK, handletextpad=0.2)
fig.text(0.02, 0.94, "Where it touches: the base plate's top and the holders' posts", fontsize=13, color=INK)
fig.text(0.02, 0.885, f"at {len(places)} places, each with the probe held in many ways: a line is its stem", fontsize=10.5, color=SOFT)

most = off(before).max()
for left, rows, name in ((0.545, before, "before"), (0.745, after, "after")):
    ax = fig.add_axes([left, 0.16, 0.185, 0.62])
    dots = ax.scatter(rows[:, 0], rows[:, 1], c=off(rows), cmap=MORE, vmin=0, vmax=most, s=150, marker="o", edgecolor=LINE, linewidth=0.6)
    ax.set_aspect("equal")
    ax.set_xlim(rows[:, 0].min() - 25, rows[:, 0].max() + 25), ax.set_ylim(rows[:, 1].min() - 25, rows[:, 1].max() + 25)
    ax.set_xticks([]), ax.set_yticks([])
    for edge in ax.spines.values():
        edge.set_color(LINE)
    ax.set_title(f"{name}: {off(rows).max():.2f} mm at most", fontsize=12, color=INK, loc="left")
bar = fig.colorbar(dots, cax=fig.add_axes([0.945, 0.16, 0.011, 0.62]))
bar.outline.set_visible(False)
bar.ax.tick_params(labelsize=9.5, colors=SOFT, length=0)
fig.text(0.545, 0.94, "How far the nozzle is off over the printing plate, mm", fontsize=13, color=INK)
fig.text(0.545, 0.885, "the usual arm of 300, seen from above", fontsize=10.5, color=SOFT)
fig.savefig(HERE / "measured.png", dpi=110)
