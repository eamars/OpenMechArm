"""Does the arm change its tools by itself, and what becomes of the tool and the arm when something is not as it should be?

Run:  python sim/change_check.py                    one line for each check; half an hour, and three quarters with other work beside it
      python sim/change_check.py wrong_tool         only those with this in their name (CHECKS)

The whole chain: the change program (Software/change.py), the wire, the control board's firmware with its watch, the forearm board's, the joints on their lines, and under them
the arm at the drawn holder, with weight, contact and the lock ring's friction (sim/holders.py). Not in it: how far the metal bends, the wires, and anything measured.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import numpy as np

import holders
import traced
from holders import AtHolder, dims, tool_change
from workers import side_by_side

import change as changes  # noqa: E402  (control_board.py knows the way to Software/)
import by_hand  # noqa: E402
import loads  # noqa: E402
import planner  # noqa: E402
import steps  # noqa: E402
import tool_mount  # noqa: E402
from shut_angles import ShutAngles  # noqa: E402
from tool_change import TIP, TOOLS, begin  # noqa: E402

LAG = [j["speed_limit"] * holders.buses.load()["joint"]["behind"] for j in holders.buses.joints()]         # degrees a joint may be behind before it calls a fault
# N on a holder, everything together as a mean over 20 ms, and at its studs, by the ring, as it comes: CAD/loads.py holds the holder's plate, posts and studs against these two
MOST, AT_STUDS = loads.PRESSES, loads.STUDS
GENTLY = 60.0                           # N: what the tool may lean on its holder with while the arm stands
LED = [("hotend", False, "going down onto the hotend", "over", 14.7), ("hotend", False, "going down onto the hotend", "over", 12.1), ("hotend", False, "shutting the hotend's lock", "s", 0.3),
       ("hotend", False, "shutting the hotend's lock", "s", 1.2), ("hotend", False, "shutting the hotend's lock", "ring", 6.0), ("hotend", False, "shutting the hotend's lock", "ring", 19.8),
       ("gripper", False, "taking the gripper out of its holder", "over", 5.0),
       ("hotend", True, "putting the hotend into its holder", "out", 77.0), ("hotend", True, "opening the hotend's lock", "s", 0.4),
       ("touch probe", True, "opening the touch probe's lock", "ring", 15.7), ("hotend", True, "opening the hotend's lock", "ring", 7.4),
       ("hotend", True, "leaving the hotend in its holder", "over", 3.2)]       # where a change is stopped: the tool, whether it was on, what the change was at, and how far it was with that, as in When
TIGHT = tool_mount.pulls()[0]   # N at the three heads together: a lock that J6 has shut holds a tool with more than that
OPEN = dims.MOUNT_TURN
# what the filament's tube does to the waiting hotend: N and N·mm, as in `pulled`. Worked out with a tube of 1.2 m from its hold on the mast, curled in five ways (docs/mechanics.md): the strongest twist; that of
# a tube and sleeve half as stiff again; and the weakest of all
TUBE, STIFF_TUBE, WEAK_TUBE = ("its tube turning it by 51 N·mm", (-0.05, 0.10, -0.26), (44.0, 23.4, -50.9)), ("a stiff tube turning it by 80 N·mm", (-0.07, 0.16, -0.41), (69.7, 37.7, -79.7)), ("its tube turning it by 9 N·mm", (0.18, 0.31, -0.17), (41.1, 45.2, -9.2))
said = []


def say(good, line):
    said.append((bool(good), line))


class Seen:
    """What the arm went through at the holder: the hardest press, over 20 ms; the hardest push at its studs; the furthest a joint was behind as a share of what it may; what touched that should not."""

    def __init__(self, there):
        self.there, self.press, self.studs, self.behind, self.says, self.last = there, 0.0, 0.0, 0.0, [], []
        self.leaves, self.face, self.close = 0.0, None, False                      # mm/s, the fastest it went up over a tool it had let go, before it was clear of it by the tool's own height
        self.rubs, self.flange = 0.0, {g for g in range(there.model.ngeom) if there.model.geom(g).name.startswith("tool flange")}
        there.arm.clock.every(0.001, self._feel)

    def _feel(self):
        self.last.append(self.there.press)
        self.rubs, self.studs = max(self.rubs, self.there.pressed_by(self.flange)), max(self.studs, self.there.at_studs())

    def look(self):
        there = self.there
        self.last = self.last[-20:]
        self.press = max(self.press, float(np.mean(self.last or [0.0])))
        face, high = tool_change.ARM.fk(np.radians(there.arm.angles()))[:3, 3], TIP[TOOLS.index(there.name)][2, 3]
        self.close = there.gap[0] < 1.0 or self.close and there.gap[0] < high - 2.0
        if self.face is not None and self.close and not there.locked and there.gap[0] > 1.0:
            self.leaves = max(self.leaves, float(np.linalg.norm(face - self.face)) / 0.005)
        self.face = face
        self.behind = max(self.behind, *(abs(j.target - j.angle) / changes.links.PULSES * 360 / lag for j, lag in zip(there.board.tell().joint_is, LAG)))

    holds = property(lambda self: self.press < MOST and self.studs < AT_STUDS, doc="Whether the holder stands all of that.")

    @property
    def touched(self):
        """All that touched, but for what is there to touch: the mount's balls, and the tool's plate, the hotend's springy finger and the ring in their own holder. And the flange on
        that holder, which has its own figure, .rubs: how hard."""
        own = f"holder, {self.there.name}, plate"
        fine = lambda pair: any(p.startswith(("ball ", "head ")) for p in pair) or own in pair and any("tool plate" in p or p in ("lock ring", "tool flange", "hotend, wedge, finger, nose") for p in pair)
        return sorted(" / ".join(pair) for pair in self.there.arm.hit if not fine(pair))


class When:
    """The moment in a change at which it is so far with one of its steps: tells(change) says whether it has come. Not by the clock, or a change that goes faster is cut at another place.
    says = what the change is at. by = "out": so many mm the tool face is out of its place, along the way a tool slides; "over": so many mm it is over it, where the arm is asked to be;
    "ring": so many degrees the lock ring is from open; "s": so many seconds after the step's begin, for what goes on before the ring moves."""
    WORDS = {"out": "{:.0f} mm in front of its place", "over": "{:.0f} mm over it", "ring": "its ring {:.0f} degrees from open", "s": "{:.1f} s after its begin"}

    def __init__(self, there, says, by, at):
        self.there, self.says, self.by, self.at, self.first, self.words = there, says, by, at, None, f"{says}, {self.WORDS[by].format(at)}"

    def tells(self, change):
        if change.says != self.says:
            return False
        there = self.there
        off = tool_change.ARM.fk(np.radians(change._stands()))[:3, 3] - tool_change.held(there.name)[:3, 3]
        its = {"out": -off @ tool_change.into(TOOLS.index(there.name)), "over": off[2], "ring": dims.MOUNT_TURN + there.ring, "s": there.arm.clock.now}[self.by]
        self.first = its if self.first is None else self.first
        return its - self.first >= self.at if self.by == "s" else (its - self.at) * (self.first - self.at) <= 0


def ready(name, on=False, power=True, **how):
    there = AtHolder(name, on=on, **how)
    there.arm.power(48.0)
    there.arm.clock.run(2.2)
    board = there.board
    assert board.set_up() and board.switch_on(), board.why
    if on and power and name != "touch probe":                  # nothing in it needs a supply, so it gets none
        assert board.ask("tool power", [1])
        until_on = there.arm.clock.now + 4.0
        while board.link.tool["state"] != "on" and there.arm.clock.now < until_on:
            there.arm.clock.run(0.05)
    return there


def go(there, wants, seen=None, meanwhile=None, way=None):
    """One change, or another way, to its end. meanwhile(change) is called every 5 ms."""
    its, seen = way or changes.Change(there.board.link, wants), seen or Seen(there)
    began = there.arm.clock.now
    while not (its.done or its.failed) and there.arm.clock.now - began < 90:
        its.tick()
        if its.says not in seen.says:
            seen.says.append(its.says)
        if meanwhile:
            meanwhile(its)
        seen.look()
        there.arm.clock.run(0.005)
    return its, seen, there.arm.clock.now - began


def fell(there):
    """Whether the tool lies elsewhere than on the flange or in its holder."""
    z = there.data.xpos[there.body] @ [0, 0, 1000]
    return not there.locked and abs(z - there.lies) > 3.0


