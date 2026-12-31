"""The computer's end of the wires to the control board: asks it things, sends a path ahead of the arm, and knows how the arm stands.

    link = Link(send, to_watch)         each puts bytes on a wire, whatever that is: to the processor that leads the arm, and to the one that watches it.
                                        Without to_watch there is no watch
    link.heard(bytes)                   with whatever comes in, whenever it comes; link.heard_watch(bytes) the same for the watch
    link.tick(now)                      every few milliseconds, with the time in seconds. Everything is sent from here

    link.ask("set up")                  one thing at a time. link.answer is None until the board has answered; link.answer "in doubt" to "switch on": link.why says what a person has to do
    link.switch_on_weak()               for a person at the arm, who has read that and taken the tool off. Never for a job or a program
    link.take_zero("J2")                for a person as well, who has the joint's zero pin in: where it stands is its zero from now on. The arm has to be "ready", and is again some 4 s later
    link.ours("J3")                     for a person too, who says that nobody has set this joint's zero with the maker's program. Only for a joint in link.may_be_ours: one that was turned without power,
                                        or that this control board has never seen and this computer has
    link.plan_for("hotend", tip)        the tool the next paths are for, None = none, and where its tip is, seen from the tool face, mm. It has to be on the arm:
                                        link.tool says what is, link.tool_words the same for a person
    link.locked                         the tool whose lock ring has been felt shut to its end, at its holder (change.py), and has not been seen open since. None: nobody can say more than that
                                        the switch under the ring has shut, and that shuts before the screws' heads are in their seats
    link.doubts, link.zero_words        the joints that may stand elsewhere than they say, and for a person what is to be done about it. "" when there is none; else no job runs
    link.switch                         what is known of the switch under the lock ring, whose word says that a tool is locked: a LockSwitch (lock_switch.py). A program that is to know it after a restart
                                        gives it a file
    link.first_zeros                    whose zero was newly set, and not set fine by the touch probe since: a FirstZeros (first_zeros.py), with a file for the same reason
    link.measured                       how far this arm is off the drawn one, once it was measured: a Measured (measured.py), with a file for the same reason. Every path goes through it on its way to the
                                        board, unless it says own=True: then it speaks of the joints' own angles
    link.drawn(angles)                  the drawn arm's angles for the joints' own, degrees: what link.report, link.touched and link.shut_at say is what the joints say
    link.marks                          where the big joints stand before their magnets: a MagnetMarks (magnet_marks.py), with a file for the same reason
    link.known                          which joints have shown their zeros: a KnownJoints (known_joints.py), with a file for the same reason
    link.shut_at                        where the joints stood as that switch last changed to "shut", in degrees; None: it says "open"
    link.look_at                        what a person should see to when the arm is off, in words, though the arm itself may go on: a board whose 48 V may come in by the wrong plug, that switch, a clamp that could not be tried, or a probe whose contact ages. "" when there is nothing
    link.lead(), link.lead_ends()       from now on the arm gives way to a hand that pushes at its tool, and no more. link.led says how far that is, a word of says["led"]: "rests" for its first second, in which nobody
                                        may push. Meanwhile link.weights(holds) has to say every few ms what each joint has to give to hold the arm where it stands, N·m (planner.weighs), or it stands
    link.renew("T board at J1", program) gives one of our boards a new program (new_program.py), while the arm is "ready". link.renewing says how it stands, a word of says["program"], and
                                        link.renew_words the same for a person. Until the board has it nothing switches the arm on; then it is on trial, and has to be good for 10 s
    link.run(path)                      sends the path; link.running until the arm stands at its end, or link.refused, or link.state is no longer "on"
                                        A path with until="ring", "probe", "tool" or "behind" ends at a touch, or where a joint does not come along any more: link.touched is where the joints stood when it was felt, in degrees. None: no touch came.
                                        Let such a path end by itself soon after where the touch should come: a contact that is stuck never tells, and the arm would press on

What the messages are, and why nothing is confirmed: arm/buses.toml, "link". A program that starts anew finds out from the first report what the board is doing:
link.report["path"] and ["next"] say which path to go on with, and where.

The watch gets the path as well, and first: the leader gets no point that the watch has not confirmed, or it would take the arm for one that has left its path.
"set up" tries the gates between leader and joints before anything else, each time.
"""

from __future__ import annotations

import binascii
import random
import re
import struct
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "arm", "sim", "Firmware/control")) if p not in sys.path]

import buses  # noqa: E402
import describe  # noqa: E402
from known_joints import KnownJoints  # noqa: E402
from first_zeros import FirstZeros  # noqa: E402
from magnet_marks import MARKED, MagnetMarks  # noqa: E402
from lock_switch import LockSwitch  # noqa: E402
from measured import Measured  # noqa: E402

