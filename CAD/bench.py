"""The bench from above, as drawn: its top, what stands on it and hangs under it, and how far the arm reaches.

Run:  python CAD/bench.py       says whether everything stands inside the top and where its holes are, and writes docs/pictures/bench.svg, for docs/mechanics.md, "The bench"

Every thing is where the model has it: arm/bought.toml, which has the top's size as well, the tools' holders, the printing plate and the powder machine of sim/apps.
The front of the bench is at the bottom of the picture, where a person stands and looks at the arm.
"""
import math
import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("arm", "CAD", "sim", "sim/apps")]
import bought  # noqa: E402
import dims  # noqa: E402
import meshes  # noqa: E402
import model as arm_model  # noqa: E402
import mujoco  # noqa: E402
import room  # noqa: E402
import tool_change  # noqa: E402
from shapely.geometry import MultiPoint, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

REACH = 800.0       # mm from J1's axis: no part of the arm or of its longest tool, the gripper, came further out than 781 in 5000 poses tried
(REAR, LEFT), (FRONT, RIGHT) = bought.bench()       # the top, left and right as the person sees it
FITTED = ("boards", "hotend", "wired camera")
# what is shown under one name: (the names' beginnings, label, where the label stands: x, y in mm, hung under the top or not)
THINGS = [(("Jetson",), "Jetson", (-440, 210), False), (("power box",), "power box, upright\nunder the edge", (900, -160), True),
          (("emergency stop button",), "stop\nbutton", (985, 186), False), (("hold-to-run button",), "hold-to-run\nbutton", (1060, -540), False),
          (("filament path, spool",), "filament\nspool", (870, 590), False), (("fixed camera",), "camera\non its mast", (560, 590), False),
          (("front camera",), "front\ncamera", (1085, 110), False)]


def seen(points):
    """The outline of these points from above, in the picture's own directions: right is y, up is away from the person."""
    p = np.asarray(points, float)
    return MultiPoint(np.column_stack([p[:, 1], -p[:, 0]])).convex_hull


def outline(s):
    if s["kind"] == "box" or "size" in s:
        corners = np.array([[a, b, c] for a in (-.5, .5) for b in (-.5, .5) for c in (-.5, .5)]) * s["size"]
        return seen(s["at"] + corners @ np.asarray(s["axes"]).T)
    if s["kind"] == "wire":
        return unary_union([seen([a, b]).buffer(s["d"] / 2) for a, b in zip(s["points"], s["points"][1:])])
    a, b = (np.array(p, float) for p in s["ends"])
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0.0, 0.0, 1.0] if abs(along[2]) < .9 else [1.0, 0.0, 0.0])
    side /= np.linalg.norm(side)
    round_it = [s["d"] / 2 * (math.cos(t) * side + math.sin(t) * np.cross(along, side)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    return seen([e + q for e in (a, b) for q in round_it])


def arm():
    """The arm from above, over the printing plate."""
    m, d = arm_model.load_model(fitted=FITTED)
    d.qpos[:6] = np.radians([0.0, -81.1, -120.9, 0.0, 50.2, 90.0])
    mujoco.mj_kinematics(m, d)
    out = []
    for g in range(m.ngeom):
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH and m.geom_rgba[g, 3] > .5:
            i = m.geom_dataid[g]
            v = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]]
            p = (d.geom_xpos[g] + v @ d.geom_xmat[g].reshape(3, 3).T) * 1000
            if np.hypot(*p[:, :2].T).max() < 700 and p[:, 2].max() > 20:
                out.append(seen(p))
    return unary_union(out).simplify(1.0)


def work():
    """The printing plate and the powder machine."""
    plate = tomllib.loads((REPO / "sim/apps/printer.toml").read_text(encoding="utf-8"))["plate"]
    (x, y), (a, b) = plate["centre"], plate["size"]
    yield "printing plate", seen([[x + i * a / 2, y + j * b / 2, 0] for i in (-1, 1) for j in (-1, 1)])
    powder = tomllib.loads((REPO / "sim/apps/trickler.toml").read_text(encoding="utf-8"))
    at = np.array(powder["pan"]["centre"])
    away = at / np.linalg.norm(at)
    left = np.array([-away[1], away[0]])
    yield "powder machine", unary_union([seen([[*(at + p * away + q * left), 0] for p in (lo[0], hi[0]) for q in (lo[1], hi[1])]) for lo, hi in (m["box"] for m in powder["machine"])]).buffer(6, join_style="mitre").buffer(-6, join_style="mitre")       # its boxes stand some mm apart, which from above is one machine


