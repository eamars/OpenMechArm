"""Is the control side joined to the arm? Does the circuit that asks this see every way it can happen, and does the test at each start find a dead one?

Run:  python Hardware/boards/control/zeros.py          some seconds

The control side's zero is tied to nothing (ADR-001). An earthed monitor on the Jetson, or a camera wire rubbed through to the metal, joins it to the
power side's zero. The watch looks for that: a pin swings a point between 0.8 and 2.5 V through 1 MOhm, three resistors of 499 kOhm lead from that
point across the gap to the power side's zero, and a follower gives it to the watch's converter. Nothing joined: no current comes back, the swing is
whole. Joined: a quarter of it is missing. A small relay that light switches (KAQY214A, 400 V) joins the two sides through two resistors of 100 kOhm for the test.

A power brick without an earth pin lets its minus ride on up to half the mains, through a capacitor of a few nF: that hum lies on top and is taken
off by averaging over whole periods.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spice  # noqa: E402

PIN, BIAS, ACROSS, TEST = 1e6, 2e6, 3 * 499e3, 2 * 100e3    # ohm
HOLD = 1e-6                                 # F at the point: keeps the hum small
EACH, LOOK = 2.5, 0.1                       # s the pin stands at each level; the mean is taken over the last LOOK: five periods of the mains
FULL = 3.3 / 2                              # V of swing with nothing joined
FREE = (0.93, 1.05)                         # of FULL: outside of this the watch says "joined, or broken"
WORST_BRICK = 4.7e-9                        # F between mains and minus. More would leak above the 0.25 mA such a brick may (IEC 62368-1)
PARTS = {"pin": ("t", "m", PIN), "bias up": ("v3", "m", BIAS), "bias down": ("m", "0", BIAS), "across": ("m", "pz", ACROSS)}


def swing(joined=None, volts=0.0, brick=WORST_BRICK, test=False, broken=None, tolerance=1.0, leak=20e6):
    """What the watch works out, as a share of the full swing; and the highest voltage between the two zeros.
    joined = ohm between the zeros, volts = where on the control side it touches."""
    rows = ["two zeros", f"Vt t 0 PWL(0 0 {EACH} 0 {EACH + 1e-5} 3.3 {2 * EACH} 3.3)", "V3 v3 0 3.3", f"Vmains live pz SIN(0 {230 * 2 ** .5 * 1.06} 50)",
            f"Cbrick live 0 {brick or 1e-15}", f"Rleak pz 0 {leak}", "Dup m v3 clamp", "Ddown 0 m clamp", ".model clamp D(IS=1e-15)"]
    for name, (a, b, ohm) in PARTS.items():
        ohm *= tolerance if name in ("pin", "bias down") else 1 / tolerance
        rows.append(f"R{name.replace(' ', '')} {a} {b} {ohm if not broken or broken[0] != name else {'open': 1e12, 'short': .01}[broken[1]]}")
    if broken != ("hold", "open"):
        rows.append(f"Chold m 0 {HOLD}" if broken != ("hold", "short") else "Rhold m 0 0.01")
    if joined is not None:
        rows += [f"Vat at 0 {volts}", f"Rjoin at pz {max(joined, .01)}"]
    if test and broken != ("relay", "open") or broken == ("relay", "short"):
        rows.append(f"Rtest 0 pz {TEST}")
    t, v = spice.run("\n".join(rows + [f".tran 1m {2 * EACH} 0 1m"]), ["m", "pz"])
    even = np.arange(0, 2 * EACH, 2e-4)
    seen = np.clip(np.interp(even, t, v["m"]), 0, 3.3)
    if broken == ("follower", "dead"):
        seen = np.zeros_like(seen)
    low, high = (seen[(even > end - LOOK) & (even <= end - 1e-3)].mean() for end in (EACH, 2 * EACH))
    return (high - low) / FULL, np.abs(v["pz"]).max()


def main():
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {text}")

    fine = lambda s: FREE[0] < s < FREE[1]
    free = [swing(brick=b, tolerance=x, leak=k) for b in (0.0, 1e-9, WORST_BRICK) for x in (.99, 1.01) for k in (20e6, 1e12)]
    say(all(fine(s) for s, _ in free), f"nothing joined, a brick with 0 to {WORST_BRICK * 1e9:.1f} nF to the mains, resistors 1 % off, 20 MOhm of dirt: "
        f"{min(s for s, _ in free):.2f} to {max(s for s, _ in free):.2f} of the full swing; the watch asks for {FREE[0]} to {FREE[1]}")
    say(max(u for _, u in free) < 400, f"the two zeros ride up to {max(u for _, u in free):.0f} V apart then: under the relay's 400, and {max(u for _, u in free) / 3:.0f} V on each of three resistors that stand 200")
    for name, volts in (("its zero", 0.0), ("its 3.3 V", 3.3), ("its 5 V", 5.0), ("the Jetson's 20 V", 20.0), ("its zero, by a wire that carries the arm's 48 V", -48.0)):
        got = [swing(joined=0.0, volts=volts, brick=b, tolerance=x)[0] for b in (0.0, WORST_BRICK) for x in (.99, 1.01)]
        say(not any(map(fine, got)), f"joined by {name}: {min(got):.2f} to {max(got):.2f}, seen")
    seen = [ohm for ohm in np.geomspace(1e3, 1e8, 26) if not any(fine(swing(joined=ohm, brick=b, tolerance=x)[0]) for b in (0.0, WORST_BRICK) for x in (.99, 1.01))]
    say(max(seen) > 1e5, f"a poor contact is seen up to {max(seen) / 1e6:.1f} MOhm")
    say(not any(fine(swing(test=True, brick=b, tolerance=x)[0]) for b in (0.0, WORST_BRICK) for x in (.99, 1.01)), "the relay's 200 kOhm, for the test at every start: seen")
    silent = []
    for part in [(n, how) for n in (*PARTS, "hold", "relay") for how in ("open", "short")] + [("follower", "dead")]:
        for brick in (0.0, WORST_BRICK):
            quiet, tested, real = (fine(swing(broken=part, brick=brick, **k)[0]) for k in ({}, {"test": True}, {"joined": 0.0}))
            passes_start = quiet and not tested             # the start test lets the arm go on
            if passes_start and real:
                silent.append(f"{part[0]} {part[1]}")
    say(not silent, "each part open, then shorted: either the arm does not start, or a real join is still seen" + (f". Not so: {', '.join(sorted(set(silent)))}" if silent else ""))
    print(f"        one answer every {2 * EACH:.0f} s; 60 V between the zeros send {60 / ACROSS * 1e6:.0f} uA across")
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(1 if main() else 0)
