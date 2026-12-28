"""Our own boards on their line, CAN C, and the tool on its line behind the forearm board: each runs its own firmware (Firmware/), built for the PC, and feels,
warms up and shines as it would in the arm.

    own = OwnBoards(arm, line)                  # Board() of control_board.py makes them, board.own, unless told not to; they start with the arm's power
    own["T board at J2"].alive = False          # its processor has stopped
    own["T board at J2"].warm = [75.0, 25.0]    # °C at its two sensors
    own["T board at J2"].lights                 # (red, green, blue, how bright of 31), as its lights show it now
    own["T board at J2"].pictures               # when it gave its camera a pulse, s
    own["T board at J2"].on_in = "next board"   # the wire on its lug "in" is the one that goes on to the next board, or "its joint"'s, and what brings the 48 V is where that belongs
    own["forearm board"].on_in = "nothing"      # nobody has put a wire there: the 48 V come in by another plus
    own["T board at J2"].measures = False       # the part that measures the amps is dead
    own["forearm board"].eight = False          # the part with the eight inputs is silent: no volts, no amps, no warmth, no word of a tool
    own.mount.put_on("hotend")                  # a tool of arm/buses.toml on the flange, its ring shut. put_on(None) takes it off
    own.mount.ring = False                      # the ring is not shut any more
    own.mount.wire = "broken"                   # or "metal", of "tool present"
    own.mount.guards = False                    # the circuit's part that watches that wire is dead, and lets every "on" pass
    own.mount.power                             # whether the 48 V are on there. The circuit gives them only while a tool with the right resistor is on and its ring is shut
    own.tool                                    # the board in the tool, or None
    own.up = np.array([0.1, 0.0, 0.995])        # the bench leans. The arm's own model does not feel it, only the sensors do

What the motion sensor feels comes from the arm that moves in the simulator: its link's turning and pushing at the place of the board, gravity in it, along the
sensor's own axes as the board is drawn, with its offset and lying a little askew. What the tool weighs is not in here: that is the arm's model. Nor are the time from the edge to the sample, noise, a board that shakes on its screws.
"""

from __future__ import annotations

import ctypes
import math
import os
import shutil
from ctypes import CFUNCTYPE, POINTER, c_bool, c_int, c_int16, c_int32, c_uint, c_uint8, c_uint16, c_uint32
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

import bus_arm  # noqa: F401  (it knows the way to arm/)
import bought
import buses
from can_bus import Frame, Line
from magnets import Magnet
from new_program import NewProgram
from supply import BACK, COPPER, FORTH

REPO = Path(__file__).resolve().parents[1]
STARTS = 0.002                  # s from its power until its firmware runs (assumed)
ANSWERS = 0.010                 # s it goes on after "yes, I try the new program", so that this gets out (Firmware/shared/chip/program.c)
TRIAL = 16.7                    # s a program on trial has, whatever it does: the chip's watchdog, set by its own start-up program (Raspberry Pi, pico-bootrom-rp2350, varm_launch_image.c)
EMPTIES, WRITES_A_PAGE = 0.045, 0.0004    # s to empty 4 KB of flash and to write 256 bytes, as such chips' data sheets have it as usual; at the worst 0.4 and 0.003. The program does nothing else meanwhile,
#                               and what it hears waits, up to so many frames (Firmware/shared/chip/can.c):
WAIT = 256
KEEPS = 0.85                    # s until the chip has written down that a program is kept, at the worst: it empties 4 KB, writes them, and empties the first 4 KB of the old one. Nothing else runs meanwhile
SAMPLES = 0.002                 # s between two samples of the motion sensor
ASKEW, OFF = max(buses.load()["gravity"]["askew"]), buses.load()["gravity"]["off"] / 1000        # degrees and g: how a sensor sits, and what it reads at rest, at most
TOOL_AT = np.array([0.0, 0.0, 0.03])        # m from the tool face: where a tool's board sits (assumed)
G = 9.81
SEND, DROP, BROKEN, DOES = CFUNCTYPE(c_bool, c_int, c_int, c_int, POINTER(c_uint8)), CFUNCTYPE(None, c_int), CFUNCTYPE(c_uint, c_int), CFUNCTYPE(c_int, c_int, c_int)
POWER, WRITES = CFUNCTYPE(None, c_bool), CFUNCTYPE(c_int, c_int, POINTER(c_uint8))
WAITS, DRIVEN = 4.0, 2.5         # W a joint takes while it waits, a guess between 3 and 5, and more with its drive on, a guess at the least of it (Hardware/boards/t-board/README.md)
ITSELF, TOOL = 0.6, 0.1         # W one of our boards takes; A the tool does, of the 48 V (both assumed)
ZERO = 0.3                      # A a board may read with nothing flowing (the same page)
FIRST = 0.013                   # s from when its firmware runs until the part with the eight inputs has said something for the first time (Firmware/shared/chip/eight.c)
MEANS = 64                      # readings in a mean, one each ms (Firmware/shared/reads.c)
READS = 0.01                    # s between two looks at the amps; what a board says is the mean of the last few
COMES = 0.35                    # s from "on" until the tool has its 48 V, at most (Hardware/boards/forearm-board/README.md)
EMPTIES = 0.07                  # s in which two resistors take the volts at the tool down to a third: under 5 V after 0.16 (the same page)


