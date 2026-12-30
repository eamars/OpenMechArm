"""Where the touch probe touches the base plate to set the arm's zeros fine, and in which order: writes arm/touches.toml, which Software/by_probe.py works by.

    python sim/apps/plate_touches.py            some minutes; to be run again when the base plate, the probe or what stands near them has changed

Which places there are, and which of them tell the joints best, is reckoned by the trial that the way was chosen with (docs/developments_plans/ADR-013-v2/research: probe_touches.py, fine_zero.py).
"""

from __future__ import annotations

import sys
import tomllib
from itertools import permutations
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "docs/developments_plans/ADR-013-v2/research")]

import fine_zero  # noqa: E402
import probe_touches  # noqa: E402
import probes  # noqa: E402
from tool_change import ARM, REST_DEG, TIP, begin  # noqa: E402

BACK, BEHIND = 8.0, 6.5         # mm (Software/by_probe.py)
SLIPS, SHOWS = 0.2, 0.2         # degrees a link may slip, and the mm that has to make at one touch of the quick look at least (Software/plate.py, SEEMS)
FIRST = 0.4                     # mm that the stem stays off the edge as the ball touches
FILE = REPO / "arm" / "touches.toml"
HEAD = """# Where the touch probe touches the base plate to set the arm's zeros fine, in this order. Written by sim/apps/plate_touches.py; nobody changes it by hand.
#
# what     "first": its height tells shoulder, elbow and wrist roughly, so that the next ones land where they should; "fit": the zeros are fitted to it; "watch": kept out of the fit, to bear it out
# place    on the drawn plate, mm; face = the way it looks there
# joints   degrees, with the ball a hair off the place
# beside   mm the ball lands beside its place at most, with zeros as wrong as a first zero may be
# look     which three the arm touches each time it takes the probe, and in which order, to see whether all is as it was
"""


def searched(face, joints):
    """Whether the ball meets the plate there before the stylus's stem meets the plate's upper edge, and the arm can follow its search from end to end: from where it begins to behind the plate, with zeros
    as wrong as they may be."""
    along, (_, stem, ball) = ARM.fk(joints)[:3, 2], probes.table()[probes.fitted()]["stylus"]
    if face[2] < 0.5 and (ball - stem) / 2 - probe_touches.DEEP * (along @ face) / abs(along[2]) < FIRST:
        return False
    try:
        begin(np.degrees(joints), 2).line(BACK * face, 100.0).line(-(BACK + BEHIND) * face, 100.0)
    except RuntimeError:
        return False
    return True


def quick(faces, joints):
    """Three touches for a quick look, in their order: one on the plate's top, one on its front edge and one on a side, so that no shift of the plate or the tip is missed; of these the three with the
    shortest way from rest and back at which each joint that has slipped shows on at least one."""
    moves = np.abs(np.stack([(over(joints + 1e-4 * np.eye(6)[j]) - over(joints - 1e-4 * np.eye(6)[j])) / 2e-4 for over in [lambda q: np.array([(ARM.fk(np.radians(a)) @ (TIP[probe_touches.PROBE] @ [0, 0, -probe_touches.BALL, 1.0]))[:3] @ f
                             for a, f in zip(q, faces)])] for j in range(5)], 1)) * SLIPS                          # mm at each touch, by J1 to J5
    takes = lambda a, b: begin(a, probe_touches.PROBE).joints(b).path().seconds
    ways = {}
    for three in permutations(range(len(faces)), 3):
        if len({tuple(np.abs(faces[k]).round()) for k in three}) == 3 and (moves[list(three)].max(0) > SHOWS).all():
            stands = [REST_DEG, *(joints[k] for k in three), REST_DEG]
            ways[three] = sum(takes(a, b) for a, b in zip(stands, stands[1:]))
    return min(ways, key=ways.get)


def behind():
    """What is wrong with the chosen touches on the arm as it is drawn now, in words."""
    bench, wrong = probe_touches.Bench(0.0), []
    for k, touch in enumerate(tomllib.loads(FILE.read_text(encoding="utf-8"))["touch"], 1):
        place, face, joints = np.array(touch["place"]), np.array(touch["face"], float), np.radians(touch["joints"])
        bench.stands(REST_DEG)
        ball = ARM.fk(joints) @ (TIP[probe_touches.PROBE] @ [0.0, 0.0, -probe_touches.BALL, 1.0])
        why = "the plate is not there" if not bench._solid(place, face) else "the ball does not meet its place" if not 0.0 < face @ (ball[:3] - place) - probe_touches.BALL < 0.3 else \
            "something is in the way" if not bench.free(joints) else "the search there cannot be followed" if not searched(face, joints) else ""
        if why:
            wrong.append(f"touch {k}: {why}")
    return [f"{'; '.join(wrong)}: python sim/apps/plate_touches.py, some minutes, and the arm has to learn its plate anew"] if wrong else []


def main() -> int:
    if "kept" not in sys.argv[1:]:
        (probe_touches.OUT / "touches-0.npy").unlink(missing_ok=True)
    spots = fine_zero.Touches(where=lambda place: place[:, 0] > 0, how=searched)         # not behind the base: the arm would have to swing right round for those
    text = HEAD
    row = lambda values, digits: "[" + ", ".join(f"{v + 0.0:.{digits}f}" for v in values) + "]"
    order = list(fine_zero.in_order(spots))
    look = quick(np.array([spots.faces[k] for k, *_ in order]), np.degrees([spots.joints[k] for k, *_ in order]))
    for n, (k, what, beside) in enumerate(order):
        text += f'\n[[touch]]\nwhat = "{what}"\nplace = {row(spots.place[k], 1)}\nface = {row(spots.faces[k], 0)}\njoints = {row(np.degrees(spots.joints[k]), 3)}\nbeside = {beside:.1f}\n'
        text += f"look = {look.index(n) + 1}\n" if n in look else ""
    FILE.write_text(text, encoding="utf-8", newline="\n")
    print(f"{text.count('[[touch]]')} touches written to {FILE.relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
