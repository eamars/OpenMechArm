"""Does each joint push no harder than it should where it stands, whoever goes wrong: the job, the joint or the program that leads the arm?

Run:  python sim/limits_check.py       one line for each check; about a minute

The shoulder may lift with all it has only in front, as its rear stops do not stand it (docs/developments_plans/ADR-005-shoulder_stop). J6 gets what the tool's
lock ring needs only while the arm stands at a holder. The figures are in arm/arm.toml, the rule is in Firmware/control/core/limits.c, and the watch goes by what
the joints themselves say (Firmware/control/watch/watch.c). The arm, its joints and the two programs are those of sim/bus_check.py and sim/watch_check.py.
"""

from __future__ import annotations

import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from bus_arm import Arm, arm_model, buses
from bus_check import HOME, arm_now, ready, standing, until
from control_board import Board, build, link
from watch_check import goes_wrong

import planner  # noqa: E402  (control_board knows where it is)

SHOULDER, WRIST = 1, 5
PUSH = [j["push"] for j in buses.joints()]
LOW, HIGH, FORTH = PUSH[SHOULDER]["back"], PUSH[SHOULDER]["strong"], PUSH[SHOULDER]["forth"]
FRONT, BEHIND, AT_LATEST = (PUSH[SHOULDER][k] for k in ("front", "behind", "at_latest"))
WEAK, LOCK = PUSH[WRIST]["forth"], PUSH[WRIST]["lock"]
IN_FRONT, BACK = HOME + [0, FRONT + 20.0 - HOME[1], 0, 0, 0, 0], HOME + [0, planner.LIMITS[SHOULDER][0] + 1.0 - HOME[1], 0, 0, 0, 0]
said = []


def say(good, line):
    said.append((bool(good), line))


def goes(board, to, share=0.95):
    """Sends the arm there and does not wait."""
    board.link.run(link.Path_(planner.pulses(planner.way(arm_now(board), to, share)), tested=True))


def follows(board, to, share=0.95, after=0.0):
    """The same as a path without an end, for a leader that goes on whatever happens: see watch_check."""
    rows = planner.way(arm_now(board), to, share)
    board.follow(lambda t: rows[min(max(0, round((t - after) / board.period)), len(rows) - 1)])


def there(board, most=8.0):
    until(board.arm, lambda: not board.link.running, most)
    return not board.link.running and not board.refused and board.state == "on"


def may(arm, j):
    """How hard joint j may push at this moment, N·m: with its angle falling, and rising. From the joint itself."""
    return arm.joints[j]._most()


def about(a, b):
    return abs(a - b) < 0.02 * b


def seen(arm, j):
    """From now on, every millisecond: the joint's angle and its two limits."""
    rows = []
    arm.clock.every(0.001, lambda: rows.append((arm.angles()[j], *may(arm, j))))
    return rows


def on():
    arm, board, good = ready()
    assert good and board.switch_on(), board.why
    return arm, board


def by_the_angle():
    arm, board, _ = ready()
    say(about(may(arm, SHOULDER)[0], LOW) and about(may(arm, SHOULDER)[1], FORTH), f"set up, behind, J2 may push with {may(arm, SHOULDER)[0]:.0f} N·m back and {may(arm, SHOULDER)[1]:.0f} down")
    board.switch_on()
    rows, fine = seen(arm, SHOULDER), []
    for to in (IN_FRONT, BACK, IN_FRONT):
        goes(board, to)
        fine.append(there(board))
    arm.clock.run(0.1)
    angle, back, forth = np.array(rows).T
    high = back > 1.02 * LOW
    falls, rises = np.flatnonzero(high[:-1] & ~high[1:]), np.flatnonzero(~high[:-1] & high[1:])
    say(all(fine) and not arm.hit and forth.max() < 1.02 * FORTH, f"J2 goes to the front, all the way back and to the front again at full speed: down it never may push with more than {forth.max():.0f} N·m{'; ' + board.why if board.why else ''}")
    say(len(rises) == 2 and len(falls) == 1, "it gets and loses its higher limit once each time")
    if len(rises) != 2 or len(falls) != 1:
        return
    say(len(rises) == 2 and len(falls) == 1 and angle[rises].min() > FRONT and back.max() < 1.02 * HIGH and about(back[-1], HIGH),
        f"lifting it gets its {back.max():.0f} N·m at {', '.join(f'{a:.1f}' for a in angle[rises])} degrees, and never behind {FRONT:.0f}")
    say(len(falls) == 1 and AT_LATEST < angle[falls[0]] < FRONT and angle[high].min() > AT_LATEST, f"on its way back it is down to {LOW:.0f} at {angle[falls[0]]:.1f} degrees; {AT_LATEST:.0f} would be too late")
    middle = (FRONT + BEHIND) / 2
    changes = len(rises) + len(falls)
    board.follow(lambda t, start=arm_now(board): start + np.array([0, 1, 0, 0, 0, 0]) * (middle - start[SHOULDER]) * min(1.0, t / 2) ** 2 * (3 - 2 * min(1.0, t / 2)) + [0, 1.5 * np.sin(6 * max(0.0, t - 2)) * (t > 2), 0, 0, 0, 0], seconds=6.0)
    there(board, 9.0)
    high = np.array(rows)[:, 1] > 1.02 * LOW
    say((high[1:] != high[:-1]).sum() == changes and board.state == "on", "it swings a little between the two angles: the limit does not go up and down with it")
    goes(board, IN_FRONT)
    there(board)
    arm.joints[SHOULDER].fail("E123")
    until(arm, lambda: standing(arm))
    arm.joints[SHOULDER].heal()
    arm.clock.run(0.05)
    first = [may(arm, SHOULDER)[0]]
    board.link.ask("set up")
    until(arm, lambda: first.append(may(arm, SHOULDER)[0]) or board.state == "setting up", 3.0)
    until(arm, lambda: first.append(may(arm, SHOULDER)[0]) or board.state == "ready", 3.0)
    say(min(first) < 1.02 * LOW and board.switch_on() and about(may(arm, SHOULDER)[0], HIGH), f"set up again in front, it begins with {min(first):.0f} and has its {may(arm, SHOULDER)[0]:.0f} before the drives take the arm")


