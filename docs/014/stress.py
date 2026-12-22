"""Where each part is stressed most, from CAD/fea.json. Run from the repo:  python docs/014/stress.py . docs/014/stress.png"""
import sys, json
from pathlib import Path
import numpy as np
repo = Path(sys.argv[1]); sys.path[:0] = [str(repo / "CAD" / "trials"), str(repo / "CAD"), str(repo / "arm")]
import solids, mill
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
marks = []
for line in json.loads((repo / "CAD" / "fea.json").read_text(encoding="utf-8"))["last run"]["lines"]:
    if " at [" not in line: continue
    mpa = [s for s in line.split() if s.endswith("MPa")]
    marks.append((line[:18].strip(), json.loads(line[line.index(" at [") + 4:]), line.split(" x")[-1].split()[0], mpa[0][:-3]))
LABEL = {"side": {"shoulder bracket": (95, 105), "upper arm": (-150, 240), "forearm": (350, 275), "wrist bracket 1": (400, 105), "wrist bracket 2": (500, 275), "tool flange": (560, 105)},
         "top": {"shoulder bracket": (190, -45), "upper arm": (-110, 195), "forearm": (370, 125), "wrist bracket 1": (330, -95), "wrist bracket 2": (470, -150), "tool flange": (560, 95)}}
parts = solids.parts(); jo = solids.joints()
tris = {n: mill.triangles(s).reshape(-1, 3, 3) for n, s in parts.items() if not n.endswith("cover")}
jt = [np.concatenate([mill.triangles(s).reshape(-1, 3, 3) for grp in solids.joint_shapes(j).values() for s in grp]) for j in jo.values()]
fig, axes = plt.subplots(2, 1, figsize=(13, 10.2), gridspec_kw={"height_ratios": [1.0, 1.2]})
for ax, (i, j, view, title) in zip(axes, [(0, 2, "side", "From the side"), (0, 1, "top", "From above")]):
    for t in tris.values(): ax.add_collection(PolyCollection(t[:, :, [i, j]], facecolors="#dfe3e8", edgecolors="none", zorder=1))
    for t in jt: ax.add_collection(PolyCollection(t[:, :, [i, j]], facecolors="#c3cad3", edgecolors="none", zorder=2))
    for name, at, margin, mpa in marks:
        lx, ly = LABEL[view][name]
        ax.annotate(f"{name}\n{mpa} MPa, ×{margin}", (at[i], at[j]), xytext=(lx, ly), fontsize=10.5, zorder=6, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", color="#c0392b", lw=1.1, shrinkA=0, shrinkB=0), bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#c0392b", lw=.9))
        ax.plot([at[i]], [at[j]], "o", ms=11, mfc="#c0392b", mec="white", mew=1.2, zorder=7)
    ax.set_aspect("equal"); ax.autoscale(); ax.margins(.03)
    lo, hi = ax.get_ylim(); ys = [v[1] for v in LABEL[view].values()]; ax.set_ylim(min(lo, min(ys) - 25), max(hi, max(ys) + 25))
    lo, hi = ax.get_xlim(); ax.set_xlim(min(lo, -170), max(hi, 700))
    ax.set_title(title, loc="left", fontsize=12, color="#333"); ax.set_xlabel("mm", fontsize=9); ax.tick_params(labelsize=8, colors="#666")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color("#999")
fig.suptitle("Where each part is stressed most, with its joint loaded to the joint's own limit.  ×: how far below the 275 MPa at which 6061-T6 yields", x=0.015, ha="left", fontsize=11.5)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(sys.argv[2], dpi=110)
