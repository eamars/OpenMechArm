# ADR-017: one engine for every motion of the arm

- **Asked:** Can one program make and try every motion of the arm, in place of one for each job?
- **Came out:** Yes: `moves/engine.py` makes them, `moves/trial.py` tries each before it is run, and the older programs are deleted. Two slow turns in the search for the zeros cannot be tried first. The powder job takes up to 13 % longer; prints take as long as before.
- **When:** 2026-12-30
- **Subject:** Control and motion

**Status:** closed, 2026-12-30. Decided by the owner that day, for v2; built by software.

**What closed it:**

| Asked for | Found |
|---|---|
| Every motion of the arm comes out of one engine and passes its one trial | The powder job, the tool changes, the probe's fetch and its touches, the search for the shells, the way up to the zeros, moves by hand, the way back after a stop, and what both slicers print come out of [`moves/engine.py`](../../../moves/engine.py) and are tried by [`moves/trial.py`](../../../moves/trial.py). Two kinds of slow turn cannot be tried first, as the arm does not know yet where it stands: up to the upright, and the search for the base's mark |
| The makers it replaces are deleted, not wrapped | Of the table below nothing is left. The last to go were `toolpath/motion_plan.py`, `sim/motion.py` and `sim/apps/benchy.py` |
| Every job's check passes | The checks of the table "Which checks hold each job" |
| No job takes more than a fifth longer than before | The powder job takes up to 13 % longer, as its cup is not hurried for a figure. Tool changes and touches are shorter, and the prints take as long as before |

## The owner's words (2026-12-30)

"Can you add the task to unify the motion planar before the end of v2? No optimization is needed but only one generator should live, and any optimization shall built on top of the same engine so we will build up the library as we develop. Intrinsically we will build the usable slicer/generator at the end of the project."

## What there was

Nine places made motions when this was decided. Each came with its job. What the order of building below calls done has left this table's makers for the engine.

| Where | Which motions | How a move gets its time | How the joints' angles are chosen | How it is tried |
|---|---|---|---|---|
| `sim/motion.py`, `sim/apps/trickler.py` | the powder job | from the cup's speed | the answer nearest to the one before | its own way: what touches by more than 0.2 mm, and the speeds |
| `sim/apps/tool_change.py`, `Motion` | tool changes, the probe, finding the shells, the ways to and from a print | as short as 0.7 of each joint's speed and 150°/s² allow, or from the tool's speed | the same, written a second time | its own way in the job's script; the planner's trial when the arm's program runs it |
| `Software/planner.py`, `way` | moves by hand, a job led back after a stop | from a share of what the joints may do | needed only along the nozzle | `tried`: every 1.5 mm of it, nothing nearer than 1 mm, each joint's torque, the print as it grows |
| `Software/up_first.py`, `steady` | the way up to the zeros | one speed with short ramps | not needed | the planner's trial, once the arm knows where it stands |
| `toolpath/motion_plan.py`, with `generate.py` | prints in curved layers | as short as the joints and the nozzle allow | the best over the whole path | `toolpath/machine.py`: every point, with the print as it has grown |
| `toolpath/pipe.py` | the bent pipe | the same, from `motion_plan.py` | a choice of its own: one turn of the nozzle for each layer | its own way: every point, among the holders, with the pipe as it has grown |
| `toolpath/machine.py`, `detour` | the ways through the air between two lines of a print, where the straight one is blocked | with the print | searched for, posture by posture | as it is searched |
| `sim/apps/printer.py` | test paths over the plate | the nozzle's speed | a rule: elbow up, J5 on one side. Both slicers take their answers by it too | its own way, every 5th point |
| `sim/apps/benchy.py` | a Benchy from before the slicer | its own way, as fast as the joints allow | as `printer.py` | as `printer.py`, every 25th point |

Beside these, three programs turn a motion's rows into rows closer together, each its own way: `Software/planner.py`, `Software/change.py` and `sim/apps/trickler.py`.

## What it becomes

**A job says what has to happen. The engine says how each joint gets there.**

- **A job gives** from where to where, what the arm carries and how that has to be held, how fast the tool may go, what may be touched, and where the arm waits.
- **A slicer gives** places, directions and the speeds it wants. Cutting a part into curved layers and cutting a bent pipe stay two programs in v2. Both hand over the same kind of list.
- **The engine gives back** one path in one form, with the job's own marks beside it. The arm's program, the simulator, the films and the count of how far the wires turn all read that one.

