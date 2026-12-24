# OpenMechArm

An open 6-axis robot arm for AI research and for small jobs on a bench. It is built round EYOU's PHU joints, carries 2 kg with the tool face 640 mm out from its base axis, and changes its own tools. Its first two jobs are charging powder at the [OpenTrickler](https://github.com/eamars/OpenTrickler) and 3D printing in curved layers.

**The arm is a design.** Everything here is drawn, calculated and simulated. Nothing has been built yet, so every figure below rests on the simulator, the sums and EYOU's published data. What is still open is listed in [`docs/todo.md`](docs/todo.md).

![The arm as drawn, from both sides](docs/pictures/arm.png)

Dark: metal and joints. Red and yellow: wires and what holds them. Green: boards; the large box on the forearm is the room kept for a board. Blue: cameras, as mock-ups. Orange: the hard stops' rubber rings. The printed skin is left out of this picture.

## What it does

All of this runs in the simulator, with 2 kg on the flange unless it says otherwise.

- **Carries 2 kg at full reach,** and a tool of up to 3 kg close to the flange.
- **Changes its own tools.** Every tool has the same back half: a ring, turned by 30°, locks it without a key, a plug or a cable, and spring contacts pass 24 V and CAN. A hand can do it, or the arm itself at a holder: it takes the gripper, a touch probe and a hotend, and puts them back.
- **Charges powder.** With its gripper it carries the OpenTrickler's cup from the scale to ten shells and pours each charge through a funnel, about 30 s a shell without the trickling. It first finds the shell block by touch. An overcharge goes back into the hopper.
- **Prints in curved layers.** The slicer in this repo takes any STL or STEP part, lays curved layers and plans the arm's motion round everything in the way. Over a 250 × 250 mm plate the nozzle prints up to 200 mm high and leans up to 30°.
- **Stops by itself.** An emergency stop circuit with a safety relay cuts the joints in two steps, and each of its parts is broken in turn in the simulator. Rubber rings at the hard stops take a runaway joint.
- **Is described once.** Joints, wires and bought parts are data. The CAD, the simulator, the bill of materials and the checks are all made from that data, so a changed size reaches everything.

The quick mount that every tool shares:

![The two halves of the tool mount, and a cut through both](docs/pictures/tool-mount.png)

The gripper, half open, from both sides and from below without its motor:

![The gripper](docs/pictures/gripper.png)

## Specifications

| | |
|---|---|
| Axes | 6, EYOU PHU joints with brakes: PHU20 at base and shoulder, PHU17 at the elbow, PHU14 at the three wrist axes |
| Payload | 2 kg with the tool face 640 mm from the base axis |
| Weight | 12.0 kg without its base |
| Joints holding still, worst pose, of their rated torque | J2 85 %, J3 57 %, J4 40 %, J5 39 %; J1 and J6 next to nothing |
| Heaviest tool | 3.0 kg with its weight 100 mm beyond the tool face, 1.1 kg at 300 mm, where the tool mount is the limit |
| Reach, tool pointing down | a 250 × 250 mm area at every height from 100 to 300 mm |
| Strength | every part takes its joints' own limits: metal at least ×2.7 against yield, screws ×1.3 |
| Stiffness | 10 N sideways moves the tool 0.17 mm in the working pose; the lowest vibration is at about 17 Hz |
| Printing, on a 250 × 250 mm plate 350 mm in front of the base | flat layers up to 200 mm high; the nozzle leaning up to 30° from 25 mm above the plate |
| Structure | a skeleton of milled 6061 aluminium, made for a 3-axis mill, under a printed skin |
| Power and data | 48 V for the joints, 24 V and 200 W for the tool, CAN at 1 Mbit/s |

## Getting started

