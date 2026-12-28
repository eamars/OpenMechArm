"""The magnet marks at the big joints: what the arm has learnt of them, and what a pass over one says.

    marks = MagnetMarks(file)       kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    marks.known                     {"J3": {"at": -120.87, "wide": 7.4, "rests": 1702.0}}: the angle at which the joint stands before its magnet, learnt while its zero was known; the degrees between
                                    the two edges of the field; what the sensor says without a magnet, mV
    marks.learns("J3", -120.87, 7.4, 1702.0)
    marks.first                     ["J3"]: whose zero came from its mark and from nothing better since. That is good enough to fetch the touch probe, which sets it fine, and for no job
    marks.shows("J3")               its zero is taken from its mark
    marks.is_fine("J3")             its zero was shown by something better: the mark has to be learnt again from that. A link that was off comes back a little beside its old centre
    marks.field("J3", mV)           how many mT it feels, whichever way round the magnet was glued in
    broken(mV)                      whether the sensor says nothing or has a wire off
    middle(samples, wide, off)      of one pass, [(degrees, mT), ...]: the middle between the two edges of the field, the degrees between them, and "" or what was wrong with it. wide = what
                                    that should be, off = by which share it may be off

The place is the metal's and not the joint's: another joint between the same two links has it at the same angle. That is what the marks are for (docs/zeroing.md).
"""

from __future__ import annotations

import sys
from pathlib import Path

ARM = str(Path(__file__).resolve().parents[1] / "arm")
sys.path[:0] = [] if ARM in sys.path else [ARM]

import buses  # noqa: E402
import kept  # noqa: E402

TEXT = buses.load()
MAGNET, NO_VALUE = TEXT["magnet"], TEXT["own"]["no_value"]
MARKED = {at["joint"]: at for at in buses.marks(TEXT)}
ENDS = MAGNET["dead"], 2 * MAGNET["middle"] - MAGNET["dead"]


class MagnetMarks:
    def __init__(self, file=None):
        has = {"known": {}, "first": []}
        self.file, has = file, kept.read(file, has) if file else has
        self.known, self.first = has["known"], has["first"]

    def _keep(self):
        if self.file:
            kept.write(self.file, {"known": self.known, "first": self.first})

    def shows(self, joint):
        self.first = [name for name in MARKED if name == joint or name in self.first]
        self._keep()

    def is_fine(self, joint):
        self.first = [name for name in self.first if name != joint]
        self.known = {name: its for name, its in self.known.items() if name != joint}
        self._keep()

    def learns(self, joint, at, wide, rests):
        self.known = {**self.known, joint: {"at": round(float(at), 3), "wide": round(float(wide), 2), "rests": round(float(rests), 1)}}
        self._keep()

    def field(self, joint, millivolts, rests=None):
        return abs(millivolts - (rests or self.known.get(joint, {"rests": MAGNET["middle"]})["rests"])) / MAGNET["gain"]


def broken(millivolts):
    return millivolts is None or millivolts == NO_VALUE or not ENDS[0] < millivolts < ENDS[1]


def middle(samples, wide, off):
    at, felt = [a for a, _ in samples], [mt - MAGNET["edge"] for _, mt in samples]
    crosses = [at[k] + (at[k + 1] - at[k]) * felt[k] / (felt[k] - felt[k + 1]) for k in range(len(at) - 1) if (felt[k] < 0) != (felt[k + 1] < 0)]
    if len(crosses) < 2 or felt[0] >= 0 or felt[-1] >= 0:
        return None, 0.0, "it did not feel both edges of the magnet"
    is_wide = abs(crosses[-1] - crosses[0])
    if abs(is_wide / wide - 1) > off:
        return None, is_wide, f"what it felt is {is_wide:.1f}° wide, and its magnet is {wide:.1f}"
    return (crosses[0] + crosses[-1]) / 2, is_wide, ""
