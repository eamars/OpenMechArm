"""A spring at the shoulder that can be taken off: what it takes off the brake, what holds it on the metal, where it finds room. For v3; changes nothing in the repo.

Run:  python docs/developments_plans/ADR-018-v3/spring/spring.py sums      a quarter of a minute: the kinds of spring against the arm's load in every pose
      python docs/developments_plans/ADR-018-v3/spring/spring.py holds     some seconds: how many times each end stands the chain's pull before it slips
      python docs/developments_plans/ADR-018-v3/spring/spring.py corner    some minutes: the bracket's corner round that screw by finite elements
      python docs/developments_plans/ADR-018-v3/spring/spring.py room      some minutes: the parts in the simulated arm, with skin, wires, holders and tools; `random` only its second half
      python docs/developments_plans/ADR-018-v3/spring/spring.py picture   writes spring.png
      python docs/developments_plans/ADR-018-v3/spring/spring.py warmth    some minutes: sim/heat.py's jobs with and without it

Angles of the shoulder here: up from level, 0 to 110 (the arm's own J2 with its sign turned). Places on the upper arm: x along it from the shoulder's axis, z square to it, mm.
"""
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / p) for p in ("docs/developments_plans/ADR-006-shoulder_motor/under-load", "sim/apps", "sim", "CAD", "arm", "moves")]

# ---- the spring on a chain: a pin on the shoulder bracket, two rollers on the upper arm between which the chain comes out, the spring in a tube along the bar
PIN, PIN_AT = 102.0, 200.0          # mm from the shoulder's axis; degrees, counted as the upper arm rises from the front
GATE = (-20.0, 67.0)                # where the chain comes out, on the upper arm
ROLLER = 8.0                        # radius of the four small ball bearings, 8 x 16 x 5
RATE, WIRE, COIL, FREE, SOLID, MOST, TURNS = 4.302, 4.0, 32.0, 250.0, 82.0, 650.0, 18.5     # Schmid's catalogue of standard springs, class C like DIN 2098: d 4, De 36, Dm 32, L0 250, Lc 82, Fn 650 N at 99 mm, R 4.302
AT_LEAST = 80.0                     # N it is drawn to where the chain is shortest
FRICTION = 23.0                     # N·m, the shoulder's gear (sim/heat.py)
UP = np.arange(-3.0, 110.1, 1.0)


def chain(up):
    """With the upper arm so many degrees up: mm of chain outside the gate; the pull's lever about the shoulder, mm, lifting +; nearest it comes to the axis; the pin; where the chain leaves the roller."""
    b = np.radians(PIN_AT - up)
    pin, found = np.array([PIN * np.cos(b), PIN * np.sin(b)]), []
    for side in (1, -1):            # round the lower roller, or round the upper one
        v = pin - (GATE[0], GATE[1] - side * ROLLER)
        far = np.hypot(*v)
        free = np.sqrt(far ** 2 - ROLLER ** 2)
        way = np.arctan2(v[1], v[0]) + side * np.arctan2(ROLLER, free)
        round_ = (side * (way - np.pi) + 1e-9) % (2 * np.pi)
        if round_ < 1.3 * np.pi:
            along = np.array([np.cos(way), np.sin(way)])
            leaves = pin - free * along
            near = np.hypot(*(leaves + np.clip(-(leaves @ along), 0, free) * along))
            found.append((free + ROLLER * round_, pin[0] * along[1] - pin[1] * along[0], near, pin, leaves))
    return min(found, key=lambda f: f[0])


SHORT = min(chain(u)[0] for u in UP)


def pull(up):
    return AT_LEAST + RATE * (chain(up)[0] - SHORT)


def lifts(up):
    """N·m."""
    return pull(up) * chain(up)[1] / 1000


def loads():
    """The shoulder's load in every pose that the arm can stand in, without spring: rows of (up, elbow, kg in the hand, N·m that hold it up from the front). As balance.py in ADR-006, with the last pose at 110 too."""
    import mujoco
    import poses
    rows = []
    arms = [(0, *poses.build(0.0)), (0, *poses.build(0.0, ("gripper",))), (0, *poses.build(0.0, ("hotend",))), (2, *poses.build(2.0, ("gripper",), poses.grip_out()))]
    lim = np.degrees(arms[0][1].jnt_range)
    for s in np.arange(-110.0, 3.1, 5.0):
        for e in np.arange(-150.0, 150.1, 10.0):
            for r, p in ((0, 0), (0, 45), (0, -45), (0, 90), (0, -90)):
                q = np.array([0.0, s, e, r, p, 0.0])
                if np.all(q > lim[:, 0] - .01) and np.all(q < lim[:, 1] + .01):
                    for kg, m, d, j in arms:
                        d.qpos[:] = np.radians(q)
                        mujoco.mj_fwdPosition(m, d)
                        if poses.dynamics.clear(m, d):
                            rows.append((-s, e, kg, poses.lift(m, d, j, q)))
    return np.array(rows)


