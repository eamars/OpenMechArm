"""What the arm's weight, speed and springiness do: the numbers behind docs/mechanics.md and docs/safety.md.

Run:  python sim/dynamics.py             (all of it; under a minute)
      python sim/dynamics.py loads       the largest load on each joint over many poses, not only
                                         stretched out
      python sim/dynamics.py stiffness   how far the tool gives under a push, which part gives,
                                         and the arm's slowest vibration
      python sim/dynamics.py power       how far the tool falls when the motors are cut
      python sim/dynamics.py contact     how hard the arm hits a person at a given speed
      python sim/dynamics.py crash       how hard the arm hits something that does not give, and what it can afford
      python sim/dynamics.py stops       whether a joint may hit its hard stop at full speed

Built from arm/arm.toml through sim/model.py, with gravity on and the payload in place.
`stiffness` also needs CAD/fea.json (python CAD/fea.py).
"""

from __future__ import annotations

import itertools
import json
import math
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))
sys.path.insert(0, str(REPO / "CAD"))

import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import sizing  # noqa: E402

ACCEL = math.radians(180.0)
SIDE_GIVE = 0.175       # mm at the tool under a 10 N sideways push, working pose: no worse than today's 0.170 (0.165 with the shorter wrist before)
BRAKE_DELAY = 0.15      # s, EYOU's user manual: the brake engages in about 150 ms


def loaded_model(payload=True):
    arm, joints, masses = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    p, face = arm["payload"], arm["tool_face"]
    out = np.array(p["centre"]) - np.array(face["centre"])
    tool = (f'<geom name="payload" type="sphere" size="0.03" pos="0 0 {out[0] / 1000}" mass="{p["mass"]}"/>' if payload else "")
    xml = arm_model.build_xml(tool, fitted=arm_model.bought.AS_DRAWN).replace('gravcomp="1"', 'gravcomp="0"')
    m = mujoco.MjModel.from_xml_string(xml)
    m.dof_armature[:] = [j["spec"]["rotor_inertia"] for j in joints]
    m.dof_damping[:] = 0.0
    m.actuator_gainprm[:] = 0.0
    m.actuator_biasprm[:] = 0.0
    return m, mujoco.MjData(m), joints


def pose(m, d, q, qd=0.0, qdd=0.0):
    d.qpos[:], d.qvel[:], d.qacc[:] = q, qd, qdd
    mujoco.mj_inverse(m, d)
    mujoco.mj_rnePostConstraint(m, d)


def joint_wrench(m, d, i, joint):
    """Force (N) and moment (N.m) across joint i, at its bearing, split along and across its axis."""
    body = i + 1
    r = d.xmat[body].reshape(3, 3)
    at = d.xpos[body] + r @ (np.array(joint["output_face"]) / 1000.0)
    axis = r @ np.array(joint["axis"], float)
    moment, force = d.cfrc_int[body][:3].copy(), d.cfrc_int[body][3:]
    moment += np.cross(d.subtree_com[1] - at, force)
    about = moment @ axis
    return about, np.linalg.norm(moment - about * axis), force


def clear(m, d):
    return all(c.dist >= 0.0 for c in d.contact[: d.ncon])


def loads(n=6000):
    m, d, joints = loaded_model()
    rng = np.random.default_rng(1)
    lim = m.jnt_range
    hold, move, tilt = np.zeros(6), np.zeros(6), np.zeros(6)
    back = down = 0.0
    where = np.zeros((6, 6))
    pose(m, d, np.zeros(6))
    level = [abs(joint_wrench(m, d, i, j)[0]) for i, j in enumerate(joints)]
    m.dof_armature[:] = 0.0         # the rotor loads the motor, not the gear's output
    speed = np.radians([j["speed_limit"] for j in joints])
    kept = 0
    while kept < n:
        q = rng.uniform(lim[:, 0], lim[:, 1])
        if kept % 2:                # half of the poses have the arm near level, where gravity is worst
            q[1], q[2] = rng.normal(0, 0.15, 2)
            q[3] = rng.choice([-1, 1]) * math.pi / 2 + rng.normal(0, 0.15)
        d.qpos[:] = q
        mujoco.mj_fwdPosition(m, d)
        if not clear(m, d):
            continue
        kept += 1
        pose(m, d, q)
        for i, j in enumerate(joints):
            t = abs(joint_wrench(m, d, i, j)[0])
            if t > hold[i]:
                hold[i], where[i] = t, np.degrees(q)
        lift = -joint_wrench(m, d, 1, joints[1])[0]             # the shoulder's drive has a limit of its own for each way
        back, down = max(back, lift if np.degrees(q[1]) < joints[1]["behind"] else 0.0), max(down, -lift)
        pose(m, d, q, rng.choice([-1, 1], 6) * speed, rng.choice([-1, 1], 6) * ACCEL)
        for i, j in enumerate(joints):
            t, b, _ = joint_wrench(m, d, i, j)
            move[i], tilt[i] = max(move[i], abs(t)), max(tilt[i], b)
    print(f"Largest load on each joint over {n} clear poses, payload 2 kg.")
    print("'Moving' has every joint at its own speed limit and 180 deg/s2 at once, in the worst mix of directions.\n")
    print("joint  model            holding: stretched level | worst pose / rated        moving / peak            tilt / bearing")
    bad = []
    motor = [t + j["spec"]["rotor_inertia"] * ACCEL for t, j in zip(move, joints)]      # the motor speeds up its own rotor too
    for i, j in enumerate(joints):
        s = j["spec"]
        print(f"{j['name']:<6} {j['model']:<16} {level[i]:15.1f} N·m | {hold[i]:5.1f} / {s['rated_torque']:4.1f} N·m ({100 * hold[i] / s['rated_torque']:3.0f} %)"
              f"   {move[i]:5.1f} / {s['peak_torque']:5.1f} ({100 * move[i] / s['peak_torque']:3.0f} %)"
              f"   {tilt[i]:5.1f} / {s['bending_moment']:5.1f} (x{s['bending_moment'] / tilt[i]:.1f})")
        if hold[i] > s["rated_torque"] or motor[i] > min(s["peak_torque"], j["torque_limit"]) or tilt[i] > s["bending_moment"]:
            bad.append(j["name"])
    print("\nThe drives' torque limits leave room for that and for the rotor:", ", ".join(f"{j['name']} {motor[i]:.0f} of {j['torque_limit']:.0f} N·m" for i, j in enumerate(joints)))
    for what, need, limit in (("lifting further back, past upright", back, joints[1]["torque_limit_back"]), ("lifting forwards from behind", down, joints[1]["torque_limit_down"])):
        print(f"J2 {what}: at most {need:.0f} N·m to hold, its drive gives {limit:.0f}. What is left speeds the arm up")
        if 1.2 * need > limit:
            bad.append(f"J2 {what}")
    print("\nWorst holding pose of J4 (degrees, J1..J6):", np.round(where[3]).astype(int).tolist())
    print("Verdict:", "FAIL: " + ", ".join(bad) if bad else "pass")
    return not bad


