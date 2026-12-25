"""A person moves the arm, or an agent for one: set it up, switch it on, turn one joint slowly, stop it. For the first set-up, for a joint's zero pin, for a look.

    arm = ByHand(link)
    arm.state()                         how the arm stands, all of it in words, and for each thing that can be asked for whether it may be now, or why not. STATE says what is what
    arm.do("move", joint="J2", by=-5)   begins it. "" when it has begun, else why not, and then nothing has happened
    arm.tick()                          every few milliseconds, after link.tick()
    arm.says, arm.done, arm.failed      what goes on; and at its end that it is done, or why it went no further

WHAT, at the end, is what can be asked for. Software/serve.py offers the same over HTTP and describes it from there.

A move is tried first against everything the arm could touch, as every path is (planner.py). When that cannot be, as a joint may stand elsewhere than it says or the arm is too
near to something already, it goes BLIND degrees at a time and no further, and says so: whoever asks for it has to look.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

import planner
from change import LeadOut, Room, holder_at
from steps import Steps, Stuck, links
from tool_change import ARM, REST_DEG

SLOW = 5.0                      # degrees/s, any joint: 60 mm/s at the tool of the arm stretched out
BLIND = 5.0                     # degrees at a time where nobody has tried it: 60 mm there
APART, AWAKE, READY, KNOWN, ON, ANEW = 20.0, 4.0, 5.0, 1.5, 3.0, 15.0       # s: until the watch knows that the computer's side and the arm's are not joined, which it tries first of all; until the joints have woken up; until they have their settings; until gravity has been asked as well; until they are switched on
NAMES = [j["name"] for j in planner.JOINTS]


class ByHand(Steps):
    def __init__(self, link):
        super().__init__(link)
        self.done, self._rooms, self._moving = True, {}, False

    # ---- how it stands
    @property
    def busy(self):
        return not (self.done or self.failed)

    def state(self):
        link, may = self.link, {what: self.may(what) for what in WHAT}
        known = link.report is not None and link.state not in ("asleep", "setting up", "gone")
        at = self._is_at() if known else [None] * len(NAMES)
        face = ARM.fk(np.radians(at))[:3, 3] if known and link.zero == "agrees" else None
        tool = None if face is None else holder_at(face)
        place = "the rest pose" if known and np.abs(at - REST_DEG).max() < 0.5 else f"in or over the {tool}'s holder" if tool else ""
        return {"arm": link.state, "went_wrong": self.failed, "done": self.came if self.done else "", "doing": self.says if self.busy else "", "moves": bool(link.report and link.report["moves"]),
                "why": link.why if link.report else UNHEARD, "zero": link.zero_words, "tool": link.tool_words if link.report else UNHEARD,
                "can_now": [what for what in WHAT if not may[what]], "not_now": {what: why for what, why in may.items() if why},
                "place": place, "tool_face": None if face is None else {"up": round(float(face[2])), "out": round(float(np.hypot(face[0], face[1])))},
                "joints": {name: {"degrees": round(float(a), 2) if known else None, "from": None if self._lost(j) else float(low), "to": None if self._lost(j) else float(high)}
                           for j, (name, a, (low, high)) in enumerate(zip(NAMES, at, planner.LIMITS))}}

    def may(self, what):
        """"" when it can be asked for now, else why not."""
        link, state = self.link, self.link.state
        if what == "stop":
            return ""
        if link.report is None or link.gone:
            return link.why if link.report else UNHEARD
        if self.busy or link.running or link.report["moves"]:
            return f"the arm is busy{': ' + self.says if self.busy and self.says else ''}. It can be stopped"
        if what == "set up":
            return "the arm is on. Stop it first" if state == "on" else "" if state in ("asleep", "ready", "stopped") else f"the arm is {state}"
        if what in ("move", "lead out"):
            return "" if state == "on" else f"the arm is not switched on, it is {state}"
        if what == "take zero":
            return "" if state in ("ready", "stopped") else "the arm is on. Stop it first, so that it stands on its brakes" if state == "on" else f"the arm has to be set up first, it is {state}"
        if state != "ready":
            return "the arm is on already" if state == "on" else f"the arm has to be set up first, it is {state}"
        if what == "switch on":
            return link.zero_words
        if not link.zero_words:
            return "there is no need for it: nothing speaks against where the joints say they stand. Switch it on as usual"
        return "" if self._bare() else f"take the tool off first: {link.tool_words}"

    def _lost(self, j):
        """Its limits count from a zero that is in doubt, so nobody knows where they are. It is weak then, and its stops stand that."""
        return j == ZEROED and NAMES[j] in self.link.doubts

    def _blind(self):
        lost = self.link.doubts
        return f"nobody can tell whether {links.listed(lost)} {'stands where it says' if len(lost) == 1 else 'stand where they say'}" if lost else ""

    def _bare(self):
        return self.link.tool is None or self.link.tool["state"] in ("none", "unseen")

    # ---- what can be asked for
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
        self.says, self.done, self.failed, self.came, self._moving, self._steps = "", False, "", f"{what}: done", what in ("move", "lead out"), steps
        return ""

    def _still_well(self):
        if self.link.state == "gone" or self._moving and self.link.state != "on":
            raise Stuck(f"the arm has stopped while {self.says or 'it was to move'}: {self.link.why or self.link.state}")

    def _stop(self):
        self.link.ask("stop")
        self.says = "stopping"
        return self._comes(("stopped", "ready", "asleep"), ON)

    def _comes(self, states, seconds):
        yield from self._until(lambda: self.link.state in states, seconds)
        if self.link.state not in states:
            raise Stuck(f"the arm is {self.link.state}: {self.link.why or 'no reason is known'}")

    def _set_up(self):
        def steps():
            began = self.link.now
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

    def _switch_on(self):
        def steps():
            self.says = "switching on"
            yield from self._ask("switch on")
            yield from self._comes(("on",), ON)
        return steps()

    def _switch_on_weak(self, tool_is_off=False):
        if tool_is_off is not True:
            raise Stuck("a person at the arm has to say first that no tool is on it. Ask one, and say tool_is_off = true when they have looked: weak and stretched out the arm sinks with a tool on")

        def steps():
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
        j, stands, tool = NAMES.index(joint), self._stands(), self.link.tool
        if not self._bare() and tool["name"] is None:
            raise Stuck(self.link.tool_words)
        name, end = tool["name"] if tool else None, stands.copy()
        end[j] = float(to) if by is None else stands[j] + float(by)
        low, high = planner.LIMITS[j]
        if not min(low, stands[j]) <= end[j] <= max(high, stands[j]) and not self._lost(j):
            raise Stuck(f"{joint} goes from {low:g} to {high:g} degrees, and stands at {stands[j]:.1f}")
        path = planner.way(stands, end, SLOW / planner.SPEEDS[j])
        room = self._rooms.get(name) or self._rooms.setdefault(name, Room(name or "hotend", bool(name)))
        near = room.blocker(np.radians(stands))
        blind = self._blind() or (f"the arm stands too near to something: {near}" if near else "")
        if blind and abs(end[j] - stands[j]) > BLIND + 0.01:
            raise Stuck(f"{BLIND:g} degrees at a time and no more, as it cannot be tried first: {blind}. Look at the arm, and go on if it is well")
        verdict = None if blind else planner.tried(path, room, stands=stands)
        if verdict and not verdict.ok:
            raise Stuck(f"{joint} cannot go there: {verdict.words}")

        def steps():
            self.says = f"turning {joint} from {stands[j]:.1f} to {end[j]:.1f} degrees{', which was not tried first' if blind else ''}"
            yield from self._plan_for(name)
            yield from self._run(verdict.path if verdict else links.Path_(planner.pulses(path)))
            self.came = f"move: {joint} stands at {self._is_at()[j]:.1f} degrees"
        return steps()

    def _take_zero(self, joint, pin_is_in=False):
        if joint not in NAMES:
            raise Stuck(f'there is no joint "{joint}". There are {", ".join(NAMES)}')
        if pin_is_in is not True:
            raise Stuck(f"a person at the arm has to say first that {joint}'s zero pin is in, all the way. Ask one, and say pin_is_in = true when it is: where the joint stands then is its zero for good")

        def steps():
            yield from self._set_up()
            was = self._is_at()[NAMES.index(joint)]
            self.says = f"{joint} takes where it stands for its zero, and starts anew"
            self.link.take_zero(joint)
            yield from self._answer("take zero")
            yield from self._until(lambda: self.link.state not in ("ready", "gone"), KNOWN)
            yield from self._comes(("ready", "stopped"), ANEW)
            if self.link.state == "stopped":
                raise Stuck(self.link.why)
            yield from self._until(lambda: self.link.zero != "not known" and joint not in self.link.doubts, KNOWN)
            still = f", and still {self.link.zero_words}" if joint in self.link.doubts else ""
            self.came = f"take zero: {joint} stands at 0 and keeps that. Before, it said {was:.1f} degrees there{still}. The pin has to come out before the arm is switched on"
        return steps()

    def _lead_out(self):
        def steps(way):
            while not (way.done or way.failed):
                way.tick()
                self.says = way.says
                yield
            if way.failed:
                raise Stuck(way.failed)
            self.came = f"lead out: {way.came}. The arm stands at its rest pose"
        return steps(LeadOut(self.link))


@dataclass(frozen=True)
class Action:
    begins: Callable
    about: str
    takes: dict = field(default_factory=dict)       # each value by name: its type, whether it is needed, what it is


ZEROED = NAMES.index(planner.TEXT["gravity"]["joint"])
UNHEARD = "the control board has not been heard yet"
WHAT = {
    "set up": Action(ByHand._set_up, "The joints get their settings and stay on their brakes. Needed after the power has come on and after every stop"),
    "switch on": Action(ByHand._switch_on, "The brakes open and the drives hold the arm where it is"),
    "switch on weak": Action(ByHand._switch_on_weak, "The same for when nobody can tell where a joint stands. If that is the shoulder it gets half its torque. Refused when there is no need, or when the arm sees a tool on it", {
        "tool_is_off": {"type": "boolean", "needed": True, "about": "true when a person at the arm has looked and says that no tool is on it: with one it sinks when stretched out"}}),
    "move": Action(ByHand._move, f"Turns one joint at {SLOW:g} degrees a second and stops there. The way is tried in the simulator first, and refused when the arm would touch something. "
                   f"Where it cannot be tried, no more than {BLIND:g} degrees at a time", {
        "joint": {"type": "string", "needed": True, "choices": NAMES, "about": "which one turns"},
        "by": {"type": "number", "unit": "degrees", "about": "how far from where it stands, + or -. Either this or to"},
        "to": {"type": "number", "unit": "degrees", "about": "the angle it turns to. Either this or by"}}),
    "take zero": Action(ByHand._take_zero, "A joint's zero pin is in: where the joint stands is its zero from now on, and it keeps that with the power off. The arm has to be on its brakes. "
                        "It is set up as part of this, which takes some 10 seconds", {
        "joint": {"type": "string", "needed": True, "choices": NAMES, "about": "whose pin is in"},
        "pin_is_in": {"type": "boolean", "needed": True, "about": "true when a person at the arm says that this joint's zero pin has gone in all the way"}}),
    "lead out": Action(ByHand._lead_out, "After a stop in the middle of a tool change: out of the tool's holder and to the rest pose, with the tool if it is firmly on, else without it. "
                       "Goes slowly near the holder and at full speed after that"),
    "stop": Action(ByHand._stop, "The arm comes to a stand and onto its brakes, whatever goes on. Never refused, and may be said again"),
}
STATE = {
    "arm": "asleep: nothing is known of the joints. ready: set up and on its brakes. on: the drives hold it, and it can move. stopped: on its brakes, and has to be set up again. "
           "gone: the control board does not answer. In between: setting up, looking, switching on, stopping",
    "went_wrong": "why the last thing asked for went no further. Empty: it is done, or still going on",
    "done": "what came of the last thing asked for. Empty: nothing yet, or it is still going on, or it went wrong",
    "doing": "what is going on now of what was asked for. Empty: nothing",
    "moves": "whether the arm moves",
    "why": "why the arm stopped, or cannot go on. Empty: all is well",
    "zero": "which joints may stand elsewhere than they say, and what is to be done. The shoulder, J2, is held against what the arm feels of gravity when it is set up; any joint that was found past its travel "
            "stays in doubt until its zero pin has been in. Empty: none, or it has not looked yet",
    "tool": "which tool is on",
    "can_now": "what can be asked for now",
    "not_now": "what cannot, each with why",
    "place": "where the arm stands, when that is a place it knows: the rest pose, or a tool's holder. Empty: elsewhere, or nobody can tell",
    "tool_face": "where the arm's end is that the tools are fixed to, in mm: up from the bench, and out from the axis that J1 turns round. null: nobody can tell",
    "joints": "each joint's angle in degrees by its own count, and from where to where it goes. null: not known before the arm is set up, or, of J2, while its zero is in doubt",
}
