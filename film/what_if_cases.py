"""The cases of docs/tool-change.md, "What if", that can be seen in the lock's metal: what is said beside each picture, and how the simulator is brought to the moment that shows it.

    python film/what_if.py run      does them all; film/what_if.py makes the pictures

A case's function gives what stands where at that moment, `Moment`, and what the arm said at the end. Nothing is put anywhere by hand, but for what no simulator has: a grain under
a ball and a broken spring, which come from the sums of film/lock.py, a switch that stands somewhere else on the flange, by CAD/tool_mount.py's sum of its lever, and a flange that
stands on the screws' heads, by its drawn mouths.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("film", "sim/apps", "sim", "Software", "CAD", "CAD/bought", "arm")) if p not in sys.path]

import dims as D  # noqa: E402

TOOL = "touch probe"
UNSEEN, HELP, ITSELF = "not noticed", "somebody has to help", "put right by the arm"
CASES = {}


def case(part, title, happens, notices, does="", **how):
    """how: `shows`, the two views, each with what is named in it; `more`, blocks that only this case has; `off`, mm the switch stands further out than it is set."""
    def keep(f):
        CASES[f.__name__] = dict(part=part, title=title, happens=happens, notices=notices, does=does, get=f, **how)
        return f
    return keep


# ---- the simulator

def moment(there, **more):
    """Where the parts are, in the frame of the holder as it should stand."""
    from holders import tool_change
    home, d = np.linalg.inv(tool_change.holder_at(there.name)), there.data

    def pose(body, face=np.eye(4)):
        p = np.eye(4)
        p[:3, :3], p[:3, 3] = d.xmat[body].reshape(3, 3), d.xpos[body] * 1000
        return home @ p @ face
    face = tool_change.FACE
    return {"flange": pose(there.link, face), "tool": pose(there.body, face), "holder": pose(there.holder), "wrist": pose(there.model.body("link5").id), "ring": there.ring,
            "locked": bool(there.locked), "gap": float(there.gap[0]), "press": float(there.press), "studs": there.at_studs(), **more}


def ready(**how):
    import change_check as C
    return C.ready(TOOL, **how)


def until(there, wants, when, after=0.0, tells=False):
    """A change, and the moment at which `when` is so for the first time, or so many seconds later. The arm's last words with it."""
    import change_check as C
    got, since = [], []

    def look(change):
        if not since and when(change):
            since.append(there.arm.clock.now)
        if since and not got and there.arm.clock.now - since[0] >= after:
            got.append(moment(there, during=change.says))
    if tells:                           # what the switch says changes between two of the program's looks
        there.arm.clock.every(0.001, lambda: got.append(moment(there)) if not got and when(None) else None)
    its, seen, _ = C.go(there, TOOL if wants else None, meanwhile=look)
    end = its.failed or "done"
    if not got:
        raise RuntimeError(f"it never came to that: {end}")
    return {**got[0], "said": end, "most": seen.press, "end": moment(there)}


def after(there, wants, during=None):
    """A change, and where everything stands when it is over."""
    import change_check as C
    its, seen, _ = C.go(there, TOOL if wants else None, meanwhile=during)
    return {**moment(there), "said": its.failed or "done", "most": seen.press}


def led_out(there):
    import change_check as C
    asks = C.asked_by_hand(there)
    return asks("set up") or asks("switch on") or asks("lead out") or "led out"


def by_hand(ring):
    """On the flange, its ring so many degrees from locked, and shown where a tool lies in its holder."""
    from holders import tool_change
    there = ready(on=True)
    there.data.qpos[there.at["lock ring"]] = math.radians(ring)
    there.arm.clock.run(0.3)
    m = moment(there)
    to = np.linalg.inv(tool_change.holder_at(TOOL)) @ tool_change.held(TOOL) @ np.linalg.inv(m["flange"])
    return {**m, "flange": to @ m["flange"], "tool": to @ m["tool"], "wrist": to @ m["wrist"], "said": there.board.link.tool_words}


def says_shut(before):
    """Taking the tool with a switch that says shut so many degrees before the ring is locked: the moment it does."""
    there = ready()
    there.sets_switch(before)
    return until(there, True, lambda _: there.locked and there.tells, tells=True)