class Frame_(ctypes.Structure):
    _fields_ = [("id", c_uint16), ("size", c_uint8), ("data", c_uint8 * 8)]


class Senses(ctypes.Structure):
    _fields_ = [("warm", c_int16 * 2), ("volts", c_uint16), ("amps", c_int16)]


class MountSenses(ctypes.Structure):
    _fields_ = [("anew", c_bool), ("reads", c_int32), ("volts", c_uint16), ("between", c_uint16), ("amps", c_int16), ("power", c_bool)]


@lru_cache(None)
def firmware(which, program="t-board", other_text=False):
    """A library keeps its memory once in a program, as a chip does. So each board gets a file of its own."""
    import build
    whole = build.pc(program, other_text)
    own = whole.with_name(f"{whole.stem}-{which}{whole.suffix}")
    if not own.exists():
        fresh = own.with_name(f"{own.name}.{os.getpid()}")
        shutil.copyfile(whole, fresh)
        try:
            fresh.rename(own)                   # never over one that is there, as in Firmware/build.py
        except OSError:                         # another program has just made it
            if not own.exists():
                raise
            fresh.unlink()
    lib = ctypes.CDLL(str(own))
    lib.board_frame.argtypes, lib.board_felt.argtypes, lib.board_tick.argtypes = [POINTER(Frame_)], [c_int16 * 3, c_int16 * 3], [c_uint32, POINTER(Senses)]
    if program == "t-board":
        lib.t_board_start.argtypes, lib.t_board_tick.argtypes = [c_uint32], [c_uint32, POINTER(Senses), c_int32, c_int32, c_int16]
    elif program == "tool":
        lib.tool_start.argtypes, lib.tool_tick.argtypes = [c_uint8, c_uint32], [c_uint32, POINTER(Senses), c_int16]
    else:
        lib.forearm_start.argtypes, lib.forearm_frame.argtypes, lib.forearm_tool_frame.argtypes = [c_uint32], [POINTER(Frame_)], [POINTER(Frame_)]
        lib.forearm_tick.argtypes = [c_uint32, POINTER(Senses), POINTER(MountSenses)]
    return lib


class Program:
    """What lies in one of a board's two places for programs. What may be wrong with it: hangs = after so many seconds, restarts = the same, deaf = it hears nothing of its lines,
    silent = it brings nothing onto them. bytes: what stands for it in the flash, and in the file that goes over the line."""

    made = 0

    def __init__(self, runs, hangs=None, restarts=None, deaf=False, silent=False, size=20 * 1024):
        self.runs, self.hangs, self.restarts, self.deaf, self.silent, self.whole = runs, hangs, restarts, deaf, silent, True
        Program.made += 1
        self.bytes = np.random.default_rng(Program.made).bytes(size)        # no two alike, and the same in every run
        self.which = Program.made                                           # as a board says it (Firmware/build.py works it out from what a real one is made from)


