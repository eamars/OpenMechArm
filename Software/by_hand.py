"""A person moves the arm, or an agent for one: set it up, switch it on, turn one joint slowly, have it take a tool and put it back, stop it. For the first set-up, for a joint's zero pin, for a look.

    arm = ByHand(link)                  tools = those whose holders are on the bench, when they are not all there; programs = those for our boards that lie on this computer (new_program.here())
    arm.state()                         how the arm stands, all of it in words, and for each thing that can be asked for whether it may be now, or why not. STATE says what is what
    arm.do("move", joint="J2", by=-5)   begins it. "" when it has begun, else why not, and then nothing has happened
    arm.tick()                          every few milliseconds, after link.tick()
    arm.says, arm.done, arm.failed      what goes on; and at its end that it is done, or why it went no further
    arm.pose("J2", -5)                  what picture.py needs to draw the arm as it stands, and where it would stand after this step

WHAT, at the end, is what can be asked for. Software/serve.py offers the same over HTTP and describes it from there.

A move is tried first against everything the arm could touch, as every path is (planner.py). When that cannot be, as a joint may stand elsewhere than it says or the arm is too
near to something already, it goes BLIND degrees at a time and no further, and says so: whoever asks for it has to look.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

import lock_switch
import planner
import magnet_marks
from change import Change, LeadOut, Park, Room, holder_at
from by_measure import Measuring
from by_probe import PROBE, FineZero
from magnet_marks import MAGNET, MARKED
from plate import Plate
from steps import Steps, Stuck, links
from tool_change import ARM, REST_DEG
from up_first import UpFirst

SLOW = 5.0                      # degrees/s, any joint: 60 mm/s at the tool of the arm stretched out
BLIND = 5.0                     # degrees at a time where nobody has tried it: 60 mm there
UNSET, UNSET_J6 = 0.1, 0.5      # degrees that a joint may stand beside where it stood when the plate was learnt, though nobody has set its zero since (ADR-013, research/fine-zero.md)
WORTH, WORTH_J6 = 0.03, 0.2     # degrees from which a new zero is set anew by what the probe has found: what the plate, and for J6 the lock ring, tells to 0.02 and 0.15
MOST = 1.0                      # degrees that a new zero may be off, by its pin or by its mark: another joint and the link on it make 0.6 at the most
ALL = "all six"
COUNTED = ["none", "one", "two", "three", "four", "five"]
RENEWED = 70.0                  # s until a board has kept its new program or has its old one back, at the very worst: the control board gives up before (arm/buses.toml, [program])
STAYS_OPEN = "Let go of the grip"
HELD, SHUTS = 0.6, 0.35         # s that a brake stays open after a person last said that they hold its button; until it holds again, and has said so
SOON, COMES, APART, AWAKE, READY, KNOWN, ON, ANEW = 0.5, 2.5, 20.0, 4.0, 5.0, 1.5, 3.0, 15.0        # s: until the power box says "go" after reset; until it says that its 48 V are there; until the watch knows that the computer's side and the arm's are not joined, which it tries first of all; until the joints have woken up; until they have their settings; until gravity has been asked as well; until they are switched on
NAMES = [j["name"] for j in planner.JOINTS]
PARTS = ["base", "shoulder", "elbow", "forearm", "wrist", "tool"]       # what each joint turns, for a person
# the joints that take the arm up, down, out or in, each with the point it carries that a person looks at, in the zero pose: the elbow, the tool face, and 120 mm in front of that
ENDS = {1: ARM.points[2], 2: ARM.home[:3, 3], 4: (ARM.home @ [0.0, 0.0, 120.0, 1.0])[:3]}
ROUND = ("counterclockwise", "clockwise")       # + and - of the others: J1 seen from above, J4 and J6 by somebody who faces the end of the arm
TRUE = 0.5                      # so much of its end's way has to be along the word on it, or the joint gets another word


class ByHand(UpFirst, Steps):
    own = True                                                  # a person turns a joint, or shows its zero: that is what the joint says, and not the drawn arm

    def __init__(self, link, tools=None, programs=None, plate=None, job=None):
        super().__init__(link)
        self.job = job                                          # the folder of the job that the arm is on (job.py)
        self.plate = plate or Plate()                           # where the arm felt the base plate when its zeros were last shown
        self.programs, self._gets = programs or {}, {}          # by the kind of board; how it stands with each board that gets one
        self.tools = [t for t in TOOLS if tools is None or t in tools]
        self._held, self._stood = -np.inf, None                 # when somebody last said that they hold a brake's button; where its joint stood as it opened
        self._led = False                                       # whether it is still to be led by hand
        self._opened, self._shut_at = "", None                  # the joint whose brake may still be open, as far as anybody knows; since when it looks shut
        self.missed = False                                     # whether the arm came beside its touch probe, so that somebody has to put it on by hand
        self.done, self._rooms, self._moving, self._words, self._near, self._asked = True, {}, False, {}, (None, ""), {}

    # ---- how it stands
    @property
    def busy(self):
        return not (self.done or self.failed)

    @property
    def doing(self):
        """What goes on, in words: at the very first what was asked for. "" when nothing does."""
        return self.says or self._asked["what"] if self.busy else ""

    def state(self):
        link, may = self.link, {what: self.may(what) for what in WHAT}
        known = link.report is not None and link.state not in ("asleep", "setting up", "gone")
        at, ways = self._is_at() if known else [None] * len(NAMES), self._ways() if known else [(None, None)] * len(NAMES)
        ours, turned = (self._by_word(), link.may_be_ours) if known else ({}, {})
        drawn = link.drawn(at) if known else None
        face = ARM.fk(np.radians(drawn))[:3, 3] if known and link.zero == "agrees" else None
        opened = link.brake_of if link.state == "brake open" else ""
        rests = bool(known and link.zero == "agrees" and np.abs(drawn - REST_DEG).max() < 0.5)
        return {"arm": link.state, "went_wrong": self.failed, "done": self.came if self.done else "", "doing": self.doing, "asked_for": self._asked, "moves": bool(link.report and link.report["moves"]),
                "why": link.why if link.report or link.other_arm else link.leader.wire or UNHEARD, "asked_to_stop": link.asked_to_stop, "zero": link.zero_words, "first_zero": link.first_words, "look_first": self._why_it_waits(False) if known and not may["find zeros"] else "", "knows_plate": self.plate.known, "measured": link.measured.misses, "unfit": link.first_zeros.unfit, "probe_missed": self.missed and bool(link.first_zeros.by), "look_at": link.look_at, "brake_open": opened, "turned": round(float(at[NAMES.index(opened)] - self._stood), 1) if opened and self._stood is not None else None, "lock_switch": link.switch.stands, "tool": link.tool_words if link.report else UNHEARD, "tool_on": not self._bare(), "tools": self.tools,
                "can_now": [what for what in WHAT if not may[what]], "not_now": {what: why for what, why in may.items() if why},
                "untried": self._untried(at) if link.state == "on" and not self.busy else "", "at_rest": rests, "holder": known and self._holder() or "", "tool_face": None if face is None else {"up": round(float(face[2])), "out": round(float(np.hypot(face[0], face[1])))},
                "control_board": "" if link.report is None and not link.other_arm else "other" if link.other_arm else "well", "boards": self._boards(),
                "joints": {name: {"part": PARTS[j], "degrees": round(float(a), 2) if known else None, "from": None if self._lost(j) else float(low), "to": None if self._lost(j) else float(high),
                                  "plus": plus, "minus": minus, "doubt": link.doubts.get(name, ""), "may_be_ours": name in ours, "turned": round(turned[name], 1) if turned.get(name) is not None else None, "far": known and self._is_far(a),
                                  "mark": self._mark(name, at) if known else None, "first": link.first_zeros.by.get(name, ""),
                                  "by_gravity": round(float(a) + link.besides[name], 1) if known and name in link.besides else None}
                           for j, (name, a, (low, high), (plus, minus)) in enumerate(zip(NAMES, at, planner.LIMITS, ways))}}

    # ---- which program each of our own boards runs
    def _its_program(self, about):
        """The one on this computer for a board of arm/buses.toml, or None."""
        kinds = [*dict.fromkeys(b["kind"] for b in planner.TEXT["board"])]
        if about["kind"] != "tool":
            return self.programs.get(kinds.index(about["kind"]) + 1)
        its = next((t["kind"] for t in planner.TEXT["tool"] if self.link.tool and t["name"] == self.link.tool["said"]), None)     # what the board in the tool says that it sits in
        return self.programs.get(its)

    def _boards(self):
        out = {}
        for about in planner.TEXT["board"]:
            name, new = about["name"], self._its_program(about)
            said = self.link.boards.get(name, {"state": "silent"})
            runs = "" if said["state"] == "silent" else "other text" if said["state"] == "other" else "" if new is None else "its own" if said["program"] == new.which else "another"
            on_its_way = self._gets.get(name) == "comes" and self.link.renews
            gets = self._gets.get(name, "") if on_its_way or self._gets.get(name) != "comes" or self.busy else ""
            out[name] = {"runs": runs, "has_new": new is not None and runs in ("another", "other text"), "gets": "tries it" if on_its_way and self.link.renew_left is not None else gets,
                         "left": self.link.renew_left and round(self.link.renew_left) if on_its_way else None}
        return out

    def _really(self):
        """Where the joints stand as far as anybody can tell: one whose zero is in doubt where gravity puts it, if it does."""
        at = self._is_at().copy()
        for name, beside in self.link.besides.items():
            at[NAMES.index(name)] += beside if name in self.link.doubts else 0.0
        return at

    def pose(self, joint=None, by=0.0):
        if self.link.report is None or self.link.state in ("asleep", "setting up", "gone"):
            raise Stuck("nothing is known of the joints: the arm has to be set up first")
        at, then, tool = self._really(), None, None if self._bare() else self.link.tool
        if joint:
            then = at.copy()
            then[NAMES.index(joint)] += by
        return {"degrees": at, "tool": tool and tool["name"], "shut": bool(tool) and tool["state"] != "loose", "then": then}

    def way(self, joint, by):
        """Which way a turn by so much takes what this joint turns, in a word."""
        return self._ways()[NAMES.index(joint)][int(by < 0)]

    def _ways(self):
        """For each joint which way + takes what it turns, and which way -. A word stays as long as it is true, and as long as the arm moves."""
        at = self._really()
        for j in ENDS:
            if j in self._words and self.link.report["moves"]:
                continue
            (x, y, z), base = _end(at + np.eye(6)[j] / 2, j) - _end(at - np.eye(6)[j] / 2, j), np.radians(at[0])
            out = x * np.cos(base) + y * np.sin(base)
            along = {"up": z, "down": -z, "out": out, "in": -out}
            if along.get(self._words.get(j, ("",))[0], -np.inf) < TRUE * np.hypot(z, out):
                word = max(along, key=along.get)
                self._words[j] = (word, {"up": "down", "down": "up", "out": "in", "in": "out"}[word])
        return [self._words.get(j, ROUND) for j in range(len(NAMES))]

    def may(self, what):
        """"" when it can be asked for now, else why not."""
        link, state = self.link, self.link.state
        if what == "stop":
            return ""
        if link.other_arm:
            return link.why
        if link.report is None or link.gone:
            return link.why if link.report else link.leader.wire or UNHEARD
        if state == "brake open":
            return f"{link.brake_of}'s brake is open"
        if self.busy or link.running or link.report["moves"]:
            return f"the arm is busy{': ' + self.doing if self.busy else ''}. It can be stopped"
        if link.renews:
            return link.renew_words                                                 # somebody has stopped it, and that board has not ended yet
        if state not in ("asleep", "ready", "stopped", "on"):
            return f"the arm is {state}"
        if what == "move":
            return "" if state == "on" else f"the arm is not switched on, it is {state}"
        doubt = "" if state == "asleep" else link.zero_words        # asleep nobody has looked yet
        if what == "lead by hand":
            return doubt or ("" if state == "on" else f"the arm is not switched on, it is {state}") or (f"the arm stands in the {self._holder()}'s holder. Lead it out first" if self._holder() else "") \
                or ("" if self._bare() or link.tool["state"] in links.FIRM else link.tool_words)
        if what == "lead out":
            return doubt or ("" if state == "asleep" or self._holder() else "the arm stands at no tool's holder")
        if what == "park":
            return doubt or self._not_free() or self._no_way()
        if what in ("take tool", "put tool back"):
            return doubt or (link.no_job if what == "take tool" else "") or self._no_change(what == "take tool")
        if what == "set zeros fine":
            return doubt or ("" if PROBE in self.tools else f"there is no {PROBE} on this bench") or link.first_zeros.not_yet(self.plate.known) or self._no_change(True)
        if what == "measure arm":
            return doubt or link.no_job or ("" if PROBE in self.tools else f"there is no {PROBE} on this bench") or ("" if self.plate.known else "the arm has not felt its base plate yet: that comes first") \
                or self._no_change(True)
        if what == "find zeros":                                    # after a stop nobody has looked at the zeros since
            return "" if state in ("asleep", "stopped") else self._no_use()
        if what == "learn marks":
            return doubt or link.no_job or ("" if state == "on" else f"the arm is not switched on, it is {state}") or ("" if self._bare() else f"take the tool off first: {link.tool_words}")
        if state == "on":
            return "the arm is on already" if what in ("switch on", "switch on weak") else "the arm is on. Stop it first, so that it stands on its brakes"
        boards = self._boards()
        if what == "renew boards":
            return "" if any(b["has_new"] for b in boards.values()) else "every board that is heard runs the program that lies on this computer for it" if self.programs else "no programs for the boards lie on this computer"
        others = [name for name, b in boards.items() if b["runs"] == "other text"]
        if others and what in ("switch on", "switch on weak"):
            return link.text["new_program"]["other"].format(board=links.listed([f"the {name}" for name in others]))
        if what == "zeros are ours":
            return self._not_by_word()
        if what == "switch on":
            return doubt
        if what == "switch on weak":
            return NO_NEED if not doubt and state != "asleep" else "" if self._bare() else f"take the tool off first: {link.tool_words}"
        return ""

    def _no_change(self, takes):
        """Why the arm can take no tool now, or put none back. "" = it can."""
        why = self._not_free()
        if why:
            return why
        if self._bare() and not takes:
            return "no tool is on"
        if self._on() and self._on() not in self.tools:
            return f"the {self._on()} has no holder on this bench. It comes off by hand, with the arm on its brakes"
        return takes and self.link.switch.wrong or self._no_way()

    def _not_free(self):
        """Why the arm does nothing now that it finds the way for itself. "" = it is on, away from the holders, and knows what it carries."""
        link = self.link
        if link.state != "on":
            return f"the arm is not switched on, it is {link.state}"
        if self._holder():
            return f"the arm stands in the {self._holder()}'s holder. Lead it out first"
        if link.tool is None or link.tool["state"] not in ("none", *links.FIRM):
            return link.tool_words
        return ""

    def _no_way(self):
        near = self._untried(self._is_at())
        return near and f"its way cannot be tried first: {near}"

    def _holder(self):
        """The tool in or over whose holder the arm stands, or None."""
        return holder_at(ARM.fk(np.radians(self.link.drawn(self._is_at())))[:3, 3]) if self.link.zero == "agrees" else None

    def _lost(self, j):
        """Its limits count from a zero that is in doubt, so nobody knows where they are. The shoulder is weak then, and its stops stand that; a person watches the others."""
        doubt = self.link.doubts.get(NAMES[j])
        return doubt in links.FROM_ANYWHERE or j == ZEROED and doubt is not None

    def _untried(self, at):
        """Why a move from here cannot be tried first, or ""."""
        lost = self.link.doubts
        if lost:
            return f"nobody can tell whether {links.listed(lost)} {'stands where it says' if len(lost) == 1 else 'stand where they say'}"
        here = (self._on(), *np.round(at, 1))
        if self._near[0] != here:
            self._near = here, self._room(self._on()).blocker(np.radians(at))
        return f"the arm stands too near to something: {self._near[1]}" if self._near[1] else ""

    def _on(self):
        """The name of the tool that is on, or None."""
        return self.link.tool["name"] if self.link.tool else None

    def _room(self, name):
        return self._rooms.get(name) or self._rooms.setdefault(name, Room(name or "hotend", bool(name)))

    def _bare(self):
        return self.link.tool is None or self.link.tool["state"] in ("none", "unseen")

    # ---- what can be asked for
    def goes_on(self, what, **how):
        """What it means, when that is only a word on something that goes on already, else "". Of a brake that is open whoever holds the button says so again and again, and says when they let go; and somebody
        says that the arm has been led where it is to stand."""
        if what == "lead by hand" and how.get("ends") and self.busy and self._asked.get("what") == what:
            self._led = False
            return "the arm stands where it is, and stays on"
        if what != "open brake" or not (how.get("goes_on") or how.get("let_go")):
            return ""
        its = self.busy and self._asked.get("what") == what and self._asked.get("joint") == how.get("joint")
        if its:
            self._held = -np.inf if how.get("let_go") else self.link.now
        return "it stays open as long as this goes on" if its or how.get("let_go") else ""

    def do(self, what, **how):
        """"" when it has begun, else why not."""
        if what not in WHAT:
            return f'there is no "{what}". There is: {", ".join(WHAT)}'
        no = self.may(what)
        if no:
            return no
        try:
            steps = WHAT[what].begins(self, **how)
        except (TypeError, ValueError):
            return f'"{what}" takes {", ".join(WHAT[what].takes) or "nothing"}'
        except Stuck as why:
            return str(why)
        self._asked = {"what": what, **how}
        self.says, self.done, self.failed, self.came, self._moving, self._steps = "", False, "", DONE.get(what, ""), what == "move", steps
        self._soft = False
        return ""

    def tick(self):
        super().tick()
        link, said = self.link, self.link.report and self.link.says["why"][self.link.report["why"]]
        if self._opened and said:
            looks_shut = not link.gone and link.state != "brake open" and said != "brake stays open"
            self._shut_at = (self._shut_at or link.now) if looks_shut else None
            if looks_shut and link.now - self._shut_at >= SHUTS:
                self._opened = ""
            elif self.failed and not looks_shut and STAYS_OPEN not in self.failed:
                self.failed += f". {planner.TEXT['why']['brake stays open'].format(joint=self._opened)}"

    def _still_well(self):
        if self.link.state == "gone" or self._moving and self.link.state != "on":
            raise Stuck(f"the arm has stopped while {self.says or 'it was to move'}: {self.link.why or self.link.state}")

    def _stop(self):
        self.link.ask("stop")
        self.link.renew_no_more()
        self._gets = {name: how for name, how in self._gets.items() if how == "comes"}         # this one ends by itself
        self.says = "stopping"
        return self._comes(("stopped", "ready", "asleep"), ON)

    def _comes(self, states, seconds):
        yield from self._until(lambda: self.link.state in states, seconds)
        if self.link.state not in states:
            raise Stuck(f"the arm is {self.link.state}: {self.link.why or 'no reason is known'}")

    def _set_up(self):
        def steps():
            began = self.link.now
            yield from self._until(lambda: not self.link.box_words, SOON)       # reset was pressed a moment ago, perhaps
            if self.link.box_words == self.link.text["at_box"]["no 48 V"]:
                yield from self._until(lambda: not self.link.box_words, COMES)
            if self.link.box_words:
                raise Stuck(self.link.box_words)
            while True:
                self.says = "setting the joints up" if self.link.sides != "being tried" else self.link.text["sides"]["being tried"]
                self.link.ask("set up")
                yield from self._until(lambda: self.link.answer is not None, APART)
                if self.link.answer == "done":
                    break
                if self.link.now - began > AWAKE:
                    raise Stuck(self.link.why or f"the joints cannot be set up: {self.link.answer or 'the board gives no answer'}")
                self.says = "waiting for the joints: they need a moment after the power has come on"
                yield from self._until(lambda: False, 0.5)
            self.says = "setting the joints up"
            yield from self._comes(("ready", "stopped"), READY)
            if self.link.state == "stopped":
                raise Stuck(self.link.why)
            yield from self._until(lambda: self.link.zero != "not known", KNOWN)
        return steps()

    def _ready(self):
        """Set up, as every stop and every power cut undoes that."""
        if self.link.state != "ready":
            yield from self._set_up()

    def _switch_on(self):
        def steps():
            yield from self._ready()
            if self.link.zero_words:
                raise Stuck(self.link.zero_words)
            self.says = "switching on"
            yield from self._ask("switch on")
            yield from self._comes(("on",), ON)
        return steps()

    def _switch_on_weak(self, tool_is_off=False):
        if tool_is_off is not True:
            raise Stuck("a person at the arm has to say first that no tool is on it. Ask one, and say tool_is_off = true when they have looked: weak and stretched out the arm sinks with a tool on")

        def steps():
            yield from self._ready()
            if not self.link.zero_words:
                raise Stuck(NO_NEED)
            self.says = "switching on weak"
            self.link.switch_on_weak()
            yield from self._answer("switch on weak")
            yield from self._comes(("on",), ON)
        return steps()

    def _move(self, joint, by=None, to=None):
        if joint not in NAMES:
            raise Stuck(f'there is no joint "{joint}". There are {", ".join(NAMES)}')
        if (by is None) == (to is None) or not np.isfinite(float(by if to is None else to)):
            raise Stuck("say how far in degrees: by = from where it stands, or to = the angle")
        j, stands, name = NAMES.index(joint), self._stands(), self._on()
        if not self._bare() and name is None:
            raise Stuck(self.link.tool_words)
        end = stands.copy()
        end[j] = float(to) if by is None else stands[j] + float(by)
        low, high = planner.LIMITS[j]
        if not min(low, stands[j]) <= end[j] <= max(high, stands[j]) and not self._lost(j):
            raise Stuck(f"{joint} goes from {low:g} to {high:g} degrees, and stands at {stands[j]:.1f}")
        path, blind = planner.way(stands, end, SLOW / planner.SPEEDS), self._untried(stands)
        if blind and abs(end[j] - stands[j]) > BLIND + 0.01:
            raise Stuck(f"{BLIND:g} degrees at a time and no more, as it cannot be tried first: {blind}. Look at the arm, and go on if it is well")
        verdict, word = None if blind else planner.tried(path, self._room(name), stands=stands), self.way(joint, end[j] - stands[j])
        if verdict and not verdict.ok:
            raise Stuck(f"{joint} cannot go there. After {abs(path[verdict.at][j] - stands[j]):.0f}° of {abs(end[j] - stands[j]):.0f}: {verdict.why}")

        def steps():
            self.says = f"turning {joint} from {stands[j]:.1f} to {end[j]:.1f} degrees{', which was not tried first' if blind else ''}"
            yield from self._plan_for(name)
            yield from self._run(verdict.path if verdict else links.Path_(planner.pulses(path)))
            self.came = f"{joint} turned {word} by {abs(end[j] - stands[j]):.3g}°, and says that it stands at {self._is_at()[j]:.{2 if self._lost(j) else 1}f}°"
        return steps()

    def _ask_for_pin(self, joint):
        if joint not in (*NAMES, ALL):
            raise Stuck(f'there is no joint "{joint}". There are {", ".join(NAMES)}, and {ALL}')

        def steps():
            yield from self._ready()
            self.link.measured.forgets()                        # what was off does not come back to where it sat to a hundredth of a millimetre
            for name in NAMES if joint == ALL else [joint]:
                self.link.doubt(name)
                yield from self._answer("ask for pin")
                yield from self._until(lambda: name in self.link.doubts, KNOWN)
            self.came = f"{'every joint' if joint == ALL else joint}'s zero counts for nothing any more until its pin has been in"
        return steps()

    def _by_word(self):
        """The joints whose zeros count again as soon as a person says so, each with the degrees by which it was turned, or None. One without a stop has to stand where its stripe tells something."""
        may = self.link.may_be_ours
        at = self._is_at() if may else None
        return {name: turned for name, turned in may.items() if name not in OWN["no_stop"] or abs(at[NAMES.index(name)]) <= OWN["stripe"]}

    def _not_by_word(self):
        if self._by_word():
            return ""
        far = [*self.link.may_be_ours]
        return f"more than {OWN['stripe']}° from its 0 the stripe behind {links.listed(far)} tells nothing. Turn it nearer first, switched on weak" if far else NOT_BY_WORD

    def _zeros_are_ours(self, nobody_set_them=False, stripes_are_right=False):
        if no := self._not_by_word():
            raise Stuck(no)
        names = [*self._by_word()]
        if nobody_set_them is not True:
            raise Stuck(f"a person has to say first that nobody has set a zero of {links.listed(names)} with the maker's program since the arm last ran. Ask one, and say nobody_set_them = true when it is so")
        striped = [name for name in names if name in OWN["no_stop"]]
        if striped and stripes_are_right is not True:
            raise Stuck(f"{links.listed(striped)} can have been turned right round, which twists the wires and which no joint can tell. On the green earth wire behind that joint is a ring with a stripe. Ask the "
                        "person whether the stripe is near the top, as it is seen when the arm lies stretched out, and not at the side or below. If it is, say stripes_are_right = true as well")

        def steps():
            for name in names:
                if name in self._by_word():               # gravity may have found something against it meanwhile
                    self.link.ours(name)
                    yield from self._answer("zeros are ours")
            yield from self._until(lambda: not self._by_word(), KNOWN)
            good, still = [name for name in names if name not in self.link.doubts], self.link.zero_words
            if not good:
                raise Stuck(still)
            self.came = f"the zero of {links.listed(good)} counts as before{'. ' + still if still else ''}"
        return steps()

    # ---- a brake that a person holds open, to turn a joint by hand
    def _open_brake(self, joint, somebody_holds_the_arm=False, goes_on=False, let_go=False):
        if joint not in NAMES:
            raise Stuck(f'there is no joint "{joint}". There are {", ".join(NAMES)}')
        if goes_on:
            raise Stuck(f"{joint}'s brake is shut again. Let go, and press anew")
        falls = joint in planner.TEXT["by_hand"]["falls"]
        if falls and somebody_holds_the_arm is not True:
            raise Stuck(f"a person has to say first that somebody holds the arm up: it falls when {joint}'s brake opens. Ask one, and say somebody_holds_the_arm = true when it is so")
        self._held = self.link.now

        def steps():
            link, held = self.link, lambda: self.link.now - self._held < HELD
            try:
                yield from self._ready()
            except Stuck:
                if link.state != "stopped":                     # a joint that does not come on any more is turned by hand all the same
                    raise
            if not held():
                self.came = f"{joint}'s brake stayed shut: it was let go of before"
                return
            self.says, asked, self._opened, self._shut_at = f"opening {joint}'s brake", link.now, joint, None
            link.open_brake(joint, falls)
            yield from self._until(lambda: link.state == "brake open", SOON)
            if link.state != "brake open":
                raise Stuck(link.why or f"{joint}'s brake does not open")
            self._stood, self.says = self._is_at()[NAMES.index(joint)], f"{joint}'s brake is open"
            while held() and link.state == "brake open" and link.sides == "apart":        # else the watch shuts its gates soon, and nothing would get through to the joint
                if link.now - asked >= planner.TEXT["by_hand"]["open"] / 3000:
                    asked = link.now
                    link.open_brake(joint, falls)
                yield
            self.says = f"shutting {joint}'s brake"
            if link.state == "brake open":
                link.shut_brake()
            yield from self._until(lambda: link.state != "brake open", SOON)
            yield from self._until(lambda: False, SHUTS)
            if not link.brake_is_shut:
                raise Stuck(link.why or f"{joint}'s brake is shut: the arm is {link.state}")
            turned = self._is_at()[NAMES.index(joint)] - self._stood
            self.came = f"{joint} was turned by {abs(turned):.0f}° by hand, and its brake is shut" if abs(turned) >= 0.5 else f"{joint}'s brake was open, and is shut again"
            try:
                yield from self._set_up()                       # it stands elsewhere now
            except Stuck:
                pass                                            # why is said as after any stop
        return steps()

    def _is_far(self, degrees):
        """Whether a zero taken there lies so far from the old one that a person has to look twice."""
        return bool(abs(degrees) > self.link.text["new_zero"]["moved"])

    # ---- the magnet marks at the big joints
    def _mark(self, joint, at):
        """What its magnet mark can do for a joint, or None when it has none."""
        if joint not in MARKED:
            return None
        said, known = self.link.magnets.get(joint), self.link.marks.known.get(joint)
        says = "broken" if magnet_marks.broken(said) else "seen" if self.link.marks.field(joint, said) >= MAGNET["seen"] else "not seen"
        beside = self.link.besides.get(joint) if joint in self.link.doubts else 0.0
        return {"learnt": known is not None, "sensor": says, "off": None if known is None or beside is None else round(known["at"] - float(at[NAMES.index(joint)]) - beside, 1)}

    def _turns(self, j, by, beside=0.0, trial=True):
        """One joint by so many degrees at the slow speed. beside = how far it stands from where it says; the way is tried where it really goes."""
        stands, off = self._stands(), self._really() - self._is_at()
        off[j] = beside
        end = stands + by * np.eye(len(NAMES))[j]
        path = planner.way(stands, end, SLOW / planner.SPEEDS)
        verdict = planner.tried(path + off, self._room(self._on()), stands=stands + off) if trial else None
        if verdict and not verdict.ok:
            raise Stuck(f"{NAMES[j]} cannot go there. After {abs((path[verdict.at] - stands)[j]):.0f}° of {abs(by):.0f}: {verdict.why}")
        yield from self._run(links.Path_(planner.pulses(path)))

    def _says(self, joint):
        """mV of its sensor, as soon as the arm stands and it has been heard anew."""
        self.link.passes[joint].clear()
        yield from self._until(lambda: len(self.link.passes[joint]) >= 4, KNOWN)
        said = [mv for _, mv in self.link.passes[joint]][-3:]
        if len(said) < 3 or any(magnet_marks.broken(mv) for mv in said):
            raise Stuck(f"the sensor of {joint}'s magnet mark says nothing: it is broken or its wire is off")
        return sum(said) / len(said)

    def _finds_mark(self, joint, wide, off, rests):
        """Past its magnet once to see where it is, then once each way, slowly. Where the joint says that it stands before it, and the degrees between the edges, `wide` give or take the share `off`.
        rests = what its sensor says without a magnet. It goes no further than _tried_round has tried."""
        j, field = NAMES.index(joint), lambda said: self.link.marks.field(joint, said, rests)
        was = field((yield from self._says(joint)))
        yield from self._turns(j, 1.0, trial=False)
        felt = field((yield from self._says(joint)))
        way, been, beyond, steps = 1.0 if felt >= was else -1.0, felt >= MAGNET["edge"], 0.0, 0
        while beyond <= MAGNET["past"]:                         # the first step past the edge may end right behind it, and the slow pass has to begin clear of it
            steps += 1
            if steps > (wide * (1 + off) + 2 * MAGNET["past"] if been else MAGNET["near"]):
                raise Stuck(f"{joint} turned past where its magnet mark should be, and the sensor did not feel the magnet as it was learnt")
            yield from self._turns(j, way, trial=False)
            felt = field((yield from self._says(joint)))
            steps, been = 0 if felt >= MAGNET["edge"] and not been else steps, been or felt >= MAGNET["edge"]
            beyond = beyond + 1.0 if been and felt < MAGNET["edge"] else 0.0
        places, widths = [], []
        for back in (-way, way):
            self.link.passes[joint].clear()
            yield from self._turns(j, back * (wide * (1 + off) + 2 * MAGNET["past"]), trial=False)
            passed = list(self.link.passes[joint])
            place, is_wide, no = (None, 0.0, "the sensor said nothing on the way") if any(magnet_marks.broken(mv) for _, mv in passed) else \
                magnet_marks.middle([(a, field(mv)) for a, mv in passed], wide, off)
            if no:
                raise Stuck(f"{joint} has passed its magnet mark, but {no}")
            places.append(place)
            widths.append(is_wide)
        if abs(places[0] - places[1]) > MAGNET["again"]:
            raise Stuck(f"{joint} passed its magnet mark twice, and the two places are {abs(places[0] - places[1]):.2f}° apart")
        return sum(places) / 2, sum(widths) / 2

    def _tried_round(self, joint, stands):
        """Raises Stuck when the joint would touch something in what it turns through as it looks for its mark. stands = the arm's angles with this joint before it."""
        j, half = NAMES.index(joint), MARKED[joint]["edges"] * (0.5 + MAGNET["wide"][0]) + 2 * MAGNET["past"]
        ends = [np.array(stands, float) + side * half * np.eye(len(NAMES))[j] for side in (-1, 1)]
        verdict = planner.tried(planner.way(*ends, SLOW / planner.SPEEDS), self._room(self._on()))
        if not verdict.ok:
            raise Stuck(f"{joint} has no room to pass its magnet mark as the arm stands now: {verdict.why}")

    def _sets(self, joint, beside, by=None):
        """The joint turns to where its zero truly is, and takes it there: it stands `beside` degrees further than it says. by: what told that, if it is a first zero only. The arm is on, with no tool."""
        j = NAMES.index(joint)
        for other, to in MARKED.get(joint, {}).get("first", []):
            self.says = f"{other} turns to {to:g}°, to make room for {joint}"
            k, stands = NAMES.index(other), self._stands()
            path, off = planner.way(stands, np.where(np.arange(len(NAMES)) == k, to, stands), SLOW / planner.SPEEDS), beside * np.eye(len(NAMES))[j]
            verdict = planner.tried(path + off, self._room(self._on()), stands=stands + off)
            if not verdict.ok:
                raise Stuck(f"{other} cannot make room for {joint}: {verdict.why}")
            yield from self._run(links.Path_(planner.pulses(path)))
        self.says = f"{joint} turns to its zero"
        yield from self._turns(j, -beside - self._stands()[j], beside)
        yield from self._ask("stop")
        yield from self._comes(("stopped", "ready", "asleep"), ON)
        yield from self._set_up()
        if by:
            self.link.first_zeros.newly(joint, by)
        yield from self._takes_where_it_stands(joint)
        if joint in self.link.doubts:
            raise Stuck(f"{joint} took its zero, and still {self.link.zero_words}")

    def _set_zeros_fine(self, plate_or_probe_changed=False):
        if no := self.link.first_zeros.not_yet(self.plate.known, plate_or_probe_changed is True):
            raise Stuck(no)

        def steps():
            if plate_or_probe_changed is True:
                self.plate.forgets()
            learns, sets = not self.plate.known, {}
            way = FineZero(self.link, self.plate)
            yield from self._touches_plate(way)
            if learns and self.link.first_zeros.by:             # nothing holds these zeros against those that the arm was measured with
                self.link.measured.forgets()
            for name, by in zip(NAMES, way.beside):
                if name in self.link.first_zeros.by:
                    if abs(by) > (WORTH if name != "J6" else WORTH_J6):
                        if self.link.state != "on":
                            yield from self._switch_on()
                        yield from self._sets(name, -by)
                        self.link.marks.forgets(name)           # its link sits a little beside where it sat
                    elif name != "J6":                          # which the plate does not tell. The zero stays as it is, and what the arm knows of its plate and of itself moves along with it
                        self.plate.zero_moved(NAMES.index(name), by)
                        self.link.measured.zero_moved(name, by)
                    self.link.first_zeros.fine(name)
                    sets[name] = abs(by)
            self.came = "the arm has felt its base plate, and goes by it from now on. Its zeros are fine, and jobs can run" if learns else \
                f"the touch probe has set {links.listed(sets)} fine, by {links.listed([f'{by:.2f}°' for by in sets.values()])}. Jobs can run" if sets else \
                f"the base plate and all zeros are where they were, to within {np.abs(way.beside[:5]).max():.2f}°"
        return steps()

    def _measure_arm(self):
        def steps():
            way = Measuring(self.link)
            yield from self._goes(way)
            self.came = way.came
        return steps()

    def _touches_plate(self, way):
        """To its end, and what that says is kept: no job runs while the plate does not fit."""
        first = self.link.first_zeros
        try:
            yield from self._goes(way)
        except Stuck as why:
            self.missed = way.missed
            if way.unfit:
                first.does_not_fit(str(why))
            raise
        self.missed = False
        if way.well:
            return
        for name, by in zip(NAMES, way.beside):
            if name not in first.by and abs(by) > (UNSET if name != "J6" else UNSET_J6):
                first.does_not_fit(f"{name} stands {abs(by):.1f}° beside where it stood when the arm learnt its base plate, and nobody has set its zero since. A link may have slipped on it. Look at its screws, "
                                   "then ask for its pin. No zero is changed", name)
                raise Stuck(first.unfit["why"])
            if name in first.by and abs(by) > MOST:
                raise Stuck(f"{name}'s new zero is {abs(by):.1f}° beside its old one. That is more than another joint can make, so its {'pin was not in all the way' if first.by[name] == 'pin' else 'magnet mark was not the right one'}. "
                            "Ask for its pin. No zero is changed")
        first.fits()

    def _learn_marks(self):
        def steps():
            yield from self._plan_for(None)
            news, learns = [], [joint for joint in MARKED if joint not in self.link.marks.known] or [*MARKED]
            for joint in learns:
                at = MARKED[joint]
                j, stands = NAMES.index(joint), self._stands()
                self.says = f"{joint} turns past its magnet mark, to learn where it is"
                if magnet_marks.broken(self.link.magnets.get(joint)):
                    raise Stuck(f"the sensor of {joint}'s magnet mark says nothing: it is broken or its wire is off")
                there = np.where(np.arange(len(NAMES)) == j, at["stands"], stands)
                self._tried_round(joint, there)
                if abs(stands[j] - at["stands"]) < MAGNET["away"]:
                    yield from self._turns(j, at["stands"] + (MAGNET["away"] if stands[j] >= at["stands"] else -MAGNET["away"]) - stands[j])
                rests, was = (yield from self._says(joint)), self.link.marks.known.get(joint)
                yield from self._turns(j, at["stands"] - self._stands()[j])
                place, wide = yield from self._finds_mark(joint, at["edges"], MAGNET["wide"][0], rests)
                if abs(place - at["stands"]) > MAGNET["drawn"]:
                    raise Stuck(f"{joint}'s magnet mark is at {place:.1f}°, and by the drawing it belongs at {at['stands']:g}. Either its zero is wrong, or the magnet is not in its place")
                self.link.marks.learns(joint, place, wide, rests)
                yield from self._turns(j, at["stands"] - self._stands()[j])
                if was is not None and abs(place - was["at"]) > MAGNET["again"]:
                    news.append(f"{joint}'s is {abs(place - was['at']):.2f}° from where it was")
            self.came = f"the arm knows the magnet mark{'s' if len(learns) > 1 else ''} of {links.listed(learns)}{'. ' + '. '.join(news) if news else ''}"
        return steps()

    def _take_zero(self, joint, pin_is_in=False, looked_again=False):
        if joint not in NAMES:
            raise Stuck(f'there is no joint "{joint}". There are {", ".join(NAMES)}')
        if pin_is_in is not True:
            raise Stuck(f"a person at the arm has to say first that {joint}'s zero pin is in, all the way. Ask one, and say pin_is_in = true when it is: where the joint stands then is its zero for good")

        def steps():
            yield from self._set_up()
            was = self._is_at()[NAMES.index(joint)]
            if self._is_far(was) and looked_again is not True:
                raise Stuck(f"{joint} says that it stands {abs(was):.1f}° from its last zero, and a link that slipped on its joint makes less than 1°. So the pin is not in all the way, or not in {joint}, "
                            f"or the last zero was wrong. Have the person look again. If the pin is in, all the way and in {joint}, say looked_again = true as well")
            self.link.first_zeros.newly(joint, "pin")
            yield from self._takes_where_it_stands(joint)
            self.link.marks.forgets(joint)
            still = f", and still {self.link.zero_words}" if joint in self.link.doubts else ""
            self.came = f"{joint} stands at 0 and keeps that. Before, it said {was:.1f}° there{still}. The pin has to come out before the arm is switched on"
        return steps()

    def _takes_where_it_stands(self, joint):
        """For its zero. It is set up and on its brakes, and starts anew with it."""
        self.says = f"{joint} takes where it stands for its zero, and starts anew"
        self.link.take_zero(joint)
        yield from self._answer("take zero")
        yield from self._until(lambda: self.link.state not in ("ready", "gone"), KNOWN)
        yield from self._comes(("ready", "stopped"), ANEW)
        if self.link.state == "stopped":
            raise Stuck(self.link.why)
        yield from self._until(lambda: self.link.zero != "not known" and joint not in self.link.doubts, KNOWN)

    def _lock_switch_set(self, by_its_gauge=False):
        if by_its_gauge is not True:
            raise Stuck("a person at the arm has to say first that the switch under the lock ring was set by its gauge and its screw is tight. Ask one, and say by_its_gauge = true when it is so")
        self.link.switch.set_anew()
        return iter(())

    def _renew_boards(self):
        """One after the other. A board that does not keep its new one has its old one back, and the others get theirs all the same."""
        names = [name for name, b in self._boards().items() if b["has_new"]]
        about = {b["name"]: b for b in planner.TEXT["board"]}

        def steps():
            self._gets = dict.fromkeys(names, "waits")
            yield from self._ready()
            bad = []
            for name in names:
                self._gets[name] = "comes"
                self.link.renew(name, self._its_program(about[name]))
                self.says = f"the {name} gets its new program"
                began = self.link.now
                while self.link.renewing == "none" or self.link.renews:
                    if self.link.now - began > RENEWED:
                        raise Stuck(f"nothing more is heard of the new program for the {name}: {self.link.why or 'no reason is known'}")
                    self.says = self.link.renew_words or self.says
                    yield
                self._gets[name] = "has it" if self.link.renewing == "kept" else "failed"
                if self.link.renewing != "kept":
                    bad.append(self.link.renew_words)
            yield from self._until(lambda: not any(self._boards()[name]["runs"] == "" for name in names), KNOWN)
            if bad:
                good = len(names) - len(bad)
                raise Stuck(". ".join(bad) + (f". The other {f'{COUNTED[good]} have their new ones' if good > 1 else 'one has its new one'}" if good else ""))
            self.came = f"{links.listed([f'the {name}' for name in names])} {'runs its' if len(names) == 1 else 'run their'} new program{'' if len(names) == 1 else 's'}"
        return steps()

    def _goes(self, way):
        """A tool change, or what leads out of one, to its end."""
        self._moving = True
        while not (way.done or way.failed):
            way.tick()
            self.says = way.says
            yield
        self._moving = False                                    # what comes after it may have to go on the brakes
        if way.failed:
            raise Stuck(way.failed)

    def _take_tool(self, tool):
        if tool not in self.tools:
            raise Stuck(f"there is no {tool} on this bench. There is {links.listed([f"the {t}" for t in self.tools])}")

        def steps():
            new = self.link.switch.stands == "not read yet"
            if tool == PROBE and self.plate.known and self._on() != PROBE:
                way = FineZero(self.link, self.plate, look=True)
                yield from self._touches_plate(way)
                if not way.well:
                    raise Stuck(f"at a first look the base plate did not seem to fit, and then it did, at all its places. The {PROBE} lies in its holder again: ask for it once more")
            else:
                yield from self._goes(Change(self.link, tool))
            self.came = f"the {tool} is on, and its lock was felt to be shut{'. The lock switch stands right' if new and self.link.switch.stands == 'right' else ''}"
        return steps()

    def _put_tool_back(self):
        def steps():
            tool = self._on()
            yield from self._goes(Change(self.link, None))
            self.came = f"the {tool} lies in its holder, and no tool is on"
        return steps()

    def _lead_by_hand(self, turns=False, ends=False):
        if ends:
            raise Stuck("the arm is not led by hand now")
        name = self._on()

        def steps():
            link, about = self.link, planner.TEXT["led"]
            self.says = NOT_YET
            yield from self._plan_for(name)
            carries, said = planner.Weight(self._room(name)), -np.inf
            link.lead("free" if turns else "keeps")
            yield from self._answer("lead")
            self._led = True
            yield from self._until(lambda: link.led != "no", STARTS)
            while self._led and link.led != "no":
                self.says = NOT_YET if link.led == "rests" else "it gives way to a push at its tool"
                if link.now - said >= about["weights"] / 1000:
                    said = link.now
                    link.weights(carries.weighs(link.drawn(self._is_at())))
                yield
            stands = self._led
            link.lead_ends()
            yield from self._answer("lead")
            if link.state != "on":
                raise Stuck(link.why or f"the arm is {link.state}")
            if stands:
                raise Stuck("the arm stands and gives way no more: for a moment nothing told it how heavy it is")
            self.came = "the arm stands where it was led to"
        return steps()

    def _park(self):
        def steps():
            yield from self._goes(Park(self.link))
            yield from self._stop()
        return steps()

    def _lead_out(self):
        def steps():
            if self.link.state != "on":
                yield from self._switch_on()
            way = LeadOut(self.link)
            yield from self._goes(way)
            self.came = f"{way.came}. The arm stands at its rest pose"
        return steps()


