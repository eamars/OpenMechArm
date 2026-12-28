"""The stop circuit in the power box, tried with every part of it broken in turn: the circuit of docs/pictures/power-box.svg.

Run:  python sim/stop.py              prints one line per failure; about a second

Each failure is tried twice: there before the arm is started, and happening while it runs. Then the emergency stop button is pressed and
let go, and reset is pressed. With a broken contact of the grip or of the heat switch, it is that one that opens and closes again, not the button. Asked for:
- the arm has lost its drive within 0.7 s of the button, whatever is broken
- letting the button go never starts it again
- with nothing broken, the contactor closes on a dead line
- the control board sets the arm up when nothing is broken, and not when the 48 V supply runs on by itself
Shown besides: which failures the circuit finds by itself, by refusing the next reset; and which of the others the control board finds then, by its rule for the box's three signals
(Firmware/control/core/box.h; tried with the firmware itself in sim/bus_check.py).

A joint drives only with both safety channels at 24 V and 48 V on the line (EYOU's manual, 4.2.5). The safety relay is taken from its
sheet (Omron G9SE-221-T05): both its inputs closed, then reset pressed and let go; its delayed contacts open 0.5 s, 10 % more or less, after an input,
and its own 15 ms. If one input goes off and the other does not, it starts again only after both have been off (its instruction sheet, "Fault Detection").
Not in here: two failures at once, and a crushed cable that joins the two wires of one button contact, which acts like that contact staying closed.
"""

from __future__ import annotations

import sys

STEP = 0.002                # s
DELAY = 0.565               # s: the safety relay's 0.5 s and its 10 %, and the 15 ms it takes to answer
PULLS = {"stop contactor": 0.072, "supply relay": 0.005}        # s: how long each takes to close, on the bad side: the contactor late, the relay early
DROPS = {"stop contactor": 0.024, "supply relay": 0.020}        # s: and to open, at most (their sheets)
RAMP = 0.0                  # s: the supply gives 48 V this long after it is told to run. Its sheet says 1 s; taken as nothing, the bad side for the contactor
HOLDS = 0.1                 # s: the supply's own capacitors keep feeding the arm this long after it is told to stop (assumed)
FADES = 0.078               # s: the arm runs on from its own capacitors, idle, with the most that may be on its boards (python sim/supply.py). The resistor that empties them is
#                             not counted: that is the bad side
COMES, FALLS = 1.0, 1.0      # s: the diode module's DC OK contact, "48 V is there": so long after the supply is told to run, and to stop (docs/electrics.md, the power box alone)
LATEST = 0.7                # s: button to no drive. The three above and the contactor's: 0.67

# every contact, and the state it is in when nothing holds it
CONTACTS = {
    "button, contact 1": True, "button, contact 2": True, "hold-to-run grip, contact 1": False, "hold-to-run grip, contact 2": False,
    "heat switch on the braking module, 1": True, "heat switch on the braking module, 2": True, "reset button": False,
    "safety relay, contact 1 to the computer": False, "safety relay, contact 2 to the computer": False,
    "\"48 V is there\", its contact to the computer": False,
    "safety relay, delayed contact 1": False, "safety relay, delayed contact 2": False,
    "stop contactor": False, "stop contactor, its telltale contact": True, "stop contactor, its contact to the supply relay": False,
    "supply relay": False, "supply relay, its telltale contact": True,
}
FAILURES = [(("nothing", None), "nothing broken")]
FAILURES += [((name, state), f"{name}: {'stays closed' if state else 'stays open, or a wire off'}") for name in CONTACTS for state in (True, False)]
FAILURES += [((name, None), text) for name, text in (
    ("computer", "the computer is dead"), ("24 V", "the 24 V fails"), ("48 V on 1", "48 V touches safety wire 1 in the arm"),
    ("48 V on both", "48 V touches both safety wires in the arm"), ("wires touch", "the two safety wires touch each other"),
    ("diode shorted", "a diode in a safety wire lets current back"), ("wire 1 open", "safety wire 1 breaks, or its fuse or diode opens"),
    ("inputs off", "the joints' safety inputs are switched off, as shipped"), ("always on", "the wires that switch the supply touch: it always runs"),
    ("too hot", "the supply gets too hot, stops, and comes back by itself"))]
