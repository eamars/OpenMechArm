"""Which ways the touch probe can touch what else stands on v2's bench, and a ball plate that would have to be made: the printing plate's top, the posts of the two holders on the bench, three or four balls.

Run:  python docs/developments_plans/ADR-018-v3/measuring/reach_more.py          some minutes, all cores. Writes out/software/v3/ways-<what>.npy, one row a way: place (3), face (3), which body, six joints (radians)

The base plate's own ways are those of docs/developments_plans/ADR-013-v2/research/probe_touches.py, found on today's arm with its skin.
"""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / "out" / "software" / "v3"                  # what one script makes for the next; not kept in git
OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(REPO / n) for n in ("docs/developments_plans/ADR-013-v2/research", "sim/apps", "sim", "CAD", "CAD/probe", "arm")]
from workers import side_by_side  # noqa: E402
import mujoco  # noqa: E402
import probe_touches as pt  # noqa: E402

t = pt.t
RB = 5.0                                    # a ball of Ø10
MID = 350.0
BALLS = [(MID - 110, -100.0, 60.0), (MID - 110, 100.0, 60.0), (MID + 110, 0.0, 60.0), (MID, 0.0, 140.0)]      # arm/measuring.py: over the printing plate's place
POST_R = 10.0


def posts():
    """The four posts of the two holders on the bench: name, x, y."""
    out = []
    for name in ("hotend", "gripper"):
        frame = t.holder_at(name)
        for i, (x, y) in enumerate(t.dims.HOLDER_POSTS):
            out.append((f"holder, {name}, post {i + 1}", *(frame @ [x, y, 0, 1])[:2]))
    return out


def lots():
    """(what, body, name of the thing touched, place, face, ways to hold the probe)"""
    out = []
    lean = [(0, 0, r) for r in (0, 90, 180, 270)] + [(a, s, r) for a in (15, 30, 45) for s in range(0, 360, 45) for r in (0, 90, 180, 270)]
    for x in np.linspace(-115, 115, 5):
        for y in np.linspace(-115, 115, 5):
            out.append(("bed", 0, "hot plate", (MID + x, y, 40.0), (0, 0, 1.0), lean))
    for k, (name, x, y) in enumerate(posts()):
        for a in np.arange(0, 360, 30):
            n = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
            for z in (40.0, 80.0, 120.0):
                out.append(("posts", k, name, tuple(np.array([x, y, z]) + POST_R * n), tuple(n), [(b, s + 10, r) for b in (0, 15, 45, 70, 90) for s in range(0, 360, 30) for r in (0, 90, 180, 270)]))
    for k, c in enumerate(BALLS):
        for high in (0, 30, 60, 90):
            for a in ([0] if high == 90 else range(0, 360, 45)):
                e, b = math.radians(high), math.radians(a)
                n = np.array([math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e)])
                out.append(("balls", k, "ball", tuple(np.array(c) + RB * n), tuple(n), lean))
    return out


bench = None


def begin():
    global bench
    bench = pt.Bench(0.0)
    m = bench.model
    # what may be near as the tip touches: the tip and stylus against the thing itself
    bench.plain = bench.free


def free(joints, target, balls):
    m, d = bench.model, bench.data
    m.geom_margin[:] = 0.003
    t.place(m, d, np.degrees(joints), pt.PROBE, 0.0)
    mujoco.mj_collision(m, d)
    for c in d.contact[:d.ncon]:
        a, b = c.geom1, c.geom2
        ours = bench.arm[a] or bench.tool[a], bench.arm[b] or bench.tool[b]
        if frozenset((a, b)) in bench.always or all(ours) and c.dist > 0.0003 or not any(ours) or bench.tool[a] and bench.tool[b]:
            continue
        if c.dist > 0.003 and (bench.base[a] and bench.arm[b] or bench.base[b] and bench.arm[a]):
            continue
        pair = bench.names[a], bench.names[b]
        if any(target in n for n in pair) and any(n in ("touch probe, tip", "touch probe, stylus") for n in pair) and c.dist > -0.0001:
            continue
        if bench.tool[a] != bench.tool[b] and all(ours) and any(n.startswith(("tool flange", "lock ring", "wires", "contact", "camera")) for n in pair):
            continue
        return False
    if balls:                                       # the balls on their posts are not in the simulator: the probe's body and the arm keep clear of them by hand
        hand = t.ARM.fk(joints)
        z, tip = hand[:3, 2], hand[:3, 3] + hand[:3, 2] * 95.5
        for bx, by, bz in BALLS:
            for top in np.linspace(12.0, bz, 8):
                p = np.array([bx, by, top])
                for far, wide in ((8.0, 1.5), (20.0, 1.5), (31.0, 6.0), (36.0, 20.0), (55.0, 20.0), (75.0, 22.0), (95.0, 45.0)):
                    r = RB if top == bz else 3.0
                    if np.linalg.norm(tip - z * far - p) < wide + r + (0.0 if far < 30 else 3.0):
                        return False
    return True


def one(lot):
    what, body, target, place, face, hows = lot
    bench.free = lambda q: free(q, target, what == "balls")
    rows = []
    for how in hows:
        z = np.array([math.sin(math.radians(how[0])) * math.cos(math.radians(how[1])), math.sin(math.radians(how[0])) * math.sin(math.radians(how[1])), -math.cos(math.radians(how[0]))])
        if np.dot(face, z) > 0.35:                   # it would touch with the side its stylus is on
            continue
        q = bench.way(np.array(place), np.array(face), *how)
        if q is not None:
            rows.append((what, [*place, *face, body, *q]))
    return rows


if __name__ == "__main__":
    with side_by_side(20, initializer=begin) as pool:
        got = {}
        for rows in pool.map(one, lots(), chunksize=4):
            for what, row in rows:
                got.setdefault(what, []).append(row)
    for what, rows in got.items():
        rows = np.array(rows)
        np.save(OUT / f"ways-{what}.npy", rows)
        print(what, len(rows), "ways at", len(np.unique(rows[:, :3].round(3), axis=0)), "places; by body:", {int(b): int((rows[:, 6] == b).sum()) for b in np.unique(rows[:, 6])})
