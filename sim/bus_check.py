"""Does the control board's firmware keep the arm's rules, and do the simulated joints under it do what EYOU's papers say?

Run:  python sim/bus_check.py        one line for each check; about fifteen seconds, and half a minute more when the firmware has to be built

First one joint alone: the worked example of EYOU's communication manual (table 7-5), frame by frame, and what a joint refuses. Then the whole arm on its
two lines under the control board's own firmware (Firmware/control, built for this PC), led by the computer's own program (Software/link.py): the rules of
docs/todo.md, section 5, with something broken each time. A whole printing job through the same chain: sim/job_check.py.
"""

from __future__ import annotations

import struct
import sys

import mujoco
import numpy as np

from bus_arm import Arm, arm_model, buses
from can_bus import Clock, Frame, Line
from control_board import WAKES, Board, build, c_int32, firmware, kinematics
from eyou_joint import PULSES, Bench, Joint
from power_box import PowerBox
import traced
from workers import side_by_side

# C, table 7-5, as printed: what is sent, what comes back. ".." = a figure that hangs on where the joint stands. Two of its answers are printed with a
# slip (0x6061 read back as 60 60, an enabled PDO confirmed with a 01 too many); they stand here as the rest of the manual has them
EXAMPLE = """000 82 01 > 701 00
601 2F 60 60 00 08 00 00 00 > 581 60 60 60 00 00 00 00 00
601 40 61 60 00 00 00 00 00 > 581 4F 61 60 00 08 00 00 00
601 23 05 10 00 80 00 00 00 > 581 60 05 10 00 00 00 00 00
601 23 06 10 00 E8 03 00 00 > 581 60 06 10 00 00 00 00 00
601 23 00 18 01 81 01 00 80 > 581 60 00 18 01 00 00 00 00
601 2F 00 18 02 01 00 00 00 > 581 60 00 18 02 00 00 00 00
601 2F 00 1A 00 00 00 00 00 > 581 60 00 1A 00 00 00 00 00
601 23 00 1A 01 10 00 41 60 > 581 60 00 1A 01 00 00 00 00
601 23 00 1A 02 20 00 64 60 > 581 60 00 1A 02 00 00 00 00
601 2F 00 1A 00 02 00 00 00 > 581 60 00 1A 00 00 00 00 00
601 23 00 18 01 81 01 00 00 > 581 60 00 18 01 00 00 00 00
601 23 00 14 01 01 02 00 80 > 581 60 00 14 01 00 00 00 00
601 2F 00 14 02 01 00 00 00 > 581 60 00 14 02 00 00 00 00
601 2F 00 16 00 00 00 00 00 > 581 60 00 16 00 00 00 00 00
601 23 00 16 01 10 00 40 60 > 581 60 00 16 01 00 00 00 00
601 23 00 16 02 20 00 7A 60 > 581 60 00 16 02 00 00 00 00
601 2F 00 16 00 02 00 00 00 > 581 60 00 16 00 00 00 00 00
601 23 00 14 01 01 02 00 00 > 581 60 00 14 01 00 00 00 00
601 40 64 60 00 00 00 00 00 > 581 43 64 60 00 .. .. .. ..
601 23 7A 60 00 00 00 00 00 > 581 60 7A 60 00 00 00 00 00
000 01 01 >
201 80 00 00 00 00 00 >
080 > 181 40 12 .. .. .. ..
201 06 00 00 00 00 00 >
080 > 181 21 12 .. .. .. ..
201 07 00 00 00 00 00 >
080 > 181 33 12 .. .. .. ..
201 0F 00 00 00 00 00 >
080 > 181 37 16 .. .. .. .."""

said = []                       # what this process has found: (good, line)


def say(good, line):
    said.append((bool(good), line))


# ---- one joint alone
def alone(angle=0.0):
    clock, heard = Clock(), []
    line = Line(clock)
    port = line.join("the test", lambda f: heard.append(f), room=16)
    joint = Joint(clock, line, 1, Bench(angle))
    joint.power(48.0)
    clock.run(2.1)

    def ask(text, wait=0.003):
        heard.clear()
        cob, *data = text.split()
        port.send(Frame(int(cob, 16), bytes.fromhex("".join(data))))
        clock.run(wait)
        return [str(f) for f in heard if f.id != 0x281 and f.id != 0x381 and f.id != 0x481]
    return clock, joint, ask


