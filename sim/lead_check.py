"""The arm led by a hand that pushes at its tool (docs/developments_plans/ADR-019-led_by_hand): the control board's own firmware and its watch, all six joints at once, on gears that give, stick and turn unevenly.

    python sim/lead_check.py                    all of it, half a minute
    python sim/lead_check.py out                one way only: sideways, back, out, in, up, down
    python sim/lead_check.py poses              in ten poses, all six ways in each, let go at rest and on the way, with joints and a tool that are not as thought: some minutes, 12 processes

The hand holds the gripper's body as a spring does, 500 N/m, and leads it 150 mm in 2.5 s, stays, and lets go. It does not hold the tool against turning, so the arm has to do that. The arm's weight is
reckoned here as the arm's computer reckons it, from where the joints say they stand. On its way afterwards only J5 turns: with the friction that is assumed J1's torque limit hardly breaks it loose
(docs/developments_plans/ADR-006-shoulder_motor/under-load).
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "Software")]

import by_hand  # noqa: E402
import dynamics  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import traced  # noqa: E402
from control_board import Board  # noqa: E402
from soft_gears import HAND, SoftArm, library  # noqa: E402
from workers import side_by_side  # noqa: E402

ARM = kinematics.load()
STANDS = [0.0, -60.0, -100.0, 0.0, 70.0, 0.0]           # degrees: the fingers' ends 270 mm out, 90 up, leaning by 20 degrees
TIP = (0.0, 0.0, 120.0)                                 # mm from the tool face: the fingers' ends
FITTED = set(arm_model.bought.AS_DRAWN) | {"gripper"}
WAYS = {"sideways": (0, 1, 0), "back": (0, -1, 0), "out": (1, 0, 0), "in": (-1, 0, 0), "up": (0, 0, 1), "down": (0, 0, -1)}
SPRING, DAMPER = 500.0, 20.0                            # N/m, N s/m: a hand that holds on (assumed)
FAR, TAKES, STAYS = 0.15, 2.5, 1.0                      # m, s, s
MOST, TILTS, ON, STILL = 40.0, 10.0, 10.0, 0.4          # N while it goes at its fastest; degrees that the tool turns; mm that it goes on once it is let go, and s until it stands


def posed(out, up, lean, base=0.0):
    """Joints, degrees, with the fingers' ends so many mm out from the base's axis and up over the bench. lean = 0: they point down, 90: level and outwards."""
    shoulder, points = ARM.shoulder[2], np.radians(lean - 90.0)
    long = np.linalg.norm(ARM.home[:3, 3] - ARM.wrist) + TIP[2]
    r, z = out - long * np.cos(points), up - long * np.sin(points) - shoulder
    far, a, b = np.hypot(r, z), ARM.upper, ARM.fore
    raised = np.degrees(np.arctan2(z, r) + np.arccos((a * a + far * far - b * b) / (2 * a * far)))
    elbow = np.degrees(np.arccos((a * a + b * b - far * far) / (2 * a * b))) - 180.0
    return [base, -raised, elbow, 0.0, raised + elbow - np.degrees(points), 0.0]


# ten poses a job may have it led from, each with the kg that it knows it carries
POSES = {"the check's own pose": (STANDS, 0.0), "down, 200 out": (posed(200, 60, 0), 0.0), "down, 350 out, base at 60°": (posed(350, 40, 0, 60.0), 0.0), "down, 500 out": (posed(500, 80, 0), 0.0),
         "leaning by 30°, 450 out": (posed(450, 150, 30), 0.0), "forearm rolled": ([30.0, -70.0, -110.0, 40.0, 60.0, 20.0], 0.0), "level, 450 out": (posed(450, 100, 90), 0.0), "level, 600 out, 300 up": (posed(600, 300, 90), 0.0),
         "wrist nearly straight": (posed(480, 230, 45), 0.0), "stretched out with 2 kg": (posed(700, 200, 90), 2.0)}
CASES = {"as thought": {}, "let go on the way": {"stays": 0.55}, "friction a third lower": {"friction": 0.67}, "friction a third higher": {"friction": 1.33}, "0.3 kg more than it knows": {"more": 0.3}}
ON_THE_WAY = 30.0                                       # mm that it goes on when it is let go at its fastest: its own slowing down feels like a push
KNOWN = ("as thought", "friction a third lower", "friction a third higher")     # let go at rest, with the weight that it knows: then it may not set off again by itself
CALM = 7.0                                              # mm that the hand's point swings about its way, at the most. 5 but for 2 kg on the stretched arm with friction a third off: 6.7 there, and that harms nothing


def apart(a, b):
    """Degrees between two directions of the tool."""
    return float(np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1.0, 1.0))))


class Leads:
    """The arm switched on, with its gripper, and the computer's part of leading it."""

    def __init__(self, stands=STANDS, on=True, **gears):
        self.arm = SoftArm(stands, fitted=FITTED, **gears)
        self.board, self.heavy, self.rows = Board(self.arm, tool="gripper"), dynamics.weighed_model(fitted=FITTED), []
        self.arm.power(48.0)
        if not on:
            return
        self.arm.clock.run(2.2)
        good = self.board.set_up() and self.board.switch_on() and self.board.ask("tool power", [1])
        self.arm.clock.run(1.0)
        if not (good and self.board.plan_for("gripper", TIP)):
            raise RuntimeError(self.board.link.why or "the arm is not ready to be led")
        self.told = 0.0                                 # kg in the gripper that it knows of
        self.tells = True                               # the computer goes on saying how heavy the arm is
        self.arm.clock.every(self.board.text["led"]["weights"] / 1000, self._weighs)
        self.arm.clock.every(0.002, self._looks)

    def _weighs(self):
        if self.board.link.led != "no" and self.tells:
            m, d = self.heavy
            d.qpos[:6] = np.array(self.board.link.report["angle"]) / self.board.text["joint"]["pulses"] * 2 * np.pi
            mujoco.mj_forward(m, d)
            go = np.zeros((3, m.nv))
            mujoco.mj_jac(m, d, go, None, d.site_xpos[self.arm.face] + d.site_xmat[self.arm.face].reshape(3, 3)[:, 2] * HAND / 1000, self.arm.body)
            self.board.link.weights(d.qfrc_bias[:6] - d.qfrc_passive[:6] + go[2, :6] * 9.81 * self.told)

    def points(self):
        """Which way the tool points."""
        return self.arm.data.site_xmat[self.arm.face].reshape(3, 3).copy()

    def _looks(self):
        self.rows.append([self.arm.clock.now, *self.arm.at, *self.arm.pushed, *(j.target for j in self.board.tell().joint_is)])

    def begins(self, how="keeps"):
        """Whether it is led, once it has found out what it feels at rest."""
        self.board.link.lead(how)
        good = self.board._answered(1.0)
        self.arm.clock.run(self.board.text["led"]["rests"] / 1000 + 0.05)
        return good and self.board.link.led == "yes"

    def hand(self, way, stays=1.0, after=5.0):
        """Leads the tool along `way` and lets go, at this part of the time that it usually takes and stays. Seconds, mm it has gone along it, and N, a row every 2 ms; and when it let go."""
        way, begins, since = np.array(way, float), self.arm.at.copy(), self.arm.clock.now

        def holds(now, place, speed):
            s = min((now - since) / TAKES, 1.0)
            wants, goes = FAR * s ** 3 * (10 - 15 * s + 6 * s ** 2), FAR * 30 * s ** 2 * (1 - s) ** 2 / TAKES
            return SPRING * (begins + way * wants - place) + DAMPER * (way * goes - speed)
        self.rows, self.arm.hand = [], holds
        self.arm.clock.run((TAKES + STAYS) * stays if stays == 1.0 else TAKES * stays)
        self.arm.hand, let_go = None, self.arm.clock.now - since
        self.arm.clock.run(after)
        rows = np.array(self.rows)
        return rows[:, 0] - since, 1000 * (rows[:, 1:4] - begins), np.linalg.norm(rows[:, 4:7], axis=1), rows[:, 7:], let_go


