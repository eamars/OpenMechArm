"""Load check of the parts we make, from their sizes in dims.py. Runs outside Fusion.

Run:  python CAD/loads.py

Strength is checked at the JOINT'S OWN LIMIT, not at the working load: what its bearing may
carry across the axis, and EYOU's "momentary" torque about it (wrist joints 35 and 35 N·m,
Hardware/eyou-rhu14l.md; elbow 78 and 134 N·m). A part that carries that is never the weak
link, whatever the arm does or hits.

Hand formulas on plain sections; holes and corners are not modelled. CAD/fea.py checks the drawn
shapes, and `sim/dynamics.py stiffness` says how much the arm gives. Screws are tightened to
75 % of proof, friction 0.15. The screws into a joint are taken as class 12.9: at the elbow,
shoulder and base joints class 8.8 would slip before the joint's own limit. The screws that only
clamp our own parts are taken as class 8.8. EYOU's manual (3.3.3) asks for class 12.9 at 2 N·m
for M3 and 1.2 N·m for M2.5. That is the preload taken here if the threads' and the head's
friction is 0.12, the best case; at 0.14, the usual figure for a screw as delivered, it is a tenth less
(docs/014-printing-loads-and-accuracy.md, section 5).
"""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import dims as D  # noqa: E402
import dynamics  # noqa: E402
import mounts  # noqa: E402
import sizing  # noqa: E402
import solids  # noqa: E402

YIELD = 275.0        # MPa, 6061-T6
BEARING = 386.0      # MPa, 6061-T6 under a screw head
FRICTION = 0.15
PROOF = {"8.8": 580.0, "12.9": 970.0}   # MPa
STRESS_AREA = {"M2.5": 3.39, "M3": 5.03, "M4": 8.78, "M6": 20.1}   # mm²
HEAD_D = {"M2.5": 4.5, "M3": 5.5, "M4": 7.0, "M6": 10.0}
PIN_SHEAR = 400.0    # MPa, a hardened dowel pin, taken low
PIN_BEND = 1000.0    # MPa, the same


def tray(width, thick, rim, floor):
    """A bar with one pocket: section moduli (mm³) bent on edge and across its thickness, and the
    twisting moment per MPa (mm³)."""
    inside = width - 2 * rim
    area = 2 * rim * thick + inside * floor
    y = (2 * rim * thick * thick / 2 + inside * floor * floor / 2) / area
    across = (2 * (rim * thick ** 3 / 12 + rim * thick * (thick / 2 - y) ** 2)
              + inside * floor ** 3 / 12 + inside * floor * (y - floor / 2) ** 2)
    on_edge = (thick * width ** 3 - (thick - floor) * inside ** 3) / 12
    twist = (2 * thick * rim ** 3 + inside * floor ** 3) / 3
    return on_edge / (width / 2), across / max(y, thick - y), twist / max(rim, floor)


def preload(size, grade="12.9"):
    return 0.75 * PROOF[grade] * STRESS_AREA[size]      # N


