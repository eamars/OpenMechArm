"""Does the arm find its zeros by itself, with nobody there, from the poses in which a careless move would hit something? Up first, as docs/developments_plans/ADR-016-safe_zero has it and
Software/up_first.py does it, with the boards' own firmware, among the holders of the tools, as they are drawn. The simulated gears lose just what the limits reckon with: a real one has to show the rest.

    python sim/up_first_check.py                    some minutes
    python sim/up_first_check.py low_and_far        only this one

Base, shoulder and elbow are other joints than those whose zeros the arm knew, each with a count of its own: so nothing but gravity and the magnet marks can tell where they stand.
"""

from __future__ import annotations

import sys
import tempfile
from types import SimpleNamespace

import numpy as np

import holders
import limits_check as limits
import situations
import up_first
from limits_check import arm_model, build, by_hand, until
from tool_change import REST_DEG
from workers import side_by_side

import traced

COUNTS = {"J1": 140.0, "J2": -65.0, "J3": 95.0}        # degrees that the three say more than where they stand
BIG = ("J1", "J2", "J3")
LOW = {     # stretched out just over the bench, less than 10 mm from something: drawn by chance from all poses that touch nothing
    None: [(143, -2, -25, -53, 6, 73), (-99, -13, -49, 36, -21, 1), (-69, -18, -30, 84, 10, 83), (14, -28, -65, -83, -15, 36)],
    "touch probe": [(54, -20, -37, -40, -13, -21), (-137, -10, -27, -65, 25, 20)],
    "hotend": [(152, -3, -10, -58, 77, -11), (-65, -26, -54, 70, -29, 40)]}
LEVEL = (0, -8, 0, 0, 0, 0)
MOVES = np.radians(0.5)             # a second: slower than that is only a brake that opens
SPARE = limits.buses.load()["push"]["spare"]
said = []


def say(good, line):
    said.append((bool(good), line))


def learnt(there):
    """It knows its magnet marks: as situations.bench has it."""
    for b in there.board.own.all:
        if b.magnet:
            there.board.link.marks.learns(b.magnet.joint, b.magnet.stands, by_hand.MARKED[b.magnet.joint]["edges"], by_hand.MAGNET["middle"] + b.magnet.rests)
    return there


def bench(start, tool=None):
    start = np.array(start, float)
    if tool == "gripper":
        return learnt(holders.AtHolder("gripper", on=True, start=start))
    if tool == "hotend":
        return learnt(holders.AtHolder("hotend", on=True, beside=("touch probe",), start=start))
    return situations.bench(probe_on=tool == "touch probe", start=start)


def in_its_way(start, world):
    """No holders, but a thing that the arm does not know of."""
    arm = limits.Arm(start=np.array(start, float), world=world)
    return learnt(SimpleNamespace(arm=arm, board=limits.Board(arm)))


def matters(pair, carried):
    """Not a tool that lies in its holder, unless it is the one the arm carries, and not the mount's balls between their pins when one is on."""
    of = [next((tool for tool in by_hand.TOOLS if tool in thing), None) for thing in pair]
    lies = any("holder" in thing for thing in pair) and of[0] == of[1] and of[0] not in (None, carried)
    return not lies and not (pair[0].startswith("ball") and pair[1].startswith("pin"))


def finds(there, joints=BIG, then=None, job=None, **how):
    """It was set up once with its good joints. Then these were changed while its power was off, and somebody or something asks for its zeros. What came of it, and what the arm did."""
    arm, board = there.arm, there.board
    situations.meanwhile(there, lambda: situations.other_joints(arm, {name: COUNTS[name] for name in joints}))
    if then:
        then(there)
    hand = by_hand.ByHand(board.link, job=job)
    came = SimpleNamespace(arm=arm, board=board, hand=hand, rows=[], says=[], lights=[], pushed=[0.0], spare=0.0)
    arm.hit.clear()

    def look():
        hand.tick()
        came.rows.append(arm.angles().copy())
        came.pushed.append(limits.pushes(arm))
        if hand.says and hand.says not in came.says:
            came.says.append(hand.says)
        if hand.says.startswith("the lights blink"):
            came.lights.append({one.lights[:3] if one.lights[3] else (0, 0, 0) for one in board.own.all})
        if np.abs(arm.data.qvel[:6]).max() > MOVES:
            holds = arm.data.qfrc_bias[:3] - arm.data.qfrc_passive[:3] + arm.data.qfrc_gravcomp[:3]
            for k in range(3):
                falling, rising = limits.may(arm, k)
                came.spare = max(came.spare, falling - max(0.0, -holds[k]), rising - max(0.0, holds[k]))
    arm.clock.every(0.005, look)
    began = arm.clock.now
    came.no = hand.do("find zeros", **how)
    until(arm, lambda: came.no or not hand.busy, 600.0)
    came.no, came.took, rows = came.no or hand.failed, arm.clock.now - began, np.array(came.rows)
    came.moved = np.ptp(rows, axis=0).max()
    came.off = np.abs([(arm.joints[k].pulses() / limits.PULSES * 360) - arm.angles()[k] for k in range(3)])
    came.hit = sorted({" and ".join(pair) for pair in arm.hit if matters(pair, there.name if getattr(there, 'locked', False) else None)})
    return came


