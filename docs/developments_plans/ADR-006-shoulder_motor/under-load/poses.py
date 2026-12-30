"""What the shoulder (J2) has to lift from standstill in each pose, against what its drive may give there, for different amounts of friction in the joint.

Run:  python docs/developments_plans/ADR-006-shoulder_motor/under-load/poses.py          a quarter of a minute; changes nothing but lifting.png beside it

Prints: the weight on the shoulder by its angle, worst over elbow and wrist; the inertia it turns; what each torque limit starts to lift at each friction level;
and in which poses the arm does not start. Friction levels: see LEVELS, each with where it comes from.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "CAD")]
import dynamics  # noqa: E402
import model as arm_model  # noqa: E402
import sizing  # noqa: E402

RATIO = 101.0
PASSES = 0.7            # arm/buses.toml: what a limit of so many N·m is reckoned with
# friction seen at the motor's shaft: (N·m that is there without load, share of the load that comes on top), as the joint is about to move
LEVELS = {
    "bare gear, as usual (HD table: 0.043 at most, usual 1/2 to 1/3; 20 °C)": (0.020, 0.05),
    "bare gear, the most HD gives": (0.043, 0.09),
    "whole joint like HD's SHA20A-101 (its rating table: 33 N·m/A x 2.0 A - 43 N·m = 23)": (0.23, 0.0),
    "sealed unit, the most HD gives (SHF/SHG-20-100-2UH: 0.32), 20 °C": (0.32, 0.05),
}


def build(kg, fitted=(), out=None):
    """The arm without the rotors' inertia; kg on the flange at the payload's place, or `out` mm in front of the tool face."""
    arm, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    far = (np.array(arm["payload"]["centre"]) - np.array(arm["tool_face"]["centre"]))[0] if out is None else out
    load = f'<geom name="payload" type="sphere" size="0.03" pos="0 0 {far / 1000}" mass="{kg}"/>' if kg else ""
    xml = arm_model.build_xml(load, fitted=set(arm_model.bought.AS_DRAWN) | set(fitted)).replace('gravcomp="1"', 'gravcomp="0"')
    m = mujoco.MjModel.from_xml_string(xml)
    m.dof_armature[:] = 0.0
    m.dof_damping[:] = 0.0
    m.actuator_gainprm[:] = 0.0
    m.actuator_biasprm[:] = 0.0
    return m, mujoco.MjData(m), joints


def lift(m, d, joints, q):
    """N·m the shoulder's drive has to give to hold the arm, positive when it holds it up from the front (angle falling = lifting)."""
    dynamics.pose(m, d, np.radians(q))
    return -dynamics.joint_wrench(m, d, 1, joints[1])[0]


def inertia(m, d, q, joint=1):
    """kg·m2 about a joint's axis (the shoulder's), the other joints standing still in themselves. Without contacts and limits: their forces would count as inertia."""
    was, one = m.opt.disableflags, np.zeros(6)
    m.opt.disableflags = was | mujoco.mjtDisableBit.mjDSBL_CONSTRAINT
    one[joint] = 1.0
    dynamics.pose(m, d, np.radians(q), 0.0, one)
    pushed = d.qfrc_inverse[joint]
    dynamics.pose(m, d, np.radians(q))
    m.opt.disableflags = was
    return pushed - d.qfrc_inverse[joint]


def grip_out():
    """mm from the tool face to the middle between the gripper's fingers."""
    arm = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")[0]
    return np.mean([s["at"][0] for s in arm_model.bought.shapes({"gripper", "wired camera", "boards"}) if s["name"] in ("gripper, finger +", "gripper, finger -")]) - arm["tool_face"]["centre"][0]


def starts(limit, level):
    """N·m of weight that a torque limit (as arm.toml has it, reckoned with PASSES) just starts to lift."""
    still, share = level
    motor = limit / RATIO / PASSES
    return max(0.0, RATIO * (motor - still) / (1 + share))


def holds(limit, level):
    """N·m of weight that it holds without giving way: friction helps."""
    still, share = level
    return RATIO * (limit / RATIO / PASSES + still) / (1 - share)