def it_carries():
    """The limits are worth nothing if the arm cannot live with them: stretched out with 2 kg in hand, nearly level, up from there, over the top and forwards again."""
    straight = lambda shoulder: np.array([0.0, shoulder, 0, 0, 0, 0])
    arm = Arm(start=straight(-60.0), tool='<geom name="load" type="sphere" size="0.03" pos="0 0 0.06" mass="2"/>')
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    rows, fine = [], []
    arm.clock.every(0.001, lambda: rows.append((arm.angles()[SHOULDER], arm.motors[SHOULDER].torque)))
    for to in (-5.0, -60.0, BACK[SHOULDER], -60.0):
        goes(board, straight(to), 0.5)
        fine.append(there(board) and abs(arm.angles()[SHOULDER] - to) < 0.1)
    angle, torque = np.array(rows).T
    front, behind = angle > FRONT, angle < BEHIND
    say(all(fine) and not arm.hit and board.worst.max() < 1.5,
        f"stretched out with 2 kg the arm goes down to level, up again, all the way back and forwards again, never more than {board.worst.max():.1f} degrees behind: "
        f"J2 lifts with {-torque[front].min():.0f} N·m of {HIGH:.0f}, brings it forwards from behind with {torque[behind].max():.0f} of {FORTH:.0f} and holds it there with {max(0.0, -torque[behind].min()):.0f} of {LOW:.0f}{'; ' + board.why if board.why else ''}")


def joint_does_not_obey():
    j2 = "J2 does not have the torque limit"
    arm, board = on()
    arm.joints[SHOULDER].ignore(0x240A)
    goes(board, IN_FRONT)
    until(arm, lambda: standing(arm), 4.0)
    say(standing(arm) and board.why.startswith(j2), f"J2 does not take its higher limit: the arm stands; {board.why}")
    arm, board = on()
    goes(board, IN_FRONT)
    good = there(board)
    arm.joints[SHOULDER].ignore(0x240A)
    goes(board, BACK)
    until(arm, lambda: standing(arm), 4.0)
    say(good and standing(arm) and board.why.startswith(j2) and arm.angles()[SHOULDER] > AT_LATEST - 5.0 and not any(m.fell for m in arm.motors),
        f"J2 does not give back its {HIGH:.0f} N·m at full speed: it stands at {arm.angles()[SHOULDER]:.1f} degrees, {arm.angles()[SHOULDER] - planner.LIMITS[SHOULDER][0]:.0f} before its end; {board.why}")
    arm, board = on()
    goes(board, IN_FRONT)
    arm.clock.run(0.5)
    began = arm.clock.now
    says_nothing_more(arm, SHOULDER)
    until(arm, lambda: standing(arm), 2.0)
    say(standing(arm) and arm.clock.now - began < 0.6 and ("does not say" in board.why), f"J2 says no more which limit it has: the arm stands after {arm.clock.now - began:.2f} s; {board.why}")


