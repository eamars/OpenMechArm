"""Does the program for the real arm, Software/serve.py --arm, work over real wires? At their far end the simulated arm runs in a program of its own (far_arm.py): nothing is shared but the
bytes and the time, as beside a real control board. The time is the far arm's: on a computer that has much else to do it goes slower. The wires are pulled out and put in again, and the program
is ended and started again.

    python sim/real_check.py

Not here: the serial device itself, which only Linux has (Software/wires.py).
"""

from __future__ import annotations

import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import traced
from serve_check import Client
import serve  # noqa: E402  (serve_check.py knows the way to Software/)
import wires  # noqa: E402

HERE = Path(__file__).parent
OUT = "is its USB cable in"


class Plug:
    """What a Wire opens here."""

    def __init__(self, port):
        self.end = socket.create_connection(("127.0.0.1", port), timeout=1)
        self.end.setblocking(False)
        self.there = True

    def read(self):
        try:
            data = self.end.recv(65536)
        except BlockingIOError:
            return b""
        self.there = bool(data)
        return data

    def write(self, data):
        try:
            return self.end.send(data)
        except BlockingIOError:
            return 0

    def alive(self):
        return self.there

    def close(self):
        self.end.close()


class FarArm:
    def __init__(self):
        self.runs = subprocess.Popen([sys.executable, str(HERE / "far_arm.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.ports, self.said, self.now = [int(p) for p in self.runs.stdout.readline().split()[1:]], [], 0.0
        threading.Thread(target=self._listens, daemon=True).start()

    def _listens(self):
        for line in self.runs.stdout:
            what, *rest = line.split()
            if what == "now":
                self.now = float(rest[0])
            else:
                self.said.append(rest)

    def told(self, what):
        self.runs.stdin.write(what + "\n")
        self.runs.stdin.flush()

    def stands(self):
        """Its joints as they are, degrees, and what the control board does."""
        had = len(self.said)
        self.told("stands")
        while len(self.said) == had:
            time.sleep(0.005)
        *angles, state = self.said[-1]
        return [float(a) for a in angles], state

    def goes_on(self, seconds):
        until = self.now + seconds
        while self.now < until and self.runs.poll() is None:
            time.sleep(0.005)

    def soon(self, what, most=5.0):
        until = self.now + most
        while not (got := what()) and self.now < until and self.runs.poll() is None:
            time.sleep(0.02)
        return got

    def program(self, kept):
        return Client(serve.real(0, self.wires(), kept, clock=lambda: self.now))

    def wires(self):
        return [wires.Wire(lambda port=port: Plug(port), wires.MISSING[name]) for port, name in zip(self.ports, (wires.LEADER, wires.WATCH))]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0

    def say(good, line):
        nonlocal bad
        bad += not good
        print(("pass  " if good else "FAIL  ") + line, flush=True)

    far, kept = FarArm(), Path(tempfile.mkdtemp())
    far.told("pull serial")
    far.told("pull usb")
    far.goes_on(0.2)
    program = far.program(kept)
    far.soon(lambda: "serial line" in program.arm()["why"])
    its, no = program.arm(), program.asks("set-up")
    say(its["simulated"] is False and its["arm"] == "unknown" and "serial line" in its["why"] and "serial line" in no, f"no wire is in: {no}")
    far.told("plug")
    there = far.soon(lambda: program.arm()["arm"] == "asleep")
    say(there, "the wires go in while the program runs, and it finds the arm by itself")
    say(program.arm()["tools"] == ["hotend", "touch probe"], f"it offers what is on the bench for a print: {' and '.join(program.arm()['tools'])}")

    no = program.asks("switch-on")
    began, was = far.now, far.stands()[0]
    no = no or program.asks("move", joint="J1", by=5)
    now, state = far.stands()
    say(not no and state == "on" and abs(now[0] - was[0] - 5) < 0.1, f"it is set up and switched on, and J1 turns by {now[0] - was[0]:.2f}° in {far.now - began:.1f} s, by the wire{': ' + no if no else ''}")
    spoilt = program.server.hand.link.spoilt
    say(spoilt == 0, f"every message came whole ({spoilt} did not)")

    for wire, words in (("serial", "serial line"), ("usb", "USB")):
        program.sends("POST", f"{serve.ARM}/move", {"joint": "J1", "by": 10 if wire == "serial" else -10})
        far.soon(lambda: program.arm()["moves"])
        far.goes_on(0.6)
        far.told(f"pull {wire}")
        far.goes_on(1.5)
        a, _, b = far.stands()[0], far.goes_on(0.5), far.stands()
        its = program.ended()
        say(b[1] == "on" and max(abs(x - y) for x, y in zip(a, b[0])) < 0.02 and words in its["went_wrong"],
            f"the {wire} wire comes out while the arm moves: it comes to a stand on its path, and the page says: {its['went_wrong']}")
        far.told("plug")
        back = far.soon(lambda: not program.arm()["why"])
        far.goes_on(1.5)
        c = far.stands()
        no = program.asks("move", joint="J1", by=2)
        say(back and max(abs(x - y) for x, y in zip(b[0], c[0])) < 0.02 and not no and abs(far.stands()[0][0] - c[0][0] - 2) < 0.1,
            f"it is in again: the arm does not go on by itself, and moves when it is asked to{': ' + no if no else ''}")

    program.ends()
    a = far.stands()
    program = far.program(kept)
    on = far.soon(lambda: program.arm()["arm"] == "on")
    no = program.asks("move", joint="J1", by=2) or program.asks("stop")
    b = far.stands()
    say(a[1] == "on" and on and not no and abs(b[0][0] - a[0][0] - 2) < 0.1 and b[1] != "on", f"the program ends and starts again: the arm holds meanwhile, goes on by it, and goes onto its brakes when it is told{': ' + no if no else ''}")
    program.ends()
    far.told("end")
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
