"""Does the touch probe set newly set zeros fine, and does no job run before that? With the boards' own firmware, what a person can ask for (Software/by_hand.py), and the base plate and the probe as
they are drawn; the balls, the studs and the plate's edges are touched in the simulator.

    python sim/fine_check.py                    some 15 minutes
    python sim/fine_check.py elbow plate_moved  the plate learnt, and only these
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

import limits_check as limits
import by_probe
import first_zeros
import plate
from holders import AtHolder
from shut_angles import ShutAngles
from limits_check import arm_model, build, by_hand, planner, until
from tool_change import ARM, REST_DEG, TOOLS, solve, waiting
from workers import side_by_side

import traced

NAMES, PULSES = by_hand.NAMES, by_hand.links.PULSES
GOOD, GOOD_J6 = 0.05, 0.1       # degrees a zero may be off when it is fine
TO_THE_PROBE = solve(waiting(TOOLS.index("touch probe")))
said = []


def say(good, line):
    said.append((bool(good), line))


def bench(wrong=(0.0,) * 6, first=(), learnt=None, on=False, folder=None):
    """An arm at rest and on, whose joints each say so many degrees more than they stand. first: {"J3": "mark"}, whose zero is newly set. learnt: what it knows of the plate."""
    there = AtHolder("touch probe", on=on)
    for joint, by in zip(there.arm.joints, wrong):
        joint.saved_zero -= round(by / 360 * PULSES)
        joint.zero = joint.saved_zero
    there.arm.power(48.0)
    there.arm.clock.run(2.2)
    link, file = there.board.link, folder and Path(folder)
    link.first_zeros = first_zeros.FirstZeros(file and file / "first-zeros.json")
    for name, by in dict(first).items():
        link.first_zeros.newly(name, by)
    knows = plate.Plate(file and file / "plate.json")
    if learnt:
        knows.learns(*learnt)
    hand = by_hand.ByHand(link, plate=knows)
    there.arm.clock.every(0.005, hand.tick)

    def asks(what, **how):
        """"" when it was done, else why not."""
        no = hand.do(what, **how)
        until(there.arm, lambda: no or not hand.busy, 1200.0)
        there.arm.clock.run(0.02)
        return no or hand.failed or ("it never ends" if hand.busy else "")
    return there, hand, asks, asks("switch on")


def off(there):
    """How many degrees more each joint says than it stands."""
    return np.array([joint.pulses() for joint in there.arm.joints]) * 360 / PULSES - there.arm.angles()


def job_waits(there, hand):
    """What an arm says to a job, "" when it begins."""
    with tempfile.TemporaryDirectory() as folder:
        limits.jobs.Job.kept(Path(folder), by_hand.links.Path_(planner.pulses(planner.way(hand._is_at(), REST_DEG - np.eye(6)[0] * 3, 0.3)), tested=True))
        runner, was = limits.jobs.Runner(there.board.link, Path(folder), lambda *_: None), there.arm.angles()
        for _ in range(100):
            runner.tick()
            there.arm.clock.run(0.01)
        return runner.says if np.abs(there.arm.angles() - was).max() < 0.05 else ""


def fine(there):
    return np.all(np.abs(off(there)) < [GOOD] * 5 + [GOOD_J6])


def worst(there):
    its = np.abs(off(there))
    return f"J1 to J5 are off by {its[:5].max():.3f} degrees at most and J6 by {its[5]:.2f}"


def shifts(there, what, mm):
    """Every piece of a thing stands so much further along the bench's x and y."""
    m = there.model
    for g in range(m.ngeom):
        if m.geom(g).name.startswith(what):
            m.geom_pos[g] += np.array([*mm, 0.0]) / 1000


# ---- all is well
def learns():
    """A new arm: all six zeros from their pins, and the plate never felt."""
    there, hand, asks, no = bench(first=dict.fromkeys(NAMES, "pin"))
    waits, before, began = job_waits(there, hand), hand.state()["knows_plate"], there.arm.clock.now
    no = no or asks("set zeros fine")
    after, took = hand.state(), there.arm.clock.now - began
    goes = "" if no else job_waits(there, hand)
    say(not no and "first zero only" in waits and not before and after["knows_plate"] and not after["first_zero"] and not goes and fine(there),
        f"a new arm whose six pins were in: no job runs. It takes the probe, feels the base plate at {len(plate.TOUCHES)} places and keeps that, in {took:.0f} s; then a job begins{'; ' + (no or goes) if no or goes else ''}")
    return None if no else (hand.plate.felt, hand.plate.opened)