def sums():
    rows = loads()
    ups = np.unique(rows[:, 0])
    most, least = (np.array([f(rows[rows[:, 0] == u][:, 3]) for u in ups]) for f in (np.max, np.min))
    empty = np.array([rows[(rows[:, 0] == u) & (rows[:, 2] == 0)][:, 3].max() for u in ups])
    left = lambda s: max((most - s).max(), (s - least).max())
    off = lambda s: min((np.abs(s - a * np.cos(np.radians(ups))).max(), a) for a in np.arange(5, 45, .1))
    here = np.array([chain(u)[:2] for u in ups])
    drawn, lever = here[:, 0] - SHORT, here[:, 1] / 1000
    ours = np.array([lifts(u) for u in ups])
    print(f"{len(rows)} poses. Without a spring the shoulder carries {most.max():.0f} N·m at most forwards, {-least.min():.0f} backwards\n")
    tell = lambda name, s: print(f"{name:<62} leaves {left(s):4.1f} N·m; off the cosine by {off(s)[0]:4.1f} at most, best against {off(s)[1]:.0f} N·m at level")
    tell("the cosine itself, the best of all strengths", min((a * np.cos(np.radians(ups)) for a in np.arange(15, 40, .5)), key=left))
    tell(f"coil spring on a chain, {RATE} N/mm, {pull(ups[0]):.0f} N at level", ours)
    lines = [(c, g) for c in np.arange(15, 45, .5) for g in np.arange(.1, .6, .01)]
    c, g = min(lines, key=lambda k: left(k[0] - k[1] * ups))
    tell(f"torsion spring round the axis, {c:.1f} N·m at level, {g:.2f} less a degree", c - g * ups)
    c, g = min(lines, key=lambda k: left(np.maximum(k[0] - k[1] * ups, 0)))
    tell(f"  the same, if it cannot push past its rest, {c:.1f} and {g:.2f}", np.maximum(c - g * ups, 0))
    gas = lambda f, more=.24: f * (1 + more * drawn / np.ptp(drawn)) * lever
    f = min(range(100, 401, 5), key=lambda f: left(gas(f)))
    tell(f"gas spring that pulls (ACE GZ-19-100, 24 % more when drawn out), {f} N, on the same chain", gas(f))
    print("\nup from level:  " + "".join(f"{u:6.0f}" for u in ups[::2]))
    for name, v in (("most, 2 kg", most), ("most, empty", empty), ("least", least), ("coil spring", ours), ("left, most", most - ours), ("left, least", least - ours)):
        print(f"{name:<16}" + "".join(f"{x:6.1f}" for x in v[::2]))
    print(f"\nThe chain is drawn out by {np.ptp([chain(u)[0] for u in UP]):.0f} mm; pull {min(map(pull, UP)):.0f} to {max(map(pull, UP)):.0f} N of the {MOST:.0f} the spring may; it comes no nearer to the axis than {min(chain(u)[2] for u in UP):.0f} mm")
    long = [FREE - pull(u) / RATE for u in UP]
    print(f"The spring is {min(long):.0f} to {max(long):.0f} mm long, solid at {SOLID:.0f}. Its wire: {8 * max(map(pull, UP)) * COIL / np.pi / WIRE ** 3 * 1.18:.0f} N/mm2")
    print(f"What it holds with the arm level: {(max(map(pull, UP)) ** 2) / RATE / 2000:.0f} J, upright still {AT_LEAST:.0f} N. It weighs {np.pi * COIL * (TURNS + 2) * np.pi / 4 * WIRE ** 2 * 7.85e-6:.2f} kg")
    back = np.array([lifts(u) for u in ups]) - least
    print(f"If the brake lets go with nothing in the hand: the arm is pushed up with {back[:len(ups) - 1].max():.0f} N·m at most, against about {FRICTION:.0f} of friction")
    print(f"Radial load that it adds to the shoulder's bearing: {max(map(pull, UP)):.0f} N")
    return rows


# ---- the parts as plain shapes, mm in the arm's own frame and zero pose (the shoulder's axis at x 0, z 191)
Z, MID = 191.0, 70.0                # MID: the tube's middle, along the shoulder's axis: so far out that the tube passes the rubber of the upper stop
a_ = np.radians(PIN_AT)
PIN_X, PIN_Z = PIN * np.cos(a_), Z + PIN * np.sin(a_)
EDGE, BEHIND, OUTER, END, HALF = -55.0, 20.5, 77.0, 48.0, 26.0     # the metal: the bracket's rear edge, its upright's back; the upper arm's outer face, the radius of its round end, half its width
SCREW = -46.0, 164.0                # x and z of the block's one screw, M8 x 25 from behind, between the edge and the joint's pocket
TABS = 71.0, 128.0, 185.0           # x of the three M3 of the upper arm's upper row that neither the skin nor a board uses
LIP = 80, 90, 100, 110              # where the gate leans on the round end's edge: degrees about the shoulder's axis, each piece 10 wide
FRONT = 45.0                        # y of the block's front: the tube passes it with 5
ON_ARM = {"spring's tube": ("cylinder", (18, MID, Z + GATE[1]), (274, MID, Z + GATE[1]), 20.0),
          "gate, cheek inside": ("box", (-32, 56, Z + 55), (20, 61, Z + 83)), "gate, cheek outside": ("box", (-32, 79, Z + 55), (20, 84, Z + 83)),
          "gate, plate": ("box", (-20, OUTER + .1, Z + END - .3), (12, 84, Z + 55)),
          **{f"gate, lip {i}": ("turned", ((END + 2.6) * np.cos(np.radians(t)), 74.5, Z + (END + 2.6) * np.sin(np.radians(t))), (4.8, 4.8, 8.8), t) for i, t in enumerate(LIP)},
          **{f"tab {x:.0f}": ("box", (x - 6, OUTER + .1, Z + 10), (x + 6, 82, Z + 52)) for x in TABS}, **{f"tab {x:.0f}, screw": ("cylinder", (x, 82, Z + 15), (x, 85, Z + 15), 2.75) for x in TABS},
          "tab 185, lip": ("box", (179, 72, Z + HALF + .1), (191, OUTER + .1, Z + 31)),
          **{f"gate, roller {n}": ("cylinder", (GATE[0], 61, Z + GATE[1] + s * ROLLER), (GATE[0], 79, Z + GATE[1] + s * ROLLER), ROLLER) for n, s in (("below", -1), ("above", 1))}}
