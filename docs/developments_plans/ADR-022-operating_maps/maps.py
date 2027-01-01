"""What the arm can do where, as maps: how hard its motors work, how long they can, how far it sinks, and what follows if the power dies there. The first slices of what ADR-022 is about.

Run:  python docs/developments_plans/ADR-022-operating_maps/maps.py          a minute on twelve cores; changes nothing but maps.png beside it

2 kg in the gripper, the arm straight ahead with its elbow up, and the tool held in two ways: straight down, as at work on the bench, and in line with the forearm. A place is the middle between the
fingers. Each answer comes from the study that gives it elsewhere; nothing is measured:
- Motors: the weight each joint holds, as a share of what its motor gives for good (arm/joints.toml).
- Time: until the shoulder's motor switches itself off with the brake open, from cold, after lifting. It hangs on the shoulder's torque alone, so it is one curve: the unkind case of warm.py (ADR-006).
- Sinks: how much lower the tool is with the 2 kg than without, by the springs of gears, bearings and parts (sim/dynamics.py).
- The power dies: the fall of fall.py (ADR-018), all brakes good. Where the gripper comes to the bench before they have caught the arm, hit.py beside it follows that hit with gears that give and brakes
  that slip: what the hardest hit gear gets. HARD is how little gripper and bench give. With both failures at once it is fall.py's quicker sum, which reads up to a fifth lower.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache, partial
from pathlib import Path

import mujoco
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ADR-018-v3" / "spring")]
import fall  # noqa: E402  (finds the simulator and the CAD too)
import heat  # noqa: E402
import hit  # noqa: E402
import kinematics  # noqa: E402
import reach  # noqa: E402

Y, poses, ARM = fall.dynamics, fall.poses, kinematics.load()
KG, OUT, HARD, OFF = 2.0, poses.grip_out(), 5e6, 86.0          # kg; mm from the tool face to the middle between the fingers; N/m; °C at which a motor switches itself off
WAYS = (("The tool straight down", 10), ("The tool in line with the forearm", 20))           # and the mm from place to place


@lru_cache
def arms():
    """With the 2 kg, to weigh; the same, to let fall, and to let land; and empty. In each the place that is asked about is the one between the fingers, not the tool face."""
    out = [poses.build(kg, ("gripper",), OUT) for kg in (KG, KG, KG, 0.0)]
    for m, _, _ in out:
        site, turned = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face"), np.zeros(9)
        mujoco.mju_quat2Mat(turned, m.site_quat[site])
        m.site_pos[site] += OUT / 1000 * turned.reshape(3, 3)[:, 2]
        m.site_sameframe[site] = 0                  # else MuJoCo takes the place of its body for it
    out[0][0].opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONSTRAINT          # what touches would count as weight
    return (*out, site)


def posture(way, x, z):
    """The six angles, rad, with the place between the fingers at x, z (mm); None where the arm does not come, or touches itself or the bench."""
    if way == 0:
        q = next((q for q in ARM.ik(reach.down_pose(x, 0.0, z + OUT, 0.0)) if ARM.working(q)), None)
    else:
        a, b = ARM.upper, ARM.home[0, 3] - ARM.shoulder[0] - ARM.upper + OUT
        dx, dz = x - ARM.shoulder[0], z - ARM.shoulder[2]
        c = (dx ** 2 + dz ** 2 - a ** 2 - b ** 2) / (2 * a * b)
        bend = -math.acos(c) if abs(c) <= 1 else math.nan
        q = np.array([0, math.atan2(b * math.sin(bend), a + b * math.cos(bend)) - math.atan2(dz, dx), bend, 0, 0, 0])
    if q is None or not ARM.within_limits(q):
        return None
    m, d, _ = arms()[3]
    Y.pose(m, d, q)
    return q if Y.clear(m, d) else None


@lru_cache
def lowest():
    """mm over the bench at which the fingers' tips touch it, the tool straight down."""
    return next(z for z in range(60) if posture(0, 350, z) is not None)


def answers(place):
    """For a way to hold the tool and x, z: N·m each joint holds | mm the tool sinks under the 2 kg | if the power dies: mm it falls, and what each gear gets of what it takes in a rare shock | the
    latter if the shoulder's brake is dead as well. None: no such posture."""
    if (q := posture(*place)) is None:
        return None
    full, falls, lands, empty, site = arms()
    joints, low = full[2], []
    Y.pose(*full[:2], q)
    held = [abs(Y.joint_wrench(*full[:2], i, joints[i])[0]) for i in range(6)]
    for m, d, _ in (full, empty):
        Y.pose(m, d, q)
        low.append(sum(Y.sag(m, d, Y.placed(m, d, q, Y.springs(joints)), d.site_xpos[site].copy()).values()))
    fall.BENCH = lowest() / 1000
    one, both = fall.fall(falls, np.degrees(q)), fall.fall(falls, np.degrees(q), brakes={1: 0.0})
    crash = None if both.ends == "stands" else Y.crash_at(*falls[:2], joints, site, *both.steps[-1], dt=1e-4)
    gears = np.zeros(6) if one.ends == "stands" else hit.follow(dict(stop=None, q=np.degrees(q), rubs=fall.RUBS, brakes=fall.HOLDS, ground=(site, HARD, fall.BENCH), long=0.5, after=0.08, step=4e-5), lands)[0]
    return [*held, np.linalg.norm(low[0] - low[1]), one.far, *gears, *(np.zeros(6) if crash is None else crash[4] / [j["spec"]["momentary_torque"] for j in joints])]


