"""Put other makers' joints into the arm model in place of today's, and see what changes.

Run:  python Hardware/joint-comparison/compare.py                  every set in sets.toml
      python Hardware/joint-comparison/compare.py "Leadshine HJ2"  one set

The record of the comparison is Hardware/joint-comparison.md. The figures are in candidates.toml,
the sets of six in sets.toml.

Kept from today's arm: every position, every part we make and its mass, and each joint's outer
shape (so the simulator's shapes and collisions stay as they are). Changed with a set: each
joint's mass, ratings, gear stiffness, rotor inertia, play and brake. So this answers "the same arm
with other joints in it", not "the arm redrawn around other joints".

A figure a maker does not publish is left out of candidates.toml, and what depends on it is printed
as "not published". Nothing is estimated.

The project's files are not changed: each set gets its own copy of arm.toml and joints.toml in a
temporary folder, and sim/model.py and sim/dynamics.py are pointed at that copy. loads() below
repeats the loop of sim/dynamics.py loads(), which prints its numbers instead of returning them;
the set "EYOU (today)" must print the same figures as `python sim/dynamics.py loads`.
"""

from __future__ import annotations

import math
import re
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
for sub in ("arm", "sim", "CAD"):
    sys.path.insert(0, str(PROJECT / sub))

import dynamics  # noqa: E402
import model as arm_model  # noqa: E402
import sizing  # noqa: E402

BASE_ARM = (PROJECT / "arm" / "arm.toml").read_text(encoding="utf-8")
BASE_CAT = tomllib.loads((PROJECT / "arm" / "joints.toml").read_text(encoding="utf-8"))
SLOT_OF = ["A", "A", "B", "C", "C", "C"]                      # J1..J6: base and shoulder, elbow, wrist
SHAPE_OF = {"A": "PHU20H-90-101", "B": "PHU17H-80-101", "C": "RHU-14L-52-100"}
SHAPE_KEYS = ("ring_d", "ring_long", "out_d", "body_d", "ring_to_output", "body_len", "bore_d", "rear_room", "seat_d", "seat_from",
              "model_axis", "model_output_face", "back_x", "board", "plugs")
NAN = float("nan")


def num(spec, key):
    v = spec.get(key)
    return NAN if v is None else float(v)


def make_set(root, picks, cand):
    """Write the set's own arm.toml and joints.toml under root. picks: six candidate names, J1..J6."""
    (root / "arm").mkdir(parents=True)
    (root / "CAD").mkdir()
    shutil.copy(PROJECT / "CAD" / "fea.json", root / "CAD" / "fea.json")
    shutil.copy(PROJECT / "arm" / "bought.toml", root / "arm" / "bought.toml")
    models = iter(picks)
    text = re.sub(r'model = "[^"]+"', lambda m: f'model = "{next(models)}"', BASE_ARM)
    brakes = iter(bool(cand[p].get("brake")) for p in picks)
    text = re.sub(r"(?m)^brake = (true|false)", lambda m: f"brake = {'true' if next(brakes) else 'false'}", text)
    (root / "arm" / "arm.toml").write_text(text, encoding="utf-8")
    lines = []
    for slot, pick in sorted(set(zip(SLOT_OF, picks))):
        c, shape = cand[pick], BASE_CAT[SHAPE_OF[slot]]
        lines.append(f'["{pick}"]')
        lines += [f"{k} = {shape[k]}" for k in SHAPE_KEYS]
        lines += [f"mass_no_brake = {num(c, 'mass')}", f"mass_brake = {num(c, 'mass')}"]
        for k in ("rated_torque", "peak_torque", "momentary_torque", "bending_moment", "stiffness"):
            v = num(c, k)
            lines.append(f"{k} = {'nan' if math.isnan(v) else v}")
        lines.append(f"rotor_inertia = {0.0 if math.isnan(num(c, 'rotor')) else num(c, 'rotor')}")
        # no maker in the comparison publishes its bearing's tilt stiffness: every set gets the project's stand-in
        lines += [f"bearing_tilt = {shape['bearing_tilt']}", ""]
    (root / "arm" / "joints.toml").write_text("\n".join(lines), encoding="utf-8")