def skew(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def carry(v):
    """Movement at a point offset by v from where a movement (shift, turn) is given."""
    a = np.eye(6)
    a[:3, 3:] = -skew(v)
    return a


def springs(joints, gear=None):
    """Each spring between body i-1 and body i (i = 0 is the base on the bench), in the zero pose:
    (name, which body it turns with, point in m, 6 x 6 compliance in N, N.m, m, rad)."""
    fea = json.loads((REPO / "CAD" / "fea.json").read_text(encoding="utf-8"))
    fea.pop("last run", None)
    unit = np.diag([1e-3] * 3 + [1.0] * 3)          # mm -> m on movement; N.mm -> N.m on load
    load = np.diag([1.0] * 3 + [1e3] * 3)
    out = []
    for name, f in fea.items():
        c = unit @ np.array(f["compliance"]) @ load
        body = 0 if f["from"] == "bench" else int(f["from"][1])
        out.append((name, "parts", body, np.array(f["at"]) / 1000.0, (c + c.T) / 2))
    for i, j in enumerate(joints, start=1):
        a = np.array(j["axis"], float)
        k = (gear or {}).get(j["name"], j["spec"]["stiffness"])
        at = np.array(j["output_face"]) / 1000.0
        for kind, turn in (("gear", np.outer(a, a) / k), ("bearing", (np.eye(3) - np.outer(a, a)) / j["spec"]["bearing_tilt"])):
            c = np.zeros((6, 6))
            c[3:, 3:] = turn
            out.append((f"{j['name']} {kind}", kind, i, at, c))
    return out


def placed(m, d, q, items):
    """The springs moved and turned to pose q."""
    d.qpos[:] = q
    d.qvel[:] = 0.0
    mujoco.mj_forward(m, d)
    out = []
    for name, kind, body, at, c in items:
        r = d.xmat[body].reshape(3, 3) if body else np.eye(3)
        p = d.xpos[body] + r @ at if body else at
        rr = np.zeros((6, 6))
        rr[:3, :3] = rr[3:, 3:] = r
        out.append((name, kind, body, p, rr @ c @ rr.T))
    return out


def weighed_model(**room):
    """The arm with what it carries and what stands round it, as sim/model.py takes them, for working out loads: gravity on, the rotors left out as in loads()."""
    m = mujoco.MjModel.from_xml_string(arm_model.build_xml(**room).replace('gravcomp="1"', 'gravcomp="0"'))
    m.dof_armature[:] = 0.0
    m.dof_damping[:] = 0.0
    m.actuator_gainprm[:] = 0.0
    m.actuator_biasprm[:] = 0.0
    return m, mujoco.MjData(m)


def sag(m, d, items, tip):
    """How far the arm's own weight moves a point it carries, by kind of spring (gear, bearing, parts): mm in x, y, z."""
    out = {"gear": np.zeros(3), "bearing": np.zeros(3), "parts": np.zeros(3)}
    heavy = []
    for b in range(1, m.nbody):
        link = b
        while link > 6:                 # the tool's body hangs on one of the six links; the hot plate on none
            link = m.body_parentid[link]
        if link and m.body_mass[b] > 0:
            heavy.append((link, d.xipos[b], np.array([0, 0, -9.81 * m.body_mass[b]])))
    for _, kind, body, p, c in items:
        load = np.zeros(6)
        for link, at, w in heavy:
            if link >= body:            # everything from this spring outward hangs on it
                load[:3] += w
                load[3:] += np.cross(at - p, w)
        out[kind] += 1000 * (carry(tip - p) @ c @ load)[:3]
    return out


def frequencies(m, d, items):
    """Slowest vibrations (Hz) with the motors holding still: seven bodies on the springs between them."""
    nb = 7                                          # body 0 is the base joint's housing and the base top
    mass, stiff = np.zeros((6 * nb,) * 2), np.zeros((6 * nb,) * 2)
    tool = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "tool")
    owned = {i: [i] for i in range(1, nb)}
    owned[6].append(tool)
    lumps = [(0, 2.0, np.array([0, 0, 0.09]), np.eye(3) * 0.004)]
    for i, bodies in owned.items():
        for b in bodies:
            if m.body_mass[b] > 0:
                r = d.ximat[b].reshape(3, 3)
                lumps.append((i, m.body_mass[b], d.xipos[b].copy(), r @ np.diag(m.body_inertia[b]) @ r.T))
    for i, mm, c, inertia in lumps:
        a = carry(c)                                # body movement is kept at the origin
        block = np.zeros((6, 6))
        block[:3, :3], block[3:, 3:] = np.eye(3) * mm, inertia
        mass[6 * i:6 * i + 6, 6 * i:6 * i + 6] += a.T @ block @ a
    for i in range(nb):
        here = [s for s in items if s[2] == i]
        c = sum(carry(-s[3]) @ s[4] @ carry(-s[3]).T for s in here)      # compliance at the origin
        k = np.linalg.inv(c + np.diag([1e-10] * 3 + [1e-8] * 3))
        for p, sp_ in ((i, 1.0), (i - 1, -1.0)):
            for q_, sq in ((i, 1.0), (i - 1, -1.0)):
                if p >= 0 and q_ >= 0:
                    stiff[6 * p:6 * p + 6, 6 * q_:6 * q_ + 6] += sp_ * sq * k
    from scipy.linalg import eigh
    return np.sqrt(np.maximum(eigh(stiff, mass, eigvals_only=True)[:3], 0)) / (2 * math.pi)


