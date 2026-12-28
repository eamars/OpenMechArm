"""Does the arm know which tool is on, refuse a wrong or loose one, and does a broken tool leave everything else alone?

Run:  python sim/tool_check.py        one line for each check; about half a minute

The tool, the forearm board, the control board and the computer run their own programs (Firmware/, Software/); the tool mount with its ring, the wire that names the
tool and the switch of the 48 V are the simulator's (sim/own_boards.py). Which tools there are: arm/buses.toml, "tool". Tools are put on by hand here.
"""

from __future__ import annotations

import struct
import sys
import tempfile

import numpy as np

from boards_check import NAMES, TEXT, beside_the_path, states, why
from bus_arm import Arm, arm_model
from bus_check import HOME, PULSES, standing, swing, until
from can_bus import Frame
import traced
from control_board import Board, build, buses, link
from workers import side_by_side

import job as jobs  # noqa: E402  (control_board.py knows the way to Software/)
from by_hand import ByHand  # noqa: E402
from new_program import NewProgram  # noqa: E402

TIP = (0.0, 0.0, 60.0)
TEXT_TOOLS = {t["name"]: t for t in TEXT["tool"]}
said = []


def say(good, line):
    said.append((bool(good), line))


def up(tool=None, **how):
    """The arm, its joints set up and switched on, with this tool on and nothing said about it."""
    arm = Arm(start=HOME)
    board = Board(arm)
    if tool:
        board.own.mount.put_on(tool, **how)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    return arm, board


def working(tool="gripper"):
    """The same, the tool with its power, the arm on its way."""
    arm, board = up(tool)
    assert board.ask("tool power", [1])
    until(arm, lambda: board.link.tool["state"] == "on")
    assert board.plan_for(tool, TIP), board.link.tool_words
    board.follow(swing)
    arm.clock.run(1.7)
    assert board.tell().moves, board.link.refused
    return arm, board


def tries(arm, board):
    """What becomes of a path now: "" when it is taken."""
    board.follow(lambda t, stands=arm.angles(): stands, seconds=0.1)
    arm.clock.run(0.8)
    return board.refused or ("not taken" if board.link.running else "")


def comes_off(arm, mount):
    """By hand, and quickly: the ring turns in 0.2 s, and its switch opens within the first 5 of its 30 degrees. Says whether the 48 V went as the ring opened."""
    mount.ring = False
    cut = not mount.power
    arm.clock.run(0.16)
    mount.put_on(None)
    return cut


def goes_on(arm, mount, tool):
    mount.put_on(tool, ring=False)
    arm.clock.run(0.16)
    mount.ring = True
    arm.clock.run(0.1)


def by_hand(arm, mount, tool):
    cut = comes_off(arm, mount)
    arm.clock.run(0.05)
    goes_on(arm, mount, tool)
    return cut


def is_on(board):
    tool = board.link.tool
    return tool["state"], tool["name"]


# ---- by hand
def put_on_by_hand():
    arm, board = up()
    mount = board.own.mount
    free = tries(arm, board)
    say(is_on(board) == ("none", None) and free == "" and not board.own["forearm board"].tool_port.waiting, f"without a tool the computer is told so, and a path for the bare arm is taken; {board.link.tool_words}")
    mount.put_on("gripper", ring=False)
    arm.clock.run(0.1)
    loose, asked = is_on(board)[0], board.ask("tool power", [1])
    say(loose == "loose" and not asked and tries(arm, board) == "other tool" and not mount.power, f"a tool whose ring is not shut gets no 48 V, and no path is taken; {board.link.tool_words}")
    mount.ring = True
    arm.clock.run(0.3)
    off = is_on(board) == ("off", "gripper") and not mount.power
    say(off and tries(arm, board) == "other tool", f"ring shut: its resistor names it, the 48 V stay off until it is asked for, and a path for the bare arm is not taken any more; {board.link.tool_words}")
    asked = board.ask("tool power", [1])
    took = until(arm, lambda: board.link.tool["state"] == "on")
    now = board.link.tool
    say(asked and mount.power and now["said"] == "gripper" and now["number"] == board.own.tool.number and now["volts"] == 4800,
        f"asked for, it has its 48 V, and after {took:.2f} s has said itself that it is a gripper, number {now['number']}")
    right, wrong = board.plan_for("gripper", TIP), board.plan_for("hotend", TIP)
    say(not wrong and right and tries(arm, board) == "", "paths for the gripper are taken; a plan for the hotend is not, and changes nothing")
    cut = by_hand(arm, mount, "hotend")
    arm.clock.run(1.5)
    say(cut and board.state == "on" and is_on(board) == ("off", "hotend") and not mount.power and tries(arm, board) == "other tool",
        "changed by hand while the arm stands: the 48 V are gone as the ring opens and does not come back by itself, the arm stays on, and the gripper's paths are not taken")
    good = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "hotend")) < 1.0 and board.plan_for("hotend", TIP) and not mount.power
    say(good and tries(arm, board) == "", "asked for, the hotend has its supply along its tube and none at the mount, and its paths are taken")
    by_hand(arm, mount, "touch probe")
    arm.clock.run(0.1)
    good = is_on(board) == ("on", "touch probe") and board.plan_for("touch probe", TIP) and not board.ask("tool power", [1])
    say(good and tries(arm, board) == "" and not mount.power, "a tool without a board of its own is known by its resistor alone, and gets no 48 V")
    say(mount.tries == 1 and not mount.too_soon, "the 48 V were asked for once, and never too soon for the switch")


