"""Does each joint push no harder than it should where it stands, whoever goes wrong: the job, the joint or the program that leads the arm?

Run:  python sim/limits_check.py       one line for each check; about a minute

The shoulder may lift with all it has only in front, as its rear stops do not stand it (docs/developments_plans/ADR-005-shoulder_stop). J6 gets what the tool's
lock ring needs only while the arm stands at a holder. And the shoulder gets it only once gravity has said the same as its joint, or a wrong zero would leave it
all it has right at the rear stops (Firmware/control/core/gravity.c, and Firmware/control/watch/down.c for the watch). The figures are in arm/arm.toml, the rule is in Firmware/control/core/limits.c, and the watch goes by what
the joints themselves say (Firmware/control/watch/watch.c). The arm, its joints and the two programs are those of sim/bus_check.py and sim/watch_check.py.
"""

from __future__ import annotations

import struct
import sys
import tempfile
from pathlib import Path

import numpy as np

from bus_arm import Arm, arm_model, buses
from bus_check import HOME, arm_now, ready, standing, until
import control_board
from control_board import NEW, Board, build, kinematics, link
import traced
from eyou_joint import BITES
from own_boards import turned
from power_box import PowerBox
from watch_check import goes_wrong
from workers import side_by_side

import by_hand  # noqa: E402  (control_board knows where they are)
import job as jobs  # noqa: E402
import known_joints  # noqa: E402
import planner  # noqa: E402
import situations  # noqa: E402

SHOULDER, WRIST = 1, 5
SPARE = 0.05                            # s between the last brake and the power's going, at the least: a brake may be a third slower than EYOU says
PULSES = buses.load()["joint"]["pulses"]
PUSH = [j["push"] for j in buses.joints()]
LOW, HIGH, FORTH = PUSH[SHOULDER]["back"], PUSH[SHOULDER]["strong"], PUSH[SHOULDER]["forth"]
FRONT, BEHIND, AT_LATEST = (PUSH[SHOULDER][k] for k in ("front", "behind", "at_latest"))
WEAK, LOCK, SHUT = (PUSH[WRIST][k] for k in ("forth", "lock", "shut"))
IN_FRONT, BACK = HOME + [0, FRONT + 20.0 - HOME[1], 0, 0, 0, 0], HOME + [0, planner.LIMITS[SHOULDER][0] + 1.0 - HOME[1], 0, 0, 0, 0]
LIFT, LEVEL = (buses.load()["gravity"][k] for k in ("lift", "level"))
said = []


def is_weak(rows):
    """Of a shoulder in doubt, rows as seen() has them: it never could lift with more than the low limit, but near level, where gravity alone lets it have a little more. The boards may sit
    askew, and they are heard a moment late."""
    near = LEVEL + buses.gravity_beside(buses.load()) + 3.0
    return all(back < 1.02 * (LIFT if abs(angle) < near else LOW) and forth < 1.02 * FORTH for angle, back, forth in rows)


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


def says(arm, j):
    """Where joint j says that it stands, degrees."""
    return arm.joints[j].pulses() / PULSES * 360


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
        f"it gives J6 the {LOCK:.0f} N·m that open the lock and moves J1: the watch stops the arm before J1 has turned {abs(arm.angles()[0] - HOME[0]) + 0.01:.2f} degrees; {board.why}")
    arm, board = on()
    follows(board, HOME)
    arm.clock.run(0.1)
    leader_wrong(board, (WRIST, LOCK, LOCK))
    took = until(arm, lambda: standing(arm), 15.0)
    longest = buses.load()["push"]["lock_for"]
    say(longest < took < longest + 1.0 and "J6 may push harder" in board.why, f"it does not take them back: the watch stops the arm after {took:.1f} s")


def lock_ring():
    arm, board = on()
    say(not board.ask("lock torque", [1]) and about(max(may(arm, WRIST)), WEAK), "asked for away from a holder, the torque that opens the lock is not given")
    at_a_holder = board.ask("at holder", [1])
    goes(board, HOME + [0, 0, 0, 0, 0, 20.0])
    until(arm, lambda: board.tell().moves, 1.0)
    arm.clock.run(0.1)
    say(at_a_holder and not board.ask("lock torque", [1]) and about(max(may(arm, WRIST)), WEAK), "nor while the arm moves")
    there(board)
    given = board.ask("lock torque", [2])
    until(arm, lambda: about(max(may(arm, WRIST)), SHUT), 0.1)
    say(given and about(min(may(arm, WRIST)), SHUT) and about(max(may(arm, WRIST)), SHUT), f"while it stands J6 gets what shuts the lock: {may(arm, WRIST)[0]:.1f} N·m both ways, and no more")
    given = board.ask("lock torque", [1])
    until(arm, lambda: about(min(may(arm, WRIST)), LOCK), 0.1)
    say(given and about(min(may(arm, WRIST)), LOCK), f"and what opens it: {may(arm, WRIST)[0]:.0f} N·m both ways")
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
    assert board.ask("at holder", [1]) and board.ask("lock torque", [1])
    goes(board, HOME)
    began, was = arm.clock.now, arm.angles()[0]
    until(arm, lambda: abs(arm.angles()[0] - was) > 0.5, 15.0)
    took = arm.clock.now - began
    say(there(board) and buses.load()["push"]["lock_for"] < took < buses.load()["push"]["lock_for"] + 1.5 and max(may(arm, WRIST)) < 1.02 * WEAK, f"never given back, it is gone after {buses.load()['push']['lock_for']} s by itself, and the arm goes on")
    assert board.ask("at holder", [1]) and board.ask("lock torque", [1])
    arm.clock.run(0.05)
    board.stop()
    until(arm, lambda: standing(arm))
    arm.clock.run(0.05)
    say(max(may(arm, WRIST)) < 1.02 * WEAK, "a stop takes it away as well")
    arm, board = on()
    given = board.ask("at holder", [1]) and board.ask("lock torque", [1])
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
    good = board.set_up() and board.switch_on() and board.ask("at holder", [1]) and board.plan_for("hotend") and board.ask("lock torque", [1])
    here = arm_now(board)
    goes(board, here + [0, 0, 0, 0, 0, 30.0])
    until(arm, lambda: arm.angles()[WRIST] - here[WRIST] > 10.0)
    board.own.mount.ring = False
    turned = there(board)
    say(good and turned and about(arm.angles()[WRIST] - here[WRIST], 30.0), f"J6 opens the lock ring with the tool still on, and goes on to its end; {board.link.tool_words}")
    goes(board, here)
    back = there(board)
    say(back and abs(arm.angles()[WRIST] - here[WRIST]) < 0.05, "with the ring open it can be turned back as well")
    assert board.ask("lock torque", [0]) and board.ask("at holder", [0])
    arm.clock.run(0.1)
    goes(board, here + [3.0, 0, 0, 0, 0, 0])
    arm.clock.run(0.6)
    say(board.refused == "other tool" and abs(arm.angles()[0] - here[0]) < 0.01, "but away from a holder the arm goes nowhere with a tool whose ring is open")


# ---- gravity
GRAVITY, DOWN, ELBOW = buses.load()["gravity"], buses.gravity(), buses.gravity(which="also")
LATER = 0.2             # s


def crooked(board, way):
    """The boards sit as badly as arm/buses.toml thinks they can, each against its neighbour: way = 1 or -1."""
    for name, by, askew in zip((DOWN["below"]["name"], DOWN["above"]["name"], ELBOW["above"]["name"]), (way, -way, way), (*GRAVITY["askew"], GRAVITY["askew"][1])):
        one, lies = board.own[name], board.own.lies[name][1]
        one.sits = turned(np.radians([0.0, by * askew, 0.0])) @ lies
        up = turned(np.radians([0.0, by * askew, 0.0])).T @ one.own.arm.data.xmat[one.on].reshape(3, 3).T @ board.own.up
        one.off = lies.T @ np.cross([0.0, -by, 0.0], up) / np.abs(np.cross([0.0, 1.0, 0.0], up)).max() * GRAVITY["off"] / 1000