def _end(at, j):
    """Where the point is that a person looks at when joint j turns, mm."""
    return (ARM.fk(np.radians(np.where(np.arange(len(at)) <= j, at, 0.0))) @ np.linalg.inv(ARM.home) @ [*ENDS[j], 1.0])[:3]


@dataclass(frozen=True)
class Action:
    begins: Callable
    about: str
    takes: dict = field(default_factory=dict)       # each value by name: its type, whether it is needed, what it is


OWN = planner.TEXT["own_data"]
TOOLS = [t["name"] for t in planner.TEXT["tool"]]
NOT_YET, STARTS = "one second with nobody touching the arm: it finds out how it feels then", 0.1        # and s until the board says that it is led
ZEROED = NAMES.index(planner.TEXT["gravity"]["joint"])
UNHEARD = "the control board has not been heard yet"
NOT_BY_WORD = "no joint waits for that. It is for joints that were only turned without power, or that a new control board has never seen and this computer has"
NO_NEED = "there is no need for it: nothing speaks against where the joints say they stand. Switch it on as usual"
DONE = {"set up": "the joints are set up, and the arm stands on its brakes", "switch on": "the drives hold the arm", "switch on weak": "the drives hold the arm, weak", "stop": "the arm stands on its brakes",
        "park": "the arm stands at its rest pose, on its brakes. To switch it off: press the emergency stop, then the main switch",
        "lock switch set": "the arm has forgotten how the lock ring's switch stood before, and learns it anew from the next tools it takes"}
