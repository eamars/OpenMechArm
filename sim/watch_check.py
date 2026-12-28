"""Does the watch stop an arm whose leader is alive but wrong, does it find broken gates and a join between the board's two sides, and does it leave a good arm alone?

Run:  python sim/watch_check.py        one line for each check; about a minute

The leader, the watch and the computer are their own programs (Firmware/control, Software/link.py), the arm is the simulator's, on simulated joints. All six
joints swing when something goes wrong. A leader that is wrong is made by changing its frames on their way to the lines. What the watch goes by, and why it is
built like this: docs/developments_plans/ADR-003-who_controls_what.
"""

from __future__ import annotations

import struct
import sys

import numpy as np

from bus_arm import Arm, arm_model
from bus_check import HOME, PULSES, ready, standing, swing, until
from can_bus import Frame
from eyou_joint import BITES
import traced
from control_board import Board, Swing, build
import own_boards
from workers import side_by_side

ON = 0x0F
WHEN = (0.9, 1.3, 1.7, 2.2, 2.6, 3.1, 3.7, 4.4)      # s into the swing
RUNS_AWAY = [("runs away", j, way) for j in range(6) for way in (-1, 1)]
FAULTS = [*RUNS_AWAY, *(("jumps", j, 1) for j in (0, 1, 3)), ("goes on", 3, 0)]
IN_TIME = 0.75                                        # s until all six stand
AT_ONCE = 0.42                                        # the same when the watch notices in a few cycles: a joint waits 0.05 s for the heartbeat and slows down for 0.2, then the brake bites


def writes(board, joint, index, sub, value):
    """The leader changes a setting of a joint, which its firmware never does by itself."""
    about = board.about[joint]
    next(p for p in board.ports if p.line.name == about["line"]).send(Frame(0x600 + about["node"], struct.pack("<BHBi", 0x23, index, sub, value)))


def goes_wrong(board, what, joint=None, way=0):
    """From now on the leader is alive but wrong."""
    nodes, began, path = {j["node"]: k for k, j in enumerate(board.about)}, board.arm.clock.now, board.link.path
    stood = [j.target for j in board.tell().joint_is]
    at, target = board.link.report["reached"], list(stood)

    def along(n, k):
        """The path's own target for joint k at its point n."""
        return int(path.rows(max(0, n), 1)[0][k])

    def wrong(line, cob, data):
        if cob & 0x780 != 0x200:
            return data
        k, cycles = nodes[cob & 0x7F], round((board.arm.clock.now - began) / board.period)
        about, (word, aim) = board.about[k], struct.unpack("<Hi", data)
        if what == "runs away" and k == joint:
            target[k] += way * int(about["speed_limit"] / 360 * PULSES * board.period)
            word, aim = ON, target[k]
        elif what == "jumps" and k == joint:
            word, aim = ON, stood[k] + way * int(40 / 360 * PULSES)
        elif what in ("goes on", "does not stop"):              # as if nothing were wrong
            word, aim = ON, along(at + cycles, k)
        elif what == "hurries":
            aim = along(at + 2 * cycles, k)
        elif what == "goes back":
            aim = along(at - cycles, k)
        elif what == "leaves one standing" and k == joint or what == "leaves a line standing" and about["line"] == board.about[joint]["line"]:
            aim = stood[k]
        return struct.pack("<Hi", word, aim)
    board.wrong = wrong
    if what == "goes on":
        board.arm.joints[joint].fail("E123")


def watched(board, seconds=4.0, stops=False):
    """What comes of it: whether something is touched, how fast, when all stand, and what the watch says. stops = it is enough to know that something is touched."""
    arm, began = board.arm, board.arm.clock.now
    face, was, touched, stood = arm.model.site("tool_face").id, None, None, None
    arm.hit.clear()
    for _ in range(round(seconds / 0.001)):
        arm.clock.run(0.001)
        place = arm.data.site_xpos[face].copy()
        if arm.hit and touched is None:
            touched = (arm.clock.now - began, np.linalg.norm(place - was) * 1000 if was is not None else 0.0, " / ".join(sorted(arm.hit)[0]))
        if standing(arm):
            stood = arm.clock.now - began
            break
        if touched and stops:
            break
        was = place
    run_out = any(not j["limit"][0] + 1 < q < j["limit"][1] - 1 for j, q in zip(arm.about, arm.angles()))
    arm.clock.run(0.02)
    return {"run_out": run_out, "touched": touched, "stood": stood, "fell": any(m.fell for m in arm.motors), "says": board.why}