ON_BRACKET = {"block, cheek below": ("box", (EDGE, BEHIND - 10, 157), (-41.5, BEHIND - .1, 168)), "block, cheek above": ("box", (EDGE, BEHIND - 10, 168), (-47.2, BEHIND - .1, 188)),
              "block, over the edge": ("box", (-67, BEHIND - 10, 157), (EDGE - .1, 37, 188)), "block, in front": ("box", (-74, BEHIND, 157), (-59, FRONT, 188)),
              "block, its arm": ("box", (PIN_X - 11, 28, PIN_Z - 11), (-67, FRONT, 175)), "block, its screw": ("cylinder", (SCREW[0], BEHIND - 18, SCREW[1]), (SCREW[0], BEHIND - 10, SCREW[1]), 6.5),
              "spring's pin": ("cylinder", (PIN_X, FRONT, PIN_Z), (PIN_X, 77, PIN_Z), 6.0)}
COLOUR = {"tube": "0.93 0.45 0.1 1", "gate": "0.93 0.45 0.1 1", "tab": "0.93 0.45 0.1 1", "roller": "0.2 0.2 0.22 1", "block": "0.1 0.55 0.75 1", "pin": "0.2 0.2 0.22 1", "screw": "0.1 0.1 0.12 1"}


def xml(shapes):
    out, v = "", lambda p: " ".join(f"{x / 1000:.5f}" for x in p)
    for name, (kind, a, b, *r) in shapes.items():
        colour = [c for w, c in COLOUR.items() if w in name][-1]
        where = f'type="cylinder" fromto="{v(a)} {v(b)}" size="{r[0] / 1000}"' if kind == "cylinder" else f'type="box" pos="{v(np.add(a, b) / 2)}" size="{v(np.subtract(b, a) / 2)}"'
        if kind == "turned":        # its middle, its size, and how far it is turned about the shoulder's axis
            t = np.radians(r[0]) / 2
            where = f'type="box" pos="{v(a)}" size="{v(np.divide(b, 2))}" quat="{np.cos(t):.6f} 0 {-np.sin(t):.6f} 0"'
        out += f'<geom name="{name}" {where} rgba="{colour}" mass="0"/>\n'
    return out


# ---- what holds the two ends
AREA = {"M3": 5.03, "M6": 20.1, "M8": 36.6}         # mm2
TIGHT = {"M8": 12.0}                                 # N·m: every M8 on the arm gets that, as the torque wrench goes no further (arm/order.toml)
draws = lambda thread: TIGHT[thread] / (.2 * int(thread[1:]) / 1000) if thread in TIGHT else AREA[thread] * 580 * .75     # N, as CAD/loads.py: by the torque; the others as class 8.8 to three quarters of its proof load, for an M6 10.5 N·m. Friction 0.15
grips = lambda thread: .15 * draws(thread)


def stands(at, force, leans, screws):
    """How many times this force at this place, in the arm's plane, before the part slips as a whole: where it leans the metal can only push, `leans` = (x, z, and which way it pushes);
    a screw holds with its friction in any direction, `screws` = (x, z, N). The best that both can do together, as CAD/loads.py judges a joint at its stop."""
    from scipy.optimize import linprog
    ways = np.radians(np.arange(0, 360, 10))
    each = [(nx, nz, x * nz - z * nx) for x, z, nx, nz in leans] + [(np.cos(w), np.sin(w), x * np.sin(w) - z * np.cos(w)) for x, z, _ in screws for w in ways]
    a = np.array(each + [(*force, at[0] * force[1] - at[1] * force[0])]).T / np.array([[1], [1], [50]])
    most = np.zeros((len(screws), len(each) + 1))
    for i in range(len(screws)):
        most[i, len(leans) + i * len(ways):len(leans) + (i + 1) * len(ways)] = 1
    r = linprog([0] * len(each) + [-1], A_ub=most, b_ub=[n for *_, n in screws], A_eq=a, b_eq=[0, 0, 0], bounds=[(0, None)] * len(each) + [(0, 50)], method="highs")
    return r.x[-1] if r.status == 0 else 0.0


def on_bracket(up):
    """Where the chain pulls the pin and with what, N; from the shoulder's axis, x forwards, z up."""
    _, _, _, pin, leaves = chain(up)
    c, s = np.cos(np.radians(up)), np.sin(np.radians(up))
    turn = np.array([[c, -s], [s, c]])
    return turn @ pin, turn @ (leaves - pin) / np.linalg.norm(leaves - pin) * pull(up)


def on_arm(up):
    """The same for gate and tube, along the upper arm and square to it."""
    _, _, _, pin, leaves = chain(up)
    return leaves, (pin - leaves) / np.linalg.norm(leaves - pin) * pull(up)


