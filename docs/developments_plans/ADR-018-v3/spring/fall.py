"""What the arm does when the 48 V die without a warning. One failure: the power alone, and all six brakes shut by themselves. Two failures: one of the brakes holds nothing, or too little.
How far the tool falls, what the joints get if it meets something hard on its way, what a hand gets, and what the spring would change of the fall.

Run:  python docs/developments_plans/ADR-018-v3/spring/fall.py          a quarter of a minute; changes nothing

All six joints let go at once. After 0.15 s, EYOU's figure, each brake bites. It is a friction: it slips as long as more pulls on it than it holds. By simulation, nothing measured.
- The shoulder's brake holds 61 or 90 N·m, as in Harmonic Drive's SHA20A and CanisDrive-20A, joints of the same size and ratio. EYOU gives no figure. The elbow's 45, as CanisDrive-17A; the wrist's 20,
  where CanisDrive-14A has 36.
- The gears rub with 10 N·m at base and shoulder, 6 at the elbow and 2 in the wrist: assumed.
- Contacts are left out: what comes to the front stop, to the elbow's stop or to the bench ends there. The front stop is met 9 degrees below level.
- What is met is met at the worst moment of the way, by the project's own sum (crash_at() in sim/dynamics.py). A gear is held against what EYOU allows in a rare shock. A hand lies on something and gives
  75 N/mm (ISO/TS 15066, which allows it 140 N).
"""
import sys
from pathlib import Path
from typing import NamedTuple

import mujoco
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(HERE), str(REPO / "docs/developments_plans/ADR-006-shoulder_motor/under-load")]
import poses  # noqa: E402
import spring  # noqa: E402
from tool_change import REST_DEG  # noqa: E402

dynamics = poses.dynamics
dynamics.BUMPER = 75e3                                          # N/m: the soft piece of its sum is the hand here
LATE, FRONT_STOP, FOLDED, BENCH = 0.15, 9.0, 155.0, 0.06        # s; degrees, J2's and J3's stops; m, the tool face's middle as its rim touches the bench
RUBS = np.array([10.0, 10.0, 6.0, 2.0, 2.0, 2.0])               # N·m
HOLDS = np.array([61.0, 61.0, 45.0, 20.0, 20.0, 20.0])
STRONG = 90.0


class Way(NamedTuple):
    bite: float      # mm the tool face is away as the brakes bite
    far: float       # mm at the end
    ends: str        # where: "stands", or what it comes to
    top: float       # m/s
    steps: list      # every 10 ms, and the last: (the joints' angles, their speeds), rad


def fall(arm, stands, going=0.0, brakes=(), balanced=False, shut=False):
    """going: degrees a second that the shoulder goes down. brakes: {joint's index: N·m} for those that differ from HOLDS. shut: they are shut from the start, as with the arm switched off."""
    m, d, joints = arm
    m.dof_armature[:] = [j["spec"]["rotor_inertia"] for j in joints]
    m.opt.timestep, m.opt.integrator = 0.0005, mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT | mujoco.mjtDisableBit.mjDSBL_LIMIT
    m.dof_solref[:], m.dof_solimp[:] = (0.002, 1.0), (0.9999, 0.9999, 0.001, 0.5, 2.0)       # as they come, a friction that holds creeps by 13 mm a second at the tool
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    mujoco.mj_resetData(m, d)
    d.qpos[:6], d.qvel[1] = np.radians(stands), np.radians(going)
    holds = RUBS + HOLDS
    for i, brake in dict(brakes).items():
        holds[i] = RUBS[i] + brake
    m.dof_frictionloss[:] = holds if shut else RUBS
    mujoco.mj_forward(m, d)
    start = was = d.site_xpos[site].copy()
    bite, top, ends, steps = None, 0.0, "stands", []
    for n in range(8000):
        if n % 20 == 0:
            steps.append((d.qpos[:6].copy(), d.qvel[:6].copy()))
        if bite is None and d.time >= LATE - 1e-9:
            bite = np.linalg.norm(was - start) * 1000
            m.dof_frictionloss[:] = holds
        d.qfrc_applied[1] = -spring.lifts(-np.degrees(d.qpos[1])) if balanced else 0.0
        mujoco.mj_step(m, d)
        now = d.site_xpos[site].copy()
        top, was = max(top, np.linalg.norm(now - was) / m.opt.timestep), now
        if np.degrees(d.qpos[1]) > FRONT_STOP or np.degrees(abs(d.qpos[2])) > FOLDED or now[2] < BENCH:
            ends = "front stop" if np.degrees(d.qpos[1]) > FRONT_STOP else "bench" if now[2] < BENCH else "elbow's stop"
            break
        if bite is not None and np.abs(d.qvel[:6]).max() < np.radians(0.3):
            break
    steps.append((d.qpos[:6].copy(), d.qvel[:6].copy()))
    return Way(bite or 0.0, np.linalg.norm(was - start) * 1000, ends, top, steps)


