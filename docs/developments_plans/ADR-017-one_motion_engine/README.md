# ADR-017: one engine for every motion of the arm

**Status:** open. Decided by the owner on 2026-12-30, for v2. Software builds it.

**What closes it:** every motion of the arm comes out of one engine and passes its one trial: the powder job, the tool changes, the probe's fetch and its touches, the way up to the zeros, moves by hand, and what both slicers print. The makers it replaces are deleted, not wrapped. Every job's check passes, and no job takes more than a tenth longer than before.

## The owner's words (2026-12-30)

"Can you add the task to unify the motion planar before the end of v2? No optimization is needed but only one generator should live, and any optimization shall built on top of the same engine so we will build up the library as we develop. Intrinsically we will build the usable slicer/generator at the end of the project."

## What there is today

Seven places make motions. Each came with its job.

| Where | Which motions | How a move gets its time | How the joints' angles are chosen | How it is tried |
|---|---|---|---|---|
| `sim/motion.py`, `sim/apps/trickler.py` | the powder job | from the cup's speed | the answer nearest to the one before | its own way: what touches by more than 0.2 mm, and the speeds |
| `sim/apps/tool_change.py`, `Motion` | tool changes, the probe, finding the shells, the ways to and from a print | as short as 0.7 of each joint's speed and 150°/s² allow, or from the tool's speed | the same, written a second time | its own way in the job's script; the planner's trial when the arm's program runs it |
| `Software/planner.py`, `way` | moves by hand, a job led back after a stop | from a share of what the joints may do | needed only along the nozzle | `tried`: every 1.5 mm of it, nothing nearer than 1 mm, each joint's torque, the print as it grows |
| `Software/up_first.py`, `steady` | the way up to the zeros | one speed with short ramps | not needed | the planner's trial, once the arm knows where it stands |
| `toolpath/motion_plan.py`, with `generate.py` and `pipe.py` | prints | as short as the joints and the nozzle allow | the best over the whole path | `toolpath/machine.py`: every point, with the print as it has grown |
| `sim/apps/printer.py` | three test paths over the plate | the nozzle's speed | a rule of its own | its own way |
| `sim/apps/benchy.py` | a Benchy from before the slicer | its own way, as fast as the joints allow | as `printer.py` | as `printer.py`, every 25th point |

## What it becomes

**A job says what has to happen. The engine says how each joint gets there.**

- **A job gives** from where to where, what the arm carries and how that has to be held, how fast the tool may go, what may be touched, and where the arm waits.
- **A slicer gives** places, directions and the speeds it wants. Cutting a part into curved layers and cutting a bent pipe stay two programs in v2. Both hand over the same kind of list.
- **The engine gives back** one path in one form, with the job's own marks beside it. The arm's program, the simulator, the films and the count of how far the wires turn all read that one.

Inside are four things, each of them once: the kinds of way (all joints together, a straight line, along given poses), the choice of the joints' angles, the time, and the trial. They are taken from the best there is today, not written anew: the choice and the time from `toolpath/motion_plan.py`, the trial from `Software/planner.py`, the arm from `arm/kinematics.py`.

**No optimisation in v2.** Finding a way round, keeping clear of the pose where forearm and tool are in one line, and more speed wait in [`docs/todo.md`](../../todo.md), section 5. Each is built into this engine when its turn comes, and then every job has it at once.

**At the end of the project** the engine and its slicers are a path generator that others can use. So nothing in the engine knows of one job, one bench or one tool, from its first day.

## The order of building

Each step lands whole, with the checks of the jobs it moved, and deletes what nothing needs any more.

1. **The engine's face, written into this page:** what a job asks and what it gets, where the engine lives, and which of today's checks hold each job. The master coordinator reads it before any code moves. Recommended: a folder of its own at the root, as `toolpath/`, `sim/` and `Software/` all stand on it.
2. **The engine, with the tool changes and the probe on it.** Most other motions begin or end there. Their slow and feeling parts keep their own speeds.
3. **The powder job,** together with what the next reloading film needs: the real scale, the tallest hopper with its cap off, the cup leaning back ([`docs/todo.md`](../../todo.md), "Films of the arm at work").
4. **Moves by hand and the way up to the zeros.**
5. **Both slicers' prints.**
6. **What is left is deleted,** `sim/motion.py` and `sim/apps/benchy.py` among it. The figures in [`docs/accuracy.md`](../../accuracy.md) that came from that Benchy come from the slicer's.

- **When:** after the stop is tried on v2's power box, and before the powder job gets its new moves and the films are drawn again. The other way round both would be made twice.
- **Whose files:** for this task the parts of `toolpath/` and `sim/apps/` that make, time and try motions are software's. How a part is cut into layers stays with mechanical.