def wrong_tools():
    arm, board = up("gripper", ohms=22000)
    arm.clock.run(0.2)
    say(is_on(board)[0] == "stranger" and not board.ask("tool power", [1]) and not board.plan_for("gripper", TIP) and tries(arm, board) == "other tool" and not board.own.mount.power,
        f"a resistor none of ours has: no 48 V, no path; {board.link.tool_words}")
    arm, board = up("hotend", ohms=4700)
    arm.clock.run(0.2)
    board.ask("tool power", [1])
    arm.clock.run(1.5)
    say(is_on(board)[0] == "silent" and not board.own.mount.tube and not board.plan_for("hotend", TIP) and not board.plan_for("gripper", TIP) and tries(arm, board) == "other tool",
        f"a hotend with the gripper's bridge: its 24 V stay off, and no path; {board.link.tool_words}")
    for name, what in (("gripper", "a gripper whose bridge was forgotten: no 48 V, and"), ("touch probe", "a probe put on with a broken wire, or while it is pressed:")):
        arm, board = up(name, ohms=47000)
        arm.clock.run(0.2)
        board.ask("tool power", [1])
        arm.clock.run(TEXT["tube_power"]["comes"] / 1000 + 0.5)
        say(is_on(board) == ("off", "hotend") and not board.own.mount.power and not board.plan_for("hotend", TIP) and not board.plan_for(name, TIP) and tries(arm, board) == "other tool", f"{what} no path; {board.link.tool_words}")
    arm, board = up("gripper", kind=16)
    board.ask("tool power", [1])
    arm.clock.run(0.6)
    say(is_on(board)[0] == "other" and not board.plan_for("gripper", TIP) and not board.plan_for("hotend", TIP) and tries(arm, board) == "other tool", f"resistor and tool disagree: no path; {board.link.tool_words}")
    arm, board = up("gripper")
    tool = board.own.tool
    send = tool._send
    old = lambda line, cob, size, data: send(line, cob, size, (type(data.contents) * 8)(*bytes(data[:4]), 1, 2, 3, 4)) if cob & 0x780 == 0x580 and data[3] == 3 else send(line, cob, size, data)
    tool._keep = (type(tool._keep[0])(old), *tool._keep[1:])
    board.ask("tool power", [1])
    arm.clock.run(0.6)
    say(is_on(board)[0] == "other" and not board.plan_for("gripper", TIP) and board.link.boards["tool"]["state"] == "other", f"a tool with older firmware is not started: no path; {board.link.tool_words}")


def says_who_it_is():
    """The wire alone does not tell a tool with a board of its own: a probe reads like one when its contact is worn, or as it presses on something while the forearm board wakes."""
    for ohms, like, why in ((4700, "gripper", "its contact is worn"), (47000, "hotend", "it presses on the bench as both supplies come back")):
        arm, board = up("touch probe", ohms=ohms)
        arm.clock.run(0.2)
        looks, before = is_on(board), board.plan_for(like, TIP) or tries(arm, board) == ""
        hand = ByHand(board.link)
        arm.clock.every(0.005, hand.tick)
        no = hand.do("move", joint="J1", by=2)
        until(arm, lambda: no or not hand.busy, 10.0)
        say(looks == ("off", like) and not before and "does not say itself" in hand.failed and not board.tell().moves and abs(arm.angles()[0] - HOME[0]) < 0.1,
            f"a touch probe that reads like the {like}, as {why}: no path for it, and a move by hand is refused as well; {no or hand.failed}")
    arm, board = up("hotend")
    arm.clock.run(0.2)
    before, hand = board.plan_for("hotend", TIP), ByHand(board.link)
    arm.clock.every(0.005, hand.tick)

    def moved():
        no = hand.do("move", joint="J1", by=2)
        until(arm, lambda: no or not hand.busy, 10.0)
        return no or hand.failed
    first, came = moved(), is_on(board)
    off = board.ask("tool power", [0])
    until(arm, lambda: is_on(board)[0] == "off", 1.0)
    again = board.plan_for("hotend", TIP) and moved()
    still = is_on(board)
    say(not before and first == again == "" and off and came == ("on", "hotend") and still == ("off", "hotend"),
        f"the hotend itself, without its power: a move by hand gives it that first, and it goes; its power off again, it is still known{': ' + (first or again) if first or again else ''}")
    by_hand(arm, board.own.mount, "hotend")
    arm.clock.run(0.3)
    say(is_on(board) == ("off", "hotend") and not board.plan_for("hotend", TIP), "taken off and put on again it has to say it anew")


def job_does_not_trust_a_switch_out_of_place():
    """The arm has read that the lock ring's switch stands wrong. Somebody puts the job's tool on by hand, and only that switch says that it is locked."""
    arm, board = up("gripper")
    path = link.Path_(np.round(np.array([swing(n * board.period) for n in range(1501)]) / 360 * PULSES), tested=True)
    board.link.switch.reads(4.2)
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, path, TIP, tool="gripper")
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        arm.clock.every(0.005, runner.tick)
        arm.clock.run(1.0)
        waits, still = runner.says, not board.own.mount.power and not board.tell().moves
        board.link.switch.set_anew()
        arm.clock.run(1.8)
        goes = board.own.mount.power and board.tell().moves
    say(still and "too far out" in waits and goes, f"a job finds its tool put on by hand, and a switch that was read out of place: it {waits}. Once the switch is set, it goes")