def the_example():
    _, _, ask = alone()
    wrong = []
    for row in EXAMPLE.splitlines():
        sent, _, back = (part.strip() for part in row.partition(">"))
        got = ask(sent)
        fits = len(got) == bool(back) and all(b in ("..", g) for g, b in zip(got[0].split() if got else [], back.split()))
        if not fits:
            wrong.append(f"{sent}: {got} instead of {back}")
    say(not wrong, f"EYOU's worked example, {len(EXAMPLE.splitlines())} steps, answered as printed" + "".join("\n        " + w for w in wrong))


def refusals():
    _, joint, ask = alone()
    for text, code, why in (("601 40 23 21 00 00 00 00 00", "00 00 02 06", "an object it does not have"),
                            ("601 23 60 60 00 08 00 00 00", "10 00 07 06", "a value of the wrong size"),
                            ("601 2B 41 60 00 00 00 00 00", "02 00 01 06", "writing what can only be read"),
                            ("601 2B 72 60 00 E9 03 00 00", "30 00 09 06", "a value past its range"),
                            ("601 23 00 16 01 10 00 40 60", "22 00 00 08", "changing a PDO that is in use")):
        got = ask(text)
        say(len(got) == 1 and got[0].startswith("581 80") and got[0].endswith(code), f"refuses {why}")


# ---- the whole arm
board_text = buses.load()
LIMITS = [(j["limit"], j["speed_limit"]) for j in buses.joints()]
HOME = np.array([0.0, max(-120.0, LIMITS[1][0][0] + 15.0), -100.0, 0.0, 70.0, 0.0])         # folded back, with room to swing
SWING = np.minimum([26.0, 12.0, 14.0, 40.0, 18.0, 44.0], [0.75 * speed * 3.0 / (2 * np.pi) for _, speed in LIMITS])       # at three quarters of its speed limit at most


def swing(t):
    """Every joint at once, there and back in three seconds, starting gently."""
    return HOME + SWING * np.sin(2 * np.pi * t / 3.0) * min(1.0, t / 1.0) ** 2 * (3 - 2 * min(1.0, t / 1.0))


def ready():
    """The arm under power, its joints set up by the control board."""
    arm = Arm(start=HOME)
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    return arm, board, board.set_up()


def running():
    arm, board, _ = ready()
    board.switch_on()
    board.follow(swing)
    arm.clock.run(1.7)
    return arm, board


def standing(arm):
    return all(m.how == "held" for m in arm.motors)


def until(arm, what, most=2.0):
    """Seconds until it is so."""
    began = arm.clock.now
    while not what() and arm.clock.now - began < most:
        arm.clock.run(0.001)
    return arm.clock.now - began


def stands_after(arm, others=lambda i: True):
    """Seconds until all of them stand on their brakes. Then a moment more, for the board to hear of it."""
    took = until(arm, lambda: all(m.how == "held" for i, m in enumerate(arm.motors) if others(i)))
    arm.clock.run(0.02)
    return took


def wrong_settings(arm):
    """How many of the settings in arm/buses.toml the joints do not have at this moment."""
    return sum(joint.od[tuple(s["at"])] != s["value"] for joint, j in zip(arm.joints, arm.about) for s in j["settings"] if s["value"] is not None)


def it_moves():
    arm, board, good = ready()
    say(good and not wrong_settings(arm), f"six joints set up and read back, {len(board.about[0]['settings'])} settings each{': ' + board.why if board.why else ''}")
    say(board.switch_on(), f"all six are on, and stand where they stood{': ' + board.why if board.why else ''}")
    before = np.abs(arm.angles() - HOME).max()
    say(before < 0.05, f"no joint moved while it was switched on ({before:.3f}°)")
    used = {n: line.used for n, line in arm.lines.items()}
    board.follow(swing)
    arm.clock.run(6.0)
    say(board.state == "on" and not arm.hit and not board.refused, f"the arm swings for 6 s, a target every {board.period * 1000:.0f} ms{'; ' + board.why if board.why else ''}{'; ' + str(board.refused) if board.refused else ''}{'; touches ' + str(arm.hit) if arm.hit else ''}")
    lag = [round(float(x), 2) for x in board.worst]
    say(all(worst < j["speed_limit"] * board.text["joint"]["behind"] for worst, j in zip(board.worst, board.about)), f"furthest behind the target, degrees: {lag}")
    for n, line in arm.lines.items():
        share, worst = (line.used - used[n]) / 6.0, buses.busy(board.text, 3)
        say(share <= worst, f"{n} was busy {share * 100:.0f} % of the time; arm/buses.py says at most {worst * 100:.0f}")
    now = board.tell()
    say(all(j.motor_warm and j.volts for j in now.joint_is) and not now.strangers and not now.left_out, "every joint tells how warm it is and what voltage it has, and none says what nobody asked for")


