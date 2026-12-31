"""The arm led by a hand that pushes at its tool (docs/developments_plans/ADR-019-led_by_hand): the control board's own firmware and its watch, all six joints at once, on gears that give, stick and turn unevenly.

    python sim/lead_check.py                    all of it, half a minute
    python sim/lead_check.py out                one way only: sideways, back, out, in, up, down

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
import model as arm_model  # noqa: E402
import traced  # noqa: E402
from control_board import Board  # noqa: E402
from soft_gears import HAND, SoftArm  # noqa: E402
from workers import side_by_side  # noqa: E402

STANDS = [0.0, -60.0, -100.0, 0.0, 70.0, 0.0]           # degrees: the tool some 450 mm out, pointing down
TIP = (0.0, 0.0, 120.0)                                 # mm from the tool face: the fingers' ends
FITTED = set(arm_model.bought.AS_DRAWN) | {"gripper"}
WAYS = {"sideways": (0, 1, 0), "back": (0, -1, 0), "out": (1, 0, 0), "in": (-1, 0, 0), "up": (0, 0, 1), "down": (0, 0, -1)}
SPRING, DAMPER = 500.0, 20.0                            # N/m, N s/m: a hand that holds on (assumed)
FAR, TAKES, STAYS = 0.15, 2.5, 1.0                      # m, s, s
MOST, TILTS, ON, STILL = 40.0, 10.0, 10.0, 0.3          # N while it goes at its fastest; degrees that the tool turns; mm that it goes on once it is let go, and s until it stands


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

    def hand(self, way):
        """Leads the tool along `way` and lets go. Seconds, mm it has gone along it, and N, a row every 2 ms; and when it let go."""
        way, begins, since = np.array(way, float), self.arm.at.copy(), self.arm.clock.now

        def holds(now, place, speed):
            s = min((now - since) / TAKES, 1.0)
            wants, goes = FAR * s ** 3 * (10 - 15 * s + 6 * s ** 2), FAR * 30 * s ** 2 * (1 - s) ** 2 / TAKES
            return SPRING * (begins + way * wants - place) + DAMPER * (way * goes - speed)
        self.rows, self.arm.hand = [], holds
        self.arm.clock.run(TAKES + STAYS)
        self.arm.hand, let_go = None, self.arm.clock.now - since
        self.arm.clock.run(5.0)
        rows = np.array(self.rows)
        return rows[:, 0] - since, 1000 * (rows[:, 1:4] - begins), np.linalg.norm(rows[:, 4:7], axis=1), rows[:, 7:], let_go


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