def job_waits_for_its_tool():
    arm, board = up("hotend")
    path = link.Path_(np.round(np.array([swing(n * board.period) for n in range(1501)]) / 360 * PULSES), tested=True)
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, path, TIP, tool="gripper")
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        arm.clock.every(0.005, runner.tick)
        arm.clock.run(0.5)
        waits, still = runner.says, not board.own.mount.power and not board.tell().moves
        by_hand(arm, board.own.mount, "gripper")
        arm.clock.run(1.8)
        goes = board.own.mount.power and board.tell().moves
        until(arm, lambda: runner.done, 5.0)
    say(still and waits.startswith("waits for the gripper") and goes and runner.done, f"a job for the gripper finds the hotend: it {waits}. With the gripper on it gives it its 48 V and goes to its end")
    board.link.locked = "gripper"                                # as change.py says it, once it has felt the ring's end at the holder
    arm.clock.run(0.3)
    knows = board.link.locked == "gripper"
    by_hand(arm, board.own.mount, "gripper")
    arm.clock.run(0.3)
    say(knows and board.link.locked is None, "a ring that was open once more has to be felt anew")


def worn_contact():
    """The probe's contact lies in the wire that tells which tool is on: as it ages, the wire reads what others do."""
    arm, board = up("touch probe")
    mount = board.own.mount

    def ages(kilohms):
        """The contact stands where others have a solder bridge, in a way beside the resistor that every tool has."""
        clean, every = (TEXT_TOOLS["touch probe"][k] for k in ("ohms", "touch_ohms"))
        way = 1 / (1 / clean - 1 / every) + 1000 * kilohms
        mount.itself = way * every / (way + every)
        mount._sees()
        arm.clock.run(0.3)
        return is_on(board), f"{mount.reads / 1000:.2f} V"
    arm.clock.run(0.3)
    quiet, first = board.link.look_at, ages(0.3)
    say(first[0] == ("on", "touch probe") and not quiet and not board.link.look_at, f"300 Ohm in the contact of a probe that is on, {first[1]}: nothing to say")
    for kilohms, want in ((1, "on"), (3, "worn"), (20, "worn")):
        now, reads = ages(kilohms)
        if want == "on":
            say("wants cleaning" in board.link.look_at, f"1 kOhm, {reads}: a person is told, and the arm goes on; {board.link.look_at}")
        ways = [board.plan_for(name, TIP) for name in TEXT_TOOLS]
        say(now == (want, "touch probe") and ways == [want == "on" and name == "touch probe" for name in TEXT_TOOLS] and not board.ask("tool power", [1]) and not mount.power,
            f"{kilohms} kOhm in the contact of a probe that is on, {reads}: {board.link.tool_words}")
    now, reads = ages(0)
    cleaned = not board.link.look_at
    mount.touching = True
    arm.clock.run(0.3)
    felt = is_on(board)
    mount.touching = False
    arm.clock.run(0.3)
    say(cleaned and now == felt == is_on(board) == ("on", "touch probe"), f"its contact is cleaned, {reads}: nobody is told any more, and it is the probe, also while it touches and after")
    ages(10)
    by_hand(arm, mount, "hotend")
    arm.clock.run(0.3)
    say(is_on(board) == ("off", "hotend"), f"the worn probe is taken off and the hotend put on: {board.link.tool_words}")


# ---- while the arm works
def creeps_past():
    """The input's filter lets the reading go past the ranges of other tools as one comes on, goes, or is a probe that touches."""
    for name in [t["name"] for t in buses.load()["tool"]]:
        arm, board = up()
        mount, seen = board.own.mount, []

        def look():
            if not seen or seen[-1] != is_on(board):
                seen.append(is_on(board))
        arm.clock.every(0.001, look)
        for _ in range(3):
            goes_on(arm, mount, name)
            mount.touching = name == "touch probe"
            arm.clock.run(0.2)
            mount.touching = False
            arm.clock.run(0.2)
            comes_off(arm, mount)
            arm.clock.run(0.2)
        named, states_ = {n for _, n in seen}, {s for s, _ in seen}
        say(named <= {None, name} and name in named and "doubt" not in states_,
            f"the {name} put on and taken off three times, as quickly as a hand can{', touching in between' if name == 'touch probe' else ''}: never taken for another tool, and no doubt about the ring's switch")


