"""What the brakes do to the gears as they catch the falling arm.

Run:  python docs/developments_plans/ADR-018-v3/spring/bite.py          some seconds; changes nothing

The 48 V die, the arm stretched out level with 2 kg. Each joint alone, as two masses with the gear's spring between them: the motor's rotor with the brake on one side, the arm on the other. By sum, nothing measured.
The brake is a friction: however fast the joint turns, it pulls no harder than it holds. How quickly it comes to that nobody says: at once is the worst, and 20 ms are tried beside it.
Brakes as in Harmonic Drive's joints of the same sizes, see fall.py; what the gears take, their stiffness and the rotors are EYOU's (arm/joints.toml).
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "ADR-006-shoulder_motor/under-load")]
import fall  # noqa: E402
import poses  # noqa: E402

DAMPS, STEP = 0.03, 1e-5                # share of critical, assumed; s


def catch(pulls, arm, spec, rubs, brake, rise=0.0):
    """N·m most in the gear once the brake bites. pulls: N·m of weight; arm: kg·m2; rise: s until the brake holds in full."""
    k, rotor = spec["stiffness"], spec["rotor_inertia"]
    c = 2 * DAMPS * math.sqrt(k * arm * rotor / (arm + rotor))
    a, b, va, vb = pulls / k, 0.0, 0.0, 0.0
    most = t = 0.0
    while t < fall.LATE + 0.6:
        gear = k * (a - b) + c * (va - vb)
        holds = rubs + (brake * min(1.0, (t - fall.LATE) / rise if rise else 1.0) if t >= fall.LATE else 0.0)
        va += (pulls * math.cos(a) - gear) / arm * STEP
        new = vb + (gear - math.copysign(holds, vb) if vb else gear - max(-holds, min(holds, gear))) / rotor * STEP
        vb = 0.0 if vb * new < 0 else new
        a, b, t = a + va * STEP, b + vb * STEP, t + STEP
        most = max(most, abs(gear)) if t >= fall.LATE else most
    return most


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    m, d, joints = poses.build(2.0, ("gripper",), poses.grip_out())
    level = np.zeros(6)
    print("Most in the gear as its brake catches the arm, N·m: at once / within 20 ms\n")
    print(f"{'':<14}{'weight':>8}{'brake':>8}{'in the gear':>16}{'EYOU: at each start':>22}{'in a rare shock':>18}")
    for i, name, brakes in ((1, "shoulder", (61.0, 90.0, 120.0)), (2, "elbow", (45.0,)), (4, "J5", (36.0,))):
        poses.dynamics.pose(m, d, level)
        pulls = abs(poses.dynamics.joint_wrench(m, d, i, joints[i])[0])
        arm, spec = poses.inertia(m, d, level, i), joints[i]["spec"]
        for brake in brakes:
            at_once, soft = (catch(pulls, arm, spec, fall.RUBS[i], brake, rise) for rise in (0.0, 0.02))
            print(f"{name:<14}{pulls:>8.0f}{brake:>8.0f}{at_once:>10.0f} / {soft:<4.0f}{spec['peak_torque']:>18.0f}{spec['momentary_torque']:>18.0f}")
