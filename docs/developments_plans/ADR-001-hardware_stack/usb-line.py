"""Does USB 2.0 high speed reach the wrist camera? A sum over the way there: thin cable, plugs, and the loose pair of wires through the wrist.

Run:  python docs/developments_plans/ADR-001-hardware_stack/usb-line.py          a second

480 Mbit/s of random bits are sent through the line's own losses and echoes. Printed: how high the signal still stands in the middle of the
worst bit, against the 150 mV that USB 2.0 asks at the receiver. Not in it: noise from the 48 V wires and the motors, and the camera's own faults.
Good parts: a cable with 28 AWG data wires, 5 pF at each end, a full 400 mV sent. Poor parts: 30 AWG, 8 pF, 360 mV. Every plug 1 pF. All assumed.
The verdict is for good parts; poor ones show how much there is in hand.

Then the same with the screened cable ending at the base and the loose pair running all the way, and what a step on the 48 V beside a bare pair does to it.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[3] / "arm"))
import bought  # noqa: E402
import wiring  # noqa: E402

ASKED = 150.0                                       # mV, USB 2.0's receiver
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
    """Metres of cable to the forearm and of loose pair to the camera, from arm/wiring.toml; and how much more with the Jetson beside the power box."""
    text, items = wiring.load(), bought.shapes(())
    line = {w["name"]: w for w in text["line"]}
    cut = lambda name: sum(mm for *_, mm in wiring.pieces(line[name], text, items)) / 1000
    return cut("wrist USB, to the forearm"), cut("wrist USB, to the camera"), (wiring.BENCH_TAIL - line["wrist USB, to the forearm"]["before"]) / 1000


def bare(near, pair, stub, sent, wire, farad, low, high, tries=12):
    """mV left, at worst and at best, when the pair runs loose from the base on and its impedance changes every 6 to 25 cm with what lies beside it."""
    rng, plug, left = np.random.default_rng(3), across(1e-12), []
    for _ in range(tries if low != high else 1):
        way, done, joined = [across(farad), line(90, 2.3, wire, 1.5, .002, stub), plug], stub, False
        while near + pair - done > .001:
            piece = min(near + pair - done, rng.uniform(.06, .25))
            way.append(line(rng.uniform(low, high), 1.7, .42, 1.8, .001, piece))
            done += piece
            if done >= near and not joined:                             # the plug at the forearm
                way, joined = way + [plug], True
        left.append(eye(*way, plug, across(farad), sent_mv=sent))
    return min(left), max(left)


def beside(long, apart, rise):
    """mV between the two wires and on both of them, for a step of 1 V on a thick wire `apart` mm away. The pair goes round once in 18 mm."""
    half, thick, thin, farads = .42, .75, .21, lambda x: 2 * np.pi * 8.854e-12 * 1.6 / np.arccosh((x * x - thick ** 2 - thin ** 2) / (2 * thick * thin))
    near, far = farads(apart - half), farads(apart + half)
    left = .009 * (1 + .2 * np.sqrt(long / .009))                       # what the twist does not cancel: half a turn, and a fifth of each at random
    between = (near - far) * left / rise * 45 + MU / 2 / np.pi * np.log((apart + half) / (apart - half)) * left / rise / 100      # its field, and its current
    return 1000 * between, 1000 * (near + far) / 2 * min(long, rise * 2.3e8) / rise * 22.5


def main() -> int:
    plug, failed = across(1e-12), False
    near, pair, more = lengths()
    for parts, wire, farad, sent in (("good", .32, 5e-12, 400.0), ("poor", .255, 8e-12, 360.0)):
        ends = across(farad)
        for where, cable in (("Jetson behind the base", near), ("Jetson beside the power box", near + more)):
            for ohm in (80, 95, 110, 125):                              # the loose pair: 95 among other wires, 106 in free air
                high = eye(ends, line(90, 2.3, wire, 1.5, .002, cable), plug, line(ohm, 1.7, .42, 1.8, .001, pair), plug, ends, sent_mv=sent)
                failed |= parts == "good" and high <= ASKED
                print(f"  {'pass' if high > ASKED else 'FAIL'}  {parts} parts, {where}, {cable + pair:.1f} m, loose pair of {ohm} ohm: {high:.0f} mV of {ASKED:.0f} asked")
    stub = {w["name"]: w for w in wiring.load()["line"]}["wrist USB, to the forearm"]["before"] / 1000
    print(f"Without a screen from the base on, {near + pair - stub:.1f} m of loose pair:")
    for parts, wire, farad, sent in (("good", .32, 5e-12, 400.0), ("poor", .255, 8e-12, 360.0)):
        for low, high in ((95, 95), (90, 110), (80, 125)):
            worst, best = bare(near, pair, stub, sent, wire, farad, low, high)
            print(f"        {parts} parts, {low} to {high} ohm along the way: {worst:.0f} to {best:.0f} mV of {ASKED:.0f} asked")
    for apart in (2.2, 6.0):
        for rise in (5e-9, 20e-9):
            two, both = beside(near + pair - stub, apart, rise)
            print(f"        1 V in {rise * 1e9:.0f} ns on a 48 V wire {apart} mm beside it: {two:.1f} mV between the two wires, {both:.0f} mV on both")
    print("Verdict:", "FAIL" if failed else "pass")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