def work_pose():
    """Tool pointing down in the middle of the 250 x 250 work area, 150 mm above the bench."""
    import reach
    arm = kinematics.load()
    return next(q for q in arm.ik(reach.down_pose(reach.PLATE_X, 0.0, 150.0, 0.0)) if arm.working(q))


def tip_give(m, d, items):
    """Compliance at the tool face, by spring (m/N in x, y, z)."""
    tip = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")].copy()
    return {(n, k): np.diag((carry(tip - p) @ c @ carry(tip - p).T)[:3, :3]) for n, k, _, p, c in items}


def stiffness():
    m, d, joints = loaded_model()
    light, dl, _ = loaded_model(payload=False)
    poses = {"stretched level": np.zeros(6), "working, tool down": work_pose()}
    for title, q in poses.items():
        items = placed(m, d, q, springs(joints))
        give = tip_give(m, d, items)
        total = sum(give.values())
        print(f"\nPose: {title}. A 10 N push at the tool face moves it by (mm):  "
              + "   ".join(f"{a} {v * 1e4:.2f}" for a, v in zip("xyz", total)))
        for axis, k in (("sideways (y)", 1), ("up and down (z)", 2)):
            kinds = {kind: sum(v[k] for (n, kk), v in give.items() if kk == kind) for kind in ("gear", "bearing", "parts")}
            top = sorted(give.items(), key=lambda kv: -kv[1][k])[:4]
            print(f"  {axis}: " + ", ".join(f"{kk} {100 * v / total[k]:.0f} %" for kk, v in kinds.items())
                  + ". Most from " + ", ".join(f"{n} {100 * v[k] / total[k]:.0f} %" for (n, _), v in top))
        f2 = frequencies(m, d, items)
        f0 = frequencies(light, dl, placed(light, dl, q, springs(joints)))
        print(f"  slowest vibrations: {f2[0]:.0f} and {f2[1]:.0f} Hz with 2 kg; {f0[0]:.0f} and {f0[1]:.0f} Hz with an empty flange")
    print("\nWhat a stiffer shoulder pair (PHU25, 46 kN·m/rad gear) would give, 2 kg, working pose:")
    q = poses["working, tool down"]
    for label, gear in (("as drawn", {}), ("J2 PHU25", {"J2": 46000.0}), ("J1 and J2 PHU25", {"J1": 46000.0, "J2": 46000.0})):
        f = frequencies(m, d, placed(m, d, q, springs(joints, gear)))
        print(f"  {label:<16} {f[0]:.1f} and {f[1]:.1f} Hz")
    side = 1000 * sum(tip_give(m, d, placed(m, d, q, springs(joints))).values())[1] * 10
    print(f"  {'pass' if side <= SIDE_GIVE else 'FAIL'}  sideways give at work {side:.3f} mm per 10 N, at most {SIDE_GIVE} asked")
    return bool(side <= SIDE_GIVE)


def power():
    """The motors go dead at once (STO, or the 48 V lost). The brakes hold after BRAKE_DELAY. Gear
    friction, which would slow the fall, is unknown and left out."""
    m, d, joints = loaded_model()
    m.opt.timestep = 0.0005
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    base, shoulder = (joints[i]["speed_limit"] for i in (0, 1))
    print(f"The motors cut, the brakes hold {BRAKE_DELAY * 1000:.0f} ms later; the tool face moves by:\n")
    for label, q, qd in (("stretched level, standing still", np.zeros(6), np.zeros(6)),
                         (f"stretched level, shoulder lowering at {shoulder:.0f} deg/s", np.zeros(6), np.radians([0, shoulder, 0, 0, 0, 0])),
                         ("working pose, standing still", work_pose(), np.zeros(6)),
                         (f"stretched level, base turning at {base:.0f} deg/s", np.zeros(6), np.radians([base, 0, 0, 0, 0, 0]))):
        d.qpos[:], d.qvel[:], d.time = q, qd, 0.0
        mujoco.mj_forward(m, d)
        start = d.site_xpos[site].copy()
        while d.time < BRAKE_DELAY:
            mujoco.mj_step(m, d)
        moved = (d.site_xpos[site] - start) * 1000
        speed = np.degrees(d.qvel)
        print(f"  {label:<50} {np.linalg.norm(moved):4.0f} mm ({-moved[2]:.0f} mm down); "
              f"then J1 at {abs(speed[0]):.0f}, J2 at {abs(speed[1]):.0f} deg/s")
    q = np.zeros(6)
    d.qpos[:], d.qvel[:] = q, 0
    mujoco.mj_forward(m, d)
    full = np.zeros((6, 6))
    mujoco.mj_fullM(m, d, full)
    pose(m, d, q)
    grav = abs(joint_wrench(m, d, 1, joints[1])[0])
    for i, name, against in ((0, "base", 0.0), (1, "shoulder, lowering", grav)):
        spare, speed = joints[i]["torque_limit"] - against, math.radians(joints[i]["speed_limit"])
        a = spare / full[i, i]
        energy = 0.5 * full[i, i] * speed ** 2
        print(f"\n  Driven stop from {joints[i]['speed_limit']:.0f} deg/s, {name}: {speed / a * 1000:.0f} ms, {math.degrees(speed ** 2 / 2 / a):.0f} deg, "
              f"about {speed ** 2 / 2 / a * 609:.0f} mm at the tool face (inertia {full[i, i]:.2f} kg·m2, {energy:.0f} J)")
    return True


