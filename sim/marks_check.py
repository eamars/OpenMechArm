"""Do the base, the shoulder and the elbow find their zeros by their magnet marks when another joint has come into their place? With the boards' own firmware and what a person can ask for
(Software/by_hand.py); the magnets and their sensors are those of sim/magnets.py, which says what is assumed of them.

    python sim/marks_check.py                   some 4 minutes
    python sim/marks_check.py finds_J3 how_far  the marks learnt, and only these
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import limits_check as limits
import dims
import first_zeros
import magnets
import solids
import tolerance
import tool_change
from limits_check import arm_model, build, by_hand, meanwhile, person_at, planner, until
from tool_change import REST_DEG
from workers import side_by_side

import traced

NEEDED = {name: about[2] for name, about in magnets._sum().JOINTS.items()}      # degrees, to take the probe
ALL = magnets._sum().JOINTS
MARK = by_hand.MARKED
CATCHES = 1.75              # mm that the mouths of the probe's holder catch to each side (ADR-013's README, "The first step has to be good only to take the probe")
FIT, UNDER = tolerance.FIT, tolerance.UNDER
SEATS = {name: (((FIT, tolerance.RING[name], 0.0),), ((FIT, tolerance.OUTPUT, 0.0),) if name == "J1" else ((FIT, 0.0, UNDER[name]), (0.0, tolerance.BORE, UNDER[name]))) for name in ALL}
#                             the seats of a joint in its pocket, and of the link on the joint: at J1 on a rim, at the others on a plug in two holes. The room in each, mm: up to so much by what stays when the
#                             joint is changed, up to so much by what comes new, and what is always there
BACK_ON = {name: tuple(sum(map(sum, seats)) for seats in SEATS[name]) for name in ALL}      # mm that another joint may sit beside the old one, and the link beside its old place on the joint, at the most
PIN = FIT + tolerance.ZERO_UNDER        # mm the pin may stand beside the middle of its hole and slot together, at the most; tolerance.ZERO as a rule
said = []


def say(good, line):
    said.append((bool(good), line))


def patient(arm, hand):
    def asks(what, **how):
        """"" when it was done, else why not. The way up and down again takes minutes."""
        no = hand.do(what, **how)
        until(arm, lambda: no or not hand.busy, 700.0)
        arm.clock.run(0.02)
        return no or hand.failed
    return asks


def rests(j, known=None, zero=0.0):
    """The arm in its rest pose, where J2 and J3 have their marks and J1 is near its own."""
    arm, board, hand, _ = person_at(zero, REST_DEG.copy(), j)
    if known:
        board.link.marks.known = known
    return arm, board, hand, patient(arm, hand), {b.magnet.joint: b.magnet for b in board.own.all if b.magnet}


def off(arm, j):
    """Degrees that this joint stands beside where it says."""
    return abs(arm.joints[j].pulses() / limits.PULSES * 360 - arm.angles()[j])


def moved(name, spare):
    """Degrees that the mark lies beside where it was learnt."""
    return np.degrees((sum(BACK_ON[name]) if spare else magnets._sum().CREEP[0]) / ALL[name][1])


def bent(name):
    """Degrees by which one motor's field can shift the mark at most."""
    return magnets._sum().sums(*ALL[name][:2])[2]


def swapped(name, known, count, beside, spare=True):
    """It stood so many degrees beside its mark when it was taken out. The one that came for it says `count` more than where it stands, and has a magnetic field of its own; and the link has come
    back on it as far beside its old centre as its plug allows. spare = False: it is the same one, and somebody has set its zero elsewhere; glue and metal have crept since the mark was learnt."""
    j = by_hand.NAMES.index(name)
    arm, board, hand, asks, its = rests(j, known)
    no = asks("switch on") or asks("move", joint=name, to=MARK[name]["stands"] + beside) or asks("stop")
    meanwhile(arm, j, zero=count, spare=spare)
    its[name].stray *= -1 if spare else 1
    its[name].stands += np.copysign(moved(name, spare), beside)
    return arm, board, hand, asks, its, no or asks("set up")


# ---- each of these runs by itself
def learns(known):
    arm, board, hand, asks, its = rests(0)
    no = asks("switch on") or asks("learn marks")
    found = board.link.marks.known
    off = {name: abs(found[name]["at"] - its[name].stands) for name in found}
    say(not no and set(found) == set(MARK) and max(off.values()) < 0.15,
        f"with its zeros known the arm learns its three marks in {arm.clock.now:.0f} s, to within {max(off.values(), default=9):.2f} degrees of where the metal has them{'; ' + no if no else ''}")
    return found