Inside are four things, each of them once: the kinds of way (all joints together, a straight line, along given poses), the choice of the joints' angles, the time, and the trial. They are taken from the best there is today, not written anew: the choice and the time from `toolpath/motion_plan.py`, the trial from `Software/planner.py`, the arm from `arm/kinematics.py`.

**No optimisation in v2.** Finding a way round, keeping clear of the pose where forearm and tool are in one line, and more speed wait in [`docs/todo.md`](../../todo.md), section 5. Each is built into this engine when its turn comes, and then every job has it at once.

**At the end of the project** the engine and its slicers are a path generator that others can use. So nothing in the engine knows of one job, one bench or one tool, from its first day.

## The engine's face

**Where it lives:** `moves/`, a folder at the root. (Not `motion/`: as long as `sim/motion.py` is there, a program could take the one for the other.) `engine.py` makes a motion, `trial.py` tries one, and `around.py` finds the few ways of a print through the free air where the straight one is blocked. They read the arm from `arm/`: its shape, how far, how fast and how hard each joint may turn. They import nothing from `sim/apps/`, `toolpath/`, `Software/` or `film/`.

**What a job asks:**

```python
way = Motion(stands, tip, share=0.7)    # where the arm stands, six angles; the working point of what it carries, seen from the tool face
way.joints(there)                       # all joints together, to six angles or to a pose
way.line([0, 0, -15], speed=15)         # straight, the tool keeping its direction
way.along(poses, speed=80)              # along given poses, one speed or one for each
way.wait(0.4)
way.mark("lifted")                      # a name for this moment
path = way.path()
verdict = tried(path, scene, stands)
```

- **Three limits a stretch may be given, and no other:** `speed`, mm/s of the tip; `gentle`, mm/s² of the tip (the cup of powder, the nozzle); `seconds`, at least (the lock ring, the pour, a small layer). `share`, how much of what the joints may do is used, holds for the whole motion (moves by hand, tool changes). Every stretch begins and ends at rest. Inside `along` nothing stops.
- **For prints `along` also takes six angles for each place.** A slicer does not know from the start how the nozzle is held, as it may turn about itself and lean a little. It asks for a few places along the path which ways of holding it are free, says what it likes less, and `choose()` picks for all of them together. Then it looks at what lies between, cuts out what is blocked, and asks again.
- **`scene`** is the simulator's model of what stands round the arm. The job builds it, and it knows what is meant to meet: a tool and its holder, the cup and its base, the probe and what it feels.
- **What else changes on the way** goes along in the path as columns of the job's own: which tool is on the arm, how the lock ring stands, how far the print has grown. Before each look the trial tells the scene what they say.

**What it gets:** a `Path`: times, six angles for each, and the marks. From row to row each joint follows a curve that has its speed at both. Where that curve would lead the tool more than 0.02 mm off the straight way, as at a corner of a print, it goes straight. `path.every(period)` gives the rows for the board's cycle. It is kept in the `path.npz` of today, and a job adds columns of its own, such as the plastic. Where the arm cannot go, the engine says at which place, and what is in the way. The verdict is the planner's of today.

**What is taken, and the little that has to change in it:**

| Inside | From | Change |
|---|---|---|
| choice of the angles | `motion_plan.py`, `choose` | Where a job gives whole poses there is nothing to choose: elbow up and J5 on the side where the arm stands leave one set of angles for each. So that one rule takes the place of today's three, and the choice comes in with the prints, whose nozzle may turn. What a print dislikes, a lean or little room to turn, comes with its answers and not from inside |
| time | `motion_plan.py`, `timed` | It counts along the tip's way in mm. When J6 turns the lock ring, or the cup tips over its lip, the tip stands still and there is no way to count. So it counts along the rows |
| trial | `Software/planner.py`, `tried` | What is meant to meet, and what changes on the way, both from the tool change's own check. The planner knew only the growing print |
| the joints' acceleration | `arm/sizing.py`, 180°/s² | The tool change's own 150 goes |

**Not in it:** the control board's stops, and motions that end at a touch. After either the job asks anew from where the arm stands. What the powder does stays with the powder job's simulation.

**Tried on today's motions, without moving code** (2026-12-30; each joint at 180°/s², the tool changes at 0.7 of their joints' speed and 1000 mm/s² of the tip; waits of the tool changes left out):