def stands_at(pose, zero=0.0, way=0, up=None, **more):
    """An arm that has just been set up, whose shoulder's zero is off by so many degrees: it says that it stands so far in front of where it really is."""
    arm = Arm(start=pose, **more)
    arm.motors[SHOULDER].zero = np.radians(-zero)
    board = Board(arm)
    if up is not None:
        board.own.up = np.array(up) / np.linalg.norm(up)
    if way:
        crooked(board, way)
    arm.power(48.0)
    arm.clock.run(2.2)
    if not board.set_up():
        raise AssertionError(board.why)
    until(arm, lambda: board.link.zero != "not known", 1.5)
    arm.clock.run(0.1)
    return arm, board


def slips(arm, by, j=SHOULDER):
    """The upper arm, or another link, turns on its joint's face by so many degrees, and the joint knows nothing of it."""
    arm.motors[j].zero += np.radians(by)
    arm.data.qpos[j] += np.radians(by)
    arm.data.ctrl[j] += np.radians(by)


def gravity_agrees():
    good, poses = [], [(0, -108, 90, 0, 40, 0), (0, -60, -100, 0, 0, 0), (90, -30, 100, 90, -60, 0), (-120, 1, 0, 0, 0, 0), (60, -85, 60, 0, 30, 90), (0, -75, 0, 0, 0, 0)]
    for k, pose in enumerate(poses):
        for way in (1, -1):
            arm, board = stands_at(np.array(pose, float), way=way, up=((0, 0, 1), (0.17, 0, 1), (0, 0.17, 1), (0, 0, -1))[k % 4])
            good.append(not board.link.doubts and about(may(arm, SHOULDER)[0], HIGH if pose[1] > FRONT else LOW))
    say(all(good), f"in {len(poses)} poses, with the boards as crooked as they can be, either way, and the bench level, leaning by 10 degrees or overhead, gravity says the same as J2 and J3: {sum(good)} of {len(good)}")
    for way in (1, -1):
        arm, board = stands_at(IN_FRONT, way=way)
        good, kept = [board.switch_on()], []
        arm.clock.every(0.001, lambda: kept.append(not board.link.doubts))
        for one in board.own.all:                               # 0.4 g, 60 times a second, is 10 mm/s to and fro
            arm.clock.every(0.001, lambda one=one: setattr(one, "hit", np.full(3, 0.4 / np.sqrt(3) * np.sin(2 * np.pi * 60 * arm.clock.now))))
        for to in (BACK, IN_FRONT, IN_FRONT + [70.0, 20.0, 0, 0, 0, 0], IN_FRONT + [-70.0, 20.0, 0, 0, 0, 0], IN_FRONT + [70.0, 20.0, 0, 0, 0, 0]):
            goes(board, to)
            good.append(there(board))
            arm.clock.run(0.35)
        say(all(good) and all(kept), f"nor does a stop from full speed raise a doubt, or the base that turns at full speed while J2 stands, or boards that shake on their screws all the while{'; ' + board.why if board.why else ''}")


def zero_is_wrong():
    beside, noticed = buses.gravity_beside(buses.load()), []
    least, sure = GRAVITY["agrees"] - beside, np.ceil(GRAVITY["agrees"] + beside)
    for zero in (sure, -sure, 90.0, 180.0):
        for way in (1, -1):
            arm, board = stands_at(HOME + [0, -50.0 - HOME[1], 0, 0, 0, 0], zero, way)
            noticed.append(board.link.zero == "in doubt" and is_weak([(arm.angles()[SHOULDER], *may(arm, SHOULDER))]))
    small = [stands_at(HOME, zero)[1].link.zero == "agrees" for zero in (least, -least)]
    say(all(noticed) and all(small), f"a zero of J2 that is off by {sure:.0f} degrees, either way, by 90 or by half a turn is always noticed, however the boards sit; one by {least:.0f} never")
    arm, board = stands_at(HOME, sure + 5.0)
    rows, first = seen(arm, SHOULDER), board.switch_on()
    goes_on = not first and board.state == "ready" and board.switch_on(weak=True)
    goes(board, arm_now(board) + [0, 15.0, 0, 0, 0, 0], 0.3)
    moved = there(board)
    in_front = arm_now(board)[SHOULDER] > FRONT
    say(goes_on and moved and in_front and is_weak(rows), f"with it a person can switch the arm on weak and move J2, to look for the zero pin. It never may lift with more than {max(back for _, back, _ in rows):.0f} N·m, also where it takes itself to be in front")
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, link.Path_(planner.pulses(planner.way(arm_now(board), HOME, 0.3)), tested=True))
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        for _ in range(100):
            runner.tick()
            arm.clock.run(0.005)
        say(not board.link.running and "J2's zero is in doubt" in runner.says, f"no job runs: {runner.says}")
        slips(arm, sure + 5.0)                                  # now it stands where it says
        was = arm.angles()
        for _ in range(200):
            runner.tick()
            arm.clock.run(0.005)
    say(np.abs(arm.angles() - was).max() < 0.01 and board.link.zero == "in doubt", "nor does it set off by itself when the doubt is gone: a person has to set the arm up again")
    board.stop()
    until(arm, lambda: standing(arm))
    arm.clock.run(0.1)
    say(board.set_up() and until(arm, lambda: board.link.zero == "agrees", 1.0) < 0.5 and not board.link.zero_words and board.switch_on(), "its zero put right and the arm set up again, all is well")


def first_command_refuses():
    stretched = np.array([0.0, -15.0, 0, 0, 0, 0])
    load = '<geom name="load" type="sphere" size="0.03" pos="0 0 0.06" mass="2"/>'
    for what in ("a wrong zero", "a board that says nothing"):
        arm = Arm(start=stretched, tool=load)
        arm.motors[SHOULDER].zero = np.radians(20.0 if what == "a wrong zero" else 0.0)
        board = Board(arm)
        board.own[DOWN["above"]["name"]].alive = what == "a wrong zero"
        arm.power(48.0)
        arm.clock.run(2.2)
        good, how = board.set_up(), []
        arm.clock.every(0.001, lambda: how.append(all(m.how == "held" for m in arm.motors)))
        refused = not board.switch_on() and board.link.answer == "in doubt" and board.state == "ready"
        arm.clock.run(1.0)
        say(good and refused and all(how) and np.abs(arm.angles() - stretched).max() < 0.05 and "take its tool off" in board.why,
            f"stretched out with 2 kg and {what}: \"switch on\" leaves every brake shut, and nothing sinks; {board.why}")
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, link.Path_(np.array([planner.pulses(stretched)] * 100), tested=True))
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        for _ in range(200):
            runner.tick()
            arm.clock.run(0.005)
    try:
        board.link.ask("switch on weak")
        asks = True
    except ValueError:
        asks = False
    say(board.state == "ready" and all(how) and not asks and "take its tool off" in runner.says and "weak" not in Path(jobs.__file__).read_text(encoding="utf-8"),
        "a job leaves it at that and says the same: it has no way to switch the arm on weak")


def weak_arm_holds():
    stretched = np.array([0.0, -15.0, 0, 0, 0, 0])
    arm, board = stands_at(stretched, -20.0, tool='<geom name="load" type="sphere" size="0.03" pos="0 0 0.06" mass="0.35"/>')
    good = board.link.zero == "in doubt" and board.switch_on(weak=True)
    arm.clock.run(1.0)
    say(good and board.state == "on" and np.abs(arm.angles() - stretched).max() < 0.2, f"weak as it is then, the arm holds itself stretched out with 0.35 kg on its flange{'; ' + board.why if board.why else ''}")


TOOL = '<geom name="load" type="sphere" size="0.03" pos="0 0 0.1" mass="0.7"/>'         # as heavy as the heaviest of ours, the gripper
SLOW = 5.0                      # degrees a second