def contact():
    """A hit, by the two-mass and spring model of ISO/TS 15066. Body data: hand 0.6 kg, 75 N/mm,
    140 N; head 4.4 kg, 150 N/mm, 130 N."""
    m, d, joints = loaded_model()
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    print("Hitting with the tool face (2 kg payload), arm stretched level, base turning:\n")
    d.qpos[:] = 0
    mujoco.mj_forward(m, d)
    full, jac = np.zeros((6, 6)), np.zeros((3, 6))
    mujoco.mj_fullM(m, d, full)
    mujoco.mj_jacSite(m, d, jac, None, site)
    robot = 1.0 / (jac[1, 0] ** 2 / full[0, 0])           # the base alone turning: the mass felt at the tool face
    reach = d.site_xpos[site][0]
    top = joints[0]["speed_limit"]
    print(f"  the arm feels like {robot:.1f} kg at the tool face; the drive's limit, {top:.0f} deg/s, is {math.radians(top) * reach:.2f} m/s there, "
          f"the joint's peak (186 deg/s) {math.radians(186) * reach:.2f} m/s")
    for who, mass, k, limit in (("a free hand", 0.6, 75e3, 140), ("a hand held against the bench", 1e9, 75e3, 140), ("a head", 4.4, 150e3, 130)):
        mu = 1 / (1 / robot + 1 / mass)
        f = math.radians(top) * reach * math.sqrt(mu * k)
        print(f"  {who:<30} {f:5.0f} N at {top:.0f} deg/s; the {limit} N limit is met below {limit / math.sqrt(mu * k):.2f} m/s")
    pose(m, d, np.zeros(6))
    hold, peak = abs(joint_wrench(m, d, 1, joints[1])[0]), joints[1]["torque_limit"]
    print("\nSqueezing something against the bench, stretched level, shoulder driving down (gravity helps it):")
    for r in (0.15, 0.30, reach):
        print(f"  {r * 1000:3.0f} mm from the shoulder: {(peak + hold) / r:4.0f} N at the drive's torque limit; "
              f"{hold / r:4.0f} N from the arm's own weight alone, with the motors off and the brake open")
    return True


BUMPER = 20e3           # N/m: a soft piece between tool and flange, or a soft cap on the tool, as stiff as a firm spring (assumed)


IMPACT_SAFETY = 2.0     # EYOU's manual, table 3-14: the output bearing's static rating over its load, "during vibrations and impacts"


def crash_at(m, d, joints, site, q, turning, soft=False, dt=2e-5):
    """The joints turn at `turning` (rad/s, one for each) in pose q when the tool face stops dead against something that does not give. Each motor's
    rotor sits behind its gear's spring and the links in front of it; everything else that gives (bearings, metal, and the
    soft piece) is one spring at the tool. Nothing damps and nothing slips. All of it is in proportion to the speed.
    Returns None if that does not move the tool face; else the tool's speed (m/s), the weight and stiffness felt at the tool as one lump (kg, N/m), the largest
    push on the tool (N) and when (s), each gear's largest torque (N.m), and each output bearing's static load (N)."""
    items = placed(m, d, q, springs(joints))
    tip = d.site_xpos[site].copy()
    give = sum(carry(tip - p) @ c @ carry(tip - p).T for _, _, _, p, c in items)[:3, :3]
    full, jac = np.zeros((6, 6)), np.zeros((3, 6))
    mujoco.mj_fullM(m, d, full)
    mujoco.mj_jacSite(m, d, jac, None, site)
    speed = np.linalg.norm(jac @ turning)
    if speed < 1e-4:
        return None                 # the tool face stands still: for one joint, it lies on that joint's axis
    n = jac @ turning / speed
    lump = 1.0 / (n @ jac @ np.linalg.inv(full) @ jac.T @ n), 1.0 / (n @ give @ n + (1.0 / BUMPER if soft else 0.0))
    rotors = np.array([j["spec"]["rotor_inertia"] for j in joints])
    gears = np.array([j["spec"]["stiffness"] for j in joints])
    along = jac.T @ n                                               # how far the tool moves along n for each joint's turn
    rest = 1.0 / (n @ give @ n - np.sum(along ** 2 / gears) + (1.0 / BUMPER if soft else 0.0))
    mass, spring = np.zeros((12, 12)), np.zeros((12, 12))           # the six rotors, then the six joints' outputs
    mass[:6, :6], mass[6:, 6:] = np.diag(rotors), full - np.diag(rotors)
    spring[:6, :6], spring[6:, 6:] = np.diag(gears), np.diag(gears) + rest * np.outer(along, along)
    spring[:6, 6:] = spring[6:, :6] = -np.diag(gears)
    low = np.linalg.cholesky(mass)
    back = np.linalg.inv(low)
    square, shapes = np.linalg.eigh(back @ spring @ back.T)
    shapes = back.T @ shapes
    rate = np.sqrt(np.maximum(square, 0.0))
    swing = shapes.T @ mass @ np.concatenate([turning, turning])
    t = np.arange(0.0, 0.2, dt)
    rt = np.outer(rate, t)
    x = shapes @ (swing[:, None] * np.where(rt > 1e-9, np.sin(rt) / np.maximum(rate[:, None], 1e-12), t[None, :]))
    push = rest * (along @ x[6:])
    gone = np.argmax((push < 0.0) & (t > 1e-3)) or len(t)           # the tool has left what it hit
    k = int(np.argmax(push[:gone]))
    twist = (gears[:, None] * np.abs(x[:6] - x[6:]))[:, :gone].max(axis=1)
    bearings = []
    for jj, other in enumerate(joints):
        r = d.xmat[jj + 1].reshape(3, 3)
        axis = r @ np.array(other["axis"], float)
        arm = tip - (d.xpos[jj + 1] + r @ (np.array(other["output_face"]) / 1000.0))
        tilt = np.cross(arm, push[k] * n)
        tilt = np.linalg.norm(tilt - (tilt @ axis) * axis)
        thrust = abs(push[k] * n @ axis)
        bearings.append(math.sqrt(max(push[k] ** 2 - thrust ** 2, 0.0)) + 2.0 * tilt / (other["spec"]["bearing_pitch_d"] / 1000.0) + 0.44 * thrust)
    return speed, lump, push[k], t[k], twist, np.array(bearings)


