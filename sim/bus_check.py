"""Do the simulated joints do what EYOU's papers say, and does the arm keep its rules through them?

Run:  python sim/bus_check.py        one line for each check; under ten seconds

First one joint alone: the worked example of EYOU's communication manual (table 7-5), frame by frame, and what a joint refuses. Then the whole arm on its
two lines, led by a small stand-in for the controller (Lead, below) that keeps the rules of docs/todo.md, section 5. The firmware will take its place
here and has to pass the same checks.
"""

from __future__ import annotations

import struct
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from bus_arm import Arm, arm_model, buses
from can_bus import Clock, Frame, Line
from eyou_joint import FORMAT, PULSES, Bench, Joint, objects

# C, table 7-5, as printed: what is sent, what comes back. ".." = a figure that hangs on where the joint stands. Two of its answers are printed with a
# slip (0x6061 read back as 60 60, an enabled PDO confirmed with a 01 too many); they stand here as the rest of the manual has them
EXAMPLE = """000 82 01 > 701 00
601 2F 60 60 00 08 00 00 00 > 581 60 60 60 00 00 00 00 00
601 40 61 60 00 00 00 00 00 > 581 4F 61 60 00 08 00 00 00
601 23 05 10 00 80 00 00 00 > 581 60 05 10 00 00 00 00 00
601 23 06 10 00 E8 03 00 00 > 581 60 06 10 00 00 00 00 00
601 23 00 18 01 81 01 00 80 > 581 60 00 18 01 00 00 00 00
601 2F 00 18 02 01 00 00 00 > 581 60 00 18 02 00 00 00 00
601 2F 00 1A 00 00 00 00 00 > 581 60 00 1A 00 00 00 00 00
601 23 00 1A 01 10 00 41 60 > 581 60 00 1A 01 00 00 00 00
601 23 00 1A 02 20 00 64 60 > 581 60 00 1A 02 00 00 00 00
601 2F 00 1A 00 02 00 00 00 > 581 60 00 1A 00 00 00 00 00
601 23 00 18 01 81 01 00 00 > 581 60 00 18 01 00 00 00 00
601 23 00 14 01 01 02 00 80 > 581 60 00 14 01 00 00 00 00
601 2F 00 14 02 01 00 00 00 > 581 60 00 14 02 00 00 00 00
601 2F 00 16 00 00 00 00 00 > 581 60 00 16 00 00 00 00 00
601 23 00 16 01 10 00 40 60 > 581 60 00 16 01 00 00 00 00
601 23 00 16 02 20 00 7A 60 > 581 60 00 16 02 00 00 00 00
601 2F 00 16 00 02 00 00 00 > 581 60 00 16 00 00 00 00 00
601 23 00 14 01 01 02 00 00 > 581 60 00 14 01 00 00 00 00
601 40 64 60 00 00 00 00 00 > 581 43 64 60 00 .. .. .. ..
601 23 7A 60 00 00 00 00 00 > 581 60 7A 60 00 00 00 00 00
000 01 01 >
201 80 00 00 00 00 00 >
080 > 181 40 12 .. .. .. ..
201 06 00 00 00 00 00 >
080 > 181 21 12 .. .. .. ..
201 07 00 00 00 00 00 >
080 > 181 33 12 .. .. .. ..
201 0F 00 00 00 00 00 >
080 > 181 37 16 .. .. .. .."""

said = []                       # what this process has found: (good, line)


def say(good, line):
    said.append((bool(good), line))


# ---- one joint alone
def alone(angle=0.0):
    clock, heard = Clock(), []
    line = Line(clock)
    port = line.join("the test", lambda f: heard.append(f), room=16)
    joint = Joint(clock, line, 1, Bench(angle))
    joint.power(48.0)
    clock.run(2.1)

    def ask(text, wait=0.003):
        heard.clear()
        cob, *data = text.split()
        port.send(Frame(int(cob, 16), bytes.fromhex("".join(data))))
        clock.run(wait)
        return [str(f) for f in heard if f.id != 0x281 and f.id != 0x381 and f.id != 0x481]
    return clock, joint, ask


