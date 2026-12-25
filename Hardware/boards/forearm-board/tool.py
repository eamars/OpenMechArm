"""The tool's 24 V: does it go on when it may, softly, and is it gone in time, whatever happens at the tool?

Run:  python Hardware/boards/forearm-board/tool.py          some seconds

First the wire "tool present" and the window that reads it, with every part at the bad end of its tolerance. Then the switch itself, step by
step: LM5069-1 with 5 mOhm, 39 kOhm and 330 nF, its transistor IPB033N10N5LF, the converter behind it, a tool with up to 1000 uF, and the two
resistors that empty the tool. Limits are those of the makers' sheets (TI, Infineon, XP Power, onsemi).
"""

import math
from itertools import product

# ---- the wire "tool present"
SUPPLY, PULL, TOOLS, RING = 3.3, 9.4e3, (2.2e3, 4.7e3, 10e3), 100e3      # V, ohm: 2 x 4.7 k up to 3.3 V; a tool's resistor; the one across the ring's switch
HIGH_TO, MIDDLE, LOW_TO = 24e3, 68e3, 15e3                               # ohm: the window's three resistors, from 3.3 V down
OWN, THEIRS = .01, .05                                                   # tolerance of ours, and of the resistors in tool and mount
MISS = .015 + 2 * .5e-6 * 33e3 + .5e-6 * 19e3                            # V: the comparators' error at worst, warm: their own, and 0.5 uA from each input through 33 k and
                                                                         # through the window's resistors (LM2903). The two diodes at that wire leak nA (BAV199)
RETURN = .35                                                             # V lost in the 24 V return at 8.3 A at most: 1.4 m of 18 AWG, warm, plug and pins
RUBBED = 500.0                                                           # ohm: a wire rubbed through to the metal, at most
FILTER = 33e3 * 33e-9                                                    # s

# ---- the switch: (least, usual, most)
SENSE, LIMIT_R, TIMER_C = 5e-3, 39e3, 330e-9
NEEDS = 8.3                                                              # A a tool may take while it warms up
AMPS_AT = (48.5e-3, 55e-3, 61.5e-3)                                      # V across the 5 mOhm: the current it holds
WATTS_OFF = 6e-3                                                         # V across the 5 mOhm: how far its watt limit may be off (25 mV +-6)
TIMER_UP, TIMER_DOWN, TIMER_FULL = (51e-6, 85e-6, 120e-6), 2.5e-6, (3.76, 4.0, 4.16)
SETTLES = (3e-6, 5.5e-6, 8e-6)                                           # A into the timer's capacitor when supply comes: it waits first
ON_ABOVE, OFF_ABOVE = 2.5 * (47 + 7.15) / 7.15 + 47e3 * 21e-6, 2.5 * 110 / 10       # V at its supply
STARTS = .12                                                             # s: the converter, from "run" to 24 V
TOOL_MOST = 1000e-6                                                      # F: what a tool may have across its 24 V
EMPTIES = (50.0 + 1.6, 50.0 + 15.0)                                      # ohm: 2 x 100 side by side, and a resettable fuse of 1.6 to 15
GONE = 5.0                                                               # V: nothing sparks below
IN_TIME = 0.2                                                            # s: ring let go to contacts apart, by a quick hand
STEP = 10e-6


def reads(tool, ring_shut=True, drop=0.0, pull=PULL, supply=SUPPLY, ring=RING):
    below = tool + (0.0 if ring_shut else ring)
    return drop + (supply - drop) * below / (below + pull)


def watts(v):
    """The most the controller lets its transistor take, at v volts across it (TI, the formula for its resistor turned round)."""
    return (LIMIT_R / 1.3e5 + 1.18e-3 * v) / SENSE


