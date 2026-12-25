"""Our own boards on their line, CAN C: each runs its own firmware (Firmware/t-board), built for the PC, and feels, warms up and shines as it would in the arm.

    own = OwnBoards(arm, line)                  # Board() of control_board.py makes them, board.own, unless told not to; they start with the arm's power
    own["T board at J2"].alive = False          # its processor has stopped
    own["T board at J2"].warm = [75.0, 25.0]    # °C at its two sensors
    own["T board at J2"].lights                 # (red, green, blue, how bright of 31), as its lights show it now
    own["T board at J2"].pictures               # when it gave its camera a pulse, s

What the motion sensor feels comes from the arm that moves in the simulator: its link's turning and pushing at the place of the board, gravity in it, with
the sensor's own offset and lying a little askew. Not in here: the time from the edge to the sample, noise, a board that shakes on its screws.
"""

from __future__ import annotations

import ctypes
import os
import shutil
from ctypes import CFUNCTYPE, POINTER, c_bool, c_int, c_int16, c_int32, c_uint8, c_uint16, c_uint32
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

import bus_arm  # noqa: F401  (it knows the way to arm/)
import bought
import buses
from can_bus import Frame

REPO = Path(__file__).resolve().parents[1]
STARTS = 0.1                    # s from its power until its firmware runs (assumed)
SAMPLES = 0.002                 # s between two samples of the motion sensor
ASKEW, OFF = 2.0, 0.012         # degrees and g: how a sensor sits, and what it reads at rest (ST: 12 mg), at most
G = 9.81
SEND, DOES = CFUNCTYPE(c_bool, c_int, c_int, POINTER(c_uint8)), CFUNCTYPE(None, c_int, c_int)


class Frame_(ctypes.Structure):
    _fields_ = [("id", c_uint16), ("size", c_uint8), ("data", c_uint8 * 8)]


class Senses(ctypes.Structure):
    _fields_ = [("warm", c_int16 * 2), ("volts", c_uint16), ("amps", c_int16)]


@lru_cache(None)
def firmware(which, program="t-board"):
    """A library keeps its memory once in a program, as a chip does. So each board gets a file of its own."""
    import build
    whole = build.pc(program)
    own = whole.with_name(f"{whole.stem}-{which}{whole.suffix}")
    if not own.exists():
        fresh = own.with_name(f"{own.name}.{os.getpid()}")
        shutil.copyfile(whole, fresh)
        try:
            fresh.replace(own)
        except PermissionError:                 # another program has just made it, and uses it
            fresh.unlink()
    lib = ctypes.CDLL(str(own))
    lib.board_start.argtypes, lib.board_frame.argtypes = [c_int32], [POINTER(Frame_)]
    lib.board_felt.argtypes, lib.board_tick.argtypes = [c_int16 * 3, c_int16 * 3], [c_uint32, POINTER(Senses)]
    return lib


def turned(v):
    """The rotation by the vector v, radians."""
    out = np.zeros(9)
    mujoco.mju_quat2Mat(out, np.array([np.cos(np.linalg.norm(v) / 2), *(np.sin(np.linalg.norm(v) / 2) * v / max(np.linalg.norm(v), 1e-12))]))
    return out.reshape(3, 3)


def cross(a, b):
    """numpy's own takes ten times as long for a single one."""
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


