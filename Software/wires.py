"""The two wires from the arm's computer to the real control board: a serial line to the processor that leads the arm, USB to the one that watches it.

    leader, watch = to_the_board()
    leader.send(bytes)          never waits. What does not go out at once goes with the next call. Nothing is sent on a wire that is not there: whoever uses it says again what has not arrived
    leader.heard()              what has come since the last call. Opens the wire when it is not open, and again when it has been away: once a second
    leader.trouble              why nothing comes, for a person. "" while it is open

Run on the arm's computer:  python3 Software/wires.py      what comes on each of them, for ten seconds. Sends nothing

It needs Linux, and nothing beside Python itself.
"""

from __future__ import annotations

import glob
import os
import sys
import time

LEADER, WATCH = "/dev/ttyTHS1", "/dev/serial/by-id/usb-OpenMechArm_OpenMechArm_watch_*"        # the Jetson's pins 8 and 10; the name the watch gives itself (Firmware/control/chip/watch/usb.c)
TRIES = 1.0                     # s until a wire that is not there is tried again
ROOM = 32 * 1024                # bytes that may wait to go out: 0.1 s of the serial line
AT_ONCE = 64 * 1024
MISSING = {LEADER: "this computer has no serial line for the control board", WATCH: "the control board's watch is not there: is its USB cable in, at both ends, and has the board its power?"}


class Port:
    """A serial device as it is: 8 bits, nothing added, nothing kept back, and nobody else may open it."""

    def __init__(self, name, baud):
        import fcntl
        import termios
        import tty
        self.file = os.open(name, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            fcntl.ioctl(self.file, termios.TIOCEXCL)
            tty.setraw(self.file)
            how = termios.tcgetattr(self.file)
            how[2] = how[2] & ~(termios.CRTSCTS | termios.CSTOPB) | termios.CLOCAL | termios.CREAD
            how[4] = how[5] = getattr(termios, f"B{baud}")
            how[6][termios.VMIN] = how[6][termios.VTIME] = 0
            termios.tcsetattr(self.file, termios.TCSANOW, how)
            termios.tcflush(self.file, termios.TCIOFLUSH)
        except Exception:
            self.close()
            raise

    def read(self):
        try:
            return os.read(self.file, AT_ONCE)
        except BlockingIOError:
            return b""

    def write(self, data):
        try:
            return os.write(self.file, data)
        except BlockingIOError:
            return 0

    def alive(self):
        return os.path.exists(f"/proc/self/fd/{self.file}") and os.path.exists(os.readlink(f"/proc/self/fd/{self.file}"))

    def close(self):
        os.close(self.file)


class Wire:
    def __init__(self, opens, missing="it is not there", clock=time.monotonic):
        """opens() gives something with read(), write(data) = how many of them it took, alive() and close(), or raises OSError. missing = what a person is told then."""
        self.opens, self.missing, self.clock = opens, missing, clock
        self.trouble, self._port, self._out, self._tried = missing, None, bytearray(), None

    def heard(self):
        if self._port is None and not self._opened():
            return b""
        try:
            data = self._port.read()
            if not data and not self._port.alive():             # a USB plug that is out: such a port only says that it has nothing
                raise OSError(self.missing)
            self._goes_out()
            return data
        except OSError as why:
            self._gone(why)
            return b""

    def send(self, data):
        if self._port is None or len(self._out) + len(data) > ROOM:
            return
        self._out += data
        try:
            self._goes_out()
        except OSError as why:
            self._gone(why)

    def _goes_out(self):
        while self._out:
            took = self._port.write(bytes(self._out))
            if not took:
                return
            del self._out[:took]

    def _opened(self):
        if self._tried is not None and self.clock() - self._tried < TRIES:
            return False
        self._tried = self.clock()
        try:
            self._port, self.trouble = self.opens(), ""
        except OSError as why:
            self.trouble = self._words(why)
        return self._port is not None

    def _gone(self, why):
        self.trouble = self._words(why)
        try:
            self._port.close()
        except OSError:
            pass
        self._port, self._out = None, bytearray()

    def _words(self, why):
        if isinstance(why, PermissionError):
            return f"this program may not use {why.filename}: the user it runs as has to be in the group that owns it"
        if getattr(why, "errno", None) == 16:                   # EBUSY
            return f"another program uses {why.filename}, perhaps this one, started before"
        return self.missing


def _named(pattern, baud):
    def opens():
        names = sorted(glob.glob(pattern))
        if not names:
            raise FileNotFoundError(pattern)
        return Port(names[0], baud)
    return Wire(opens, MISSING.get(pattern, f"{pattern} is not there"))


def to_the_board(leader=LEADER, watch=WATCH, baud=3000000):
    """baud: the serial line's (arm/buses.toml, "link"). USB has none and takes any."""
    if not sys.platform.startswith("linux"):
        raise OSError("the real arm's wires are on the arm's own computer, which runs Linux. Here there is only the simulated arm")
    return _named(leader, baud), _named(watch, baud)


def main():
    wires, came = dict(zip(("the serial line, from the one that leads", "USB, from the one that watches"), to_the_board())), {}
    began = time.monotonic()
    while time.monotonic() - began < 10:
        for name, wire in wires.items():
            came[name] = came.get(name, b"") + wire.heard()
        time.sleep(0.002)
    for name, wire in wires.items():
        print(f"{name}: {wire.trouble or f'{len(came[name]) / 10000:.1f} KB a second, {came[name].count(0) / 10:.0f} messages a second'}")


if __name__ == "__main__":
    main()
