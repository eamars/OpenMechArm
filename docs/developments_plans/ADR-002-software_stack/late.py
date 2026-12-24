"""What a late or a dead computer does to the moving arm, for both places the 2 ms stream to the joints can come from. The figures of ADR-002, decision 1.

Run:  python docs/developments_plans/ADR-002-software_stack/late.py        under half a minute

The arm is the simulator's, its joints the simulated EYOU ones on their CAN lines (sim/bus_arm.py). The tool face goes round a circle of 100 mm at 0.1 m/s,
pointing down, as in printing. Halfway, whoever sends the stream is held up for a while, or never comes back. Then it catches up with the path, or it goes on
where it was, as if nothing had been: the kinder way, but everything else that keeps time with the arm is late from then on.
"From the board": the computer sends its path 0.2 s ahead, and the control board's own firmware (Firmware/control) does the rest.
Printed: how far the tool face leaves the line of its path, and the hardest pull on a joint, as a share of its rated torque, beyond the undisturbed run's.

The joints' own loops are assumed (sim/bus_arm.py), so take the figures as sizes, not as measurements.
"""

from __future__ import annotations

import random
import struct
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "arm")]

import kinematics  # noqa: E402
from bus_arm import Arm, arm_model, buses  # noqa: E402
from can_bus import Frame  # noqa: E402
from control_board import Board, build  # noqa: E402
from eyou_joint import FORMAT, PULSES, objects  # noqa: E402

MIDDLE, RADIUS, SPEED = np.array([380.0, 0.0, 250.0]), 50.0, 100.0        # mm, mm, mm/s
WHEN = 1.5                                                                # s on the path until it happens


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


