"""What speed the arm can afford to crash at: the figure of docs/016. Run: python docs/016/crash.py   (seconds)"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "sim"))
import dynamics  # noqa: E402

rows = [r for r in dynamics.crash_rows() if r["joint"] in ("J1", "J2", "J3")]
fig, ax = plt.subplots(figsize=(11, 4.6))
grey, red, green = "#c9ced6", "#c0392b", "#2e8b57"
names = {"J1": "the base turning", "J2": "the shoulder turning", "J3": "the elbow turning"}
for y, r in enumerate(reversed(rows)):
    top = r["speed"]
    ax.barh(y, top, color=grey, height=0.55, zorder=2)
    hard, soft = top * r["hard"]["room"], top * r["soft"]["room"]
    ax.plot([min(soft, top)] * 2, [y - 0.36, y + 0.36], color=green, lw=3, zorder=4)
    ax.plot([min(hard, top)] * 2, [y - 0.36, y + 0.36] if hard < top else [y - 0.36, y], color=red, lw=3, zorder=5)
    if soft > top:
        ax.annotate("", (top + 0.045, y), (top + 0.005, y), arrowprops=dict(arrowstyle="->", color=green, lw=1.8), zorder=4)
    ax.text(-0.012, y, f"{r['pose']}, {names[r['joint']]}", ha="right", va="center", fontsize=10, color="#333")
    ax.text(top + 0.06, y, f"{r['limit']:.0f}°/s is {top:.2f} m/s here. Hit hardest: {r['hard']['what'].replace(', sideways', '')}", va="center", fontsize=9, color="#666")
ax.axvline(0.25, color="#555", lw=1.0, ls=":", zorder=1)
ax.text(0.25, len(rows) - 0.35, "0.25 m/s: the speed industrial robots\nare held to while a person teaches them", fontsize=9, color="#555", ha="center", va="bottom")
ax.plot([], [], color=grey, lw=8, label="the tool's speed with that joint at its set limit")
ax.plot([], [], color=red, lw=3, label="what the arm can afford against something hard")
ax.plot([], [], color=green, lw=3, label="the same with a soft piece at the tool, 20 N/mm (an arrow: above the limit)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=9.5)
ax.set_xlim(0, 1.5)
ax.set_ylim(-0.6, len(rows) + 0.55)
ax.set_yticks([])
ax.set_xlabel("speed of the tool face, m/s", fontsize=10)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#999")
ax.tick_params(labelsize=9, colors="#555")
ax.set_title("A crash of the tool into something that does not give: the speed the joints can afford", loc="left", fontsize=12, color="#333")
fig.tight_layout()
fig.savefig(HERE / "crash-speed.png", dpi=110)
