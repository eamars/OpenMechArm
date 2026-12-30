"""A way through the free air from one posture to another, where the straight one is blocked. Only prints ask for it, for the few ways between two lines on which the arm has to come back held
another way.

    around(rises, blocker)      rises = for each end the postures straight up from it, itself the first, each reached from the one before without touching anything; blocker(radians) = what
                                is in the way with the arm like this, or None

Everything here is in radians, as the arm's own sums are. Two trees of free postures are grown towards each other in the space of the joints.
"""

from __future__ import annotations

import math

import numpy as np

import engine
from trial import LEVERS

NEAR = 2.0                      # mm: nothing moves farther between two postures that were looked at
LOOKS = 30000                   # how many postures are looked at before it is given up
HOP = 80.0                      # mm that anything moves from one posture of a tree to the next, at most


def steps(a, b, most=NEAR):
    """The postures from a to b, a left out, so close together that nothing moves farther than this from one to the next."""
    n = max(int(math.ceil((LEVERS * np.abs(b - a)).max() / most)), 1)
    return a + (b - a) * np.linspace(0, 1, n + 1)[1:, None]


class _Air:
    def __init__(self, a, b, blocker):
        self.a, self.b, self.blocker, self.rng, self.looks = a, b, blocker, np.random.default_rng(0), 0
        reach, limits = np.radians([40.0, 40.0, 40.0, 360.0, 360.0, 360.0]), engine.ARM.limits
        self.low = np.maximum(np.minimum(a, b) - reach, limits[:, 0])
        self.high = np.minimum(np.maximum(a, b) + reach, limits[:, 1])

    def free(self, a, b):
        between = steps(a, b)
        for first in (3, 1, 0, 2):                              # every fourth of them first: what is blocked shows sooner
            for q in between[first::4]:
                self.looks += 1
                if self.blocker(q) is not None:
                    return False
        return True

    def search(self, rises):
        """The way, or None and which end has less room."""
        trees = [[self.a], [self.b]]
        parents = [[-1], [-1]]
        for side, rise in enumerate(rises):                     # straight up is most often the way out
            for q in rise:
                trees[side].append(q)
                parents[side].append(len(trees[side]) - 2)

        def grow(side, aim):
            have = np.array(trees[side])
            near = int((LEVERS * np.abs(have - aim)).max(1).argmin())
            far = (LEVERS * np.abs(aim - have[near])).max()
            q = aim if far <= HOP else have[near] + (aim - have[near]) * HOP / far
            if not self.free(have[near], q):
                return None, False
            trees[side].append(q)
            parents[side].append(near)
            return q, far <= HOP

        turn = 0
        while self.looks < LOOKS:
            turn += 1
            side = turn % 2
            q, _ = grow(side, self.rng.uniform(self.low, self.high))
            while q is not None:
                got, there = grow(1 - side, q)
                if got is None:
                    break
                if there:
                    ends = []
                    for s in (0, 1):
                        i, chain = len(trees[s]) - 1, []
                        while i >= 0:
                            chain.append(trees[s][i])
                            i = parents[s][i]
                        ends.append(chain)
                    return ends[0][::-1] + ends[1][1:], None
        return None, 0 if len(trees[0]) - len(rises[0]) <= len(trees[1]) - len(rises[1]) else 1

    def shorter(self, way):
        for _ in range(40):
            if len(way) < 3:
                break
            i, j = sorted(self.rng.choice(len(way), 2, replace=False))
            if j - i > 1 and self.free(way[i], way[j]):
                way = way[:i + 1] + way[j:]
        return way


def around(rises, blocker):
    """The postures along the way, close enough together that nothing can be passed unseen, and None. Or None, and which of the two ends is shut in, 0 or 1."""
    a, b = rises
    air = _Air(a[0], b[0], blocker)
    for h in (0, 1, 2, 4, 8, 12, 20):                           # as low as it goes: straight over, else from higher up
        if h < min(len(a), len(b)) and air.free(a[h], b[h]):
            way = [*a[:h + 1], *b[h::-1]]
            break
    else:
        way, shut = air.search((a[1:], b[1:]))
        if way is None:
            return None, shut
    way = air.shorter(way)
    return np.concatenate([way[0][None], *(steps(p, q) for p, q in zip(way, way[1:]))]), None