def at_rest(there):
    return np.abs(there.arm.angles() - tool_change.REST_DEG).max() < 0.1


# ---- as it should go
def there_and_back(name, tube=None, **how):
    there = ready(name, **how)
    if tube:
        pulled(there, *tube[1:])
        there.arm.clock.run(1.5)
    its, seen, took = go(there, name)
    mount = there.board.own.mount
    good = its.done and there.locked and mount.supplied == (name != "touch probe") and there.board.link.tool["told"] == name and at_rest(there)
    beside = np.hypot(*there.gap)
    back, seen, took_back = go(there, None, seen)
    good = good and back.done and not there.locked and there.ring < 0.1 - OPEN and there.gap[0] > 50 and at_rest(there) and there.board.link.tool["told"] is None
    where = "" if not how else f", its holder {' '.join(f'{x:+.1f}' for x in how.get('off', (0, 0, 0)))} mm off" + (f" and turned by {how['turned']:+.1f} degrees" if "turned" in how else "")
    say(good and beside < 0.05 and not seen.touched and not seen.rubs and seen.holds and seen.behind < 0.9 and mount.too_soon == 0 and 0 < seen.leaves < 1.2 * changes.CLEARS,
        f"the {name}{where}{', ' + tube[0] if tube else ''}: taken in {took:.0f} s and put back in {took_back:.0f}; pressed with {seen.press:.0f} N at most, its studs with {seen.studs:.0f}, left at {seen.leaves:.0f} mm/s at most, no joint further behind than {100 * seen.behind:.0f} % of what it may; "
        f"touched besides: {', '.join(seen.touched + ([f'the flange a stud, with {seen.rubs:.0f} N'] if seen.rubs else [])) or 'nothing'}{'' if its.done and back.done else '. ' + its.failed + back.failed}")


class pulled:
    """A force and a turning moment on the tool from outside, N and N·mm, about its middle of weight and in its holder's directions: x across, y towards the arm, z up. They go along with the tool."""

    def __init__(self, there, force=(0, 0, 0), moment=(0, 0, 0)):
        self.there, self.force, self.moment = there, np.array(force, float), np.array(moment, float)
        self.its = [b for b in range(there.model.nbody) if holders.belongs(there.model, b, there.name)]
        there.arm.clock.every(holders.TICK, self._pull, first=holders.TICK / 2)

    def _pull(self):
        m, d = self.there.model, self.there.data
        r, mass = d.xmat[self.there.holder].reshape(3, 3), m.body_mass[self.its]
        force, middle = r @ self.force, mass @ d.xipos[self.its] / mass.sum()
        d.xfrc_applied[self.there.body] = [*force, *(r @ self.moment / 1000 + np.cross(middle - d.xipos[self.there.body], force))]


def pulled_by_its_tube():
    """The filament's tube with its wires hangs on the waiting tool and turns it, one way or the other, as it happens to be curled. The finger on the tool's wedge then holds it where the arm takes it."""
    for tube, how in ((STIFF_TUBE, {}), (WEAK_TUBE, {}), (TUBE, dict(off=(0.7, 0.7, 0.2), turned=0.8)), (TUBE, dict(off=(-0.7, 0.7, -0.2), turned=-0.8))):
        there_and_back("hotend", tube=tube, **how)


def pushed_by_a_hand():
    """A hand or a sleeve brushes a waiting tool for a second."""
    for name, pushes in (("hotend", ((3.0, 0), (-3.0, 0), (0, 1.5), (0, -2.5))), ("touch probe", ((3.0, 0), (-3.0, 0), (0, 3.0), (0, -3.0))), ("gripper", ((3.0, 0), (-3.0, 0), (0, 3.0), (0, -3.0)))):
        for x, y in pushes:
            there = ready(name)
            tube, where = pulled(there, *(TUBE[1:] if name == "hotend" else ())), ("from its left" if x > 0 else "from its right") if x else "towards the arm" if y > 0 else "towards the back"
            there.arm.clock.run(1.0)
            tube.force += [x, y, 0]
            there.arm.clock.run(1.0)
            tube.force -= [x, y, 0]
            there.arm.clock.run(0.5)
            its, seen, _ = go(there, name)
            say(its.done and there.locked and at_rest(there), f"the waiting {name} is brushed {where} with {abs(x or y):g} N, and is taken all the same{'' if its.done else ': ' + its.failed}; pressed with {seen.press:.0f} N at most")


def turned_as_it_waits():
    """Turned further than the arm takes it, as by a harder push or with a broken finger: it goes up without it."""
    there = ready("hotend")
    d, at, axis = there.data, there.at["hotend"], there.data.xpos[there.holder].copy()
    turn, now = math.radians(6.0), d.qpos[there.at["hotend"]:][:7].copy()
    z = np.array([[math.cos(turn), -math.sin(turn), 0], [math.sin(turn), math.cos(turn), 0], [0, 0, 1]])
    d.qpos[at:at + 3] = axis + z @ (now[:3] - axis)
    mujoco.mju_mulQuat(d.qpos[at + 3:at + 7], np.array([math.cos(turn / 2), 0, 0, math.sin(turn / 2)]), now[3:])
    there.arm.clock.run(0.3)
    its, seen, _ = go(there, "hotend")
    say(its.failed and not there.locked and at_rest(there) and not fell(there), f"the waiting hotend stands turned by 6 degrees: {its.failed or 'taken'}; pressed with {seen.press:.0f} N at most")


def straight():
    for name in TOOLS[1:]:
        there_and_back(name)


def off_sideways():
    for off in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
        there_and_back("hotend", off=off)


def off_and_turned():
    there_and_back("hotend", off=(0, 0, 0.7))
    there_and_back("hotend", off=(0, 0, -0.5))
    there_and_back("hotend", off=(0.7, 0.7, 0.2), turned=0.8)
    there_and_back("hotend", off=(-0.7, 0.7, -0.2), turned=-0.8)
    there_and_back("touch probe", off=(0.7, -0.7, 0.3), turned=0.8)


def off_and_too_low():
    """Where J6's press on the shut ring moves the wrist the furthest: the flange's rests have to pass the studs, and the gripper's plug the mouth's side."""
    for name, off in (("hotend", (-0.7, -0.7, -0.5)), ("hotend", (0, -1, -0.5)), ("hotend", (0.7, 0.7, 0.7)), ("gripper", (1, 0, -0.5)), ("gripper", (0, -1, -0.5))):
        there_and_back(name, off=off)


# ---- when something is wrong
def begins_again(there, name):
    """What a new change says to how the arm was left."""
    its, _, _ = go(there, name)
    return "done" if its.done else its.failed


def ring_jams():
    there = ready("hotend")
    there.jam(-15.0)
    its, seen, _ = go(there, "hotend")
    say(its.failed.startswith("the hotend is still in its holder: its lock ring stopped after") and at_rest(there) and not there.locked and abs(there.lies - there.data.xpos[there.body][2] * 1000) < 0.6
        and there.board.state == "on" and not seen.touched, f"taking it, the ring jams half way: {its.failed}")
    there.jam(None)
    say(begins_again(there, "hotend") == "done", "the ring free again, the same is asked for once more, and goes well")
    there = ready("hotend", on=True)
    there.jam(-15.0)
    its, seen, _ = go(there, None)
    mount = there.board.own.mount
    say(its.failed.startswith("the hotend is still on: its lock ring stopped ") and "short of open" in its.failed and at_rest(there) and seated(there) and mount.supplied and not seen.touched, f"putting it back, the ring jams: {its.failed}")


def left_there(there):
    return not there.locked and lies_there(there) and at_rest(there) and not fell(there)


def seated(there):
    """The tool hangs on its three heads, and its lock is tight."""
    return there.locked and there.pulls > TIGHT