def crash_room(joints, turning, twist, bearings):
    """What is hit hardest: (its limit over its load, what it is, the load and the limit in N.m). Takes the twist and bearings of crash_at().
    A gear's limit is the maker's momentary torque, less what a turning joint's own drive goes on pushing with. A bearing's is its
    static rating with the maker's safety for impacts, here turned into the tilting moment that alone would use it up."""
    used = []
    for jj, other in enumerate(joints):
        spec, drive = other["spec"], other["torque_limit"] if turning[jj] else 0.0
        used.append(((spec["momentary_torque"] - drive) / max(twist[jj], 1e-9), f"{other['name']}'s gear", twist[jj] + drive, spec["momentary_torque"]))
        as_moment = spec["bearing_pitch_d"] / 2000.0
        allowed = spec["bearing_static"] / IMPACT_SAFETY
        used.append((allowed / max(bearings[jj], 1e-9), f"{other['name']}'s bearing", bearings[jj] * as_moment, allowed * as_moment))
    return min(used)


def crash_rows(poses=None):
    """The tool face runs into something that does not give, with one joint turning at its set speed limit, and that joint's
    drive pushing on with its set torque limit until it has noticed. Good for the size of the thing, not for its last digit.
    One row for each pose and joint: speeds in m/s at the tool face, forces in N, `room` from crash_room()."""
    m, d, joints = loaded_model()
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    rows = []
    for title, q in poses or (("stretched level", np.zeros(6)), ("working, tool down", work_pose())):
        for i, j in enumerate(joints):
            turning = np.zeros(6)
            turning[i] = math.radians(j["speed_limit"])
            row = None
            for key in ("hard", "soft"):
                made = crash_at(m, d, joints, site, q, turning, soft=key == "soft")
                if made is None or made[0] < 0.02:
                    break
                speed, (mass, stiff), force, after, twist, bearings = made
                row = row or dict(pose=title, joint=j["name"], limit=j["speed_limit"], speed=speed, mass=mass, stiff=stiff, after=after)
                room, what, load, limit = crash_room(joints, turning, twist, bearings)
                row[key] = dict(force=force, room=room, what=what, load=load, limit=limit)
            if row:
                rows.append(row)
    return rows


SLOW = tomllib.loads((REPO / "arm" / "buses.toml").read_text(encoding="utf-8"))["path"]["untested"]       # m/s at the tool face: the speed rule of docs/safety.md


def crash_together(poses, mixes=250):
    """Several joints turning at once, over all the poses. First the three big joints, all at one speed. Then the tool face held
    to SLOW while the joints turn in any mix that gives it, up to their set limits: a joint may turn fast while the tool hardly moves."""
    m, d, joints = loaded_model()
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    limits = np.radians([j["speed_limit"] for j in joints])
    rng, jac = np.random.default_rng(1), np.zeros((3, 6))

    def hit(title, q, turning):
        made = crash_at(m, d, joints, site, q, turning, dt=1e-4)
        return (*crash_room(joints, turning, *made[4:]), made[0], made[2], title)

    print("\nSeveral joints at once, against something hard:")
    for degrees_s in (20.0, 30.0, joints[0]["speed_limit"]):
        room, what, load, limit, speed, force, title = min(
            hit(title, q, np.radians(degrees_s) * np.array([*signs, 0.0, 0.0, 0.0])) for title, q in poses for signs in itertools.product((-1.0, 1.0), repeat=3))
        print(f"  J1, J2 and J3 all at {degrees_s:.0f}°/s: at worst {speed:.2f} m/s and {force:.0f} N, {what} at {load / limit:.2f} times what it is allowed ({title})")
    made = []
    for title, q in poses:
        pose(m, d, q)
        mujoco.mj_jacSite(m, d, jac, None, site)
        back = np.linalg.pinv(jac)
        for _ in range(mixes):
            way = rng.normal(size=3)
            base = back @ (SLOW * way / np.linalg.norm(way))
            spin = (np.eye(6) - back @ jac) @ (limits * rng.uniform(-1.0, 1.0, 6))         # turning that leaves the tool where it is
            most = np.where(spin > 0, limits - base, limits + base) / np.maximum(np.abs(spin), 1e-12)
            if most.min() > 0.0:
                made.append(hit(title, q, base + most.min() * spin))
    room, what, load, limit, speed, force, title = min(made)
    print(f"  the tool at {SLOW:.2f} m/s, {len(made)} mixes of all six: as a rule {1 / np.median([r[0] for r in made]):.2f} times what is allowed, at worst {1 / room:.2f} ({what}, {title})")


