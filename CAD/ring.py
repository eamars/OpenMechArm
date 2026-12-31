"""The lock ring and the tool flange's wall by finite elements on their STEP files: how far the ring gives, and how hard both are stressed.

Run:  python CAD/ring.py                    some two minutes
      python CAD/ring.py 1.8 other.step     a finer mesh, another ring

The ring lies between the tool's three screw heads, which press on its flat back, and the three pads in the flange's wall, on which its front rests with three
shallow ramps. So it is bent like a plate between six places, and that bending is the lock's only spring. The wall behind is bent between the pads and the three balls.

What is asked of both, for three angles at which the lock may stop:
1. the ring's give: one head after the other pulls, and all three heads move
2. a tool on its three balls, held by that spring and tipped from every side by the hardest knock that J6's bearing stands: the pull at each head, the push at each ball
3. those forces on the ring, on pads that only push, and on the wall: the stress
CAD/tool_mount.py asks this file. The way of counting is that of CAD/fea.py: the level that all but the worst 0.05 % stays under, and what lies within 0.8 mm of a
place where a force goes in is left out, as a sharp edge has no true stress there.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from pypardiso import PyPardisoSolver
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent / "arm")) if p not in sys.path]
import dims as D  # noqa: E402
import fea  # noqa: E402
import mounts  # noqa: E402
from looked import until  # noqa: E402

RING, FLANGE = HERE / "wrist" / "lock-ring.step", HERE / "wrist" / "tool-flange.step"
ALU_7075, ALU_6061 = (71700.0, 0.33), (69000.0, 0.33)       # MPa; the ring's and the flange's
POM = 3000.0                    # MPa: the pads', pressed for half a minute at 20 degrees (Hostaform C 9021's product manual, figure 8). In the heat and with the years it is less, and the ring is spared
BACK = D.RING_BACK              # the shut ring's back, over J6's output
TURNS = (13.0, 21.0, 29.0)      # degrees from open at which the lock is looked at: the earliest it may stop, as a rule, the latest
BALL_STIFF = 80000.0            # N/mm along J6's axis, one ball on its two pins (by Hertz, at some 300 N)


def spot(angle, r=D.MOUNT_AT):
    return r * np.array([math.cos(math.radians(angle)), math.sin(math.radians(angle))])


class Part:
    """One part as solid elements, its nodes in the mount's own frame: two across, angles from up towards larger ones, and the height over J6's output."""

    def __init__(self, file, metal, size):
        x, self.tets = fea.mesh([Path(file).resolve()], size, finest=3)
        middle = np.array(mounts.on_flange(0, 0, 0.0))
        self.x = np.column_stack([(x - middle) @ (np.array(mounts.on_flange(1, a, 0.0)) - middle) for a in (0, 90)] + [x[:, 0] - middle[0]])
        self.b, self.w = fea.b_matrices(self.x[:, [0, 1, 2]], self.tets)
        e, nu = metal
        lam, mu = e * nu / ((1 + nu) * (1 - 2 * nu)), e / (2 * (1 + nu))
        self.d = np.diag([2 * mu] * 3 + [mu] * 3)
        self.d[:3, :3] += lam
        ke = np.einsum("egji,jk,egkl,eg->eil", self.b, self.d, self.b, self.w, optimize=True)
        self.dof = (3 * self.tets[:, :, None] + np.arange(3)).reshape(len(self.tets), 30)
        self.k = sp.csr_matrix((ke.ravel(), (np.repeat(self.dof, 30, 1).ravel(), np.tile(self.dof, (1, 30)).ravel())), shape=(3 * len(self.x),) * 2)
        self.middles = self.x[self.tets[:, :4]].mean(1)

    def beside(self, angle):
        """Each node's place in the direction of this angle, and to its side."""
        out = spot(angle, 1.0)
        return self.x[:, :2] @ out, self.x[:, 1] * out[0] - self.x[:, 0] * out[1]

    def moves(self, stiff, loads):
        """How the part moves under each of these loads, held by so many N/mm at each of its 3 x nodes ways."""
        solver, k = PyPardisoSolver(mtype=2), sp.triu((self.k + sp.diags(stiff)).tocsr(), format="csr")
        out = [solver.solve(k, f) for f in loads]
        solver.free_memory(everything=True)
        return out

    def strained(self, u):
        return np.einsum("jk,egkl,el->egj", self.d, self.b, u[self.dof], optimize=True).astype(np.float32)

    def level(self, s, keep):
        """MPa that all but the worst 0.05 % of what is kept stays under, and where the worst is: angle, how far out, how high."""
        s = s[keep]
        vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
        order, vol = np.argsort(vm), self.w.sum(1)[keep]
        at = order[min(np.searchsorted(np.cumsum(vol[order]) / vol.sum(), .9995), len(order) - 1)]
        p = self.middles[keep][at]
        return float(vm[at]), (math.degrees(math.atan2(p[1], p[0])) % 360, math.hypot(p[0], p[1]), float(p[2]))


