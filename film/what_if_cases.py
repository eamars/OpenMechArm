"""The cases of docs/tool-change.md, "What if", that can be seen in the lock's metal: what is said beside each picture, and how the simulator is brought to the moment that shows it.

    python film/what_if.py run      does them all; film/what_if.py makes the pictures

Each has the number of its row on that page. Figures stay there: beside a picture they went stale. A case's function gives what stands where at that moment, `moment`, and what the arm said
at the end. Nothing is put anywhere by hand, but for what no simulator has: a pad that is missing, a chip on a ramp and a grain under a ball, by the sums of CAD/lock_what_if.py; a screw's head
that lies too low; a switch that stands somewhere else on the flange, by CAD/tool_mount.py's sum of its lever; and a flange that stands on the screws' heads, by its drawn mouths.
"""

from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("film", "sim/apps", "sim", "Software", "CAD", "CAD/bought", "arm")) if p not in sys.path]

import dims as D  # noqa: E402

TOOL = "hotend"
CASES = {}


def case(number, title, happens, notices, does="", **how):
    """how: `shows`, the two views, each with what is named in it; `more`, blocks that only this case has; `hide`, those it has not; `off`, mm the switch stands further out than it is set."""
    def keep(f):
        CASES[f.__name__] = dict(number=number, title=title, happens=happens, notices=notices, does=does, get=f, **how)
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
            "locked": bool(there.locked), "tells": bool(there.tells), "gap": float(there.gap[0]), "press": float(there.press), "studs": there.at_studs(), **more}


def ready(**how):
    import change_check as C
    return C.ready(TOOL, **how)


def until(there, wants, when, after=0.0):
    """A change, and the moment at which `when` is so for the first time, or so many seconds later. The arm's last words with it."""
    import change_check as C
    got, since = [], []

    def look(change):
        if not since and when(change):
            since.append(there.arm.clock.now)
        if since and not got and there.arm.clock.now - since[0] >= after:
            got.append(moment(there, during=change.says))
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


def lowest(there):
    """The arm comes to take the tool, and the moment at which it is lowest."""
    low = [1e9]

    def look(change):
        z = there.data.xpos[there.link][2]
        if z < low[0] - 1e-6:
            low[0] = float(z)
            low[1:] = [moment(there)]
    out = after(there, True, look)
    return {**low[1], "said": out["said"], "most": out["most"]}


def led_out(there):
    import change_check as C
    asks = C.asked_by_hand(there)
    return asks("set up") or asks("switch on") or asks("lead out") or "led out"


def by_hand(ring):
    """On the flange, its ring so many degrees from where it shuts, and shown where a tool lies in its holder, though it is not at one."""
    there = ready(on=True)
    there.data.qpos[there.at["lock ring"]] = math.radians(ring)
    there.arm.clock.run(0.3)
    return {**moment(there), "seat": True, "said": there.board.link.tool_words}


@lru_cache
def ring_gives():
    import ring
    return ring.Ring().give(D.MOUNT_TURN) + np.eye(3) * 3e-5            # as CAD/lock_what_if.py has it


def tight(**wrong):
    """On the flange, and the ring where J6 would stop at the least pull, by CAD/lock_what_if.py: from where it shuts as drawn, degrees."""
    import lock_what_if
    turned, firm = lock_what_if.shuts(ring_gives(), **wrong)[0]
    return {**by_hand(0.0), "ring": turned - D.MOUNT_TURN, "said": f"by the sum tight {turned:.1f} from open, a ball lifts at {firm:.1f} N·m"}, turned


# ---- not noticed

@case(1, "A pad is missing in the flange", "The ring tilts onto the two that are left. It hardly pulls at two of the three heads, and the tool rocks.",
      "Nothing: the lock gets tight all the same.", "Works on with a tool that is not firm.",
      shows=(("behind", [("its pocket is empty", "pocket")]), ("ramp 3", [("here the ring lies on the flange", "ring on the wall"), ("no pad in its pocket", "pocket, cut", "below")])))
