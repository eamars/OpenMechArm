"""One hit, and what all six joints get of it: the arm runs or falls into the shoulder's front rings, or the elbow into its own.

Run:  python docs/developments_plans/ADR-018-v3/spring/hit.py                   a good minute on ten cores; changes nothing
      python docs/developments_plans/ADR-018-v3/spring/hit.py 36 7.5 95A         with other rings at the shoulder, met at the same angle: outside, mm, length, mm, hardness. Only what they change

The owner asked on 2027-01-01, at a picture of the shoulder's hit: "have you considered J3? Like will the impact going to cause stress to the secondary motors?" sim/dynamics.py takes the joints
beyond the one that hits as rigid. Here the whole arm is followed: each link, each gear as a spring with its motor's rotor behind it, and on the rotor the brake or the drive. Both slip when more
pulls on them than they hold, and so a hit at one joint is softened at the next. By simulation, nothing measured.
- The rings are those of sim/dynamics.py, here 30 % harder than assumed, which is the worst for the gears (tried with 30 % softer and as assumed too). Past 60 % of squeeze the rubber is taken as nearly solid: a guess.
- What brakes hold and gears rub is fall.py's: brakes as in Harmonic Drive's joints of the same sizes. 2 kg in hand, the tool from straight to turned sideways.
- "Runs into it": the joint's zero is wrong and its motor pushes on with its limit, while the other drives hold their places with theirs. "The power dies": all brakes bite 0.15 s later.
- A gear is held against what EYOU allows in a rare shock, a bearing against half its static rating, EYOU's rule for impacts.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import fall  # noqa: E402  (finds the simulator and the CAD too)

Y, STEP = fall.dynamics, 2e-5
WRISTS = ((0, 0), (90, 0), (90, 90))                            # J4 and J5, degrees


def follow(case, arm=None):
    """One case: joint (1 or 2) that meets its stop on its side `way`, or None; q and v, degrees; rubs and brakes, N·m, or drives = what each motor may push with;
    ground = what a site of the arm lands on, if anything: (the site, N/m, m over the bench). arm: another than the one with 2 kg on its bare flange. Returns what each gear and bearing got at the
    most, as shares, or None if the stop was not met."""
    import dims as D
    m, d, joints = arm or Y.loaded_model()
    step, after = case.get("step", STEP), case.get("after", 0.45)
    mujoco.mj_resetData(m, d)
    D.STOP_RING = {**D.STOP_RING, **case.get("rings", {})}                  # only now: the model is made with the rings that are drawn
    spec = [j["spec"] for j in joints]
    k, rotor, rare = (np.array([s[of] for s in spec], float) for of in ("stiffness", "rotor_inertia", "momentary_torque"))
    m.dof_armature[:] = m.dof_damping[:] = m.dof_frictionloss[:] = 0
    m.opt.timestep, m.opt.integrator = step, mujoco.mjtIntegrator.mjINT_EULER
    m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT | mujoco.mjtDisableBit.mjDSBL_LIMIT | mujoco.mjtDisableBit.mjDSBL_ACTUATION
    stop, way, air = case["stop"], case.get("way", 1), case["stop"] is None
    i = 1 if air else stop
    meets, (lever, long, inner, outer) = math.radians(fall.FRONT_STOP if i == 1 else fall.FOLDED), Y.stop_places()[joints[i]["name"]]
    outside, _, hard = D.STOP_RING[joints[i]["name"]]
    thick, squeeze, stress = (outside - D.STOP_PIN) / 2, [*Y.SQUEEZE, 0.8], [*Y.STRESS[hard], 2.2 * Y.STRESS[hard][-1]]
    rubber = case.get("rubber", 1.3)
    rings = [(rubber * (1 + Y.UNEVEN / 2), 0.0), (rubber * (1 - Y.UNEVEN / 2), Y.LATE)] if i == 1 else [(rubber, 0.0)]
    d.qpos[:6], d.qvel[:6] = np.radians(case["q"]), np.radians(case.get("v", np.zeros(6)))
    mujoco.mj_forward(m, d)
    full = np.zeros((6, 6))
    mujoco.mj_fullM(m, d, full)
    light = np.diag(full) * rotor / (np.diag(full) + rotor)
    damps, turned, turns = 2 * 0.03 * np.sqrt(k * light), d.qpos[:6].copy(), d.qvel[:6].copy()              # 3 % of critical, as in bite.py
    gears, bearings, met, ground, moves = np.zeros(6), np.zeros(6), None, case.get("ground"), np.zeros((3, m.nv))
    for n in range(int(case.get("long", 1.0) / step)):
        t, q, v = n * step, d.qpos[:6], d.qvel[:6]
        gear, deep, back = k * (turned - q) + damps * (turns - v), 0.0 if air else way * q[i] - meets, 0.0
        if deep > 0:
            met = t if met is None else met
            for share, late in rings:
                x = max(deep * lever - late, 0.0)
                wide = (D.STOP_PIN + 2 * math.sqrt(max((outside / 2) ** 2 - (outside / 2 - x / 2) ** 2, 4.0))) / 2
                back += (Y.GIVES_BACK if way * v[i] < 0 else 1.0) * share * np.interp(x / thick, squeeze, stress) * (min(wide / 2, inner) + min(wide / 2, outer)) * long * lever / 1000 * (x > 0)
        d.qfrc_applied[:6] = gear
        d.qfrc_applied[i] -= way * back
        if ground and (sunk := ground[2] - d.site_xpos[ground[0]][2]) > 0:
            met = t if met is None else met
            mujoco.mj_jacSite(m, d, moves, None, ground[0])
            d.qfrc_applied[:6] += moves[2, :6] * ground[1] * sunk
        if air or met is not None:
            np.maximum(gears, np.abs(gear) / rare, out=gears)
            if n % 15 == 0:
                mujoco.mj_forward(m, d)
                mujoco.mj_rnePostConstraint(m, d)
                for b in range(6):
                    _, tilt, force = Y.joint_wrench(m, d, b, joints[b])
                    along = abs(force @ d.xmat[b + 1].reshape(3, 3) @ np.array(joints[b]["axis"], float))
                    load = math.sqrt(max(force @ force - along ** 2, 0.0)) + 2000 * tilt / spec[b]["bearing_pitch_d"] + 0.44 * along
                    bearings[b] = max(bearings[b], load * Y.IMPACT_SAFETY / spec[b]["bearing_static"])
        mujoco.mj_step(m, d)
        if "drives" in case:
            push = np.clip(4e5 * (np.radians(case["q"]) - turned) - 2e3 * turns, -case["drives"], case["drives"])
            push[i] = way * case["drives"][i]
            turns = turns + (push - gear) / rotor * step
        else:
            holds = case["rubs"] + (case["brakes"] if t >= fall.LATE else 0.0)
            new = turns - (gear + np.where(turns != 0, np.sign(turns) * holds, -np.clip(gear, -holds, holds))) / rotor * step
            turns = np.where(turns * new < 0, 0.0, new)
        turned = turned + turns * step
        if met is not None and t - met > after:
            break
    return None if met is None and not air else (gears, bearings)


def cases():
    """(what it is called, the case), many for each name: the worst of them counts."""
    m, d, joints = Y.loaded_model()
    strong = [Y.sizing.STRONG_GEAR * j["torque_limit"] for j in joints]

    def free(q):
        Y.pose(m, d, np.radians(q))
        return Y.clear(m, d)
    down, fold, none, rubs = joints[1]["speed_limit"], joints[2]["speed_limit"], np.zeros(6), fall.RUBS
    going = [0, down, 0, 0, 0, 0]
    for elbow in (0, 30, 60, 90, -60):
        for wrist in WRISTS:
            at = lambda shoulder: [0, shoulder, elbow, *wrist, 0]
            if not free(at(0)):
                continue
            yield "the shoulder runs into its front stop", dict(stop=1, q=at(fall.FRONT_STOP), v=going, drives=np.array([strong[0], Y.sizing.STRONG_GEAR * joints[1]["torque_limit_down"], *strong[2:]]))
            for shoulder in (-14, -10, -7, -4, 0, 4):
                yield "the power dies near it, nothing rubs", dict(stop=1, q=at(shoulder), v=going, rubs=none, brakes=fall.HOLDS)
                yield "the power dies near it, gears rub as assumed", dict(stop=1, q=at(shoulder), v=going, rubs=rubs, brakes=fall.HOLDS)
            for brake in (fall.HOLDS[1], fall.STRONG):
                yield "the power dies in mid air, going down", dict(stop=None, q=at(-50), v=going, rubs=rubs, brakes=np.array([61, brake, *fall.HOLDS[2:]]), long=0.5)
    for elbow, called in ((0, "stretched out"), (60, "elbow bent by 60°")):
        for up in (20, 30, 45, 70):
            yield f"power AND the shoulder's brake, {up}° above level, {called}", dict(stop=1, q=[0, -up, elbow, 0, 0, 0], rubs=rubs, brakes=np.array([61, 0, *fall.HOLDS[2:]]), long=2.5)
    for way in (1, -1):
        for shoulder in (-110, -90, -60, -30, 0):
            at = lambda elbow: [0, shoulder, way * elbow, 0, 0, 0]
            if free(at(149)):
                yield "the elbow runs into its own stop", dict(stop=2, way=way, q=at(fall.FOLDED), v=[0, 0, way * fold, 0, 0, 0], drives=np.array(strong))
                for elbow in (140, 144, 148, 152):
                    yield "the power dies near that, nothing rubs", dict(stop=2, way=way, q=at(elbow), v=[0, 0, way * fold, 0, 0, 0], rubs=none, brakes=fall.HOLDS)
                    yield "the power dies near that, gears rub as assumed", dict(stop=2, way=way, q=at(elbow), v=[0, 0, way * fold, 0, 0, 0], rubs=rubs, brakes=fall.HOLDS)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    names, each = zip(*cases())
    if len(sys.argv) == 4:
        rings = {"J2": (float(sys.argv[1]), float(sys.argv[2]), sys.argv[3])}
        names, each = zip(*((name, {**case, "rings": rings}) for name, case in zip(names, each) if case["stop"] == 1))
    worst = {}
    with ProcessPoolExecutor(10) as pool:
        for name, got in zip(names, pool.map(follow, each, chunksize=2)):
            if got is not None:
                worst[name] = tuple(np.maximum(a, b) for a, b in zip(worst.get(name, got), got))
    print(f"{len(each)} cases. In per cent of what each may take in a rare shock:\n\n{'':<66}gears J1 to J6{'':<22}bearings J1 to J6")
    for name, both in worst.items():
        print(f"{name:<64}" + "     ".join(" ".join(f"{100 * x:5.0f}" for x in some) for some in both))