def most_friction():
    """How much friction the joint may have, read on the bare joint as thousandths of the motor's rated 0.85 N·m (0x6077), before each thing stops working. 5 % of the load on top is allowed for."""
    share, rated = 0.05, 0.85
    motor = lambda limit: limit / RATIO / PASSES                # N·m the motor may give under a limit as arm.toml has it
    moving, rotor, j1 = 56.9, 4.1, 10.5                         # sim/dynamics.py loads: J2's and J1's hardest move; the rotor's own part of it
    rows = [("the zero search, weight + 5 N·m: J1, or the shoulder upright (no weight)", motor(5.0)),
            ("the zero search: the bare arm level (30 N·m)", motor(35.2) - 30.2 * (1 + share) / RATIO),
            ("J1, the same joint, limit 22: its hardest move", motor(22.0) - (j1 * (1 + share) + rotor) / RATIO),
            ("J2 at 33, zero in doubt: the bare arm at 45° (21.4 N·m)", motor(33.0) - 30.2 * np.cos(np.pi / 4) * (1 + share) / RATIO),
            ("J2 at 40, zero in doubt: gripper on, level (35 N·m)", motor(40.0) - 35.0 * (1 + share) / RATIO),
            ("J2 at 40, zero in doubt: the bare arm, level (30 N·m)", motor(40.0) - 30.2 * (1 + share) / RATIO),
            ("J2 at 66: the hardest move with 2 kg, by our sum 57 N·m and the rotor", motor(66.0) - (moving * (1 + share) + rotor) / RATIO),
            ("the motor within its rating for good after lifting 2 kg in the gripper (50 N·m)", rated - 50.0 * (1 + share) / RATIO),
            ("the motor within its rating for good after lifting 2 kg on the flange (44 N·m)", rated - 44.2 * (1 + share) / RATIO),
            ("J2 at 66: lifts 2 kg in the gripper slowly", motor(66.0) - 50.0 * (1 + share) / RATIO)]
    print("\nThe most friction with which each thing still works: N·m at the motor, the same at the output, and what 0x6077 then reads on the bare joint, turning slowly (thousandths of 0.85 N·m)")
    for words, most in sorted(rows, key=lambda r: r[1]):
        print(f"  {most:5.2f} N·m  {most * RATIO:5.1f}  {1000 * most / rated:4.0f}   {words}")
    print("  To hold against it: published bare gear 0.02 to 0.04 N·m (25 to 50); Harmonic Drive's own joint of this size 0.23 (270); sealed unit, the most 0.32 (380); its next size up 0.30 to 0.32 (SHA25A-101: 22 x 4.7 - 73 and 39 x 2.9 - 81 N·m)")
    print("  Cold: the no-load running torque of a bare gear of this size at 500 turns a minute is 1.4 times that of 20 °C at 10 °C, 2.2 times at 0 °C (catalogue); near standstill it hardly changes (DLR 2018, 2019)")


