"""Simulated arms to try things on: one at rest, one that was stopped in a tool's holder, one whose lock switch stands wrong, one whose shoulder has a wrong zero. For Software/serve.py and sim/serve_check.py.

    there = SITUATIONS["at rest"].makes()               there.arm has its power, and there.board has heard it
    to_the_pin(arm, "J2")                               degrees that this joint still has to turn before its zero pin goes in, + or -; 0 when it goes in, as a person would find
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "arm")) if p not in sys.path]


SHOULDER = 1
GOES_IN = 0.02                  # degrees beside its zero at which a zero pin still goes in: its slot is up to 0.03 mm wider than the pin, 30 to 52 mm from the axis (docs/mechanics.md)


def bench(**how):
    """The arm among the holders of its two tools for a print, with both in them (holders.AtHolder). Its power is off."""
    from holders import AtHolder
    return AtHolder("hotend", beside=("touch probe",), **how)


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


def to_the_pin(arm, joint):
    off = arm.angles()[[about["name"] for about in arm.about].index(joint)]
    return 0.0 if abs(off) < GOES_IN else -float(off)


@dataclass(frozen=True)
class Situation:
    makes: Callable
    about: str


SITUATIONS = {
    "at rest": Situation(at_rest, "it has just got its power"),
    "stopped in a holder": Situation(taking, "somebody stopped it while it took the hotend"),
    "lock switch out of place": Situation(with_a_wrong_switch, "the switch that says that a tool is locked was set without its gauge"),
    "wrong zero": Situation(with_a_wrong_zero, "its shoulder stands 18° from where it says"),
}