| Job | Today, s | By the engine's time, s |
|---|---|---|
| gripper taken, put back | 16.1, 16.0 | 10.3, 10.2 |
| touch probe taken, put back | 24.6, 24.5 | 15.0, 14.9 |
| hot tool taken, put back | 10.9, 10.8 | 7.6, 7.5 |
| the plate touched at 25 points | 69.7 | 50.6 |
| the shells found by touch | 37.3 | 30.6 |
| powder to shell 1, shell 10, hopper | 26.9, 31.6, 25.5 | 27.6, 31.6, 26.1 |

- **The powder job, as it goes by the engine: shell 1, shell 10 and the hopper take 29, 32 and 29 s,** up to 13 % longer than before. One figure holds for every way of the cup, 600 mm/s² at most. Before, the shortest way asked 1,200 of it, and the long ones began more softly than now. It tilts no faster than before. In the simulation the cup slips 1.7 mm at most, of 3 allowed.
- **Nothing in the powder job comes nearer than 1 mm** but the cup to its base, so the planner's rule can hold it (tried for shells 1, 5 and 10 and the hopper).
- **Today's pour has a jolt that no check sees:** as the cup passes level its way down ends at once, from 46 mm/s to nothing. The engine slows down for it.

**Which checks hold each job:**

| Step | Job | Checks |
|---|---|---|
| 2 | tool changes, probe | `sim/apps/tool_change.py`, `sim/change_check.py`, `sim/fine_check.py`, `sim/shapes_check.py`, `CAD/probe/try_probes.py`, `CAD/carriers/try_heads.py` |
| 2 | finding the shells | `sim/apps/shell_tray.py find` |
| 3 | powder | `sim/apps/trickler.py ten`, `sim/apps/trickler.py hopper` |
| 4 | by hand, led back after a stop | `sim/serve_check.py`, `sim/limits_check.py`, `sim/marks_check.py`, `sim/job_check.py` |
| 4 | the way up | `sim/up_first_check.py` |
| 5 | prints | `toolpath/check.py`, `toolpath/pipe.py`, `sim/job_check.py`, `sim/apps/printer.py` |

**What deleting meets:**

- `sim/apps/printer.py` also holds the hot plate, the hot tool and the build volume, which eleven programs read. That stays. Its rule for the angles was the same as the engine's, to the last digit, and has gone.
- `follow` in `arm/kinematics.py` was the powder job's choice of the angles. Nothing called it any more.
- `arm/measuring.py` took the arm's sag from `sim/apps/benchy.py`. Those lines are in `sim/dynamics.py` now, and give the same figures.
- The search for a way through the air is in the engine as it was, as today's prints need it. It is not offered to other jobs.

## The order of building

Each step lands whole, with the checks of the jobs it moved, and deletes what nothing needs any more.

1. **Done. The engine's face, written into this page:** what a job asks and what it gets, where the engine lives, and which of today's checks hold each job. The master coordinator reads it before any code moves. Recommended: a folder of its own at the root, as `toolpath/`, `sim/` and `Software/` all stand on it.
2. **Done. The engine, with the tool changes and the probe on it.** Most other motions begin or end there. Their slow and feeling parts keep their own speeds.
3. **Done. The powder job,** together with what the next reloading film needs: the real scale, the tallest hopper with its cap off, the cup leaning back ([`docs/todo.md`](../../todo.md), "Films of the arm at work").
4. **Done. Moves by hand, the way back to the path after a stop, and the way up to the zeros.** Their slow moves stay at 5° a second. After a stop the nozzle now leaves the print, and comes back to it, in a straight line. The engine brakes the base harder than the old maker did, and that showed a fault in the control board: it took the braking for a shoulder that no longer stands where it says. Both processors now look at gravity only while the base stands still too.
5. **Done. Both slicers' prints.** They take as long as before. The trial looks at the way between two points of a print as well, which only the job's own program did before. That showed that the engine's curve could lead the nozzle 0.2 mm off its line where the wrist begins to turn fast, so now it keeps to 0.02 mm for every job. For the trial a layer stands from the beginning of its first line, not from the end of the layer below, or it would refuse a good path.
6. **Done. What was left is deleted,** `sim/motion.py` and `sim/apps/benchy.py` among it. The figures in [`docs/accuracy.md`](../../accuracy.md) that came from that Benchy stay as they are, with the place of the script that summed them.

- **When:** after the stop is tried on v2's power box, and before the powder job gets its new moves and the films are drawn again. The other way round both would be made twice.
- **Whose files:** for this task the parts of `toolpath/` and `sim/apps/` that make, time and try motions are software's. How a part is cut into layers stays with mechanical.