def pad_missing():
    import lock_what_if
    m, turned = tight(missing=2)
    return {**m, "tilts": (0.0, 0.0, lock_what_if.DOWN(turned))}


CHIP = 0.4                              # mm


@case(2, "A hard chip lies between a ramp and its pad", "The ring lies on the chip and tilts. The head across from it is not pulled at all.",
      "Nothing, as long as the chip is thin.", "Works on with a tool that may rock. A thick chip stops the ring too early, and the tool is left.", more=("chip on a ramp",),
      shows=(("ramp 2", [("a chip", "chip on a ramp"), ("the pad", "pad 2", "below")]), ("head", [("air: nothing pulls at this head", "head foot")])))
def chip_on_a_ramp():
    m, _ = tight(pads=(0.0, CHIP, 0.0))
    return {**m, "tilts": (0.0, -CHIP, 0.0)}


@case(3, "A hard grain lies between a ball and its roller", "The lock shuts over it, and the tool stands askew.",
      "Nothing. Only a coarse grain stops the ring too early.", "Works on, with the tool's end a little off.", more=("grain",),
      shows=(("open", [("here", "ball", "below")]), ("ball", [("a grain", "grain"), ("ball, in the tool", "ball", "below"), ("roller, in the flange", "roller")])))
def grain_under_a_ball():
    return {**after(ready(), True), "seat": True, "grain": 0.3}


# ---- noticed, but somebody has to help

@case(4, "A tool is put on by hand, and its ring is not tight", "The heads are behind the ring, but nothing pulls.",
      "The switch says nothing if the ring is hardly turned. Half turned, as here, only J6 can tell.", "Begins no job with it, and asks for it to be taken off by hand.", hide=("holder",),
      shows=(("above, close", [("the ring is only half turned", "ring lever")]), ("head", [("air: nothing pulls", "head foot")])))
def on_by_hand():
    return by_hand(10.0 - D.MOUNT_TURN)


@case(5, "A hand opens the ring while the arm works", "The ring turns open under the hand. At the end of its way the tool falls.",
      "The switch opens before the first head comes free.", "Cuts the tool's power at once and stops on its brakes.", hide=("holder",), pushed=True,
      shows=(("above, close", [("a hand pushes here", "hand", "below")]), ("switch", [("the lever comes out: “open”", "lever tip")])))
def opened_by_hand():
    from holders import OPENS
    m = by_hand(OPENS - 0.4)
    assert not m["tells"], "the switch still says shut"
    return m


@case(6, "The switch under the ring never says “shut”", "The lock itself works.", "The ring was felt tight, and the switch does not say so.",
      "Opens the lock again, leaves the tool, and asks for the switch to be looked at.", off=-1.0,
      shows=(("head", [("the ring pulls: it is tight", "head foot")]), ("switch", [("the lever is hardly pressed", "lever tip"), ("the switch stands too far in", "switch", "below")])))
def switch_stands_wrong():
    there = ready()
    there.switch = False
    return until(there, True, lambda _: there.locked and there.ring > -0.3)


@case(7, "A lever end comes down on a stud", "The holder is off along the way a tool slides in, and turned. The ring lies on the stud.",
      "Something is in the way, just over the tool.", "Goes up again without it, until the holder is put right.",
      shows=(("stud on", [("the lever end lies on the stud", "on the stud")]), ("levers", [("no air here", "air, less")])))
def lever_on_a_stud():
    from holders import tool_change
    return hardest(ready(off=tuple(2.0 * tool_change.into(tool_change.TOOLS.index(TOOL))), turned=0.8), True, "lock ring", "holder,", True)


@case(8, "The holder is too high", "The tool meets the holder's plate as it slides in.", "A joint falls behind.", "Stops there with the tool on. “Lead out” brings it along.",
      shows=(("open", [("the holder stands too high", "holder edge", "below")]), ("from below", [("from below: the tool meets the plate", "touching")])))