def ring_switch_sticks():
    arm, board = up("gripper")
    mount = board.own.mount
    assert board.ask("tool power", [1])
    until(arm, lambda: is_on(board) == ("on", "gripper"))
    mount.stuck = True
    comes_off(arm, mount)
    arm.clock.run(0.2)
    bare = is_on(board)[0] == "doubt" and not mount.power and tries(arm, board) == "other tool"
    say(bare, f"the ring's switch is stuck shut, and the tool comes off: no path, not even for the bare arm; {board.link.tool_words}")
    goes_on(arm, mount, "hotend")
    refused = not board.ask("tool power", [1])
    arm.clock.run(2.0)
    say(refused and is_on(board) == ("doubt", None) and not mount.power and not board.plan_for("hotend", TIP), "another tool is put on: it gets no 48 V, and no path is planned for it")
    mount.stuck = False
    arm.clock.run(1.0)
    still = is_on(board)[0] == "doubt"
    mount.ring = False
    arm.clock.run(0.16)
    loose = is_on(board)[0] == "loose"
    mount.ring = True
    arm.clock.run(0.2)
    good = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "hotend"), 3.0) < 3.0 and board.plan_for("hotend", TIP)
    say(still and loose and good and tries(arm, board) == "", "mended, it goes on only when the ring has been opened and shut once more")
    mount.stuck = True
    comes_off(arm, mount)
    arm.clock.run(0.2)
    say(is_on(board)[0] == "doubt" and tries(arm, board) == "other tool", "it worked as the tool was put on, and sticks when it comes off: that is seen as well")
    arm, board = up()
    mount = board.own.mount
    mount.stuck = True
    goes_on(arm, mount, "gripper")
    say(is_on(board)[0] == "doubt" and not board.ask("tool power", [1]) and not mount.power, "it was stuck before the first tool came: that one gets no 48 V either")
    arm, board = up("gripper")
    mount = board.own.mount
    mount.wire = "broken"
    arm.clock.run(0.3)
    broken = is_on(board)[0] == "doubt" and tries(arm, board) == "other tool"
    mount.wire = "good"
    arm.clock.run(0.3)
    say(broken and is_on(board)[0] == "doubt" and not board.ask("tool power", [1]), "the wire breaks with a tool on, and touches again later: the arm does not take itself for bare, and the tool gets no 48 V until its ring was opened once")


def comes_loose():
    for name, breaks, cuts, words in (("the ring opens", lambda own: setattr(own.mount, "ring", False), True, "lock ring is not shut"),
                                      ("the wire that names the tool breaks", lambda own: setattr(own.mount, "wire", "broken"), True, "the lock ring was not seen to open"),
                                      ("that wire touches metal", lambda own: setattr(own.mount, "wire", "metal"), True, "touches the arm's metal"),
                                      ("the tool's processor stops", lambda own: setattr(own.tool, "alive", False), False, "does not answer"),
                                      ("the tool's line is cut", lambda own: own.tool_line.cut("forearm board"), False, "does not answer")):
        arm, board = working()
        breaks(board.own)
        at_once = not board.own.mount.power
        took = until(arm, lambda: standing(arm))
        arm.clock.run(0.05)
        good = took < 1.3 and beside_the_path(arm) < 0.05 and not any(m.fell for m in arm.motors) and words in board.why
        say(good and at_once == cuts and states(board) == ["there"] * len(NAMES),
            f"{name}{', and the 48 V are gone with it' if at_once else ''}: the arm comes to a stand on its path and is on its brakes after {took:.2f} s; {board.why}")
    arm, board = working()
    board.own.mount.wire = "broken"
    arm.clock.run(0.003)
    board.own.mount.wire = "good"
    arm.clock.run(1.0)
    say(standing(arm) and board.why, f"a contact that lets go for 3 ms takes the 48 V away for that long: the tool starts anew, and the arm stands{why(board)}")


def volts_dip():
    """The tool's 48 V are read every ms. A heater pulls them down for a moment as it switches."""
    gone = TEXT["tool_power"]["gone"] / 1000
    for lasts, volts, what in ((0.001, 15.0, "for a ms, ten times a second, as a heater might"), (gone - 0.001, 0.0, f"for {1000 * gone - 1:.0f} ms, ten times a second")):
        arm, board = working()
        board.own.mount.volts = lambda now: volts if now % 0.1 < lasts - 0.0005 else 48.0
        arm.clock.run(2.0)
        say(board.state == "on" and board.tell().moves and board.own.mount.power and is_on(board)[0] == "on", f"the tool's 48 V read {volts:.0f} V {what}: it keeps them, and the arm goes on{why(board)}")
    arm, board = working()
    began, board.own.mount.volts = arm.clock.now, lambda now: 0.0
    until(arm, lambda: not board.own.mount.power, 0.5)
    off = arm.clock.now - began
    until(arm, lambda: standing(arm))
    say(off < gone + 0.003 and standing(arm) and board.why, f"they are gone for good though the switch says \"on\", as with a dead second switch: the board says \"off\" after {1000 * off:.0f} ms, and the arm stands{why(board)}")


def misread_and_unseen():
    arm, board = working()
    board.own.mount.misread = 100
    arm.clock.run(0.003)
    board.own.mount.misread = None
    arm.clock.run(0.5)
    say(board.state == "on" and board.tell().moves, f"the wire is misread for 3 ms, as beside a motor: the arm goes on{why(board)}")
    arm, board = working()
    board.own.line.cut(NAMES[2])
    until(arm, lambda: standing(arm))
    by_hand(arm, board.own.mount, "hotend")
    names = set()
    arm.clock.every(0.002, lambda: names.add(is_on(board)))
    board.own.line.mend()
    arm.clock.run(1.0)
    say(names == {("unseen", None), ("off", "hotend")}, "a tool changed while the forearm board could not be heard: once it is, the new one is known, and the old one is not taken for it even for a moment")
    arm, board = working()
    board.alive = False
    arm.clock.run(0.5)
    mount = board.own.mount
    mount.ring = False
    arm.clock.run(0.1)
    mount.ring = True
    arm.clock.run(0.5)
    say(not mount.power, "ring opened and shut while the control board hangs: the 48 V stay off")