def good(r, within=IN_TIME):
    return bool(r["stood"]) and r["stood"] <= within and not (r["touched"] or r["fell"] or r["run_out"])


def swinging(when=1.7, **how):
    arm = Arm(start=HOME)
    board = Board(arm, **how)
    arm.power(48.0)
    arm.clock.run(2.2)
    assert board.set_up() and board.switch_on(), board.why
    board.follow(swing)
    arm.clock.run(when)
    return arm, board


def run(case):
    what, joint, way, when = case
    arm, board = swinging(when)
    goes_wrong(board, what, joint, way)
    return {"case": case, **watched(board)}


# ---- one line each
def told(name, r, says, within=IN_TIME):
    return good(r, within) and says in r["says"], f"{name}: " + (f"all six stand after {r['stood']:.2f} s" if r["stood"] else "THE ARM DOES NOT STAND") + (f", {r['touched'][2]} touched" if r["touched"] else "") + f"; {r['says']}"


def wrong_along_the_path():
    out = []
    for what, joint, name, says in (("hurries", None, "the leader takes the path twice as fast", "not on the path"), ("goes back", None, "it goes back along it", "not on the path"),
                                    ("leaves one standing", 1, "it leaves J2 standing", "not on the path"), ("leaves a line standing", 0, "it leaves the joints of one line standing", "not on the path")):
        arm, board = swinging()
        goes_wrong(board, what, joint)
        out.append(told(name, watched(board), says, AT_ONCE))
    arm, board = swinging()
    goes_wrong(board, "goes on", 3)
    out.append(told("J4 fails, and it goes on with the others", watched(board), "J4 has a fault"))
    arm, board = swinging()
    arm.joints[1].freeze()
    goes_wrong(board, "does not stop")
    until(arm, lambda: board.link.watch.report["state"] == 0)
    took = until(arm, lambda: all(m.how == "held" for k, m in enumerate(arm.motors) if k != 1))
    out.append((took < AT_ONCE and board.link.says["no"][board.link.watch.report["no"]] == "silent", f"J2's processor hangs, and it goes on with the others: the other five stand {took:.2f} s after the watch noticed; {board.why}"))
    arm, board = swinging()
    writes(board, 1, 0x2107, 0, 1)
    out.append(told("it changes one of J2's settings", watched(board), "changed"))
    arm, board = swinging()
    goes_wrong(board, "does not stop")
    board.stop()
    out.append(told("it is asked to stop, and goes on along the path", watched(board), "did not"))
    for name, spoil in (("the grip is let go, and the leader goes on along the path", lambda: goes_wrong(board, "does not stop")),
                        ("the same, as both signals stick at its pins", lambda: arm.box.stuck.update({("leader", 0): True, ("leader", 1): True}))):
        arm, board = swinging()
        spoil()
        arm.box.lets_go()
        out.append(told(name, watched(board), "did not", arm.box.EARLIEST + BITES))
    for j, way in ((0, 1.0), (1, -1.0)):                        # the shoulder has only its low torque back there, and is held to its limit all the same, as gravity bears out where it stands
        arm, board, _ = ready()
        board.switch_on()
        board.follow(lambda t: HOME + way * np.eye(6)[j] * 0.8 * board.about[j]["speed_limit"] * max(0.0, t - 0.2))
        until(arm, lambda: board.refused, 5.0)
        goes_wrong(board, "does not stop")
        limit, r = board.about[j]["limit"][way > 0], watched(board)
        out.append((r["stood"] and way * (arm.angles()[j] - limit) < 5.0 and f"J{j + 1} was sent past" in r["says"],
                    f"the path runs past J{j + 1}'s limit, and the leader takes it all the same: stands at {arm.angles()[j]:.1f} degrees, the limit is {limit:.0f}; {r['says']}"))
    arm, board = swinging()
    arm.joints[2].od[0x2301, 0] = 0
    out.append(told("J3 stands still by itself and says all is well", watched(board), "J3 is not where it is sent", 1.5))
    return out


