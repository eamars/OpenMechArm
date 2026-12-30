"""A whole printing job through the whole chain, with everything going wrong on the way that may: does the arm come to the job's end, on its path?

Run:  python sim/job_check.py        one line for each check; about half a minute, and as much more when the firmware has to be built

The path generator (toolpath/) makes a small block with a sloping top. The planner (Software/planner.py) joins it to the ways there and back, and tries all of it
with the print as it grows. The job program (Software/job.py) sends it over the wire (Software/link.py) to the control board's firmware, which leads the
simulated joints on their lines; the arm under them is the simulator's, with toolhead, hot plate and bench. Plastic and heat are not in it.
"""

from __future__ import annotations

import importlib.util
import math
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / n) for n in ("sim/apps", "toolpath", "Software", "moves", "sim", "arm")]

import engine  # noqa: E402
import generate  # noqa: E402
import job as jobs  # noqa: E402
import kinematics  # noqa: E402
import machine  # noqa: E402
import planner  # noqa: E402
import printer  # noqa: E402
from bus_arm import Arm  # noqa: E402
from bus_check import HOME as REST  # noqa: E402  (where the arm waits)
import traced  # noqa: E402
from control_board import Board  # noqa: E402

LIFT = 30.0                                                     # mm the nozzle comes down onto the print, and goes up from it
TIP = printer.tool_pose()
BESIDE = 0.15                                                   # mm the nozzle may be beside its line: a third of the line's width
bad = 0


def say(good, line):
    global bad
    bad += not good
    print(("pass  " if good else "FAIL  ") + line, flush=True)


def small_block():
    """The path generator's own test block, smaller: 12 x 10 mm, 1.0 to 1.8 high, a good minute of printing."""
    spec = importlib.util.spec_from_file_location("toolpath_check", REPO / "toolpath" / "check.py")     # sim/ has a check.py too
    its = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(its)
    settings = generate.settings_of()
    with tempfile.TemporaryDirectory() as folder:
        its.block(Path(folder) / "block.stl", 12.0, 10.0, 1.0, 1.8)
        made = generate.Job(Path(folder) / "block.stl", settings, workers=6, say=lambda text: None)
        made.run()
        made.pool.shutdown()
    return settings, made


def planned(settings, made):
    """The whole job from rest to rest, a row for each of the board's cycles; the scene it is tried in; and which rows are the print."""
    scene, its = machine.Machine(settings, made.grid), made.way.angles
    scene.stages = made.grown
    on, away = planner.off(its[0], TIP, LIFT).path().backwards(), planner.off(its[-1], TIP, LIFT).path()
    motion = engine.Motion(REST, TIP, 0.6, grown=-1).joints(on.angles[0]).then(on).mark("begins").then(made.way).mark("ends").then(away).joints(REST)
    path = motion.path().every(planner.PERIOD)
    return scene, path, slice(path.marks["begins"], path.marks["ends"])


def stages(path, heights):
    """For Job.kept(): from which point on the print stands how high."""
    grown = path.columns["grown"]
    return [(int(at), heights[grown[at]]) for at in np.nonzero(np.diff(grown, prepend=-1))[0]]