def set_at():
    import tool_mount
    return tool_mount.set_at()


def slipped(by):
    """Degrees before locked at which the switch says shut when it stands so many mm further out than its key sets it."""
    import tool_mount
    at = np.arange(0.0, 12.0, 0.01)
    return float(np.interp(tool_mount.lever(set_at(), 0.0) + by, [tool_mount.lever(a, 0.0) + 1e-6 * a for a in at], at))


# ---- not noticed

@case(UNSEEN, "The switch was just set wrong, and a tool is put on by hand",
      "The switch says “shut” while the three heads still stand on the edge of their seats: held with full force, almost without a latch.",
      "Nothing, as nobody has read yet where this switch changes.",
      "Works with the tool. So after setting the switch, let the arm take a tool first.", off=1.2,
      shows=(("edge", [("on the edge, not in its seat", "head foot"), ("the seat ends here", "seat end", "below")]), ("switch", [("the lever is pressed already", "lever tip"), ("1.2 mm too far out", "switch", "below")])))
def set_wrong_by_hand():
    return by_hand(-5.0)


@case(UNSEEN, "The switch has slipped by 0.3 mm",
      "It says “shut” 0.3° earlier than it was set to. The heads are in their seats by then: no harm.",
      "Nothing. From half a millimetre on it would.", "Works on, rightly.", off=0.3,
      shows=(("edge", [("in its seat", "head foot"), ("the seat ends here", "seat end", "below")]), ("switch", [("0.3 mm too far out", "switch", "below")])))
def slipped_a_little():
    return says_shut(slipped(0.3))


@case(UNSEEN, "A holder stands 1 mm too low",
      "The ring lies that much higher between the studs. They still cover 1.8 mm of its edge, and hold it.",
      "Nothing.", "Changes the tool as usual. What this does to the hotend's filament tube waits for the hotend.",
      shows=(("open", [("the holder, 1 mm too low", "holder edge", "below")]), ("stud", [("so much of the ring is held", "ring edge")])))
def holder_too_low():
    there = ready(on=True, off=(0, 0, -1.0))
    return until(there, False, lambda _: there.ring < -29.0)


@case(UNSEEN, "One of the three spring stacks is broken",
      "One ball is hardly pressed any more, and the tool is not firm: it lifts there at 0.7 N·m at most. The heaviest tool asks for 3.3.",
      "Nothing.", "Works on with a tool that is not firm. A stack that is only a third weaker still holds.", more=("springs 1.3 broken",),
      shows=(("open", [("the broken stack", "spring")]), ("spring", [("a cracked disc pulls no more", "spring")])))
def broken_spring():
    there = ready()
    return {**after(there, True), "seat": True}


@case(UNSEEN, "A grain lies under a ball",
      "Up to 0.3 mm thick, as here, the lock shuts over it. The tool stands askew: 100 mm out it is up to 0.5 mm off.",
      "Nothing. If it is thicker the ring stops short, and J6 feels that.", "Works on, that much off.", more=("grain",),
      shows=(("open", [("here", "ball", "below")]), ("ball", [("a grain, 0.3 mm", "grain"), ("ball, in the tool", "ball", "below"), ("roller, in the flange", "roller")])))
def grain_under_a_ball():
    there = ready()
    return {**after(there, True), "seat": True, "grain": 0.3}


@case(UNSEEN, "A chip lies in the recess, on the one side",
      "The tool lies askew in its holder. A chip 2 mm thick is mostly noticed at once, as the ring cannot open.",
      "Nothing as it puts the tool back. The next time the ring stops too early.",
      "Then it goes up again without the tool. Where the chip lies a little further round, it stops while it locks, and somebody has to free the tool.", more=("chip",), chip=(180, 1.0),
      shows=(("open", [("1 mm thick", "chip", "below")]), ("recess, chip", [("the chip", "chip", "below"), ("the tool lies askew on it", "lobe over the chip")])))
def chip_not_noticed():
    there = ready(on=True, chip=(180, 1.0))
    return after(there, False)