class Switch:
    """Which: 0 = parts at their weakest (starts badly), 1 = usual, 2 = at their strongest (hardest on the transistor)."""

    def __init__(self, which=1, tool=None):
        self.amps = AMPS_AT[which] / SENSE / (1.01, 1, .99)[which]
        self.off = (-WATTS_OFF, 0.0, WATTS_OFF)[which]
        self.up = TIMER_UP[2 - which] / (TIMER_C * (.9, 1, 1.1)[which])
        self.full, self.settle = TIMER_FULL[which], SETTLES[which] / TIMER_C
        self.c, self.empties = tool or TOOL_MOST, EMPTIES[1]
        self.t = self.v = self.supply = self.timer = self.joules = self.hottest = self.heat_time = 0.0
        self.memory = self.ready = self.tripped = False
        self.runs = 0.0
        self.wire = reads(TOOLS[1])
        self.rest = self.wire

    def window(self):
        whole = HIGH_TO + MIDDLE + LOW_TO
        return SUPPLY * LOW_TO / whole < self.rest < SUPPLY * (LOW_TO + MIDDLE) / whole

    def go(self, seconds, load=0.0, ohms=None, ask=False, clear=False, logic=True):
        """On by so many seconds. load = A it takes once it has 20 V; ohms = a short at the tool."""
        for _ in range(round(seconds / STEP)):
            self.t += STEP
            self.rest += (self.wire - self.rest) * STEP / FILTER
            self.memory = logic and self.window() and not clear and (self.memory or ask)
            self.runs = self.runs + STEP if self.memory else 0.0
            if self.runs > STARTS:
                self.supply = min(24.0, self.supply + 24.0 * STEP / 5e-3)
            if self.supply > 7.6 and not self.ready:                    # it lets the supply settle first
                self.timer += self.settle * STEP
                if self.timer >= self.full:
                    self.ready, self.timer = True, 0.0
            if not self.memory:
                self.tripped = self.tripped and self.timer > 0.3        # "off" wakes it again, once its capacitor is empty
            on = self.memory and self.ready and not self.tripped and ON_ABOVE < self.supply < OFF_ABOVE
            across = max(self.supply - self.v, 0.0)
            wants = load if self.v > 20 else 0.0
            wants += self.v / ohms if ohms else 0.0
            wants += 0.0 if self.memory or self.v < 2 else self.v / self.empties
            flows, holds = 0.0, False
            if on:
                most = min(self.amps, max(watts(across) * SENSE / max(across, .1) + self.off, 1e-3) / SENSE)
                asks = across * self.c / STEP + wants
                flows, holds = min(asks, most), asks > most * 1.001 and across > .3
            self.v = max(0.0, self.v + (flows - wants) * STEP / self.c)
            self.joules += flows * across * STEP
            self.hottest = max(self.hottest, flows * across)
            if self.ready:
                self.timer = min(self.full, self.timer + self.up * STEP) if holds else max(0.0, self.timer - TIMER_DOWN / TIMER_C * STEP)
                self.tripped = self.tripped or self.timer >= self.full
        return self

    def until(self, below, most=1.0, **k):
        start = self.t
        while self.v > below and self.t - start < most:
            self.go(5e-4, **k)
        return self.t - start