def what_the_test_finds(settings, made, scene, path):
    post = {"name": "post", "box": [[325.0, -30.0, 0.0], [345.0, -10.0, 120.0]]}
    beside = machine.Machine({**settings, "obstacle": [post]}, made.grid)
    beside.stages = made.grown
    verdict = planner.tried(path, beside)
    say(not verdict.ok and "post" in verdict.words, f"a post beside the print: the path is refused {verdict.words}")
    upright, turn = planner.off(np.degrees(made.q[0]), TIP, LIFT).stands, np.array([1.0, 0, 0, 0, 0, 0])
    tip = scene.arm.fk(np.radians(upright + 26.0 * turn))[:3, 3]
    wire = {"name": "wire", "box": [[tip[0] - 0.5, tip[1] - 0.5, 0.0], [tip[0] + 0.5, tip[1] + 0.5, tip[2] + 0.5]]}
    verdict = planner.tried(planner.way(upright, upright + 60.0 * turn), machine.Machine({**settings, "obstacle": [wire]}, made.grid))
    say(not verdict.ok and "wire" in verdict.words, f"a wire 1 mm thick that only the nozzle's end would meet, at speed: refused {verdict.words}")
    scene.stages = [heights + 8.0 * (heights > 0) for heights in made.grown]
    verdict = planner.tried(path, scene)
    say(not verdict.ok and "print" in verdict.words, f"a print 8 mm higher than planned: refused {verdict.words}")
    scene.stages = made.grown
    scene.printed(None)
    hasty = planner.tried(REST + np.maximum(np.arange(200) - 50, 0)[:, None] * planner.PERIOD * planner.SPEEDS * np.array([0, 0.95, 0, 0, 0, 0]), scene)
    say(not hasty.ok and "torque" in hasty.words, f"a path that is at J2's full speed from one moment to the next: refused {hasty.words}")
    say(planner.tried(path, scene, stands=REST + 1.0).at == 0, "a path that begins elsewhere than the arm stands is refused")


class Chain:
    """Arm, board and computer, and a person who sets the joints up and switches them on."""

    def __init__(self, folder, scene, wanted):
        self.arm = Arm(start=REST, world=printer.world_xml(), fitted=printer.TOOL)
        self.board, self.folder, self.scene, self.wanted, self.backs = Board(self.arm, tool="hotend"), folder, scene, wanted, []
        self.geometry, self.track, self.seen = kinematics.load().with_tool(printer.tool_pose()), [], []
        self.runner = None
        self.arm.power(48.0)
        self.arm.clock.run(2.2)
        self.arm.clock.every(0.005, self._tick)
        self.arm.clock.every(0.01, self._look)

    def program(self):
        """The job program starts, or starts anew."""
        self.board.restart_computer()
        self.runner = jobs.Runner(self.board.link, self.folder, self._lead_back)

    def _lead_back(self, stands, point, heights):
        self.backs.append(float(heights.max()))
        return planner.led_back(stands, point, self.scene, TIP, heights)

    def _tick(self):
        if self.runner and self.board.computer:
            self.runner.tick()

    def _look(self):
        report = self.board.link.report
        if self.board.computer and report and self.runner and report["path"] == self.runner.where["number"] and report["holds"] and self.board.state == "on":
            self.track.append((report["reached"], *self.arm.angles()))

    def person(self):
        good = self.board.set_up() and self.board.switch_on()
        self.seen.append(self.board.why)
        return good

    def beside(self, printing, laying):
        """How far the nozzle was from its line at most, mm: while it laid plastic, and on the hops between. laying = for each point of the print, whether it lays."""
        track, worst = np.array(self.track), {True: 0.0, False: 0.0}
        track = track[(track[:, 0] >= printing.start) & (track[:, 0] < printing.stop - 5)]
        line = np.array([self.geometry.fk(q)[:3, 3] for q in np.radians(self.wanted[printing][::5])])
        for row in track[::3]:
            tip, at = self.geometry.fk(np.radians(row[1:]))[:3, 3], int(row[0] - printing.start) // 5
            a, b = line[max(at - 25, 0):at + 5], line[max(at - 25, 0) + 1:at + 6]
            a = a[: len(b)]
            along = np.clip(((tip - a) * (b - a)).sum(1) / np.maximum(((b - a) ** 2).sum(1), 1e-9), 0, 1)
            lays = bool(laying[int(row[0] - printing.start)])
            worst[lays] = max(worst[lays], np.linalg.norm(a + (b - a) * along[:, None] - tip, axis=1).min())
        return worst[True], worst[False]