class Lead:
    """The computer speaking to the joints itself: no more of a controller than this needs. One port on each line, with room for four frames."""

    def __init__(self, arm, leave_out=()):
        self.arm, self.text, self.leave_out = arm, buses.load(), leave_out
        self.telegrams = {t["name"]: t for t in buses.telegrams(self.text)}
        self.period = self.text["cycle"]["period"] / 1000
        self.ports, self.out, self.line_of = {}, {}, {}
        for name, line in arm.lines.items():
            self.ports[name] = line.join("controller", lambda f, name=name: self._hear(name, f))
            self.out[name] = deque()
            self.ports[name].done = lambda name=name: self._pump(name)
        arm.fit_joints()
        self.about = {j["node"]: j for j in arm.about}
        self.answers, self.seen, self.said, self.word = {}, {}, {n: 0.0 for n in self.about}, dict.fromkeys(self.about, 0)
        self.target, self.path, self.began, self.stopped, self.why = {}, None, None, None, None
        self.alive, self.cycling, self.refuse, self.worst = True, False, [], np.zeros(len(self.about))
        self.warm, self.unasked = {}, set()
        node = self.text["controller"]["node"]
        arm.clock.every(self.text["controller"]["heartbeat"] / 1000, lambda: self.alive and [self.send(n, Frame(0x700 + node, b"\x05")) for n in self.ports])
        arm.clock.every(self.period, self._cycle)

    def send(self, line, frame):
        self.out[line].append(frame)
        self._pump(line)

    def _pump(self, line):
        while self.out[line] and len(self.ports[line].waiting) < 4:
            self.ports[line].send(self.out[line].popleft())

    def _hear(self, line, frame):
        node, kind = frame.id & 0x7F, frame.id & 0x780
        if kind == 0x580:
            self.answers[node] = frame.data
        elif kind == 0x080 and node and frame.data[:2] != b"\0\0":
            self.stop(f"{self.about[node]['name']} reports {struct.unpack('<H', frame.data[:2])[0]:04X}")
        elif kind == self.telegrams["answer"]["id"]:
            self.seen[node] = struct.unpack("<Hih", frame.data)
            self.said[node] = self.arm.clock.now
        elif kind == self.telegrams["warmth"]["id"]:
            self.warm[node] = struct.unpack("<ii", frame.data)
        elif kind == 0x480:
            self.unasked.add(node)

    # ---- settings
    def sdo(self, node, index, sub, value=None):
        """Reads an object, or writes it. The answer's number, or None when it was refused or never came."""
        form = "<" + FORMAT[objects()[index, sub]["kind"]]
        size = struct.calcsize(form)
        head = 0x40 if value is None else 0x23 | (4 - size) << 2
        self.answers.pop(node, None)
        self.send(self.about[node]["line"], Frame(0x600 + node, struct.pack("<BHB", head, index, sub) + (b"" if value is None else struct.pack(form, value)).ljust(4, b"\0")))
        for _ in range(20):
            self.arm.clock.run(0.001)
            if node in self.answers:
                data = self.answers[node]
                return None if data[0] == 0x80 else struct.unpack(form, data[4:4 + size])[0]
        return None

    def prepare(self):
        """Every joint's PDOs and settings, written and read back. Returns what is not as it should be."""
        wrong = []
        for node, j in self.about.items():
            used = {t["pdo"] for t in self.telegrams.values()}
            for way, base, objects_at in (("Rx", 0x1400, 0x1600), ("Tx", 0x1800, 0x1A00)):
                for n in range(4):
                    here = next((t for t in self.telegrams.values() if t["pdo"] == f"{way}{n + 1}"), None)
                    cob = (0x200 if way == "Rx" else 0x180) + 0x100 * n + node
                    self.sdo(node, base + n, 1, 1 << 31 | cob)              # off, the ones nobody uses too: as shipped they may all be on
                    if f"{way}{n + 1}" not in used:
                        continue
                    self.sdo(node, base + n, 2, here["every"])
                    self.sdo(node, objects_at + n, 0, 0)
                    for k, (index, width) in enumerate(here["objects"], 1):
                        self.sdo(node, objects_at + n, k, index << 16 | width)
                    self.sdo(node, objects_at + n, 0, len(here["objects"]))
                    self.sdo(node, base + n, 1, cob)
                    if self.sdo(node, base + n, 1) != cob or self.sdo(node, objects_at + n, 0) != len(here["objects"]):
                        wrong.append(f"{j['name']}: {here['name']}")
            rated = self.sdo(node, 0x2008, 0)
            for s in j["settings"]:
                value = round(j["of_rated"] * rated) if s["value"] is None else s["value"]
                if s["name"] not in self.leave_out:
                    self.sdo(node, *s["at"], value)
                if self.sdo(node, *s["at"]) != value:
                    wrong.append(f"{j['name']}: {s['name']}")
        return wrong

    # ---- going round
    def start(self):
        for node in self.about:
            self.target[node] = self.sdo(node, 0x6064, 0)                   # a joint is told to stand where it stands, never 0
        for line in self.ports:
            self.send(line, Frame(0x000, b"\x01\x00"))
        self.cycling, began = True, self.arm.clock.now
        self.said = dict.fromkeys(self.about, began)
        for word in (0x80, 0x06, 0x07, 0x0F):
            self.word = dict.fromkeys(self.about, word)
            self.arm.clock.run(0.02)
        self.arm.clock.run(1.0)                                             # the brakes open half a second after the drives are on (C, figure 4-1)
        return all(self.seen.get(n, (0,))[0] & 0x6F == 0x27 for n in self.about)

    def follow(self, path):
        """path(seconds) gives six angles in degrees."""
        self.path, self.began = path, self.arm.clock.now

    def stop(self, why):
        """Every joint slows down and shuts its brake. It stays so until someone starts again on purpose."""
        if self.stopped is None and self.cycling:
            self.stopped, self.why = self.arm.clock.now, why
            self.word = dict.fromkeys(self.about, 0x07)

    def _cycle(self):
        if not self.alive or not self.cycling:
            return
        now = self.arm.clock.now
        for node, j in self.about.items():
            if now - self.said[node] > 3 * self.period and node in self.seen and self.stopped is None:
                self.stop(f"{j['name']} is silent")
        if self.path and self.stopped is None:
            for (node, j), angle in zip(self.about.items(), self.path(now - self.began)):
                self.target[node] = round(angle / 360 * PULSES)
        for line in self.ports:
            self.send(line, Frame(0x080))
            for node, j in self.about.items():
                if j["line"] == line:
                    self.send(line, Frame(0x200 + node, struct.pack("<Hi", self.word[node], self.target[node])))
        if self.stopped is None:
            self.worst = np.maximum(self.worst, [abs(self.target[n] - self.seen[n][1]) / PULSES * 360 if n in self.seen else 0 for n in self.about])