def says_not_where():
    """As long as nobody knows where the shoulder stands it has to stay weak: it could be behind."""
    arm = Arm(start=HOME)
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    joint = arm.joints[SHOULDER]
    says = joint._say
    joint._say = lambda cob, data: None if cob == 0x180 + joint.node else says(cob, data)
    board.set_up()
    arm.clock.run(0.3)
    say(about(may(arm, SHOULDER)[0], LOW) and not board.switch_on() and standing(arm), f"J2 takes what it is told and never says where it stands: it keeps to {may(arm, SHOULDER)[0]:.0f} N·m, and the arm stays off; {board.why}")


def says_nothing_more(arm, j):
    """Joint j leaves out the telegram with its limits."""
    arm.joints[j].od[0x1803, 1] |= 1 << 31


def leader_wrong(board, limits, also=None, joint=None):
    """From now on the leader tells joint `limits[0]` other limits, and minds nothing it hears. also = what else goes wrong with it, see watch_check."""
    who, back, forth = limits
    goes_wrong(board, also or "does not stop", joint, -1)
    before, j = board.wrong, board.about[who]
    mA = lambda newtonmetres: round(newtonmetres / j["geared"] / j["motor_torque"] * board.arm.joints[who].rated[1])

    def wrong(line, cob, data):
        return struct.pack("<ii", mA(forth), mA(back)) if cob == 0x300 + j["node"] else before(line, cob, data)
    board.wrong = wrong


def leader_goes_wrong():
    arm, board = on()
    goes(board, IN_FRONT)
    there(board)
    follows(board, BACK)
    arm.clock.run(0.1)
    leader_wrong(board, (SHOULDER, HIGH, FORTH))
    until(arm, lambda: standing(arm), 4.0)
    say(standing(arm) and "J2 may push harder" in board.why and arm.angles()[SHOULDER] > planner.LIMITS[SHOULDER][0],
        f"the leader leaves J2 its {HIGH:.0f} N·m on the way back, and minds nothing: the watch stops the arm, J2 stands at {arm.angles()[SHOULDER]:.1f} degrees, its rear end is {planner.LIMITS[SHOULDER][0]:.0f}; {board.why}")
    arm, board = on()
    follows(board, HOME)
    arm.clock.run(0.1)
    leader_wrong(board, (SHOULDER, LOW, HIGH))
    took = until(arm, lambda: standing(arm), 3.0)
    say(standing(arm) and took < 0.7 and "J2 may push harder" in board.why, f"it gives J2 {HIGH:.0f} N·m downwards: the watch stops the arm after {took:.2f} s; {board.why}")
    arm, board = on()
    follows(board, HOME)
    arm.clock.run(0.1)
    leader_wrong(board, (SHOULDER, LOW, FORTH))
    says_nothing_more(arm, SHOULDER)
    took = until(arm, lambda: standing(arm), 3.0)
    say(standing(arm) and took < 0.7 and "J2 may push harder" in board.why, f"J2 says no more how hard it may push, and it does not mind: the watch stops the arm after {took:.2f} s")
    arm, board = on()
    leader_wrong(board, (0, 1.5 * PUSH[0]["back"], 1.5 * PUSH[0]["forth"]), "runs away", 5)
    arm.clock.run(0.05)
    say(about(max(may(arm, 0)), PUSH[0]["forth"]), f"it gives J1 half as much again: J1 keeps to its {max(may(arm, 0)):.0f} N·m, as the most it may ever have is set in it")
    arm, board = on()
    follows(board, HOME + [20.0, 0, 0, 0, 0, 0], after=1.0)
    arm.clock.run(0.1)
    leader_wrong(board, (WRIST, LOCK, LOCK))
    arm.clock.run(0.7)
    holds = board.link.says["watch"][board.link.watch.report["state"]] == "yes" and about(max(may(arm, WRIST)), LOCK)
    until(arm, lambda: standing(arm), 3.0)
    say(holds and standing(arm) and abs(arm.angles()[0] - HOME[0]) < 0.05 and "J6 may push harder" in board.why,
        f"it gives J6 the lock ring's {LOCK:.0f} N·m and moves J1: the watch stops the arm before J1 has turned {abs(arm.angles()[0] - HOME[0]) + 0.01:.2f} degrees; {board.why}")
    arm, board = on()
    follows(board, HOME)
    arm.clock.run(0.1)
    leader_wrong(board, (WRIST, LOCK, LOCK))
    took = until(arm, lambda: standing(arm), 15.0)
    longest = buses.load()["push"]["lock_for"]
    say(longest < took < longest + 1.0 and "J6 may push harder" in board.why, f"it does not take them back: the watch stops the arm after {took:.1f} s")


