"""An EYOU joint as the controller meets it: its end of the CAN line, its settings, its states, its faults and its brake.

    joint = Joint(clock, line, node=1, motor=Bench(), rated=(0.85, 5000), geared=70.7)
    joint.power(48.0)                           # two seconds later it says that it is there

It answers from EYOU's papers (Hardware/vendor/): what objects it has, their types and which may ride in a PDO come from the EDS file, what they do from
the communication manual v1.12, "C" below, and the user manual v1.27, "U". Only what the arm's controller needs is in here: classic CAN, the stream of
angles (mode 8), settings, sync, heartbeats, the safe stop, faults, the brake. Anything else asked of it raises NotInTheModel, so that nobody takes a
guess for an answer.

It ships as badly as the papers allow: where the two manuals disagree it takes the worse one, so that a controller that forgets a setting is found out.

Assumed, because no paper says it (docs/todo.md, section 3, has what the bench must tell):
- the safe stop takes the drive away at once
- on its way to a stand the brake is told to shut as soon as the joint stands, and the drive holds on for the time in 0x2114, "Out Brake Engage Time": what EYOU calls the time from
  the brake's output going off to the motor without current. When the drive goes in between, the brake is on its way already
- without a new target it keeps to the last one
- it walks from one target to the next in a straight line over the time in 0x60C2; the average over 0x2201 comes after that
- the loops behind that, the motor's current and the warmth are the motor's, below: a stand-in, not EYOU's figures
- it answers a question about a setting within a millisecond
- its gear passes the same share of the torque both ways
- it slows down at 0x2107 whichever setting made it slow down, and falls when the papers leave a doubt: arm/buses.toml sets them all alike
- of its current limits, the one for both ways (0x2408) and the one for that way (0x2409, 0x240A), the lower one counts; forwards is where its angle rises
- its own turning limits work only with 0x2532 at 1: whoever leads it must not count on them
- where it stands becomes its zero (mode 6, C 4.7.4) with the drive off, on its brake, when nothing is wrong with it; saving takes it 0.1 s, and what was not saved is gone with the power
- its raw count (0x2771) is what the sensor on its output reads before any zero is taken off it, counted like its angle, and its four numbers (0x26A4 to 0x26A7) are its own and stay for good
- it wakes knowing where its output stands within one turn, not which turn. In which range it counts then no paper says: from `lowest` on, half a turn below its zero unless a test says
  otherwise. From there it counts on, past a turn too, until its power goes
- it is friendlier than a real one may be in one thing: it counts the way the arm does. A pass here says nothing about that
"""

from __future__ import annotations

import itertools
import math
import random
import re
import struct
from collections import deque
from functools import lru_cache
from pathlib import Path

from can_bus import Frame

EDS = Path(__file__).resolve().parents[1] / "Hardware" / "vendor" / "can" / "EYOU_ServoModule_261021_V0.66.eds"
_made = itertools.count(1)              # no two joints alike
PULSES, GEAR = 2 ** 19, 101             # for a turn of the output (U 1.3); the gear (0x26A2)
WAKES = 2.0                             # s from power to "I am there": more than 2 s (C, figure 4-1)
SAVES = 0.1                             # s until its memory has everything (assumed)
BITES = 0.15                            # s until a brake that is let go holds (U; as sim/dynamics.py)
TICK = 0.001                            # s: the joint's own round
LOW, HIGH = 24.0, 60.0                  # V: outside this it calls a fault (U 4.1.1)
FORMAT = {1: "?", 2: "b", 3: "h", 4: "i", 5: "B", 6: "H", 7: "I"}      # CANopen's types that fit in one frame

