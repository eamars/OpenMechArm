"""The tool flange's wall by finite elements: today's, as a yardstick, and with what the wedge ring's ramps run up on: rollers in slots, bumps, or pads of POM that are screwed into pockets.

Run after wedge_ring.py:  python docs/developments_plans/ADR-021-simpler_tool_changer/research/scripts/flange_wall.py [--size 2.4]        a minute

The wall is pressed from the front by the tool's balls, each through its two rollers, and from the back by the three rollers under the ring's
ramps. A ball's pocket and a ramp's slot are together deeper than the wall is thick, so they pass each other with 1.5 mm between them: is that enough?
Drawn plainly: hub, wall, the pockets, slots and ways that weaken them, and J6's eight screws with the pockets of their heads. No threads, no ears, no small edges.
Six unit loads are solved once, one at each place, and added up for a pull at rest and for a knock of 42 N m from every side.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wedge_ring as W

E, NU, YIELD = 69000.0, 0.33, 275.0         # 6061-T651
SCREWS = [42.6, 72.6, 132.6, 162.6, 222.6, 252.6, 312.6, 342.6]             # J6's, on a circle of 44, in pairs: from where the pockets between them stand (CAD/dims.py)

UNDER = {                                   # under a ramp: the half width and the depth that is cut into the wall's back; where 1 N meets the metal: how deep, how far beside the middle, over what half width
    "rollers glued into slots": (2.02, 3.2, 3.2, 0, .8),
    "bumps milled on": (0, 0, 0, 2.1, 1.4),
    "pads 7 wide, each under an M2": (3.55, 2.4, 2.4, 0, 3.4),
}


def shape(front, back, under):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf

    def cylinder(r, a, d, z0, z1):
        a = math.radians(a)
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(r * math.cos(a), r * math.sin(a), z0), gp_Dir(0, 0, 1)), d / 2, z1 - z0).Shape()

    def box(r0, r1, half, a, z0, z1):
        """A box that points outwards at angle a, from r0 to r1."""
        turn = gp_Trsf()
        turn.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(a))
        return BRepBuilderAPI_Transform(BRepPrimAPI_MakeBox(gp_Pnt(r0, -half, z0), gp_Pnt(r1, half, z1)).Shape(), turn, True).Shape()

    up = front - 14.0
    body = BRepAlgoAPI_Fuse(cylinder(0, 0, 53, 0, front), cylinder(0, 0, 82, back, front)).Shape()
    away = [cylinder(0, 0, 33, 3, front + 1), cylinder(0, 0, 11, -1, 4), box(12, 28.5, 7.1, 10, 3.2, front + 1)]           # middle, bore, the switch's bay
    away += [cylinder(19.5, a, 9, 8 + up, front + 1) for a in (102.6, 282.6)] + [cylinder(20, 192.6, 10, 10 + up, front + 1)]
    for a in SCREWS:
        away += [cylinder(22, a, 3.4, -1, front + 1), cylinder(22, a, 6.5, front - 8 - up, front + 1)]
    away += [cylinder(W.AT, a, W.WAY, back - 1, front + 1) for a in W.HEADS]
    away += [box(26.6, 39.4, 7.95, a, front - 3.5, front + 1) for a in W.BALLS]
    wide, deep = UNDER[under][:2] if under else (0, 0)
    away += [box(28.9, 39.1, wide, a, back - 1, back + deep) for a in W.ROLLERS] if deep else []
    away += [cylinder(W.AT, a, 2, back - 1, front + 1) for a in W.ROLLERS] if under and "M2" in under else []
    for tool in away:
        body = BRepAlgoAPI_Cut(body, tool).Shape()
    return body


class Wall:
    def __init__(self, fea, front, back, under, size):
        from pypardiso import PyPardisoSolver
        file = W.OUT / f"flange-{under.split()[0] if under else 'today'}.step"
        W.step(shape(front, back, under), file)
        self.x, self.tets = x, tets = fea.mesh([file.resolve()], size, finest=4)
        b, self.w = fea.b_matrices(x, tets)
        lam, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
        d = np.diag([2 * mu] * 3 + [mu] * 3)
        d[:3, :3] += lam
        ke = np.einsum("egji,jk,egkl,eg->eil", b, d, b, self.w, optimize=True)
        dof = (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30)
        k = sp.csr_matrix((ke.ravel(), (np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel())), shape=(3 * len(x),) * 2)
        r = np.hypot(x[:, 0], x[:, 1])
        held = np.where((abs(x[:, 2]) < .02) & (r > 7))[0]                  # it sits on J6's output
        hold = np.zeros(3 * len(x))
        hold[(3 * held[:, None] + np.arange(3)).ravel()] = 1e9
        s = PyPardisoSolver(mtype=2)
        k = sp.triu((k + sp.diags(hold)).tocsr(), format="csr")
        self.touched, self.s = [], []
        places = [("ball", a) for a in W.BALLS] + ([("ramp", a) for a in W.ROLLERS] if under else [])
        for what, a in places:
            f = np.zeros(3 * len(x))
            out, side = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]), np.array([-math.sin(math.radians(a)), math.cos(math.radians(a))])
            along, across = x[:, :2] @ out, x[:, :2] @ side
            on = (along > 28.2) & (along < 38.2)
            if what == "ball":                                              # 1 N: half down on the floor under each roller, half outwards on the pocket's side beside it
                for way in (-1, 1):
                    floor = np.where(on & (abs(x[:, 2] - front + 3.5) < .02) & (abs(across - way * 4.95) < .8))[0]
                    wall = np.where(on & (abs(across - way * 7.95) < .02) & (abs(x[:, 2] - front + .8) < .9))[0]
                    f[3 * floor + 2] -= .5 / len(floor)
                    for i in (0, 1):
                        f[3 * wall + i] += way * .5 * side[i] / len(wall)
                    self.touched += [floor, wall]
            else:                                                           # 1 N up on the floor of the slot or pocket, or on the wall's back where a bump of R30 meets the ramp
                deep, aside, half = UNDER[under][2:]
                floor = np.where((along > 29) & (along < 39) & (abs(x[:, 2] - back - deep) < .02) & (abs(across - aside) < half))[0]
                f[3 * floor + 2] += 1 / len(floor)
                self.touched.append(floor)
            u = s.solve(k, f)
            self.s.append(np.einsum("jk,egkl,el->egj", d, b, u[dof], optimize=True).astype(np.float32))
        s.free_memory(everything=True)
        from scipy.spatial import cKDTree
        self.spots = x[tets[:, :4]].mean(1)
        far = cKDTree(x[np.concatenate(self.touched)]).query(self.spots)[0] > .8
        self.keep = far & (np.hypot(self.spots[:, 0], self.spots[:, 1]) < 41.5) & (self.spots[:, 2] > back - 3)       # the wall and the hub beside it
        self.vol = self.w.sum(1)[self.keep]

    def stress(self, loads):
        """MPa that all but the worst 0.05 % stay under, and where the worst is: how far out, angle, height."""
        s = sum(n * q[self.keep] for n, q in zip(loads, self.s))
        vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
        order = np.argsort(vm)
        at = order[min(np.searchsorted(np.cumsum(self.vol[order]) / self.vol.sum(), .9995), len(order) - 1)]
        p = self.spots[self.keep][at]
        return float(vm[at]), (math.hypot(p[0], p[1]), math.degrees(math.atan2(p[1], p[0])) % 360, p[2])


def places(c, total, moment):
    """N on the three balls and on the three rollers under the ramps, for a knock from every side: the heads' pulls as wedge_ring.tipped() has them, the rest by balance."""
    k = np.linalg.inv(c)
    p0 = k.sum(1) * total / k.sum()
    h, b, r = (np.c_[np.ones(3), np.array([W.spot(a) for a in at])] for at in (W.HEADS, W.BALLS, W.ROLLERS))
    for way in range(0, 360, 10):
        m = 1000 * moment * np.array([0, math.cos(math.radians(way)), math.sin(math.radians(way))])
        on = np.ones(3, bool)
        for _ in range(12):
            q = np.linalg.solve(h.T @ k @ h + W.BALL_STIFF * b[on].T @ b[on], m - h.T @ p0)
            now = b @ q < 0
            if (now == on).all():
                break
            on = now
        p = np.clip(p0 + k @ (h @ q), 0, None)
        yield np.r_[np.where(on, -W.BALL_STIFF * (b @ q), 0), np.linalg.solve(r.T, h.T @ p)]