def set_up_is_read_back():
    settings, missed = buses.load()["setting"], []
    shipped = Arm(start=HOME)
    shipped.fit_joints()
    needed = [k for k, s in enumerate(shipped.about[0]["settings"]) if s["value"] is None or shipped.joints[0].od[tuple(s["at"])] != s["value"]]
    for k in range(0, len(needed), 6):                          # six at a time, each joint with another one it does not take
        arm = Arm(start=HOME)
        board = Board(arm)
        for joint, n in zip(arm.joints, needed[k:k + 6]):
            joint.ignore(*settings[n]["at"])
        arm.power(48.0)
        arm.clock.run(2.2)
        good, now = board.set_up(), board.tell()
        for j, n in zip(now.joint_is, needed[k:k + 6]):
            if good or [j.index, j.sub] != list(settings[n]["at"]):
                missed.append(settings[n]["name"])
        if board.switch_on():
            missed.append("and it switched on")
    say(not missed, f"{len(needed)} settings are wrong as shipped; a joint that does not take one of them is found out each time, and the arm stays off{': not ' + ', '.join(missed) if missed else ''}")
    arm = Arm(start=HOME)
    board = Board(arm)
    arm.power(48.0)
    arm.joints[1].power(0.0)
    arm.clock.run(2.2)
    say(not board.set_up() and not board.switch_on() and board.why.startswith("J2 does not answer"), f"J2 without power: the arm stays off; the board: {board.why}")


def eased(t, gains=0.3):
    """How far something has got that comes to its full speed of 1 a second within `gains` seconds. A jump in speed is a knock to our boards."""
    return 0.0 if t < 0 else t * t / gains / 2 if t < gains else t - gains / 2


def stays_inside():
    arm, board, _ = ready()
    arm.model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT        # on the way to a limit the arm would meet the bench: not looked at here
    board.switch_on()
    limits, furthest = {j["node"]: [a / 360 * PULSES for a in j["limit"]] for j in arm.about}, []

    def seen(_, who, frame):
        if who == "controller" and frame.id & 0x780 == 0x200:
            low, high = limits[frame.id & 0x7F]
            target = struct.unpack("<Hi", frame.data)[1]
            furthest.append(max(low - target, target - high))
    for line in arm.lines.values():
        line.watch.append(seen)
    answers = []
    for k, j in enumerate(arm.about):                           # each joint in turn to its limit and on
        for end in j["limit"]:
            way = np.arange(len(HOME)) == k
            board.follow(lambda t, way=way, end=end, start=arm_now(board): start + way * np.sign(end - start[k]) * j["speed_limit"] * 0.95 * eased(t - 0.2))
            until(arm, lambda: board.refused, 12.0)
            arm.clock.run(0.6)
            answers.append(board.refused == f"{j['name']} past a limit" and board.state == "on")
    say(all(answers) and max(furthest) <= 0, f"a path past a turning limit is refused, each joint both ways: {sum(answers)} of 12, and no target went past one")
    start = arm_now(board)
    board.follow(lambda t: start - np.array([0, 0, 0, 0, 0, 1.0]) * 130.0 * t)      # J6 may do 120
    say(until(arm, lambda: board.refused, 0.1) < 0.1 and board.refused == "J6 too fast", "so is a path that is faster than a joint may be")


def arm_now(board):
    """Where the board has the arm stand, degrees."""
    return np.array([j.target for j in board.tell().joint_is]) / PULSES * 360


