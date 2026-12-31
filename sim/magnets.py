"""The magnet mark at a big joint, and the sensor on the T board's plug that it passes. The field is that of the sum the marks were laid out with
(docs/developments_plans/ADR-013-v2/marks.py), which says at its top what is assumed. What a mill, some glue and one sensor among many do to it is drawn by chance, within what the sheets allow."""

from __future__ import annotations

import importlib.util
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

import buses

TEXT = buses.load()["magnet"]
FULL, COUNTS = 2.0 * TEXT["middle"], 4096       # mV and steps of the T board's input
PLACED = 0.3                                    # degrees the mark lies beside the drawing at most: 0.25 mm at 50 (assumed)
RESTS, GAIN, NOISE = 90.0, 0.10, 1.0            # mV off the middle without a field, and share of the gain off, at most (DRV5055's sheet); mV of noise (assumed)


@lru_cache(None)
def _sum():
    file = Path(__file__).resolve().parents[1] / "docs/developments_plans/ADR-013-v2/marks.py"
    spec = importlib.util.spec_from_file_location("the_marks_sum", file)
    its = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(its)
    return its


@lru_cache(None)
def _field(joint):
    """mT for each angle beside the mark, degrees."""
    gap, radius, _ = _sum().JOINTS[joint]
    aside = np.arange(0, 25, 0.1)
    return np.degrees(aside / radius), np.array([_sum().field(x, gap + _sum().DEEPER) for x in aside])


class Magnet:
    def __init__(self, arm, at, k):
        chance = np.random.default_rng(100 + k)
        self.arm, self.joint, self.j, self.chance = arm, at["joint"], int(at["joint"][1]) - 1, chance
        self.stands = at["stands"] + chance.uniform(-PLACED, PLACED)        # where the metal has it, in the joint's true degrees
        self.rests, self.gain, self.way = chance.uniform(-RESTS, RESTS), 1 + chance.uniform(-GAIN, GAIN), chance.choice([-1, 1])
        self.stray = chance.uniform(-1, 1, 2) * _sum().STRAY                # the motor's own field, which goes round with the motor's magnets
        self.there, self.wire = True, True                                  # the magnet; the sensor's wire

    def reads(self):
        """mV, as the T board measures it."""
        if not self.wire:
            return round(FULL)                                              # 47 kΩ on the T board pull it up (Hardware/boards/t-board/README.md, "Mark")
        beside = math.degrees(self.arm.data.qpos[self.j]) - self.stands
        stray = self.stray @ (math.cos(math.radians(40 * beside)), math.sin(math.radians(40 * beside)))
        felt = float(np.interp(abs(beside), *_field(self.joint), right=0.0)) * self.there + stray
        said = TEXT["middle"] + self.rests + self.way * felt * TEXT["gain"] * self.gain + self.chance.normal(0, NOISE)
        return round(min(max(said, 0.0), FULL) / FULL * COUNTS) * FULL / COUNTS