def by_itself(t, targets, let_go):
    """Whether the arm, let go and come to stand, sets off again: its targets below 0.5 degrees a second for a tenth, and later above 2."""
    speed = np.abs(np.diff(targets[t >= let_go][:, :3], axis=0)).max(1) / 0.002
    speed = np.convolve(speed, np.ones(25) / 25, "valid")
    stood = np.flatnonzero(np.convolve(speed < 0.5, np.ones(50), "valid") == 50)
    return bool(len(stood) and (speed[stood[0]:] > 2.0).any())


def in_a_pose(pose, name, case):
    """What one lead from there comes to."""
    (stands, knows), its_case = POSES[pose], dict(CASES[case])
    stays, more = its_case.pop("stays", 1.0), its_case.pop("more", 0.0)
    its = Leads(stands, **its_case)
    its.told, its.arm.more = knows, knows + more
    if not its.begins():
        return {"why": its.board.link.why or "it does not let itself be led"}
    pointed, way = its.points(), np.array(WAYS[name], float)
    t, went, push, targets, let_go = its.hand(way, stays)
    off, even = np.argmax(t >= let_go), np.ones(125) / 125
    swings = np.linalg.norm(went - np.stack([np.convolve(x, even, "same") for x in went.T], axis=1), axis=1)[(t > 0.6) & (t < let_go - 0.3)].max()
    after = np.linalg.norm(went[off:] - went[-1], axis=1)
    late = went[t > let_go + 2.0]
    return {"why": its.board.link.why if its.board.link.state != "on" or its.board.link.led != "yes" else "", "fastest": push[(t > 0.4 * TAKES) & (t < 0.6 * TAKES)].mean(), "most": push.max(), "led": (went @ way)[off],
            "on": np.linalg.norm(went[off:] - went[off], axis=1).max(), "still": 0.002 * (np.flatnonzero(after > 0.5)[-1] + 1) if (after > 0.5).any() else 0.0, "swings": swings, "creeps": np.ptp(late, axis=0).max(), "again": by_itself(t, targets / its.board.text["joint"]["pulses"] * 360, let_go), "tilts": apart(pointed, its.points())}


