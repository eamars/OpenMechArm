"""CAN lines on the PC: classic frames at their true length, who speaks first when several want to, a cut wire, a disturbed frame.

    clock = Clock()
    line = Line(clock, "CAN A")
    port = line.join("controller", hear)      # hear(frame) is called for every frame of the others, once it is all through
    port.send(Frame(0x080))
    clock.run(0.5)                            # half a second passes, as fast as this PC can

Everything runs on one clock, in seconds, so a run comes out the same every time. Firmware built for the PC hangs onto it the same way as the
simulated joints do: it is called when a frame is in and when its time has come.

As on a real line:
- a frame takes its own length, stuff bits counted; the lowest number goes first; one that has begun is not broken off
- a frame nobody takes is said again until someone does, or until it is taken back
- a disturbed frame is broken off, noticed by all, and said again
Not in here: reflections, voltages, a node that switches itself off after too many errors. A cut wire is taken as two lines that no longer hear each
other; a real one has lost an end resistor besides and may carry nothing at all.
"""

from __future__ import annotations

import heapq
import random
from collections import deque
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import count


class Clock:
    """The one time everything runs on, and what is due when."""

    def __init__(self):
        self.now, self._due, self._order = 0.0, [], count()

    def at(self, when, what):
        heapq.heappush(self._due, (max(when, self.now), next(self._order), what))

    def after(self, seconds, what):
        self.at(self.now + seconds, what)

    def every(self, seconds, what, first=0.0):
        """Again and again, without drifting."""
        start, n = self.now + first, count(1)

        def again():
            what()
            self.at(start + next(n) * seconds, again)
        self.at(start, again)

    def run(self, seconds):
        end = self.now + seconds
        while self._due and self._due[0][0] <= end:
            when, _, what = heapq.heappop(self._due)
            self.now = when
            what()
        self.now = end


@dataclass(frozen=True)
class Frame:
    id: int
    data: bytes = b""
    asks: bool = False              # a frame without data that asks for one (RTR)

    def __post_init__(self):
        if not 0 <= self.id < 0x800 or len(self.data) > 8:
            raise ValueError(f"no classic CAN frame: {self}")

    def __str__(self):
        return f"{self.id:03X} {self.data.hex(' ').upper()}"


@lru_cache(65536)
def bits(frame):
    """How many bits the frame takes on the line, its stuff bits and the gap after it counted."""
    head = f"0{frame.id:011b}{int(frame.asks)}00{len(frame.data):04b}" + "".join(f"{b:08b}" for b in frame.data)
    crc = 0
    for bit in head:
        crc = (crc << 1) ^ (0x4599 if (crc >> 14 ^ int(bit)) & 1 else 0)
        crc &= 0x7FFF
    stuffed, last, run = 0, "", 0
    for bit in head + f"{crc:015b}":
        run = run + 1 if bit == last else 1
        last = bit
        if run == 5:
            stuffed += 1
            last, run = "1" if bit == "0" else "0", 1       # the stuff bit counts for the next run
    return len(head) + 15 + stuffed + 13                    # and: end of the sum, its answer (2), end of frame (7), gap (3)


@dataclass
class Port:
    """One node's place on a line."""
    line: "Line"
    name: str
    hear: object
    on: bool = True                                         # without power it neither hears nor answers
    listens: bool = False                                   # it has no way to say anything, so it takes no frame for the others either
    shut: bool = False                                      # its send wire is held at rest: the same, for now
    room: int = 4                                           # frames that may wait; can2040 has room for four
    waiting: deque = field(default_factory=deque)
    said: int = 0
    refused: int = 0                                        # no room left
    unheard: int = 0                                        # nobody took it, or it was disturbed
    broken: int = 0                                         # frames that came to nothing, as this node sees it: anybody's that was disturbed, its own that nobody took
    tries: int = 0                                          # times it began a frame, or had to let a more urgent one go first
    speaks: float = 0.0                                     # s it has spent sending
    done: object = lambda: None                             # called when a frame of its own is through: room for the next

    def send(self, frame) -> bool:
        if not self.on:
            return False
        if len(self.waiting) >= self.room:
            self.refused += 1
            return False
        self.waiting.append(frame)
        self.line.wake()
        return True

    def take_back(self):
        """What is still waiting is not sent any more."""
        self.waiting.clear()


class Line:
    def __init__(self, clock, name="CAN", rate=1_000_000):
        self.clock, self.name, self.rate = clock, name, rate
        self.ports, self.cut_behind = [], None
        self.free_at = {0: 0.0, 1: 0.0}                     # each piece of the line, when it is quiet again
        self.asleep = {0: True, 1: True}
        self.held = False                                   # a wire holds it at one level: nobody can begin
        self.disturb = lambda frame: False                  # say True to spoil a frame. Always True: a wire on 48 V, or a short
        self.used = 0.0                                     # s in which the line was busy
        self.watch = []                                     # called with (time, port's name, frame) for every frame that came through

    def join(self, name, hear, room=4, listens=False):
        """Nodes join in the order in which they sit along the wire."""
        port = Port(self, name, hear, room=room, listens=listens)
        self.ports.append(port)
        return port

    def cut(self, behind):
        """The wire breaks behind this node."""
        self.cut_behind = [p.name for p in self.ports].index(behind)

    def mend(self):
        self.cut_behind = None
        self.wake()

    def noise(self, share, seed=1):
        """This share of the frames is disturbed, by chance but the same in every run."""
        chance = random.Random(seed)
        self.disturb = lambda frame: chance.random() < share

    def _piece(self, k):
        if self.cut_behind is None:
            return self.ports if k == 0 else []
        return self.ports[: self.cut_behind + 1] if k == 0 else self.ports[self.cut_behind + 1:]

    def wake(self):
        for k in (0, 1):
            if self.asleep[k] and not self.held and any(p.waiting and p.on and not p.shut for p in self._piece(k)):
                self.asleep[k] = False
                self.clock.at(self.free_at[k], lambda k=k: self._next(k))

    def _next(self, k):
        """The line is quiet: whoever has the lowest number speaks."""
        want = [p for p in self._piece(k) if p.waiting and p.on and not p.shut and not self.held]
        if not want:
            self.asleep[k] = True
            return
        port = min(want, key=lambda p: p.waiting[0].id)
        for p in want:
            p.tries += 1
        frame = port.waiting[0]
        spoilt = self.disturb(frame)
        took = bits(frame) // 2 + 20 if spoilt else bits(frame)     # broken off halfway, and the marks that say so
        end = self.clock.now + took / self.rate
        self.free_at[k] = end
        self.used += took / self.rate
        port.speaks += took / self.rate
        self.clock.at(end, lambda: self._through(k, port, frame, spoilt))

    def _through(self, k, port, frame, spoilt):
        others = [p for p in self._piece(k) if p is not port and p.on]
        if spoilt or all(p.listens or p.shut for p in others) or port not in self._piece(k) or not port.on or port.shut:
            port.unheard += 1
            for p in (*others, port) if spoilt else (port,):
                p.broken += 1
        else:
            if port.waiting and port.waiting[0] is frame:
                port.waiting.popleft()
            port.said += 1
            for seen in self.watch:
                seen(self.clock.now, port.name, frame)
            for p in others:
                p.hear(frame)
            port.done()
        self._next(k)