@case(UNSEEN, "The 48 V die as the tool slides in",
      "The arm sinks until its brakes hold, and its flange lands on the holder's plate. At a holder on the bench it is the wrist's bracket. It leaves a nick; the lock stays shut.",
      "Once there is power again: that the power was gone. Not that it stands on the holder.",
      "“Lead out” refuses, as the arm no longer stands where a tool belongs.", more=("wrist", "posts"),
      shows=(("side", [("wrist bracket", "wrist edge"), ("holder's plate, on its posts", "plate, this side", "below")]), ("side, close", [("here the flange lands", "landed")])))
def power_dies_sliding_in():
    there, since, hit, presses = ready(on=True), [], [], []

    def lands():
        presses.append(there.press)
        force, where = contacts(there, "/ link6", "holder,")
        if force > 0:
            hit.append(where)
    import change as changes
    its = changes.Change(there.board.link, None)
    while not since or there.arm.clock.now - since[0] < 1.4:
        its.tick()
        if not since and its.says.startswith("putting"):
            since.append(there.arm.clock.now)
        there.arm.clock.run(0.005)
    there.arm.clock.every(0.001, lands)
    there.arm.power(0.0)
    there.board.restart()
    there.arm.clock.run(1.5)
    out = moment(there, touching=hit[-1], most=float(np.convolve(presses, np.ones(10) / 10, "valid").max()))
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    return {**out, "said": led_out(there)}


# ---- noticed, but somebody has to help

@case(HELP, "A tool is put on by hand, and its ring is not at its end",
      "The heads stand on the edge of their seats, almost without a latch.",
      "The switch, set right, does not say “shut”: its lever is still out in the ring's hollow.",
      "Gives the tool no power and begins no job, until somebody squeezes the lever end to its rest.",
      shows=(("edge", [("on the edge, not in its seat", "head foot"), ("the seat ends here", "seat end", "below")]), ("switch", [("the lever is not pressed", "lever tip")])))
def on_by_hand():
    return by_hand(-5.5)


@case(HELP, "The switch under the ring stands wrong",
      "The lock works, but the switch says “shut” too early: here, set without its gauge, 4.2° before locked, with the heads not in their seats.",
      "How far before locked the switch changed. That has to be 1.2 to 3.1°, and as at its first tools: a slip of half a millimetre shows.",
      "Opens the lock again, leaves the tool, and asks for the switch to be set.", off=1.1,
      shows=(("edge", [("not in its seat yet", "head foot"), ("the seat ends here", "seat end", "below")]), ("switch", [("pressed too early", "lever tip"), ("1.1 mm too far out", "switch", "below")])))
def switch_stands_wrong():
    return says_shut(4.2)


@case(HELP, "A lever end comes down on a stud",
      "The holder is 2 mm off along the way a tool slides in, and turned by 0.8°. The ring lies on the stud, here with about 300 N.",
      "Here, at the touch probe's holder, a knock. On the bench mostly nothing. If a tool is to be taken: something is in the way.",
      "Here it stops, and “lead out” brings the tool along. On the bench J6's first press takes the lever end off the stud. Without a tool it goes up again.",
      shows=(("stud on", [("the lever end lies on the stud", "on the stud")]), ("levers", [("no air here", "air, less")])))
def lever_on_a_stud():
    from holders import tool_change
    there = ready(on=True, off=tuple(2.0 * tool_change.into(tool_change.TOOLS.index(TOOL))), turned=0.8)
    return on_top(there, False)


@case(HELP, "A holder is 3 mm too high",
      "The tool meets the holder's plate as it slides in, with up to 220 N. It leaves a nick.",
      "A joint falls behind, or the tool's sensor feels a knock.",
      "Stops there with the tool on. At this height “lead out” stops as well, and somebody has to help. Up to 2.5 mm it brings the tool along.",
      shows=(("open", [("3 mm too high", "holder edge", "below")]), ("knock", [("the tool meets the plate", "touching")])))
def holder_too_high():
    return hardest(ready(on=True, off=(0, 0, 3.0)), False, f"/ {TOOL}", "holder,")


@case(HELP, "The holder is full",
      "The tool meets the one that lies there, as it slides in.",
      "A joint falls behind, or the tool's sensor feels a knock.", "Stops there with the tool on. “Lead out” brings it along.", more=("another tool",),
      shows=(("above, wide", [("another tool lies here", "another"), ("the arm brings its own", "flange top", "below")]), ("knock", [("the two meet", "touching")])))