def leaves_the_others_alone():
    arm, board = working()
    own, line, seen = board.own, board.own.line, []
    chance = np.random.default_rng(2)
    ids = [0x000, 0x080, 0x201, 0x60B, 0x77F, 0x27F, 0x18B, 0x08F, 0x18F, 0x28F, 0x38F, 0x60F, 0x70F]
    line.watch.append(lambda now, who, f: seen.append((now, who, f.id)))
    began, used = arm.clock.now, line.used

    def babbles():
        while len(own.tool.port.waiting) < own.tool.port.room and own.mount.power:
            own.tool.port.send(Frame(int(chance.choice(ids)), bytes(chance.integers(0, 256, 8).tolist())))
    arm.clock.every(0.0001, babbles)
    arm.clock.run(0.25)
    share = (line.used - used) / (arm.clock.now - began)
    arm.clock.run(1.5)
    passed = [i for _, who, i in seen if who == "forearm board" and i & 0x7F != 14]
    syncs = [t for t, who, i in seen if i == 0x080 and who == "controller"]
    say(passed and all(i & 0x7F == 15 for i in passed) and len(passed) <= 4 * (len(syncs) + 1) and share < .45,
        f"a tool that babbles, as sync, as leader, as everybody: only what is the tool's own comes through, {len(passed) / len(syncs):.1f} frames for each sync, and our line is busy {share * 100:.0f} % of the time")
    say(states(board) == ["there"] * len(NAMES) and not any(m.fell for m in arm.motors) and (board.tell().moves or beside_the_path(arm) < 0.05), f"all other boards go on, and the arm {'goes on' if board.tell().moves else 'stands on its path'}{why(board)}")
    arm, board = working()
    board.own.tool_line.disturb = lambda frame: True
    until(arm, lambda: standing(arm))
    arm.clock.run(0.05)
    good = board.set_up() and board.switch_on()
    port = board.own["forearm board"].tool_port
    spoke = port.speaks
    arm.clock.run(3.0)
    say(port.speaks - spoke < 0.0165 and states(board) == ["there"] * len(NAMES) and good and "gripper" in board.link.tool_words, f"the tool's line is shorted: the arm comes to a stand, all other boards go on, it can be switched on again, and the forearm board sends {(port.speaks - spoke) / 3 * 1000:.0f} ms in a second there; {board.link.tool_words}")


def works_like_the_others():
    arm, board = working()
    late = np.array(board.own.tool.beats[-30:]) - np.array(board.own[NAMES[0]].beats[-30:])
    say(0 < late.max() < 0.0004 and board.link.felt["have"] == 31, f"the tool's motion sensor is on the same beat, {late.max() * 1000:.2f} ms behind the arm's at most, and its values come with theirs")
    board.own.tool.hit = np.array([3.0, 0.0, 0.0])
    told = until(arm, lambda: board.link.report["why"])
    until(arm, lambda: standing(arm))
    say(board.why == "the tool felt a knock" and told < 0.01, f"a knock on the tool stops the arm after {told * 1000:.0f} ms; {board.why}")
    arm, board = working()
    power, own = [], board.own
    arm.clock.every(0.001, lambda: power.append(own.mount.power))
    board.restart()
    arm.clock.run(1.0)
    kept = all(power)
    arm.box.again()
    again = board.set_up() and board.switch_on() and board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "gripper"), 5.0) < 5.0 and board.plan_for("gripper", TIP)
    say(kept and again and tries(arm, board) == "", f"the control board starts anew: the tool keeps its 48 V, as a hot one needs its fan, until somebody presses the emergency stop. Then the arm can go on{why(board)}")
    arm, board = working()
    power, own = [], board.own
    arm.clock.every(0.001, lambda: power.append(own.mount.power))
    own["forearm board"]._does(0, 0)
    until(arm, lambda: standing(arm))
    arm.clock.run(0.5)
    say(all(power) and standing(arm) and "forearm board does not answer" in board.why and is_on(board) == ("on", "gripper"),
        f"the forearm board starts anew: the tool keeps its 48 V, and the arm stands{why(board)}")


def a_short():
    arm, board = up("gripper")
    path = link.Path_(np.round(np.array([swing(n * board.period) for n in range(1501)]) / 360 * PULSES), tested=True)
    board.own.mount.shorted = True
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, path, TIP, tool="gripper")
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        arm.clock.every(0.005, lambda: runner.done or runner.tick())
        arm.clock.run(4.0)
        say(board.own.mount.tries == 1 and not board.tell().moves and "does not have it" in runner.says, f"a short in the tool: they are tried once and not again, and the job says so: {runner.says}")
        runner.done = True                                      # nobody asks but us from here on
    board.own.mount.shorted = False
    again = board.ask("tool power", [1]) and until(arm, lambda: board.link.tool["state"] == "on", 1.0) < 1.0
    off = board.ask("tool power", [0]) and until(arm, lambda: board.link.tool["state"] == "off", 1.0) < 1.0
    arm.clock.run(1.2)
    say(again and off and not board.own.mount.power, "asked for again when the short is gone they come, and asked to go they go")


def asked_at_once():
    arm, board = up("gripper", ring=False)
    mount = board.own.mount
    mount.ring = True
    arm.clock.run(0.02)
    early = board.ask("tool power", [1])
    until(arm, lambda: is_on(board) == ("off", "gripper"))
    asked = board.ask("tool power", [1])
    until(arm, lambda: is_on(board) == ("on", "gripper"))
    say(not early and asked and is_on(board) == ("on", "gripper") and mount.tries == 1 and not mount.too_soon, "asked for the moment the ring is shut, they are given only when the wire has read the same for 50 ms")
    own = board.own
    own.tool.alive = False                                      # it takes its frames, and says nothing by itself
    own.tool.port.take_back()
    own.tool_line.disturb = lambda frame: True
    arm.clock.run(1.0)
    own.tool_line.disturb = lambda frame: False
    arm.clock.run(1.1)
    said = own["forearm board"].tool_port.said
    arm.clock.run(1.0)
    say(own["forearm board"].tool_port.said - said > 400, "a tool that only listens: its line was dead for a second, and the forearm board finds out by itself that it is well again")