def finds(name, count, beside, spare, known):
    arm, board, hand, asks, its, no = swapped(name, known, count, beside, spare)
    plain, began = asks("switch on"), arm.clock.now
    no = no or asks("find zeros")
    beyond, took = off(arm, by_hand.NAMES.index(name)), arm.clock.now - began
    shift = moved(name, spare)
    good = not no and ("another joint" if spare else "feel that it stands elsewhere") in plain and beyond < (shift + 2 * bent(name) + 0.02 if spare else NEEDED[name]) and limits.standing(arm) and not board.link.doubts and not asks("switch on")
    say(good, f"{'another' if spare else 'the same'} {name} that says {count:+g} degrees more than where it stands, {abs(beside):g} from its mark: it finds its zero in {took:.0f} s without a pin, up first, {beyond:.2f} degrees beside the true one, of "
              f"which {shift:.2f} are the metal's{', every fit at its worst' if spare else ''}. The probe is caught up to {NEEDED[name]}{'; ' + no if no else ''}")


def after_a_change(name, many=400_000):
    """How far from its old place the tool face comes over the probe's holder when this joint was changed: mm, by chance, with its zero from its mark and with its zero from its pin; and with
    everything at its worst together. Each of the two holds one point of the link, so the link turns about that point as far as the new joint and the link on it sit beside the old place."""
    chance, j, (_, radius, _) = np.random.default_rng(1), by_hand.NAMES.index(name), ALL[name]
    held_at = tool_change.solve(tool_change.waiting(tool_change.TOOLS.index("touch probe")))
    axis, u, v = tool_change.ARM.axes[j], solids.around(tool_change.ARM.axes[j], 0), solids.around(tool_change.ARM.axes[j], 90)
    after = np.eye(4)
    for later in range(j + 1, 6):
        after = after @ tolerance.about(tool_change.ARM.axes[later], tool_change.ARM.points[later], held_at[later])
    reach = (after @ tool_change.ARM.home)[:3, 3] - tool_change.ARM.points[j]
    reach = reach - axis * (axis @ reach)

    def lies(room):
        far, way = room / 2 * np.sqrt(chance.uniform(0, 1, many)), chance.uniform(0, 2 * np.pi, many)
        return np.outer(far * np.cos(way), u) + np.outer(far * np.sin(way), v)

    def beside(seats):
        """From where it lay to where it lies now: each time anywhere where the room lets it."""
        out = np.zeros((many, 3))
        for stays, comes, always in seats:
            room = always + chance.uniform(0, stays, many)
            out += lies(room + chance.uniform(0, comes, many)) - lies(room + chance.uniform(0, comes, many))
        return out
    turned = lambda radians: tolerance.about(axis, np.zeros(3), radians)[:3, :3]
    pocket, link = map(beside, SEATS[name])           # the one stays with the part before the joint, the other goes round with the link
    share = lambda: chance.uniform(0, 1, many) * np.cos(chance.uniform(0, 2 * np.pi, many))
    field, pin = (lambda: np.radians(bent(name)) * (share() + share()) / 2), (lambda: chance.uniform(-tolerance.ZERO, tolerance.ZERO, many))
    out = {}
    for by, (far, round_it), at, more, most in (("mark", (radius, dims.MARKS[name][2]), MARK[name]["stands"], field() - field(), 2 * np.radians(bent(name))),
                                                ("pin", dims.ZERO_AT[name], 0.0, (pin() - pin()) / dims.ZERO_AT[name][0], 2 * PIN / dims.ZERO_AT[name][0])):
        turns = more - (pocket @ turned(np.radians(at)) + link) @ np.cross(axis, solids.around(axis, round_it)) / far
        out[by] = np.linalg.norm(pocket @ turned(held_at[j]) + link + np.outer(turns, np.cross(axis, reach)), axis=1), (sum(BACK_ON[name]) / far + most) * np.linalg.norm(reach) + sum(BACK_ON[name])
    return out


