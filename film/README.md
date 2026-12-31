# Films of the arm

A film shows a job as the simulator ran it, drawn by Fusion from the real solids: the milled parts, EYOU's joints, our boards, the powder machine. The simulator says where everything stands, 25 times a second; nothing in between is made up, and nothing is posed by hand.

The same moments are drawn from outside and from each of the arm's three cameras, the one at the wrist, the one on the mast and the one low in front: from where the camera is at that moment, with its own angle of view and its own shape of picture, 1280 x 720 for the wrist's and 1280 x 800 for the two others.

**Only what is ready is shown.** [`arm/ready.toml`](../arm/ready.toml) says what is drawn as it is made, or is its maker's own model; plain boxes that stand in for a bought thing are left out. What becomes ready there is in the next film by itself, the printed skin too. What stands beside the arm for a job is not on that list: the table below says what it is.

**The cables are those that are laid,** [`Hardware/cables`](../Hardware/cables/README.md), and each section's move with it. They meet in the middle of the joints' bores. In the reloading job the two ends of a wire come up to 6 mm apart there, 38 mm or more inside the joint, where no eye reaches: so no joint may be shown see-through. The wires do not give as a joint turns, as they do on the arm. Cables without a drawn way are left out.

## Making one

Fusion is taken first, as [`AGENTS.md`](../AGENTS.md) says, and given back every few minutes. The arm's own assembly in Fusion is neither opened nor changed: the film has a document of its own, which is thrown away.

1. `python film/scene.py <the job's path.npz> --machine=<the powder machine's STEP file> --scale=<the scale's>` writes the scene. The job's own script writes the `path.npz`: `python sim/apps/trickler.py 8 --out=out/software/film` is one charge, 31 seconds. `--bare` leaves the printed skin off, so that the cables are seen: the film of a job is made with the skin and without it, each from a scene of its own, `--out=<folder>`, which `use("<folder>")` in Fusion and `--scene=<folder>` of `compose.py` then name. `--strand` takes the pictures from outside and from close by the cables at elbow and wrist, riding with the arm, instead of by its cameras.
2. In Fusion, one short call after the other: `new`, `bring` for the blocks, `dress`, `held`, then `shots` until none are left, then `close`. The top of [`film_fusion.py`](film_fusion.py) says what each does. After a `close` the same begins again, and `shots` goes on where it stopped.
3. `python film/compose.py check` tells whether the arm stands in every view where the simulator has it, `python film/compose.py beside <file.png>` puts each camera's picture beside the simulator's own, `python film/compose.py films <folder>` makes a film of each view, and `python film/compose.py together <film.mp4>` one film of them all, the cameras' as small pictures in the one from outside.

## A job in several pieces

The reloading job's film has four pieces: the arm takes the gripper, charges a shell, pours a charge that came out too big back into the hopper, and puts the gripper back. [`job.py`](job.py) joins them; each begins where the one before it ends, and `job.py` stops if a joint would jump there. Each is a motion with pictures of its own, drawn once; all share the same blocks.

1. `python film/job.py run` lets the simulator run them all, in about two minutes.
2. `python film/job.py things --machine=<...> --scale=<...>`, then `python film/job.py scene`; both with `--bare` for the version without the skin.
3. In Fusion as above, all pieces in one document: `use("out/software/film/job/with-skin/take gripper")`, `new`, `bring`, `dress`, `held`, `shots` until none are left, then `use` the next piece, `dress`, `held` and `shots` again.
4. `python film/compose.py check --scene=<the piece's folder>` for a charge and the overcharge, as all pieces share the same blocks and cameras; then `python film/job.py film <film.mp4>`. The wrist's camera sees the funnels' see-through lid close by, whose edge is a faint double line there. A single FAIL of that view a few pixels aside, with a fit far below 70, comes from it.

The eye outside is the same in all four, turned so that it sees the arm reach up to the hopper and go to the holders, and the block of shells whole. So the cameras' pictures stand one over the other at the right, not at the foot.

## A print

The arm lies stretched out, less than 10 mm over the bench, and three of its joints are new. One thing is asked for, and it goes upright, finds the zeros of base, elbow and shoulder by their magnet marks and goes to rest. Then the touch probe sets them fine on the base plate, the arm takes the hot tool, prints a pipe that bends from upright to level, and puts the tool back. [`print_job.py`](print_job.py) runs all of it up to the print as one simulation, with the control board's own program and real contact at both holders, and cuts it into pieces that share the same blocks. The print itself is the path of [`toolpath/pipe.py`](../toolpath/pipe.py), as that script tried it, and the tool's way back is the one that `sim/apps/tool_change.py` plans. The slow ways are shown faster than they are; the line under each title says how much.