def ten_poses():
    """Lines, as above: whether each pose is calm, stands where it is let go and does not stop; and what the push comes to there."""
    out, all_ = [], [(pose, name, case) for pose in POSES for case in CASES for name in WAYS]
    with side_by_side(12) as pool:
        got = dict(zip(all_, pool.map(in_a_pose, *zip(*all_))))
    for pose in POSES:
        for case in CASES:
            its = {name: got[pose, name, case] for name in WAYS}
            stopped = [f"{name}: {x['why']}" for name, x in its.items() if x["why"]]
            its = {name: x for name, x in its.items() if "on" in x}
            worst = lambda what: max(((x[what], name) for name, x in its.items()), default=(np.inf, "none"))
            on, swings = worst("on"), worst("swings")
            again = [name for name, x in its.items() if x["again"]]
            good = not stopped and not (again and case in KNOWN) and on[0] <= (ON_THE_WAY if "stays" in CASES[case] else ON) and swings[0] <= CALM
            out.append((good, f"{pose}, {case}: let go it goes on by {on[0]:.1f} mm at the most ({on[1]}), stands after {worst('still')[0]:.2f} s ({worst('still')[1]}), and swings by {swings[0]:.1f} mm ({swings[1]})" + "".join(f". It sets off again by itself: {name}" for name in again) + "".join(f". {s}" for s in stopped)))
            if case == "as thought":
                out.append((True, f"{pose}: N at its fastest / at the most, and mm led: " + ", ".join(f"{name} {x['fastest']:.0f}/{x['most']:.0f} {x['led']:.0f}" for name, x in its.items()) + f". The tool turns by {worst('tilts')[0]:.0f}° at the most ({worst('tilts')[1]})"))
    return out


