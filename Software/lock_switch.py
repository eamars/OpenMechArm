"""Whether the switch under the lock ring stands where it was set. Its word is what says that a tool is locked. It is set by hand with a gauge, and one unit clicks more than a millimetre from
where the next one does. So only the arm can tell whether it was set right, and whether it has stayed so: each time it shuts the ring it reads how far that is from locked as the switch says "shut".

    switch = LockSwitch(file)       what it has read is kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    switch.reads(1.8)               at every tool that is taken: so many degrees before the ring was locked. None = it did not say "shut" at all. "" when that is well, or what is wrong
    switch.wrong                    what was wrong the last time, for a person; "" = nothing. As long as there is something the arm takes no tool on the switch's word
    switch.stands                   "out of place", "right", or "not read yet": no tool was taken since its memory began
    switch.set_anew()               a person has set it, or put in another one, or another flange: its memory begins anew

What is remembered are its own first readings. They begin after set_anew(), are full after FIRST changes, and every later reading is held against them.
"""

from __future__ import annotations

import sys
from pathlib import Path

CAD = str(Path(__file__).resolve().parents[1] / "CAD")
sys.path[:0] = [CAD] if CAD not in sys.path else []

import kept  # noqa: E402
import tool_mount  # noqa: E402

FROM, TO = tool_mount.PROVEN    # degrees before locked: between these it has to change, as it is read. Further out the heads may not be in their seats yet, further in a locked ring may read as open
MOVED = 0.5                     # degrees from its own first readings: one that slips by half a millimetre moves by more, and mostly stays between the two above
FIRST = 10
SAID = "I have set the lock switch"             # what a person then tells the arm, as the page's button has it


class LockSwitch:
    def __init__(self, file=None):
        self.file, self._kept = file, {"first": [], "wrong": ""}
        if file:
            self._kept = kept.read(file, self._kept)

    wrong = property(lambda self: self._kept["wrong"])
    first = property(lambda self: self._kept["first"])
    stands = property(lambda self: "out of place" if self.wrong else "right" if self.first else "not read yet")

    def _keep(self, first, wrong):
        self._kept = {"first": first, "wrong": wrong}
        if self.file:
            kept.write(self.file, self._kept)

    def set_anew(self):
        self._keep([], "")

    def reads(self, before):
        wrong = self._judged(before)
        self._keep(self.first if wrong or len(self.first) >= FIRST else [*self.first, round(before, 2)], wrong)
        return wrong

    def _judged(self, before):
        says = f'the switch under the lock ring said "shut" {max(before or 0, 0):.1f} degrees before the ring was locked'
        stands = lambda off: f"too far {'out' if off > 0 else 'in'}"
        its = sum(self.first) / len(self.first) if self.first else before
        if before is None:
            wrong = 'the switch under the lock ring did not say "shut", though J6 felt the end of the ring\'s way: it stands too far in, or it is broken'
        elif not FROM <= before <= TO:
            wrong = f"{says}. That has to be between {FROM} and {TO}: it stands {stands(before - FROM)}"
        elif abs(before - its) > MOVED:
            wrong = f"{says}, and at its first changes {its:.1f}: it has slipped, and stands {stands(before - its)}. Look at its screws"
        else:
            return ""
        return f'{wrong}. Somebody has to set it again by its gauge, and then tell the arm: "{SAID}"'
