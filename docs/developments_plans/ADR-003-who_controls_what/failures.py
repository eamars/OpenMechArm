"""The leader is alive but wrong while the arm moves: what does the arm do, without a watch, and with each kind of watch that was thought of? The figures of ADR-003.

Run:  python docs/developments_plans/ADR-003-who_controls_what/failures.py        about two minutes

The arm is the simulator's, its joints the simulated EYOU ones on their CAN lines, led by the control board's own firmware (Firmware/control). It swings
all six joints when something goes wrong, at eight moments of the swing. How the leader is made wrong: sim/watch_check.py.

The last row of each kind is the watch that was built, with its own firmware. The others are stand-ins that hear both joint lines and stop the arm in one of two ways:
"gates"    the leader's gates are shut: nothing of the leader reaches the lines any more, and each joint slows down and brakes by itself
"relay"    the emergency stop's loop is opened: half a second later 48 V and safety line are cut, as docs/safety.md has it. A control board that is wrong
           is not counted on to brake before that
What they go by: "rules" = a target that jumps, a joint past its limits or too fast, a joint that failed while others go on, no beat, and the hand coming down
to the bench faster than it could stop. "path" = the same, and the path itself, which the computer gives them.
"""

from __future__ import annotations

import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "arm")]

import kinematics  # noqa: E402
from bus_arm import Arm, arm_model  # noqa: E402
import watch_check  # noqa: E402
from bus_check import HOME, swing  # noqa: E402
from control_board import SHUTS, Board, build  # noqa: E402
from eyou_joint import PULSES  # noqa: E402

STOPS_IN = 0.05 + 0.1       # s: the time a joint waits for a heartbeat, and half of the 0.2 s in which a joint slows down: how far ahead it has to look
LOW = 60.0                  # mm above the bench that the middle of the tool face and the wrist keep to
BESIDE = 2.0                # degrees a joint may be from every point of the path


class Watch:
    def __init__(self, arm, knows_path, by):
        self.arm, self.by, self.knows_path = arm, by, knows_path
        self.about, self.path, self.found, self.at = {j["node"]: j for j in arm.about}, [], None, None
        self.angle, self.before, self.target, self.failed, self.beat, self.on = {}, {}, {}, None, None, False
        self.geometry = kinematics.load()
        fit = arm.fit_joints

        def first():                                            # it sits beside the leader, and only listens
            for line in arm.lines.values():
                line.join("watch", self._hear, listens=True)
            fit()
        arm.fit_joints = first
        arm.clock.every(0.01, self._look)

    def _hear(self, frame):
        node, kind = frame.id & 0x7F, frame.id & 0x780
        if frame.id == 0x080:
            self.beat = self.arm.clock.now
        elif kind == 0x080 and frame.data[:2] != b"\0\0":
            self.failed = self.failed or self.arm.clock.now
        elif kind == 0x180:
            self.angle[node] = struct.unpack("<Hih", frame.data)[1] / PULSES * 360
        elif kind == 0x200 and self.on:
            target, j = struct.unpack("<Hi", frame.data)[1] / PULSES * 360, self.about[node]
            if abs(target - self.target.get(node, target)) > j["speed_limit"] * 0.002 * 1.5:
                self._bad(f"{j['name']}'s target jumps")
            if not j["limit"][0] - 0.5 <= target <= j["limit"][1] + 0.5:
                self._bad(f"{j['name']}'s target is past its limit")
            if self.failed and self.arm.clock.now - self.failed > 0.05 and abs(target - self.target.get(node, target)) > 0.001:
                self._bad("a joint has failed and the others go on")
            self.target[node] = target

    def told(self, path):
        """The path, which it gets from the computer as well, on a wire of its own."""
        def both(t):
            self.path.append(np.array(path(t)))
            return path(t)
        return both

    def _look(self):
        if not self.on or len(self.angle) < 6:
            return
        now = np.array([self.angle[n] for n in sorted(self.about)])
        if self.beat is not None and self.arm.clock.now - self.beat > 0.01:
            self._bad("no beat")
        if len(self.before):
            speed = (now - self.before) / 0.01
            for j, v in zip(self.about.values(), speed):
                if abs(v) > j["speed_limit"] * 1.15:
                    self._bad(f"{j['name']} is too fast")
            face, then = (self.geometry.fk(np.radians(q)) for q in (now, now + speed * STOPS_IN))
            for reach in (0.0, -100.0):                         # the tool face, and the wrist behind it
                here, there = (f[2, 3] + f[2, 2] * reach for f in (face, then))
                if there < LOW and there < here - 1.0:
                    self._bad("comes down on the bench")
        if self.knows_path and self.path and np.abs(np.array(self.path[-350:]) - now).max(axis=1).min() > BESIDE:
            self._bad("is off its path")
        self.before = now

    def _bad(self, why):
        if self.found is None:
            self.found, self.at = why, self.arm.clock.now
            def cut():
                self.arm.safe(False)
                self.arm.power(0.0)

            def shut():
                for port in self.board.ports:
                    port.shut = True
            self.arm.clock.after(*((0.5, cut) if self.by == "relay" else (SHUTS, shut)))


def run(case):
    what, joint, way, knows, by, when = case
    if by == "firmware":
        return {**watch_check.run((what, joint, way, when)), "case": case, "found": None, "after": None}
    arm = Arm(start=HOME)
    watch = Watch(arm, knows == "path", by) if by else None
    board = Board(arm, watched=False)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    if watch:
        watch.on, watch.board = True, board
    board.follow(watch.told(swing) if watch else swing)
    arm.clock.run(when)
    began = arm.clock.now
    watch_check.goes_wrong(board, what, joint, way)
    return {**watch_check.watched(board, stops=watch is None), "case": case, "found": watch.found if watch else None, "after": watch.at - began if watch and watch.found else None}


WAYS = {"no watch": (None, None), "rules, relay": ("rules", "relay"), "path, relay": ("path", "relay"), "rules, gates": ("rules", "gates"), "as built": ("path", "firmware")}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    with ProcessPoolExecutor(6) as pool:
        cases = [(*f, *w, when) for w in WAYS.values() for f in watch_check.FAULTS for when in watch_check.WHEN]
        found = {r["case"]: r for r in pool.map(run, cases, chunksize=4)}
    for name, w in WAYS.items():
        for kind in ("runs away", "jumps", "goes on"):
            rows = [r for c, r in found.items() if c[3:5] == w and c[0] == kind]
            hits, stood = [r["touched"] for r in rows if r["touched"]], [r["stood"] for r in rows if r["stood"]]
            seen = [r["after"] for r in rows if r["after"] is not None]
            print(f"{name:<15}{kind:<11}{len(rows):>3} cases: touches something in {len(hits)}" + (f", at up to {max(h[1] for h in hits):.2f} m/s" if hits else "")
                  + f"; stands within 4 s in {len(stood)}" + (f", after {min(stood):.2f} to {max(stood):.2f} s" if stood else "") + (f"; noticed after {min(seen):.2f} to {max(seen):.2f} s in {len(seen)}" if seen else "")
                  + (f"; falls in {sum(r['fell'] for r in rows)}" if any(r["fell"] for r in rows) else "")
                  + f"; a joint at the end of its travel, nothing else touched, in {sum(r['run_out'] and not r['touched'] for r in rows)}; good in {sum(watch_check.good(r, 4.0) for r in rows)}")
    if "-v" in sys.argv:
        for c, r in found.items():
            print(c, {k: v for k, v in r.items() if k != "case"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
