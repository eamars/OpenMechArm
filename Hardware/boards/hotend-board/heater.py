"""Does the hotend's heater go off when it must, and does the firmware find out in time when a part has failed?

Run:  python Hardware/boards/hotend-board/heater.py          under a minute

The heater has a switch in each wire. U5 in the plus wire does the regulating. Q1 in the minus wire is held on by a circuit of its own, which
wants two things: a beat from the firmware, and a sensor that reads less than about 320 degrees.

First with every part at the bad end of its tolerance: does an ordinary beat hold Q1 on; how soon does it open when the beat stops; at how many
degrees does it open by itself; and what does the firmware read when it tries each switch?

Then with one part failed, each in turn: every part that holds Q1 open or shorted, two neighbouring legs of U6 bridged, U5, Q1 and the heater's
wires. The firmware takes the six steps of this board's page before it heats. A failure passes if one of the steps shows it, or if the heater
still goes off when it is told to, when the firmware hangs and when the sensor gets too hot.

Not tried: resistance in the sensor's wires. It reads as colder to the firmware and to the circuit alike; the page of this board says what the
firmware does about it. Figures are those of the makers' sheets (Infineon BTT6010-1ERA and BSC028N06LS3, TI LM2903B, Nexperia BAV199, Semitec
104NT-4-R025H42G).
"""

import sys
from itertools import product
from math import exp, log
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[3] / "arm")]
import spice  # noqa: E402
from workers import side_by_side  # noqa: E402

BEATS = (500.0, 5000.0)                                      # a second, high and low the same time: the least and the most the firmware may give
THREE, FIVE = (3.2, 3.4), (4.8, 5.2)                         # V: the module's 3.3 V and the board's 5 V, at the ends
HOLD_R, HOLD_C, STEP_C = 100e3, 1e-6, 100e-9                 # ohm, F: what keeps the beat and what brings it
LEAST = (10e3, 47e3)                                         # ohm: the voltage the beat has to keep, from 5 V
OFFSET, BIAS = 4e-3, 50e-9                                   # V, A: LM2903B, warm
GONE_IN = .2                                                 # s from the last beat to Q1 open, at most

PULL, HOT_LOW, HOT_HIGH = 2.2e3, 287.0, 10e3                 # ohm: the sensor's resistor; the two that say 320 degrees
LIKE_HOT = 47.0                                              # ohm: what Q3 lays beside the sensor, a little less than the sensor has at 320 degrees
FILTER = 10e3                                                # ohm between the sensor and the comparator
SENSOR = {200: 445.2, 220: 301.6, 240: 210.4, 260: 150.7, 280: 110.5, 300: 82.78}        # °C: ohm (Semitec's table)
SENSOR_OFF = .03 + .02 * 4267 * (1 / 298.15 - 1 / 583.15)    # the sensor by itself: 3 % at 25 degrees, 2 % in how it falls
WORKS_TO, NEVER_OVER = 300.0, 350.0                          # °C: what the sensor is made for; what the circuit must stay under, sensor's error and all

HEATER = (4.0, 13.0)                                         # ohm: cold at the least, hot at 300 degrees
LINE = (21.6, 27.5)                                          # V of the tool
LEAKS = 15e-6                                                # A through U5 when it is off, hot
READ = (120e3, 10e3)                                         # ohm: from the heater's minus wire to the input that reads it
REST = 47e3                                                  # ohm from its plus wire to zero

GATE_R, TELL = 10e3, 100e3                                   # ohm: what pulls Q1's gate to 5 V; the two that halve it for MAY_READ
WINDOW, FALLEN = (2.1, 2.7), .5                              # V at MAY_READ: a gate that is on; and one that is off
FIRED, CLOSED, LIKE_24V = .1, .02, .1                        # V at the input for the heater's minus wire: a U5 that is off; a Q1 that is on; off from what 24 V read there
AMPS = (.4, 2.5)                                             # V at the input for the heater's amps, whole heater
OPEN_IN, BACK_IN, PULSE, SETTLED = .2, .1, .004, .05         # s: what the page allows Q1 to open and to be on again; U5 alone; before the amps are read