def holder_full():
    return hardest(ready(on=True, full=True), False, "", "another tool")               # whatever of the arm meets it


@case(HELP, "The ring jams half way",
      "The heads stand on the ramps, still pulled by the springs. J6 pushes with all it has, and the ring stands that.",
      "The end comes too early, and at the wrong angle.",
      "Turns the ring back and says where it stopped. If it does not turn back either, the arm stays and holds the tool.",
      shows=(("above", [("the ring turns no further", "ring lever")]), ("head", [("half way, on the ramp", "head foot")])))
def ring_jams():
    there = ready(on=True)
    there.jam(-15.0)
    return until(there, False, lambda _: there.ring < -14.5, 0.1)


@case(HELP, "The ring does not shut any more, and the tool has to come off",
      "One end of the ring's way is missing to measure from, so an open ring might still hold a head.",
      "The shut end comes too early, twice.",
      "Opens the ring as far as it goes, leaves the tool and stops close over the holder. Somebody has to look whether the tool lies there.",
      shows=(("open", [("the arm waits, 16 mm over it", "flange top"), ("the tool lies in its holder", "tool edge", "below")]), ("above", [])))
def does_not_shut():
    there = ready()
    there.shuts, there.opens = -5.0, -7.0
    there.jam(-4.2)

    def stops(change):
        if there.ring > -6.0 and change.says == f"shutting the {TOOL}'s lock ring" and there.board.state == "on":
            there.board.stop()
    after(there, True, stops)
    there.arm.clock.run(1.0)
    said = led_out(there)
    return {**moment(there), "said": said}


@case(HELP, "A chip lies in the recess, on the other side",
      "The tool cannot turn with J6 the whole way, and the ring stands still too early.",
      "The end comes too early, both ways.", "Stays at the holder. “Lead out” refuses.", more=("chip",), chip=(0, 1.0),
      shows=(("open", [("1 mm thick", "chip", "below")]), ("recess, chip", [("the chip", "chip", "below")])))
def chip_noticed():
    return after(ready(chip=(0, 1.0)), True)


@case(HELP, "The studs do not hold the ring",
      "Here they have broken off. The ring turns with J6, and the heads stay where they are on it.",
      "J6 feels no end.", "Stays at the holder and holds the tool.", more=("holder, no studs",), instead={"holder": "holder, no studs"},
      shows=(("above", [("nothing holds the lever end", "ring lever")]), ("head", [("the head has not moved on the ring", "head foot")])))
def no_studs():
    there = ready(on=True)
    there.studs(False)
    return after(there, False)


@case(HELP, "The lock is open, but the tool sticks to the flange",
      "It comes along as the arm rises.", "3 mm up, the pin still feels the tool.",
      "Lowers it again and waits over the holder.",
      shows=(("open", [("free of the ring", "head top"), ("and yet the tool comes along", "tool edge", "below")]), ("recess", [("3 mm up", "lobe")])))
def tool_sticks():
    there = ready(on=True)
    there.sticks = True
    return until(there, False, lambda _: there.ring < -25 and there.data.xpos[there.body][2] * 1000 - there.lies > 2.8)


@case(HELP, "The ring's switch is stuck shut",
      "Nothing: the lock works, and lets the tool go.",
      "The tool is gone, and the switch never said that the ring was open.",
      "Stands over the holder, gives no power and goes nowhere until somebody has looked.",
      shows=(("open", [("the tool is in its holder", "tool edge", "below")]), ("switch", [("the lever is out, the switch still says “shut”", "lever tip")])))
def switch_sticks():
    there = ready(on=True)
    there.board.own.mount.stuck = True
    return after(there, False)


@case(HELP, "Emergency stop with the ring half turned",
      "The arm brakes and stands. Friction keeps the ring where it is, and the tool hangs on its heads.",
      "The control board has stopped it.",
      "Nothing by itself. After the reset “lead out” works, however far the ring is open. The same if the computer hangs or its wire breaks.",
      shows=(("above", [("the ring stays half open", "ring lever")]), ("head", [("still held, on the ramp", "head foot")])))
def emergency_stop():
    there = ready(on=True)

    def stops(change):
        if there.ring < -14.0 and there.board.state == "on":
            there.board.stop()
    after(there, False, stops)
    there.arm.clock.run(1.0)
    return {**moment(there), "said": led_out(there)}


