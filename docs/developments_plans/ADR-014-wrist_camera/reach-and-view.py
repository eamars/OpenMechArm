"""How far a camera at the wrist stands out, and what it sees of the three tools' work: today's, a 32 mm board, and a small head on a flat cable.

Run:  python docs/developments_plans/ADR-014-wrist_camera/reach-and-view.py          one minute; writes reach.svg beside it and prints the page's table of places

All in the tool face's own frame, mm: z along J6's axis, away from the arm. The arm and its tools are the simulator's, so boxes stand in for some of the parts.
    reach     the farthest point from J6's axis
    lean      how far the nozzle may lean towards the camera before the printing plate meets it
    seen      of a disc of 25 mm round a tool's tip, how much no part hides. The gripper's fingers, the heater's sock and the probe's ball hide some of it from any place
    angles    what the lens must cover for the three tips and their discs, across and up and down, when the camera is turned about its lens as well as can be
"""

import sys
from pathlib import Path

import mujoco
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "arm")]
import bought  # noqa: E402
import model as arm_model  # noqa: E402

unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# "today's" is the camera that stood there until 2026-12-30, the Arducam: its frame on the tool face, and how far in front of it its lens stood
POSE = np.eye(4); POSE[:3, 0], POSE[:3, 2], POSE[:3, 3] = unit([0.1265, -0.9036, -0.4092]), unit([-0.1567, -0.4256, 0.8912]), [37.40, 67.66, 18.02]; POSE[:3, 1] = np.cross(POSE[:3, 2], POSE[:3, 0])
FRONT = 24.0
NOZZLE = bought.on_tool_face("nozzle")
DOWN, TIP = NOZZLE[:3, 2], NOZZLE[:3, 3] - 1.65 * NOZZLE[:3, 2]


def disc(middle, square_to):
    n = unit(square_to); a = unit(np.cross(n, [0.3, 0.5, 0.8])); b = np.cross(n, a)
    return np.array([middle] + [middle + r * (np.cos(t) * a + np.sin(t) * b) for r in (5, 10, 15, 20, 25) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)])


WORK = {"gripper": disc(np.array([0, 0, 138.0]), [0, 0, 1]), "hotend": disc(TIP + 0.3 * DOWN, DOWN), "touch probe": disc(np.array([0, 0, 98.5]), [0, 0, 1])}


def box(low, high, o, axes, step=1.5):
    p = np.array(np.meshgrid(*[np.linspace(a, b, max(2, int((b - a) / step) + 1)) for a, b in zip(low, high)])).reshape(3, -1).T
    return o + p @ np.array(axes)


def surface(m, d, i, step=2.0):
    """Points on one of the simulator's shapes, in the world, mm."""
    kind, size, g = m.geom_type[i], m.geom_size[i] * 1000, mujoco.mjtGeom
    if kind == g.mjGEOM_MESH:
        k = m.geom_dataid[i]; v = m.mesh_vert[m.mesh_vertadr[k]:][:m.mesh_vertnum[k]] * 1000.0; tri = v[m.mesh_face[m.mesh_faceadr[k]:][:m.mesh_facenum[k]]]; out = [v]
        for q in tri:
            c = int(min(40, np.ceil(np.linalg.norm(q - np.roll(q, 1, 0), axis=1).max() / step)))
            if c > 1: a, b = np.meshgrid(range(c + 1), range(c + 1)); ok = a + b <= c; out.append(q[0] + a[ok][:, None] / c * (q[1] - q[0]) + b[ok][:, None] / c * (q[2] - q[0]))
        p = np.vstack(out)
    elif kind == g.mjGEOM_BOX: p = box(-size, size, np.zeros(3), np.eye(3), step); p = p[np.isclose(np.abs(p), size).any(1)]
    elif kind in (g.mjGEOM_CYLINDER, g.mjGEOM_CAPSULE):
        a, h = np.meshgrid(np.linspace(0, 2 * np.pi, 24), np.linspace(-size[1], size[1], max(2, int(2 * size[1] / step) + 1))); p = np.stack([size[0] * np.cos(a), size[0] * np.sin(a), h], -1).reshape(-1, 3)
    elif kind == g.mjGEOM_SPHERE:
        a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 16), np.linspace(0, np.pi, 9)); p = size[0] * np.stack([np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b)], -1).reshape(-1, 3)
    else: return np.zeros((0, 3))
    return d.geom_xpos[i] * 1000 + p @ d.geom_xmat[i].reshape(3, 3).T


