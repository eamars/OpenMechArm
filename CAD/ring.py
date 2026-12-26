"""How far the lock ring is stressed and how far it bends, by finite elements on its STEP file.

Run:  python CAD/ring.py                    every case, on a mesh of 2 mm (a quarter of a minute)
      python CAD/ring.py 1.5 other.step     a finer mesh, another ring

Three stacks of springs press on the ring's front, three screw heads hold its back, and nothing else touches it as long as it stands still.
To open or shut it, the studs of a tool's holder push at its lever ends while the flange turns with the springs and the heads. The heads and the springs
rub against that, and the heads have to climb over the edges of their seats, or up the ramps, which are a little steeper. Both studs push alike only if everything
is true: with one stud alone the hub in the ring's bore takes the other half.

CAD/tool_mount.py asks this file. The way of counting is that of CAD/fea.py: the level that all but the worst 0.05 % of the ring stays under, and what
lies within 0.8 mm of a place where a force goes in is left out, as a sharp edge has no true stress there.
"""

from __future__ import annotations

import math
import sys
from functools import lru_cache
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

E, NU = 206000.0, 0.3           # steel
FILE = HERE / "wrist" / "lock-ring.step"
BACK = D.FLANGE + D.MOUNT_GAP - D.STUD_LONG - D.RING_SEAT       # the locked ring's back, over J6's output
LOCKED, RIDGE, PAST = 0.0, *(math.degrees(way / D.MOUNT_AT) for way in (D.RING_WAY[0], D.RING_WAY[1] + 2.1))      # degrees from locked: the heads in their seats, on the edge, and just past it, where they pull the ring's thinnest places
SPRING_EDGE = (5.6, 6.35)       # a disc spring presses with its rim: from and to this far from its middle
END, BOTH = D.RING_LEVER[1] / 2, (D.RING_LEVER[1] + D.HOLDER_STUD) / 2         # radius of a lever end; its middle to a stud's when they touch
LEAN = math.asin((D.HOLDER_STUDS[0] - D.RING_LEVER[0] + END) / BOTH)          # how far a stud's push leans inwards
STUD_AT = (D.RING_LEVER[0] - END + END * math.sin(LEAN), END * math.cos(LEAN))  # where it meets the round lever end: how far out, how far to its side


class Ring:
    def __init__(self, file=FILE, size=2.0):
        self.x, self.tets = fea.mesh([Path(file).resolve()], size, finest=3)
        x, tets = self.x, self.tets
        self.b, self.w = fea.b_matrices(x, tets)
        lam, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
        self.d = np.diag([2 * mu] * 3 + [mu] * 3)
        self.d[:3, :3] += lam
        ke = np.einsum("egji,jk,egkl,eg->eil", self.b, self.d, self.b, self.w, optimize=True)
        self.dof = (3 * tets[:, :, None] + np.arange(3)).reshape(len(tets), 30)
        self.k = sp.csr_matrix((ke.ravel(), (np.repeat(self.dof, 30, 1).ravel(), np.tile(self.dof, (1, 30)).ravel())), shape=(3 * len(x),) * 2)
        self.middle = np.array(mounts.on_flange(0, 0, 0.0))
        self.high = x[:, 0] - self.middle[0]
        self.away = np.linalg.norm((x - self.middle)[:, 1:], axis=1)

    def _way(self, angle):
        """Outwards at this angle, and towards larger angles there: in the arm's directions."""
        return tuple(np.array(mounts.on_flange(1, a, 0.0)) - self.middle for a in (angle, angle + 90))

    def _near(self, angle):
        return np.linalg.norm((self.x - np.array(mounts.on_flange(D.MOUNT_AT, angle, 0.0)))[:, 1:], axis=1)

    def _spread(self, f, nodes, force):
        f[(3 * nodes[:, None] + np.arange(3)).ravel()] += np.tile(force / len(nodes), len(nodes))

    def case(self, turned, spring, push=0.0, share=0.5, climb=0.0, rub=0.0):
        """MPa in the ring, and how far it bends back at each spring, mm.
        turned = degrees from locked; spring = N of each stack; push = N of both studs together, the first lever end taking `share` of it,
        below zero to open the ring, above to shut it;
        climb, rub = what each head and each stack drag, as a part of the spring's force."""
        x, n3, way = self.x, 3 * len(self.x), np.sign(push)
        f, springs, heads, pushed = np.zeros(n3), [], [], []
        for a in D.MOUNT_SPRINGS:
            far = self._near(a + turned)
            nodes = np.where((abs(self.high - BACK - D.RING) < .02) & (far > SPRING_EDGE[0]) & (far < SPRING_EDGE[1]))[0]
            self._spread(f, nodes, np.array([-spring, 0, 0]) - rub * spring * way * self._way(a + turned)[1])
            springs.append(nodes)
        level = BACK + (0.0 if turned else D.RING_SEAT)
        for a in D.MOUNT_STUDS:
            nodes = np.where((abs(self.high - level) < .025) & (self._near(a + turned) < D.STUD_HEAD / 2))[0]
            self._spread(f, nodes, -climb * spring * way * self._way(a + turned)[1])
            heads.append(nodes)
        for a, part in zip(D.RING_LEVERS, (share, 1 - share)):
            if push * part:
                out, on = self._way(a)
                at = STUD_AT[0] * out - way * STUD_AT[1] * on
                nodes = np.where(np.linalg.norm((x - self.middle - at)[:, 1:], axis=1) < 1.0)[0]
                self._spread(f, nodes, abs(push) * part * (way * math.cos(LEAN) * on - math.sin(LEAN) * out))
                pushed.append(nodes)
        if min(map(len, [*springs, *heads, *pushed])) < 3:
            raise RuntimeError("a place where the ring is touched has no nodes: is it drawn otherwise now?")
        # what only presses and never pulls: the heads, along the axis; the hub, outwards on the bore
        head, hub = np.concatenate(heads), np.where(self.away < D.RING_BORE / 2 + .02)[0]
        radial = (x[hub] - self.middle)[:, 1:] / self.away[hub][:, None]
        on_head, on_hub = np.ones(len(head), bool), np.ones(len(hub), bool) if push else np.zeros(len(hub), bool)
        for _ in until("the ring touches where it is pressed, and only there", 25):
            h, r = hub[on_hub], radial[on_hub]
            rows, cols, vals = [3 * head[on_head]], [3 * head[on_head]], [np.full(on_head.sum(), 1e7)]
            for i in range(2):
                for j in range(2):
                    rows.append(3 * h + 1 + i), cols.append(3 * h + 1 + j), vals.append(1e6 * r[:, i] * r[:, j])
            loose = 3 * hub[::max(1, len(hub) // 40)]           # and a hair of hold for a ring that nothing would keep from drifting
            for i in (1, 2):
                rows.append(loose + i), cols.append(loose + i), vals.append(np.full(len(loose), 30.0))
            hold = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n3, n3))
            solver = PyPardisoSolver(mtype=2)
            u = solver.solve(sp.triu((self.k + hold).tocsr(), format="csr"), f)
            solver.free_memory(everything=True)
            now_head = u[3 * head] < 0                          # the springs press the ring onto the heads: towards J6
            now_hub = ((u[3 * hub + 1] * radial[:, 0] + u[3 * hub + 2] * radial[:, 1]) < 0) & bool(push)
            if (now_head == on_head).all() and (now_hub == on_hub).all():
                break
            on_head, on_hub = now_head, now_hub
        s = np.einsum("jk,egkl,el->egj", self.d, self.b, u[self.dof], optimize=True)
        vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
        spots = x[self.tets[:, :4]].mean(1)
        keep = cKDTree(x[np.concatenate([head, *pushed, hub[on_hub]])]).query(spots)[0] > .8
        order, vol = np.argsort(vm[keep]), self.w.sum(1)
        level = vm[keep][order][np.searchsorted(np.cumsum(vol[keep][order]) / vol[keep].sum(), .9995)]
        worst = spots[np.argmax(np.where(keep, vm, 0))] - self.middle
        self.worst = (math.degrees(math.atan2(-worst[1], worst[2])) % 360, math.hypot(*worst[1:]))
        return float(level), [float(-u[3 * n].mean()) for n in springs]