def framed(frame):
    return Frame_(frame.id, len(frame.data), (c_uint8 * 8)(*frame.data))


def turned(v):
    """The rotation by the vector v, radians."""
    out = np.zeros(9)
    mujoco.mju_quat2Mat(out, np.array([np.cos(np.linalg.norm(v) / 2), *(np.sin(np.linalg.norm(v) / 2) * v / max(np.linalg.norm(v), 1e-12))]))
    return out.reshape(3, 3)


def cross(a, b):
    """numpy's own takes ten times as long for a single one."""
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


class OwnBoard:
    """What every one of them has and does, and the T board with it."""

    def __init__(self, own, k, about, place, on, line=None, program="t-board"):
        lies = own.lies.get(about["name"], (None, np.eye(3)))[1]                # a board that is not drawn yet: along the axes of its link
        self.own, self.k, self.name, self.ohms, self.number = own, k, about["name"], about.get("ohms"), 1000 + k
        self.kind = [*dict.fromkeys(b["kind"] for b in own.text["board"])].index(about["kind"]) + 1      # as the firmware counts them (Firmware/shared/describe.py)
        self.place, self.on, self.what = place, on, program
        self.program, self.other = Program(firmware(k, program)), bytearray(b"\xff" * self.PLACE)      # the one that starts, and what lies in the other place
        self.missed = 0                                         # ms in which it did nothing but write its flash
        self.trial, self.keeping = None, False                  # the program on trial, and whether the chip is writing down that it is kept
        self.sent, self.waits, self.busy, self.spoils = {}, [], 0.0, lambda at, page: page        # programs that may come over the line, by their bytes; frames that wait while the flash is written, until when; what is wrong with its flash
        chance = np.random.default_rng(k)
        self.sits = turned(np.radians(chance.uniform(-ASKEW, ASKEW, 3))) @ lies  # the sensor on its link
        self.off = chance.uniform(-OFF, OFF, 3)
        self.on_in, self.measures, self.zero, self.amps = "48 V", True, chance.uniform(-ZERO, ZERO), 0.0
        self.pushes, self.pushed = [], 0.0                      # A of the clamp in the last ms, and in the last mean over MEANS of them
        its = next((at for at in buses.marks(own.text) if at["board"] == self.name), None)
        self.magnet = Magnet(own.arm, its, k) if its else None  # the mark that its joint finds its zero by
        self.alive, self.runs, self.warm, self.since, self.eight = True, False, [25.0, 25.0], 0.0, True
        self.lights, self.fan, self.pictures, self.beats, self.restarts, self.hit = (0, 0, 0, 0), False, [], [], 0, np.zeros(3)
        self.port = (line or own.line).join(self.name, self._hear)
        self.port.done = lambda: self._sent(0)
        self.ports = [self.port]                                # as the firmware counts its lines
        self._keep = SEND(self._send), DROP(lambda line: self.ports[line].take_back()), BROKEN(lambda line: self.ports[line].broken), DOES(self._does), WRITES(self._writes)

    # ---- power and program
    PLACE = 1 << 20                                             # bytes of each of the two places (Firmware/build.py)
    firmware = property(lambda self: (self.trial or self.program).runs)

    def new(self, what="", other_text=False, size=20 * 1024, **wrong):
        """A new program for this board, as a file for the line (Software/link.py, NewProgram): what = which one, its own if nothing is said."""
        what = what or self.what
        program = Program(firmware(f"{self.k}-new", what, other_text), size=size, **wrong)
        self.sent[program.bytes] = program
        return program

    def takes(self, what="", other_text=False, **wrong):
        """It lies in the other place already, whole, and the leader has just said "try it"."""
        program = self.new(what, other_text, **wrong)
        self.other[:len(program.bytes)] = program.bytes
        self._starts_anew(program)
        return program

    def _writes(self, at, page):
        """Its flash: 4 KB at a time are emptied, and what is written can only lose ones."""
        if at % 4096 == 0:
            self.other[at:at + 4096] = b"\xff" * 4096
            self.busy = max(self.busy, self.own.arm.clock.now) + EMPTIES
        self.busy = max(self.busy, self.own.arm.clock.now) + WRITES_A_PAGE
        new = bytes(page[:256])
        self.other[at:at + 256] = bytes(a & b for a, b in zip(self.other[at:at + 256], self.spoils(at, new)))
        if len(self.waits) == 0:
            self.own.arm.clock.after(self.busy - self.own.arm.clock.now, self._hears_on)
        return self.other[at:at + 256] == new

    def _hears_on(self):
        """What came while the flash was written, one after the other, until something is written again."""
        while self.waits and self.own.arm.clock.now >= self.busy - 1e-9:
            self._hear(self.waits.pop(0))
        if self.waits:
            self.own.arm.clock.after(max(self.busy - self.own.arm.clock.now, 1e-5), self._hears_on)

    def _starts_anew(self, trial=None):
        """Only the program that runs can say which one it is to be. Whatever else starts the board anew starts the one that is kept."""
        self.restarts += 1
        self.waits, self.busy, self.missed = [], 0.0, 0
        self.runs, self.trial = False, trial
        self.own.arm.clock.after(STARTS, self._begin)
        if trial:
            self.own.arm.clock.after(TRIAL, lambda: self.trial is trial and not self.keeping and self.port.on and self._starts_anew())

    def _keeps(self):
        self.runs, self.keeping, kept = False, True, self.trial

        def written():
            if self.keeping:
                self.program, self.other[:], self.trial, self.keeping, self.runs = kept, b"\xff" * self.PLACE, None, False, True      # the chip empties the beginning of the old one
                for line in range(len(self.ports)):
                    self._sent(line)
        self.own.arm.clock.after(KEEPS, written)

    def power(self, on):
        self.trial, self.keeping, self.waits, self.busy = None, False, [], 0.0
        self.port.on, self.runs = on, False
        self.port.take_back()
        self.plugged, self.was = self.own.arm.clock.now, None
        if on:
            self.own.arm.clock.after(STARTS, self._begin)
        else:
            self.lights, self.fan = (0, 0, 0, 0), False

    def _begin(self):
        if not self.port.on:
            return                                              # the power went again before it had started
        self.since, self.runs = self.own.arm.clock.now, (self.trial or self.program).hangs != 0
        if not self.runs:
            return
        self.firmware.pc_board(*self._keep)
        self._start()

    def _start(self):
        self.firmware.t_board_start(self.number)

    def _reads_plug(self):
        """mV at the input that says where it is: it fills up from zero once the power is there, 100 nF behind what is around it."""
        plug = self.own.text["plug"]
        seen = plug["over"] * self.ohms / (plug["over"] + self.ohms)
        return round(1000 * plug["supply"] * seen / plug["over"] * (1 - math.exp((self.plugged - self.own.arm.clock.now) / (seen * 100e-9))))

    def _send(self, line, cob, size, data):
        port = self.ports[line]
        if self.trial and self.trial.silent:
            return True
        return len(port.waiting) < port.room and port.send(Frame(cob, bytes(data[:size])))

    def _sent(self, line):
        if self.alive and self.runs:
            self.firmware.lines_sent(line)

    def _hear(self, frame):
        if self.alive and self.runs and not (self.trial and self.trial.deaf):
            if self.own.arm.clock.now < self.busy - 1e-9:
                self.waits += [frame] if len(self.waits) < WAIT else []
            else:
                self._takes_in(frame)

    def _takes_in(self, frame):
        self.firmware.board_frame(framed(frame))

    def _does(self, what, value):
        now = self.own.arm.clock.now
        if what == 0:
            self._starts_anew()
        elif what == 1:
            self.beats.append(now)
        elif what == 2:
            self.pictures.append(now)
        elif what == 3:
            self.fan = bool(value)
        elif what == 4:
            self.lights = (value >> 16 & 255, value >> 8 & 255, value & 255, value >> 24 & 255)
        elif what == 5:
            return bool(self.trial) and not self.keeping
        elif what == 6:
            self._keeps()
        elif what == 8:
            return (self.trial or self.program).which
        elif what == 7:                                         # the chip starts only what is whole, and else the old one again
            new = next((program for program in self.sent.values() if self.other.startswith(program.bytes)), None)
            self.own.arm.clock.after(ANSWERS, lambda: self.port.on and self._starts_anew(new))
        return 0

    # ---- what it senses
    def feels(self):
        """Turning in degrees a second and pushing in g, as the sensor has them: along its own axes, with its offset. The push is the mean since the last sample, as the sensor's
        own filter makes it: so no knock falls between two samples."""
        m, d, spin, now = self.own.arm.model, self.own.arm.data, np.zeros(6), self.own.arm.clock.now
        mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_XBODY, self.on, spin, 0)
        turned_ = d.xmat[self.on].reshape(3, 3)
        moves = spin[3:] + cross(spin[:3], turned_ @ self.place)
        push = (moves - self.was[1]) / (now - self.was[0]) if self.was and now - self.was[0] < 0.003 else np.zeros(3)
        self.was = now, moves
        push += G * self.own.up
        return self.sits.T @ turned_.T @ np.degrees(spin[:3]), self.sits.T @ turned_.T @ push / G + self.off + self.hit

    def _sample(self, counts):
        if self.alive and self.runs:
            turn, push = self.feels()
            both = [np.clip(np.round(v / one), -32768, 32767).astype(int) for v, one in ((turn, counts[0]), (push, counts[1]))]
            self.firmware.board_felt(*((c_int16 * 3)(*v) for v in both))

    def reads_amps(self):
        self.amps += (self._flows() - self.amps) / 5

    def _now(self):
        """A, one reading: only the push of the clamp is quicker than the mean. It hangs on the base's T board, and its amps come in with the rest, if by the right plug."""
        return self.amps + (self.own.clamp.takes() if self.k == 0 and self.measures and self.on_in == "48 V" else 0.0)

    def _mean(self):
        self.pushes.append(self._now() - self.amps)
        if len(self.pushes) == MEANS:
            self.pushed, self.pushes = sum(self.pushes) / MEANS, []
        return self.amps + self.pushed

    def _flows(self):
        """What flows in by the plug "48 V in": all that is fed from here on, and with another wire on it only what that one carries, backwards."""
        own, k = self.own, self.k
        watts = {"48 V": lambda: own.takes(k), "next board": lambda: -own.takes(k + 1), "its joint": lambda: -own.joint_takes(k), "nothing": lambda: 0.0}[self.on_in]()
        return watts / max(own.volts, 1.0) + self.zero if self.measures else 0.0

    def _tick(self):
        goes = self.trial or self.program
        if self.runs and goes.restarts is not None and self.own.arm.clock.now - self.since >= goes.restarts:
            self._starts_anew()
        self.runs = self.runs and (goes.hangs is None or self.own.arm.clock.now - self.since < goes.hangs)
        if self.own.arm.clock.now < self.busy:
            self.missed += 1
        elif self.alive and self.runs:
            none, said = self.own.text["own"]["no_value"], self.measured()
            senses = Senses((c_int16 * 2)(*(none if w is None or not said else round(w * 10) for w in self.warm)), round(self.own.volts * 100) * said, round(self._mean() * 100) * said)
            ms, missed, self.missed = round((self.own.arm.clock.now - self.since) * 1000), self.missed, 0
            for late in range(missed, -1, -1):                  # it makes up for each, all with what it reads now (Firmware/shared/chip/board_chip.c)
                self._goes_on(ms - late, senses, late == missed)

    def measured(self):
        """Whether the part with the eight inputs says something."""
        return self.eight and self.own.arm.clock.now - self.since >= FIRST

    def _goes_on(self, ms, senses, anew):
        magnet = round(self.magnet.reads()) if self.magnet and self.measured() else -1
        self.firmware.t_board_tick(ms, senses, self._reads_plug() if self.measured() else -1, magnet, round(100 * self._now()) if self.measured() else 0)


