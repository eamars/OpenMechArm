"""What the 48 V line does when the joints brake, when they pull hard, and when the mains goes: the sums and figures of docs/safety.md.

Run:  python sim/supply.py            prints the sums; writes two pictures in out/   (seconds)

A joint that slows down works as a generator. The energy of everything that moves comes back onto the 48 V line and lifts
it, as water poured into a tank lifts its level. How high depends on how much energy comes and how big the tank is: the
capacitors on the line. Three things stand along the way up: the supply may switch itself off, the braking module starts
to burn the energy in its resistor, and the joints alarm and let go.

Taken as given, none of it measured:
- the arm, its 2 kg, the joints' set speed limits and rotors: arm/arm.toml, arm/joints.toml, through sim/dynamics.py
- the supply and the joints' voltages: their makers' sheets, below
- how much of the braking power reaches the line, the joints' losses, and the capacitors inside the joints: assumed, below
"""

from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "sim"))

import dynamics  # noqa: E402

LINE = 48.0
SUPPLY_OFF = 56.6           # V: the supply (Mean Well RSP-750-48) may switch off from here up and stays off (its sheet: 56.6 to 66.2)
SUPPLY_LIMIT = 16.5         # A: where its current limit may begin (its sheet: 105 to 125 % of 15.7 A)
SUPPLY_OHM = 0.05           # ohm: supply, diode and wire together (assumed)
ALARM = 60.0                # V: a joint alarms above it and lets go (EYOU's manual, 4.1.2)
LOW, BRAKE_SHUT = 24.0, 22.0    # V: a joint alarms below 24; below 22 its brake closes (manual, 4.1.3)
CLAMP_ON, CLAMP_OFF, CLAMP_OHM = 54.0, 52.0, 10.0   # the braking module (HEXMOVR ABClamp02, its sheet): on where its knob is set, off (assumed), the resistor inside it
MODULE = 1100e-6            # F: the capacitor inside it, on the arm's side of the stop contactor. Counted only where more of it is the bad side
BACK = 0.8                  # share of the braking power that reaches the line. Taken high on purpose: FORTH below is the likelier figure
FORTH = 0.7                 # share of the electric power that reaches the output when driving (assumed)
COPPER = [40.0, 40.0, 30.0, 10.0, 10.0, 10.0]   # W lost in each winding at rated torque (assumed)
IDLE = 5.0                  # W each joint's electronics take, enabled (assumed; the brake's coil is not known)
INSIDE = 6 * 100e-6         # F: the capacitors inside the six joints. Not known: taken small, which is the bad side here
T_BOARDS = 3 * 100e-6       # F: capacitors on the three T boards, at the most that docs/electrics.md asks for
ON_ARM = INSIDE + T_BOARDS
CONVERTER = 220e-6          # F: at the forearm converter's input (docs/electrics.md)
HOLD_UP = 0.016             # s: how long the supply feeds full load with no mains, at 230 V (its sheet, typical)
FULL, FULL_AMPS, MAINS = 753.6, 3.9, 230.0      # W out, and what it draws for that at 230 V (its sheet)
EFFICIENCY = 0.92           # the supply's, at 48 V (its sheet)
UPS_GAP = 0.012             # s: the longest the UPS takes to switch to its battery (CyberPower CP1350EPFCLCD, its maker's page: 8 as a rule, 12 at most)
STOP = 0.2                  # s: a driven stop of every joint, as docs/safety.md asks of the emergency stop