def slowly(board, j, to, most=60.0, each=None):
    """One joint to there at SLOW, as it says itself where that is. each = what the computer does ten times a second meanwhile."""
    here = arm_now(board)
    seconds, far = abs(to - here[j]) / SLOW, to - here[j]
    board.follow(lambda t: here + far * np.eye(6)[j] * min(1.0, max(0.0, t / seconds)), seconds=seconds + 0.2)
    until(board.arm, lambda: each() or not board.link.running if each else not board.link.running, min(most, seconds + 3.0))
    return board.state == "on" and abs(arm_now(board)[j] - to) < 0.2


def doubted_it_lifts_a_tool():
    """Its zero is wrong, it lies stretched out and the gripper is on: gravity alone lets the shoulder lift that, and no longer than it has to."""
    for off in (-20.0, 20.0, 90.0):
        level = np.array([0.0, -8.0, 0, 0, 0, 0])
        arm, board = stands_at(level, off, tool=TOOL)
        good = board.link.zero == "in doubt" and board.switch_on(weak=True)
        arm.clock.run(1.0)
        lies, has, rows = np.abs(arm.angles() - level).max(), may(arm, SHOULDER)[0], seen(arm, SHOULDER)
        up = good and slowly(board, SHOULDER, arm_now(board)[SHOULDER] - 90.0 - level[SHOULDER])
        angle, back, forth = np.array(rows).T
        high = back > 1.02 * LOW
        say(good and lies < 0.2 and about(has, LIFT) and up and abs(arm.angles()[SHOULDER] + 90) < 0.3 and angle[high].min() > -LEVEL - 3.0 and back.max() < 1.02 * LIFT and forth.max() < 1.02 * FORTH and not arm.hit,
            f"the shoulder's zero is {off:.0f} degrees off, the arm lies stretched out with 0.7 kg on it: weak, it holds that with {has:.0f} N·m, and goes upright. From {angle[high].min():.0f} degrees on, wherever its joint says it is, it has "
            f"{back[angle < -LEVEL - 3.0].max():.0f} again{'; ' + board.why if board.why and not up else ''}")


def no_more_than_the_rule():
    arm, board = stands_at(HOME, 20.0)
    good = board.switch_on(weak=True)
    ask = lambda j, forth, back: board.ask("limits", [j, *(buses.share(board.about[j], x) for x in (forth, back))])
    taken = ask(SHOULDER, 50.0, 66.0) and ask(0, 90.0, 90.0)
    arm.clock.run(0.1)
    say(good and taken and about(may(arm, SHOULDER)[0], LOW) and about(may(arm, SHOULDER)[1], FORTH) and about(may(arm, 0)[0], PUSH[0]["back"]),
        f"in doubt and upright, asked for 66 N·m the shoulder keeps its {may(arm, SHOULDER)[0]:.0f}, and the base asked for 90 its {may(arm, 0)[0]:.0f}")
    taken = ask(0, 5.0, 7.0)
    arm.clock.run(0.1)
    less = may(arm, 0)
    taken = taken and ask(0, 0.0, 0.0)
    arm.clock.run(0.1)
    again = may(arm, 0)
    taken = taken and ask(0, 5.0, 5.0)
    board.stop()
    until(arm, lambda: standing(arm))
    arm.clock.run(0.1)
    fresh = board.set_up() and may(arm, 0)
    say(taken and about(less[0], 7.0) and about(less[1], 5.0) and about(again[0], PUSH[0]["back"]) and fresh and about(fresh[0], PUSH[0]["back"]),
        f"asked for less it has {less[1]:.0f} one way and {less[0]:.0f} the other, and its {again[0]:.0f} again when nobody asks for less any more, or once it is set up again")
    say(not board.ask("limits", [6, 1000, 1000]) and not board.ask("limits", [0, -5, 1000]) and board.state == "ready", "a joint that is not there, or less than nothing, is refused")


def weight_and_a_little():
    """Up from lying stretched out with the gripper on, its zeros in doubt, with the weight it holds and [push] spare: free, and with something in its way. The post is 700 mm out from the shoulder."""
    level, block = np.array([0.0, -8.0, 0, 0, 0, 0]), '<body name="post" pos="0.70 0 0.62"><geom name="post" type="box" size="0.03 0.2 0.05"/></body>'
    scene = planner.Scene(tool=TOOL)
    for world in ("", block):
        arm, board = stands_at(level, -20.0, tool=TOOL, **({"world": world} if world else {}))
        good, at, pushed = board.switch_on(weak=True), [-1.0], []

        def each():
            if arm.clock.now - at[0] > 0.1 and board.link.answer is not None:
                at[0] = arm.clock.now
                holds = planner.weighs(arm.angles(), scene)         # what the boards on the two links feel, in the arm itself
                board.link.limits({name: holds[k] for k, name in ((0, "J1"), (1, "J2"), (2, "J3"))})
            pushed.append(pushes(arm))
        up = good and slowly(board, SHOULDER, arm_now(board)[SHOULDER] - 82.0, each=each)
        words = f"after {max(pushed):.0f} N against it" if world else "nothing in its way"
        if not world:
            say(up and board.worst[SHOULDER] < 1.0 and abs(arm.angles()[SHOULDER] + 90) < 0.3 and not arm.hit, f"with no more than the weight and {buses.load()['push']['spare']:.0f} N·m the shoulder goes upright from level at {SLOW:.0f} degrees a second, {words}, never more than {board.worst[SHOULDER]:.2f} degrees behind{'; ' + board.why if board.why and not up else ''}")
        else:
            say(good and not up and 1.0 < max(pushed) < 65.0, f"a post in its way 700 mm out: it presses with {max(pushed):.0f} N at most, and does not get past; {board.state}: {board.why}")


def pushes(arm):
    """How hard the arm presses on what stands on the bench at this moment, N."""
    import mujoco
    m, d, force, whole = arm.model, arm.data, np.zeros(6), 0.0
    for k, c in enumerate(d.contact[: d.ncon]):
        if "post" in (m.geom(c.geom1).name, m.geom(c.geom2).name):
            mujoco.mj_contactForce(m, d, k, force)
            whole += force[0]
    return whole


def tells_no_limit_while_they_change():
    """Limits that change all the time do not hide a joint that does not take them."""
    arm, board = on()
    arm.joints[0].ignore(0x2409)
    for k in range(40):
        board.link.limits({"J1": -0.1 * (k % 2)})
        arm.clock.run(0.02)
        if standing(arm):
            break
    say(standing(arm) and board.why.startswith("J1 does not have the torque limit"), f"told another limit every 20 ms, J1 does not take them: the arm stands after {20 * (k + 1)} ms; {board.why}")


def asking(arm, hand):
    def asks(what, **how):
        """"" when it was done, else why not."""
        no = hand.do(what, **how)
        until(arm, lambda: no or not hand.busy, 30.0)
        arm.clock.run(0.02)
        return no or hand.failed
    return asks


def person_at(zero, pose=HOME, j=SHOULDER, past=0.0, lowest=None):
    """An arm that has just got its power, whose joint j says that it stands `zero` degrees in front of where it does; and what a person asks of it, through Software/by_hand.py.
    past = degrees from that joint's limits to its stops, which the simulated arm has right at the limits otherwise. lowest = degrees, the least that any joint says when it wakes."""
    arm = Arm(start=pose)
    arm.motors[j].zero = np.radians(-zero)
    arm.model.jnt_range[j] += np.radians([-past, past])
    board = Board(arm)
    for joint in arm.joints:
        joint.lowest = joint.lowest if lowest is None else round(lowest / 360 * PULSES)
    arm.power(48.0)
    arm.clock.run(2.2)
    hand = by_hand.ByHand(board.link)
    arm.clock.every(0.005, hand.tick)
    return arm, board, hand, asking(arm, hand)


def to_the_pin(arm, asks, j=SHOULDER):
    """The person sees how far the joint still has to go. How many moves it took, and why it did not get there."""
    went, moves = "", 0
    while not went and moves < 60 and abs(arm.angles()[j]) > 0.05:
        moves, went = moves + 1, asks("move", joint=by_hand.NAMES[j], by=float(np.clip(-arm.angles()[j], -by_hand.BLIND, by_hand.BLIND)))
    return moves, went