def computer_goes():
    arm, board = running()
    arm.clock.run(0.2)
    board.computer = False
    arm.clock.run(0.09)
    going = board.tell().moves
    took = 0.09 + until(arm, lambda: not board.tell().moves)
    arm.clock.run(0.5)
    beside = np.abs(np.array([swing(t) for t in np.arange(board.link.leader.sent - 60, board.link.leader.sent) * board.period]) - arm.angles()).max(axis=1).min()
    say(going and 0.25 < took < 0.5 and board.state == "on" and beside < 0.1, f"the computer goes silent: the arm slows down on its path, stands after {took:.2f} s, {beside:.3f}° beside it, and holds")
    board.computer = True
    arm.clock.run(2.0)
    say(board.state == "on" and board.tell().moves and not board.refused, f"it comes back and sends the rest: the arm goes on from there{'; ' + str(board.refused) if board.refused else ''}")
    board.stop()
    took = stands_after(arm)
    say(took < 0.65 and not any(m.fell for m in arm.motors), f"asked to stop in full motion: all six stand after {took:.2f} s")


def board_hangs():
    arm, board = running()
    board.alive = False
    took = stands_after(arm)
    say(took < 0.65 and not any(m.fell for m in arm.motors), f"the control board hangs: all six stand on their brakes after {took:.2f} s, by themselves")
    arm, board = running()
    for joint in arm.joints:
        joint.od[0x1016, 1] = 0
    board.alive = False
    say(until(arm, lambda: standing(arm)) >= 2.0, "without the watch on the heartbeat they stay on for good: the setting is needed")


def wire_breaks():
    for line, behind in (("CAN A", "J1"), ("CAN B", "controller")):
        arm, board = running()
        arm.lines[line].cut(behind)
        took = stands_after(arm)
        say(took < 0.65 and board.state == "stopped", f"{line} breaks behind {behind}: all six stand after {took:.2f} s; the board: {board.why}")
        arm.lines[line].mend()
        arm.clock.run(1.0)
        say(standing(arm) and board.set_up() and board.switch_on(), f"whole again it stays so, until it is set up on purpose{': ' + board.why if board.why else ''}")


def joint_fails():
    arm, board = running()
    arm.joints[3].fail("E123")
    took = stands_after(arm)
    say(took < 0.65 and board.why == "J4 reports 4210" and not any(m.fell for m in arm.motors), f"J4 gets too hot: all six slow down under power and stand after {took:.2f} s; the board: {board.why}")
    say(board.set_up() and not board.switch_on() and standing(arm) and board.why == "J4 reports 4210", "while it is too hot the arm cannot be switched on")
    arm, board = running()
    for joint in arm.joints:
        joint.od[0x605E, 0] = joint.od[0x605C, 0] = 0
    arm.joints[3].fail("E123")
    stands_after(arm)
    say(all(m.fell for m in arm.motors), "as shipped they would let go instead and fall until their brakes bite: the settings are needed")
    arm, board = running()
    arm.joints[1].freeze()
    took = stands_after(arm, lambda i: i != 1)
    say(took < 0.65 and board.why == "J2 is silent", f"J2's processor hangs: the other five stand after {took:.2f} s; the board: {board.why}")


def safety_line():
    arm, board = running()
    arm.safe(False)
    took = stands_after(arm)
    arm.safe(True)
    arm.clock.run(1.0)
    say(took < 0.2 and standing(arm), f"the safety line opens: every brake holds after {took:.2f} s, and nothing moves when it closes again; the board: {board.why}")
    say(not board.switch_on() and standing(arm), "nor when it is only switched on")
    say(board.set_up() and board.switch_on(), f"set up again, on purpose, it goes on{': ' + board.why if board.why else ''}")