@case(HELP, "The 48 V die with the ring half turned",
      "The arm presses on the holder with up to 220 N until its brakes hold. The ring stays where it is.",
      "Once there is power again: that the power was gone.", "“Lead out” works. At the touch probe's holder, if the tool was being put back, it first stops with a knock and works the second time.",
      shows=(("open", [("the holder carries the arm", "recess floor", "below")]), ("head", [("the ring has not moved", "head foot")])))
def power_dies_half_turned():
    import change as changes
    there = ready(on=True)
    its = changes.Change(there.board.link, None)
    while there.ring > -15.0:
        its.tick()
        there.arm.clock.run(0.005)
    there.arm.power(0.0)
    there.board.restart()
    there.arm.clock.run(1.5)
    out = moment(there)
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    return {**out, "said": led_out(there)}


@case(HELP, "The tool is gone, and its ring was never open",
      "That cannot be with a whole lock: until 5.8° open the heads hold.",
      "The tool's wire is open, and the switch never said that the ring was.",
      "“Lead out” goes up from the holder and no further, and asks somebody to look. No tool gets power.", hide=("tool",),
      shows=(("open", [("no tool", "flange face", "below")]), ("above", [("the ring, all but shut", "ring lever")])))
def tool_vanished():
    there = ready(on=True)

    def stops(change):
        if there.ring < -2.0 and there.board.state == "on":
            there.board.stop()
    after(there, False, stops)
    there.arm.clock.run(1.0)
    there.takes_away()
    there.arm.clock.run(0.1)
    return {**moment(there), "said": led_out(there)}


# ---- noticed or not, and put right by the arm

@case(ITSELF, "The holder is up to 1 mm off",
      "The lever ends have 2 mm of air to the studs and go down between them. The recess draws tool and arm together.",
      "Nothing, and nothing has to.", "Changes the tool as usual. The same if the holder is turned by 0.8° as well: 32 of 32 tries with the hotend and the touch probe.",
      shows=(("levers", [("less air here", "air, less"), ("more here", "air, more", "below")]), ("open", [("1 mm off", "holder edge", "below")])))
def one_mm_off():
    from holders import tool_change
    there = ready(on=True, off=tuple(1.0 * tool_change.into(tool_change.TOOLS.index(TOOL))))
    return until(there, False, lambda change: change.says.startswith("opening"))


@case(ITSELF, "The holder is 2 mm off, and a tool is to be taken",
      "The screw heads miss the bevelled mouths of their ways, which draw in what is up to 1.75 mm off. The flange stands on them. By the drawing: the simulator has no such mouths.",
      "Something is in the way 14 mm over the tool's place, and no tool is felt.", "Goes up again without the tool.",
      on_heads=True, shows=(("open", [("2 mm off", "holder edge", "below")]), ("mouth", [("the head misses its way", "head top"), ("bevelled mouth", "mouth", "below")])))
def misses_the_mouths():
    there = ready(off=(2.0, 0, 0))
    return until(there, True, lambda _: there.gap[0] < 14.0)


@case(ITSELF, "A waiting tool was knocked",
      "It creeps by 0.7 mm at most in its recess.", "Nothing, and nothing has to.", "Takes it as usual.", hide=("flange", "ring"),
      shows=(("above", [("the tool, waiting", "tool edge", "below")]), ("recess", [("0.7 mm to the side, no further", "lobe")])))
def knocked():
    import change_check as C
    there = ready()
    at = there.at[there.name]
    there.data.qpos[at:at + 2] += np.array([0.6, 0.4]) / 1000
    there.arm.clock.run(0.3)
    out = moment(there)
    its, _, _ = C.go(there, TOOL)
    return {**out, "said": its.failed or "done"}


@case(ITSELF, "J6 stops with the heads not over the edge",
      "The tool is held with full force, but without a latch. The same if the arm is stopped just before the ring is shut.",
      "The end comes too early. The switch says so too, if it was set right.",
      "Turns the ring back and leaves the tool. “Lead out” presses the ring to its end first.",
      shows=(("edge", [("on the edge", "head foot"), ("the seat ends here", "seat end", "below")]), ("above", [("4° short of locked", "ring lever")])))