def main():
    global SCREWS
    a = argparse.ArgumentParser()
    a.add_argument("--size", type=float, default=2.4), a.add_argument("--screws", type=float, nargs=8)
    a = a.parse_args()
    SCREWS = a.screws or SCREWS
    sys.path[:0] = [str(W.REPO / "CAD"), str(W.REPO / "arm")]
    import fea
    show = lambda t: f"{t[0]:4.0f} MPa, x{YIELD / t[0]:.1f}, {t[1][0]:.0f} mm out at {t[1][1]:.0f} degrees, {t[1][2]:.1f} high"
    now = Wall(fea, 14.0, 8.4, None, a.size)
    print(f"today's wall, {len(now.x)} nodes: one ball with 772 N, the project's knock: " + show(max(now.stress(772 * row) for row in np.eye(3))) + "  (the project's own sum: 70 MPa)")
    for under in UNDER:
        new = Wall(fea, 14.8, 9.2, under, a.size)
        print(f"{under}, {len(new.x)} nodes, wall as thick")
        at = json.loads((W.OUT / "wedge-ring.json").read_text(encoding="utf-8"))["4.6"]["at"]
        print("  at rest, 1230 N, 410 at each place:  " + show(new.stress(np.full(6, 410.0))))
        worst = None
        for turned, v in at.items():
            for total in (400, 1000, 1230):
                for loads in places(np.array(v["compliance"]) * W.STEEL / W.ALU, total, W.KNOCK):
                    got = new.stress(loads)
                    if worst is None or got[0] > worst[0][0]:
                        worst = got, turned, total, loads
        got, turned, total, loads = worst
        print(f"  in the knock, worst of all sides, ring stopped at {turned} degrees with {total} N: " + show(got) + f"; balls {', '.join(f'{n:.0f}' for n in loads[:3])} N, ramps {', '.join(f'{n:.0f}' for n in loads[3:])} N")


if __name__ == "__main__":
    main()