def power_goes_and_comes(arm, board=None):
    """The arm's, and with a board that one's too."""
    arm.power(0.0)
    if board:
        board.restart()
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(2.2)


def pin_in(asks, joint):
    """A person says that the pin is in, and looks again when they are asked to. Why it was not done all the same."""
    no = asks("take zero", joint=joint, pin_is_in=True)
    return asks("take zero", joint=joint, pin_is_in=True, looked_again=True) if "look again" in no else no


def takes_its_zero(arm, board, hand, asks, name):
    """The arm is on and weak, its shoulder at the pin. From there to full strength, with what a person can ask for and nothing else."""
    early = asks("take zero", joint="J2", pin_is_in=True)
    asks("stop")
    alone, far = asks("take zero", joint="J2"), hand.state()["joints"]["J2"]["far"]
    once = asks("take zero", joint="J2", pin_is_in=True)
    went = asks("take zero", joint="J2", pin_is_in=True, looked_again=True) if far and "look again" in once else "nobody was asked to look again"
    says = hand.state()
    good = "Stop it first" in early and "a person at the arm" in alone and not went and says["arm"] == "ready" and not says["zero"] and abs(says["joints"]["J2"]["degrees"]) < 0.1
    good = good and not asks("switch on") and until(arm, lambda: about(may(arm, SHOULDER)[0], HIGH), 1.0) < 0.5
    why = went or board.why
    say(good, f"a shoulder {name}: its pin in and the arm on its brakes, a person is asked twice, as that is far from its last zero. Then it takes where it stands for its zero, and is switched on as usual with all its torque{'; ' + why if why else ''}")


def person_finds_the_pin():
    """The pin goes in where the shoulder really stands at 0. The person sees how far that is; the program does not."""
    elbow_up = np.array([0.0, -60.0, 90.0, 0.0, 40.0, 0.0])
    arm, board, hand, asks = person_at(-25.0, elbow_up)
    early = asks("move", joint="J2", by=5)
    say("not switched on" in early and not asks("set up") and "in doubt" in hand.state()["zero"], f"by hand, an arm whose shoulder is 25 degrees out: set up, it says {hand.state()['zero']}")
    mount = board.own.mount
    plain, alone = asks("switch on"), asks("switch on weak")
    mount.put_on("hotend", ring=False)
    arm.clock.run(0.2)
    with_tool = asks("switch on weak", tool_is_off=True)
    mount.put_on(None)
    arm.clock.run(0.2)
    say("in doubt" in plain and "a person at the arm" in alone and "take the tool off" in with_tool and standing(arm),
        f"it is not switched on as usual, nor weak before a person has said that no tool is on, nor when the arm sees one all the same: {with_tool}")
    good, rows, face, steps, tool_face = not asks("switch on weak", tool_is_off=True), seen(arm, SHOULDER), [], 0, kinematics.load()
    arm.clock.every(0.01, lambda: face.append(tool_face.fk(np.radians(arm.angles()))[:3, 3]))
    far = asks("move", joint="J2", by=20)
    while good and steps < 60 and abs(arm.angles()[SHOULDER]) > 0.1:
        steps += 1
        good = not asks("move", joint="J2", by=float(np.clip(-arm.angles()[SHOULDER], -by_hand.BLIND, by_hand.BLIND)))
    fastest = np.linalg.norm(np.diff(face, axis=0), axis=1).max() / 0.01
    say(good and "at a time" in far and abs(arm.angles()[SHOULDER]) < 0.1 and board.state == "on" and fastest < 100 and is_weak(rows),
        f"weak, it goes to its zero pin in {steps} moves of {by_hand.BLIND:.0f} degrees at most, not further at a time, at up to {fastest:.0f} mm/s, and stands {abs(arm.angles()[SHOULDER]):.2f} degrees from it{'; ' + hand.failed if hand.failed else ''}")


def person_finds_the_pin_past_a_limit():
    """The shoulder's own count puts it, or its pin, past a limit: that is no reason not to go there, as the limit counts from the wrong zero too."""
    for name, zero, pose in (("whose pin lies 22 degrees past its limit", 25.0, [0.0, -60.0, 90.0, 0.0, 40.0, 0.0]), ("that takes itself to be 5 degrees past its limit", -35.0, [0.0, -80.0, 90.0, 0.0, 40.0, 0.0])):
        arm, board, hand, asks = person_at(zero, np.array(pose))
        no = asks("set up") or asks("switch on weak", tool_is_off=True)
        rows, says = seen(arm, SHOULDER), hand.state()["joints"]["J2"]
        moves, went = (0, no) if no else to_the_pin(arm, asks)
        say(not went and abs(arm.angles()[SHOULDER]) < 0.1 and board.state == "on" and [says["from"], says["to"]] == [None, None] and is_weak(rows),
            f"a shoulder {name}, says {says['degrees']:.0f} and stands at {pose[1]:.0f}: weak, it goes to its zero pin all the same, in {moves} moves{'; ' + went if went else ''}")
        if zero > 0:
            takes_its_zero(arm, board, hand, asks, name)
    on, pushed = 0, []                                          # the second one, which now believes that it has 35 degrees left where there are 3
    arm.clock.every(0.001, lambda: pushed.append(abs(arm.motors[SHOULDER].torque)))
    while on < 8 and not went:
        on, went = on + 1, asks("move", joint="J2", by=by_hand.BLIND)
    arm.clock.run(0.5)
    say(went and arm.angles()[SHOULDER] < planner.LIMITS[SHOULDER][1] + 2.0 and max(pushed) < 1.1 * LOW and standing(arm),
        f"sent on past its pin, it comes up against its stop with {max(pushed):.0f} N·m, no more than that stands, and stops by itself at {arm.angles()[SHOULDER]:.1f} degrees: {went}")
    asks("set up")
    asks("switch on weak", tool_is_off=True)
    to_the_pin(arm, asks)
    takes_its_zero(arm, board, hand, asks, "that took itself to be past its limit, and was driven into its stop")


def zero_is_kept_weak():
    """A joint saves all its settings together with its zero, and wakes with them, also when nobody of ours is there. In front the shoulder has all its torque: that must not be what it saves."""
    arm, board, hand, asks = person_at(-4.0, np.array([0.0, 0.0, 90.0, 0.0, 40.0, 0.0]))
    no = asks("set up")
    arm.clock.run(0.3)
    before = may(arm, SHOULDER)[0]
    no = no or pin_in(asks, "J2")
    arm.clock.run(0.3)
    after = may(arm, SHOULDER)[0]
    power_goes_and_comes(arm)
    wakes, stands = may(arm, SHOULDER), says(arm, SHOULDER)
    say(not no and about(before, HIGH) and about(wakes[0], LOW) and about(wakes[1], FORTH) and abs(stands) < 0.1,
        f"a shoulder 4 degrees out, at its pin with its {before:.0f} N·m, takes its zero. When its power has gone and come it says {abs(stands):.1f} degrees and has {wakes[0]:.0f} N·m, before anybody has set it up{'; ' + no if no else ''}")
    no = asks("set up") or asks("switch on")
    say(not no and about(after, HIGH) and until(arm, lambda: about(may(arm, SHOULDER)[0], HIGH), 1.0) < 0.5, f"set up, it has its {HIGH:.0f} again")


BENDS, BENT = WRIST - 1, planner.LIMITS[WRIST - 1][1]           # J5, which has no rubber at its stop


