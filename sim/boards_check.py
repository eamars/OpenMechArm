"""Do our own boards say what they feel, do they keep in step, and does the arm stop as it should when one of them calls out or falls silent?

Run:  python sim/boards_check.py        one line for each check; about half a minute

The boards run their own firmware (Firmware/t-board, with Firmware/shared), the control board and the computer theirs; line, sensors and arm are the simulator's
(sim/own_boards.py). What is said on the line: arm/buses.toml, "own". What it is all for: docs/developments_plans/ADR-002-software_stack, 3.
"""

from __future__ import annotations

import ctypes
import math
import struct
import sys

import mujoco
import numpy as np

from bus_arm import Arm, arm_model
from can_bus import Frame
from bus_check import HOME, eased, ready, standing, swing, until
from new_program import NewProgram
import own_boards
import traced
from control_board import Board, build, buses, link
from watch_check import goes_wrong
from workers import side_by_side

TEXT = buses.load()
OWN, NAMES = TEXT["own"], [b["name"] for b in TEXT["board"] if b["kind"] != "tool"]
ALL_THERE = ["there"] * len(NAMES)
LOOKS = {look["name"]: tuple(look["colour"]) for look in TEXT["look"]}
FAR = np.array([0.0, -60.0, -60.0, 0.0, 30.0, 0.0])             # reaching out, the tool face 0.48 m from J1's axis
said = []


def say(good, line):
    said.append((bool(good), line))


def swinging(when=1.7):
    arm, board, good = ready()
    assert good and board.switch_on(), board.why
    board.follow(swing)
    arm.clock.run(when)
    return arm, board


def states(board):
    return [board.link.boards.get(n, {}).get("state") for n in NAMES]


def why(board):
    return f"; the board: {board.why}" if board.why else ""


def goes_without(board):
    """Whether the arm can be switched on, and as it should: without one of the two boards that tell where the shoulder stands only weak, by a person's own command."""
    told = all(s == "there" for s in states(board)[1:3])
    return board.switch_on() if told else not board.switch_on() and board.state == "ready" and board.switch_on(weak=True)


def beside_the_path(arm):
    """Degrees between where the arm stands and the nearest point of its path."""
    return min(np.abs(arm.angles() - swing(t)).max() for t in np.arange(0.0, 6.0, 0.001))


# ---- what they say
def what_they_feel():
    arm, board, _ = ready()
    took = until(arm, lambda: states(board) == ALL_THERE)
    say(states(board) == ALL_THERE and took < 0.2, "each T board knows by the resistor in its plug where it is, and all of them and the forearm board are there when the joints are set up")
    felt, samples, syncs, line = {}, {n: [] for n in NAMES}, {}, board.own.line
    for b in board.own.all:
        def feels(b=b, truly=b.feels):
            samples[b.name].append((arm.clock.now, truly()))
            return samples[b.name][-1][1]
        b.feels = feels
    line.watch.append(lambda now, who, f: syncs.setdefault(board.tell().cycle, now) if f.id == 0x080 else None)
    board.switch_on()
    board.follow(swing)
    used, began = line.used, arm.clock.now
    for _ in range(3000):
        arm.clock.run(0.002)
        if board.link.felt:
            felt[board.link.felt["cycle"]] = board.link.felt
    share, off, fastest = (line.used - used) / (arm.clock.now - began), 0.0, 0.0
    looked = [f for c, f in sorted(felt.items()) if c in syncs][2:]
    for f in looked:
        for b, name in enumerate(NAMES):
            last = [v for t, v in samples[name] if syncs[f["cycle"]] - OWN["mean"] * 0.002 < t <= syncs[f["cycle"]]]
            true = np.concatenate([np.mean([v[0] for v in last], axis=0) / OWN["turn"], np.mean([v[1] for v in last], axis=0) / OWN["push"] * 1000])
            off = max(off, np.abs(np.array(f["felt"][6 * b:6 * b + 6]) - true).max())
            fastest = max(fastest, np.abs(true[:3] * OWN["turn"]).max())
    say(all(f["have"] == 2 ** len(NAMES) - 1 for f in looked) and len(looked) > 700 and off < 1.6,
        f"in 6 s of swinging the computer has {len(looked)} values of each motion sensor, none missing, up to {fastest:.0f} degrees a second, each with the cycle it belongs to: {off:.1f} counts off at most")
    say(board.state == "on" and not board.why, f"none of them takes the swing for a knock{why(board)}")
    say(share <= buses.own_busy(TEXT), f"their line was busy {share * 100:.0f} % of the time; arm/buses.py says at most {buses.own_busy(TEXT) * 100:.0f}")
    now = board.tell()
    say(not now.strangers and not now.left_out, "none says what nobody knows, and no round was left out")
    one = board.own[NAMES[1]]
    one.warm = [47.0, 25.0]
    arm.clock.run(0.7)
    heard, runs = board.link.boards[NAMES[1]], one.fan
    one.warm = [43.0, 25.0]
    arm.clock.run(0.1)
    still, one.warm = one.fan, [41.0, 25.0]
    arm.clock.run(0.1)
    say(heard["warm"] == [470, 250] and heard["volts"] == 4800 and runs and still and not one.fan, "warmth and volts reach the computer; the fan runs from 45 °C on, and until it is 3 degrees cooler")


def leans_over():
    arm, board, _ = ready()
    arm.model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT        # the bench would be in the way: not looked at here
    board.switch_on()
    board.follow(lambda t: HOME + np.array([0, 1.0, 0, 0, 0, 0]) * min(88.0, 0.8 * board.about[1]["speed_limit"] * eased(t - 0.2)))
    until(arm, lambda: arm.angles()[1] > HOME[1] + 85, 3.0)
    say(board.state == "on" and arm.angles()[1] > HOME[1] + 85, f"the upper arm leans over by {arm.angles()[1] - HOME[1]:.0f} degrees: that gravity comes from elsewhere is no knock{why(board)}")


