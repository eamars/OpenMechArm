"""The tool's 48 V: do they go on when they may, softly, and are they off before a contact parts, whatever happens at the tool or in this circuit?

Run:  python Hardware/boards/forearm-board/tool.py          some seconds

Five parts. The wire "tool present" and the window that reads it. The first switch, two P-channel transistors back to back (WSF50P10 or SUD50P10-43L), in ngspice. The second, step by
step: LM5069-1 with 12 mOhm, 100 kOhm and 200 nF, its transistor IPB033N10N5LF, a tool with up to 100 uF, and the two resistors that empty it. A dead
short's first microseconds, which are faster than that switch. Last, each part stuck one way and the other. Every part stands at the bad end of its tolerance; limits are those of the makers' sheets (TI, Infineon, Vishay, onsemi).
"""

import math
import sys
import tomllib
from itertools import product
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[k] / folder) for k, folder in ((1, ""), (3, "CAD"))]
import dims  # noqa: E402
import spice  # noqa: E402
import tool_mount  # noqa: E402

LINE = (46.5, 48.0, 57.5)                                                # V here: the least with every joint at work, usual, the most the clamp at the arm's foot lets through
CALM = 54.0                                                              # V: up to here with no hard stop under way; there the box's braking module begins
PEAK = 60.0                                                              # V: the joints let go

# ---- the wire "tool present"
SUPPLY, SUPPLY_OFF = 10.0, .012                                          # V: LM4040-10, grade D, with its drift
FEED, KEEPS, REF_MOST = 4.7e3, 100e-6, 15e-3                             # ohm from the 48 V; A the reference needs, and may take
PULL, RING = 9.4e3, 100e3                                                # ohm: 2 x 4.7 k up to the 10 V; the one across the ring's switch
TOOLS, BARE = {"2.2 k": 2.2e3, "4.7 k": 4.7e3}, 47e3                     # ohm: tools that may have 48 V; a tool plate that nobody bridged, or a touching probe
HIGH_TO, MIDDLE, LOW_TO = 24e3, 68e3, 15e3                               # ohm: the window's three resistors, from the 10 V down
READ_UP, READ_DOWN = 1e6, 453e3                                          # ohm: the divider before the converter's input
OWN, THEIRS = .01, .05                                                   # tolerance of ours, and of the resistors in tool and mount
MISS = .004 + 2 * 50e-9 * 33e3 + 50e-9 * 19e3                            # V: the comparators' error at worst (LM2903B)
RETURN = .40                                                             # V lost in the tool's return at 5.1 A: 1.4 m of 20 AWG, warm, plugs and pins
RUBBED = 500.0                                                           # ohm: a wire rubbed through to the metal, at most
FILTER = 33e3 * 33e-9                                                    # s

# ---- the second switch: (least, usual, most)
SENSE, LIMIT_R, TIMER_C = 12e-3, 100e3, 200e-9
NEEDS, EARLY = 120.0, 48.0                                               # W a tool may take; and until its 48 V have stood for 20 ms
AMPS_AT = (48.5e-3, 55e-3, 61.5e-3)                                      # V across SENSE: the current it holds
WATTS_OFF = 6e-3                                                         # V across SENSE: how far its watt limit may be off (25 mV +-6)
TIMER_UP, TIMER_DOWN, TIMER_FULL = (51e-6, 85e-6, 120e-6), 2.5e-6, (3.76, 4.0, 4.16)
SETTLES = (3e-6, 5.5e-6, 8e-6)                                           # A into the timer's capacitor when supply comes: it waits first
UVLO, OVLO = (47e3, 3.9e3), (100e3, 3.9e3)                               # ohm
TOOL_MOST, TOLERANCE = 100e-6, 1.2                                       # F: what a tool may have across its 48 V, by its label
EMPTIES = 500 * 1.05                                                     # ohm: 2 x 1 k side by side
READS_TOOL = 124e3                                                       # ohm across the tool's 48 V, all there is without them
BITES = ((80e-3, .44e-6, .11), (130e-3, 1.2e-6, .045))                   # its quick way off, usual and slow: V across SENSE, s until it acts, A out of the gate
GATE_HOLDS = 35e-9                                                       # C out of the gate until the transistor lets go
TO_PIN, PIN_MOST = 47.0, .1                                              # ohm before its pin SENSE; A we let into that pin, whose sheet allows 0.3 V and names no current
GONE, EMPTY_BY = 5.0, .3                                                 # V left on a tool that counts as empty; s that takes at most
ARCS = .38                                                               # A: with less, gold contacts hold no arc (US 7129434 B2, which quotes the literature)
J6_OPENS = 30.0                                                          # degrees/s as J6 opens the lock (sim/apps/tool_change.toml, ring)
STEP = 10e-6