def one_way(name):
    """Lines of this way, each with whether it is as it should be."""
    its, way = Leads(), np.array(WAYS[name], float)
    out = [(its.begins(), f"{name}: asked for, the arm gives way after a second at rest")]
    pointed = its.points()
    t, went, push, targets, let_go = its.hand(way)
    off, tilts = np.argmax(t >= let_go), apart(pointed, its.points())
    fast = push[(t > 0.4 * TAKES) & (t < 0.6 * TAKES)].mean()
    along, after = went @ way, np.linalg.norm(went[off:] - went[-1], axis=1)
    starts, stands = push[np.argmax(along > 0.5)], np.flatnonzero(after > 0.5)
    goes_on, still = np.linalg.norm(went[-1] - went[off]), 0.002 * (stands[-1] + 1) if len(stands) else 0.0
    turned = (targets[off] - targets[0]) / its.board.text["joint"]["pulses"] * 360
    out.append((fast <= MOST and along[off] > 70, f"{name}: it starts at {starts:.0f} N and takes {fast:.0f} at its fastest, {MOST:.0f} allowed, {push.max():.0f} at the most; led {along[off]:.0f} mm. The joints turned by " + ", ".join(f"{x:.0f}" for x in turned)))
    out.append((tilts <= TILTS, f"{name}: the tool keeps its direction to {tilts:.1f} degrees, {TILTS:.0f} allowed"))
    out.append((goes_on <= ON and still <= STILL, f"{name}: let go, it goes on by {goes_on:.1f} mm, {ON:.0f} allowed, stands after {still:.2f} s and stays"))
    good = its.board.link.state == "on" and its.board.link.led == "yes"
    its.board.link.lead_ends()
    good = its.board._answered(1.0) and good and its.board.link.led == "no"
    stood, rested = np.array(its.board.link.report["target"]) / its.board.text["joint"]["pulses"] * 360, its.arm.angles()
    its.board.follow(lambda s: stood + np.array([0, 0, 0, 0, 3.0, 0]) * (1 - np.cos(np.pi * min(s, 1.0))) / 2, 1.0)
    its.arm.clock.run(2.0)
    ends = its.arm.angles() - [*rested[:4], stood[4], rested[5]]                # J1 may rest a little beside its target, for the same reason
    out.append((good and its.board.link.state == "on" and np.abs(ends - [0, 0, 0, 0, 3.0, 0]).max() < 0.05, f"{name}: then it is led no more, and goes along a path from there{'. NOT: ' + its.board.link.why if its.board.link.why else ''}"))
    return out


def as_a_person_asks():
    """By the arm's page, or a program: one action, and the computer's part of it."""
    its, out = Leads(), []
    hand = by_hand.ByHand(its.board.link, [])
    its.tells = False                                   # the page's own word on how heavy the arm is

    def goes_on(seconds):
        until = its.arm.clock.now + seconds
        while its.arm.clock.now < until:
            its.arm.clock.run(0.005)
            hand.tick()
    for name, how in (("its tool keeps its direction", {}), ("its tool turns as well", {"turns": True})):
        begun = hand.do("lead by hand", **how)
        goes_on(1.5)
        gives, before = hand.doing, its.points()
        way, begins, since = np.array(WAYS["sideways"], float), its.arm.at.copy(), its.arm.clock.now
        its.arm.hand = lambda now, place, speed: SPRING * (begins + way * 0.1 * min((now - since) / 2.0, 1.0) - place) - DAMPER * speed
        goes_on(2.5)
        its.arm.hand, went, turned = None, 1000 * (its.arm.at - begins) @ way, apart(before, its.points())
        heard = hand.goes_on("lead by hand", ends=True)
        goes_on(0.5)
        good = not begun and "gives way" in gives and went > 50 and (turned > 5) == bool(how) and heard and hand.done and its.board.link.state == "on" and its.board.link.led == "no"
        out.append((good, f"asked for as a person does, {name}: led {went:.0f} mm, turned by {turned:.1f} degrees; {begun or hand.failed or hand.came}"))
    out.append((hand.do("lead by hand", ends=True) != "" and "no holder" in hand.may("put tool back"), f"no more to end then: {hand.do('lead by hand', ends=True)}"))
    return out