def joint_was_past_its_travel():
    """J5 has run into its brackets and turned 3 degrees in its seat. Nothing but its pin can tell."""
    arm, board, hand, asks = person_at(3.0, np.array([0.0, -60.0, 90.0, 0.0, BENT, 0.0]), BENDS, past=6.0)
    no, plain = asks("set up"), asks("switch on")
    say(not no and "zero of J5 is in doubt" in hand.state()["zero"] and "past its travel" in plain and "zero pin" in plain,
        f"a joint that is found {says(arm, BENDS) - BENT:.0f} degrees past its limit is in doubt, and the arm is not switched on as usual: {plain}")
    no = asks("switch on weak", tool_is_off=True)
    out, far = asks("move", joint="J5", by=1), asks("move", joint="J5", by=-20)
    no = no or asks("move", joint="J5", by=-by_hand.BLIND)
    say(not no and "goes from" in out and "at a time" in far and "J5 stands where it says" in far, f"weak, it may come back, a few degrees at a time, and not go further out{'; ' + no if no else ''}")
    asks("stop")
    power_goes_and_comes(arm, board)
    board.restart_computer()
    arm.clock.run(1.0)
    hand = by_hand.ByHand(board.link)                           # the computer's program remembers nothing of it either
    arm.clock.every(0.005, hand.tick)
    asks = asking(arm, hand)
    no, plain = asks("set up"), asks("switch on")
    say(not no and says(arm, BENDS) < BENT and "past its travel" in plain and list(board.link.doubts) == ["J5"], "every power gone and come, it stands within its travel, and is in doubt all the same")
    no = asks("switch on weak", tool_is_off=True)
    moves, went = (0, no) if no else to_the_pin(arm, asks, BENDS)
    asks("stop")
    went = went or pin_in(asks, "J5") or asks("switch on") or asks("move", joint="J5", to=10)
    say(not went and not board.link.doubts and abs(arm.angles()[BENDS] - 10) < 0.1, f"at its pin, {moves} moves on, it takes its zero. The arm is switched on as usual, and 10 degrees are 10 degrees{'; ' + went if went else ''}")
    asks("stop")
    board.restart()
    arm.box.again()
    say(not asks("set up") and not hand.state()["zero"], "and when the board's power goes and comes the doubt does not")


WAKES = {"from half a turn below its zero on": -180, "from its zero on": 0, "up to its zero": -359.99, "from its own encoder's nought on, 60 degrees below its zero": -60}


def wakes_in_another_turn():
    """A joint's output knows its place within one turn. In which range it counts when it wakes no paper says: at -20 degrees it may say 340."""
    turned = [(0, -40), (3, -50), (4, -10), (5, 20)]
    for how, lowest in WAKES.items():
        arm, board, hand, asks = person_at(0.0, np.array([-20.0, -70.0, 100.0, -30.0, 50.0, -40.0]), lowest=lowest)
        off = {round((says(arm, j) - at) / 360) for j, at in enumerate(arm.angles())}
        went = asks("switch on")
        for j, to in turned:                                    # through zero with some, and the watch looks on
            went = went or asks("move", joint=f"J{j + 1}", to=to)
        asks("stop")
        power_goes_and_comes(arm)                               # the control board keeps its own
        went = went or asks("set up") or asks("switch on") or asks("move", joint="J6", to=-30)
        there = np.abs(arm.angles() - [-40, -70, 100, -50, -10, -30]).max()
        say(not went and there < 0.1 and not board.link.doubts, f"joints that count {how} when they wake, {'all in the turn we count in' if off == {0} else 'some of them a turn beside ours'}: "
            f"the arm is switched on, goes where it is sent, and the same after its power has gone and come{'; ' + went if went else ''}")
    for how, lowest in list(WAKES.items())[:2]:
        for at in (175.0, -175.0):
            arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, at, 40.0, 0.0]), 3, past=8.0, lowest=lowest)
            no, plain = asks("set up"), asks("switch on")
            say(not no and "zero of J4 is in doubt" in plain and "past its travel" in plain, f"J4 at {at:.0f} degrees, past its travel, and it counts {how}: that stays a fault")
    arm, board, hand, asks = person_at(5.0, np.array([0.0, -60.0, 90.0, 0.0, 40.0, 0.0]), 3, lowest=0)
    went = asks("set up") or pin_in(asks, "J4") or asks("switch on") or asks("move", joint="J4", to=-20)
    asks("stop")
    power_goes_and_comes(arm)
    went = went or asks("set up") or asks("switch on") or asks("move", joint="J4", to=-30)
    say(not went and abs(arm.angles()[3] + 30) < 0.1, f"a joint that counts from its zero on takes a new zero, and is right on both sides of it, also after its power has gone and come{'; ' + went if went else ''}")


def meanwhile(arm, j, turns=0.0, zero=0.0, spare=False):
    """It is on its brakes. While its power is off joint j is turned by hand; or gets another zero from the maker's program, so that it says so much more; or another joint takes its place. Degrees."""
    arm.clock.run(0.3)
    arm.power(0.0)
    arm.clock.run(0.5)
    motor, joint = arm.motors[j], arm.joints[j]
    if spare:
        joint.is_now(1000 + j)
    joint.saved_zero -= round(zero / 360 * PULSES)
    arm.data.qpos[j] += np.radians(turns)
    motor.hold()
    arm.power(48.0)
    arm.clock.run(2.2)


BY_WORD = {"nobody_set_them": True, "stripes_are_right": True}
STANDS = np.array([0.0, -60.0, 90.0, 0.0, 40.0, 0.0])


def turned_without_power():
    """Its own number says that it is the same joint."""
    asked, came = [], []
    for j in range(6):
        for by in (14.0, -3.0, 0.5):
            arm, board, hand, asks = person_at(0.0, STANDS, j)
            no = asks("set up") or asks("switch on") or asks("stop")
            meanwhile(arm, j, turns=by)
            no, plain, name = no or asks("set up"), asks("switch on"), by_hand.NAMES[j]
            if by == 0.5:
                came.append(not no and not plain)
                continue
            its = hand.state()["joints"][name]
            asked.append(not no and board.link.doubts == {name: "turned"} and "same joint" in plain and its["may_be_ours"] and abs(its["turned"] - by) < 0.2 and "nobody has set" in asks("zeros are ours")
                         and (name not in ("J4", "J6") or "stripe" in asks("zeros are ours", nobody_set_them=True)))
            power_goes_and_comes(arm, board)
            no, still = asks("set up"), hand.state()["joints"][name]["turned"]
            board.link._ask("ours", [j, 12345, board.link.zeros[j]["raw"]])       # a word that was meant for another joint
            until(arm, lambda: board.link.answer, 1.0)
            asked.append(abs((still or 0.0) - by) < 0.2 and board.link.answer == "not now")
            no = no or asks("zeros are ours", **BY_WORD) or asks("switch on") or asks("move", joint=name, by=-5)
            came.append(not no and abs(says(arm, j) - STANDS[j] - by + 5) < 0.1 and np.abs(says(arm, j) - arm.angles()[j]) < 0.1)
    say(all(asked), "a joint that was turned by 14 or by 3 degrees without power, each of them, is in doubt, and known to be the same one. A person is asked whether anybody has set its zero meanwhile, and at J4 and J6 to look at the stripe")
    say(all(came), "their word is enough, also after the board's own power has gone and come: the arm is switched on without the pin, and goes where it is sent. Half a degree is no question")


def stripe_is_too_far_round():
    """A forearm far from its 0: a good one and one that is a turn off can both have the stripe on the same half there."""
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 80.0, 45.0, 0.0]), 3)
    no = asks("set up") or asks("switch on") or asks("stop")
    meanwhile(arm, 3, turns=14.0)
    no, far = no or asks("set up"), asks("zeros are ours", **BY_WORD)
    its = hand.state()["joints"]["J4"]
    no = no or asks("switch on weak", tool_is_off=True)
    while not no and says(arm, 3) > 40:
        no = asks("move", joint="J4", by=-5)
    no = no or asks("stop") or asks("set up") or asks("zeros are ours", **BY_WORD) or asks("switch on")
    say("Turn it nearer" in far and not its["may_be_ours"] and abs(its["turned"] - 14) < 0.2 and not no and board.state == "on" and not board.link.doubts,
        f"turned by 14 degrees to 94, the forearm's stripe tells nothing: {far}. At 40 degrees a person's look and word are enough{'; ' + no if no else ''}")