def reads(tool, ring_shut=True, drop=0.0, pull=PULL, supply=SUPPLY, ring=RING):
    """V on the wire."""
    below = tool + (0.0 if ring_shut else ring)
    down, up = (READ_UP + READ_DOWN), pull
    return (supply / up + drop / below) / (1 / up + 1 / below + 1 / down)


def watts(v):
    """The most the controller lets its transistor take, at v volts across it (TI, the formula for its resistor turned round)."""
    return (LIMIT_R / 1.3e5 + 1.18e-3 * v) / SENSE


def stands(volts, seconds, case=90.0):
    """A the transistor stands so long (Infineon, diagram 3: 385 W for 10 ms, and its lowest line for ever), at a warm case."""
    short, ever = 385 / volts, 5.5 * (32 / volts) ** 1.54
    share = min(max(math.log10(seconds / 10e-3), 0.0), 1.0)
    return short * (ever / short) ** share * (150 - case) / 125


class Switch:
    """Which: 0 = parts at their weakest (starts badly), 1 = usual, 2 = at their strongest (hardest on the transistor)."""

    def __init__(self, which=1, tool=TOOL_MOST, line=48.0):
        self.amps = AMPS_AT[which] / SENSE / (1.01, 1, .99)[which]
        self.off = (-WATTS_OFF, 0.0, WATTS_OFF)[which]
        self.up = TIMER_UP[2 - which] / (TIMER_C * (.9, 1, 1.1)[which])
        self.full, self.waits, self.settle = TIMER_FULL[which], TIMER_FULL[2 - which], SETTLES[which] / (TIMER_C * (1.1, 1, .9)[which])
        self.c, self.line = tool, line
        self.stood = self.t = self.v = self.supply = self.timer = self.joules = self.hottest = 0.0
        self.memory = self.ready = self.tripped = False
        self.wire = self.rest = reads(TOOLS["4.7 k"])

    def window(self):
        whole = HIGH_TO + MIDDLE + LOW_TO
        return SUPPLY * LOW_TO / whole < self.rest < SUPPLY * (LOW_TO + MIDDLE) / whole

    def go(self, seconds, load=0.0, ohms=None, ask=False, clear=False, logic=True):
        """On by so many seconds. load = W it takes, no more than EARLY at first, from 36 V on; ohms = a short at the tool."""
        for _ in range(round(seconds / STEP)):
            self.t += STEP
            self.rest += (self.wire - self.rest) * STEP / FILTER
            self.memory = logic and self.window() and not clear and (self.memory or ask)
            self.supply = min(self.line, self.supply + self.line * STEP / 1e-3) if self.memory else self.supply * (1 - STEP / .25)
            if self.supply < 7.6:
                self.ready = False
            elif not self.ready and self.memory:                        # it lets the supply settle first
                self.timer += self.settle * STEP
                if self.timer >= self.waits:
                    self.ready, self.timer = True, 0.0
            if not self.memory:
                self.tripped = self.tripped and self.timer > 0.3        # "off" wakes it again, once its capacitor is empty
            on = self.memory and self.ready and not self.tripped
            across = max(self.supply - self.v, 0.0)
            self.stood = self.stood + STEP if self.v > .95 * self.line else 0.0
            wants = (load if self.stood > .02 or not self.memory else min(load, EARLY)) / self.v if load and self.v > 36 else 0.0
            wants += self.v / ohms if ohms else 0.0
            wants += 0.0 if self.memory or self.v < 2 else self.v / EMPTIES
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


