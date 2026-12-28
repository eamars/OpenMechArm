"""The clamp at the arm's foot: does it hold the 48 V line in a stop, does its trial at each start find it dead, and does its fuse open before its resistor burns?

Run:  python Hardware/boards/clamp/clamp.py          about a minute

A divider and a comparator against 2.5 V: above some 56.5 V they switch 6.8 ohm across the line, below some 54.6 V off again. No program is in it. For the trial a relay
on the control board joins two thin wires. That gives the comparator one push, whatever the relay does after, and the resistor takes 7 A for some milliseconds, which the T
board before it sees. The stops are those of sim/supply.py. Limits are those of the makers' sheets (TI LM2903B and LM4040C25, Infineon, Littelfuse 0997, Vishay RH50).
"""

import sys
from itertools import product
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "Hardware" / "boards"), str(REPO / "sim")]
import dynamics  # noqa: E402
import spice  # noqa: E402
import supply  # noqa: E402

OHM = 6.8                                                                   # the resistor, 5 %
TOP, BOTTOM = 100e3 + 110e3, 10e3                                           # the divider, 0.1 %
REF, TO_REF, BACK = 2.5, 4.7e3, 619e3                                       # V, 0.5 %; ohm from the reference to the comparator, and from its output back
ZENER, FEED = 12.0, 4.7e3                                                   # V, 5 %; ohm from the line, four of 4.7 k
FILTER, PUSH = 2.2e-9, 47e-9                                                # F
WIRE, INTO, BLEED = 10e3, 47e3, 499e3                                       # ohm in the trial's way
STORE = supply.ON_ARM - supply.CONVERTER                                    # F across the line on the arm
LET_GO, MODULE = supply.ALARM, supply.CLAMP_ON                              # V: the joints let go; the box's braking module begins
MELTS, FUSE_AMPS = 9.4, 3.0                                                 # A2s, A: Littelfuse 0997003
OPENS = ((2.0, 5.0), (3.5, .5), (6.0, .1))                                  # times its rating, s at most
HASTY = ((2.0, .15), (3.5, .08))                                            # the same, s at least
STANDS = ((250.0, 5.0), (600.0, 2.0))                                       # W, s: a 50 W resistor on metal
SEES, TOO_LONG = 3e-3, 20e-3                                                # s the T board needs to be sure of a current, three readings; and from when on it says "stuck"

PARTS = {"divider above": ("line", "x1", 100e3), "divider above, second": ("x1", "sense", 110e3), "divider below": ("sense", "0", BOTTOM), "to the comparator": ("ref", "plus", TO_REF),
         "back from its output": ("n", "plus", BACK), "pull-up": ("vcc", "n", 10e3), "base": ("n", "b", 22e3), "gate": ("c", "g", 100.0), "gate down": ("g", "0", 10e3), "reference's feed": ("vcc", "ref", 22e3), "base, up": ("b", "vcc", 10e3),
         "feed": ("dfeed", "vcc", FEED), "trial, out": ("vcc", "w1", WIRE), "trial, in": ("t", "t2", INTO), "trial, down": ("t", "0", BLEED), "resistor": ("fused", "hot", OHM)}
HOLDS = {"filter": ("sense", "0", FILTER), "push": ("t2", "sense", PUSH), "supply's": ("vcc", "0", 100e-9)}
FEED_BROKEN = {"open": 1.5 * FEED, "short": .5 * FEED}                      # one of its four: two and two side by side, in a row
WIRES = {"first": "w1", "second": "t"}


