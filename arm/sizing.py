"""Sizing check: what each joint carries in the arm described by arm.toml.

Run:  python arm/sizing.py            (table to the terminal)
      python arm/sizing.py --markdown (the same table as markdown)

For every joint, in the zero pose (arm stretched out level), with the payload:
  - drive torque: gravity's torque about the joint's own axis, against its rated torque;
  - with acceleration: gravity plus the torque to accelerate everything beyond the joint,
    against its peak torque;
  - tilt: gravity's moment across the axis, taken at the output face, against the output
    bearing's allowable bending moment;
  - wind-up: the gear's twist under the gravity torque (torque / stiffness).

The arm is weighed as it is designed: with our own boards, the wrist camera and the printed skin, the skin as solid as it is drawn.
A joint's own mass is placed at the middle of its length. Its housing rides on the link before
it, so it loads the joints before it, not itself.
"""

from __future__ import annotations

import argparse
import math
import sys
import tomllib
from pathlib import Path

import bought
import meshes

G = 9.81  # m/s^2
# A drive's torque limit works before the gear, and arm.toml gives it behind a gear that passes the share in buses.toml. What EYOU's gears pass is not
# known yet. Gears of this type at 100:1 are published with 70 to 84 % at rated load, so the hard side is counted with 90 %: then so many times the
# limit comes out, and the stops and the tool mount have to take it
BEST_GEAR = 0.9
STRONG_GEAR = BEST_GEAR / tomllib.loads((Path(__file__).resolve().parent / "buses.toml").read_text(encoding="utf-8"))["joint"]["passes"]
ACCEL_DEG_S2 = 180.0  # joint acceleration used for the "with acceleration" column
HERE = Path(__file__).resolve().parent


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def norm(a):
    return math.sqrt(dot(a, a))


def load(arm_path: Path, joints_path: Path):
    arm = tomllib.loads(arm_path.read_text(encoding="utf-8"))
    catalogue = tomllib.loads(joints_path.read_text(encoding="utf-8"))
    joints = arm["joint"]
    order = {j["name"]: i for i, j in enumerate(joints)}
    order["bench"] = -1
    for j in joints:
        if j["model"] not in catalogue:
            raise KeyError(f"{j['name']}: model {j['model']!r} is not in {joints_path.name}")
        spec = catalogue[j["model"]]
        j["spec"] = spec
        j["mass"] = spec["mass_brake"] if j["brake"] else spec["mass_no_brake"]
        length = spec["ring_to_output"] + spec["body_len"]
        j["centre"] = [j["output_face"][i] - j["axis"][i] * length / 2 for i in range(3)]

    # Every mass, with the index of the last joint whose turning moves it.
    masses = []
    for i, j in enumerate(joints):
        masses.append((j["name"], j["mass"], j["centre"], i - 1))
    for name, p in meshes.parts().items():
        if p["on"] not in order:
            raise KeyError(f"part {name!r}: moves_with {p['on']!r} is not a joint")
        masses.append((name, p["mass"], p["centre"], order[p["on"]]))
    for name, p in meshes.skin().items():
        masses.append((name, p["mass"], p["centre"], order[p["on"]]))
    for s in bought.shapes(bought.AS_DRAWN, arm_path.parent):
        masses.append((s["name"], s["mass"], list(bought.centre(s)), order[s["on"]]))
    payload = arm["payload"]
    masses.append(("payload", payload["mass"], payload["centre"], len(joints) - 1))
    return arm, joints, masses


def check(joints, masses):
    alpha = math.radians(ACCEL_DEG_S2)
    rows = []
    for k, j in enumerate(joints):
        spec, axis, face = j["spec"], j["axis"], j["output_face"]
        beyond = [(m, c) for _, m, c, moved_by in masses if moved_by >= k]
        moment = [0.0, 0.0, 0.0]
        inertia = 0.0
        for m, c in beyond:
            r = [v / 1000.0 for v in sub(c, face)]  # m
            mom = cross(r, [0.0, 0.0, -m * G])
            moment = [moment[i] + mom[i] for i in range(3)]
            along = dot(r, axis)
            d2 = dot(r, r) - along * along
            inertia += m * d2
        drive = abs(dot(moment, axis))
        tilt = norm([moment[i] - dot(moment, axis) * axis[i] for i in range(3)])
        weight = sum(m for m, _ in beyond) * G
        rows.append(
            {
                "name": j["name"],
                "role": j["role"],
                "model": j["model"] + (" B" if j["brake"] else ""),
                "carried_kg": weight / G,
                "drive": drive,
                "rated": spec["rated_torque"],
                "with_accel": drive + inertia * alpha,
                "peak": spec["peak_torque"],
                "tilt": tilt,
                "tilt_allowed": spec["bending_moment"],
                "windup_arcsec": drive / spec["stiffness"] * 206265.0,
            }
        )
    return rows


def render(rows, markdown: bool) -> str:
    head = ["Joint", "Role", "Model", "Carries", "Gravity / rated", "With accel / peak", "Tilt / allowed", "Wind-up"]
    body = []
    for r in rows:
        tilt_margin = r["tilt_allowed"] / r["tilt"] if r["tilt"] > 1e-9 else float("inf")
        body.append(
            [
                r["name"],
                r["role"],
                r["model"],
                f"{r['carried_kg']:.2f} kg",
                f"{r['drive']:.1f} / {r['rated']:.1f} N·m ({100 * r['drive'] / r['rated']:.0f} %)",
                f"{r['with_accel']:.1f} / {r['peak']:.0f} N·m ({100 * r['with_accel'] / r['peak']:.0f} %)",
                f"{r['tilt']:.1f} / {r['tilt_allowed']:.0f} N·m (x{tilt_margin:.0f})" if math.isfinite(tilt_margin) else "0",
                f"{r['windup_arcsec']:.0f}\"",
            ]
        )
    if markdown:
        lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        lines += ["| " + " | ".join(row) + " |" for row in body]
        return "\n".join(lines)
    widths = [max(len(head[i]), *(len(row[i]) for row in body)) for i in range(len(head))]
    fmt = "  ".join("{:<" + str(w) + "}" for w in widths)
    return "\n".join([fmt.format(*head), fmt.format(*["-" * w for w in widths])] + [fmt.format(*row) for row in body])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arm", type=Path, default=HERE / "arm.toml")
    ap.add_argument("--joints", type=Path, default=HERE / "joints.toml")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()
    arm, joints, masses = load(args.arm, args.joints)
    rows = check(joints, masses)
    moving = sum(m for _, m, _, moved_by in masses if moved_by >= 0) + joints[0]["mass"] - arm["payload"]["mass"]
    print(f"{arm['arm']['name']}, wrist layout {arm['arm']['wrist_layout']}: zero pose, payload {arm['payload']['mass']:.1f} kg, "
          f"acceleration {ACCEL_DEG_S2:.0f} deg/s^2")
    skin = sum(p["mass"] for p in meshes.skin().values() if p["on"] != "bench")
    print(f"Arm mass without base and payload: {moving:.2f} kg, {skin:.2f} kg of it printed skin\n")
    print(render(rows, args.markdown))
    over = [r["name"] for r in rows if r["drive"] > r["rated"] or r["with_accel"] > r["peak"] or r["tilt"] > r["tilt_allowed"]]
    print("\nVerdict:", "FAIL, over its rating: " + ", ".join(over) if over else "pass, every joint is inside its ratings")
    return 1 if over else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