def holder_too_high():
    return hardest(ready(on=True, off=(0, 0, 3.0)), False, f"/ {TOOL}", "holder,")


@case(9, "The holder is full", "The tool meets the one that lies there.", "A joint falls behind.", "Stops there with the tool on. “Lead out” brings it along.", more=("another tool",),
      shows=(("above, wide", [("another tool lies here", "another"), ("the arm brings its own", "flange top", "below")]), ("knock", [("the two meet", "touching")])))
def holder_full():
    return hardest(ready(on=True, full=True), False, "", "another tool")               # whatever of the arm meets it


@case(10, "The ring jams and does not turn back", "J6 pushes with all it has. The ring stands that, and the heads stay behind it.",
      "The end comes too early, both ways.", "Stays at the holder and holds the tool. Somebody has to hold the tool and take its holder away.",
      shows=(("above", [("the ring turns neither on nor back", "ring lever")]), ("head", [("still behind the ring", "head top")])))
def ring_jams():
    import change_check as C
    there, caught = ready(on=True), []
    there.jam(-15.0)

    def then(change):
        if "back" in change.says and not caught:
            caught.append(True)
            C.turns_between(there, there.ring - 0.1, there.ring + 0.1)
    return after(there, False, then)


@case(11, "The ring jams as it shuts, and turned back it ends just short of open", "One head may still be held.", "Both ends come too early.",
      "Holds the tool. “Lead out” opens the ring as far as it goes and rises slowly. The caught tool jams, and the arm stops close over the holder.",
      shows=(("open", [("this head is still caught", "head top"), ("and the tool hangs by it", "tool edge", "below")]), ("above", [("all but open", "ring lever")])))
def does_not_shut():
    import change_check as C
    there = ready()
    there.jam(-15.0)

    def between(change):
        if there.ring > -20:
            C.turns_between(there, 1.0 - D.MOUNT_TURN, -15.0)
            there.catches = 0
    after(there, True, between)
    said = C.asked_by_hand(there)("lead out")
    return {**moment(there), "said": said}


@case(13, "The studs do not hold the ring", "Here they have broken off. The ring turns with J6, and the heads stay where they are on it.", "J6 feels no end.",
      "Stays at the holder and holds the tool.", more=("holder, no studs",), instead={"holder": "holder, no studs"},
      shows=(("above", [("nothing holds the lever end", "ring lever")]), ("head", [("the head has not moved on the ring", "head foot")])))
def no_studs():
    there = ready(on=True)
    there.studs(False)
    return after(there, False)


@case(14, "The lock is open, but the tool sticks to the flange", "It comes along as the arm rises.", "The pin still feels the tool.",
      "Waits over the holder and asks for it to be taken off by hand.",
      shows=(("open", [("free of the ring", "head top"), ("and yet the tool comes along", "tool edge", "below")]), ("recess", [("out of its recess", "lobe")])))
def tool_sticks():
    there = ready(on=True)
    there.sticks = True
    return until(there, False, lambda _: there.ring < -20 and there.data.xpos[there.body][2] * 1000 - there.lies > 2.8)


@case(15, "The ring's switch is stuck shut", "Nothing: the lock works, and lets the tool go.", "The tool is gone, and the ring was never seen to open.",
      "Stands over the holder, gives no power and goes nowhere until somebody has looked.",
      shows=(("open", [("the tool is in its holder", "tool edge", "below")]), ("switch", [("the lever is out, the switch still says “shut”", "lever tip")])))
def switch_sticks():
    there = ready(on=True)
    there.board.own.mount.stuck = True
    return after(there, False)


@case(16, "Emergency stop with the ring half turned", "The arm brakes and stands. The ring stays where it is.", "The control board has stopped it.",
      "Nothing by itself. After the reset “lead out” works, however far the ring is open.",
      shows=(("above", [("the ring stays half open", "ring lever")]), ("head", [("still behind the ring", "head foot")])))
