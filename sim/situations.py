"""Simulated arms to try things on: one at rest, one that was stopped in a tool's holder, one whose shoulder has a wrong zero. For Software/serve.py and sim/serve_check.py.

    arm, board = SITUATIONS["at rest"].makes()          the arm has its power, and its board has heard it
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

from bus_arm import Arm  # noqa: E402
from control_board import Board  # noqa: E402

SHOULDER = 1
GOES_IN = 0.3                   # degrees beside its zero at which a simulated pin still goes in: a real one fits its slot more closely, but no person moves the simulated link by hand


def heard(arm, board):
    """Both, once the board has said how the arm stands, and after its set-up whether the zeros can be right. Whoever gets the arm may ask that at once."""
    began, link = arm.clock.now, board.link
    while link.report is None or link.state != "asleep" and link.zero == "not known":
        assert arm.clock.now - began < 2.0, "the board does not say how the arm stands"
        arm.clock.run(0.005)
    return arm, board


def at_rest():
    from tool_change import REST_DEG
    arm = Arm(start=REST_DEG)
    board = Board(arm)
    arm.power(48.0)
    return heard(arm, board)


def with_a_wrong_zero(zero=-18.0, pose=(0.0, -40.0, 75.0, 0.0, 40.0, 0.0)):
    """Its shoulder says that it stands `zero` degrees in front of where it does. Set up already, so that it knows that something is wrong."""
    arm = Arm(start=np.array(pose))
    arm.motors[SHOULDER].zero = np.radians(-zero)
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up()
    return heard(arm, board)


def taking(name="hotend", says="shutting the hotend's lock ring", after=2.05):
    """The arm, the holder and the tool (holders.AtHolder) after somebody has stopped it on its way to take the tool, its lock ring half turned."""
    import change
    from holders import AtHolder
    there = AtHolder(name)
    arm, board = there.arm, there.board
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    its, since = change.Change(board.link, name), None
    while not (its.done or its.failed) and board.state == "on":
        its.tick()
        since = arm.clock.now if since is None and its.says == says else since
        if since is not None and arm.clock.now - since >= after:
            board.stop()
        arm.clock.run(0.005)
    arm.clock.run(1.0)
    return there


def in_a_holder():
    there = taking()
    return there.arm, there.board


def to_the_pin(arm, joint):
    off = arm.angles()[[about["name"] for about in arm.about].index(joint)]
    return 0.0 if abs(off) < GOES_IN else -float(off)


@dataclass(frozen=True)
class Situation:
    makes: Callable
    about: str


SITUATIONS = {
    "at rest": Situation(at_rest, "it has just got its power"),
    "stopped in a holder": Situation(in_a_holder, "somebody stopped it while it took the hotend"),
    "wrong zero": Situation(with_a_wrong_zero, "its shoulder stands 18° from where it says"),
}