def tight_early_or_late():
    """Three heights in each tool say how far its ring turns until it is tight, and no two tools are alike. The arm finds that out as it takes one, and brings the tool back so turned."""
    for name, later, turned in (("hotend", -8.0, 0.8), ("hotend", 7.5, -0.8), ("touch probe", -5.0, 0.8), ("touch probe", 7.5, 0.0), ("gripper", -6.5, -0.8), ("gripper", 4.0, 0.0)):
        there = ready(name, turned=turned)
        there.later = later
        its, seen, _ = go(there, name)
        learnt, at = there.board.link.shuts.of(name) or 0.0, OPEN + there.ring
        good = its.done and seated(there) and at_rest(there)
        there.board.link.locked = None                          # as a program that has started anew: then only the angle that it has kept tells how the tool goes in
        back, seen, _ = go(there, None, seen)
        say(good and back.done and left_there(there) and seen.holds and abs(learnt - at) < 1.0 and not seen.touched, f"the {name}, whose lock is tight {at:.1f} degrees from open, at a holder turned by {turned:+.1f}: taken, {learnt:.1f} kept, and put back{'. ' + its.failed + back.failed if its.failed or back.failed else ''}")


def never_tight():
    there = ready("hotend")
    there.later = 11.0
    its, seen, _ = go(there, "hotend")
    say("did not get tight" in its.failed and left_there(there) and seen.holds, f"a tool with one height wrong, or a screw that is not in: {its.failed}")


def stops_too_early():
    """A head that has not gone in stops the ring before any lock can be tight."""
    for turned in (0.0, 0.8, -0.8):
        there = ready("hotend", turned=turned)
        there.jam(11.0 - OPEN)
        its, seen, _ = go(there, "hotend")
        say("is still in its holder: its lock ring stopped after 11" in its.failed and left_there(there) and seen.holds, f"taking it, the ring stops 11 degrees from open, at a holder turned by {turned:+.1f}: {its.failed}")


def put_on_by_hand():
    """Nobody has felt this lock, and the arm has never taken this tool: its ring may stand anywhere where a lock can be tight."""
    for name, ring, turned in (("hotend", 0.0, 0.8), ("hotend", -6.5, 0.0), ("hotend", 7.0, -0.8), ("touch probe", -3.0, -0.8), ("touch probe", 7.0, 0.8), ("gripper", -6.5, 0.8)):
        there = ready(name, on=True, turned=turned)
        there.board.link.shuts = ShutAngles()
        there.data.qpos[there.at["lock ring"]], there.later = np.radians(ring), ring
        there.arm.clock.run(0.1)
        its, seen, took = go(there, name)
        say(its.done and there.board.link.locked == name and seated(there) and at_rest(there) and seen.holds, f"the {name} put on by hand, its ring {OPEN + ring:.0f} degrees from open, its holder turned by {turned:+.1f}, and asked for: "
            + (its.failed or f"put back and taken anew in {took:.0f} s, tight {OPEN + there.ring:.1f} from open; pressed with {seen.press:.0f} N at most"))


def hardly_shut_by_hand():
    there = ready("hotend", on=True)
    there.data.qpos[there.at["lock ring"]] = np.radians(4.0 - OPEN)
    there.arm.clock.run(0.3)
    say(there.board.link.tool["state"] == "loose" and not there.board.own.mount.supplied, f"a tool put on by hand with its ring hardly turned: {there.board.link.tool_words}, and it gets no power")
    there = ready("hotend", on=True)
    there.board.link.shuts, there.data.qpos[there.at["lock ring"]] = ShutAngles(), np.radians(10.0 - OPEN)
    its, _, _ = go(there, "hotend")
    say("Take it off by hand" in its.failed and at_rest(there) and there.locked and there.board.state == "on", f"and with its ring half turned, where no lock is tight: {its.failed}")


def leads_out_only_tight():
    """Stopped as the switch says shut and the lock is not tight yet, then led out: with it when the ring gets there, and without it when it does not."""
    for turned, blocked in ((0.0, False), (0.8, False), (-0.8, False), (0.0, True), (0.8, True)):
        there = ready("hotend", turned=turned)
        if blocked:
            there.jam(10.5 - OPEN)

        def stops(change):
            if there.ring > 9.5 - OPEN and change.says == "shutting the hotend's lock" and there.board.state == "on":
                there.board.stop()
        go(there, "hotend", meanwhile=stops)
        there.arm.clock.run(1.0)
        stood, hand = OPEN + there.ring, by_hand.ByHand(there.board.link)
        asks = asked_by_hand(there, hand)
        went = asks("set up") or asks("switch on") or asks("lead out")
        well = left_there(there) if blocked else seated(there) and there.board.link.locked == "hotend"
        say(not went and well and at_rest(there), f"stopped with its ring {stood:.1f} degrees from open{', where it jams,' if blocked else ''} at a holder turned by {turned:+.1f}, and led out: {went or hand.came}")


def jams_at_a_turned_holder():
    """A ring that jams as a tool is put back and does shut again: the tool is brought back, however its holder stands."""
    for turned in (0.8, -0.8):
        there = ready("hotend", on=True, turned=turned)
        there.jam(-15.0)
        its, seen, _ = go(there, None)
        say("short of open" in its.failed and at_rest(there) and seated(there),
            f"putting it back, the ring jams at a holder turned by {turned:+.1f}, and is shut again, {OPEN + there.ring:.1f} degrees from open: {its.failed}")


def felt_once_is_enough():
    there = ready("hotend")
    its, _, _ = go(there, "hotend")
    again, _, took = go(there, "hotend")
    there.board.restart_computer()
    there.arm.clock.run(0.3)
    forgot = there.board.link.locked is None
    after, _, took_after = go(there, "hotend")
    say(its.done and again.done and took < 2 and forgot and after.done and took_after > 5 and seated(there),
        f"asked for the tool that is on and was felt shut, the arm stays where it is; when the program has started anew it feels for it once more, which takes {took_after:.0f} s")


def shuts_at_any_holder():
    """And a ring that does shut is not taken for one that stopped, however its holder stands. As J6 goes back, the studs must not take the ring along."""
    for off, turned in (((0, 0, 0), 0.8), ((0, 0, 0), -0.8), ((0, 1.0, 0), -0.8), ((1.0, 0, 0), 0.8)):
        there = ready("hotend", off=off, turned=turned)
        its, seen, _ = go(there, "hotend")
        say(its.done and seated(there) and at_rest(there) and seen.holds, f"its holder {' '.join(f'{x:+.0f}' for x in off)} mm off and turned by {turned:+.1f}: taken, the ring {OPEN + there.ring:.1f} degrees from open{'' if its.done else ': ' + its.failed}")


def stays_jammed():
    there = ready("hotend", on=True)
    there.jam(-15.0)
    caught = []

    def then(change):
        if "back" in change.says and not caught:
            caught.append(1)
            turns_between(there, there.ring - 0.1, there.ring + 0.1)       # and now it does not go back either
    its, seen, _ = go(there, None, meanwhile=then)
    say("does not turn back either" in its.failed and "nobody can turn the ring by hand" in its.failed and there.board.state == "on" and not fell(there) and there.board.own.mount.supplied is False, f"it jams and does not turn back: {its.failed}")
    again = begins_again(there, None)
    say("ring is not shut" in again, f"asked again, it leaves everything as it is: {again}")
    went = asked_by_hand(there)("lead out")
    say("take its holder away" in went and there.locked and there.board.state == "on", f"nor can it be led out, and it says what is left to do: {went}")


def no_end():
    there = ready("hotend")
    there.studs(False)
    its, seen, _ = go(there, "hotend")
    say("no end of its way was felt" in its.failed and there.board.state == "on" and not there.locked and not fell(there), f"the studs do not hold the ring, and no end comes: {its.failed}")


def nobody_in():
    there = ready("hotend", empty=True)
    its, seen, _ = go(there, "hotend")
    say(its.failed.startswith("there is no hotend in its holder") and at_rest(there) and there.board.state == "on" and not seen.touched, f"the holder is empty: {its.failed}")


def something_in_the_way():
    there = ready("hotend", off=(0, 0, 4.0))
    its, seen, _ = go(there, "hotend")
    say("4 mm too high" in its.failed and at_rest(there) and not there.locked and not fell(there) and there.board.state == "on" and seen.holds, f"the tool lies 4 mm too high: {its.failed}; pressed with {seen.press:.0f} N at most")
    there = ready("hotend")
    there.data.qpos[there.at["lock ring"]] = 0.0                # somebody has turned it shut on the bare flange
    there.arm.clock.run(0.1)
    its, seen, _ = go(there, "hotend")
    say("something is in the way" in its.failed and at_rest(there) and not there.locked and not fell(there) and there.board.state == "on" and seen.holds,
        f"the arm's own lock ring is shut, and the heads meet it: {its.failed}; pressed with {seen.press:.0f} N at most")


