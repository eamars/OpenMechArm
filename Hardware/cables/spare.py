"""The length to spare at the plugs: where it is asked, whether the wire has it as it lies, and where there must never be any (spare.toml). Part of check.py.

The 48 V wires through J1, J2 and J3 get their plugs soldered on at the arm, so there is wire enough between the last tie and the plug for two hands and an iron, and for two more tries. A thin wire or
one of the wrist's is made again at the bench, whole."""
from __future__ import annotations
import numpy as np
import lay


def free(s, k, line):
    """mm of wire between the plug at this end and the hold that ties the wire first; None where no hold beside a joint has it."""
    if s["first"][k] is None: return None
    y, _, u = lay.curve(line); at = u[np.linalg.norm(y - s["first"][k][0], axis=1).argmin()]; return float(at if k == 0 else u[-1] - at)


def missing(lines):
    """What is not right with the length to spare, in words."""
    bad, asked = [], lay._SPARE["asked"]
    for s, line in zip(lay.ropes(), lines):
        if (n := lay.NEVER.get(s["cable"])):
            y, _, u = lay.curve(line); mm = lay.reaches(s, s["ends"].index(n["end"]), y, u)
            if mm > n["most"]: bad.append(f"{s['cable']}: reaches {mm:.0f} mm past its last tie at {n['end']}, {n['most']} are the most: {n['why']}")
        for k in (0, 1):
            if s["cable"].startswith(tuple(asked)) and (mm := free(s, k, line)) is not None and mm < (want := next(v for c, v in asked.items() if s["cable"].startswith(c))):
                bad.append(f"{s['cable']}: {mm:.0f} mm of wire between the last tie and the plug at {s['ends'][k]}, {want:g} are asked, so that it can be soldered there")
    return bad