def studs(spring, slope, rub):
    """What a holder's studs push together, N, and what each head drags, as a part of the spring's force."""
    climb = math.tan(math.radians(slope) + math.atan(rub))
    return 3 * spring * (climb + rub) * D.MOUNT_AT / (STUD_AT[0] * math.cos(LEAN) - STUD_AT[1] * math.sin(LEAN)), climb


def turnings(spring, slope, rub):
    """Every way a holder's studs turn the ring over the edge, as Ring.case takes them: open or shut, with both studs alike or with one."""
    push, climb = studs(spring, slope, rub)
    return [(RIDGE, spring, way * push, share, climb, rub) for way in (-1, 1) for share in (0.5, 1.0, 0.0)]


def pushed(torque):
    """What a holder's studs push together, N, as J6 turns the ring with so many N·m."""
    return 1000 * torque / (STUD_AT[0] * math.cos(LEAN) - STUD_AT[1] * math.sin(LEAN))


def jammed(spring, torque, rub):
    """The same with a ring that does not turn, in its seats or on the edge, while J6 pushes with so many N·m: what holds it is taken to sit at the heads."""
    push = pushed(torque)
    return [(at, spring, way * push, share, 1000 * torque / (3 * spring * D.MOUNT_AT) - rub, rub) for at in (LOCKED, RIDGE) for way in (-1, 1) for share in (0.5, 1.0, 0.0)]


@lru_cache
def _drawn():
    return Ring()


def one(case):
    """One case of the ring as drawn, for a pool of processes: each meshes it once."""
    return _drawn().case(*case)


def main() -> int:
    import tool_mount as T
    size, file = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0, Path(sys.argv[2]) if len(sys.argv) > 2 else FILE
    ring, spring = Ring(file, size), T.SPREAD[1] * T.spring(T.RIDGE)
    where = lambda: f"highest at {ring.worst[0]:.0f} degrees, {ring.worst[1]:.0f} mm out"
    print(f"{file.name}, {len(ring.x)} nodes, springs of {spring:.0f} N")
    for turned in (LOCKED, RIDGE, PAST):
        mpa, bends = ring.case(turned, spring)
        print(f"  turned {turned:3.0f} degrees, no push     {mpa:4.0f} MPa, {where()}; bends {', '.join(f'{b:.3f}' for b in bends)} mm at the springs")
    for case in turnings(spring, T.SLOPE, T.RUB[1]):
        push, share = case[2:4]
        mpa, _ = ring.case(*case)
        print(f"  {'opening' if push < 0 else 'shutting'}, studs push {abs(push) * share:3.0f} and {abs(push) * (1 - share):3.0f} N  {mpa:4.0f} MPa, {where()}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
