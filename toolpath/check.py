"""The tool path generator on a small block with a sloping top: what once went wrong without a word.

    python toolpath/check.py

  - The print stands in the arm's way as it grows. (Once it did not, and every path was "clean".)
  - Printed solid, the plastic adds up to the part.
  - Between two rows of the path, where each joint turns evenly, the nozzle stays on its line.
  - With a post beside the part the whole of it still comes out, and nothing touches when every row is tried again in a model of its own.
"""

from __future__ import annotations

import math
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402  (it knows the way to the rest)
import engine  # noqa: E402
import machine  # noqa: E402
import trial  # noqa: E402

POST = {"name": "post", "box": [[340.0, 62.0, 0.0], [360.0, 80.0, 250.0]]}


def block(path, x=20.0, y=16.0, low=15.0, high=19.0):
    """A block whose top rises from `low` to `high` along x, as an STL file."""
    c = np.array([[0, 0, 0], [x, 0, 0], [x, y, 0], [0, y, 0], [0, 0, low], [x, 0, high], [x, y, high], [0, y, low]])
    faces = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    path.write_bytes(bytes(80) + struct.pack("<I", len(faces)) + b"".join(struct.pack("<12fH", 0, 0, 0, *c[list(f)].ravel(), 0) for f in faces))
    return x * y * (low + high) / 2


def seen():
    """Is a print of 40 x 40 x 40 mm in the way where it has to be, and only there?"""
    m = machine.Machine(generate.settings_of(), ((-50.0, -50.0, 0.0), 1.0, (101, 101, 61)))
    heights = np.zeros((101, 101))
    heights[30:71, 30:71] = 40.0

    def free(point, printed, in_the_air=False):
        m.printed(printed)
        m.nozzle_meets_print(in_the_air)
        held = [m.joints(np.array(point), np.array([0.0, 0.0, 1.0]), b) for b in np.arange(24) * math.pi / 12]
        return any(q is not None and m.blocker(q) is None for q in held)

    return [("a line can be laid on top of a print", free([0.0, 0.0, 40.0], heights), True),
            ("a print stops the toolhead beside its foot", free([23.0, 0.0, 0.3], heights), False),
            ("the same place is free without the print", free([23.0, 0.0, 0.3], None), True),
            ("a way through the air may not drag the nozzle over the print", free([0.0, 0.0, 40.0], heights, True), False),
            ("5 mm higher it may pass", free([0.0, 0.0, 45.0], heights, True), True)]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    found = [(what, got == wanted) for what, got, wanted in seen()]
    with tempfile.TemporaryDirectory() as folder:
        stl = Path(folder) / "block.stl"
        volume = block(stl)
        settings = generate.settings_of(changes=["line.infill=1.0"])
        settings["obstacle"] = [POST]
        job = generate.Job(stl, settings, workers=8, say=lambda text: None)
        report = job.run()
    share = report["plastic_mm3"] / volume
    found.append((f"printed solid, the plastic is {100 * share:.1f} % of the part", 0.96 < share < 1.03))
    found.append((f"the layers follow the slope: the nozzle leans {report['lean_deg']:.0f} degrees", report["lean_deg"] > 5))
    tips = lambda angles: engine.points(angles, job.machine.arm)
    goes = job.way.every(trial.PERIOD)
    rows, its = tips(job.way.angles), np.clip(np.searchsorted(job.t, goes.t, "right") - 1, 0, len(job.t) - 2)
    line, away = (rows[1:] - rows[:-1])[its], tips(goes.angles) - rows[its]
    away = away - line * np.clip((away * line).sum(1) / np.maximum((line ** 2).sum(1), 1e-12), 0.0, 1.0)[:, None]
    off = np.linalg.norm(away, axis=1)[(job.path.kind[1:] > 0)[its]].max()
    found.append((f"between two rows the nozzle stays within {off:.3f} mm of its line", off < 0.05))
    found.append(("the whole block comes out beside the post", not report["left_out"]))
    found.append((f"tried as the arm will go it: {job.wrong or 'nothing against it'}", not job.wrong))
    for what, good in found:
        print(f"{'ok  ' if good else 'FAIL'}  {what}")
    return 0 if all(good for _, good in found) else 1


if __name__ == "__main__":
    raise SystemExit(main())