def in_step():
    arm, board = swinging(0.5)
    first = {}
    say(board.ask("pictures", [1]), "the cameras are asked for a picture on every beat")
    chance = np.random.default_rng(5)
    for spoilt in (0.0, 0.1):
        board.own.line.disturb = lambda frame, share=spoilt: chance.random() < share
        for b in board.own.all:
            b.pictures.clear()
        arm.clock.run(4.0)
        shots = [np.array(b.pictures) for b in board.own.all]
        same = len({len(s) for s in shots}) == 1
        apart = max(np.ptp(s) for s in zip(*shots)) if same else np.inf
        # late against an even beat: the earliest pulse shows where it lies
        late = [s - s[0] - 0.04 * np.round((s - s[0]) / 0.04) for s in shots]
        late = max(np.ptp(x) for x in late)
        first[spoilt] = (same and abs(len(shots[0]) - 100) <= 1 and apart < 1e-6 and late < (0.0003 if not spoilt else 0.0006), len(shots[0]), late)
    say(first[0.0][0], f"in 4 s each camera takes {first[0.0][1]} pictures, all at the same instant, {first[0.0][2] * 1000:.2f} ms off an even beat at most")
    say(first[0.1][0] and board.state == "on", f"with one frame in ten disturbed {first[0.1][1]} as well, {first[0.1][2] * 1000:.2f} ms off at most{why(board)}")
    board.own.line.disturb = lambda frame: False
    board.ask("pictures", [3])
    arm.clock.run(0.1)
    for b in board.own.all:
        b.pictures.clear()
    arm.clock.run(2.4)
    third = [len(b.pictures) for b in board.own.all]
    board.ask("pictures", [0])
    arm.clock.run(0.1)
    for b in board.own.all:
        b.pictures.clear()
    arm.clock.run(0.5)
    say(third == [20] * len(NAMES) and not any(b.pictures for b in board.own.all), f"on every third beat, {third[0]} in 2.4 s; and none when they are asked for none")


def lights():
    arm = Arm(start=HOME)
    board = Board(arm)
    seen = lambda: {b.lights[:3] for b in board.own.all}
    is_ = lambda name: seen() == {LOOKS[name]}
    arm.power(48.0)
    arm.clock.run(1.0)
    before = is_("rests")
    arm.clock.run(1.2)
    all_seen = set()
    arm.clock.every(0.002, lambda: all_seen.update(b.lights[:3] for b in board.own.all))
    board.own.all[1]._does(0, 0)                                # this one starts anew, a while after the others
    arm.clock.run(0.2)
    board.set_up()
    arm.clock.run(1.0)
    rests, bright = is_("rests") and all_seen == {LOOKS["rests"]}, []
    for _ in range(1000):
        arm.clock.run(0.002)
        bright.append([b.lights[3] for b in board.own.all])
    bright = np.array(bright)
    say(before and rests and np.ptp(bright[:, 0]) >= 4 and np.ptp(bright, axis=1).max() <= 1, "lights: they breathe white from the first moment, all together, also while the gates are tried")
    say(bright.max() <= 15 * OWN["bright"] / 100 + 0.5, f"and take {bright.max() / 31 * 20:.0f} mA a colour at most; 10 are allowed")
    board.switch_on()
    arm.clock.run(0.1)
    stands = is_("stands")
    board.follow(swing)
    arm.clock.run(1.0)
    moves = is_("moves")
    board.stop()
    arm.clock.run(1.0)
    waits = is_("waits")
    board.set_up() and board.switch_on()
    board.follow(lambda t: HOME + swing(t) - swing(0))
    arm.clock.run(1.0)
    arm.joints[3].fail("E123")
    arm.clock.run(1.0)
    say(stands and moves and waits and is_("fault"), "steady white while it may move any moment, blue while it moves, orange when it was asked to stop, red after a fault")
    board.alive = False
    board.watch.alive = False
    arm.clock.run(0.2)
    not_yet = is_("fault")
    arm.clock.run(0.2)
    alone, beats = is_("alone"), [len(b.beats) for b in board.own.all]
    arm.clock.run(0.5)
    say(not_yet and alone and beats == [len(b.beats) for b in board.own.all], "the control board hangs: after 0.3 s they say so by themselves")


# ---- when something is wrong with one of them
def falls_silent():
    def dies(board, k):
        board.own[NAMES[k]].alive = False

    def cut(board, behind):
        board.own.line.cut(behind)
    for name, breaks, about, mends in (*((f"the {n} stops", lambda b, k=k: dies(b, k), n, lambda b, k=k: setattr(b.own[NAMES[k]], "alive", True)) for k, n in enumerate(NAMES)),
                                       ("their line breaks behind the control board", lambda b: cut(b, "controller"), "", lambda b: b.own.line.mend()),
                                       ("it breaks behind the first of them", lambda b: cut(b, NAMES[0]), "", lambda b: b.own.line.mend())):
        arm, board = swinging()
        breaks(board)
        took = until(arm, lambda: standing(arm))
        arm.clock.run(0.02)
        beside, words = beside_the_path(arm), board.why
        good = took < 1.2 and beside < 0.05 and not any(m.fell for m in arm.motors) and about in words and words.endswith("does not answer any more") and (about or NAMES[0] not in words)
        if "control board" in name:
            good = took < 1.2 and beside < 0.05 and words.startswith("nothing gets through on CAN C")
        without = board.set_up() and goes_without(board) and not board.why
        weak = ", weak and only if a person asks for that," if "silent" in states(board)[1:3] else ""
        arm.clock.run(0.5)
        without = without and board.state == "on" and "silent" in states(board)
        mends(board)
        arm.clock.run(0.5)
        say(good and without and states(board) == ALL_THERE and board.state == "on",
            f"{name}: the arm comes to a stand on its path, {beside:.3f} degrees beside it, and is on its brakes after {took:.2f} s; {words}. Set up again it goes without{weak} and has it back when it answers")
    arm, board = swinging()
    board.own[NAMES[1]]._does(0, 0)
    until(arm, lambda: standing(arm))
    arm.clock.run(0.5)
    say(standing(arm) and board.why.startswith(f"the {NAMES[1]} does not") and states(board) == ALL_THERE, f"one starts anew while the arm moves: the arm comes to a stand as well, and the board is there again{why(board)}")


