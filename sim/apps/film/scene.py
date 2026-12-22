"""What the print animation in Fusion is made from: the arm as seven rigid links, the hot plate, the boat cut into bands along
its bent layers, and where every link stands at each frame.

    python sim/apps/film/scene.py <3DBenchy.stl> <path.npz> <scene folder>

<path.npz> is what benchy.py saved. Into the scene folder go link0.step to link6.step (each link in the zero pose, with its
joints' halves, bought things other than wires, screws and the hotend), plate.step, band000.stl and so on, and frames.json. The frames are the
whole print speeded up (LAPSE of them), then SLOW_LAYERS layers from layer SLOW_AT at every SLOW_EVERY-th point of the path.
film_fusion.py takes it from there.
"""

import json
import math
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "CAD" / "bought"), str(REPO / "CAD"), str(REPO / "arm"), str(REPO / "sim"), str(REPO / "sim" / "apps")]

import benchy  # noqa: E402
import bought as bought_items  # noqa: E402
import model as arm_model  # noqa: E402
import printer  # noqa: E402
import solids  # noqa: E402
import write_steps as ws  # noqa: E402

BAND = 0.8          # mm of layer height in one band of the boat
LAPSE, SLOW_AT, SLOW_LAYERS, SLOW_EVERY = 900, 60, 3, 3
COLOURS = [("joint ", (.09, .09, .10)), (" cover", (.88, .87, .84)), ("cap over", (.88, .87, .84)), ("hot plate", (.16, .17, .2)), ("plate stand", (.55, .56, .58)),
           ("hotend", (.2, .2, .22)), ("upper arm lid", (.3, .31, .34))]


class Moves(dict):
    def __missing__(self, name):        # arm.toml has some parts as several plain shapes: "shoulder bracket, rim", ...
        return next(v for k, v in self.items() if k.startswith(name + ","))


def links(out):
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    moves = Moves({p["name"]: p["moves_with"] for p in arm["part"]})
    order = ["bench"] + [j["name"] for j in arm["joint"]]
    held = {n: [] for n in order}
    for name, shape in solids.parts().items():
        held[moves[name]].append((name, [shape]))
    for i, (name, j) in enumerate(solids.joints().items()):
        groups = solids.joint_shapes(j)
        held[order[i]].append((f"joint {name} body", groups["body"]))
        held[order[i + 1]].append((f"joint {name} output", groups["output"]))
    for s, pieces in solids.bought({"hotend"}):
        if not bought_items.is_wire(s["name"]) and not s["name"].startswith(ws.BENCH):
            held[s["on"]].append((s["name"], pieces))
    for group, pieces in ws.all_screws():
        part = next((g[5] for g in ws.screws.SCREWS if g[0] == group.removeprefix("screws, ")), None)
        if part:
            held[moves[part]].append((group, pieces))
    for i, n in enumerate(order):
        ws.write(out / f"link{i}.step", f"link {i}", held[n])
        print(f"link {i} ({n}): {len(held[n])} shapes")


def plate(out):
    (cx, cy), (sx, sy) = printer.PLATE["centre"], printer.PLATE["size"]
    top, thick = printer.PLATE["top_z"], printer.PLATE["thickness"]
    ws.write(out / "plate.step", "plate", [
        ("hot plate", [solids.block(np.array([cx, cy, top - thick / 2]), np.eye(3), np.array([sx, sy, thick]))]),
        ("plate stand", [solids.block(np.array([cx, cy, (top - thick) / 2]), np.eye(3), np.array([sx - 40, sy - 40, top - thick]))])])


def clip(pts, ts, level, above):
    """The part of a polygon (points, their layer heights) on one side of a level."""
    out_p, out_t = [], []
    for i in range(len(pts)):
        a, b, ta, tb = pts[i], pts[(i + 1) % len(pts)], ts[i], ts[(i + 1) % len(pts)]
        ina, inb = (ta >= level) == above, (tb >= level) == above
        if ina:
            out_p.append(a)
            out_t.append(ta)
        if ina != inb:
            w = (level - ta) / (tb - ta)
            out_p.append(a + w * (b - a))
            out_t.append(level)
    return out_p, out_t


def bands(stl, out):
    """The boat's skin, each triangle cut where it crosses from one band into the next."""
    tri = benchy.boat(stl)
    tv = benchy.layer_of(tri.reshape(-1, 3)).reshape(-1, 3)
    shift = np.array([*printer.PLATE["centre"], printer.PLATE["top_z"]])
    count, total = int(math.ceil(tv.max() / BAND)), 0
    for b in range(count):
        lo, hi = b * BAND, (b + 1) * BAND
        near = (tv.max(1) > lo) & (tv.min(1) < hi)
        whole = near & (tv.min(1) >= lo) & (tv.max(1) <= hi)
        faces, cut = [tri[whole]], []
        for i in np.nonzero(near & ~whole)[0]:
            p, t = clip(list(tri[i]), list(tv[i]), lo, True)
            if len(p) >= 3:
                p, t = clip(p, t, hi, False)
            cut += [[p[0], p[k], p[k + 1]] for k in range(1, len(p) - 1)]
        if cut:
            faces.append(np.array(cut))
        part = (np.concatenate(faces) + shift).astype("<f4")
        rec = np.zeros(len(part), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        normal = np.cross(part[:, 1] - part[:, 0], part[:, 2] - part[:, 0])
        rec["n"] = normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
        rec["v"] = part
        with open(out / f"band{b:03d}.stl", "wb") as f:
            f.write(b"boat band".ljust(80, b" "))
            f.write(np.uint32(len(part)).tobytes())
            f.write(rec.tobytes())
        total += len(part)
    print(count, "bands,", total, "triangles")


def frames(saved, out):
    data = np.load(saved)
    rows, q = data["rows"], data["q"]
    m, d = arm_model.load_model()

    def stands(angles):
        d.qpos[:6] = angles
        mujoco.mj_kinematics(m, d)
        return [(d.xmat[b].reshape(3, 3).copy(), d.xpos[b].copy() * 1000) for b in range(1, 7)]

    zero = stands(np.zeros(6))
    slow = np.nonzero((rows[:, 5] >= SLOW_AT) & (rows[:, 5] < SLOW_AT + SLOW_LAYERS))[0][::SLOW_EVERY]
    picks = [("lapse", i) for i in np.linspace(0, len(q) - 1, LAPSE).round().astype(int)] + [("slow", i) for i in slow]
    listed = []
    for part, i in picks:
        mats = []
        for (r, p), (r0, p0) in zip(stands(q[i]), zero):
            turn = r @ r0.T
            mats.append(np.column_stack([turn, p - turn @ p0]).tolist())        # 3 x 4: where a point of the zero pose goes, mm
        lean = float(np.degrees(np.arctan(np.hypot(rows[i, 3], rows[i, 4]))))
        listed.append({"links": mats, "bands": int((rows[i, 5] + 1) * benchy.LAYER // BAND), "layer": int(rows[i, 5]) + 1, "part": part, "lean": round(lean, 1),
                       "laid": int(rows[i, 6])})
    (out / "frames.json").write_text(json.dumps({"frames": listed, "layers": int(rows[:, 5].max()) + 1, "slow": [SLOW_AT + 1, SLOW_AT + SLOW_LAYERS]}), encoding="utf-8")
    print(len(listed), "frames:", LAPSE, "of the whole print,", len(slow), "of layers", SLOW_AT + 1, "to", SLOW_AT + SLOW_LAYERS)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    stl, saved, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    ws.COLOURS[:0] = COLOURS
    links(out)
    plate(out)
    bands(stl, out)
    frames(saved, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
