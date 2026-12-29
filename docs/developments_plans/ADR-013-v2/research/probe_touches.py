"""Where can the touch probe touch the arm's base plate? Every 14 mm over its top and along its edges, with the probe leaning up to 40 degrees, and nothing else near.

Run:  python docs/developments_plans/ADR-013-v2/research/probe_touches.py [mm]       some minutes. mm = the tip held so far beside J6's axis, 0 if left out

It writes each way to touch into out/software/fine-zero/: the place, which way the face looks, how the probe leans, the six joints. fine_zero.py chooses among them.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / "out" / "software" / "fine-zero"
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "CAD/probe", "arm")) if p not in sys.path]

import mujoco  # noqa: E402

import probes  # noqa: E402
import tool_change as t  # noqa: E402

BALL = probes.table()[probes.fitted()]["stylus"][2] / 2
EVERY, EDGE, DEEP = 14.0, 8.0, 5.0      # mm from place to place, from the plate's edge, and how far under the top its edges are touched
ROUND = 3.5                             # mm of solid metal round a place: no hole, no screw
CLEAR = 6.0                             # mm the probe has to come straight back from the face with nothing near
PROBE = 2                               # in t.TOOLS


class Bench:
    def __init__(self, beside):
        self.model, self.data = m, d = t.scene(skin="touched")
        self.names = names = [m.geom(g).name for g in range(m.ngeom)]
        end = t.TIP[PROBE].copy()
        end[0, 3] += beside
        end[2, 3] -= BALL                                       # the middle of the ball
        self.probe = t.ARM.with_tool(end)
        self.stands(t.REST_DEG)
        along = t.ARM.fk(np.radians(t.REST_DEG))[:3, 0]
        for g, name in enumerate(names):                        # the drawn probe goes beside with its tip
            if name.startswith("touch probe,") and any(w in name for w in ("tip", "stylus", "body", "shank", "probe, probe")):
                m.geom_pos[g] += d.xmat[m.geom_bodyid[g]].reshape(3, 3).T @ along * beside / 1000
        root = m.body_rootid[m.geom_bodyid]
        self.arm, self.tool = root == m.body("link1").id, root == m.body("touch probe").id
        drawn = t.arm_model.load_model(fitted=t.arm_model.bought.AS_DRAWN, skin="touched")[0]
        its = {drawn.geom(g).name for g in range(drawn.ngeom) if drawn.geom_bodyid[g] == 0}
        self.base = np.array([root[g] == 0 and n in its and not n.startswith("base plate") for g, n in enumerate(names)])
        m.geom_margin[:] = 0.003
        self.stands(t.REST_DEG)
        mujoco.mj_collision(m, d)
        self.always = {frozenset((c.geom1, c.geom2)) for c in d.contact[:d.ncon]}
        self.low, self.high = self._plate()

    def stands(self, degrees):
        t.place(self.model, self.data, degrees, PROBE, 0.0)
        mujoco.mj_forward(self.model, self.data)

    def _plate(self):
        m, d, corners = self.model, self.data, []
        for g, name in enumerate(self.names):
            if name.startswith("base plate") and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
                k = m.geom_dataid[g]
                points = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]]
                corners.append(points @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g])
        corners = 1000 * np.vstack(corners)
        return corners.min(0), corners.max(0)

    def places(self):
        low, high = self.low, self.high
        across, deep = np.arange(low[0] + EDGE, high[0] - EDGE + 1, EVERY), np.arange(low[1] + EDGE, high[1] - EDGE + 1, EVERY)
        ends, sides = np.arange(low[0] + EDGE + 2, high[0] - EDGE - 1, EVERY), np.arange(low[1] + EDGE + 2, high[1] - EDGE - 1, EVERY)
        z = high[2] - DEEP
        found = [((x, y, high[2]), (0, 0, 1)) for x in across for y in deep]
        found += [((x, low[1], z), (0, -1, 0)) for x in ends] + [((x, high[1], z), (0, 1, 0)) for x in ends]
        found += [((low[0], y, z), (-1, 0, 0)) for y in sides] + [((high[0], y, z), (1, 0, 0)) for y in sides]
        return [(np.array(p), np.array(n, float)) for p, n in found if self._solid(np.array(p), np.array(n, float))]

    def _solid(self, place, faces):
        """The plate's own flat face there, and at eight points round it."""
        u = np.cross(faces, [1, 0, 0] if abs(faces[0]) < 0.5 else [0, 1, 0])
        v, hit = np.cross(faces, u), np.zeros(1, np.int32)
        for a in (None, *np.arange(8) * math.pi / 4):
            begins = place + faces * 8 + (0 if a is None else ROUND * (math.cos(a) * u + math.sin(a) * v))
            far = mujoco.mj_ray(self.model, self.data, begins / 1000, -faces, None, 1, -1, hit)
            if hit[0] < 0 or not self.names[hit[0]].startswith("base plate") or abs(far * 1000 - 8) > 0.1:
                return False
        return True

    def free(self, joints):
        """Nothing nearer than 6 mm that is not always so, but for the tip and its stylus at the plate. The arm's links may pass their own base at 3: as drawn, the upper arm's skin turns 4.7 over its screws."""
        self.model.geom_margin[:] = 0.003             # on either side
        t.place(self.model, self.data, np.degrees(joints), PROBE, 0.0)
        mujoco.mj_collision(self.model, self.data)
        for c in self.data.contact[:self.data.ncon]:
            a, b = c.geom1, c.geom2
            ours = self.arm[a] or self.tool[a], self.arm[b] or self.tool[b]
            if frozenset((a, b)) in self.always or all(ours) and c.dist > 0.0003 or not any(ours) or self.tool[a] and self.tool[b]:
                continue
            if c.dist > 0.003 and (self.base[a] and self.arm[b] or self.base[b] and self.arm[a]):
                continue
            pair = self.names[a], self.names[b]
            if any(n.startswith("base plate") for n in pair) and any(n in ("touch probe, tip", "touch probe, stylus") for n in pair) and c.dist > 0:
                continue
            if self.tool[a] != self.tool[b] and all(ours) and any(n.startswith(("tool flange", "lock ring", "wires", "contact", "camera")) for n in pair):
                continue                                        # where the tool sits on the arm
            return False
        return True

    def way(self, place, faces, lean, side, roll):
        """The six joints that hold the ball a hair off the place, or None."""
        a, b, c = math.radians(lean), math.radians(side), math.radians(roll)
        z = np.array([math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), -math.cos(a)])
        x = np.cross([0, 1, 0], z)
        x /= np.linalg.norm(x)
        y, pose = np.cross(z, x), np.eye(4)
        pose[:3, 0], pose[:3, 1], pose[:3, 2] = math.cos(c) * x + math.sin(c) * y, math.cos(c) * y - math.sin(c) * x, z
        pose[:3, 3] = place + faces * (BALL + 0.2)
        back = pose.copy()
        back[:3, 3] += faces * CLEAR
        for q in map(np.asarray, self.probe.ik(pose)):
            if abs(q[4]) < 0.15 or not t.ARM.working(q) or not self.free(q):       # J5 nearly straight: J4 and J6 could not be told apart
                continue
            near = [r for r in map(np.asarray, self.probe.ik(back)) if np.abs(r - q).max() < 0.3]
            if near and self.free(near[0]):
                return q
        return None


