"""How warm the shoulder joint gets while it holds 2 kg stretched out, by each amount of friction in the gear, and by the way the arm came there. sim/heat.py has one of them for each of its jobs.

Run:  python docs/developments_plans/ADR-006-shoulder_motor/under-load/warm.py        two or three minutes; uses sim/heat.py as it stands
      ... warm.py open        half a minute: how long a PHU20 and a PHU25 hold the stretched arm with the brake open, and what a small step down at the end changes

A joint that stands still may be pushed by its motor with anything between the weight less the friction and the weight plus the friction: it depends on whether it came up or down.
After lifting the motor carries both, after lowering the friction carries part of the weight.
"""
import math
import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "CAD")]
import heat  # noqa: E402

RATIO, RATED = 101.0, 0.85
TRIPS = 86.0            # °C: 0x2067 (motor) and 0x2077 (drive) as shipped, 0x56 (communication manual, PDF pages 186 and 189)
J2, J3 = 1, 2
# friction at the output, N·m, and what of the load comes on top: see poses.py
FRICTION = {"none": (0.0, 0.0), "like Harmonic Drive's own joint": (23.0, 0.0), "sealed unit at its most": (32.0, 0.05)}


def winding():
    """K/W from the winding to the housing: a motor of this size as published, less the plate it was measured on.
    Kollmorgen TBM-7615 (76 mm, 15 mm long, 0.996 N·m for good, 0.175 N·m/√W): 2.11 K/W from winding to air, in a housing on a plate of 7.0 x 7.5 x 0.375 inches."""
    area = 2 * .178 * .1905 + 2 * (.178 + .1905) * .0095
    plate = [1 / (area * heat.film(60.0, shine, 65.0)) for shine in (.1, .85)]
    return 2.11 - plate[0], 2.11 - plate[1]