def wrong_when_switched_on():
    out = []
    for name, says in (("switched on, J3 is sent 5 degrees away", "J3 was to be switched on with a target"), ("J3 has been told not to watch the heartbeat", "nobody has seen"),
                       ("J3 has started anew since it was set up", "nobody has seen")):
        arm, board, _ = ready()
        node = board.about[2]["node"]
        if "5 degrees" in name:
            board.wrong = lambda line, cob, data: struct.pack("<Hi", *(lambda w, t: (w, t + round(5 / 360 * PULSES)))(*struct.unpack("<Hi", data))) if cob == 0x200 + node else data
        elif "told" in name:
            writes(board, 2, 0x1016, 1, 0)
        else:
            arm.joints[2]._say(0x700 + node, bytes(1))
        arm.clock.run(0.01)
        before = arm.angles()
        on = board.switch_on()
        arm.clock.run(1.0)
        furthest = np.abs(arm.angles() - before).max()
        stays = [j.state for j in arm.joints].count("enabled")
        out.append((not on and not stays and says in board.why and furthest < 0.05, f"{name}: the arm has moved {furthest:.2f} degrees, {stays} of the joints are on; {board.why}"))
    arm, board = swinging()
    goes_wrong(board, "runs away", 0, 1)
    until(arm, lambda: standing(arm))
    board.wrong = None
    for _ in range(3):
        board.firmware.control_set_up()
        arm.clock.run(1.0)
        board.firmware.control_switch_on(False)
        arm.clock.run(1.0)
    out.append((standing(arm), f"the wrong leader sets the joints up and switches them on again, by itself: {'they stay on their brakes' if standing(arm) else 'THEY COME ON'}"))
    good_again = board.set_up() and board.switch_on()
    out.append((good_again, f"set up again on purpose, the leader being right again, the arm goes on{': ' + board.why if board.why else ''}"))
    arm, board, _ = ready()
    its = arm.joints[2]
    was = its.pulses()
    board.firmware.control_zero(2)                              # what only a person may ask for, the leader does by itself
    arm.clock.run(5.0)
    out.append((abs(its.pulses() - was) < 100 and not its.saved and "J3 was told to take another zero" in board.why,
                f"the leader has J3 take where it stands for its zero, unasked: J3 says {its.pulses() / PULSES * 360:.1f} degrees as before; {board.why}"))
    return out


def broken_gates():
    arm, board, _ = ready()
    board.link.watch.ask("set up")
    until(arm, lambda: board.link.watch.answer)
    out = [(board.link.watch.answer == "not now", "asked to say yes without the gates having been tried, the watch does not")]
    for what, says in (("watch's no", "let something through"), ("leader's no", "let something through"), ("CAN A", "let something through"), ("CAN B", "let something through"), ("never opens", "are shut")):
        arm = Arm(start=HOME)
        board = Board(arm)
        board.watch.broken.add(what)
        arm.power(48.0)
        arm.clock.run(2.2)
        up = board.set_up()
        on = board.switch_on()
        name = {"watch's no": "the watch's no is not heard any more", "leader's no": "the leader's no is not heard any more", "never opens": "the gates do not open"}.get(what, f"{what}'s gate lets everything through")
        out.append((not up and not on and standing(arm) and says in board.why, f"{name}: found at the start, the arm stays off; {board.why}"))
    arm, board = swinging()
    board.watch.broken.add("never opens")
    out.append(told("the gates shut by themselves while the arm moves", watched(board), "did not shut them"))
    return out


def broken_watch():
    out = []
    arm, board = swinging()
    board.watch.alive = False
    out.append(told("the watch hangs", watched(board), ""))
    arm.clock.run(1.0)
    out.append((board.why == "the watch does not answer any more" and not board.set_up() and standing(arm), f"without it the arm cannot be set up; {board.why}"))
    arm, board = swinging()
    board.watch.restart()
    out.append(told("the watch starts anew", watched(board), ""))
    no, says = not board.set_up(), board.link.box_words
    arm.box.again()
    out.append((no and "emergency stop" in says and board.set_up() and board.switch_on(), f"once it has seen the emergency stop work, the arm can be set up and goes on{': ' + board.why if board.why else ''}"))
    arm, board = swinging()
    board.link.heard_watch, board.link.watch._send = lambda data: None, lambda data: None
    arm.clock.run(1.5)
    out.append((board.state == "on" and not board.tell().moves and "does not answer" in board.why, f"its cable to the computer is pulled: the arm slows down on its path, stands and holds; {board.why}"))
    return out


