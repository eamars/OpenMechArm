"""The pictures of the page: the wedge ring unrolled beside today's lock, its two views with sizes, and how others pull. python docs/developments_plans/ADR-021-simpler_tool_changer/research/scripts/pictures.py"""

import math
import sys
from pathlib import Path

import matplotlib
import numpy as np
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wedge_ring as W

OUT = Path(__file__).resolve().parent.parent
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "hatch.linewidth": .5})
INK, SOFT = "#23303b", "#5d6b76"
ALU, TOOL, RING, HARD, SPRING, BACK = "#c9d6e2", "#cfe3cd", "#f2a65a", "#55606b", "#b9574b", "#e8e4dc"
R = W.AT
STOP = 316.7                                # the flange's rest that stops the open ring by a lever's neck
arc = lambda a: math.radians(a) * R


def box(ax, x0, x1, z0, z1, c, **k):
    ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, fc=c, ec=INK, lw=.9, **k))


def poly(ax, pts, c, **k):
    ax.add_patch(Polygon(pts, closed=True, fc=c, ec=INK, lw=.9, **k))


def ball(ax, x, z, d, c=HARD, **k):
    ax.add_patch(Circle((x, z), d / 2, fc=c, ec=INK, lw=.9, **k))


def arrow(ax, a, b, c=INK, lw=1.6, style="-|>", **k):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=12, color=c, lw=lw, shrinkA=0, shrinkB=0, **k))


def note(ax, text, at, to=None, c=INK, ha="left", va="center", size=9.5, **k):
    if to is None:
        ax.text(*at, text, color=c, ha=ha, va=va, fontsize=size, **k)
    else:
        ax.annotate(text, xy=to, xytext=at, color=c, ha=ha, va=va, fontsize=size, arrowprops=dict(arrowstyle="-", color=SOFT, lw=.8, shrinkA=1, shrinkB=0), **k)


def bare(ax):
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------- the lock unrolled along the circle on which heads, balls and rollers stand

def seat(ax, x, wall_front, face, front):
    """A ball of the tool on its two rollers, cut across the rollers."""
    box(ax, x - 7.95, x + 7.95, wall_front - 3.5, wall_front, "white")
    z = wall_front - 3.5 + 3
    box(ax, x - 8.6, x + 8.6, face, face + 2.9, "white")
    for s in (-1, 1):
        ball(ax, x + s * 4.95, z, 6)
    ball(ax, x, z + 4.95, 8)


def screw(ax, x, under, face, front, washer):
    box(ax, x - 4.5, x + 4.5, under - 4, under, HARD)
    box(ax, x - 2.5, x + 2.5, under, under + 10, HARD)
    if washer:
        box(ax, x - 4.5, x + 4.5, face - .8, face, "#9aa5af")
    box(ax, x - 2, x + 2, under + 10, front - 1, HARD)


def wedge(ax, turned, gives=0.0):
    x0, x1 = arc(20), arc(150)
    back, front, face, tool = 9.2, 14.8, 15.1, 23.1
    box(ax, x0, x1, back, front, ALU)
    box(ax, x0, x1, face, tool, TOOL)
    box(ax, arc(53) - 5.25, arc(53) + 5.25, back, front, "white")
    seat(ax, arc(93), front, face, tool)
    box(ax, arc(116) - 2, arc(116) + 2, back, back + 3.2, "white")
    ball(ax, arc(116), back - .8 + 2, 4)
    low = 4.3 if turned > 10 else back - 4.6
    up = lambda a: low + 4.6 - min(W.GROOVE, max(0.0, (a - turned - (116 - 30)) * .0415))     # ring's front over the flange's angle a
    # the ring in two pieces, either side of the keyhole
    left = [(x0, low), (arc(53 - 31 + turned) - 2.9, low), (arc(53 - 31 + turned) - 2.9, low + 4.6), (x0, low + 4.6)]
    if arc(53 - 31 + turned) - 2.9 > x0:
        poly(ax, left, RING)
    start = arc(53 + turned) + 5.25
    a0, a1 = 116 - 33 + turned, 116 + 5 + turned
    pts = [(start, low), (x1, low), (x1, low + 4.6), (arc(min(a1, 149.5)), low + 4.6)]
    steps = [a0 + (a1 - a0) * i / 60 for i in range(61)][::-1]
    pts += [(arc(a), up(a)) for a in steps if a < 149.5] + [(arc(a0), low + 4.6), (start, low + 4.6)]
    poly(ax, pts, RING)
    # behind the slot one sees the ring's rim
    ax.add_patch(Rectangle((max(x0, arc(53 - 31 + turned) - 2.9), low), start - max(x0, arc(53 - 31 + turned) - 2.9), 4.6, fc=RING, ec="none", alpha=.28))
    screw(ax, arc(53), 4.3, face, tool, True)
    box(ax, arc(116 + turned) - 2.55, arc(116 + turned) + 2.55, low + 4.6 - W.GROOVE - 2.2, low + 4.6 - W.GROOVE, "#8f5bd0") if 116 + turned < 146 else None
    return x0, x1