def another_joint():
    came, words = [], set()
    for j in range(6):
        arm, board, hand, asks = person_at(0.0, STANDS, j)
        no, name = asks("set up") or asks("switch on") or asks("stop"), by_hand.NAMES[j]
        meanwhile(arm, j, spare=True)
        no, plain = no or asks("set up"), asks("switch on")
        words.add(plain.replace(name, "J1"))
        came.append(not no and board.link.doubts == {name: "another joint"} and asks("zeros are ours", **BY_WORD) == by_hand.NOT_BY_WORD)
    say(all(came) and len(words) == 1, f"another joint in the place of one, each of them, is noticed even when it stands where the old one stood, and nobody's word helps: {plain}")
    arm, board, hand, asks = person_at(0.0, STANDS, 4)
    no = asks("set up") or asks("switch on") or asks("stop")
    meanwhile(arm, 4, zero=20.0, spare=True)
    plain = asks("set up") or asks("switch on")
    power_goes_and_comes(arm, board)
    again = asks("set up") or asks("switch on") or ""
    went = asks("switch on weak", tool_is_off=True) or to_the_pin(arm, asks, 4)[1]
    asks("stop")
    went = went or pin_in(asks, "J5") or asks("switch on") or asks("move", joint="J5", to=10)
    say(not no and "J5 is in doubt" in plain and "J5 is in doubt" in again and not went and abs(arm.angles()[4] - 10) < 0.1,
        f"the doubt stays when the board's own power has gone and come, until the pin has been in{'; ' + went if went else ''}")


def tells_no_number():
    """A joint whose own number was never written: then only where it stands speaks for it."""
    arm, board, hand, asks = person_at(0.0, STANDS, 2)
    arm.joints[2].uid = [0xFFFFFFFF] * 4
    no = asks("set up") or asks("switch on") or asks("stop")
    meanwhile(arm, 2, turns=3.0)
    plain = asks("set up") or asks("switch on")
    say(not no and board.link.doubts == {"J3": "elsewhere"} and asks("zeros are ours", **BY_WORD) == by_hand.NOT_BY_WORD, f"a joint that does not tell its number needs its pin as soon as it was turned: {plain}")


def raw_count_is_trusted():
    """As it will be once a real joint has shown that its raw count less its angle is its zero: arm/buses.toml, [own_data] shown."""
    headers, own = build.describe.headers, known_joints.OWN
    build.describe.headers = lambda: {name: text.replace("#define RAW_SHOWN 0", "#define RAW_SHOWN 1") for name, text in headers().items()}
    was, own["shown"] = own["shown"], True
    control_board.firmware.cache_clear()
    try:
        came, new = [], []
        for j in range(6):
            for by, zero in ((14.0, 0.0), (0.0, 3.0), (-3.0, 3.0)):
                arm, board, hand, asks = person_at(0.0, STANDS, j)
                no, name = asks("set up") or asks("switch on") or asks("stop"), by_hand.NAMES[j]
                meanwhile(arm, j, turns=by, zero=zero)
                no, plain = no or asks("set up"), asks("switch on")
                if zero:
                    new.append(not no and board.link.doubts == {name: "set anew"} and bool(plain))
                else:
                    came.append(not no and (board.link.doubts == {name: "turned"} if name in ("J4", "J6") else not plain))
        say(all(came), "once the raw count is trusted, a joint that was only turned raises no question any more. Only at J4 and J6 a person still looks at the stripe")
        say(all(new), "and a zero that somebody has set anew is noticed, even when the joint was turned back by as much and says what it said before")
    finally:
        build.describe.headers, own["shown"] = headers, was
        control_board.firmware.cache_clear()


def at_speed(j, way):
    """The arm, its board, and joint j as fast as it may turn, with 2 kg in hand. None when it does not get there."""
    start = np.array([0.0, -60.0, 60.0, 0.0, -40.0 * way if j == 4 else 0.0, 0.0])
    arm = Arm(start=start, tool='<geom name="load" type="sphere" size="0.03" pos="0 0 0.06" mass="2"/>')
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    most, up = 0.93 * planner.SPEEDS[j], 0.5
    board.follow(lambda t: start + np.eye(6)[j] * way * most * (t * t / (2 * up) if t < up else t - up / 2))
    return None if until(arm, lambda: abs(np.degrees(arm.motors[j].speed)) > 0.95 * most, 1.5) >= 1.5 else (arm, board)


def cut_at_speed(case):
    """The power goes at that speed. How far the joint goes on, and which joints are in doubt afterwards."""
    j, way = case
    there = at_speed(j, way)
    if not there:
        return 0.0, [f"J{j + 1} never came up to its speed"]
    arm, board = there
    was = says(arm, j)
    power_goes_and_comes(arm)
    set_up = board.set_up()
    until(arm, lambda: board.link.zero != "not known", 1.5)
    return abs(says(arm, j) - was), [] if set_up and not board.link.doubts else list(board.link.doubts) or [board.why]


def stopped_at_speed(case):
    """Somebody lets the grip go at that speed. hangs: the control board's first processor hangs in the same moment. Seconds until the last brake holds, whether a joint fell, and why it stopped."""
    j, way, hangs = case
    there = at_speed(j, way)
    if not there:
        return 9.0, True, f"J{j + 1} never came up to its speed"
    arm, board = there
    began, told = arm.clock.now, {}

    def look():
        for joint in arm.joints:
            if joint.ending and joint.ending["brake"] is not None:
                told.setdefault(joint.name, joint.ending["brake"] - began + BITES)
    arm.clock.every(0.001, look)
    board.alive = not hangs
    arm.box.lets_go()
    arm.clock.run(1.0)
    return max(told.values()) if len(told) == 6 else 9.0, any(m.fell for m in arm.motors) or not standing(arm), board.why


def grip_let_go_in_motion():
    for hangs in (False, True):
        came = [stopped_at_speed((j, 1 - 2 * (j % 2), hangs)) for j in range(6)]
        last, cut = max(t for t, _, _ in came), PowerBox.EARLIEST
        spare = cut - last
        say(not any(fell for _, fell, _ in came) and spare > (0.0 if hangs else SPARE) and (hangs or all("grip" in why for _, _, why in came)),
            f"the grip is let go while a joint turns at its top speed with 2 kg in hand, each joint{', and the control board hangs in the same moment' if hangs else ''}: no joint falls. The last brake holds "
            f"{last:.2f} s after the grip, and the power goes {cut:.2f} s after it at the earliest: {spare * 1000:.0f} ms to spare")


def cut_in_motion():
    came = {case: cut_at_speed(case) for case in ((j, way) for j in range(6) for way in (-1, 1))}
    far = [max(came[j, way][0] for way in (-1, 1)) for j in range(6)]
    wrong = sorted({n for _, names in came.values() for n in names})
    say(not wrong and min(far) > 5, f"the power goes while a joint turns at its top speed with 2 kg in hand, each joint and both ways. They go on by {', '.join(f'{f:.0f}' for f in far)} degrees until their brakes hold, and none is in doubt for that"
        f"{': ' + ', '.join(wrong) if wrong else ''}")
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 0.0, 40.0, 0.0]))
    no = asks("set up") or asks("switch on")
    hand.do("move", joint="J1", by=30)
    arm.clock.run(1.5)
    moves = board.tell().moves
    arm.power(0.0)
    board.restart()                                             # the board's own power goes in the same moment
    arm.clock.run(0.5)
    arm.power(48.0)
    board.restart_computer()
    arm.clock.run(2.5)
    hand = by_hand.ByHand(board.link)
    arm.clock.every(0.005, hand.tick)
    asks = asking(arm, hand)
    no = no or asks("set up") or asks("switch on")
    say(moves and not no, f"every power goes in the middle of a move, the control board's as well: no old place accuses a good joint{'; ' + no if no else ''}")
    board.wrote, lives = 0, 5
    for _ in range(lives):
        no = no or asks("move", joint="J1", by=2) or asks("stop") or asks("switch on")
    say(not no and board.wrote <= 3 * lives, f"the board's memory is written to {board.wrote} times in {lives} times off and on: it wears")