def pushed(weight, friction, way):
    """N·m at the output that the motor gives while the joint stands."""
    still, share = friction
    return weight * (1 + share) + still if way == "up" else max(0.0, weight * (1 - share) - still)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    low, high = winding()
    middle = (low + high) / 2
    print(f"Winding over housing: {low:.1f} to {high:.1f} K for each watt in the winding, {middle:.1f} taken (a published motor of this size, less its plate)")
    like = (RATED / .175) ** 2
    print(f"A winding like that motor's makes {like:.0f} W at 0.85 N·m cold, {like * 1.29:.0f} at 100 °C. sim/heat.py takes {267 * (1 / .85 - 1):.0f} (kind {267 * (1 / .9 - 1):.0f}, unkind {267 * (1 / .8 - 1):.0f})")

    seen = heat.looks()
    if sys.argv[1:] == ["open"]:
        return brake_open(seen)

    for job, gripped in (("2 kg on the flange, stretched out", False), ("2 kg in the gripper, stretched out", True)):
        held, _ = heat.torques(np.zeros(6), 2.0, gripped)
        extra = {"tool flange": heat.GRIPPER} if gripped else {}
        print(f"\n{job}: {held[J2]:.1f} N·m. Degrees over the room; J2's housing expected (kind to unkind), winding on top of it (hottest of its three phases: up to twice that)")
        print(f"  {'friction, and how it came there':50}{'motor gives':>18}{'winding':>9}{'joint':>7}   {'15 min':>14}{'1 hour':>14}{'settled, bare':>16}{'under the skin':>17}{'with its fan':>15}{'winding':>10}")
        for name, friction in FRICTION.items():
            for way in ("up",) if name.startswith("none") else ("up", "down"):
                loads = held.copy()
                loads[J2] = pushed(held[J2], friction, way)
                loads[J3] = pushed(held[J3], (friction[0] * 30 / 50, friction[1]), way)         # the elbow's friction in the same share of its rating
                cells, made = [], None
                rows = []
                for w in range(3):
                    arm = heat.Arm(w)
                    warm = arm.made(loads, extra)
                    made = made or (heat.copper(arm.joints[J2], loads[J2], arm.a["motor"]), warm[J2])
                    t, r = arm.warming(warm, False, 60, dt=4.0)
                    skins = [heat.Skinned(seen, w, fans).settled(warm, False, heat.HOLDING)["J2"] for fans in ((), heat.FITTED)]
                    rows.append((r[np.searchsorted(t, 15), J2], r[-1, J2], arm.settled(warm)[0]["J2"], *skins))
                rows = np.array(rows)
                cells = [f"{rows[0, k]:.0f} ({rows[1, k]:.0f} to {rows[2, k]:.0f})" for k in range(5)]
                share = loads[J2] / RATIO / RATED
                print(f"  {name + (', after lifting' if way == 'up' and friction[0] else ', after lowering' if friction[0] else ''):50}{loads[J2] / RATIO:6.2f} N·m {100 * share:3.0f} %{made[0]:7.0f} W{made[1]:5.0f} W   "
                      f"{cells[0]:>14}{cells[1]:>14}{cells[2]:>16}{cells[3]:>17}{cells[4]:>15}{middle * made[0]:8.0f} K")

    print("\nAt work, friction like Harmonic Drive's own joint: 33 N·m on average in the hardest job (ADR-006), as often up as down, so the motor's mean square is weight² + friction²")
    held, _ = heat.torques(np.zeros(6), 2.0)
    loads = held.copy()
    loads[J2], loads[J3] = math.hypot(33.0, 23.0), math.hypot(held[J3] * 33 / 44.2, 13.8)
    row = [(heat.Arm(w).settled(heat.Arm(w).made(loads, {}))[0]["J2"], heat.Skinned(seen, w).settled(heat.Skinned(seen, w).made(loads, {}), False, heat.WORKING)["J2"]) for w in range(3)]
    copper = heat.copper(heat.Arm(0).joints[J2], loads[J2], .85)
    print(f"  motor {loads[J2] / RATIO:.2f} N·m ({100 * loads[J2] / RATIO / RATED:.0f} %), winding {copper:.0f} W; housing settles at {row[0][0]:.0f} ({row[1][0]:.0f} to {row[2][0]:.0f}) bare, {row[0][1]:.0f} ({row[1][1]:.0f} to {row[2][1]:.0f}) under the skin with its fan; winding {middle * copper:.0f} on top")

    print(f"\nFrom cold, bare, room 25 °C, 2 kg held stretched out: minutes until the motor's winding is at {TRIPS:.0f} °C")
    for name, friction in FRICTION.items():
        loads = held.copy()
        loads[J2], loads[J3] = pushed(held[J2], friction, "up"), pushed(held[J3], (friction[0] * .6, friction[1]), "up")
        cells = []
        for w, label in ((0, "expected"), (2, "every assumption unkind")):
            arm = heat.Arm(w)
            times, rows = arm.warming(arm.made(loads, {}), False, 480, dt=4.0)
            own = heat.copper(arm.joints[J2], loads[J2], arm.a["motor"]) * middle * (1 - np.exp(-times / 3.0))       # the winding is on its way within some minutes (assumed: 3)
            hot = rows[:, J2] + own > TRIPS - 25
            cells.append(f"{label}: " + (f"{times[np.argmax(hot)]:.0f}" if hot.any() else "never"))
        print(f"  {name:34} after lifting   " + "; ".join(cells))

    print(f"\nHow many watts J2 may make for good so that its motor stays 10 K under the trip point of {TRIPS:.0f} °C, in a room of 25 °C (the winding's share of them on top of the housing)")
    held, _ = heat.torques(np.zeros(6), 2.0)
    for w, label in ((0, "expected"), (2, "every assumption unkind")):
        out = []
        for where in ("bare", "under the skin, no fan", "under the skin, with its fan"):
            lo, hi = 0.0, 200.0
            for _ in range(18):
                p = (lo + hi) / 2           # W in the winding
                arm = heat.Arm(w) if where == "bare" else heat.Skinned(seen, w, () if "no fan" in where else heat.FITTED)
                warm = arm.made(held, {})
                fixed = warm[J2] - heat.copper(arm.joints[J2], held[J2], arm.a["motor"])
                warm[J2] = fixed + p
                rise = (arm.settled(warm)[0] if where == "bare" else arm.settled(warm, False, heat.HOLDING))["J2"] + middle * p
                lo, hi = (p, hi) if 25 + rise < TRIPS - 10 else (lo, p)
            out.append(f"{where}: {lo + fixed:.0f} W ({lo:.0f} in the winding)")
        print(f"  {label:26} " + "; ".join(out))

    print("\nWhat moves J2's housing most, bare, settled, after lifting with friction like Harmonic Drive's own joint: each assumption by itself at its unkind value")
    loads = held.copy()
    loads[J2], loads[J3] = pushed(held[J2], (23.0, 0.0), "up"), pushed(held[J3], (13.8, 0.0), "up")
    base = heat.Arm(0)
    was = base.settled(base.made(loads, {}))[0]["J2"]
    moved = []
    for k in ("motor", "idle", "brake", "contact", "through", "open", "shine"):
        arm = heat.Arm(0, **{k: heat.ASSUMED[k][2]})
        moved.append((arm.settled(arm.made(loads, {}))[0]["J2"] - was, k))
    words = dict(motor="the motor loses 20 % at its rating, not 15", idle="electronics 7 W, not 5", brake="brake 8 W, not 4", contact="half the contact at the ring", through="less heat through the gear", open="less of the metal in free air", shine="metal that hardly radiates")
    print(f"  as expected {was:.0f}; " + ", ".join(f"{words[k]} +{d:.0f}" for d, k in sorted(moved, reverse=True)))
    return two_more(seen, middle)