def holds():
    print("The chain's pull on the pin, N, forwards and up: " + "; ".join(f"{u}° {f[0]:.0f}, {f[1]:.0f}" for u in (0, 30, 60, 90, 110) for f in [on_bracket(u)[1]]))
    print("On gate and tube, N, towards the elbow and away from the bar: " + "; ".join(f"{u}° {f[0]:.0f}, {f[1]:.0f}" for u in (0, 30, 60, 90, 110) for f in [on_arm(u)[1]]) + "\n")

    def tell(name, load, leans, screws):
        x = [stands(*load(u), leans, screws) for u in UP]
        i = int(np.argmin(x))
        print(f"{name:<92} x{x[i]:.1f} with the arm {UP[i]:.0f}° up; level x{x[3]:.1f}")
    edge = [(EDGE, z - Z, -1, 0) for z in np.arange(158, 188, 2.0)]
    at = lambda thread: [(SCREW[0], SCREW[1] - Z, grips(thread))]
    print("Before it slips:")
    for thread in ("M8", "M6"):
        tell(f"block: one {thread}, leaning on the rear edge", on_bracket, edge, at(thread))
    for nm in (16, 20, 25):
        tell(f"  the M8 drawn to {nm} N·m instead of {TIGHT['M8']:.0f}", on_bracket, edge, [(SCREW[0], SCREW[1] - Z, .15 * nm / .0016)])
    tell("block: one M8, nothing to lean on", on_bracket, [], at("M8"))
    lip = [(END * np.cos(t), END * np.sin(t), np.cos(t), np.sin(t)) for t in np.radians([d + e for d in LIP for e in (-4, 0, 4)])]
    m3, last = lambda *xs: [(x, 15, grips("M3")) for x in xs], [(x, HALF, 0, 1) for x in (180, 190)]
    tell("gate and tube: three M3 that are there, leaning on the round end and on the bar's edge at 185", on_arm, lip + last, m3(*TABS))
    tell("  leaning on the round end only", on_arm, lip, m3(*TABS))
    tell("  two of the three", on_arm, lip + last, m3(TABS[0], TABS[2]))
    tell("  the three without anything to lean on", on_arm, [], m3(*TABS))
    tell("  four new M3 40 from the axis, nothing to lean on, as first thought", on_arm, [], [(40 * np.cos(t), 40 * np.sin(t), grips("M3")) for t in np.radians((72, 108, 125, 142))])
    pulls, out = np.array([on_bracket(u)[1] for u in UP]), (MID - BEHIND) / 1000
    tilt = np.hypot(*pulls.T).max() * out
    print(f"\nOut of the arm's plane the chain, {1000 * out:.1f} in front of the block's seat, tilts it with {tilt:.0f} N·m at most; the M8's {draws('M8') / 1000:.1f} kN stand {SCREW[0] - EDGE:.1f} from the edge and give way at {draws('M8') * (SCREW[0] - EDGE) / 1000:.0f}")
    most, long = np.hypot(*pulls.T).max(), (MID - FRONT) / 1000
    print(f"Pin of 12: {most:.0f} N, {1000 * long:.0f} in front of the block: {most * long / (np.pi * .012 ** 3 / 32) / 1e6:.0f} N/mm2")
    print(f"Block about {sum(np.prod(np.subtract(b, a)) for k, a, b, *_ in ON_BRACKET.values() if k == 'box') * 2.7e-6 - 10 * 15 * 31 * 2.7e-6:.2f} kg of aluminium, as plain blocks")