def beat(rate, three, five, hold_c, step_c, diode):
    """Lowest voltage the beat keeps once it runs, and the seconds from its last edge until Q1 opens."""
    period, stop = 1 / rate, .8
    text = f"""a beat, a pump, a comparator
Vfive five 0 {five}
Bbeat beat 0 V = time < {stop} ? ({three} * (sin(6.2831853 * time / {period}) > 0)) : {three}
Rpin beat pin 60
Cstep pin mid {step_c}
Dlow 0 mid small
Dhigh mid alive small
Chold alive 0 {hold_c}
Rhold alive 0 {HOLD_R * 1.01 if rate > BEATS[0] else HOLD_R * .99}
Rup five gate {GATE_R}
Rread gate 0 {2 * TELL}
Bpull gate 0 I = V(alive) < {five * LEAST[0] / sum(LEAST)} ? V(gate) / 50 : 0
.model small D(IS={diode} N=1.7 RS=2 CJO=2p)
.tran {period / 40} {stop + .3} 0 {period / 40} uic"""
    t, v = spice.run(text, ["alive", "gate"])
    running = (t > .5) & (t < stop)
    off = t[(t > stop) & (v["gate"] < 1.0)]
    return v["alive"][running].min(), (off[0] - stop if len(off) else 9.9), v["gate"][running].min()


PARTS = {  # what holds Q1, as drawn: between which two points, and how much
    "C18": ("pin", "mid", STEP_C), "C19": ("alive", "0", HOLD_C), "R15": ("alive", "0", HOLD_R), "R16": ("five", "least", LEAST[1]), "R17": ("least", "0", LEAST[0]),
    "R18": ("three", "hot", HOT_HIGH), "R19": ("hot", "0", HOT_LOW), "C20": ("hot", "0", 100e-9), "R20": ("five", "gate", GATE_R), "R21": ("gate", "read", TELL), "R22": ("read", "0", TELL),
    "C22": ("read", "0", 100e-9), "R32": ("three", "sensor", PULL), "R33": ("sensor", "warm", FILTER), "C36": ("warm", "0", 100e-9)}
LEGS = {"1 and 2": ("gate", "least"), "2 and 3": ("least", "alive"), "3 and 4": ("alive", "0"), "5 and 6": ("warm", "hot"), "6 and 7": ("hot", "alive"), "7 and 8": ("alive", "five")}


def failures():
    yield "nothing", "", ()
    for name in PARTS:
        yield f"{name} open", name, ()
        yield f"{name} shorted", name, PARTS[name][:2]
    for name, ends in {"D3 to zero": ("0", "mid"), "D3 to ALIVE": ("mid", "alive")}.items():
        yield f"{name} open", name, ()
        yield f"{name} shorted", name, ends
    for name in ("U6 first half", "U6 second half"):
        yield f"{name} dead", name, ()
    for name, ends in LEGS.items():
        yield f"U6 legs {name} bridged", "", ends
    yield "Q3 open", "Q3", ()
    yield "Q3 shorted", "Q3", ("sensor", "far")
    yield "R39 open", "Q3", ()
    yield "U5 open", "U5", ()
    yield "U5 shorted", "U5", ("tool", "plus")
    yield "Q1 open", "Q1", ()
    yield "Q1 shorted", "Q1", ("minus", "0")
    yield "heater's wire broken", "heater", ()
    yield "heater's minus wire on zero", "", ("minus", "0")
    yield "sensor's pin on the 5 V beside it", "", ("sensor", "five")


