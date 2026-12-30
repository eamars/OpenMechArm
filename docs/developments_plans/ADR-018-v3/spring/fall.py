"""How far the tool falls when the 48 V die without a warning: until the brakes bite, and until they have caught the arm. And what the spring would change of that.

Run:  python docs/developments_plans/ADR-018-v3/spring/fall.py          a quarter of a minute; changes nothing

All six joints let go at once. After 0.15 s, EYOU's figure, each brake bites. It is a friction: it slips as long as more pulls on it than it holds. By simulation, nothing measured.
- The shoulder's brake holds 61 or 90 N·m, as in Harmonic Drive's SHA20A and CanisDrive-20A, joints of the same size and ratio. EYOU gives no figure. The elbow's 45, as CanisDrive-17A; the wrist's 20,
  where CanisDrive-14A has 36.
- The gears rub with 10 N·m at base and shoulder, 6 at the elbow and 2 in the wrist: assumed.
- Contacts and hard stops are left out. The front stop's rubber would hold the shoulder by 9 degrees below level.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(HERE), str(REPO / "docs/developments_plans/ADR-006-shoulder_motor/under-load")]
import poses  # noqa: E402
import spring  # noqa: E402

LATE, FRONT_STOP = 0.15, 9.0                                    # s; degrees
RUBS = np.array([10.0, 10.0, 6.0, 2.0, 2.0, 2.0])               # N·m
HOLDS = np.array([0.0, 0.0, 45.0, 20.0, 20.0, 20.0])
SHOULDER = (61.0, 90.0)


def fall(arm, stands, going, brake, balanced=False):
    """mm the tool face is away as the brakes bite, and once all stands (None: at the front stop); its top speed, m/s. going: degrees a second that the shoulder goes down."""
    m, d, joints = arm
    m.dof_armature[:] = [j["spec"]["rotor_inertia"] for j in joints]
    m.opt.timestep, m.opt.integrator = 0.0005, mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT | mujoco.mjtDisableBit.mjDSBL_LIMIT
    m.dof_solref[:], m.dof_solimp[:] = (0.002, 1.0), (0.9999, 0.9999, 0.001, 0.5, 2.0)       # as they come, a friction that holds creeps by 13 mm a second at the tool
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    mujoco.mj_resetData(m, d)
    d.qpos[:6], d.qvel[1] = np.radians(stands), np.radians(going)
    m.dof_frictionloss[:] = RUBS
    mujoco.mj_forward(m, d)
    start = was = d.site_xpos[site].copy()
    bite, top = None, 0.0
    while d.time < 4.0:
        if bite is None and d.time >= LATE - 1e-9:
            bite = np.linalg.norm(was - start) * 1000
            m.dof_frictionloss[:] = RUBS + HOLDS + np.array([brake, brake, 0, 0, 0, 0])
        d.qfrc_applied[1] = -spring.lifts(-np.degrees(d.qpos[1])) if balanced else 0.0
        mujoco.mj_step(m, d)
        now = d.site_xpos[site].copy()
        top, was = max(top, np.linalg.norm(now - was) / m.opt.timestep), now
        if np.degrees(d.qpos[1]) > FRONT_STOP:
            return bite, None, top
        if bite is not None and np.abs(d.qvel[:6]).max() < np.radians(0.3):
            break
    return bite, np.linalg.norm(was - start) * 1000, top


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loaded, empty = poses.build(2.0, ("gripper",), poses.grip_out()), poses.build(0.0, ("gripper",))
    out = lambda up: np.array([0.0, -up, 0, 0, 0, 0])
    bent = np.array([0, -60.0, 95.0, 0, 55.0, 0])
    mm = lambda x: "front stop" if x is None else f"{x:.0f}"
    print(f"mm at the tool; the shoulder's brake holds {SHOULDER[0]:.0f} / {SHOULDER[1]:.0f} N·m\n")
    print(f"{'':<56}{'as they bite':>14}{'till it stands':>20}{'top, m/s':>10}{'with the spring':>18}")
    for name, arm, stands, going in (("2 kg, stretched, 10° above level, standing", loaded, out(10.0), 0), ("2 kg, stretched, 20° above level, standing", loaded, out(20.0), 0),
                                     ("the same, the shoulder going down at 25°/s", loaded, out(20.0), 25), ("the same at 50°/s, its limit", loaded, out(20.0), 50),
                                     ("empty gripper, stretched, 20° above level, standing", empty, out(20.0), 0),
                                     ("2 kg, bent as at work, standing", loaded, bent, 0), ("the same, going down at 50°/s", loaded, bent, 50)):
        weak, strong, eased = fall(arm, stands, going, SHOULDER[0]), fall(arm, stands, going, SHOULDER[1]), fall(arm, stands, going, SHOULDER[0], True)
        print(f"{name:<56}{weak[0]:>14.0f}{mm(weak[1]) + ' / ' + mm(strong[1]):>20}{weak[2]:>10.1f}{mm(eased[1]):>18}")
