"""The computer's end of the wire to the control board: asks it things, sends a path ahead of the arm, and knows how the arm stands.

    link = Link(send)                   send(bytes) puts them on the wire, whatever that is
    link.heard(bytes)                   with whatever comes in, whenever it comes
    link.tick(now)                      every few milliseconds, with the time in seconds. Everything is sent from here

    link.ask("set up")                  one thing at a time. link.answer is None until the board has answered
    link.run(path)                      sends the path; link.running until the arm stands at its end, or link.refused, or link.state is no longer "on"

What the messages are, and why nothing is confirmed: arm/buses.toml, "link". A program that starts anew finds out from the first report what the board is doing:
link.report["path"] and ["next"] say which path to go on with, and where.
"""

from __future__ import annotations

import binascii
import struct
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("arm", "sim", "Firmware/control")) if p not in sys.path]

import buses  # noqa: E402
import describe  # noqa: E402

PULSES = buses.load()["joint"]["pulses"]
AGAIN = 0.03                # s without an answer, and it is said again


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


class Path_:
    """A path as the board takes it: a row of pulses for each cycle. tested = the planner has tried this very path (Software/planner.py)."""

    def __init__(self, pulses, tested=False):
        self.pulses, self.tested, self.length = np.asarray(pulses, np.int32), tested, len(pulses)

    def rows(self, first, count):
        return self.pulses[first:first + count]


class Link:
    def __init__(self, send):
        self.text = _messages()[0]
        self.period, self.says = self.text["cycle"]["period"] / 1000, self.text["says"]
        self.ahead = 2 * self.text["path"]["keep"] / self.text["cycle"]["period"] + 2 * self.text["link"]["points"]      # points to have on the board: it begins with twice what it keeps
        self._send, self._in, self.spoilt = send, bytearray(), 0
        self.report, self.joints = None, {}
        self.answer, self._asking, self._said = None, None, -1.0
        self.running, self.refused, self.path, self.number, self.first, self.sent = False, None, None, 0, 0, 0
        self._now, self._moved, self._next, self.mark = 0.0, 0.0, None, describe.mark()

    # ---- how things stand
    @property
    def state(self):
        return self.says["state"][self.report["state"]] if self.report else "unknown"

    @property
    def why(self):
        """Why the arm stopped, in words. "" when it did not."""
        r = self.report
        if not r:
            return ""
        about, slow = buses.joints(), self.joints.get(r["joint"], {})
        why, line = self.says["why"][r["why"]], sorted({j["line"] for j in about})
        joint = about[r["joint"]] if 0 <= r["joint"] < len(about) and why != "line" else None
        setting = next((s["name"] for s in joint["settings"] if tuple(s["at"]) == (slow.get("index"), slow.get("sub"))), f"0x{r['detail']:04X}") if joint else ""
        return self.text["why"][why].format(joint=joint["name"] if joint else "", detail=r["detail"], setting=f'"{setting}"', line=line[r["joint"]] if why == "line" else "")

    # ---- the wire
    def heard(self, data):
        self._in += data
        *whole, rest = bytes(self._in).split(b"\0")
        self._in = bytearray(rest)
        for packed in whole:
            got = read(packed)
            if got is None:
                self.spoilt += 1
            elif got[0] == "report":
                self._take(got[1])
            elif got[0] == "joint":
                self.joints[got[1]["joint"]] = got[1]

    def _say(self, name, **values):
        self._send(message(name, **values))
        self._said = self._now

    def _ask(self, number, what, value=(0, 0, 0)):
        self._say("ask", mark=self.mark, number=number, what=self.says["ask"].index(what), value=value)

    # ---- what the computer wants
    def ask(self, what, value=(0, 0, 0)):
        """"set up", "switch on", "stop", or "tool" with its tip in thousandths of a millimetre, seen from the tool face."""
        self.says["ask"].index(what)
        self.answer, self._asking = None, [None, what, tuple(value), -1.0]
        if what == "stop":
            self.running = False

    def run(self, path, first=0, number=None):
        """Sends the path from its point `first` on: the arm has to stand there. number = the path's own, to find it again after a restart; without it, a new one."""
        self.path, self.first, self.number, self.running, self.refused = path, first, number, True, None
        self.sent, self._next, self._moved = first, None, self._now

    def _take(self, report):
        self.report = report
        if self._asking and self._asking[0] == report["asked"]:
            self.answer, self._asking = self.says["asked"][report["answer"]], None
        if self.running and self.number is not None and report["path"] == self.number:
            if report["refused"]:
                joint = report["refused_joint"]
                self.refused, self.running = (f"J{joint + 1} " if joint >= 0 else "") + self.says["path"][report["refused"]], False
            elif report["next"] != self._next:
                self._next, self._moved = report["next"], self._now
            if self.path.length is not None and report["reached"] >= self.path.length - 1 and not report["moves"]:
                self.running = False

    def tick(self, now):
        self._now = now
        if self.report is None:
            return
        if self._asking and now - self._asking[3] >= AGAIN:
            if self._asking[0] is None:
                self._asking[0] = (self.report["asked"] + 1) % 2**32
            self._asking[3] = now
            self._ask(*self._asking[:3])
        if self.running and self.state != "on":
            self.running = False
        if self.running:
            self._feed()
        if now - self._said >= self.text["link"]["beat"] / 1000:
            self._ask(self.report["asked"], "nothing")

    def _feed(self):
        r = self.report
        if self.number is None:
            self.number = r["path"] % (2**32 - 1) + 1
        held = r["path"] == self.number and r["holds"]
        reached, wanted = (r["reached"], r["next"]) if held else (self.first - 1, self.first)
        if self.sent > wanted and self._now - self._moved > AGAIN:
            self.sent, self._moved = wanted, self._now                  # what was sent since has not got there
        self.sent = max(self.sent, wanted)
        end = self.path.length
        while self.sent - reached <= self.ahead and (end is None or self.sent < end):
            rows = self.path.rows(self.sent, self.text["link"]["points"])
            self._say("points", tail=rows.size, path=self.number, first=self.sent, tested=self.path.tested, ends=end is not None and self.sent + len(rows) >= end,
                      count=len(rows), angle=np.asarray(rows).ravel().tolist())
            self.sent += len(rows)