# what the person does: from, to, in s
PRESSED, RESET = (4.0, 6.0), ((0.5, 0.9), (9.0, 9.4))
END = 11.0
BREAKS = 3.0                # s: when it breaks, if it breaks while the arm runs
COOLS = 0.5                 # s: a supply that got too hot comes back after this long


STOPS = ("button", "hold-to-run grip", "heat switch on the braking module")      # what opens both inputs of the safety relay, each with two contacts


def run(failure, since, diodes=True):
    """One go, with the failure there from a time on. Returns [(time, driving, told, signals)] and whether the contactor ever closed on a live line.
    told = the computer hears 'you may drive' on all its inputs. signals = what the control board reads: the relay's two quick contacts, and "48 V is there". diodes = one in each safety wire, so that nothing flows back from the arm."""
    out, what, spark = [], None, False
    relay = armed = line = False                # the safety relay is on; it has seen the reset loop close; the arm has 48 V
    loop = True                                 # so a loop that is closed from the start does not count as a press
    opened, last48, told_run, gives = None, -1.0, None, -1.0    # when the safety relay went off; when the arm last had 48 V; since when the supply is told to run; when it last gave
    stopped = -FALLS                            # when the supply was last told to run
    odd = False                                 # one of its inputs went off without the other, and they have not both been off since
    by = next((n for n in STOPS if failure[0].startswith(n)), STOPS[0])                      # what stops the arm
    names = ("stop contactor", "supply relay")
    on, off, shut = dict.fromkeys(names), dict.fromkeys(names, -1.0), dict.fromkeys(names, False)       # since when each coil has power; when it last had; is its main contact closed

    def closed(name, moved):
        return state if what == name else CONTACTS[name] != moved

    for k in range(int(END / STEP)):
        t = k * STEP
        if t >= since:
            what, state = failure
        volts24 = what != "24 V"
        pressed = PRESSED[0] <= t < PRESSED[1]
        inputs = [volts24 and closed(f"button, contact {i}", pressed and by == STOPS[0]) and closed(f"hold-to-run grip, contact {i}", not (pressed and by == STOPS[1]))
                  and closed(f"heat switch on the braking module, {i}", pressed and by == STOPS[2]) for i in (1, 2)]
        odd = any(inputs) and (odd or not all(inputs))
        ways = all(inputs) and not odd
        moved = {n: (on[n] is not None and t - on[n] >= PULLS[n]) or (on[n] is None and 0 <= off[n] and t - off[n] < DROPS[n] and shut[n]) for n in names}
        # a telltale is forced to follow its main contact: with that one welded shut it cannot close
        telltales = all(closed(f"{n}, its telltale contact", moved[n] or shut[n]) for n in names)
        before, loop = loop, closed("reset button", any(a <= t < b for a, b in RESET)) and telltales
        if relay and not ways:
            relay, opened = False, t
        delayed = relay or (volts24 and opened is not None and t < opened + DELAY)
        if delayed or not ways:
            armed = False
        elif loop and not before:
            armed = True
        elif armed and not loop:                # reset was pressed and is let go: on
            relay = delayed = True
        # 24 V behind each delayed contact. Without the diodes, 48 V on a safety wire feeds back into here, and so holds the coils in
        back = line and (not diodes or what == "diode shorted")
        node = [(closed(f"safety relay, delayed contact {i}", delayed) and volts24) or (back and what in touched) for i, touched in ((1, ("48 V on 1", "48 V on both")), (2, ("48 V on both",)))]
        if what == "wires touch" and not diodes:
            node = [any(node)] * 2
        fed = {"stop contactor": node[0], "supply relay": node[1] and closed("stop contactor, its contact to the supply relay", moved["stop contactor"])}
        for n in names:
            if fed[n]:
                on[n], off[n] = t if on[n] is None else on[n], t
            else:
                on[n] = None
            was, shut[n] = shut[n], closed(n, moved[n])
            if n == "stop contactor" and shut[n] and not was and t - gives <= HOLDS and gives >= 0:
                spark = True
        runs = (shut["supply relay"] or what == "always on") and not (what == "too hot" and since <= t < since + COOLS)
        told_run = (t if told_run is None else told_run) if runs else None
        if told_run is not None and t - told_run >= RAMP:
            gives = t
        live = gives >= 0 and t - gives <= HOLDS                            # 48 V in front of the contactor
        last48 = t if shut["stop contactor"] and live else last48
        line = last48 >= 0 and t - last48 <= FADES
        wire = [(node[0] and what != "wire 1 open") or (what in ("48 V on 1", "48 V on both") and line), node[1] or (what == "48 V on both" and line)]
        if what == "wires touch":
            wire = [any(wire)] * 2
        signals = [volts24 and closed(f"safety relay, contact {i} to the computer", relay) for i in (1, 2)]
        told = all(signals) and told_run is not None
        stopped = t if runs else stopped
        there = t - told_run >= COMES if runs else t - stopped < FALLS and stopped > 0
        signals.append(volts24 and closed("\"48 V is there\", its contact to the computer", there))
        out.append((t, line and (all(wire) or what == "inputs off"), told, signals))
    return out, spark