def two_more(seen, middle):
    """What the aluminium arm does as a heatsink, and what a friction that falls with warmth changes. 2 kg on the flange, the hold reached from below."""
    held, _ = heat.torques(np.zeros(6), 2.0)
    motor = heat.Arm(0).joints[J2]

    def settle(where, friction, published=False, **changed):
        """J2's housing, its winding on top of that, the friction left, and everything else, once it has settled. `friction`: N·m at a housing's temperature."""
        arm = heat.Arm(0, **changed) if where == "bare" else heat.Skinned(seen, 0, heat.FITTED)
        rise = 60.0
        for _ in heat.until("the friction and the warmth agree", 60):
            f, load = friction(25 + rise), held.copy()
            load[J2], load[J3] = held[J2] + f, held[J3] + .6 * f
            made = arm.made(load, {})
            watts = own = heat.copper(motor, load[J2], arm.a["motor"])
            if published:       # Kollmorgen's motor again, its copper's resistance going up with warmth
                watts = (load[J2] / RATIO / .175) ** 2 * (1 + .0039 * (rise + 10))
            made[J2] += watts - own
            out = arm.settled(made)[0] if where == "bare" else arm.settled(made, False, heat.HOLDING)
            if abs(out["J2"] - rise) < .05:
                return out["J2"], middle * watts, f, out
            rise = (rise + out["J2"]) / 2

    print("\nThe aluminium as a heatsink, bare, friction 23: degrees over the room")
    for name, changed in (("as drawn", {}), ("nothing goes into the metal", dict(contact=1e-9, through=1e-9))):
        h, w, _, out = settle("bare", lambda t: 23.0, **changed)
        print(f"  {name:30} J2's housing {h:.0f}, shoulder bracket {out['shoulder bracket']:.0f}, upper arm {out['upper arm']:.0f}, base {out['base']:.0f}; the motor {25 + h + w:.0f} °C in a room of 25")

    print("\nFriction that falls as the joint warms, by Harmonic Drive's loss at rated torque: 15 % at 20 °C, 13 at 40, carried on. The motor in a room of 25 °C, and the friction left")
    for published, words in ((False, "winding as sim/heat.py has it"), (True, "winding like the published motor")):
        for name, law in (("fixed at 23", lambda t: 23.0), ("23 at 20 °C, falling", lambda t: 23.0 * math.exp(-.0072 * (t - 20))), ("32 at 20 °C, falling", lambda t: 32.0 * math.exp(-.0072 * (t - 20)))):
            cells = [(where, *settle(where, law, published)[:3]) for where in ("bare", "under the skin with its fan")]
            print(f"  {words:34}{name:24}" + "; ".join(f"{where}: {25 + h + w:.0f} °C, {f:.0f} N·m" for where, h, w, f in cells))
    return brake_open(seen)


# friction like Harmonic Drive's joint of the size, N·m; the motor's rating, N·m; K/W from winding to housing (the bigger one's guessed); W that a published winding makes at that rating (the bigger one's in proportion to the ratings)
BOTH = {"PHU20": (23.0, RATED, .8, 24.0), "PHU25": (31.0, 1.6, .6, 55.0)}