def elbow(learnt):
    """Another elbow, whose zero is from its mark."""
    with tempfile.TemporaryDirectory() as folder:
        wrong = np.array([0, 0, 0.24, 0, 0, 0])
        there, hand, asks, no = bench(wrong, {"J3": "mark"}, learnt, folder=folder)
        waits, asleep = job_waits(there, hand), first_zeros.FirstZeros(Path(folder) / "first-zeros.json").by
        beside = ARM.fk(TO_THE_PROBE + np.radians(wrong))[:2, 3] - ARM.fk(TO_THE_PROBE)[:2, 3]
        began = there.arm.clock.now
        no = no or asks("set zeros fine")
        came, took = hand.came, there.arm.clock.now - began
        no = no or asks("switch on")
        goes = "" if no else job_waits(there, hand)
        kept = first_zeros.FirstZeros(Path(folder) / "first-zeros.json").by, plate.Plate(Path(folder) / "plate.json").felt == hand.plate.felt
    say(not no and "first zero only" in waits and asleep == {"J3": "mark"} and not goes and fine(there) and kept == ({}, True) and np.abs(off(there)[[0, 1, 3, 4, 5]]).max() < 1e-3,
        f"another elbow, {wrong[2]:g} degrees off by its mark, which is {np.linalg.norm(beside):.1f} mm at the probe: it fetches the probe itself, and in {took:.0f} s {worst(there)}. Only the elbow's zero was changed, "
        f"and a job begins{'; ' + (no or goes) if no or goes else ''}. It says: {came}")


def put_on_by_hand(learnt):
    """All six zeros newly set, and all of them badly."""
    wrong = np.array([0.25, -0.2, 0.2, 0.5, -0.4, 0.6])
    beside = np.linalg.norm(ARM.fk(TO_THE_PROBE + np.radians(wrong))[:2, 3] - ARM.fk(TO_THE_PROBE)[:2, 3])
    there, hand, asks, no = bench(wrong, dict.fromkeys(NAMES, "pin"), learnt)
    missed = no or asks("set zeros fine")
    rests = np.abs(there.arm.angles() - REST_DEG).max() < 1.5 and there.board.state == "on"
    say("puts the probe on by hand" in missed and rests, f"zeros so far off that the arm comes {beside:.1f} mm beside the probe: it presses on nothing, goes back to its rest pose and says so: {missed}")
    there, hand, asks, no = bench(wrong, dict.fromkeys(NAMES, "pin"), learnt, on=True)
    there.board.link.shuts = ShutAngles()                       # the arm has never taken this probe
    began = there.arm.clock.now
    no = no or asks("set zeros fine")
    say(not no and fine(there) and not hand.state()["first_zero"], f"the probe put on by hand, the same is asked for again: in {(there.arm.clock.now - began) / 60:.0f} minutes {worst(there)}, and the probe lies in its "
        f"holder{'; ' + no if no else ''}. It says: {hand.came}")


# ---- something is wrong, and no zero is changed
def slipped(learnt):
    wrong = np.array([0, 0.2, 0, 0, 0, 0])
    there, hand, asks, no = bench(wrong, {"J5": "pin"}, learnt)
    no = no or asks("set zeros fine")
    unfit = hand.state()["unfit"] or {}
    say("J2 stands" in no and "No zero is changed" in no and np.allclose(off(there), wrong, atol=1e-3) and "J5" in hand.state()["joints"] and hand.state()["joints"]["J5"]["first"] and unfit.get("joint") == "J2"
        and "J2 stands" in job_waits(there, hand), f"a shoulder whose link has slipped by {wrong[1]:g} degrees, and nobody has said so. No job runs: {no}")