def meets(arm, way, soft=False):
    """At the worst moment of the way: (what the hardest hit gear gets, as a share of what it takes in a rare shock; N on what is met)."""
    m, d, joints = arm
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    takes = np.array([j["spec"]["momentary_torque"] for j in joints])
    hits = [hit for q, turning in way.steps if (hit := dynamics.crash_at(m, d, joints, site, q, turning, soft=soft, dt=1e-4))]
    return max(((hit[4] / takes).max(), hit[2]) for hit in hits) if not soft else (0.0, max(hit[2] for hit in hits))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loaded, empty, hot = poses.build(2.0, ("gripper",), poses.grip_out()), poses.build(0.0, ("gripper",)), poses.build(0.0, ("hotend",))
    out = lambda up: np.array([0.0, -up, 0, 0, 0, 0])
    work, bent = np.degrees(dynamics.work_pose()), np.array([0, -60.0, 95.0, 0, 55.0, 0])
    says = lambda way: f"{way.far:.0f}" if way.ends == "stands" else way.ends
    print("One failure, the power: how far the tool falls, mm; the shoulder's brake holds 61 / 90 N·m\n")
    print(f"{'':<54}{'as they bite':>14}{'till it stands':>20}{'top, m/s':>10}{'with the spring':>18}{'N on a hand':>13}")
    for name, arm, stands, going in (("2 kg, stretched, 10° above level, standing", loaded, out(10.0), 0), ("2 kg, stretched, 20° above level, standing", loaded, out(20.0), 0),
                                     ("the same, the shoulder going down at 25°/s", loaded, out(20.0), 25), ("the same at 50°/s, its limit", loaded, out(20.0), 50),
                                     ("empty gripper, stretched, 20° above level, standing", empty, out(20.0), 0), ("2 kg, at work, the tool down, standing", loaded, work, 0),
                                     ("2 kg, folded closer, standing", loaded, bent, 0), ("the same, going down at 50°/s", loaded, bent, 50)):
        weak, strong, eased = fall(arm, stands, going), fall(arm, stands, going, {1: STRONG}), fall(arm, stands, going, balanced=True)
        print(f"{name:<54}{weak.bite:>14.0f}{says(weak) + ' / ' + says(strong):>20}{weak.top:>10.1f}{says(eased):>18}{meets(arm, weak, soft=True)[1]:>13.0f}")

    print("\nOne failure against two: the power, and a brake that holds nothing\n")
    print(f"{'':<34}{'brakes':<14}{'falls, mm':>10}{'and ends':>15}{'top, m/s':>10}{'gear, % of a rare shock':>25}{'N on a hand':>13}")
    for name, arm, stands in (("2 kg, stretched, 20° above level", loaded, out(20.0)), ("2 kg, at work, the tool down", loaded, work),
                              ("hot tool, stretched", hot, out(20.0)), ("hot tool, at work", hot, work)):
        for dead, which in ((None, "all work"), (1, "J2's dead"), (2, "J3's dead"), (4, "J5's dead")):
            way = fall(arm, stands, brakes={} if dead is None else {dead: 0.0})
            print(f"{name if dead is None else '':<34}{which:<14}{way.far:>10.0f}{way.ends:>15}{way.top:>10.1f}{100 * meets(arm, way)[0]:>25.0f}{meets(arm, way, soft=True)[1]:>13.0f}")

    print("\nWhere the tool ends if the shoulder's brake holds only so many N·m\n")
    some = (50, 48, 30, 16, 7, 0)
    print(f"{'':<54}" + "".join(f"{b:>13}" for b in some))
    for name, arm, stands, shut in (("the power dies, 2 kg, stretched, 20° above level", loaded, out(20.0), False), ("switched off at the rest pose, 2 kg", loaded, REST_DEG, True),
                                    ("switched off at the rest pose, empty gripper", empty, REST_DEG, True)):
        print(f"{name:<54}" + "".join(f"{says(fall(arm, stands, brakes={1: float(b)}, shut=shut)):>13}" for b in some))