def tried(case):
    """One failure: which steps show it, and when the heater stays on that should be off."""
    name, without, bridge = case
    at, clock = {}, 0.0
    for what, long in (("whole", .8), ("limit", OPEN_IN), ("back", BACK_IN), ("still", OPEN_IN), ("pulse", PULSE), ("rest", .01), ("again", BACK_IN), ("heat", SETTLED), ("told off", .1),
                       ("on 1", .4), ("hangs, pin high", OPEN_IN), ("on 2", .5), ("hangs, pin low", OPEN_IN), ("on 3", .5), ("too hot", OPEN_IN)):
        at[what] = (clock, clock + long)
        clock += long
    during = lambda *whats: "(" + " || ".join(f"(time > {at[w][0]} && time < {at[w][1]})" for w in whats) + ")"
    heat = during("pulse", "heat", "on 1", "hangs, pin high", "on 2", "hangs, pin low", "on 3", "too hot")          # when it hangs it leaves U5 on: the worse case
    pull = lambda out, plus, minus: f"B{out}pull {out} 0 I = 0.012 * tanh(V({out}) / 0.72) * (0.5 + 0.5 * tanh((V({minus}) - V({plus})) / 0.002))"
    lines = ["heater and what holds Q1", "Vfive five 0 5", "Vthree three 0 3.3", "Vtool tool 0 24",
             f"Bbeat beat 0 V = {during('still', 'pulse', 'rest', 'hangs, pin high')} ? 3.3 : ({during('hangs, pin low')} ? 0 : 3.3 * (sin(6.2831853 * time * {BEATS[0]}) > 0))", "Rpin beat pin 60",
             f"Bsensor sensor 0 I = V(sensor) / ({during('too hot')} ? 40 : 110)", "Cgate gate 0 4n", f"Rfar far 0 {LIKE_HOT}", ".model small D(IS=1e-12 N=1.7 RS=2 CJO=2p)"]
    lines += [f"Rnode{i} {node} 0 1e9" for i, node in enumerate(("alive", "warm", "hot", "least", "read"))]
    lines += [f"{n} {a} {b} {v}" for n, (a, b, v) in PARTS.items() if n != without]
    lines += [f"D{i} {a} {b} small" for i, (n, a, b) in enumerate((("D3 to zero", "0", "mid"), ("D3 to ALIVE", "mid", "alive"))) if n != without]
    lines += [f"Rrest plus 0 {REST}", f"Rdown minus wire {READ[0]}", f"Rread wire 0 {READ[1]}", "Cread wire 0 100n", "Ramps sense amps 100k", "Camps amps 0 100n"]
    lines += [text for n, text in (("U6 first half", pull("gate", "alive", "least")), ("U6 second half", pull("alive", "warm", "hot")), ("Q3", f"Btest sensor 0 I = {during('limit')} ? V(sensor) / {LIKE_HOT} : 0"),
                                   ("U5", f"Bu5 tool plus I = (V(tool) - V(plus)) * ({heat} ? 60 : 1e-7)"), ("Q1", "Bq1 minus 0 I = V(minus) * (1e-9 + 125 * (1 + tanh((V(gate) - 2.5) / 0.1)))"), ("heater", "Rheater plus minus 5.3")) if n != without]
    lines += [f"Bsense sense 0 V = {heat} ? max(0, (V(plus) - V(minus)) / 5.3 * 1200 / 3900) : 0"] + [f"Rbridge {' '.join(bridge)} 0.02"] * bool(bridge)
    t, v = spice.run("\n".join(lines + [f".tran 50u {clock} 0 50u uic"]), ["gate", "read", "wire", "amps", "plus", "minus"])

    def end(what, node, over=.004):
        return v[node][(t > at[what][1] - min(over, (at[what][1] - at[what][0]) / 4)) & (t < at[what][1] - 1e-4)]

    window = lambda what: end(what, "read").min() > WINDOW[0] and end(what, "read").max() < WINDOW[1]
    steps = {1: window("whole"), 2: end("limit", "read").max() < FALLEN and end("limit", "wire").max() < FIRED, 3: window("back"), 4: end("still", "read").max() < FALLEN,
             5: abs(end("pulse", "wire", 2e-4).mean() - 24 * READ[1] / sum(READ)) < LIKE_24V,
             6: window("again") and end("heat", "wire").max() < CLOSED and AMPS[0] < end("heat", "amps").mean() < AMPS[1]}
    stays = [what for what in ("told off", "hangs, pin high", "hangs, pin low", "too hot") if without != "heater" and (end(what, "plus") - end(what, "minus")).max() / 5.3 > .1]
    return name, [step for step, ok in steps.items() if not ok], stays


def degrees(ohm):
    """What the sensor's table says for so many ohm, carried on past 300 degrees by its last step."""
    t = sorted(SENSOR)
    a, b = next(((a, b) for a, b in zip(t, t[1:]) if ohm >= SENSOR[b]), (t[-2], t[-1]))
    slope = (1 / (b + 273.15) - 1 / (a + 273.15)) / log(SENSOR[b] / SENSOR[a])
    return 1 / (1 / (a + 273.15) + slope * log(ohm / SENSOR[a])) - 273.15


def opens_at(three, low, high, pull, offset, bias):
    """The sensor's ohm at which the comparator says too hot."""
    limit = three * low / (low + high) + offset - bias * FILTER
    return pull * limit / (three - limit)