def pin_not_in(learnt):
    wrong = np.array([0, 0, 0, 1.3, 0, 0])
    there, hand, asks, no = bench(wrong, {"J4": "pin"}, learnt)
    no = no or asks("set zeros fine")
    say("J4's new zero is 1.3" in no and "pin was not in" in no and np.allclose(off(there), wrong, atol=1e-3) and hand.state()["joints"]["J4"]["first"] == "pin", f"a pin of J4 that was not in all the way, {wrong[3]:g} degrees off: {no}")


def another_stylus(learnt):
    """Knocked, or another one."""
    there, hand, asks, no = bench((0,) * 6, {}, learnt)
    began, no = there.arm.clock.now, no or asks("take tool", tool="touch probe")
    well, took = no or ("" if hand._on() == "touch probe" and there.board.state == "on" else "it is not on"), there.arm.clock.now - began
    say(not well and took < 75, f"with all as it was the arm takes the probe, looks at the plate and keeps the probe on: {took:.0f} s in all{'; ' + well if well else ''}")
    no = no or asks("put tool back")
    m, tip = there.model, [g for g in range(there.model.ngeom) if there.model.geom(g).name in ("touch probe, tip", "touch probe, stylus")]
    m.geom_pos[tip] += [0.0006, 0, 0]
    no = no or asks("take tool", tool="touch probe")
    say("No zero is changed" in no and np.abs(off(there)).max() < 1e-3 and hand.state()["unfit"]["joint"] == "" and "No zero" in job_waits(there, hand),
        f"the stylus knocked 0.6 mm aside, found as the arm takes the probe the next time. No job runs: {no}")
    again = asks("set zeros fine", plate_or_probe_changed=True)
    say(not again and hand.state()["knows_plate"] and not hand.state()["unfit"] and not job_waits(there, hand) and hand.plate.felt != learnt[0] and np.abs(off(there)).max() < 1e-3, f"a person says that it is another one: {again or hand.came}")


def plate_moved(learnt):
    there, hand, asks, no = bench((0,) * 6, {"J3": "pin"}, learnt)
    shifts(there, "base plate", (0.5, 0.0))
    no = no or asks("set zeros fine")
    say("No zero is changed" in no and np.abs(off(there)).max() < 1e-3 and hand.state()["joints"]["J3"]["first"] == "pin" and hand.state()["unfit"]["joint"] == "", f"the base plate 0.5 mm further to the front than it was: {no}")


def not_yet(learnt):
    """When the arm may take the plate as it feels it for the one it goes by."""
    of, all_six = lambda by: first_zeros.FirstZeros.not_yet(type("", (), {"by": by}), *how), dict.fromkeys(NAMES, "pin")
    how = (False, False)
    new = [bool(of(by)) for by in (all_six, {"J3": "pin"}, {}, {**all_six, "J3": "mark"}, {"J3": "mark"})]
    how = (True, True)
    changed = [bool(of(by)) for by in (all_six, {}, {"J3": "pin"}, {**all_six, "J3": "mark"}, {"J3": "mark"})]
    how = (True, False)
    known = [bool(of(by)) for by in (all_six, {"J3": "pin"}, {"J3": "mark"})]
    say(new == [False, False, False, True, True] and changed == [False, False, True, True, True] and not any(known),
        "the plate is learnt with zeros from pins only, and never with one from a mark. After another plate or probe a single new pin is not enough: then all six have to be in")


OTHERS = (elbow, put_on_by_hand, slipped, pin_not_in, another_stylus, plate_moved, not_yet)


def run(name, learnt):
    said.clear()
    globals()[name](learnt)
    return list(said)


def first():
    said.clear()
    return learns(), list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    names = [check.__name__ for check in OTHERS]
    with side_by_side(6) as pool:
        learnt, lines = pool.submit(first).result()
        jobs = [pool.submit(run, name, learnt) for name in names if name in (sys.argv[1:] or names)] if learnt else []
        for job in [None, *jobs]:
            for good, line in job.result() if job else lines:
                said.append((good, line))
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    bad = not jobs or any(not good for good, _ in said)
    print("Verdict:", "FAIL" if bad else "pass")
    return int(bad)


if __name__ == "__main__":
    traced.run(main)