def power_box():
    """The emergency stop, the grip and the heat switch: all of them open the safety relay's two quick contacts, and the power goes a little later (sim/power_box.py)."""
    words, cut = board_text["at_box"], PowerBox.EARLIEST
    arm, board = running()
    arm.box.lets_go()
    began = arm.clock.now
    until(arm, lambda: board.link.state == "stopping")
    told = arm.clock.now - began
    arm.clock.run(1.0)
    say(told < 0.03 and standing(arm) and not any(m.fell for m in arm.motors) and board.why == words["stop"],
        f"the grip is let go in full motion: the control board brakes the arm {told * 1000:.0f} ms later, and no joint falls when the power goes after {cut:.2f} s")
    asked = board.set_up()
    board.firmware.control_set_up()                             # and whoever asks the board all the same gets nowhere
    arm.clock.run(0.1)
    say(not asked and board.state == "stopped" and board.link.box_words == words["stop"], f"until reset is pressed the arm cannot be set up; {board.link.box_words}")
    arm.clock.run(1.0)                                          # until the supply's voltage has gone; a person waits five seconds
    arm.box.reset()
    arm.clock.run(3.0)
    say(standing(arm) and board.state == "stopped" and board.why == board_text["why"]["power box"] and board.set_up() and board.switch_on(), f"reset, it stays on its brakes; set up on purpose it goes on{': ' + board.why if board.why else ''}")
    for contact in (0, 1):
        arm, board = running()
        arm.box.stuck["leader", contact] = False
        stands_after(arm)
        good = standing(arm) and not any(m.fell for m in arm.motors) and not board.set_up() and board.link.box_words == words["stop"]
        arm, board = running()
        arm.box.stuck["leader", contact] = True
        arm.box.again()
        fell = any(m.fell for m in arm.motors)
        stays = not board.set_up() and not board.switch_on() and standing(arm) and board.link.box_words == words["not seen"]
        del arm.box.stuck["leader", contact]
        still = not board.set_up()
        arm.box.again()
        say(good and stays and not fell and still and board.set_up() and board.switch_on(), f"signal {contact + 1} of the power box breaks: the arm stands. It sticks at \"go\": the next stop still stops the arm, "
            f"and after it the arm cannot be set up, until both signals have been seen to go{'; ' + board.why if board.why else ''}")
    arm, board, _ = ready()
    for who in ("leader", "watch"):
        arm.box.stuck[who, 0] = False
    arm.clock.run(board.period)
    for who in ("leader", "watch"):
        del arm.box.stuck[who, 0]
    say(board.switch_on(), f"a signal that is away for one cycle stops nothing{': ' + board.why if board.why else ''}")
    arm, board = running()
    board.restart()
    arm.clock.run(1.0)
    no, said_it = not board.set_up() and standing(arm), board.link.box_words == words["not seen"]
    arm.box.again()
    say(no and said_it and board.set_up() and board.switch_on(), f"the control board starts anew, the arm having its power all the time: it wants to see the emergency stop work first{': ' + board.why if board.why else ''}")


def supply_runs_on():
    """The box's third signal, "48 V is there": away before reset, or the supply runs unasked; and there after it, or nobody would hear of that."""
    words = board_text["at_box"]

    def refuses(board, word):
        asked = board.set_up()
        board.firmware.control_set_up()                         # whoever asks the board all the same gets nowhere
        board.arm.clock.run(0.1)
        return not asked and not board.switch_on() and board.link.box_words == words[word]
    arm = Arm(start=HOME)
    board = Board(arm)
    arm.box.runs_on = True                                      # from the very first: the main switch is on, reset is not pressed yet
    arm.clock.run(1.0)
    arm.power(48.0)
    arm.clock.run(3.0)
    say(refuses(board, "still on"), f"the wires that switch the 48 V supply touch before the arm's first start: it is not set up. {board.link.box_words}")
    arm, board = running()
    arm.box.runs_on = True
    arm.clock.run(1.0)
    goes_on = board.state == "on" and not board.why
    arm.box.again()
    found = standing(arm) and not any(m.fell for m in arm.motors) and refuses(board, "still on")
    arm.box.again()
    still = refuses(board, "still on")
    arm.box.runs_on = False
    arm.box.again()
    say(goes_on and found and still and board.set_up() and board.switch_on(), f"they touch while the arm works: it works on, and the next stop is as every other. After it the arm is not set up, until they are mended{': ' + board.why if board.why else ''}")
    arm, board = running()
    arm.box.stuck["leader", 2] = False
    arm.clock.run(1.0)
    goes_on = board.state == "on" and not board.why
    arm.box.again()
    found = refuses(board, "no 48 V")
    del arm.box.stuck["leader", 2]
    arm.clock.run(0.1)
    say(goes_on and found and board.set_up() and board.switch_on(), f"the signal's wire comes off: the arm works on, and is not set up after the next stop until the signal is back{': ' + board.why if board.why else ''}")
    arm, board = running()
    arm.box.lets_go()
    arm.clock.run(arm.box.LATEST + 0.1)
    arm.box.reset()
    arm.clock.run(3.0)
    early = refuses(board, "still on")
    arm.box.again()
    say(early and board.set_up() and board.switch_on(), f"reset pressed before the supply's voltage has gone: the arm asks for the button once more, and for five seconds{': ' + board.why if board.why else ''}")


