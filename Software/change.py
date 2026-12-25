"""The arm changes its tool by itself, at the holders round its base (docs/mechanics.md, "Changing tools").

    change = Change(link, "hotend")     at any time while the arm is on and stands. None = it only puts away what is on
    change.tick()                       every few milliseconds, after link.tick()
    change.says                         what goes on, in words
    change.done, change.failed          at its end: done, or why not, for a person. What was begun has been undone then as far as it could be, and `failed` says how the arm stands

Where the holders stand, how fast and how high the arm goes there: sim/apps/tool_change.toml and CAD/dims.py, as mechanics keeps them. What only the board can see to, it
does: the ring may be open at a holder and nowhere else, J6 has the lock ring's torque only there and only until another joint moves, and a tool that hangs on the flange
with its ring open is not carried away (Firmware/control/core/control.h).

The ways between the holders and the rest pose are tried first, as every path is (planner.py). At the holder nothing can be: there the arm is meant to touch. It goes slowly
there, and looks after each step whether what should be so is so.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np
from scipy.interpolate import CubicSpline

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import dims  # noqa: E402
import link as links  # noqa: E402
import model as arm_model  # noqa: E402
import planner  # noqa: E402
import tool_change  # noqa: E402
from tool_change import ARM, MOVE, REST_DEG, TIP, TOOLS, Motion  # noqa: E402

J6 = 5
TURN, PLAY = dims.MOUNT_TURN, tool_change.play()        # degrees of the ring from open to locked; and of J6 until a lever end has reached its stud
EARLY, LATE = 2.0, 5.0          # degrees the ring's end may come earlier and later than as drawn: a holder stands up to 0.8 askew and 1 mm off, and all of it gives
NEXT, LOOK = 15.0, 3.0          # mm over a waiting tool: down to here the arm goes fast, and from here on it feels for the tool; and so far up it looks whether the tool stayed
FEELS, BESIDE = 8.0, 1.5        # mm/s as it feels for the tool, and how far above and below its place it may be: a holder stands up to 1 mm off
WIRE = 0.9                      # mm before the tool sits, the pin that tells of it touches (Hardware/boards/contact-block)
PRESS = 0.2                     # mm the flange goes further than that, so that the balls lie in their seats before J6 turns
SOON, POWER = 0.5, 3.0          # s until the board has seen what has changed at the mount; until a tool has its 24 V and has said who it is
STILL = 3.0                     # s without an answer, or without the arm going on along its path: something is wrong
FITTED = {"hotend": ("hotend",), "gripper": ("gripper",), "touch probe": ("tool plate",)}      # what the arm carries with it, for the torques


class Stuck(Exception):
    """The change ends here. Its words are for a person."""


class Room(planner.Scene):
    """The arm among the holders, for planner.tried(): with this tool on, or with it in its holder."""

    def __init__(self, tool, on):
        super().__init__(fitted=FITTED[tool] if on else ())                            # its model has the weights
        kind = TOOLS.index(tool)
        self.on, self.ring = (kind, 0.0) if on else (0, -TURN)
        self.room, self.there = tool_change.scene(skin="off", tools=(tool,) if tool == "gripper" else tool_change.PRINTING, plate=tool != "gripper")
        self.room.geom_margin[:] = planner.NEAR / 1000
        of = self.room.body_rootid[self.room.geom_bodyid]
        self.arm, self.tool = of == self.room.body("link1").id, (of == self.room.body(tool).id) & on

    def blocker(self, radians):
        m, d = self.room, self.there
        tool_change.place(m, d, np.degrees(radians), self.on, self.ring)
        mujoco.mj_collision(m, d)
        matters = lambda g: (self.arm[g].any() or self.tool[g].any()) and not self.tool[g].all()        # what stands does not come nearer to what stands, nor a tool to itself
        near = min((c for c in d.contact[: d.ncon] if c.dist < planner.NEAR / 1000 and matters(c.geom)), key=lambda c: c.dist, default=None)
        return None if near is None else " / ".join(sorted(arm_model.thing(m.geom(g).name) for g in near.geom))


def height(degrees):
    """mm over the bench: the tool face."""
    return ARM.fk(np.radians(degrees))[2, 3]


def every_cycle(motion):
    """A motion's rows as the board wants them, one for each of its cycles."""
    rows = np.array(motion.rows)
    if len(rows) < 3:
        return rows
    at = np.arange(len(rows)) * tool_change.DT
    cycles = np.minimum(np.arange(int(np.ceil(at[-1] / planner.PERIOD)) + 1) * planner.PERIOD, at[-1])
    return CubicSpline(at, rows, bc_type="clamped")(cycles)