def through_the_chain(folder, scene, wanted, printing, breaks):
    chain = Chain(folder, scene, wanted)
    arm, board = chain.arm, chain.board
    chain.program()
    arm.clock.run(0.1)
    waits = chain.runner.says
    say(waits.startswith("waits for a person") and board.state == "asleep", f"the job program does not switch the arm on by itself: it {waits}")
    chain.person()
    for at, what, words in sorted(breaks, key=lambda b: b[0]):
        while (board.link.report["reached"] if board.link.report["path"] == chain.runner.where["number"] else 0) < at and arm.clock.now < 300:
            arm.clock.run(0.02)
        what(chain, words)
    while not chain.runner.done and arm.clock.now < 300:
        arm.clock.run(0.1)
    return chain


def restarts(chain, words):
    chain.board.computer = False
    chain.arm.clock.run(3.0)
    stood = not chain.board.tell().moves and chain.board.state == "on"
    chain.program()
    chain.arm.clock.run(1.0)
    say(stood and chain.board.tell().moves, f"{words}: the arm stands on its path, and {chain.runner.says} when the program is back")


def stops(chain, words):
    chain.arm.joints[3].fail("E123")
    chain.arm.clock.run(1.0)
    waits, stood = chain.runner.says, chain.board.state == "stopped"
    chain.arm.clock.run(2.0)
    still = chain.board.state == "stopped"
    chain.arm.joints[3].heal()
    backs = len(chain.backs)
    good = chain.person()
    chain.arm.clock.run(0.3)
    chain.arm.clock.run(3.0)
    say(stood and still and good and chain.board.state == "on" and chain.board.tell().moves and len(chain.backs) == backs + 1,
        f"{words}: it stays off by itself, and the job {waits}; switched on again, the program leads the arm back past the print, {chain.backs[-1]:.1f} mm high by then, and {chain.runner.says}")


def both_go(chain, words):
    before = chain.board.link.report["reached"]
    chain.board.computer = chain.board.alive = False
    chain.arm.clock.run(1.5)
    stood = all(m.how == "held" for m in chain.arm.motors) and not any(m.fell for m in chain.arm.motors)
    chain.board.restart()
    chain.board.alive = True
    chain.program()
    chain.arm.clock.run(0.5)
    waits, first = chain.runner.says, chain.runner.where["first"]
    chain.arm.box.again()
    good = chain.person()
    chain.arm.clock.run(4.0)
    say(stood and waits.startswith("waits") and good and chain.board.tell().moves and 0 <= before - first <= 1.1 / chain.board.period,
        f"{words}: the arm brakes by itself; the program knows from its file where it was, {(before - first) * chain.board.period:.1f} s of path too early, and {chain.runner.says}")


