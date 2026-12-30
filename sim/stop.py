"""The stop circuit in the power box, tried with every part of it broken in turn: the circuit of docs/pictures/power-box.svg, contact by contact and wire by wire.

Run:  python sim/stop.py              prints one line per failure; some seconds

Each failure is tried twice: there before the arm is started, and happening while it runs with the hot tool on. Then the emergency stop button is pressed and let go, and reset is pressed.
With a broken contact of the grip or of the heat switch, it is that one that opens and closes again, not the button. Asked for, whatever is broken:
- the arm has lost its drive within 0.7 s of the button
- letting the button go never starts it again
- reset is refused while K1, K2 or K3 has not let go
- the hot tool's 24 V are gone within 4 s and stay away until reset, or else the control board finds it before the next start and nothing is heated; with nothing broken they are gone at once
- with nothing broken, the contactors close on a dead line
- the control board sets the arm up when nothing is broken, and not when the 48 V supply runs on by itself
Shown besides: which failures the circuit finds by itself, by refusing the next reset; and which of the others the control board finds then, by its rule for the box's three signals
(Firmware/control/core/box.h; tried with the firmware itself in sim/bus_check.py), or by its trial of the hot tool's contact (sim/tool_check.py).

A joint drives as long as there are 48 V on the line: its own safety inputs are not used. The safety relay is taken from its sheet (Omron G9SE-221-T05): both its inputs closed, then
reset pressed and let go; its delayed contacts open 0.5 s, 10 % more or less, after an input, and its own 15 ms. If one input goes off and the other does not, it starts again only after
both have been off (its instruction sheet, "Fault Detection").
The wires that leave the box in one sleeve, to the control board: each off, and each on every other one, on the arm's 48 V and on the return. 48 V on a wire are taken not to blow the
fuse of 0.25 A, the bad side: they hold up what hangs on that wire.
Not in here: two failures at once; a crushed cable that joins the two wires of one button contact, which acts like that contact staying closed; the hot tool's own two wires, which leave
the box by themselves; and what its board does when nobody speaks to it any more.
"""

from __future__ import annotations

import sys
from functools import lru_cache

STEP = 0.002                # s
QUICK = 0.015               # s: the safety relay takes so long to answer
DELAY = 0.565               # s: its 0.5 s and their 10 %, and the same 15 ms
PULLS = {"K1": (0.072, 0.054), "K3": (0.054, 0.072), "K2": (0.005, 0.005), "K4": (0.005, 0.005)}      # s: how long each takes to close: the contactors one late and one early, and the other
#                             way round; the relays early
DROPS = {"K1": 0.024, "K3": 0.024, "K2": 0.020, "K4": 0.050}        # s: and to open, at most (their sheets). K4's is 5 ms, and its maker says 3 to 5 times that with the diode at its coil, as typical: taken twice as long
RAMP = 0.0                  # s: the supply gives 48 V this long after it is told to run. Its sheet says 1 s; taken as nothing, the bad side for the contactors
HOLDS = 0.1                 # s: the supply's own capacitors keep feeding the arm this long after it is told to stop (assumed)
FADES = 0.078               # s: the arm runs on from its own capacitors, idle, with the most that may be on its boards (python sim/supply.py). The resistor that empties them is
#                             not counted: that is the bad side
RESTS = 2.0                 # s: and so long the line still has more than the 2.4 V by which K4 has let go at the latest: 470 Ω on the braking module's 1100 µF and what is on the arm
COMES, FALLS = 1.0, 1.0     # s: the diode module's DC OK contact, "48 V is there": so long after the supply is told to run, and to stop (docs/electrics.md, the power box alone)
HEARD = 3.0                 # s: the control board's watch holds the hot tool's contact shut so long after it last heard the forearm board, which goes silent with the 48 V (arm/buses.toml, [tube_power])
LATEST = 0.7                # s: button to no drive. The relay's, a contactor's and the arm's own capacitors: 0.67
DARK = 0.1                  # s: button to no 24 V at the hot tool, with nothing broken. The relay's and K4's: 0.07
DARK_AT_LAST = 4.0          # s: and with one part broken (docs/dfmea.md, "The hot tool after a stop")

