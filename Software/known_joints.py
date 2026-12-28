"""Which six joints have shown their zeros, as the arm's computer remembers it: so that a new control board, which has seen no zero pin, need not ask for all six again.

    known = KnownJoints(file)       kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    known.sees("J3", "agrees", number, raw)     each time the control board tells how a joint stands. One that it trusts is written down, one that it doubts is struck out
    known.vouches("J3", number, raw)            whether this is the joint that was written down, with the same raw zero as far as that can be trusted
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import kept

TEXT = tomllib.loads((Path(__file__).resolve().parents[1] / "arm" / "buses.toml").read_text(encoding="utf-8"))
OWN, TURN = TEXT["own_data"], TEXT["joint"]["pulses"]
SURE, OPEN = ("agrees", "not looked at"), ("new board", "turned", "not known")      # words of [says] zero. Any that is in neither, and only its zero pin can tell any more


def _same(one, other):
    beside = abs(one - other) % TURN
    return min(beside, TURN - beside) <= OWN["same"] / 360 * TURN


class KnownJoints:
    def __init__(self, file=None):
        self.file, self._kept = file, kept.read(file, {}) if file else {}

    def _keep(self, fresh):
        if fresh != self._kept:
            self._kept = fresh
            if self.file:
                kept.write(self.file, fresh)

    def sees(self, name, stands, number, raw):
        if stands in SURE and number:
            was = self._kept.get(name)
            if not was or was[0] != number or not _same(raw, was[1]):
                self._keep({**self._kept, name: [number, raw]})
        elif stands not in SURE + OPEN:
            self._keep({k: v for k, v in self._kept.items() if k != name})

    def vouches(self, name, number, raw):
        was = self._kept.get(name)
        return bool(number and was and was[0] == number and (not OWN["shown"] or _same(raw, was[1])))