def dead_short(henry, ohms, slow, line=PEAK, step=1e-9):
    """The most amps before the switch is open: what the capacitors before it, 4.4 uF, drive through its resistor, the transistor and the wires. Beyond 400 A the transistor itself holds."""
    bites, waits, pulls = BITES[slow]
    amps, volts, t, opens, most = NEEDS / line, line, 0.0, None, 0.0
    while opens is None or t < opens:
        amps = min(amps + (volts - amps * (.020 + ohms)) / henry * step, 400.0)
        volts -= amps / 4.4e-6 * step
        t += step
        if opens is None and amps * SENSE > bites:
            opens = t + waits + GATE_HOLDS / pulls
        if amps <= 0 or t > 2e-5:
            break
        most = max(most, amps)
    return most


def first(line, drive, seconds, rise=None, reverse=False, load=2e-3, vto=-2.0, step=2e-7):
    """The two P-channel transistors: line side, common source, controller's side. drive = (on at, off at)."""
    rows = ["first switch", f"Vline in 0 {'PWL(0 0 1m 0 ' + str(1e-3 + rise) + ' ' + str(line) + ')' if rise else (-line if reverse else line)}", "Rtrunk in l1 0.1", "Ltrunk l1 a 3u",
            "M1 a g s pf", "M2 b g s pf",
            f".model pf VDMOS(pchan Vto={vto} Kp=30 Rd=15m Rs=8m Rg=4 Cgdmax=1.5n Cgdmin=140p Cgs=4.4n Cjo=900p Is=1e-10 Rb=8m)",
            "Rgs g s 100k", "Dz g s z12", ".model z12 D(IS=1e-14 BV=12 RS=8)", "Rdrive g dr 47k", "Sdrive dr 0 k 0 key", ".model key SW(VT=.5 VH=.1 RON=2 ROFF=1e9)", "Ddrive 0 dr small", ".model small D(IS=1e-12)",
            "Cin b 0 4.4u", "Rdiv b 0 104k", f"Bload b 0 I = v(b) > 8 ? {load} : 0", "Dtool 0 b small",
            f"Vk k 0 PWL(0 0 {drive[0]} 0 {drive[0] + 1e-6} 1 {drive[1]} 1 {drive[1] + 1e-6} 0)", f".tran {step} {seconds} 0 {step * 10}"]
    t, v = spice.run("\n".join(rows), ["in", "l1", "a", "b", "g", "s"])
    return t, v, (v["in"] - v["l1"]) / .1


# What may be stuck, and what then stands on open contacts. The memory says "off" and the window "no", as nothing is there
STUCK = {"memory": "memory", "window": "window", "the gate that joins them": "run", "first switch's driver": "drive", "first switch": "pair", "release of the second": "release", "second switch": "second"}


def contacts(stuck=None, on=False, asked=False, there=False):
    """(48 V before the second switch, 48 V on the contacts) with one place stuck `on` or off."""
    is_ = lambda name, says: on if stuck == name else says
    window = is_("window", there)
    memory = is_("memory", asked and window)
    middle = is_("pair", is_("drive", is_("run", memory and window)))
    return middle, middle and is_("second", is_("release", memory))


def found(stuck, on):
    """How the program notices, before it ever asks for 48 V."""
    if stuck == "memory" and on:
        return "the memory says 'on' at rest"
    if contacts(stuck, on)[0]:
        return "48 V behind the first switch at rest"
    if stuck == "window" and on:
        return "the trial, 'on' for 1 ms with no tool there: the memory takes it"
    if stuck == "second" and on:
        return "at the next tool: its 48 V come at once, not after 0.07 s"
    return "at the next tool: no 48 V" if not contacts(stuck, on, True, True)[1] else ""


def lock_leaves():
    """Degrees the lock ring still turns, in 99 locks of 100, from where its switch says "open" to where the first screw head comes free. Until then the heads hold the tool, and the spring pins,
    pressed by 1.2 mm, follow what little it moves."""
    return float(np.percentile(tool_mount.switch_turns()[1], 1)) - math.degrees((dims.STUD_WAY - dims.STUD_HEAD) / 2 / dims.MOUNT_AT)