def how_often(known):
    """Whether the first zero of another joint is good enough to take the probe. Its pin does no better: it holds the link no further out than the mark does."""
    for name in ALL:
        its = after_a_change(name)
        missed = its["mark"][0] > CATCHES
        words = [f"with its {by}'s zero within 1 mm in {np.mean(off < 1):.1%} of all cases and within {CATCHES} in {np.mean(off < CATCHES):.1%}, {worst:.1f} with all at its worst" for by, (off, worst) in its.items()]
        both = f". Where the mark misses, the pin does too in {np.mean(its['pin'][0][missed] > CATCHES):.0%}" if missed.sum() > 100 else ""
        say(all(np.mean(off < CATCHES) > 0.99 for off, _ in its.values()), f"another {name}, and the tool face over the probe's holder, whose mouths catch {CATCHES} mm: {'; '.join(words)}{both}")


def first_zero_only(known):
    """What comes of it: the arm switches on and moves, and no job runs, also not after the joint's pin: only the touch probe opens the jobs (sim/fine_check.py)."""
    with tempfile.TemporaryDirectory() as folder:
        file, first_file = Path(folder) / "marks.json", Path(folder) / "first-zeros.json"
        arm, board, hand, asks, its, no = swapped("J3", known, 33.0, 0.0)
        board.link.marks, board.link.first_zeros = by_hand.magnet_marks.MagnetMarks(file), first_zeros.FirstZeros(first_file)
        for name, about in known.items():
            board.link.marks.learns(name, *(about[k] for k in ("at", "wide", "rests")))
        no = no or asks("find zeros") or asks("switch on") or asks("move", joint="J3", by=3.0)
        tool, learn, first = asks("take tool", tool="hotend"), asks("learn marks"), hand.state()["first_zero"]
        limits.jobs.Job.kept(Path(folder), by_hand.links.Path_(planner.pulses(planner.way(hand._is_at(), REST_DEG, 0.3)), tested=True))
        runner, was = limits.jobs.Runner(board.link, Path(folder), lambda *_: None), arm.angles()
        for _ in range(100):
            runner.tick()
            arm.clock.run(0.01)
        waits = "first zero only" in runner.says and np.abs(arm.angles() - was).max() < 0.05
        asks("stop")
        limits.power_goes_and_comes(arm, board)
        again = by_hand.magnet_marks.MagnetMarks(file)                          # the computer has started anew as well
        board.link.marks, board.link.first_zeros = again, first_zeros.FirstZeros(first_file)
        kept_ = asks("set up") or hand.state()["joints"]["J3"]["first"] == "mark" and "first zero" in hand.may("take tool")
        no = no or asks("ask for pin", joint="J3") or asks("switch on weak", tool_is_off=True) or limits.to_the_pin(arm, asks, 2)[1] or asks("stop") or limits.pin_in(asks, "J3") or asks("switch on")
        after = hand.state()
        no = no or ("the old mark still counts" if "J3" in again.known else "")
    say(not no and "first zero" in tool and "first zero" in learn and "J3" in first and waits and kept_ is True and after["joints"]["J3"]["first"] == "pin" and "first zero" in hand.may("take tool"),
        f"after that the arm switches on and turns the joint, and takes no tool, runs no job and learns no mark, also after both computers' power was off. Its pin makes it a first zero as well{'; ' + no if no else ''}. It says: {first}")


def begins_anywhere(known):
    """The search goes in steps of a degree, and one of them may end right behind the edge of the field. The slow passes have to begin and end well clear of it all the same: a pass that begins on
    the edge does not see it."""
    arm, board, hand, asks, its = rests(0, known)
    no, places, ends, middle = asks("switch on"), [], [], by_hand.magnet_marks.middle

    def looks(samples, *about):
        ends.extend((samples[0][1], samples[-1][1]))
        return middle(samples, *about)
    by_hand.magnet_marks.middle = looks
    begins = np.arange(-4.4, 4.45, 0.55)
    for beside in begins:
        no = no or asks("move", joint="J1", to=its["J1"].stands + beside)

        def steps():
            places.append((yield from hand._finds_mark("J1", known["J1"]["wide"], by_hand.MAGNET["wide"][1], known["J1"]["rests"]))[0])
        hand.done, hand.failed, hand.says, hand._steps = False, "", "looking for the mark", steps()
        until(arm, lambda: hand.done or hand.failed, 60.0)
        no = no or hand.failed and f"from {beside:.2f} degrees beside it: {hand.failed}"
    by_hand.magnet_marks.middle = middle
    apart, clear = np.ptp(places) if places else 9.0, by_hand.MAGNET["edge"] - max(ends, default=99.0)
    say(not no and len(places) == len(begins) and apart < 0.05 and clear > 10.0,
        f"begun at {len(places)} places round its mark, the base finds it each time, {apart:.3f} degrees apart at most, and each slow pass begins and ends {clear:.0f} mT clear of the edge{'; ' + no if no else ''}")


