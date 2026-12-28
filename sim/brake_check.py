"""A person opens one joint's brake from the arm's page and turns the joint by hand: does the brake shut whatever ends the holding, and does the arm know afterwards where it stands?

Run:  python sim/brake_check.py        one line for each check; some minutes. With names of checks: only those

The control board, its watch and Software/by_hand.py are the real programs, the arm and its joints are the simulator's. A simulated joint opens its brake by EYOU's two settings
(docs/joints.md). That a real one does so, and what it does when its line breaks meanwhile, the bench has to show (docs/todo.md, section 3).
"""

from __future__ import annotations

import sys

import numpy as np

import traced
from bus_arm import Arm, arm_model
from bus_check import HOME, until
from control_board import Board, build
import by_hand
from workers import side_by_side

NAMES, OPEN = by_hand.NAMES, by_hand.planner.TEXT["by_hand"]["open"] / 1000
BITES = 0.15                                          # s until a brake that is told to shut holds (sim/eyou_joint.py)
said = []


def say(good, line):
    said.append((bool(good), line))


class Person:
    """At the arm's page: holds the button, and pushes the joint."""

    def __init__(self, set_up=True):
        self.arm = Arm(start=HOME)
        self.board = Board(self.arm)
        self.arm.power(48.0)
        self.arm.clock.run(2.2)
        self.link, self.hand, self.holds, self.ends = self.board.link, by_hand.ByHand(self.board.link), None, ""
        self.arm.clock.every(0.005, self.hand.tick)
        self.arm.clock.every(0.15, self._press)
        if set_up:
            assert self.board.set_up(), self.board.why

    def let_go(self):
        """The button is up, and the page says so."""
        joint, self.holds = self.holds["joint"], None
        assert self.hand.goes_on("open brake", joint=joint, let_go=True)

    def _press(self):
        if self.holds and not self.ends:
            how = {**self.holds, "goes_on": self.goes_on}
            if not self.hand.goes_on("open brake", **how):
                self.ends = self.hand.do("open brake", **how)
            self.goes_on = True

    def press(self, joint, held=True):
        self.holds, self.goes_on, self.ends = {"joint": joint, "somebody_holds_the_arm": held}, False, ""

    def opens(self, joint, **how):
        """Presses, and says after how long the brake is open, or why it stays shut."""
        self.press(joint, **how)
        began = self.arm.clock.now
        until(self.arm, lambda: self.loose() or self.ends or not self.hand.busy and self.goes_on, 8.0)
        return self.arm.clock.now - began if self.loose() else self.ends or self.hand.failed

    def loose(self):
        return [NAMES[j] for j, motor in enumerate(self.arm.motors) if motor.how == "loose"]

    def shuts(self, most=3.0):
        """Seconds until every brake holds."""
        began = self.arm.clock.now
        until(self.arm, lambda: not self.loose(), most)
        return self.arm.clock.now - began if not self.loose() else None

    def rests(self):
        self.holds = None
        until(self.arm, lambda: not self.hand.busy, 8.0)
        return self.hand.failed or self.hand.came


def each_joint():
    for j, name in enumerate(NAMES):
        its = Person()
        falls = name in by_hand.planner.TEXT["by_hand"]["falls"]
        if falls:
            no = its.opens(name, held=False)
            its.arm.clock.run(0.5)
            say(isinstance(no, str) and "somebody holds the arm" in no and not its.loose() and its.board.state == "ready", f"{name}, with which the arm falls, and nobody has said that somebody holds it: its brake stays shut. {no}")
        stood = its.arm.angles().copy()
        took = its.opens(name)
        its.arm.clock.run(1.0)
        alone, turned = its.loose() == [name], its.hand.state()["turned"]
        its.let_go()
        shut = its.shuts()
        came = its.rests()
        went = its.arm.angles() - stood
        others = np.abs(np.delete(went, j)).max()
        good = isinstance(took, float) and alone and shut is not None and shut < BITES + 0.05 and others < 1.0 and its.board.state == "ready" and abs(turned) <= abs(went[j]) + 0.2
        say(good, f"{name}: open {took if isinstance(took, str) else f'{took:.1f} s'} after the button goes down, and no other. Let go, it holds {shut or 99:.2f} s later. {came}; the arm is {its.board.state}")