def dead_line():
    """A wire of a line touches 48 V: nothing gets through whole. Whoever goes on sending then burns its CAN part."""
    for name in ("CAN A", "CAN C"):
        arm, board = swinging()
        line = next(x for x in board.lines if x.name == name)
        ours = [board.ports[board.names.index(name)], *(b.port for b in board.own.all if b.port.line is line)]
        line.disturb = lambda frame: True
        arm.clock.run(0.15)
        spoke = [p.speaks for p in ours]
        arm.clock.run(3.0)
        share = max(p.speaks - was for p, was in zip(ours, spoke)) / 3.0
        words, dead, stood = board.why, board.link.dead_lines, standing(arm)
        good = board.set_up()
        arm.clock.run(1.2)
        goes = not good and name in board.why if name == "CAN A" else good and board.link.dead_lines == ["CAN C"]
        line.disturb = lambda frame: False
        arm.clock.run(2.1)
        back = not board.link.dead_lines and board.set_up() and board.switch_on() and states(board) == ALL_THERE
        say(stood and words.startswith(f"nothing gets through on {name}") and share < 0.0055, f"a wire of {name} touches 48 V: the arm stands, and after 0.15 s each of ours there sends {share * 1000:.0f} ms in a second at most; {words}")
        say((name == "CAN A" or dead == [name]) and goes and back, f"the computer knows which line it is; {'the arm is not set up' if name == 'CAN A' else 'the arm can be set up without it'}, and mended the line comes back by itself{why(board)}")
    arm, board = swinging()
    line = board.own.line
    line.held = True
    arm.clock.run(1.5)
    told, stood = board.link.dead_lines, standing(arm)
    line.held = False
    line.wake()
    arm.clock.run(2.1)
    say(told == ["CAN C"] and stood and board.why.startswith("nothing gets through on CAN C") and not board.link.dead_lines, "a wire holds the line at one level, so that nobody can even begin: the computer is told so, and that it is over")
    arm, board = swinging()
    line, port = board.own.line, board.ports[board.names.index("CAN C")]
    line.disturb = lambda frame: frame.id in (0x000, 0x080, 0x201, 0x301, 0x77F) or frame.id & 0x780 == 0x600       # all that the control board says
    arm.clock.run(1.5)
    spoke = port.speaks
    arm.clock.run(4.0)
    say((port.speaks - spoke) / 4.0 < 0.12, f"it hears the others, and none of its own gets through: the control board sends {(port.speaks - spoke) / 4.0 * 100:.0f} % of the time at most")
    arm, board = swinging()
    line, chance = board.own.line, np.random.default_rng(5)
    line.disturb = lambda frame: chance.random() < 0.7
    arm.clock.run(1.0)
    spoke = [b.port.speaks for b in board.own.all]
    arm.clock.run(4.0)
    share = max(b.port.speaks - was for b, was in zip(board.own.all, spoke)) / 4.0
    say(share < 0.03 and standing(arm), f"seven of ten frames are broken there, by a wire that touches now and then: our boards send {share * 1000:.0f} ms in a second at most")
    arm, board = swinging(0.3)
    line, last = board.own.line, board.own.all[-1].port
    other = line.join("somebody", lambda f: None)
    board.own.line.ports.insert(0, line.ports.pop())
    gone, spoke = [], arm.clock.now
    arm.clock.every(0.0002, lambda: other.waiting or other.send(Frame(0x085, bytes(8))))        # more urgent than any board's
    arm.clock.every(0.01, lambda: gone.extend(board.link.dead_lines))
    said, tries = last.said, last.tries
    arm.clock.run(3.0)
    say(not gone and board.state == "on" and last.tries - said > 0 and last.tries - tries > 2 * (last.said - said),
        f"a line full of more urgent frames: the forearm board has to let others go first {(last.tries - tries) / (last.said - said):.0f} times for each frame of its own, and is not silent for that{why(board)}")


