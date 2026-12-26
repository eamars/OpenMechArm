"""Where each numbered contact of lock_contacts.py is: the mount seen from the tool, and three cuts through it side by side. Sizes are dims.py's.

Run:  python CAD/lock_picture.py        writes docs/pictures/lock/contacts.png
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

import lock_contacts as C  # noqa: E402

D, T = C.D, C.T
AT = D.MOUNT_AT
ALU, STEEL, HARD, HOLDER, GOLD = "#c9d3dc", "#6f7f8f", "#39434d", "#e6d9bf", "#d9a400"


def at(r, angle):
    """A place on the flange as dims.py counts its angles, from up, seen from the tool."""
    return -r * math.sin(math.radians(angle)), r * math.cos(math.radians(angle))


def tag(ax, xy, text, to=None, size=9):
    """A number in a small disc, with a line to the place it means."""
    if to is not None:
        ax.plot([xy[0], to[0]], [xy[1], to[1]], color="black", lw=0.6, zorder=8)
    ax.text(*xy, text, ha="center", va="center", fontsize=size, zorder=9, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.7))


def plan(ax):
    ax.set_title("Seen from the tool: where things stand round the mount", fontsize=11)
    ax.add_patch(Circle((0, 0), AT + D.TOOL_LOBE + D.HOLDER_AIR, fc="white", ec="#8a7a55", lw=1.0, ls="--"))          # its recess
    ax.add_patch(Circle((0, 0), D.RING_D / 2, fc=STEEL, ec="black", lw=0.6))
    for a in D.RING_LEVERS:
        x, y = at(1, a)
        n = (-y, x)
        r0, r1, w = D.RING_D / 2 - 2, D.RING_LEVER[0] - D.RING_LEVER[1] / 2, D.RING_LEVER[1] / 2
        ax.add_patch(Polygon([(x * r0 + n[0] * w, y * r0 + n[1] * w), (x * r1 + n[0] * w, y * r1 + n[1] * w), (x * r1 - n[0] * w, y * r1 - n[1] * w), (x * r0 - n[0] * w, y * r0 - n[1] * w)],
                             fc=STEEL, ec="black", lw=0.6))
        ax.add_patch(Circle((x * r1, y * r1), w, fc=STEEL, ec="black", lw=0.6))
        for side in (-1, 1):                                                                                         # the holder's studs beside it
            for r in (D.HOLDER_STUDS[0], D.HOLDER_STUDS[2]):
                ax.add_patch(Circle((x * r + n[0] * side * D.HOLDER_STUDS[1], y * r + n[1] * side * D.HOLDER_STUDS[1]), D.HOLDER_STUD / 2, fc=HOLDER, ec="#8a7a55", lw=0.8))
    ax.add_patch(Circle((0, 0), D.FLANGE_D / 2, fc=ALU, ec="black", lw=0.6, alpha=0.75))
    ax.add_patch(Circle((0, 0), D.TOOL_PLATE_D / 2, fc="none", ec="#445", lw=0.8, ls=":"))
    for a in [*D.MOUNT_SEATS, *D.MOUNT_STUDS, *D.TOOL_RESTS]:
        ax.add_patch(Circle(at(AT, a), D.TOOL_LOBE, fc="none", ec="#445", lw=0.8, ls=":"))
    ax.add_patch(Circle((0, 0), D.FLANGE_HUB / 2, fc="none", ec="black", lw=0.6))
    for a in D.MOUNT_SPRINGS:
        ax.add_patch(Circle(at(AT, a), T.SPRING[0] / 2, fc="#b9c0c7", ec="black", lw=0.6))
        ax.add_patch(Circle(at(AT, a), D.SPRING_POST / 2, fc=ALU, ec="black", lw=0.6))
    for a in D.MOUNT_STUDS:
        ax.add_patch(Circle(at(AT, a), D.STUD_HEAD / 2, fc=HARD, ec="black", lw=0.6))
        ax.add_patch(Circle(at(AT, a), D.STUD / 2, fc="#7b8894", ec="black", lw=0.4))
    for a in D.MOUNT_SEATS:
        x, y = at(1, a)
        n = (-y, x)
        off, half = (D.BALL + D.SEAT_PIN) / 2 * math.cos(math.radians(45)), D.SEAT_PIN_LONG / 2
        for side in (-1, 1):
            mid = (x * D.SEAT_PIN_AT + n[0] * side * off, y * D.SEAT_PIN_AT + n[1] * side * off)
            corners = [(mid[0] + x * i * half + n[0] * j * D.SEAT_PIN / 2, mid[1] + y * i * half + n[1] * j * D.SEAT_PIN / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            ax.add_patch(Polygon(corners, fc=HARD, ec="black", lw=0.4))
        ax.add_patch(Circle(at(AT, a), D.BALL / 2, fc="white", ec="black", lw=0.8))
    ax.add_patch(Rectangle((-9, -6), 18, 12, fc=GOLD, ec="black", lw=0.6))
    ax.add_patch(Circle(at(D.RING_BORE / 2 - 2, D.SWITCH_AT), 2.2, fc="#2c6fb3", ec="black", lw=0.5))
    for a in (0, 90, 180, 270):
        ax.text(*at(72 if a in (0, 180) else 86, a), f"{a}°", ha="center", va="center", fontsize=8, color="#555")
    stud, seat, spring = D.MOUNT_STUDS[2], D.MOUNT_SEATS[0], D.MOUNT_SPRINGS[1]
    tag(ax, at(74, stud - 14), "4 5 6 11 13 17", at(AT + 4, stud))
    tag(ax, at(72, seat + 2), "1 2 3", at(AT + 3, seat))
    tag(ax, at(74, spring + 8), "7 8 10 12 22", at(AT + 5, spring))
    tag(ax, at(12, 135), "9", at(D.FLANGE_HUB / 2, 135))
    tag(ax, at(70, 24), "14", at(D.HOLDER_STUDS[0], 12))
    tag(ax, at(70, 204), "14", at(D.HOLDER_STUDS[0], 192))
    tag(ax, at(60, 150), "15 16", at(AT + D.TOOL_LOBE, D.MOUNT_STUDS[1]))
    tag(ax, (0, -14), "19 20", (0, -5))
    tag(ax, at(15, 40), "21", at(D.RING_BORE / 2 - 2, D.SWITCH_AT))
    tag(ax, at(58, 262), "23", at(D.RING_D / 2 - 1, 262))
    ax.text(0, -100, "grey: the lock ring with its two lever ends    light: the tool flange    dotted: the tool plate and its lobes\n"
                     "sand: the four studs of a tool's holder, and its recess (dashed)    dark: shoulder screws and rollers    white: balls\n"
                     "yellow: pins and pads    blue: the switch", ha="center", va="top", fontsize=8)
    ax.set_xlim(-96, 96), ax.set_ylim(-118, 80), ax.set_aspect("equal"), ax.axis("off")


def cuts(ax):
    ax.set_title("Three cuts, side by side, the arm above and the holder below. Millimetres from J6's output", fontsize=11)
    face, front, wall, back = T.FACE, D.FLANGE, D.FLANGE_WALL, C.lock_ring.BACK
    plate, floor = face + D.TOOL_PLATE, face + D.TOOL_PLATE
    box = lambda x, y0, w, y1, colour, **more: ax.add_patch(Rectangle((x, y0), w, y1 - y0, fc=colour, ec="black", lw=0.5, **more))

    # ---- through a shoulder screw, along a line from the axis outwards; the holder's stud is drawn as if a lever end stood here
    ax.text(40, -6, "through a shoulder screw", ha="center", fontsize=9)
    box(20, -3, 6.5, 0, "#9aa5ae"), ax.text(23.2, -1.5, "J6", ha="center", va="center", fontsize=7)
    box(20, 0, D.FLANGE_HUB / 2 - 20, front, ALU)
    box(D.FLANGE_HUB / 2, wall, AT - D.STUD_WAY / 2 - D.FLANGE_HUB / 2, front, ALU), box(AT + D.STUD_WAY / 2, wall, D.FLANGE_D / 2 - AT - D.STUD_WAY / 2, front, ALU)
    box(D.RING_BORE / 2, back + D.RING_SEAT, AT - D.RING_NECK / 2 - D.RING_BORE / 2, back + D.RING, STEEL)
    box(AT + D.RING_NECK / 2, back + D.RING_SEAT, D.RING_LEVER[0] - AT - D.RING_NECK / 2, back + D.RING, STEEL)
    box(AT - D.STUD_HEAD / 2, face - D.STUD_LONG - D.STUD_HEAD_HIGH, D.STUD_HEAD, face - D.STUD_LONG, HARD)
    box(20, face, AT + D.TOOL_LOBE - 20, plate, "#dfe6ec")
    box(AT - D.STUD / 2, face - D.STUD_LONG, D.STUD, face, HARD), box(AT - C.M4 / 2, face, C.M4, face + 6, HARD)
    recess, lead = AT + D.TOOL_LOBE + D.HOLDER_AIR, D.HOLDER_LEAD
    ax.add_patch(Polygon([(20, floor), (recess, floor), (recess, floor - D.HOLDER_WALL + lead), (recess + lead, floor - D.HOLDER_WALL), (70, floor - D.HOLDER_WALL), (70, floor + D.HOLDER_FLOOR),
                          (20, floor + D.HOLDER_FLOOR)], fc=HOLDER, ec="black", lw=0.5))
    box(D.HOLDER_STUDS[0] + 1.6, face - D.HOLDER_STUD_TOP, D.HOLDER_STUD, floor - D.HOLDER_WALL, HOLDER, ls="--")
    tag(ax, (47, 1.5), "4 5 6", (AT + D.STUD_HEAD / 2 - 0.8, back + D.RING_SEAT))
    tag(ax, (24, 9.5), "11", (AT - D.STUD / 2, back + D.RING / 2 + 0.3))
    tag(ax, (26, 17.0), "13", (AT - D.STUD / 2 + 0.2, face))
    tag(ax, (47, 11.0), "17", (AT + D.STUD_WAY / 2, front - 0.3))
    tag(ax, (64, 2.0), "14", (D.HOLDER_STUDS[0] + 1.6, back + D.RING / 2))
    tag(ax, (50, 16.5), "16", (recess, floor - 0.5))
    tag(ax, (36, 29.0), "15", (36, floor))
    tag(ax, (62, 14.0), "18", (60, floor - D.HOLDER_WALL))
    tag(ax, (22.5, 5.6), "9", (D.RING_BORE / 2, back + D.RING / 2 + 0.2))
    tag(ax, (58, 9.5), "23", (48, back + D.RING / 2 + 0.2))

    # ---- through a spring stack, the same way
    o = 62
    ax.text(o + 33, -6, "through a spring stack", ha="center", fontsize=9)
    box(o + 20, 0, D.FLANGE_HUB / 2 - 20, front, ALU), box(o + D.FLANGE_HUB / 2, wall, D.FLANGE_D / 2 - D.FLANGE_HUB / 2, front, ALU)
    box(o + AT - D.SPRING_POST / 2, D.SPRING_POST_END, D.SPRING_POST, wall, ALU)
    box(o + AT - C.WASHER / 2, D.SPRING_POST_END - 0.8, C.WASHER, D.SPRING_POST_END, "#aab3bb"), box(o + AT - 2.75, D.SPRING_POST_END - 3.8, 5.5, D.SPRING_POST_END - 0.8, HARD)
    box(o + D.RING_BORE / 2, back, AT - D.SPRING_SLOT / 2 - D.RING_BORE / 2, back + D.RING, STEEL), box(o + AT + D.SPRING_SLOT / 2, back, D.RING_D / 2 - AT - D.SPRING_SLOT / 2, back + D.RING, STEEL)
    out, inside, high = T.SPRING[0] / 2, T.SPRING[1] / 2, T.LOCKED / D.SPRINGS
    for k in range(D.SPRINGS):                                              # the first with its wide rim away from the flange, the next the other way round
        top, low = wall - k * high, wall - (k + 1) * high
        a, b = (top, low) if k % 2 == 0 else (low, top)
        for side in (-1, 1):
            ax.plot([o + AT + side * inside, o + AT + side * out], [a, b], color="black", lw=1.6)
    tag(ax, (o + 46, 2.0), "7", (o + AT + out, back + D.RING))
    tag(ax, (o + 46, 11.5), "8", (o + AT + inside, wall - 0.1))
    tag(ax, (o + 22.5, 3.0), "10", (o + AT - D.SPRING_POST / 2, back + D.RING / 2))
    tag(ax, (o + 40, -1.5), "12", (o + AT + C.WASHER / 2 - 0.4, D.SPRING_POST_END))
    tag(ax, (o + 22.5, 9.5), "22", (o + AT - 4.5, wall - T.LOCKED / 2))

    # ---- through a ball, along the circle it stands on
    o = 132
    ax.text(o, -6, "through a ball, along the circle", ha="center", fontsize=9)
    off, up, ball_up = (D.BALL + D.SEAT_PIN) / 2 * math.cos(math.radians(45)), T.PIN_UP, T.BALL_UP
    pocket = off + D.SEAT_PIN / 2
    ax.add_patch(Polygon([(o - 16, wall), (o + 16, wall), (o + 16, front), (o + pocket, front), (o + pocket, front - D.SEAT_DEEP), (o - pocket, front - D.SEAT_DEEP), (o - pocket, front), (o - 16, front)],
                         fc=ALU, ec="black", lw=0.5))
    touch = D.BALL / 2 * math.cos(math.radians(45))                         # where the ball meets its cone: this far from its middle, outwards and towards the tool
    hole, deep = D.BALL_HOLE / 2, ball_up + touch - (D.BALL_HOLE / 2 - touch)
    ax.add_patch(Polygon([(o - 16, face), (o - hole, face), (o - hole, deep), (o - D.BALL_CONE_END / 2, plate), (o - 16, plate)], fc="#dfe6ec", ec="black", lw=0.5))
    ax.add_patch(Polygon([(o + 16, face), (o + hole, face), (o + hole, deep), (o + D.BALL_CONE_END / 2, plate), (o + 16, plate)], fc="#dfe6ec", ec="black", lw=0.5))
    for side in (-1, 1):
        ax.add_patch(Circle((o + side * off, up), D.SEAT_PIN / 2, fc=HARD, ec="black", lw=0.5))
    ax.add_patch(Circle((o, ball_up), D.BALL / 2, fc="white", ec="black", lw=0.8))
    tag(ax, (o + 13, 17.0), "1", (o + touch, ball_up - touch))
    tag(ax, (o - 13, 11.5), "2", (o - off, front - D.SEAT_DEEP))
    tag(ax, (o + 13, 11.5), "2", (o + pocket, up))
    tag(ax, (o - 12, 25.5), "3", (o - touch, ball_up + touch))
    ax.text(40, 33.5, "flange and tool plate light, ring grey, screws and rollers dark, holder sand.\nThe stud (dashed) stands beside a lever end, a quarter turn from the screws.", ha="center", va="top", fontsize=8)
    ax.set_xlim(16, 152), ax.set_ylim(40, -9), ax.set_aspect("equal")
    ax.set_xticks([]), ax.set_yticks([0, back, back + D.RING, wall, face, plate])
    ax.tick_params(labelsize=7)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)


def main() -> int:
    fig = plt.figure(figsize=(17, 12.5), dpi=110)
    grid = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[1, 1.05])
    plan(fig.add_subplot(grid[0, 0])), cuts(fig.add_subplot(grid[1, :]))
    names = fig.add_subplot(grid[0, 1])
    names.axis("off")
    names.set_title("The contacts, by number", fontsize=11)
    for k, (n, (name, _)) in enumerate(C.PLACES.items()):
        names.text(0.02, 0.97 - k * 0.041, f"{n:>2}", fontsize=9.5, family="monospace", transform=names.transAxes, va="top")
        names.text(0.09, 0.97 - k * 0.041, name, fontsize=9.5, transform=names.transAxes, va="top")
    fig.tight_layout()
    fig.savefig(Path(__file__).resolve().parents[1] / "docs" / "pictures" / "lock" / "contacts.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
