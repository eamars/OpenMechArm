"""The arm changes its tool by itself, at the holders round its base (docs/mechanics.md, "Changing tools").

    change = Change(link, "hotend")     at any time while the arm is on and stands. None = it only puts away what is on
    change.tick()                       every few milliseconds, after link.tick()
    change.says                         what goes on, in words
    Park(link), LeadOut(link)           the same, for what ends at the rest pose without a change
    change.done, change.failed          at its end: done, or why not, for a person. What was begun has been undone then as far as it could be, and `failed` says how the arm stands

Where the holders stand, how fast and how high the arm goes there: sim/apps/tool_change.toml and CAD/dims.py, as mechanics keeps them. What only the board can see to, it
does: the ring may be open at a holder and nowhere else, J6 has the lock's two torques only there and only until another joint moves, and a tool that hangs on the flange
with its ring open is not carried away (Firmware/control/core/control.h).

The ways between the holders and the rest pose are tried first, as every path is (planner.py). At the holder nothing can be: there the arm is meant to touch. It goes slowly
there, and looks after each step whether what should be so is so.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import dims  # noqa: E402
import link as links  # noqa: E402
import planner  # noqa: E402
import tool_change  # noqa: E402
from steps import POWER, Steps, Stuck  # noqa: E402
from tool_change import ARM, MOVE, REST_DEG, TIP, TOOLS, begin  # noqa: E402

J6 = 5
BASE, BARS, WRIST = (0,), (1, 2), (3, 4, 5)
OPENS, SHUTS = 1, 2             # the two torques that the board gives J6 for the lock: "lock torque"
TURN, PLAY = dims.MOUNT_TURN, tool_change.play()        # degrees of the ring from open to shut, as a rule; and of J6 until a lever end has reached its stud
LEAST, MOST = dims.MOUNT_SHUTS  # degrees from open: between these a lock with a tool in it gets tight
ASKEW = 0.8                     # degrees a holder may stand turned, and so much sooner or later J6 feels an end there. Where it stands sideways does not matter: a lever end on each side
ASIDE, LATE = 2.0, 5.0          # degrees that J6 may stand beside where a tool goes out of its holder; and that an end may come later than as drawn, as all of it gives
GIVES = 0.15                    # degrees that the flange turns more than ring and air from the one felt end to the other: what holder and arm give. In the simulator; to be measured
TIGHT = PLAY + LEAST + ASKEW    # degrees from the middle: where J6 feels a lock shut that is tight, also at a holder that stands turned, if nothing tells how that stands
CLEAR = 0.5                     # degrees short of its stop an open ring may be: up to 0.6 all three heads are free, and from 1 on it may hold one of them (docs/mechanics.md)
TRIES = (0.0, 3.5, -3.5, 7.0, -7.0)         # degrees beside TURN at which a lock may be shut that the arm has never felt: a lever end has some 2.7 of air on each side of it
ON_A_STUD = 1.0                 # mm: and so much higher than it was sent the arm stands when a lever end is on a stud
DROPS = 2.0                     # degrees from open: from there on a head may be free, and the tool have dropped on that side
NEXT, LOOK = 15.0, 3.0          # mm over a waiting tool: down to here the arm goes fast, and from here on it feels for the tool; and so far up it looks whether the tool stayed
FEELS, BESIDE = 4.0, 1.5        # mm/s as it feels for the tool, and how far above and below its place it may be: a holder stands up to 1 mm off
WIRE = 0.9                      # mm before the tool sits, the pin that tells of it touches (Hardware/boards/contact-block)
PRESS = 0.2                     # mm the flange goes further than that, so that the balls lie in their seats before J6 turns
CLEARS = 50.0                   # mm/s up from a tool that was let go, until the flange is as high over it as the tool is long: should it hang on after all, it comes off beside its holder
SOON = 0.5                      # s until the board has seen what has changed at the mount
TIGHTENS = 10.0                 # degrees/s as it shuts the lock: J6 swings on as the ring gets tight, and at 30 it drives it half a degree tighter than its torque alone does
BEHIND = 1.0                    # degrees: a flange that stands so far behind where J6 was sent is held by the ring
PUSHES = 0.3                    # s that J6 goes on pushing once it has felt an end
SINKS = 40.0                    # mm the arm may sink in front of a holder when the 48 V go as a tool slides in or out: up to 32 in the simulator, where the joints have no friction
OUT = 4.0                       # mm out of its place, and a tool is no longer in its recess, nor the lock ring between the holder's studs: holder and sinking arm bring it up to 3 there
TURNS = MOVE["drop"] + BESIDE   # mm over a tool's place in its holder: up to here J6 turns the lock ring, wherever the holder stands. An arm that stands higher has not turned it there


class Room(tool_change.Room):
    """The arm among the holders, for planner.tried(): with this tool on, or with it in its holder. Nothing is meant to meet here: at a holder nobody tries."""

    def __init__(self, tool, on):
        super().__init__(TOOLS.index(tool), on)


def height(degrees):
    """mm over the bench: the tool face."""
    return ARM.fk(np.radians(degrees))[2, 3]


class Change(Steps):
    def __init__(self, link, wants):
        super().__init__(link)
        self.opened = None                                      # where J6 felt the open ring's stop last: the flange's angle, as J6 itself counts
        self.wants, self._rooms, self._at = wants, {}, None     # _at: the tool at whose holder the arm stands, once it touches there
        self._middle = 0.0                                      # J6's angle at which the lever ends of an open ring stand in the middle between that holder's studs
        self._steps = self._whole()

    # ---- one thing at a time
    state = property(lambda self: self.link.tool["state"] if self.link.tool else "unseen")
    name = property(lambda self: self.link.tool["name"] if self.link.tool else None)

    def _about(self, tool):
        return next(t for t in self.link.text["tool"] if t["name"] == tool)

    def _still_well(self):
        if self.link.state == "gone":
            raise Stuck(f"{self.link.why}, while {self.says or 'nothing was begun'}. Nobody knows how the arm stands. {self._to_be_led_out if self._at else ''}".strip())
        if self.link.state != "on":
            raise Stuck(f"the arm has stopped while {self.says or 'nothing was begun'}: {self.link.why or self.link.state}. {self._to_be_led_out if self._at else ''}Look how the tool sits before the "
                        "arm is set up again")

    jammed = "Lead the arm out. If it refuses, somebody has to hold the tool and take its holder away"          # what a person can do then
    _to_be_led_out = property(lambda self: f"It stands at the {self._at}'s holder, and somebody has to lead it out. ")
    where = property(lambda self: f". The arm stands at the {self._at}'s holder, and somebody has to lead it out" if self._at else "")

    def _go(self, motion, until="nothing"):
        """Slowly, at a holder: nobody has tried it."""
        yield from self._run(links.Path_(planner.pulses(planner.cycles(motion)), until=until))

    def _travel(self, motion, tool, on):
        """Where nothing may be touched: tried first."""
        room = self._rooms.get((tool, on)) or self._rooms.setdefault((tool, on), Room(tool, on))
        verdict = planner.tried(planner.cycles(motion), room, stands=self._stands())
        if not verdict.ok:
            raise Stuck(f"finds no way {self.says}: {verdict.words}")
        yield from self._run(verdict.path)

    def _goes_to(self, *stands, over_rest=True):
        """With the tool that it wants on, or without one, to one stand of the arm after the other. If something is in the way when all joints turn at once, one part of the arm goes before the others; if then still, it goes over its rest pose."""
        why = ""
        for order in (((*WRIST, *BARS, *BASE),), *itertools.permutations((WRIST, BARS, BASE)), *itertools.permutations(((*WRIST, *BASE), BARS))):
            motion = begin(self._stands(), TOOLS.index(self.wants or TOOLS[0]))
            for part in order:
                to = motion.rows[-1].copy()
                to[list(part)] = stands[0][list(part)]
                motion.joints(to)
            for to in stands[1:]:
                motion.joints(to)
            verdict = planner.tried(planner.cycles(motion), self._room(), stands=self._stands())
            if verdict.ok:
                yield from self._run(verdict.path)
                return
            why = why or verdict.words
        if not over_rest or np.abs(self._stands() - REST_DEG).max() < 1:
            raise Stuck(f"finds no way {self.says}: {why}")
        yield from self._goes_to(REST_DEG, over_rest=False)
        yield from self._goes_to(*stands, over_rest=False)

    def _room(self):
        its = self.wants or TOOLS[1], bool(self.wants)
        return self._rooms.get(its) or self._rooms.setdefault(its, Room(*its))

    # ---- the ring
    def _turn(self, way, back=False, gently=False):
        """J6 turns the flange against the ring until that goes no further: way = 1 opens it, up to its stop, -1 shuts it, until it is tight. Says where the flange then stands, in degrees from the
        middle, or None when no end came. back = it pressed the other way until now. gently = with no more than shuts it.
        The board ends the way where J6 pushes hard enough. At the touch probe's holder J4 stands in line with J6, holds less than that and gives way: then the flange stays behind all the same."""
        if back:                                                # it may still press, and would feel an end at once
            yield from self._free(way)
        yield from self._ask("lock torque", OPENS if way > 0 and not gently else SHUTS)
        begins = self._stands()
        to = begins.copy()
        to[J6] = self._middle + (PLAY + LATE if way > 0 else -(MOST + PLAY + LATE))
        yield from self._go(begin(begins, 0).joints(to, seconds=1.875 * abs(to[J6] - begins[J6]) / (MOVE["ring"] if way > 0 else TIGHTENS)), until="ring")
        yield from self._until(lambda: False, PUSHES)           # where it felt that hangs on how fast it came; where it comes to rest with all that it may push does not
        its, own = self._is_at(), np.array(self.link.report["angle"]) / links.PULSES * 360
        flange = self._flange(its)
        if self._touched() is None and abs(self._stands()[J6] - flange) < BEHIND:
            return None
        if way > 0:
            self.opened = flange + (own - its)[J6]
        return flange - self._middle

    def _touched(self):
        """Where the joints stood when they felt what the last path ended at, or None."""
        return None if self.link.touched is None else self._drawn(self.link.touched)

    def _flange(self, angles):
        """How far the flange was turned as the joints stood like this, counted as J6 counts. The others give under its push: at the touch probe's holder J4 by some degrees."""
        meant, further = self._stands(), np.eye(6)[J6]
        meant[J6] = angles[J6]
        heads = lambda q: np.arctan2(*ARM.fk(np.radians(q))[[1, 0], 0])
        beside, one = ((np.degrees(heads(q) - heads(meant)) + 180) % 360 - 180 for q in (angles, meant + further))
        return angles[J6] + beside / one

    def _ease(self, to):
        """J6 alone, away from what it presses against, to where the lever ends are free."""
        easy = self._stands()
        easy[J6] = to
        yield from self._go(begin(self._stands(), 0).joints(easy))

    def _free(self, way):
        """J6 off the studs that it presses against, so far that the lever ends stand in the middle between them. What gave way under its push comes back meanwhile."""
        yield from self._ease(self._flange(self._is_at()) + way * PLAY)

    def _says_shut(self, tool):
        return (yield from self._until(lambda: self.state in links.FIRM and self.name == tool, SOON))

    def _lock(self, way, tool, middle=None):
        """Opens or shuts the lock, or leaves it as it was and says why not: "" when all is well. J6 stands with the ring's lever ends free between the studs, or anywhere, if `middle` is given."""
        stop, self.link.locked = self.link.stop if self.link.locked == tool else None, None
        self._middle = self._stands()[J6] + (self.link.shuts.of(tool) if way > 0 else 0.0) if middle is None else middle
        why = yield from (self._open(tool, stop) if way > 0 else self._shut(tool))
        is_open = bool(why) == (way < 0)
        yield from self._free(-1 if is_open else 1)
        if is_open and height(self._stands()) - self._sits < MOVE["drop"] - 0.1:        # the flange still lies on the tool: first to where no head could catch in the ring again
            yield from self._to(MOVE["drop"])
        yield from self._ask("lock torque", 0)                  # J6 is weak again before any other joint moves
        return why

    def _shut(self, tool):
        opened = yield from self._turn(1, gently=True)          # it is open. Only from there can be told how far it turns
        tight = yield from self._turn(-1, back=True)
        far = None if opened is None or tight is None else opened - tight - 2 * PLAY - GIVES       # degrees that the ring turned. How a holder stands turned moves both ends alike
        whole = far is not None and LEAST <= far <= MOST
        if whole and (yield from self._says_shut(tool)):
            self.link.locked, self.link.stop = tool, opened
            self.link.shuts.learns(tool, far)
            return ""
        why = f"its lock ring turned by {MOST:.0f} degrees and more and did not get tight: one of its three screws is not in the ring, or stands out too far" if opened is not None and (tight is None or far > MOST) else self._why(whole, far)
        self.says = f"turning the {tool}'s lock ring back"
        again = yield from self._turn(1, back=True)
        if opened is None or again is None or again < opened - CLEAR:
            raise Stuck(self._neither(tool, why))
        return why

    def _open(self, tool, stop):
        """stop = where J6 felt the ring's stop here as it took this tool, or None. How a holder stands turned is in that already, and an open ring is told from one that stopped a degree short and
        still holds one of the three heads. The place counts as it is felt gently: J6 always reaches that torque, and no joint gives way to it."""
        opened = yield from self._turn(1)
        if opened is not None:
            yield from self._free(-1)
            opened = yield from self._turn(1, gently=True)
        whole = opened is not None and opened > (PLAY - ASKEW if stop is None else stop) - CLEAR
        if whole and (yield from self._until(lambda: self.state in ("loose", "none", "doubt"), SOON)):
            return ""
        why = self._why(whole, None if opened is None else (PLAY if stop is None else stop) - opened, "{:.1f} degrees short of open")
        self.says = f"turning the {tool}'s lock ring back"
        if opened is not None and opened > PLAY - DROPS:        # onto the tool, as when it is taken: only there do the ring's ramps catch heads that may be free
            yield from self._free(-1)
            yield from self._to(0.0)
        again = yield from self._turn(-1, back=True)
        if again is None or again > -TIGHT or not (yield from self._says_shut(tool)):
            raise Stuck(self._neither(tool, why))
        self.link.locked, self.link.stop = tool, stop
        return why

    def _why(self, whole, far, words="after {:.0f} of " + f"{TURN:.0f} degrees"):
        """Why the ring is not where it was to go. far = the degrees for `words`, None = no end came."""
        if whole:
            its = self.state == "loose" or self.state in links.FIRM and self.name in (self._at, None)
            return f"its lock ring turned all the way, but {'the switch under the ring does not say so: it stands wrong, or it is broken' if its else self.link.tool_words}"
        return "its lock ring turned, and no end of its way was felt" if far is None else f"its lock ring stopped {words.format(max(far, 0))}"

    def _neither(self, tool, why):
        return f"the {tool}: {why}, and it does not turn back either. The arm holds it in its holder, where nobody can turn the ring by hand. {self.jammed}"

    def _to(self, high):
        """So many mm over the tool's place, while the ring is being turned. 0 = onto the tool."""
        yield from self._ask("lock torque", 0)
        yield from self._go(begin(self._stands(), 0).line([0, 0, self._sits + high - height(self._stands())], MOVE["seat"]))

    # ---- the change
    def _whole(self):
        if self.state in ("unseen", "loose", "metal", "doubt", "stranger", "worn", "other") or self.link.tool["power"] == "unsafe":
            raise Stuck(self.link.tool_words)
        if self.name and self.name == self.wants:               # a change that was cut off may have left it so: at its holder, or without power. Or somebody has put it on by hand
            near = Room(self.name, True).blocker(np.radians(self._is_at()))
            if near:
                raise Stuck(f"the {self.name} is on, but the arm stands too near to go anywhere: {near}. Somebody has to lead it out")
            yield from self._power(self.name)
            if self.link.locked == self.name:
                return                                          # else it is put back and taken anew: only at its holder can its lock be felt
        if self.name:
            yield from self._put_back(self.name)
        if self.wants:
            yield from self._fetch(self.wants)

    def _to_rest(self, tool, on, motion=None):
        self.says = "going to the rest pose"
        motion = motion or begin(self._stands(), TOOLS.index(tool) if on else 0)
        yield from self._travel(motion.joints(REST_DEG), tool, on)

    def _is_cool(self, tool, before="taken off"):
        """"" or why not. before = what is not done with it until it is."""
        most = self._about(tool).get("cool")
        if most is None:
            return ""
        yield from self._until(lambda: self.link.tool["nozzle"] is not None, SOON)
        its = self.link.tool["nozzle"]
        if self.state != "on" or its is None:
            return f"nobody can tell how hot the {tool} is, as {self.link.tool_words}{' and its sensor gives nothing' if self.state == 'on' else ''}. It is not {before}: its fan stops with it"
        if its > most:
            return f"the {tool} has {its:.0f} °C. It is not {before} above {most:.0f}, as its fan stops with it"
        return ""

    def _put_back(self, tool):
        kind, into = TOOLS.index(tool), tool_change.into(TOOLS.index(tool))
        hot = yield from self._is_cool(tool)
        if hot:
            raise Stuck(hot)
        yield from self._plan_for(tool)
        yield from self._to_rest(tool, True)
        self.says = f"taking the {tool} to its holder"
        before = self._as_shut(tool)
        self._sits = before[2, 3]                               # mm over the bench: the tool face when the tool lies on its recess's floor
        before[:3, 3] += [0, 0, MOVE["lift"]] - MOVE["draw"] * into
        yield from self._travel(begin(REST_DEG, kind).joints(before), tool, True)
        self.says, self._at = f"putting the {tool} into its holder", tool
        yield from self._go(begin(self._stands(), kind).line(MOVE["draw"] * into, MOVE["slide"]))
        middle = yield from self._goes_in(tool)
        yield from self._ask("at holder", 1)
        why = (yield from self._is_cool(tool)) or (yield from self._let_go(tool, middle))       # it may have got hotter on the way
        if why:
            yield from self._out(tool)
            raise Stuck(f"the {tool} is still on: {why}. The arm has it at the rest pose")
        yield from self._leave(tool)

    def _goes_in(self, tool):
        """Down into its holder, the ring's lever ends between the studs. Says where they will be in the middle between those with the ring open, as _middle. The arm has never shut the lock of a tool that
        a person has put on: then it tries one turn of J6 after the other until no lever end stands on a stud."""
        middle, down = self._stands()[J6] + (self.link.shuts.of(tool) or TURN), MOVE["drop"] - MOVE["lift"]
        for turned in (0.0,) if self.link.shuts.of(tool) else TRIES:
            if turned:
                yield from self._ease(middle - TURN - turned)
            yield from self._go(begin(self._stands(), TOOLS.index(tool)).line([0, 0, down], MOVE["seat"]))
            if self.link.shuts.of(tool) or height(self._is_at()) - self._sits < MOVE["drop"] + ON_A_STUD:
                return middle
            yield from self._go(begin(self._stands(), TOOLS.index(tool)).line([0, 0, -down], MOVE["seat"]))
        yield from self._out(tool)
        raise Stuck(f"the {tool} does not go into its holder, however J6 turns it: the lever ends of its lock ring come down on the holder's studs. The arm has it at the rest pose. Take it off by hand")

    def _as_shut(self, tool):
        """The tool face's pose in the tool's holder with its lock shut: turned so that the lever ends come in between the studs."""
        return tool_change.held(tool, tool_change.SHUT_AT + TURN - (self.link.shuts.of(tool) or TURN))

    def _let_go(self, tool, middle=None):
        """At the holder: its power off, the lock open. "" or why not. middle: as for _lock."""
        yield from self._ask("tool power", 0)
        if self._about(tool)["speaks"] and not (yield from self._until(lambda: self.state == "off", SOON)):
            raise Stuck(f"the {tool}'s power does not go off: {self.link.tool_words}. The arm holds it in its holder")
        self.says = f"opening the {tool}'s lock"
        return (yield from self._lock(1, tool, middle))

    def _leave(self, tool):
        """Up from a tool whose ring is open."""
        self.says = f"leaving the {tool} in its holder"
        yield from self._plan_for(None)
        yield from self._go(begin(self._stands(), 0).line([0, 0, LOOK], MOVE["seat"]))
        if self.state == "doubt":
            yield from self._over(tool, NEXT - LOOK)
        if not (yield from self._until(lambda: self.state == "none", SOON)):
            yield from self._go(begin(self._stands(), 0).line([0, 0, -LOOK], MOVE["seat"]))
            raise Stuck(f"the {tool} hangs on the flange though its lock ring is open: {self.link.tool_words}. The arm holds it over its holder. Take it off by hand")
        yield from self._up(tool)

    def _over(self, tool, up):
        """What tells of a tool cannot be believed any more: the board lets the arm out of the holder, and no further."""
        yield from self._go(begin(self._stands(), 0).line([0, 0, up], MOVE["seat"]))
        self._at = None
        raise Stuck(f"{self.link.tool_words}. The arm stands over the {tool}'s holder. Look whether the tool lies in it")

    def _up(self, tool):
        """Away from a holder, without a tool."""
        yield from self._go(begin(self._stands(), 0).line([0, 0, NEXT], MOVE["seat"]))
        self._at = None
        yield from self._ask("at holder", 0)
        self.says = f"going up slowly over the {tool}"
        yield from self._travel(begin(self._stands(), 0).line([0, 0, TIP[TOOLS.index(tool)][2, 3] - NEXT], CLEARS), tool, False)
        yield from self._to_rest(tool, False)

    def _down(self):
        """Onto a waiting tool until it is felt, and then so far that it sits. "" or what is wrong."""
        expected = height(self._stands()) - NEXT
        yield from self._go(begin(self._stands(), 0).line([0, 0, -NEXT - BESIDE], FEELS), until="tool")
        if self._touched() is None:
            return f"there is no {self.wants} in its holder: {self.link.tool_words}"
        self._sits = height(self._touched()) - WIRE
        high = self._sits - expected
        felt = yield from self._until(lambda: self.state in ("loose", "doubt"), SOON)
        if self.state == "doubt":
            return self.link.tool_words
        if not felt:
            return f"something is in the way {high + WIRE:.0f} mm over the {self.wants}'s place, and no tool is felt. Perhaps the arm's own lock ring is shut"
        if abs(high) > BESIDE:
            return f"the {self.wants} is felt {abs(high):.0f} mm too {'high' if high > 0 else 'low'}: it lies askew, or its holder has moved"
        yield from self._press()
        return ""

    def _press(self):
        """The flange onto the tool under it, so that the balls lie in their seats before J6 turns."""
        yield from self._go(begin(self._stands(), 0).line([0, 0, self._sits - PRESS - height(self._stands())], FEELS))
        # the seats have drawn the flange to where the holder really stands, and the arm leans against them: it takes over where it is, and keeps its height
        pose = ARM.fk(np.radians(self._is_at()))
        pose[2, 3] = height(self._stands())
        yield from self._go(begin(self._stands(), 0).joints(pose))

    def _out(self, tool):
        """Away from the holder with the tool on, from wherever it is on its way in or out."""
        yield from self._power(tool)
        self.says = f"taking the {tool} out of its holder"
        into = tool_change.into(TOOLS.index(tool))
        out = -(MOVE["draw"] + into @ (ARM.fk(np.radians(self._stands()))[:3, 3] - tool_change.held(tool)[:3, 3])) * into
        yield from self._go(begin(self._stands(), TOOLS.index(tool)).line([0, 0, self._sits + MOVE["lift"] - height(self._stands())], MOVE["seat"]).line(out, MOVE["slide"]))
        yield from self._to_rest(tool, True)

    def _power(self, tool):
        """Its supply, if it has any use for one."""
        self.says = f"giving the {tool} its power"
        if self._about(tool)["speaks"]:
            yield from self._ask("tool power", 1)
        if not (yield from self._until(lambda: self.state == "on", POWER)):
            raise Stuck(self.link.tool_words)
        yield from self._plan_for(tool)

    def _fetch(self, tool):
        yield from self._plan_for(None)
        yield from self._to_rest(tool, False)
        self.says = f"going to the {tool}"
        over = tool_change.waiting(TOOLS.index(tool))
        over[2, 3] += MOVE["above"]
        yield from self._travel(begin(REST_DEG, 0).joints(over).line([0, 0, NEXT - MOVE["above"]], MOVE["free"]), tool, False)
        yield from self._ask("at holder", 1)
        self.says, self._at = f"going down onto the {tool}", tool
        wrong = yield from self._down()
        if wrong:
            self.says = f"leaving the {tool}'s holder"
            if self.state == "doubt":
                yield from self._over(tool, NEXT)
            yield from self._up(tool)
            raise Stuck(f"{wrong}. The arm is at the rest pose without a tool")
        self.says = f"shutting the {tool}'s lock"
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