def today(ax):
    x0, x1 = arc(20), arc(150)
    back, front, face, tool = 8.4, 14.0, 14.3, 22.3
    box(ax, x0, x1, back, front, ALU)
    box(ax, x0, x1, face, tool, TOOL)
    box(ax, arc(53) - 5.25, arc(53) + 5.25, back, front, "white")
    seat(ax, arc(93), front, face, tool)
    ring = 4.3 - .2, 4.3 - .2 + 3
    head = arc(53)
    edge = 5.7                              # the seat's edge, from the head's middle; the way of the ramp and the keyhole beyond it
    pts = [(x0, ring[0]), (head - edge, ring[0]), (head - edge, ring[0] + .2), (head + edge, ring[0] + .2), (head + edge, ring[0]), (head + 7.1, ring[0]), (head + 12.9, ring[0] + .87),
           (arc(83) - 5.25, ring[0] + .87), (arc(83) - 5.25, ring[1]), (x0, ring[1])]
    poly(ax, pts, RING)
    poly(ax, [(arc(83) + 5.25, ring[0]), (x1, ring[0]), (x1, ring[1]), (arc(83) + 5.25, ring[1])], RING)
    ax.add_patch(Rectangle((arc(83) - 5.25, ring[0]), 10.5, 3, fc=RING, ec="none", alpha=.28))
    box(ax, arc(116) - 3.3, arc(116) + 3.3, ring[0], ring[1], "white")
    box(ax, arc(116) - 3, arc(116) + 3, 3.6, back, ALU)
    box(ax, arc(116) - 4.5, arc(116) + 4.5, 2.8, 3.6, "#9aa5af")
    box(ax, arc(116) - 2.75, arc(116) + 2.75, 0, 2.8, HARD)
    for i in range(3):
        z = ring[1] + .02 + i * .42
        for s in (-1, 1):
            poly(ax, [(arc(116) + s * 3.1, z + .25), (arc(116) + s * 6.25, z), (arc(116) + s * 6.25, z + .3), (arc(116) + s * 3.1, z + .55)], SPRING)
    screw(ax, head, 4.3, face, tool, False)
    return x0, x1