def stop_power(m, d, joints, q0, qd0, lossless, seconds=STOP, dt=1e-3):
    """Every joint slows evenly to a halt. Returns the times, the power on the line (W, minus = coming back), and the energy of
    motion at the start (J); None if the arm cannot move that way. lossless: nothing is lost on the way and the joints take nothing themselves, the bad side."""
    import mujoco
    full = np.zeros((6, 6))
    d.qpos[:], d.qvel[:] = q0, 0.0
    mujoco.mj_forward(m, d)
    mujoco.mj_fullM(m, d, full)
    moving = 0.5 * qd0 @ full @ qd0
    times, line = np.arange(0.0, seconds + dt / 2, dt), []
    for t in times:
        qd = qd0 * (1.0 - t / seconds)
        q = q0 + qd0 * (t - t * t / (2.0 * seconds))
        dynamics.pose(m, d, q, qd, -qd0 / seconds)
        if np.abs(d.qfrc_constraint).max() > 1e-6:
            return None             # it runs against a joint's limit or through the bench: no stop the arm can make
        watts = 0.0
        for i, j in enumerate(joints):
            torque = d.qfrc_inverse[i]
            work = torque * qd[i]
            watts += work if lossless else (BACK * work if work < 0 else work / FORTH) + COPPER[i] * (torque / j["spec"]["rated_torque"]) ** 2 + IDLE
        line.append(watts)
    return times, np.array(line), moving


def worst_stop(m, d, joints, speeds, lossless):
    """The pose the arm comes to rest in and the directions of turning that send the most energy back. Only stops that stay
    inside every joint's travel and above the bench count: the stretched arm cannot come up from below, as J2 ends 3 degrees
    under level."""
    best = None
    low, high = np.radians([j["limit"] for j in joints]).T
    for name, rest in (("coming to rest stretched level", np.zeros(6)), ("coming to rest in the working pose", dynamics.work_pose())):
        for signs in itertools.product((-1.0, 1.0), repeat=3):
            qd0 = np.radians(speeds) * np.array(list(signs) + [1.0, 1.0, 1.0])
            q0 = rest - qd0 * STOP / 2.0
            if (q0 < low).any() or (q0 > high).any():
                continue
            made = stop_power(m, d, joints, q0, qd0, lossless)
            if made is None:
                continue
            times, line, moving = made
            back = -np.trapezoid(np.minimum(line, 0.0), times)
            if best is None or back > best[0]:
                best = (back, name, times, line, moving)
    return best


def run(times, watts, store, diode, clamp, seconds=0.5, dt=1e-5, start=LINE):
    """The line's voltage over time. watts(t) = what the joints take (minus = give back). Returns times, volts, and what happened."""
    v, on, off_at, alarm_at, burnt, events = start, False, None, None, 0.0, []
    out_t, out_v = [], []
    for step in range(int(seconds / dt)):
        t = step * dt
        p = float(np.interp(t, times, watts, right=watts[-1]))
        if alarm_at is not None:
            p = max(p, 6 * IDLE)                    # the joints have let go: nothing comes back any more
        feeding = off_at is None
        i_in = min(max((LINE - v) / SUPPLY_OHM, 0.0), SUPPLY_LIMIT) if feeding else 0.0
        if clamp:
            on = v > CLAMP_ON or (on and v > CLAMP_OFF)
        i_clamp = v / CLAMP_OHM if on else 0.0
        burnt += i_clamp * v * dt
        v += (i_in - p / max(v, 1.0) - i_clamp) / store * dt
        if not diode and off_at is None and v >= SUPPLY_OFF:
            off_at = t
            events.append(f"the supply may switch off at {t * 1000:.0f} ms")
        if alarm_at is None and v >= ALARM:
            alarm_at = t
            events.append(f"the joints alarm at {t * 1000:.0f} ms and let go")
        if v <= BRAKE_SHUT:
            events.append(f"the brakes close at {t * 1000:.0f} ms")
            break
        if step % 20 == 0:
            out_t.append(t)
            out_v.append(v)
    return np.array(out_t), np.array(out_v), events, burnt