def emergency_stop():
    there = ready(on=True)

    def stops(change):
        if there.ring < -10.0 and there.board.state == "on":
            there.board.stop()
    after(there, False, stops)
    there.arm.clock.run(1.0)
    return {**moment(there), "said": led_out(there)}


@case(17, "The 48 V die as the tool slides in", "The arm sinks until its brakes hold, and may land on the holder's plate. The lock stays shut.",
      "The control board, once there is power again.", "“Lead out” draws the tool away from the holder, lifts it and brings it to rest.", more=("wrist", "posts"),
      shows=(("side", [("J6 and the wrist", "wrist edge"), ("holder's plate, on its posts", "plate, this side", "below")]), ("side, close", [("here the arm's flange lands", "landed")])))
def power_dies_sliding_in():
    import change as changes
    import change_check as C
    there, hit, presses = ready(on=True), [], []

    def lands():
        presses.append(there.press)
        force, where = contacts(there, "/ link6", "holder,")
        if force > 0:
            hit.append(where)
    its, when = changes.Change(there.board.link, None), C.When(there, f"putting the {TOOL} into its holder", "out", 46.6)
    its.tick()
    while not when.tells(its):
        there.arm.clock.run(0.005)
        its.tick()
    there.arm.clock.every(0.001, lands)
    there.arm.power(0.0)
    there.board.restart()
    there.arm.clock.run(1.5)
    out = moment(there, touching=hit[-1], most=float(np.convolve(presses, np.ones(10) / 10, "valid").max()))
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    return {**out, "said": led_out(there)}


@case(18, "The 48 V die with the ring half turned", "The arm presses on the holder until its brakes hold. The ring stays where it is.",
      "The control board, once there is power again.", "“Lead out” works.",
      shows=(("open", [("the holder carries the arm", "recess floor", "below")]), ("head", [("the ring has not moved", "head foot")])))
def power_dies_half_turned():
    import change as changes
    there = ready(on=True)
    its = changes.Change(there.board.link, None)
    while there.ring > -10.0:
        its.tick()
        there.arm.clock.run(0.005)
    there.arm.power(0.0)
    there.board.restart()
    there.arm.clock.run(1.5)
    out = moment(there)
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    return {**out, "said": led_out(there)}


