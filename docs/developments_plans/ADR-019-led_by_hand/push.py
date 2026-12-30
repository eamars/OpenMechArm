"""How hard a hand has to push at the tool to move the arm, while the motors carry its weight.

Run from the repository's root:  python .../hand_guiding/push.py          a few seconds; writes nothing

A joint moves once the push turns it harder than its friction holds. Friction: FRICTION in sim/heat.py, one figure for each size of joint. The gripper is on, and the hand holds its body, HAND mm in front
of the tool face. Prints, over the poses in which the arm works:
  1  each joint alone, pushed square to its lever
  2  a push straight out or in, sideways, up or down: with nothing done about friction; with a part of it carried; and with targets that give way to the push, by LAW, as lead.py tries it on one joint
  3  weight, inertia and lever of the joints, for lead.py
  4  what 10 N at the hand change in what a joint can say of itself
"""
import math
import sys
from pathlib import Path

import mujoco
import numpy as np
from scipy.optimize import linprog, minimize

HERE = Path(__file__).resolve().parent
REPO = next(p for p in (*HERE.parents, Path.cwd()) if (p / "arm" / "arm.toml").exists())
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "CAD", "docs/developments_plans/ADR-006-shoulder_motor/under-load")]
import buses  # noqa: E402
import dynamics  # noqa: E402
import heat  # noqa: E402
import kinematics  # noqa: E402
import poses  # noqa: E402

HAND = 60.0                     # mm in front of the tool face: the middle of the gripper's motor and body
OUT = (250.0, 350.0, 450.0, 550.0, 650.0)       # mm from the base's axis to the hand
HIGH = (150.0, 200.0, 250.0, 300.0, 350.0)      # mm from the bench to the tool face
LEAN = (0.0, 45.0, 90.0)        # degrees from straight down to level
COUNT = 2 * math.pi / 2 ** 19   # rad: one step of the output's encoder
WAYS = {"out or in": (1, 0, 0), "sideways": (0, 1, 0), "up or down": (0, 0, 1)}
CARRIED = .6                    # the part of the friction, as thought, that can be given without the arm running off by itself, should the friction be a third lower

# the law of lead.py for each size of joint. dead: N·m felt that it does not answer; drag: N·m for each rad/s; behind: friction of the output's bearing and seal, N·m, which the hand has to move by itself
# (assumed: 6 to 11 % of the joint's friction). lead.py has J2 and J5; the middle size lies between them
LAW = {"PHU20H-90-101": dict(dead=3.0, drag=15.0, behind=1.5), "PHU17H-80-101": dict(dead=2.0, drag=7.0, behind=.9), "PHU14H-70-101": dict(dead=1.0, drag=1.2, behind=.5)}
STARTS = 1.3                    # that friction as it breaks loose, times what it is in motion (joint.c)


def law(joints):
    """For each joint: N·m of the hand from which on it goes, and its drag."""
    mine = [LAW[j["model"]] for j in joints]
    return np.array([a["dead"] + STARTS * a["behind"] for a in mine]), np.array([a["drag"] for a in mine])


def stand(arm, out, high, lean):
    """The arm's working posture with the hand `out` mm from the base's axis and the tool face `high` mm over the bench, or None."""
    a = math.radians(lean)
    z, x = np.array([math.sin(a), 0.0, -math.cos(a)]), np.array([math.cos(a), 0.0, math.sin(a)])
    pose = np.eye(4)
    pose[:3, 0], pose[:3, 1], pose[:3, 2] = x, np.cross(z, x), z
    pose[:3, 3] = np.array([out - HAND * z[0], 0.0, high])
    found = [q for q in arm.ik(pose) if arm.working(q)]
    return min(found, key=lambda q: abs(q[3]) + abs(q[5])) if found else None


def levers(m, d, q):
    """m the hand goes for each rad of each joint: 3 x 6."""
    dynamics.pose(m, d, q)
    face = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    go, turn = np.zeros((3, m.nv)), np.zeros((3, m.nv))
    mujoco.mj_jac(m, d, go, turn, d.site_xpos[face] + d.site_xmat[face].reshape(3, 3)[:, 2] * HAND / 1000, m.site_bodyid[face])
    return go[:, :6]


def straight(go, holds, way):
    """N along `way` that move the hand straight on, slowly, while the tool may turn as it likes and the hand gives whatever it takes sideways: the largest push along `way` that turns no joint harder than
    it holds. (What friction holds at the most and what motion against it takes at the least are the same figure.)"""
    return -linprog(-way, A_ub=np.vstack([go.T, -go.T]), b_ub=np.concatenate([holds, holds]), bounds=[(None, None)] * 3).fun


def led(go, holds, drag, way, speed):
    """The same with each joint going as the law says, at `speed` m/s. A joint that is turned by t goes at (t - holds) / drag: the force for a motion is where this sum is least."""
    def cost(force):
        t = go.T @ force
        over = np.maximum(np.abs(t) - holds, 0)
        return (over ** 2 / (2 * drag)).sum() - speed * way @ force, go @ (np.sign(t) * over / drag) - speed * way
    tries = [minimize(cost, way * s, jac=True, method="BFGS", options=dict(gtol=1e-6, maxiter=500)) for s in (10, 30, 100)]
    return way @ min(tries, key=lambda r: r.fun).x


