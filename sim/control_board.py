"""The control board on the simulated joints' lines: its own firmware (Firmware/control), built for the PC and fed frame by frame, and the arm's computer at
the other end of the wire, with its own program (Software/link.py). Beside the leader sits the watch, with a firmware of its own, and holds the leader's gates open.
On its third line are our own boards (sim/own_boards.py).

    arm = Arm(start)
    board = Board(arm)                          # before the power: it sits at the head of both lines
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up() and board.switch_on()        # each waits until it is done, and says whether it went well
    board.follow(path)                          # path(seconds) gives six angles in degrees
    board.link                                  # the computer's end: run() takes a whole path
    board.wrong = lambda line, cob, data: data  # a leader that is alive but wrong: what it makes of its frames to the joints
    board.own["T board at J2"]                  # one of our own boards; Board(arm, boards=False) has none on its line; Board(arm, tool="hotend") begins with a tool on
    board.watch.broken.add("watch's no")        # a gate that no longer shuts; Board(arm, watched=False) has neither watch nor gates
    board.watch.joined = 0.0                    # ohms between the control side's zero and the arm's metal; None = apart

One board at a time in a program: the firmware keeps its memory where a chip does, once.
"""

from __future__ import annotations

import ctypes
import math
import sys
from ctypes import CFUNCTYPE, POINTER, Structure, c_bool, c_char_p, c_float, c_int, c_int32, c_uint, c_uint8, c_uint16, c_uint64
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "Firmware"), str(REPO / "Firmware" / "control"), str(REPO / "Software"), str(REPO / "arm")]

import build  # noqa: E402
import buses  # noqa: E402
import kinematics  # noqa: E402
import link  # noqa: E402
from can_bus import Frame, Line  # noqa: E402
from own_boards import OwnBoards  # noqa: E402

STATES = buses.load()["says"]["state"]
WAKES = 0.005               # s: how often the computer's program looks. Not in step with the board
ROUND = 0.0005              # s: the longest pause of the watch's main loop that the gates must bear (Hardware/boards/control/watch.py). Here every one is as long
SHUTS, OPENS = 0.0037, 0.002    # s from the pin's last change until the gates are shut, at most (same place), and from its first until they are open


class _Frame(Structure):
    _fields_ = [("id", c_uint16), ("size", c_uint8), ("data", c_uint8 * 8)]


class _Joint(Structure):
    _fields_ = [(n, c_int32) for n in ("angle", "target", "torque", "status", "fault", "motor_warm", "drive_warm", "volts", "index", "sub", "wanted", "found", "touched", "zero", "number", "raw", "turned")]


class Report(Structure):
    _fields_ = [*((n, c_int32) for n in ("state", "why", "joint", "detail", "ahead", "moves", "strangers", "left_out", "box", "dead")), ("touched", c_bool), ("cycle", c_int32), ("joint_is", _Joint * 6)]


SEND, DROP, SAY = CFUNCTYPE(c_bool, c_int, c_int, c_int, POINTER(c_uint8)), CFUNCTYPE(None, c_int), CFUNCTYPE(c_bool, POINTER(c_uint8), c_int)
BROKEN, KEEP = CFUNCTYPE(c_uint, c_int), CFUNCTYPE(None, POINTER(c_uint8), c_int)
SHOWN, NEW = b"\x55\x55\x55", b""                     # what the board keeps with its power off (Firmware/control/core/zeros.c): all six zero pins have shown where zero is, and nothing yet of where they stood; nothing at all
YES, OPEN, POINT, GO = CFUNCTYPE(None, c_bool), CFUNCTYPE(c_bool), CFUNCTYPE(c_int), CFUNCTYPE(c_bool, c_int)
ZEROS = build.describe.zeros()                          # the circuit that shows whether the two sides are joined, as the board has it
KNOWN = 7 * ZEROS.EACH      # s the board has had power before the arm gets its 48 V: by then the watch knows the sides to be apart


@lru_cache(1)
def firmware():
    lib = ctypes.CDLL(str(build.pc()))
    lib.control_frame.argtypes = [c_int, POINTER(_Frame)]
    lib.link_heard.argtypes = [c_char_p, c_int]
    lib.rule_allows.argtypes, lib.rule_allows.restype = [POINTER(c_int32), c_float], c_bool
    lib.control_tell.argtypes = [POINTER(Report)]
    return lib