THERE = {}
for tool in WORK:
    m, d = arm_model.load_model(fitted=("tool plate", tool, "wired camera"))
    mujoco.mj_forward(m, d)
    site = m.site("tool_face").id; o, r = d.site_xpos[site] * 1000, d.site_xmat[site].reshape(3, 3); points = []
    for i in range(m.ngeom):
        name, body = m.geom(i).name, m.body(m.geom_bodyid[i]).name
        out = body not in ("link6", "tool") or name.startswith("camera") or "to the camera" in name or "wrist camera" in name or "room for" in name      # today's camera is not in its own way
        m.geom_group[i] = 5 if out else 0
        if not out: points.append((surface(m, d, i) - o) @ r)
    THERE[tool] = m, d, o, r, cKDTree(np.vstack(points)), np.vstack(points)


def seen(tool, eye):
    m, d, o, r, *_ = THERE[tool]; hit, groups, out = np.array([-1], np.int32), np.array([1, 1, 1, 1, 1, 0], np.uint8), []
    for p in WORK[tool]:
        way = r @ (p - eye) / 1000; far = np.linalg.norm(way); k = mujoco.mj_ray(m, d, (o + r @ eye) / 1000, way / far, groups, 1, -1, hit); out.append(k < 0 or k > far - 0.002)
    return np.mean(out)


def side(look):
    return unit(np.cross(look, [0, 0, 1.0] if abs(look[2]) < 0.999 else [1.0, 0, 0]))


def angles(eye, look):
    """The smallest picture, across and up and down, that takes in all the work."""
    a = side(look); b = np.cross(look, a); v = np.vstack([w - eye for w in WORK.values()]); best = None
    for t in np.radians(range(0, 180, 5)):
        x, y = np.cos(t) * a + np.sin(t) * b, -np.sin(t) * a + np.cos(t) * b; pair = [2 * np.degrees(np.arctan(np.abs(v @ q / (v @ look)).max())) for q in (x, y)]
        if best is None or pair[1] < best[1]: best = pair
    return best


def lean(p):
    v = p - TIP; up = -(v @ DOWN); return np.degrees(np.arctan2(up, np.linalg.norm(v + up[:, None] * DOWN, axis=1))).min()


def turned(look, by):
    a = side(look); b, t = np.cross(look, a), np.radians(by); return np.cos(t) * a + np.sin(t) * b, -np.sin(t) * a + np.cos(t) * b, look


# each camera as boxes: z = 0 at its lens's front, the way it looks; its printed holder with it
TODAY = [((-19, -19, -39.6), (19, 19, -18)), ((-8.5, -8.5, -18), (8.5, 8.5, 0))]                                   # with the room behind it for a network board
BOARD_32 = [((-16, -16, -25.3), (16, 16, -21.3)), ((-13, -13, -21.3), (13, 13, -16.6)), ((-16, -16, -16.6), (16, 16, -15)), ((-7, -7, -15), (7, 7, 0)), ((-6, -16, -31), (6, -10, -25.3))]      # DECXIN 2633V2 without its frame; last, its plug, which stands on the back, and its wires' bend (assumed)
HEAD = [((-6.5, -6.5, -9), (6.5, 6.5, 0)), ((-4.5, -9.5, -9), (4.5, -6.5, -6))]                                        # 9 x 9 and 7 deep, 2 of print round it; its flat cable, 9 wide, folded round once (3 mm of room for that assumed)
eye, look, old = POSE[:3, 3] + FRONT * POSE[:3, 2], unit(POSE[:3, 2]), (POSE[:3, 0], POSE[:3, 1], POSE[:3, 2])
CLOSE = np.array([36.9, 47.3, 44.0]), unit([-0.18, -0.73, 0.66])
AIMED = unit([-0.121, -0.732, 0.671])                                                                                 # the place taken: today's lens place, aimed at the middle of the work (places.md)
LONG = unit(np.array([0.745, -0.514, -0.425]) - (np.array([0.745, -0.514, -0.425]) @ AIMED) * AIMED)
EAR = np.array([np.cos(np.radians(69)), np.sin(np.radians(69)), 0])                                                   # the way out along the flange's ear
FLAT, SUNK = 48 * EAR + [0, 0, 8.7], 60 * EAR                                                                        # lying on the ear; beside its end with the lens level with the tool face
OUT = np.array([0, 0, 1.0])                                                                                          # both look straight along the tool's axis
OPTIONS = [("today's", eye, look, old, TODAY), ("32 mm board, today's lens place", eye, look, old, BOARD_32), ("32 mm board, its closest place", np.array([41.7, 43.2, 44.0]), unit([-0.26, -0.70, 0.66]), 150, BOARD_32),
           ("small head, today's lens place", eye, look, old, HEAD), ("small head, today's place, aimed anew", eye, AIMED, (LONG, np.cross(AIMED, LONG), AIMED), HEAD), ("small head, closer in", *CLOSE, 145, HEAD),
           ("small head, lying on the ear", FLAT, OUT, 10, HEAD), ("small head, sunk beside the ear", SUNK, OUT, 0, HEAD)]