def holder_at(face):
    """The tool in or over whose holder the tool face is, or None."""
    beside = {tool: np.hypot(*(face - tool_change.held(tool)[:3, 3])[:2]) for tool in TOOLS[1:]}
    tool = min(beside, key=beside.get)
    return tool if beside[tool] < MOVE["draw"] + 10.0 and -SINKS < face[2] - tool_change.held(tool)[2, 3] < MOVE["above"] + 5.0 else None


class Park(Change):
    """From wherever it stands to the rest pose, with whatever is on. It stays on there: whoever asked for this puts it on its brakes."""

    def __init__(self, link):
        super().__init__(link, link.tool["name"])

    def _whole(self):
        self.says = "going to the rest pose"
        yield from self._plan_for(self.wants)
        yield from self._goes_to(REST_DEG)
        if self.wants and (hot := (yield from self._is_cool(self.wants, "parked"))):
            raise Stuck(f"{hot}. The arm stands at its rest pose, and its drives hold it")


class LeadOut(Change):
    """Out of a holder after a stop there, and to the rest pose. It does not matter what was going on, nor whether this program has run all the while. Where the lock ring can be turned it is what
    J6 feels it to be, and not what J6's angle would say: J6 presses it to its end. A tool whose ring is felt shut comes along; any other stays in its holder, once its ring is felt open."""

    jammed = "Somebody has to hold the tool and take its holder away"

    def __init__(self, link):
        super().__init__(link, None)

    def _whole(self):
        if self.link.zero != "agrees":
            raise Stuck(f"nobody can tell where the arm stands: {self.link.zero_words}")
        tool = holder_at(ARM.fk(np.radians(self._stands()))[:3, 3])
        if tool is None:
            raise Stuck("the arm stands at no tool's holder")
        self._at, self.says = tool, f"finding the way out of the {tool}'s holder"
        self._sits, middle = tool_change.held(tool)[2, 3], np.degrees(tool_change.solve(tool_change.waiting(TOOLS.index(tool))))[J6]
        shut = middle - (self.link.shuts.of(tool) or TURN)      # where J6 stands as the tool goes in and out
        turned, firm = self._stands()[J6] - shut, self.state in links.FIRM
        if firm and self.name != tool:
            raise Stuck(f"the {self.name} is on, and the arm stands at the {tool}'s holder. Somebody has to look")
        if not firm and self.state not in ("none", "loose", "doubt"):
            raise Stuck(self.link.tool_words)
        into, away = tool_change.into(TOOLS.index(tool)), tool_change.held(tool)[:3, 3] - ARM.fk(np.radians(self._stands()))[:3, 3]
        out, deep = into @ away, away[2]
        if out > OUT:                                           # J6 can turn no ring here
            if not firm:
                raise Stuck("the arm stands at no tool's holder" if self.state == "none" else f"{self.link.tool_words}. The arm stands in front of the {tool}'s holder. {self.jammed}, and shut the lock ring by "
                            "hand. Then lead the arm out")
            yield from self._from_in_front(tool, out, deep)
            return
        if not firm:
            yield from self._ask("at holder", 1)
            yield from self._plan_for(None)
            was, high = self.state, height(self._stands()) - self._sits
            if high < TURNS and (abs(self._stands()[J6] - middle) > 0.5 or high > MOVE["drop"] / 2):       # J6 was turning the ring, or is about to, and the last degree may be missing. Either
                self.says = f"opening the {tool}'s lock"                                                  # way of the ring lets the arm out, and a tool belongs in its holder
                yield from self._let_be()
                yield from self._to_its_place(tool)
                firm = bool((yield from self._lock(1, tool, middle)))
        if not firm:
            yield from self._leave(tool)
            self.came = f"the {tool} stays in its holder: it was felt to come off the arm there" if was == "loose" else f"the arm had no tool on, at the {tool}'s holder"
            return
        yield from self._ask("at holder", 1)
        if not (yield from self._tells(tool)):                  # its power only once its ring is known to be shut
            raise Stuck(self.link.tool_words)
        turns = height(self._stands()) - self._sits < TURNS     # else J6 has not turned the ring here, and cannot
        if not turns and abs(turned) > ASIDE + PLAY:
            raise Stuck(f"the {tool} is on, and stands over its holder turned by {abs(turned):.0f} degrees: like that it does not go out. Turn J6 back first, a few degrees at a time")
        if turns and self.link.locked != tool:
            if not (yield from self._press_shut(tool, middle)):
                self.came = f"the {tool} stays in its holder: its lock does not get tight"
                return
        elif abs(turned) > 0.3:
            yield from self._ease(shut)
        yield from self._out(tool)
        self._came_along(tool)

    def _came_along(self, tool):
        self.came = f"the {tool} came along, and is firmly on" if self.link.locked == tool else \
            f"the {tool} came along. Nobody has felt whether its lock is tight: have the arm change to the {tool} before it works with it"

    def _from_in_front(self, tool, out, deep):
        """The arm stopped as the tool slid in or was drawn out. Without its 48 V it may have sunk in front of the holder, or onto its edge: then it goes away from it first, as low as it
        hangs, and only then up. Else up first, over the recess's wall. out, deep = mm the tool is out of its place, and below it."""
        self.says = f"drawing the {tool} away from its holder"
        into, before = tool_change.into(TOOLS.index(tool)), self._as_shut(tool)
        before[:3, 3] += [0, 0, MOVE["lift"]] - MOVE["draw"] * into
        yield from self._plan_for(tool)
        way = begin(self._stands(), TOOLS.index(tool))
        if deep < BESIDE + PRESS:
            way.line([0, 0, deep + MOVE["lift"]], MOVE["seat"])
        yield from self._go(way.line(-max(MOVE["draw"] - out, 0.0) * into, MOVE["slide"]))
        yield from self._go(begin(self._stands(), TOOLS.index(tool)).joints(before))
        yield from self._power(tool)
        yield from self._to_rest(tool, True)
        self._came_along(tool)
        if deep >= BESIDE + PRESS:
            self.came += ". The arm had sunk onto the holder's edge: look whether its lock ring is bent"

    def _let_be(self):
        """J6 lets go of what it pressed against as the arm was stopped, or it would feel an end at once."""
        behind = self._is_at()[J6] - self._stands()[J6]
        if abs(behind) > 0.2:
            yield from self._ease(self._is_at()[J6] + np.sign(behind) * PLAY)

    def _to_its_place(self, tool):
        """An arm that lost its power has sunk, and lies on the tool a millimetre beside its place and a degree askew: tenths of a millimetre decide then whether the balls find their
        seats, or J6 turns the flange and leaves the tool behind. So it goes there from the side as well, level, and presses them in as when it takes a tool. J6 stays turned as it is."""
        yield from self._ask("lock torque", 0)
        there = np.degrees(tool_change.solve(tool_change.held(tool)))
        there[J6] = self._stands()[J6]
        yield from self._go(begin(self._stands(), 0).joints(there))
        yield from self._press()

    def _press_shut(self, tool, middle):
        """The switch says that the tool is on. J6 presses its lock shut, wherever the ring stands, and if it does not get tight, the tool is left in its holder. Whether it is on, and firmly."""
        self.says, self._middle = f"pressing the {tool}'s lock shut", middle
        yield from self._ask("at holder", 1)
        yield from self._let_be()
        down = MOVE["drop"] + self._sits - height(self._stands())
        if down < -0.1:                                         # to where the studs reach as far over the lever ends as they are meant to
            yield from self._go(begin(self._stands(), TOOLS.index(tool)).line([0, 0, down], MOVE["seat"]))
        stood = self._stands()
        tight = yield from self._turn(-1)
        if tight is not None and tight < -TIGHT and (yield from self._says_shut(tool)):
            self.link.locked, self.link.stop = tool, None
            if self.link.shuts.of(tool) is None:
                self.link.shuts.learns(tool, -tight - PLAY)
            yield from self._free(1)
            yield from self._ask("lock torque", 0)
            return True
        yield from self._go(begin(self._stands(), 0).joints(stood))        # there the lever ends were free. Where a shut ring would stand they press
        yield from self._ask("lock torque", 0)
        hot = self.state == "on" and (yield from self._is_cool(tool))
        if hot:
            raise Stuck(f"the {tool}'s lock does not get tight, and it cannot be left: {hot}. The arm holds it in its holder")
        if (yield from self._let_go(tool, middle)):             # it does not open either, and has been felt shut again
            return True
        yield from self._leave(tool)
        return False
