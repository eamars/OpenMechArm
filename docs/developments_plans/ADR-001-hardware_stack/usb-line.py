"""Does USB 2.0 high speed reach the wrist camera? A sum over the way there: the end of the camera's own cable, plugs, and the loose pair of wires through the arm.

Run:  python docs/developments_plans/ADR-001-hardware_stack/usb-line.py          ten seconds

480 Mbit/s of random bits are sent through the line's own losses and echoes. Printed: how high the signal still stands in the middle of the
worst bit, against the 150 mV that USB 2.0 asks at the receiver. The loose pair's impedance changes every 6 to 25 cm with what lies beside it: the worst
of sixty such ways counts, each up to 10 cm longer or shorter than drawn. Good parts: 5 pF at each end, a full 400 mV sent. Poor parts: 8 pF, 360 mV. Every plug 1 pF. All assumed.
The verdict is for good parts and 90 to 110 ohm; the others show how much there is in hand.

Then the same with the way back, a cable with a screen as far as the forearm; and what a step on the 48 V beside a bare pair does to it. What the joints
really put on the 48 V is not known, nor what a noise does that hits both wires alike.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[3] / "arm"))
import bought  # noqa: E402
import wiring  # noqa: E402

ASKED = 150.0                                       # mV, USB 2.0's receiver
LEAD = 0.3                                          # m of the camera's own cable, from the Jetson to the plug behind the base (arm/cables.toml)
CUT = 0.1                                           # m that the loose pair comes out longer or shorter than drawn, at most (assumed)
BIT, STEPS, N = 1 / 480e6, 32, 2 ** 14
LIGHT, MU, COPPER = 2.998e8, 4e-7 * np.pi, 5.8e7
f = np.fft.rfftfreq(N, BIT / STEPS)
f[0] = 1.0
w = 2 * np.pi * f


def line(ohm, eps, copper, worse, loss, long):
    """A pair of wires: its impedance, how much it slows light, each wire's copper in mm, how much worse than round copper, what the skin loses, metres."""
    r = copper * 1e-3 / 2
    ohms = np.hypot(2 * 1.15 / (COPPER * np.pi * r * r), 2 * np.sqrt(np.pi * f * MU / COPPER) / (2 * np.pi * r) * worse)
    speed = LIGHT / np.sqrt(eps)
    z, y = ohms + 1j * ohms * (f > 1e6) + 1j * w * ohm / speed, 1j * w / (ohm * speed) * (1 - 1j * loss)
    g, own = np.sqrt(z * y) * long, np.sqrt(z / y)
    return np.array([[np.cosh(g), own * np.sinh(g)], [np.sinh(g) / own, np.cosh(g)]])


def across(farad):
    one = np.ones_like(f, complex)
    return np.array([[one, 0 * one], [1j * w * farad, one]])