def not_over_the_edge():
    there = ready()
    there.jam(-4.2)
    return until(there, True, lambda _: there.ring > -4.5, 0.05)


@case(ITSELF, "The ring opens 1 to 3° too little",
      "One head may stay caught while the other two are free, and the tool would hang from it.",
      "The way between the ring's two felt ends is too short.",
      "Goes down onto the tool again, shuts the ring and brings the tool back. After a stop, “lead out” opens the ring to the last degree first.",
      shows=(("head", [("this head is still caught", "head foot")]), ("above", [("1° short of its end", "ring lever")])))
def one_head_caught():
    import change_check as C
    there = ready(on=True)
    C.ends_short(there, 1.0, 0)
    return until(there, False, lambda _: there.ring < -28.9, 0.15)


@case(ITSELF, "The tool does not lie down in its recess",
      "Something lies under it: here two things 4 mm thick.", "It feels the tool 4 mm too high.", "Goes up again without it.", more=("things",), under=4.0,
      shows=(("open", [("something under the tool", "thing", "below")]), ("recess", [("4 mm too high", "lobe")])))
def lies_too_high():
    there = ready(off=(0, 0, 4.0))
    return until(there, True, lambda _: there.gap[0] < 1.0)


@case(ITSELF, "The arm comes with its ring shut",
      "The ring meets the heads 7 mm over the tool's place, before a lever end can meet a stud.",
      "Something is in the way, and no tool is felt.", "Goes up again, having pressed with 130 N, and with 280 at the touch probe's holder.",
      shows=(("open", [("no way through for the head", "head top")]), ("above", [("the ring is shut", "ring lever")])))
def comes_shut():
    there = ready()
    there.data.qpos[there.at["lock ring"]] = 0.0
    there.arm.clock.run(0.1)
    low = [1e9]

    def lowest(change):
        if there.gap[0] < low[0] - 1e-3:
            low[0] = float(there.gap[0])
            low[1:] = [moment(there)]
    out = after(there, True, lowest)
    return {**low[1], "said": out["said"], "most": out["most"]}


@case(ITSELF, "The holder is empty",
      "The flange meets nothing.", "No tool is felt.", "Goes up again.", hide=("tool",),
      shows=(("open", [("empty", "recess floor", "below")]), ("above", [])))
def holder_empty():
    there = ready(empty=True)
    low = [1e9]

    def lowest(change):
        z = there.data.xpos[there.link][2]
        if z < low[0] - 1e-6:
            low[0] = float(z)
            low[1:] = [moment(there)]
    out = after(there, True, lowest)
    return {**low[1], "said": out["said"]}


# ---- what touches where

def contacts(there, first, second, level=None):
    """The hardest place at which a shape called `first` touches one called `second`: N, and where, in the holder's frame. level: only where they stand on each other, or only where not."""
    import mujoco
    from holders import tool_change
    m, d, home = there.model, there.data, np.linalg.inv(tool_change.holder_at(there.name))
    name = lambda g: m.geom(g).name + " / " + m.body(m.geom_bodyid[g]).name
    best, force = (0.0, None), np.zeros(6)
    for k, c in enumerate(d.contact[: d.ncon]):
        a, b = map(name, c.geom)
        if not (first in a and second in b or first in b and second in a) or level is not None and (abs(c.frame[2]) > 0.7) != level:
            continue
        mujoco.mj_contactForce(m, d, k, force)
        if force[0] > best[0]:
            best = float(force[0]), (home @ [*(c.pos * 1000), 1.0])[:3].tolist()
    return best


def hardest(there, wants, first, second, level=None):
    """A change, and the moment at which these two press each other hardest."""
    most, kept = [0.0], []

    def look():
        force, where = contacts(there, first, second, level)
        if force > most[0] * 1.02:
            most[0], kept[:] = force, [moment(there, touching=where, force=force)]
    there.arm.clock.every(0.002, look)
    out = after(there, wants)
    if not kept:
        raise RuntimeError(f"{first} never touched {second}: {out['said']}")
    return {**kept[0], "said": out["said"], "end": {k: v for k, v in out.items() if k != "end"}}


def on_top(there, wants):
    return hardest(there, wants, "lock ring", "holder,", True)