def loads(n=6000):
    m, d, joints = dynamics.loaded_model()
    rng = np.random.default_rng(1)
    lim = m.jnt_range
    hold, move, tilt = np.zeros(6), np.zeros(6), np.zeros(6)
    m.dof_armature[:] = 0.0
    kept = 0
    while kept < n:
        q = rng.uniform(lim[:, 0], lim[:, 1])
        if kept % 2:
            q[1], q[2] = rng.normal(0, 0.15, 2)
            q[3] = rng.choice([-1, 1]) * math.pi / 2 + rng.normal(0, 0.15)
        d.qpos[:] = q
        mujoco.mj_fwdPosition(m, d)
        if not dynamics.clear(m, d):
            continue
        kept += 1
        dynamics.pose(m, d, q)
        for i, j in enumerate(joints):
            hold[i] = max(hold[i], abs(dynamics.joint_wrench(m, d, i, j)[0]))
        dynamics.pose(m, d, q, rng.choice([-1, 1], 6) * dynamics.SPEED, rng.choice([-1, 1], 6) * dynamics.ACCEL)
        for i, j in enumerate(joints):
            t, b, _ = dynamics.joint_wrench(m, d, i, j)
            move[i], tilt[i] = max(move[i], abs(t)), max(tilt[i], b)
    return hold, move, tilt


def run(name, picks, cand, root):
    make_set(root, picks, cand)
    dynamics.REPO = arm_model.REPO = root
    specs = [cand[p] for p in picks]
    out = {"set": name, "picks": picks}

    arm, joints, masses = sizing.load(root / "arm" / "arm.toml", root / "arm" / "joints.toml")
    out["joints_kg"] = sum(j["mass"] for j in joints)
    out["arm_kg"] = sum(mm for _, mm, _, by in masses if by >= 0) + joints[0]["mass"] - arm["payload"]["mass"]

    hold, move, tilt = loads()
    out["hold"], out["move"], out["tilt"] = hold, move, tilt
    out["hold_pct"] = [100 * hold[i] / num(s, "rated_torque") for i, s in enumerate(specs)]
    out["move_pct"] = [100 * move[i] / num(s, "peak_torque") for i, s in enumerate(specs)]
    out["tilt_x"] = [num(s, "bending_moment") / tilt[i] for i, s in enumerate(specs)]

    m, d, joints = dynamics.loaded_model()
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
    work = dynamics.work_pose()
    poses = {"stretched": np.zeros(6), "work": work}

    # The tool's give under a push and the arm's slowest vibration, where every gear's stiffness is published.
    if all(not math.isnan(num(s, "stiffness")) for s in specs):
        items = dynamics.placed(m, d, work, dynamics.springs(joints))
        give = dynamics.tip_give(m, d, items)
        total = sum(give.values())
        gear = sum(v for (_, kind), v in give.items() if kind == "gear")
        out["side_give"], out["down_give"] = 1e4 * total[1], 1e4 * total[2]          # mm per 10 N
        out["gear_share"] = (gear[1] / total[1], gear[2] / total[2])
        out["hz"] = dynamics.frequencies(m, d, items)[0]

    # Play in the gears, felt at the tool face: each joint's play times its lever arm, all added up.
    play = np.array([math.radians(num(s, "backlash_arcmin") / 60.0) for s in specs])
    for label, q in poses.items():
        d.qpos[:], d.qvel[:] = q, 0
        mujoco.mj_forward(m, d)
        jac = np.zeros((3, 6))
        mujoco.mj_jacSite(m, d, jac, None, site)
        out[f"play_{label}"] = None if np.isnan(play).any() else float(np.sum(np.linalg.norm(jac, axis=0) * play) * 1000)

    # How hard the tool face hits with the base turning at 120 deg/s (as sim/dynamics.py contact()).
    if all(not math.isnan(num(s, "rotor")) for s in specs[:3]):
        d.qpos[:], d.qvel[:] = 0, 0
        mujoco.mj_forward(m, d)
        full, jac = np.zeros((6, 6)), np.zeros((3, 6))
        mujoco.mj_fullM(m, d, full)
        mujoco.mj_jacSite(m, d, jac, None, site)
        felt = 1.0 / (jac[1, 0] ** 2 / full[0, 0])
        reach = d.site_xpos[site][0]
        out["felt_kg"] = felt
        out["hit_N"] = dynamics.SPEED * reach * math.sqrt(felt * 75e3)              # a hand held against the bench
        out["speed_140N"] = math.degrees(140 / math.sqrt(felt * 75e3) / reach)
        out["rotor_share"] = joints[0]["spec"]["rotor_inertia"] / full[0, 0]
        # Power cut: how far the tool falls before the brakes hold (as sim/dynamics.py power()).
        if all(s.get("brake") for s in specs[:3]):
            m.opt.timestep = 0.0005
            for label, q in poses.items():
                d.qpos[:], d.qvel[:], d.time = q, 0, 0.0
                mujoco.mj_forward(m, d)
                start = d.site_xpos[site].copy()
                while d.time < dynamics.BRAKE_DELAY:
                    mujoco.mj_step(m, d)
                out[f"fall_{label}"] = float(np.linalg.norm(d.site_xpos[site] - start) * 1000)
    out["brakes"] = [bool(s.get("brake")) for s in specs]
    out["bores"] = [s.get("bore") for s in specs]
    out["prices"] = [{k[6:]: s[k] for k in ("price_cny", "price_usd", "price_eur") if k in s} for s in specs]
    return out