def lock():
    fig, axes = plt.subplots(3, 1, figsize=(11.6, 10.1))
    for ax in axes:
        bare(ax)
        ax.set_ylim(-4.6, 28.5)
        ax.set_xlim(arc(20) - 21, arc(150) + 23)
    ax = axes[0]
    today(ax)
    note(ax, "TODAY, SHUT", (arc(20) - 20, 27), size=12, weight="bold")
    note(ax, "the lock cut along the circle of 34 mm and laid flat", (arc(20) + 8, 27), c=SOFT)
    note(ax, "tool plate", (arc(20) - 20, 18.3)); note(ax, "tool flange,\nits wall", (arc(20) - 20, 11.2)); note(ax, "lock ring", (arc(20) - 20, 5.6))
    note(ax, "ball on two rollers:\nplaces the tool", (arc(150) + 2, 19.5), (arc(93) + 4, 18.6))
    note(ax, "three of nine\ndisc springs push", (arc(150) + 2, 11.6), (arc(116) + 6.2, 7.6))
    note(ax, "post, with a screw\nand a wide washer", (arc(150) + 2, 2.2), (arc(116) + 3, 1.6))
    note(ax, "a step of 0.2 mm is the latch", (arc(62), -3.2), (arc(53) + 5.9, 4.15), ha="left")
    note(ax, "shoulder screw\nof the tool", (arc(20) - 20, -1.6), (arc(53) - 4.5, 2))
    ax = axes[1]
    wedge(ax, 0)
    note(ax, "WEDGE RING, OPEN", (arc(20) - 20, 27), size=12, weight="bold")
    note(ax, "a head goes through\nits keyhole", (arc(20) - 20, -2.6), (arc(53) - 4.5, 2.5))
    note(ax, "roller 4 x 10,\nglued into the wall", (arc(150) + 2, 13.6), (arc(116) + 1.9, 10.8))
    note(ax, "magnet, holds the ring\nto the roller while it is open", (arc(150) + 2, 1.2), (arc(116) + 2.4, 6.7))
    note(ax, "ramp of 4 degrees", (arc(84), -1.2), (arc(97), 8.9))
    ax = axes[2]
    wedge(ax, 21)
    note(ax, "WEDGE RING, SHUT", (arc(20) - 20, 27), size=12, weight="bold")
    arrow(ax, (arc(74), -1.4), (arc(104), -1.4), c="#b5541c", lw=2.4)
    note(ax, "J6 turns until the torque it was asked for is reached,\nmostly after some 21 degrees; a holder keeps the ring still", (arc(75), -3.6), c="#b5541c")
    note(ax, "the ramp runs up on the roller\nand presses the ring back,\nagainst the three heads:\n510 to 1230 N in all", (arc(150) + 2, 5.4), (arc(116) + .6, 8.42))
    note(ax, "the ring bends by about 0.1 mm:\nit is the spring", (arc(20) - 20, -2.9), (arc(100), 4.3))
    note(ax, "washer M4 under\nthe shoulder", (arc(20) - 20, 14.7), (arc(53) - 4.4, 14.7))
    arrow(ax, (arc(53), 25.6), (arc(53), 21.6), c="#1f6f43", lw=2.4)
    note(ax, "the tool is pulled on", (arc(53) + 1.2, 25.2), c="#1f6f43")
    fig.subplots_adjust(0, 0, 1, 1, hspace=0)
    fig.savefig(OUT / "lock-unrolled.png", dpi=125, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- views with sizes

def at(r, a):
    return -r * math.sin(math.radians(a)), r * math.cos(math.radians(a))         # up is 0, larger angles to the left, seen from the tool


def ringed(turned):
    """The ring's outline as seen from the tool, as a list of paths: outside, bore, keyholes."""
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    body = Point(0, 0).buffer(W.OUTSIDE / 2, 128)
    for a in W.LEVERS:
        body = unary_union([body, LineString([at(30, a + turned), at(W.LEVER_R - W.LEVER_W / 2, a + turned)]).buffer(W.LEVER_W / 2, 32)])
    body = body.difference(Point(0, 0).buffer(W.BORE / 2, 128))
    out, first, last = W.BAY
    body = body.difference(Polygon([(0, 0)] + [at(out, a + turned) for a in np.linspace(first, last, 12)]))
    for a in W.HEADS:
        way = Point(*at(R, a + turned)).buffer(W.WAY / 2, 48)
        neck = LineString([at(R, a + turned - i) for i in range(0, 32)]).buffer(W.NECK / 2, 24)
        body = body.difference(unary_union([way, neck]))
    grooves = []
    for a in W.ROLLERS:
        inner = [at(28.7, a + turned - i) for i in range(-5, 31)]
        outer = [at(39.4, a + turned - i) for i in range(-5, 31)]
        grooves.append(inner + outer[::-1])
    return body, grooves


def fill(ax, shape, **k):
    from matplotlib.path import Path as P
    from matplotlib.patches import PathPatch
    pts, codes = [], []
    for loop in (shape.exterior, *shape.interiors):
        c = list(loop.coords)
        pts += c
        codes += [P.MOVETO] + [P.LINETO] * (len(c) - 2) + [P.CLOSEPOLY]
    ax.add_patch(PathPatch(P(pts, codes), **k))


def size(ax, a, b, text, off=(0, 0), **k):
    ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<->", color=SOFT, lw=.9, shrinkA=0, shrinkB=0))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, color=INK, fontsize=9.5, **k)


def views():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7.6), gridspec_kw=dict(width_ratios=(1, 1)))
    # front view, seen from the tool, ring shut by 21 degrees
    bare(ax)
    ax.set_xlim(-80, 80); ax.set_ylim(-73, 76)
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    ear = lambda a, r0, r1, wide: LineString([at(r0, a), at(r1, a)]).buffer(wide / 2, cap_style=2)
    wall = unary_union([Point(0, 0).buffer(41, 128), ear(69, 30, 48, 22), *(ear(a, 30, 47, 9) for a in (19.4, 199.4, STOP))])
    ax.plot(*wall.exterior.xy, color=INK, lw=1.1, ls=(0, (6, 3)))
    body, grooves = ringed(21)
    lever = LineString([at(42, 0), at(W.LEVER_R - W.LEVER_W / 2, 0)]).buffer(W.LEVER_W / 2, 32)
    fill(ax, body, fc=RING, ec=INK, lw=1.1, alpha=.95)
    fill(ax, ear(STOP, 43, 47, 9), fc=ALU, ec=INK, lw=1.2)
    for a in W.LEVERS:                      # where the lever ends stand with the ring open
        ghost = LineString([at(42.5, a), at(W.LEVER_R - W.LEVER_W / 2, a)]).buffer(W.LEVER_W / 2, 32).difference(Point(0, 0).buffer(42.2, 128))
        ax.plot(*ghost.exterior.xy, color="#b5541c", lw=1, ls=(0, (2, 2)))
    for g in grooves:
        ax.add_patch(Polygon(g, closed=True, fc="#e08a35", ec=INK, lw=.6))
    ax.add_patch(Circle((0, 0), 26.5, fc=ALU, ec=INK, lw=1))
    ax.add_patch(Circle((0, 0), 16.5, fc="white", ec=INK, lw=.8))
    ax.text(-3, -5, "contacts,\nwires", ha="center", va="center", color=SOFT, fontsize=9)
    fill(ax, ear(10, 15.6, 26.3, 12.8), fc="#e9edf1", ec=INK, lw=.8)
    ax.text(*at(21, 10), "switch", ha="center", va="center", color=INK, fontsize=7.5, rotation=10)
    for a in W.HEADS:
        ax.add_patch(Circle(at(R, a), 4.5, fc=HARD, ec=INK, lw=.9)); ax.add_patch(Circle(at(R, a), 2.5, fc="#7d8893", ec=INK, lw=.7))
    def roller(a, r, off, long, thick, **k):
        c = at(r, a); t = (math.cos(math.radians(a)), math.sin(math.radians(a))); n = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
        ax.add_patch(Polygon([(c[0] + off * t[0] + u * long / 2 * n[0] + v * thick / 2 * t[0], c[1] + off * t[1] + u * long / 2 * n[1] + v * thick / 2 * t[1]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], closed=True, **k))
    for a in W.BALLS:
        ax.add_patch(Circle(at(R, a), 4, fc="white", ec=HARD, lw=1.6))
        for s in (-1, 1):
            roller(a, 33.2, s * 4.95, 10, 6, fc="none", ec=HARD, lw=1, ls=(0, (3, 2)))
    for a in W.ROLLERS:
        roller(a, R, 0, 10, 4, fc=HARD, ec=INK, lw=.9)
    for a in W.LEVERS:                      # the holder's studs, 10 thick, 2.3 of air to a lever end
        c, s = math.cos(math.radians(a + 21)), math.sin(math.radians(a + 21))
        for off in (-11.9, 11.9):
            fill(ax, LineString([(-r * s + off * c, r * c + off * s) for r in (54.2, 62)]).buffer(5, 32), fc=BACK, ec=INK, lw=.9)
    note(ax, "Seen from the tool, ring shut", (-79, 73), size=12, weight="bold")
    note(ax, "two studs of a holder keep\na lever end while J6 turns", (-79, 62), (-7.6, 63))
    note(ax, "their place on the flange\nwhile the ring is open", (42, 67), (at(53, W.LEVERS[0])[0] + 4.2, at(53, W.LEVERS[0])[1] + 2.5), c="#b5541c")
    note(ax, "stop of the open ring:\none rest of the flange,\nthicker at its back", (48, 43), (at(46, STOP)[0] + 3.5, at(46, STOP)[1] - 1.5))
    note(ax, "head of the tool's\nscrew, 9 wide, at\n53, 168 and 293", (52, 17), (at(R, 293)[0] + 4.2, at(R, 293)[1] - 1))
    note(ax, "groove with the ramp", (43, -34), (at(37, 253)[0] + 1, at(37, 253)[1] - 1))
    note(ax, "ball on two rollers\n6 x 10, at 93, 213\nand 333 degrees", (-79, -14), (at(R, 93)[0] - 4, at(R, 93)[1]))
    note(ax, "roller 4 x 10, at\n116, 236 and 356", (-79, -36), (at(R, 116)[0] - 3, at(R, 116)[1] - 3))
    note(ax, "ring 84 across,\nbore 53.4", (-79, -58), (at(41.8, 150)[0], at(41.8, 150)[1]))
    note(ax, "wall of the flange,\n82 across, with\nthe camera's ear", (-79, 37), (at(47.5, 60)[0], at(47.5, 60)[1]))
    note(ax, "rest for a hand,\none of two", (38, -58), (at(45, 199.4)[0] + 3.5, at(45, 199.4)[1]))
    size(ax, (0, 0), at(34, 293), "")
    ax.text(14, 9.2, "34", fontsize=9.5, color=INK)
    # section through a head on the left and a roller on the right, heights from J6's output
    bare(bx)
    bx.set_xlim(-66, 86); bx.set_ylim(-10, 64)
    s = 1.9                                 # heights are drawn larger, or nothing could be read
    z = lambda v: v * s
    def b(x0, x1, z0, z1, c, **k):
        bx.add_patch(Rectangle((x0, z(z0)), x1 - x0, z(z1) - z(z0), fc=c, ec=INK, lw=.9, **k))
    b(-41, -26.5, 9.2, 14.8, ALU); b(26.5, 41, 9.2, 14.8, ALU)
    b(-26.5, -16.5, 0, 14.8, ALU); b(16.5, 26.5, 0, 14.8, ALU); b(-16.5, 16.5, 0, 3, ALU)
    b(-34 - 5.25, -34 + 5.25, 9.2, 14.8, "white")
    b(-40.5, -15.75, 15.1, 23.1, TOOL); b(15.75, 40.5, 15.1, 23.1, TOOL)
    b(-20, 20, 15.1, 17.1, "#7fae83")
    b(-42, -34 - 2.9, 4.3, 8.9, RING); b(-34 + 2.9, -26.8, 4.3, 8.9, RING)
    bx.add_patch(Polygon([(26.8, z(4.3)), (42, z(4.3)), (42, z(8.9)), (39.8, z(8.9)), (39.8, z(8.4)), (28.5, z(8.4)), (28.5, z(8.9)), (26.8, z(8.9))], closed=True, fc=RING, ec=INK, lw=.9))
    b(29, 39, 8.4, 12.4, HARD)
    b(-38.5, -29.5, .3, 4.3, HARD); b(-36.5, -31.5, 4.3, 14.3, HARD); b(-36, -32, 14.3, 22.1, HARD); b(-38.5, -29.5, 14.3, 15.1, "#9aa5af")
    b(-14, 14, 8.0, 9.2, "#7fae83")
    for x in (-8, -3, 3, 8):
        b(x - .9, x + .9, 9.2, 15.1, "#d7b24c")
    bx.add_patch(Rectangle((-41, z(-3.4)), 82, z(3.2), fc=BACK, ec=INK, lw=.9))
    bx.text(0, z(-1.8), "J6", ha="center", va="center", fontsize=10)
    note(bx, "Cut through a head (left) and a roller (right)", (-65, 60), size=12, weight="bold")
    note(bx, "heights drawn 1.9 times too large; numbers are mm over J6's output", (-65, 56.4), c=SOFT)
    note(bx, "tool plate,\nas today", (-65, z(19.5)), (-40.5, z(19.5)))
    note(bx, "washer M4", (-65, z(14.7)), (-38.5, z(14.7)))
    note(bx, "shoulder screw\n5 x 10, M4", (-65, z(10.7)), (-36.5, z(11.8)))
    note(bx, "ring 4.6 thick", (-65, z(6.2)), (-42, z(6.6)))
    note(bx, "its head", (-65, z(2.2)), (-38.5, z(2.2)))
    for v, t in ((0, "0"), (4.3, "4.3 back of the ring"), (8.4, "8.4 roller"), (9.2, "9.2 back of the wall"), (12.4, "12.4 floor of its slot"), (14.8, "14.8 front of the flange"), (15.1, ""), (23.1, "23.1 front of the tool plate")):
        bx.plot([42.5, 47], [z(v), z(v)], color=SOFT, lw=.8)
        dy = {8.4: -.7, 9.2: .9, 14.8: -.6}.get(v, 0)
        bx.text(48, z(v) + dy, t, va="center", fontsize=9.5, color=INK)
    bx.text(48, z(15.1) + 1.5, "15.1 back of the tool plate", va="center", fontsize=9.5, color=INK)
    note(bx, "contact board, spring pins and pads as today, 0.8 higher", (0, z(25.6)), (0, z(16.2)), ha="center")
    fig.subplots_adjust(.01, .01, .99, .99, wspace=.02)
    fig.savefig(OUT / "wedge-ring.png", dpi=125, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- how others pull

def others():
    fig, axes = plt.subplots(1, 4, figsize=(16.4, 5.3))
    for ax, title in zip(axes, ("WINGMAN: a slide in a notch", "ATI: balls on a cone", "Jubilee: a pin on a helix", "Wedge ring: a ramp on a roller")):
        bare(ax)
        ax.set_xlim(0, 40); ax.set_ylim(-3, 48)
        ax.text(20, 46, title, ha="center", fontsize=12, weight="bold", color=INK)
    red, green = "#b5541c", "#1f6f43"
    ax = axes[0]                            # stud with a two-step notch, slide pushed in from the right
    box(ax, 4, 36, 31, 38, ALU); ax.text(6, 34.5, "arm", va="center", fontsize=9.5)
    poly(ax, [(12, 31), (12, 12), (22, 12), (22, 17), (17.6, 17.4), (15.6, 19.4), (15.6, 23), (22, 23), (22, 31)], HARD)
    poly(ax, [(4, 30.6), (4, 8), (11.7, 8), (11.7, 30.6)], TOOL); poly(ax, [(22.3, 30.6), (22.3, 23.3), (36, 23.3), (36, 30.6)], TOOL); poly(ax, [(22.3, 16.2), (22.3, 8), (36, 8), (36, 16.2)], TOOL)
    ax.text(6, 10.2, "tool", va="center", fontsize=9.5)
    poly(ax, [(34, 16.6), (19.4, 17.3), (16.2, 20.4), (16.2, 22.6), (34, 22.6)], RING)
    arrow(ax, (35.6, 19.6), (30.4, 19.6), c=red, lw=2.2)
    note(ax, "45 degrees catches,\nthen 3 degrees pull tight", (12, 3.0), (18.4, 17.2), size=9.5)
    ax = axes[1]                            # piston cone, ball, race in the tool
    box(ax, 2, 38, 34, 40, ALU); ax.text(4, 37, "arm", va="center", fontsize=9.5)
    for s in (-1, 1):
        m = lambda x: 20 + s * x
        poly(ax, [(m(11), 34), (m(11), 27), (m(8), 27), (m(8), 34)], ALU); poly(ax, [(m(11), 20.6), (m(11), 14), (m(8), 14), (m(8), 20.6)], ALU)
        poly(ax, [(m(11.4), 33.6), (m(18), 33.6), (m(18), 10), (m(11.4), 10), (m(11.4), 19.6), (m(14.2), 22.4), (m(11.4), 26.2)], TOOL)
        ball(ax, m(9.7), 23.8, 6.2)
    poly(ax, [(17.5, 34), (17.5, 27), (13.4, 25.6), (12.4, 21.6), (13.6, 18), (26.4, 18), (27.6, 21.6), (26.6, 25.6), (22.5, 27), (22.5, 34)], RING)
    arrow(ax, (20, 13), (20, 17.6), c=red, lw=2.2)
    ax.text(33, 12, "tool", va="center", fontsize=9.5)
    note(ax, "air drives a cone up. It spreads the balls,\nthey draw the tool's hard race in", (1, 4.6), size=9.5)
    ax = axes[2]                            # T-bar on a helix, driven through a spring
    box(ax, 3, 37, 31, 37, ALU); ax.text(5, 34, "carriage", va="center", fontsize=9.5)
    box(ax, 3, 37, 24, 28, TOOL); ax.text(5, 26, "tool", va="center", fontsize=9.5)
    poly(ax, [(8, 24), (18.2, 24), (18.2, 20.9), (8, 22.8)], "#f7f4ea"); poly(ax, [(21.8, 24), (32, 24), (32, 19.2), (21.8, 21.1)], "#f7f4ea")
    box(ax, 18.6, 21.4, 17.2, 41.6, HARD); box(ax, 11.6, 28.4, 17.2, 20, HARD)
    ax.add_patch(Arc((20, 41), 17, 5, theta1=200, theta2=520, color=red, lw=2)); arrow(ax, (27.6, 42.6), (25.0, 43.3), c=red, lw=2)
    note(ax, "a plastic disc with a helix, on every\ntool: the cheap half wears", (1, 8), (11, 22.6), size=9.5)
    note(ax, "a spring in the drive says how tight", (1, 2.2), size=9.5)
    ax = axes[3]
    box(ax, 3, 37, 30, 37, TOOL); ax.text(5, 33.5, "tool", va="center", fontsize=9.5)
    box(ax, 3, 37, 21.5, 29, ALU); ax.text(5, 25.3, "arm", va="center", fontsize=9.5)
    box(ax, 9.5, 18.5, 21.5, 29, "white")
    ball(ax, 28, 22.4, 5)
    poly(ax, [(3, 13.2), (11.1, 13.2), (11.1, 19.6), (3, 19.6)], RING); poly(ax, [(16.9, 13.2), (37, 13.2), (37, 17.9), (22, 20.6), (16.9, 20.6)], RING)
    ax.add_patch(Rectangle((11.1, 13.2), 5.8, 7, fc=RING, ec="none", alpha=.28))
    box(ax, 9.4, 18.6, 9.4, 13.2, HARD); box(ax, 12, 16, 13.2, 35.5, HARD)
    arrow(ax, (24, 10.6), (34, 10.6), c=red, lw=2.2)
    note(ax, "J6 turns, a holder keeps the ring still:\n4 degrees on a roller. The ring itself\nis the spring, J6 feels how tight", (3, 3.6), size=9.5)
    fig.subplots_adjust(0, 0, 1, 1, wspace=0)
    fig.savefig(OUT / "how-they-pull.png", dpi=115, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    lock()
    others()
    views()
