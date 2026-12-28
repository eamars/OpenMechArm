"""Whether the arm's zeros are good enough for a job. Which joints have a first zero only: newly set, by their zero pin or by their magnet mark, and not set fine by the touch probe since. The arm moves with it and may fetch the probe, and runs no job.
And whether the base plate was felt where it belongs when the arm last touched it.

    first = FirstZeros(file)        kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    first.by                        {"J3": "mark", "J5": "pin"}
    first.newly("J3", "mark")       before the joint takes it: whatever comes in between, no job runs on it
    first.fine("J3")
    first.unfit                     {"joint": "J2", "why": "..."}: that joint stands beside where it stood, though nobody has set its zero. joint "": the plate itself does not fit. None: all is well
    first.does_not_fit(why, "J2"), first.fits()
    first.not_yet(known, changed)   why the arm may not take the base plate as it feels it now for the one it goes by from now on, or "". known: it goes by one already. changed: a person says that the plate
                                    or the probe is another one

A zero that a joint has proved by its own data is not newly set and needs nothing.
"""

from __future__ import annotations

import kept

NAMES = [f"J{j}" for j in range(1, 7)]


class FirstZeros:
    def __init__(self, file=None):
        has = {"by": {}, "unfit": None}
        self.file, has = file, kept.read(file, has) if file else has
        self.by, self.unfit = has["by"], has["unfit"]

    def _is(self, by, unfit):
        self.by, self.unfit = {name: by[name] for name in NAMES if name in by}, unfit
        if self.file:
            kept.write(self.file, {"by": self.by, "unfit": self.unfit})

    def newly(self, joint, by):
        self._is({**self.by, joint: by}, None if self.unfit and self.unfit["joint"] == joint else self.unfit)

    def fine(self, joint):
        self._is({name: by for name, by in self.by.items() if name != joint}, self.unfit)

    def does_not_fit(self, why, joint=""):
        self._is(self.by, {"joint": joint, "why": why})

    def fits(self):
        self._is(self.by, None)

    def not_yet(self, known, changed=False):
        if known and not changed:
            return ""
        from link import listed
        marked = [name for name, by in self.by.items() if by == "mark"]
        if marked:                                              # what is wrong with that one would be taken for right for good
            return f"{listed(marked)} {'has its' if len(marked) == 1 else 'have their'} zero from a magnet mark only, and there is no plate to hold it against. The zero pin comes first"
        if changed and self.by and len(self.by) < len(NAMES):
            return f"the zero of {listed(self.by)} is newly set, and with another plate or another probe nothing can tell whether it is fine. All six zero pins come first"
        return ""
