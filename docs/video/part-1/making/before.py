"""The shoulder on 30 December 2026, before its joint was turned by half a turn (the commit before e0748c6d): shell, board, carrier, cables and plugs, all on J1."""
import json, numpy as np, draw as d, arm3d as A, wires
D = d.PARTS / "before"
def frame(o, x, z): F = np.eye(4); F[:3] = np.column_stack([x, np.cross(z, x), z, o]); return F
NOW, THEN = frame([-3.137, -55.25, 201.153], [-0.64278761, 0., 0.76604444], [0., -1., 0.]), frame([10., -55.25, 168.], [1., 0., 0.], [0., -1., 0.])
MOVE = THEN @ np.linalg.inv(NOW)                         # where a thing of today's board stood then
def load(n): return A.kept("before " + n, lambda: d.load(D / f"{n}.step"))
def way(n): return np.array(json.loads((D / "laid.json").read_text(encoding="utf-8"))[n]["wires"][0]["way"], float)
if __name__ == "__main__":
    for n in ("shoulder-body", "T-board-carrier-shoulder", "shoulder-bracket", "shoulder-bracket-plugs", "shoulder-bracket-plugs-2"): print(n, np.round(load(n)[0].GetBounds(), 1))
    for f in ("CAD/skin/shoulder-body", "CAD/carriers/T-board-carrier-shoulder"): print("now", f, np.round(A.kept(f, lambda: d.load(d.REPO / f"{f}.step"))[0].GetBounds(), 1))
    from PIL import Image; s = d.Stage(960, 720); a = A.Arm(); at = A.links((0, -70, -66, 0, 30, 0)); L = wires.Loom(("trunk, J1 to J2",)); W = Image.new("RGB", (1920, 1440)); tb, M = A.board("T board, shoulder"); A.bench(s); half = d.turn((0, 1, 0), 180, (0, 43, 191))
    for k in range(4):
        old = k < 2
        for n, m, c, on, kind in a.things: s.put(n, m, c, at[on] @ (half if old and n == "J2 body" else np.eye(4)), (0. if kind == "skin" and on == "J1" and (old or k == 2) else .14 if kind == "skin" and on == "J1" else 1.), 2.)
        for n in ("shoulder-bracket", "shoulder-bracket-plugs", "shoulder-bracket-plugs-2", "shoulder-body"): s.put("old " + n, load(n), wires.GREY if "body" not in n else A.WHITE, at["J1"], (0. if not old else 1. if "body" not in n else .14 * (k == 1)), 1.)
        L.put(s, at, 1. if not old else 0., links=("J1",)); s.put("old tb", tb, (.16, .44, .26), at["J1"] @ MOVE @ M, float(old), 1.); s.look((0, -20, 195), (-.69, -.72, .5), high=330); W.paste(Image.fromarray(s.shot()), (960 * (k % 2), 720 * (k // 2)))
    W.save(d.WORK / "look-before.png")