def warms(seen, loads, rubs=23.0, more=1.0):
    """How warm the shoulder's motor is every 2 minutes, °C, for what the shoulder holds in each of them, N·m; it ends where the motor switches itself off. From cold, brake open, under the skin with its fan, a
    room of 25 °C. rubs: what the gear's friction adds, N·m, as the arm came there by lifting. more: so many times the heat that this should make."""
    arm, grip = heat.Skinned(seen, 0, heat.FITTED), heat.torques(np.zeros(6), KG, True)[0]
    names = arm.names + [f"{what}, {s}" for s, *_ in heat.SECTIONS for what in ("air", "skin")]
    store = np.concatenate([arm.holds, [v for _, on, *_ in heat.SECTIONS for v in (5.0, seen[f"skin on {on}"] * .002 * 1050 * 1400)]]) / 120
    was, winding, out, solve = np.zeros(len(names)), 0.0, [], np.linalg.solve
    for torque in loads:
        load = grip * torque / grip[1]
        load[1], load[2] = load[1] + rubs, load[2] + 13.8
        made, own = arm.made(load, {}), heat.copper(arm.joints[1], load[1], arm.a["motor"])
        made[1] += (more - 1) * own
        np.linalg.solve = lambda k, b: solve(k + np.diag(store), b + store * was)           # one step of time, as in warm.py
        try:
            now = arm.settled(made, False, heat.HOLDING)
        finally:
            np.linalg.solve = solve
        was = np.array([now[n] for n in names])
        winding += (.8 * more * own - winding) * (1 - math.exp(-2 / 3))
        out.append(25 + now["J2"] + winding)
        if out[-1] > OFF:
            break
    return np.array(out)


def minutes(seen, torque):
    """Minutes until the shoulder's motor switches itself off, inf: not within 8 hours."""
    way = warms(seen, [torque] * 240)
    return 2.0 * len(way) if way[-1] > OFF else math.inf


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    places = [(w, x, z) for w, (_, step) in enumerate(WAYS) for x in range(0, 801, step) for z in range(0, 961 if w else 401, step)]
    weights = np.arange(30.0, 56.0, 2.5)
    with ProcessPoolExecutor(12) as pool:
        got = pool.map(answers, places, chunksize=8)
        curve = np.array(list(pool.map(partial(minutes, heat.looks()), weights)))
        got = list(got)
    at, out = (np.array([v[i] for v in zip(places, got) if v[1] is not None], float) for i in (0, 1))
    share = (out[:, :6] / [j["spec"]["rated_torque"] for j in arms()[0][2]]).max(1)
    print("Minutes until the shoulder's motor switches itself off, by the N·m it holds: " + ", ".join(f"{w:g}: {v:g}" for w, v in zip(weights, curve)))
    for w, (name, _) in enumerate(WAYS):
        here = at[:, 0] == w
        p, a, one, two = at[here, 1:], out[here], out[here, 8:14].max(1), out[here, 14:].max(1)
        over = one > 1
        print(f"{name}: {len(p)} places, {p[:, 0].min():.0f} to {p[:, 0].max():.0f} mm out, {p[:, 1].min():.0f} to {p[:, 1].max():.0f} up. Motors {100 * share[here].min():.0f} to {100 * share[here].max():.0f} %, "
              f"the shoulder up to {a[:, 1].max():.0f} N·m. Sinks {a[:, 6].min():.1f} to {a[:, 6].max():.1f} mm\n"
              f"  the power dies: caught in the air in {100 * (one == 0).mean():.0f} % of them, after {a[one == 0, 7].max():.0f} mm at most; else on the bench, and a gear gets up to {100 * one.max():.0f} %, at {p[one.argmax()]}, J{a[one.argmax(), 8:14].argmax() + 1}. "
              f"Over 100 % in {100 * over.mean():.0f} %, {p[over, 0].min():.0f} to {p[over, 0].max():.0f} out, {p[over, 1].min():.0f} to {p[over, 1].max():.0f} up\n"
              f"  and the shoulder's brake is dead: over 100 % in {100 * (two > 1).mean():.0f} % of them; {100 * (two[p[:, 1] >= 150] > 1).mean():.0f} % of those 150 mm up or more, {100 * (two[p[:, 1] <= 50] > 1).mean():.0f} % of those 50 up or less")
    here = at[:, 0] == 0
    draw(at[here, 1:], out[here], share[here], weights, curve)
    return 0