@case(19, "The tool is gone, and its ring was never open", "That cannot be with a whole lock.", "The tool's wire is open, and the ring's switch never said “open”.",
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

@case(20, "The holder stands a little off", "The lever ends still have air to the studs and go down between them. The recess draws tool and arm together.",
      "Nothing, and nothing has to.", "Changes the tool as usual.",
      shows=(("levers", [("less air here", "air, less"), ("more here", "air, more", "below")]), ("open", [("a little off", "holder edge", "below")])))
def one_mm_off():
    from holders import tool_change
    there = ready(on=True, off=tuple(1.0 * tool_change.into(tool_change.TOOLS.index(TOOL))))
    return until(there, False, lambda change: change.says.startswith("opening"))


@case(21, "The holder is too far off, and a tool is to be taken", "The screws' heads miss the bevelled mouths of their ways, and the flange stands on them.",
      "Something is in the way, and no tool is felt.", "Goes up again without it.",
      on_heads=True, shows=(("open", [("too far off", "holder edge", "below")]), ("mouth", [("the head misses its way", "head top"), ("bevelled mouth", "mouth", "below")])))
def misses_the_mouths():
    there = ready(off=(2.0, 0, 0))
    return until(there, True, lambda _: there.gap[0] < 14.0)


IN_THE_RECESS = (180, 1.0)              # where the chip lies, degrees round the waiting tool, and how thick


@case(22, "A chip lies in the recess", "The tool lies askew on it.", "As the tool is put back, mostly nothing. The next time the ring stops too early.",
      "Then goes up again without the tool, until the chip is away.", more=("chip",),
      shows=(("open", [("the chip", "chip", "below")]), ("recess, chip", [("the chip", "chip", "below"), ("the tool lies askew on it", "lobe over the chip")])))
def chip_not_noticed():
    return after(ready(on=True, chip=IN_THE_RECESS), False)


@case(23, "The holder is too low", "The tool goes down into it all the same as it is put back.", "The next time the tool is felt lower than its place.", "Goes up again without it.",
      shows=(("open", [("the holder stands too low", "holder edge", "below")]), ("ball, wide", [("here it should sit, and there is air", "ball", "below")])))
def holder_too_low():
    there = ready(off=(0, 0, -2.0))
    return until(there, True, lambda _: there.gap[0] < 2.0)


@case(24, "A waiting tool was knocked", "It creeps a little in its recess, no further.", "Nothing, and nothing has to.", "Takes it as usual.", hide=("flange", "ring"),
      shows=(("above", [("the tool, waiting", "tool edge", "below")]), ("recess", [("no further than this", "lobe")])))
def knocked():
    import change_check as C
    there = ready()
    at = there.at[there.name]
    there.data.qpos[at:at + 2] += np.array([0.6, 0.4]) / 1000
    there.arm.clock.run(0.3)
    out = moment(there)
    its, _, _ = C.go(there, TOOL)
    return {**out, "said": its.failed or "done"}


@case(25, "The lock gets tight too early, too late or not at all", "Too early, as here: a screw's head lies too low and meets the ring at half its way. Too late or never: there is nothing to pull at.",
      "The ring's angle.", "Turns the ring back, leaves the tool and says at how many degrees it stopped. That tool gets another washer, or its screw.", low_head=True,
      shows=(("above", [("the ring stops half way", "ring lever")]), ("head", [("this head lies too low", "head foot")])))
def lock_not_tight():
    there = ready()
    there.jam(11.0 - D.MOUNT_TURN)
    return until(there, True, lambda _: there.ring > 10.8 - D.MOUNT_TURN, 0.05)


@case(26, "The ring opens a little too little", "One head may stay caught while the other two are free, and the tool would hang from it.", "The ring stops short of where it opened before.",
      "Goes down onto the tool again, shuts the lock and brings the tool back.",
      shows=(("head", [("this head is still caught", "head foot")]), ("above", [("just short of its end", "ring lever")])))
def one_head_caught():
    import change_check as C
    there = ready()
    C.go(there, TOOL)                   # it takes the tool itself first, and so knows where the ring opened
    C.ends_short(there, 1.0, 0)
    return until(there, False, lambda _: there.ring < 1.1 - D.MOUNT_TURN, 0.15)


@case(27, "The tool does not lie down in its recess", "Something lies under it.", "It feels the tool too high.", "Goes up again without it.", more=("things",), under=4.0,
      shows=(("open", [("something under the tool", "thing", "below")]), ("recess", [("too high", "lobe")])))
def lies_too_high():
    there = ready(off=(0, 0, 4.0))
    return until(there, True, lambda _: there.gap[0] < 1.0)


@case(28, "The arm comes with its ring shut", "The ring meets the heads before a lever end can meet a stud.", "Something is in the way, and no tool is felt.", "Goes up again.",
      shows=(("open", [("no way through for the head", "head top")]), ("above", [("the ring is shut", "ring lever")])))
def comes_shut():
    there = ready()
    there.data.qpos[there.at["lock ring"]] = 0.0
    there.arm.clock.run(0.1)
    return lowest(there)


@case(29, "The holder is empty", "The flange meets nothing.", "No tool is felt.", "Goes up again.", hide=("tool",),
      shows=(("open", [("empty", "recess floor", "below")]), ("above", [])))
def holder_empty():
    return lowest(ready(empty=True))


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
