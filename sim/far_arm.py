"""The simulated arm at the far end of two wires, in a program of its own that goes no faster than the clock, as the real control board stands beside the arm's computer. For real_check.py.

    python sim/far_arm.py       says "ports <leader> <watch>": there it listens, on this computer only. Then "now <seconds>" again and again, its own time, and it does what each line
                                says that it is told:
                                pull usb, pull serial, plug        the wire is out, or in again
                                stands                             it answers with the six joints' angles as they are, and whether the drives hold them
                                end
"""

from __future__ import annotations

import socket
import sys
import threading
import time

import numpy as np

from bus_arm import Arm
from control_board import Board
import steps  # noqa: E402, F401  (control_board.py knows the way to Software/, and that one the way to the next)
from tool_change import REST_DEG  # noqa: E402


class End:
    """One wire. Whoever comes last has it."""

    def __init__(self):
        self.door = socket.create_server(("127.0.0.1", 0))
        self.door.setblocking(False)
        self.port, self.other, self.out = self.door.getsockname()[1], None, False

    def pull(self):
        self.out = True
        self._drop()

    def _drop(self):
        if self.other:
            self.other.close()
        self.other = None

    def heard(self):
        try:
            other, _ = self.door.accept()
            other.setblocking(False)
            other.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self._drop()
            self.other = other
            if self.out:
                self._drop()
        except BlockingIOError:
            pass
        try:
            data = self.other.recv(65536) if self.other else b""
        except BlockingIOError:
            return b""
        except OSError:
            data = None
        if not data and self.other:
            self._drop()
        return data or b""

    def say(self, data):
        try:
            if self.other:
                self.other.send(data)                           # what does not go is lost, as on a wire
        except OSError:
            pass


class Far:
    """What sits in the place of the computer's program."""

    def __init__(self, leader, watch):
        self.heard, self.heard_watch = leader.say, watch.say

    def tick(self, now):
        pass


def main():
    arm = Arm(start=REST_DEG)
    board, ends, told = Board(arm), (End(), End()), []
    board.link = Far(*ends)
    arm.power(48.0)
    arm.clock.run(2.2)
    threading.Thread(target=lambda: told.extend(iter(sys.stdin.readline, "")), daemon=True).start()
    print("ports", *(end.port for end in ends), flush=True)
    began = time.monotonic() - arm.clock.now
    while True:
        while told:
            what = told.pop(0).split()
            if what == ["end"]:
                return
            if what == ["stands"]:
                print("stands", *np.round(arm.angles(), 3), board.state if hasattr(board, "state") else "", flush=True)
            elif what[0] == "pull":
                ends[what[1] == "usb"].pull()
            else:
                for end in ends:
                    end.out = False
        board._to_board(ends[0].heard())
        board._to_watch(ends[1].heard())
        arm.clock.run(0.002)
        print("now", round(arm.clock.now, 4), flush=True)
        ahead = arm.clock.now + began - time.monotonic()
        if ahead > 0:
            time.sleep(ahead)
        else:
            began -= ahead                                      # it is late, and does not catch up


if __name__ == "__main__":
    main()