def shut_by(joint="J2"):
    """Whatever ends the holding. The shoulder falls meanwhile, as nobody holds this one."""
    def gone(its):
        its.holds = None

    def computer_hangs(its):
        its.holds, its.board.computer = None, False

    slow = by_hand.HELD + OPEN
    for what, ends, most in (
            ("the page is closed, or its network is gone", gone, slow), ("the computer hangs", computer_hangs, OPEN), ("Stop, on the page", lambda its: its.hand.do("stop"), 0.05),
            ("the grip is let go", lambda its: its.arm.box.lets_go(), 0.05), ("the 48 V fail", lambda its: its.arm.power(0.0), 0.05), ("the control board starts anew", lambda its: its.board.restart(), 0.1)):
        its = Person()
        opened = isinstance(its.opens(joint), float)
        its.arm.clock.run(0.2)
        opened = opened and its.loose() == [joint]
        ends(its)
        shut = its.shuts()
        still = its.board.state
        its.arm.clock.run(1.0)
        say(opened and shut is not None and shut < most + BITES + 0.03 and not its.loose(), f"{what}: the brake holds {'never' if shut is None else f'{shut:.2f} s'} later{', and stays shut though the button is held' if its.holds else ''}; {its.ends or its.hand.failed or its.hand.came or its.board.why}")
    for what, dies in (("the control board's program", lambda its: setattr(its.board, "alive", False)), ("the program of its second processor", lambda its: setattr(its.board.watch, "alive", False))):
        its = Person()
        its.opens(joint)
        dies(its)
        its.arm.clock.run(2.0)
        open_still, words = its.loose() == [joint], its.hand.failed
        its.arm.box.lets_go()
        shut = its.shuts()
        say(open_still and "Let go of the grip" in words and shut is not None and shut < its.arm.box.LATEST + BITES + 0.03,
            f"{what} hangs while a brake is open: nothing on the line shuts the brake, and the page says so. The grip let go does, {shut or 99:.2f} s later, as the joint loses its 48 V; {words}")


def sides_are_joined():
    """The watch shuts the gates then. While a brake is open it leaves the control board the time to shut that first."""
    its = Person()
    its.opens("J6")
    its.board.watch.joined = 0.0
    shut = its.shuts(12.0)
    its.arm.clock.run(1.0)
    say(shut is not None and "joined" in its.board.why and not its.loose() and "Let go of the grip" not in its.hand.failed, f"something on the computer's side touches the arm's metal while a brake is open: the brake is shut first, and then the lines; {its.board.why}")


def does_not_say_it_is_shut():
    its = Person()
    its.opens("J6")
    joint = its.arm.joints[5]
    joint.ignores |= {(0x2110, 0), (0x2111, 0)}
    its.let_go()
    its.arm.clock.run(1.5)
    words, no = its.board.why, its.hand.failed
    its.board.link.ask("switch on")
    its.arm.clock.run(0.5)
    say(its.loose() == ["J6"] and "Let go of the grip" in words and "Let go of the grip" in no and its.board.state == "stopped", f"a joint that does not do it: {words}")
    joint.ignores -= {(0x2110, 0), (0x2111, 0)}
    its.arm.clock.run(0.3)
    say(not its.loose() and "is shut again" in its.board.why, "and it is told so again and again until it says that it is shut")


def when_it_may_not():
    its = Person()
    assert its.board.switch_on(), its.board.why
    no = its.opens("J1")
    its.arm.clock.run(0.5)
    say(isinstance(no, str) and its.board.state == "on" and not its.loose(), f"while the arm is on: {no}")
    its = Person()
    its.opens("J1")
    second = its.hand.do("open brake", joint="J4")
    its.board.link.open_brake("J4")
    its.arm.clock.run(0.05)
    on = its.hand.do("switch on")
    its.board.link.leader.ask("switch on")
    its.arm.clock.run(0.1)
    say(second and on and its.loose() == ["J1"], f"while one is open: another one stays shut, and nothing is switched on; {second}")
    its = Person()
    its.board.link.open_brake("J3", held=False)
    its.arm.clock.run(0.2)
    say(not its.loose() and its.board.state == "ready", "a program that asks for the elbow's brake and does not say that somebody holds the arm: the control board leaves it shut as well")
    its = Person()
    its.arm.box.lets_go()
    its.arm.clock.run(0.1)
    no = its.opens("J1")
    say(isinstance(no, str) and not its.loose(), f"while the grip is not held, or the button is pressed: {no}")


def a_joint_that_fails():
    """One that does not come on any more, and stands in the way: the others wake, and it can still be turned."""
    its = Person(set_up=False)
    its.arm.joints[3].broken = 0x2310
    took = its.opens("J5")
    say(isinstance(took, float) and its.loose() == ["J5"], f"another joint reports a fault and the arm cannot be switched on: J5's brake opens all the same{'' if isinstance(took, float) else ': ' + took}")


def past_its_travel():
    """Turned further than its wires allow: the arm says so at once, as after any other way there."""
    its = Person()
    its.opens("J6")
    its.arm.data.qvel[5] = np.radians(400)
    its.arm.clock.run(1.2)
    its.let_go()
    came = its.rests()
    zero, at = its.board.link.zero_words, its.arm.angles()[5]
    say("J6" in zero, f"J6 turned by hand to {at:.0f} degrees: {came}. {zero}")


CHECKS = (each_joint, shut_by, sides_are_joined, does_not_say_it_is_shut, when_it_may_not, a_joint_that_fails, past_its_travel)


def found(k):
    said.clear()
    try:
        CHECKS[k]()
    except Exception as why:
        say(False, f"{CHECKS[k].__name__} did not get to its end: {why!r}")
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    chosen, bad = [k for k, c in enumerate(CHECKS) if not sys.argv[1:] or any(w in c.__name__ for w in sys.argv[1:])], 0
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    with side_by_side(len(chosen)) as pool:
        for lines in pool.map(found, chosen):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
