"""Simulated arms to try things on: one at rest, one that was stopped in a tool's holder, one whose lock switch stands wrong, one whose shoulder has a wrong zero. For Software/serve.py and sim/serve_check.py.

    there = SITUATIONS["at rest"].makes()               there.arm has its power, and there.board has heard it
    to_the_pin(arm, "J2")                               degrees that this joint still has to turn before its zero pin goes in, + or -; 0 when it goes in, as a person would find
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import dims  # noqa: E402
from link import own_mark  # noqa: E402
from magnet_marks import MAGNET, MARKED, TEXT  # noqa: E402

SHOULDER = 1
HOLE, SLOT, PIN = 4.006, 4.015, 3.996       # mm, a zero pin and what it goes through, each in the middle of what it may be: H7, 4.00 to 4.03, a needle roller a hair under size (docs/accuracy.md)


def bench(probe_on=False, **how):
    """The arm among the holders of its two tools for a print, with both in them (holders.AtHolder), and it has learnt its magnet marks and its base plate. Its power is off."""
    from holders import AtHolder
    there = AtHolder("touch probe", on=True, beside=("hotend",), **how) if probe_on else AtHolder("hotend", beside=("touch probe",), **how)
    for b in there.board.own.all:
        if b.magnet:
            there.board.link.marks.learns(b.magnet.joint, b.magnet.stands, MARKED[b.magnet.joint]["edges"], MAGNET["middle"] + b.magnet.rests)
    there.plate = as_drawn()
    return there


def as_drawn():
    """What an arm with true zeros has kept of its base plate, by the drawing. The simulated arm feels each place within 0.03 mm of that."""
    import plate
    from change import PLAY, TURN
    from tool_change import Motion, TOOLS, solve, waiting
    probe, its = TOOLS.index("touch probe"), plate.Plate()
    stands = np.array([touch["joints"] for touch in plate.TOUCHES])
    felt = [Motion(q, probe).line(-off * np.array(touch["face"], float), 10.0).rows[-1] for q, touch, off in zip(stands, plate.TOUCHES, plate._over(stands))]
    open_ = math.degrees(solve(waiting(probe))[5])
    its.learns(felt, {1: open_ + PLAY, -1: open_ - TURN - PLAY - dims.RING_PAST})
    return its


def heard(there):
    """Back again, once the board has said how the arm stands, and after its set-up whether the zeros can be right. Whoever gets the arm may ask that at once."""
    clock, link = there.arm.clock, there.board.link
    began = clock.now
    while link.report is None or link.state != "asleep" and link.zero == "not known":
        assert clock.now - began < 2.0, "the board does not say how the arm stands"
        clock.run(0.005)
    return there


def at_rest():
    there = bench()
    there.arm.power(48.0)
    return heard(there)


def with_a_wrong_zero(zero=-18.0, pose=(0.0, -40.0, 75.0, 0.0, 40.0, 0.0)):
    """Its shoulder says that it stands `zero` degrees in front of where it does. Set up already, so that it knows that something is wrong."""
    there = bench(start=np.array(pose))
    there.arm.motors[SHOULDER].zero = np.radians(-zero)
    there.arm.power(48.0)
    there.arm.clock.run(2.2)
    there.board.set_up()
    return heard(there)


def with_a_wrong_switch(before=4.2):
    """The switch under the lock ring says "shut" so many degrees before the ring is locked: somebody has set it without its gauge."""
    there = at_rest()
    there.sets_switch(before)
    return there


def taking(says="shutting the hotend's lock ring", after=2.05):
    """After somebody has stopped it on its way to take the hotend, its lock ring half turned."""
    import change
    there = bench()
    arm, board = there.arm, there.board
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    its, since = change.Change(board.link, "hotend"), None
    while not (its.done or its.failed) and board.state == "on":
        its.tick()
        since = arm.clock.now if since is None and its.says == says else since
        if since is not None and arm.clock.now - since >= after:
            board.stop()
        arm.clock.run(0.005)
    arm.clock.run(1.0)
    return there


def goes_in(joint):
    """Degrees beside its zero at which this joint's pin still goes in."""
    return math.degrees((HOLE + SLOT - 2 * PIN) / 2 / dims.ZERO_AT[joint][0])