# What it ships with, where the EDS file's 0 is not to be believed. All from C, chapter 7, unless it says otherwise
SHIPPED = {
    (0x2008, 0): None, (0x26A0, 0): None,                   # its rated current and its number: given to Joint()
    (0x2103, 0): 0,                                         # C: 0, coasts. U: 3
    (0x2105, 0): 0, (0x2106, 0): 100, (0x2107, 0): 100_000, (0x2108, 0): 200,
    (0x2110, 0): 1, (0x2111, 0): 1, (0x2113, 0): 500, (0x2114, 0): 300, (0x2115, 0): 10,
    (0x2201, 0): 4000, (0x221A, 0): 0, (0x224B, 0): 1, (0x2301, 0): 9000,
    (0x253B, 0): 1,                                         # C: 1, on. U: 0
    (0x253C, 0): 0, (0x605A, 0): 6, (0x6065, 0): 0xFFFFFFFF, (0x60C2, 1): 1,
    (0x605B, 0): 0, (0x605C, 0): 0, (0x605E, 0): 0,         # C and the EDS file disagree on the first two
    (0x2100, 0): 1, (0x252A, 0): 1, (0x252E, 0): 1,
}
FAULTS = {                              # EYOU's name, what 0x603F and the alarm say, the bit in the error register
    "E123": (0x4210, 3, "the motor is too hot"), "E124": (0x4310, 3, "the drive is too hot"), "E126": (0x7121, 0, "stalled"),
    "E130": (0x3210, 2, "the line is too high"), "E131": (0x3220, 2, "the line is too low"), "E203": (0x7510, 0, "lost its first encoder"),
    "E212": (0x7514, 0, "its two encoders disagree"), "E301": (0x5454, 0, "safe stop"), "E302": (0x8611, 0, "too far behind its target"),
    "E406": (0x8130, 4, "no heartbeat from the controller"),
}
# reasons why a setting is refused (C, table 5-1)
NO_OBJECT, NO_SUB, READ_ONLY, SIZE, RANGE, NOT_NOW = 0x06020000, 0x06090011, 0x06010002, 0x06070010, 0x06090030, 0x08000022
NOT_IN_PDO, PDO_LONG, BAD_COMMAND = 0x06040041, 0x06040042, 0x05040001


class NotInTheModel(Exception):
    """The simulated joint was asked for something nobody has taught it."""


@lru_cache(1)
def objects():
    """Every object of the EDS file that fits in one frame: (index, sub) to its type, whether it can be written and ride in a PDO, and its value as shipped."""
    out = {}
    for head, body in re.findall(r"^\[([0-9A-Fa-f]{4}(?:sub[0-9A-Fa-f]+)?)\]\s*$(.*?)(?=^\[|\Z)", EDS.read_text(encoding="latin-1"), re.M | re.S):
        keys = dict(line.split("=", 1) for line in body.split("\n") if "=" in line)
        kind = int(keys.get("DataType", "0").strip() or "0", 16)
        if kind not in FORMAT:
            continue
        index, _, sub = head.partition("sub")
        value = keys.get("DefaultValue", "").strip() or "0"
        node = "$NODEID" in value
        value = int(value.replace("$NODEID", "0").replace("0+", "") or "0", 0)
        limits = [int(keys[k].strip(), 0) if keys.get(k, "").strip() else None for k in ("LowLimit", "HighLimit")]
        out[int(index, 16), int(sub or "0", 16)] = {"kind": kind, "writes": "W" in keys["AccessType"].upper(), "rides": keys.get("PDOMapping", "0").strip() == "1",
                                                    "value": value, "node": node, "limits": limits, "name": keys["ParameterName"].strip()}
    return out


class Bench:
    """The stand-in for motor, gear and load, for a joint on its own: it follows with a lag and never faster than it is asked to."""

    wound = 0.0                                         # rad by which the motor's side of the gear is ahead of the output

    def __init__(self, angle=0.0, lag=0.015):
        self.angle, self.speed, self.torque, self.warm, self.lag, self.how, self.wants = angle, 0.0, 0.0, (25.0, 25.0), lag, "held", angle

    def follow(self, angle, most):
        self.how, self.wants = "driven", angle

    def loose(self):
        self.how = "loose"

    def hold(self):
        self.how = "held"

    def step(self, seconds):
        before = self.angle
        if self.how == "driven":
            self.angle += (self.wants - self.angle) * (1 - math.exp(-seconds / self.lag))
        elif self.how == "loose":
            self.angle += self.speed * seconds
        self.speed = (self.angle - before) / seconds