def main():
    bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {text}")

    print("What the wire reads, every part at its worst:")
    ends = list(product((1 - OWN, 1 + OWN), repeat=3))
    low = [LOW_TO * c / (a * HIGH_TO + b * MIDDLE + c * LOW_TO) * SUPPLY for a, b, c in ends]
    high = [(b * MIDDLE + c * LOW_TO) / (a * HIGH_TO + b * MIDDLE + c * LOW_TO) * SUPPLY for a, b, c in ends]
    low, high = (min(low) - MISS, max(low) + MISS), (min(high) - MISS, max(high) + MISS)
    pulls = (PULL * (1 - OWN), PULL * (1 + OWN))
    span = lambda r, shut=True: (lambda v: (min(v), max(v)))([reads(r * k, shut, d, p, ring=RING * q) for k in (1 - THEIRS, 1 + THEIRS) for q in (1 - THEIRS, 1 + THEIRS) for d in (0, RETURN) for p in pulls])
    seen = [span(r) for r in TOOLS.values()]
    say(seen[0][0] > low[1] and seen[-1][1] < high[0], f"a tool, ring shut: {', '.join(f'{a:.2f} to {b:.2f}' for a, b in seen)} V; the window is {low[1]:.2f} to {high[0]:.2f} V for sure")
    bare, ring = span(BARE), min(span(r, False)[0] for r in (*TOOLS.values(), BARE))
    say(bare[0] > high[1], f"a tool plate nobody bridged, 47 k: {bare[0]:.2f} to {bare[1]:.2f} V, out of the window above {high[1]:.2f}")
    say(ring > high[1], f"ring not shut: {ring:.2f} V or more, out of the window too")
    metal = max(reads(RUBBED, pull=p) for p in pulls)
    say(metal < low[0] and RETURN < low[0], f"rubbed through to the metal: {metal:.2f} V at most, to the return at 5.1 A {RETURN:.2f}: out of the window below {low[0]:.2f}")
    say(high[1] < SUPPLY * (1 - SUPPLY_OFF) - 2.0, f"the comparators take inputs up to 2 V below their supply: {SUPPLY * (1 - SUPPLY_OFF) - 2:.2f} V")
    for v in (48, 60):
        say((v - SUPPLY) ** 2 / PULL / 2 < .25, f"touches {v} V: above the window; {(v - SUPPLY) / PULL * 1e3:.1f} mA flow, {(v - SUPPLY) ** 2 / PULL / 2:.2f} W in each of two resistors for 0.25")
    takes = SUPPLY / PULL + SUPPLY / (HIGH_TO + MIDDLE + LOW_TO) + SUPPLY / 133e3 + 1.2e-3
    gets = [(v - SUPPLY) / FEED for v in (30.0, PEAK)]
    say(gets[0] > takes + KEEPS and gets[1] + (PEAK - SUPPLY) / PULL < 1.1 * REF_MOST, f"the 10 V need {takes * 1e3:.1f} mA; the feed gives {gets[0] * 1e3:.1f} at 30 V and {gets[1] * 1e3:.1f} at {PEAK:.0f}, "
        f"{gets[1] ** 2 * FEED / 4:.2f} W in each of its four resistors")
    down, share = 10 * READ_DOWN / (READ_UP + READ_DOWN), READ_DOWN / (READ_UP + READ_DOWN)
    told = [(n, a * share * (1 - SUPPLY_OFF - .014), b * share * (1 + SUPPLY_OFF + .014)) for n, (a, b) in
            [*zip(TOOLS, seen), ("47 k", bare), ("ring not shut", (ring, max(span(r, False)[1] for r in (*TOOLS.values(), BARE)))), ("nothing", (reads(1e12, pull=pulls[1]), reads(1e12, pull=pulls[0])))]]
    say(all(a[2] < b[1] for a, b in zip(told[:3], told[1:4])), "the program sees " + "; ".join(f"{n} {a:.2f} to {b:.2f}" for n, a, b in told) + f" V at its input, good to 3.3 ({down:.2f} at most)")

    print("The first switch:")
    worst = (0.0, 0.0)
    for line, vto in product((48.0, PEAK), (-1.0, -3.0)):
        t, v, amps = first(line, (1e-3, 9e-3), 25e-3, vto=vto)
        rush, peak = np.trapezoid(np.maximum(v["a"] - v["b"], 0) * np.maximum(amps, 0) * (t < 6e-3), t), np.abs(amps).max()
        worst = max(worst[0], peak), max(worst[1], rush)
    say(worst[0] < 40 and worst[1] < .03, f"on: {worst[0]:.0f} A for a moment into the capacitors behind it, {worst[1] * 1e3:.0f} mJ in both; each stands 40 A and 61 mJ")
    late = 0.0
    for line, vto in product((48.0, PEAK), (-1.0, -3.0)):
        t, v, amps = first(line, (1e-3, 9e-3), 25e-3, vto=vto, load=2.5)
        done = t[(t > 9e-3) & (v["b"] > .5 * line)]
        late = max(late, done.max() - 9e-3)
    say(late < 5e-3, f"off, with a tool drawing 2.5 A: open after {late * 1e3:.1f} ms")
    least = min(v["b"][(t > 6e-3) & (t < 8.9e-3)].min() for t, v, _ in [first(30.0, (1e-3, 9e-3), 10e-3, vto=-3.0, load=2.5)])
    say(least > 29.2, f"at 30 V and 2.5 A it loses {30 - least:.2f} V, trunk with it")
    lifts = max(first(PEAK, (1.0, 1.1), 6e-3, rise=r, vto=-1.0)[1]["b"].max() for r in (1e-6, 1e-4))
    say(lifts < 7.6, f"plugged onto {PEAK:.0f} V in 1 us while it is off: {lifts:.1f} V get behind it, too little to wake the controller")
    t, v, amps = first(48.0, (1.0, 1.1), 6e-3, reverse=True)
    say(np.abs(amps[t > 1e-3]).max() < 5e-3, f"trunk's plus and minus changed over: {np.abs(amps[t > 1e-3]).max() * 1e3:.1f} mA")

    print("Going on, the tool with 100 uF by its label:")
    for line in (*LINE[:2], CALM):
        rows = []
        for which in (0, 1, 2):
            s = Switch(which, TOOL_MOST * TOLERANCE, line).go(1e-3, ask=True).go(.4, load=NEEDS)
            rows.append((s.v > line - .5 and not s.tripped, s.joules, s.hottest))
        say(all(r[0] for r in rows), f"at {line:g} V, parts weakest, usual, strongest: on; {max(r[1] for r in rows):.2f} J in the transistor, {max(r[2] for r in rows):.0f} W at most")
    slow = []
    for which in (0, 2):
        a = Switch(which).go(1e-3, ask=True)
        while a.v < 46 and a.t < 1.2:
            a.go(1e-3)
        slow.append(a.t)
    say(max(slow) < .4, f"48 V stand at the tool {min(slow):.2f} to {max(slow):.2f} s after 'on'")
    say(Switch(0).amps > 1.4 * NEEDS / LINE[0], f"it holds {Switch(0).amps:.1f}, {Switch(1).amps:.1f} or {Switch(2).amps:.1f} A; a tool may take {NEEDS / LINE[0]:.1f}")

    print("Going off:")
    told = 1.11 * FILTER * math.log((ring - seen[0][0]) / (ring - high[1]))
    opens, leaves = told + late, lock_leaves()
    hand = math.radians(leaves) * dims.RING_LEVER[0] / 1000 / opens
    say(opens < leaves / J6_OPENS / 5 and hand > .5, f"ring opens: this board has let go {opens * 1e3:.1f} ms after the ring's switch. The first screw head comes free {leaves:.1f} degrees later: "
        f"J6 takes {leaves / J6_OPENS * 1e3:.0f} ms for them, and only a hand quicker than {hand:.1f} m/s at the lever's end is there sooner")
    drains = LINE[2] / (.95 * EMPTIES / 1.05)
    say(drains < ARCS / 2, f"what still flows through the contacts then goes into the two resistors: {drains:.2f} A at most, and gold holds no arc with less than {ARCS}")
    for load, name in ((0.0, "nothing drawn"), (NEEDS, "120 W drawn")):
        s = Switch(tool=TOOL_MOST * TOLERANCE, line=LINE[2]).go(1e-3, ask=True).go(.4, load=load)
        s.wire = reads(TOOLS["4.7 k"], False)
        t = s.until(GONE, load=load)
        say(t < EMPTY_BY, f"the tool is empty: from {LINE[2]:g} V, {name}, below {GONE:.0f} V after {t * 1e3:.0f} ms, for {EMPTY_BY * 1e3:.0f}")
    s.wire = reads(TOOLS["4.7 k"])
    s.go(1.0)
    say(s.v < GONE and not s.memory, "ring shut again, nobody asks: it stays off")
    s.go(1e-3, ask=True).go(.5)
    say(s.v > 47, "asked for anew: on")
    s = Switch().go(1e-3, ask=True).go(.4).go(1.0)
    say(s.v > 47, "the processor starts anew, neither 'on' nor 'off': it stays on")
    t = s.go(1e-3, logic=False).until(GONE, logic=False)
    say(t < EMPTY_BY, f"the board loses its own supply: off, below {GONE:.0f} V after {t * 1e3:.0f} ms")
    left = LINE[1] * math.exp(-.3 / (TOOL_MOST * READS_TOOL))
    say(left > 3 * GONE, f"what empties it is dead: {left:.0f} V are still there 0.3 s after 'off'. The program sees that by input 6")
    each = LINE[1] ** 2 / 1e3
    say(each < 1.2 * 2, f"the two resistors that empty it, should both switches fail and 48 V stay on them: {each:.1f} W in each, made for 2")

    print("A short at the tool, 0.05 ohm:")
    for when in ("while it runs", "before it goes on"):
        for line in (48.0, PEAK):
            s = Switch(2, 1e-6, line)
            if when == "while it runs":
                s.go(1e-3, ask=True).go(.4)
            s.joules = s.hottest = 0.0
            before = s.t
            s.go(1e-3, ohms=.05, ask=when != "while it runs")
            while not s.tripped and s.t - before < 2:
                s.go(5e-4, ohms=.05)
            amps, long, j = s.hottest / line, s.joules / s.hottest, s.joules
            s.go(.5, ohms=.05)
            say(s.tripped and s.joules - j < .01 and amps * 1.4 < stands(line, long),
                f"{when}, at {line:.0f} V, parts at their strongest: off, and it stays off; {s.hottest:.0f} W, {amps:.1f} A for {long * 1e3:.0f} ms. The transistor stands {stands(line, long):.1f} so long, with 90 °C at its case")
    s = Switch(1, 1e-6).go(1e-3, ohms=.05, ask=True).go(.4, ohms=.05)
    s.go(1e-3, clear=True).go(.7)
    s.go(1e-3, ask=True).go(.4)
    say(s.v > 47, "the short gone, 'off', 0.7 s, 'on': it works again")

    print("A dead short's first microseconds, before the switch has let go:")
    for where, henry, ohms in (("at the plug", 60e-9, .005), ("20 cm away", .2e-6, .01), ("at the tool, 1.4 m away", .9e-6, .05)):
        most = max(dead_short(henry, ohms, slow) for slow in (0, 1))
        into = max(0.0, most * SENSE - .3) / TO_PIN
        say(into < PIN_MOST, f"{where}: {most:.0f} A at most, {most * SENSE:.1f} V where the controller's pins stand 0.3; the {TO_PIN:.0f} ohm before the pin let {into * 1e3:.0f} mA in")

    print("Too little and too much on the line:")
    for (up, r), name, (a, b) in ((UVLO, "below", (2.45, 2.55)), (OVLO, "above", (2.4, 2.6))):
        ends = [k * (up * x + r * y) / (r * y) for k in (a, b) for x in (.99, 1.01) for y in (.99, 1.01)]
        ok = max(ends) + up * 30e-6 < 40 and NEEDS / min(ends) < Switch(0).amps if name == "below" else min(ends) > PEAK + 2 and max(ends) < 75
        say(ok, f"it opens {name} {min(ends):.1f} to {max(ends):.1f} V" + (f", where a tool takes {NEEDS / min(ends):.1f} A" if name == "below" else ", as the tools' converters are made for 75"))

    print("One place stuck, no tool there:")
    ways = list(product(STUCK.items(), (True, False)))
    live = [f"{name} {'on' if on else 'off'}" for (name, key), on in ways for asked in (False, True) if contacts(key, on, asked)[1]]
    say(live == ["window on"], f"48 V on open contacts: {'; '.join(live) or 'never'}, and only if the program asks. It does not, as it reads the wire by a way of its own")
    told = {(name, on): found(key, on) for (name, key), on in ways}
    silent = [f"{name} {'on' if on else 'off'}" for (name, on), how in told.items() if not how]
    say(silent == ["release of the second on"], f"found by the program, all but one of {len(told)}: {'; '.join(silent)}. It harms nothing while the first switch holds, which each rest shows")
    for how in dict.fromkeys(h for h in told.values() if h):
        print(f"        {how}: " + ", ".join(f"{n} {'on' if on else 'off'}" for (n, on), h in told.items() if h == how))
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return int(bad > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
