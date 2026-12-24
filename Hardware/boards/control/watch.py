"""The watch's sign of life: does the circuit that turns a changing pin into "the gates may open" shut them in time, whatever breaks?

Run:  python Hardware/boards/control/watch.py          some seconds

The watch's pin goes through a capacitor and two diodes, which pump a second capacitor up as long as the pin changes; a resistor empties it, and
a Schmitt inverter (SN74LVC1G14, TI's limits at 3 V, scaled to 3.3) reads it. Its output low = open. Then one OR gate a line (SN74LVC1G332):
the first processor's data, its own "no", the watch's "no"; any "no" keeps the line at rest. Tried with the parts at both ends of their
tolerance, the pin stopping at high and at low, and each part broken in turn.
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
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