class Joint:
    """rated = what its motor is rated for before the gear, N·m, and the current that goes with it, mA. geared = N·m at the output for each of the motor's."""

    def __init__(self, clock, line, node, motor, rated=(0.85, 5000), geared=70.7, name=None, steps_motor=True):
        self.clock, self.node, self.motor, self.rated, self.geared, self.name = clock, node, motor, rated, geared, name or f"joint {node}"
        self.port = line.join(self.name, self._hear, room=16)
        self.volts, self.safety, self.frozen, self.log = 0.0, [False, False], False, []         # safety: the 24 V on its two safe-stop inputs. In the arm nothing is in those sockets
        self.is_now(next(_made))
        self.saved, self.saved_zero = {}, 0     # what it keeps with the power off: its settings, and where it stands by the motor's count when it says 0
        self.lowest = -PULSES // 2      # pulses: the least it says of its angle when it wakes; it says less than a turn more than that
        self.ignores = set()
        self.alive = 0                  # counts its starts, so that nothing from an earlier one comes late
        self.steps_motor = steps_motor
        self.port.on = False
        self._start_over()
        clock.every(TICK, self._tick, first=TICK * (node % 8) / 8)          # each joint has a clock of its own, a little beside the others'

    # ---- what the test does to it from outside
    def is_now(self, number):
        """Which one it is of all that were ever made: its four numbers, and how its sensor sits in it. Another number, and it is another joint in the same place."""
        chance = random.Random(number)
        self.uid, self.sits = [chance.getrandbits(32) for _ in range(4)], chance.randrange(PULSES)

    def power(self, volts):
        """The voltage at its power plug."""
        was, self.volts = self.volts, volts
        if was < 5.0 <= volts:
            self._wake(WAKES)
        elif volts < 5.0 <= was:
            self._let_go()
            self.port.on = False
            self.port.take_back()
            self.state, self.net = "off", "off"
            self.alive += 1
            self._note("the power is gone")

    def fail(self, code):
        """Something inside it breaks, by EYOU's name for it: "E123"."""
        self._fault(code, stays=True)

    def ignore(self, index, sub=0):
        """From now on it says yes to this setting and does not take it, in a telegram neither."""
        self.ignores.add((index, sub))

    def heal(self):
        """What was broken inside is well again; the fault stays until it is reset."""
        self.broken = None

    def freeze(self):
        """Its processor hangs: it says nothing more and hears nothing, its drive keeps to where it was."""
        self.frozen = True
        self.port.take_back()

    # ---- starting
    def _start_over(self):
        self.od = {k: o["value"] + (self.node if o["node"] else 0) for k, o in objects().items()}
        self.od |= {k: v for k, v in SHIPPED.items() if v is not None}
        self.od |= {(0x2007, 0): round(self.rated[0] * 1000), (0x6076, 0): round(self.rated[0] * 1000), (0x2008, 0): self.rated[1], (0x2408, 0): 3 * self.rated[1], (0x2409, 0): 3 * self.rated[1], (0x240A, 0): 3 * self.rated[1], (0x26A0, 0): self.node}
        self.od |= self.saved
        self.zero = self.saved_zero
        self.state, self.net = "off", "off"
        self.word, self.fault, self.broken, self.warning = 0, None, None, False
        self.target = self.start = self.demand = None               # pulses
        self.smooth = deque(maxlen=1)
        self.asked, self.next, self.syncs = None, {}, 0
        self.synced = self.clock.now
        self.heard, self.opens, self.ending = {}, None, None
        self.beat = 0.0
        self.path, self.way, self.late = 0.0, 0.0, 0                # the way before it is smoothed; pulses the demand moved in the last round; rounds it was too far behind

    def _wake(self, seconds):
        self.alive += 1
        self._start_over()
        self.port.on = False
        alive = self.alive

        def there():
            if alive == self.alive and self.volts >= 5.0:
                self.port.on, self.state, self.net = True, "switch on disabled", "pre-operational"
                self.zero += (self.pulses() - self.lowest) // PULSES * PULSES
                self.beat = self.clock.now
                self._say(0x700 + self.node, b"\x00")
                self._note("is there")
        self.clock.after(seconds, there)

    def _note(self, text):
        self.log.append((self.clock.now, text))

    def _say(self, cob, data):
        self.port.send(Frame(cob, bytes(data)))

    # ---- where it stands
    def pulses(self, angle=None):
        return round((self.motor.angle if angle is None else angle) / (2 * math.pi) * PULSES) - self.zero

    def _live(self, key):
        """An object that tells how things are, not what was set."""
        index, _ = key
        if index == 0x6041:
            return self.status()
        if index in (0x6064, 0x6063):
            return self.pulses()
        if index == 0x2771:
            return (self.pulses() + self.zero + self.sits) % PULSES
        if index == 0x2775:
            return self.pulses(self.motor.angle + self.motor.wound)
        if 0x26A4 <= index <= 0x26A7:
            return self.uid[index - 0x26A4]
        if index == 0x606C:
            return round(self.motor.speed / (2 * math.pi) * PULSES)
        if index == 0x6077:
            return max(-32768, min(32767, round(self.motor.torque / self.geared / self.rated[0] * 1000)))
        if index == 0x6062:
            return round(self.demand) if self.demand is not None else self.pulses()
        if index == 0x60F4:
            return round(self.demand - self.pulses()) if self.demand is not None else 0
        if index == 0x6061:
            return self.od[0x6060, 0]
        if index in (0x2777, 0x6079):
            return round(self.volts * 1000)
        if index == 0x2735:
            return self._current(0x2409)
        if index == 0x2736:
            return -self._current(0x240A)                           # C allows it a minus sign, and does not say whether it has one
        if index == 0x2779:
            return round(self.motor.warm[0])
        if index == 0x277A:
            return round(self.motor.warm[1])
        if index == 0x603F or key == (0x2541, 1):
            return FAULTS[self.fault][0] if self.fault else 0
        if index == 0x1001:
            return (1 | 1 << FAULTS[self.fault][1]) if self.fault else 0
        return None

    def get(self, key):
        live = self._live(key)
        return self.od[key] if live is None else live

    def status(self):
        """The status word, as the answers of the worked example show it (C, table 7-5)."""
        word = {"off": 0, "switch on disabled": 0x1240, "ready": 0x1221, "switched on": 0x1233, "enabled": 0x1637, "quick stop": 0x1217,
                "fault reaction": 0x121F, "fault": 0x1208}[self.state]
        limited = self.od[0x2532, 0] == 1 and self.target is not None and not self.od[0x607D, 1] <= self.target <= self.od[0x607D, 2]
        return word | (0x0800 if limited else 0) | (0x0080 if self.warning else 0)

    # ---- what comes in
    def _hear(self, frame):
        if self.frozen or self.net == "off":
            return
        cob, data = frame.id, frame.data
        if cob == 0x000 and len(data) == 2 and data[1] in (0, self.node):
            self._network(data[0])
        elif cob == 0x080:
            self._sync()
        elif cob == 0x600 + self.node and self.net != "stopped" and len(data) == 8:
            if self.asked is not None:
                self._note("a second question came before the first was answered")
            self.asked = data
        elif 0x700 < cob < 0x780 and len(data) == 1:
            self.heard[cob - 0x700] = self.clock.now
        elif self.net == "operational":
            for n in range(4):
                if cob == self.od[0x1400 + n, 1] & 0x800007FF:
                    if self.od[0x1400 + n, 2] <= 240:
                        self.next[n] = data
                    else:
                        self._take(n, data)

    def _network(self, command):
        if command == 0x01:
            self.net = "operational"
        elif command == 0x02:
            self.net = "stopped"
        elif command == 0x80:
            self.net = "pre-operational"
        elif command in (0x81, 0x82):
            if self.state in ("enabled", "quick stop"):
                raise NotInTheModel("a reset over the network while the drive is on")
            if command == 0x81:
                self._wake(WAKES)
            else:                                                   # only what belongs to the line goes back to how it was
                self.od |= {k: o["value"] + (self.node if o["node"] else 0) for k, o in objects().items() if k[0] < 0x2000}
                self.net, self.heard = "pre-operational", {}
                self._say(0x700 + self.node, b"\x00")

    def _sync(self):
        if self.net != "operational":
            return
        self.syncs += 1
        for n in sorted(self.next):
            self._take(n, self.next[n])
        self.next = {}
        for n in range(4):
            cob, every = self.od[0x1800 + n, 1], self.od[0x1800 + n, 2]
            if not cob >> 31 and 1 <= every <= 240 and self.syncs % every == 0:
                self._say(cob & 0x7FF, b"".join(self._pack(k) for k in self._mapped(0x1A00 + n)))

    def _pack(self, key):
        return struct.pack("<" + FORMAT[objects()[key]["kind"]], self.get(key))

    def _mapped(self, index):
        return [(self.od[index, i] >> 16, self.od[index, i] >> 8 & 0xFF) for i in range(1, self.od[index, 0] + 1)]

    def _take(self, n, data):
        """A PDO for it: the values go to their objects, a target begins the way to it."""
        sizes = {key: struct.calcsize(FORMAT[objects()[key]["kind"]]) for key in self._mapped(0x1600 + n)}
        if len(data) < sum(sizes.values()):
            self._note("a PDO was too short")
            return
        for key, size in sizes.items():
            form = "<" + FORMAT[objects()[key]["kind"]]
            if key not in self.ignores:
                self._put(key, struct.unpack(form, data[:size])[0])
            data = data[size:]

    def _put(self, key, value):
        self.od[key] = value
        if key == (0x6040, 0):
            self._command(value)
        elif key in ((0x2110, 0), (0x2111, 0)) and self.state != "enabled":
            self._by_hand(self.od[0x2110, 0] == 0 and self.od[0x2111, 0] == 0)
        elif key == (0x607A, 0):
            self.start = self.pulses() if self.demand is None else self.path      # from where the way to the last one has got to
            self.target, self.synced = value, self.clock.now

    # ---- settings (SDO)
    def _answer(self):
        data, self.asked = self.asked, None
        command, index, sub = data[0], data[1] | data[2] << 8, data[3]
        key = (index, sub)

        def no(why):
            self._say(0x580 + self.node, bytes([0x80, *data[1:4]]) + struct.pack("<I", why))

        if key not in self.od:
            return no(NO_SUB if any(k[0] == index for k in self.od) else NO_OBJECT)
        o = objects()[key]
        size = struct.calcsize(FORMAT[o["kind"]])
        if command == 0x40:
            value = self._pack(key)
            return self._say(0x580 + self.node, bytes([0x43 | (4 - size) << 2, *data[1:4]]) + value.ljust(4, b"\0"))
        if command not in (0x23, 0x27, 0x2B, 0x2F):
            return no(BAD_COMMAND)
        if not o["writes"]:
            return no(READ_ONLY)
        if 4 - (command >> 2 & 3) != size:
            return no(SIZE)
        value = struct.unpack("<" + FORMAT[o["kind"]], data[4:4 + size])[0]
        if any(limit is not None and (value < limit if which == 0 else value > limit) for which, limit in enumerate(o["limits"])):
            return no(RANGE)
        why = self._may(key, value)
        if why:
            return no(why)
        if key == (0x2130, 0):
            if value == 1:
                kept, zero, alive = {k: v for k, v in self.od.items() if 0x2000 <= k[0] < 0x2700 and k != key and objects()[k]["writes"]}, self.zero, self.alive
                self.clock.after(SAVES, lambda: self._saves(kept, zero) if alive == self.alive else None)
        elif key not in self.ignores:
            self._put(key, value)
        return self._say(0x580 + self.node, bytes([0x60, *data[1:4], 0, 0, 0, 0]))

    def _saves(self, settings, zero):
        self.saved, self.saved_zero = settings, zero
        self._note("has saved its settings and its zero")

    def _may(self, key, value):
        """A setting's own rules: 0, or why not."""
        index, sub = key
        if index == 0x6060 and (value not in (0, 6, 8) or value == 6 and self.state in ("enabled", "quick stop", "fault reaction")):
            raise NotInTheModel(f"operating mode {value}{', switched on' if value == 6 else ''}")
        if index == 0x253B and value not in (0, 1, 3):              # 2, an alarm only, and 4, a stop with a ramp (U 89): we set neither
            raise NotInTheModel(f"safe stop mode {value}")
        if index == 0x2103 and value not in (0, 3):
            raise NotInTheModel(f"stopping mode {value}")               # U 6.5.5: only these two exist
        if index in (0x26A0, 0x26A1):
            raise NotInTheModel("a new number or speed on the line")
        if 0x1600 <= index < 0x1604 or 0x1A00 <= index < 0x1A04:        # the order the manual shows: switch it off, empty it, fill it, count it, switch it on
            if not self.od[index - 0x200, 1] >> 31:
                return NOT_NOW
            if sub == 0 and value:
                total = 0
                for entry in (self.od[index, i] for i in range(1, value + 1)):
                    k = (entry >> 16, entry >> 8 & 0xFF)
                    if k not in objects() or not objects()[k]["rides"] or (index < 0x1A00 and not objects()[k]["writes"]):
                        return NOT_IN_PDO
                    size = struct.calcsize(FORMAT[objects()[k]["kind"]])
                    if entry & 0xFF != 8 * size:                        # its length, in bits (C, table 2-13)
                        return NOT_IN_PDO
                    total += size
                if total > 8:
                    return PDO_LONG
            if sub and self.od[index, 0]:
                return NOT_NOW
        return 0

    # ---- on and off (C 4.4)
    def _command(self, word):
        rose, self.word = word & ~self.word, word
        if self.state == "fault":
            if rose & 0x80 and not self._still_wrong():
                self._clear()
            return
        if self.state in ("off", "fault reaction"):
            return
        if rose & 0x10 and self.od[0x6060, 0] == 6:
            self.zero += self.pulses()
            self._note("takes where it stands for its zero")
        low = word & 0x0F
        if not low & 2:
            wanted = "switch on disabled"
        elif not low & 4:
            wanted = "quick stop"
        else:
            wanted = {6: "ready", 14: "ready", 7: "switched on", 15: "enabled"}[low]
        steps = ["switch on disabled", "ready", "switched on", "enabled"]
        if self.state == "quick stop":
            if wanted == "switch on disabled":
                self._end("loose")
            elif wanted == "enabled" and self.ending and self.ending["how"] == "stay":      # back on, by the same word a careless controller goes on sending
                self.state, self.ending = "enabled", None
                self._from_here(self.demand)
            return
        if self.ending:                                                 # it is on its way off already, and the same word comes again every cycle
            if wanted == "switch on disabled":                          # but this one takes the power away at once, on the way too (CiA 402)
                self._end("loose")
            return
        if wanted == "quick stop":
            if self.state == "enabled":
                self.state = "quick stop"
                self._end({6: "stay", 2: "off", 0: "loose"}[self.od[0x605A, 0]])
            else:
                self.state = "switch on disabled"
            return
        here, there = steps.index(self.state), steps.index(wanted)
        if there > here + 1:
            if not (self.state == "ready" and wanted == "enabled"):     # 0x0F from "ready" goes through "switched on" by itself (CiA 402)
                return
        if wanted == "enabled" and self.state != "enabled":
            self._enable()
        elif self.state == "enabled" and wanted != "enabled":
            asks = {"switched on": 0x605C, "ready": 0x605B}.get(wanted)     # 0x00 takes the power away at once
            self._end("off" if asks and self._slows(asks) else "loose", wanted)
        elif self.state != "enabled":
            self.state = wanted

    def _enable(self):
        if self.od[0x6060, 0] != 8:
            raise NotInTheModel("switched on in a mode other than 8, the stream of angles")
        if self.od[0x2110, 0] != 1:
            raise NotInTheModel("switched on with the brake left to the controller")
        self.state, self.ending = "enabled", None
        self._from_here(self.pulses())
        self.target = self.od[0x607A, 0]                                # the last one it was given, or 0. It goes there (C 4.6.1, step 2)
        if self.od[0x252A, 0]:
            self._note("feels for its load: a real one may move a little by itself")
        self.opens = self.clock.now + self.od[0x2113, 0] / 1000         # the drive holds, then the brake opens, then it follows
        self.motor.follow(self.motor.angle, self._most())
        self._note("is on")

    def _by_hand(self, opens):
        """Its brake opened by command, with no drive; or shut again, which takes as long as after the drive."""
        if opens:
            self.motor.loose()
        elif self.motor.how == "loose" and self.ending is None:
            self._let_go()

    def _from_here(self, pulses):
        self.demand = self.path = float(pulses)
        self.start, self.way, self.late = pulses, 0.0, 0
        rounds = max(1, round(self.od[0x2201, 0] / 1000))
        self.smooth = deque([float(pulses)] * rounds, maxlen=rounds)

    def _slows(self, asks):
        """Whether it slows down under power, by one of its option codes, or lets go."""
        ramp = {1: 0x6084, 2: 0x6085}.get(self.od[asks, 0])
        return ramp is not None and self.od[ramp, 0] > 0

    def _current(self, way):
        """The current limit in force one way, mA: the lower of the one for both ways and that way's own."""
        return min(self.od[0x2408, 0], self.od[way, 0])

    def _most(self):
        """The torque it can give at the output with its angle falling, and rising, by its current limits."""
        return tuple(self._current(way) / self.rated[1] * self.rated[0] * self.geared for way in (0x240A, 0x2409))

    def _end(self, how, then="switch on disabled"):
        """The drive goes off. how = "off": slow down, brake, off;  "stay": slow down and stand under power;  "loose": off at once, the brake bites later."""
        if how == "loose":
            self._let_go()
            self.state = then
        else:
            self.ending = {"how": how, "then": then, "since": self.clock.now, "brake": None}

    def _let_go(self):
        """No drive from now on. The brake falls shut, unless it was told to before: it does not begin anew."""
        if self.motor.how != "held":
            told = self.ending["brake"] if self.ending else None
            still = BITES if told is None else told + BITES - self.clock.now

            def bites():
                if self.motor.how != "held":
                    self.motor.hold()
            if still > 0:
                self.motor.loose()
                self.clock.after(still, bites)
            else:
                bites()
        self.ending = self.demand = self.target = None

    # ---- faults
    def _still_wrong(self):
        return self.broken is not None or not LOW <= self.volts <= HIGH or (not all(self.safety) and self.od[0x253B, 0] in (1, 3))

    def _fault(self, code, stays=False):
        if self.net == "off" or self.state in ("off", "fault", "fault reaction"):
            return
        self.fault = code
        self.broken = code if stays else self.broken
        self._note(f"{code}, {FAULTS[code][2]}")
        self._say(0x80 + self.node, struct.pack("<HB5x", FAULTS[code][0], self.get((0x1001, 0))))
        moving = self.state in ("enabled", "quick stop")
        if moving and code != "E301" and self.od[0x2103, 0] == 3 and self._slows(0x605E):
            self.state = "fault reaction"
            self._end("off", "fault")
        elif moving:
            self._end("loose", "fault")
        else:
            self.state = "fault"

    def _clear(self):
        self.fault, self.state = None, "switch on disabled"
        self._say(0x80 + self.node, bytes(8))
        self._note("the fault is reset")

    def _look(self):
        """What it watches in every round."""
        if not all(self.safety):
            mode = self.od[0x253B, 0]
            self.warning = mode == 1 and self.state not in ("enabled", "quick stop", "fault", "fault reaction")
            if mode == 3 or (mode == 1 and self.state in ("enabled", "quick stop", "fault reaction")):
                if self.state == "fault reaction":                      # it was slowing down for another fault, under power it no longer has
                    self._end("loose", "fault")
                self._fault("E301")
        else:
            self.warning = False
            if self.fault == "E301" and self.od[0x253C, 0] == 1:        # set to come back by itself: that is why this must be 0
                self._clear()
                if self.word & 0x0F == 0x0F:
                    self.state = "switched on"
                    self._enable()
        if self.volts < LOW:
            self._fault("E131")
        elif self.volts > HIGH:
            self._fault("E130")
        for sub in range(1, 6):
            watch = self.od[0x1016, sub]
            node, wait = watch >> 16 & 0x7F, (watch & 0xFFFF) / 1000
            if wait and node in self.heard and self.clock.now - self.heard[node] > wait:
                del self.heard[node]                                    # the watch begins again with the next heartbeat
                self._fault("E406")
                if self.net == "operational":
                    self.net = {0: "pre-operational", 2: "stopped"}.get(self.od[0x1029, 1], self.net)

    # ---- its own round
    def _tick(self):
        if self.steps_motor:
            self.motor.step(TICK)
        if self.net == "off" or self.frozen:
            return
        self._look()
        if self.asked is not None:
            self._answer()
        beat = self.od[0x1017, 0] / 1000
        if beat and self.clock.now - self.beat >= beat:
            self.beat = self.clock.now
            self._say(0x700 + self.node, bytes([{"pre-operational": 0x7F, "operational": 5, "stopped": 4}[self.net]]))
        if self.demand is not None:
            self._drive()

    def _drive(self):
        now, before = self.clock.now, self.demand
        if self.ending:
            self._slow()
            if self.demand is None:
                return
        elif now >= self.opens:
            share = min(1.0, (now - self.synced) / (self.od[0x60C2, 1] / 1000)) if self.od[0x60C2, 1] else 1.0
            wants = self.start + (self.target - self.start) * share
            if self.od[0x2532, 0] == 1:
                wants = max(self.od[0x607D, 1], min(self.od[0x607D, 2], wants))
            most = self.od[0x2301, 0] / 60 / GEAR * PULSES * TICK        # in one round, at its speed limit
            self.path += max(-most, min(most, wants - self.path))
            self.smooth.append(self.path)
            self.demand = sum(self.smooth) / len(self.smooth)
        self.way = self.demand - before
        self.motor.follow((self.demand + self.zero) / PULSES * 2 * math.pi, self._most())
        lag = abs(self.demand + self.zero - self.motor.angle / (2 * math.pi) * PULSES)
        self.late = self.late + 1 if lag > self.od[0x6065, 0] else 0
        if self.late > self.od[0x224B, 0] and not self.ending:
            self._fault("E302")

    def _slow(self):
        """On the way to a stand: slow down, shut the brake, take the drive away."""
        end, now = self.ending, self.clock.now
        if end["brake"] is None:
            less = self.od[0x2107, 0] / 60 / GEAR * PULSES * TICK * TICK    # the way loses this much in one round
            self.demand += math.copysign(max(0.0, abs(self.way) - less), self.way)
            still = abs(self.way) <= less
            if still or now - end["since"] >= self.od[0x2108, 0] / 1000:
                self.way = 0.0
                if end["how"] == "stay":
                    return
                end["brake"] = now
        elif now - end["brake"] >= max(BITES, self.od[0x2114, 0] / 1000):
            self.motor.hold()
            self.state = end["then"]
            self.ending = self.demand = self.target = None
            self._note("stands, its brake shut")