def cells(values, fmt):
    return " ".join("   ?" if v is None or math.isnan(v) else format(v, fmt) for v in values)


def show(r):
    print(f"\n=== {r['set']} ===")
    print("  joints: " + ", ".join(f"J{i + 1} {p}" for i, p in enumerate(r["picks"])))
    print(f"  arm {r['arm_kg']:.2f} kg, of which joints {r['joints_kg']:.2f} kg")
    print(f"  holding, worst pose, % of rated:   {cells(r['hold_pct'], '4.0f')}    N·m: {cells(r['hold'], '5.1f')}")
    print(f"  moving, % of peak:                 {cells(r['move_pct'], '4.0f')}    N·m: {cells(r['move'], '5.1f')}")
    print(f"  bearing: allowed moment / tilt:    {cells(r['tilt_x'], '4.1f')}    N·m: {cells(r['tilt'], '5.1f')}")
    if "hz" in r:
        print(f"  give at work per 10 N: sideways {r['side_give']:.3f} mm (gears {100 * r['gear_share'][0]:.0f} %), "
              f"down {r['down_give']:.3f} mm (gears {100 * r['gear_share'][1]:.0f} %); slowest vibration {r['hz']:.1f} Hz")
    else:
        print("  give and vibration: a gear stiffness is not published")
    for label in ("stretched", "work"):
        v = r[f"play_{label}"]
        print(f"  play at the tool, {label}: " + ("not published" if v is None else f"{v:.2f} mm, all joints at once"))
    if "hit_N" in r:
        print(f"  base turning at 120 deg/s: the arm feels like {r['felt_kg']:.1f} kg at the tool and hits a hand held against "
              f"the bench with {r['hit_N']:.0f} N; 140 N is kept below {r['speed_140N']:.0f} deg/s; the rotor is "
              f"{100 * r['rotor_share']:.0f} % of the base joint's inertia")
    else:
        print("  hit force: a rotor inertia is not published")
    if "fall_work" in r:
        print(f"  power cut: the tool falls {r['fall_stretched']:.0f} mm stretched, {r['fall_work']:.0f} mm at work, before the brakes hold")
    elif all(r["brakes"][:3]):
        print("  power cut: brakes on the base, shoulder and elbow; the fall needs a rotor inertia, which is not published")
    else:
        print("  power cut: NO BRAKE on " + ", ".join(f"J{i + 1}" for i, b in enumerate(r["brakes"]) if not b) + ": the arm falls")
    print("  bores (mm): " + ", ".join("none" if b in (None, 0) else f"{b:g}" for b in r["bores"]))
    total, missing = {}, []
    for p, pick in zip(r["prices"], r["picks"]):
        if not p:
            missing.append(pick)
        for cur, v in p.items():
            total[cur] = total.get(cur, 0) + v
    print("  price for six: " + (" + ".join(f"{v:,.0f} {cur.upper()}" for cur, v in total.items()) or "none published")
          + (f"; no price for: {', '.join(sorted(set(missing)))}" if missing else ""))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cand = tomllib.loads((HERE / "candidates.toml").read_text(encoding="utf-8"))
    sets = tomllib.loads((HERE / "sets.toml").read_text(encoding="utf-8"))
    unknown = [a for a in sys.argv[1:] if a not in sets]
    if unknown:
        sys.exit(f"no such set: {', '.join(unknown)}. Sets: {', '.join(sets)}")
    with tempfile.TemporaryDirectory() as tmp:
        for i, (name, s) in enumerate(sets.items()):
            if not sys.argv[1:] or name in sys.argv[1:]:
                show(run(name, s["joints"], cand, Path(tmp) / str(i)))
