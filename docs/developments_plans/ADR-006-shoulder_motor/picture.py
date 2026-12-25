"""The picture of ADR-006. Run: python docs/developments_plans/ADR-006-shoulder_motor/picture.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

INK, SOFT, OLD, NEW, BAD = "#222222", "#8a8f98", "#8a8f98", "#2f6fb0", "#c8442b"
fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})

for x, axis, d, colour, words in ((-75, 191.0, 90.0, OLD, "PHU20, Ø90\nas drawn"), (45, 191.0, 110.0, BAD, "PHU25, Ø110\nat the same height"), (165, 201.0, 110.0, NEW, "PHU25, Ø110\n10 mm higher")):
    a.add_patch(Rectangle((x - 52, 132.8), 104, 8.5, facecolor="#d9dce1", edgecolor=SOFT))
    for s in (-1, 1):
        a.add_patch(Rectangle((x + s * 28 - 2.75, 141.3), 5.5, 3.0, facecolor=SOFT, edgecolor="none"))
    a.add_patch(Circle((x, axis), d / 2, facecolor=colour, alpha=.18, edgecolor="none"))
    a.add_patch(Circle((x, axis), d / 2, facecolor="none", edgecolor=colour, linewidth=2))
    a.add_patch(Circle((x, axis), 6.5, facecolor="white", edgecolor=colour, linewidth=1.5))
    a.text(x, axis + 26, words, ha="center", va="center", color=INK, fontsize=10.5)
    low = axis - d / 2 - 141.3
    a.text(x, 124, f"{low:.1f} mm of air" if low > 0 else f"cuts {-low:.1f} mm into the foot", ha="center", va="top", color=colour if low < 0 else INK, fontsize=10.5)
a.set_xlim(-140, 230), a.set_ylim(108, 268), a.set_aspect("equal"), a.axis("off")
a.set_title("The shoulder motor over the bracket's foot, seen along its axis", fontsize=11.5, color=INK)

rows = [("Shoulder, PHU20", 2.7, OLD), ("Shoulder, PHU25", 7.6, NEW), ("Elbow", 5.0, SOFT), ("Forearm turn", 5.6, SOFT), ("Wrist", 5.7, SOFT)]
for n, (name, kilos, colour) in enumerate(rows):
    b.barh(-n, kilos, color=colour, height=.62)
    b.text(kilos + .12, -n, f"{kilos:.1f} kg", va="center", fontsize=10.5, color=INK)
b.axvline(2.0, color=INK, linewidth=1.2, linestyle=(0, (4, 3)))
b.text(2.06, .62, "asked: 2 kg", fontsize=10, color=INK)
b.set_yticks([-n for n in range(len(rows))], [r[0] for r in rows], fontsize=10.5)
b.set_xlim(0, 8.8), b.set_ylim(-4.6, .95), b.set_xticks([])
for side in ("top", "right", "bottom"):
    b.spines[side].set_visible(False)
b.set_title("What each joint can hold in the hand in its worst pose,\nby its motor's rated torque", fontsize=11.5, color=INK)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("shoulder-motor.png"), dpi=120)