def power_goes():
    arm, board = running()
    arm.power(0.0)
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(3.0)
    lost = wrong_settings(arm)
    say(standing(arm) and lost and not board.switch_on(), f"the power goes and comes back: the arm stays on its brakes, and {lost} settings are gone; the board: {board.why}")
    again, wrong, on = board.set_up(), wrong_settings(arm), board.switch_on()
    say(again and not wrong and on, "set up again it has them all, and goes on" + ("" if again and not wrong and on else f": {wrong} settings wrong, {board.state}, asked: {board.link.answer}, {board.why}"))


def noise():
    arm, board, _ = ready()
    board.switch_on()
    before = sum(p.unheard for line in arm.lines.values() for p in line.ports)
    for line in arm.lines.values():
        line.noise(0.01)
    board.follow(swing)
    arm.clock.run(4.0)
    broken = sum(p.unheard for line in arm.lines.values() for p in line.ports) - before
    say(board.state == "on" and broken > 100, f"one frame in a hundred disturbed, {broken} in 4 s: the arm carries on{'; ' + board.why if board.why else ''}")


def late_reports():
    """What the board says takes some ms to the computer, as over USB. Two questions close together are two questions all the same."""
    lost = []
    for late in (0.0, 0.002, 0.004, 0.006, 0.010, 0.030):
        arm, board, _ = ready()
        board.late = late
        board.switch_on()
        arm.clock.run(0.1)
        board.link.ask("pictures", [0])
        arm.clock.run(1.5 * WAKES)                              # it is on its way, or done, and the computer does not know yet
        board.link.ask("stop")
        arm.clock.run(0.3)
        lost.append(board.link.says["why"][board.tell().why] != "asked")
    say(not any(lost), f"a stop asked for right after something else is never lost, though the computer hears the board up to 30 ms late: {sum(lost)} of {len(lost)}")


def bad_wire():
    """The wire between computer and board garbles one byte in 5,000 and swallows one message in a hundred, both ways."""
    arm, board, _ = ready()
    board.switch_on()
    rng = np.random.default_rng(3)

    def spoils(data):
        data = np.frombuffer(data, np.uint8).copy()
        hit = rng.random(len(data)) < 2e-4
        data[hit] = rng.integers(0, 256, hit.sum())
        return b"" if rng.random() < 0.01 else data.tobytes()
    board.spoils = spoils
    board.follow(lambda t: swing(t) if t < 5.5 else swing(5.5), 5.61)     # its last message is not a full one
    path, went = board.link.path, []
    until(arm, lambda: board.tell().moves)
    while board.tell().moves and len(went) < 4000:
        went.append([j.target for j in board.tell().joint_is])
        arm.clock.run(board.period)
    wanted = path.rows(0, path.length)
    went, waits = np.array(went), len(went) - (path.length - 1)     # when a point comes late the board slows down along the path, and is that much later from then on
    same = 0 <= waits <= 2 and all((np.minimum(wanted[max(n - waits, 0)], wanted[min(n, len(wanted) - 1)]) <= went[n]).all() and (went[n] <= np.maximum(wanted[max(n - waits, 0)], wanted[min(n, len(wanted) - 1)])).all() for n in range(len(went)))
    say(same and board.link.spoilt > 20, f"a bad wire to the computer, {board.link.spoilt} of its messages spoilt in 6 s: the arm goes along the whole path, {f'{waits} of its points late' if waits else 'and no point is late'}{'; ' + str(board.refused) if board.refused else ''}")


def computer_starts_anew():
    arm, board = running()
    for away in (0.08, 3.0):
        path, board.computer = board.link.path, False
        arm.clock.run(away)
        stood = not board.tell().moves
        board.restart_computer()
        arm.clock.run(0.02)
        board.link.run(path, number=board.link.report["path"])      # all it needs to know: which path, and the board says from where
        arm.clock.run(1.0)
        near = np.abs(np.array([swing(t) for t in np.arange(board.link.report["reached"] - 40, board.link.report["reached"] + 40) * board.period]) - arm_now(board)).max(axis=1).min()
        say(board.state == "on" and board.tell().moves and stood == (away > 1) and near < 0.05,
            f"the computer's program starts anew after {away:.2f} s and remembers nothing: the arm {'stood by then, and goes' if stood else 'has not even slowed down, and goes'} on along its path, {near:.3f}° beside it")
    board.computer = False
    until(arm, lambda: not board.tell().moves)
    for _ in range(round(board.text["link"]["away"] / board.period)):       # a minute goes by, for the wire alone
        board.firmware.link_cycle()
    took = stands_after(arm)
    board.computer = True
    arm.clock.run(0.02)
    say(took < 0.65 and board.why == board.text["why"]["computer"], f"after a minute without the computer the arm goes onto its brakes; the board: {board.why}")