The pipe grows in one picture a layer, 54 minutes in 16 seconds. Of each layer the moment is taken at which the arm stands nearest to where it stood in the picture before, so that it glides and does not jump about. The plastic comes in 68 bands of about 1.2 mm, not line by line, each seen from the middle of the time it takes. Heating up is not shown.

1. `python film/print_job.py run`, some ten minutes. `try` then draws a sheet of coarse pictures without Fusion.
2. `python toolpath/pipe.py` and `python sim/apps/tool_change.py --print=out/toolpath/pipe`, then `python film/print_job.py pipe`, `things` and `scene`.
3. In Fusion as above, all pieces in one document, beginning with `use("out/software/film/print/1 up")`. The pipe's bands are blocks like the others: `bring("pipe 000")` to `bring("pipe 067")` after `use` of "4 the pipe grows", and `bring("pipe, whole")` after that of "4 from the print". Some 14,300 pictures take 35 minutes.
4. `python film/compose.py check --scene=<the piece's folder>` for two or three of them, as all pieces share the same blocks and cameras; one takes some minutes. The check does not know the plastic. So for the wrist's camera, which has little else before it while the pipe is there, it says "too few to tell", or FAIL where the pipe covers the edge that it compares; both with a fit far below the 70 or so of a true one. Then `python film/print_job.py film <film.mp4>`. Each view becomes a film of its own beside it. With `4` after the file's name it is the print alone.

`python film/print_job.py older` says, without Fusion and in two minutes, which pieces show something that is drawn otherwise by now: all of a piece, or only one camera's view of it. It makes the blocks and the scenes anew beside the old ones and holds them against what each picture was drawn from. The motions it takes as they were run: after a change of the programs, a holder or the base plate, `run` comes first.

## The arm's zeros

A film for [`zeroing.md`](../docs/zeroing.md), 109 seconds: a new control board asks for all six zero pins; the power goes while the arm moves; a joint that wakes elsewhere than it stood is doubted, until its pin has been in. The simulator runs it with the control board's own program and the steps of the arm's page. [`zeroing_film.py`](zeroing_film.py) makes it in twelve pieces, each with its title, without the skin and without the things on the bench. The pin is pink so that it is seen; a real one is bare steel.

1. `python film/zeroing_film.py run`. `try` then draws a sheet of coarse pictures without Fusion, to see whether both eyes stand well.
2. `python film/zeroing_film.py things`, then `python film/zeroing_film.py scene`.
3. In Fusion as above, all pieces in one document, beginning with `use("out/software/film/zeroing/1 J2")`. Nearly 5,000 pictures take 25 minutes.
4. `python film/zeroing_film.py film <film.mp4>`.

## The lock of a tool, seen close

**The what-ifs' pictures and both films still show the old lock,** with its latch and its springs.

The pictures of [`tool-change.md`](../docs/tool-change.md) and two films, putting a tool back and taking it, are made the same way by [`lock.py`](lock.py), from the lock's own parts, whole and cut open. The page's pictures are of the hotend's holder, the films of the touch probe's, and the films show one of the screws' heads and one of the ring's ramps close by as well:

1. `python arm/noted.py film/lock.py run`, then `python arm/noted.py film/lock.py scene`.
2. In Fusion `use("out/software/lock/scene")`, then `new`, `bring`, `shots` until none are left, `close`. Nearly 3,000 pictures take five minutes; `shots(0, 19)` takes only what the page's own pictures need, in seconds.
3. `python arm/noted.py film/lock.py pictures`, and `python film/lock.py films`.

**Run through `arm/noted.py`, each step keeps what it was made from,** and Fusion's script writes the same beside its pictures. So after a change run steps 1 and 3 first: a block that is the same as before keeps its file, and step 3 says whether Fusion has to draw anything again. If it has to, take the old `pictures/` folder of that scene away before step 2.

The page's what-ifs, one picture each, come from [`what_if.py`](what_if.py). [`what_if_cases.py`](what_if_cases.py) is the list: what is wrong, the moment that is shown, and the words beside it.

1. `python arm/noted.py film/what_if.py run`, or `python film/what_if.py run <case>` for one alone, then `python arm/noted.py film/what_if.py scene`. `try` draws them coarsely without Fusion, to see whether the eye stands well.
2. In Fusion the same calls with `use("out/software/lock/what-if")`. Its scene uses the blocks of the lock's own as well: bring those first, then its own. 58 pictures take 11 seconds, bringing the blocks a minute.
3. `python arm/noted.py film/what_if.py pictures`. A change of words alone needs steps 1 and 3, some five minutes, and not Fusion.

## The arm's picture

The picture at the top of the repo's [`README.md`](../README.md) comes from [`arm_picture.py`](arm_picture.py): the arm alone, from both sides, drawn by Fusion from the same solids. Its top lists the three steps, some four minutes together.