def with_a_new_control_board():
    """Every joint took its zero from its pin as the arm was built, and this board has seen none of them yet."""
    from control_board import NEW
    there = bench(start=np.array([0.0, -60.0, 90.0, 0.0, 45.0, 0.0]))
    there.board.memory = NEW
    there.board.restart()                                       # it reads that as it starts
    there.arm.power(48.0)
    there.arm.clock.run(2.2)
    there.board.set_up()
    return heard(there)


def meanwhile(there, happens):
    """It ran, and then its power was off, and this happened. It has its power again."""
    arm, board = there.arm, there.board
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up()
    arm.clock.run(0.5)
    arm.power(0.0)
    happens()
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(2.2)


def other_joints(arm, counts):
    """These are other joints now, which say that they stand so many degrees further than they do: {"J5": 0.0}."""
    for name, count in counts.items():
        j = int(name[1]) - 1
        arm.joints[j].is_now(1000 + j)
        arm.joints[j].saved_zero -= round(count / 360 * TEXT["joint"]["pulses"])


def turned_without_power(new_board=False, others=None, pose=(0.0, -60.0, 90.0, 0.0, 45.0, 0.0), **by):
    """It ran, and then its power was off. Meanwhile joints were turned by so many degrees: J3=20.0. new_board = its control board was changed as well, others = these are other joints (other_joints)."""
    from control_board import NEW
    there = bench(start=np.array(pose))
    arm, board = there.arm, there.board

    def happens():
        if new_board:
            board.memory = NEW
            board.restart()
        other_joints(arm, others or {})
        for name, degrees in by.items():
            j = int(name[1]) - 1
            arm.data.qpos[j] += math.radians(degrees)
            arm.motors[j].hold()
    meanwhile(there, happens)
    board.set_up()
    return heard(there)


def another_big_joint(name, beside):
    """Another joint in the place of the base's, the shoulder's or the elbow's, so many degrees from its magnet mark; the others as in the rest pose."""
    from tool_change import REST_DEG
    pose = REST_DEG.copy()
    pose[int(name[1]) - 1] = MARKED[name]["stands"] + beside
    return turned_without_power(others={name: 35.0}, pose=pose)


def before_its_marks():
    there = at_rest()
    there.board.link.marks.known = {}
    return there


def newly_set(first, plate_off=0.0, probe_on=False, **by):
    """Zeros that were newly set, each so many degrees beside: newly_set({"J3": "mark"}, J3=0.24). plate_off: mm that the base plate stands further to the front than the arm knows it."""
    from eyou_joint import PULSES
    there = bench(probe_on)
    for name, degrees in by.items():
        joint = there.arm.joints[int(name[1]) - 1]
        joint.saved_zero -= round(degrees / 360 * PULSES)
        joint.zero = joint.saved_zero
    for name, how in first.items():
        there.board.link.first_zeros.newly(name, how)
    for g in range(there.model.ngeom):
        if there.model.geom(g).name.startswith("base plate"):
            there.model.geom_pos[g][0] += plate_off / 1000
    there.arm.power(48.0)
    return heard(there)


def before_its_plate():
    there = newly_set({f"J{j}": "pin" for j in range(1, 7)})
    there.plate.forgets()
    return there


def with_newer_programs(**wrong):
    """The computer has a program for each kind of board that is not the one they run. there.programs has them, as Software/by_hand.py takes them."""
    there = at_rest()
    there.arm.clock.run(2.0)
    assert there.board.set_up(), there.board.why
    there.programs = there.board.own.new_programs(own_mark(), **wrong)
    return heard(there)