def eye(*way, end=90.0, sent_mv=400.0):
    """mV left in the middle of the worst bit."""
    a = way[0]
    for part in way[1:]:
        a = np.einsum("ijf,jkf->ikf", a, part)
    through = 2 / (a[0, 0] + a[0, 1] / end + a[1, 0] * end + a[1, 1])
    bits, alike = [], 0
    for b in np.random.default_rng(1).integers(0, 2, N // STEPS):       # USB never sends more than six alike
        alike = alike + 1 if bits and b == bits[-1] else 1
        if alike > 6:
            b, alike = 1 - b, 1
        bits.append(int(b))
    sent = np.repeat(np.array(bits) * 2.0 - 1, STEPS) * sent_mv
    slope = np.exp(-(w * 0.5e-9 / 2.56) ** 2 / 2)                       # 0.5 ns from low to high
    got = np.fft.irfft(np.fft.rfft(sent) * slope * through, N)
    return max(np.abs(got[k::STEPS]).min() for k in range(STEPS))


def lengths():
    """Metres of loose pair from the plug behind the base to the forearm, and on to the camera, from arm/wiring.toml."""
    text, items = wiring.load(), bought.shapes(())
    line = {w["name"]: w for w in text["line"]}
    cut = lambda name: sum(mm for *_, mm in wiring.pieces(line[name], text, items)) / 1000
    return cut("wrist USB, to the forearm"), cut("wrist USB, to the camera")


def bare(near, pair, lead, sent, wire, farad, low, high, tries=60):
    """mV left, at worst and at best: `lead` metres of the camera's own cable, a plug, and the loose pair with another plug at the forearm."""
    rng, plug, left = np.random.default_rng(3), across(1e-12), []
    for _ in range(tries if low != high else 1):
        way, done, joined = [across(farad), line(90, 2.3, wire, 1.5, .002, lead), plug], 0.0, False
        cut = rng.uniform(-CUT, CUT)
        while near + pair + cut - done > .001:
            piece = min(near + pair + cut - done, rng.uniform(.06, .25))
            way.append(line(rng.uniform(low, high), 1.7, .42, 1.8, .001, piece))
            done += piece
            if done >= near and not joined:                             # the plug at the forearm
                way, joined = way + [plug], True
        left.append(eye(*way, plug, across(farad), sent_mv=sent))
    return min(left), max(left)


def beside(long, apart, rise):
    """mV between the two wires and on both of them, for a step of 1 V on a thick wire `apart` mm away. It is twisted as arm/wiring.toml says."""
    turn = .1 / next(w["turns"] for w in wiring.load()["line"] if w["name"] == "wrist USB, to the forearm")
    half, thick, thin, farads = .42, .75, .21, lambda x: 2 * np.pi * 8.854e-12 * 1.6 / np.arccosh((x * x - thick ** 2 - thin ** 2) / (2 * thick * thin))
    near, far = farads(apart - half), farads(apart + half)
    left = turn / 2 * (1 + .2 * np.sqrt(2 * long / turn))              # what the twist does not cancel: half a turn, and a fifth of each at random
    between = (near - far) * left / rise * 45 + MU / 2 / np.pi * np.log((apart + half) / (apart - half)) * left / rise / 100      # its field, and its current
    return 1000 * between, 1000 * (near + far) / 2 * min(long, rise * 2.3e8) / rise * 22.5


def main() -> int:
    near, pair = lengths()
    lead, more, plug, failed = LEAD, (wiring.BENCH_TAIL - 1000 * LEAD) / 1000, across(1e-12), False
    good, poor = ("good", .32, 5e-12, 400.0), ("poor", .255, 8e-12, 360.0)
    for parts, wire, farad, sent in (good, poor):
        for where, cable in (("Jetson behind the base", lead), ("Jetson beside the power box", lead + more)):
            for low, high in ((90, 110), (80, 125)):
                worst, best = bare(near, pair, cable, sent, wire, farad, low, high)
                counts = parts == "good" and high == 110
                failed |= counts and worst <= ASKED
                print(f"  {'pass' if worst > ASKED else 'FAIL' if counts else 'low '}  {parts} parts, {where}, {cable:.1f} m of cable and {near + pair:.1f} m of loose pair, "
                      f"{low} to {high} ohm: {worst:.0f} to {best:.0f} mV of {ASKED:.0f} asked")
    print("The way back, a cable with a screen as far as the forearm:")
    for parts, wire, farad, sent in (good, poor):
        high = [eye(across(farad), line(90, 2.3, wire, 1.5, .002, lead + near), plug, line(ohm, 1.7, .42, 1.8, .001, pair + cut), plug, across(farad), sent_mv=sent)
                for ohm in (80, 95, 110, 125) for cut in (-CUT, 0, CUT)]
        print(f"        {parts} parts, Jetson behind the base: {min(high):.0f} to {max(high):.0f} mV")
    print("Beside a 48 V wire that jumps by 1 V:")
    for apart in (2.2, 6.0):
        for rise in (5e-9, 20e-9):
            two, both = beside(near + pair, apart, rise)
            print(f"        in {rise * 1e9:.0f} ns, {apart} mm away: {two:.1f} mV between the two wires, {both:.0f} mV on both")
    print("Verdict:", "FAIL" if failed else "pass")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
