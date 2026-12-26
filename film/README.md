# Films of the arm

A film shows a job as the simulator ran it, drawn by Fusion from the real solids: the milled parts, EYOU's joints, our boards, the powder machine. The simulator says where everything stands, 25 times a second; nothing in between is made up, and nothing is posed by hand.

## Making one

Fusion is taken first, as [`AGENTS.md`](../AGENTS.md) says, and given back afterwards. The arm's own assembly in Fusion is neither opened nor changed: the film has a document of its own, which is thrown away.

1. `python film/scene.py <the job's path.npz> --from=11.5 --to=16.5` writes the scene for these seconds of the job. The job's own script writes the `path.npz`.
2. In Fusion, one short call after the other: `new`, `bring` for each block, `dress`, `held`, then the pictures, then `close`. The top of [`film_fusion.py`](film_fusion.py) says what each does.
3. `python film/compose.py <film.mp4> canvas` makes the film, and `python film/compose.py check canvas` tells whether its arm stands where the simulator had it.

## Which way

Measured on this scene, about 2,700 shapes, with the computer shared with other work.

| | A picture | A minute of film | What it looks like |
|---|---|---|---|
| **Ray tracer in Fusion's window** (`canvas`): **for the films** | 6 to 7 s with the computer to itself, 9 on average while others worked | 2.5 to 4 hours | metal, shadows and reflections. As large as Fusion's window, about 1500 x 830, made into 1280 x 720; its grain is taken out afterwards |
| Viewport (`shots`): for rehearsals, and to see into things | 0.3 s | 8 minutes | shaded with drawn edges, like the assembly manual, 1920 x 1080. Lids and cup can be seen through |
| Ray tracer beside Fusion (`render`): for a single large picture | 40 to 55 s | 16 hours | as the first, in any size. 15 s of each picture go into handing the scene over, whatever its quality |

- **`render` is given a file name, always.** Without one Fusion sends the picture to Autodesk's cloud. The code does so; a call by hand has to.
- **Neither ray tracer lets the powder be seen through the cup or a lid.** Where that matters, the viewport shows it, or the lid stays off.

## Real models and stand-ins

`python film/scene.py list` names every single thing in the reloading scene. In short, for both films:

| Reloading | Today | A real model |
|---|---|---|
| Milled and printed parts, tool mount, gripper's body and jaws, holders | real | `CAD/` |
| Six joints | real | `Hardware/vendor/models/` |
| Our boards, with their parts | real | `Hardware/boards/` |
| Powder machine and its shield, controller and display | real | the OpenTrickler project, `A&D FX Shield v3.step`. The shield's front cover is off |
| Powder cup | real, 3 mm too high | the job uses the lower one, of which there is only a print file |
| Shells, their block and the funnels | real, a proposal | `sim/apps/shell_tray.py` |
| **Scale**, A&D FX-120i | a box, its size assumed | A&D's [product page](https://aandd.jp/products/weighing/balance/toploader/fz-i_fx-i.htm) offers "Download 3D CAD". It gives the size as 193 x 262.5 x 85.5 mm |
| **Computer**, its USB hub and isolator | boxes | the kit: [NVIDIA's download centre](https://developer.nvidia.com/embedded/downloads). Hub and isolator are not chosen as products |
| **Cameras** and their lenses | boxes and rods | Arducam's page of the B0385 lists a 3D drawing |
| **Gripper's motor**, DM-J4310-2EC | drawn from its sheet | its maker's [repository](https://github.com/dmBots/DM-J4310-2EC), `models/3d`, no licence stated |
| **Gripper's rails**, MGN9H | drawn from their sheet | HIWIN's configurator. The springs and the pinion are real enough, but do not move |
| **Converter** 48 to 24 V | a box | parts libraries have the series; XP Power's own page shows none |
| Joints' plugs, cable ties, standoffs, lugs, switch, spring stacks | boxes, rods and rings of the right size | not needed at this distance |
| Wires, screws | round rods along their real ways; plain heads and shanks | not needed at this distance |
| Bench | a slab | the owner chooses the bench |
| Printed skin | left out | when it fits the arm again |
| Power box, stop buttons, mast with its camera | left out, no part in this job | the box is a mock-up; the mast's head is drawn |

| Printing, besides the arm | Today | A real model |
|---|---|---|
| **Hotend, extruder, fans, duct and frame** | boxes and rods of the pair that was given up ([ADR-007](../docs/developments_plans/ADR-007-hotend_feed/README.md)) | drawn with the new tool. The Orbiter v3.0's model is linked on [its maker's page](https://www.orbiterprojects.com/so3/), CC BY-NC-SA; none of the v3.5 was found. Of the Rapido HF only models by users were found |
| Hotend's board | real | `Hardware/boards/hotend-board/` |
| **Hot plate** | a slab, assumed | not chosen |
| **Filament's tube, spool and its holder** | rods and rings | drawn with the new tool |
| Printed part | grows as lines of plastic in the simulator's film; not yet brought to Fusion | from the sliced path |
| Touch probe in its holder | the probe is rods, its tool plate and holder are real | the probe is not chosen |

**A maker's model does not go into this repository** unless its terms allow it. It stays beside the scene in `out/`, where the scene is written too.
