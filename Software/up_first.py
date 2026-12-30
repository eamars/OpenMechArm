"""The arm finds its zeros from any pose, with nobody there: up first. docs/developments_plans/ADR-016-safe_zero says why this way, and what was counted of it.

What Software/by_hand.py asks for as "find zeros". The boards on the links feel which way is down, whatever the joints say of themselves:
  0. nothing moves. An arm that may hold or touch something waits for a person; the lights blink
  1. the shoulder turns until the upper arm is upright, then the elbow until the forearm is. All else stays as it was found
  2. so the arm needs little room, and the base may look for its magnet mark all round
  3. down again past the marks of elbow and shoulder, as far as they want one. Each way is tried in the simulator first, as the arm knows by then where it stands
Each joint pushes no harder than the weight it holds and a little more. One that does not come along any more has something in its way: the arm goes back a little and stands on its brakes. It ends
there as well whenever it cannot go on.
"""

from __future__ import annotations

import numpy as np

import buses
import job as jobs
import planner
from magnet_marks import MAGNET, MARKED
from steps import Stuck, links
from tool_change import REST_DEG

NAMES = [j["name"] for j in planner.JOINTS]
BASE, SHOULDER, ELBOW = range(3)
UP = {SHOULDER: -90.0, ELBOW: 0.0}      # degrees at which the upper arm stands upright, and the forearm then too
TURNS = {BASE: "the arm", SHOULDER: "the upper arm", ELBOW: "the forearm"}
SLOWLY = 5.0 / planner.SPEEDS    # of what each joint may do: 5 degrees/s
SOON = 10.0                     # s that the lights blink before anything moves
BACK = 5.0                      # degrees that the arm goes back on its path when something is in its way
AGAIN = 0.1                     # s between two times that the joints are told how hard they may push
ROUND = 320.0                   # degrees: more than the base turns between its stops
BESIDE = 10.0                   # degrees past where a mark should be that it is looked for: what gravity may be beside the truth, and a little
LEANS = planner.TEXT["gravity"]["agrees"]
GRIPPER, HOTEND = "gripper", "hotend"
LOST = ("another joint", "set anew", "elsewhere", "in doubt")        # words of [says] zero for which a magnet mark is as good as the pin: the joint's count is gone, and the metal is as it was