class ForearmBoard(OwnBoard):
    def __init__(self, own, k, about, place, on, tool_line):
        super().__init__(own, k, about, place, on, program="forearm-board")
        self.tool_port = tool_line.join(self.name, self._hear_tool)
        self.tool_port.done = lambda: self._sent(1)
        self.ports.append(self.tool_port)
        self._keep_too = POWER(own.mount.switch)

    def power(self, on):
        self.tool_port.on = on
        if not on:
            self.own.mount.switch(False)
        super().power(on)

    def _start(self):
        self.firmware.pc_forearm(self._keep_too)
        self.sees = float(self.own.mount.reads)                 # mV behind the input's filter
        self.firmware.forearm_start(self.number)

    def _takes_in(self, frame):
        self.firmware.forearm_frame(framed(frame))

    def _hear_tool(self, frame):
        if self.alive and self.runs:
            self.firmware.forearm_tool_frame(framed(frame))

    def _goes_on(self, ms, senses, anew):
        mount = self.own.mount
        self.sees += (mount.reads - self.sees) * (1 - math.exp(-1 / mount.present["filter"]))
        said = self.measured()
        self.firmware.forearm_tick(ms, senses, MountSenses(anew and said, -1 if not said else mount.misread or round(self.sees), round(100 * mount.has) * said, round(100 * mount.between) * said, round(100 * TOOL) * mount.power * said,
                                                           mount.remembers and mount.tells))