def how_far(known):
    """Each joint, with sensors and motors as bad as they are assumed to be, and the sensor's rest learnt."""
    chance, sees, blind, none = np.random.default_rng(5), [], [], []
    arm = SimpleNamespace(data=SimpleNamespace(qpos=np.zeros(6)))
    marks = by_hand.magnet_marks.MagnetMarks()
    for k in range(300):
        for name, at in MARK.items():
            its = magnets.Magnet(arm, at, 1000 + k)
            def felt(beside):
                arm.data.qpos[its.j] = np.radians(its.stands + beside)
                return its.reads()
            marks.learns(name, its.stands, at["edges"], felt(by_hand.MAGNET["away"]))
            field = lambda beside: marks.field(name, felt(beside)) >= by_hand.MAGNET["seen"]
            its.stray = chance.uniform(-1, 1, 2) * magnets._sum().STRAY / np.sqrt(2)
            sees.append(field(by_hand.MAGNET["near"]) and field(-by_hand.MAGNET["near"]))
            blind.append(field(7.0) or field(-7.0))
            its.there = False
            none.append(any(field(b) for b in np.linspace(-9, 9, 25)))
    drawn = {name: 2 * float(np.interp(-by_hand.MAGNET["edge"], -magnets._field(name)[1], magnets._field(name)[0])) for name in MARK}
    say(all(abs(drawn[name] - at["edges"]) < 0.15 for name, at in MARK.items()), f"the field of each mark is as wide as arm/buses.toml has it: {', '.join(f'{name} {wide:.1f}' for name, wide in drawn.items())} degrees")
    say(all(sees) and not any(blind) and not any(none), f"in {len(sees)} joints with other magnets, sensors and motors each sees its mark from {by_hand.MAGNET['near']:g} degrees away ({np.mean(sees):.0%}), none "
        f"from 7 ({np.mean(blind):.0%}), and none takes its motor's field for a magnet that is lost ({np.mean(none):.0%})")


def does_not(known):
    """Whatever is wrong, it says what, the arm stands on its brakes, and the pin is left."""
    arm, board, hand, asks, its, no = swapped("J3", known, 30.0, 1.0)
    ends = lambda: (asks("find zeros"), limits.standing(arm) and "J3" in board.link.doubts)
    before = arm.angles()
    board.link.marks.known = {}
    unlearnt = ends()
    still = np.abs(arm.angles() - before).max() < 0.05
    board.link.marks.known = known
    its["J3"].wire = False
    dead = ends()
    its["J3"].wire, its["J3"].there = True, False
    lost = ends()
    say(not no and "never learnt" in unlearnt[0] and still and "wire is off" in dead[0] and "has not seen its magnet mark" in lost[0] and unlearnt[1] and dead[1] and lost[1],
        f"it does not begin with a mark it never learnt. With its sensor's wire off: {dead[0]}. With the magnet gone: {lost[0]}")
    its["J3"].there, its["J3"].gain = True, its["J3"].gain * 0.35
    weak = ends()
    say(weak[0] and weak[1], f"a magnet with a third of its field left: {weak[0]}")
    its["J3"].gain /= 0.35
    meanwhile(arm, 4, spare=True)
    two = ends()
    say("J5" in two[0] and "zero pin" in two[0] and two[1], f"with the wrist's joint another one as well: {two[0]}")


def only_for_another(known):
    arm, board, hand, asks, its = rests(2, known)
    no = asks("set up")
    none = asks("find zeros")
    asks("ask for pin", joint="J3")
    asked = asks("find zeros")
    no = no or limits.pin_in(asks, "J3") if abs(arm.angles()[2]) < 0.1 else no or asks("switch on weak", tool_is_off=True) or limits.to_the_pin(arm, asks, 2)[1] or asks("stop") or limits.pin_in(asks, "J3")
    forgot, no = [name for name in MARK if name not in board.link.marks.known], no or asks("switch on")
    early = asks("learn marks")
    board.link.first_zeros.fine("J3")                           # the touch probe has set it fine since (sim/fine_check.py)
    began, no = arm.clock.now, no or asks("learn marks")
    say(not no and "none has" in none and "does not count for J3" in asked and "first zero" in early and forgot == ["J3"] and set(board.link.marks.known) == set(MARK), "a good elbow needs no mark. One whose pin somebody has asked for gets the pin, as a link may have been changed. "
        f"Its mark is forgotten with that, and learnt again, once the touch probe has set its zero fine, in {arm.clock.now - began:.0f} s{'; ' + no if no else ''}")


