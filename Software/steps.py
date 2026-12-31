"""What everything has in common that has the arm do one thing after the other, over the link to its control board: a change of tool, a move by hand.

    it = Something(link)
    it.tick()                   every few milliseconds, after link.tick()
    it.says                     what goes on, in words
    it.done, it.failed          at its end: done, or why not, for a person
    it.came                     what came of it, where that is not plain

One that is built on it gives `_steps`, a generator: it yields as long as it has to wait, and raises Stuck where it cannot go on.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import link as links  # noqa: E402
from tool_change import TIP, TOOLS  # noqa: E402

POWER = 6.0                     # s until a tool has its power and has said who it is
STILL = 3.0                     # s without an answer, or without the arm going on along its path: something is wrong


class Stuck(Exception):
    """It ends here. Its words are for a person."""


class Steps:
    own = False                                                 # True: it thinks in what each joint says of itself, as whoever sets a joint up has to, and not in the drawn arm
    beside = np.zeros(6)                                        # degrees that each joint says more than it stands, as far as that is known and its zero not set yet
    where = ""                                                  # what a person has to know besides, of where the arm stands: goes behind every reason

    def __init__(self, link):
        self.link, self.says, self.done, self.failed, self.came, self._steps = link, "", False, "", "", iter(())

    def tick(self):
        if self.done or self.failed or self.link.report is None:
            return
        try:
            self._still_well()
            next(self._steps)
        except StopIteration:
            self.done, self.says = True, "done"
        except Stuck as why:
            self.failed = self.says = str(why)
            self.link.running = False                           # nothing more is sent of its path: or the arm would go on by itself when a wire that was out is in again
            self.link.renew_no_more()

    def _still_well(self):
        """Raises Stuck when something came in between."""

    def _until(self, so, seconds):
        began = self.link.now
        while not so() and self.link.now - began < seconds:
            yield
        return so()

    def _ask(self, what, *value):
        self.link.ask(what, value)
        yield from self._answer(what)

    def _answer(self, what):
        yield from self._until(lambda: self.link.answer is not None, STILL)
        if self.link.answer != "done":
            raise Stuck(f'the board does not do "{what}": {self.link.answer or "no answer"}{self.where}')

    def _tells(self, tool):
        """The control board plans for this tool from now on. False: it does not take it."""
        self.link.plan_for(tool, TIP[TOOLS.index(tool)][:3, 3] if tool else (0.0, 0.0, 0.0))
        yield from self._until(lambda: self.link.answer is not None, STILL)
        return self.link.answer == "done"

    def _plan_for(self, tool):
        """A tool with a board of its own has to have said once who it is, or the control board takes no path for it. For that it gets its power."""
        if (yield from self._tells(tool)):
            return
        is_on = lambda: self.link.tool["state"] if self.link.tool and self.link.tool["name"] == tool else None
        if tool and is_on() == "off":
            yield from self._ask("tool power", 1)
            if (yield from self._until(lambda: is_on() == "on", POWER)) and (yield from self._tells(tool)):
                return
            raise Stuck(f"the {tool} does not say itself that it is the {tool}: {self.link.tool_words}. Somebody has to look which tool it is, and take it off by hand")
        raise Stuck(f'the board does not do "tool": {self.link.answer or "no answer"}{self.where}')

    def _drawn(self, angles):
        return angles if self.own else self.link.drawn(angles - self.beside)

    def _stands(self):
        return self._drawn(np.array(self.link.report["target"]) / links.PULSES * 360)

    def _is_at(self):
        return self._drawn(np.array(self.link.report["angle"]) / links.PULSES * 360)

    def _run(self, path):
        self.link.run(path, own=self.own, beside=self.beside)
        how, since = None, self.link.now
        while self.link.running:
            goes = (self.link.report["path"], self.link.report["reached"], self.link.report["moves"])
            how, since = goes, self.link.now if goes != how or goes[2] else since
            if self.link.now - since > STILL:
                self.link.running = False                       # nothing more is sent of it
                raise Stuck(f"the arm does not go on {self.says}{f': {self.link.why}' if self.link.why else ''}{self.where}")
            yield
        if self.link.refused:
            raise Stuck(f"the board refuses the path {self.says}: {self.link.refused}{self.where}")
