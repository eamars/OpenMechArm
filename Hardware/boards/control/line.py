"""What reaches the control board's own supply when it is plugged in live, or the wrong way round?

Run:  python Hardware/boards/control/line.py          some seconds

From the plug a fuse (1 A), then a diode that lets nothing back (SS310), a 22 uF capacitor and a ceramic one, then the supply part (AP63205),
which breaks above 35 V. Tried: plugged onto a live brick of 9 to 21 V; plus and minus changed over; the parts at the ends of what they may
be. Assumed: 0.8 uH a metre for the cable, 0.2 to 4 m of it; inside the big capacitor 0.3 to 4 ohm.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spice  # noqa: E402

STANDS, BACK = 35.0, 100.0                  # V: AP63205 at the very most; SS310 the wrong way
MARGIN = .9                                 # of it, used at most
WIRE_L, WIRE_R = .8e-6, 2 * 53e-3           # H and ohm a metre of the pair, 22 AWG
FUSE_R, FUSE_MELTS = .2, .6                 # ohm, A2s: Littelfuse 0451 001, 1 A, 125 V
LOAD = 6.0                                  # W the board takes at most


def tried(volts, metres, inside, big):
    """Highest and lowest voltage behind the diode, the most across the diode the wrong way, and what the fuse takes, A2s."""
    text = f"""the control board on its brick
Vline line 0 {volts}
Rwire line a {WIRE_R * metres + .01}
Lwire a post {WIRE_L * metres}
Rfuse post k {FUSE_R}
Done k in oneway
Rbig in big {inside}
Cbig big 0 {big}
Rcer in cer 10m
Ccer cer 0 5u
Bload in 0 I = V(in) > 4 ? {LOAD} / V(in) : 0
.model oneway D(IS=1e-6 N=1.05 RS=.08 BV=110 CJO=200p)
.tran 50n 3m 0 50n uic"""
    t, v = spice.run(text, ["in", "post", "k"])
    amps = (v["post"] - v["k"]) / FUSE_R
    return v["in"].max(), v["in"].min(), (v["in"] - v["k"]).max(), np.trapezoid(amps ** 2, t)


def main():
    bad = 0
    print("  Highest voltage at the supply part, and the fuse's rush as a share of what melts it:")
    for what, volts in (("plugged onto a live 9 V", 9), ("the same at 19 V", 19), ("the same at 21 V", 21), ("plus and minus changed over, 21 V", -21)):
        found = [tried(volts, metres, inside, big) for metres in (.2, 1.5, 4.0) for inside in (.3, 1.0, 4.0) for big in (17.6e-6, 26.4e-6)]
        high, low, back, melts = max(f[0] for f in found), min(f[1] for f in found), max(f[2] for f in found), max(f[3] for f in found) / FUSE_MELTS
        ok = high < MARGIN * STANDS and back < MARGIN * BACK and low > -.3 and melts < .5
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<36}{high:5.1f} V of {STANDS:.0f}, {melts * 100:3.0f} %" + (f"; the diode holds back {back:.0f} V of {BACK:.0f}" if volts < 0 else ""))
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