STRAIGHT = [(0, 0, r) for r in (0, 90, 180, 270)]
LEANING = [(lean, side, r) for lean in (10, 25, 40) for side in range(0, 360, 45) for r in (0, 180)]


def look(beside):
    bench, found = Bench(beside), []
    for place, faces in bench.places():
        for how in STRAIGHT + LEANING:
            if faces[2] < 0.5 and how[0] > 10:
                continue
            q = bench.way(place, faces, *how)
            if q is not None:
                found.append((*place, *faces, *how, *q))
    return np.array(found)


def touches(beside=0.0):
    """One row for each way to touch. Reckoned once and kept: delete the file when the metal has changed."""
    file = OUT / f"touches-{beside:g}.npy"
    if not file.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        np.save(file, look(beside))
    return np.load(file)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    side = float(sys.argv[1]) if sys.argv[1:] else 0.0
    (OUT / f"touches-{side:g}.npy").unlink(missing_ok=True)
    got = touches(side)
    print(f"The tip {side:g} mm beside J6's axis: {len(got)} ways to touch the base plate, at {len(np.unique(got[:, :3], axis=0))} places")
    for name, faces in (("its top", (0, 0, 1)), ("its front edge", (1, 0, 0)), ("its back edge", (-1, 0, 0)), ("its side at +y", (0, 1, 0)), ("its side at -y", (0, -1, 0))):
        those = got[(got[:, 3:6] == faces).all(1)]
        print(f"  {name}: {len(those)} ways at {len(np.unique(those[:, :3], axis=0))} places")
