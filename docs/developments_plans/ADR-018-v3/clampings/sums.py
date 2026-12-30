"""The sums behind README.md: what 0.1 mm of shift, and 0.1 mm of lean over 100, between two clampings of a part does. Reads the repo, changes nothing.
Run from the repo's root:  python docs/developments_plans/ADR-018-v3/clampings/sums.py [screws|tool|mount]"""
import inspect, math, sys
import numpy as np
sys.path[:0] = ["CAD", "arm", "sim", "sim/apps"]
want = sys.argv[1:] or ["screws", "tool", "mount"]
SHIFT, LEAN = 0.1, 0.001

if "screws" in want:
    # a seat whose pocket and holes come from two clampings: the joint is held by the pocket and may turn in it; every screw has to go in
    print("screws: parts in a hundred in which one binds, the joint turned as well as can be")
    luck = np.random.default_rng(1)
    def disc(r, shape):
        a, d = luck.uniform(0, 2 * np.pi, shape), r * np.sqrt(luck.uniform(0, 1, shape))
        return np.stack([d * np.cos(a), d * np.sin(a)], -1)
    for name, circle, n in (("J2: 12 M3 on 84", 84.0, 12), ("J6: 8 M3 on 64", 64.0, 8)):
        for hole in (3.4, 3.6):
            row = []
            for s in (0.0, 0.05, 0.10, 0.125, 0.15, 0.20):
                N = 20000
                at = 2 * np.pi * np.arange(n) / n
                way = luck.uniform(0, 2 * np.pi, N)
                gap = disc(0.03, (N, n)) + disc(0.05, (N, n)) + s * np.stack([np.cos(way), np.sin(way)], -1)[:, None]
                radial = (gap * np.stack([np.cos(at), np.sin(at)], -1)).sum(-1)
                along = (gap * np.stack([-np.sin(at), np.cos(at)], -1)).sum(-1)
                room = (hole - 3.0) / 2
                turns = np.linspace(-0.2, 0.2, 81)
                worst = np.min([np.hypot(radial, along + t).max(1) for t in turns], 0)
                row.append(f"{s:.3f}: {100 * (worst > room).mean():5.1f}")
            print(f"  {name}, holes {hole}:  " + "   ".join(row))

if "tool" in want:
    import kinematics, tolerance as T, reach
    arm = kinematics.load()
    plate = T.poses(arm, 125.0)
    meant = np.array([arm.fk(q)[:3, 3] for q in plate])
    zero = [(np.array(a, float), np.array(p, float), np.eye(4), 0.0) for a, p in zip(arm.axes, arm.points)]
    PARTS = [("base top", None), ("shoulder bracket", 0), ("upper arm", 1), ("forearm and its end wall", 2), ("wrist bracket 1", 3), ("wrist bracket 2", 4), ("tool flange", 5)]
    print("\ntool: mm it is off over the plate, before measuring, when a part's two seats are shifted by 0.1 or leaned by 0.1 over 100 to each other (worst way, worst place)")
    def off(k, move):
        built = list(zero)
        if k is None:
            t = np.linalg.inv(np.eye(4))
            got = np.array([(move @ np.append(T.tool(arm, built, q), 1))[:3] for q in plate])
        else:
            a, p, _, z = built[k]
            built[k] = (a, p, move, z)
            got = np.array([T.tool(arm, built, q) for q in plate])
        return np.linalg.norm(got - meant, axis=1).max(), T.fitted(got, meant).max()
    for name, k in PARTS:
        at = np.array(arm.points[k] if k is not None else [0, 0, 118.0], float)
        far = np.array(arm.points[k + 1], float) if k is not None and k < 5 else np.array(arm.home[:3, 3]) if k == 5 else np.array(arm.points[0], float)
        s, l = [], []
        for e in np.eye(3):
            m = np.eye(4); m[:3, 3] = SHIFT * e
            s.append(off(k, m))
            l.append(off(k, T.about(e, far, LEAN)))
        print(f"  {name:<28} shift {max(v[0] for v in s):5.2f} (left once the plate is probed {max(v[1] for v in s):5.3f})    lean {max(v[0] for v in l):5.2f} (left {max(v[1] for v in l):5.3f})")
    print("\ntool: usual arm and worst in 20, mm off its place before measuring, by how square a part's two seats are over the seat")
    for sq in (0.05, 0.1, 0.2, 0.4):
        rng = np.random.default_rng(1)
        allow = lambda s: (T.general(s[3]), sq / s[0], T.FLAT / s[1], 0.1, 0.03 / s[2])
        o, l = [], []
        for _ in range(200):
            built = T.made(arm, rng, allow)
            got = np.array([T.tool(arm, built, q) for q in plate])
            o.append(np.linalg.norm(got - meant, axis=1).max()); l.append(T.fitted(got, meant).max())
        print(f"  {sq:.2f}: {np.median(o):.2f}, {np.percentile(o, 95):.2f}     left over the plate once it is probed {np.median(l):.2f}, {np.percentile(l, 95):.2f}")

if "mount" in want:
    import tool_mount as M, dims as D
    print("\ntool mount: hub, spring posts and the wall's back (clamping 2) shifted or leaned against the rollers' pockets, ways and switch's bay (clamping 1)")
    src = inspect.getsource(M.latch).replace("@functools.lru_cache\n", "")
    src = src.replace("def latch(count=20_000):", "def latch2(S, count=20_000):").replace("np.linspace(-0.2, 0.2, 5)", "np.linspace(-0.4, 0.4, 9)").replace("np.clip(lies, -0.2, 0.2)", "np.clip(lies, -0.4, 0.4)")
    old = "        return lambda angle: far * np.cos(way - math.radians(angle))"
    assert old in src and "luck = np.random.default_rng(1)" in src
    src = src.replace(old, "        return lambda angle: far * np.cos(way - math.radians(angle)) + S * np.cos(there_way - math.radians(angle))")
    src = src.replace("    off = lambda by: luck", "    there_way = np.random.default_rng(7).uniform(0, 2 * np.pi, count)\n    off = lambda by: luck", 1)
    exec(src, M.__dict__)
    for s in (0.0, 0.05, 0.1, 0.2):
        passes, shut, seats, _, held_in, let_out = M.latch2(s)
        share = lambda bad: 100 * float(bad[passes].mean())
        print(f"  shift {s:.2f}: switches that do not pass as they are set {100 * float((~passes).mean()):5.1f} % (allowed 15), says shut with a head still out {share(shut > seats):.2f} % (0.1), "
              f"says open though locked {share(held_in < 0.05):.2f} % (1), says shut though open {share(let_out < 0):.2f} % (1)")
    src = inspect.getsource(M.heights).replace("def heights(bends, count=200_000):", "def heights2(bends, lean, count=200_000):")
    old = "    wall = D.FLANGE_WALL - off(EXACT, 1)\n"
    assert old in src
    src = src.replace(old, "    w = np.random.default_rng(7).uniform(0, 2 * np.pi, count)\n    wall = D.FLANGE_WALL - off(EXACT, 1) + lean * D.MOUNT_AT * np.cos(np.radians(np.array(D.MOUNT_STUDS))[:, None] - w)\n")
    exec(src, M.__dict__)
    print("  (the ring's bending 0.09 locked and 0.15 on the ridge, from CAD/tool_mount.py)")
    for lean in (0.0, 0.0003, 0.0005, 0.001):
        print(f"  lean {100 * lean:.2f} over 100: " + "; ".join(f"{n} {v:.2f} % ({top:g})" for n, v, top in M.heights2((0.09, 0.15), lean)))