# every contact: between which two points of the circuit, or None where the program below asks for it by name; and the state it is in when nothing holds it.
# "24": the stop circuit's plus. "24 fused": behind its 0.25 A. A wire that leaves the box is called by what it says
WIRES = SAYS_1, SAYS_2, SAYS_48, OUT, BACK = "wire 1 to the computer", "wire 2 to the computer", "wire \"48 V is there\"", "wire out to the hot tool's contact", "wire back from it"
CONTACTS = {
    "button, contact 1": (None, True), "button, contact 2": (None, True), "hold-to-run grip, contact 1": (None, False), "hold-to-run grip, contact 2": (None, False),
    "heat switch on the braking module, 1": (None, True), "heat switch on the braking module, 2": (None, True), "reset button": (None, False),
    "safety relay, 13-14, to the computer": (("24 fused", SAYS_1), False), "safety relay, 23-24, to the computer and K4": (("24 fused", SAYS_2), False),
    "\"48 V is there\", its contact": (("24 fused", SAYS_48), False),
    "safety relay, 37-38, to K1": (("24", "K1"), False), "safety relay, 47-48, to K3 and K2": (("24", "K3"), False),
    "K1, stop contactor": (None, False), "K1, its telltale contact": (None, True), "K1, its contact to K2": (("K3", "between"), False),
    "K3, stop contactor": (None, False), "K3, its telltale contact": (None, True), "K3, its contact to K2": (("between", "K2"), False),
    "K2, supply relay": (None, False), "K2, its telltale contact": (None, True),
    "K4, hot tool's relay": (None, False), "the control board's contact for it": ((OUT, BACK), False),
}
MAIN = {"K1": "K1, stop contactor", "K3": "K3, stop contactor", "K2": "K2, supply relay", "K4": "K4, hot tool's relay"}
ONE_WAY = ((SAYS_2, OUT),)                                      # the diode that keeps 48 V out of the 24 V supply
COILS = {"K1": "K1", "K3": "K3", "K2": "K2", "K4": BACK}
RETURN, LINE = "the return", "the arm's 48 V"

FAILURES = [(("nothing", None), "nothing broken")]
FAILURES += [((name, state), f"{name}: {'stays closed' if state else 'stays open, or a wire off'}") for name in CONTACTS for state in (True, False)]
FAILURES += [((name, None), text) for name, text in (
    ("computer", "the control board is dead"), ("24 V", "the stop circuit's 24 V fail"), ("fuse 0.25 A", "the fuse of 0.25 A blows"), ("fuse 10 A", "the fuse of 10 A blows"),
    ("diode shorted", "the diode before the hot tool's contact lets current back"), ("always on", "the wires that switch the supply touch: it always runs"),
    ("too hot", "the supply gets too hot, stops, and comes back by itself"))]
FAILURES += [((("off", wire), None), f"{wire}: off") for wire in WIRES]
FAILURES += [((("touch", wire, other), None), f"{wire} touches {other}") for k, wire in enumerate(WIRES) for other in (*WIRES[k + 1:], LINE, RETURN)]
# what the person does: from, to, in s
PRESSED, RESET = (4.0, 6.0), ((0.5, 0.9), (9.0, 9.4))
END = 11.0
BREAKS = 3.0                # s: when it breaks, if it breaks while the arm runs
COOLS = 0.5                 # s: a supply that got too hot comes back after this long
STOPS = ("button", "hold-to-run grip", "heat switch on the braking module")      # what opens both inputs of the safety relay, each with two contacts


@lru_cache(None)
def reached(sources, ways, one_way):
    """Every point that is joined to one of these."""
    there, todo = set(sources), list(sources)
    while todo:
        at = todo.pop()
        for a, b in ways:
            for x, y in ((a, b), (b, a)):
                if x == at and y not in there:
                    there.add(y)
                    todo.append(y)
        for a, b in one_way:
            if a == at and b not in there:
                there.add(b)
                todo.append(b)
    return there