def other_arm():
    arm = Arm(start=HOME)
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    board.link.mark ^= 1
    say(not board.ask("set up") and board.link.answer == "other arm" and board.state == "asleep", "a computer whose arm/ is not the board's: the board does nothing for it")


def speed_rule():
    """The firmware's own idea of how fast the tool goes, against arm/kinematics.py: random poses, random mixes of all joints, random tools."""
    rule, rng, geometry = firmware(), np.random.default_rng(5), kinematics.load()
    rows = lambda q: [(c_int32 * 6)(*(int(round(x)) for x in row / (2 * np.pi) * PULSES)) for row in q]
    step, wrong, tries = board_text["path"]["untested"] * board_text["cycle"]["period"], 0, 400
    for k in range(tries):
        out = rng.uniform(-150, 200, 3)
        tool = np.eye(4)
        tool[:3, 3] = out
        q, way = rng.uniform(geometry.limits[:, 0], geometry.limits[:, 1]), rng.normal(size=6)
        way *= rng.random(6) < 0.7                              # now and then a joint alone
        places = [geometry.with_tool(tool), geometry]
        elbow = lambda a: (kinematics._about_line(geometry.axes[0], geometry.points[0], a[0]) @ kinematics._about_line(geometry.axes[1], geometry.points[1], a[1])
                           @ np.append(geometry.shoulder + [geometry.upper, 0, 0], 1.0))[:3]
        speed = lambda a: max(*(np.linalg.norm(p.fk(a + way * 1e-5)[:3, 3] - p.fk(a)[:3, 3]) for p in places), np.linalg.norm(elbow(a + way * 1e-5) - elbow(a))) / 1e-5
        if speed(q) < 50.0:                                     # mm a radian: the joints would have to race, and their own limits stop that
            continue
        for share, allowed in ((0.97, True), (1.03, False)):
            along = q + way * (step / speed(q)) * np.arange(40)[:, None]
            fastest = (max if allowed else min)(speed(a) for a in along[::3])       # it changes on the way
            path = rows(q + way * (step * share / fastest) * np.arange(40)[:, None])
            rule.rule_tool((c_int32 * 3)(*(int(round(x * 1000)) for x in out)))
            rule.rule_start(path[0])
            wrong += all(rule.rule_allows(p, step) for p in path[1:]) != allowed
            rule.rule_start(path[0])
            wrong += not all(rule.rule_allows(p, 0.0) for p in path[1:])
    say(wrong == 0, f"the speed rule: at 3 % under 0.15 m/s an untested path is taken, at 3 % over it is not, a tested one always; {tries} poses, mixes of joints and tools, {wrong} wrong")
    arm, board, _ = ready()
    board.switch_on()
    reach = np.linalg.norm(arm.data.site("tool_face").xpos[:2])
    slow = lambda t: HOME + np.array([1, 0, 0, 0, 0, 0]) * np.degrees(0.18 / reach) * eased(t - 0.2)      # the tool's face goes 0.18 m/s round J1
    board.follow(slow, tested=False)
    until(arm, lambda: board.refused, 1.0)
    first = board.refused
    until(arm, lambda: not board.tell().moves)
    start = arm_now(board)
    board.follow(lambda t: start + slow(t) - HOME, seconds=1.0)
    arm.clock.run(1.0)
    say(first == "untested" and board.refused is None and board.state == "on", f"the same through the whole chain: refused without the planner's mark ({first}), taken with it")


CHECKS = (the_example, refusals, it_moves, set_up_is_read_back, stays_inside, computer_goes, board_hangs, wire_breaks, joint_fails, safety_line, power_box, supply_runs_on, power_goes, noise, late_reports, bad_wire, computer_starts_anew, other_arm, speed_rule)


def found(k):
    said.clear()
    CHECKS[k]()
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    arm_model.meshes.parts()                            # the drawn parts taken in and the firmware built once, or each of the four below would do it
    for program in build.PROGRAMS:
        build.pc(program)
    with side_by_side(4) as pool:                # they have nothing to do with each other
        for lines in pool.map(found, range(len(CHECKS))):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