def picture():
    """What the motor has to give to lift, against what it may give."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid, blue, orange = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 10})
    rows = [("Bare arm", 30.2), ("With the hotend", 33.0), ("With the empty gripper", 35.0), ("2 kg on the flange", 44.2), ("2 kg in the gripper", 50.0)]
    fig, ax = plt.subplots(figsize=(12, 4.9))
    for y, (name, weight) in enumerate(reversed(rows)):
        ax.barh(y, weight - .15, height=.42, color=blue, zorder=2)
        ax.barh(y, 23.0 - .15, left=weight + .15, height=.42, color=orange, zorder=2)
        low, high = weight * 1.05 + 2.0, weight * 1.05 + 32.0
        ax.plot([low, high], [y - .33, y - .33], color=soft, lw=1.5, zorder=3, solid_capstyle="butt")
        for x in (low, high):
            ax.plot([x, x], [y - .39, y - .27], color=soft, lw=1.5, zorder=3)
        ax.text(weight / 2, y, f"{weight:.0f}", color="white", ha="center", va="center", zorder=4)
    top = len(rows) - .42
    for limit, words, side in ((33 / PASSES, "zero in doubt\nlimit 33", "right"), (40 / PASSES, "zero in doubt, near level\nlimit 40", "left"), (.85 * RATIO, "for good\nthe motor", "right"), (66 / PASSES, "ordinary work\nlimit 66", "left")):
        ax.plot([limit, limit], [-.6, top], color=soft, lw=1.5, dashes=(4, 2.7), zorder=5)
        ax.text(limit + (.6 if side == "left" else -.6), top + .02, f"{words}: {limit:.0f}", ha=side, va="bottom", color=ink, fontsize=9.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)], color=ink)
    ax.set_ylim(-.62, len(rows) + .25)
    ax.set_xlim(0, 112)
    ax.set_xlabel("N·m that the motor pushes with, counted at the output", color=soft)
    ax.grid(axis="x", color=grid, lw=1)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(colors=soft, length=0)
    ax.tick_params(axis="y", labelcolor=ink)
    ax.barh(-5, 1, color=blue, label="the arm's weight, stretched out level")
    ax.barh(-5, 1, color=orange, label="friction in the joint: 23, if it is like Harmonic Drive's own of this size")
    ax.plot([-9, -8], [-5, -5], color=soft, lw=1.5, label="from a bare gear's friction to the most published")
    marks, words = ax.get_legend_handles_labels()
    order = sorted(range(3), key=lambda k: ("weight" not in words[k], "23" not in words[k]))
    fig.legend([marks[k] for k in order], [words[k] for k in order], loc="upper left", bbox_to_anchor=(.012, .925), ncol=3, frameon=False, fontsize=10, labelcolor=ink, handlelength=1.4, columnspacing=1.8)
    fig.suptitle("What the shoulder's motor has to give to lift the arm. It starts if the bar ends before the limit in force", x=.018, ha="left", fontsize=12, color=ink)
    fig.subplots_adjust(left=.155, right=.985, top=.86, bottom=.12)
    fig.savefig(HERE / "lifting.png", dpi=110)
    print("\nwritten: lifting.png")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cases = {"bare arm": build(0.0), "hotend on": build(0.0, ("hotend",)), "touch probe on": build(0.0, ("touch probe",)), "gripper, empty": build(0.0, ("gripper",)),
             "2 kg on the flange": build(2.0), "2 kg in the gripper": build(2.0, ("gripper",), grip_out())}
    print("Stretched out level: the weight on the shoulder, and the inertia it turns without its own rotor (1.40 kg·m2 at the output)")
    for name, (m, d, joints) in cases.items():
        q = np.zeros(6)
        print(f"  {name:22} {lift(m, d, joints, q):5.1f} N·m   {inertia(m, d, q):5.2f} kg·m2")

    print("\nWhat each limit starts to lift, and what it holds, N·m (limits as arm.toml has them, 70 % passed on assumed there)")
    for level, values in LEVELS.items():
        row = "   ".join(f"{limit:.0f}: {starts(limit, values):5.1f} / {holds(limit, values):5.1f}" for limit in (66.0, 40.0, 33.0))
        share = 44.2 / RATIO / (44.2 / RATIO * (1 + values[1]) + values[0])
        print(f"  {row}   of the motor's torque comes out, lifting 44.2: {100 * share:3.0f} %   {level}")
    print("  the same if a fixed share came out:")
    for share in (0.70, 0.60, 0.55):
        print("  " + "   ".join(f"{limit:.0f}: {limit / PASSES * share:5.1f}" for limit in (66.0, 40.0, 33.0)) + f"   at {100 * share:.0f} %")

    # over the travel: the worst elbow and wrist for each angle of the shoulder
    angles = np.arange(-110.0, 3.1, 2.5)
    elbows, wrists = np.arange(-150.0, 150.1, 7.5), ((0, 0), (0, 45), (0, -45), (90, 0), (0, 90), (0, -90))
    lim = np.degrees(cases["bare arm"][0].jnt_range)
    print("\nBy the shoulder's angle (0 = level, -90 = upright): the most it has to lift, worst over elbow and wrist, N·m; and the most it is pulled over backwards")
    print("  angle   " + "".join(f"{n:>22}" for n in cases))
    worst = {n: [] for n in cases}
    for a in angles:
        cells = []
        for name, (m, d, joints) in cases.items():
            up = back = 0.0
            for e in elbows:
                for r, p in wrists:
                    q = np.array([0.0, a, e, r, p, 0.0])
                    if np.any(q < lim[:, 0]) or np.any(q > lim[:, 1]):
                        continue
                    d.qpos[:] = np.radians(q)
                    mujoco.mj_fwdPosition(m, d)
                    if not dynamics.clear(m, d):
                        continue
                    w = lift(m, d, joints, q)
                    up, back = max(up, w), max(back, -w)
            worst[name].append((a, up, back))
            cells.append(f"{up:8.1f} /{back:6.1f}")
        if round(a / 2.5) % 4 == 0:
            print(f"  {a:6.1f}  " + "".join(f"{c:>22}" for c in cells))

    j = cases["bare arm"][2][1]
    print("\nWhere the arm does not start, by friction level and by what is in force ('agreed': gravity bears the zero out, as always in ordinary work; 'in doubt': 33, and 40 for lifting within 45° of level)")
    for level, values in LEVELS.items():
        print(f"  {level}")
        for state in ("agreed", "in doubt"):
            out = []
            for name, rows in worst.items():
                fails = []
                for a, up, back in rows:
                    strong = state == "agreed" and a > j["front"]
                    limit = 66.0 if strong else 40.0 if state == "in doubt" and abs(a) < 45.0 else 33.0
                    if up > starts(limit, values):
                        fails.append(("up", a, up, limit))
                    if back > starts(33.0, values):
                        fails.append(("forwards from behind", a, back, 33.0))
                if fails:
                    ups = [f for f in fails if f[0] == "up"]
                    rear = [f for f in fails if f[0] != "up"]
                    words = []
                    if ups:
                        words.append(f"lifting from {min(f[1] for f in ups):.0f} to {max(f[1] for f in ups):.0f}°")
                    if rear:
                        words.append(f"coming forwards from {min(f[1] for f in rear):.0f} to {max(f[1] for f in rear):.0f}°")
                    out.append(f"{name}: {' and '.join(words)}")
            print(f"    {state:9} {'; '.join(out) or 'starts everywhere'}")
    most_friction()
    picture()


if __name__ == "__main__":
    main()