def main() -> int:
    _, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    by_name = {j["name"]: j for j in joints}
    spec = by_name["J4"]["spec"]
    limit = spec["bending_moment"]                  # N·m across the bearing
    LIMIT_TORQUE = spec["momentary_torque"]         # N·m about the axis
    wall = D.SEAT + D.POCKET                        # a wall that holds a joint
    out = []                                        # (part, what, demand, capacity, unit)

    # --- screws, the same at every wrist joint
    f25, f3 = preload("M2.5"), preload("M3")
    out.append(("ring screws", "slip about the axis, 12 x M2.5 on Ø47", LIMIT_TORQUE, 12 * f25 * FRICTION * 0.0235, "N·m"))
    out.append(("ring screws", "most-loaded screw under the bearing's limit", 2 * limit / (12 * 0.0235), f25, "N"))
    # J6 has fewer: the ones a drill reaches, read from the drawn part
    j6 = solids.joints()["J6"]
    holes = [np.array(h["at"]) for h in solids.Probe(solids.parts()["wrist bracket 2"]).rounds() if h["whole"] and abs(2 * h["r"] - D.M25_HOLE) < .05]
    at = np.array([(h - j6["face"])[1:] for h in holes]) / 1000             # J6 points along X
    arms = at - at.mean(0)
    worst = max((arms @ u).max() / ((arms @ u) ** 2).sum() for a in range(0, 360, 5) for u in [np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])])
    out.append(("J6's ring screws", f"slip about the axis, {len(at)} x M2.5 on Ø47", LIMIT_TORQUE, f25 * FRICTION * np.linalg.norm(arms, axis=1).sum(), "N·m"))
    out.append(("J6's ring screws", "most-loaded screw under the bearing's limit", limit * worst, f25, "N"))
    pins = 2 * PIN_SHEAR * math.pi * 1.0 ** 2 * 0.0135
    out.append(("output screws", "slip about the axis, 8 x M3 on Ø27, with the two pins", LIMIT_TORQUE, 8 * f3 * FRICTION * 0.0135 + pins, "N·m"))
    out.append(("output screws", "most-loaded screw under the bearing's limit", 2 * limit / (8 * 0.0135), f3, "N"))
    # M2.5 and M3 as the joints' maker has them tightened; M4 and M6, between our own parts, as the sums here take them: as class 8.8
    for size, hole, grade in (("M2.5", D.M25_HOLE, "12.9"), ("M3", D.M3_HOLE, "12.9"), ("M4", D.M4_HOLE, "8.8"), ("M6", D.POST_SCREW_HOLE, "8.8")):
        area = math.pi / 4 * (HEAD_D[size] ** 2 - hole ** 2)
        out.append(("under a screw head", f"{size} head on aluminium, tightened as {grade}", preload(size, grade) / area, BEARING, "MPa"))

    # --- bracket 1 (the leg on J4 is narrower at its front face; its mean width is used)
    leg_j4 = (D.LEG + D.J4_LEG_FRONT) / 2
    w = leg_j4 * D.J4_LEG ** 2 / 6
    out.append(("bracket 1", "leg on J4, bent across its thickness", limit * 1000 / w, YIELD, "MPa"))
    out.append(("bracket 1", "leg on J4, twisted", 3 * limit * 1000 / (leg_j4 * D.J4_LEG ** 2), 0.58 * YIELD, "MPa"))
    w = (D.LEG - D.SLOT_L) * (D.SEAT + D.J5_POCKET) ** 2 / 6
    out.append(("bracket 1", "leg holding J5, bent across its thickness at the cable slot", limit * 1000 / w, YIELD, "MPa"))

    # --- bracket 2: the channel's section (floor and two side walls)
    half_in = spec["ring_d"] / 2 + D.GAP
    width, depth = 2 * (half_in + D.SIDE), D.SIDE_HIGH      # floor width; wall height above the floor
    a_floor, a_walls = width * D.FLOOR, 2 * D.SIDE * depth
    y_bar = (a_floor * D.FLOOR / 2 + a_walls * (D.FLOOR + depth / 2)) / (a_floor + a_walls)
    i = (width * D.FLOOR ** 3 / 12 + a_floor * (y_bar - D.FLOOR / 2) ** 2
         + 2 * D.SIDE * depth ** 3 / 12 + a_walls * (D.FLOOR + depth / 2 - y_bar) ** 2)
    out.append(("bracket 2", "channel bent towards its open side", limit * 1000 * (D.FLOOR + depth - y_bar) / i, YIELD, "MPa"))

    # --- the forearm: a pocketed bar on the elbow joint's output, with an end wall that holds J4
    j3 = by_name["J3"]["spec"]
    elbow_torque = j3["momentary_torque"]
    out.append(("forearm", "elbow joint's output screws slipping, 16 x M3 on Ø54", elbow_torque, 16 * f3 * FRICTION * 0.027, "N·m"))
    out.append(("forearm", "most-loaded elbow screw under the elbow bearing's limit", 2 * j3["bending_moment"] / (16 * 0.027), f3, "N"))
    edge, across, twist = tray(D.FOREARM_WIDE, D.FOREARM_THICK, D.FOREARM_RIM, D.FOREARM_FLOOR)
    out.append(("forearm", "bent on edge by the elbow's limit torque", elbow_torque * 1000 / edge, YIELD, "MPa"))
    out.append(("forearm", "bent across its thickness by J4's bearing limit", limit * 1000 / across, YIELD, "MPa"))
    out.append(("forearm", "twisted by J4's limit torque", LIMIT_TORQUE * 1000 / twist, 0.58 * YIELD, "MPa"))
    f4 = preload("M4", "8.8")
    places = [(y, side * z) for y, z in D.WALL_SCREWS for side in (-1, 1)]      # from J4's axis
    slip = sum(f4 * FRICTION * math.hypot(y, z) / 1000 for y, z in places)
    out.append(("forearm", "end wall's screws slipping, 6 x M4, its two pins not counted", LIMIT_TORQUE, slip, "N·m"))
    y_out = by_name["J3"]["output_face"][1]
    opens = min(sum(f4 * abs(pivot - y) / 1000 for y, _ in places) for pivot in (y_out, y_out - D.FOREARM_THICK))
    out.append(("forearm", "end wall opening at one edge under J4's bearing limit", limit, opens, "N·m"))
    # the end wall is weakest where J4's pocket thins it, level with the edge of the bore
    chord = 2 * math.sqrt((spec["ring_d"] / 2) ** 2 - ((spec["out_d"] + D.BORE_EXTRA) / 2) ** 2)
    w_wall = ((D.FOREARM_WIDE - chord) * D.WALL_THICK ** 2 + chord * D.SEAT ** 2) / 6
    out.append(("forearm", "end wall bent across its thickness at J4's pocket", limit * 1000 / w_wall, YIELD, "MPa"))

    # --- upper arm, shoulder bracket and base, at the elbow, shoulder and base joints' limits
    j2 = by_name["J2"]["spec"]                      # the base joint is the same model
    big_tilt, big_torque = j2["bending_moment"], j2["momentary_torque"]
    out.append(("upper arm", "elbow joint's ring screws slipping, 12 x M3 on Ø74", elbow_torque, 12 * f3 * FRICTION * 0.037, "N·m"))
    out.append(("upper arm", "shoulder joint's output screws slipping, 16 x M3 on Ø62", big_torque, 16 * f3 * FRICTION * 0.031, "N·m"))
    edge, across, twist = tray(D.UPPER_WIDE, D.UPPER_THICK, D.UPPER_RIM, D.UPPER_FLOOR)
    out.append(("upper arm", "bent on edge by the shoulder's limit torque", big_torque * 1000 / edge, YIELD, "MPa"))
    out.append(("upper arm", "bent across its thickness by the shoulder bearing's limit", big_tilt * 1000 / across, YIELD, "MPa"))
    out.append(("upper arm", "twisted by the elbow bearing's limit", j3["bending_moment"] * 1000 / twist, 0.58 * YIELD, "MPa"))
    upright = D.PHU20_SEAT + D.SHOULDER_COLLAR
    out.append(("shoulder bracket", "shoulder joint's ring screws slipping, 12 x M3 on Ø84", big_torque, 12 * f3 * FRICTION * 0.042, "N·m"))
    out.append(("shoulder bracket", "base joint's output screws slipping, 14 x M3 on Ø62", big_torque, 14 * f3 * FRICTION * 0.031, "N·m"))
    out.append(("shoulder bracket", "upright bent across its thickness by the shoulder bearing's limit", big_tilt * 1000 / (D.SHOULDER_WIDE * upright ** 2 / 6), YIELD, "MPa"))
    out.append(("base", "base joint's ring screws slipping, 12 x M3 on Ø84", big_torque, 12 * f3 * FRICTION * 0.042, "N·m"))
    post_r = D.POST_AT * math.sqrt(2) / 1000        # m, a post's distance from the axis
    post_len = (by_name["J1"]["output_face"][2] - j2["ring_to_output"] - D.TOP_POCKET - D.BASE_PLATE[2]) / 1000
    f6 = preload("M6", "8.8")
    post_end = lambda torque: torque / (4 * post_r) * post_len / 2      # N·m at each end of a post
    out.append(("base", "a post pulled by the base bearing's limit, one M6 each end", big_tilt / (2 * 2 * D.POST_AT / 1000), f6, "N"))
    out.append(("base", "a post's end lifting at one edge, base joint driving at its peak", post_end(j2["peak_torque"]), f6 * D.POST_D / 8000, "N·m"))
    out.append(("base", "a post's end tipping over, base joint knocked to its limit", post_end(big_torque), f6 * D.POST_D / 2000, "N·m"))

    # --- the tool flange's ears: three hand screws hold a tool against a knock; the farthest one takes the most
    (x, y, z), = next(m[6] for m in mounts.MOUNTS if "hand screw" in m[2])
    r = math.hypot(y, z - mounts.AXIS_Z)
    pull = 1000 * spec["bending_moment"] / (1.5 * r)
    out.append(("tool flange", "an ear bent by its hand screw, under J6's bearing limit", pull * (r - D.FLANGE_D / 2) / (2 * D.FLANGE_EARS[0][4] * D.FLANGE ** 2 / 6), YIELD, "MPa"))

    # --- the hard stops, hit by a runaway (sim/dynamics.py stops): the pin bent, and pressed into its hole.
    # `arm` is from the face the pin stands on to the middle of its ring
    for name, hit in dynamics.stop_hits().items():
        force, long = hit["force"], D.STOP_RING[name][1]
        # the ring's force goes on through the joint, and with the gear's torque through the screws on both sides of it
        joint = {"J1": "base", "J2": "shoulder", "J3": "elbow"}[name]
        for what, n, circle in (("ring", 12, {"J1": 84, "J2": 84, "J3": 74}[name]), ("output", {"J1": 14, "J2": 16, "J3": 16}[name], {"J1": 62, "J2": 62, "J3": 54}[name])):
            r = circle / 2000
            out.append(("hard stops", f"{joint} joint's {what} screws slipping, twisted and pushed sideways, {n} x M3", hit["gear"] + hit["bearing"] * r, n * f3 * FRICTION * r, "N·m"))
        deep = {"J1": D.PHU20_SEAT + D.TOP_POCKET, "J2": D.PHU20_SEAT + D.SHOULDER_COLLAR, "J3": D.FOLD_PIN_LONG - D.FOLD_PIN_OUT}[name]
        arm_ = D.STOP_RING_OFF[name] + long / 2
        out.append(("hard stops", f"{name}'s pin bent", force * arm_ / (math.pi * D.STOP_PIN ** 3 / 32), PIN_BEND, "MPa"))
        press = force / (D.STOP_PIN * deep) * (1 + 6 * (arm_ + deep / 2) / deep)
        out.append(("hard stops", f"{name}'s pin pressed into the edge of its hole", press, BEARING, "MPa"))
        if name == "J1":
            near, far, half = D.TURN_LUG
            out.append(("hard stops", "the lug under the foot, bent", force * (D.FOOT_RAISE + 2.0) / ((far - near) * (2 * half) ** 2 / 6), YIELD, "MPa"))
        if name == "J2":
            # the ring hits the key between its two dowels and off the arm's face: they carry the push, the two screws the tilt
            out.append(("hard stops", "the key's two dowels, sheared", force / (2 * math.pi / 4 * D.KEY_DOWEL ** 2), PIN_SHEAR, "MPa"))
            out.append(("hard stops", "the key's two dowels, pressed into the upper arm's floor", force / (2 * D.KEY_DOWEL * D.UPPER_FLOOR), BEARING, "MPa"))
            out.append(("hard stops", "the key's two screws pulled as it tilts about its edge, both", force * D.KEY_THICK / 2 / D.KEY[2], 2 * f3, "N"))

    print("Strength at each joint's own limit\n")
    worst = float("inf")
    for part, what, demand, capacity, unit in out:
        margin = capacity / demand
        worst = min(worst, margin)
        print(f"  {part:<18} {what:<68} {demand:7.1f} of {capacity:7.1f} {unit:<4} x{margin:.1f}")

    print("\nVerdict:", "pass, every part carries its joint's limit" if worst >= 1.3 else "FAIL, less than x1.3 left at a joint's limit",
          f"(smallest margin x{worst:.1f})")
    return 0 if worst >= 1.3 else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