def two_sides():
    """Something earthed on the computer, or a camera's wire rubbed through, joins the control side to the arm."""
    out = []
    for name, spoil, says in (("the sides are joined before the start", lambda w: setattr(w, "joined", 0.0), "joined to the metal"), ("joined by a poor contact of 5 MOhm", lambda w: setattr(w, "joined", 5e6), "joined to the metal"),
                              ("the part that reads it is dead", lambda w: w.broken.add("follower"), "joined to the metal"), ("the test's relay is stuck", lambda w: w.broken.add("relay stuck"), "joined to the metal"),
                              ("it closes and does not open again", lambda w: w.broken.add("relay sticks"), "joined to the metal"),
                              ("the test's relay does not close", lambda w: w.broken.add("relay"), "nobody can tell")):
        arm = Arm(start=HOME)
        board = Board(arm)
        spoil(board.watch)
        board.watch.restart()                                   # it has power for the first time with this
        arm.power(48.0)
        arm.clock.run(2.2)
        up, said = board.set_up(), board.why
        out.append((not up and not board.switch_on() and standing(arm) and says in said, f"{name}: the arm stays off; {said}"))
        if board.watch.joined == 0.0:
            arm.clock.run(1.0)
            board.watch.joined = None
            arm.clock.run(12.0)
            out.append((standing(arm) and board.state == "asleep", f"it is found and taken away: nothing starts by itself; {board.why}"))
            began = arm.clock.now
            out.append((board.set_up() and board.switch_on() and not board.why, f"set up on purpose, the arm goes on, {arm.clock.now - began:.0f} s later{'; ' + board.why if board.why else ''}"))
    for name, heeds, for_good in (("the sides are joined while the arm moves", True, True), ("the same, only for six seconds", True, False), ("the same, and the computer sends the path all the same", False, True)):
        arm, board = swinging()
        if not heeds:
            board.restart_computer()
            arm.clock.run(0.02)
            board.link.__class__ = type("Deaf", (type(board.link),), {"sides": "apart"})
            board.link.run(Swing(swing, None, board.period, PULSES, True), number=board.link.report["path"])
        board.watch.joined = 0.0
        seen = until(arm, lambda: board.link.says["sides"][board.link.watch.report["sides"]] == "joined", 8.0)
        slows = until(arm, lambda: not board.tell().moves, 1.0)
        holds, said = board.state == "on" and not standing(arm) and (not board.tell().moves) == heeds, board.why
        if not for_good:
            board.watch.joined = None
        braked = slows + until(arm, lambda: standing(arm), 15.0)
        fine = holds and seen < 7.6 and 9.9 < braked < 11 and not arm.hit and not any(m.fell for m in arm.motors) and (not heeds or "joined to the metal" in said)
        out.append((fine, f"{name}: noticed after {seen:.1f} s, " + (f"the arm stands on its path {slows:.2f} s later and holds, " if heeds else "the arm moves on, ") + f"and is on its brakes after {braked:.1f} s; {board.why}"))
    return out


def calm():
    """Nothing is wrong with the arm: the watch has to be quiet."""
    out = []

    def bursts(line, clock):
        """Now and then nothing gets through for 4 ms, beginning on the beat, so that the leader leaves out a round or two. With 5 on the beat a joint's fourth answer may come late, and that counts as silent."""
        chance = np.random.default_rng(4)
        line.disturb = lambda frame: clock.now % 0.7 < 0.004 or chance.random() < 0.01
    for runs, name in ((0.999, "slower"), (1.001, "faster")):
        arm, board, _ = ready()
        board.watch.runs, board.watch.hum = runs, 0.5
        board.switch_on()
        rng = np.random.default_rng(3)

        def spoils(data):
            return b"" if rng.random() < 0.01 else data
        board.spoils = spoils
        for line in arm.lines.values():
            bursts(line, arm.clock)
        board.follow(swing)
        arm.clock.run(20.0)
        moves, watch, left_out = board.tell().moves, board.link.watch.report["state"], board.tell().left_out
        out.append((board.state == "on" and moves and watch == 2, f"20 s of swinging, one frame and one message in a hundred lost, now and then all of them for 4 ms ({left_out} rounds left out), half a volt of the mains' hum between the sides, the watch's clock 0.1 % {name}: it says nothing{'; ' + board.why if board.why else ''}"))
    board.computer = False
    arm.clock.run(1.5)
    stood = not board.tell().moves
    board.computer = True
    arm.clock.run(1.0)
    out.append((stood and board.tell().moves and board.state == "on" and not board.why, f"the computer goes away for a while and comes back: the arm stands on its path and goes on, the watch says nothing{'; ' + board.why if board.why else ''}"))
    return out


