# Films of the arm

A film shows a job as the simulator ran it, drawn by Fusion from the real solids: the milled parts, EYOU's joints, our boards, the powder machine. The simulator says where everything stands, 25 times a second; nothing in between is made up, and nothing is posed by hand.

The same moments are drawn from outside and from each of the arm's six cameras: from where the camera is at that moment, with its angle of view and its 1280 x 800 pixels.

## Making one

Fusion is taken first, as [`AGENTS.md`](../AGENTS.md) says, and given back every few minutes. The arm's own assembly in Fusion is neither opened nor changed: the film has a document of its own, which is thrown away.

1. `python film/scene.py <the job's path.npz> --machine=<the powder machine's STEP file>` writes the scene. The job's own script writes the `path.npz`: `python sim/apps/trickler.py 8 --out=out/software/film` is one charge, 29.5 seconds.
2. In Fusion, one short call after the other: `new`, `bring` for the blocks, `dress`, `held`, then `shots` until none are left, then `close`. The top of [`film_fusion.py`](film_fusion.py) says what each does. After a `close` the same begins again, and `shots` goes on where it stopped.
3. `python film/compose.py check` tells whether the arm stands in every view where the simulator has it, `python film/compose.py beside <file.png>` puts each camera's picture beside the simulator's own, `python film/compose.py films <folder>` makes a film of each view, and `python film/compose.py together <film.mp4>` one film of them all, the cameras' as small pictures in the one from outside.

## The lock of a tool, seen close

The pictures of [`tool-change.md`](../docs/tool-change.md) and two films, putting a tool back and taking it, are made the same way by [`lock.py`](lock.py), from the lock's own parts, whole and cut open:

1. `python film/lock.py run`, then `python film/lock.py scene`.
2. In Fusion `use("out/software/lock/scene")`, then `new`, `bring`, `shots` until none are left, `close`. Nearly 1,900 pictures take three and a half minutes; `shots(0, 18)` takes only what the page's own pictures need, in seconds.
3. `python film/lock.py pictures` and `python film/lock.py films`.

The page's what-ifs, one picture each, come from [`what_if.py`](what_if.py). [`what_if_cases.py`](what_if_cases.py) is the list: what is wrong, the moment that is shown, and the words beside it.

1. `python film/what_if.py run`, or `run <case>` for one alone, then `python film/what_if.py scene`. `try` draws them coarsely without Fusion, to see whether the eye stands well.
2. In Fusion the same calls with `use("out/software/lock/what-if")`. Its scene uses the blocks of the lock's own as well: bring those first, then its own. 58 pictures take 11 seconds, bringing the blocks a minute.
3. `python film/what_if.py pictures`. A change of words alone needs only this.

## The way they are drawn

**The viewport's own picture,** shaded with drawn edges as in the assembly manual. From outside, at 1920 x 1080, a picture takes 0.4 s; from the six cameras, all of one moment, 1.1 s. So one charge of 29.5 s in all seven views takes 22 minutes of Fusion, bringing the scene in four times included. The owner chose it over ray tracing after seeing both (2026-12-26). It is sharp, and lids and cup can be seen through, so the powder shows.

Fusion's ray tracer was tried on the same scene. In Fusion's own window it takes 6 to 9 s a picture, 2.5 to 4 hours for a minute of film; as a program beside Fusion, 40 to 55 s a picture. Neither lets the powder be seen through the cup.

## Real models and stand-ins

`python film/scene.py list --machine=<...>` names every single thing in the reloading scene. In short, for both films:

| Reloading | Today | A real model |
|---|---|---|
| Milled and printed parts, tool mount, gripper's body and jaws, holders | real | `CAD/` |
| Six joints | real | `Hardware/vendor/models/` |
| Our boards, with their parts | real | `Hardware/boards/` |
| Powder machine and its shield, controller and display | real | the OpenTrickler project, `A&D FX Shield v3.step`. The shield's front cover is off |
| Powder cup | real, 3 mm too high | the job uses the lower one, of which there is only a print file |
| Shells, their block and the funnels | real, a proposal | `sim/apps/shell_tray.py` |
| **Scale**, A&D FX-120i | a box, its size assumed | A&D's [product page](https://aandd.jp/products/weighing/balance/toploader/fz-i_fx-i.htm) gives one only to who fills in a form about themselves. It names the size, 193 x 262.5 x 85.5 mm |
| **Computer**, its USB hub and isolator | boxes | the kit: [NVIDIA's download centre](https://developer.nvidia.com/embedded/downloads). Hub and isolator are not chosen as products |
| **Cameras** and their lenses | boxes and rods | Arducam's page of the B0385 is said to list a 3D drawing; it opens only by hand in a browser |
| Gripper's motor, DM-J4310-2EC | real, where the file was fetched | [`DM-J4310-2EC-3D-20261130.stp`](https://github.com/dmBots/DM-J4310-2EC/tree/master/models/3d) from its maker's repository, no licence stated. It goes to `out/software/film/makers/motor/`; without it the motor is a stand-in |
| **Gripper's rails**, MGN9H | drawn from their sheet | the parts list names no maker. The springs and the pinion do not move |
| **Converter** 48 to 24 V | a box | parts libraries have the series; XP Power's own page shows none |
| Joints' plugs, cable ties, standoffs, lugs, switch, spring stacks | boxes, rods and rings of the right size | not needed at this distance |
| Wires, screws | round rods along their real ways; plain heads and shanks | not needed at this distance |
| Bench | a slab | the owner chooses the bench |
| Printed skin | left out | when it fits the arm again |
| Mast of the bench camera | a bar with the real head, the camera on it a stand-in | `CAD/carriers/`. Left out of the view from outside, where it would stand right before the eye |
| Power box, stop buttons | left out, no part in this job | mock-ups |

| Printing, besides the arm | Today | A real model |
|---|---|---|
| **Hotend, extruder, fans, duct and frame** | boxes and rods of the pair that was given up ([ADR-007](../docs/developments_plans/ADR-007-hotend_feed/README.md)) | drawn with the new tool. The Orbiter v3.0's model is linked on [its maker's page](https://www.orbiterprojects.com/so3/), CC BY-NC-SA; none of the v3.5 was found. Of the Rapido HF only models by users were found |
| Hotend's board | real | `Hardware/boards/hotend-board/` |
| **Hot plate** | a slab, assumed | not chosen |
| **Filament's tube, spool and its holder** | rods and rings | drawn with the new tool |
| Printed part | grows as lines of plastic in the simulator's film; not yet brought to Fusion | from the sliced path |
| Touch probe in its holder | the probe is rods, its tool plate and holder are real | the probe is not chosen |

**A maker's model does not go into this repository** unless its terms allow it. It stays beside the scene in `out/`, where the scene is written too.
