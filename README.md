# OpenMechArm

A 6-axis arm for learning and AI research, later for the OpenTrickler and for printing in curved layers. It is built round EYOU's joints and carries 2 kg
with the tool face 640 mm out from its base axis.

![The arm as drawn, from both sides](docs/pictures/arm.png)

Dark: metal and joints. Red and yellow: wires and what holds them. Green: boards; the big box on the forearm is the room kept free for one that is not designed yet. The printed skin is left out. Blue: cameras, mock-ups for now. Orange: the hard stops' rubber rings.

## Where it stands, 2026-12-24

- **Drawn and checked on paper.** Nothing is bought or made. No joint has been on a bench, so every figure rests on EYOU's published ones.
- **The motors are chosen** from what EYOU's Taobao shop lists. The wrist was redrawn for them.
- **The upper arm and the forearm are solid bars** (2026-12-24). Metal is the skeleton; the printed skin round it is designed again.
- **Next:** the arm's look and its skin, which are the owner's; the shop drawings; the products in the BOM that are not chosen yet. All of it is in [`docs/todo.md`](docs/todo.md).

| Look here | For |
|---|---|
| [`BOM.csv`](BOM.csv) | **everything to buy, print and have made.** One line for each part, one name (SKU) for each. There is no other list |
| [`docs/mechanics.md`](docs/mechanics.md) | the metal: what was decided and why, notes for the shop drawings |
| [`docs/electrics.md`](docs/electrics.md) | power, wires, data, tools, cameras, our own boards |
| [`docs/joints.md`](docs/joints.md) | what EYOU's papers settle about the joints, and the settings that follow |
| [`docs/safety.md`](docs/safety.md) | what can go wrong, and the rules for running it |
| [`docs/accuracy.md`](docs/accuracy.md) | tolerances, printing, heat, measuring the arm |
| [`docs/fasteners.md`](docs/fasteners.md) | screws, nuts, washers and pins: a review under way, nothing decided |
| [`docs/toolpath.md`](docs/toolpath.md) | printing in curved layers: how a path is made, what it can and cannot do |
| [`docs/looks.md`](docs/looks.md) | the look: what the owner said, what was rejected |
| [`docs/todo.md`](docs/todo.md) | what is open |

## What it can do

All from the simulator and the sums, 2 kg on the flange unless it says otherwise, and without a skin, which is still to come.

| | |
|---|---|
| Weight | 12.0 kg without its base |
| Joints holding still, worst pose, of their rated torque | J2 84 %, J3 57 %, J4 39 %, J5 39 %; J1 and J6 next to nothing |
| Heaviest tool | 3.0 kg with its weight 100 mm beyond the tool face, 1.1 kg at 300 mm, where the tool mount is the limit |
| Changing a tool | by hand, without a key or a plug: one ring, turned by 30° |
| Reach, tool pointing down | a 250 × 250 mm area at every height from 100 to 300 mm |
| Strength | every part takes its joints' own limits. Metal at least ×2.7 against yield, screws ×1.3 |
| Stiffness | 10 N sideways moves the tool 0.17 mm in the working pose; it rings at about 17 Hz |
| Pouring powder, into ten shells or back into the hopper | works in the simulator, about 25 s a shell without the trickling, also with the gripper's springs alone. It needs the 47 mm cup |
| Printing on a 250 × 250 mm plate, its middle 350 mm in front of the base | flat layers up to 200 mm high; leaning up to 30° from 25 mm above the plate |

## Running it

Once: `uv venv .venv --python 3.12`, then `uv pip install --python .venv\Scripts\python.exe -r requirements.txt`. Everything below runs with `.venv\Scripts\python.exe`.

| Run | What it does |
|---|---|
| `check.py` | **every check in one go**, about three minutes; `-v` prints all figures. It says what is missing or wrong |
| `arm/bom.py` | is the BOM complete, and what in it is not chosen yet |
| `sim/view.py` | the arm in MuJoCo's viewer, a slider for each joint |
| `sim/apps/trickler.py ten` or `hopper` | the powder job: charges ten shells, or pours back into the hopper, and says where every kernel went. One shell by its number; `--view` shows it |
| `sim/apps/printer.py` | the printing job. `--view` shows it |
| `toolpath/generate.py <part.stl or part.step>` | a printing path for any part: curved layers and the arm's motion, round everything in the way. `toolpath/draw.py` makes a picture of it |
| `sim/apps/tool_change.py` | the arm changes its tools, gripper included, and touches the bed with its probe, as proposed. `--view` shows it, `--out=<folder>` writes the motions |
| `sim/apps/shell_tray.py` | the printed block for ten shells and their funnels, as proposed: pours powder over some of them and counts where it ends. `find`: the arm finds the block by touch. `write` makes the STEP files |
| `sim/apps/film.py film.mp4 <motion> <motion>@200` | one film of these motions, one after the other, with the print growing; `@200` shows one 200 times faster |
| `arm/wiring.py list` | the wires to cut |

The other scripts say at their top what they do. Pictures they draw go to `out/`, which is not kept in git.

## Where things are

| Where | What |
|---|---|
| [`arm/`](arm/) | the arm described as data: [`arm.toml`](arm/arm.toml) the joints' places and limits, [`joints.toml`](arm/joints.toml) each joint type, [`wiring.toml`](arm/wiring.toml) every wire, [`bought.toml`](arm/bought.toml) the shape and place of everything bought, [`order.toml`](arm/order.toml) the order of assembly. Beside them the sums that need no CAD |
| [`CAD/`](CAD/) | our parts: sizes in [`dims.py`](CAD/dims.py), the scripts that draw them, their STEP files, and the checks on them |
| [`sim/`](sim/) | the simulator, built from the two above, and the two jobs in [`sim/apps/`](sim/apps/) |
| [`toolpath/`](toolpath/) | the slicer for curved layers. All its settings, another toolhead and obstacles are in [`settings.toml`](toolpath/settings.toml) |
| [`Hardware/vendor/`](Hardware/vendor/README.md) | EYOU's own files: models, drawings, manuals (each as PDF and as text), CAN library and firmware. The page says what is where |

**Nothing is entered twice.** A joint moved in `arm.toml` or a size changed in `dims.py` reaches the CAD, the simulator and the checks from there.

## Changing a part

1. Change the size in `CAD/dims.py`, or the place in `arm/arm.toml`.
2. `python CAD/trials/trials.py draw` draws every part into its STEP file, without Fusion.
3. `python CAD/bought/write_steps.py` does the same for bought things and screws.
4. `python check.py`.
5. For the Fusion model: open `OpenMechArm assembly` in Fusion and run `sync()` in [`CAD/assembly/assembly_fusion.py`](CAD/assembly/assembly_fusion.py), `build()` in each part's
   `*_fusion.py`, then `sync()` in [`CAD/bought/bought_fusion.py`](CAD/bought/bought_fusion.py). The joint models it links to lie in the Fusion project's folder `OpenMechArm/vendor`.
