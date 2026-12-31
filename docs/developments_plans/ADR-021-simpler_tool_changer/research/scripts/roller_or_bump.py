"""Under the ring's ramps: rollers glued into the flange, or bumps milled on it? Two pictures: the solids seen from J6, and one place cut through, to scale.

Run:  python docs/developments_plans/ADR-021-simpler_tool_changer/research/scripts/roller_or_bump.py        half a minute
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[4] / "CAD"), str(HERE.parents[4] / "arm")]
import flange_wall as F  # noqa: E402
import part_pictures as P  # noqa: E402
import solids  # noqa: E402
import wedge_ring as W  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common  # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

BACK, FRONT = 9.2, 14.8
METAL, RING, HARD, GREEN = ".77 .82 .88 1", ".95 .65 .35 1", ".22 .25 .3 1", ".35 .65 .42 1"
flip = np.diag([1.0, -1.0, -1.0, 1.0])                      # J6's side up


def turned(solid, a):
    m = np.eye(4)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    m[:2, :2] = [[c, -s], [s, c]]
    return solids.placed(solid, flip @ m)


def roller():
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(29, 0, BACK + 3.2 - 2), gp_Dir(1, 0, 0)), 2.0, 10.0).Shape()


def bump():
    round_ = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(29, 0, BACK - .8 + 30), gp_Dir(1, 0, 0)), 30.0, 10.0).Shape()
    return BRepAlgoAPI_Common(round_, BRepPrimAPI_MakeBox(gp_Pnt(28, -4, BACK - 2), gp_Pnt(40, 4, BACK + .05)).Shape()).Shape()


def there(r, a, z):
    p = flip @ np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z, 1.0])
    return p[:3]


ring = solids.placed(W.shape(5.0, 4.0)[0], np.eye(4))       # its front, with the ramps, is up already
views = []
at = (0, 0, 2)
views.append(("The ring: three ramps in its front", P.seen([(ring, RING)], 250, -48, 215, at),
              [("ramp of 4°, three times", (34, 226, 4.6), (500, 150)), ("way for a tool's screw head", (34, 293, 5), (40, 150)), ("a lever end, which the holder keeps still", (54, 150, 5), (400, 660))], False))
views.append(("As the study has it: rollers, glued in", P.seen([(solids.placed(F.shape(FRONT, BACK, True), flip), METAL)] + [(turned(roller(), a), HARD) for a in W.ROLLERS], 250, -48, 215, (0, 0, -9)),
              [("roller 4 x 10 in a slot, three times", (36, 236, BACK - .8), (400, 660)), ("this face sits on J6", (12, 356, 0), (40, 150))], True))
views.append(("My proposal: bumps, milled with the flange", P.seen([(solids.placed(F.shape(FRONT, BACK, False), flip), METAL)] + [(turned(bump(), a), GREEN) for a in W.ROLLERS], 250, -48, 215, (0, 0, -9)),
              [("bump 8 x 10, 0.8 high, three times", (36, 236, BACK - .8), (400, 660)), ("green only to be seen: it is the flange's own metal", (36, 116, BACK - .8), (150, 150))], True))
big, small = ImageFont.truetype("arialbd.ttf", 30), ImageFont.truetype("arial.ttf", 25)
sheet = Image.new("RGB", (P.WIDE * 3, P.HIGH + 60), "white")
draw = ImageDraw.Draw(sheet)
for k, (title, (picture, where), notes, flipped) in enumerate(views):
    sheet.paste(picture, (k * P.WIDE, 60))
    draw.text((k * P.WIDE + 30, 14), title, font=big, fill=(30, 40, 55))
    for words, (r, a, z), (x, y) in notes:
        p = there(r, a, z) if flipped else np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z])
        u, v = where(p)
        x0, y0 = k * P.WIDE + x, y
        w = draw.textlength(words, font=small)
        start = (min(max(k * P.WIDE + u, x0), x0 + w), y0 + 32 if v + 60 > y0 else y0 - 3)
        draw.line([start, (k * P.WIDE + u, v + 60)], fill=(90, 100, 115), width=2)
        draw.ellipse([k * P.WIDE + u - 4, v + 56, k * P.WIDE + u + 4, v + 64], fill=(90, 100, 115))
        draw.rectangle([x0 - 4, y0 - 2, x0 + w + 4, y0 + 30], fill="white")
        draw.text((x0, y0), words, font=small, fill=(30, 40, 55))
sheet.save(HERE.parent / "roller-or-bump-solids.png")

# ---------------------------------------------------------------- one place, cut through

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
plt.rcParams["font.family"] = "Segoe UI"
INK, WALL, RING, HARD, GLUE, GREEN, RED, LINE = "#1f2d3a", "#c9d5e0", "#f3a65a", "#56616b", "#f2d24b", "#59a869", "#d0392b", "#5b6b78"
B, T = 9.2, 14.8                                    # the wall's back and front, over J6
fig = plt.figure(figsize=(17, 12.6), dpi=100)
SLOPE = 4 * math.pi / 180


def panel(place, title, x, y):
    ax = fig.add_axes(place); ax.set_aspect("equal"); ax.set_xlim(*x); ax.set_ylim(*y); ax.axis("off")
    ax.text(x[0], y[1] - .1, title, fontsize=17, weight="bold", color=INK, va="top")
    return ax


def say(ax, words, at, to=None, colour=INK, ha="left", size=13.5):
    ax.annotate(words, xy=to or at, xytext=at, fontsize=size, color=colour, ha=ha, va="center", linespacing=1.35,
                arrowprops=dict(arrowstyle="-", color=LINE, lw=1.1, shrinkA=3, shrinkB=0) if to else None)


def ring(ax, x0, z0, left, right):
    """The ring below: a ramp of 4 degrees that touches at (x0, z0), a flat floor on the left where the open ring begins."""
    top = lambda x: z0 + (x - x0) * math.tan(SLOPE)
    ax.add_patch(Polygon([(left, 3.35), (left, top(left)), (right, top(right)), (right, 3.35)], fc=RING, ec=INK, lw=1.3))


# ---- cut, roller
ax = panel([.03, .50, .47, .46], "The glued roller, cut through", (-11, 11), (2.6, 16.4))
ax.add_patch(Polygon([(-10, B), (-2.1, B), (-2.1, B + 3.2), (2.1, B + 3.2), (2.1, B), (10, B), (10, T), (-10, T)], fc=WALL, ec=INK, lw=1.3))
ax.add_patch(Rectangle((-2.1, B + .25), 4.2, 2.95, fc=GLUE, ec="none"))
c = B + 3.2 - 2
ax.add_patch(Circle((0, c), 2, fc=HARD, ec=INK, lw=1.3))
ring(ax, 2 * math.sin(SLOPE), c - 2 * math.cos(SLOPE), -10, 10)
say(ax, "wall of the flange,\n5.6 thick", (-9.7, 13.6)); say(ax, "lock ring", (-9.7, 5.4)); say(ax, "roller 4 x 10,\nhard steel", (4.2, 13.4), (1.1, c + 1.1))
say(ax, "glue: keeps the roller\nfrom falling out,\ncarries no load", (4.2, 11.0), (2.0, B + 1.3)); say(ax, "touches on a line:\n650 MPa, 900 in a knock,\nthe ring yields from 806", (3.0, 5.6), (.15, c - 2.05), RED)
ax.annotate("", xy=(-3.2, B + 3.2), xytext=(-3.2, B), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2)); say(ax, "3.2 deep", (-3.5, B + 1.6), ha="right", size=12.5)
# ---- cut, bump
ax = panel([.51, .50, .47, .46], "The milled bump, cut through", (-11, 11), (2.6, 16.4))
h, R = np.linspace(-4, 4, 80), 30.0
low = B - .8 + R - np.sqrt(R * R - h * h)
ax.add_patch(Polygon([(-10, B), (-4, B), *zip(h, low), (4, B), (10, B), (10, T), (-10, T)], fc=WALL, ec=INK, lw=1.3))
ax.add_patch(Polygon([(-4, B), *zip(h, low), (4, B)], fc=GREEN, ec="none", alpha=.85))
ring(ax, R * math.sin(SLOPE), B - .8 + R - R * math.cos(SLOPE), -10, 10)
say(ax, "one piece with the wall:\nno slot, no glue, no extra part", (-9.7, 13.2)); say(ax, "lock ring", (-9.7, 5.4)); say(ax, "a shallow curve, as if from\na roller of 60 mm, stands out 0.8", (.4, 10.9), (-2.4, B - .55))
say(ax, "touches on a wider line:\n137 MPa, 190 in a knock,\nthe bump yields from 490", (3.0, 5.4), (R * math.sin(SLOPE), B - .78), "#2c7a3d")
# ---- slot from the ring's side
def slot(ax, x, y, wide, long, r, **k):
    ax.add_patch(FancyBboxPatch((x - wide / 2 + r, y - long / 2 + r), wide - 2 * r, long - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}", **k))
ax = panel([.03, .02, .47, .44], "Its slot, seen from the ring", (-11, 11), (-8.4, 7.0))
for x, wide, long, words in ((-8.2, 4.05, 10.2, "as the study sized it:\n10.2 long"), (2.6, 4.2, 12.0, "as a cutter of 3 mm\nneeds it: 12 long")):
    slot(ax, x, -.6, wide, long, 1.5, fc="white", ec=INK, lw=1.6)
    ax.add_patch(Rectangle((x - 2, -5.6), 4, 10, fc=HARD, ec=INK, lw=1.0, alpha=.55))
    ax.text(x, -7.75, words, ha="center", va="center", fontsize=13.5, color=INK, linespacing=1.3)
r = 1.5
for sx in (-1, 1):
    for sy in (-1, 1):                              # where the roller's square corner stands in the metal that the round cutter leaves
        cx, cy = -8.2 + sx * (4.05 / 2 - r), -.6 + sy * (5.1 - r)
        t = np.linspace(0, math.pi / 2, 30); arc = [(cx + sx * r * math.cos(a), cy + sy * r * math.sin(a)) for a in t]
        inside = [p for p in arc if abs(p[0] + 8.2) <= 2 and abs(p[1] + .6) <= 5]
        ax.add_patch(Polygon([*inside, (-8.2 + sx * 2, -.6 + sy * 5)], fc=RED, ec='none'))
say(ax, "round corners from\nthe round cutter:\nthe roller does\nnot go in", (-5.6, 1.2), (-6.4, 3.9), RED, size=13)
say(ax, "goes in, but leaves\n1 mm of metal\nto the rim", (5.6, 1.2), (4.2, 5.1), size=13)
# ---- what the height does
ax = panel([.53, .02, .45, .44], "The size that counts: how far the three stand out", (0, 10), (0, 7.3))
rows = [("", "glued roller", "milled bump"), ("made up of", "slot, roller, glue", "one cut"), ("height off, as a rule", "0.09 mm", "0.05 mm"), ("the three alike", "by hand, as each\nis pressed in", "one cutter, one\nclamping"), ("0.1 mm at all three", "J6 stops 2.4° sooner or later: allowed for", ""),
        ("0.1 mm at one", "it pulls 72 N more or less, of some 235", "")]
y = 6.1
for k, (a, b, c_) in enumerate(rows):
    ax.text(0, y, a, fontsize=13.5, color=LINE, va="center"); ax.text(3.6, y, b, fontsize=13.5, color=INK, va="center", weight="bold" if k == 0 else "normal", linespacing=1.25); ax.text(7.1, y, c_, fontsize=13.5, color=INK, va="center", weight="bold" if k == 0 else "normal", linespacing=1.25)
    ax.plot([0, 10], [y - .52] * 2, color="#d5dce2", lw=1); y -= 1.04
fig.savefig(HERE.parent / "roller-or-bump.png", facecolor="white")