def run(failure, since, order=0):
    """One go, with the failure there from a time on. Returns [(time, driving, told, signals, hot, lamp)] and whether the contactors ever closed on a live line.
    told = the computer hears "you may drive" on both quick contacts. signals = what the control board reads: these two, and "48 V is there". hot = the hot tool has its 24 V. lamp = the safety relay took the reset.
    order = which of the two contactors is the slow one."""
    out, what, state, spark, blown = [], None, None, False, False
    relay = armed = line = both = False         # the safety relay is on; it has seen the reset loop close; the arm has 48 V; both contactors are closed
    loop = True                                 # so a loop that is closed from the start does not count as a press
    opened, last48, told_run, gives = None, None, None, None    # when the safety relay went off; when the arm last had 48 V; since when the supply is told to run; when it last gave
    stopped = None                              # when the supply was last told to run
    odd = False                                 # one of its inputs went off without the other, and they have not both been off since
    permits = None                              # the watch holds the hot tool's contact shut: not yet, yes, not any more
    by = next((n for n in STOPS if str(failure[0]).startswith(n)), STOPS[0])                 # what stops the arm
    on, off, shut = dict.fromkeys(MAIN), dict.fromkeys(MAIN), dict.fromkeys(MAIN, False)     # since when each coil has power; when it last had; is its main contact closed
    ago = lambda t, then, most: then is not None and t - then < most

    def closed(name, moved):
        return state if what == name else CONTACTS[name][1] != moved

    for k in range(int(END / STEP)):
        t = k * STEP
        if t >= since:
            what, state = failure
        volts24 = what != "24 V"
        blown = blown or what == "fuse 0.25 A"
        pressed = PRESSED[0] <= t < PRESSED[1]
        inputs = [volts24 and closed(f"button, contact {i}", pressed and by == STOPS[0]) and closed(f"hold-to-run grip, contact {i}", not (pressed and by == STOPS[1]))
                  and closed(f"heat switch on the braking module, {i}", pressed and by == STOPS[2]) for i in (1, 2)]
        odd = any(inputs) and (odd or not all(inputs))
        ways_in = all(inputs) and not odd
        moved = {n: (on[n] is not None and t - on[n] >= PULLS[n][order]) or (on[n] is None and shut[n] and ago(t, off[n], DROPS[n])) for n in MAIN}
        follows = {n: moved[n] or shut[n] for n in MAIN}        # the small contacts are forced to go with the main one: with that one welded shut the telltale cannot close
        telltales = all(closed(f"{n}, its telltale contact", follows[n]) for n in ("K1", "K2", "K3"))
        before, loop = loop, closed("reset button", any(a <= t < b for a, b in RESET)) and telltales
        if relay and not ways_in:
            relay, opened = False, t
        delayed = relay or (volts24 and ago(t, opened, DELAY))
        quick = relay or (volts24 and ago(t, opened, QUICK))
        if delayed or not ways_in:
            armed = False
        elif loop and not before:
            armed = True
        elif armed and not loop:                # reset was pressed and is let go: on
            relay = delayed = quick = True
        # which contacts are closed, and so which points of the circuit have 24 or 48 V
        permits = True if permits is None and line else False if permits and (what == "computer" or not ago(t, last48, HEARD)) else permits
        there = ago(t, stopped, FALLS) if told_run is None else t - told_run >= COMES
        are = {"safety relay, 13-14, to the computer": quick, "safety relay, 23-24, to the computer and K4": quick, "\"48 V is there\", its contact": there,
               "safety relay, 37-38, to K1": delayed, "safety relay, 47-48, to K3 and K2": delayed, "K1, its contact to K2": follows["K1"], "K3, its contact to K2": follows["K3"],
               "the control board's contact for it": bool(permits)}
        ways = [CONTACTS[name][0] for name, moves in are.items() if closed(name, moves)]
        one_way = ONE_WAY
        if what == "diode shorted":
            ways += ONE_WAY
        if isinstance(what, tuple) and what[0] == "touch":
            ways.append(what[1:])
        if isinstance(what, tuple) and what[0] == "off":        # at the control board's end nothing arrives; the contact between the two wires of the hot tool's is there as well
            ways = [w for w in ways if not (what[1] in (OUT, BACK) and w == (OUT, BACK))]
        ways = tuple(ways)
        fused = reached(("24 fused",), ways, one_way)
        blown = blown or volts24 and RETURN in fused            # a short behind the small fuse
        sources = (("24",) if blown else ("24", "24 fused")) if volts24 else ()
        live = reached(sources, ways, one_way)
        lifted = reached((LINE,), ways, one_way) if ago(t, last48, FADES) else set()
        held = reached((LINE,), ways, one_way) if ago(t, last48, RESTS) else set()    # what holds a relay in that has pulled
        for n in MAIN:
            if COILS[n] in live | lifted or (on[n] is not None and COILS[n] in held):
                on[n], off[n] = t if on[n] is None else on[n], t
            else:
                on[n] = None
            shut[n] = closed(MAIN[n], moved[n])
        was, both = both, shut["K1"] and shut["K3"]
        spark = spark or both and not was and ago(t, gives, HOLDS)
        runs = (shut["K2"] or what == "always on") and not (what == "too hot" and since <= t < since + COOLS)
        told_run = (t if told_run is None else told_run) if runs else None
        stopped = t if runs else stopped
        gives = t if told_run is not None and t - told_run >= RAMP else gives
        last48 = t if both and ago(t, gives, HOLDS) and what != "fuse 10 A" else last48
        line = ago(t, last48, FADES)
        hears = lambda wire: wire in live | lifted and what != ("off", wire)
        signals = [hears(SAYS_1), hears(SAYS_2), hears(SAYS_48)]
        out.append((t, line, all(signals[:2]), signals, shut["K4"], relay))
    return out, spark