def board(signals):
    """What the control board makes of the box's signals at the end of all this: "sets it up", or why not. The rule of Firmware/control/core/box.c."""
    opened, unasked, there = [False, False], False, False
    go = False
    for *quick, there in signals:
        if all(quick) and not go:
            go = True
        elif not all(quick):
            if go:
                opened, go = [False, False], False
            opened, unasked = [o or not q for o, q in zip(opened, quick)], there
    return ("refuses: \"stop\"" if not go else "refuses: a stuck contact" if not all(opened) else "refuses: 48 V unasked" if unasked else "sets it up" if there else "refuses: no word of 48 V")


def main() -> int:
    bad = 0
    print(f"{'what is broken':<74}{'before the start':<18}{'while the arm runs':<44}{'button to no drive':<20}{'next reset':<12}the control board then")
    for failure, text in FAILURES:
        cells = []
        for since in (0.0, BREAKS):
            told, spark = run(failure, since)
            starts = any(d for t, d, *_ in told if t < BREAKS)
            lost = next((t for t, d, *_ in told if t >= BREAKS and not d), END)          # no drive any more
            warned = next((t for t, _, m, _ in told if t >= BREAKS and not m), END) if failure[0] != "computer" else END     # the computer brakes
            again = any(d for t, d, *_ in told if PRESSED[0] + LATEST < t < RESET[1][0])
            back = lost < PRESSED[0] and any(d for t, d, *_ in told if lost < t < PRESSED[0])
            late = next((t for t, d, *_ in told if t >= PRESSED[0] and not d), END) > PRESSED[0] + LATEST
            bad += again or late or (failure[0] == "nothing" and (spark or not starts))
            cells.append((starts, spark, lost, warned, again, back, any(d for t, d, *_ in told if t > RESET[1][1])))
            finds = board([s for *_, s in told]) if failure[0] != "computer" else "-"
            bad += failure[0] == "nothing" and finds != "sets it up" or failure[0] == "always on" and finds != "refuses: 48 V unasked"
        (starts, spark, *_), (_, _, lost, warned, again, back, runs) = cells
        if lost < PRESSED[0]:
            then = f"stops, {'braked' if lost - warned > 0.4 else 'a plain cut'}, {lost - BREAKS:.2f} s{'; 48 V comes back' if back else ''}"
        else:
            then = "runs on" if warned >= PRESSED[0] else "the computer brakes it"
        button = "-" if lost < PRESSED[0] else f"{lost - PRESSED[0]:.2f} s{'' if lost - warned > 0.4 and warned >= PRESSED[0] else ', unbraked'}"
        print(f"{text:<74}{('starts, sparks' if spark else 'starts') if starts else 'refused':<18}{then:<44}{button + (' STARTS BY ITSELF' if again else ''):<20}{f"{'runs':<12}{finds}" if runs else 'refused'}")
    without, _ = run(("48 V on both", None), BREAKS, diodes=False)
    print(f"Without the diodes in the safety wires, 48 V touching both: the button {'does nothing' if without[-1][1] or any(d for t, d, *_ in without if t > PRESSED[0] + 2 * LATEST) else 'still works'}")
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