def main():
    bad = 0

    def line(ok, what, more):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<44}{more}")

    # ---- the beat
    needs = [f * LEAST[0] * a / (LEAST[0] * a + LEAST[1] * b) + OFFSET for f in FIVE for a in (.99, 1.01) for b in (.99, 1.01)]
    ends = [(rate, three, five, HOLD_C * c, STEP_C * s, d) for rate in BEATS for three, five in zip(THREE, FIVE) for c in (.7, 1.2) for s, d in ((.9, 1e-13), (1.1, 1e-11))]
    with side_by_side(8) as pool:
        found, broken = list(pool.map(beat, *zip(*ends))), list(pool.map(tried, failures()))
    low, late, gate = min(f[0] for f in found), max(f[1] for f in found), min(f[2] for f in found)
    line(low > 1.2 * max(needs), f"{BEATS[0]:.0f} to {BEATS[1]:.0f} beats a second hold Q1 on", f"{low:.2f} V, {max(needs):.2f} needed; {gate:.1f} V at its gate, which is on from 4.5 V")
    line(late < GONE_IN, "the firmware hangs, its pin high or low", f"Q1 is open after {late * 1000:.0f} ms at most; at 160 W the heater takes in {late * 160:.0f} J till then")

    # ---- too hot
    found = [degrees(opens_at(three, HOT_LOW * a, HOT_HIGH * b, PULL * c, o, i)) for three, a, b, c, o, i in product(THREE, (.99, 1.01), (.99, 1.01), (.99, 1.01), (-OFFSET, OFFSET), (0, BIAS))]
    usual = degrees(opens_at(3.3, HOT_LOW, HOT_HIGH, PULL, 0, 0))
    slope = (degrees(60.0) - degrees(66.0)) / 6 * 63
    least, most = min(found), max(found)
    line(least > WORKS_TO + 5, "too hot: Q1 opens by itself", f"at {usual:.0f} degrees on the sensor's scale, {least:.0f} to {most:.0f} with all tolerances")
    line(most + slope * SENSOR_OFF < NEVER_OVER, "  and the sensor wrong as well", f"{least - slope * SENSOR_OFF:.0f} to {most + slope * SENSOR_OFF:.0f} degrees in the metal; the firmware is off by as much")
    line(3.3 * 2 / (2 + PULL) < 3.3 * HOT_LOW / (HOT_LOW + HOT_HIGH), "the sensor's wires touch", "reads as too hot: Q1 opens")

    v = [(three * (LIKE_HOT * a) / (LIKE_HOT * a + PULL * b), three * HOT_LOW * c / (HOT_LOW * c + HOT_HIGH * d)) for three, a, b, c, d in product(THREE, (.99, 1.01), (.99, 1.01), (.99, 1.01), (.99, 1.01))]
    line(min(h - q for q, h in v) > 3 * OFFSET, "Q3 makes a cold sensor read too hot", f"{max(q for q, _ in v) * 1000:.0f} mV at most, too hot is under {min(h for _, h in v) * 1000:.0f}")

    # ---- can each switch be tried by itself?
    share = READ[1] / sum(READ)
    both_off = max(LEAKS * 1 / (1 / REST + 1 / sum(READ)) * share, 0)
    only_u5 = [u * share for u in LINE]
    line(min(only_u5) > 1.4 and max(only_u5) < 3.0 and both_off < .1, "only U5 on: the heater's minus wire reads", f"{min(only_u5):.2f} to {max(only_u5):.2f} V; {both_off:.2f} at most with both off. It shows that U5 closes, Q1 is open, the heater whole")
    amps = [u / (r + .03) for u, r in product(LINE, HEATER)]
    line(max(amps) < 9.0, "both on: the heater's amps", f"{min(amps):.1f} to {max(amps):.1f} A, read as {min(amps) / 3900 * 1200 * .82:.2f} to {max(amps) / 3900 * 1200 * 1.1:.2f} V; U5 is made for 9 A")
    warm = max(amps) ** 2
    line(warm * 22e-3 < 1.2 and warm * 6e-3 < .5, "heat in the switches, heater cold", f"U5 {warm * 22e-3:.2f} W, Q1 {warm * 6e-3:.2f} W, for the first seconds; a tenth to a fifth of it at 300 degrees")

    # ---- one part failed
    _, shown, stays = broken.pop(0)
    line(not shown and not stays, "nothing failed: the six steps", "all as they should be" if not shown else f"step {', '.join(map(str, shown))} says no")
    silent = [(name, stays) for name, shown, stays in broken if stays and not shown]
    line(not silent, f"{len(broken)} failures, one at a time", f"the steps show {sum(bool(s) for _, s, _ in broken)}; with the others the heater still goes off" if not silent else "")
    for name, stays in silent:
        print(f"        {name}: no step shows it, and the heater stays on ({', '.join(stays)})")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