def board(rows):
    """What the control board makes of the box at the end of all this: "sets it up", or why not. The rule of Firmware/control/core/box.c, and the watch's trial of the hot tool's contact."""
    opened, unasked, there, go = [False, False], False, False, False
    for _, _, _, (*quick, there), *_ in rows:
        if all(quick) and not go:
            go = True
        elif not all(quick):
            if go:
                opened, go = [False, False], False
            opened, unasked = [o or not q for o, q in zip(opened, quick)], there
    return ("refuses: \"stop\"" if not go else "refuses: a stuck contact" if not all(opened) else "refuses: 48 V unasked" if unasked else "refuses: no word of 48 V" if not there
            else "sets it up, does not heat" if rows[-1][4] else "sets it up")


def tried(failure):
    """What came of it: a dict of what is printed, and what is wrong about it."""
    wrong, cells = set(), []
    for since in (0.0, BREAKS):
        for order in (0, 1):
            rows, spark = run(failure, since, order)
            first = lambda so, start: next((r[0] for r in rows if r[0] >= start and so(r)), END)
            starts = any(r[1] for r in rows if r[0] < BREAKS)
            lost = first(lambda r: not r[1], BREAKS)                                          # no drive any more
            warned = first(lambda r: not r[2], BREAKS) if failure[0] != "computer" else END   # the computer brakes
            again = any(r[1] for r in rows if PRESSED[0] + LATEST < r[0] < RESET[1][0])
            late = first(lambda r: not r[1], PRESSED[0]) > PRESSED[0] + LATEST
            lit = [r[0] for r in rows if PRESSED[0] <= r[0] < RESET[1][0] and r[4]]
            dark = lit[-1] - PRESSED[0] + STEP if lit else 0.0
            runs = any(r[1] for r in rows if r[0] > RESET[1][1])
            taken = any(r[5] for r in rows if r[0] > RESET[1][1])
            finds = board(rows) if failure[0] != "computer" else "-"
            wrong |= {words for so, words in (
                (late, "the arm drives on"), (again and not late, "it starts by itself"), (dark > (DARK if failure[0] == "nothing" else DARK_AT_LAST) and not finds.endswith("does not heat"), "the hot tool keeps its 24 V"),
                (failure in [(MAIN[n], True) for n in ("K1", "K2", "K3")] and taken, "reset is not refused"),
                (failure[0] == "nothing" and (spark or not starts or not runs or finds != "sets it up"), "it does not start, or sparks"),
                (failure[0] == "always on" and finds != "refuses: 48 V unasked", "the control board does not see it")) if so}
            back = lost < PRESSED[0] and any(r[1] for r in rows if lost < r[0] < PRESSED[0])
            cells.append((starts, any(r[5] for r in rows if r[0] < BREAKS), spark, lost, warned, back, runs, taken, dark, finds))
    return cells, wrong


def main() -> int:
    bad = []
    print(f"{'what is broken':<78}{'before the start':<18}{'while the arm runs':<44}{'button to no drive':<20}{'hot tool dark':<15}{'next reset':<12}the control board then")
    for failure, text in FAILURES:
        cells, wrong = tried(failure)
        (starts, took, *_), spark = cells[0], cells[0][2] or cells[1][2]
        _, _, _, lost, warned, back, runs, taken, _, finds = cells[2]
        if lost < PRESSED[0]:
            then = f"stops, {'braked' if lost - warned > 0.4 else 'a plain cut'}, {lost - BREAKS:.2f} s{'; 48 V comes back' if back else ''}"
        else:
            then = "runs on" if warned >= PRESSED[0] else "the computer brakes it"
        button = "-" if lost < PRESSED[0] else f"{lost - PRESSED[0]:.2f} s{'' if lost - warned > 0.4 and warned >= PRESSED[0] else ', unbraked'}"
        dark = max(c[8] for c in cells)
        print(f"{text:<78}{('starts, sparks' if spark else 'starts') if starts else 'no 48 V' if took else 'refused':<18}{then:<44}{button:<20}{f'{dark:.2f} s' if dark < RESET[1][0] - PRESSED[0] - 0.01 else 'never':<15}"
              f"{f"{'runs':<12}{finds}" if runs else 'no 48 V' if taken else 'refused'}{'   WRONG: ' + ', '.join(sorted(wrong)) if wrong else ''}")
        bad += [(text, wrong)] if wrong else []
    print("The hot tool may stay lit for some seconds with one part broken: its own board goes on regulating the heater, and a second switch there cuts it above 320 °C without any program."
          " The nozzle is hot for minutes after any stop.")
    for text, wrong in bad:
        print(f"FAIL  {text}: {', '.join(sorted(wrong))}")
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