def not_ours():
    arm = Arm(start=HOME)
    board = Board(arm)
    old, lost, kinds = board.own[NAMES[0]], board.own[NAMES[2]], set()
    board.own.line.watch.append(lambda now, who, f: who == old.name and kinds.add(f.id & 0x780))
    send = old._send
    old._send = lambda line, cob, size, data: send(line, cob, size, (type(data.contents) * 8)(*bytes(data[:4]), 1, 2, 3, 4)) if cob & 0x780 == 0x580 else send(line, cob, size, data)
    old._keep = (type(old._keep[0])(old._send), *old._keep[1:])
    lost.ohms = 1_000_000
    arm.power(48.0)
    arm.clock.run(2.2)
    good = board.set_up() and goes_without(board)
    board.follow(swing)
    arm.clock.run(1.0)
    say(good and board.state == "on" and states(board) == ["other", "there", "silent", "there"] and board.link.felt["have"] == 0b1010 and kinds == {0x700, 0x580} and not lost.port.said and lost.lights[:3] in (LOOKS["fault"], (0, 0, 0)),
        f"one with older firmware is not started, one without a resistor says nothing on the line and blinks red: the computer is told ({', '.join(states(board))}), and a person can have the arm go without them, weak{why(board)}")
    arm = Arm(start=HOME)
    board = Board(arm)
    loose = board.own[NAMES[2]]
    truly = loose._reads_plug
    loose._reads_plug = lambda: truly() if arm.clock.now < loose.since + 0.105 else 1336      # as at J2
    arm.power(48.0)
    arm.clock.run(0.5)
    say(not loose.port.said and board.own[NAMES[1]].port.said and loose.lights[:3] in (LOOKS["fault"], (0, 0, 0)), "one whose plug sits badly, and reads as two different ones, says nothing on the line and blinks red")
    arm = Arm(start=HOME)
    board = Board(arm)
    late, never = board.own[NAMES[1]], board.own[NAMES[2]]
    late.eight = never.eight = False
    arm.power(48.0)
    arm.clock.run(0.5)
    early, late.eight = late.port.said, True
    arm.clock.run(1.7)
    board.set_up()
    say(not early and states(board)[1] == "there", "one whose measuring part is silent at first waits, and takes its place once its plug is read")
    arm.clock.run(0.3)
    say(not never.port.said and never.lights[:3] in (LOOKS["fault"], (0, 0, 0)), "one whose measuring part stays silent cannot know where it is: after 2 s it blinks red, and says nothing on the line")
    arm = Arm(start=HOME)
    board = Board(arm, boards=False)
    arm.power(48.0)
    arm.clock.run(2.2)
    good = board.set_up() and not board.switch_on() and board.switch_on(weak=True)
    board.follow(swing)
    arm.clock.run(1.0)
    say(good and board.state == "on" and board.tell().moves, f"with none of them on the line a person can switch the arm on, weak, and it goes{why(board)}")


def too_hot():
    arm, board = swinging()
    board.own[NAMES[2]].warm = [25.0, 71.5]
    took = until(arm, lambda: standing(arm))
    arm.clock.run(0.02)
    beside, words = beside_the_path(arm), board.why
    stays = board.set_up() and not board.switch_on() and standing(arm) and "too hot" in board.why
    board.own[NAMES[2]].warm = [25.0, 60.0]
    arm.clock.run(0.1)
    cool = board.set_up() and board.switch_on()
    arm.clock.run(0.3)
    say(took < 1.2 and beside < 0.05 and words.startswith(f"the {NAMES[2]} is too hot") and stays and cool and board.state == "on",
        f"71.5 °C at a board: the arm comes to a stand on its path and is on its brakes after {took:.2f} s; {words}. Until it is cooler it cannot be switched on")


def loses_a_sensor():
    arm, board = swinging()
    one = board.own[NAMES[1]]
    one.warm = [25.0, None]
    took = until(arm, lambda: standing(arm))
    arm.clock.run(0.02)
    beside, words, told = beside_the_path(arm), board.why, board.link.boards[NAMES[1]]["warm"]
    say(took < 1.2 and beside < 0.05 and words.startswith(f"the {NAMES[1]} cannot tell") and told == [250, None] and one.fan, f"a temperature sensor's wire breaks: the arm comes to a stand on its path; {words}. Its fan runs")
    good = board.set_up() and board.switch_on()
    arm.clock.run(0.3)
    say(good and board.state == "on", f"set up again it goes without that sensor{why(board)}")


def post(softness):
    return f'<body name="post" pos="0.36 0.30 0.30"><geom name="post" type="cylinder" size="0.02 0.2" solref="{softness} 1" priority="1"/></body>'


def runs_into(softness, deaf=False):
    """The arm turns round J1 with a hand's width of post in its way."""
    arm = Arm(start=FAR, world=post(softness))
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    board.follow(lambda t: FAR + np.array([1.0, 0, 0, 0, 0, 0]) * 0.8 * board.about[0]["speed_limit"] * eased(t - 0.2, 0.2))
    until(arm, lambda: arm.hit)
    if deaf:
        goes_wrong(board, "does not stop")
    hit, arm.met = arm.clock.now, arm.angles()[0]
    told = until(arm, lambda: board.link.report["why"])
    until(arm, lambda: standing(arm))
    stood = arm.clock.now - hit
    arm.clock.run(0.02)
    return arm, board, told, stood


def touches():
    """The same post, as hard, reached on purpose and slowly."""
    begins = FAR.copy()
    begins[0] = runs_into(0.002)[0].met - 0.6
    arm = Arm(start=begins, world=post(0.002))
    board, turns = Board(arm), np.degrees(OWN["touch"] / (1000 * np.hypot(0.36, 0.30)))         # degrees a second
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    board.follow(lambda t: begins + np.array([turns, 0, 0, 0, 0, 0]) * min(max(0.0, t - 0.2), 0.8 / turns), seconds=0.4 + 0.8 / turns)
    until(arm, lambda: arm.hit, 3.0)
    arm.clock.run(0.5)
    say(arm.hit and board.state == "on" and not board.why, f"the arm touches it on purpose, at {OWN['touch']:.0f} mm/s: that is no knock{why(board)}")


def something_is_hit():
    for softness, what in ((0.002, "a hard post"), (0.02, "a post that gives")):
        arm, board, told, stood = runs_into(softness)
        say("felt a knock" in board.why and told < 0.02 and stood < 0.6 and not any(m.fell for m in arm.motors), f"the arm runs into {what}: the control board stops it {told * 1000:.0f} ms later, it stands after {stood:.2f} s; {board.why}")
    say(board.set_up() and board.switch_on(), f"it can be switched on again at once{why(board)}")
    one = board.own[NAMES[1]]

    def struck():
        one.hit = np.array([3.0, 0.0, 0.0])
        arm.clock.run(0.004)
        one.hit = np.zeros(3)
        arm.clock.run(0.05)
        return board.link.boards[NAMES[1]]["alarm"] == TEXT["alarm"]["knock"]
    felt = struck()
    arm.clock.run(0.5)
    stays = board.state == "on"
    board.stop()
    until(arm, lambda: board.state == "stopped")
    ready_again = board.set_up()
    board.link.ask("switch on")
    until(arm, lambda: board.state == "switching on")
    for _ in range(4):                                          # brakes open one after the other
        felt = struck() and felt
        arm.clock.run(0.2)
    arm.clock.run(1.0)
    say(felt and stays and ready_again and board.state == "on", f"a knock while it stands does not switch it off, nor do the brakes that open keep it from being switched on{why(board)}")
    arm, board, told, stood = runs_into(0.002, deaf=True)
    say(standing(arm) and stood < 0.75 and "knock" in board.why, f"the leader drives on all the same: the watch shuts the gates, and the arm stands {stood:.2f} s after the hit; {board.why}")