class Change:
    def __init__(self, link, wants):
        self.link, self.wants, self.says, self.done, self.failed, self._rooms = link, wants, "", False, "", {}
        self._steps, self._at = self._whole(), None             # _at: the tool at whose holder the arm stands, once it touches there

    def tick(self):
        if self.done or self.failed or self.link.report is None:
            return
        try:
            if self.link.state == "gone":
                raise Stuck(f"{self.link.why}, while {self.says or 'nothing was begun'}. Nobody knows how the arm stands. {self._to_be_led_out if self._at else ''}".strip())
            if self.link.state != "on":
                raise Stuck(f"the arm has stopped while {self.says or 'nothing was begun'}: {self.link.why or self.link.state}. {self._to_be_led_out if self._at else ''}Look how the tool sits before the "
                            "arm is set up again")
            next(self._steps)
        except StopIteration:
            self.done, self.says = True, "done"
        except Stuck as why:
            self.failed = self.says = str(why)

    # ---- one thing at a time
    state = property(lambda self: self.link.tool["state"] if self.link.tool else "unseen")
    name = property(lambda self: self.link.tool["name"] if self.link.tool else None)

    def _about(self, tool):
        return next(t for t in self.link.text["tool"] if t["name"] == tool)

    def _until(self, so, seconds):
        began = self.link.now
        while not so() and self.link.now - began < seconds:
            yield
        return so()

    def _ask(self, what, *value):
        self.link.ask(what, value)
        yield from self._answer(what)

    def _answer(self, what):
        yield from self._until(lambda: self.link.answer is not None, STILL)
        if self.link.answer != "done":
            raise Stuck(f'the board does not do "{what}": {self.link.answer or "no answer"}{self._stands_there}')

    _to_be_led_out = property(lambda self: f"It stands at the {self._at}'s holder, and somebody has to lead it out. ")
    _stands_there = property(lambda self: f". The arm stands at the {self._at}'s holder, and somebody has to lead it out" if self._at else "")

    def _plan_for(self, tool):
        self.link.plan_for(tool, TIP[TOOLS.index(tool)][:3, 3] if tool else (0.0, 0.0, 0.0))
        yield from self._answer("tool")

    def _stands(self):
        return np.array(self.link.report["target"]) / links.PULSES * 360

    def _is_at(self):
        return np.array(self.link.report["angle"]) / links.PULSES * 360

    def _go(self, motion, until="nothing"):
        """Slowly, at a holder: nobody has tried it."""
        yield from self._run(links.Path_(planner.pulses(every_cycle(motion)), until=until))

    def _travel(self, motion, tool, on):
        """Where nothing may be touched: tried first."""
        room = self._rooms.get((tool, on)) or self._rooms.setdefault((tool, on), Room(tool, on))
        verdict = planner.tried(every_cycle(motion), room, stands=self._stands())
        if not verdict.ok:
            raise Stuck(f"finds no way {self.says}: {verdict.words}")
        yield from self._run(verdict.path)

    def _run(self, path):
        self.link.run(path)
        how, since = None, self.link.now
        while self.link.running:
            goes = (self.link.report["path"], self.link.report["reached"], self.link.report["moves"])
            how, since = goes, self.link.now if goes != how or goes[2] else since
            if self.link.now - since > STILL:
                self.link.running = False                       # nothing more is sent of it
                raise Stuck(f"the arm does not go on {self.says}{self._stands_there}")
            yield
        if self.link.refused:
            raise Stuck(f"the board refuses the path {self.says}: {self.link.refused}{self._stands_there}")

    # ---- the ring
    def _turn(self, way, back=False):
        """J6 turns the flange against the ring until it feels the ring's end: way = 1 opens it, -1 shuts it. Says how far it was from self._began, or None when no end came.
        back: from wherever it got stuck to where it began."""
        if back:                                                # it may still press, and would feel an end at once
            easy = self._stands()
            easy[J6] += way * PLAY + self._is_at()[J6] - easy[J6]
            yield from self._go(Motion(self._stands(), 0).joints(easy))
        begins = self._stands()
        to = begins.copy()
        to[J6] = self._began + way * (2 * PLAY + LATE + (0 if back else TURN))
        yield from self._go(Motion(begins, 0).joints(to, seconds=1.875 * abs(to[J6] - begins[J6]) / MOVE["ring"]), until="ring")
        return None if self.link.touched is None else way * (self.link.touched[J6] - self._began)

    def _free(self, at, way):
        """J6 to where the ring's lever ends stand free between the studs; then it is weak again, before any other joint moves. On its way it goes by there as far as the ends
        have air: so the studs on the other side push the ring back to the middle, wherever this holder stands. At its end it would have lost a third of its air, and next
        time a lever end could come down on a stud. way = the one J6 turned."""
        for by in (-way * PLAY, 0.0):
            to = self._stands()
            to[J6] = at + by
            yield from self._go(Motion(self._stands(), 0).joints(to, seconds=1.875 * abs(to[J6] - self._stands()[J6]) / MOVE["ring"]))
        yield from self._ask("lock torque", 0)

    def _lock(self, way, tool):
        """Opens or shuts the ring, or leaves it as it was and says why not: "" when all is well."""
        self._began = self._stands()[J6]
        yield from self._ask("lock torque", 1)
        turned = yield from self._turn(way)
        good = lambda: tool_shut() if way < 0 else self.state in ("loose", "none", "doubt")
        tool_shut = lambda: self.state in ("off", "coming", "silent", "on") and self.name == tool
        if turned is not None and turned > TURN - EARLY + (PLAY if way > 0 else 0.0) and (yield from self._until(good, SOON)):
            yield from self._free(self._began + way * TURN, way)
            return ""
        why = "its lock ring turned, and no end of its way was felt" if turned is None else f"its lock ring stopped after {max(turned - PLAY, 0):.0f} of {TURN:.0f} degrees" if turned <= TURN - EARLY + (PLAY if way > 0 else 0.0) \
            else f"its lock ring turned all the way, but {self.link.tool_words}"
        self.says = f"turning the {tool}'s lock ring back"
        turned = yield from self._turn(-way, back=True)
        if turned is None or turned < -EARLY:
            raise Stuck(f"the {tool}: {why}, and it does not turn back either. The arm holds it in its holder. Hold the tool, and turn the ring by hand")
        yield from self._free(self._began, -way)
        return why

    # ---- the change
    def _whole(self):
        if self.state in ("unseen", "loose", "metal", "doubt", "stranger", "other") or self.link.tool["power"] == "unsafe":
            raise Stuck(self.link.tool_words)
        if self.name and self.name == self.wants:               # a change that was cut off may have left it so: at its holder, or without power
            yield from self._power(self.name)
            near = Room(self.name, True).blocker(np.radians(self._is_at()))
            if near:
                raise Stuck(f"the {self.name} is on, but the arm stands too near to go anywhere: {near}. Somebody has to lead it out")
            return
        if self.name:
            yield from self._put_back(self.name)
        if self.wants:
            yield from self._fetch(self.wants)

    def _to_rest(self, tool, on, motion=None):
        self.says = "going to the rest pose"
        motion = motion or Motion(self._stands(), TOOLS.index(tool) if on else 0)
        yield from self._travel(motion.joints(REST_DEG), tool, on)

    def _is_cool(self, tool):
        """"" or why not."""
        most = self._about(tool).get("cool")
        if most is None:
            return ""
        yield from self._until(lambda: self.link.tool["nozzle"] is not None, SOON)
        its = self.link.tool["nozzle"]
        if self.state != "on" or its is None:
            return f"nobody can tell how hot the {tool} is, as {self.link.tool_words}{' and its sensor gives nothing' if self.state == 'on' else ''}. It is not taken off: its fan stops with it"
        if its > most:
            return f"the {tool} has {its:.0f} °C. It is not taken off above {most:.0f}, as its fan stops with it"
        return ""

    def _put_back(self, tool):
        kind, into = TOOLS.index(tool), tool_change.into(TOOLS.index(tool))
        hot = yield from self._is_cool(tool)
        if hot:
            raise Stuck(hot)
        yield from self._plan_for(tool)
        yield from self._to_rest(tool, True)
        self.says = f"taking the {tool} to its holder"
        before = tool_change.held(tool)
        self._sits = before[2, 3]                               # mm over the bench: the tool face when the tool lies on its recess's floor
        before[:3, 3] += [0, 0, MOVE["lift"]] - MOVE["draw"] * into
        yield from self._travel(Motion(REST_DEG, kind).joints(np.degrees(tool_change.solve(before))), tool, True)
        self.says, self._at = f"putting the {tool} into its holder", tool
        yield from self._go(Motion(self._stands(), kind).line(MOVE["draw"] * into, MOVE["slide"]).line([0, 0, MOVE["drop"] - MOVE["lift"]], MOVE["seat"]))
        yield from self._ask("at holder", 1)
        why = (yield from self._is_cool(tool)) or (yield from self._let_go(tool))       # it may have got hotter on the way
        if why:
            yield from self._out(tool)
            raise Stuck(f"the {tool} is still on: {why}. The arm has it at the rest pose")
        yield from self._leave(tool)

    def _let_go(self, tool):
        """At the holder: the 24 V off, the ring open. "" or why not."""
        yield from self._ask("tool power", 0)
        if self._about(tool)["speaks"] and not (yield from self._until(lambda: self.state == "off", SOON)):
            raise Stuck(f"the {tool}'s 24 V do not go off: {self.link.tool_words}. The arm holds it in its holder")
        self.says = f"opening the {tool}'s lock ring"
        return (yield from self._lock(1, tool))

    def _leave(self, tool):
        """Up from a tool whose ring is open."""
        self.says = f"leaving the {tool} in its holder"
        yield from self._plan_for(None)
        yield from self._go(Motion(self._stands(), 0).line([0, 0, LOOK], MOVE["seat"]))
        if self.state == "doubt":
            yield from self._over(tool, NEXT - LOOK)
        if not (yield from self._until(lambda: self.state == "none", SOON)):
            yield from self._go(Motion(self._stands(), 0).line([0, 0, -LOOK], MOVE["seat"]))
            raise Stuck(f"the {tool} hangs on the flange though its lock ring is open: {self.link.tool_words}. The arm holds it over its holder. Take it off by hand")
        yield from self._up(tool)

    def _over(self, tool, up):
        """What tells of a tool cannot be believed any more: the board lets the arm out of the holder, and no further."""
        yield from self._go(Motion(self._stands(), 0).line([0, 0, up], MOVE["seat"]))
        self._at = None
        raise Stuck(f"{self.link.tool_words}. The arm stands over the {tool}'s holder. Look whether the tool lies in it")

    def _up(self, tool):
        """Away from a holder, without a tool."""
        yield from self._go(Motion(self._stands(), 0).line([0, 0, NEXT], MOVE["seat"]))
        self._at = None
        yield from self._ask("at holder", 0)
        yield from self._to_rest(tool, False, Motion(self._stands(), 0).line([0, 0, MOVE["above"] - NEXT], MOVE["free"]))

    def _down(self):
        """Onto a waiting tool until it is felt, and then so far that it sits. "" or what is wrong."""
        expected = height(self._stands()) - NEXT
        yield from self._go(Motion(self._stands(), 0).line([0, 0, -NEXT - BESIDE], FEELS), until="tool")
        if self.link.touched is None:
            return f"there is no {self.wants} in its holder: {self.link.tool_words}"
        self._sits = height(self.link.touched) - WIRE
        high = self._sits - expected
        felt = yield from self._until(lambda: self.state in ("loose", "doubt"), SOON)
        if self.state == "doubt":
            return self.link.tool_words
        if not felt:
            return f"something is in the way {high + WIRE:.0f} mm over the {self.wants}'s place, and no tool is felt. Perhaps the arm's own lock ring is shut"
        if abs(high) > BESIDE:
            return f"the {self.wants} is felt {abs(high):.0f} mm too {'high' if high > 0 else 'low'}: it lies askew, or its holder has moved"
        yield from self._go(Motion(self._stands(), 0).line([0, 0, self._sits - PRESS - height(self._stands())], FEELS))
        # the seats have drawn the flange to where the holder really stands, and the arm leans against them: it takes over where it is, and keeps its height
        pose = ARM.fk(np.radians(self._is_at()))
        pose[2, 3] = height(self._stands())
        yield from self._go(Motion(self._stands(), 0).joints(np.degrees(tool_change.solve(pose, np.radians(self._stands())))))
        return ""

    def _out(self, tool):
        """Away from the holder with the tool on."""
        yield from self._power(tool)
        self.says = f"taking the {tool} out of its holder"
        out = -MOVE["draw"] * tool_change.into(TOOLS.index(tool))
        yield from self._go(Motion(self._stands(), TOOLS.index(tool)).line([0, 0, self._sits + MOVE["lift"] - height(self._stands())], MOVE["seat"]).line(out, MOVE["slide"]))
        yield from self._to_rest(tool, True)

    def _power(self, tool):
        """The 24 V, if it has any use for them."""
        self.says = f"giving the {tool} its power"
        yield from self._plan_for(tool)
        if self._about(tool)["speaks"]:
            yield from self._ask("tool power", 1)
        if not (yield from self._until(lambda: self.state == "on", POWER)):
            raise Stuck(self.link.tool_words)

    def _fetch(self, tool):
        yield from self._plan_for(None)
        yield from self._to_rest(tool, False)
        self.says = f"going to the {tool}"
        over = tool_change.waiting(TOOLS.index(tool))
        over[2, 3] += MOVE["above"]
        yield from self._travel(Motion(REST_DEG, 0).joints(np.degrees(tool_change.solve(over))).line([0, 0, NEXT - MOVE["above"]], MOVE["free"]), tool, False)
        yield from self._ask("at holder", 1)
        self.says, self._at = f"going down onto the {tool}", tool
        wrong = yield from self._down()
        if wrong:
            self.says = f"leaving the {tool}'s holder"
            if self.state == "doubt":
                yield from self._over(tool, NEXT)
            yield from self._up(tool)
            raise Stuck(f"{wrong}. The arm is at the rest pose without a tool")
        self.says = f"shutting the {tool}'s lock ring"
        why = yield from self._lock(-1, tool)
        if why:
            yield from self._leave(tool)
            raise Stuck(f"the {tool} is still in its holder: {why}. The arm is at the rest pose without a tool")
        try:
            yield from self._out(tool)
        except Stuck as words:
            if self.state in ("on", "none", "loose"):
                raise
            why = yield from self._let_go(tool)
            if why:
                raise Stuck(f"{words}. It cannot be put back either: {why}. The arm holds it in its holder")
            yield from self._leave(tool)
            raise Stuck(f"{words}. It is back in its holder, and the arm at the rest pose without a tool")
