"""The arm sets its zeros fine: with the touch probe on it touches the base plate at the places of arm/touches.toml, and what that says of J1 to J5 is reckoned by plate.py. As it puts the probe back, J6 is
told by where it feels the two ends of the probe's lock ring.

    it = FineZero(link, plate)          then as any other (steps.py)
    it = FineZero(link, plate, look=True)       it only takes the probe, and has a quick look at the plate with it. If all is as it was, the probe stays on; else it goes on with all touches, to tell why
    it.well                             whether that look found all as it was
    it.missed                           whether it came down beside the probe, and somebody has to put that on by hand
    it.unfit                            why the plate does not fit, "" if it does
    it.beside                           how many degrees more each joint says than it did when the plate was learnt, once it is done; all 0 when it was learnt only now

It takes the probe from its holder itself, or begins with one that somebody has put on by hand. It sets no zero: that is done without a tool, by whoever asked for this (by_hand.py).
"""

from __future__ import annotations

import itertools

import numpy as np

import link as links
import planner
from change import J6, Change, Room
from plate import LOOKS, TOLD, TOUCHES, words
from steps import Stuck
from tool_change import ARM, REST_DEG, TOOLS, begin

PROBE, J2 = "touch probe", 1
BASE, BARS, WRIST = (0,), (1, 2), (3, 4, 5)
BACK, UP = 8.0, 40.0                # mm from the plate where a search begins; and so much higher the arm goes from place to place
FURTHER = 2.0                       # mm it searches on behind where the plate may be at most: it lies up to 1.5 beside the drawing
ASIDE = 1.5                         # mm the ball lands beside a place at most with fine zeros, where its touch does not say it: what is not measured yet of the arm, and a holder that stands beside its place
FAST, SLOW = 8.0, 2.0               # mm/s: to find the plate, and to feel where it is. Straight down the elbow goes up to 2.2 times as fast as the probe, and the board lets no part of the arm
#                                     go faster than 20 towards a touch
AWAY = 0.7                          # mm back from it before it is felt again
BY_HAND = "only just got a new zero: then somebody puts the probe on by hand, and asks for the same again"
TIMES = 3                           # so often each place is felt, and the mean counts: a cheap probe repeats to 0.05 mm


def at(joints):
    return ARM.fk(np.radians(joints))[:3, 3]


def lifted(joints, up=UP):
    """The shoulder alone leans back until the tool face is so much higher: that takes the probe away from the plate's top and from its front edge alike, whichever way the wrist holds it."""
    ways = joints + np.outer(np.arange(0.0, 30.0, 0.5), np.eye(6)[J2])
    ways = ways if at(ways[-1])[2] > at(joints)[2] else 2 * joints - ways
    return next((q for q in ways if at(q)[2] - at(joints)[2] >= up), ways[-1])


def near(touch):
    """Where the search of a touch begins."""
    return begin(touch["joints"], TOOLS.index(PROBE)).line(BACK * np.array(touch["face"], float), 100.0).rows[-1]