# ---- the 48 V in the plug that is meant for them
SHAKES, FAN = 0.035, 0.02       # A by which what a board measures may change by itself from before to after, at most: the sensor's noise, each time in the mean over 0.3 s; and the board's own
#                                 fan, should it stop just then (Hardware/boards/t-board/README.md, "What the firmware has to keep")


def drives_on(arm, board, shift=lambda b: 0.0):
    """Stopped, set up and switched on. shift(board) = A by which its sensor goes off meanwhile. Whether that went well, and what a person is told to look at."""
    if board.state != "ready":
        board.stop()
        until(arm, lambda: board.state == "stopped")
    good = board.state == "ready" or board.set_up()
    arm.clock.run(0.6)
    good = board.switch_on() and good
    for b in board.own.all:
        b.zero += shift(b)
    arm.clock.run(1.0)
    return good and board.state == "on", board.link.look_at


def names_only(told, name):
    return [n for n in NAMES if n in told] == [name]


def amps_add_up():
    arm, board, _ = ready()
    good, told = drives_on(arm, board)
    boards = board.own.all
    for b in boards:
        b.zero = 0.0
    arm.clock.run(0.6)
    amps = [board.link.boards[n]["amps"] / 100 for n in NAMES]
    for k in range(3):
        one = (board.own.joint_takes(k) + own_boards.ITSELF) / board.own.volts
        say(abs(amps[k] - amps[k + 1] - one) < 0.03, f"the {NAMES[k]} measures {amps[k]:.2f} A, the board after it {amps[k + 1]:.2f}: the difference is what {arm.about[k]['name']} and the board take, {one:.2f}")
    say(good and not told, f"all wired right: nobody is told to look at anything{': ' + told if told else ''}")


def in_a_wrong_plug():
    for k in range(1, 3):
        arm, board, _ = ready()
        one, seen = board.own[NAMES[k]], []
        for wire, words in (("next board", "the plug that goes on to the next board in its \"48 V in\""), ("its joint", "its joint's plug in its \"48 V in\""), (None, "the part that measures its amps dead")):
            one.on_in, one.measures = wire or "48 V", wire is not None
            good, told = drives_on(arm, board)
            say(good and names_only(told, one.name), f"the {one.name}, {words}: the drives go on all the same, and that board is named{'' if names_only(told, one.name) else ': ' + (told or 'not')}")
            seen.append(told)
        board.follow(swing)
        arm.clock.run(1.7)
        goes = board.state == "on" and board.tell().moves and board.link.look_at == seen[-1]
        one.on_in, one.measures = "48 V", True
        good, told = drives_on(arm, board)
        say(goes and good and not told, f"the arm moves meanwhile as ever. Put right, the next time the drives go on nothing is said any more{': ' + told if told else ''}")
        if k == 1:
            first = seen[0]
    say('in "48 V in"' in first, f"in words: {first}")
    arm, board, _ = ready()
    one = board.own[NAMES[0]]
    for wire, words in (("next board", "the plug that goes on to the next board in its \"48 V in\""), ("its joint", "its joint's plug in its \"48 V in\""), (None, "the part that measures its amps dead")):
        one.on_in, one.measures = wire or "48 V", wire is not None
        started = board.switch_on()
        say(not started and board.state == "ready" and "48 V in" in board.why, f"the {one.name}, {words}: it does not see the clamp's trial either, and the arm does not switch on{'' if started else ': ' + board.why}")
    one.on_in, one.measures = "48 V", True
    good, told = drives_on(arm, board)
    say(good and not told, f"put right, the drives go on{': ' + told if told else ''}")


def in_a_joints_plug():
    """The forearm board. The trunk in the plug of a joint: the 48 V come in past the sensor, and the wrist and the tool are fed all the same."""
    seen = []
    for wire, words in (("nothing", "the trunk in a joint's plug"), (None, "the part that measures its amps dead")):
        arm, board, _ = ready()
        one = board.own[NAMES[3]]
        one.on_in, one.measures = wire or "48 V", wire is not None
        good, told = drives_on(arm, board)
        seen.append(told)
        board.follow(swing)
        arm.clock.run(1.7)
        goes = board.state == "on" and board.tell().moves and board.link.look_at == told
        one.on_in, one.measures = "48 V", True
        put_right, unsaid = drives_on(arm, board)
        say(good and names_only(told, one.name) and goes and put_right and not unsaid,
            f"the {one.name}, {words}: the drives go on, the arm moves as ever, and that board alone is named{'' if names_only(told, one.name) else ': ' + (told or 'not')}. Put right, nothing is said any more")
    say("trunk's plug" in seen[0], f"in words: {seen[0]}")