def figures(stops):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = REPO / "out"
    out.mkdir(exist_ok=True)
    grey, red, blue, green = "#8a929c", "#c0392b", "#2c6fbb", "#2e8b57"

    def dress(ax, title):
        ax.set_title(title, loc="left", fontsize=12, color="#333")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#999")
        ax.tick_params(labelsize=9, colors="#555")

    def levels(ax, spread=1.0):
        for level, text, colour, shift in ((ALARM, "60 V: the joints alarm\nand let go", red, 0.0), (SUPPLY_OFF, f"{SUPPLY_OFF:g} V: the supply\nmay switch off", "#b9770e", 0.0),
                                           (CLAMP_ON, "54 V: the braking\nswitch starts to burn", green, -0.9), (LINE, "48 V: the supply", grey, 0.0)):
            ax.axhline(level, color=colour, lw=1.0, ls="--" if level != LINE else "-", zorder=1)
            ax.annotate(text, (1.0, level + shift * spread), xycoords=("axes fraction", "data"), xytext=(6, 0), textcoords="offset points", fontsize=9, color=colour, va="center",
                        annotation_clip=False)

    fig, ax = plt.subplots(figsize=(11, 5.2))
    c = np.logspace(math.log10(0.4e-3), math.log10(60e-3), 200)
    for (label, back, *_), colour in zip(stops, (blue, "#7b4fa3", "#444")):
        ax.plot(c * 1000, np.sqrt(LINE ** 2 + 2 * back / c), color=colour, lw=2.0, label=f"{label}: {back:.0f} J come back")
    levels(ax, 2.2)
    for x, text, side in ((INSIDE * 1000, "inside the six joints\n(not known: assumed)", "right"),
                          (ON_ARM * 1000, f"and with 100 µF on each T board: the line\nwould still go to {math.sqrt(LINE ** 2 + 2 * stops[0][1] / ON_ARM):.0f} V and more", "left")):
        ax.axvline(x, color=grey, lw=0.9, ls=":")
        ax.text(x * (1.05 if side == "left" else 0.96), 89.0, text, fontsize=9, color="#555", va="top", ha=side)
    ax.legend(loc="center left", fontsize=9.5, frameon=False, bbox_to_anchor=(0.02, 0.55), title="Every joint stops", alignment="left")
    ax.set_xscale("log")
    ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50], ["0.5", "1", "2", "5", "10", "20", "50"])
    ax.set_xlim(0.2, 60)
    ax.set_ylim(46, 90)
    ax.set_xlabel("capacitors on the arm's side of the diode, thousandths of a farad", fontsize=10)
    ax.set_ylabel("how high the line goes, V", fontsize=10)
    dress(ax, "With nothing to burn it, and nothing lost on the way: how high the 48 V line is lifted when every joint stops at once")
    fig.tight_layout(rect=(0, 0, 0.87, 1))
    fig.savefig(out / "line-height.png", dpi=110)

    label, back, times, watts, moving = stops[0]
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for text, store, diode, clamp, colour, style in (
            ("as bought: no diode, no braking switch", INSIDE, False, False, red, "-"),
            ("diode and T board capacitors, braking switch broken", ON_ARM, True, False, "#444", "--"),
            ("diode, T board capacitors and braking switch", ON_ARM, True, True, blue, "-")):
        t, v, events, burnt = run(times, watts, store, diode, clamp, seconds=0.3)
        ax.plot(t * 1000, v, color=colour, lw=2.0, ls=style, label=text + ("" if not events else ": " + next((e for e in events if "alarm" in e), events[-1])))
    levels(ax)
    ax.set_ylim(46, 62)
    ax.set_xlim(0, 300)
    ax.set_xlabel("thousandths of a second after the stop begins", fontsize=10)
    ax.set_ylabel("the line, V", fontsize=10)
    ax.legend(loc="upper right", fontsize=9.5, frameon=False, bbox_to_anchor=(0.99, 0.86))
    dress(ax, "The 48 V line while every joint stops from its set speed limit, if nothing were lost on the way")
    fig.tight_layout(rect=(0, 0, 0.87, 1))
    fig.savefig(out / "line-stop.png", dpi=110)