def the_example():
    _, _, ask = alone()
    wrong = []
    for row in EXAMPLE.splitlines():
        sent, _, back = (part.strip() for part in row.partition(">"))
        got = ask(sent)
        fits = len(got) == bool(back) and all(b in ("..", g) for g, b in zip(got[0].split() if got else [], back.split()))
        if not fits:
            wrong.append(f"{sent}: {got} instead of {back}")
    say(not wrong, f"EYOU's worked example, {len(EXAMPLE.splitlines())} steps, answered as printed" + "".join("\n        " + w for w in wrong))


def refusals():
    _, joint, ask = alone()
    for text, code, why in (("601 40 23 21 00 00 00 00 00", "00 00 02 06", "an object it does not have"),
                            ("601 23 60 60 00 08 00 00 00", "10 00 07 06", "a value of the wrong size"),
                            ("601 2B 41 60 00 00 00 00 00", "02 00 01 06", "writing what can only be read"),
                            ("601 2B 72 60 00 E9 03 00 00", "30 00 09 06", "a value past its range"),
                            ("601 23 00 16 01 10 00 40 60", "22 00 00 08", "changing a PDO that is in use")):
        got = ask(text)
        say(len(got) == 1 and got[0].startswith("581 80") and got[0].endswith(code), f"refuses {why}")


# ---- the whole arm
class Lead:
    """A stand-in for the controller: no more than the checks need. One port on each line, with room for four frames as can2040 has."""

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


HOME = np.array([0.0, -120.0, -100.0, 0.0, 70.0, 0.0])
SWING = np.array([26.0, 12.0, 14.0, 40.0, 18.0, 44.0])


def swing(t):
    """Every joint at once, there and back in three seconds, starting gently."""
    return HOME + SWING * np.sin(2 * np.pi * t / 3.0) * min(1.0, t / 1.0) ** 2 * (3 - 2 * min(1.0, t / 1.0))


def ready(leave_out=()):
    arm = Arm(start=HOME)
    lead = Lead(arm, leave_out)
    arm.power(48.0)
    arm.clock.run(2.2)
    wrong = lead.prepare()
    return arm, lead, wrong


def standing(arm):
    return all(m.how == "held" for m in arm.motors)


def until(arm, what, most=2.0):
    """Seconds until it is so."""
    began = arm.clock.now
    while not what() and arm.clock.now - began < most:
        arm.clock.run(0.001)
    return arm.clock.now - began


def running(leave_out=()):
    arm, lead, wrong = ready(leave_out)
    lead.start()
    lead.follow(swing)
    arm.clock.run(1.7)
    return arm, lead


def it_moves():
    arm, lead, wrong = ready()
    say(not wrong, "six joints set up and read back" + (f": wrong {wrong}" if wrong else f", {len(lead.about[1]['settings'])} settings each"))
    say(lead.start(), "all six are on, and stand where they stood")
    before = np.abs(arm.angles() - HOME).max()
    say(before < 0.05, f"no joint moved while it was switched on ({before:.3f}°)")
    used = {n: line.used for n, line in arm.lines.items()}
    lead.follow(swing)
    arm.clock.run(6.0)
    say(lead.stopped is None and not arm.hit, f"the arm swings for 6 s, a target every {lead.period * 1000:.0f} ms{'; ' + str(lead.why) if lead.why else ''}{'; touches ' + str(arm.hit) if arm.hit else ''}")
    lag = [round(float(x), 2) for x in lead.worst]
    say(all(worst < j["speed_limit"] * lead.text["joint"]["behind"] for worst, j in zip(lead.worst, lead.about.values())), f"furthest behind the target, degrees: {lag}")
    for n, line in arm.lines.items():
        share, worst = (line.used - used[n]) / 6.0, buses.busy(lead.text, 3)
        say(share <= worst, f"{n} was busy {share * 100:.0f} % of the time; arm/buses.py says at most {worst * 100:.0f}")
    say(len(lead.warm) == 6 and not lead.unasked, "every joint tells how warm it is, and none says what nobody asked for")


def as_shipped():
    _, lead, wrong = ready(leave_out=[s["name"] for s in buses.load()["setting"]])
    found = {w.split(": ", 1)[1] for w in wrong}
    alike = [s["name"] for s in lead.about[1]["settings"] if s["name"] not in found]
    say({"position loop on the output encoder", "safe stop on: fault, and stop", "stops when the controller goes silent"} <= found,
        f"a joint as shipped is found out by {len(found)} settings; right as shipped: {', '.join(alike)}")