def with_the_worst_sensor():
    """The joints take no more with their drives on than the pages count on at the least, and what each board measures goes off by the most, the bad way."""
    was, own_boards.COPPER = own_boards.COPPER, [0.0] * 6
    arm, board, _ = ready()
    good, told = drives_on(arm, board, lambda b: -SHAKES - FAN)
    say(good and not told, f"the sensors at their worst and the fans just stopped, all wired right: nothing is said{': ' + told if told else ''}")
    for wire in ("next board", "its joint"):
        for b in board.own.all[1:3]:
            b.on_in = wire
        board.own.all[3].on_in = "nothing"
        good, told = drives_on(arm, board, lambda b: SHAKES)
        named = [n for n in NAMES if n in told]
        say(good and named == NAMES[1:], f"the same with the plug of {'the next board' if wire == 'next board' else 'its joint'} in \"48 V in\" at J2 and J3, and the trunk in a joint's at the forearm board: all three are named"
            f"{'' if named == NAMES[1:] else '. NOT: only ' + (', '.join(named) or 'none')}")
    own_boards.COPPER = was


def tool_goes_off():
    """A tool with its 48 V takes more than the joints do. When it goes off as the drives go on, a board that is wired right measures less than before."""
    def fell(program=None):
        was = link._Rises._is
        link._Rises._is = program or was
        arm = Arm(start=HOME)
        board = Board(arm, tool="gripper")
        arm.power(48.0)
        arm.clock.run(2.2)
        good = board.set_up() and board.ask("tool power", [1])
        until(arm, lambda: board.own.mount.power, 3.0)
        own_boards.TOOL, takes = 2.4, own_boards.TOOL           # A: a gripper that presses
        arm.clock.run(0.6)
        good = board.switch_on() and good
        own_boards.TOOL = takes
        arm.clock.run(1.0)
        link._Rises._is = was
        return good, board.link.look_at
    good, told = fell()
    say(good and not told, f"a gripper that presses and lets go as the drives go on: nothing is said, as nobody can tell then{': ' + told if told else ''}")
    good, told = fell(lambda its: "off" if its.link.state in link.OFF else "on" if its.link.state == "on" else None)
    say(good and "T board at J1" in told, "planted: a program that does not ask whether the tool had its 48 V takes that for a wrong plug, and the check sees it")


def goes_out():
    arm, board, _ = ready()
    board.own[NAMES[1]].on_in = "next board"
    good, told = drives_on(arm, board)
    arm.power(0.0)
    arm.clock.run(1.0)
    say(good and names_only(told, NAMES[1]) and not board.link.look_at, "the 48 V go off: nothing is said any more, as somebody may be putting it right")


# ---- a new program for a board
def goes_on(arm, board):
    """Whether all boards are there and the arm works."""
    return until(arm, lambda: states(board) == ALL_THERE, 1.0) < 1.0 and board.switch_on()


def new_program_is_kept():
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    old = b.program
    said_yes = b.takes()
    new = b.trial
    arm.clock.run(5.0)
    runs = b.trial is new and states(board) == ALL_THERE
    arm.clock.run(8.0)
    kept = b.program is new and b.trial is None
    again = b.restarts
    arm.clock.run(10.0)
    say(said_yes and runs and kept and b.restarts == again and goes_on(arm, board), f"a new program for {b.name}: started on trial, good for {TEXT['program']['good_after'] / 1000:.0f} s, kept, and the arm goes on{why(board)}")
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    b.takes()
    new = b.trial
    until(arm, lambda: b.program is new, 15.0)
    arm.power(0.0)
    arm.clock.run(1.0)
    arm.power(48.0)
    arm.clock.run(3.0)
    say(b.program is new and b.trial is None and b.runs and states(board) == ALL_THERE, "the power goes after that: it is still the new one that starts")


def bad_programs_go_back():
    """All four boards get a bad one at the same time, each another kind of bad."""
    for bad in (({"hangs": 0}, "does not start"), ({"hangs": 3.0}, "hangs after 3 s"), ({"deaf": True}, "hears nothing"), ({"silent": True}, "says nothing")), \
               (({"restarts": 0.05}, "starts anew before it has said who it is"), ({"restarts": 6.0}, "starts anew after 6 s"), ({"other_text": True}, "was made from another arm/buses.toml"), ({"hangs": 9.9}, "hangs after 9.9 s")):
        arm, board, _ = ready()
        before = [b.program for b in board.own.all]
        tried = [b.takes(**how) for b, (how, _) in zip(board.own.all, bad)]
        arm.clock.run(12.0)
        still = [b.trial is not None for b in board.own.all]
        arm.clock.run(6.0)
        back = [b.program is was and b.trial is None and b.runs for b, was in zip(board.own.all, before)]
        works = goes_on(arm, board)
        for good, b, (_, what) in zip(back, board.own.all, bad):
            say(all(tried) and good and works, f"{b.name} gets a program that {what}: the old one is back within {own_boards.TRIAL:.0f} s, and the arm goes on{why(board)}")


def sends(board, b, program, kind=None):
    """As the arm's computer does it, with the bytes that stand for the program."""
    board.link.renew(b.name, NewProgram(kind or b.kind, 0, program.bytes))


def ends(arm, board, most=40.0):
    """Until a new program is there or is not coming; how long that took."""
    until(arm, lambda: board.link.renewing not in ("none", "begins", "comes", "whole", "tried"), most)
    return board.link.renewing


def comes_over_the_line():
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    new, began, said = b.new(), arm.clock.now, []
    arm.clock.every(0.01, lambda: board.link.renewing in said or said.append(board.link.renewing))
    sends(board, b, new)
    until(arm, lambda: b.trial is new, 20.0)
    took = arm.clock.now - began
    end, whole = ends(arm, board), arm.clock.now - began
    went = [s for s in [*said, end] if s not in ("none", "begins", "whole")]
    says = lambda: board.link.boards[b.name]["program"]
    until(arm, lambda: says() == new.which, 2.0)
    old, second, named, tried = b.program, b.new(hangs=8.0), [says()], []
    arm.clock.every(0.01, lambda: tried.append(says()))
    sends(board, b, second)
    again = ends(arm, board)
    until(arm, lambda: says() == old.which, 2.0)
    say(again == "went back" and b.program is old, f"another one right after it, which hangs after 8 s: {again}, and the first one runs again")
    say(named == [new.which] and second.which in tried and says() == old.which and len({board.link.boards[n]["program"] for n in NAMES}) == len(NAMES), "each board says which program it runs: the new one from the start of its trial, and the old one again after that")
    say(end == "kept" and old is new and took < 8 and went == ["comes", "tried", "kept"] and goes_on(arm, board), f"a new program of {len(new.bytes) // 1024} KB goes over the line to {b.name} in {took:.1f} s, is tried and kept, {arm.clock.now - began:.0f} s in all, and the arm goes on{why(board)}")