class OwnBoard:
    def __init__(self, own, k, about, place, on):
        self.own, self.k, self.name, self.ohms = own, k, about["name"], about["ohms"]
        self.place, self.on, self.firmware = place, on, firmware(k)
        chance = np.random.default_rng(k)
        self.sits = turned(np.radians(chance.uniform(-ASKEW, ASKEW, 3)))        # the sensor in its board, which lies along the axes of its link
        self.off = chance.uniform(-OFF, OFF, 3)
        self.alive, self.runs, self.warm, self.since = True, False, [25.0, 25.0], 0.0
        self.lights, self.fan, self.pictures, self.beats, self.restarts, self.hit = (0, 0, 0, 0), False, [], [], 0, np.zeros(3)
        self.port = own.line.join(self.name, self._hear)
        self._keep = SEND(self._send), DOES(self._does)

    # ---- power and program
    def power(self, on):
        self.port.on, self.runs = on, False
        self.port.take_back()
        if on:
            self.own.arm.clock.after(STARTS, self._begin)
        else:
            self.lights, self.fan = (0, 0, 0, 0), False

    def _begin(self):
        self.since, self.runs = self.own.arm.clock.now, True
        self.firmware.pc_board(*self._keep)
        self.firmware.board_start(self.ohms)

    def _send(self, cob, size, data):
        return len(self.port.waiting) < self.port.room and self.port.send(Frame(cob, bytes(data[:size])))

    def _hear(self, frame):
        if self.alive and self.runs:
            self.firmware.board_frame(Frame_(frame.id, len(frame.data), (c_uint8 * 8)(*frame.data)))

    def _does(self, what, value):
        now = self.own.arm.clock.now
        if what == 0:
            self.restarts += 1
            self.runs = False
            self.own.arm.clock.after(STARTS, self._begin)
        elif what == 1:
            self.beats.append(now)
        elif what == 2:
            self.pictures.append(now)
        elif what == 3:
            self.fan = bool(value)
        elif what == 4:
            self.lights = (value >> 16 & 255, value >> 8 & 255, value & 255, value >> 24 & 255)

    # ---- what it senses
    def feels(self):
        """Turning in degrees a second and pushing in g, as the sensor has them: along its own axes, with its offset."""
        m, d, spin, push = self.own.arm.model, self.own.arm.data, np.zeros(6), np.zeros(6)
        mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_XBODY, self.on, spin, 1)
        mujoco.mj_objectAcceleration(m, d, mujoco.mjtObj.mjOBJ_XBODY, self.on, push, 1)
        w = spin[:3]
        here = push[3:] + cross(push[:3], self.place) + cross(w, cross(w, self.place))
        return self.sits.T @ np.degrees(w), self.sits.T @ here / G + self.off + self.hit

    def _sample(self, counts):
        if self.alive and self.runs:
            turn, push = self.feels()
            both = [np.clip(np.round(v / one), -32768, 32767).astype(int) for v, one in ((turn, counts[0]), (push, counts[1]))]
            self.firmware.board_felt(*((c_int16 * 3)(*v) for v in both))

    def _tick(self):
        if self.alive and self.runs:
            j = self.own.arm.joints[self.k]
            amps = abs(j.motor.torque * j.motor.speed) / max(self.own.volts, 1.0)          # what it does to the arm: no losses in it
            senses = Senses((c_int16 * 2)(*(round(w * 10) for w in self.warm)), round(self.own.volts * 100), round(amps * 100))
            self.firmware.board_tick(round((self.own.arm.clock.now - self.since) * 1000), senses)


class OwnBoards:
    def __init__(self, arm, line):
        """The controller has to have joined the line before: it sits at its head."""
        self.arm, self.line, self.text, self.volts = arm, line, buses.load(), 0.0
        shapes = {s["name"]: s for s in bought.shapes(("boards",))}
        stands = mujoco.MjData(arm.model)
        mujoco.mj_forward(arm.model, stands)                    # the arm as drawn
        self.all = []
        for k, about in enumerate(self.text["board"]):
            shape = shapes[about["shape"]]
            on = 0 if shape["on"] == "bench" else arm.model.body(f"link{shape['on'][1:]}").id
            place = stands.xmat[on].reshape(3, 3).T @ (bought.centre(shape) / 1000 - stands.xpos[on])
            self.all.append(OwnBoard(self, k, about, place, on))
        own = self.text["own"]
        self.counts = own["turn"], own["push"] / 1000
        arm.beside.append(self)
        arm.clock.every(0.001, self._tick)
        arm.clock.every(SAMPLES, self._sample, first=SAMPLES * 0.75)        # between two syncs: the edge of the beat sets it

    def __getitem__(self, name):
        return next(b for b in self.all if b.name == name)

    def power(self, volts):
        was, self.volts = self.volts, volts
        if (volts > 0) != (was > 0):
            for b in self.all:
                b.power(volts > 0)

    def _tick(self):
        for b in self.all:
            b._tick()

    def _sample(self):
        if any(b.alive and b.runs for b in self.all):
            mujoco.mj_rnePostConstraint(self.arm.model, self.arm.data)
            for b in self.all:
                b._sample(self.counts)