def crash():
    title = None
    for r in crash_rows():
        if r["pose"] != title:
            title = r["pose"]
            print(f"\nPose: {title}. One joint at its speed limit, the tool face stopped dead:")
            print(f"  {'turning':<8}{'tool speed':>11}{'arm feels like':>16}{'arm gives':>11}{'force':>8}{'after':>7}   {'hardest hit':<40}{'safe below':>20}{'with a soft piece':>22}")
        hard, soft = r["hard"], r["soft"]
        print(f"  {r['joint']:<8}{r['speed']:8.2f} m/s{r['mass']:13.1f} kg{r['stiff'] / 1000:8.0f} N/mm{hard['force']:6.0f} N{r['after'] * 1000:4.0f} ms   "
              f"{hard['what'] + ': ' + format(hard['load'], '.0f') + ' of ' + format(hard['limit'], '.0f') + ' N·m':<40}"
              f"{r['limit'] * hard['room']:6.0f}°/s, {r['speed'] * hard['room']:4.2f} m/s{r['limit'] * soft['room']:6.0f}°/s, "
              f"{soft['force'] / BUMPER * 1000 * min(soft['room'], 1.0):3.0f} mm of give")
    print(f"\n  after: how long from the first touch to the hardest push on the tool. The soft piece: {BUMPER / 1000:.0f} N/mm between the tool and what it hits;"
          "\n  its last column is the travel it needs at the safe speed, or at the speed limit if that is lower.")

    import reach
    arm = kinematics.load()
    poses = [("stretched level", np.zeros(6))]
    for z in (10.0, 60.0, 150.0, 250.0):
        for x in (reach.PLATE_X - 125.0, reach.PLATE_X, reach.PLATE_X + 125.0):
            for y in (0.0, 125.0):
                q = next((q for q in arm.ik(reach.down_pose(x, y, z, 0.0)) if arm.working(q)), None)
                if q is not None:
                    poses.append((f"tool down at x {x:.0f}, y {y:.0f}, {z:.0f} mm up", np.array(q)))
    rows = crash_rows(poses)
    print(f"\nThe same over {len(poses)} poses, stretched and tool down all over the plate: the lowest speed at which a limit is met")
    for name in ("J1", "J2", "J3"):
        mine = [r for r in rows if r["joint"] == name]
        for key, label in (("hard", "against something hard"), ("soft", "with the soft piece")):
            r = min(mine, key=lambda r: r[key]["room"])
            slow = min(mine, key=lambda r: r["speed"] * r[key]["room"])
            print(f"  {name} {label:<24}{r['limit'] * r[key]['room']:4.0f}°/s ({r[key]['what']}, {r['pose']}); as tool speed {slow['speed'] * slow[key]['room']:.2f} m/s at the least "
                  f"({slow['pose']}) and {max(x['speed'] * x[key]['room'] for x in mine):.2f} at the most")
    crash_together(poses)
    return True


# Cast polyurethane pressed flat, nominal stress in MPa at each share of its thickness it is squeezed.
# Assumed, typical data sheet values, so every sum is done with them 30 % softer and harder too, until one ring
# has been measured (docs/mechanics.md)
SQUEEZE = [0.0, 0.1, 0.25, 0.5, 0.6]
STRESS = {"95A": [0.0, 7.2, 16.0, 44.8, 76.8], "90A": [0.0, 4.5, 10.0, 28.0, 48.0], "80A": [0.0, 2.1, 4.8, 13.8, 24.0], "70A": [0.0, 1.2, 2.9, 8.5, 15.0]}
SPREAD = (0.7, 1.0, 1.3)
RING_LIMIT = 0.6
LATE, UNEVEN = 0.5, 0.15          # the shoulder's two rings: mm by which one may be met after the other (the strip at assembly, docs/making.md), and how much softer one is
FOLLOWED, FIRST_SWING = 1.0, 0.15   # s that a hit is followed; with the power cut, as then the brake has the rotor
GIVES_BACK = 0.8                    # of its push, that the rubber still has as the arm comes off it. Cast polyurethane loses more (assumed); with next to no loss the arm would bounce harder each time
STOP_PAST = 6.0                     # degrees from the end of the shoulder's travel to its rings (CAD/travel.py finds the angle itself)