def lost_on_the_way():
    arm, board, _ = ready()
    b, chance, lost = board.own[NAMES[-1]], np.random.default_rng(5), [0]
    hears = b._hear

    def some(frame):
        if frame.id & 0x780 == TEXT["program"]["part"] and chance.random() < 0.03:
            lost[0] += 1
        else:
            hears(frame)
    b.port.hear = some
    spoilt = lambda data: bytes([data[0] ^ 1, *data[1:]]) if chance.random() < 0.05 else data
    board.spoils = spoilt
    new = b.new()
    sends(board, b, new)
    until(arm, lambda: b.trial is new, 40.0)
    board.spoils = None
    say(b.trial is new and lost[0] > 20, f"{lost[0]} of its parts are lost on the boards' line and one message in twenty to and from the computer: the {b.name} has all of it at the end")
    arm, board, _ = ready()
    b, was = board.own[NAMES[0]], own_boards.EMPTIES
    own_boards.EMPTIES = 0.4
    began, new = arm.clock.now, b.new()
    sends(board, b, new)
    end = ends(arm, board)
    own_boards.EMPTIES = was
    say(end == "kept" and b.program is new, f"a flash that takes 0.4 s to empty 4 KB, the worst its maker allows: it is there and kept after {arm.clock.now - began:.0f} s")


def not_its_own():
    arm, board, _ = ready()
    b, forearm, seen = board.own[NAMES[0]], board.own[NAMES[-1]], []
    for one, other in ((b, forearm), (forearm, b)):
        sends(board, one, other.new(), other.kind)
        seen.append(ends(arm, board))
    wrong = NewProgram(b.kind, 0, b.new().bytes)
    wrong.check ^= 1
    board.link.renew(b.name, wrong)
    end = ends(arm, board)
    say(end == "broken" and not b.restarts, f"a program whose sum is not right, though each of its pages is: it is not started, and the computer is told: {end}")
    say(seen == ["refused"] * 2 and not any(x.restarts for x in board.own.all), "a forearm board's program for a T board, and a T board's for the forearm board: neither takes it")
    new = b.new()
    sends(board, b, new)
    until(arm, lambda: board.link.renewing == "comes")
    arm.clock.run(0.3)
    on = board.switch_on(), board.switch_on(weak=True)
    say(not any(on) and board.state == "ready", "while it is on its way nothing switches the arm on")
    until(arm, lambda: b.trial is new, 20.0)
    arm.clock.run(3.0)
    on = board.switch_on(), board.switch_on(weak=True)
    say(not any(on) and board.state == "ready" and b.trial is new, "nor while the board tries it: it would start anew in the middle of the arm's work")
    sends(board, board.own[NAMES[1]], new)
    arm.clock.run(1.0)
    say(board.link.renewing == "not now", "while one board tries its new program no other gets one")
    arm, board, _ = ready()
    b = board.own[NAMES[0]]
    on = board.switch_on()
    sends(board, b, b.new())
    arm.clock.run(1.0)
    say(on and board.link.renewing == "not now" and board.state == "on" and not b.restarts, "with the arm on, no board takes a new program")


def does_not_arrive():
    """Whatever ends it before all of it is there: the old program goes on."""
    def worn(arm, board, b):
        b.spoils = lambda at, page: page if at != 5 * 1024 else bytes(256)

    def power(arm, board, b):
        arm.power(0.0)
        arm.clock.run(1.0)
        arm.power(48.0)
        arm.clock.run(3.0)

    def computer(arm, board, b):
        board.computer = False
        arm.clock.run(4.0)
        board.computer = True
        arm.clock.run(0.2)

    def anew(arm, board, b):
        b._starts_anew()
        arm.clock.run(1.0)

    def leader(arm, board, b):
        board.restart()
        arm.clock.run(1.0)
    for what, does, words in ((worn, "its flash does not take one page", "broken"), (computer, "the computer goes away for 4 s", "silent"), (anew, "it starts anew", "broken"), (power, "the power goes", None), (leader, "the control board starts anew", None)):
        arm, board, _ = ready()
        b = board.own[NAMES[1]]
        old, new = b.program, b.new()
        sends(board, b, new)
        until(arm, lambda: board.link._new_said and board.link._new_said["there"] > 4 * 1024, 5.0)
        what(arm, board, b)
        until(arm, lambda: board.link.renewing in ("broken", "silent"), 5.0 if words else 0.1)
        said, b.spoils = board.link.renewing, lambda at, page: page
        stays = b.program is old and b.trial is None and b.runs
        if board.state != "ready":
            arm.box.again()
            board.set_up()
        sends(board, b, new)
        end = ends(arm, board)
        say(stays and (words is None or said == words) and end == "kept" and b.program is new, f"{does} while {b.name} gets its new program: the old one goes on{f', and the computer is told: {said}' if words else ''}. Sent once more, it is {end}")