def wrong_zero(known):
    """Its pin was not in all the way."""
    arm, board, hand, asks, its = rests(2, zero=2.5)
    no = asks("switch on") or asks("learn marks")
    say("Either its zero is wrong" in no and "J3" not in board.link.marks.known, f"an elbow whose zero is 2.5 degrees off: {no}")


def no_limits(known):
    """The base's own count puts its pin 15 degrees past its limit."""
    arm, board, hand, asks = person_at(0.0, np.array([-30.0, -60.0, 90.0, 0.0, 40.0, 0.0]), 0)
    asks = patient(arm, hand)
    no = asks("set up")
    meanwhile(arm, 0, zero=170.0, spare=True)
    no = no or asks("set up") or asks("switch on weak", tool_is_off=True)
    its = hand.state()["joints"]
    moves, went = limits.to_the_pin(arm, asks, 0)
    says = hand._is_at()
    say(not no and not went and its["J1"]["to"] is None and its["J3"]["to"] is not None and abs(arm.angles()[0]) < 0.1,
        f"a base that counts 170 degrees beside the truth gets to its pin, at {says[0]:.0f} by its own count, and its limit at {planner.LIMITS[0][1]:.0f} does not hold it{'; ' + (no or went) if no or went else ''}")
    path = planner.way(says, says + [0, 0, 0, 0, 110.0 - says[4], 0], 0.05)
    board.link.run(by_hand.links.Path_(planner.pulses(path)))
    until(arm, lambda: not board.link.running, 60.0)
    held = arm.angles()[4]
    say("limit" in str(board.link.refused) and held < planner.LIMITS[4][1] + 0.1, f"its limits are gone and no other joint's: J5, sent to 110, is refused and stands at {held:.0f}")
    asks("stop")
    asks("set up")
    link = board.link
    link._ask("switch on weak")                                         # without a word to the watch
    until(arm, lambda: board.state == "on", 3.0)
    here = hand._is_at()
    link.run(by_hand.links.Path_(planner.pulses(planner.way(here, here + [5.0, 0, 0, 0, 0, 0], 0.05))))
    until(arm, lambda: board.state != "on", 5.0)
    arm.clock.run(0.3)
    say(board.state != "on" and "limit" in board.why, f"when the watch has heard of no such joint, it shuts the gates: {board.why}")


FINDS = [("J1", 170.0, 4.5, True), ("J1", -70.0, -4.5, True), ("J2", 25.0, -4.5, True), ("J2", -60.0, 4.5, True), ("J3", -140.0, 4.5, True), ("J3", 33.0, -4.5, True), ("J3", 5.0, 0.0, True),
         ("J3", 25.0, 3.0, False), ("J2", 20.0, 3.0, False)]
OTHERS = (how_often, first_zero_only, begins_anywhere, how_far, does_not, only_for_another, wrong_zero, no_limits)


def run(k, known):
    said.clear()
    if k < len(FINDS):
        finds(*FINDS[k], known)
    else:
        OTHERS[k - len(FINDS)](known)
    return list(said)


def first():
    said.clear()
    return learns(None), list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    named = [*(f"finds_{name}" for name, *_ in FINDS), *(check.__name__ for check in OTHERS)]
    wanted = [k for k, name in enumerate(named) if name in (sys.argv[1:] or named)]
    with side_by_side(6) as pool:
        known, lines = pool.submit(first).result()
        jobs = [pool.submit(run, k, known) for k in sorted(wanted, key=lambda k: "J2" not in named[k])] if len(known) == len(MARK) else []
        for job in [None, *jobs]:
            for good, line in job.result() if job else lines:
                said.append((good, line))
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    bad = not jobs or any(not good for good, _ in said)
    print("Verdict:", "FAIL" if bad else "pass")
    return int(bad)


if __name__ == "__main__":
    traced.run(main)