def lock_ring():
    arm, board = on()
    goes(board, HOME + [20.0, 0, 0, 0, 0, 0])
    until(arm, lambda: board.tell().moves, 1.0)
    arm.clock.run(0.1)
    say(not board.ask("lock torque", [1]) and about(max(may(arm, WRIST)), WEAK), "asked for while the arm moves, the lock ring's torque is not given")
    there(board)
    given = board.ask("lock torque", [1])
    until(arm, lambda: about(min(may(arm, WRIST)), LOCK), 0.1)
    say(given and about(min(may(arm, WRIST)), LOCK), f"while it stands J6 gets it: {may(arm, WRIST)[0]:.0f} N·m both ways")
    here = arm_now(board)
    goes(board, here + [0, 0, 0, 0, 0, 30.0])
    turned = there(board) and about(arm.angles()[WRIST] - here[WRIST], 30.0)
    goes(board, here + [-5.0, 0, 0, 0, 0, 30.0])
    arm.clock.run(1.0)
    waits, begins = abs(arm.angles()[0] - here[0]) < 0.01 and not board.refused, []
    rows = seen(arm, WRIST)
    arm.clock.every(0.001, lambda: begins.append((abs(board.tell().joint_is[0].target - here[0] / 360 * planner.PULSES) > 5, max(may(arm, WRIST)))))
    given_back = board.link.leader.ask("lock torque", [0]) is None
    went = there(board)
    weak_first = all(torque < 1.02 * WEAK for moved, torque in begins if moved)
    say(turned and waits and given_back and went and weak_first and len(rows) > 100, f"J6 turns with it, the others are not sent anywhere until it is given back and J6 is down to {may(arm, WRIST)[0]:.0f}: a job that forgets it waits{'; ' + board.why if board.why else ''}")
    board.ask("lock torque", [1])
    goes(board, HOME)
    began, was = arm.clock.now, arm.angles()[0]
    until(arm, lambda: abs(arm.angles()[0] - was) > 0.5, 15.0)
    took = arm.clock.now - began
    say(there(board) and buses.load()["push"]["lock_for"] < took < buses.load()["push"]["lock_for"] + 1.5 and max(may(arm, WRIST)) < 1.02 * WEAK, f"never given back, it is gone after {buses.load()['push']['lock_for']} s by itself, and the arm goes on")
    board.ask("lock torque", [1])
    arm.clock.run(0.05)
    board.stop()
    until(arm, lambda: standing(arm))
    arm.clock.run(0.05)
    say(max(may(arm, WRIST)) < 1.02 * WEAK, "a stop takes it away as well")
    arm, board = on()
    given = board.ask("lock torque", [1])
    arm.clock.run(0.1)
    for index in (0x2409, 0x240A):
        arm.joints[WRIST].ignore(index)
    board.link.ask("lock torque", [0])
    arm.clock.run(0.01)
    was = arm.angles()[0]
    board.link.run(link.Path_(planner.pulses(arm_now(board) + np.outer(np.linspace(0, 0.3, 30) ** 2, [1.0, 0, 0, 0, 0, 0])), tested=True))
    until(arm, lambda: standing(arm), 2.0)
    say(given and standing(arm) and abs(arm.angles()[0] - was) < 0.002 and "J6 does not have the torque limit" in board.why, f"J6 does not give it back: no other joint has moved, and the arm stands; {board.why}")


def ring_opens():
    """J6 opens the ring with the tool still on: what stops the arm on every other path must not stop this one."""
    arm = Arm(start=HOME)
    board = Board(arm, tool="hotend")
    arm.power(48.0)
    arm.clock.run(2.2)
    good = board.set_up() and board.switch_on() and board.plan_for("hotend") and board.ask("lock torque", [1])
    here = arm_now(board)
    goes(board, here + [0, 0, 0, 0, 0, 30.0])
    until(arm, lambda: arm.angles()[WRIST] - here[WRIST] > 10.0)
    board.own.mount.ring = False
    turned = there(board)
    say(good and turned and about(arm.angles()[WRIST] - here[WRIST], 30.0), f"J6 opens the lock ring with the tool still on, and goes on to its end; {board.link.tool_words}")
    goes(board, here)
    back = there(board)
    say(back and abs(arm.angles()[WRIST] - here[WRIST]) < 0.05, "with the ring open it can be turned back as well")
    board.ask("lock torque", [0])
    arm.clock.run(0.1)
    goes(board, here + [3.0, 0, 0, 0, 0, 0])
    arm.clock.run(0.6)
    say(board.refused == "other tool" and abs(arm.angles()[0] - here[0]) < 0.01, "but the arm goes nowhere with a tool whose ring is open")


CHECKS = (by_the_angle, it_carries, says_not_where, joint_does_not_obey, leader_goes_wrong, lock_ring, ring_opens)


def found(k):
    said.clear()
    CHECKS[k]()
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    with ProcessPoolExecutor(6) as pool:
        for lines in pool.map(found, range(len(CHECKS))):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