def netlist(source, seconds, trial=None, ref=1.0, div=1.0, zener=1.0, offset=0.0, ohm=1.0, vth=3.3, broken=(), extra=(), step=2e-6):
    """broken = (a part's name, "open" or "short"); trial = (closes at, opens at)"""
    rows = ["clamp", *source, f"Cline line lx {STORE}", "Rline lx 0 0.03", "Lres hot d 3u", ".model big D(IS=1e-9 RS=.02 CJO=300p)",
            ".model small D(IS=1e-14 RS=1)", "Dz 0 vcc z12", "Rquiet vcc 0 20k", f".model z12 D(IS=1e-14 BV={ZENER * zener} RS=8)",
            "Dref 0 ref z25", f".model z25 D(IS=1e-14 BV={REF * ref - .001} IBV=1e-4 NBV=.01 RS=.5)",
            f"Bcmp cmp 0 V = (v(sense) - v(plus) + {offset} > 0) && (v(vcc) > 2) ? 1 : 0", "Rcmp cmp cmpd 1k", "Ccmp cmpd 0 1n", "Sout n 0 cmpd 0 oc", ".model oc SW(VT=.5 VH=.1 RON=150 ROFF=1e8)",
            "Qup c b vcc pnp", ".model pnp PNP(IS=1e-14 BF=120 TF=.4n TR=50n CJE=8p CJC=5p)",
            "Mq d g 0 fet", f".model fet VDMOS(Vto={vth} Kp=120 Rd=1.5m Rs=1m Rg=1.5 Cgdmax=2n Cgdmin=60p Cgs=7n Cjo=1.5n Is=1e-10 Rb=5m)", "Rleak c 0 1e7"]
    for name, (a, b, value) in PARTS.items():
        value *= {"divider above": div, "divider above, second": div, "divider below": 1 / div, "resistor": ohm}.get(name, 1.0)
        value = (FEED_BROKEN if name == "feed" else {"open": 1e9, "short": 1e-2})[broken[1]] if broken and broken[0] == name else value
        rows.append(f"R{name.replace(' ', '').replace(',', '').replace(chr(39), '')} {a} {b} {value}")
    for name, (a, b, value) in HOLDS.items():
        if broken and broken[0] == name:
            rows.append(f"Rx{name[:4]} {a} {b} {1e9 if broken[1] == 'open' else .01}")
        else:
            rows.append(f"C{name[:4]} {a} {b} {value}")
    for name, open_, short in (("transistor", "Rgx g 0 .001", "Rdx d 0 .003"), ("comparator", "Rnx n vcc 1", "Rnx n 0 1"), ("driver", "Rcx c 0 1", "Rcx c vcc 1"), ("reference", "Rrx ref vcc 1", "Rrx ref 0 1")):
        if broken and broken[0] == name:
            rows.append(open_ if broken[1] == "open" else short)
    for name, whole, open_, short in (("one of two Zeners", "Dz2 0 vcc z12", "", "Rz2 vcc 0 .01"), ("feed's diode", "Dfeed line dfeed small", "Rdf line dfeed 1e9", "Rdf line dfeed .01"),
                                      ("resistor's diode", "Dback d fused big", "", "Rback d fused .01"), ("fuse", "Rfuse line fused .034", "Rfuse line fused 1e9", "Rfuse line fused .001")):
        rows.append((open_ if broken[1] == "open" else short) if broken and broken[0] == name else whole)
    if broken and broken[0].endswith(" wire"):
        rows.append(f"Rtouch {WIRES[broken[0].split()[0]]} {broken[1]} 1")
    if trial:
        rows += [f"Vk k 0 PWL(0 0 {trial[0]} 0 {trial[0] + 1e-5} 1 {trial[1]} 1 {trial[1] + 1e-5} 0)", "Skey w1 t k 0 key", ".model key SW(VT=.5 VH=.1 RON=30 ROFF=1e8)"]
    else:
        rows.append("Rkey w1 t 1e8")
    return "\n".join(rows + list(extra) + [f".tran {step} {seconds} 0 {step * 5}"])


def box(volts=48.0, ohm=.1):
    """The power box behind its diode, with the trunk."""
    return [f"Vbox s 0 {volts}", "Dbox s s2 or", ".model or D(IS=1e-6 RS=1m N=.6)", f"Rtrunk s2 line {ohm}", "Iarm line 0 .6"]


def runs(*a, **k):
    t, v = spice.run(netlist(*a, **k), ["line", "d", "g", "vcc", "fused", "hot"])
    amps = (v["fused"] - v["hot"]) / (OHM * k.get("ohm", 1.0)) if not (k.get("broken") and k["broken"][0] == "resistor") else (v["line"] - v["fused"]) / .034
    return t, v["line"], amps, v