def corner(sizes=(1.4, 1.0)):
    """Stress in the shoulder bracket round the block's screw, on its STEP file: the screw's pull on the thread's first 8 mm, wedging it open as a thread does; the block pressed on, more to one side as the chain tilts
    it, and leaning on the rear edge; the shoulder joint pulled back by the chain as much as the pin. Then the joints' own limits on top (CAD/fea.py)."""
    import fea
    import gmsh
    import mounts
    import scipy.sparse as sp
    from pypardiso import PyPardisoSolver
    from scipy.optimize import fsolve
    assert any(m[2] == "M8" and tuple(m[6][0]) == (SCREW[0], BEHIND, SCREW[1]) for m in mounts.of("shoulder bracket")), "the thread is not where the block's screw is"
    js, (x0, z0) = fea.joints(), SCREW
    ja, jb = js["J1"], js["J2"]
    for size in sizes:
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
        gmsh.model.occ.importShapes(str(REPO / "CAD/shoulder/shoulder-bracket.step"))
        gmsh.model.occ.synchronize()
        near = gmsh.model.mesh.field.add("Box")
        for k, v in dict(VIn=size, VOut=5.0, XMin=EDGE - 1, XMax=x0 + 12, YMin=BEHIND - 1, YMax=38.5, ZMin=z0 - 13, ZMax=z0 + 13, Thickness=12).items():
            gmsh.model.mesh.field.setNumber(near, k, v)
        gmsh.model.mesh.field.setAsBackgroundMesh(near)
        x, tets = fea.mesh(None, 5.0)
        k, b, w, d = fea.stiffness(x, tets)
        # the outside of the mesh: its triangles, their middles, normals and areas. An even push on one goes to the middles of its three sides
        sides = np.concatenate([tets[:, c] for c in ([0, 1, 2, 4, 5, 6], [0, 1, 3, 4, 9, 7], [1, 2, 3, 5, 8, 9], [0, 2, 3, 6, 8, 7])])
        _, first, often = np.unique(np.sort(sides[:, :3], 1), axis=0, return_index=True, return_counts=True)
        skin = sides[first[often == 1]]
        mid, area = x[skin[:, :3]].mean(1), np.linalg.norm(np.cross(x[skin[:, 1]] - x[skin[:, 0]], x[skin[:, 2]] - x[skin[:, 0]]), axis=1) / 2
        flat = lambda k, at: np.abs(x[skin][:, :, k] - at).max(1) < .02

        def push(which, force):
            """Node forces of these N/mm2, one row for each of these triangles."""
            f = np.zeros((len(x), 3))
            for n in range(3, 6):
                np.add.at(f, skin[which, n], force * area[which, None] / 3)
            return f
        r = x[skin][:, :, [0, 2]] - SCREW
        thread = np.where((np.abs(np.hypot(r[..., 0], r[..., 1]) - 3.4).max(1) < .1) & (mid[:, 1] < BEHIND + 8))[0]
        cheek = np.where(flat(1, BEHIND) & (mid[:, 2] > 157) & (mid[:, 2] < 188) & (mid[:, 0] < np.where(mid[:, 2] < 168, -41.5, -47.2)))[0]
        edge = np.where(flat(0, EDGE) & (mid[:, 2] > 157) & (mid[:, 2] < 188))[0]
        out = np.stack([mid[thread][:, 0] - x0, np.zeros(len(thread)), mid[thread][:, 2] - z0], 1)
        out /= np.linalg.norm(out, axis=1)[:, None]

        def loads(up, pull):
            """Node forces, and what the shoulder joint's ring gets: three N, three N.mm."""
            f = push(thread, pull / area[thread].sum() * (np.tan(np.radians(30)) * out - [0, 1, 0]))
            (px, pz), (fx, fz) = on_bracket(up) if up is not None else ((0, 0), (0, 0))
            on_edge = np.array([max(fx, 0), 0, 0])                          # what pushes forwards goes into the edge, what pushes up into the cheek by friction
            f += push(edge, np.tile(on_edge / area[edge].sum(), (len(edge), 1))) + push(cheek, np.tile([fx - on_edge[0], 0, fz], (len(cheek), 1)) / area[cheek].sum())
            tilt = np.array([fx * (MID - BEHIND) - on_edge[0] * (mid[edge][:, 1].mean() - BEHIND), fz * (MID - BEHIND)])        # N.mm: so far off the screw the cheek has to press
            u, v, a = mid[cheek][:, 0] - x0, mid[cheek][:, 2] - z0, area[cheek]
            press = lambda c: np.maximum(c[0] + c[1] * u + c[2] * v, 0) * pull / a.sum()
            c, _, good, why = fsolve(lambda c: [(press(c) * a).sum() / pull - 1, ((press(c) * a * u).sum() - tilt[0]) / pull / 5, ((press(c) * a * v).sum() - tilt[1]) / pull / 5], [1, 0, 0], full_output=True)
            assert good == 1, why
            f += push(cheek, press(c)[:, None] * [0, 1, 0])
            back = -np.array([fx, 0, fz])
            return f, np.concatenate([back, np.cross(np.array([px, MID, pz + Z]) - jb["ring"], back)]), press(c).max()
        cases = {"the screw alone": (None, 7500), **{f"and the chain, the arm {u}° up": (u, 7500) for u in (0, 30, 60, 90, 110)}, "the screw alone, drawn twice as tight": (None, 15000), "that and the chain, the arm level": (0, 15000)}
        got = [loads(*c) for c in cases.values()]
        held = fea.on_face(x, ja["face"], ja["axis"], 0, ja["spec"]["seat_d"])
        moved = fea.on_face(x, jb["ring"], jb["axis"], jb["spec"]["out_d"], jb["spec"]["ring_d"])
        dof = lambda nodes: (3 * nodes[:, None] + np.arange(3)).ravel()
        free = np.setdiff1d(np.arange(3 * len(x)), np.concatenate([dof(held), dof(moved)]))
        t = sp.bmat([[sp.csr_matrix((np.ones(len(free)), (free, np.arange(len(free)))), shape=(3 * len(x), len(free))),
                      sp.csr_matrix((np.ones(3 * len(moved)), (dof(moved), np.arange(3 * len(moved)))), shape=(3 * len(x), 3 * len(moved))) @ sp.csr_matrix(fea.rigid(x[moved], jb["ring"]))]]).tocsr()
        f = np.stack([t.T @ g.ravel() for g, *_ in got] + [np.zeros(t.shape[1])] * 3, 1)
        f[-6:, :len(got)] += np.stack([ring for _, ring, _ in got], 1)
        f[-3:, len(got):] = np.eye(3) * 1000                                # 1 N·m about x, y and z
        kr = (t.T @ k @ t).tocsr()
        move = t @ PyPardisoSolver(mtype=2).solve(sp.triu((kr + kr.T) * .5, format="csr"), f)
        middle = x[tets[:, :4]].mean(1)
        here = np.where((middle[:, 0] < x0 + 12) & (np.abs(middle[:, 2] - z0) < 13) & (middle[:, 1] > BEHIND))[0]
        size_ = w.sum(1)[here]
        stress = [np.einsum("jk,egkl,el->egj", d, b[here], u.reshape(-1, 3)[tets[here]].reshape(len(here), 30), optimize=True) for u in move.T]
        limits = [np.array(v) * n for n in [jb["spec"]["bending_moment"]] for v in ([1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1])]
        limits += [np.array([0, s, 0]) * jb["spec"]["momentary_torque"] for s in (1, -1)] + [np.array([0, 0, s]) * ja["spec"]["momentary_torque"] for s in (1, -1)]

        def level(s):
            vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).mean(1)
            order = np.argsort(vm)
            return vm[order][np.searchsorted(np.cumsum(size_[order]), size_.sum() - 5)], vm.max(), middle[here][vm.argmax()]
        print(f"\nElements of {size} mm round the screw, {len(x)} nodes. N/mm2 that all but 5 of the corner's {size_.sum():.0f} mm3 stay under, and the peak; {fea.YIELD:.0f} is where it yields")
        for (name, _), s, (*_, most) in zip(cases.items(), stress, got):
            a, peak, at = level(s)
            worst = max(level(s + sum(m * one for m, one in zip(v, stress[-3:])))[0] for v in limits)
            print(f"  {name:<40} {a:5.0f} {peak:5.0f} at {[round(float(q), 1) for q in at]}   x{fea.YIELD / a:.1f};  with the joints at their limits as well {worst:4.0f}, x{fea.YIELD / worst:.1f};  the block presses with {most:.0f}")


