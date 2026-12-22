"""Every screw of the arm, coloured by its kind, over the outline of the parts: from the side and from above.
Run from the repo:  python docs/013/screws.py . docs/013/screws.png"""
import sys
from pathlib import Path
import numpy as np
repo = Path(sys.argv[1]); sys.path[:0] = [str(repo / "CAD" / "trials"), str(repo / "CAD"), str(repo / "arm")]
import solids, mill, fit, fasteners
from screws import SCREWS, HEAD_HIGH
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection

COLOURS = {"M2.5 x 10": "#7b3fa0", "M3 x 6": "#8fb8de", "M3 x 8": "#1f77b4", "M3 x 10": "#17a2b8", "M3 x 12": "#2b8a57", "M3 x 20": "#d9a400", "M3 x 25": "#d9772b",
           "M4": "#c0392b", "M6": "#5d4037", "M8": "#111111"}
def kind(size, long):
    k = f"{size} x {long}"
    return k if k in COLOURS else size

screws = []     # (kind, head point, end point, head Ø, shank Ø)
parts, joints = solids.parts(), solids.joints()
for g in SCREWS:
    name, size, long, head = g[:4]
    at, into = fit.screw_places(g, parts, joints)
    for p in at:
        screws.append((kind(size, long), p - HEAD_HIGH[head] * into, p + long * into, head, float(size[1:])))
for thing, _, size, long, head, at, into, *_ in fasteners.mount_screws():
    screws.append((kind(size, long), at - float(size[1:]) * into, at + long * into, 1.8 * float(size[1:]), float(size[1:])))

tris = {n: mill.triangles(s).reshape(-1, 3, 3) for n, s in parts.items() if not n.endswith("cover")}
jt = {n: np.concatenate([mill.triangles(s).reshape(-1, 3, 3) for grp in solids.joint_shapes(j).values() for s in grp]) for n, j in joints.items()}

fig, axes = plt.subplots(2, 1, figsize=(15, 11.5), gridspec_kw={"height_ratios": [1.0, 1.25]})
for ax, (i, j, title) in zip(axes, [(0, 2, "From the side"), (0, 1, "From above")]):
    for t in tris.values():
        ax.add_collection(PolyCollection(t[:, :, [i, j]], facecolors="#dfe3e8", edgecolors="none", zorder=1))
    for t in jt.values():
        ax.add_collection(PolyCollection(t[:, :, [i, j]], facecolors="#c3cad3", edgecolors="none", zorder=2))
    k = 3 - i - j
    for name, a, b, head, d in screws:
        c = COLOURS[name]
        if abs((b - a)[k]) > .9 * np.linalg.norm(b - a):       # seen end on
            ax.plot([a[i]], [a[j]], "o", ms=max(2.5, head * .55), mfc=c, mec="white", mew=.4, zorder=5)
        else:
            ax.plot([a[i], b[i]], [a[j], b[j]], "-", color=c, lw=max(1.4, d * .75), solid_capstyle="butt", zorder=4)
            ax.plot([a[i]], [a[j]], "s", ms=max(2.5, head * .5), mfc=c, mec="white", mew=.4, zorder=5)
    ax.set_aspect("equal"); ax.autoscale(); ax.margins(.02)
    ax.set_title(title, loc="left", fontsize=13); ax.set_xlabel("mm"); ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
count = {}
for name, *_ in screws:
    count[name] = count.get(name, 0) + 1
handles = [plt.Line2D([], [], marker="s", ls="", ms=9, mfc=COLOURS[k], mec="white", label=f"{k}{'' if ' x ' in k else ', all lengths'}: {count.get(k, 0)}") for k in COLOURS]
axes[0].legend(handles=handles, loc="lower right", ncol=3, frameon=False, fontsize=10, title=f"{len(screws)} screws. A square is a head seen from the side, a dot one seen end on", title_fontsize=10)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=110)
print(len(screws), count)