def with_other_boards(**wrong):
    """The same after arm/buses.toml has changed, and the control board has its two new programs already: the other boards do not speak as it does until they have theirs."""
    there = at_rest()
    for b in there.board.own.all:
        b.program = b.new(other_text=True)
    there.arm.power(0.0)
    there.arm.clock.run(1.0)
    there.arm.power(48.0)
    there.arm.clock.run(3.0)
    assert there.board.set_up(), there.board.why
    there.programs = there.board.own.new_programs(own_mark(), **wrong)
    return there                                                # not heard(): without these boards nobody knows how the shoulder stands


def with_an_older_control_board():
    """The control board's two programs were made from another arm/buses.toml than this computer's."""
    there = with_newer_programs()
    there.board.link.mark ^= 1
    return there


def to_the_pin(arm, joint):
    off = arm.angles()[[about["name"] for about in arm.about].index(joint)]
    return 0.0 if abs(off) < goes_in(joint) else -float(off)


@dataclass(frozen=True)
class Situation:
    makes: Callable
    about: str


SITUATIONS = {
    "at rest": Situation(at_rest, "it has just got its power"),
    "stopped in a holder": Situation(taking, "somebody stopped it while it took the hotend"),
    "lock switch out of place": Situation(with_a_wrong_switch, "the switch that says that a tool is locked was set without its gauge"),
    "new control board": Situation(with_a_new_control_board, "its control board is new and has seen no zero pin yet"),
    "turned without power": Situation(lambda: turned_without_power(J2=14.0, J3=-20.0), "its shoulder and its elbow were turned while its power was off"),
    "forearm turned without power": Situation(lambda: turned_without_power(J4=30.0), "its forearm was turned while its power was off"),
    "control board changed": Situation(lambda: turned_without_power(new_board=True), "its control board is new, and this computer has seen its joints before"),
    "another joint": Situation(lambda: turned_without_power(others={"J5": 0.0}), "there is another joint in its wrist"),
    "another elbow": Situation(lambda: another_big_joint("J3", 2.0), "there is another joint in its elbow, and it stands before its magnet mark"),
    "another elbow, further off": Situation(lambda: another_big_joint("J3", 17.0), "there is another joint in its elbow, 17° from its magnet mark"),
    "another base": Situation(lambda: another_big_joint("J1", -14.0), "there is another joint in its base, 14° from its magnet mark"),
    "lying low, three zeros lost": Situation(lambda: turned_without_power(others={"J1": 140.0, "J2": -65.0, "J3": 95.0}, pose=(14.0, -28.0, -65.0, -83.0, -15.0, 36.0)),
                                             "there are other joints in its base, its shoulder and its elbow, and it lies stretched out over the bench, 10 mm from a holder"),
    "marks not learnt": Situation(before_its_marks, "it has shown all its zeros and has not learnt its magnet marks yet"),
    "first zeros": Situation(before_its_plate, "all six zero pins were in, and it has not felt its base plate yet"),
    "new elbow, zero set": Situation(lambda: newly_set({"J3": "mark"}, J3=0.24), "there is another joint in its elbow, which has its first zero from its magnet mark"),
    "new elbow, far beside": Situation(lambda: newly_set({"J3": "mark"}, J3=0.42), "the same, and its first zero is so far beside that the arm will miss its touch probe"),
    "probe put on by hand": Situation(lambda: newly_set({"J3": "mark"}, probe_on=True, J3=0.42), "the same, and somebody has put the touch probe on by hand"),
    "base plate moved": Situation(lambda: newly_set({}, plate_off=0.5), "its base plate was off and stands 0.5 mm further to the front. It notices when it takes the touch probe"),
    "wrong zero": Situation(with_a_wrong_zero, "its shoulder stands 18° from where it says"),
    "new programs": Situation(with_newer_programs, "the computer has other programs for the boards on the arm than they run"),
    "a new program that is no good": Situation(lambda: with_newer_programs(T_board_at_J2={"hangs": 3.0}), "the computer has other programs for the boards, and the one for the board at the shoulder falls silent there"),
    "boards that speak otherwise": Situation(with_other_boards, "what the boards say to each other has changed, and only the control board has its new programs"),
    "older control board": Situation(with_an_older_control_board, "what the boards say to each other has changed on the computer, and the control board does not have its new programs yet"),
}
