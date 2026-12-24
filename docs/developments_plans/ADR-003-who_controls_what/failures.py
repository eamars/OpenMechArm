"""One thing fails while the arm moves: what does the arm do, with and without a board that watches? The figures of ADR-003.

Run:  python docs/developments_plans/ADR-003-who_controls_what/failures.py        about two minutes

The arm is the simulator's, its joints the simulated EYOU ones on their CAN lines, led by the control board's own firmware (Firmware/control). It swings
all six joints when something goes wrong, at eight moments of the swing. A control board that is alive but wrong is made by changing its frames on their way to the line.

The watch is a stand-in for firmware that is not written: a board at the arm's base that hears both joint lines. It stops the arm in one of two ways:
"silent"   the joints listen for its heartbeat as well as the control board's (0x1016 has room for five). It falls silent, and each joint slows down and brakes
"relay"    it opens the emergency stop's loop: half a second later 48 V and safety line are cut, as docs/safety.md has it. A control board that is wrong
           is not counted on to brake before that
What it goes by: "rules" = a target that jumps, a joint past its limits or too fast, a joint that failed while others go on, no beat, and the hand coming down
to the bench faster than it could stop. "path" = the same, and the path itself, which the control board passes on the moment it gets it, before it can spoil it.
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
from bus_arm import Arm, arm_model, buses  # noqa: E402
from bus_check import HOME, swing  # noqa: E402
from can_bus import Frame  # noqa: E402
from control_board import Board, build  # noqa: E402
from eyou_joint import PULSES  # noqa: E402

WATCH = 126                 # its number on the lines
WAIT = 50                   # ms a joint waits for its heartbeat
STOPS_IN = 0.05 + 0.1       # s: that wait, and half of the 0.2 s in which a joint slows down: how far ahead it has to look
LOW = 60.0                  # mm above the bench that the middle of the tool face and the wrist keep to
BESIDE = 2.0                # degrees a joint may be from every point of the path
WHEN = (0.9, 1.3, 1.7, 2.2, 2.6, 3.1, 3.7, 4.4)      # s into the swing


class Watch:
    def __init__(self, arm, knows_path, by):
        self.arm, self.by, self.knows_path = arm, by, knows_path
        self.about, self.path, self.found, self.at = {j["node"]: j for j in arm.about}, [], None, None
        self.angle, self.before, self.target, self.failed, self.beat, self.on = {}, {}, {}, None, None, False
        self.geometry = kinematics.load()
        fit = arm.fit_joints

        def first():                                            # it sits at the base, between the control board and J1
            self.ports = [line.join("watch", self._hear, room=16) for line in arm.lines.values()]
            fit()
        arm.fit_joints = first
        arm.clock.every(0.01, self._say)
        arm.clock.every(0.01, self._look)

    def _say(self):
        if self.found is None or self.by != "silent":
            for port in self.ports:
                port.send(Frame(0x700 + WATCH, b"\x05"))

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

    def fails(self, how):
        """The board that watches fails itself: 0 = it hangs, 1 = it fills both lines, 2 = it sends a joint a target of its own."""
        self.found, self.by, self.at = "fails itself", "silent", self.arm.clock.now

        def more():
            for port in self.ports:
                while how == 1 and len(port.waiting) < port.room:
                    port.send(Frame(0x001, bytes(8)))
                if how == 2 and port.line.name == "CAN A":
                    port.send(Frame(0x202, struct.pack("<Hi", 0x0F, 0)))
        self.arm.clock.every(0.001, more)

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
            if self.by == "relay":
                def cut():
                    self.arm.safe(False)
                    self.arm.power(0.0)
                self.arm.clock.after(0.5, cut)


def run(case):
    what, joint, way, knows, by, when = case
    arm = Arm(start=HOME)
    watch = Watch(arm, knows == "path", by) if by else None
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up()
    if by == "silent":
        for j in arm.joints:
            j.od[0x1016, 2] = WATCH << 16 | WAIT
    assert board.switch_on(), board.why
    if watch:
        watch.on, add = True, board.add

        def passed_on(degrees, last=False):
            watch.path.append(np.array(degrees))
            return add(degrees, last)
        board.add = passed_on
    board.follow(swing)
    arm.clock.run(when)
    began, node = arm.clock.now, joint + 1 if joint is not None else None
    send, limits = board._send, {j["node"]: j for j in arm.about}
    wrong = {n: board.tell().joint_is[n - 1].target for n in limits}

    def spoilt(line, cob, size, data):
        if len(board.ports[line].waiting) >= board.ports[line].room:
            return False                                        # no room: the firmware comes again with the same frame
        n = cob & 0x7F
        if cob & 0x780 == 0x200 and n in limits:
            word, target = struct.unpack("<Hi", bytes(data[:6]))
            if what == "runs away" and n == node:
                wrong[n] += way * int(limits[n]["speed_limit"] / 360 * PULSES * 0.002)
                word, target = 0x0F, wrong[n]
            elif what == "jumps" and n == node:
                word, target = 0x0F, wrong[n] + way * int(40 / 360 * PULSES)
            elif what == "goes on" and n != node:
                word, target = 0x0F, round(swing(arm.clock.now - began + when)[n - 1] / 360 * PULSES)
            data = struct.pack("<Hi", word, target)
        return send(line, cob, size, data)
    board._send = spoilt
    board._keep = (type(board._keep[0])(spoilt), board._keep[1])
    board.firmware.pc_lines(*board._keep)
    if what == "goes on":
        arm.joints[joint].fail("E123")
    if what == "watch":
        watch.fails(way)
    face, was, touched, stood = arm.model.site("tool_face").id, None, None, None
    arm.hit.clear()
    for _ in range(4000):
        arm.clock.run(0.001)
        place = arm.data.site_xpos[face].copy()
        if arm.hit and touched is None:
            touched = (arm.clock.now - began, np.linalg.norm(place - was) * 1000 if was is not None else 0.0, " / ".join(sorted(arm.hit)[0]))
        if stood is None and all(m.how == "held" for m in arm.motors):
            stood = arm.clock.now - began
            break
        if touched and watch is None:
            break
        was = place
    run_out = any(not j["limit"][0] + 1 < q < j["limit"][1] - 1 for j, q in zip(arm.about, arm.angles()))
    return {"case": case, "run_out": run_out, "touched": touched, "stood": stood, "found": watch.found if watch else None, "after": watch.at - began if watch and watch.found else None, "fell": any(m.fell for m in arm.motors)}


WAYS = [(None, None), ("rules", "relay"), ("path", "relay"), ("rules", "silent"), ("path", "silent")]
FAULTS = [("runs away", j, way) for j in range(6) for way in (-1, 1)] + [("jumps", j, 1) for j in (0, 1, 3)] + [("goes on", 3, 0)]
ITSELF = [("watch", 0, how, "path", "silent", 1.7) for how in (0, 1, 2)]


def calm():
    """The watch must not stop an arm that does nothing wrong: six seconds of swinging, one frame in a hundred disturbed."""
    arm = Arm(start=HOME)
    watch = Watch(arm, True, "silent")
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    board.set_up()
    for j in arm.joints:
        j.od[0x1016, 2] = WATCH << 16 | WAIT
    board.switch_on()
    watch.on, add = True, board.add
    board.add = lambda degrees, last=False: (watch.path.append(np.array(degrees)), add(degrees, last))[1]
    for line in arm.lines.values():
        line.noise(0.01)
    used = {n: line.used for n, line in arm.lines.items()}
    board.follow(swing)
    arm.clock.run(6.0)
    return watch.found, board.state, max((line.used - used[n]) / 6.0 for n, line in arm.lines.items())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    build.pc()
    with ProcessPoolExecutor(6) as pool:
        quiet = pool.submit(calm)
        cases = [(*f, *w, when) for w in WAYS for f in FAULTS for when in WHEN]
        found = {r["case"]: r for r in pool.map(run, cases, chunksize=4)}
        itself = list(pool.map(run, ITSELF))
        said, state, share = quiet.result()
    print(f"Nothing wrong, a disturbed line: the watch says {said or 'nothing'}, the arm is {state}; a joint line is busy {share * 100:.0f} %\n")
    for name, w in zip(("no watch", "rules, relay", "path, relay", "rules, silent", "path, silent"), WAYS):
        for kind in ("runs away", "jumps", "goes on"):
            rows = [r for c, r in found.items() if c[3:5] == w and c[0] == kind]
            hits, stood = [r["touched"] for r in rows if r["touched"]], [r["stood"] for r in rows if r["stood"]]
            seen = [r["after"] for r in rows if r["after"] is not None]
            print(f"{name:<15}{kind:<11}{len(rows):>3} cases: touches something in {len(hits)}" + (f", at up to {max(h[1] for h in hits):.2f} m/s" if hits else "")
                  + f"; stands within 4 s in {len(stood)}" + (f", after {min(stood):.2f} to {max(stood):.2f} s" if stood else "") + (f"; noticed after {min(seen):.2f} to {max(seen):.2f} s in {len(seen)}" if seen else "")
                  + (f"; falls in {sum(r['fell'] for r in rows)}" if any(r["fell"] for r in rows) else "")
                  + f"; a joint at the end of its travel, nothing else touched, in {sum(r['run_out'] and not r['touched'] for r in rows)}; good in {sum(bool(r['stood']) and not (r['touched'] or r['fell'] or r['run_out']) for r in rows)}")
    for name, r in zip(("hangs", "fills both lines with nonsense", "sends J2 a target of its own"), itself):
        print(f"the watch itself {name}: " + (f"all stand after {r['stood']:.2f} s" if r["stood"] else "the arm does not stand within 4 s") + (f", touches something after {r['touched'][0]:.2f} s" if r["touched"] else ""))
    if "-v" in sys.argv:
        for c, r in found.items():
            print(c, {k: v for k, v in r.items() if k != "case"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