def low_and_far(tool, start):
    with tempfile.TemporaryDirectory() as folder:               # no job is in it
        came = finds(bench(start, tool), job=folder)
    words = f"stretched out over the bench at {start[0]} degrees{f', the {tool} on' if tool else ''}"
    softly = tool or came.spare < SPARE + 1.5                   # docs/dfmea.md, A2: none moves before it has its low limit. With a tool the simulator does not count its weight here
    say(not came.no and not came.hit and came.off.max() < 0.5 and not came.board.link.doubts and np.abs(came.arm.angles() - REST_DEG).max() < 1.0 and limits.standing(came.arm) and softly,
        f"{words}, three joints changed: with nobody there it has their first zeros and lies at rest after {came.took / 60:.1f} minutes. They are {came.off.max():.2f} degrees off at most, and nothing was touched"
        f"{'' if tool else f'. While anything moved, none of the three could push with more than its weight and {came.spare:.1f} N·m'}{'; ' + came.no if came.no else ''}{'; it touched ' + ', '.join(came.hit) if came.hit else ''}")


def only_the_base():
    came = finds(bench(LOW[None][1]), ("J1",))
    blue, dark = next(tuple(look["colour"]) for look in by_hand.planner.TEXT["look"] if look["name"] == "soon"), (0, 0, 0)
    shown = came.lights[100:]                                   # the boards hear of it a moment after the program says so
    blinked = {frozenset({blue}), frozenset({dark})} <= {frozenset(all_) for all_ in shown} and set().union(*shown) == {blue, dark}
    say(not came.no and not came.hit and came.off.max() < 0.5 and not came.board.link.doubts and blinked,
        f"only the base changed: up first all the same, and at rest after {came.took / 60:.1f} minutes. All lights blinked for {len(came.lights) * 0.005:.0f} s before anything moved{'; ' + came.no if came.no else ''}{'; it touched ' + ', '.join(came.hit) if came.hit else ''}")


def holds_a_cup():
    """docs/dfmea.md, A4: on its way up the arm would turn what it holds upside down."""
    came = finds(bench((20, -40, 80, 0, 50, 0), "gripper"))
    say("may hold something" in came.no and came.moved < 0.05 and limits.standing(came.arm) and came.board.state == "ready", f"the gripper is on, and nobody has looked whether it holds a cup: the arm stays on its brakes; {came.no}")
    came = finds(bench((20, -40, 80, 0, 50, 0), "gripper"), somebody_looked=True)
    say("goes upright" in " ".join(came.says) and came.moved > 30, f"a person says that it holds nothing: it goes{'; ' + came.no if came.no else ''}")


def stopped_in_a_print():
    """Its nozzle may be frozen into the plastic: docs/dfmea.md, N10."""
    with tempfile.TemporaryDirectory() as folder:
        there = bench(LOW["hotend"][1], "hotend")
        job = limits.jobs.Job.kept(folder, by_hand.links.Path_(np.zeros((9, 6), int), tested=True), stages=[(0, np.zeros((4, 4)))], tool="hotend")
        job.where = {"number": 1, "first": 5}
        came = finds(there, job=folder)
    say("nozzle may be stuck" in came.no and came.moved < 0.05 and limits.standing(came.arm), f"it stopped in the middle of a print: it stays on its brakes; {came.no}")
    came = finds(bench(LOW["hotend"][1], "hotend"))
    say("nobody can tell" in came.no and came.moved < 0.05 and limits.standing(came.arm), f"the hot tool is on, and the program knows of no job's record: it stays on its brakes; {came.no}")


def feels_nothing():
    def silent(there):
        there.board.own["forearm board"].alive = False

    def loose(there):
        one = there.board.own[limits.DOWN["below"]["name"]]
        one.sits = limits.turned(np.radians([0.0, 25.0, 0.0])) @ one.sits
    for what, how in (("the forearm board says nothing", silent), ("the board behind the shoulder hangs askew by 25 degrees", loose)):
        came = finds(bench(LOW[None][0]), then=how)
        say(came.no and came.moved < 0.05 and limits.standing(came.arm), f"{what}: nothing moves; {came.no}")


def something_in_its_way():
    """A bar over the forearm."""
    bar = '<body name="post" pos="0.60 0 0.62"><geom name="post" type="box" size="0.03 0.2 0.05"/></body>'
    came = finds(in_its_way(LEVEL, bar))
    last = came.arm.angles()
    say("something is in its way" in came.no and "J2" in came.no and 1.0 < max(came.pushed) < 65.0 and limits.pushes(came.arm) == 0.0 and limits.standing(came.arm),
        f"a bar over the forearm: the arm presses on it with {max(came.pushed):.0f} N at most, goes back and stands on its brakes at {last[1]:.0f} degrees, clear of it; {came.no}")


CASES = [*((low_and_far, tool, start) for tool, starts in LOW.items() for start in starts), (only_the_base,), (holds_a_cup,), (stopped_in_a_print,), (feels_nothing,), (something_in_its_way,)]


def found(k):
    said.clear()
    does, *of = CASES[k]
    does(*of)
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    wanted = [k for k, case in enumerate(CASES) if not sys.argv[1:] or case[0].__name__ in sys.argv[1:]]
    with side_by_side(6) as pool:
        for lines in pool.map(found, wanted):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