def ring_half_shut():
    for at in (-12.0, -19.0):
        there = ready("hotend")
        there.data.qpos[there.at["lock ring"]] = np.radians(at)                    # so far a hand, or a knock, has left it from open
        its, seen, _ = go(there, "hotend")
        say("something is in the way" in its.failed and at_rest(there) and not fell(there) and there.board.state == "on" and seen.holds,
            f"the arm comes with its ring {OPEN + at:.0f} degrees from open, and the heads meet it before a lever end can meet a stud: {its.failed}; pressed with {seen.press:.0f} N at most")


def at_the_studs(on, slid, turned):
    """A change at a holder that stands so many mm further along the way a tool slides in, and turned: where the lever ends have the least air. Also with how many N a lever end came
    down on top of a stud before J6 turned anything."""
    there = ready("hotend", on=on, off=tuple(slid * tool_change.into(TOOLS.index("hotend"))), turned=turned)
    m, d, says, lands = there.model, there.data, [""], [0.0]
    ring, holder = {g for g in range(m.ngeom) if m.geom(g).name.startswith("lock ring")}, {g for g in range(m.ngeom) if m.geom_bodyid[g] == there.holder}

    def look():
        for k, c in enumerate(d.contact[: d.ncon] if says[0].startswith(("putting", "going down")) else ()):
            if abs(c.frame[2]) > 0.7 and not ring.isdisjoint(c.geom) and not holder.isdisjoint(c.geom):
                force = np.zeros(6)
                holders.mujoco.mj_contactForce(m, d, k, force)
                lands[0] = max(lands[0], force[0])
    there.arm.clock.every(0.002, look)
    its, seen, _ = go(there, None if on else "hotend", meanwhile=lambda change: says.__setitem__(0, change.says))
    return there, its, seen, lands[0]


def up_to_the_studs():
    """As far as the lever ends go down between the studs, and a holder may stand: every change goes well. From 2 mm on the heads may miss their mouths (docs/tool-change.md)."""
    for slid, turned in ((1.5, 0.8), (-1.5, 0.8), (1.5, -0.8), (-1.5, -0.8), (1.75, 0.0)):
        for on in (True, False):
            there, its, seen, lands = at_the_studs(on, slid, turned)
            say(its.done and at_rest(there) and (lies_there(there) if on else seated(there)) and lands == 0, f"its holder {slid:+.1f} mm along the way a tool slides in and turned by {turned:+.1f} degrees, "
                f"{'putting it back' if on else 'taking it'}: no lever end meets a stud's top, and all goes well; pressed with {seen.press:.0f} N at most{'' if its.done else '. ' + its.failed}")


def lever_on_a_stud():
    """A little further, and a lever end comes down on a stud."""
    there, its, seen, lands = at_the_studs(True, 1.75, 0.8)
    say(lands > 0 and its.done and lies_there(there) and at_rest(there), f"its holder 1.75 mm off that way and turned by 0.8 degrees: a lever end comes down on a stud with {lands:.0f} N, J6's first press takes it off there, and the hotend is left in its holder{'' if its.done else '. ' + its.failed}")
    there, its, seen, lands = at_the_studs(False, 2.0, 0.8)
    say(lands > 0 and "something is in the way 4 mm over" in its.failed and at_rest(there) and lies_there(there), f"taking it with its holder 2 mm off that way, a lever end comes down on a stud with {lands:.0f} N: {its.failed}")


def too_far_off():
    for off in ((2.0, 0, 0), (0, 2.0, 0), (0, 0, 2.0), (0, 0, -2.0)):
        there = ready("hotend", on=True, off=off)
        its, seen, _ = go(there, None)
        say((its.done and lies_there(there) or bool(its.failed) and there.locked) and not fell(there),
            f"its holder {' '.join(f'{x:+.0f}' for x in off)} mm off: the tool {'stays on. ' + its.failed if its.failed else 'lies in it all the same'}; pressed with {seen.press:.0f} N at most")


def knocked_as_it_waits():
    there = ready("hotend")
    at = there.at[there.name]
    there.data.qpos[at:at + 2] += np.array([0.6, 0.4]) / 1000                       # as far as it creeps in its recess (CAD/rack)
    there.arm.clock.run(0.3)
    its, seen, _ = go(there, "hotend")
    say(its.done and there.locked and at_rest(there) and np.hypot(*there.gap) < 0.05, f"knocked 0.7 mm aside as it waited, the hotend is taken all the same{'' if its.done else ': ' + its.failed}")


def chip_in_the_recess():
    """The tool leans on it, so one of its heads is still in the ring's way: the ring cannot turn, and the tool is left."""
    there = ready("hotend", chip=(0, 1.0))
    its, seen, _ = go(there, "hotend")
    say("is still in its holder: its lock ring stopped after" in its.failed and at_rest(there) and not there.locked and not fell(there) and seen.holds, f"a chip 1 mm thick is stuck under the waiting tool: {its.failed}; pressed with {seen.press:.0f} N at most")


def another_lies_there():
    there = ready("hotend", on=True, full=True)
    its, seen, _ = go(there, None)
    there.arm.clock.run(1.0)
    hand = by_hand.ByHand(there.board.link)
    asks = asked_by_hand(there, hand)
    went = asks("set up") or asks("switch on") or asks("lead out")
    say("something was in its way" in its.failed and not went and there.locked and at_rest(there) and "Nobody has felt" in hand.came, f"another tool lies in its holder: {its.failed}. Led out afterwards: {went or hand.came}")


def wrong_tool():
    there = ready("hotend")
    there.calls = "gripper"
    its, seen, _ = go(there, "hotend")
    say("the gripper is on" in its.failed and at_rest(there) and not there.locked and not fell(there) and not there.board.own.mount.supplied, f"the gripper lies in the hotend's holder: {its.failed}")


def switch_never_shuts():
    there = ready("hotend")
    there.switch = False
    its, seen, _ = go(there, "hotend")
    say("the switch under the ring does not say so" in its.failed and at_rest(there) and not there.locked and not fell(there) and not there.board.own.mount.supplied, f"the ring's switch does not shut any more: {its.failed}")


def hangs_on():
    there = ready("hotend", on=True)
    there.sticks = True
    its, seen, _ = go(there, None)
    height = there.data.xpos[there.body][2] * 1000 - there.lies
    say("hangs on the flange" in its.failed and there.locked and height < 3 and there.board.state == "on", f"the ring is open, and the tool comes along all the same: {its.failed}")
    # a program that does not look, with a tool that does not catch on its holder
    there = ready("touch probe", on=True)
    there.sticks = True
    its, _, _ = go(there, None)
    board, arm = there.board, there.arm
    before = tool_change.ARM.fk(np.radians(arm.angles()))[2, 3]
    board.link.run(changes.links.Path_(planner.pulses(planner.cycles(begin(its._stands(), 0).line([0, 0, 100.0], 100.0)))))
    arm.clock.run(3.0)
    went = tool_change.ARM.fk(np.radians(arm.angles()))[2, 3] - before
    say(board.state == "stopped" and board.why == "the tool's lock ring is not shut" and 15 < went < 40, f"a program that does not look carries it off: the board brings the arm to a stand after {went:.0f} mm, onto its brakes; {board.why}")


def too_hot():
    there = ready("hotend", on=True)
    there.board.own.tool.nozzle = 240.0
    there.arm.clock.run(0.5)
    its, _, _ = go(there, None)
    say("It is not taken off above 50" in its.failed and there.locked and there.board.own.mount.supplied, f"a hot one stays on, with its power: {its.failed}")
    its, _, _ = go(there, None, way=changes.Park(there.board.link))
    say("It is not parked above 50" in its.failed and there.board.state == "on" and there.board.own.mount.supplied and at_rest(there), f"nor does the arm go onto its brakes with it: {its.failed}")
    there = ready("hotend", on=True)
    began = there.arm.clock.now
    there.arm.clock.every(0.01, lambda: there.board.own.tool and setattr(there.board.own.tool, "nozzle", 45.0 + 3.0 * (there.arm.clock.now - began)))
    its, _, _ = go(there, None)
    say("It is not taken off above 50" in its.failed and there.locked and there.board.own.mount.supplied and at_rest(there), f"one that gets hot on the way to its holder is brought back: {its.failed}")
    for what, how in (("without power", {"power": False}), ("whose sensor gives nothing", {})):
        there = ready("hotend", on=True, **how)
        if not how:
            there.board.own.tool.nozzle = None
            there.arm.clock.run(0.5)
        its, _, _ = go(there, None)
        say("nobody can tell how hot" in its.failed and there.locked, f"nor is one taken off {what}: {its.failed}")