def an_old_wish():
    arm, board = working()
    mount, one = board.own.mount, board.own["forearm board"]
    one.alive = False
    mount.ring = False
    arm.clock.run(0.1)
    mount.ring = True
    until(arm, lambda: board.tell().cycle % 500 == 17)          # just before the control board says once more that it wants the 48 V on
    one.alive = True
    one._does(0, 0)
    arm.clock.run(1.5)
    say(not mount.power and is_on(board) == ("off", "gripper"), "the forearm board starts anew after the ring was open, and first hears that the 48 V are wanted: it stays off all the same")


def the_circuit_breaks():
    """The part that keeps the 48 V off open contacts is dead. The forearm board's program is the second guard, and finds it out when no tool is on."""
    for name, breaks, words in (("the ring opens", lambda own: setattr(own.mount, "ring", False), "lock ring is not shut"), ("the tool is torn off", lambda own: own.mount.put_on(None), "the lock ring was not seen to open"),
                                ("its wire touches metal", lambda own: setattr(own.mount, "wire", "metal"), "touches the arm's metal")):
        arm, board = working()
        board.own.mount.guards = False
        arm.clock.run(0.1)
        kept = board.own.mount.power
        breaks(board.own)
        took = until(arm, lambda: not board.own.mount.power, 1.0)
        until(arm, lambda: standing(arm))
        say(kept and took < 0.009 and words in board.why and not board.own.mount.power, f"the circuit no longer sees the tool, and {name}: the program takes the 48 V away after {took * 1000:.0f} ms; {board.why}")
    arm, board = working()
    board.own.mount.misread = 1400
    took = until(arm, lambda: not board.own.mount.power, 1.0)
    until(arm, lambda: standing(arm))
    say(took < 0.009 and standing(arm), f"what the wire reads leaves the gripper's range, with the circuit content: the 48 V go after {took * 1000:.0f} ms{why(board)}")


def measures_nothing():
    """The forearm board's part with the eight inputs falls silent: it sees neither the wire nor the 48 V."""
    arm, board = working()
    mount, one = board.own.mount, board.own["forearm board"]
    one.eight = False
    arm.clock.run(0.2)
    kept = mount.power
    one.eight = True
    arm.clock.run(0.5)
    again = is_on(board)
    one.eight = False
    took = until(arm, lambda: not mount.power, 1.0)
    until(arm, lambda: standing(arm))
    arm.clock.run(0.3)
    state, words = is_on(board), board.link.tool_words
    say(kept and again == ("on", "gripper") and 0.28 < took < 0.32 and standing(arm) and state[0] != "on" and board.link.tool["state"] == "doubt",
        f"the forearm board measures nothing for 0.2 s: the tool keeps its 48 V. When that stays, they go after {took:.2f} s and the arm stands: {words}")


def misread_after_writing():
    """While it empties a part of its flash a board does nothing else, and then makes up for each millisecond with the one reading it has just taken."""
    arm, board = working()
    board.link.ask("stop")
    until(arm, lambda: standing(arm))
    mount, forearm = board.own.mount, board.own[NAMES[-1]]
    was, seen = mount.power, set()
    arm.clock.every(0.002, lambda: seen.add((board.link.tool["name"], board.link.tool["state"]) if board.link.tool else None))
    forearm._writes(0, bytes(256))
    until(arm, lambda: arm.clock.now >= forearm.busy - 0.0011)
    mount.misread = 1400
    until(arm, lambda: forearm.missed == 0)
    mount.misread = None
    arm.clock.run(0.2)
    say(was and mount.power and board.own.tool.runs and seen == {(mount.name, "on")}, f"the forearm board has written a new program into its flash for 45 ms and misreads the wire once right after it: the tool keeps its 48 V, and a hot nozzle its fan, and the arm knows all the time that the {mount.name} is on")


def new_program_for_the_tool():
    """It goes through the forearm board, which lets only what is the tool's own through."""
    arm, board = working()
    board.link.ask("stop")
    until(arm, lambda: standing(arm))
    board.set_up()
    tool = board.own.tool
    new, power = tool.new(), board.own.mount.power
    began = arm.clock.now
    board.link.renew("tool", NewProgram(tool.kind, 0, new.bytes))
    until(arm, lambda: tool.trial is new, 20.0)
    took = arm.clock.now - began
    until(arm, lambda: board.link.renewing in ("kept", "went back", "silent", "broken", "refused", "not now"), 40.0)
    page = ByHand(board.link, programs={tool.kind: NewProgram(tool.kind, 0, new.bytes, new.which)})
    until(arm, lambda: page.state()["boards"]["tool"]["runs"] == "its own", 2.0)
    known = page.state()["boards"]["tool"]["runs"]
    page.programs = {tool.kind: NewProgram(tool.kind, 0, new.bytes, new.which + 1)}
    say(known == "its own" and page.state()["boards"]["tool"]["has_new"], f"the {tool.name}'s board says through the forearm board which program it runs, and is offered another one if the computer has that")
    again = "" if board.switch_on() else "it does not switch on"
    again = again or tries(arm, board)
    say(power and board.link.renewing == "kept" and tool.program is new and again == "", f"the {tool.name} gets a new program through the forearm board in {took:.1f} s, keeps it, and the arm goes on: {board.link.renew_words}{again}")