def on_for(t, amps, least=3.0):
    return float(np.trapezoid((amps > least).astype(float), t))


def opens_after(amps):
    """s at most until the fuse is open, between the sheet's points."""
    x = amps / FUSE_AMPS
    if x < OPENS[0][0]:
        return np.inf
    a, s = np.log([p[0] for p in OPENS]), np.log([p[1] for p in OPENS])
    return float(np.exp(np.interp(np.log(x), a, s)))


def tires(t, amps):
    """The share of the fuse's shortest life that a current uses up: 1 = by the sheet it may open."""
    a, s = np.log([p[0] for p in HASTY]), np.log([p[1] for p in HASTY])
    x = np.maximum(amps / FUSE_AMPS, 1e-3)
    return float(np.trapezoid(np.where(x < 1.35, 0, np.exp(-np.interp(np.log(x), a, s))), t))


def stands(watts):
    a, s = np.log([p[0] for p in STANDS]), np.log([p[1] for p in STANDS])
    return float(np.exp(np.interp(np.log(watts), a, s))) if watts > STANDS[0][0] else 1250.0 / watts


def main():
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {text}", flush=True)

    # where it switches: a slow ramp, every part at the bad end
    ramp = ["Vramp r 0 PWL(0 48 .02 48 .08 60 .14 48)", "Rramp r line 1"]
    ons, offs = [], []
    for ref, div, z, off in product((.995, 1.005), (.999, 1.001), (.95, 1.05), (-4e-3, 4e-3)):
        t, line, amps, _ = runs(ramp, .14, ref=ref, div=div, zener=z, offset=off, step=2e-5, extra=("Iarm line 0 .0",))
        on = np.flatnonzero(amps > 3)
        ons.append(np.interp(t[on[0]], [.02, .08], [48, 60]))
        after = on[t[on] > .08][-1]
        offs.append(np.interp(t[after], [.08, .14], [60, 48]))
    say(min(ons) > MODULE + 1 and max(ons) < LET_GO - 2, f"it switches on at {min(ons):.1f} to {max(ons):.1f} V: above the box's module at {MODULE:.0f}, below the joints' {LET_GO:.0f}")

    # the stops
    model, data, joints = dynamics.loaded_model()
    for name, key in (("the set limits", None), ("the joints' rated speed", "rated_speed")):
        speeds = [j["speed_limit"] if key is None else j["spec"][key] for j in joints]
        back, _, ts, ws, _ = supply.worst_stop(model, data, joints, speeds, True)
        ts, ws = np.asarray(ts), np.maximum(-np.asarray(ws), 0)
        keep = np.unique(np.linspace(0, len(ts) - 1, 60).astype(int))
        pwl = " ".join(f"{a + .02:.5f} {b:.1f}" for a, b in zip(ts[keep], ws[keep]))
        for plugged in (True, False):
            worst = (0, 0, 0, 0)
            for ref, div, ohm in ((1.005, 1.001, 1.05), (.995, .999, .95)):
                src = [*(box() if plugged else ["Vup u 0 48", "Dup u line or", ".model or D(IS=1e-6 RS=1m N=.6)", "Iarm line 0 .1"]), f"Vp p 0 PWL(0 0 .0199 0 {pwl} {ts[-1] + .021:.5f} 0)", "Bback 0 line I = v(p) / max(v(line), 20)"]
                t, line, amps, v = runs(src, float(ts[-1]) + .08, ref=ref, div=div, ohm=ohm, step=5e-6)
                worst = max(worst[0], line.max()), max(worst[1], np.trapezoid(amps ** 2, t)), max(worst[2], np.trapezoid(np.where(v["g"] > 1, v["d"], 0) * np.maximum(amps, 0), t)), max(worst[3], tires(t, amps))
            say(worst[0] < LET_GO - .5 and worst[1] < .8 * MELTS and worst[3] < .95, f"a stop from {name}, {back:.0f} J, on this clamp alone{'' if plugged else ', the trunk unplugged'}: {worst[0]:.1f} V at most; "
                f"{worst[1]:.1f} A²s, {worst[1] / MELTS * 100:.0f} % of what melts the fuse, {worst[3] * 100:.0f} % by its shortest times; {worst[2]:.1f} J in the transistor")

    # the trial
    lasts = []
    for volts, ref, ohm in product((45.0, 48.0, 52.0), (.995, 1.005), (.95, 1.05)):
        t, line, amps, _ = runs(box(volts), .25, trial=(.1, .15), ref=ref, ohm=ohm, step=1e-5)
        lasts.append(on_for(t, amps))
    say(min(lasts) > SEES and max(lasts) < TOO_LONG, f"its trial, 45 to 52 V: {min(lasts) * 1e3:.1f} to {max(lasts) * 1e3:.1f} ms of current; the T board asks for {SEES * 1e3:.0f} to {TOO_LONG * 1e3:.0f}")
    t, line, amps, _ = runs(box(), 1.0, trial=(.1, 5.0), step=2e-5)
    say(on_for(t, amps) < TOO_LONG, f"the trial's relay stuck shut: one push of {on_for(t, amps) * 1e3:.1f} ms, no more")

    # stuck on
    worst = []
    for volts, ohm in product((46.5, 48.0, 50.0), (.95, 1.0, 1.05)):
        amps = volts / (OHM * ohm + .1)
        watts, s = amps ** 2 * OHM * ohm, opens_after(amps)
        worst.append((s / stands(watts), amps, watts, s))
    share, amps, watts, s = max(worst)
    say(share < 1, f"stuck on: {min(w[1] for w in worst):.1f} to {max(w[1] for w in worst):.1f} A; at worst the fuse opens within {s:.1f} s, {watts * s:.0f} J into a resistor that stands {watts:.0f} W for {stands(watts):.1f} s")

    # plugged in and switched on
    pushes = []
    for rise in (1e-6, 1e-3, 3e-2):
        t, line, amps, v = runs([f"Vup u 0 PWL(0 0 .001 0 {.001 + rise} 48)", "Rup u line .1"], .1, step=5e-6)
        pushes.append((on_for(t, amps, .5), rise))
    say(max(p[0] for p in pushes) < 5e-3, f"the 48 V come in 1 µs, 1 ms and 30 ms: it conducts for {', '.join(f'{p[0] * 1e3:.2f}' for p in pushes)} ms, and then stands by")

    # one part broken at a time
    silent, told = [], {}
    ways = [*product((*PARTS, *HOLDS, "transistor", "comparator", "driver", "reference", "one of two Zeners", "feed's diode", "resistor's diode", "fuse"), ("open", "short")), *product(("first wire", "second wire"), ("0", "line"))]
    for name, how in ways:
        t, line, amps, _ = runs(box(), .25, trial=(.1, .15), broken=(name, how), step=2e-5)
        still = on_for(t[t < .095], amps[t < .095]) > .04
        tried = SEES < on_for(t[t > .099], amps[t > .099]) < TOO_LONG
        src = [*box(), "Vp p 0 PWL(0 0 .02 0 .0201 409 .2 0)", "Bback 0 line I = v(p) / max(v(line), 20)"]
        t, line, amps, _ = runs(src, .2, broken=(name, how), step=2e-5)
        holds = line.max() < LET_GO
        told[name, how] = "stuck on, seen and fused" if still else "found by the trial" if not tried else "still holds" if holds else "SILENT"
        if told[name, how] == "SILENT":
            silent.append(f"{name}, {how} ({line.max():.0f} V)")
    say(not silent, f"each part open, then shorted, each of the trial's wires on zero and on 48 V, {len(told)} ways: " + "; ".join(f"{sum(v == k for v in told.values())} {k}" for k in ("still holds", "found by the trial", "stuck on, seen and fused")) + (f". Not so: {'; '.join(silent)}" if silent else ""))
    if "-v" in sys.argv:
        print("\n".join(f"        {n}, {h}: {k}" for (n, h), k in told.items()))
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(1 if main() else 0)