## The way they are drawn

**The viewport's own picture,** shaded with drawn edges as in the assembly manual. From outside, at 1920 x 1080, a picture takes 0.4 s; from a camera 0.2 s. So one charge of 31 s from outside and from the three cameras takes about a quarter of an hour of Fusion, by these figures, bringing the scene in included. The owner chose it over ray tracing after seeing both (2026-12-26). It is sharp, and lids and cup can be seen through, so the powder shows.

Fusion's ray tracer was tried on the same scene. In Fusion's own window it takes 6 to 9 s a picture, 2.5 to 4 hours for a minute of film; as a program beside Fusion, 40 to 55 s a picture. Neither lets the powder be seen through the cup.

## Real models and stand-ins

`python film/scene.py list --machine=<...> --scale=<...>` names every single thing in the reloading scene. In short, for both films:

| Reloading | Today | A real model |
|---|---|---|
| Milled and printed parts, tool mount, gripper's body and jaws, holders | real | `CAD/` |
| Six joints | real | `Hardware/vendor/models/` |
| Our boards, with their parts | real | `Hardware/boards/` |
| Powder machine and its shield, controller and display | real | the OpenTrickler project, `A&D FX Shield v3.step`. The shield's front cover is off |
| Powder hopper, the 200 mm one, its cap off | real | a plain tube, drawn by the sizes of that project's `hopper_body_200mm.stl`. The machine's file has the 100 mm one with a cap on it: both are left out |
| Powder cup | real, 3 mm too high | the job uses the lower one, of which there is only a print file |
| Shells, their block and the funnels | real, a proposal | `sim/apps/shell_tray.py` |
| Scale, A&D FX-123i | real, where its file is given | A&D's own model, `and_fx123i_scale.step`, lies in the OpenTrickler project beside the machine's. It is A&D's and not in this repository. Without it the scale is a few boxes of its outer sizes, those the simulator has |
| **Computer** and what is plugged into it | left out, its tray is there | the kit: [NVIDIA's download centre](https://developer.nvidia.com/embedded/downloads). The isolator is not chosen as a product |
| **Cameras** and their lenses | left out; the wrist's bracket is there. What they see is drawn all the same | Arducam's page of the B0385 is said to list a 3D drawing; it opens only by hand in a browser |
| Gripper's motor, DM-J4310-2EC | real, where the file was fetched | [`DM-J4310-2EC-3D-20261130.stp`](https://github.com/dmBots/DM-J4310-2EC/tree/master/models/3d) from its maker's repository, no licence stated. It goes to `out/software/film/makers/motor/`; without it the motor is a stand-in |
| **Gripper's rails**, MGN9H | drawn from their sheet | the parts list names no maker. The springs and the pinion do not move |
| Cables, with the plugs on their ends | real, those that are laid | `Hardware/cables/` |
| Cable ties, lugs, lock switch | left out | not needed at this distance |
| Screws, standoffs | plain, in their real sizes | not needed at this distance |
| Bench | its top, as large and thick as it is laid out | its frame is not chosen |
| Printed skin | real. `--bare` leaves it off | `CAD/skin/` |
| Mast of the bench camera, post of the front one | left out | the camera on each is a stand-in, and mast or post would stand there alone |
| Power box, stop buttons | left out, no part in this job | mock-ups |

| Printing, besides the arm | Today | A real model |
|---|---|---|
| Hot tool: its plates, wedge and duct ([ADR-007](../docs/developments_plans/ADR-007-hotend_feed/README.md)) | real | `CAD/wrist/`, `CAD/carriers/` |
| Printhead, Orbiter | real, where the file was fetched; without it the tool is shown without its head. Of the v3.0: none of the v3.5 was found, which is 0.5 mm wider | `SmartOrbiterMockup.zip` from [its maker's repository](https://github.com/LorinczElectronics/Smart-Orbiter-SO3/tree/main/3D%20CAD), whose licence file is CC0; linked on [its page](https://www.orbiterprojects.com/so3/). The STEP file in it goes to `out/software/film/makers/orbiter/` |
| Hot tool's blower and wires | left out | the blower is a stand-in, the wires are not laid |
| Hotend's board | real | `Hardware/boards/hotend-board/` |
| **Hot plate** | a slab in the size it is laid out with | not chosen |
| Filament's tube, spool and its holder | left out | their places are not settled |
| Printed part | the pipe in bands, cut from its true shape | `toolpath/pipe.py` |
| Touch probe in its holder | its tool plate, its foot and its holder are real; the probe is one of its kind, in the sizes a dealer gives. Its cable is left out | the probe is not chosen, and its cable not laid |

**A maker's model does not go into this repository** unless its terms allow it. It stays beside the scene in `out/`, where the scene is written too.
