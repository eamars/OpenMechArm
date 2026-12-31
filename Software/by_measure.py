"""The arm measures itself, once: with the touch probe on it touches the base plate and the posts of the holders on the bench at the places of arm/measures.toml, and touched.py reckons from that how far its joints sit off their
drawn places. From then on every path goes by it (measured.py).

    it = Measuring(link)            then as any other (steps.py)

It takes the probe from its holder itself, or begins with one that somebody has put on by hand: an arm that was never measured may come too far beside its holder. The probe goes back into its holder once the arm goes by its
numbers, as it meets that better then. If it does not come out, or is stopped half way, the arm goes by what it went by before.
"""

from __future__ import annotations

import tomllib

import numpy as np

import touched
from by_probe import PROBE, TIMES, FineZero, near
from steps import Stuck
from tool_change import REST_DEG

MISSES = 0.05                   # mm: what the touches may miss by, as a rule, that were kept out. By sum 0.016, and 0.020 in the worst arm of twenty: more, and something has moved meanwhile


class Measuring(FineZero):
    def __init__(self, link):
        super().__init__(link, None)
        self.file = tomllib.loads(touched.FILE.read_text(encoding="utf-8"))
        for its in (*self.file["touch"], self.file["home"]):
            its["over"] = np.array(its["over"], float).reshape(-1, 6)
        self.felt = []                                          # the joints' own angles at each touch, degrees

    def _whole(self):
        touches, why = self.file["touch"], ""
        try:
            by_hand = yield from self._takes()
        except Stuck as no:
            raise Stuck(f"{no}. If it comes too far beside the {PROBE} to take it, somebody puts that on by hand, with the arm on its brakes, and asks again")
        for k, touch in enumerate(touches, 1):
            self.says = f"touching the bench to measure the arm, {k} of {len(touches)}"
            yield from self._goes_to(*touch["over"], near(touch))
            its = yield from self._searches(touch, TIMES)
            if its is None:
                why = f"nothing is felt at the {touch['on']}, {touch['place'][2]:.0f} mm over the bench, where touch {k} belongs"
                break
            self.felt.append(its)
        yield from self._goes_to(*([] if why else self.file["home"]["over"]), REST_DEG)
        if not why:
            its = touched.Touched(touches)
            numbers, misses = its.says(self.felt)
            missed = float(np.sqrt(np.mean(misses[its.kept_out] ** 2)))
            if missed > MISSES:
                why = f"the touches do not fit together: those that were kept back miss by {missed:.2f} mm. Something has moved meanwhile: a holder, the base plate or the probe"
        if by_hand and why:
            raise Stuck(f"{why}. The arm goes by what it went by before. The {PROBE} is still on: take it off by hand")
        if not why:
            self.link.measured.learns(numbers[:touched.ARM], missed)
        yield from self._put_back(PROBE)
        if why:
            raise Stuck(f"{why}. The arm goes by what it went by before. The {PROBE} lies in its holder again")
        self.came = f"the arm has measured itself, and goes by that from now on. The {int(its.kept_out.sum())} touches that were kept back miss by {missed:.3f} mm"