@lru_cache(1)
def watch_firmware():
    lib = ctypes.CDLL(str(build.pc("watch")))
    lib.watch_frame.argtypes, lib.watch_told.argtypes, lib.watch_round.argtypes = [c_int, POINTER(_Frame)], [c_char_p, c_int], [c_uint64]
    return lib


class Watch:
    """The second processor, the pin that shows it is alive, and the gates behind the leader's three send wires."""

    def __init__(self, board):
        self.board, self.firmware, self.alive, self.broken = board, watch_firmware(), True, set()
        self.high, self.changed, self.began, self.open, self.leader_says = False, -1.0, -1.0, False, False
        self.runs, self.clock, self.wire = 1.0, 0.0, bytearray()                       # runs: how fast its clock goes; clock: s it has had power
        self.trial = False                                                             # the pin that tries the clamp
        self.fed, self.feeds_at, self.feeds_from = False, -1.0, -1.0                   # the pin of the hot tool's contact, when it changed last, and since when it does
        self.joined, self.test, self.swing, self.hum, self.point = None, False, 0.0, 0.0, 0.0      # hum: V of the mains at the point
        self._keep = YES(self._pin), OPEN(self._reads), SAY(board._watch_says), YES(self._swings), YES(self._joins), POINT(self._point), GO(board.arm.box.reads("watch")), YES(self._contact), YES(self._tries)
        self.firmware.pc_watch(*self._keep)
        self.firmware.watch_start()
        for k, line in enumerate(board.lines):
            line.join("watch", lambda f, k=k: self._hear(k, f), listens=True)
        for _ in range(round(KNOWN / 0.005)):
            self._goes_on(0.005)
        board.arm.clock.every(ROUND, self._round)

    def _hear(self, line, frame):
        if self.alive:
            self.firmware.watch_frame(line, _Frame(frame.id, len(frame.data), (c_uint8 * 8)(*frame.data)))

    def _pin(self, high):
        now = self.board.arm.clock.now
        if high != self.high:
            if now - self.changed > SHUTS:
                self.began = now
            self.high, self.changed = high, now

    def _contact(self, high):
        if high != self.fed:
            now = self.board.arm.clock.now
            if now - self.feeds_at > SHUTS:
                self.feeds_from = now
            self.fed, self.feeds_at = high, now

    def _tries(self, high):
        if high and not self.trial and self.board.own:
            self.board.own.clamp.push()
        self.trial = high

    def _reads(self):
        return self.open or "watch's no" in self.broken

    def _swings(self, high):
        self.swing = 3.3 * high

    def _joins(self, on):
        self.test = on or self.test and "relay sticks" in self.broken

    def _goes_on(self, seconds):
        self._sides(seconds)
        self.clock += seconds * self.runs
        if self.alive:
            self.firmware.watch_round(round(self.clock * 1e6))

    def _sides(self, seconds):
        """The point between the two sides, a moment later. Where it goes: ZEROS, whose own simulation has the mains and every part broken in turn."""
        ohms = [ohm for ohm in (self.joined, ZEROS.TEST if self.test and "relay" not in self.broken or "relay stuck" in self.broken else None) if ohm is not None]
        ways = [(self.swing, ZEROS.PIN), (3.3, ZEROS.BIAS), (0.0, ZEROS.BIAS), *((0.0, ZEROS.ACROSS + ohm) for ohm in ohms)]
        lets = sum(1 / ohm for _, ohm in ways)
        aim = sum(volts / ohm for volts, ohm in ways) / lets
        self.point += (aim - self.point) * (1 - math.exp(-seconds * lets / ZEROS.HOLD))

    def _point(self):
        volts = 0.0 if "follower" in self.broken else self.point + self.hum * math.sin(2 * math.pi * 50 * self.clock)
        return min(4095, max(0, int(volts / 3.3 * 4096)))

    def _round(self):
        now = self.board.arm.clock.now
        if self.alive and self.wire:
            came, self.wire = bytes(self.wire), bytearray()
            self.firmware.watch_told(came, len(came))
        self._goes_on(ROUND)
        self.open = now - self.changed < SHUTS and now - self.began >= OPENS and "never opens" not in self.broken
        self.board.arm.box.contact = now - self.feeds_at < SHUTS and now - self.feeds_from >= OPENS or "contact" in self.broken or ("contact at high" if self.fed else "contact at low") in self.broken
        self.gates()

    def gates(self):
        """broken: "watch's no" or "leader's no" = that one is not heard any more; a line's name = the gate there lets everything through; "never opens"; "contact" = that of the hot tool stays shut, "contact at high" or "at low" = as long as its pin is there."""
        both = (self.leader_says or "leader's no" in self.broken) and self._reads()
        for name, port in zip(self.board.names, self.board.ports):
            shut = not (both or name in self.broken)
            if shut != port.shut:
                port.shut = shut
                port.line.wake()

    def restart(self):
        self.wire, self.clock = bytearray(), 0.0
        self.firmware.watch_start()