def draw(at, out, share, weights, curve):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10.5})
    blue = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    ink, second, line, none, over, bone = "#191919", "#666666", "#e7e7e7", "#efefef", "#dc3c3d", "#9c9c9c"
    step = WAYS[0][1]
    xs, zs = (np.arange(at[:, i].min(), at[:, i].max() + 1, step) for i in (0, 1))
    cell = tuple(((at[:, i] - low[0]) / step).round().astype(int) for i, low in ((1, zs), (0, xs)))

    def grid(values):
        g = np.full((len(zs), len(xs)), np.nan)
        g[cell] = values
        return np.ma.masked_invalid(g)
    left, lost = 1 / np.maximum(np.interp(out[:, 1], weights, 1 / curve), 1e-9), 100 * out[:, 8:14].max(1)
    maps = [("Torque: how hard the motors work", "% of the hardest-worked motor's continuous rating", 100 * share, [20, 30, 40, 50, 60, 70, 80, 90], blue, None),
            ("Time: how long it may hold still there", "minutes, from cold, until the shoulder's motor switches itself off", np.where(left < 480, left, np.nan), [60, 75, 90, 120, 180, 480], blue[1:6][::-1], "as long as\nit likes"),
            ("Accuracy: how far the tool sinks under the 2 kg", "mm, before the software corrects it", out[:, 6], [.1, .15, .2, .25, .3, .35, .4, .5], blue, None),
            ("Avoidance: if the power dies while it is there", "% of what the hardest-hit gear may get in a rare shock", np.where(lost > 0, lost, np.nan), [0, 25, 50, 75, 100, 160], [*blue[1:4], blue[5], over], "the brakes catch\nit in the air")]
    m, d, _ = arms()[3]
    Y.pose(m, d, posture(0, 360, 150))
    joints = [(0, 0), *(1000 * d.xanchor[i][[0, 2]] for i in (1, 2, 4)), 1000 * d.site_xpos[arms()[4]][[0, 2]]]
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 9.2), sharex=True, sharey=True, facecolor="white")
    fig.subplots_adjust(left=.055, right=.965, bottom=.06, top=.868, wspace=.12, hspace=.2)
    for ax, (title, unit, values, steps, colours, empty) in zip(axes.flat, maps):
        if empty:
            ax.pcolormesh(xs, zs, grid(np.zeros(len(at))), cmap=ListedColormap([none]), shading="nearest")
            ax.text(245, 215, empty, color=second, ha="center", va="center")
        shown = ax.pcolormesh(xs, zs, grid(values), cmap=ListedColormap(colours), norm=BoundaryNorm(steps, len(colours)), shading="nearest")
        ax.plot(*zip(*joints), color=bone, lw=5, solid_capstyle="round", solid_joinstyle="round", alpha=.75, zorder=3)
        ax.plot(*zip(*joints[1:4]), "o", color="white", mec=bone, mew=2, ms=8, zorder=4)
        ax.text(0, 1.065, title, transform=ax.transAxes, color=ink, fontweight="bold", fontsize=12)
        ax.text(0, 1.015, unit, transform=ax.transAxes, color=second)
        bar = fig.colorbar(shown, ax=ax, shrink=.82, pad=.015, aspect=22, ticks=steps)
        bar.outline.set_visible(False)
        bar.ax.tick_params(length=0, colors=second)
        ax.set(xlim=(-45, 590), ylim=(0, 500), aspect="equal")
        ax.grid(color=line, lw=.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=second)
        ax.spines[:].set_visible(False)
    bad = at[lost > 100] / 10
    axes[1, 1].annotate(f"a gear gets too much:\n{bad[:, 0].min():.0f} to {bad[:, 0].max():.0f} cm out, {bad[:, 1].min():.0f} to {bad[:, 1].max():.0f} up", (10 * bad[:, 0].mean() + 12, 10 * bad[:, 1].max() - 8), (450, 428), color=ink, ha="center",
                        arrowprops=dict(arrowstyle="-", color=ink, lw=1))
    for ax in axes[1]:
        ax.set_xlabel("mm out from the middle of the base", color=second)
    for ax in axes[:, 0]:
        ax.set_ylabel("mm above the bench", color=second)
    fig.text(.012, .965, "What the arm can do where: 2 kg in the gripper, pointing straight down", color=ink, fontsize=15, fontweight="bold")
    fig.text(.012, .938, "Each square is one place of the gripper. Darker is closer to the limit. Worked out from the drawn arm, nothing measured.", color=second)
    fig.savefig(HERE / "maps.png", dpi=130)


if __name__ == "__main__":
    sys.exit(main())