def no_power():
    there = ready("hotend")
    there.board.own.mount.shorted = True
    its, seen, _ = go(there, "hotend")
    say("It is back in its holder" in its.failed and at_rest(there) and not there.locked and not fell(there) and there.board.state == "on", f"a short in the tool: {its.failed}")


def ring_not_quite_open():
    there = ready("hotend", on=True)
    there.jam(-18.5)
    its, seen, _ = go(there, None)
    say(("short of open" in its.failed or "hangs on the flange" in its.failed) and there.locked and there.board.state == "on" and not fell(there), f"the ring sticks 2 degrees before the heads are free: {its.failed}")


def turns_between(there, least, most):
    """The ring turns between these two from now on, whatever else would end its way."""
    there._ends = lambda: None
    there.model.jnt_range[there.model.joint("lock ring").id] = np.radians([least, most])


def ends_short(there, short, head=None):
    """The ring opens no further than this many degrees short of its end, and there one of the three heads is still caught, or none."""
    there.jam(-dims.MOUNT_TURN + short)
    there.catches = head


def lies_there(there):
    """The tool is off the arm and lies in its holder."""
    return not there.locked and not there.data.eq_active[there.one] and abs(there.data.xpos[there.body][2] * 1000 - there.lies) < 0.6


def caught_head():
    """The ring ends a degree short of open, where its end was once taken for open: one head is still held, and the tool would be carried off hanging."""
    for head in range(3):
        for turned in (0.8, -0.8):
            there = ready("hotend", turned=turned)
            took, _, _ = go(there, "hotend")
            ends_short(there, 1.0, head)
            its, seen, _ = go(there, None)
            say(took.done and "is still on: its lock ring stopped 1.0 degrees short of open" in its.failed and at_rest(there) and seated(there) and there.board.own.mount.supplied and not seen.touched and seen.holds,
                f"putting it back, the ring ends a degree short of open and holds head {head + 1}, at a holder turned by {turned:+.1f}: {its.failed}")


def ends_hardly_short():
    """And an end at which all three are free is not taken for one that holds a head, however the holder stands."""
    for turned in (0.0, 0.8, -0.8):
        there = ready("hotend", on=True, turned=turned)
        ends_short(there, 0.3)
        its, seen, _ = go(there, None)
        say(its.done and at_rest(there) and lies_there(there), f"the ring ends 0.3 degrees short of open, where every head is free, at a holder turned by {turned:+.1f}: the hotend is left in it{'' if its.done else '. ' + its.failed}")


def caught_and_stopped():
    """Stopped as the ring is all but open, one head still caught. Whoever leads the arm out must not take that for open either."""
    for head, turned in ((0, 0.8), (1, 0.8), (2, -0.8)):
        there = ready("hotend", on=True, turned=turned)
        there.catches = head

        def stops(change):
            if there.ring < 2.1 - OPEN and change.says == "opening the hotend's lock" and there.board.state == "on":
                there.board.stop()
        go(there, None, meanwhile=stops)
        there.arm.clock.run(1.0)
        stood, held, hand = there.ring, bool(there.data.eq_active[there.one]), by_hand.ByHand(there.board.link)
        asks = asked_by_hand(there, hand)
        went = asks("set up") or asks("switch on") or asks("lead out")
        say(not went and held and at_rest(there) and lies_there(there),
            f"stopped with its ring {OPEN + stood:.1f} degrees short of open and head {head + 1} caught, at a holder turned by {turned:+.1f}, and led out: the ring is opened to its end first, and {hand.came}{'; ' + went if went else ''}")


def caught_and_jammed():
    """The ring jams as it is shut, and ends a degree short as it goes back. The arm must not go far then."""
    there = ready("hotend")
    there.jam(-15.0)

    def between(change):
        if there.ring > -20:
            turns_between(there, 1.0 - OPEN, -15.0)
            there.catches = 1
    its, _, _ = go(there, "hotend", meanwhile=between)
    say("does not turn back either" in its.failed and not at_rest(there), f"taking it, the ring jams half way, and turned back it ends a degree short of open: {its.failed}")
    went = asked_by_hand(there)("lead out")
    over = tool_change.ARM.fk(np.radians(there.arm.angles()))[2, 3] - tool_change.held("hotend")[2, 3]
    say(bool(went) and over < changes.NEXT + 1 and not at_rest(there), f"led out then, the arm stops {over:.0f} mm over the holder, a head still caught: {went}")


def takes_any_end():
    """A planted mistake: the program takes an end that comes 2 degrees early for open, as it once did. The checks above have to see what becomes of it."""
    real, changes.CLEAR = changes.CLEAR, changes.CLEAR + 2.0
    try:
        there = ready("hotend", on=True)
        ends_short(there, 1.0, 0)
        its, _, _ = go(there, None)
    finally:
        changes.CLEAR = real
    ends = "carries the hotend off by one head" if its.done else f"has it jam over its holder by one head, and the arm stops: {its.failed}"      # which of the two hangs on the edge that meets the plate first
    say(not lies_there(there) and fell(there), f"planted: a program that takes such an end for open {ends}. The checks see it: it is neither on the arm nor in its holder")


def switch_sticks():
    for wants, on in (("hotend", False), (None, True)):
        there = ready("hotend", on=on)
        there.board.own.mount.stuck = True
        its, seen, _ = go(there, wants)
        say("not seen to open" in its.failed and "over the hotend's holder" in its.failed and there.gap[0] > 14 and not there.locked and there.board.state == "on" and not fell(there),
            f"the ring's switch is stuck shut, {'putting the hotend back' if on else 'taking the hotend'}: the tool is in its holder and the arm {there.gap[0]:.0f} mm over it; {its.failed}")
        board, stands = there.board, its._stands()
        board.link.run(changes.links.Path_(planner.pulses(planner.cycles(begin(stands, 0).line([0, 0, 30.0], 20.0)))))
        until_done(there)
        say(there.gap[0] < 15 + 20 + 2 and not board.ask("at holder", [1]), f"a program that goes on all the same is stopped {there.gap[0]:.0f} mm over it, within the 20 from where the board was told of the holder; {board.refused or board.why}")


def cut_off():
    """The program ends in the middle, and a new one begins: does that take the arm for free, or wait for ever?"""
    there = ready("hotend")
    first = changes.Change(there.board.link, "hotend")
    while not (first.says.startswith("shutting") and there.board.link.tool["state"] == "off"):
        first.tick()
        there.arm.clock.run(0.005)
    there.arm.clock.run(1.0)
    its, _, _ = go(there, "hotend")
    say("the arm stands too near to go anywhere" in its.failed and there.board.state == "on", f"cut off as the ring's switch shut, a new change does not call it done: {its.failed}")
    for what, does in (("the computer stands still for 11 s as the ring turns", None), ("the wire from the board breaks as the ring turns", lambda data: b"")):
        there = ready("hotend")
        its, began = changes.Change(there.board.link, "hotend"), None
        while not (its.done or its.failed) and there.arm.clock.now < 60:
            its.tick()
            there.arm.clock.run(0.005)
            if began is None and its.says.startswith("shutting") and there.ring > -15:
                began = there.arm.clock.now
                if does:
                    there.board.spoils = does
                else:
                    there.board.computer = False
                    there.board.link.tick, tick = lambda now: None, there.board.link.tick
                    there.arm.clock.run(11.0)
                    there.board.computer, there.board.link.tick = True, tick
        say(its.failed and "lead it out" in its.failed and there.arm.clock.now - began < 11.0 + 2 * steps.STILL and not fell(there), f"{what}: it ends after {there.arm.clock.now - began:.0f} s, and says {its.failed}")