def past_half_a_turn():
    """J4 has no stop. Turned on to 190 degrees without power it wakes and says -170, which is in its travel: led back from there, its cable would be wound a whole turn too far."""
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 168.0, 40.0, 0.0]), 3, past=40.0)
    no = asks("set up") or asks("switch on") or asks("stop")
    meanwhile(arm, 3, turns=22.0)
    raw = arm.joints[3].pulses() / PULSES * 360
    no, plain = no or asks("set up"), asks("switch on")
    stands = hand.state()["joints"]["J4"]["degrees"]
    say(not no and raw < -169 and abs(stands - 190) < 0.5 and "J4 is in doubt" in plain, f"J4 turned to 190 degrees without power wakes and says {raw:.0f}. The control board says {stands:.0f}, and it is in doubt: {plain}")
    no, further = asks("switch on weak", tool_is_off=True), asks("move", joint="J4", by=5)
    for _ in range(6):
        no = no or asks("move", joint="J4", by=-5)
    say(not no and further and abs(arm.angles()[3] - 160) < 0.2, f"it may not go on, and comes back the way it went, to {arm.angles()[3]:.0f} degrees. The watch lets it{'; ' + no if no else ''}")


def person_asks_for_a_pin():
    """New wires through J4: nothing on the arm can know of that."""
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 12.0, 45.0, 0.0]), 3)
    no, on = asks("ask for pin", joint="J4"), None
    plain = asks("switch on")
    power_goes_and_comes(arm, board)
    no = no or asks("set up")
    still = list(board.link.doubts)
    no = no or asks("switch on weak", tool_is_off=True)
    on = asks("ask for pin", joint="J4")
    no = no or to_the_pin(arm, asks, 3)[1] or asks("stop") or pin_in(asks, "J4") or asks("switch on")
    say(not no and "J4 is in doubt" in plain and still == ["J4"] and "Stop it first" in on and not board.link.doubts,
        f"a person asks for J4's pin. No job runs from then on, also when the board's power has gone and come, until it has been in{'; ' + no if no else ''}")


def pushed_past_its_travel():
    """Something stronger than the joint's drive pushes it on past its limit."""
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 0.0, BENT - 1.0, 0.0]), BENDS, past=6.0)
    no, body = asks("set up") or asks("switch on"), arm.model.jnt_bodyid[BENDS]
    twist = 60 * arm.data.xaxis[BENDS]
    arm.data.xfrc_applied[body, 3:], arm.data.xfrc_applied[arm.model.body_parentid[body], 3:] = twist, -twist
    until(arm, lambda: board.state == "stopped", 2.0)
    arm.data.xfrc_applied[:] = 0.0
    arm.clock.run(0.3)
    why, far = board.why, says(arm, BENDS) - BENT
    say(not no and standing(arm) and why and far > 0.5 and not asks("set up") and "J5" in board.link.doubts, f"pushed {far:.1f} degrees past its limit while the arm is on, it stops the arm and is in doubt from then on: {why}")


def zero_is_cut_short():
    """The arm's power goes after the joint has taken its zero and before it has saved it: it wakes with the old one."""
    arm, board, hand, asks = person_at(0.0, np.array([0.0, -60.0, 90.0, 0.0, 30.0, 0.0]))
    its, no = arm.joints[BENDS], asks("set up")
    hand.do("take zero", joint="J5", pin_is_in=True, looked_again=True)
    until(arm, lambda: "for its zero" in its.log[-1][1], 5.0)
    arm.clock.run(0.01)
    power_goes_and_comes(arm)
    until(arm, lambda: not hand.busy, 20.0)
    failed, no = hand.failed, no or asks("set up")
    plain = asks("switch on")
    say(not no and failed and abs(says(arm, BENDS) - 30) < 0.1 and "zero of J5 is in doubt" in plain, f"the power goes while a joint takes its zero: it has the old one again, and is in doubt. {failed}")


def new_board():
    arm, board, hand, asks = person_at(0.0, np.array([0.0, 0.0, 90.0, 0.0, 40.0, 0.0]))
    board.memory = NEW
    power_goes_and_comes(arm, board)
    no, plain = asks("set up"), asks("switch on")
    good = not no and list(board.link.doubts) == by_hand.NAMES and "J1, J2, J3, J4, J5 and J6" in plain
    no = pin_in(asks, "J2")
    say(good and not no and list(board.link.doubts) == [n for n in by_hand.NAMES if n != "J2"], f"a new control board has been shown no joint's zero, and asks for each one's pin: {plain}{'; ' + no if no else ''}")


def board_is_new():
    """The computer has seen the joints with the board before it."""
    arm, board, hand, asks = person_at(0.0, STANDS)
    no = asks("set up") or asks("switch on") or asks("stop")
    board.memory = NEW
    arm.joints[0].is_now(2000)
    power_goes_and_comes(arm, board)
    no, plain = no or asks("set up"), asks("switch on")
    may = [*board.link.may_be_ours]
    early = asks("zeros are ours", nobody_set_them=True)
    no = no or asks("zeros are ours", **BY_WORD)
    left = dict(board.link.doubts)
    no = no or pin_in(asks, "J1") or asks("switch on")
    say(not no and plain and may == [n for n in by_hand.NAMES if n != "J1"] and "J4 and J6" in early and left == {"J1": "new board"} and board.state == "on",
        f"a new control board, and one joint is another one as well: for the five that this computer knows a person's word is enough, once they have looked at the stripes of J4 and J6. The sixth needs its pin{'; ' + no if no else ''}")


def all_six_pins():
    """The first setting on the finished arm, as docs/zeroing.md has it and as its page leads through: a new control board, and joints that took their zeros from their pins as the arm was built."""
    start, order = np.array([20.0, -60.0, 90.0, -15.0, 45.0, 30.0]), ("J2", "J1", "J3", "J4", "J5", "J6")
    arm, board, hand, asks = person_at(0.0, start)
    board.memory = NEW
    power_goes_and_comes(arm, board)
    no, tries, moves, lets = asks("set up"), 0, 0, True
    for name in order:
        no, j = no or asks("switch on weak", tool_is_off=True), by_hand.NAMES.index(name)
        while not no and abs(says(arm, j)) > 0.005:             # the page's button, "5 degrees towards its 0"
            at, moves = hand.state()["joints"][name]["degrees"], moves + 1
            no = asks("move", joint=name, to=at - np.sign(at) * by_hand.BLIND if abs(at) > by_hand.BLIND else 0)
        no, tries = no or asks("stop"), tries + 1
        lets = lets and situations.to_the_pin(arm, name) == 0
        no = no or asks("take zero", joint=name, pin_is_in=True)            # each stands at its old zero, but for a slip: nobody is asked twice
    no = no or asks("switch on")
    say(not no and lets and not board.link.doubts and board.state == "on" and np.abs(arm.angles()[[1, 2, 3, 5]]).max() < 0.05,
        f"all six zero pins, one after the other: brought to its own 0, each goes into its slot at the first try. {moves} moves, {tries} pins, and the arm is on as usual{'; ' + no if no else ''}")


