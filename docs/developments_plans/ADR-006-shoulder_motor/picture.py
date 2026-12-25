"""The picture of ADR-006. Run: python docs/developments_plans/ADR-006-shoulder_motor/picture.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

INK, SOFT, OLD, NEW, BAD = "#222222", "#8a8f98", "#8a8f98", "#2f6fb0", "#c8442b"
fig, (a, b) = plt.subplots(1, 2, figsize=(13.5, 5.4), gridspec_kw={"width_ratios": [1.15, 1]})

for x, axis, d, colour, words in ((-75, 191.0, 90.0, OLD, "PHU20, Ø90\nas drawn"), (45, 191.0, 110.0, BAD, "PHU25, Ø110\nat this height"), (165, 201.0, 110.0, NEW, "PHU25, Ø110\n10 mm higher")):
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

rows = [("A print, on average", 27, SOFT), ("Hardest job, standing still", 40, SOFT), ("Stretched, 2 kg on the flange", 45, SOFT), ("Stretched, gripper and a 2 kg part", 50, INK),
        ("The same, with the skin's weight", 53, INK)]
for n, (name, load, colour) in enumerate(rows):
    b.barh(-n, load, color=colour, height=.58)
    b.text(2, -n, f"{load}", va="center", ha="left", fontsize=10.5, color="white")
for x, colour, words, side in ((50, BAD, "PHU20\nrated 50", "right"), (61, BAD, "allowed on\naverage 61", "left"), (84, NEW, "PHU25\nrated 84", "center")):
    b.axvline(x, ymax=.86, color=colour, linewidth=1.6, linestyle=(0, (4, 3)))
    b.text(x, .55, words, fontsize=10, color=colour, ha=side, va="bottom")
b.set_yticks([-n for n in range(len(rows))], [r[0] for r in rows], fontsize=10.5)
b.set_xlim(0, 96), b.set_ylim(-4.5, 1.35), b.set_xticks([])
for side in ("top", "right", "bottom"):
    b.spines[side].set_visible(False)
b.set_title("What the shoulder has to carry, N·m", fontsize=11.5, color=INK)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("shoulder-motor.png"), dpi=120)