WHAT = {
    "set up": Action(ByHand._set_up, "The joints get their settings and stay on their brakes, and it is found out whether they stand where they say. Whatever needs it does it by itself: switching on, taking a zero, leading out"),
    "switch on": Action(ByHand._switch_on, "The arm is set up if it is not, the brakes open and the drives hold it where it is"),
    "switch on weak": Action(ByHand._switch_on_weak, "The same for when nobody can tell where a joint stands. If that is the shoulder it gets half its torque. Refused when there is no need, or when the arm sees a tool on it", {
        "tool_is_off": {"type": "boolean", "needed": True, "about": "true when a person at the arm has looked and says that no tool is on it: with one it sinks when stretched out"}}),
    "move": Action(ByHand._move, f"Turns one joint at {SLOW:g} degrees a second and stops there. The way is tried in the simulator first, and refused when the arm would touch something. "
                   f"Where it cannot be tried, no more than {BLIND:g} degrees at a time", {
        "joint": {"type": "string", "needed": True, "choices": NAMES, "about": "which one turns"},
        "by": {"type": "number", "unit": "degrees", "about": "how far from where it stands, + or -. Either this or to"},
        "to": {"type": "number", "unit": "degrees", "about": "the angle it turns to. Either this or by"}}),
    "lead by hand": Action(ByHand._lead_by_hand, "A person takes the arm at its tool and pushes it to another place; let go, it stands there. For the first second nobody touches it. It gives way, no faster than 0.15 m/s, until ends is said or it is "
                           "stopped. It does not look what it is led against. A person at the arm asks for this, with the grip in the other hand, and not somebody from afar", {
        "turns": {"type": "boolean", "about": "true: the tool turns under the hand as well. Left out, it keeps the direction that it has, and only its place is led"},
        "ends": {"type": "boolean", "about": "true: it is where it is to be. It stands there, with its drives on, and gives way no more"}}),
    "take tool": Action(ByHand._take_tool, "The arm takes a tool out of its holder and brings it to its rest pose, by ways that are tried first. If another one is on, that goes into its own holder before. Takes up to a "
                        "minute, slowly at the holder and at full speed elsewhere. With the touch probe it looks at three places whether its base plate, that probe and its own links are as they were, half a minute more. "
                        "If not, it touches all 18 places to tell why, some 4 minutes, and puts the probe back", {
        "tool": {"type": "string", "needed": True, "choices": TOOLS, "about": "which one. Those that are on this bench: tools, in the arm's state"}}),
    "put tool back": Action(ByHand._put_tool_back, "The arm puts the tool that is on into its holder, and goes to its rest pose without one"),
    "park": Action(ByHand._park, "The arm goes to its rest pose with whatever is on, by a way that is tried first, at full speed, and onto its brakes. For when it is done, or before it is switched off: there its brakes have the "
                   "least to hold. A hot tool has to cool down first"),
    "ask for pin": Action(ByHand._ask_for_pin, "A joint, a link or the wires through it were off, or something hit it: its zero counts for nothing until its zero pin has shown it again, and no job runs. The arm notices this by "
                          "itself in some cases only, so a person who knows says it. The arm has to be on its brakes", {
        "joint": {"type": "string", "needed": True, "choices": [*NAMES, ALL], "about": "whose pin is to go in again"}}),
    "take zero": Action(ByHand._take_zero, "A joint's zero pin is in: where the joint stands is its zero from now on, and it keeps that with the power off. The arm has to be on its brakes. "
                        "It is set up as part of this, which takes some 10 seconds", {
        "joint": {"type": "string", "needed": True, "choices": NAMES, "about": "whose pin is in"},
        "pin_is_in": {"type": "boolean", "needed": True, "about": "true when a person at the arm says that this joint's zero pin has gone in all the way"},
        "looked_again": {"type": "boolean", "about": "true when the arm has asked for a second look, and the person has looked and says the same. It asks when the new zero would lie far from the old one"}}),
    "find zeros": Action(ByHand._find_zeros, "The base, the shoulder and the elbow, those of them that have lost their zeros, find their first ones by their magnet marks, from whatever pose the arm lies in and with nobody there: it feels how it "
                         "lies, goes upright first, slowly and softly, looks round for the base's mark, and comes down past the others. The lights blink 10 seconds before it moves, and a person who is there holds the grip and stands 1.2 m away. When something is in its way it goes back a little and waits on "
                         "its brakes. Takes up to 7 minutes. No job runs on these zeros yet: first_zero, in the arm's state, says what is left. The arm has to have learnt the marks before", {
        "somebody_looked": {"type": "boolean", "about": "needed when the gripper is on, or when the arm may have stopped in the middle of a print. true when a person at the arm says that the gripper holds nothing, or that the nozzle hangs free"}}),
    "learn marks": Action(ByHand._learn_marks, "The base, the shoulder and the elbow, or those of them whose magnet mark is not known, each turn slowly past it, and the arm keeps where that is. For each time that a zero "
                          "pin has shown the zero of one of them. No zero may be in doubt or a first one, no tool on, and the arm on"),
    "set zeros fine": Action(ByHand._set_zeros_fine, "The arm takes the touch probe, or goes on with the one that is on, touches the base plate at 18 places, puts the probe back, and sets the zeros that are newly set by what it felt. "
                             "Only then jobs run on them. Before it has ever done so it keeps what it feels, and goes by that from then on. Takes about 5 minutes, and up to 3 more when the shoulder's zero is set. "
                             "Partly at full speed. No zero may be in doubt", {
        "plate_or_probe_changed": {"type": "boolean", "about": "true when a person says that the base plate was off, or that there is another touch probe or another stylus: the arm forgets how it felt the plate before, and learns it anew"}}),
    "measure arm": Action(ByHand._measure_arm, "The arm measures itself, once: it takes the touch probe, touches the base plate and the posts of the two holders on the bench at 140 places, and puts the probe back. From that it "
                          "reckons how far each of its joints sits off its drawn place, keeps that, and goes by it in all its work from then on. Takes about 20 minutes. Partly at full speed. The bench is as for a print, with the gripper's holder empty. No zero may be in doubt or a first one, "
                          "and the arm has to know its base plate"),
    "zeros are ours": Action(ByHand._zeros_are_ours, "Joints that were only turned without power, or that a new control board has never seen and this computer has, keep their zeros, all of them at once and without "
                             "their zero pins. By its own number each is the joint that it was. But whether somebody has set its zero with the maker's program meanwhile, only a person can tell", {
        "nobody_set_them": {"type": "boolean", "needed": True, "about": "true when a person says that nobody has set a zero of these joints with the maker's program since the arm last ran"},
        "stripes_are_right": {"type": "boolean", "about": "needed when J4 or J6 is one of them. true when a person has looked at the ring on the green earth wire behind that joint: its stripe is near the top, as it is seen when the "
                              "arm lies stretched out, and not at the side or below. So the wires are not twisted by a turn"}}),
    "renew boards": Action(ByHand._renew_boards, "Our own boards on the arm that run another program than the one that lies on this computer for them get that one, one after the other, some 13 seconds each. A board tries its new "
                           "program first, and has its old one back if that is no good. The arm has to be on its brakes, and stays there until all of them are done"),
    "lead out": Action(ByHand._lead_out, "After a stop in the middle of a tool change: out of the tool's holder and to the rest pose, with the tool if it is firmly on, else without it. "
                       "The arm is set up and switched on for it if it is not. Goes slowly near the holder and at full speed after that"),
    "lock switch set": Action(ByHand._lock_switch_set, f"A person says: \"{lock_switch.SAID}\". The switch under the lock ring was set again, or there is another one, or another flange: the arm forgets how it stood before. At each tool that it takes it reads "
                              "whether the switch stands right, and takes none when it does not. The arm has to be on its brakes", {
        "by_its_gauge": {"type": "boolean", "needed": True, "about": "true when a person at the arm says that the switch was set by its gauge and that its screw is tight"}}),
    "open brake": Action(ByHand._open_brake, f"A person at the arm turns a joint by hand: its brake opens, its drive stays off, and it shuts {HELD:g} seconds after this was last asked for. It is a button that is held down on the arm's page, "
                        "not something to do for a person from afar", {
        "joint": {"type": "string", "needed": True, "choices": NAMES, "about": "whose brake"},
        "somebody_holds_the_arm": {"type": "boolean", "about": "for J2 and J3, with which the arm falls: true when a person says that somebody holds it up"},
        "goes_on": {"type": "boolean", "about": "true each time but the first: it only keeps open what is open, and opens nothing anew"},
        "let_go": {"type": "boolean", "about": "true: the button is up, and the brake shuts at once"}}),
    "stop": Action(ByHand._stop, "The arm comes to a stand and onto its brakes, whatever goes on. Never refused, and may be said again"),
}
STATE = {
    "arm": "asleep: nothing is known of the joints. ready: set up and on its brakes. on: the drives hold it, and it can move. stopped: on its brakes, and has to be set up again. "
           "gone: the control board does not answer. In between: setting up, looking, switching on, stopping",
    "went_wrong": "why the last thing asked for went no further. Empty: it is done, or still going on",
    "done": "what came of the last thing asked for. Empty: nothing yet, or it is still going on, or it went wrong",
    "doing": "what is going on now of what was asked for. Empty: nothing",
    "asked_for": "the last thing asked for, with what it was given. Empty: nothing yet",
    "moves": "whether the arm moves",
    "why": "why the arm stopped, or cannot go on. Empty: all is well",
    "asked_to_stop": "true when it stands because somebody asked for that, and for no other reason",
    "zero": "which joints may stand elsewhere than they say, and what is to be done. The shoulder, J2, is held against what the arm feels of gravity when it is set up; any joint that was found past its travel, "
            "or woke elsewhere than it stood before, stays in doubt until its zero pin has been in, or a person has said that the zeros are ours, where not_now allows that. Empty: none, or it has not looked yet",
    "first_zero": "which joints have only their first zero: newly set, by their zero pins or their magnet marks. The arm switches on and moves, but runs no job until the touch probe has set them fine. Empty: none",
    "look_first": "why a person has to look at the arm before find-zeros moves it. Empty: nobody has to, or it is not for now",
    "knows_plate": "whether the arm has kept how it feels the base plate with fine zeros. Without that the probe cannot set a zero fine, and the arm learns it at the next time it is asked to",
    "measured": "whether the arm has measured itself: the mm by which the touches missed, as a rule, that it kept back to see how well it came out. null: it has not, and goes by the drawing. Asking for a joint's pin ends it, as a joint or a link was off then",
    "unfit": "why the base plate does not fit what the arm has kept of it, and joint: which joint has slipped, or empty when it is the plate, the probe or its stylus. No job runs until that is settled. null: it fits",
    "probe_missed": "true when the arm, with a first zero, came down beside its touch probe: a person has to put that on by hand, with the arm on its brakes, and then the zeros can be set fine",
    "look_at": "what a person should see to when the arm is off. Nothing stops for it, but with the lock ring's switch out of place the arm takes no tool. Empty: nothing",
    "brake_open": "the joint whose brake a person holds open to turn it by hand. Empty: all are shut",
    "turned": "degrees that this joint was turned since. null: no brake is open",
    "lock_switch": "whether the switch that says that a tool is locked stands right, as the arm read it at the last tool it took. right. out of place: a person has to set it, and the arm takes no tool until then. "
                   "not read yet: it has taken none since that switch was set",
    "tool": "which tool is on",
    "tool_on": "whether the arm sees a tool on it, firmly on or not. false: none, or the wire that tells is broken",
    "tools": "those on the bench that the arm can take",
    "can_now": "what can be asked for now",
    "not_now": "what cannot, each with why",
    "untried": "why the moves of an arm that is on cannot be tried first now, so that a person has to look. Empty: they are",
    "at_rest": "whether the arm stands at its rest pose",
    "holder": "the tool in or over whose holder the arm stands. Empty: none, or nobody can tell",
    "tool_face": "where the arm's end is that the tools are fixed to, in mm: up from the bench, and out from the axis that J1 turns round. null: nobody can tell",
    "control_board": "well. other: its programs were made from another arm/buses.toml than this computer's, so it does nothing for it but stop, and gets its own new ones by USB first. Empty: not heard yet",
    "boards": "for each of our own boards on the arm: runs, which program: its own, the one that lies on this computer for it. another: it works as well. other text: it does not speak as the "
              "control board does, and the arm is not switched on until it has its own. Empty: it is not heard, or this computer has none for it. has_new: whether it can get one now. gets, how that stands: waits, comes, "
              "tries it, has it, failed. Empty: nobody has asked. left: seconds it still has to try it, or null",
    "joints": "for each joint: part, what it turns. degrees, by its own count. from and to, how far it goes. plus and minus, which way a turn by + or - takes the arm as it stands now: up, down, "
              "out from the base or in; for J1, seen from above, and for J4 and J6, seen by somebody who faces the end of the arm, round. doubt, why it may stand elsewhere than it says. may_be_ours, whether a person's word can end that doubt without the zero pin: zeros are ours. turned, by how many "
              "degrees such a joint was turned without power, null: nobody knows, or none. far, whether a zero taken there would lie so far from the last one that a person has to look twice. mark, "
              "for a joint with a magnet mark: learnt, whether the arm knows where it is; sensor: seen, not seen, or broken; off, how many degrees the joint still has to turn to it, or null when nobody can tell. first, whether it has only its first zero, from that mark. by_gravity, where gravity "
              "puts J2 and J3. null: for the others, and before the arm is set up or while the zero is in doubt",
}