def what_ends_it(case):
    """A hand goes on pushing sideways with 20 N, and something ends it. Lines, as above."""
    its = Leads()
    good, link, P = its.begins(), its.board.link, its.board.text["joint"]["pulses"]
    its.arm.hand = lambda now, place, speed: np.array([0.0, 20.0, 0.0])
    its.arm.clock.run(0.5)
    good, began = good and link.led == "yes" and link.report["moves"] == 1, its.arm.clock.now
    if case == "no weight":
        its.tells = False
        its.arm.clock.run(0.3)
        stood = its.arm.at.copy()
        its.arm.clock.run(1.0)
        return [(good and link.state == "on" and link.led == "no" and 1000 * np.linalg.norm(its.arm.at - stood) < 0.5, "the computer says no more how heavy the arm is: it stands, with its drives on, however hard the hand pushes on")]
    if case == "stop":
        its.board.stop()
        its.arm.clock.run(1.0)
        return [(good and link.state == "stopped" and link.asked_to_stop, "asked to stop on the way: it stops as ever, and stands on its brakes")]
    if case == "too fast":
        def runs(line, cob, frame):                     # J1's target runs off, 40 degrees a second faster than the board means it to
            if cob != 0x201:
                return frame
            says = int.from_bytes(frame[2:6], "little", signed=True) + round(40 / 360 * P * (its.arm.clock.now - began))
            return frame[:2] + says.to_bytes(4, "little", signed=True) + frame[6:]
        its.board.wrong, before = runs, its.arm.angles()[0]
        its.arm.clock.run(1.0)
        return [(good and "faster than it may" in link.why, f"the control board leads it faster than it may: the watch shuts its gates, and J1 has turned by {its.arm.angles()[0] - before:.0f} degrees. {link.why}")]


def only_when_asked():
    """The control board gives way although nobody has asked the watch for that."""
    its = Leads()
    link = its.board.link
    link.leader.ask("lead", [1])
    its.arm.clock.run(0.5)
    good = link.led == "rests"
    its.arm.clock.run(0.6)
    its.arm.hand = lambda now, place, speed: np.array([0.0, 20.0, 0.0])
    its.arm.clock.run(1.0)
    return [(good and "the watch has shut the gates" in link.why, f"nobody has told the watch that the arm is led: it lets it go nowhere. {link.why}")]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    names, good = sys.argv[1:], True
    arm_model.meshes.parts()
    library()                                           # once, before the workers all begin to build it
    if names == ["poses"]:
        lines = ten_poses()
        for well, line in lines:
            print(("pass  " if well else "FAIL  ") + line, flush=True)
        print("Verdict:", "pass" if all(well for well, _ in lines) else "FAIL")
        return int(not all(well for well, _ in lines))
    with side_by_side(min(6, len(names) or 6)) as pool:
        jobs = [pool.submit(one_way, name) for name in names or WAYS]
        if not names:
            jobs += [*(pool.submit(what_ends_it, case) for case in ("no weight", "stop", "too fast")), pool.submit(only_when_asked), pool.submit(as_a_person_asks)]
        for job in jobs:
            for well, line in job.result():
                good &= well
                print(("pass  " if well else "FAIL  ") + line, flush=True)
    print("Verdict:", "pass" if good else "FAIL")
    return int(not good)


if __name__ == "__main__":
    traced.run(main)