class Swing:
    """A path given as a function of time, for the wire: path(seconds) in degrees, a point for each cycle; it ends at `seconds`, or never."""

    def __init__(self, path, seconds, period, pulses, tested, until="nothing"):
        self.path, self.period, self.pulses, self.tested, self.until = path, period, pulses, tested, until
        self.length = None if seconds is None else int(np.ceil(seconds / period)) + 1

    def rows(self, first, count):
        last = first + count if self.length is None else min(first + count, self.length)
        return np.array([[round(a / 360 * self.pulses) for a in self.path(n * self.period)] for n in range(first, last)], np.int32)


class Board:
    def __init__(self, arm, watched=True, boards=True, tool=None):
        self.arm, self.firmware, self.text, self.wrong, self.watch, self.own = arm, firmware(), buses.load(), None, None, None
        self.period, self.keep = self.text["cycle"]["period"] / 1000, self.text["path"]["keep"] / 1000
        self.names = build.describe.line_names()                # in the order in which the firmware counts them
        self.lines = [arm.lines.get(name) or Line(arm.clock, name) for name in self.names]
        self.ports, self.alive, self.slip = [], True, None
        self.late = 0.0                                         # s by which the computer hears what the board and the watch say, as over USB
        self.memory, self.wrote = SHOWN, 0                      # and how often it was written to: a real one wears
        self.spoils, self.computer = None, True                 # spoils(bytes) = what a bad wire to the computer makes of them, both ways; computer False: its program hangs, or is not there
        self.link = link.Link(self._to_board, self._to_watch if watched else None)
        if watched:
            self.watch = Watch(self)
        for k, line in enumerate(self.lines):
            port = line.join("controller", lambda f, k=k: self._hear(k, f))
            port.done = lambda k=k: self.alive and self.firmware.control_sent(k)
            self.ports.append(port)
        arm.fit_joints()
        self.own = OwnBoards(arm, self.lines[-1]) if boards else None
        if tool:
            self.own.mount.put_on(tool)
        self.about = arm.about
        self.worst = np.zeros(len(self.about))
        self._keep = SEND(self._send), DROP(self._drop), BROKEN(lambda line: self.ports[line].broken), SAY(self._say), YES(self._gates), KEEP(self._kept), KEEP(self._keeps), GO(arm.box.reads("leader"))     # or Python would throw them away while the firmware still has them
        self.firmware.pc_lines(*self._keep)
        self.firmware.control_start()
        self.firmware.link_start()
        self.wire = bytearray()                                 # on its way to the board
        arm.clock.every(self.period, self._cycle)
        arm.clock.every(WAKES, self._computer)

    # ---- the chip's part
    def _send(self, line, cob, size, data):
        try:
            port, data = self.ports[line], bytes(data[:size])
            return len(port.waiting) < port.room and port.send(Frame(cob, self.wrong(line, cob, data) if self.wrong and self.names[line] in self.arm.lines else data))
        except Exception as slip:                               # ctypes would only print it
            self.slip = slip
            return False

    def _drop(self, line):
        self.ports[line].take_back()

    def _gates(self, yes):
        if self.watch:
            self.watch.leader_says = yes
            self.watch.gates()

    def _kept(self, to, size):
        ctypes.memmove(to, self.memory.ljust(size, b"\xff"), size)

    def _keeps(self, data, size):
        self.memory, self.wrote = bytes(data[:size]), self.wrote + 1

    def _to_computer(self, data, size, takes):
        try:
            if self.computer:
                data = bytes(data[:size])
                data = self.spoils(data) if self.spoils else data
                self.arm.clock.after(self.late, lambda: takes(data)) if self.late else takes(data)
            return True
        except Exception as slip:
            self.slip = slip
            return False

    def _say(self, data, size):
        return self._to_computer(data, size, self.link.heard)

    def _watch_says(self, data, size):
        return self._to_computer(data, size, self.link.heard_watch)

    def _hear(self, line, frame):
        if self.alive:
            self.firmware.control_frame(line, _Frame(frame.id, len(frame.data), (c_uint8 * 8)(*frame.data)))

    def _cycle(self):
        if self.slip:
            raise self.slip
        if not self.alive:
            return
        if self.wire:
            came, self.wire = bytes(self.wire), bytearray()
            self.firmware.link_heard(came, len(came))
        self.firmware.control_cycle()
        self.firmware.link_cycle()
        now = self.tell()
        if STATES[now.state] == "on":
            behind = [abs(j.target - j.angle) / self.text["joint"]["pulses"] * 360 for j in now.joint_is]
            self.worst = np.maximum(self.worst, behind)

    # ---- the computer's part
    def _to_board(self, data):
        self.wire += self.spoils(data) if self.spoils else data

    def _to_watch(self, data):
        self.watch.wire += self.spoils(data) if self.spoils else data

    def _computer(self):
        if self.computer:
            self.link.tick(self.arm.clock.now)

    def restart(self):
        """The board's power goes and comes: both its programs begin anew. When the arm has no 48 V at that moment, all power has gone: that of the power box's relay too. Otherwise the arm stays
        off until somebody has pressed the emergency stop and reset: arm.box.again()."""
        self.wire = bytearray()
        if not self.arm.box.volts:
            self.arm.box.dead()
        if self.watch:
            self.watch.restart()
        self.firmware.control_start()
        self.firmware.link_start()

    def restart_computer(self):
        """Its program begins anew and remembers nothing."""
        self.link, self.computer = link.Link(self._to_board, self._to_watch if self.watch else None), True

    def follow(self, path, seconds=None, tested=True, until="nothing"):
        """path(t) from now on; it comes to a stand by itself at `seconds`, or never, or at a touch: until = "ring" or "probe"."""
        self.link.run(Swing(path, seconds, self.period, self.text["joint"]["pulses"], tested, until))

    def ask(self, what, value=(), most=2.0):
        """Whether the board did it, in `most` seconds."""
        self.link.ask(what, value)
        return self._answered(most)

    def plan_for(self, tool, tip=(0.0, 0.0, 0.0)):
        self.link.plan_for(tool, tip)
        return self._answered(2.0)

    def _answered(self, most):
        began = self.arm.clock.now
        while self.link.answer is None and self.arm.clock.now - began < most:
            self.arm.clock.run(self.period)
        return self.link.answer == "done"

    def _until(self, states, most):
        began = self.arm.clock.now
        while self.state not in states and self.arm.clock.now - began < most:
            self.arm.clock.run(self.period)
        return self.state

    def set_up(self):
        return self.ask("set up", most=KNOWN) and self._until(("ready", "stopped"), 5.0) == "ready"

    def switch_on(self, weak=False):
        """weak: as a person at the arm would ask for it when the shoulder's zero is in doubt."""
        self.arm.clock.run(2 * self.period)                     # it has to have heard once where they stand
        if weak:
            self.link.switch_on_weak()
        else:
            self.link.ask("switch on")
        return self._answered(2.0) and self._until(("on", "stopped"), 5.0) == "on"

    def stop(self):
        self.link.ask("stop")

    # ---- what it says
    def tell(self):
        report = Report()
        self.firmware.control_tell(report)
        return report

    state = property(lambda self: STATES[self.tell().state])
    why = property(lambda self: self.link.why)
    refused = property(lambda self: self.link.refused)
