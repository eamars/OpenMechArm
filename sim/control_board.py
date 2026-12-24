"""The control board on the simulated joints' lines: its own firmware (Firmware/control), built for the PC and fed frame by frame, and the arm's computer at
the other end of the wire, with its own program (Software/link.py).

    arm = Arm(start)
    board = Board(arm)                          # before the power: it sits at the head of both lines
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up() and board.switch_on()        # each waits until it is done, and says whether it went well
    board.follow(path)                          # path(seconds) gives six angles in degrees
    board.link                                  # the computer's end: run() takes a whole path

One board at a time in a program: the firmware keeps its memory where a chip does, once.
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import CFUNCTYPE, POINTER, Structure, c_bool, c_char_p, c_int, c_int32, c_uint8, c_uint16
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "Firmware" / "control"), str(REPO / "Software"), str(REPO / "arm")]

import build  # noqa: E402
import buses  # noqa: E402
import kinematics  # noqa: E402
import link  # noqa: E402
from can_bus import Frame  # noqa: E402

STATES = buses.load()["says"]["state"]
WAKES = 0.005               # s: how often the computer's program looks. Not in step with the board


class _Frame(Structure):
    _fields_ = [("id", c_uint16), ("size", c_uint8), ("data", c_uint8 * 8)]


class _Joint(Structure):
    _fields_ = [(n, c_int32) for n in ("angle", "target", "torque", "status", "fault", "motor_warm", "drive_warm", "volts", "index", "sub", "wanted", "found")]


class Report(Structure):
    _fields_ = [*((n, c_int32) for n in ("state", "why", "joint", "detail", "ahead", "moves", "strangers", "left_out")), ("joint_is", _Joint * 6)]


SEND, DROP, SAY = CFUNCTYPE(c_bool, c_int, c_int, c_int, POINTER(c_uint8)), CFUNCTYPE(None, c_int), CFUNCTYPE(c_bool, POINTER(c_uint8), c_int)


@lru_cache(1)
def firmware():
    lib = ctypes.CDLL(str(build.pc()))
    lib.control_frame.argtypes = [c_int, POINTER(_Frame)]
    lib.link_heard.argtypes = [c_char_p, c_int]
    lib.rule_allows.argtypes, lib.rule_allows.restype = [POINTER(c_int32), c_bool], c_bool
    lib.control_tell.argtypes = [POINTER(Report)]
    return lib


class Swing:
    """A path given as a function of time, for the wire: path(seconds) in degrees, a point for each cycle; it ends at `seconds`, or never."""

    def __init__(self, path, seconds, period, pulses, tested):
        self.path, self.period, self.pulses, self.tested = path, period, pulses, tested
        self.length = None if seconds is None else int(np.ceil(seconds / period)) + 1

    def rows(self, first, count):
        last = first + count if self.length is None else min(first + count, self.length)
        return np.array([[round(a / 360 * self.pulses) for a in self.path(n * self.period)] for n in range(first, last)], np.int32)


class Board:
    def __init__(self, arm):
        self.arm, self.firmware, self.text = arm, firmware(), buses.load()
        self.period, self.keep = self.text["cycle"]["period"] / 1000, self.text["path"]["keep"] / 1000
        self.names = sorted(arm.lines)                          # the order the firmware counts them in (describe.py)
        self.ports, self.alive = [], True
        for k, name in enumerate(self.names):
            port = arm.lines[name].join("controller", lambda f, k=k: self._hear(k, f))
            port.done = lambda k=k: self.alive and self.firmware.control_sent(k)
            self.ports.append(port)
        arm.fit_joints()
        self.about, self.slip = arm.about, None
        self.worst = np.zeros(len(self.about))
        self._keep = SEND(self._send), DROP(self._drop), SAY(self._say)      # or Python would throw them away while the firmware still has them
        self.firmware.pc_lines(*self._keep)
        self.firmware.control_start()
        self.firmware.link_start()
        self.wire, self.spoils = bytearray(), None              # on its way to the board; spoils(bytes) = what a bad wire makes of them, both ways
        self.computer = True                                    # False: its program hangs, or is not there
        self.link = link.Link(self._to_board)
        arm.clock.every(self.period, self._cycle)
        arm.clock.every(WAKES, self._computer)

    # ---- the chip's part
    def _send(self, line, cob, size, data):
        try:
            port = self.ports[line]
            return len(port.waiting) < port.room and port.send(Frame(cob, bytes(data[:size])))
        except Exception as slip:                               # ctypes would only print it
            self.slip = slip
            return False

    def _drop(self, line):
        self.ports[line].take_back()

    def _say(self, data, size):
        try:
            if self.computer:
                data = bytes(data[:size])
                self.link.heard(self.spoils(data) if self.spoils else data)
            return True
        except Exception as slip:
            self.slip = slip
            return False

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

    def _computer(self):
        if self.computer:
            self.link.tick(self.arm.clock.now)

    def restart(self):
        """The board's power goes and comes: its firmware begins anew."""
        self.wire = bytearray()
        self.firmware.control_start()
        self.firmware.link_start()

    def restart_computer(self):
        """Its program begins anew and remembers nothing."""
        self.link, self.computer = link.Link(self._to_board), True

    def follow(self, path, seconds=None, tested=True):
        """path(t) from now on; it comes to a stand by itself at `seconds`, or never."""
        self.link.run(Swing(path, seconds, self.period, self.text["joint"]["pulses"], tested))

    def ask(self, what, value=(0, 0, 0)):
        """Whether the board did it."""
        self.link.ask(what, value)
        began = self.arm.clock.now
        while self.link.answer is None and self.arm.clock.now - began < 0.5:
            self.arm.clock.run(self.period)
        return self.link.answer == "done"

    def _until(self, states, most):
        began = self.arm.clock.now
        while self.state not in states and self.arm.clock.now - began < most:
            self.arm.clock.run(self.period)
        return self.state

    def set_up(self):
        return self.ask("set up") and self._until(("ready", "stopped"), 5.0) == "ready"

    def switch_on(self):
        self.arm.clock.run(2 * self.period)                     # it has to have heard once where they stand
        return self.ask("switch on") and self._until(("on", "stopped"), 5.0) == "on"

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