def tries_the_circuit():
    arm, board = up()
    mount, had = board.own.mount, []
    arm.clock.every(0.001, lambda: had.append(mount.power))
    once = mount.tested
    arm.clock.run(61.0)
    twice = mount.tested
    by_hand(arm, mount, "gripper")
    good = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "gripper")) < 1.0
    comes_off(arm, mount)
    del had[:]
    arm.clock.run(2.0)
    say((once, twice, mount.tested) == (1, 2, 3) and good and not any(had) and not mount.too_soon and board.link.tool["power"] == "off",
        f"with no tool on, the program tries whether the circuit refuses an \"on\": at its start, once a minute, and when a tool has gone, {mount.tested} times here. It does, no 48 V appear, and a tool gets its own as before")
    mount.guards = False
    by_hand(arm, mount, "gripper")
    comes_off(arm, mount)
    arm.clock.run(1.7)
    found, words, moves = board.link.tool["power"], board.link.tool_words, tries(arm, board)
    mount.put_on("gripper")
    arm.clock.run(0.3)
    refused = not board.ask("tool power", [1])
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, link.Path_(np.round(np.array([HOME] * 100) / 360 * PULSES), tested=True), TIP, tool="gripper")
        runner = jobs.Runner(board.link, folder, lambda *_: None)
        for _ in range(100):
            runner.tick()
            arm.clock.run(0.005)
    say(found == "unsafe" and moves == "" and refused and not any(had) and "is broken" in runner.says, f"the circuit takes the \"on\": the arm goes on without a tool, none gets its 48 V, and a job says why: {runner.says}")
    mount.tells = False
    mount.put_on(None)
    before = mount.tested
    board.own["forearm board"]._does(0, 0)
    arm.clock.run(2.5)
    say(mount.tested == before + 1 and not any(had), "and when it cannot be read either what the circuit remembers, a try still brings no 48 V onto the open contacts")
    mount.put_on("gripper")
    mount.tells = True
    arm.power(0.0)
    mount.guards = True
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(2.2)
    say(board.set_up() and board.switch_on() and board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "gripper"), 3.0) < 3.0, "mended, with the power off meanwhile, the gripper has its 48 V again")


def along_its_tube():
    """The hot tool has its 24 V from the power box, by a contact that the control board's watch holds shut."""
    def hot():
        arm, board = working("hotend")
        return arm, board, board.own.mount
    arm, board, mount = hot()
    mount.ring = False
    took = until(arm, lambda: not mount.tube, 1.0)
    until(arm, lambda: standing(arm))
    say(took < 0.02 and "lock ring is not shut" in board.why, f"the hotend's ring opens: its 24 V are gone after {1000 * took:.0f} ms, and the arm stands{why(board)}")
    arm.clock.run(0.2)
    mount.ring = True
    arm.clock.run(4.0)
    off = is_on(board) == ("off", "hotend") and not mount.tube
    again = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "hotend"), 3.0) < 3.0
    say(off and again and not mount.tries, "shut again, it stays without them until they are asked for, and the 48 V of the mount are never asked for")
    arm, board, mount = hot()
    board.stop()
    until(arm, lambda: board.state == "stopped")
    board.alive = False
    took, most = until(arm, lambda: not mount.tube, 6.0), TEXT["tube_power"]["heard"] / 1000
    say(most - 1.1 < took < most + 0.01, f"the leader hangs while the arm is off, and nobody asks for them any more: they are gone after {took:.1f} s, whatever it asked for last")
    arm, board, mount = hot()
    board.watch.alive = False
    took = until(arm, lambda: not mount.tube, 1.0)
    say(took < 0.007, f"the watch hangs: they are gone after {1000 * took:.0f} ms")
    arm, board, mount = hot()
    board.own["forearm board"].alive = False
    took = until(arm, lambda: not mount.tube, 6.0)
    say(took < most + 0.1, f"the forearm board says nothing any more, so nobody sees whether the ring is shut: they are gone after {took:.1f} s")
    arm, board, mount = hot()
    arm.box.lets_go()
    arm.clock.run(0.05)
    say(not mount.tube, "the emergency stop takes them away with its own contact")
    arm, board = up("hotend")
    arm.box.tube_in = False
    asked = board.ask("tool power", [1])
    arm.clock.run(2.5)
    waits = is_on(board)[0]
    arm.clock.run(2.0)
    failed, words = is_on(board)[0], board.link.tool_words
    arm.box.tube_in = True
    arm.clock.run(1.5)
    quiet = not board.own.mount.tube
    again = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "hotend"), 3.0) < 3.0
    say(asked and (waits, failed) == ("coming", "off") and "plug at the mast" in words and quiet and again, f"its plug at the mast is out: {words}. Plugged in, it gets them when it is asked for once more")
    arm, board, mount = hot()
    off = board.ask("tool power", [0])
    took = until(arm, lambda: is_on(board)[0] == "off", 1.0)
    say(off and took < 0.5 and not mount.tube, f"asked to go they go, and the arm knows it after {took:.2f} s")
    arm, board, mount = hot()
    board.stop()
    until(arm, lambda: board.state == "stopped")
    kept = mount.tube and board.set_up()
    until(arm, lambda: board.link.tool["state"] == "on", 5.0)
    board.link.leader.ask("switch on")                          # before the clamp was tried
    took = until(arm, lambda: board.link.watch.report["state"] == board.link.says["watch"].index("shut"), 1.0)
    arm.clock.run(0.02)
    gone = not mount.tube
    arm.clock.run(1.0)
    back = board.set_up() and until(arm, lambda: is_on(board) == ("on", "hotend"), 5.0)
    say(kept and took < 1.0 and gone and back < 5.0, f"the watch shuts the gates, whatever for: they are gone with them, and with the arm set up again they come back")