PULSES = buses.load()["joint"]["pulses"]
AGAIN = 0.03                # s without an answer, and it is said again
FIRM = ("off", "coming", "silent", "on")        # what link.tool["state"] is while the switch under the lock ring is shut
MEAN = buses.load()["own"]["mean"]              # cycles that the boards' motion sensors, and the magnets' sensors, are averaged over
PASSES = 1500               # values of a magnet's sensor that are kept: 12 s, as long as a joint takes to pass it both ways
GONE = 0.5                  # s without a word from the control board or the watch, and it counts as gone
TOLD = 0.001                # s from when the forearm board knows that the switch under the lock ring has changed until it is heard here. How long the board takes: arm/buses.py, `knows_after`. In the
#                             simulator; to be measured
FAR, EASES = 5.0, 0.05       # degrees at once, and what gravity says of a joint is taken as it comes; else this share of each new value counts, as a sensor's reading is never quite still
FROM_ANYWHERE = ("another joint", "set anew", "elsewhere")   # words of [says] zero: what such a joint says of its angle tells nothing, and nor do limits reckoned from that
OFF = ("asleep", "setting up", "looking", "ready", "stopped")       # link.state while no drive is on
PIECES = 1500               # bytes of a new program under way to the control board, which has room for 2048
FIRST = 40                  # points the watch gets further ahead than the leader
# what "set up" is: who is asked, for what, with which value. The gates have to hold with the watch's pin low, then high, then with the leader's own no; at last
# both say yes, and the leader has to be heard. arm/buses.toml, "value"
SET_UP = [("leader", "gates", 1), ("watch", "gates", 0), ("watch", "gates", 1), ("leader", "gates", 0), ("watch", "gates", 3), ("leader", "gates", 1), ("watch", "gates", 2),
          ("watch", "set up", 0), ("leader", "set up", 0)]


def pack(plain: bytes) -> bytes:
    """COBS, with the 0 that ends it."""
    out = bytearray()
    for piece in plain.split(b"\0"):
        while len(piece) >= 254:
            out += b"\xff" + piece[:254]
            piece = piece[254:]
        out += bytes([len(piece) + 1]) + piece
    return bytes(out) + b"\0"


def unpack(packed: bytes) -> bytes | None:
    """The other way, without the 0. None when it cannot have come from pack()."""
    out, at = bytearray(), 0
    while at < len(packed):
        code = packed[at]
        if code == 0 or at + code > len(packed):
            return None
        out += packed[at + 1:at + code]
        at += code
        if code < 255 and at < len(packed):
            out.append(0)
    return bytes(out)


@lru_cache(1)
def _messages():
    text = buses.load()
    return text, {name: (kind, fields, struct.Struct(buses.format_of(fields))) for name, (kind, fields) in buses.messages(text).items()}


_gravity = lru_cache(None)(buses.gravity)


@lru_cache(1)
def _arm():
    """The joints and the lines, by the numbers the board gives them."""
    return buses.joints(), describe.line_names()


def message(name, tail=None, **values) -> bytes:
    """One message, ready for the wire. tail = how many numbers of its last field are sent, when not all."""
    kind, fields, _ = _messages()[1][name]
    if tail is not None:
        fields = [*fields[:-1], (*fields[-1][:2], tail)]
    flat = [v for field, _, count in fields for v in (values[field] if count > 1 or tail is not None and field == fields[-1][0] else [values[field]])]
    plain = bytes([kind]) + struct.pack(buses.format_of(fields), *flat)
    return pack(plain + struct.pack("<H", binascii.crc_hqx(plain, 0xFFFF)))


def read(packed: bytes):
    """(name, its fields) of a message without its 0, or None when it did not come through whole."""
    plain = unpack(packed)
    if plain is None or len(plain) < 4 or binascii.crc_hqx(plain[:-2], 0xFFFF) != int.from_bytes(plain[-2:], "little"):
        return None
    for name, (kind, fields, form) in _messages()[1].items():
        if kind == plain[0] and form.size == len(plain) - 3:
            flat, out = form.unpack(plain[1:-2]), {}
            for field, _, count in fields:
                out[field], flat = (list(flat[:count]) if count > 1 else flat[0]), flat[count:]
            return name, out
    return None


def _mark_in(packed: bytes):
    """What either processor was made from, as its report says first of all: also when the rest is laid out as this computer does not know it."""
    plain = unpack(packed)
    whole = plain is not None and len(plain) > 7 and binascii.crc_hqx(plain[:-2], 0xFFFF) == int.from_bytes(plain[-2:], "little")
    return int.from_bytes(plain[1:5], "little") if whole and plain[0] in {_messages()[1][name][0] for name in ("report", "watch")} else None


@lru_cache(1)
def own_mark():
    """Of the text that our boards' programs have to be made from to speak as this computer's control board does."""
    return int(re.search(r"#define OWN_MARK 0x([0-9A-F]+)u", describe.headers()["own.h"])[1], 16)


def listed(names) -> str:
    """For a person: J1, J2 and J3."""
    *some, last = names
    return f"{', '.join(some)} and {last}" if some else last


class Path_:
    """A path as the board takes it: a row of pulses for each cycle. tested = the planner has tried this very path (Software/planner.py). until = what it ends at."""

    def __init__(self, pulses, tested=False, until="nothing"):
        self.pulses, self.tested, self.until, self.length = np.asarray(pulses, np.int32), tested, until, len(pulses)

    def rows(self, first, count):
        return self.pulses[first:first + count]


