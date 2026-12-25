"""What does a slip ring in the wrist camera's USB line cost? The sum of ADR-001 (usb-line.py) with rings put into the line.

Run:  python docs/developments_plans/ADR-004-slip_rings/usb-ring.py          a few seconds

Moflon publishes no loss and no impedance for any ring, so a ring is taken as a short stretch of pair that does not fit the line, with some
capacitance at each end. Two guesses stand for it. "made for USB": 50 mm of 100 ohm, 1 pF at each end. "plain rings": 80 mm of 150 ohm, 3 pF at
each end, which is two neighbouring signal rings with their brushes and straight leads. Both are assumed; a ring on the bench replaces them.
Printed: how high the signal still stands in the middle of the worst bit, against the 150 mV that USB 2.0 asks, with the Jetson behind the base.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("usb_line", HERE.parent / "ADR-001-hardware_stack" / "usb-line.py")
usb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usb)

RINGS = {"made for USB": (100.0, 0.050, 1e-12), "plain rings": (150.0, 0.080, 3e-12)}       # ohm, metres, farad at each end
PLACES = ((), ("J6",), ("J4", "J6"), ("J1", "J4", "J6"))


def ring(ohm, long, farad):
    return [usb.across(farad), usb.line(ohm, 3.0, 0.3, 2.0, 0.01, long), usb.across(farad)]


def high(parts, at, kind):
    """mV at the camera with rings at these joints. The cable is cut in two by a ring at J1, the loose pair in three by rings at J4 and J6."""
    wire, farad, sent = {"good": (0.32, 5e-12, 400.0), "poor": (0.255, 8e-12, 360.0)}[parts]
    near, pair = usb.lengths()
    near += usb.LEAD
    one = ring(*RINGS[kind])
    cable = lambda metres: usb.line(90, 2.3, wire, 1.5, 0.002, metres)
    loose = lambda metres: usb.line(95, 1.7, 0.42, 1.8, 0.001, metres)
    way = [usb.across(farad)]
    way += [cable(0.5), *one, cable(near - 0.5)] if "J1" in at else [cable(near)]       # J1's bore is about half a metre from the Jetson
    way += [usb.across(1e-12)]                                                          # the plug at the forearm
    cuts = [0.26] * ("J4" in at) + [pair - 0.20] * ("J6" in at)                         # metres of loose pair before each ring (wire list)
    done = 0.0
    for cut in cuts:
        way += [loose(cut - done), *one]
        done = cut
    way += [loose(pair - done), usb.across(1e-12), usb.across(farad)]
    return usb.eye(*way, sent_mv=sent)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{'rings at':<14}{'ring':<14}{'good parts':>12}{'poor parts':>12}   of {usb.ASKED:.0f} mV asked")
    for at in PLACES:
        for kind in RINGS if at else ("",):
            got = [high(parts, at, kind or "made for USB") for parts in ("good", "poor")]
            print(f"{', '.join(at) or 'none':<14}{kind or '-':<14}{got[0]:>9.0f} mV{got[1]:>9.0f} mV   {'pass' if min(got) > usb.ASKED else 'FAIL' if got[0] <= usb.ASKED else 'only with good parts'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
