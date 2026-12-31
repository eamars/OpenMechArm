"""The wedge ring: its shape as a STEP file, and by finite elements how far it bends and how hard it is stressed.

Run:  python docs/developments_plans/ADR-021-simpler_tool_changer/research/scripts/wedge_ring.py [--thick 4.6 5.0] [--size 2.2]        some five minutes for each thickness

The ring lies between the tool's three screw heads, which press on its flat back, and three rollers in the flange's wall, on which its front
rests with three shallow ramps. So it is bent like a plate between six points, and that bending is the only spring in the lock.
Everything is in the ring's own frame: x, y in its plane, z forward, towards the tool; angles as in the tool face's frame, ring open.

What it does, for each thickness and three angles of the ring:
1. pulls at one head after the other and writes down how far all three heads move: the ring's compliance (it follows from the shape and 1/E);
2. puts that spring under a tool that sits on its three balls, tips the tool with 42 N m all round, and finds the hardest pull at each head;
3. puts those pulls on the ring and reads the stress. Rollers only push.
The way of counting is the project's (CAD/ring.py): the stress that all but the worst 0.05 % of the ring stays under, and what lies within
0.8 mm of a place where a force goes in is left out, as a sharp edge has no true stress there.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OUT = REPO / "out" / "mechanical" / "wedge-ring"

STEEL, ALU = 206000.0, 71700.0              # MPa: steel; 7075 (its data sheets say 71.7 GPa)
E, NU = STEEL, 0.3
AT = 34.0                                   # heads, balls and rollers lie this far out
HEADS = [53.0, 168.0, 293.0]                # as today: one stands 5 degrees off, so a tool goes on one way only
BALLS = [93.0, 213.0, 333.0]
ROLLERS = [116.0, 236.0, 356.0]             # each 23 degrees behind a ball: as near as its slot may come to the ball's pocket
HEAD_D, WAY, NECK = 9.0, 10.5, 5.8          # a shoulder screw of 5 mm has a head of 9
OUTSIDE, BORE = 84.0, 53.4                  # the hub is 53.0: both to 0.1, so 0.1 to 0.3 of air to each side, and nothing is fitted
LEVER_R, LEVER_W = 55.0, 11.0
LEVERS = [-30.0, 150.0]                     # ring open, as today's: so a tool waits in its holder at the angle it has today
BAY = (28.5, -7.0, 4.0)                     # the switch's lever drops in here while the ring is open: how far out, from and to (its long flank taken at the middle)
TURN = 30.0                                 # degrees of ramp
ROLLER_LONG = 9.8
GROOVE = 0.85                               # the ramp's groove is this deep at most: a flat floor for the first ten degrees, then the ramp
MAGNET, MAGNET_DEEP = 5.1, 2.2              # one in each groove's deep end, over the roller while the ring is open
BALL_STIFF = 80000.0                        # N/mm along J6's axis, one ball on its two rollers (tangent at some 300 N, by Hertz)
KNOCK = 42.0


def shape(thick, slope):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
    from OCP.GC import GC_MakeArcOfCircle
    from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec

    def point(r, a, z=0.0):
        a = math.radians(a)
        return gp_Pnt(r * math.cos(a), r * math.sin(a), z)

    def cylinder(r, a, d, z0, z1):
        return BRepPrimAPI_MakeCylinder(gp_Ax2(point(r, a, z0), gp_Dir(0, 0, 1)), d / 2, z1 - z0).Shape()

    def sector(r0, r1, a0, a1, z0, z1):
        """A piece of a ring, from angle a0 to a1."""
        m = (a0 + a1) / 2
        w = BRepBuilderAPI_MakeWire()
        w.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(point(r1, a0, z0), point(r1, m, z0), point(r1, a1, z0)).Value()).Edge())
        w.Add(BRepBuilderAPI_MakeEdge(point(r1, a1, z0), point(r0, a1, z0)).Edge())
        w.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(point(r0, a1, z0), point(r0, m, z0), point(r0, a0, z0)).Value()).Edge())
        w.Add(BRepBuilderAPI_MakeEdge(point(r0, a0, z0), point(r1, a0, z0)).Edge())
        return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(), gp_Vec(0, 0, z1 - z0)).Shape()

    cut = lambda a, b: BRepAlgoAPI_Cut(a, b).Shape()
    fuse = lambda a, b: BRepAlgoAPI_Fuse(a, b).Shape()
    ring = cylinder(0, 0, OUTSIDE, 0, thick)
    for a in LEVERS:
        bar, way = BRepPrimAPI_MakeBox(gp_Pnt(30, -LEVER_W / 2, 0), gp_Pnt(LEVER_R - LEVER_W / 2, LEVER_W / 2, thick)).Shape(), gp_Trsf()
        way.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(a))
        ring = fuse(ring, BRepBuilderAPI_Transform(bar, way, True).Shape())
        ring = fuse(ring, cylinder(LEVER_R - LEVER_W / 2, a, LEVER_W, 0, thick))
    ring = cut(ring, cylinder(0, 0, BORE, -1, thick + 1))
    ring = cut(ring, sector(20, BAY[0], BAY[1], BAY[2], -1, thick + 1))
    rise = AT * math.tan(math.radians(slope)) * math.radians(1)         # mm for each degree
    for a in HEADS:                         # ring open: the way lies over the head. Turned by p the head lies p behind it
        ring = cut(ring, cylinder(AT, a, WAY, -1, thick + 1))
        ring = cut(ring, sector(AT - NECK / 2, AT + NECK / 2, a - TURN - 1, a, -1, thick + 1))
        ring = cut(ring, cylinder(AT, a - TURN - 1, NECK, -1, thick + 1))
    for a in ROLLERS:                       # the ramps: deepest where the roller lies with the ring open
        middle = a - TURN / 2
        block = sector(28.5, 39.8, a - TURN - 3, a + 5, thick - GROOVE, thick + 1)
        big = BRepPrimAPI_MakeBox(gp_Pnt(-60, -60, 0), gp_Pnt(60, 60, 20)).Shape()
        tilt, up, turn = gp_Trsf(), gp_Trsf(), gp_Trsf()
        tilt.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), -math.radians(slope))       # x outwards, y along the way: falls towards larger angles
        up.SetTranslation(gp_Vec(0, 0, thick - rise * TURN / 2))
        turn.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(middle))
        for t in (tilt, up, turn):
            big = BRepBuilderAPI_Transform(big, t, True).Shape()
        ring = cut(ring, BRepAlgoAPI_Common(block, big).Shape())
        ring = cut(ring, cylinder(AT, a, MAGNET, thick - GROOVE - MAGNET_DEEP, thick + 1))
    return ring, rise


def step(body, file):
    import os
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    sys.stdout.flush()
    keep, null = os.dup(1), os.open(os.devnull, os.O_WRONLY)            # its long report of the transfer
    os.dup2(null, 1)
    try:
        w = STEPControl_Writer()
        w.Transfer(body, STEPControl_AsIs)
        w.Write(str(file))
    finally:
        os.dup2(keep, 1)
        os.close(null)
        os.close(keep)


def volume(body):
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(body, g)
    return g.Mass()


class Bent:
    def __init__(self, fea, file, thick, slope, size):
        from pypardiso import PyPardisoSolver
        self.solver_of = PyPardisoSolver
        self.thick, self.rise = thick, AT * math.tan(math.radians(slope)) * math.radians(1)
        self.x, self.tets = x, tets = fea.mesh([Path(file).resolve()], size, finest=3)
        self.b, self.w = fea.b_matrices(x, tets)
        lam, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
        self.d = np.diag([2 * mu] * 3 + [mu] * 3)
        self.d[:3, :3] += lam
        ke = np.einsum("egji,jk,egkl,eg->eil", self.b, self.d, self.b, self.w, optimize=True)
        self.dof = (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30)
        self.k = sp.csr_matrix((ke.ravel(), (np.repeat(self.dof, 30, 1).ravel(), np.tile(self.dof, (1, 30)).ravel())), shape=(3 * len(x),) * 2)

    def places(self, turned):
        """The nodes under each head and on each roller's line, ring turned so many degrees."""
        x, heads, lines = self.x, [], []
        for a in HEADS:
            m = AT * np.array([math.cos(math.radians(a - turned)), math.sin(math.radians(a - turned))])
            r = np.hypot(*(x[:, :2] - m).T)
            heads.append(np.where((abs(x[:, 2]) < .02) & (r < HEAD_D / 2 - .1))[0])
        for a in ROLLERS:
            out = np.array([math.cos(math.radians(a - turned)), math.sin(math.radians(a - turned))])
            r, side = x[:, :2] @ out, x[:, 0] * -out[1] + x[:, 1] * out[0]
            top = x[:, 2] > self.thick - self.rise * TURN - .4
            line = np.where(top & (r > AT - ROLLER_LONG / 2) & (r < AT + ROLLER_LONG / 2) & (abs(side) < .7))[0]
            high = self.thick - self.rise * np.clip(TURN - turned, 0, None)
            lines.append(line[abs(x[line, 2] - high) < .12])
        if min(map(len, heads + lines)) < 4:
            raise RuntimeError(f"too few nodes where the ring is touched: {[len(h) for h in heads + lines]}")
        return heads, lines

    def solve(self, on, forces):
        """on = nodes held along z; forces = {nodes: N}. Moves in x and y are free but for weak springs: nothing pushes sideways."""
        n3, loose = 3 * len(self.x), np.arange(0, len(self.x), max(1, len(self.x) // 300))
        d = np.zeros(n3)
        d[3 * on + 2] = 1e7
        d[3 * loose] += 1.0
        d[3 * loose + 1] += 1.0
        s = self.solver_of(mtype=2)
        k = sp.triu((self.k + sp.diags(d)).tocsr(), format="csr")
        out = []
        for heads, pulls in forces:
            f = np.zeros(n3)
            for nodes, n in zip(heads, pulls):
                f[3 * nodes + 2] += n / len(nodes)
            out.append(s.solve(k, f))
        s.free_memory(everything=True)
        return out

    def compliance(self, turned):
        """mm per N: how far head i goes forward when head j is pulled, rollers holding in both ways (they stay pressed at work)."""
        heads, lines = self.places(turned)
        us = self.solve(np.concatenate(lines), [(heads, row) for row in np.eye(3) * 100])
        return np.array([[u[3 * h + 2].mean() for h in heads] for u in us]).T / 100

    def stress(self, turned, pulls):
        """MPa, and N on each roller, with rollers that only push."""
        x = self.x
        heads, lines = self.places(turned)
        held = np.concatenate(lines)
        on = np.ones(len(held), bool)
        for _ in range(40):
            u = self.solve(held[on], [(heads, pulls)])[0]
            now = u[3 * held + 2] > 0
            if (now == on).all():
                break
            on = now
        s = np.einsum("jk,egkl,el->egj", self.d, self.b, u[self.dof], optimize=True)
        vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
        from scipy.spatial import cKDTree
        spots = x[self.tets[:, :4]].mean(1)
        keep = cKDTree(x[np.concatenate([held, *heads])]).query(spots)[0] > .8
        order, vol = np.argsort(vm[keep]), self.w.sum(1)
        level = vm[keep][order][np.searchsorted(np.cumsum(vol[keep][order]) / vol[keep].sum(), .9995)]
        loads, k = [], 0
        for line in lines:
            loads.append(float((1e7 * u[3 * line + 2] * on[k:k + len(line)]).sum()))
            k += len(line)
        return float(level), loads


def spot(a):
    return AT * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])