def scene(tools, plate, skin="touched"):
    import tool_change as T
    import mujoco
    text = T.scene_xml(skin=skin, tools=tools, plate=plate)
    for link, shapes in (("link1", ON_BRACKET), ("link2", ON_ARM)):
        head = f'<body name="{link}" gravcomp="1">'
        assert text.count(head) == 1
        text = text.replace(head, head + "\n" + xml(shapes))
    text = text.replace("<worldbody>", '<worldbody><body name="chain" mocap="true"><geom name="chain" type="capsule" size="0.0036 0.05" contype="0" conaffinity="0" rgba="0.2 0.2 0.22 1"/></body>', 1)
    m = mujoco.MjModel.from_xml_string(text)
    return m, mujoco.MjData(m), T


def lay(m, d):
    """Puts the chain where it runs, by the shoulder's angle; the arm's own places have to be reckoned already."""
    import mujoco
    up = -np.degrees(d.qpos[1])
    _, _, _, pin, leaves = chain(up)
    a, b = (np.array([p[0], MID, Z + p[1]]) / 1000 for p in (pin, leaves))
    link = m.body("link2").id
    a, b = (d.xpos[link] + d.xmat[link].reshape(3, 3) @ p for p in (a, b))
    g, z, quat, mat = m.geom("chain").id, (b - a) / np.linalg.norm(b - a), np.zeros(4), np.zeros(9)
    mujoco.mju_quatZ2Vec(quat, z)
    mujoco.mju_quat2Mat(mat, quat)
    d.geom_xpos[g], d.geom_xmat[g] = (a + b) / 2, mat
    m.geom_size[g, 1] = np.linalg.norm(b - a) / 2


def nearest(m, d, mine, others, cap=.05):
    import mujoco
    best = (cap * 1000, "", "")
    for i in mine:
        for k in others:
            if m.geom_type[k] != mujoco.mjtGeom.mjGEOM_PLANE and np.linalg.norm(d.geom_xpos[i] - d.geom_xpos[k]) - m.geom_rbound[i] - m.geom_rbound[k] - .05 > best[0] / 1000:
                continue
            x = 1000 * mujoco.mj_geomDistance(m, d, i, k, best[0] / 1000, None)
            if x < best[0]:
                best = (x, m.geom(i).name, m.geom(k).name.split(", piece")[0])
    return best


def room(only_random=False):
    import mujoco
    rng, all_ = np.random.default_rng(4), [*ON_ARM, *ON_BRACKET]
    m, d, T = scene(("hotend", "touch probe"), True)
    ids = lambda names: [m.geom(n).id for n in names]
    touched = [g for g in range(m.ngeom) if m.geom_group[g] != 2 and m.geom(g).name not in all_ + ["chain"]]
    of = lambda *links: [g for g in touched if m.geom_bodyid[g] in [m.body(n).id for n in links]]
    stands = [g for g in touched if m.body_rootid[m.geom_bodyid[g]] != m.body("link1").id]
    arm, bracket, link = ids(ON_ARM), ids(ON_BRACKET), [m.geom("chain").id]
    m.geom_rbound[link[0]] = .07
    beyond = of("link3", "link4", "link5", "link6", "tool", "lock ring, turning")

    def at(j1=0.0, up=0.0, elbow=0.0, *wrist):
        T.place(m, d, [j1, -up, elbow, *(wrist or (0.0, 0.0, 0.0))], 0, 0.0)
        lay(m, d)

    def worst(name, way, mine, others):
        found = []
        for where in way:
            at(*where)
            found.append((*nearest(m, d, mine, others), where))
        x = min(found, key=lambda f: f[0])
        print(f"  {name:<58} {x[0]:6.1f} mm   {x[1]} to {x[2]}, J1, up, elbow {tuple(round(float(w)) for w in x[3][:3])}")
        return found
    if only_random:
        return at_random(rng, all_)
    at()
    print("On its own link: the nearest that is not skin, and the pieces of skin that have to give way, by how much")
    for name, mine, own, seat in (("block and pin", bracket, of("link1"), "shoulder bracket"), ("gate, tube and tabs", arm, of("link2"), "upper arm")):
        met = {}
        for i in mine:
            for k in own:
                if m.geom(k).name.split(", piece")[0] != seat:
                    x = nearest(m, d, [i], [k], .02)
                    if x[1]:
                        met[x[2]] = min(met.get(x[2], (99, "")), (x[0], x[1]))
        far = sorted((v, n) for n, v in met.items())
        print(f"  {name}: " + ", ".join(f"{n} {v:.1f} ({w})" for (v, w), n in [f for f in far if "skin" not in f[1]][:5]))
        print("    skin: " + (", ".join(f"{n[6:]} {-v:.1f} ({w})" for (v, w), n in far if "skin" in n and v < .3) or "none"))
    print("Nearest that anything comes, one joint turned at a time through its whole travel:")
    lift = [(0.0, u) for u in np.arange(-3.0, 110.1, 2.0)]
    worst("shoulder: what is on the arm, to the bracket's side", lift, arm, of("link1"))
    worst("shoulder: what is on the arm, to block and pin", lift, arm, bracket)
    worst("shoulder: block and pin, to the arm's side", lift, bracket, of("link2"))
    worst("shoulder: the chain, to the bracket's side", lift, link, of("link1"))
    worst("shoulder: the chain, to the arm's metal, skin and wires", lift, link, of("link2"))
    worst("shoulder: the chain, to the gate's plate and lip", lift, link, [g for g in arm if "plate" in m.geom(g).name or "lip" in m.geom(g).name])
    worst("shoulder: the chain, to the block", lift, link, [g for g in bracket if "pin" not in m.geom(g).name or "block" in m.geom(g).name])
    round_ = [(j, u) for j in np.arange(-155.0, 155.1, 5.0) for u in (0.0, 60.0, 110.0)]
    worst("base: block and pin, to all that stands", round_, bracket, stands)
    worst("base: what is on the arm, to all that stands", [(j, u) for j in np.arange(-155.0, 155.1, 5.0) for u in (-3.0, 20.0, 60.0, 90.0, 110.0)], arm, stands)
    folds = worst("elbow: what is on the arm, to forearm and wrist", [(0.0, 60.0, e) for e in np.arange(-150.0, 150.1, 2.0)], arm, beyond)
    hit = [w[2] for x, *_, w in folds if x <= 0]
    print("  the elbow, wrist straight, is stopped by it at:", sorted(round(float(h)) for h in hit) or "no angle")
    at_random(rng, all_)


