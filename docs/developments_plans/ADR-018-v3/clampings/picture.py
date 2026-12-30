"""Wrist bracket 2 cut through its middle, as it is held for J6's pocket and for J6's screws: docs/developments_plans/ADR-018-v3/clampings/wrist-bracket-2.png. The outline is the drawn part's own."""
import sys
sys.path[:0] = ["CAD", "arm", "sim"]
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
import cam, mill, solids

def cut(tri, z):
    out = []
    for t in tri:
        d = t[:, 2] - z
        p = [t[i][:2] + (t[(i + 1) % 3][:2] - t[i][:2]) * d[i] / (d[i] - d[(i + 1) % 3]) for i in range(3) if (d[i] > 0) != (d[(i + 1) % 3] > 0)]
        if len(p) == 2 and np.hypot(*(p[0] - p[1])) > 1e-6: out.append(LineString([p[0].round(4), p[1].round(4)]))
    return [q for q in polygonize(unary_union(out)) if q.area > .5]

tri = mill.triangles(solids.step(cam.step_file("wrist bracket 2"))).reshape(-1, 3, 3)
part = cut(tri, 191.003)
GREY, CUT, RAW, JAW, FACE, INK = "#c9ced6", "#ef8a2f", "#8d9299", "#7f9fc8", "#1665c1", "#222"
fig, axes = plt.subplots(1, 2, figsize=(13, 8.2))

def panel(ax, up, title):
    """The machine's view: across = the arm's y, upwards = the arm's x or against it."""
    put = lambda x, y: (y, up * (x - 570.0))
    def box(x0, x1, y0, y1, **k):
        a, b = put(x0, y0), put(x1, y1)
        ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(a[0] - b[0]), abs(a[1] - b[1]), **k))
    for q in part: ax.add_patch(Polygon([put(*p) for p in q.exterior.coords], fc=GREY, ec=INK, lw=1.0, zorder=3))
    ax.set_title(title, loc="left", fontsize=13, color=INK, pad=12)
    ax.set_aspect("equal"); ax.set_xlim(-104, 92); ax.set_ylim(-85, 100); ax.axis("off")
    return put, box

say = lambda ax, text, at, to, color=INK, **k: ax.annotate(text, xy=to, xytext=at, fontsize=11.5, color=color, va="center", zorder=9, arrowprops=dict(arrowstyle="-", color=color, lw=1.1, shrinkB=0), **k)
line = lambda ax, a, b: ax.plot([a[0], b[0]], [a[1], b[1]], color=FACE, lw=5, solid_capstyle="butt", zorder=8)

# ---- the pocket, from behind
ax = axes[0]
put, box = panel(ax, -1, "J6's pocket: the tool comes from behind the arm")
box(618.9, 623.9, -26, 26, fc=GREY, ec="none", zorder=3)                      # the bore in front of it is not cut yet
ax.plot(*zip(put(623.9, -26), put(623.9, 26)), color=INK, lw=1, zorder=4)
box(614.9, 618.9, -35, 35, fc=CUT, ec="none", zorder=4)
box(524.5, 627, -52, -47, fc=RAW, ec=INK, lw=.8, zorder=3, hatch="////")
box(623.9, 640, -44, 26, fc="#e6e8eb", ec=RAW, lw=.8, zorder=2)
box(520.9, 618.9, 2, 22, fc="#eceff3", ec="#667", lw=1.0, zorder=5)
ax.text(12, put(560, 0)[1], "end mill\nØ20", ha="center", va="center", fontsize=11, color="#445", zorder=6)
line(ax, put(526, -38), put(612, -38))
say(ax, "upper face of the plate\nfor J5, milled in the\nfirst clamping", (28, 78), put(548, -38), FACE)
say(ax, "sawn stock", (-102, 60), put(545, -50), ha="left")
say(ax, "the pocket", (46, -24), put(616.9, 30))
say(ax, "the wall under it is still shut", (10, -80), put(622, 14), ha="left")

# ---- its screws, from the front
ax = axes[1]
put, box = panel(ax, 1, "J6's screw holes: the tool comes from the front")
box(618.9, 623.9, -26, 26, fc="#e3e6ea", ec=INK, lw=.8, zorder=3)
box(614.9, 618.9, -35, 35, fc="none", ec=CUT, lw=2.2, ls=(0, (3, 2)), zorder=6)
box(524.5, 609, -52, -47, fc=RAW, ec=INK, lw=.8, zorder=3, hatch="////")
box(524.5, 600, -38, -20, fc=JAW, ec=INK, lw=.8, zorder=2)
box(524.5, 600, -80, -62, fc=JAW, ec=INK, lw=.8, zorder=2)
ax.add_patch(Circle((-57, put(565, 0)[1]), 5, fc="white", ec=INK, lw=1.2, zorder=5))
box(508, 524.5, -52, -38, fc="#e6e8eb", ec=RAW, lw=.8, zorder=2)
for y in (-31.2, 31.2):
    box(618.9, 624.4, y - 1.7, y + 1.7, fc=CUT, ec="none", zorder=7)
box(619, 664, 29.5, 32.9, fc="#eceff3", ec="#667", lw=1.0, zorder=8)
ax.text(37, put(655, 0)[1], "drill Ø3.4", ha="left", va="center", fontsize=11, color="#445")
line(ax, put(526, -38), put(612, -38))
say(ax, "the pocket lies under this wall, which is\nstill shut: from above nobody finds it", (-50, 88), put(617, -12), CUT, ha="center")
say(ax, "the same face again:\nit lies on the fixed jaw", (8, 8), put(604, -38), FACE)
say(ax, "sawn stock: a round bar\nbetween it and the loose jaw", (-102, -78), (-57, put(560, 0)[1]), ha="left")
fig.text(0.02, 0.02, "Wrist bracket 2, cut through its middle. Orange: what is cut. Blue: the face from which both have to take their place. For the other direction, towards you, both take the middle between the two sides of the plate for J6.",
         fontsize=11, color="#444", wrap=True)
fig.subplots_adjust(left=.02, right=.98, top=.93, bottom=.08, wspace=.04)
fig.savefig("docs/developments_plans/ADR-018-v3/clampings/wrist-bracket-2.png", dpi=110)
