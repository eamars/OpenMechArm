"""The shoulder's margin at 2 kg with each of the motors in candidates.toml: the figures of ADR-006.

Run:  python sim/turns.py                                                       once, for the jobs' paths (three minutes)
      python docs/developments_plans/ADR-006-shoulder_motor/margin.py           a minute or two

2 kg are in the hand all the time, also in jobs whose tool weighs less. The average over a job is the usual one for these gears (Harmonic Drive's; EYOU prints
the limit but not the sum): every torque to the third power, weighted by how fast the joint turns. A joint that stands still does not wear its gear.
"""
import math
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "CAD")]
import bought  # noqa: E402
import dynamics  # noqa: E402
import heat  # noqa: E402
import sizing  # noqa: E402

MOTOR = {"PHU20H-90-101": (0.85, 101, 40.0), "PHU25H-110-101": (1.6, 101, 55.0), "PHU25H-110-F-100": (1.6, 100, 55.0)}     # rated torque of the motor inside, N·m; ratio; W its winding loses at the joint's rated torque (assumed)
GEAR = .7           # share of the motor's torque that comes out while it lifts, as arm/buses.toml assumes
PLACES = {"middle of the upper arm": 150, "middle of the forearm": 426, "wrist": 552}      # mm from the shoulder's axis, arm stretched
SKIN = {150: 2.0, 450: 0.1}         # kg the skin and all else may still add there (docs/mechanics.md, "How much heavier the arm may get")
PART = 735.0                        # mm from the shoulder's axis to a part in the gripper's jaws
real, choice = sizing.load, tomllib.loads((HERE / "candidates.toml").read_text(encoding="utf-8"))


def with_motor(name):
    def load(*a):
        arm, joints, masses = real(*a)
        if name in choice:
            joints[1]["spec"] = joints[1]["spec"] | choice[name]
        return arm, joints, masses
    sizing.load = load


def cases(two):
    """N·m the shoulder holds, arm stretched, for what is on the flange. `two`: with 2 kg there."""
    weights = lambda fitted: {s["name"]: s["mass"] * bought.centre(s)[0] for s in bought.shapes(fitted) if s["on"] == "J6"}
    tool = weights(("gripper", "wired camera", "boards"))
    alone = two - 2.0 * 9.81 * .7132
    grip = alone + 9.81 * sum(v for n, v in tool.items() if n not in weights(bought.AS_DRAWN)) / 1000 + 2.0 * 9.81 * PART / 1000
    return {"2 kg on the flange": two, "the gripper with a part of 2 kg": grip, "the same with all the weight the skin may add": grip + sum(9.81 * kg * x / 1000 for x, kg in SKIN.items())}


def lift(m, d, joint, q, qd=0.0, qdd=0.0):
    dynamics.pose(m, d, q, qd, qdd)
    return dynamics.joint_wrench(m, d, 1, joint)[0]


def path(folder, step):
    with np.load(folder / "path.npz", allow_pickle=True) as z:
        q, t = np.radians(np.column_stack([z[f"J{k}_deg"].astype(float) for k in range(1, 7)])), z["t_s"].astype(float)
    new = np.arange(t[0], t[-1], step)
    keep = np.concatenate([[True], np.diff(t) > 0])
    q = np.column_stack([np.interp(new, t[keep], q[keep, k]) for k in range(6)])
    v = np.gradient(q, step, axis=0)
    return q, v, np.gradient(v, step, axis=0), step


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folders = sorted((REPO / "out/software/turns").glob("*/path.npz"))
    if not folders:
        raise SystemExit("no paths: run python sim/turns.py first")
    paths = {f.parent.name: path(f.parent, .5 if f.parent.name == "3DBenchy" else .05) for f in folders}
    paths = {("powder into ten shells" if n.startswith("charge") else n): None for n in paths} | paths
    for name, (inside, ratio, watts) in MOTOR.items():
        with_motor(name)
        m, d, joints = dynamics.loaded_model()
        j, spec = joints[1], joints[1]["spec"]
        rotor, average = spec["rotor_inertia"], 133.0 if "25" in name else 61.0
        m.dof_armature[:] = 0.0
        print(f"\n== {name}: rated {spec['rated_torque']:.0f}, average at most {average:.0f}, start and stop {spec['peak_torque']:.0f}, knock {spec['momentary_torque']:.0f} N·m")
        sums, worst = {}, 0.0
        for n, p in paths.items():
            if p is None:
                continue
            q, v, a, step = p
            rows = np.array([(lift(m, d, j, q[i]), lift(m, d, j, q[i], v[i], a[i]) + rotor * a[i, 1], abs(v[i, 1])) for i in range(len(q))])
            job = "powder into ten shells" if n.startswith("charge") else n
            sums.setdefault(job, []).append(rows)
        for job, parts in sums.items():
            r = np.concatenate(parts)
            hold, move, speed = np.abs(r[:, 0]), np.abs(r[:, 1]), r[:, 2]
            if speed.max() < 1e-3:
                continue                    # the shoulder stands still in it
            step = paths[job][3] if paths.get(job) else .05
            mean = (np.sum(speed * move ** 3) / np.sum(speed)) ** (1 / 3)
            rpm = speed.mean() * 60 / 2 / math.pi
            life = 1e4 * (spec["rated_torque"] / mean) ** 3 * 20 / rpm
            print(f"  {job:24} {len(r) * step / 60:6.1f} min  most: still {hold.max():5.1f}, moving {move.max():5.1f}   average for the gear {mean:5.1f} N·m   for the winding {np.sqrt((move ** 2).mean()):5.1f}   {rpm:5.2f} turns a minute   {life:12,.0f} h")
        still, heat.COPPER[1] = abs(lift(m, d, j, np.zeros(6))), watts
        for words, held in cases(still).items():
            houses = [[heat.Arm(w, covers=covers).settled(heat.Arm(w, covers=covers).made(np.array([0, held, 17.7, 1.1, 3.8, 0]), {"base": 8., "forearm": 2.}))[0]["J2"] for w in range(3)] for covers in (False, True)]
            print(f"  stretched, {words}: {held:.1f} N·m, {100 * held / spec['rated_torque']:.0f} % of rated, {100 * held / average:.0f} % of the average allowed, {100 * held / spec['peak_torque']:.0f} % of start and stop. "
                  f"The motor inside: {100 * held / ratio / inside:.0f} % of its rated torque to hold it if nothing rubs, {100 * held / ratio / GEAR / inside:.0f} % to lift it slowly. "
                  f"Held for good, its housing over the room (expected, kind, unkind; 60 allowed): bare {[round(x) for x in houses[0]]}, under a skin {[round(x) for x in houses[1]]}")
        warm = heat.Arm(0, covers=True)
        low, high = still, 4 * still
        for _ in range(25):
            mid = (low + high) / 2
            low, high = (mid, high) if warm.settled(warm.made(np.array([0, mid, 17.7, 1.1, 3.8, 0]), {"base": 8., "forearm": 2.}))[0]["J2"] < 60 else (low, mid)
        for what, limit in {"rated torque": spec["rated_torque"], "average torque allowed": average, "60° under a skin, held for good": low, "the motor's own rated torque, lifting slowly": inside * ratio * GEAR}.items():
            print(f"  may still come onto the stretched arm with 2 kg on the flange, until {what}, {limit:.1f} N·m: " + ", ".join(f"{(limit - still) / 9.81 / (x / 1000):.1f} kg at the {p}" for p, x in PLACES.items()))


if __name__ == "__main__":
    main()