def draw(to):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.hashsalt": "bench"})
    fig, ax = plt.subplots(figsize=(8.6, 13.2))
    fig.patch.set_facecolor("white")

    def area(shape, **how):
        for one in getattr(shape, "geoms", [shape]):
            if isinstance(one, Polygon):
                ax.fill(*one.exterior.xy, **how)

    def label(text, x, y, **how):
        ax.text(y, -x, text, **{"ha": "center", "va": "center", "color": "#222", **how})

    turn = np.linspace(0, 2 * math.pi, 181)
    ax.fill(REACH * np.cos(turn), REACH * np.sin(turn), color="#dbe9f6", zorder=0)
    ax.plot(REACH * np.cos(turn), REACH * np.sin(turn), color="#4a7fb0", lw=1.2, zorder=1)
    things = [s for s in bought.shapes(FITTED, REPO / "arm") if s["on"] == "bench" and s["kind"] != "weight"]
    drawn = {}
    for s in things:
        drawn[s["name"]] = outline(s)
    for starts, text, (x, y), under in THINGS:
        whole = unary_union([o for n, o in drawn.items() if n.startswith(starts) and "room" not in n])
        colour = "#e74c3c" if "button" in text else "#dfe4e8" if "spool" in text else "#9aa3ab"
        area(whole, facecolor="none" if under else colour, edgecolor="#333", lw=1.0, ls="--" if under else "-", zorder=3)
        label(text, x, y, zorder=6, fontsize=8 if under else 9)
    for tool in tool_change.HOLDERS["at"]:
        whole = unary_union([seen(meshes.triangles(s, .5, .5).reshape(-1, 3)) for n, s in room.holders() if n.startswith(f"holder of the {tool},")])
        area(whole, facecolor="#b9c0c6", edgecolor="#333", lw=.8, zorder=3)
        label(f"{tool}'s\nholder", -whole.centroid.y, whole.centroid.x, fontsize=8, zorder=6)
    for text, shape in work():
        area(shape, facecolor="#f3e3c3", edgecolor="#333", lw=.8, zorder=2)
        label(text.replace(" ", "\n"), -shape.centroid.y, shape.centroid.x, zorder=6)
    area(arm(), facecolor="#7d8790", edgecolor="none", alpha=.75, zorder=4)
    label("arm", 10, 0, color="white", weight="bold", zorder=6)
    plate = dims.BASE_PLATE[0] / 2
    ax.plot([-plate, plate, plate, -plate, -plate], [plate, plate, -plate, -plate, plate], color="#555", lw=1.0, zorder=3.5)
    for what, x, y, d in _holes():
        ax.add_patch(matplotlib.patches.Circle((y, -x), d / 2 + 1.5, facecolor="white", edgecolor="#c0392b", lw=1.0, zorder=6.5))
    ax.annotate("hole for the\narm's wires", (y - d / 2, -x), (-540, 300), fontsize=8, ha="center", va="center", color="#222", arrowprops=dict(arrowstyle="-", color="#333", lw=.8), zorder=7)
    label("base plate", 135, -145, fontsize=7, ha="left", zorder=6)
    ax.plot([LEFT, RIGHT, RIGHT, LEFT, LEFT], [-REAR, -REAR, -FRONT, -FRONT, -REAR], color="#1e8449", lw=2.0, zorder=2.5)
    ax.text(LEFT, -REAR + 12, f"the top, {FRONT - REAR:.0f} x {RIGHT - LEFT:.0f}", color="#1e8449", weight="bold", ha="left", va="bottom", zorder=7)
    label(f"the arm with its longest tool\nreaches {REACH / 1000:g} m from its base axis", -640, 0, color="#2f5f8c")
    y, x = (LEFT + RIGHT) / 2, FRONT + 330.0           # the person, from above
    ax.add_patch(matplotlib.patches.Ellipse((y, -x), 460, 230, facecolor="#cfd8dc", edgecolor="#333", zorder=3))
    ax.add_patch(matplotlib.patches.Circle((y, -x + 15), 95, facecolor="#8d6e63", edgecolor="#333", zorder=4))
    ax.annotate("", (y, -x + 270), (y, -x + 130), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.5), zorder=4)
    label("a person stands here,\nlooking at the arm", x + 30, y + 250, ha="left")
    ax.add_patch(matplotlib.patches.Rectangle((-760, -1330), 200, 200, facecolor="none", edgecolor="#333", ls=":", lw=1.0))
    label("UPS, on\nthe floor", 1230, -660)
    ax.plot([450, 950], [845, 845], color="#222", lw=3, solid_capstyle="butt")
    ax.text(700, 860, "0.5 m", ha="center", va="bottom")
    columns, high = (-800, -190, 170, 620), 1700
    for text, y, ha in zip(("Holes through the top, mm", "wide", "from the base plate's\nrear edge, towards the person", "from its left edge,\nto the right"), columns, ("left", "right", "center", "center")):
        label(text, high, y, ha=ha, weight="bold", fontsize=8)
    for i, (what, d, x, y) in enumerate(holes()):
        for text, at, ha in zip((what, f"{d:g}", f"{x:.0f}" if x >= 0 else f"{-x:.0f} behind it", f"{y:.0f}"), columns, ("left", "right", "center", "center")):
            label(text, high + 75 + 48 * i, at, ha=ha, fontsize=8)
    label("The base plate and each foot are the template for their own holes. A holder or the mast 3 mm off is near enough:\nthe touch probe measures where a holder stands.", high + 75 + 48 * (i + 1) + 40, -800, ha="left", fontsize=8)
    ax.set(xlim=(-880, 1000), ylim=(-2420, 920), aspect="equal")
    ax.axis("off")
    fig.savefig(to, bbox_inches="tight", pad_inches=.05, metadata={"Date": None})
    plt.close(fig)
    everything = drawn | dict(work())
    for n, solid in room.holders():
        everything[n] = seen(meshes.triangles(solid, .5, .5).reshape(-1, 3))
    everything |= {n: seen(meshes.triangles(solid, .5, .5).reshape(-1, 3)) for n, solid in room.strips()}
    return {n: beside for n, o in everything.items() if (beside := max(LEFT - o.bounds[0], o.bounds[2] - RIGHT, REAR + o.bounds[3], -o.bounds[1] - FRONT)) > 0.5}