class UpFirst:
    job = None                                                  # the folder of the job that the arm is on, if there is one (job.py). None: this program knows of no such place
    _soft = False                                               # whether it is under way like this

    def _why_it_waits(self, looked):
        """Why the arm must not go up by itself, or ""."""
        tool = self.link.tool
        if tool is None or tool["state"] not in ("none", *links.FIRM):
            return f"nobody can tell whether a tool hangs in its holder: {self.link.tool_words or 'the forearm board does not say'}"
        if looked:
            return ""
        if tool["name"] == GRIPPER:
            return "the gripper may hold something, and on its way up the arm would turn that upside down. Somebody has to look, and take out what it holds"
        if tool["name"] == HOTEND and self.job is None:
            return "nobody can tell whether the arm stopped in the middle of a print. Its nozzle may be stuck in the plastic then. Somebody has to look, and free it"
        if tool["name"] == HOTEND and jobs.was_printing(self.job):
            return "the arm stopped in the middle of a print, and its nozzle may be stuck in the plastic. Somebody has to look, and free it"
        return ""

    def _no_use(self):
        """Why no joint could find its zero by its magnet mark now, or ""."""
        doubts = [name for name in MARKED if name in self.link.doubts]
        if any(self.link.doubts[name] in LOST for name in doubts):
            return ""
        return f"the magnet mark does not count for {links.listed(doubts)} now: a link or its magnet may have been changed. The zero pin shows its zero" if doubts else \
            "it is for a base, a shoulder or an elbow that has lost its zero, and none has"

    def _no_gravity(self):
        """Why nobody can tell how the two links stand, or ""."""
        for which in ("joint", "also"):
            down = buses.gravity(which=which)
            boards = [planner.TEXT["board"][down[k]["board"]]["name"] for k in ("below", "above")]
            if NAMES[down["joint"]] not in self.link.besides or any(self.link.boards.get(b, {"state": "silent"})["state"] != "there" for b in boards):
                return f"the arm has to feel how it stands, and the {boards[0]} or the {boards[1]} says nothing"
        lean = self.link.leans[planner.TEXT["board"][buses.gravity()["below"]["board"]]["name"]]
        return f"the board behind the shoulder feels itself {abs(lean):.0f}° from upright, and it stands upright however the arm lies. It sits loose, or two boards were taken for each other" if abs(lean) > LEANS else ""

    # ---- moving softly
    def _tells_limits(self):
        holds = planner.weighs(self._really(), self._room(self._on()))
        self._told = self.link.now
        self.link.limits({NAMES[j]: holds[j] for j in (BASE, SHOULDER, ELBOW)})

    def _softly(self, steps):
        """Does these steps, and tells the joints meanwhile what they hold."""
        while True:
            try:
                next(steps)
            except StopIteration as end:
                return end.value
            if self.link.running and self.link.answer is not None and self.link.now - self._told >= AGAIN:
                self._tells_limits()
            yield

    def _on_softly(self):
        yield from self._ready()
        self._tells_limits()
        yield from self._answer("limits")
        if self.link.zero_words:
            self.link.switch_on_weak()
            yield from self._answer("switch on weak")
        else:
            yield from self._ask("switch on")
        yield from self._comes(("on",), 3.0)
        yield from self._plan_for(self._on())
        self._moving = self._soft = True

    def _off(self):
        self._moving = False
        yield from self._ask("stop")
        yield from self._comes(("stopped", "ready", "asleep"), 3.0)

    def _on_its_brakes(self, steps):
        """Does these steps, and when they cannot go on the arm does not stay switched on for that."""
        try:
            yield from steps
        except Stuck:
            self.link.running = False
            if self.link.state == "on" or self._lit and self.link.state == "ready":
                yield from self._off()                          # the lights blink no more either
            raise

    def _along(self, path, sees=None):
        """Along a path. "" = it is there; "sees" = sees() was true on the way; "behind" = a joint does not come along any more."""
        path.until = "behind"
        for _ in super()._run(path):
            if sees and sees():
                self.link.running = False                       # nothing more is sent, and the arm comes to a stand on its path
                yield from self._until(lambda: not self.link.report["moves"], 2.0)
                return "sees"
            yield
        return "" if self.link.touched is None else "behind"

    def _goes_back(self, path):
        """From where it stands on this path, back along it a little."""
        rows, stands = path.pulses / links.PULSES * 360, self._stands()
        been = rows[:np.abs(rows - stands).max(axis=1).argmin() + 1]
        clear = np.flatnonzero(np.abs(been - stands).max(axis=1) >= BACK)
        yield from super()._run(links.Path_(planner.pulses(planner.way(stands, been[clear[-1] if len(clear) else 0], SLOWLY))))      # it is still behind as this begins

    def _run(self, path):
        """As ever, but under way like this the arm goes back from what is in its way, and waits for a person."""
        if not self._soft:
            yield from super()._run(path)
            return
        came = self._stands()
        if (yield from self._along(path)) == "behind":
            late, far = np.abs(self._stands() - self._is_at()).argmax(), np.abs(self._is_at() - came).max()
            yield from self._goes_back(path)
            raise Stuck(f"{NAMES[late]} does not come along any more as {self.says}. After {far:.0f}° something is in its way, or it is heavier than the arm knows. "
                        "The arm has gone back a little and stands on its brakes. Somebody has to look")

    def _by(self, j, by):
        """The path of one joint by so many degrees."""
        stands = self._stands()
        return links.Path_(planner.pulses(planner.way(stands, stands + by * np.eye(len(NAMES))[j], SLOWLY)))

    def _way(self, to, says):
        """All joints to there, tried first."""
        self.says, off, stands = says, self._really() - self._is_at(), self._stands()
        path = planner.way(stands, np.asarray(to, float) - off, SLOWLY)
        verdict = planner.tried(path + off, self._room(self._on()), stands=stands + off)
        if not verdict.ok:
            raise Stuck(f"the arm stands upright and cannot go on: {verdict.why}")
        yield from self._run(links.Path_(planner.pulses(path)))

    # ---- what is done, one after the other
    def _goes_upright(self):
        for j in (SHOULDER, ELBOW):
            self.says = f"{TURNS[j]} goes upright"
            by = UP[j] - self._really()[j]
            if abs(by) > 0.5:
                yield from self._run(self._by(j, by))

    def _shown_by_its_mark(self, joint, ways):
        """The joint looks for its magnet that way, or else the other, and takes its zero by it."""
        j, mark = NAMES.index(joint), self.link.marks.known[joint]
        self.says = f"{TURNS[j]} looks for the magnet mark of {joint}"
        sees = lambda: joint in self.link.magnets and self.link.marks.field(joint, self.link.magnets[joint], mark["rests"]) >= MAGNET["seen"]
        how = "sees" if sees() else ""
        for by in ways:
            if how == "sees":
                break
            path = self._by(j, by)
            how = yield from self._along(path, sees)
            if how == "behind":                                 # at the base's stop, or at a thing in its way: it is looked for on the other side
                yield from self._goes_back(path)
        if how != "sees":
            raise Stuck(f"{joint} has turned as far as it comes and has not seen its magnet mark. Something is in its way, or its zero pin has to show its zero")
        place, _ = yield from self._finds_mark(joint, mark["wide"], MAGNET["wide"][1], mark["rests"])
        self._moving = False
        yield from self._sets(joint, mark["at"] - place, "mark")

    def _find_zeros(self, somebody_looked=False):
        def steps():
            link, self._told, self._lit = self.link, -np.inf, False
            if link.state == "on":
                yield from self._off()
            yield from self._ready()
            lost = [name for name in MARKED if link.doubts.get(name) in LOST]
            unknown = [name for name in lost if name not in link.marks.known]
            if no := self._no_use():
                raise Stuck(no)
            if unknown:
                raise Stuck(f"the arm has never learnt where the magnet mark{'s' if len(unknown) > 1 else ''} of {links.listed(unknown)} {'are' if len(unknown) > 1 else 'is'}. Their zero pins show it")
            yield from self._until(lambda: not self._no_gravity(), 1.5)
            if no := self._no_gravity() or self._why_it_waits(somebody_looked is True):
                raise Stuck(no)
            self.says = "the lights blink: the arm is about to move by itself"
            yield from self._ask("soon", 1)
            self._lit = True
            yield from self._until(lambda: False, SOON)
            yield from self._on_softly()
            yield from self._softly(self._goes_upright())
            if "J1" in lost:
                yield from self._softly(self._shown_by_its_mark("J1", (ROUND, -ROUND)))
            others = [name for name in link.doubts if name not in lost]
            if others and lost != ["J1"]:
                raise Stuck(f"the arm stands upright. Before it can go down, {links.listed(others)} {'have' if len(others) > 1 else 'has'} to show {'their zeros' if len(others) > 1 else 'its zero'} by the zero pin")
            for joint in ("J3", "J2"):
                if joint in lost:
                    j = NAMES.index(joint)
                    yield from self._on_softly() if link.state != "on" else iter(())
                    yield from self._softly(self._way([*self._really()[:3], *REST_DEG[3:]], "the wrist turns to where the arm has room to fold"))
                    to = self._really()
                    to[j] = link.marks.known[joint]["at"]
                    past = np.copysign(BESIDE, to[j] - self._really()[j])
                    self._can_go(j, to[j] + past)
                    yield from self._softly(self._shown_by_its_mark(joint, (to[j] + past - self._really()[j],)))
            if not link.doubts:
                yield from self._on_softly()
                yield from self._softly(self._rests())
                yield from self._off()
            self.came = (f"{links.listed(lost)} have their first zeros from their magnet marks, and keep them with the power off. The touch probe still has to set them fine" if len(lost) > 1 else
                         f"{lost[0]} has its first zero from its magnet mark, and keeps it with the power off. The touch probe still has to set it fine") + ", and no job runs before"
        return self._on_its_brakes(steps())

    def _can_go(self, j, to):
        """Raises Stuck when this joint would touch something on its way there, by where the arm truly stands."""
        stands = self._really()
        verdict = planner.tried(planner.way(stands, np.where(np.arange(len(NAMES)) == j, to, stands), SLOWLY), self._room(self._on()))
        if not verdict.ok:
            raise Stuck(f"the arm stands upright, and {TURNS[j]} cannot go down to the magnet mark of {NAMES[j]}: {verdict.why}")

    def _rests(self):
        """Upright once more, and from there to the rest pose."""
        now, rest = self._stands(), REST_DEG
        for to in ([now[0], UP[SHOULDER], *now[2:]], [now[0], UP[SHOULDER], UP[ELBOW], *rest[3:]], [rest[0], UP[SHOULDER], UP[ELBOW], *rest[3:]], [rest[0], UP[SHOULDER], *rest[2:]], rest):
            if np.abs(self._stands() - to).max() > 0.05:
                yield from self._way(to, "the arm goes to its rest pose")