class FineZero(Change):
    def __init__(self, link, plate, look=False):
        super().__init__(link, PROBE)
        self.plate, self.beside, self.look, self.well, self.unfit = plate, np.zeros(6), look, False, ""
        self.missed = False

    def _takes(self):
        """The probe from its holder, or one that is on already. Whether somebody has put it on by hand."""
        by_hand = self.name == PROBE and self.state in links.FIRM
        if by_hand:
            yield from self._power(PROBE)
            by_hand = self.link.locked != PROBE
            if blocks := self._room().blocker(np.radians(self._is_at())):
                raise Stuck(f"the {PROBE} is on, but the arm stands too near to go anywhere: {blocks}. Somebody has to lead it out")
        else:
            yield from super()._whole()
        self._at = None
        return by_hand

    def _whole(self):
        by_hand, felt, why = (yield from self._takes()), [], ""
        if self.look:
            self.says = "looking whether the base plate is where it was"
            if not (yield from self._looks()):
                self.well = True
                yield from self._goes_to(REST_DEG)
                return
        for k in range(len(TOUCHES)):
            self.says = f"touching the base plate, {k + 1} of {len(TOUCHES)}"
            its = yield from self._feels(TOUCHES[k])
            if its is None:
                why = f"at {words(TOUCHES[k])} no plate is felt"
                break
            felt.append(its)
            if self.plate.known:
                self.beside, why = self._told(felt)
        yield from self._goes_to(REST_DEG)
        if why:
            self.beside, self.unfit = np.zeros(6), why
            if by_hand:
                raise Stuck(f"{why}. No zero is changed. The {PROBE} is still on: take it off by hand")
        yield from self._put_back(PROBE)
        if why:
            raise Stuck(f"{why}. No zero is changed. The {PROBE} lies in its holder again")
        if self.plate.known:
            self.beside[J6] = self.plate.turned(self.ends)
        else:
            self.plate.learns(felt, self.ends)

    def _down(self):
        why = yield from super()._down()
        return self._beside_it(why)

    def _lock(self, way, tool, began=None):
        why = yield from super()._lock(way, tool, began)
        return self._beside_it(why) if way < 0 else why

    def _beside_it(self, why):
        """With a first zero that may be all that is wrong."""
        self.missed = bool(why and self.link.first_zeros.by)
        return f"{why}. Or the arm comes too far beside it, as {links.listed(self.link.first_zeros.by)} {BY_HAND}" if self.missed else why

    def _looks(self):
        felt = []
        for k in LOOKS:
            its = yield from self._feels(TOUCHES[k], 1)
            if its is None:
                return f"at {words(TOUCHES[k])} no plate is felt"
            felt.append(its)
        return self.plate.looks(felt)

    def _told(self, felt):
        beside, why = self.plate.beside(felt)
        return np.append(beside, np.zeros(6 - TOLD)), why

    def _goes_to(self, *stands, over_rest=True):
        """To one stand of the arm after the other. If something is in the way when all joints turn at once, one part of the arm goes before the others; if then still, it goes over its rest pose."""
        why = ""
        for order in (((*WRIST, *BARS, *BASE),), *itertools.permutations((WRIST, BARS, BASE)), *itertools.permutations(((*WRIST, *BASE), BARS))):
            motion = begin(self._stands(), TOOLS.index(PROBE))
            for part in order:
                to = motion.rows[-1].copy()
                to[list(part)] = stands[0][list(part)]
                motion.joints(to)
            for to in stands[1:]:
                motion.joints(to)
            verdict = planner.tried(planner.cycles(motion), self._room(), stands=self._stands())
            if verdict.ok:
                yield from self._run(verdict.path)
                return
            why = why or verdict.words
        if not over_rest or np.abs(self._stands() - REST_DEG).max() < 1:
            raise Stuck(f"finds no way {self.says}: {why}")
        yield from self._goes_to(REST_DEG, over_rest=False)
        yield from self._goes_to(*stands, over_rest=False)

    def _room(self):
        return self._rooms.get((PROBE, True)) or self._rooms.setdefault((PROBE, True), Room(PROBE, True))

    def _feels(self, touch, times=TIMES):
        """The joints' angles where the plate is felt, as they say them. The arm stands high over the place before that and after."""
        begins = near(touch)
        yield from self._goes_to(lifted(begins), begins)
        its = yield from self._searches(touch, times)
        yield from self._travel(begin(self._stands(), TOOLS.index(PROBE)).joints(lifted(self._stands())), PROBE, True)
        return its

    def _searches(self, touch, times):
        """From where a search begins, and back there."""
        face, kind = np.array(touch["face"], float), TOOLS.index(PROBE)
        line = lambda by, speed: begin(self._stands(), kind).line(by * face, speed)
        past = lambda: float(face @ (at(self._touched()) - at(self._stands())))            # mm: so much further the arm has gone until it stood
        yield from self._go(line(-(BACK + touch.get("beside", ASIDE) + FURTHER), FAST), until="probe")
        its = []
        while self.link.touched is not None and len(its) < times:
            yield from self._go(line(past() + AWAY, FAST))
            yield from self._go(line(-2 * AWAY, SLOW), until="probe")
            if self.link.touched is not None:
                its.append(self.link.touched)
        yield from self._go(begin(self._stands(), kind).line(BACK * face, FAST * 3))
        return np.mean(its, 0) if len(its) == times else None