def controller_hangs():
    arm, lead = running()
    lead.alive = False
    took = until(arm, lambda: standing(arm))
    say(took < 0.65, f"the controller hangs: all six stand on their brakes after {took:.2f} s, by themselves")
    arm, lead = running(leave_out=["stops when the controller goes silent"])
    lead.alive = False
    say(until(arm, lambda: standing(arm)) >= 2.0, "without the watch on the heartbeat they stay on for good: the setting is needed")


def wire_breaks():
    for line, behind in (("CAN A", "J1"), ("CAN B", "controller")):
        arm, lead = running()
        arm.lines[line].cut(behind)
        took = until(arm, lambda: standing(arm))
        say(took < 0.65 and lead.stopped is not None, f"{line} breaks behind {behind}: all six stand after {took:.2f} s; the controller: {lead.why}")


def joint_fails():
    arm, lead = running()
    arm.joints[3].fail("E123")
    took = until(arm, lambda: standing(arm))
    say(took < 0.65 and "4210" in (lead.why or "") and not any(m.fell for m in arm.motors), f"J4 gets too hot: all six slow down under power and stand after {took:.2f} s; the controller: {lead.why}")
    arm, lead = running(leave_out=["slows down on a fault", "slows down when switched off"])
    arm.joints[3].fail("E123")
    until(arm, lambda: standing(arm))
    say(all(m.fell for m in arm.motors), "as shipped they would let go instead and fall until their brakes bite: the settings are needed")
    arm, lead = running()
    arm.joints[1].freeze()
    took = until(arm, lambda: all(m.how == "held" for i, m in enumerate(arm.motors) if i != 1))
    say(took < 0.65 and lead.why == "J2 is silent", f"J2's processor hangs: the other five stand after {took:.2f} s; the controller: {lead.why}")


def safety_line():
    arm, lead = running()
    arm.safe(False)
    took = until(arm, lambda: standing(arm))
    arm.safe(True)
    arm.clock.run(1.0)
    say(took < 0.2 and standing(arm), f"the safety line opens: every brake holds after {took:.2f} s, and nothing moves when it closes again")
    lead.word = dict.fromkeys(lead.about, 0x0F)
    arm.clock.run(1.0)
    say(standing(arm) and all(j.state == "fault" for j in arm.joints), "nor when the controller goes on asking for it: the fault has to be reset first")
    arm, lead = running()
    for j in arm.joints:
        j.od[0x253C, 0] = 1
    lead.stop = lambda why: None
    arm.safe(False)
    arm.clock.run(0.5)
    arm.safe(True)
    arm.clock.run(0.5)
    say(any(j.state == "enabled" for j in arm.joints), "set the other way (0x253C = 1) the arm starts by itself: the setting is needed")


def power_off_and_on():
    arm, lead, _ = ready()
    for n in lead.about:
        lead.sdo(n, 0x2130, 0, 1)
    before = [lead.sdo(1, *s["at"]) for s in lead.about[1]["settings"]]
    arm.power(0.0)
    arm.clock.run(0.5)
    arm.power(48.0)
    arm.clock.run(2.2)
    lost = [s for s, was in zip(lead.about[1]["settings"], before) if lead.sdo(1, *s["at"]) != was]
    say(lost and not any(s["kept"] for s in lost), f"saved, then the power off and on: {len(lost)} settings are gone, the turning limits among them. So they are written at each start")


def noise():
    arm, lead, _ = ready()
    lead.start()
    before = sum(p.unheard for line in arm.lines.values() for p in line.ports)
    for line in arm.lines.values():
        line.noise(0.01)
    lead.follow(swing)
    arm.clock.run(4.0)
    broken = sum(p.unheard for line in arm.lines.values() for p in line.ports) - before
    say(lead.stopped is None and broken > 100, f"one frame in a hundred disturbed, {broken} in 4 s: the arm carries on{'; ' + str(lead.why) if lead.why else ''}")


CHECKS = (the_example, refusals, it_moves, as_shipped, controller_hangs, wire_breaks, joint_fails, safety_line, power_off_and_on, noise)


def found(k):
    said.clear()
    CHECKS[k]()
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    arm_model.meshes.parts()                            # takes the drawn parts in once, or each of the four below would do it
    with ProcessPoolExecutor(4) as pool:                # they have nothing to do with each other
        for lines in pool.map(found, range(len(CHECKS))):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