def at_random(rng, all_):
    import mujoco
    print("\nAll joints at random, in poses that the arm with its skin can stand in today: how many it could not any more")
    for name, tools, plate, on in (("bare flange, at the print", ("hotend", "touch probe"), True, 0), ("hotend on", ("hotend", "touch probe"), True, 1), ("gripper on, without the plate", ("gripper",), False, 3)):
        m, d, T = scene(tools, plate)
        mine = np.zeros(m.ngeom, bool)
        ids = lambda names: [m.geom(n).id for n in names]
        mine[ids(all_)] = True
        chained = [m.geom("chain").id]
        m.geom_rbound[chained[0]] = .07
        far = [g for g in range(m.ngeom) if m.geom_group[g] != 2 and m.geom_bodyid[g] >= m.body("link3").id and m.body_rootid[m.geom_bodyid[g]] == m.body("link1").id or (on and m.geom_group[g] != 2 and m.body(m.body_rootid[m.geom_bodyid[g]]).name == T.TOOLS[on])]
        moves = np.array([m.body_rootid[m.geom_bodyid[g]] == m.body("link1").id for g in range(m.ngeom)])
        if on:
            moves |= np.array([m.body(m.body_rootid[m.geom_bodyid[g]]).name == T.TOOLS[on] for g in range(m.ngeom)])
        near3 = [g for g in far if m.geom_bodyid[g] == m.body("link3").id]
        good = lost = tried = 0
        who = {}
        lim = np.degrees(m.jnt_range[:6])
        while good < 3000:
            q = rng.uniform(lim[:, 0], lim[:, 1])
            T.place(m, d, q, on, 0.0)
            tried += 1
            if tried == 2000 and good < 50:
                raise SystemExit(f"{name}: the arm can hardly stand anywhere, so something touches that always does")
            mujoco.mj_collision(m, d)
            hits = [(c.geom1, c.geom2) for c in d.contact[:d.ncon] if c.dist < 0 and (moves[c.geom1] or moves[c.geom2])]      # a tool that lies in its holder touches it
            if any(not (mine[a] or mine[b]) for a, b in hits):
                continue
            good += 1
            names = {m.geom(b if mine[a] else a).name.split(", piece")[0] for a, b in hits}
            lay(m, d)
            for these, others in ((ids(ON_ARM), near3), (chained, far)):       # what MuJoCo leaves out: neighbours; and the chain
                x = nearest(m, d, these, others, .001)
                if x[0] <= 0:
                    names.add(x[2])
            if names:
                lost += 1
                for n in names:
                    who[n] = who.get(n, 0) + 1
        print(f"  {name:<32} {lost} of {good} ({100 * lost / good:.1f} in 100)   " + ", ".join(f"{n} {k}" for n, k in sorted(who.items(), key=lambda w: -w[1])[:5]))