def stopped_on_the_way():
    for name, on, says, by, at, what in (("hotend", False, "shutting the hotend's lock", "ring", 7.0, "as its ring is being shut"),
                                         ("hotend", True, "putting the hotend into its holder", "out", 3.3, "as it slides into its holder")):
        there = ready(name, on=on)
        when = When(there, says, by, at)

        def stop(change):
            if when.tells(change) and there.board.state == "on" and not there.board.tell().why:
                there.board.stop()
        its, seen, _ = go(there, None if on else name, meanwhile=stop)
        there.arm.clock.run(1.0)
        board = there.board
        first = its.failed
        stopped = board.state == "stopped" and not fell(there) and not any(m.fell for m in there.arm.motors)
        good = stopped and board.set_up() and board.switch_on()
        again = begins_again(there, None if on else name)
        say(good and first.startswith("the arm has stopped while ") and ("lock ring is not shut" in again or "too near" in again or "no way" in again) and board.state == "on", f"stopped {what}: {first}. Set up again, a new change leaves it so: {again}")


def asked_by_hand(there, hand=None):
    """What a person asks of the arm, through Software/by_hand.py: asks("lead out") gives "" when it is done, else why not. asks(.., most) = for so many seconds only."""
    hand = hand or by_hand.ByHand(there.board.link)

    def asks(what, most=60.0):
        no, began = hand.do(what), there.arm.clock.now
        while not no and hand.busy and there.arm.clock.now - began < most:
            hand.tick()
            there.arm.clock.run(0.005)
        return no or hand.failed or ("not done yet" if hand.busy else "")
    return asks


def dies(there, when, how="the 48 V die"):
    """The change that is under way loses its 48 V at that moment: at once, or as somebody lets the grip go, and then with the control board hanging in the same moment or not. How hard the holder
    is pressed while the arm comes to rest, N, each ms."""
    its, seen = changes.Change(there.board.link, None if there.locked else there.name), Seen(there)
    its.tick()
    while not when.tells(its):
        assert not (its.done or its.failed), f"it never came to {when.words}: {its.failed or 'done'}"
        there.arm.clock.run(0.005)
        its.tick()
    stood, ring, before = changes.height(there.arm.angles()), there.ring, len(seen.last)
    if how == "the 48 V die":
        there.arm.power(0.0)
        there.board.restart()
    else:
        there.board.alive = how != "the board hangs"
        there.arm.box.lets_go()
    there.arm.clock.run(1.5)
    return seen, seen.last[before:], stood, ring


def power_dies(*cases, off=(0.0, 0.0, 0.0)):
    """The 48 V are gone from one moment to the next, as when the supply dies: nothing brakes, and the arm sinks until its brakes hold. Led out afterwards it leaves the tool in its holder,
    or, where its ring does not open to its end, brings it along with the ring felt shut. A tool that is left askew has to be taken again. A tool that was sliding in or out comes along too, with a word that nobody has felt its ring."""
    for on, says, by, at in cases:
        there, slides = ready("hotend", on=on, off=off), says in ("putting the hotend into its holder", "taking the hotend out of its holder")
        when = When(there, says, by, at)
        seen, pressed, stood, ring = dies(there, when)
        press = np.convolve(pressed, np.ones(20) / 20, "valid").max()
        sank = stood - changes.height(there.arm.angles())
        there.arm.power(48.0)
        there.arm.clock.run(2.5)
        asks = asked_by_hand(there)
        went = asks("set up") or asks("switch on") or asks("lead out")
        well = seated(there) and at_rest(there) and (there.board.link.tool["state"] == "on" if slides else there.board.link.locked == "hotend") if there.locked else left_there(there)
        leans = not there.locked and not well and at_rest(there)
        if leans:                                               # the wrist knocked it askew as it fell, as its finger does not let it turn out of the way
            its, _, _ = go(there, "hotend")
            well = its.done and there.locked and at_rest(there)
        say(not went and well and press < MOST and seen.studs < AT_STUDS,
            f"the 48 V die as it is {when.words} (its ring {OPEN + ring:.0f} degrees from open): the arm comes to stand {abs(sank):.0f} mm {'lower' if sank > 0 else 'higher'} and presses with {press:.0f} N at most; led out {'without it, which leans in its holder, ' + ('and it is taken all the same' if well else 'and it is not taken again') if leans else 'without it' if not there.locked else 'with it, and nobody has felt its ring' if slides else 'with it, its ring felt shut'}{'; ' + went if went else ''}")


def power_dies_taking():
    power_dies((False, "going down onto the hotend", "over", 14.1), (False, "shutting the hotend's lock", "ring", 7.0))


def power_dies_putting_back():
    power_dies((True, "opening the hotend's lock", "ring", 9.0))


def power_dies_beside():
    """The holder stands beside its place, and the arm sinks onto the tool a millimetre off and a degree askew. Pressing the ring from there, one time in twelve it did not come out."""
    power_dies((False, "going down onto the hotend", "over", 14.0), (False, "going down onto the hotend", "over", 13.4), off=(0.7, 0.7, 0.5))


def power_dies_sliding():
    """The arm sinks in front of the holder, lower than a tool can lie, or into the recess's open side, where J6 cannot turn the ring."""
    power_dies((True, "putting the hotend into its holder", "out", 77.0), (True, "putting the hotend into its holder", "out", 31.0), (False, "taking the hotend out of its holder", "out", 49.0))


def grip_let_go_sliding():
    """At the moments of the slide at which a dying supply lets the arm fall onto the holder, and its edge into the lock ring. The arm brakes before the power goes: nothing falls."""
    for how, cases in (("the grip is let go", (("hotend", True, 51.0), ("hotend", True, 45.8), ("gripper", True, 46.6), ("hotend", False, 49.0))),
                       ("the board hangs", (("hotend", True, 45.8), ("gripper", True, 46.6)))):
        worst, sank, wrong = 0.0, 0.0, []
        for name, on, out in cases:
            there = ready(name, on=on)
            _, pressed, stood, ring = dies(there, When(there, f"putting the {name} into its holder" if on else f"taking the {name} out of its holder", "out", out), how)
            worst, sank = max(worst, np.convolve(pressed, np.ones(10) / 10, "valid").max()), max(sank, abs(stood - changes.height(there.arm.angles())))
            fell, dead = any(m.fell for m in there.arm.motors), there.arm.box.volts == 0
            if how == "the board hangs":
                there.board.restart()
                there.board.alive = True
            there.arm.box.reset()
            there.arm.clock.run(2.5)
            asks = asked_by_hand(there)
            no = asks("set up") or asks("switch on") or asks("lead out")
            if fell or not dead or no or not (there.locked and seated(there) and at_rest(there)) or abs(ring - there.ring) > 0.5:
                wrong.append(f"the {name}, {out} mm out: {no or 'not as it should be'}")
        say(not wrong and sank < 1.0 and worst < GENTLY, f"the grip is let go as a tool slides into or out of its holder{', and the control board hangs in the same moment' if how == 'the board hangs' else ''}, "
            f"{len(cases)} moments: no joint falls, the arm stands where it was within {sank:.2f} mm and presses on the holder with {worst:.0f} N at most. The tool stays locked, and is led out"
            f"{'; ' + '; '.join(wrong) if wrong else ''}")


def power_dies_hardest():
    """The wrist lands on the holder's plate: at which moment of the slide that is hardest was looked for with every tool, all along the slide. CAD/loads.py sums the holder with this force."""
    there = ready("gripper", on=True)
    _, pressed, _, _ = dies(there, When(there, "putting the gripper into its holder", "out", 46.6))
    press = np.convolve(pressed, np.ones(10) / 10, "valid").max()
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    asks = asked_by_hand(there)
    went = asks("set up") or asks("switch on") or asks("lead out")
    say(round(press, -1) <= loads.WRIST_LANDS and not went and seated(there) and at_rest(there), f"the 48 V die as the wrist is over the gripper's holder: it lands with {press:.0f} N, and the holder is summed with "
        f"{loads.WRIST_LANDS:.0f}. Led out, it brings the gripper along{'; ' + went if went else ''}")


def power_fails():
    """As the arm is being led out with its ring half turned. The board has forgotten where the holder was, and so has the program."""
    there = ready("hotend")
    when = When(there, "shutting the hotend's lock", "ring", 7.0)

    def cuts(change):
        if when.tells(change) and there.board.state == "on":
            there.board.stop()
    go(there, "hotend", meanwhile=cuts)
    there.arm.clock.run(1.0)
    asks = asked_by_hand(there)
    begun = asks("set up") or asks("switch on") or asks("lead out", 0.6)
    before = there.ring
    there.arm.power(0.0)
    there.board.restart()
    there.arm.clock.run(1.0)
    there.arm.power(48.0)
    there.arm.clock.run(2.5)
    asks = asked_by_hand(there)
    went = asks("set up") or asks("switch on") or asks("lead out")
    say(begun == "not done yet" and -20 < before < -1 and not went and at_rest(there) and not there.locked and not fell(there), f"the power fails as the arm is led out, its ring {OPEN + before:.0f} degrees from open: led out all the same afterwards{'; ' + went if went else ''}")