def the_clamp():
    """The board at the arm's foot that burns off what the joints send back when the power box's module is dead. Nobody would notice that it is dead as well: so it is tried before each start."""
    out = []

    def say(good, line):
        out.append((good, line))

    def fresh():
        arm = Arm(start=HOME)
        board = Board(arm)
        arm.power(48.0)
        arm.clock.run(2.2)
        assert board.set_up(), board.why
        return arm, board, board.own.clamp
    arm, board, clamp = fresh()
    began = arm.clock.now
    first = board.switch_on() and clamp.pushes == 1
    took = arm.clock.now - began
    board.follow(swing)
    arm.clock.run(1.0)
    clamp.how = "dead"
    arm.clock.run(1.0)
    goes = board.state == "on" and board.tell().moves
    board.stop()
    until(arm, lambda: board.state == "stopped")
    again = board.set_up() and not board.switch_on() and clamp.pushes == 2 and board.state == "ready"
    say(first and goes, f"it is tried once before the drives go on, which takes {took:.1f} s in all. It dies while the arm moves, and the arm goes on")
    say(again and "did not answer its trial" in board.why, f"the next start: the drives stay off; {board.why}")
    clamp.how = "well"
    arm.clock.run(0.3)
    say(board.switch_on() and board.state == "on" and not board.why, "its fuse is changed: the arm switches on")
    arm, board, clamp = fresh()
    clamp.how = "stuck on"
    off = not board.switch_on() and board.state == "ready"
    words = board.why
    arm.clock.run(clamp.FUSE)
    later = not board.switch_on()
    say(off and "stuck on" in words and later and "did not answer" in board.why, f"it does not let go any more: {words}. Its fuse has opened a moment later, and then it does not answer")
    for earlier in (0, 1):
        arm, board, clamp = fresh()
        if earlier:
            assert board.switch_on(), board.why
            board.stop()
            until(arm, lambda: board.state == "stopped")
            assert board.set_up(), board.why
        board.link.leader.ask("switch on")
        arm.clock.run(1.0)
        say(not any(m.how == "driven" for m in arm.motors) and "before the clamp" in board.why and clamp.pushes == earlier, f"a leader that switches on without that{', though it was tried at the start before' * earlier}: {board.why}")
    arm, board, clamp = fresh()
    board.own.all[0].alive = False
    arm.clock.run(1.0)
    say(board.switch_on() and "could not be tried" in board.link.look_at, f"the T board at the base is dead: the arm goes without it as without any other, and a person is told; {board.link.look_at}")
    arm, board, clamp = fresh()
    board.own.mount.put_on("gripper", ring=False)
    arm.clock.run(0.2)
    board.own.mount.ring = True
    arm.clock.run(0.2)
    was, own_boards.TOOL = own_boards.TOOL, 2.6
    good = board.ask("tool power", [1]) and until(arm, lambda: board.link.tool["state"] == "on", 3.0) < 3.0
    arm.clock.run(0.5)
    amps, good = board.link.boards["T board at J1"]["amps"] / 100, board.switch_on() and good
    own_boards.TOOL = was
    say(good and amps > 3.0, f"a tool takes all it may meanwhile, {amps:.1f} A at the base: that is not taken for a clamp that is stuck on{'' if good else '; ' + board.why}")
    return out


CHECKS = (the_clamp, calm, two_sides, broken_gates, broken_watch, wrong_when_switched_on, wrong_along_the_path)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)

    def say(fine, line):
        nonlocal bad
        bad += not fine
        print(("pass  " if fine else "FAIL  ") + line, flush=True)
    with side_by_side(6) as pool:
        rows = pool.map(run, [(*f, when) for f in FAULTS for when in WHEN], chunksize=4)
        for lines in [pool.submit(check) for check in CHECKS]:
            for fine, line in lines.result():
                say(fine, line)
        rows = list(rows)
    for kind, name in (("runs away", "the leader sends one joint away at full speed, each joint, both ways"), ("jumps", "it sends one joint 40 degrees away at once"), ("goes on", "J4 fails, and it goes on with the others")):
        its = [r for r in rows if r["case"][0] == kind]
        fine = [r for r in its if good(r)]
        stood = [r["stood"] for r in its if r["stood"]]
        say(len(fine) == len(its), f"{name}, at {len(WHEN)} moments of the swing: {len(fine)} of {len(its)} stand, after {max(stood, default=0):.2f} s at most, and nothing is touched"
            + "".join(f"\n        {r}" for r in its if r not in fine))
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