def working(m, d, arm):
    for lean in LEAN:
        for out in OUT:
            for high in HIGH:
                q = stand(arm, out, high, lean)
                if q is None:
                    continue
                d.qpos[:] = q
                mujoco.mj_fwdPosition(m, d)
                if dynamics.clear(m, d):
                    yield q


def span(values):
    """The middle, and what nine poses of ten stay under."""
    return f"{np.median(values):3.0f} ({np.percentile(values, 90):.0f})"


def for_picture():
    """J1 to J5 alone, 450 mm out: N with nothing done about friction, N at which the law starts."""
    m, d, joints = poses.build(0.0, ("gripper",))
    arms = np.linalg.norm(levers(m, d, stand(kinematics.load(), 450.0, 250.0, 0.0)), axis=0)[:5]
    return [j["name"] for j in joints[:5]], [heat.FRICTION[j["model"]] for j in joints[:5]] / arms, law(joints)[0][:5] / arms


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m, d, joints = poses.build(0.0, ("gripper",))
    arm, holds, drag = kinematics.load(), *law(joints)
    f = np.array([heat.FRICTION[j["model"]] for j in joints])
    print("N·m at the output:  friction", ", ".join(f"{j['name']} {x:.1f}" for j, x in zip(joints, f)), "  the law starts at", ", ".join(f"{x:.1f}" for x in holds))

    print("\n1. Each joint alone, the push square to its lever: N at the hand with nothing done about friction / at which the law starts. Tool face 250 mm over the bench, straight down as far as that reaches")
    print("   mm out " + "".join(f"{j['name']:>10}" for j in joints))
    for out, lean in ((250.0, 0.0), (350.0, 0.0), (450.0, 0.0), (550.0, 45.0), (650.0, 90.0)):
        arms = np.linalg.norm(levers(m, d, stand(arm, out, 250.0, lean)), axis=0)
        print(f"   {out:5.0f}  " + "".join(f"{f'{x / a:.0f} / {y / a:.0f}':>10}" if a > .03 else f"{'twist':>10}" for x, y, a in zip(f, holds, arms)) + f"      leaning {lean:2.0f}°; levers, mm: " + " ".join(f"{1000 * a:.0f}" for a in arms))
    print(f"   J6 is only twisted: {f[5]:.1f} N·m / {holds[5]:.1f}")

    all_levers = [levers(m, d, q) for q in working(m, d, arm)]
    print(f"\n2. A push straight on, N along the way: the middle of {len(all_levers)} poses (nine of ten need less), the hand {OUT[0]:.0f} to {OUT[-1]:.0f} mm out, the tool straight down, leaning and level")
    for name, way in WAYS.items():
        way = np.array(way, float)
        bare = np.array([straight(go, f, way) for go in all_levers])
        print(f"   {name:11} nothing done: {span(bare)}   {100 * CARRIED:.0f} % of the friction carried: {span(bare * (1 - CARRIED))}; if it is a third lower {np.median(bare) * (2 / 3 - CARRIED):.0f}, a third higher {np.median(bare) * (4 / 3 - CARRIED):.0f}   "
              f"the law, first felt by a joint: {span([(holds / np.maximum(np.abs(go.T @ way), 1e-6)).min() for go in all_levers])}   starting: {span([straight(go, holds, way) for go in all_levers])}   at 100 mm/s: {span([led(go, holds, drag, way, .1) for go in all_levers])}")
    print(f"   0.3 kg that the arm does not know of are a hand that pushes down with {.3 * 9.81:.1f} N")

    print("\n3. With the gripper on, without the rotors")
    for words, q in (("tool down, 450 out", stand(arm, 450.0, 250.0, 0.0)), ("tool down, 250 out", stand(arm, 250.0, 250.0, 0.0)), ("tool level, 650 out", stand(arm, 650.0, 250.0, 90.0)), ("stretched out level", np.zeros(6))):
        arms = np.linalg.norm(levers(m, d, q), axis=0)
        print(f"   {words:20} " + "   ".join(f"{joints[i]['name']}: {weight:4.1f} N·m {turns:5.3f} kg·m2 {1000 * arms[i]:3.0f} mm" for i in (0, 1, 2, 4)
                                             for weight, turns in [(abs(dynamics.joint_wrench(m, d, i, joints[i])[0]) if dynamics.pose(m, d, q) is None else 0, poses.inertia(m, d, np.degrees(q), i))]))

    print("\n4. What 10 N at the hand change, square to each lever, 450 mm out, tool down")
    arms, rated = np.linalg.norm(levers(m, d, stand(arm, 450.0, 250.0, 0.0)), axis=0), buses.load()["motor_torque"]
    for i, j in enumerate(joints[:5]):
        step, part = COUNT * j["spec"]["stiffness"], 1000 / 101 / rated[j["model"]]
        print(f"   {j['name']}: {10 * arms[i]:3.1f} N·m. The two encoders part by {10 * arms[i] / step:2.0f} steps, one is {step / arms[i]:.1f} N. The current, once the joint turns: {10 * arms[i] * part:2.0f} thousandths, where friction alone takes {f[i] * part:3.0f}")
    print(f"   The upper arm leans by {10 * arms[1] / joints[1]['spec']['stiffness'] * 1000:.1f} thousandths of a radian, so its motion sensor feels {10 * arms[1] / joints[1]['spec']['stiffness'] * 1000:.1f} thousandths of g; one step of it is 0.5, and it may be 12 beside the truth")


if __name__ == "__main__":
    main()
