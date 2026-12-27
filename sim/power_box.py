"""The power box as the arm and the control board meet it: what its safety relay does with their power and their signals when somebody stops the arm.

    arm.box.lets_go()                   # the grip is let go, or the emergency stop pressed, or the braking module is too hot: to the relay it is the same
    arm.box.reset()                     # that is over, and reset was pressed
    arm.box.again()                     # both, one after the other, and the joints have woken
    arm.box.cuts = arm.box.LATEST       # the other end of what the relay may take
    arm.box.stuck["leader", 0] = True   # what the control board's leader, or its "watch", reads of a contact, whatever that does: True is "go"

The relay's two quick contacts go to both processors of the control board. The safety line and the 48 V follow later, whatever any program does. How the circuit does
that, and what happens when a part of it is broken: sim/stop.py. Here it is whole, and its times are the relay's own (Omron G9SE-221-T05), each at the end that is worse for the arm:
the warning as late as it may come, the cut as early. The contactor behind it opens later still; here the 48 V goes with the safety line.

arm.power(0.0) is something else: the 48 V supply dies, a fuse blows, the trunk breaks. Nothing warns of that, and the contacts stay as they are.
"""

from __future__ import annotations

QUICK = 0.015                           # s from the button to the quick contacts, at most
SET_TO = 0.5                            # s from the button to the delayed ones, as its two switches are set (docs/todo.md, the power box alone)
BESIDE = 0.1                            # that is good to a tenth
CLOSES = 0.05                           # s: the control board has had its power for a while when the box is reset, so it has seen the contacts open. Here it may have had it for no time at all
WAKE = 2.2                              # s until all joints have woken


class PowerBox:
    EARLIEST, LATEST = SET_TO * (1 - BESIDE), SET_TO * (1 + BESIDE) + QUICK

    def __init__(self, arm):
        self.arm, self.on, self.quick, self.cuts, self.stuck, self.volts, self._goes = arm, False, QUICK, self.EARLIEST, {}, 0.0, 0

    def reads(self, who):
        """The pins of one of the control board's processors: "leader" or "watch"."""
        return lambda contact: self.stuck.get((who, contact), self.on)

    def _in(self, seconds, then):
        """Unless something else is done with the box before."""
        goes = self._goes

        def now():
            if goes == self._goes:
                then()
        self.arm.clock.after(seconds, now)

    def _contacts(self, on):
        self.on = on

    def powered(self, volts):
        """The arm has these volts from now on. With them comes the relay, if it was off."""
        self.volts = volts
        if volts > 0 and not self.on:
            self._goes += 1
            self._in(CLOSES, lambda: self._contacts(True))

    def dead(self):
        """All power is gone, that of the relay as well."""
        self._goes += 1
        self.on = False

    def lets_go(self):
        self._goes += 1
        self._in(self.quick, lambda: self._contacts(False))
        self._in(self.cuts, self._cut)

    def _cut(self):
        self.arm.safe(False)
        self.arm.power(0.0)

    def reset(self):
        self.arm.safe(True)
        self.arm.power(48.0)

    def again(self):
        self.lets_go()
        self.arm.clock.run(self.LATEST + 0.2)       # a person waits five seconds
        self.reset()
        self.arm.clock.run(WAKE)