OWN = ((-3.5, -15, -5), (3.5, 15, 18))          # the small head's own board, 30 x 15, for the scan of places; 5 for its USB plug's wires (assumed) and 3 for the flat cable's fold

if __name__ == "__main__":
    shapes = {}
    for name, e, l, f, parts in OPTIONS:
        f = f if isinstance(f, tuple) else turned(l, f); p = np.vstack([box(a, b, e, f) for a, b in parts]); shapes[name] = p
        across, high = angles(e, l)
        print(f"{name:38} reach {np.hypot(*p[:, :2].T).max():4.0f}, lean {lean(p):3.0f}, {min(THERE[t][4].query(p)[0].min() for t in WORK):4.1f} clear of the tools; seen " + ", ".join(f"{t} {seen(t, e):.0%}" for t in WORK)
              + f"; {across:.0f} x {high:.0f} degrees; to the tips " + ", ".join(f"{np.linalg.norm(WORK[t][0] - e):.0f}" for t in WORK))
    c, s = 0.16309, 0.98661; own = box((51.5, -24, -11.8), (72, 6, -4.8), np.zeros(3), ((c, s, 0), (-s, c, 0), (0, 0, 1)))         # as it is drawn: flat under the mount's shelf, on the arm's side, with its plug (arm/bought.toml, "camera stalk")
    print(f"{'the small head, its board':38} reach {np.hypot(*own[:, :2].T).max():4.0f}, lean {lean(own):3.0f}, {min(THERE[t][4].query(own)[0].min() for t in WORK):4.1f} clear of the tools")
    for t in WORK: q = THERE[t][5]; q = q[q[:, 2] > 10]; print(f"{t:34} reaches {np.hypot(*q[:, :2].T).max():4.0f}")

    print("\n| Place | Front of the lens | Looks along | Its picture's long side along |\n|---|---|---|---|")
    at = lambda v, n: "(" + ", ".join(f"{q + 0.0:.{n}f}" for q in v) + ")"
    for name, e, l, f, _ in OPTIONS: print(f"| {name} | {at(e, 1)} | {at(l, 3)} | {at((f if isinstance(f, tuple) else turned(l, f))[0], 3)} |")

    from scipy.spatial import ConvexHull
    def outline(p, colour, fill, more=""): h = p[ConvexHull(p[:, :2]).vertices]; return f'<polygon points="{" ".join(f"{130 + x:.1f},{130 - y:.1f}" for x, y, _ in h)}" fill="{fill}" stroke="{colour}" stroke-width="0.8" {more}/>'
    def spokes(tool, colour):
        q = THERE[tool][5]; q = q[q[:, 2] > 10]; a, far = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 360 // 3, np.hypot(q[:, 0], q[:, 1])
        ring = [(np.radians(3 * k + 1.5), far[a == k].max() if (a == k).any() else 20) for k in range(120)]; return f'<polygon points="{" ".join(f"{130 + f * np.cos(t):.1f},{130 - f * np.sin(t):.1f}" for t, f in ring)}" fill="{colour}" fill-opacity="0.35" stroke="{colour}" stroke-width="0.6"/>'
    ring = lambda r, colour, dash: f'<circle cx="130" cy="130" r="{r}" fill="none" stroke="{colour}" stroke-width="0.6" stroke-dasharray="{dash}"/>'
    word = lambda x, y, text, colour: f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="6.5" fill="{colour}">{text}</text>'
    reach = {n: np.hypot(*shapes[n][:, :2].T).max() for n in shapes}; a, b = "today's", "small head, today's place, aimed anew"
    body = [spokes("hotend", "#8a94a6"), spokes("gripper", "#5f7fb8"), outline(shapes[a], "#c0392b", "#e74c3c", 'fill-opacity="0.35"'), outline(shapes[b], "#1e8449", "#27ae60"), outline(own, "#1e8449", "#27ae60"),
            ring(round(reach[a], 1), "#c0392b", "3 2"), ring(round(reach[b], 1), "#1e8449", "3 2"),
            word(6, -6, f"red: today's camera with its bracket, {reach[a]:.0f} mm from the axis", "#c0392b"), word(6, 3, f"green: a small head and its board, {reach[b]:.0f} mm", "#1e8449"), word(6, 244, "blue: the gripper", "#3b5998"), word(6, 253, "grey: the hotend tool", "#5d6778")]
    Path(__file__).with_name("reach.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -16 260 276" width="640"><rect y="-16" width="260" height="276" fill="white"/>\n' + "\n".join(body) + "\n</svg>\n", encoding="utf-8")