def led_out(stops):
    """Stopped anywhere at a holder, with a program that knows nothing of what was going on: a person has the arm led out, and the next change goes as if nothing had been."""
    for name, on, says, by, at in stops:
        there = ready(name, on=on)
        when = When(there, says, by, at)

        def stop(change):
            if when.tells(change) and there.board.state == "on":
                there.board.stop()
        go(there, None if on else name, meanwhile=stop)
        there.arm.clock.run(1.0)
        board, ring, over = there.board, there.ring, there.gap[0] if not there.locked else 0.0
        asks, stopped = asked_by_hand(there), board.state == "stopped"
        went = asks("set up") or asks("switch on") or asks("lead out")
        well = stopped and not went and at_rest(there) and not fell(there) and board.state == "on"
        with_it = there.locked
        again, _, _ = go(there, name)
        say(well and again.done and there.locked, f"the {name}, stopped as it is {when.words} (its ring {OPEN + ring:.0f} degrees from open, {over:.0f} mm over it): led out {'with it' if with_it else 'without it'}, and the next change goes well"
            f"{'; ' + went if went else ''}{'; ' + again.failed if again.failed else ''}")


def led_out_taking():
    led_out([stop for stop in LED if not stop[1]])


def led_out_putting_back():
    led_out([stop for stop in LED if stop[1]])
    there = ready("hotend")
    no = asked_by_hand(there)("lead out")
    say("at no tool's holder" in no and at_rest(there), f"where there is no holder it goes nowhere: {no}")


def stopped_with_its_ring(there, short, on):
    """The arm is stopped as its ring is so many degrees from locked, on its way open, or shut, and the drives are off. The switch under the ring says shut as long as it can."""
    there.shuts, there.opens = holders.TELLS[1], holders.TELLS[3]

    def stop(change):
        passed = there.ring < -short if on else there.ring > -short
        if passed and change.says == f"{'opening' if on else 'shutting'} the {there.name}'s lock" and there.board.state == "on":
            there.board.stop()
    go(there, None if on else there.name, meanwhile=stop)
    there.arm.clock.run(1.0)
    return -there.ring, there.board.own.mount.ring


def leads_out_from_each_degree(name, turned, opens=(1.0, 4.0, 8.0, 12.0, 17.0), shuts=(17.0, 12.0, 7.0, 3.0)):
    """From tight to open: J6 feels what the ring is. A tool whose ring it feels shut comes along, one whose switch says open stays in its holder, and nobody has to help."""
    along, left, wrong = [], [], []
    for on, stops in ((True, opens), (False, shuts)):
        for short in stops:
            there = ready(name, on=on, turned=turned)
            ring, said_shut = stopped_with_its_ring(there, short, on)
            asks = asked_by_hand(there)
            went = there.board.state == "stopped" and (asks("set up") or asks("switch on") or asks("lead out"))
            well = went == "" and at_rest(there) and (seated(there) and there.board.link.locked == name if said_shut else left_there(there))
            (along if said_shut else left).append(OPEN - ring)
            wrong += [] if well else [f"{OPEN - ring:.1f} as it {'opened' if on else 'shut'}: {went or 'the tool is neither firmly on nor left in its holder'}"]
    say(not wrong and min(along) < 12 and max(along) > 18 and min(left) < 6, f"the {name}, its holder turned by {turned:+.1f}, stopped with its ring {', '.join(f'{r:.1f}' for r in sorted(along))} degrees from open, where its switch says shut: led out "
        f"with it, its lock felt tight. At {', '.join(f'{r:.1f}' for r in sorted(left))}, where it says open: led out without it{'. NOT: ' + '; '.join(wrong) if wrong else ''}")


def out_from_each_degree_straight():
    leads_out_from_each_degree("hotend", 0.0)


def out_from_each_degree_turned():
    leads_out_from_each_degree("hotend", 0.8)


def out_from_each_degree_turned_back():
    leads_out_from_each_degree("hotend", -0.8, (1.0, 11.0, 17.0), ())


def out_from_each_degree_at_the_probe():
    leads_out_from_each_degree("touch probe", 0.8, (1.0, 11.0, 17.0), ())


def out_with_no_tool_seated():
    """The same rings on a bare flange, as a hand has left them. The arm goes down for a tool and is stopped just before it lands: there is none in the holder, and it gets to the bottom only with an open ring,
    as the lever ends of any other come down on the studs; or the tool's heads stand on the ring that is not open."""
    for empty, what in ((True, "its holder is empty"), (False, "the tool's heads stand on the ring")):
        for turned in (0.0, 0.8):
            wrong, rings = [], (0.0, 10.0, 18.0) if turned else (0.0, 4.0, 8.0, 12.0, 16.0, 18.0, 20.0)
            for ring in rings:
                there = ready("hotend", empty=empty, turned=turned)
                there.data.qpos[there.at["lock ring"]] = np.radians(-ring)
                low = tool_change.held("hotend")[2, 3] + (holders.HEADS_MEET + 0.1 if not empty else 0.3 if ring > 19 else 4.0)

                def stop(change):
                    if change.says == "going down onto the hotend" and changes.height(change._is_at()) < low and there.board.state == "on":
                        there.board.stop()
                go(there, "hotend", meanwhile=stop)
                there.arm.clock.run(1.0)
                stopped = there.board.state == "stopped"
                asks = asked_by_hand(there)
                went = asks("set up") or asks("switch on") or asks("lead out")
                wrong += [] if stopped and went == "" and at_rest(there) and not there.locked and (empty or not fell(there)) else [f"{ring:.0f}: {went or 'not at the rest pose, or not stopped'}"]
            say(not wrong, f"no tool sits on the flange as {what}, the holder turned by {turned:+.1f}, the ring {', '.join(f'{OPEN - r:.0f}' for r in rings)} degrees from open: led out each time{'. NOT: ' + '; '.join(wrong) if wrong else ''}")


def out_when_the_tool_vanished():
    """What cannot be while a lock is whole: its ring was never open, and the tool is gone. The arm goes up from the holder and no further, and asks."""
    there = ready("hotend", on=True)
    ring, _ = stopped_with_its_ring(there, 2.0, True)
    there.takes_away()
    asks = asked_by_hand(there)
    went = asks("set up") or asks("switch on") or asks("lead out")
    say("nobody can tell whether a tool is on" in went and "Look whether the tool lies in it" in went and there.board.state == "on" and not at_rest(there),
        f"the tool is gone from the flange with the ring {OPEN - ring:.1f} degrees from open, which only a broken lock allows: {went}")


def trusts_where_the_switch_is():
    """A planted mistake: "lead out" takes the switch's word and does not feel the ring. What the checks above look at has to see that."""
    real = changes.LeadOut._press_shut

    def planted(self, tool, middle):
        yield from self._ease(middle - self.link.shuts.of(tool))
        self.link.locked = tool
        return True
    changes.LeadOut._press_shut = planted
    try:
        there = ready("hotend", on=True)
        ring, said_shut = stopped_with_its_ring(there, 11.0, True)
        asks = asked_by_hand(there)
        went = asks("set up") or asks("switch on") or asks("lead out")
    finally:
        changes.LeadOut._press_shut = real
    say(said_shut and not (went == "" and at_rest(there) and seated(there)), f"planted: a \"lead out\" that takes the switch's word with the ring {OPEN - ring:.1f} degrees from open ends with it at {OPEN + there.ring:.1f}, not tight, and the checks see it")


