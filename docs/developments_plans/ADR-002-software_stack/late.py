"""What a late or a dead computer does to the moving arm, for both places the 2 ms stream to the joints can come from. The figures of ADR-002, decision 1.

Run:  python docs/developments_plans/ADR-002-software_stack/late.py        under half a minute

The arm is the simulator's, its joints the simulated EYOU ones on their CAN lines (sim/bus_arm.py). The tool face goes round a circle of 100 mm at 0.1 m/s,
pointing down, as in printing. Halfway, whoever sends the stream is held up for a while, or never comes back. Then it catches up with the path, or it goes on
where it was, as if nothing had been: the kinder way, but everything else that keeps time with the arm is late from then on.
"From the board": the computer sends its path 0.2 s ahead and the control board streams it. When only 0.1 s is left it slows down on that, within 0.2 s.
Printed: how far the tool face leaves the line of its path, and the hardest pull on a joint, as a share of its rated torque, beyond the undisturbed run's.

The joints' own loops are assumed (sim/bus_arm.py), so take the figures as sizes, not as measurements.
"""

from __future__ import annotations

import random
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "arm")]

import bus_check  # noqa: E402
import kinematics  # noqa: E402
from bus_arm import Arm, arm_model  # noqa: E402

MIDDLE, RADIUS, SPEED = np.array([380.0, 0.0, 250.0]), 50.0, 100.0        # mm, mm, mm/s
WHEN, AHEAD, KEEPS = 1.5, 0.2, 0.1                                        # s: when it happens; how far ahead the computer sends its path; how much of it the board keeps for slowing down


@lru_cache(1)
def circle(seconds=5.0):
    """The joints along the circle in degrees, one row for each millisecond, starting gently."""
    arm, t = kinematics.load(), np.arange(0, seconds, 0.001)
    turn = np.where(t < 0.5, SPEED * t * t, SPEED * (t - 0.25)) / RADIUS
    rows, near = [], np.radians([0.0, -120.0, -100.0, 0.0, 70.0, 0.0])
    for a in turn[::20]:
        face = kinematics.pose([1.0, 0.0, 0.0], [0.0, 0.0, -1.0], MIDDLE + RADIUS * np.array([np.cos(a), np.sin(a), 0.0]))
        near = min(arm.ik(face), key=lambda q: np.abs(np.asarray(q) - near).sum())
        rows.append(near)
    return np.degrees(np.column_stack([np.interp(t, t[::20], np.array(rows)[:, k]) for k in range(6)]))


class Stream(bus_check.Lead):
    """The lead of the checks, held up as asked. hold = s of silence, None = for good; jitter = s, every cycle that late at most, by chance."""

    def __init__(self, arm, hold, jitter, board):
        self.chance, self.jitter = random.Random(2), jitter
        super().__init__(arm)
        self.hold, self.board = hold, board

    def _cycle(self):
        if self.jitter and self.path:
            self.arm.clock.after(self.chance.uniform(0, self.jitter), super()._cycle)
        else:
            super()._cycle()


def run(case):
    name, hold, jitter, board, *kind = case
    path = circle()

    def on_path(t):                                     # from the board: after the computer went silent the path runs out ever more slowly
        if board and hold is not False and (hold is None or hold > AHEAD - KEEPS):
            begins = WHEN + AHEAD - KEEPS               # it cannot know before that the computer will stay away. What it keeps takes twice as long, down to a stand
            gone = min(max(0.0, t - begins), 2 * KEEPS)
            t = min(t, begins) + gone - gone * gone / (4 * KEEPS)
        elif kind and t > WHEN:
            t = max(WHEN, t - hold)
        return path[min(len(path) - 1, int(round(t * 1000)))]

    arm = Arm(start=path[0])
    lead = Stream(arm, hold, jitter, board)
    arm.power(48.0)
    arm.clock.run(2.2)
    lead.prepare()
    lead.start()
    lead.follow(on_path)
    if not board and hold is not False:
        def silent():
            lead.alive = False
        arm.clock.after(WHEN, silent)
        if hold is not None:
            def back():
                lead.alive = True
                lead.said = dict.fromkeys(lead.about, arm.clock.now)    # it has not looked meanwhile, so it cannot call a joint silent
            arm.clock.after(WHEN + hold, back)
    face, rows = arm.model.site("tool_face").id, []
    for _ in range(2600):
        arm.clock.run(0.001)
        rows.append([*arm.data.site_xpos[face] * 1000, *(m.torque / j["spec"]["rated_torque"] for m, j in zip(arm.motors, arm.about))])
    rows = np.array(rows)
    beside = np.hypot(np.hypot(rows[:, 0] - MIDDLE[0], rows[:, 1] - MIDDLE[1]) - RADIUS, rows[:, 2] - MIDDLE[2])
    after = slice(int(WHEN * 1000), None)
    return name, beside[after].max(), rows[:, 3:], [arm.joints[i].fault for i in range(6)], all(m.how == "driven" for m in arm.motors), lead.why


CASES = [("undisturbed", False, 0.0, False), ("from the computer: every cycle up to 1 ms late", False, 0.001, False)]
CASES += [(f"from the computer: held up once for {ms} ms", ms / 1000, 0.0, False) for ms in (5, 10, 20, 40)]
CASES += [(f"  the same, and it goes on where it was: {ms} ms", ms / 1000, 0.0, False, "kind") for ms in (10, 20, 40)]
CASES += [("from the computer: held up for 100 ms", 0.1, 0.0, False), ("from the computer: it stops for good", None, 0.0, False)]
CASES += [("from the board: the computer held up for 100 ms", 0.1, 0.0, True), ("from the board: the computer stops for good", None, 0.0, True)]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(run, CASES))
    calm = found[0][2]
    print(f"{'':<52}{'beside its path':<18}{'extra pull':<14}then")
    for name, beside, pull, faults, on, why in found:
        extra = np.abs(pull - calm)[int(WHEN * 1000):int(WHEN * 1000) + 150].max() if name != "undisturbed" else 0.0
        end = "goes on" if on and not name.endswith("for good") else "stands on the path, drives on" if on else f"all stand on their brakes{', faults to reset by hand' if any(faults) else ''}"
        print(f"{name:<52}{beside:6.2f} mm         {extra * 100:4.0f} %        {end}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