def tipped(c, total, moment=KNOCK, uneven=(0.0, 0.0, 0.0)):
    """The tool as one stiff body on three balls that only push, held by three heads on the ring's springs (c, mm/N), tightened to `total` N.
    Returns for the worst way of tipping the N at the three heads, and the N on the three balls."""
    k = np.linalg.inv(c)
    take = (total - (k @ np.array(uneven)).sum()) / k.sum()
    p0 = k @ (take + np.array(uneven))
    h, b = np.array([spot(a) for a in HEADS]), np.array([spot(a) for a in BALLS])
    lever_h, lever_b = np.c_[np.ones(3), h], np.c_[np.ones(3), b]       # lift of a place = z + a x + b y
    worst = None
    for way in range(0, 360, 5):
        m = 1000 * moment * np.array([0, math.cos(math.radians(way)), math.sin(math.radians(way))])
        on = np.ones(3, bool)
        for _ in range(12):
            # what pulls the tool away (m) is held by the heads (p0 + k lift) less what the balls push (stiff, only while pressed)
            a = lever_h.T @ k @ lever_h + BALL_STIFF * lever_b[on].T @ lever_b[on]
            start = lever_h.T @ p0                                       # the balls' push at rest balances the heads
            q = np.linalg.solve(a, m - start)
            lift = lever_b @ q
            now = lift < 0
            if (now == on).all():
                break
            on = now
        p = p0 + k @ (lever_h @ q)
        balls = np.where(on, -BALL_STIFF * lift, 0)
        if worst is None or p.max() > worst[0].max():
            worst = p, balls, way, lift.max()
    return p0, *worst


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--thick", type=float, nargs="*", default=[4.6])
    p.add_argument("--slope", type=float, default=4.0)
    p.add_argument("--size", type=float, default=2.2)
    a = p.parse_args()
    sys.path[:0] = [str(REPO / "CAD"), str(REPO / "arm")]
    import fea
    OUT.mkdir(parents=True, exist_ok=True)
    found = {}
    for thick in a.thick:
        body, rise = shape(thick, a.slope)
        file = OUT / f"wedge-ring-{thick:g}.step"
        step(body, file)
        cc = volume(body) / 1000
        ring = Bent(fea, file, thick, a.slope, a.size)
        print(f"\nRing {thick:g} mm, ramps {a.slope:g} degrees ({rise:.4f} mm a degree): {cc:.2f} cm3, {cc * 7.85:.0f} g in steel, {cc * 2.81:.0f} g in 7075. {len(ring.x)} nodes")
        row = {"cm3": cc, "rise": rise, "at": {}}
        for turned in (13.0, 21.0, 29.0):
            c = ring.compliance(turned)
            row["at"][f"{turned:g}"] = here = {"compliance": c.tolist()}
            print(f"  turned {turned:2.0f}: all three heads pulled alike move {', '.join(f'{v:.4f}' for v in c.sum(1) * 100)} mm for 100 N each in steel, {STEEL / ALU:.2f} times that in 7075")
            for name, modulus in (("steel", STEEL), ("7075", ALU)):
                for total in (400.0, 1000.0, 1230.0):
                    p0, now, balls, way, lift = tipped(c * STEEL / modulus, total)
                    calm, rollers = ring.stress(turned, p0)
                    hard, pressed = ring.stress(turned, np.clip(now, 0, None))
                    here[f"{name} {total:g}"] = dict(at_rest=p0.tolist(), mpa=calm, rollers=rollers, knock=now.tolist(), knock_mpa=hard, knock_rollers=pressed, balls=balls.tolist(), lift=lift)
                    print(f"    {name:<5} {total:5.0f} N: heads {p0.min():4.0f} to {p0.max():4.0f} N, {calm:4.0f} MPa, rollers up to {max(rollers):4.0f} N | in the knock heads up to {now.max():4.0f} N, "
                          f"{hard:4.0f} MPa, rollers {min(pressed):4.0f} to {max(pressed):4.0f} N, a ball {balls.max():5.0f} N, the tool gapes {lift:.2f} mm")
        found[f"{thick:g}"] = row
    old = OUT / "wedge-ring.json"
    known = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
    known = {k: v for k, v in known.items() if "at" in v} | found
    old.write_text(json.dumps(known, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
