"""The control board on the simulated joints' lines: its own firmware (Firmware/control), built for the PC and fed frame by frame.

    arm = Arm(start)
    board = Board(arm)                          # before the power: it sits at the head of both lines
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up() and board.switch_on()        # each waits until it is done, and says whether it went well
    board.follow(path)                          # path(seconds) gives six angles in degrees. The computer's part: it sends them 0.2 s ahead

One board at a time in a program: the firmware keeps its memory where a chip does, once.
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import CFUNCTYPE, POINTER, Structure, c_bool, c_int, c_int32, c_uint8, c_uint16
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "Firmware" / "control"), str(REPO / "arm")]

import build  # noqa: E402
import buses  # noqa: E402
from can_bus import Frame  # noqa: E402

STATES = ("asleep", "setting up", "ready", "switching on", "on", "stopping", "stopped")
WHY = ("", "was asked to stop", "{joint} does not answer when it is set up", "{joint} does not take a setting, {setting}", "{joint} says it took a setting and did not, {setting}",
       "{joint} reports {detail:04X}", "{joint} is silent", "{joint} is no longer driven, status {detail:04X}", "{joint} does not switch on, status {detail:04X}", "nothing gets through on {line}")
ANSWERS = ("taken", "full", "past a limit", "too fast", "not now")


class _Frame(Structure):
    _fields_ = [("id", c_uint16), ("size", c_uint8), ("data", c_uint8 * 8)]


class _Joint(Structure):
    _fields_ = [(n, c_int32) for n in ("angle", "target", "torque", "status", "fault", "motor_warm", "drive_warm", "volts", "index", "sub", "wanted", "found")]


class Report(Structure):
    _fields_ = [*((n, c_int32) for n in ("state", "why", "joint", "detail", "ahead", "moves", "strangers", "left_out")), ("joint_is", _Joint * 6)]


SEND, DROP = CFUNCTYPE(c_bool, c_int, c_int, c_int, POINTER(c_uint8)), CFUNCTYPE(None, c_int)


@lru_cache(1)
def firmware():
    lib = ctypes.CDLL(str(build.pc()))
    lib.control_frame.argtypes = [c_int, POINTER(_Frame)]
    lib.control_path.argtypes = [POINTER(c_int32), c_bool, POINTER(c_int)]
    lib.control_tell.argtypes = [POINTER(Report)]
    for name in ("control_set_up", "control_switch_on", "control_forget_path"):
        getattr(lib, name).restype = c_bool
    return lib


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
        self.about, self.path, self.sent, self.refused, self.slip = arm.about, None, 0, None, None
        self.worst = np.zeros(len(self.about))
        self._keep = SEND(self._send), DROP(self._drop)         # or Python would throw them away while the firmware still has them
        self.firmware.pc_lines(*self._keep)
        self.firmware.control_start()
        arm.clock.every(self.period, self._cycle)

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

    def _hear(self, line, frame):
        if self.alive:
            self.firmware.control_frame(line, _Frame(frame.id, len(frame.data), (c_uint8 * 8)(*frame.data)))

    def _cycle(self):
        if self.slip:
            raise self.slip
        if not self.alive:
            return
        if self.path:
            self._feed()
        self.firmware.control_cycle()
        now = self.tell()
        if STATES[now.state] == "on":
            behind = [abs(j.target - j.angle) / self.text["joint"]["pulses"] * 360 for j in now.joint_is]
            self.worst = np.maximum(self.worst, behind)

    # ---- the computer's part
    def _feed(self):
        """Sends the path ahead, a point for each cycle."""
        path, seconds = self.path
        while self.tell().ahead < 2 * self.keep / self.period + 1:
            t = self.sent * self.period
            answer = self.add(path(t), last=seconds is not None and t >= seconds)
            if answer != "taken":
                self.refused, self.path = answer, None
                return
            self.sent += 1
            if seconds is not None and t >= seconds:
                self.path = None
                return

    def add(self, degrees, last=False):
        """One point of the path. "taken", or why not."""
        pulses = [round(a / 360 * self.text["joint"]["pulses"]) for a in degrees]
        joint = c_int()
        answer = ANSWERS[self.firmware.control_path((c_int32 * len(pulses))(*pulses), last, joint)]
        return answer if joint.value < 0 or answer in ("taken", "full", "not now") else f"{self.about[joint.value]['name']} {answer}"

    def follow(self, path, seconds=None):
        """path(t) from now on; it comes to a stand by itself at `seconds`, or never."""
        self.path, self.sent, self.refused = (path, seconds), 0, None

    def _until(self, states, most):
        began = self.arm.clock.now
        while self.state not in states and self.arm.clock.now - began < most:
            self.arm.clock.run(self.period)
        return self.state

    def set_up(self):
        return bool(self.firmware.control_set_up()) and self._until(("ready", "stopped"), 5.0) == "ready"

    def switch_on(self):
        self.arm.clock.run(2 * self.period)                     # it has to have heard once where they stand
        return bool(self.firmware.control_switch_on()) and self._until(("on", "stopped"), 5.0) == "on"

    def stop(self):
        self.path = None
        self.firmware.control_stop()

    # ---- what it says
    def tell(self):
        report = Report()
        self.firmware.control_tell(report)
        return report

    state = property(lambda self: STATES[self.tell().state])

    @property
    def why(self):
        """Why it stopped, in words. "" when it did not."""
        now = self.tell()
        about = self.about[now.joint] if now.joint >= 0 else None
        setting = next((s["name"] for s in about["settings"] if tuple(s["at"]) == (now.joint_is[now.joint].index, now.joint_is[now.joint].sub)), f"0x{now.detail:04X}") if about else ""
        return WHY[now.why].format(joint=about["name"] if about else "", detail=now.detail, setting=f'"{setting}"', line=self.names[now.joint] if 0 <= now.joint < len(self.names) else "")