def from_another_text():
    """The board on the arm was made from another arm/buses.toml than the control board, as after every change of it: this is how it gets the right one."""
    arm = Arm(start=HOME)
    board = Board(arm)
    b = board.own[NAMES[1]]
    b.program = own_boards.Program(own_boards.firmware(f"{b.k}-old", b.what, True))
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up()
    was, new = states(board)[1], b.new()
    sends(board, b, new)
    end = ends(arm, board)
    say(was == "other" and end == "kept" and goes_on(arm, board), f"{b.name} has a program from another arm/buses.toml, and gets the right one over the line: {end}{why(board)}")
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    old = b.program
    sends(board, b, b.new(other_text=True))
    end = ends(arm, board)
    say(end == "went back" and b.program is old and states(board) == ALL_THERE, f"a new one that was made from another arm/buses.toml: {board.link.renew_words}")


def trial_is_cut_short():
    keeps = own_boards.KEEPS
    for cut, what in ((lambda arm, b: arm.clock.run(5.0), "in the middle of a trial"), (lambda arm, b: (until(arm, lambda: b.keeping, 15.0), arm.clock.run(keeps / 2)), "while the chip writes down that it is kept")):
        arm, board, _ = ready()
        b = board.own[NAMES[1]]
        old = b.program
        b.takes()
        cut(arm, b)
        arm.power(0.0)
        arm.clock.run(1.0)
        arm.power(48.0)
        arm.clock.run(3.0)
        say(b.program is old and b.trial is None and b.runs and states(board) == ALL_THERE, f"the power goes {what}: the old program is back")
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    old = b.program
    b.takes()
    arm.clock.run(1.0)
    board.alive = False
    arm.clock.run(17.0)
    say(b.program is old and b.trial is None and b.runs, "a good program, and the control board falls silent meanwhile: nobody can say that it is good, and the old one is back")
    arm, board, _ = ready()
    b = board.own[NAMES[1]]
    b.takes()
    new = b.trial
    until(arm, lambda: states(board) == ALL_THERE and arm.clock.now > 3.0)
    on = board.switch_on()
    board.follow(swing)
    arm.clock.run(12.0)
    waits = b.trial is new and board.state == "on"
    arm.clock.run(5.0)
    say(on and waits and board.state == "stopped" and standing(arm) and b.trial is None, "a control board that knows nothing of the trial, as it has started anew itself, lets the arm work. The board is not told to keep its program "
        f"then, as it would do nothing else for a moment. The old one is back after its 16.7 s, and the arm stands on its brakes: {board.why}")


def what_it_measures():
    """The volts at the measuring part's inputs, as the boards' resistors make them (Hardware/boards/t-board, forearm-board), through the firmware's own sums."""
    lib, none = ctypes.CDLL(str(build.pc("forearm-board"))), OWN["no_value"]
    lib.reads_warm.restype, lib.reads_amps.restype, lib.reads_volts.restype = ctypes.c_int16, ctypes.c_int16, ctypes.c_uint16
    lib.reads_volts.argtypes = [ctypes.c_int32, ctypes.c_float]
    counts = lambda volts: min(max(round(volts / 3.3 * 4096), 0), 4095)

    def told(n, volts, times=64):
        lib.reads_start()
        for _ in range(times):
            lib.reads_take((ctypes.c_uint16 * 8)(*(counts(volts) if k == n else 0 for k in range(8))))
        return lib.reads_mean(n)
    ntc = lambda celsius: 100.0 * math.exp(3950.0 * (1 / (celsius + 273.15) - 1 / 298.15))
    warm = {c: lib.reads_warm(told(3, 3.3 * ntc(c) / (100.0 + ntc(c)))) / 10 for c in range(-10, 121, 10)}
    say(max(abs(v - c) for c, v in warm.items()) < 0.6, f"the temperature sensors through their resistors: -10 to 120 °C are told within {max(abs(v - c) for c, v in warm.items()):.1f} degrees")
    broken = lib.reads_warm(told(3, 3.3)), lib.reads_warm(told(3, 0.0))
    say(broken == (none, none), "a temperature sensor whose wire is broken, and a shorted one, give no value")
    amps = {a: lib.reads_amps(told(1, 1.65 - 0.066 * a)) / 100 for a in range(-20, 21, 4)}
    volts = {(v, over): lib.reads_volts(told(n, v / over), over) / 100 for n, over, those in ((0, 25.0, (0, 20, 48, 60)), (6, 13.0, (20, 24))) for v in those}
    say(max(abs(v - a) for a, v in amps.items()) < 0.03 and max(abs(v - of) for (of, _), v in volts.items()) < 0.03, "amps from -20 to 20 A, the 48 V of the arm and those at the tool are told within 0.03")
    lib.reads_start()
    first = lib.reads_now(3)
    early = lib.reads_warm(told(3, 1.65, 63)), lib.reads_volts(lib.reads_mean(3), 25.0), lib.reads_amps(lib.reads_mean(3))
    told(3, 1.65)
    for _ in range(19):
        lib.reads_take(None)
    still = lib.reads_mean(3)
    lib.reads_take(None)
    gone = lib.reads_warm(lib.reads_mean(3)), lib.reads_volts(lib.reads_mean(3), 25.0), lib.reads_amps(lib.reads_mean(3)), lib.reads_now(3)
    say(early == (none, 0, 0) and still == 1650 and gone == (none, 0, 0, -1) and first == -1,
        "before the first 64 readings, and 20 ms after the measuring part has fallen silent, there is no temperature, and no volts or amps; and a wire that nobody has read is not taken for one at 0 V")


CHECKS = (what_it_measures, new_program_is_kept, bad_programs_go_back, comes_over_the_line, lost_on_the_way, not_its_own, does_not_arrive, from_another_text, trial_is_cut_short, amps_add_up, in_a_wrong_plug, in_a_joints_plug, with_the_worst_sensor, tool_goes_off, goes_out, what_they_feel, leans_over, in_step, lights, falls_silent, dead_line, not_ours, too_hot, loses_a_sensor, touches, something_is_hit)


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