# ---- what the board sees to, whatever the program wants
def board_at_a_holder():
    there = ready("hotend", on=True)
    board, arm, name = there.board, there.arm, "hotend"
    say(not board.ask("lock torque", [1]) and not board.ask("lock torque", [2]), "away from a holder J6 gets neither of the lock's torques")
    assert board.plan_for(name, TIP[1][:3, 3])
    way = [1]

    def tries(seconds):
        """J1 by 6 degrees and back the next time, the tool face by 25 mm: faster than any program here would ask."""
        begins, s = np.array(board.link.report["target"]) / changes.links.PULSES * 360, np.linspace(0, 1, round(seconds / board.period) + 1)
        board.link.run(changes.links.Path_(planner.pulses(begins + np.outer(s ** 3 * (10 - 15 * s + 6 * s ** 2), [6.0 * way[0], 0, 0, 0, 0, 0])), tested=True))
        arm.clock.run(1.5)
        if not board.refused:
            way[0] = -way[0]
        else:                                                   # it has gone as far as it was taken
            assert board.ask("at holder", [0])
            board.link.run(changes.links.Path_(planner.pulses(planner.way(np.array(board.link.report["target"]) / changes.links.PULSES * 360, begins)), tested=True))
            until_done(there)
            assert board.ask("at holder", [1])
            return "untested"
        return board.refused
    free = tries(0.25)
    assert board.ask("at holder", [1])
    say(free is None and tries(0.25) == "untested" and tries(0.8) is None and board.ask("at holder", [0]) and tries(0.25) is None,
        "at a holder a path is too fast for the board although it is marked as tried; away from it the same one is taken")


def not_a_holder():
    """A computer that says "at holder" wherever it likes."""
    there = ready("hotend", on=True)
    there.sticks = True
    its, _, _ = go(there, None)
    board, arm = there.board, there.arm
    where = lambda: tool_change.ARM.fk(np.radians(arm.angles()))[:3, 3]
    before, further = where(), []
    for k in range(6):
        further.append(board.ask("at holder", [1]))
        board.link.run(changes.links.Path_(planner.pulses(planner.cycles(begin(its._stands(), 0).line([0, 0, 10.0], 20.0)))))
        until_done(there)
        if board.state != "on":
            board.set_up()
            board.switch_on()
    went = np.linalg.norm(where() - before)
    say(went < 30 and not board.ask("at holder", [1]), f"a tool with its ring open, and a computer that says again and again that it is at a holder: carried {went:.0f} mm in 6 times 10, and no further")
    there = ready("hotend", on=True)
    board = there.board
    assert board.plan_for("hotend", TIP[1][:3, 3])
    stands = np.array(board.link.report["target"]) / changes.links.PULSES * 360
    speed = np.interp(np.arange(400), [0, 15, 38, 45], [0.0, 50.0, 50.0, 10.0])             # °/s: quick only where the board has the points before it is told
    board.link.run(changes.links.Path_(planner.pulses(stands + np.outer(np.cumsum(speed) * board.period, [1.0, 0, 0, 0, 0, 0])), tested=True))
    ahead, board.link.ahead = board.link.ahead, 50              # too few for the arm to set off
    there.arm.clock.run(0.1)
    taken, face = board.ask("at holder", [1]), []
    there.arm.clock.every(board.period, lambda: face.append(tool_change.ARM.fk(np.radians(there.arm.angles()))[:3, 3]))
    board.link.ahead = ahead
    until_done(there)
    fastest = np.linalg.norm(np.diff(face, axis=0), axis=1).max() / board.period
    say(taken and fastest < 1 and board.refused, f"points of a quick path that the board has already as it is told of a holder are not run: {fastest:.0f} mm/s at most, {board.refused}")


def ends_at_the_probe():
    there = ready("touch probe", on=True)
    board, arm = there.board, there.arm
    assert board.plan_for("touch probe", TIP[2][:3, 3])
    printer = tool_change.printer
    x, y = printer.PLATE["centre"]
    over = lambda up: np.degrees(tool_change.solve(tool_change.face_pose(np.degrees(np.arctan2(y, x)), np.hypot(x, y), printer.PLATE["top_z"] + TIP[2][2, 3] + up)))
    board.link.run(planner.tried(planner.cycles(begin(tool_change.REST_DEG, 2).joints(over(6.0))), changes.Room("touch probe", True)).path)
    until_done(there)

    def down(by, speed):
        rows = planner.cycles(begin(np.array(board.link.report["target"]) / changes.links.PULSES * 360, 2).line([0, 0, by], speed))
        board.link.run(changes.links.Path_(planner.pulses(rows), until="probe"))
        until_done(there)
        return None if board.link.touched is None else tool_change.ARM.fk(np.radians(board.link.touched))[2, 3] - printer.PLATE["top_z"] - TIP[2][2, 3]
    found = down(-9.0, 10.0)
    lowest = tool_change.ARM.fk(np.radians(arm.angles()))[2, 3] - printer.PLATE["top_z"] - TIP[2][2, 3]
    say(found is not None and abs(found) < 0.15 and -1.3 < lowest < found and board.state == "on" and not board.refused, f"the probe goes down at 10 mm/s and ends at the hot plate: felt {'nowhere' if found is None else f'{found:+.2f} mm from where it is'}, standing {-lowest:.2f} mm further; the arm stays on")
    stuck = down(-1.0, 5.0)
    say(stuck is None and board.refused == "touches already", "it still touches: a second search from there is not begun")
    board.link.run(changes.links.Path_(planner.pulses(planner.cycles(begin(np.array(board.link.report["target"]) / changes.links.PULSES * 360, 2).line([0, 0, 6.0], 10.0)))))
    until_done(there)
    say(down(-3.0, 5.0) is None and not board.refused and board.state == "on", "nothing is there: the path goes to its end, and the computer knows that no touch came")
    began = arm.clock.now
    arm.clock.after(0.3, lambda: setattr(board.own.mount, "misread", 1200))
    arm.clock.after(0.303, lambda: setattr(board.own.mount, "misread", None))
    found = down(-6.0, 5.0)
    say(found is not None and abs(found) < 0.15 and arm.clock.now - began > 0.6, f"its wire is misread for 3 ms on the way, as beside a motor: the search goes on and finds the plate, {'nowhere' if found is None else f'{found:+.2f} mm from where it is'}")
    board.link.run(changes.links.Path_(planner.pulses(planner.cycles(begin(np.array(board.link.report["target"]) / changes.links.PULSES * 360, 2).line([0, 0, 6.0], 10.0)))))
    until_done(there)
    say(down(-3.0, 60.0) is None and "too fast" in (board.refused or ""), f"a search at more than 20 mm/s is not taken: {board.refused}")
    board.own.mount.wire = "broken"
    arm.clock.run(0.2)
    say(down(-3.0, 5.0) is None and board.refused == "other tool", f"nor one whose wire is broken: {board.link.tool_words}")


def until_done(there, most=20.0):
    began = there.arm.clock.now
    while there.board.link.running and there.arm.clock.now - began < most:
        there.arm.clock.run(0.01)
    there.arm.clock.run(0.05)


CHECKS = [straight, off_sideways, off_and_turned, off_and_too_low, up_to_the_studs, ring_jams, tight_early_or_late, never_tight, stops_too_early, put_on_by_hand, hardly_shut_by_hand, leads_out_only_tight,
          jams_at_a_turned_holder, shuts_at_any_holder, felt_once_is_enough, stays_jammed, ring_not_quite_open, caught_head, ends_hardly_short, caught_and_stopped, caught_and_jammed, takes_any_end, no_end, nobody_in,
          something_in_the_way, ring_half_shut, lever_on_a_stud, too_far_off, knocked_as_it_waits, pulled_by_its_tube, pushed_by_a_hand, turned_as_it_waits, chip_in_the_recess, another_lies_there, wrong_tool, hangs_on, switch_sticks, switch_never_shuts, too_hot, no_power, cut_off,
          stopped_on_the_way, led_out_taking, led_out_putting_back, out_from_each_degree_straight, out_from_each_degree_turned, out_from_each_degree_turned_back, out_from_each_degree_at_the_probe, out_with_no_tool_seated,
          out_when_the_tool_vanished, trusts_where_the_switch_is, power_dies_taking, power_dies_putting_back, power_dies_beside, power_dies_sliding, grip_let_go_sliding, power_dies_hardest, 
          power_fails, board_at_a_holder, not_a_holder, ends_at_the_probe]


def found(k):
    said.clear()
    CHECKS[k]()
    return list(said)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    chosen, bad = [k for k, c in enumerate(CHECKS) if not sys.argv[1:] or any(w in c.__name__ for w in sys.argv[1:])], 0
    with side_by_side(6) as pool:
        for lines in pool.map(found, chosen):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