def person_moves_a_good_arm():
    arm, board, hand, asks = person_at(0.0)
    arm.lines["CAN A"].cut("controller")
    no = asks("set up")
    arm.lines["CAN A"].mend()
    say("CAN A" in no and not hand.busy, f"what keeps it from being set up is said: {no}")
    good = not asks("set up")
    weak = asks("switch on weak", tool_is_off=True)
    good = good and not asks("switch on")
    was = arm.angles()
    say(good and "no need" in weak and not asks("move", joint="J1", by=30) and abs(arm.angles()[0] - was[0] - 30) < 0.1, "a good arm is switched on as usual and not weak, and turns a joint 30 degrees at once")
    tried, silent = planner.tried, []

    def takes_its_time(*what, **how):
        """Trying a path takes this computer up to two seconds, in which it hears nobody. The arm's time goes on meanwhile."""
        board.computer, verdict = False, tried(*what, **how)
        arm.clock.run(1.8)
        board.computer = True
        board.link.tick(arm.clock.now)                          # the first thing it does then, before it has heard anybody
        silent.append(board.link.gone)
        return verdict
    planner.tried = takes_its_time
    slow, planner.tried = asks("move", joint="J1", by=-5), tried
    say(not slow and silent == [False] and abs(arm.angles()[0] - was[0] - 25) < 0.1, f"a move that took the computer 1.8 s to try goes like any other, and the board does not count as silent{': ' + slow if slow else ''}")
    down, past, none = asks("move", joint="J2", to=0), asks("move", joint="J3", to=170), asks("move", joint="J7", by=1)
    say("cannot go there" in down and "goes from" in past and "no joint" in none and board.state == "on", f"what it would run into is said, and it does not set off: {down}; {past}")
    hand.do("move", joint="J1", by=-30)
    arm.clock.run(2.0)
    busy, moves = hand.do("move", joint="J2", by=1), board.tell().moves
    hand.do("stop")
    took = until(arm, lambda: standing(arm))
    arm.clock.run(0.3)
    say(moves and "busy" in busy and took < 0.65 and hand.done and hand.state()["arm"] == "stopped" and "not switched on" in hand.may("move"),
        f"asked to stop on its way it is on its brakes after {took:.2f} s")
    say(not asks("switch on") and not asks("move", joint="J1", by=-5), "switched on again, which sets its joints up first, it goes on")


def loses(board, port, now):
    """What the motion sensors say does not get to one of the two programs, "controller" or "watch", as long as now() says so."""
    its = next(p for p in board.own.line.ports if p.name == port)
    hears = its.hear
    its.hear = lambda frame: None if frame.id & 0x780 in (0x180, 0x280) and now() else hears(frame)


def gravity_comes_late():
    stretched = np.array([0.0, -15.0, 0, 0, 0, 0])
    arm = Arm(start=stretched, tool='<geom name="load" type="sphere" size="0.03" pos="0 0 0.06" mass="2"/>')
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    looks = []
    arm.clock.every(0.001, lambda: looks.append(arm.clock.now) if not looks and board.state == "looking" else None)
    loses(board, "controller", lambda: not looks or arm.clock.now < looks[0] + 0.45)
    good = board.set_up() and board.switch_on()
    arm.clock.run(0.3)
    say(good and board.state == "on" and np.abs(arm.angles() - stretched).max() < 0.2,
        f"stretched out with 2 kg, and gravity is heard late: it is not ready before that, and does not sink when it is switched on{'; ' + board.why if board.why else ''}")


def nobody_feels():
    arm = Arm(start=IN_FRONT)
    board = Board(arm)
    one = board.own[DOWN["above"]["name"]]
    one.alive = False
    arm.power(48.0)
    arm.clock.run(2.2)
    began = arm.clock.now
    good = board.set_up()
    took = arm.clock.now - began
    say(good and took < 2.5 and board.switch_on(weak=True) and about(may(arm, SHOULDER)[0], LOW), f"without one of the two boards the arm is ready after {took:.1f} s. Switched on weak, J2 stays at {may(arm, SHOULDER)[0]:.0f} N·m")
    one.alive = True
    agreed = []
    arm.clock.every(0.001, lambda: agreed.append(arm.clock.now) if not agreed and board.link.zero == "agrees" else None)
    loses(board, "watch", lambda: not agreed or arm.clock.now < agreed[0] + LATER)
    one._does(0, 0)                                             # its program starts anew
    took = until(arm, lambda: about(may(arm, SHOULDER)[0], HIGH), 3.0)
    say(took < 1.0 and board.state == "on", f"when it answers again J2 has its {HIGH:.0f} after {took:.1f} s")
    arm.clock.run(1.0)
    say(board.state == "on", f"the watch, which has heard of it {LATER * 1000:.0f} ms later, waits for its own look{'; ' + board.why if board.why else ''}")


def link_slips():
    arm, board = on()
    goes(board, IN_FRONT)
    there(board)
    slips(arm, 2.0)
    arm.clock.run(1.5)
    stays = board.state == "on" and board.link.zero == "agrees"
    slips(arm, -15.0)
    took = until(arm, lambda: standing(arm), 2.0)
    say(stays and standing(arm) and took < 0.8 and board.why.startswith("J2 does not stand where it says"), f"the upper arm slips on its joint by 13 degrees while the arm stands: it is off after {took:.1f} s; {board.why}")


def elbow_is_felt():
    """The boards on the upper arm and on the forearm tell where the elbow stands, as two others do for the shoulder."""
    pose, elbow, seen_, small = np.array([0.0, -60.0, 90.0, 0.0, 40.0, 0.0]), 2, [], []
    for off in (20.0, -20.0, 90.0, 180.0, 3.0, -3.0):
        arm, board, hand, asks = person_at(off, pose, elbow, past=90.0)
        no, plain = asks("set up"), asks("switch on")
        (small if abs(off) < 5 else seen_).append(not no and (not plain if abs(off) < 5 else list(board.link.doubts) == ["J3"] and "T board at J3 and the forearm board" in plain))
    say(all(seen_) and all(small), "an elbow whose zero is 20 degrees beside, either way, 90 or half a turn is in doubt, and the arm is not switched on as usual. 3 degrees are not seen")
    arm, board, hand, asks = person_at(20.0, pose, elbow)
    no = asks("set up") or asks("switch on weak", tool_is_off=True)
    strong = about(may(arm, SHOULDER)[0], HIGH)
    no = no or to_the_pin(arm, asks, elbow)[1] or asks("stop") or pin_in(asks, "J3") or asks("switch on") or asks("move", joint="J3", to=10)
    say(not no and strong and abs(arm.angles()[elbow] - 10) < 0.1, f"the shoulder keeps its torque meanwhile. At its pin the elbow takes its zero, and all is well{'; ' + no if no else ''}")
    arm, board, hand, asks = person_at(0.0, pose, elbow)
    no = asks("set up") or asks("switch on")
    slips(arm, 15.0, elbow)
    took = until(arm, lambda: standing(arm), 2.0)
    say(not no and took < 0.8 and board.why.startswith("J3 does not stand where it says"), f"the forearm slips on its joint by 15 degrees while the arm stands: it is off after {took:.1f} s; {board.why}")


def leader_minds_no_gravity():
    for moves, name in ((False, "stands"), (True, "sets off")):
        arm, board = stands_at(HOME, 20.0)
        good = board.switch_on(weak=True)
        here = arm_now(board)
        follows(board, here + [0, 25.0 * moves, 0, 0, 0, 0], 0.95, after=0.5)
        arm.clock.run(0.45)
        leader_wrong(board, (SHOULDER, HIGH, FORTH))
        took, was = until(arm, lambda: standing(arm), 3.0), arm.angles()[SHOULDER]
        say(good and standing(arm) and took < 1.2 and "J2 was given all its torque" in board.why and abs(arm.angles()[SHOULDER] - (here[SHOULDER] - 20.0)) < 3.0,
            f"J2's zero is wrong, and the leader gives it its {HIGH:.0f} N·m all the same and {name}: the watch stops the arm after {took:.2f} s, {abs(was - here[SHOULDER] + 20.0):.1f} degrees on; {board.why}")


CHECKS = (person_finds_the_pin_past_a_limit, wakes_in_another_turn, turned_without_power, stripe_is_too_far_round, another_joint, tells_no_number, raw_count_is_trusted, board_is_new, cut_in_motion, grip_let_go_in_motion, past_half_a_turn, person_asks_for_a_pin, joint_was_past_its_travel, gravity_agrees, zero_is_wrong, first_command_refuses, weak_arm_holds, person_finds_the_pin, zero_is_kept_weak,
          pushed_past_its_travel, zero_is_cut_short, new_board, all_six_pins, person_moves_a_good_arm, gravity_comes_late, nobody_feels, link_slips, elbow_is_felt, leader_minds_no_gravity, doubted_it_lifts_a_tool, no_more_than_the_rule, weight_and_a_little, tells_no_limit_while_they_change, by_the_angle, it_carries, says_not_where, joint_does_not_obey, leader_goes_wrong, lock_ring, ring_opens)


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
    with side_by_side(6) as pool:
        for lines in pool.map(found, range(len(CHECKS))):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
