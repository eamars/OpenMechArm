# OpenMechArm

An open 6-axis robot arm for AI research and for small jobs on a bench. It is built round EYOU's PHU joints, carries 2 kg with the tool face 643 mm out from its base axis, and changes its own tools. Its first two jobs are charging powder at the [OpenTrickler](https://github.com/eamars/OpenTrickler) and 3D printing in curved layers.

**The arm is a design.** Everything here is drawn, calculated and simulated. Nothing has been built yet, so every figure below rests on the simulator, the sums and EYOU's published data. The mechanics, the arm's own circuit boards with their firmware, its software, the simulator and the slicer are all in this repo. What is still open is listed in [`docs/todo.md`](docs/todo.md).

**Watch how it came to be:** [in English on YouTube](https://www.youtube.com/watch?v=_5HxIN7fbnM) or [in Mandarin on Bilibili](https://www.bilibili.com/video/BV14R2vzLEEv/), about 14 minutes each. A project manager and five AI agents argue their way through the design.

![The arm as drawn, from both sides](docs/pictures/arm.png)

With its printed skin and nothing on its tool flange. Behind the base are the arm's control board and the tray for the computer. The computer itself and the cameras are left out: the wires that end in the air there lead to the computer and its supply, and through a hole in the bench to the power box below it.

**How it is designed is half of the project.** A team of agents works on the arm side by side, one coordinator each for mechanical design, making and assembly, electronics and software, under a master coordinator who answers to the owner. A change in one discipline goes round the others, again and again: a part that is redrawn is cut again in simulation, gets its step in the assembly manual again, its wires laid again and its place in the simulator again, and every result is looked at a second time by somebody who did not make it. [`docs/team.md`](docs/team.md) says how that works and how to start such a team.

## What it does

All of this runs in the simulator, with 2 kg on the flange unless it says otherwise.

- **Carries 2 kg at full reach,** and a tool of up to 3 kg close to the flange.
- **Changes its own tools.** Every tool has the same back half. A ring on the arm, turned a little, locks it without a key, a plug or a cable, and spring contacts pass 48 V and CAN. A hand can do it, or the arm itself at a holder: it takes the gripper, a touch probe and a hotend, and puts them back.
- **Charges powder.** With its gripper it carries the OpenTrickler's cup from the scale to ten shells and pours each charge through a funnel, about 30 s a shell without the trickling. It first finds the shell block by touch. An overcharge goes back into the hopper.
- **Prints in curved layers.** The slicer in this repo takes any STL or STEP part, lays curved layers and plans the arm's motion round everything in the way. Over a 250 × 250 mm plate the nozzle prints up to 200 mm high and leans up to 30°.
- **Has a hard-wired emergency stop.** A safety relay cuts the joints in two steps, and each part of that circuit is broken in turn in the simulator. Rubber at the hard stops of base, shoulder and elbow takes a runaway joint.
- **Is described once.** Joints, wires and bought parts are data. The CAD, the simulator and the checks are made from that data, and the bill of materials is checked against it, so a changed size reaches everything.

The quick mount that every tool shares:

![The two halves of the tool mount, and a cut through both](docs/pictures/tool-mount.png)

## Specifications

| | |
|---|---|
| Axes | 6, EYOU PHU joints with brakes: PHU20 at base and shoulder, PHU17 at the elbow, PHU14 at the three wrist axes |
| Payload | 2 kg with the tool face 643 mm from the base axis |
| Weight | 12.7 kg with its printed skin, without its base |
| Joints holding still, worst pose, of their rated torque | J2 88 %, J3 58 %, J4 41 %, J5 39 %; J1 and J6 next to nothing |
| Heaviest tool | 2.7 kg with its weight 100 mm beyond the tool face; 1.1 kg at 300 mm, where the tool mount is the limit |
| Reach, tool pointing down | a 250 × 250 mm area at every height from 100 to 300 mm |
| Strength | the arm takes its joints' own limits: its metal at least ×2.9 against yield, its screws and stops ×1.3. A tool's holder on the bench takes the arm's hardest push: metal ×1.8, its posts' screws ×1.3 |
| Stiffness | 10 N sideways moves the tool 0.17 mm in the working pose; the lowest vibration is at about 17 Hz |
| Printing, on a 250 × 250 mm plate 350 mm in front of the base | flat layers up to 200 mm high; the nozzle leaning up to 30° once 13 mm of flat layers are down, over the whole plate from 25 mm up; a bent pipe up to nozzle level |
| Structure | a skeleton of milled 6061 aluminium, made for a 3-axis mill, under a printed skin |
| Power and data | 48 V for the joints; 48 V and up to 120 W for a tool, through its mount; 24 V for the hot tool, along its filament tube; CAN at 1 Mbit/s |

## Getting started

The checks and the simulator need Python 3.12 and [uv](https://docs.astral.sh/uv/). The commands are written for Windows.

```
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

Everything below runs with `.venv\Scripts\python.exe`. The checks of the boards and of their processors' pins also need [KiCad 10](https://www.kicad.org/), for its rule checks, its netlists and its circuit simulator.

| Run | What it does |
|---|---|
| `check.py` | every check of the arm in one go; `-v` prints all figures. The best part of an hour, as the arm's tool change alone is tried for half an hour or more; a fresh copy makes the simulator's shapes first, and after a part has changed the strength simulation runs again |
| `behind.py` | who is behind: whether the STEP files, the tool paths, the pages on how each part is made, the shop drawings, the assembly manual, the cables as they lie, the simulator's shapes and the pages' pictures still belong to the arm as it is drawn now, and which do not; and which figure on a page is not what the value or the script that it links to says any more. Some seconds; two to four minutes the first time after a part has changed |
| `behind.py "wrist bracket 2"` | asked before a part, a board or a cable is changed: all that is made from it, each with the command that makes it follow, and whose it is. Ten seconds; two minutes the first time after the arm's data has changed |
| `behind.py make mechanical` | after a change: makes again what is behind of one area's things, or of `all`, as far as that needs neither Fusion nor a look, and says what is left. Some minutes |
| `behind.py make pages` | runs the scripts again from which a page has a figure, where they have read something else since; puts new values from the arm's data into the pages; makes the [index of the decisions and studies](docs/developments_plans/README.md). How a page links a figure to its source: [`arm/pages.py`](arm/pages.py) |
| `arm/noted.py <script>` | runs a script that draws a page's pictures, and notes in [`arm/notes/`](arm/notes/) which files it read and wrote: that is how `behind.py` knows which pictures follow from which part |
| `sim/view.py` | the arm in MuJoCo's viewer, with a slider for each joint |
| `Software/serve.py --open` | the page for a person at the arm, in the browser, with the simulated arm behind it: have it take a tool and put it back, turn a joint, lead it by hand, park it, lead it out of a tool's holder, bring its shoulder to the zero pin |
| `Software/serve.py --arm` | the same page with the real arm, started on the arm's own computer and opened on a laptop: [how](Software/README.md) |
| `sim/pull.py` | the same page with a simulated arm that one leads by hand, to try it: MuJoCo's window opens beside the page, and the mouse pulls there at the gripper |
| `sim/apps/trickler.py ten` or `hopper` | the powder job: charges ten shells, or pours back into the hopper, and says where every kernel went. `hopper --view`, or a shell's number with `--view`, shows it |
| `sim/apps/printer.py` | the printing job. `--view` shows it |
| `sim/apps/tool_change.py` | the arm changes its tools and touches the bed with its probe. `--view` shows it |
| `sim/apps/shell_tray.py find` | the arm finds the block of ten shells by touch |
| `sim/apps/plate_touches.py` | chooses the 18 places where the touch probe touches the base plate to set the zeros fine: those that tell the joints apart best and that the arm can search from end to end |
| `sim/apps/measure_touches.py` | chooses where the touch probe touches the base plate and the holders' posts to measure the arm once, 140 times, and finds a way from each touch to the next that keeps 4 mm off all that stands on the bench. Some five minutes |
| `toolpath/generate.py <part.stl or part.step>` | a printing path for a part: curved layers and the arm's motion. `toolpath/draw.py` makes a picture of it |
| `toolpath/pipe.py` | a printing path for a pipe that bends from upright to level, in layers square to its middle line. `where` finds places for it on the plate |
| `sim/apps/film.py film.mp4 <motion> <motion>@200` | one film of several motions, with the print growing; `@200` shows one 200 times faster |
| `film/scene.py <motion>` | the scene of a film out of Fusion, from the real solids, as seen from outside and by each of the arm's three cameras: [`film/`](film/README.md) says how it goes on |
| `film/job.py` | the film of the whole reloading job, from the first tool taken to the last one put back, joined from its pieces |
| `film/print_job.py` | the film of a whole print: the arm's first zeros, the touch probe's fine zero, the hot tool taken, and a pipe that bends by 90° printed |
| `film/lock.py`, `film/what_if.py` | the pictures of [`docs/tool-change.md`](docs/tool-change.md): each step of a tool change, and each what-if. And two films of a tool being locked in and out, close by and cut open |
| `sim/turns.py` | how far each joint turns in each job, to and fro: what its wires have to stand |
| `CAD/posts.py` | what keeps the round posts from turning along with their screws, and whether it holds when a glued screw is undone |
| `CAD/probe/try_probes.py` | each touch probe of [`probes.toml`](CAD/probe/probes.toml) on a foot of the same family: whether the arm fetches it, levels with it and puts it back, and what it reaches on the base plate. `write <its name>` makes its foot's STEP file, with `printed` the one for the printer |
| `CAD/lock_what_if.py` | what the tool lock does with a pad worn or missing, a chip on a ramp or a grain under a ball: whether the arm notices, and how firmly the tool sits |
| `CAD/carriers/try_heads.py` | the hot tool with each of its two printheads, an extruder and hotend in one piece and a hotend fed through a tube: the arm takes it, prints with it and puts it back |
| `film/arm_picture.py` | the picture of the arm at the top of this page, drawn in Fusion |
| `film/zeroing.py`, `film/zeroing_film.py` | the pictures of [`docs/zeroing.md`](docs/zeroing.md): how the arm stands for each joint's zero pin, and where the pin goes in. And its film |
| `docs/video/part-1/making/make.py` | the introduction film: its voices laid, its scenes drawn and joined, as [its page](docs/video/README.md#how-it-is-made) says |
| `CAD/ways_out.py` | what has to come off first to take one part out of the finished arm, with screws and cables: [the page on repair](docs/developments_plans/ADR-009-repair/README.md) |
| `CAD/part_pictures.py` | the pictures of the tool mount, a tool's holder, the gripper, the hot tool, the round posts and the lock switch in [`docs/`](docs/), drawn from the parts |
| `CAD/skin/pictures.py` | the pictures of [`docs/skin.md`](docs/skin.md): how each section of the skin comes apart, and one shell of it from inside |
| `CAD/bench.py` | draws the bench from above: what stands on it, how far the arm reaches, and how large a top it takes |
| `Hardware/boards/first_try.py` | the picture on each board's page that shows where the meter goes when the board is tried on the bench for the first time |
| `Hardware/boards/plugs.py` | can a hand get to every plug, 48 V screw and USB socket of the boards with the arm together: what comes off first, and which tool. The table is in [`docs/electrics.md`](docs/electrics.md) |
| `Hardware/boards/drawing/draw.py` | draws the circuits of our ten boards from their scripts, and says whether each is still the circuit that the board has. `BOARD write` puts one into the board's folder, `BOARD list` names its parts and nets |
| `Firmware/pins.py` | does each processor on our boards have the pins its firmware needs: the right pin of the chip, led to the right part and plug, at the right level before any program runs. `list` shows them all |
| `Firmware/build.py chip` | builds our five programs into the files that go onto the boards' modules, and three of them once more as files that a board in the arm gets over the CAN line. Needs Raspberry Pi's kit; what to install is on [the firmware's page](Firmware/README.md) |
| `Firmware/control/kept_check.py` | do the joints' zeros outlast the power in the control board's memory, wherever it goes while they are written |
| `sim/bus_check.py` | the control board's firmware on simulated EYOU joints: does the arm keep its rules when a joint, a wire, the computer or the board itself fails |
| `sim/watch_check.py` | the second processor beside the control board's: does it stop an arm whose control board is alive but wrong, find a broken gate, tell of something earthed on the computer, try the clamp at the arm's foot before each start, and leave a good arm alone |
| `sim/limits_check.py` | does each joint push no harder than it should where it stands, whoever goes wrong: the job, the joint, its zero or the program that leads the arm |
| `sim/lead_check.py` | the arm led by a hand that pushes at its tool: how hard it has to push, on joints whose gears give, stick and turn unevenly ([`soft_gears.py`](sim/soft_gears.py)), does the tool keep its direction, and does the arm stand once it is let go |
| `sim/marks_check.py` | do the base, the shoulder and the elbow find their zeros by their magnet marks when another joint has come into their place: how exactly, from how far off, and what is said when a mark does not serve |
| `sim/up_first_check.py` | does the arm find these zeros by itself, with nobody there, from low over the bench and close to a holder; does it wait when it may hold a cup or stands in a print, and go back from what is in its way |
| `sim/fine_check.py` | does the touch probe set newly set zeros fine on the base plate, does no job run before that, and is no zero changed when the plate, the probe or a link is not where it was |
| `sim/measure_check.py` | the arm measures itself with the touch probe: does that take away what its milled parts have wrong, on arms made wrong without their software knowing, and does it then work by what it found. Some half an hour, as the arm itself needs 18 minutes for it |
| `sim/brake_check.py` | a person opens one joint's brake from the page and turns the joint by hand: does the brake shut whatever ends the holding, and does the arm know afterwards where it stands |
| `sim/boards_check.py` | the firmware of the boards on the arm: do they say what they feel, give the cameras their pulses in step, and does the arm stop when one falls silent; is it noticed at the arm's foot when the 48 V come in by the wrong plug; and does a board whose new program is bad go back to its old one |
| `sim/tool_check.py` | does the arm know which tool is on, refuse a wrong or loose one, give each its supply only while its ring is shut, and does a broken tool leave everything else alone |
| `sim/shapes_check.py` | is what touches in a tool change the drawn metal: holder, tool plate, lock ring and flange against their STEP files |
| `sim/change_check.py` | does the arm take each tool from its holder and put it back, and what becomes of both when the holder is off its place or empty, its filament tube turns it, a hand brushes it, the ring jams, the tool is hot or somebody stops the arm in the middle |
| `sim/serve_check.py` | the arm led by somebody who has nothing but its address: to a tool and back, to a joint's zero pin and out of a tool's holder, with every wrong request refused by name; and the page that a person does it with |
| `sim/real_check.py` | the program for the real arm leads the simulated one, with nothing between them but the bytes on its two wires: also when a wire is not in at the start or comes out in the middle of a move, and when the program ends and starts again |
| `sim/job_check.py` | a small print through the whole chain, from the slicer to the simulated joints, with computer, board and a joint failing on the way |
| `CAD/cam.py check` | cuts each milled part in a simulation, along the tool paths that `CAD/cam_fusion.py` makes in Autodesk Fusion. The paths are not kept in git |
| `CAD/edges.py` | does the arm still go together and turn when every size is as far off as its [drawing](docs/accuracy.md) allows? By a sum over all near places, with 10,000 arms made at random, and with the worst two put together from the solids. `CAD/edges.py all` puts ten together |
| `CAD/drawing.py` | draws the [shop drawings](docs/drawings/README.md) from the STEP files and the words in `CAD/drawings.toml`, and stops where part, words and [tolerances](docs/accuracy.md) do not agree. `CAD/drawing.py current` tells which drawing is older than its part |
| `CAD/sheet.py` | writes [a page for each made part](docs/making-sheets/README.md) on how it is best made: for a milled one the block, the clampings and the tools, for a printed one how it lies and what needs support. After the check above. `CAD/sheet.py current` names the pages that are older than their part |
| `CAD/manual.py` | writes the [assembly manual](docs/manual/README.md) from the order of assembly, draws its pictures, and checks that each part gets to its place past what is already there and that every cable is laid and plugged in. `CAD/manual.py current` says whether the manual is still that of the arm as drawn |
| `CAD/assembly/whole_arm.py` | writes the whole arm with its tools as one STEP file, `out/whole-arm.step`, some 105 MB, to be opened in Fusion or another CAD program: every part under its own name, in groups, so that all skins or all cables are hidden with one click. The hot tool has its printhead as its maker models it ([`CAD/bought/models.toml`](CAD/bought/models.toml)). It also holds the metal, the boards and the camera at the wrist against EYOU's own models of the joints. Needs no Fusion. Two minutes. `without screws cables` leaves out groups |
| `CAD/trials/plant.py` | plants one mistake after another in a copy and says which of them the checks do not notice. For when a check was changed |
| `arm/bom.py` | is the bill of materials complete, and what in it is not chosen yet |
| `arm/wiring.py list` | the wires to cut |
| `arm/cables.py list` | every cable, from pin to pin, with the colour of each wire |
| `arm/workers.py` | names every script that starts programs side by side in a way of its own. They are started through `side_by_side()` in this file, or each reserves 1.5 GB of memory that it does not use, and asks Windows as it starts what machine it runs on, of which Python programs die now and then on a full machine. A file that Python loads by itself as it starts keeps them from asking, [`arm/start/sitecustomize.py`](arm/start/sitecustomize.py); this looks whether it reaches them |

A check fails while a board or a part is drawn but not yet fitted into the arm, and names it; [`docs/todo.md`](docs/todo.md) lists what is open. Each of the other scripts says at its top what it does. Pictures and films go to `out/`, which is not kept in git.

## What is in this repository

| Where | What |
|---|---|
| [`arm/`](arm/) | the arm as data: [`arm.toml`](arm/arm.toml) the joints' places and limits, [`joints.toml`](arm/joints.toml) each joint type, [`wiring.toml`](arm/wiring.toml) every wire, [`bought.toml`](arm/bought.toml) the shape and place of everything bought, [`order.toml`](arm/order.toml) the order of assembly, [`held.toml`](arm/held.toml) how things without a screw are held, [`ready.toml`](arm/ready.toml) what is ready to be shown in a film, [`buses.toml`](arm/buses.toml) what is said on the CAN lines and between computer and control board, [`touches.toml`](arm/touches.toml) where the touch probe touches the base plate to set the zeros fine, [`measures.toml`](arm/measures.toml) where it touches the bench to measure the arm. Beside them the sums that need no CAD |
| [`CAD/`](CAD/) | the arm's own parts: sizes in [`dims.py`](CAD/dims.py), the scripts that draw them, their STEP files, and the checks on them |
| [`sim/`](sim/) | the simulator, built from the two above, the jobs in [`sim/apps/`](sim/apps/), and EYOU's joints simulated on their CAN lines |
| [`film/`](film/) | films of the simulated jobs, drawn by Fusion |
| [`docs/video/`](docs/video/README.md) | the introduction film: what it says, who is in it, its script, and the programs that make it |
| [`moves/`](moves/) | the engine that makes the arm's motions from what a job asks for, and the trial that each has to pass before it is run |
| [`toolpath/`](toolpath/) | the slicer for curved layers and the one for a bent pipe, with their settings in [`settings.toml`](toolpath/settings.toml) and [`pipe.toml`](toolpath/pipe.toml) |
| [`Firmware/`](Firmware/) | the firmware, one folder a board. [`control/`](Firmware/control/) is the board that leads the six joints, with a second program on it that watches the first; [`t-board/`](Firmware/t-board/) feels and lights at the three big joints, and can trigger a camera; [`forearm-board/`](Firmware/forearm-board/) does the same and looks after the tool; [`tool/`](Firmware/tool/) is what sits in the tools; [`shared/`](Firmware/shared/) is what all of these have in common. [`build.py`](Firmware/build.py) builds all of them for the PC |
| [`Software/`](Software/) | what runs on the arm's computer: [`planner.py`](Software/planner.py) makes paths and tries each one against everything it could touch, [`job.py`](Software/job.py) carries a job to its end, [`change.py`](Software/change.py) changes the tool, [`shut_angles.py`](Software/shut_angles.py) keeps how far each tool's lock turns until it is tight, [`magnet_marks.py`](Software/magnet_marks.py) finds a big joint's first zero by its magnet, [`up_first.py`](Software/up_first.py) takes the arm to these marks from any pose, [`by_probe.py`](Software/by_probe.py) sets zeros fine by touching the base plate, [`by_measure.py`](Software/by_measure.py) has the arm measure itself, [`measured.py`](Software/measured.py) turns every path for the drawn arm into this arm's own, [`by_hand.py`](Software/by_hand.py) lets a person set the arm up and turn one joint at a time, [`serve.py`](Software/serve.py) offers the same over HTTP, to programs and AI agents with [a guide](Software/guide.md) and to a person as [a page](Software/page.html), [`link.py`](Software/link.py) speaks to the control board, on the real arm over the two lines of [`wires.py`](Software/wires.py). How the page of the real arm is opened, and what its computer needs: [its own page](Software/README.md) |
| [`Hardware/vendor/`](Hardware/vendor/README.md) | EYOU's own files for the joints: models, drawings, manuals, CAN library and firmware |
| [`Hardware/boards/`](Hardware/boards/) | the arm's own circuit boards as KiCad projects, one folder a board: the control board behind the arm, the T board that stands at each of the three big joints, the forearm board, the clamp at the arm's foot that burns what a hard stop sends back, the two halves of the tool mount's contacts, the gripper's two boards, the hotend's board, and the light board for the skin. With them their check: KiCad's rules, simulations of the circuit, and whether a board fits the room the arm keeps for it |
| [`Hardware/cables/`](Hardware/cables/README.md) | the arm's cables as they lie, each wire a solid, in STEP files by section: the script that lays them through their holds, how tightly each kind of wire may bend, and the check of both |
| [`tools/`](tools/) | the script and the font that put the labels on the assembly manual's pictures, taken from the OpenTrickler project |
| [`BOM.csv`](BOM.csv) | what to buy, print and have made, one line for each part, as far as the design is settled |
| [`docs/`](docs/) | why the arm is the way it is, one page per subject |

## Documentation

| Page | Subject |
|---|---|
| [`docs/mechanics.md`](docs/mechanics.md) | the metal, the tool mount, how tools are changed, the gripper, the touch probe, the skin, and the rules for machining |
| [`docs/skin.md`](docs/skin.md) | how the printed skin is held, split, printed and cooled, and the threads it needs in the metal |
| [`docs/tool-change.md`](docs/tool-change.md) | how a tool is locked in and out at its holder, step by step in pictures, and what happens when something is not as it should be |
| [`docs/lock-contacts.md`](docs/lock-contacts.md) | the tool lock contact by contact: what presses there, what gives first, wear, hard hits, and the tests that settle it |
| [`docs/making.md`](docs/making.md) | how each milled part is held and cut, and what its shop drawing has to say |
| [`docs/drawings/`](docs/drawings/README.md) | the shop drawings: a sheet for each metal part that a shop makes, with what it has to hit |
| [`docs/making-sheets/`](docs/making-sheets/README.md) | a page for each part made or printed for the arm: the block and the clampings, or how it lies on the printer's bed, in pictures |
| [`docs/electrics.md`](docs/electrics.md) | power, wires, data, tools, cameras, the arm's own boards |
| [`docs/joints.md`](docs/joints.md) | what EYOU's papers settle about the joints, and the settings that follow |
| [`docs/zeroing.md`](docs/zeroing.md) | the arm's zero: how it is set for the first time, joint by joint in pictures, what happens at every start and after a power cut, and which pins are due after a repair |
| [`docs/safety.md`](docs/safety.md) | what can go wrong, and the rules for running the arm |
| [`docs/requirements.md`](docs/requirements.md) | what the arm has to be able to do: ten lines with a figure each, and how each is verified, on the design and on the real arm |
| [`docs/dfmea.md`](docs/dfmea.md) | what can go wrong while every part works, weighed line by line: how bad, how likely, whether one would see it, and what is done about it |
| [`docs/accuracy.md`](docs/accuracy.md) | tolerances, printing, heat, measuring the arm |
| [`docs/fasteners.md`](docs/fasteners.md) | screws, nuts, washers and pins |
| [`docs/toolpath.md`](docs/toolpath.md) | printing in curved layers, and a pipe that bends until it lies level: how a path is made, what it can and cannot do |
| [`docs/looks.md`](docs/looks.md) | the arm's look |
| [`docs/developments_plans/`](docs/developments_plans/) | the larger decisions, one folder each, with the options that were weighed; its page is an index by what was asked |
| [`docs/team.md`](docs/team.md) | how a team of agents works on the arm side by side, and how it is started |
| [`docs/todo.md`](docs/todo.md) | what is open |

## Working on the design

Nothing is entered twice. A joint moved in `arm/arm.toml`, or a size changed in `CAD/dims.py`, reaches the CAD, the simulator and the checks from there.

1. Change the size in `CAD/dims.py`, or the place in `arm/arm.toml`.
2. `python CAD/trials/trials.py draw` draws every part into its STEP file. It needs no CAD program.
3. `python check.py`.

`python CAD/assembly/whole_arm.py` then writes the whole arm from the same files as one STEP file, for a look in any CAD program.

[`AGENTS.md`](AGENTS.md) has the conventions of this repo: where things go, and how several people or agents work in it side by side. [`docs/team.md`](docs/team.md) says how a team of agents is set up for it, a coordinator for each area under a master coordinator. In Claude Code, `/team` starts one.

The rules the parts are designed by are in the repo as skills, in [`.claude/skills/`](.claude/skills/): `design-for-cnc` for milled parts, `design-for-assembly` for screws, pins and joints, and `design-for-3dp` for printed parts, with the checker that each printed part is put through.

## License

OpenMechArm is released under the [GNU General Public License v3.0](LICENSE). The files in [`Hardware/vendor/`](Hardware/vendor/README.md) are EYOU's own and remain theirs; they are kept here for reference.