def nozzle_lies_level(settings):
    """A line on the upright end of a part, as at the end of a pipe with a 90 degree bend, with a stop in its middle. Near the part the nozzle may only go straight away from it and straight back:
    anything else drags it over what it has just laid."""
    scene = machine.Machine(settings, ((-40.0, -40.0, 0.0), 2.0, (41, 41, 71)))
    out = np.array([1.0, 0.0, 0.0])                             # the nozzle points away from the arm's base, at a face that begins 1 mm beyond its line
    side = np.array([0.0, -0.5, -math.sqrt(0.75)])
    heights = np.where(np.arange(41)[:, None] * 2.0 - 40.0 > 1.0, 120.0, 0.0) * np.ones((41, 41))
    at, rows = np.radians([17.0, -65.0, -126.0, -76.0, 35.0, 78.0]), []
    line = np.linspace(-25.0, 25.0, 501)
    for y in line:
        at = min(scene.arm.ik(kinematics.pose(side, out, scene.origin + [-0.5, y, 90.0])), key=lambda q: np.abs(q - at).max())
        rows.append(np.degrees(at))
    scene.stages = [heights]
    on, away = planner.off(rows[0], TIP, LIFT).path().backwards(), planner.off(rows[-1], TIP, LIFT).path()
    line = engine.Motion(rows[0], TIP).along(rows, 39.0, gentle=1000.0).path()
    motion = engine.Motion(REST, TIP, 0.6, grown=0).joints(on.angles[0]).then(on).mark("begins").then(line).mark("ends").then(away).joints(REST)
    path = motion.path().every(planner.PERIOD)
    verdict = planner.tried(path, scene, stands=REST)
    say(verdict.ok, f"a line on an upright face, the nozzle level: {verdict.words}")
    if not verdict.ok:
        return
    with tempfile.TemporaryDirectory() as folder:
        jobs.Job.kept(folder, verdict.path, TIP[:3, 3], stages(path, [heights]), "hotend")
        tips, stood = [], []

        def stops_there(chain, words):
            tip = lambda: chain.geometry.fk(np.radians(chain.arm.angles()))[:3, 3]
            chain.arm.clock.every(0.01, lambda: tips.append(tip()) if stood and chain.runner.where["number"] is None and not chain.runner.done else None)     # as long as it is led back
            chain.arm.clock.every(0.01, lambda: stood.append(tip()) if chain.board.state == "stopped" and not stood else None)
            stops(chain, words)

        line = slice(path.marks["begins"], path.marks["ends"])
        chain = through_the_chain(folder, scene, path.angles, line, [((line.start + line.stop) // 2, stops_there, "J4 gets too hot with the nozzle level")])
        face, off = scene.origin[0] - 0.5, np.array(tips)
        near = off[face - off[:, 0] < 2.0]
        across = min(np.abs(off[:, 0] - face).max(), LIFT), max(min(np.linalg.norm((t - s)[1:]) for s in (stood[0], off[-1])) for t in near)
        say(chain.runner.done and across[0] > LIFT - 1.0 and across[1] < 0.6, f"it went {across[0]:.0f} mm away from the face and came back to its line. Within 2 mm of the face it moved {across[1]:.2f} mm along it at most")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    settings, made = small_block()
    scene, path, printing = planned(settings, made)
    verdict = planner.tried(path, scene, stands=REST)
    say(verdict.ok, f"the job, {len(made.path.rows)} rows from the path generator with the ways there and back, tried: {verdict.words}")
    if verdict.ok:
        what_the_test_finds(settings, made, scene, path)
        with tempfile.TemporaryDirectory() as folder:
            jobs.Job.kept(folder, verdict.path, TIP[:3, 3], stages(path, made.grown), "hotend")
            speed = np.abs(np.diff(path.angles, axis=0)).max(1)
            at = [k + int(speed[k:k + 1000].argmax()) for k in np.linspace(printing.start, printing.stop, 5).astype(int)[1:4]]      # where it is in full motion
            chain = through_the_chain(folder, scene, path.angles, printing, [(at[0], both_go, "computer and control board lose their power together"),
                                                                      (at[1], restarts, "the computer's program dies in the middle of a line"),
                                                                      (at[2], stops, "J4 gets too hot in the middle of a line")])
            say(chain.runner.done and np.abs(chain.arm.angles() - REST).max() < 0.05, f"the job comes to its end, {chain.arm.clock.now:.0f} s after the power came on for {verdict.path.length * planner.PERIOD:.0f} s of path, and the arm waits where it began: {chain.runner.says}")
            say(not (Path(folder) / "where.json").exists(), "what the program kept of where it was is gone with it")
            at = np.searchsorted(made.t, np.arange(printing.stop - printing.start) * planner.PERIOD)
            beside, hops = chain.beside(printing, made.path.kind[np.minimum(at, len(made.path.kind) - 1)] > 0)
            say(beside < BESIDE, f"while it lays plastic the nozzle is {beside:.3f} mm beside its line at most, {BESIDE} allowed; {hops:.3f} on the hops between")
            say(not chain.arm.hit, f"nothing is touched on the way{': ' + str(sorted(chain.arm.hit)) if chain.arm.hit else ''}")
        nozzle_lies_level(settings)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