class ToolBoard(OwnBoard):
    def __init__(self, own, k, about, place, on, line, kind):
        super().__init__(own, k, about, place, on, line=line, program="tool")
        self.kind, self.number = kind, 5000 + kind
        self.nozzle = 25.0                                      # °C, None = its sensor gives nothing

    def _start(self):
        self.firmware.tool_start(self.kind, self.number)

    def _goes_on(self, ms, senses, anew):
        self.firmware.tool_tick(ms, senses, self.own.text["own"]["no_value"] if self.nozzle is None else round(self.nozzle * 10))

    def _flows(self):
        return 0.0


class Mount:
    """The tool mount: which tool is on, the ring, the wire that tells, and the switches of the 48 V: a circuit that remembers what it was asked for last, and forgets
    it when there is no tool or its ring is not shut."""

    def __init__(self, own):
        self.own, self.name, self._ring, self._wire, self.power = own, None, True, "good", False
        self.remembers, self.went, self.moved, self.asks = False, -9.0, -9.0, 0        # what the circuit was asked for last; when the 48 V went, and the ring moved; how often
        self.shorted, self.tries, self.too_soon = False, 0, 0   # a short in the tool: the switch lets go at once. "on"s, and those that came before the switch had forgotten the last short, or while the ring was still moving
        self.tells = True                                       # False: the pin that says what the circuit remembers is dead, and reads low
        self.guards, self.tested = True, 0                      # tested: "on"s with no tool there, which the circuit has to refuse
        self._touching = False                                  # a probe's contact is open: it touches something
        self.stuck = False                                      # the ring's switch is stuck shut
        self.volts = None                                       # V the forearm board reads at the tool while its switch is on, when they are not what they should be: function of the time
        self.misread = None                                     # mV the forearm board reads by mistake; the circuit does not
        self.first_sticks, self.empties, self.had = False, True, False      # its first switch lets everything through; the part that empties the tool is well; it has had them
        self.tube = False                                       # a tool that is fed along its tube has its supply
        self.present, self.tools = own.text["present"], {t["name"]: t for t in own.text["tool"]}

    def put_on(self, name, ring=True, ohms=None, kind=None):
        """ohms and kind: when they are not what this tool should have."""
        self._sees(tool=False)
        self.name, self._ring, self._touching, self.own.tool = name, ring, False, None
        self.itself = ohms or name and self.tools[name]["ohms"]
        if name and self.tools[name]["speaks"]:
            self.own.tool, self.tube = self.own.tool_board(kind or self.tools[name]["kind"]), False
        self._sees()

    ring = property(lambda self: self._ring, lambda self, shut: (setattr(self, "_ring", shut), setattr(self, "moved", self.own.arm.clock.now), self._sees()))
    touching = property(lambda self: self._touching, lambda self, so: (setattr(self, "_touching", so), self._sees()))
    wire = property(lambda self: self._wire, lambda self, how: (setattr(self, "_wire", how), self._sees()))

    @property
    def ohms(self):
        if self._wire == "metal":
            return 0
        if self._wire == "broken" or self.name is None:
            return 10_000_000
        return (self.tools[self.name]["touch_ohms"] if self._touching else self.itself) + (0 if self._ring or self.stuck else self.present["ring"])

    @property
    def has(self):
        """V at the tool."""
        now = self.own.arm.clock.now
        if self.power:
            return self.volts(now) if self.volts else 48.0
        return 48.0 * (not self.empties or math.exp((self.went - now) / EMPTIES)) if self.had else 0.0

    @property
    def between(self):
        """V between the two switches."""
        return 48.0 if self.power or self.first_sticks else 0.0

    supplied = property(lambda self: self.power or self.tube, doc="The tool has what it lives on, wherever that comes from.")

    @property
    def fed(self):
        return self.tools[self.name]["fed"] if self.name else "none"

    def feeds(self, tube):
        """Whether the hot tool's 24 V are there now. The circuit has nothing to do with them."""
        tube = tube and self.fed == "tube" and not self.shorted     # that supply holds its current in a short, and nothing starts on it
        if self.own.tool and tube != self.tube:
            self.own.tool.power(tube)
        self.tube = tube

    @property
    def reads(self):
        """mV on the wire."""
        return round(1000 * self.present["supply"] * self.ohms / (self.ohms + self.present["over"]))

    def switch(self, on):
        now = self.own.arm.clock.now
        if on and not self.remembers:
            low, high = self.present["window"]
            self.tested, self.tries = (self.tested, self.tries + 1) if low < self.ohms < high else (self.tested + 1, self.tries)
            self.too_soon += now - self.moved < self.own.text["tool_power"]["steady"] / 1000 - 0.002
            self.too_soon += now - self.went < self.own.text["tool_power"]["off_for"] / 1000 - 0.002
            self.asks += 1
            self.own.arm.clock.after(COMES, lambda asks=self.asks: self._come(asks))
        self.remembers = on
        self._sees()

    def _come(self, asks):
        if self.remembers and asks == self.asks and not self.shorted:
            self._has(True)

    def _sees(self, tool=True):
        """Within a moment, whatever any program says."""
        low, high = self.present["window"]
        self.remembers = self.remembers and (not self.guards or tool and low < self.ohms < high)
        if not self.remembers:
            self._has(False)

    def _has(self, power):
        if power != self.power:
            self.power = power
            self.went, self.had = self.went if power else self.own.arm.clock.now, True
            if self.own.tool and self.fed == "mount":
                self.own.tool.power(power)


