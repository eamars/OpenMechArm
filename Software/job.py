"""A job on its way to its end: a path that has been tried, kept in a folder, so that a program that starts anew knows what to go on with.

    job = Job.kept(folder, path, tip, stages, tool) writes it. path = what planner.tried() gave; stages as it was given to that: the print's shape as it grows
    runner = Runner(link, folder, lead_back)        at any time, also when the job is half done
    runner.tick()                                   every few milliseconds, after link.tick(). runner.says = what goes on, in words; runner.done

The runner never sets the joints up and never switches them on: after a stop that is a person's to do. Once they are on again it leads the arm back to where the
path was left and goes on from there. The tool the job was planned for has to be on the arm; the runner gives it its supply, and waits when another one is on. lead_back(from, to, heights) has to give a tried path between two postures in degrees, past the print as it is by then, or
None when it finds none.

What is kept: path.npz, written once; where.json, which path number on the board is this job's, and the point it has got to, once a second. The board knows that
better, and is asked first; the file is for the case that both lost their power. It is gone when the job is done.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / "Software"),) if p not in sys.path]

import kept  # noqa: E402
import link as links  # noqa: E402

SEES = 0.5                      # s: so long it may take until the board says that a tool's supply is on its way
NEXT_TO = 0.02                  # degrees: nearer than this the arm counts as standing on a point
EVERY = 1.0                     # s of path between two times it is written down


class Job:
    def __init__(self, folder):
        self.folder = Path(folder)
        with np.load(self.folder / "path.npz") as its:
            self.path, self.tip, self.mark = links.Path_(its["pulses"], bool(its["tested"])), its["tip"].tolist(), int(its["mark"])
            self.tool = str(its["tool"]) or None
            self._begins, self._heights = its["begins"], its["heights"]

    @classmethod
    def kept(cls, folder, path, tip=(0.0, 0.0, 0.0), stages=(), tool=None):
        """tip = the tool's tip, seen from the tool face, mm: the board needs it for the speed rule. tool = its name in arm/buses.toml, None = without one."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(folder / "path.npz", pulses=path.pulses, tested=path.tested, tip=np.asarray(tip, float), tool=tool or "", mark=links.describe.mark(),
                            begins=np.array([at for at, _ in stages], int), heights=np.array([heights for _, heights in stages], np.float32))
        (folder / "where.json").unlink(missing_ok=True)
        return cls(folder)

    def print_at(self, point):
        """The print's height map when the arm is at this point of the path, or None."""
        stage = np.searchsorted(self._begins, point, side="right") - 1
        return self._heights[stage] if stage >= 0 else None

    @property
    def where(self):
        """{"number": the path's on the board, or None, "first": the point it goes on from}"""
        return kept.read(self.folder / "where.json", {"number": None, "first": 0})

    @where.setter
    def where(self, value):
        file = self.folder / "where.json"
        if value is None:
            file.unlink(missing_ok=True)
            return
        kept.write(file, value)


def was_printing(folder):
    """Whether the job in this folder has begun, is not done, and prints: what the arm stood in when it stopped, whatever stopped it."""
    if not (Path(folder) / "where.json").exists():
        return False
    its = Job(folder)
    return its.print_at(its.where["first"]) is not None


class Runner:
    def __init__(self, link, folder, lead_back):
        self.link, self.job, self.lead_back = link, Job(folder), lead_back
        self.where, self.says, self.done, self._tip, self._doing, self._given, self._does = self.job.where, "", False, False, None, None, ""
        self._written = self.where["first"]
        if self.job.mark != link.mark:
            raise ValueError("this job was planned for an arm with other numbers: plan it again")

    def _keep(self, number, first):
        self.where = self.job.where = {"number": number, "first": int(first)}
        self._written = int(first)

    def tick(self):
        link, report = self.link, self.link.report
        if self.done or report is None:
            return
        if self.where["number"] is not None and report["path"] == self.where["number"] and report["reached"] >= self.where["first"]:
            self.where["first"] = report["reached"]
            if report["reached"] - self._written >= EVERY / link.period:
                self._keep(self.where["number"], report["reached"])
        if link.state != "on":
            self._doing, self._tip = None, False
            self.says = f"waits for a person: {link.why or link.state}"
        elif not link.running and link.zero_words:              # every point of a job is in the wrong place then
            self.says = f"waits for a person: {link.zero_words}"
        elif not link.running and link.no_job:
            self.says = f"waits for a person: {link.no_job}"
        elif link.refused:
            self.says = f"the board refuses the path: {link.refused}"
        elif not link.running:
            self._go_on(report)
        else:
            self.says = f"the arm waits on its path: {link.why}" if link.why else self._does

    def _go_on(self, report):
        link, path, first = self.link, self.job.path, self.where["first"]
        link.planned = self.job.tool, tuple(self.job.tip)       # the board may be at it still, from a program before this one
        if first >= path.length - 1:
            self.done, self.says, self.where = True, "done", {"number": None, "first": 0}
            self.job.where = None
            return
        if report["moves"]:                                     # left over from a program before this one
            if report["path"] == self.where["number"]:
                self._run(path, self.where["number"], first, "goes on along its path")
            return
        if self.where["number"] is not None and report["path"] == self.where["number"] and report["holds"]:
            self._run(path, self.where["number"], first, "goes on along its path")
            return
        if not self._tip:                                       # it may have been another tool's
            self._see_to_the_tool()
            return
        stands, point = link.drawn(np.array(report["target"]) / links.PULSES * 360), path.pulses[max(first, 0)] / links.PULSES * 360
        if np.abs(stands - point).max() > NEXT_TO:
            back = self.lead_back(stands, point, self.job.print_at(first))
            if back is None:
                self.says = "finds no way back to its path: lead the arm nearer by hand"
                return
            self._keep(None, first)
            self._run(back, None, 0, "leads the arm back to its path")
            return
        number = report["path"] % (2**32 - 1) + 1
        self._keep(number, first)
        self._run(path, number, max(first, 0), "goes along its path")

    def _see_to_the_tool(self):
        link, wants = self.link, self.job.tool
        on, state = (link.tool["name"], link.tool["state"]) if link.tool else (None, "unseen")
        if self._doing:
            if link.answer is not None:
                self._tip, self._doing = self._doing == "tool" and link.answer == "done", None
        elif wants and link.tool and link.tool["power"] == "unsafe":
            self.says = f"waits for a person: {link.tool_words}"
        elif wants and link.switch.wrong and link.locked != wants:              # put on by hand, and only the switch says that it is locked
            self.says = f"waits for a person: {link.switch.wrong}"
        elif on != wants or state not in (("off", "on") if wants else ("none", "unseen")):              # "coming" and "silent" pass by themselves
            self._given = self._given if on == wants and state in ("coming", "silent") else None
            self.says = f"waits for {'the ' + wants if wants else 'the tool to be taken off'}: {link.tool_words}"
        elif state == "off" and self._given is not None and link.now - self._given < SEES:
            self.says = f"waits for the {wants}: {link.tool_words}"
        elif state == "off" and self._given is not None:        # once and not again: there may be a short in it
            self.says = f"the {wants} was given its supply and does not have it: " + (link.tool_words if link.tool["power"] == "failed" and "tube" in link.tool_words else "take it off and put it on again, or another one")
        elif state == "off":
            link.ask("tool power", [1])
            self._doing, self._given = "tool power", link.now
        else:
            link.plan_for(wants, self.job.tip)
            self._doing = "tool"

    def _run(self, path, number, first, says):
        self.link.run(path, first=first, number=number)
        self.says = self._does = says