def stop_places():
    """Of each hard stop: the lever its force has about the joint, mm, the length of ring that is hit, mm, and how far the face that hits it
    reaches from there towards the joint and away from it, mm."""
    import dims as D
    r = {name: ring[0] / 2 for name, ring in D.STOP_RING.items()}
    j = {j["name"]: j["spec"] for j in sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")[1]}
    lever = lambda at, half, name: math.sqrt(at ** 2 - (half + r[name]) ** 2)
    long = {name: ring[1] for name, ring in D.STOP_RING.items()}
    hit = lambda name, off: min(end[name] - off, long[name])                    # of the ring, what the face covers that begins `off` from the pin's face
    end = {name: long[name] + D.STOP_RING_OFF[name] for name in long}           # how far each ring reaches from its pin's face
    at = {"J1": lever(D.TURN_PIN_AT, D.TURN_LUG[2], "J1"), "J2": lever(D.KEY_PIN_R, D.KEY[2], "J2"), "J3": lever(D.FOLD_AT, D.FOREARM_WIDE / 2, "J3")}
    near, far = (math.sqrt(D.KEY[n] ** 2 - D.KEY[2] ** 2) for n in (0, 1))      # where the corners of a key's two round ends are
    return {"J1": (at["J1"], hit("J1", D.TURN_LUG_CLEAR), at["J1"] - D.TURN_LUG[0], D.TURN_LUG[1] - at["J1"]),
            "J2": (at["J2"], hit("J2", D.KEY_CLEAR), at["J2"] - near, far - at["J2"]),
            "J3": (at["J3"], hit("J3", j["J3"]["ring_to_output"] - D.PHU17_SEAT), 99.0, 99.0)}         # the forearm's long edge


def _ways(joints):
    """Every way into a stop with rings: (joint's index, which end, the poses to try, the drive's torque limit towards it). Stretched level the arm pulls the most,
    but folded it is lighter, and past upright its folded forearm pulls more: so the shoulder is tried with its elbow at many angles."""
    past = joints[1]["limit"][0] - STOP_PAST
    folds = [np.radians([0.0, at, elbow, 0.0, 0.0, 0.0]) for at in (0.0, past) for elbow in np.arange(-150.0, 151.0, 15.0)]
    half = len(folds) // 2
    return [(0, "", [np.zeros(6)], joints[0]["torque_limit"]), (1, "front", folds[:half], joints[1]["torque_limit_down"]), (1, "rear", folds[half:], joints[1]["torque_limit_back"]),
            (2, "", [np.zeros(6)], joints[2]["torque_limit"])]


def _into_rubber(cases, hard, outside, long, k, rotor, seconds):
    """Hits, all at once, each a dict: arm (its inertia), drive, weight, speed (rad/s), wound (the gear's torque as it begins), and the two rings' lever, mm, how far the
    face that hits reaches from there both ways, mm, how much harder than assumed the rubber is, and how many mm later than the first a ring is met. Followed for
    so many seconds, as the arm bounces off and is pushed in again. Returns the worst of each, and when each gear was wound the furthest."""
    import dims as D
    of = lambda what: np.array([c[what] for c in cases], float)
    arm, drive, weight, wound = of("arm"), of("drive"), of("weight"), of("wound")
    lever, inner, outer, share, late = (of("rings")[:, :, n] for n in range(5))
    a, va, vb = np.zeros(len(cases)), of("speed"), of("speed")
    b, thick, dt = wound / k, (outside - D.STOP_PIN) / 2, 2e-5
    worst = {what: np.zeros(len(cases)) for what in ("gear", "squeeze", "force", "apart", "back")}
    when = np.zeros(len(cases))
    for step in range(int(seconds / dt)):
        x = np.maximum(a[:, None] * lever - late, 0.0)
        flat = outside / 2 - x / 2                          # the ring flattens on both sides
        wide = (D.STOP_PIN + 2 * np.sqrt(np.maximum((outside / 2) ** 2 - flat ** 2, 4.0))) / 2
        push = np.where(x > 0, share * np.interp(x / thick, SQUEEZE, STRESS[hard]) * (np.minimum(wide / 2, inner) + np.minimum(wide / 2, outer)) * long, 0.0)
        push = np.where((va < 0)[:, None], GIVES_BACK * push, push)
        wound = k * (b - a)
        acc = (wound + weight - (push * lever).sum(1) / 1000) / arm
        va, vb = va + acc * dt, vb + (drive - wound) / rotor * dt
        a, b = a + va * dt, b + vb * dt
        when = np.where(np.abs(wound) > worst["gear"], step * dt, when)
        for what, now in (("gear", np.abs(wound)), ("squeeze", (x / thick * (share > 0)).max(1)), ("force", push.max(1)), ("apart", np.abs(push[:, 0] - push[:, 1])), ("back", -acc)):
            np.maximum(worst[what], now, out=worst[what])
    return [{what: float(v[n]) for what, v in worst.items()} for n in range(len(cases))], when


def _further_out(m, d, joints, i, q, back):
    """What stopping the arm that fast does to the joints beyond joint i: (the largest share of a limit, whose)."""
    used = [(0.0, "")]
    for sign in (1, -1):
        qdd = np.zeros(6)
        qdd[i] = sign * back
        pose(m, d, q, 0.0, qdd)
        for k in range(i + 1, 6):
            t, b, _ = joint_wrench(m, d, k, joints[k])
            used += [(abs(t) / joints[k]["spec"]["momentary_torque"], f"{joints[k]['name']}'s gear"), (b / joints[k]["spec"]["bending_moment"], f"{joints[k]['name']}'s bearing")]
    return max(used)


def stop_hits(ends=False):
    """Each big joint running into its stop at the speed its drive is limited to, 2 kg in hand, gravity helping, with the motor pushing on at its torque
    limit and a gear that loses only 10 %: a wrong zero or a runaway. Two masses with the gear's spring between them: the arm meets the ring; the motor's
    rotor runs on and winds the gear up. Begun with the gear at rest, and with the motor holding the weight back until the first touch; then the full torque at
    once. The arm's own flex and all friction are left out. The worst of each figure over that, over SPREAD, and at the shoulder over which of its two rings is met LATE and is the softer one.
    "each" has every case by itself. "power cut": the same for an arm that falls until its brake holds and meets the ring at that moment, motor off.
    Of each joint, or with `ends` of each way in."""
    import dims as D
    m, d, joints = loaded_model()
    places, out = stop_places(), {}
    for i, end, poses, limit in _ways(joints):
        name, spec, rotor, drive = joints[i]["name"], joints[i]["spec"], m.dof_armature[i], sizing.STRONG_GEAR * limit
        lever, long, inner, outer = places[name]
        outside, _, hard = D.STOP_RING[name]
        cases, of, cuts, falling = [], [], [], []
        for q in poses:
            pose(m, d, q)
            if not clear(m, d):
                continue                        # the arm cannot be there
            unit = np.zeros(m.nv)
            mujoco.mj_mulM(m, d, unit, np.eye(m.nv)[i])
            pull = joint_wrench(m, d, i, joints[i])[0]
            weight = {"front": -pull, "rear": pull}.get(end, abs(pull))
            speed, body = math.radians(joints[i]["speed_limit"]), m.jnt_bodyid[i]
            fallen = speed + max(weight, 0.0) / unit[i] * BRAKE_DELAY
            kilos, far = m.body_subtreemass[body], float(np.linalg.norm(np.delete(d.subtree_com[body] - d.xanchor[i], np.abs(joints[i]["axis"]).argmax())))
            for share in SPREAD:
                for s in (1, -1) if name == "J2" else (0,):
                    rings = [(lever, inner, outer, share * (1 + s * UNEVEN / 2), 0.0), (lever, inner, outer, share * (1 - s * UNEVEN / 2) if s else 0.0, LATE)]
                    one = dict(arm=unit[i] - rotor, drive=drive, weight=weight, speed=speed, rings=rings)
                    cases += [one | {"wound": 0.0}, one | {"wound": -weight}]
                    cuts.append(one | {"wound": 0.0, "drive": 0.0, "speed": fallen})
                    of += [(q, kilos, far)] * 2
                    falling.append((q, kilos, far))
        follow = lambda some, seconds: _into_rubber(some, hard, outside, long, spec["stiffness"], rotor, seconds)
        rows, when = follow(cases, FOLLOWED)
        if when.max() > FOLLOWED / 2:
            raise RuntimeError(f"{name}'s hit is not over after {FOLLOWED} s: its gear is wound the furthest after {when.max():.2f} s")
        falls, _ = follow(cuts, FIRST_SWING)
        for hit, (q, kilos, far) in zip(rows + falls, of + falling):
            # what the ring or the pair leaves over goes through the joint's own bearing. The base's lug stands opposite the arm, so stopping the arm's weight
            # pulls the same way, and at the shoulder both are added; at the elbow the weight takes some off, which is left out
            hit["bearing"] = hit["apart"] + (hit["back"] * kilos * far if name != "J3" else 0.0) + (9.81 * kilos if name == "J2" else 0.0)
            hit["further out"] = _further_out(m, d, joints, i, q, hit["back"])
        worst = lambda some: {what: max(r[what] for r in some) for what in some[0]} | {"each": some}
        out[name, end] = worst(rows)
        out[name, end]["power cut"] = worst([hit | {"speed": math.degrees(c["speed"])} for c, hit in zip(cuts, falls)])
    if ends:
        return out
    together = {}
    for (name, _), hit in out.items():
        if name in together:
            each = together[name]["each"] + hit["each"]
            together[name] = {what: max(v, hit[what]) for what, v in together[name].items() if what not in ("each", "power cut")} | {"each": each}
        else:
            together[name] = hit
    return together


def metal_hit(i, lever):
    """A joint that has no stop ring running into metal at the speed its drive is limited to, the motor pushing on at its torque
    limit and a gear that loses only 10 %. Nothing soft is there: what hits is taken to stop at once, and the rotor runs on and winds the gear up, without damping.
    `lever`: how far from the joint's axis the metal meets, mm. Returns the gear's torque, N·m, and the force that torque puts on
    the meeting place and so on the joint's own bearing, N. What the moving part's own weight adds as it stops depends on how stiff
    the meeting is, and is not in it."""
    m, _, joints = loaded_model()
    spec, rotor, drive = joints[i]["spec"], m.dof_armature[i], sizing.STRONG_GEAR * joints[i]["torque_limit"]
    gear = drive + math.sqrt(drive ** 2 + spec["stiffness"] * rotor * math.radians(joints[i]["speed_limit"]) ** 2)
    return gear, gear / (lever / 1000)


def stops():
    """Do the hard stops of the base, shoulder and elbow take a runaway, for the ring, the gear, the joint's own bearing
    and the joints further out? The angles at which they are met: CAD/travel.py; the metal and screws: CAD/loads.py.
    J5 has no ring and meets metal: CAD/travel.py finds where, and reckons that hit with metal_hit()."""
    m, d, joints = loaded_model()
    ok = True
    of = {j["name"]: i for i, j in enumerate(joints)}
    push = {(joints[i]["name"], end): sizing.STRONG_GEAR * limit for i, end, _, limit in _ways(joints)}
    for (name, end), hit in stop_hits(ends=True).items():
        i = of[name]
        spec = joints[i]["spec"]
        limit = spec["momentary_torque"]
        share, where = max((hit["gear"] / limit, f"{name}'s own gear"), (hit["bearing"] / spec["radial_load"], f"{name}'s own bearing, sideways"), hit["further out"])
        good = share <= 1.0 and hit["squeeze"] <= RING_LIMIT
        ok &= good
        print(f"  {'pass' if good else 'FAIL'}  {name} into its {f"{end} stops" if end else "stop"} at {joints[i]['speed_limit']:.0f}°/s, motor pushing with {push[name, end]:.0f} N·m: "
              f"ring squeezed {100 * hit['squeeze']:.0f} % (at most {100 * RING_LIMIT:.0f}), {hit['force']:.0f} N, its gear at {hit['gear']:.0f} of "
              f"{limit:.0f} N·m; hardest pressed: {where}, {100 * share:.0f} % of its limit")
        cut = hit["power cut"]
        print(f"        not judged: the power cut {BRAKE_DELAY:g} s before that, and no friction at all: {cut['speed']:.0f}°/s, ring {100 * cut['squeeze']:.0f} %, gear {100 * cut['gear'] / limit:.0f} %, "
              f"bearing {100 * cut['bearing'] / spec['radial_load']:.0f} % (how fast it really falls: docs/todo.md, \"On the bench\")")
    print("  Each figure is the worst with the rings' rubber 30 % softer, as assumed, or 30 % harder")
    print(f"  The shoulder's two rings are taken to be met {LATE:g} mm apart, the one {100 * UNEVEN:.0f} % softer than the other")
    return ok


JOBS = {"loads": loads, "stiffness": stiffness, "power": power, "contact": contact, "crash": crash, "stops": stops}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ok = True
    for job in sys.argv[1:] or list(JOBS):
        print(f"\n=== {job} ===")
        ok = JOBS[job]() and ok
    sys.exit(0 if ok else 1)