def brake_open(seen):
    """How warm either motor gets, and when it switches itself off, if nobody shuts the brake: 2 kg stretched out, under the skin with its fan, a room of 25 °C."""
    drawn = heat.sheets()
    other = tomllib.loads((HERE.parent / "candidates.toml").read_text(encoding="utf-8"))["PHU25H-110-101"]
    heat.MOTOR["PHU25H-110-101"] = (1.6, 586.0)         # EYOU's sheet, page 2
    fitted = {"PHU20": drawn, "PHU25": [dict(j, model="PHU25H-110-101", spec=other) if i == J2 else j for i, j in enumerate(drawn)]}
    solve = np.linalg.solve

    def arm_with(motor):
        heat.sheets = lambda: fitted[motor]
        return heat.Skinned(seen, 0, heat.FITTED)

    def goes(motor, held, way, kind, since=None, minutes=0, gives=None):
        """(motor °C, share of its rating, the shoulder's board °C) once it has settled, the motor giving weight and friction or so many N·m; or, from the warmth `since` on, the minutes until the motor is at TRIPS, None if it never gets there."""
        still, rated, over, published = BOTH[motor]
        arm = arm_with(motor)
        names = arm.names + [f"{what}, {s}" for s, *_ in heat.SECTIONS for what in ("air", "skin")]
        store = np.concatenate([arm.holds, [v for _, on, *_ in heat.SECTIONS for v in (5.0, seen[f"skin on {on}"] * .002 * 1050 * 1400)]])       # J/K; the skin is 2 mm of ABS

        def one(rise, was=None, step=1.0):
            f, load = still * (math.exp(-.0072 * (5 + rise)) if kind else 1), held.copy()
            load[J2], load[J3] = gives or max(0.0, held[J2] + way * f), max(0.0, held[J3] + way * 13.8)
            made, share = arm.made(load, {}), load[J2] / RATIO / rated
            watts = own = heat.copper(arm.joints[J2], load[J2], arm.a["motor"])
            if kind:
                watts = share ** 2 * published * (1 + .0039 * rise)
            made[J2] += watts - own
            if was is not None:                             # heat.py only knows where it settles. One step of time is the same sum with each part tied to its warmth of before
                np.linalg.solve = lambda k, q: solve(k + np.diag(store / step), q + store / step * was)
            try:
                return arm.settled(made, False, heat.HOLDING), over * watts, share
            finally:
                np.linalg.solve = solve

        if since is None:
            rise = 40.0
            for _ in heat.until("the friction and the warmth agree", 60):
                out, more, share = one(rise)
                if abs(out["J2"] - rise) < .05:
                    return 25 + out["J2"] + more, share, out["T board, shoulder"]
                rise = (rise + out["J2"]) / 2
        was = np.array([since.get(n, 0.0) for n in names])
        for minute in range(2, minutes + 1, 2):
            out, more, _ = one(was[J2], was, 120.0)
            was = np.array([out[n] for n in names])
            if 25 + out["J2"] + more * (1 - math.exp(-minute / 3)) > TRIPS:
                return minute
        return None

    flange, grip = heat.torques(np.zeros(6), 2.0)[0], heat.torques(np.zeros(6), 2.0, True)[0]
    busy = flange.copy()
    busy[J2], busy[J3] = math.hypot(33.0, 23.0), math.hypot(flange[J3] * 33 / 44.2, 13.8)          # the hardest job on record, as above
    arm = arm_with("PHU20")
    job = arm.settled(arm.made(busy, {}), False, heat.WORKING)
    print(f"\nWith the brake open, 2 kg stretched out, under the skin with its fan, a room of 25 °C. Kind: friction that falls with warmth and a winding like the published motor's. Unkind: friction fixed, the winding as in sim/heat.py. It switches itself off at {TRIPS:.0f} °C")
    for motor in BOTH:
        for words, held in (("on the flange", flange), ("in the gripper", grip)):
            up = [goes(motor, held, 1, kind) for kind in (True, False)]
            down = goes(motor, held, -1, True), goes(motor, held, -1, False, gives=35.0)                # 35: the most that creep.py step has a quarter of an hour later
            cold, warm = (goes(motor, held, 1, False, since, 400) for since in ({}, job))
            off = "never switches off" if cold is None and warm is None else f"unkind, it switches off {cold} minutes after a cold start, {warm} after the hardest job"
            print(f"  {motor}, {words:15} after lifting {up[0][0]:.0f} to {up[1][0]:.0f} °C ({100 * up[0][1]:.0f} to {100 * up[1][1]:.0f} % of its rating); {off}. After a small step down {down[0][0]:.0f} to {down[1][0]:.0f} °C. The shoulder's board {up[0][2]:.0f} to {up[1][2]:.0f} °C, then {down[0][2]:.0f} to {down[1][2]:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