def main():
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {text}")

    print("What the wire reads, every part at its worst:")
    ends = list(product((1 - OWN, 1 + OWN), repeat=3))
    low = [SUPPLY * c * LOW_TO / (a * HIGH_TO + b * MIDDLE + c * LOW_TO) for a, b, c in ends]
    high = [SUPPLY * (b * MIDDLE + c * LOW_TO) / (a * HIGH_TO + b * MIDDLE + c * LOW_TO) for a, b, c in ends]
    low, high = (min(low) - MISS, max(low) + MISS), (min(high) - MISS, max(high) + MISS)
    pulls = (PULL * (1 - OWN), PULL * (1 + OWN))
    seen = [(min(v), max(v)) for v in ([reads(r * k, drop=d, pull=p) for k in (1 - THEIRS, 1 + THEIRS) for d in (0, RETURN) for p in pulls] for r in TOOLS)]
    say(seen[0][0] > low[1] and seen[-1][1] < high[0], f"a tool, ring shut: {', '.join(f'{a:.2f} to {b:.2f}' for a, b in seen)} V; the window is {low[1]:.2f} to {high[0]:.2f} V for sure")
    say(all(a[1] < b[0] for a, b in zip(seen, seen[1:])), "the three tools' readings never meet")
    ring = min(reads(r * (1 - THEIRS), False, 0, p, ring=RING * (1 - THEIRS)) for r in TOOLS for p in pulls)
    say(ring > high[1], f"ring not shut: {ring:.2f} V or more, out of the window above {high[1]:.2f}")
    metal = max(reads(RUBBED, pull=p) for p in pulls)
    say(metal < low[0], f"rubbed through to the metal: {metal:.2f} V at most, out of the window below {low[0]:.2f}")
    say(RETURN < low[0], f"rubbed through to the 24 V return at 8.3 A: {RETURN:.2f} V at most, out of the window too")
    for v in (24, 48, 60):
        say((v - SUPPLY) ** 2 / PULL / 2 < .25, f"touches {v} V: above the window; {(v - SUPPLY) / PULL * 1e3:.1f} mA flow, {(v - SUPPLY) ** 2 / PULL / 2:.2f} W in each of two resistors for 0.25")

    print("Going on, the tool with 1000 uF:")
    for which, name in enumerate(("weakest", "usual", "strongest")):
        s = Switch(which).go(1e-3, ask=True)
        s.go(1.2)
        a = Switch(which).go(1e-3, ask=True)
        while a.v < 23 and a.t < 1.2:
            a.go(1e-3)
        say(s.v > 23.5 and not s.tripped, f"parts at their {name}: 24 V after {a.t:.2f} s, {s.joules:.2f} J in the transistor, {s.hottest:.0f} W at most")

    say(Switch(0).amps > NEEDS * 1.1, f"it holds {Switch(0).amps:.1f}, {Switch(1).amps:.1f} or {Switch(2).amps:.1f} A; a tool may take {NEEDS}")

    print("Going off:")
    for load, name in ((0.0, "nothing drawn"), (6.7, "160 W drawn")):
        s = Switch(tool=TOOL_MOST * 1.2).go(1e-3, ask=True).go(1.2, load=load)
        s.wire = reads(TOOLS[1], False)
        t = s.until(GONE, load=load)
        say(t < IN_TIME, f"ring opens, {name}, 1200 uF: below {GONE:.0f} V after {t * 1e3:.0f} ms, for {IN_TIME * 1e3:.0f}")
    s.wire = reads(TOOLS[1])
    s.go(1.0)
    say(s.v < GONE and not s.memory, "ring shut again, nobody asks: it stays off")
    s.go(1e-3, ask=True).go(1.5)
    say(s.v > 23.5, "asked for anew: on")
    s = Switch().go(1e-3, ask=True).go(1.2).go(1.0)
    say(s.v > 23.5, "the processor starts anew, neither 'on' nor 'off': it stays on")
    t = s.go(1e-3, logic=False).until(GONE, logic=False)
    say(t < IN_TIME, f"the board loses its own supply: off, below {GONE:.0f} V after {t * 1e3:.0f} ms")

    print("A short at the tool, 0.05 ohm:")
    for when in ("while it runs", "before it goes on"):
        for which, name in ((1, "usual"), (2, "strongest")):
            s = Switch(which, tool=10e-6)
            if when == "while it runs":
                s.go(1e-3, ask=True).go(1.2)
            s.joules = s.hottest = 0.0
            before = s.t
            s.go(1e-3, ohms=.05, ask=when != "while it runs")
            while not s.tripped and s.t - before < 2:
                s.go(5e-4, ohms=.05)
            amps = s.hottest / 24
            stands = 6.5 * (150 - 90) / (150 - 25)                      # A at 28 V for any time, at a case of 90 deg C (Infineon, diagram 3)
            j = s.joules
            s.go(.5, ohms=.05)
            say(s.tripped and s.joules - j < .01 and amps < stands * 1.6,
                f"{when}, parts at their {name}: off, and it stays off; {s.hottest:.0f} W, {amps:.1f} A for {j / s.hottest * 1e3:.0f} ms. The transistor stands {stands:.1f} A for ever, about {stands * 1.6:.0f} for 30 ms, with 90 °C at its case")
    s.go(1e-3, clear=True).go(1.5)
    s.go(1e-3, ask=True).go(1.2)
    say(s.v > 23.5, "the short gone, 'off', 1.5 s, 'on': it works again")

    print("Too much at the converter's side:")
    least, most = 2.4 * (47 * .99 + 4.7 * 1.01) / (4.7 * 1.01), 2.6 * (47 * 1.01 + 4.7 * .99) / (4.7 * .99)
    say(24 * 1.015 * 1.05 < least and most < 30, f"the switch opens between {least:.1f} and {most:.1f} V; the converter gives {24 * 1.015 * 1.05:.1f} at most when healthy")
    back = least - 30e-6 * 47e3
    say(back > 24 * 1.015, f"it closes again below {back:.1f} V or higher, so a healthy converter gets it back")
    lifts = AMPS_AT[2] / SENSE * 80e-6 / 100e-6
    say(24 + lifts < 36, f"48 V jump onto it while it is on: open within 80 us (0.1 mC of gate at 2 mA), a tool with 100 uF gets {24 + lifts:.0f} V at most")
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