class Stream(Lead):
    """The same, every cycle late by chance, by `jitter` seconds at most."""

    def __init__(self, arm, jitter):
        self.chance, self.jitter = random.Random(2), jitter
        super().__init__(arm)

    def _cycle(self):
        if self.jitter and self.path:
            self.arm.clock.after(self.chance.uniform(0, self.jitter), super()._cycle)
        else:
            super()._cycle()


def from_the_computer(arm, on_path, hold, jitter):
    lead = Stream(arm, jitter)
    arm.power(48.0)
    arm.clock.run(2.2)
    lead.prepare()
    lead.start()
    lead.follow(on_path)
    if hold is not False:
        def silent():
            lead.alive = False
        arm.clock.after(WHEN, silent)
        if hold is not None:
            def back():
                lead.alive = True
                lead.said = dict.fromkeys(lead.about, arm.clock.now)        # it has not looked meanwhile, so it cannot call a joint silent
            arm.clock.after(WHEN + hold, back)


def from_the_board(arm, on_path, hold, _):
    board = Board(arm)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    board.follow(on_path)

    def silent():
        rest, board.path = board.path, None
        if hold is not None:
            def back():
                board.path = rest
            arm.clock.after(hold, back)
    arm.clock.after(WHEN, silent)


def run(case):
    name, hold, jitter, board, *kind = case
    path = circle()

    def on_path(t):
        if kind and t > WHEN:
            t = max(WHEN, t - hold)
        return path[min(len(path) - 1, int(round(t * 1000)))]

    arm = Arm(start=path[0])
    (from_the_board if board else from_the_computer)(arm, on_path, hold, jitter)
    face, rows = arm.model.site("tool_face").id, []
    for _ in range(2600):
        arm.clock.run(0.001)
        rows.append([*arm.data.site_xpos[face] * 1000, *(m.torque / j["spec"]["rated_torque"] for m, j in zip(arm.motors, arm.about))])
    rows = np.array(rows)
    beside = np.hypot(np.hypot(rows[:, 0] - MIDDLE[0], rows[:, 1] - MIDDLE[1]) - RADIUS, rows[:, 2] - MIDDLE[2])
    return name, beside[int(WHEN * 1000):].max(), rows[:, 3:], [j.fault for j in arm.joints], all(m.how == "driven" for m in arm.motors)


CASES = [("undisturbed", False, 0.0, False), ("from the computer: every cycle up to 1 ms late", False, 0.001, False)]
CASES += [(f"from the computer: held up once for {ms} ms", ms / 1000, 0.0, False) for ms in (5, 10, 20, 40)]
CASES += [(f"  the same, and it goes on where it was: {ms} ms", ms / 1000, 0.0, False, "kind") for ms in (10, 20, 40)]
CASES += [("from the computer: held up for 100 ms", 0.1, 0.0, False), ("from the computer: it stops for good", None, 0.0, False)]
CASES += [("from the board: the computer held up for 100 ms", 0.1, 0.0, True), ("from the board: the computer stops for good", None, 0.0, True)]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    build.pc()
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(run, CASES))
    calm = found[0][2]
    print(f"{'':<52}{'beside its path':<18}{'extra pull':<14}then")
    for name, beside, pull, faults, on in found:
        extra = np.abs(pull - calm)[int(WHEN * 1000):int(WHEN * 1000) + 400].max() if name != "undisturbed" else 0.0
        end = "goes on" if on and not name.endswith("for good") else "stands on the path, drives on" if on else f"all stand on their brakes{', faults to reset by hand' if any(faults) else ''}"
        print(f"{name:<52}{beside:6.2f} mm         {extra * 100:4.0f} %        {end}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