def their_contact_sticks():
    """In the power box, or on the control board. It harms nobody by itself: what the hotend heats with has two guards of its own. So nothing stops for it, but nothing is heated either."""
    for what, how in (("does not open any more", "contact"), ("stays shut while the watch's pin rests at high", "contact at high"), ("stays shut while the watch's pin rests at low", "contact at low")):
        arm, board = working("hotend")
        board.watch.broken.add(how)
        arm.clock.run(1.0)
        goes = board.tell().moves and board.state == "on"
        board.ask("tool power", [0])
        took = until(arm, lambda: board.link.tool["power"] == "unsafe", 3.0)
        words = board.link.tool_words
        board.ask("tool power", [1])
        arm.clock.run(2.0)
        still = board.link.tool["power"] == "unsafe"
        arm.box.tube_in = False
        until(arm, lambda: board.link.contact == "off", 3.0)
        pulled = board.link.contact == "off" and board.link.tool["state"] != "on"
        board.watch.broken.clear()
        arm.box.tube_in = True
        well = board.ask("tool power", [0]) and board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "hotend"), 3.0) < 3.0 and board.link.contact == "on"
        say(goes and took < 1.1 and still and pulled and well, f"the contact {what}: the arm goes on, and {took:.1f} s after the next \"off\" it is known; {words}. Mended, the hotend gets them again")


def the_switches_break():
    """What keeps the 48 V off open contacts behind the circuit's memory: two switches, and the part that empties the tool."""
    for name, breaks in (("the first of the two switches lets everything through", lambda mount: setattr(mount, "first_sticks", True)), ("the part that empties the tool is dead", lambda mount: setattr(mount, "empties", False))):
        arm, board = up("gripper")
        mount = board.own.mount
        well = board.ask("tool power", [1]) and until(arm, lambda: is_on(board)[0] == "on") < 1.0
        breaks(mount)
        arm.clock.run(0.5)
        goes_on_ = is_on(board)[0] == "on"
        board.ask("tool power", [0])
        took = until(arm, lambda: board.link.tool["power"] == "unsafe", 2.0)
        arm.clock.run(1.0)
        say(well and goes_on_ and took < 0.5 and not board.ask("tool power", [1]) and not mount.power, f"{name}: {took:.2f} s after the next \"off\" the forearm board knows it, and no tool gets them any more; {board.link.tool_words}")
    arm, board = up("gripper")
    arm.volts = 57.0
    board.own.power(57.0)
    asked = board.ask("tool power", [1])
    arm.clock.run(0.5)
    waits = not board.own.mount.power
    board.own.power(48.0)
    say(asked and waits and until(arm, lambda: is_on(board)[0] == "on", 1.0) < 1.0, "asked for while the line stands at 57 V, as when a joint brakes hard, they come once that is over")


def put_on_during_a_try():
    from own_boards import POWER
    arm, board = up("gripper")
    mount, one, hit = board.own.mount, board.own["forearm board"], []

    def switch(on):
        if on and mount.name is None:                           # after the program has read the wire, before its pulse
            hit.append(arm.clock.now)
            mount.put_on("gripper")
        mount.switch(on)
    one._keep_too = POWER(switch)
    one._does(0, 0)
    arm.clock.run(0.1)
    mount.put_on(None)
    until(arm, lambda: hit, 3.0)
    arm.clock.run(1.0)
    left_off = not mount.power and is_on(board) == ("doubt", None) and board.link.tool["power"] == "off"        # it can only come so when the ring's switch is stuck
    mount.ring = False
    arm.clock.run(0.16)
    mount.ring = True
    arm.clock.run(0.2)
    good = board.ask("tool power", [1]) and until(arm, lambda: is_on(board) == ("on", "gripper"), 3.0) < 3.0
    say(len(hit) == 1 and left_off and good, f"a tool is put on in the very millisecond of a try: the circuit is not taken for broken, the 48 V stay off until its ring was opened once and it is asked for{'' if good else ': ' + board.link.tool_words}")


CHECKS = (along_its_tube, their_contact_sticks, the_switches_break, put_on_by_hand, wrong_tools, says_who_it_is, worn_contact, creeps_past, ring_switch_sticks, job_waits_for_its_tool, job_does_not_trust_a_switch_out_of_place, comes_loose, volts_dip, misread_and_unseen, leaves_the_others_alone, works_like_the_others, a_short, asked_at_once, an_old_wish, the_circuit_breaks, measures_nothing, misread_after_writing, new_program_for_the_tool, tries_the_circuit, put_on_during_a_try)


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
    with side_by_side(4) as pool:
        for lines in pool.map(found, range(len(CHECKS))):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