class Ring(Part):
    def __init__(self, file=RING, size=2.0):
        super().__init__(file, ALU_7075, size)

    def touched(self, turned):
        """The nodes under each head and on each pad, the ring turned so many degrees from open, and how stiff the pad is behind each of its nodes, N/mm."""
        heads, pads, stiff, top = [], [], [], BACK + D.RING
        for a in D.MOUNT_STUDS:
            far = np.hypot(*(self.x[:, :2] - spot(a + D.MOUNT_TURN - turned)).T)
            heads.append(np.where((abs(self.x[:, 2] - BACK) < .02) & (far < D.STUD_HEAD / 2 - .1))[0])
        for a in D.MOUNT_PADS:
            out, side = self.beside(a + D.MOUNT_TURN - turned)
            angle = np.degrees(np.arctan2(side, out))
            ramp = top - D.RAMP_RISE * (angle + D.RAMP_ENDS - turned)               # how high the ramp is there; past its end the ring's front lies lower than the pad's face
            on = (abs(out - D.PAD_AT) < D.PAD[1] / 2) & (abs(side) < D.PAD[0] / 2) & (np.hypot(out - D.PAD_SCREW_AT, side) > D.PAD_HEAD[0] / 2) & (abs(self.x[:, 2] - ramp) < .02) & (ramp < top + .01)
            nodes = np.where(on)[0]
            u, v = np.meshgrid(np.arange(D.PAD_AT - D.PAD[1] / 2, D.PAD_AT + D.PAD[1] / 2, .1) + .05, np.arange(-D.PAD[0] / 2, D.PAD[0] / 2, .1) + .05)     # its face in small squares, each on the nearest node
            u, v = u.ravel(), v.ravel()
            bears = (np.hypot(u - D.PAD_SCREW_AT, v) > D.PAD_HEAD[0] / 2) & (np.degrees(np.arctan2(v, u)) + D.RAMP_ENDS - turned > 0)
            near = cKDTree(np.column_stack([out[nodes], side[nodes]])).query(np.column_stack([u, v])[bears])[1]
            pads.append(nodes)
            stiff.append(np.bincount(near, minlength=len(nodes)) * .01 * POM / (D.PAD_OUT + D.PAD_DEEP))
        if min(map(len, heads + pads)) < 4:
            raise RuntimeError(f"too few nodes where the ring is touched: {[len(n) for n in heads + pads]}")
        return heads, pads, stiff

    def _solve(self, held, stiff, heads, pulls):
        loose = np.arange(0, len(self.x), max(1, len(self.x) // 300))
        d = np.full(3 * len(self.x), 0.0)
        d[3 * held + 2] = stiff
        d[3 * loose] += 1.0                                 # nothing pushes sideways: a hair of hold, or it would drift
        d[3 * loose + 1] += 1.0
        d[3 * loose + 2] += 1e-3
        loads = []
        for row in pulls:
            f = np.zeros(3 * len(self.x))
            for nodes, n in zip(heads, row):
                f[3 * nodes + 2] += n / len(nodes)
            loads.append(f)
        return self.moves(d, loads)

    def give(self, turned):
        """mm for each N: how far head i goes towards the tool when head j is pulled. The pads hold both ways: at work they stay pressed."""
        heads, pads, stiff = self.touched(turned)
        us = self._solve(np.concatenate(pads), np.concatenate(stiff), heads, np.eye(3) * 100)
        return np.array([[u[3 * h + 2].mean() for h in heads] for u in us]).T / 100

    def stress(self, turned, pulls):
        """MPa and where, and N on each pad."""
        heads, pads, stiff = self.touched(turned)
        held, k = np.concatenate(pads), np.concatenate(stiff)
        on = np.ones(len(held), bool)
        for _ in until("the ring presses only where it touches", 40):
            u = self._solve(held[on], k[on], heads, [pulls])[0]
            now = u[3 * held + 2] > 0
            if (now == on).all():
                break
            on = now
        far = cKDTree(self.x[np.concatenate([held, *heads])]).query(self.middles)[0] > .8
        push = np.split(np.where(on, k * u[3 * held + 2], 0.0), np.cumsum([len(p) for p in pads])[:-1])
        return *self.level(self.strained(u), far), [float(p.sum()) for p in push]


class Wall(Part):
    """The tool flange on J6. Six unit loads are solved once, one at each ball and each pad, and added up."""

    def __init__(self, file=FLANGE, size=2.2):
        super().__init__(file, ALU_6061, size)
        high, away = self.x[:, 2], np.hypot(self.x[:, 0], self.x[:, 1])
        hold = np.zeros(3 * len(self.x))
        hold[(3 * np.where((abs(high) < .02) & (away > D.CABLE_HOLE / 2 + 1))[0][:, None] + np.arange(3)).ravel()] = 1e9          # it sits on J6's output
        apart = (D.BALL + D.SEAT_PIN) / 2 * math.sin(math.radians(45))                                        # each ball's two pins stand so far to its sides
        loads, touched = [], []
        for a in D.MOUNT_SEATS:                             # 1 N on a ball: half down on the floor under each pin, half outwards on the pocket's side beside it
            f, (out, side) = np.zeros(3 * len(self.x)), self.beside(a)
            along = (out > 28.2) & (out < 38.2)
            for way in (-1, 1):
                floor = np.where(along & (abs(high - D.FLANGE + D.SEAT_DEEP) < .02) & (abs(side - way * apart) < .8))[0]
                wall = np.where(along & (abs(side - way * (apart + D.SEAT_PIN / 2)) < .02) & (abs(high - D.FLANGE + .8) < .9))[0]
                f[3 * floor + 2] -= .5 / len(floor)
                for i, k in enumerate(spot(a + 90, 1.0)):
                    f[3 * wall + i] += way * .5 * k / len(wall)
                touched += [floor, wall]
            loads.append(f)
        for a in D.MOUNT_PADS:
            f, (out, side) = np.zeros(3 * len(self.x)), self.beside(a)
            floor = np.where((abs(high - D.FLANGE_WALL - D.PAD_DEEP) < .02) & (abs(out - D.PAD_AT) < D.PAD[1] / 2) & (abs(side) < D.PAD[0] / 2))[0]
            f[3 * floor + 2] += 1 / len(floor)
            loads.append(f)
            touched.append(floor)
        if min(map(len, touched)) < 3:
            raise RuntimeError("a place where the flange is touched has no nodes: is it drawn otherwise now?")
        self.s = [self.strained(u) for u in self.moves(hold, loads)]
        self.keep = (cKDTree(self.x[np.concatenate(touched)]).query(self.middles)[0] > .8) & (np.hypot(self.middles[:, 0], self.middles[:, 1]) < D.FLANGE_D / 2 + .5) & (self.middles[:, 2] > D.FLANGE_WALL - 3)

    def stress(self, loads):
        """MPa and where, with so many N on the three balls and the three pads."""
        return self.level(sum(n * s for n, s in zip(loads, self.s)), self.keep)


def _levers(angles, r=D.MOUNT_AT):
    return np.column_stack([np.ones(3), [spot(a, r) for a in angles]])


def tipped(give, total, moment, uneven=(0.0, 0.0, 0.0)):
    """The tool as one stiff body on three balls that only push, held by three heads on the ring's spring, which was tightened to `total` N, each head's height so much uneven, mm.
    For a moment, N·m, from every side: (the heads' pulls at rest), and [(their pulls then, the push on each ball and on each pad, how far the tool gapes, mm)]."""
    k = np.linalg.inv(give)
    p0 = k @ ((total - (k @ np.array(uneven)).sum()) / k.sum() + np.array(uneven))
    h, b, pads, out = _levers(D.MOUNT_STUDS), _levers(D.MOUNT_SEATS), _levers(D.MOUNT_PADS, D.PAD_AT), []
    for way in range(0, 360, 10):
        m = 1000 * moment * np.array([0, *spot(way, 1.0)])
        on = np.ones(3, bool)
        for _ in range(12):                                 # what tips the tool (m) is held by the heads less what the balls push, which only counts while they are pressed
            q = np.linalg.solve(h.T @ k @ h + BALL_STIFF * b[on].T @ b[on], m - h.T @ p0)
            now = b @ q < 0
            if (now == on).all():
                break
            on = now
        p = np.clip(p0 + k @ (h @ q), 0, None)
        out.append((p, np.where(on, -BALL_STIFF * (b @ q), 0), np.linalg.solve(pads.T, h.T @ p), float(max((b @ q).max(), 0))))
    return p0, out


def looked_at(knock, pulls, ring=None, wall=None):
    """Both parts at rest and in the knock, for each angle and each of these pulls, N. One line for each: a dictionary."""
    ring, wall, out = ring or Ring(), wall or Wall(), []
    for turned in TURNS:
        give = ring.give(turned)
        for total in pulls:
            p0, ways = tipped(give, total, knock)
            hard = max(ways, key=lambda w: w[0].max())
            rest, knocked = ring.stress(turned, p0), ring.stress(turned, hard[0])
            walls = max((wall.stress(np.concatenate(w[1:3])) for w in ways), key=lambda s: s[0])
            pads = _levers(D.MOUNT_PADS, D.PAD_AT)
            calm = np.concatenate([np.linalg.solve(_levers(D.MOUNT_SEATS).T, _levers(D.MOUNT_STUDS).T @ p0), np.linalg.solve(pads.T, _levers(D.MOUNT_STUDS).T @ p0)])
            out.append(dict(turned=turned, total=total, give=give, rest=p0, ring=rest[0], ring_knock=knocked[0], ring_at=knocked[1], pads=rest[2], wall=wall.stress(calm)[0], wall_knock=walls[0], wall_at=walls[1],
                            head=max(w[0].max() for w in ways), ball=max(w[1].max() for w in ways), pad=max(w[2].max() for w in ways), gapes=max(w[3] for w in ways)))
    return out


def main() -> int:
    import tool_mount as T
    size, file = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0, Path(sys.argv[2]) if len(sys.argv) > 2 else RING
    ring, wall = Ring(file, size), Wall()
    print(f"{file.name}, {len(ring.x)} nodes, and the flange, {len(wall.x)}; a knock of {T.KNOCK:.0f} N·m")
    for r in looked_at(T.KNOCK, T.pulls(), ring, wall):
        where = lambda p: f"at {p[0]:.0f} degrees, {p[1]:.0f} mm out, {p[2]:.1f} high"
        print(f"  shut at {r['turned']:.0f}, {r['total']:5.0f} N: heads {min(r['rest']):.0f} to {max(r['rest']):.0f} N; ring {r['ring']:3.0f} MPa, {r['ring_knock']:3.0f} in the knock {where(r['ring_at'])}; "
              f"wall {r['wall']:3.0f}, {r['wall_knock']:3.0f} {where(r['wall_at'])}; then a head {r['head']:.0f} N, a ball {r['ball']:.0f}, a pad {r['pad']:.0f}; gapes {r['gapes']:.2f} mm; "
              f"100 N at each head give {', '.join(f'{100 * v:.3f}' for v in r['give'].sum(1))} mm")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