def picture():
    """The same three views with the spring on and with it off."""
    import mujoco
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ON_BRACKET["cover"] = ("box", (-58.3, 9.5, 156.5), (-55.5, 36.9, 189))      # the piece of the shoulder's shell that closes the block's place
    COLOUR["cover"] = "0.45 0.72 0.42 1"
    m, d, T = scene((), False, "seen")
    wide, high = 1000, 900
    m.vis.global_.offwidth, m.vis.global_.offheight = wide, high
    m.vis.map.znear = .005
    look, show, colours = mujoco.Renderer(m, high, wide), mujoco.MjvOption(), m.geom_rgba.copy()
    show.geomgroup[:] = [1, 0, 1, 0, 0, 0]
    metal = ("shoulder bracket", "upper arm", "base", "J1", "J2", "J3", "stop ring", "screws", "forearm")
    views = [("As it stands", False, ([.06, .05, .235], .60, -62, -20)), ("From behind", False, ([-.045, .035, .205], .36, 18, -26)), ("The metal", True, ([-.005, .05, .222], .40, -48, -24))]
    said = {(True, 0): {"spring in its tube": ("link2", (190, 88, 262), (230, -200))},
            (True, 1): {"block": ("link1", (-66, 22, 180), (330, -60)), "pin": ("link1", (PIN_X, 66, PIN_Z), (40, 190)), "chain": ("chain", None, (-230, 40))},
            (True, 2): {"one M8, from behind": ("link1", (-52, 24, 187), (170, -330)), "the block leans on\nthe bracket's rear edge": ("link1", (-55, 37, 172), (150, 300)),
                        "a lip leans on\nthe round end": ("link2", (-6, 77, 240), (-260, 370)), "three M3 in threads\nthat are there": ("link2", (71, 82, 206), (-180, 170))},
            (False, 1): {"a small printed cover": ("link1", (-58, 24, 172), (270, 130))},
            (False, 2): {"the only new thread is\nbehind this corner": ("link1", (-52, 37.5, 164), (180, 230))}}
    fig, axes = plt.subplots(2, 3, figsize=(19, 11.9))
    for row, on in zip(axes, (True, False)):
        for i, (ax, (words, bare, view)) in enumerate(zip(row, views)):
            m.geom_rgba[:] = colours
            for g in range(m.ngeom):
                n = m.geom(g).name
                ours = n == "chain" or n in ON_ARM or n in ON_BRACKET
                if (n == "cover" and (on or bare)) or (ours and n != "cover" and not on) or (bare and not ours and m.geom_bodyid[g] and (n.startswith("skin") or not n.startswith(metal) or "carrier" in n or "wire" in n or "lug" in n)):
                    m.geom_rgba[g, 3] = 0
            T.place(m, d, [0, -30, 70, 0, 0, 0], 0, 0.0)
            mujoco.mj_forward(m, d)
            lay(m, d)
            cam = mujoco.MjvCamera()
            cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = view
            look.update_scene(d, cam, show)
            ax.imshow(look.render())
            eye = [np.mean([getattr(c, k) for c in look.scene.camera], 0) for k in ("pos", "forward", "up")]
            side, tall = np.cross(eye[1], eye[2]), high / 2 / np.tan(np.radians(m.vis.global_.fovy / 2))
            for text, (body, p, (dx, dy)) in said.get((on, i), {}).items():
                w = d.geom_xpos[m.geom("chain").id] if body == "chain" else d.xpos[m.body(body).id] + d.xmat[m.body(body).id].reshape(3, 3) @ (np.array(p) / 1000)
                v = w - eye[0]
                x, y = wide / 2 + tall * (v @ side) / (v @ eye[1]), high / 2 - tall * (v @ eye[2]) / (v @ eye[1])
                ax.annotate(text, (x, y), (x + dx, y + dy), fontsize=13, color="#111", ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#111", lw=1.2), bbox=dict(fc="white", ec="none", alpha=.88, pad=3))
            ax.set_axis_off()
            ax.set_title(("Spring on" if on else "Spring off") + (f". {words}" if i else ""), fontsize=15, loc="left", color="#222")
    fig.tight_layout()
    fig.savefig(HERE / "spring.png", dpi=80)
    print("written: spring.png")


def warmth():
    import dynamics
    import heat
    jobs, at_work = heat.jobs(), -float(np.degrees(dynamics.work_pose()[1]))
    _, _ = heat.torques(np.zeros(6), 2.0)
    weights = {"holding 2 kg stretched, for good": (heat.torques(np.zeros(6), 2.0)[0][1], 0.0), "holding 2 kg in the gripper stretched, for good": (heat.torques(np.zeros(6), 2.0, gripped=True)[0][1], 0.0),
               "working with 2 kg in the working pose": (heat.torques(dynamics.work_pose(), 2.0)[0][1], at_work), "printing over a 100 degree plate": (heat.torques(dynamics.work_pose(), .45)[0][1], at_work)}
    arm = heat.Arm(0)
    for job, (gives, extra, plate) in jobs.items():
        weight, up = weights[job]
        rest = abs(weight - lifts(up))
        new = np.array(gives, float)
        new[1] = max(rest - (weight - gives[1]), 0.0) if job.startswith("holding") else np.hypot(rest, FRICTION)       # held for good: friction carries as much of it as heat.py lets it today
        print(f"\n{job}: weight at the shoulder {weight:.0f} N·m, with the spring {rest:.0f}; its motor gives {gives[1]:.0f}, then {new[1]:.0f}")
        for name, held in (("today", gives), ("spring", new)):
            made = arm.made(held, extra)
            rise, _ = arm.settled(made, plate)
            print(f"  {name:<8} J2 makes {made[1]:4.1f} W; °C: " + ", ".join(f"{k} {heat.ROOM + v:.0f}" for k, v in rise.items() if k in ("J2", "shoulder bracket", "upper arm") or "shoulder" in k and "board" in k))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"sums": sums, "holds": holds, "corner": corner, "room": room, "random": lambda: room(True), "picture": picture, "warmth": warmth}[sys.argv[1]]()