def _holes():
    """What is drilled through the top: (what for, x, y, how wide)."""
    near = dims.HOLD_DOWN_NEAR
    yield from (("the base plate", x, y, dims.HOLD_DOWN_HOLE) for x in (-near, near) for y in (-near, near))
    for what, at in room.feet():
        yield from ((f"the {what}" if what != "mast" else "the camera's mast", *(at @ [x, y, 0, 1])[:2], dims.HOLD_DOWN_HOLE) for x, y in dims.HOLDER_BOLTS)
    (x, y), d = tomllib.loads((REPO / "arm/bought.toml").read_text(encoding="utf-8"))["bench"]["hole"]
    yield "the arm's wires", x, y, d


def holes():
    """The same as whoever drills measures it: (what for, how wide, from the base plate's rear edge towards the person, from its left edge to the right)."""
    return [(what, d, x + dims.BASE_PLATE[0] / 2, y + dims.BASE_PLATE[1] / 2) for what, x, y, d in _holes()]


def main() -> int:
    print(f"{'Holes through the top, mm':<34}{'wide':>6}{'from the base plate, rear edge':>33}{'left edge':>11}   (towards the person at the front, and to the right as they see it)")
    for what, d, x, y in holes():
        print(f"{what:<34}{d:>6g}{x:>33.0f}{y:>11.0f}")
    outside = draw(REPO / "docs" / "pictures" / "bench.svg")
    for name, by in sorted(outside.items()):
        print(f"FAIL  {name} stands {by:.0f} mm out over the edge")
    print("wrote docs/pictures/bench.svg\nVerdict:", f"FAIL, {len(outside)} things do not fit on the top" if outside else f"pass, everything stands inside the top of {FRONT - REAR:.0f} x {RIGHT - LEFT:.0f} mm")
    return 1 if outside else 0


if __name__ == "__main__":
    raise SystemExit(main())