class Clamp:
    """The board at the arm's foot, and its trial (Hardware/boards/clamp/README.md). how: "well", "dead", or "stuck on" from its next push until its fuse has opened, which leaves it dead."""

    LASTS, AMPS, FUSE = 0.006, 7.0, 3.0                         # s and A of a push; s until the fuse opens if it does not end

    def __init__(self, own):
        self.own, self.how, self.pushed, self.pushes = own, "well", -9.0, 0

    def push(self):
        self.pushed, self.pushes = self.own.arm.clock.now, self.pushes + 1

    def takes(self):
        since = self.own.arm.clock.now - self.pushed
        if self.how == "stuck on" and since >= self.FUSE and self.pushed > 0:
            self.how = "dead"
        return 0.0 if self.how == "dead" or not self.own.volts else self.AMPS * (0.001 <= since < (self.FUSE if self.how == "stuck on" else self.LASTS))


class OwnBoards:
    def __init__(self, arm, line):
        """The controller has to have joined the line before: it sits at its head."""
        self.arm, self.line, self.text, self.volts, self.lies = arm, line, buses.load(), 0.0, buses.motion_sensors()
        self.up = np.array([0.0, 0.0, 1.0])
        self.tool_line, self.tool, self.mount, self._tool_boards = Line(arm.clock, self.text["tool_line"]["line"]), None, None, {}
        self.mount, self.clamp = Mount(self), Clamp(self)
        shapes = {s["name"]: s for s in bought.shapes(("boards",))}
        stands = mujoco.MjData(arm.model)
        mujoco.mj_forward(arm.model, stands)                    # the arm as drawn
        self.all = []
        for k, about in enumerate(self.text["board"]):
            if "shape" not in about:
                self.tool_at = k, about
                continue
            shape = shapes[about["shape"]]
            on = 0 if shape["on"] == "bench" else arm.model.body(f"link{shape['on'][1:]}").id
            place = stands.xmat[on].reshape(3, 3).T @ (bought.centre(shape) / 1000 - stands.xpos[on])
            self.all.append(OwnBoard(self, k, about, place, on) if about["kind"] == "T board" else ForearmBoard(self, k, about, place, on, self.tool_line))
        own = self.text["own"]
        self.counts = own["turn"], own["push"] / 1000
        arm.beside.append(self)
        arm.clock.every(0.001, self._tick)
        arm.clock.every(READS, lambda: [b.reads_amps() for b in self.all])
        arm.clock.every(SAMPLES, self._sample, first=SAMPLES * 0.75)        # between two syncs: the edge of the beat sets it

    def tool_board(self, kind):
        """The board in a tool: one for each kind, as long as the program runs."""
        if kind not in self._tool_boards:
            k, about = self.tool_at
            board = ToolBoard(self, k + kind, about, TOOL_AT, self.arm.model.body("tool").id, self.tool_line, kind)
            board.port.on = False
            self._tool_boards[kind] = board
        return self._tool_boards[kind]

    def new_programs(self, mark, **wrong):
        """One file for each kind of board on the arm, as they lie on the computer, by the kind. wrong: what is wrong with one as it runs on a board, by the board's name with _ for each space."""
        files = {}
        for b in self.all:
            program = b.new(**wrong.get(b.name.replace(" ", "_"), {}))
            its = files.setdefault(b.kind, NewProgram(b.kind, mark, program.bytes, program.which))
            program.bytes, program.which = its.bytes, its.which     # the boards of one kind get the same file, and each has a memory of its own here
            b.sent[its.bytes] = program
        return files

    def __getitem__(self, name):
        return next(b for b in self.all if b.name == name)

    def joint_takes(self, i):
        """W: what it lives on, what its winding loses, and what it does to the arm. A joint that lowers something gives some of that back."""
        motor = self.arm.motors[i]
        if motor.how != "driven":
            return WAITS
        work = motor.torque * motor.speed
        return WAITS + DRIVEN + COPPER[i] * (motor.torque / self.arm.about[i]["spec"]["rated_torque"]) ** 2 + (work / FORTH if work > 0 else work * BACK)

    def takes(self, k):
        """W: all that the 48 V feed from the board k on. The forearm board feeds the three joints of the wrist, and the tool."""
        return sum(self.joint_takes(i) for i in range(k, len(self.arm.motors))) + ITSELF * (len(self.all) - k) + 48.0 * TOOL * self.mount.power

    def power(self, volts):
        was, self.volts = self.volts, volts
        if (volts > 0) != (was > 0):
            for b in self.all:
                b.power(volts > 0)

    def _all(self):
        return [*self.all, self.tool] if self.tool else self.all

    def _tick(self):
        self.mount.feeds(self.arm.box.feeds)
        for b in self._all():
            b._tick()

    def _sample(self):
        for b in self._all():
            b._sample(self.counts)