The checks and the simulator need Python 3.12 and [uv](https://docs.astral.sh/uv/). The commands are written for Windows.

```
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

Everything below runs with `.venv\Scripts\python.exe`.

| Run | What it does |
|---|---|
| `check.py` | every check in one go; `-v` prints all figures. It takes several minutes and says what is missing or wrong |
| `sim/view.py` | the arm in MuJoCo's viewer, with a slider for each joint |
| `sim/apps/trickler.py ten` or `hopper` | the powder job: charges ten shells, or pours back into the hopper, and says where every kernel went. `--view` shows it |
| `sim/apps/printer.py` | the printing job. `--view` shows it |
| `sim/apps/tool_change.py` | the arm changes its tools and touches the bed with its probe. `--view` shows it |
| `sim/apps/shell_tray.py find` | the arm finds the block of ten shells by touch |
| `toolpath/generate.py <part.stl or part.step>` | a printing path for a part: curved layers and the arm's motion. `toolpath/draw.py` makes a picture of it |
| `sim/apps/film.py film.mp4 <motion> <motion>@200` | one film of several motions, with the print growing; `@200` shows one 200 times faster |
| `arm/bom.py` | is the bill of materials complete, and what in it is not chosen yet |
| `arm/wiring.py list` | the wires to cut |

Each of the other scripts says at its top what it does. Pictures and films go to `out/`, which is not kept in git.

## What is in this repository

| Where | What |
|---|---|
| [`arm/`](arm/) | the arm as data: [`arm.toml`](arm/arm.toml) the joints' places and limits, [`joints.toml`](arm/joints.toml) each joint type, [`wiring.toml`](arm/wiring.toml) every wire, [`bought.toml`](arm/bought.toml) the shape and place of everything bought, [`order.toml`](arm/order.toml) the order of assembly. Beside them the sums that need no CAD |
| [`CAD/`](CAD/) | the arm's own parts: sizes in [`dims.py`](CAD/dims.py), the scripts that draw them, their STEP files, and the checks on them |
| [`sim/`](sim/) | the simulator, built from the two above, and the jobs in [`sim/apps/`](sim/apps/) |
| [`toolpath/`](toolpath/) | the slicer for curved layers, with its settings in [`settings.toml`](toolpath/settings.toml) |
| [`Hardware/vendor/`](Hardware/vendor/README.md) | EYOU's own files for the joints: models, drawings, manuals, CAN library and firmware |
| [`BOM.csv`](BOM.csv) | everything to buy, print and have made, one line for each part |
| [`docs/`](docs/) | why the arm is the way it is, one page per subject |

## Documentation

| Page | Subject |
|---|---|
| [`docs/mechanics.md`](docs/mechanics.md) | the metal, the tool mount, the gripper, the skin, and the rules for machining |
| [`docs/electrics.md`](docs/electrics.md) | power, wires, data, tools, cameras, the arm's own boards |
| [`docs/joints.md`](docs/joints.md) | what EYOU's papers settle about the joints, and the settings that follow |
| [`docs/safety.md`](docs/safety.md) | what can go wrong, and the rules for running the arm |
| [`docs/accuracy.md`](docs/accuracy.md) | tolerances, printing, heat, measuring the arm |
| [`docs/fasteners.md`](docs/fasteners.md) | screws, nuts, washers and pins |
| [`docs/toolpath.md`](docs/toolpath.md) | printing in curved layers: how a path is made, what it can and cannot do |
| [`docs/looks.md`](docs/looks.md) | the arm's look |
| [`docs/todo.md`](docs/todo.md) | what is open |

## Working on the design

Nothing is entered twice. A joint moved in `arm/arm.toml`, or a size changed in `CAD/dims.py`, reaches the CAD, the simulator and the checks from there.

1. Change the size in `CAD/dims.py`, or the place in `arm/arm.toml`.
2. `python CAD/trials/trials.py draw` draws every part into its STEP file. It needs no CAD program.
3. `python CAD/bought/write_steps.py` does the same for bought things and screws.
4. `python check.py`.

The parts can also be built in Autodesk Fusion from the same scripts: [`CAD/assembly/assembly_fusion.py`](CAD/assembly/assembly_fusion.py) and each part's `*_fusion.py`.

[`AGENTS.md`](AGENTS.md) has the conventions of this repo: where things go, and how several people or agents work in it side by side.

## License

OpenMechArm is released under the [GNU General Public License v3.0](LICENSE). The files in [`Hardware/vendor/`](Hardware/vendor/README.md) are EYOU's own and remain theirs; they are kept here for reference.
