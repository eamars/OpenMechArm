"""The watch's sign of life: does the circuit that turns a changing pin into "the gates may open" shut them in time, whatever breaks? And its other two outputs.

Run:  python Hardware/boards/control/watch.py          some seconds

The watch's pin goes through a capacitor and two diodes, which pump a second capacitor up as long as the pin changes; a resistor empties it, and
a Schmitt inverter (SN74LVC1G14, TI's limits at 3 V, scaled to 3.3) reads it. Its output low = open. Then one OR gate a line (SN74LVC1G332):
the first processor's data, its own "no", the watch's "no"; any "no" keeps the line at rest. Tried with the parts at both ends of their
tolerance, the pin stopping at high and at low, and each part broken in turn.

The hot tool's contact hangs on the same circuit once more, on a pin of its own, with the same values: what is tried here holds for it too.
The clamp's trial is one pulse for each time its pin goes up: 1 uF into 47 kOhm, read by the same kind of inverter through 10 kOhm, which lights
the relay's lamp. The clamp's own circuit makes one push of it.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spice  # noqa: E402

CHANGES = 125e-6                            # s between two changes of the pin, made by the watch's main loop, never by a timer
PUMP, HOLD, EMPTY = 10e-9, 10e-9, 150e3     # F, F, ohm. A larger pump keeps feeding after the pin has stopped at high
OPENS, SHUTS = (1.5 * 1.1, 1.87 * 1.1), (0.84 * 1.1, 1.16 * 1.1)      # V: where the inverter turns over, going up and going down
STOPS = 20e-3                               # s: when the watch falls silent
EDGE, LEAK = (.5e-6, 1.1e-6), 47e3          # F, ohm of the trial: 1 uF of size 0402 loses up to half of it at 3.3 V and with warmth
PULSE, AGAIN = (15e-3, 100e-3), .3          # s: long enough for the clamp's 47 nF behind 57 kOhm, and over before the next. The pin rests this long between two
SLOWEST, PAUSE = 4e-3, 500e-6               # s: the gates are shut this long after it at most; a pause of the main loop that must not shut them


def pumped(pause=0.0, ends_high=True, hold=1.0, broken=None, drive=3.3):
    """The voltage the inverter reads. broken = (part, "open" or "short")."""
    change, now, level = [(0.0, 0.0)], 0.0, 0
    while now < STOPS or level != int(ends_high):
        now += CHANGES + (pause if pause and abs(now - STOPS / 2) < CHANGES / 2 else 0.0)
        change += [(now, level * drive), (now + 1e-8, (1 - level) * drive)]
        level = 1 - level
    ohms = {"open": 1e12, "short": 0.01}
    part = lambda name, card, a, b: card if not broken or broken[0] != name else f"R{name} {a} {b} {ohms[broken[1]]}"
    text = "\n".join(["sign of life", "Vpin pin 0 PWL(" + " ".join(f"{t:.9g} {v:.4g}" for t, v in change) + ")", "Rpin pin a 100",
                      part("pump", f"Cpump a b {PUMP * hold}", "a", "b"), part("diode1", "Dlow 0 b schottky", "0", "b"), part("diode2", "Dhigh b hold schottky", "b", "hold"),
                      part("hold", f"Chold hold 0 {HOLD * hold}", "hold", "0"), part("empty", f"Rempty hold 0 {EMPTY * hold}", "hold", "0"),
                      ".model schottky D(IS=1e-7 N=1.05 RS=5 CJO=10p)", f".tran 5u {STOPS + 12e-3:.6g} 0 5u"])
    t, v = spice.run(text, ["hold"])
    return t, v["hold"], change[-1][0]


def trial(c, change, seconds):
    """The voltage the trial's inverter reads; change = the pin over time."""
    t, v = spice.run("\n".join(["the clamp's trial", "Vpin pin 0 PWL(" + " ".join(f"{s:.9g} {u:.4g}" for s, u in change) + ")", f"Cedge pin e {c}", f"Rleak e 0 {LEAK}", "Rread e r 10k", "Cin r 0 5p",
                                "Dlow 0 r clamp", "Dhigh r v3 clamp", "V3 v3 0 3.3", ".model clamp D(IS=1e-14)", f".tran 50u {seconds} 0 50u"]), ["r"])
    return t, v["r"]


def main():
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {text}")

    shut = []
    for hold in (.94, 1.06):                    # capacitors 5 % (C0G), resistor 1 %
        for ends_high in (True, False):
            t, v, last = pumped(ends_high=ends_high, hold=hold)
            running = v[(t > 5e-3) & (t < STOPS)]
            if ends_high:
                say(running.max() > max(OPENS) and running.min() > max(SHUTS), f"runs, parts at their {'lowest' if hold < 1 else 'highest'}: {running.min():.2f} to {running.max():.2f} V; "
                    f"{max(OPENS):.2f} open the gates for sure, and they stay open above {max(SHUTS):.2f}")
            shut += [np.interp(-level, -v[t > last], t[t > last] - last) for level in SHUTS]
    say(max(shut) < SLOWEST, f"falls silent at high or at low: the gates are shut {min(shut) * 1e3:.1f} to {max(shut) * 1e3:.1f} ms later")
    t, v, _ = pumped(pause=PAUSE, hold=.94)
    low = v[(t > 5e-3) & (t < STOPS)].min()
    say(low > max(SHUTS), f"the main loop pauses {PAUSE * 1e3:.1f} ms: {low:.2f} V, still open above {max(SHUTS):.2f}")
    print("  Each part broken in turn, the watch silent at high and at low:")
    for part in ("pump", "diode1", "diode2", "hold", "empty"):
        for how in ("open", "short"):
            left = {}
            for ends_high in (True, False):
                t, v, last = pumped(ends_high=ends_high, broken=(part, how))
                left[ends_high] = np.interp(last + 10e-3, t, v) > min(SHUTS)
            t, v, _ = pumped(broken=(part, how))
            running = v[(t > 5e-3) & (t < STOPS)]
            works = running.max() > max(OPENS) and running.min() > max(SHUTS)
            stuck = [n for n, k in (("high", True), ("low", False)) if left[k]]
            print(f"        {part} {how}: " + (f"STAYS OPEN when the pin stops at {' or '.join(stuck)}" + ("" if works else ", and flutters while it runs") if stuck else "still shuts" if works else "never opens"))
    lit = []
    for c in EDGE:
        for low in SHUTS:
            t, v = trial(c, [(0, 0), (.1, 0), (.1 + 1e-7, 3.3), (.1 + AGAIN, 3.3), (.1 + AGAIN + 1e-7, 0), (.1 + 2 * AGAIN, 0), (.1 + 2 * AGAIN + 1e-7, 3.3)], .1 + 3 * AGAIN)
            on = np.zeros(len(v), bool)
            for i in range(1, len(v)):
                on[i] = v[i] > (low if on[i - 1] else max(OPENS))
            starts = np.flatnonzero(on[1:] & ~on[:-1]); ends = np.flatnonzero(~on[1:] & on[:-1])
            lit.append([t[b] - t[a] for a, b in zip(starts, ends)])
    say(all(len(x) == 2 for x in lit) and PULSE[0] < min(map(min, lit)) and max(map(max, lit)) < PULSE[1], f"the clamp's trial: the pin goes up twice, two pulses of {min(map(min, lit)) * 1e3:.0f} to {max(map(max, lit)) * 1e3:.0f} ms; held up or down it gives no more")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
