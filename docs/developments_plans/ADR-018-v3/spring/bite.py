"""What the brakes do as they catch the falling arm: the shock that goes through each gear, and how hard the tool meets a hand with them and without.

Run:  python docs/developments_plans/ADR-018-v3/spring/bite.py          some seconds; changes nothing

The 48 V die, the arm stretched out level with 2 kg. Each joint alone, as two masses with the gear's spring between them: the motor's rotor with the brake on one side, the arm on the other. By sum, nothing measured.
The brake is a friction: however fast the joint turns, it pulls no harder than it holds. How quickly it comes to that nobody says: at once is the worst, and 20 ms are tried beside it.
Brakes as in Harmonic Drive's joints of the same sizes, see fall.py; what the gears take, their stiffness and the rotors are EYOU's (arm/joints.toml). A hand that lies on something: 75 N/mm (ISO/TS 15066).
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

DAMPS, STEP, HAND = 0.03, 1e-5, 75e3                # share of critical, assumed; s; N/m


def catch(pulls, arm, spec, rubs, brake, going=0.0, rise=0.0, radius=0.643, meets=None):
    """N·m most in the gear once the brake bites; N most on what is met `meets` mm lower; m/s as it is met. pulls: N·m of weight; arm: kg·m2; going: degrees a second downwards."""
    k, rotor = spec["stiffness"], spec["rotor_inertia"]
    c = 2 * DAMPS * math.sqrt(k * arm * rotor / (arm + rotor))
    a, b, va, vb = pulls / k, 0.0, math.radians(going), math.radians(going)
    most = push = met = t = 0.0
    while t < fall.LATE + 0.6:
        gear, deep = k * (a - b) + c * (va - vb), radius * a - (meets or 0) / 1000
        hit = HAND * deep if meets is not None and deep > 0 else 0.0
        met = met or (radius * va if hit else 0.0)
        holds = rubs + (brake * min(1.0, (t - fall.LATE) / rise if rise else 1.0) if t >= fall.LATE else 0.0)
        va += (pulls * math.cos(a) - gear - hit * radius) / arm * STEP
        new = vb + (gear - math.copysign(holds, vb) if vb else gear - max(-holds, min(holds, gear))) / rotor * STEP
        vb = 0.0 if vb * new < 0 else new
        a, b, t = a + va * STEP, b + vb * STEP, t + STEP
        most = max(most, abs(gear)) if t >= fall.LATE else most
        push = max(push, hit)
        if push and va < 0:
            break
    return most, push, met


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    m, d, joints = poses.build(2.0, ("gripper",), poses.grip_out())
    level = np.zeros(6)
    print("Most in the gear as its brake catches the arm, N·m: at once / within 20 ms\n")
    print(f"{'':<14}{'weight':>8}{'brake':>8}{'in the gear':>16}{'EYOU: at each start':>22}{'in a rare shock':>18}")
    held = {}
    for i, name, brakes in ((1, "shoulder", (61.0, 90.0, 120.0)), (2, "elbow", (45.0,)), (4, "J5", (36.0,))):
        poses.dynamics.pose(m, d, level)
        pulls = abs(poses.dynamics.joint_wrench(m, d, i, joints[i])[0])
        arm, spec = poses.inertia(m, d, level, i), joints[i]["spec"]
        held[name] = pulls, arm, spec, fall.RUBS[i]
        for brake in brakes:
            at_once, soft = catch(*held[name], brake)[0], catch(*held[name], brake, rise=0.02)[0]
            print(f"{name:<14}{pulls:>8.0f}{brake:>8.0f}{at_once:>10.0f} / {soft:<4.0f}{spec['peak_torque']:>18.0f}{spec['momentary_torque']:>18.0f}")
    print("\nHow hard the tool meets a hand that lies on something, N; 140 are allowed for one that is held fast\n")
    print(f"{'':<34}{'met at':>10}{'brake 61':>10}{'90':>7}{'none':>7}")
    for name, going in (("the arm stood still", 0.0), ("it was going down at 25°/s", 25.0)):
        for lower in (30, 65, 100, 140):
            some = [catch(*held["shoulder"], b, going, meets=lower) for b in (61.0, 90.0, 0.0)]
            print(f"{name + f', {lower} mm lower':<34}{some[0][2]:>6.1f} m/s{some[0][1]:>10.0f}{some[1][1]:>7.0f}{some[2][1]:>7.0f}")
