"""A spring at the shoulder: what it takes off the brake, where it finds room, what the metal feels. For v3; changes nothing in the repo.

Run:  python docs/developments_plans/ADR-018-v3/spring/spring.py sums      a quarter of a minute: the kinds of spring against the arm's load in every pose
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
ON_ARM = {"spring's tube": ("cylinder", (18, MID, Z + GATE[1]), (274, MID, Z + GATE[1]), 20.0),
          "gate, cheek inside": ("box", (-32, 56, Z + 55), (20, 61, Z + 83)), "gate, cheek outside": ("box", (-32, 79, Z + 55), (20, 84, Z + 83)),
          "gate, foot": ("box", (-32, 77, Z + 34), (4, 84, Z + 55)), "tube's foot": ("box", (121, 77, Z + 9), (135, 82, Z + 50)),
          **{f"gate, roller {n}": ("cylinder", (GATE[0], 61, Z + GATE[1] + s * ROLLER), (GATE[0], 79, Z + GATE[1] + s * ROLLER), ROLLER) for n, s in (("below", -1), ("above", 1))}}
ON_BRACKET = {"spring's ear": ("box", (PIN_X - 12, 20.5, PIN_Z - 11), (-55, 37.5, PIN_Z + 11)), "spring's pin": ("cylinder", (PIN_X, 37.5, PIN_Z), (PIN_X, 77, PIN_Z), 6.0)}
COLOUR = {"tube": "0.93 0.45 0.1 1", "gate": "0.93 0.45 0.1 1", "roller": "0.2 0.2 0.22 1", "ear": "0.1 0.55 0.75 1", "pin": "0.2 0.2 0.22 1"}


def xml(shapes):
    out, v = "", lambda p: " ".join(f"{x / 1000:.5f}" for x in p)
    for name, (kind, a, b, *r) in shapes.items():
        colour = [c for w, c in COLOUR.items() if w in name][-1]
        where = f'type="cylinder" fromto="{v(a)} {v(b)}" size="{r[0] / 1000}"' if r else f'type="box" pos="{v(np.add(a, b) / 2)}" size="{v(np.subtract(b, a) / 2)}"'
        out += f'<geom name="{name}" {where} rgba="{colour}" mass="0"/>\n'
    return out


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
    print("Nearest that anything comes, one joint turned at a time through its whole travel:")
    lift = [(0.0, u) for u in np.arange(-3.0, 110.1, 2.0)]
    worst("shoulder: what is on the arm, to the bracket's side", lift, arm, of("link1"))
    worst("shoulder: what is on the arm, to the new ear and pin", lift, arm, bracket)
    worst("shoulder: ear and pin, to the arm's side", lift, bracket, of("link2"))
    worst("shoulder: the chain, to the bracket's side", lift, link, of("link1"))
    worst("shoulder: the chain, to the arm's metal, skin and wires", lift, link, of("link2"))
    round_ = [(j, u) for j in np.arange(-155.0, 155.1, 5.0) for u in (0.0, 60.0, 110.0)]
    worst("base: ear and pin, to all that stands", round_, bracket, stands)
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
    import mujoco
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    m, d, T = scene((), False, "seen")
    m.vis.global_.offwidth, m.vis.global_.offheight = 1500, 1250
    m.vis.map.znear = .005
    look = mujoco.Renderer(m, 1250, 1500)
    show = mujoco.MjvOption()
    show.geomgroup[:] = [1, 0, 1, 0, 0, 0]
    fig, axes = plt.subplots(1, 3, figsize=(19, 6.9), gridspec_kw=dict(width_ratios=[1, 1, 1.05]))
    views = ((axes[0], 0.0, 60.0, "level", ([.03, .06, .215], .62, -62, -22), {"spring in its tube": ("arm", (190, 90, 258), (40, 470)), "gate: the chain between four small bearings": ("arm", (-20, 84, 268), (-430, -330)),
                                                                             "new ear on the bracket, with the pin": ("bracket", (PIN_X, 60, PIN_Z), (-300, 300))}),
             (axes[1], 90.0, 100.0, "upright", ([-.03, .06, .23], .62, -62, -14), {"chain": ("chain", None, (-330, -160)), "pin and gate pass each other with 7 mm": ("bracket", (PIN_X, 74, PIN_Z), (-330, 260))}))
    for ax, up, elbow, words, (at, far, round_, high), names in views:
        T.place(m, d, [0, -up, elbow, 0, 0, 0], 0, 0.0)
        mujoco.mj_forward(m, d)
        lay(m, d)
        cam = mujoco.MjvCamera()
        cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = at, far, round_, high
        look.update_scene(d, cam, show)
        ax.imshow(look.render())
        eye = [np.mean([getattr(c, k) for c in look.scene.camera], 0) for k in ("pos", "forward", "up")]
        side, tall = np.cross(eye[1], eye[2]), 625 / np.tan(np.radians(m.vis.global_.fovy / 2))
        for text, (on, p, (dx, dy)) in names.items():
            if on == "chain":
                w = d.geom_xpos[m.geom("chain").id]
            else:
                b = m.body("link2" if on == "arm" else "link1").id
                w = d.xpos[b] + d.xmat[b].reshape(3, 3) @ (np.array(p) / 1000)
            v = w - eye[0]
            x, y = 750 + tall * (v @ side) / (v @ eye[1]), 625 - tall * (v @ eye[2]) / (v @ eye[1])
            ax.annotate(text, (x, y), (x + dx, y + dy), fontsize=9.5, color="#111", ha="center", arrowprops=dict(arrowstyle="-", color="#111", lw=1), bbox=dict(fc="white", ec="none", alpha=.85, pad=2))
        ax.set_axis_off()
        ax.set_title(f"Upper arm {words}: the spring pulls with {pull(up):.0f} N, lifts with {max(lifts(up), 0):.0f} N·m", fontsize=11, loc="left", color="#222")
    ax, rows = axes[2], loads()
    ups = np.unique(rows[:, 0])
    most, least = (np.array([f(rows[rows[:, 0] == u][:, 3]) for u in ups]) for f in (np.max, np.min))
    s = np.array([lifts(u) for u in ups])
    ax.fill_between(ups, least, most, color="#c9d6e2", lw=0, label="the shoulder carries today, every pose, 0 to 2 kg")
    ax.fill_between(ups, least - s, most - s, color="#ee7a30", alpha=.55, lw=0, label="what the spring leaves")
    ax.plot(ups, s, color="#222", lw=1.8, label="the spring lifts")
    for y in (-25, 25):
        ax.axhline(y, color="#777", lw=1, dashes=(4, 3))
    ax.text(109, 26, "25", ha="right", color="#555")
    ax.axhline(0, color="#999", lw=.8)
    ax.set_xlim(0, 110)
    ax.set_xlabel("upper arm, degrees up from level", color="#444")
    ax.set_ylabel("N·m at the shoulder, + holds the arm up from the front", color="#444")
    ax.legend(frameon=False, fontsize=9.5, loc="upper right")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(HERE / "spring.png", dpi=95)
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
    {"sums": sums, "room": room, "random": lambda: room(True), "picture": picture, "warmth": warmth}[sys.argv[1]]()