class _Own:
    """The same path as the measured arm has to go it: in its joints' own angles. Worked out piece by piece, as it is sent."""

    PIECE = 1000                # rows

    def __init__(self, path, link, first, beside):
        self.path, self.tested, self.until, self.length = path, path.tested, path.until, path.length
        self._how, self._beside, self._pieces = (link.measured, *link.planned), beside, {}
        self._stands, rows = None, getattr(path, "pulses", None)
        if first == 0 and rows is not None and (rows[:, :-1] == rows[0, :-1]).all():     # it turns J6 alone. So does the arm then, to the pulse: with a lock ring held the board lets nothing else move
            self._stands = np.array(link.report["target"], np.int32)

    def _turned(self, rows):
        measured, tool, tip = self._how
        return np.round((measured.own(np.asarray(rows) / PULSES * 360, tool, tip) + self._beside) / 360 * PULSES).astype(np.int32)

    def rows(self, first, count):
        if self._stands is not None:
            return self._stands + self.path.rows(first, count) - self.path.rows(0, 1)
        if self.length is None:
            return self._turned(self.path.rows(first, count))
        out = []
        for k in range(first // self.PIECE, (first + count - 1) // self.PIECE + 1):
            if k not in self._pieces:
                self._pieces = {**{j: p for j, p in self._pieces.items() if j >= k - 1}, k: self._turned(self.path.rows(k * self.PIECE, self.PIECE))}
            out.append(self._pieces[k][max(first - k * self.PIECE, 0):first + count - k * self.PIECE])
        return np.concatenate(out)


class _End:
    """One of the two processors at the other end: what it was asked, and which of the path's points it has."""

    def __init__(self, link, send):
        self.link, self._send, self._in = link, send, bytearray()
        self.report, self.heard_at, self.answer, self._asking, self._said = None, None, None, None, -1.0
        self.sent, self._next, self._moved = 0, None, 0.0
        self.wire = ""                              # what is wrong with the wire itself, in words, where that is known (wires.py)
        self.mark = None                            # of the arm/ its program was made from. None: not heard yet
        self._number = random.randrange(2**32)      # of the last question. A board does what has another number than its last one: counted from its reports, which come late, two
        #                                             questions close together would have the same, and the second, a stop perhaps, would not be done

    def heard(self, data):
        """The messages in it, with the ones that began before."""
        self._in += data
        *whole, rest = bytes(self._in).split(b"\0")
        self._in = bytearray(rest)
        for packed in whole:
            got = read(packed)
            if got is None:
                self.mark = _mark_in(packed) or self.mark
                self.link.spoilt += 1
            else:
                yield got

    def takes(self, report):
        self.report, self.heard_at, self.mark = report, self.link.now, report["mark"]
        if self._asking and self._asking[0] == report["asked"]:
            self.answer, self._asking = self.link.says["asked"][report["answer"]], None

    def say(self, name, **values):
        self._send(message(name, **values))
        self._said = self.link.now

    def _say_ask(self, number, what, value=()):
        self.say("ask", mark=self.link.mark, number=number, what=self.link.says["ask"].index(what), value=[*value, 0, 0, 0, 0][:4])

    def ask(self, what, value=()):
        self._number = (self._number + 1) % 2**32
        self.answer, self._asking = None, [self._number, what, tuple(value), -1.0]

    def begins(self, first):
        self.sent, self._next, self._moved = first, None, self.link.now

    def tick(self):
        if self.report is None:
            return
        if self._asking and self.link.now - self._asking[3] >= AGAIN:
            self._asking[3] = self.link.now
            self._say_ask(*self._asking[:3])
        if self.link.now - self._said >= self.link.text["link"]["beat"] / 1000:
            self._say_ask(*(self._asking[:3] if self._asking else (self._number, "nothing")))

    def has(self, number):
        """The point it waits for next, or None when it does not have this path."""
        return self.report["next"] if self.report and self.report["path"] == number and self.report["holds"] else None

    def feed(self, path, number, first, before):
        """Sends it what it does not have yet, up to the point `before`."""
        now, wanted, most = self.link.now, self.has(number), self.link.text["link"]["points"]
        if wanted is None:
            wanted = first
        elif wanted != self._next:
            self._next, self._moved = wanted, now
        if self.sent > wanted and now - self._moved > AGAIN:
            self.sent, self._moved = wanted, now                        # what was sent since has not got there
        self.sent = max(self.sent, wanted)
        end = path.length
        before = before if end is None else min(before, end)
        while self.sent < before:
            rows = path.rows(self.sent, min(most, before - self.sent))
            self.say("points", tail=rows.size, path=number, first=self.sent, tested=path.tested, ends=end is not None and self.sent + len(rows) >= end, until=self.link.says["until"].index(path.until),
                     count=len(rows), angle=np.asarray(rows).ravel().tolist())
            self.sent += len(rows)


class _Rises:
    """Whether the amps of each board on the arm rise when the drives go on, as they do when the 48 V come in by the lug that is meant for them: arm/buses.toml, "amps". flat = those whose amps did not.
    From just before the drives go on until the arm first stands still with them on. A tool that has its power before that takes more than a joint and changes it as it likes, so then nobody can
    tell; one that gets them afterwards only makes the rise larger."""

    def __init__(self, link):
        self.link, self.flat, self._before, self._after, self._how, self._since = link, [], {}, {}, None, 0.0
        about, joints = link.text["amps"], len(_arm()[0])
        self.settles, self.mean = about["settles"] / 1000, about["mean"] / 1000
        self.limits = {b["name"]: about["more"] / 2 * (joints - k) for k, b in enumerate(link.text["board"]) if b["kind"] in about["flat"]}

    def _is(self):
        link = self.link
        if link.state in OFF:
            return "off" if link.tool and link.tool["power"] == "off" and link.clamp == "not tried" else None      # the push of its trial counts for nothing
        return "on" if link.state == "on" and not link.report["moves"] else None

    def heard(self, name, board):
        """What one of our boards says, whenever it comes."""
        how, now = self._is(), self.link.now
        if how != self._how:
            self._how, self._since = how, now
            self._before, self._after = {} if how == "off" else self._before, {}
        if name not in self.limits:
            return
        if board["state"] != "there":                           # it has no power, or is another one by now
            self._before.pop(name, None)
            self.flat = [n for n in self.flat if n != name]
        elif how and now - self._since >= self.settles:
            some = (self._before if how == "off" else self._after).setdefault(name, [])
            some[:] = [*((at, amps) for at, amps in some if now - at < self.mean), (now, board["amps"] / 100)]
            if how == "on" and name in self._before and now - self._since >= self.settles + self.mean:
                before = self._before.pop(name)                 # once for each time the drives go on
                rose = np.mean([amps for _, amps in some]) - np.mean([amps for _, amps in before])
                self.flat = [n for n in self.limits if n in self.flat and n != name or n == name and rose < self.limits[name]]


class Link:
    def __init__(self, send, to_watch=None):
        self.text = _messages()[0]
        self.period, self.says = self.text["cycle"]["period"] / 1000, self.text["says"]
        self.ahead = int(2 * self.text["path"]["keep"] / self.text["cycle"]["period"] + 2 * self.text["link"]["points"])     # points to have on the board: it begins with twice what it keeps
        self.now, self.mark, self.spoilt, self.joints, self.zeros = 0.0, describe.mark(), 0, {}, {}
        self.measured, self.planned = Measured(), (None, (0.0, 0.0, 0.0))       # how far this arm is off the drawn one; the tool the next paths are for, and its tip
        self.first_zeros = FirstZeros()                                 # whose zero was newly set, and not set fine since
        self.marks, self.magnets, self._angles = MagnetMarks(), {}, deque(maxlen=4 * MEAN)      # what is known of the magnet marks; what each big joint's sensor last said, mV; the joints' last angles, by cycle
        self.passes = {joint: deque(maxlen=PASSES) for joint in MARKED}                         # degrees and mV, as a joint went past its magnet
        self.boards, self.felt = {}, None                               # our own boards as they last said, by name; what their motion sensors last felt
        self.besides = {}                                               # degrees by which gravity has the joints that it can tell of stand beside where they say, by name, once it was felt
        self.leans = {}                                                 # degrees from upright that a board on one of the joints' links felt itself stand, about the joint's axis, by name
        self._ages = {}                                                 # tools whose contact wants cleaning, by name: the words
        self._by_tube = {t["name"] for t in self.text["tool"] if t["fed"] == "tube"}
        self.tool = None                                                # what is at the tool mount: its "state", its "power", its "nozzle" in °C or None, and "name", "said", "told" as names of tools or None
        self.locked, self.switch, self.known, self._rises = None, LockSwitch(), KnownJoints(), _Rises(self)
        self._told = {t["name"]: round((buses.knows_after(self.text["present"], t) + TOLD) / self.period) for t in self.text["tool"]}    # cycles from when a tool's switch changes until it is heard
        self.shut_at, self._went = None, deque(maxlen=1 + max(self._told.values()))         # where the joints stood in the board's last cycles
        self.leader, self.watch = _End(self, send), _End(self, to_watch) if to_watch else None
        self.answer, self._todo, self._at = None, [], None
        self.running, self.refused, self.touched, self.path, self.number, self.first = False, None, None, None, None, 0
        self._new, self._new_said, self._sent, self._here, self._went_on = None, None, 0, 0, 0.0         # a new program, for which board; how it stands, as the board said; bytes sent, there, and since when
        self._new_answer, self._cut, self._tried_at = None, False, 0.0  # to the question whether it may come: other questions may be asked meanwhile; nothing more of it is to be sent; when its trial began

    # ---- how things stand
    report = property(lambda self: self.leader.report)

    @property
    def state(self):
        return "unknown" if self.report is None else "gone" if self.gone else self.says["state"][self.report["state"]]

    @property
    def gone(self):
        """The control board has said nothing for a while: it does not run, or the wire is broken. What it said last is worth nothing then."""
        return self.report is not None and self.now - self.leader.heard_at > GONE

    @property
    def other_arm(self):
        """The control board's programs, or one of the two, were made from another arm/ than this computer's. It does nothing for this computer then but stop."""
        return any(end.mark not in (None, self.mark) for end in (self.leader, self.watch) if end)

    @property
    def sides(self):
        """Whether the computer's side is joined to the metal of the arm: "apart" is good."""
        return self.says["sides"][self.watch.report["sides"]] if self.watch and self.watch.report else "apart"

    def open_brake(self, joint, held=False):
        """A joint's brake opens, its drive off, and stays so for a third of a second: whoever wants it open asks again and again. held: a person says that somebody holds the arm, without which those it falls with stay shut."""
        self.leader.ask("brake", [[j["name"] for j in _arm()[0]].index(joint), int(held)])

    def shut_brake(self):
        """At once, and not only when nobody asks any more."""
        self.leader.ask("brake", [-1])

    @property
    def brake_of(self):
        """The joint whose brake a person has open."""
        return _arm()[0][self.report["joint"]]["name"] if self.state == "brake open" else ""

    @property
    def brake_is_shut(self):
        """It stopped because nobody held it open any more, and has said that it is shut."""
        return self.report is not None and self.state == "stopped" and self.says["why"][self.report["why"]] == "brake"

    @property
    def contact(self):
        """That of the hot tool's supply in the power box: a word of says["contact"]."""
        return self.says["contact"][self.watch.report["contact"]] if self.watch and self.watch.report else "off"

    @property
    def clamp(self):
        """How the clamp at the arm's foot stood its last trial: a word of says["clamp"]."""
        return self.says["clamp"][self.watch.report["clamp"]] if self.watch and self.watch.report else "not tried"

    @property
    def box_words(self):
        """What the power box says, and what a person has to do before the arm can be set up. "" when it says "go" to both processors."""
        said = {self.says["box"][end.report["box"]] for end in (self.leader, self.watch) if end and end.report}
        return next((self.text["at_box"][word] for word in self.says["box"] if word in said), "")

    @property
    def dead_lines(self):
        """The control board's lines on which nothing gets through: a wire is broken, or touches 48 V. Nothing is said there until it is mended. While
        the watch keeps the gates shut nobody can know."""
        if self.watch and (self.watch.report is None or self.says["watch"][self.watch.report["state"]] != "yes"):
            return []
        return [line for k, line in enumerate(_arm()[1]) if self.report and self.report["dead"] >> k & 1]

    def _words(self, of, why, at, detail=0):
        (about, line), slow = _arm(), self.joints.get(at, {})
        joint = about[at] if 0 <= at < len(about) else None
        setting = next((s["name"] for s in joint["settings"] if tuple(s["at"]) == (slow.get("index"), slow.get("sub"))), f"0x{detail:04X}") if joint else ""
        board = self.text["board"][at]["name"] if 0 <= at < len(self.text["board"]) else ""
        tool = self._at_tool(self.says["tool"][detail]) if why == "tool" else ""
        words = self.text["fault"].get(f"{detail:04X}") if why == "fault" else None
        return (words or self.text[of][why]).format(joint=joint["name"] if joint else "", board=board, tool=tool, detail=detail, setting=f'"{setting}"', line=line[at] if 0 <= at < len(line) else "")

    def _at_tool(self, state):
        return self.text["at_tool"][state].format(tool=self.tool and self.tool["name"] or "tool")

    @property
    def tool_words(self):
        """What is at the tool mount, for a person."""
        if self.tool and self.tool["power"] == "unsafe":
            return self.text["tube_power"]["stuck"].format(tool=self.tool["name"]) if self.contact == "stuck" else self.text["tool_power"]["unsafe"]
        if self.tool and self.tool["power"] == "failed" and any(t["name"] == self.tool["name"] and t["fed"] == "tube" for t in self.text["tool"]):
            return self.text["tube_power"]["failed"].format(tool=self.tool["name"])
        return self._at_tool(self.tool["state"] if self.tool else "unseen")

    @property
    def look_at(self):
        switch, kinds = self.switch.wrong, {b["name"]: b["kind"] for b in self.text["board"]}
        flat = [(words, [f"the {name}" for name in self._rises.flat if kinds[name] == kind]) for kind, words in self.text["amps"]["flat"].items()]
        clamp = self.text["at_clamp"][self.clamp] if self.clamp == "nobody to tell" else ""
        return ". ".join(filter(None, (*(words[:1].upper() + words[1:] for words in (switch, clamp, *self._ages.values())), *(words.format(boards=listed(boards)) for words, boards in flat if boards))))

    @property
    def doubts(self):
        """The joints that may stand elsewhere than they say, by name, each with why: a word of says["zero"]."""
        words = {joint["name"]: self.says["zero"][self.zeros[j]["zero"]] if j in self.zeros else "not known" if j == _gravity()["joint"] else "agrees" for j, joint in enumerate(_arm()[0])}
        return {name: word for name, word in words.items() if word not in ("agrees", "not looked at")}

    @property
    def may_be_ours(self):
        """Those of them for which a person's word takes the place of the zero pin, each with the degrees by which it was turned, None: nobody knows."""
        out, doubts = {}, self.doubts
        for j, name in enumerate(joint["name"] for joint in _arm()[0]):
            word, its = doubts.get(name), self.zeros.get(j)
            if word == "turned" or word == "new board" and self.known.vouches(name, its["number"], its["raw"]):
                out[name] = its["turned"] / PULSES * 360 if word == "turned" else None
        return out

    @property
    def zero(self):
        """Whether the arm stands where it says: "agrees", or why not. For the joint that is held against gravity first."""
        doubts = self.doubts
        return doubts.get(_arm()[0][_gravity()["joint"]]["name"]) or next(iter(doubts.values()), "agrees")

    @property
    def no_job(self):
        """Why no job runs on an arm whose joints all stand where they say: its base plate does not fit, or some have only their first zero. "" when all is well."""
        return self.first_zeros.unfit["why"] if self.first_zeros.unfit else self.first_words

    @property
    def first_words(self):
        """Which joints have only their first zero, and what that means. "" when none has."""
        first = [name for name in self.first_zeros.by if name not in self.doubts]
        return f"{listed(first)} {'has its' if len(first) == 1 else 'have their'} first zero only: good enough to fetch the touch probe, and no job runs before that has set {'it' if len(first) == 1 else 'them'} fine" if first else ""

    @property
    def zero_words(self):
        """What a person has to know of that. "" when all is well."""
        doubts, said = self.doubts, []
        for word in dict.fromkeys(doubts.values()):
            names = [name for name in doubts if doubts[name] == word]
            felt = {name: _gravity(which=which) for name in names for which in ("joint", "also") if _arm()[0][_gravity(which=which)["joint"]]["name"] == name}
            said += [self.text["zero"][word].format(joint=listed([name]), below=felt[name]["below"]["name"], above=felt[name]["above"]["name"]) for name in names if name in felt and "{below}" in self.text["zero"][word]] \
                or [self.text["zero"][word].format(joint=listed(names))]
        return ". ".join(said)

    @property
    def asked_to_stop(self):
        """It stands because somebody asked for that, and for no other reason."""
        return self.state in ("stopped", "asleep") and self.report is not None and self.says["why"][self.report["why"]] == "asked"

    @property
    def why(self):
        """Why the arm stopped, or does not go on, in words. "" when all is well."""
        if self.other_arm:
            return self.text["new_program"]["other arm"]
        if self.gone:
            return self.leader.wire or "the control board does not answer any more"
        if self.watch and (self.watch.report is None and self.watch.wire or self.watch.report is not None and self.now - self.watch.heard_at > GONE):
            return self.watch.wire or "the watch does not answer any more"
        if self.sides != "apart":
            return self.text["sides"][self.sides]
        if self.state == "ready" and self.clamp in ("dead", "stuck on"):
            return self.text["at_clamp"][self.clamp]
        own = self._words("why", self.says["why"][self.report["why"]], self.report["joint"], self.report["detail"]) if self.report else ""
        if self.report and self.says["why"][self.report["why"]] == "power box":
            own = self.box_words or own                         # as long as it is so, what to do about it
        if self.watch and self.watch.report and self.says["watch"][self.watch.report["state"]] == "shut":
            no = self.says["no"][self.watch.report["no"]]
            if not (no == "nothing" or no == "restarted" and not own or no == "silent" and own):    # when a joint falls silent the leader says better why
                return "the watch has shut the gates: " + self._words("no", no, self.watch.report["joint"])
        return own or (self.box_words if self.state in OFF else "") or (self.zero_words if self.state == "ready" else "")

    # ---- the wires
    def heard(self, data):
        for name, got in self.leader.heard(data):
            if name == "report":
                self._went.append(got["angle"])
                self._angles.append((got["cycle"], got["angle"]))
                self._take(got)
            elif name == "joint":
                self.joints[got["joint"]] = got
            elif name == "zero":
                self.zeros[got["joint"]] = got
                if self.says["zero"][got["zero"]] == "another joint":
                    self.measured.forgets()
                self.known.sees(_arm()[0][got["joint"]]["name"], self.says["zero"][got["zero"]], got["number"], got["raw"])
            elif name == "board":
                warm = [None if w == self.text["own"]["no_value"] else w for w in got["warm"]]
                name = self.text["board"][got["board"]]["name"]
                self.boards[name] = {**got, "state": self.says["board"][got["state"]], "warm": warm}
                self._rises.heard(name, self.boards[name])
            elif name == "tool":
                names = {t["kind"]: t["name"] for t in self.text["tool"]}
                self.tool = {**got, "state": self.says["tool"][got["state"]], "nozzle": None if got["nozzle"] == self.text["own"]["no_value"] else got["nozzle"] / 10, "name": names.get(got["kind"]), "said": names.get(got["said"]), "told": names.get(got["told"]), "power": "unsafe" if self.contact == "stuck" and names.get(got["kind"]) in self._by_tube else self.text["tool_power"]["says"][got["power"]]}
                its = next((t for t in self.text["tool"] if t["name"] == self.tool["name"] and "ages" in t), None)
                if its and its["reads"][0] <= got["reads"] / 1000 <= its["reads"][1]:       # at rest
                    if got["reads"] / 1000 >= its["ages"]:
                        self._ages[its["name"]] = its["ages_words"].format(tool=its["name"])
                    elif got["reads"] / 1000 < its["ages"] - 0.03:
                        self._ages.pop(its["name"], None)
                if self.tool["state"] not in FIRM or self.tool["name"] != self.locked:
                    self.locked = None
                if self.tool["state"] not in FIRM:
                    self.shut_at = None
                elif self.shut_at is None and self._went and self.tool["name"]:
                    self.shut_at = np.array(self._went[-min(1 + self._told[self.tool["name"]], len(self._went))]) / PULSES * 360
            elif name == "touch":
                if got["path"] == self.number:
                    self.touched = np.array(got["touched"]) / PULSES * 360
            elif name == "program":
                if self._new and got["board"] == self._new[0] and self._new_answer == "done":     # what it says of the last one, before it has heard of this one, does not count
                    tried = self.says["program"].index("tried")
                    if got["state"] == tried and (self._new_said is None or self._new_said["state"] != tried):
                        self._tried_at = self.now
                    self._new_said = got
            elif name == "felt":
                self.felt = got
                self._feels(got)
                self._passes_magnets(got)

    def _feels(self, got):
        """The same sum as the control board's, for whoever wants to draw or tell it. Only while the arm stands: what moves feels more than gravity."""
        for which in ("joint", "also"):
            self._feels_joint(got, _gravity(which=which))

    def _feels_joint(self, got, down):
        j, name = down["joint"], _arm()[0][down["joint"]]["name"]
        pushes = [np.array(got["felt"][6 * down[k]["board"] + 3:][:3], float) for k in ("below", "above") if got["have"] >> down[k]["board"] & 1]
        if self.report is None or len(pushes) < 2 or self.report["moves"] or not all(p.any() for p in pushes):
            return
        below, above = (np.degrees(np.arctan2(push @ down[k]["side"], push @ down[k]["up"])) for push, k in zip(pushes, ("below", "above")))
        self.leans.update({self.text["board"][down[k]["board"]]["name"]: float(lean) for k, lean in (("below", below), ("above", above))})
        apart = (below - above - self.report["angle"][j] / PULSES * 360 + 180) % 360 - 180
        was = self.besides.get(name)
        self.besides[name] = float(apart if was is None or abs(apart - was) > FAR else was + EASES * (apart - was))

    @property
    def beside(self):
        """The shoulder's, which is held against it."""
        return self.besides.get(_arm()[0][_gravity()["joint"]]["name"])

    def _passes_magnets(self, got):
        """What the boards said is the mean since the last time: so is the angle that goes with it."""
        for joint, at in MARKED.items():
            b = next(k for k, about in enumerate(self.text["board"]) if about["name"] == at["board"])
            if not got["have"] >> b & 1:
                continue
            j, said = int(joint[1]) - 1, got["magnet"][b]
            self.magnets[joint] = said
            angles = [angle[j] for cycle, angle in self._angles if got["cycle"] - MEAN <= cycle <= got["cycle"]]
            if angles:
                self.passes[joint].append((sum(angles) / len(angles) / PULSES * 360, said))

    def heard_watch(self, data):
        for name, got in self.watch.heard(data):
            if name == "watch":
                self.watch.takes(got)

    # ---- what the computer wants
    def plan_for(self, tool, tip=(0.0, 0.0, 0.0)):
        kind, self.planned = next(t["kind"] for t in self.text["tool"] if t["name"] == tool) if tool else 0, (tool, tuple(tip))
        self.ask("tool", [*(round(x * 1000) for x in tip), kind])

    def ask(self, what, value=()):
        """"set up", "switch on", "stop", "tool power", "at holder", "soon" or "lock torque" with 1 or 0, or "pictures" with the beats between two."""
        if what in ("switch on weak", "zero", "doubt", "ours", "no limits"):
            raise ValueError("only a person at the arm can ask for that: switch_on_weak(), take_zero(), doubt(), ours()")
        self._ask(what, value)

    def switch_on_weak(self):
        """Only when a person at the arm asks for it, after "switch on" was answered with "in doubt". The shoulder may have a wrong zero, so it gets half its torque, and
        stretched out with a load the arm sinks."""
        self._ask("switch on weak")
        if self.watch:                                              # which has no way of its own to know that a joint's limits are nowhere
            self._todo[:0] = [(self.watch, "no limits", [j]) for j, about in enumerate(_arm()[0]) if self.doubts.get(about["name"]) in FROM_ANYWHERE]

    def limits(self, weights):
        """From now on, until the arm is set up again: these joints push no harder than what they hold and [push] spare more, and with no more than that the other way. weights = {"J2": -28.0}: N·m
        that the joint has to give to hold the arm where it is, + with its angle rising (planner.weighs). None instead of a weight: what the board's own rule gives. It never gives more than that."""
        told = []
        for name, holds in weights.items():
            j, about = next((k, about) for k, about in enumerate(_arm()[0]) if about["name"] == name)
            told.append((self.leader, "limits", [j, 0, 0] if holds is None else [j, *(buses.share(about, self.text["push"]["spare"] + max(0.0, way * holds)) for way in (1, -1))]))
        self.answer, self._at, self._todo = None, None, told

    @property
    def led(self):
        return self.says["led"][self.report["led"]] if self.state == "on" else "no"

    def lead(self, how="keeps"):
        """how: a word of says["lead"]."""
        self._ask("lead", [self.says["lead"].index(how)])

    def lead_ends(self):
        self.lead("ends")

    def weights(self, holds):
        """Said once and not confirmed: the next one comes soon."""
        self.leader.say("weights", mark=self.mark, holds=[round(1000 * x) for x in holds])

    def take_zero(self, joint):
        """Only when a person at the arm says that this joint's zero pin is in."""
        self._ask("zero", [next(k for k, about in enumerate(_arm()[0]) if about["name"] == joint)])

    def doubt(self, joint):
        """A person wants this joint's zero pin to show again where its zero is. No job runs before that."""
        self._ask("doubt", [next(k for k, about in enumerate(_arm()[0]) if about["name"] == joint)])

    def ours(self, joint):
        """Only when a person says that nobody has set this joint's zero with the maker's program since its pin was in."""
        if joint not in self.may_be_ours:
            raise ValueError(f"only its zero pin can tell where the zero of {joint} is")
        j = next(k for k, about in enumerate(_arm()[0]) if about["name"] == joint)
        number = self.zeros[j]["number"]
        self._ask("ours", [j, number - (number >> 31 << 32), self.zeros[j]["raw"]])

    def renew(self, board, program):
        b = next(k for k, about in enumerate(self.text["board"]) if about["name"] == board)
        self._new, self._new_said, self._sent, self._here, self._went_on, self._cut = (b, program), None, 0, 0, self.now, False
        self._ask("program", [b, len(program.bytes), program.check - (program.check >> 31 << 32), program.kind])
        self._new_answer = None

    def renew_no_more(self):
        """Nothing more is sent. A board that does not have all of its new program yet goes on with its old one. One that tries it already ends that by itself: it keeps it, or has the old one back."""
        self._cut = True

    @property
    def renews(self):
        """Whether a board is getting its new program or tries it. Until that has ended nothing switches the arm on."""
        return self.renewing in ("begins", "comes", "whole", "tried")

    @property
    def renew_left(self):
        """Seconds until a board that tries its new program is told to keep it. None: it does not."""
        return max(0.0, self.text["program"]["good_after"] / 1000 - (self.now - self._tried_at)) if self.renewing == "tried" else None

    @property
    def renew_part(self):
        """How much of it is there, %."""
        return 100 * self._new_said["there"] // max(self._new_said["size"], 1) if self._new_said else 0

    @property
    def renewing(self):
        """How the last new program stands. "none": there was none, or the control board has not answered yet; "not now": it takes none at this moment."""
        if self._new is None or self._new_said is None:
            return "not now" if self._new and self._new_answer not in (None, "done") else "none"
        return self.says["program"][self._new_said["state"]]

    @property
    def renew_words(self):
        return self.text["new_program"][self.renewing].format(board=self.text["board"][self._new[0]]["name"] if self._new else "", part=self.renew_part)

    def _renews(self):
        """What the control board does not have yet of the new program."""
        if self._cut or self.renewing not in ("begins", "comes"):
            return
        here, (b, program), most = self._new_said["here"], self._new, next(count for field, _, count in _messages()[1]["piece"][1] if field == "bytes")
        if here != self._here:
            self._here, self._went_on = here, self.now
        if self._sent > here and self.now - self._went_on > AGAIN:
            self._sent, self._went_on = here, self.now                  # what was sent since has not got there
        self._sent = max(self._sent, here)
        while self._sent < min(len(program.bytes), here + PIECES):
            piece = program.bytes[self._sent:min(self._sent + most, here + PIECES)]
            self.leader.say("piece", tail=len(piece), board=b, count=len(piece), at=self._sent, bytes=list(piece))
            self._sent += len(piece)

    def _ask(self, what, value=()):
        self.says["ask"].index(what)
        self._new_answer = self._new_answer or "not now"            # asked for something else before that was answered: then it is not sent
        self.answer, self._at = None, None
        if what == "set up" and self.box_words:                     # nothing would answer on the lines, and trying the gates would end with them shut
            self.answer, self._todo = "not now", []
        elif what == "set up" and self.watch:
            self._todo = [(getattr(self, who), step, [value]) for who, step, value in SET_UP]
        elif what == "zero" and self.watch:                         # which lets no joint take a zero that it has not heard of first
            self._todo = [(self.watch, what, value), (self.leader, what, value)]
        elif what == "lead" and self.watch:                         # which has to know first that the arm is on no path, and last that it is on one again
            self._todo = [(self.watch, what, value), (self.leader, what, value)][::1 if value[0] else -1]
        elif what in ("switch on", "switch on weak") and self.watch:    # which lets no joint be switched on before the clamp at the arm's foot has been tried
            self._todo = [(self.watch, "clamp", [0]), (self.leader, what, value)]
        else:
            self._todo = [(self.leader, what, value)]
        if what == "stop":
            self.running = False
            if self.watch:
                self.watch.ask("stop")

    def _further(self):
        """One thing after the other, each when the one before it is done."""
        if self._at and self._at.answer is not None:
            done, self._at = self._at.answer, None
            if done != "done" or not self._todo:
                self.answer, self._todo = done, []
                self._new_answer = self._new_answer or done
        if self._todo and self._at is None:
            self._at, what, value = self._todo.pop(0)
            self._at.ask(what, value)

    def drawn(self, angles):
        return self.measured.drawn(angles, *self.planned)

    def run(self, path, first=0, number=None, own=False, beside=0.0):
        """Sends the path from its point `first` on: the arm has to stand there. number = the path's own, to find it again after a restart; without it, a new one. own = it speaks of the joints' own angles, and not
        of the drawn arm's. beside = degrees that each joint says more than it stands, where that is known and its zero not set yet."""
        if not own and (self.measured.known or np.any(beside)):
            path = _Own(path, self, first, beside)
        self.path, self.first, self.number, self.running, self.refused, self.touched = path, first, number, True, None, None
        self.leader.begins(first)
        if self.watch:
            self.watch.begins(first)

    def _take(self, report):
        self.leader.takes(report)
        if self.running and self.number is not None and report["path"] == self.number:
            if self.says["path"][report["refused"]] == "touched":
                self.running = bool(report["moves"]) or self.touched is None
            elif report["refused"]:
                joint = report["refused_joint"]
                self.refused, self.running = (f"J{joint + 1} " if joint >= 0 else "") + self.says["path"][report["refused"]], False
            if self.path.length is not None and report["reached"] >= self.path.length - 1 and not report["moves"]:
                self.running = False

    def tick(self, now):
        missed, self.now = now - self.now, now
        if missed > GONE / 2:                                   # this program did not listen meanwhile, as trying a path keeps it busy: that is no silence of theirs
            for end in filter(None, (self.leader, self.watch)):
                end.heard_at = None if end.heard_at is None else end.heard_at + missed
        if self.report is None:
            return
        self._further()
        if self.gone:                                           # nobody sees what becomes of the ring
            self.locked = None
        if self.running and self.state not in ("on", "gone"):   # a board that is heard again may have the path still, and the arm goes on
            self.running = False
        if self.running:
            self._feed()
        self._renews()
        self.leader.tick()
        if self.watch:
            self.watch.tick()

    def _feed(self):
        r = self.report
        if self.number is None:
            self.number = r["path"] % (2**32 - 1) + 1
        begun = self.leader.has(self.number) is not None
        until = (r["reached"] if begun else self.first - 1) + self.ahead + 1
        if self.watch:
            if self.watch.report is None or self.sides != "apart":
                return                                                  # the arm comes to a stand on its path
            if r["moves"] and self.watch.has(self.number) is None:
                return                                                  # the watch takes a new path only when the arm stands
            self.watch.feed(self.path, self.number, self.first, until + FIRST)
            there = self.watch.has(self.number)
            until = min(until, self.first if there is None else there)
        self.leader.feed(self.path, self.number, self.first, until)
