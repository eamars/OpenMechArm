"""What reaches the T board's own supply when the 48 V line misbehaves?

Run:  python Hardware/boards/t-board/line.py          some seconds

From the trunk's screws a fuse (1 A), then a diode that lets nothing back (M7), a 22 uF capacitor and two ceramic ones, then the supply part
(LM5164), which breaks above 100 V. Tried: the board plugged onto a live line, near the power box and at the arm's end; the line jumping
to 60 V, where the joints alarm, and to 76 V, the highest if a gear passed only half its torque and nothing burnt it off; plus and minus
changed over. The parts at the ends of what they may be. Assumed: 0.8 uH a metre for the pair; inside the big capacitor 0.3 to 12 ohm,
as its sheet allows about 8.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spice  # noqa: E402

STANDS, BACK = 100.0, 1000.0                # V: LM5164 at the very most; M7 the wrong way
MARGIN = .9                                 # of it, used at most
WIRE_L, WIRE_R = .8e-6, 2 * 13.6e-3         # H and ohm a metre of the pair, 16 AWG
FUSE_R, FUSE_MELTS = .2, .6                 # ohm, A2s: Littelfuse 0451 001, 1 A, 125 V


def tried(volts, metres, inside, big):
    """Highest and lowest voltage behind the diode, the most across the diode the wrong way, and what the fuse takes, A2s."""
    text = f"""the T board on the 48 V line
Vline line 0 {volts}
Rwire line a {WIRE_R * metres + .01}
Lwire a post {WIRE_L * metres}
Rfuse post k {FUSE_R}
Done k in oneway
Rbig in big {inside}
Cbig big 0 {big}
Rcer in cer 10m
Ccer cer 0 {4.4e-6 * .35}
Bload in 0 I = V(in) > 6 ? 3.6 / V(in) : 0
.model oneway D(IS=1e-9 N=1.8 RS=.05 BV=1000 CJO=15p)
.tran 50n 3m 0 50n uic"""
    t, v = spice.run(text, ["in", "post", "k"])
    amps = (v["post"] - v["k"]) / FUSE_R
    return v["in"].max(), v["in"].min(), (v["in"] - v["k"]).max(), np.trapezoid(amps ** 2, t)


def main():
    bad = 0
    print("  Highest voltage at the supply part, and the fuse's rush as a share of what melts it:")
    for what, volts in (("plugged onto a live 48 V line", 48), ("the same at 54 V", 54), ("the line jumps to 60 V", "PWL(0 48 1m 48 1.01m 60)"),
                        ("the line jumps to 76 V", "PWL(0 48 1m 48 1.01m 76)"), ("plus and minus changed over, 54 V", -54)):
        found = [tried(volts, metres, inside, big) for metres in (.3, 3.5) for inside in (.3, 2.0, 12.0) for big in (17.6e-6, 26.4e-6)]
        high, low, back, melts = max(f[0] for f in found), min(f[1] for f in found), max(f[2] for f in found), max(f[3] for f in found) / FUSE_MELTS
        ok = high < MARGIN * STANDS and back < MARGIN * BACK and low > -.3 and melts < .5
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<36}{high:5.0f} V of {STANDS:.0f}, {melts * 100:3.0f} %" + (f"; the diode holds back {back:.0f} V of {BACK:.0f}" if back > 20 else ""))
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