def main() -> int:
    m, d, joints = dynamics.loaded_model()
    limits = [j["speed_limit"] for j in joints]
    rated = [j["spec"]["rated_speed"] for j in joints]
    peak = [j["spec"]["peak_speed"] for j in joints]
    print("Every joint stops at once, evenly, in 0.2 s, with 2 kg at the flange. The worst pose and directions:\n")
    stops = []
    for label, speeds in (("from the set limits", limits), ("from the joints' rated speed", rated), ("from their peak speed", peak)):
        back, pose, times, watts, moving = worst_stop(m, d, joints, speeds, True)
        sure = worst_stop(m, d, joints, speeds, False)
        stops.append((label, back, times, watts, moving))
        alone = math.sqrt(LINE ** 2 + 2 * back / INSIDE)
        boards = math.sqrt(LINE ** 2 + 2 * back / ON_ARM)
        need = 2 * back / (CLAMP_ON ** 2 - LINE ** 2)
        under = 2 * back / (ALARM ** 2 - LINE ** 2)
        print(f"  {label:<30} ({'/'.join(f'{s:.0f}' for s in speeds[:4])}°/s), {pose}: {moving:5.1f} J of motion; with the arm's weight helping, at most {back:5.1f} J come back, "
              f"{-watts.min():4.0f} W at the start")
        print(f"  {'':<30} with the likely losses counted: {sure[0]:4.1f} J. With none, and nothing to burn it, the line would go to {alone:.0f} V on the joints' own capacitors "
              f"and to {boards:.0f} V with those on the T boards; {need * 1000:.0f} mF keep it under {CLAMP_ON:.0f} V, {under * 1000:.0f} mF under {ALARM:.0f} V")
    label, back, times, watts, moving = stops[0]
    print(f"\nThe line during the stop from the set limits, nothing lost on the way ({CLAMP_OHM:.0f} ohm resistor):")
    for text, store, diode, clamp in (("as bought: no diode, no braking switch", INSIDE, False, False),
                                      ("diode and braking switch", INSIDE, True, True),
                                      ("the same, with the T boards' capacitors", ON_ARM, True, True),
                                      ("the same, braking switch broken", ON_ARM, True, False)):
        t, v, events, burnt = run(times, watts, store, diode, clamp)
        print(f"  {text:<42} highest {v.max():5.1f} V; {burnt:4.1f} J into the resistor; {'; '.join(events) or 'nothing trips'}")
    t, v, events, burnt = run(times, watts, INSIDE + 2e-3, False, False)
    print(f"  {'as bought, if the supply itself holds 2 mF more':<42} highest {v.max():5.1f} V; {'; '.join(events) or 'nothing trips'}")
    print(f"  with the braking switch broken the arm's capacitors hold {0.5 * ON_ARM * (ALARM ** 2 - LINE ** 2):.1f} J before the joints alarm")
    for k, name in ((1, "rated"), (2, "peak")):
        label, back, times, watts, moving = stops[k]
        for text, store, clamp in ((f"from the joints' {name} speed, with the switch", ON_ARM, True), (f"from the joints' {name} speed, switch broken", ON_ARM, False)):
            t, v, events, burnt = run(times, watts, store, True, clamp)
            print(f"  {text:<50} highest {v.max():5.1f} V; {burnt:4.1f} J into the resistor, {burnt / STOP:.0f} W while it lasts; {'; '.join(events) or 'nothing trips'}")
    print(f"  the braking switch stuck on: {LINE ** 2 / CLAMP_OHM:.0f} W into its resistor for as long as the supply is on")
    dynamics.pose(m, d, np.zeros(6), np.radians([0, 1, 0, 0, 0, 0]) * 0)
    hold = abs(d.qfrc_inverse[1])
    for speed in (limits[1], rated[1], peak[1]):
        gives = hold * math.radians(speed)
        net = BACK * gives - COPPER[1] * (hold / joints[1]["spec"]["rated_torque"]) ** 2 - 6 * IDLE
        print(f"  lowering the stretched arm with 2 kg at {speed:.0f}°/s: its weight gives {gives:.0f} W; after the joints' own needs {max(net, 0):.0f} W reach the line, for as long as it lowers")

    most = sum(j["torque_limit"] * math.radians(j["speed_limit"]) / FORTH + c * (j["torque_limit"] / j["spec"]["rated_torque"]) ** 2 + IDLE for c, j in zip(COPPER, joints))
    print(f"\nEvery joint at its set torque limit and its set speed limit at once takes {most:.0f} W, {most / LINE:.1f} A: the most the set limits allow")
    print(f"\nThe joints pull more than the supply gives (its limit taken at its lowest, {SUPPLY_LIMIT:g} A): how long until the brakes close")
    for text, watts_now in (("the worst move today, 8.7 A", 8.7 * LINE), ("starts at 600°/s², 12 A", 12.0 * LINE), ("15 A, as a hard start with a heavy tool", 15.0 * LINE),
                            ("every joint at its peak torque, standing (a fault)", sum(c * (j["spec"]["peak_torque"] / j["spec"]["rated_torque"]) ** 2 for c, j in zip(COPPER, joints)) + 6 * IDLE)):
        row = []
        for store in (INSIDE, ON_ARM):
            t, v, events, _ = run(np.array([0.0, 10.0]), np.array([watts_now, watts_now]), store, True, False, seconds=3.0, dt=2e-5)
            row.append(events[-1].replace("the brakes close at ", "") if events else f"holds at {v[-1]:.1f} V")
        print(f"  {text:<52} {watts_now:5.0f} W: {row[0]:>16} on the joints' own capacitors, {row[1]:>16} with the T boards'")

    dynamics.pose(m, d, np.zeros(6))
    still = sum(COPPER[i] * (d.qfrc_inverse[i] / j["spec"]["rated_torque"]) ** 2 + IDLE for i, j in enumerate(joints))
    print(f"\nThe 48 V breaks, or the supply dies, while the arm holds 2 kg stretched ({still:.0f} W): the line falls from {LINE:.0f} to {LOW:.0f} V in")
    for store in (INSIDE, ON_ARM):
        print(f"  {0.5 * store * (LINE ** 2 - LOW ** 2) / still * 1000:5.0f} ms with {store * 1000:.1f} mF   (a driven stop and the brakes need 330 ms)")

    draws = MAINS * FULL_AMPS
    print(f"\nThe mains goes, with a UPS in front of the supply. It switches to its battery in {UPS_GAP * 1000:.0f} ms at most; so long the supply feeds the arm by itself:")
    for text, watts_now in (("holding 2 kg stretched", still), ("the worst move today", 8.7 * LINE), ("the most the set limits allow", most), ("the supply's full load", FULL)):
        print(f"  {text:<32} {watts_now:4.0f} W: {HOLD_UP * FULL / watts_now * 1000:4.0f} ms, {HOLD_UP * FULL / watts_now / UPS_GAP:4.1f} times the gap; "
              f"asks {watts_now / EFFICIENCY:4.0f} W and {draws * watts_now / FULL:5.0f} VA of the UPS")
    print(f"  the supply takes {draws:.0f} VA for {FULL / EFFICIENCY:.0f} W, a power factor of {FULL / EFFICIENCY / draws:.2f}")

    print("\nThe stop relay opens: the arm runs on from what is behind it, down to where the brakes close, in ms")
    for per in (22e-6, 100e-6, 220e-6, 1000e-6):
        left = 0.5 * (INSIDE + CONVERTER + MODULE + 3 * per) * (LINE ** 2 - BRAKE_SHUT ** 2) * 1000
        print(f"  {per * 1e6:5.0f} µF on each T board: {left / (6 * IDLE):4.0f} idle, {left / still:4.0f} holding 2 kg stretched, {left / most:4.1f} at the set limits")
    figures(stops)
    return 0


if __name__ == "__main__":
    sys.exit(main())
