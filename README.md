# OpenMechArm

A 6-axis arm for learning and AI research, later for OpenTrickler automation and non-planar 3D
printing. Drawn around EYOU integrated joints for now: 2 kg at about 680 mm reach.

![The arm with its printed covers, from both sides](docs/008/covers.png)

The arm as drawn, 2026-12-22: machined parts and joints dark, printed covers light.

## Where it stands (2026-12-23)

The plan and its reasons are in [`PROPOSAL.md`](PROPOSAL.md). Nothing is bought or made yet.

| Step | State |
|---|---|
| M1: EYOU's models and drawings | done. Listed and checked in [`Hardware/vendor/README.md`](Hardware/vendor/README.md) |
| M2: wrist layout | done. The owner chose A, the in-line wrist: [`docs/001-wrist-layout.md`](docs/001-wrist-layout.md) |
| M3: skeleton and sizing | done. Every joint is inside its ratings (below) |
| The base | decided: bolted to a wooden bench; the spare RU124 bearing stays in reserve: [`docs/002-base-and-foundation.md`](docs/002-base-and-foundation.md) |
| The joints | **EYOU's are the working choice, not settled.** On published figures no other maker does better for this arm: [`Hardware/joint-comparison.md`](Hardware/joint-comparison.md). The answers that could change that are asked in [`Hardware/eyou-order-message.md`](Hardware/eyou-order-message.md), ready to send |
| S1: kinematics and simulator | **working** (below). Still open: the trickler positions, and the owner watching it |
| M4: detail CAD | **every part drawn, and redrawn after the design review and once more for easier machining**, around EYOU's joint models, and checked for strength: wrist ([`docs/004`](docs/004-wrist-parts.md)), forearm ([`docs/005`](docs/005-forearm.md)), upper arm, shoulder bracket and base ([`docs/006`](docs/006-upper-arm-shoulder-base.md)). The redraw, hard stops, cable path and printed covers: [`docs/008`](docs/008-redraw-and-covers.md). Still open: trying the real cable, tolerances and shop drawings |
| Design review | **done, and its changes to the parts are drawn**. What is left belongs to the electrical parts list: [`docs/007-design-review.md`](docs/007-design-review.md) |
| Everything bought, as mock-ups | **done**: all 64 items are in the CAD and the simulation, and both jobs pass with their real tools ([`docs/009`](docs/009-next-steps.md) step 3) |
| The metal | **finished on the drawing**: every hole, slot and bevel is in, and all 19 checks pass ([`docs/009`](docs/009-next-steps.md) step 5b) |
| Machining balance | **drawn**: 14 clampings instead of 20, a fifth less aluminium and machine time, and a little stiffer: [`docs/011`](docs/011-machining-balance.md) |
| Shop review | **done and drawn**: how each part is held and cut. Three brackets take a third clamping (17 in all, 18 since [`docs/015`](docs/015-covers-cameras-boards.md) sank the top plate's screw heads), so that nothing is cut at the end of a long tool; J6 has all twelve screws; pointed corners are off: [`docs/012`](docs/012-dfm-review.md) |
| Assembly review | **done**: it goes together, by one person. Real joints run on the bench first, the wrist is built as one piece beside the arm, and every screw is drawn and on a buy list, 264 of them now; the covers' screws turned out to be part of the upper arm's stiffness, which [`docs/015`](docs/015-covers-cameras-boards.md) put right: [`docs/013`](docs/013-assembly-review.md) |
| Printing: loads, lost motion, give and stress | **worked out** on a whole boat in curved layers, with an animation from Fusion. Strength has wide margins; the nozzle stays within about 0.1 mm if the joints close their position loop on the output encoder, a setting to confirm with EYOU before ordering (0.14 mm as shipped); stiffness sets the speed: [`docs/014`](docs/014-printing-loads-and-accuracy.md) |
| Covers, cameras on the base, own boards | **drawn**: every cover on holes of its own, socket heads on every metal joint, a real cover over J5 and panels round the base, four mock-up cameras on the shoulder and the base plate, with four spare seats, whose pictures the simulator saves with the joint angles (`python sim/cameras.py`), a size budget for each of six boards, and what some forty other arms and papers teach: [`docs/015`](docs/015-covers-cameras-boards.md) |
| What can go wrong, heat, tolerances, looks | **studied and decided**: a stop can lift the 48 V line, so the power box gets a diode and a braking resistor; a UPS in front of the supply bridges a mains cut; and a crash is kept cheap by one rule, 0.15 m/s at the tool wherever the path has not been tested ([`docs/016`](docs/016-failure-modes.md)); no fan is needed ([`docs/017`](docs/017-heat.md)); the drawings must ask for seven kinds of thing and the arm is measured once ([`docs/018`](docs/018-tolerances.md)), by touching three steel balls: 0.03 mm left over the whole plate by the sum, 0.1 to plan with ([`docs/020`](docs/020-measuring-the-arm.md)); the proposals for the arm's look were rejected by the owner, and none is in the design ([`docs/019`](docs/019-looks.md)) |
| **Next** | the arm's look, with the owner. It comes before the metal is refined further; two small changes to the wrist's holes are decided and wait for it. The studies are parked, none of them half done; [`docs/009`](docs/009-next-steps.md) step 9 says what is left. The printed build is put off. Power, tool interface, gripper and cameras: [`docs/010`](docs/010-electrical-and-tool-interface.md) |
| M5 to M7: parts list, printed fit check, CNC order | not started. The printed fit check closes 004, 005, 006 and 008 |

![The arm as drawn in Fusion](CAD/assembly/arm-iso.png)

**The sizing check** (arm stretched out level, 2 kg payload):

| Joint | Role | Model | Carries | Gravity / rated | With accel / peak | Tilt / allowed | Wind-up |
|---|---|---|---|---|---|---|---|
| J1 | base turn | PHU20H-90-101 B | 10.27 kg | 0.0 / 50.0 N·m (0 %) | 5.5 / 102 N·m (5 %) | 32.2 / 141 N·m (x4) | 0" |
| J2 | shoulder | PHU20H-90-101 B | 7.66 kg | 32.3 / 50.0 N·m (65 %) | 37.8 / 102 N·m (37 %) | 1.4 / 141 N·m (x100) | 290" |
| J3 | elbow | PHU17H-80-101 B | 4.81 kg | 12.2 / 30.0 N·m (41 %) | 13.5 / 66 N·m (20 %) | 2.2 / 78 N·m (x35) | 194" |
| J4 | forearm roll | RHU-14L-52-100 B | 3.40 kg | 0.4 / 5.4 N·m (8 %) | 0.4 / 19 N·m (2 %) | 4.9 / 35 N·m (x7) | 18" |
| J5 | wrist pitch | RHU-14L-52-100 B | 2.74 kg | 3.2 / 5.4 N·m (60 %) | 3.4 / 19 N·m (18 %) | 0.9 / 35 N·m (x37) | 133" |
| J6 | tool roll | RHU-14L-52-100 B | 2.09 kg | 0.0 / 5.4 N·m (0 %) | 0.0 / 19 N·m (0 %) | 1.5 / 35 N·m (x23) | 0" |

- Stretched out is the worst pose for J2, J3 and J5, not for J4: with the wrist bent square J4 holds
  3.3 N·m, 60 % of its rating (`python sim/dynamics.py loads`).
- The arm weighs 10.01 kg without its base and payload, of which 0.93 kg is screws, stops, wires, plugs, converter,
  boards and the shoulder's two cameras on their yoke. Every part carries the mass of its drawn shape.
- **The upper arm and the forearm are pocketed plates**, not the proposal's tubes with clamped
  flanges: every position then comes from a joint's own register, and every screw and plug is
  in the open ([`docs/005-forearm.md`](docs/005-forearm.md)).
- **The parts are stronger than the joints** (`python CAD/loads.py`): each is checked at its
  joint's own limit, and the smallest margin is ×1.3. A stress simulation of the drawn parts (`python CAD/fea.py`) agrees that
  they hold: ×3.9 or more against yield. The margins need class 12.9 screws into the
  joints ([`docs/006`](docs/006-upper-arm-shoulder-base.md)).

## Kinematics and simulation

Set up once: `uv venv .venv --python 3.12`, then
`uv pip install --python .venv\Scripts\python.exe -r requirements.txt`.
Run everything below with `.venv\Scripts\python.exe`. **`python check.py` runs every check in one go** and says what is
missing or wrong; the items it looks for are in [`arm/items.toml`](arm/items.toml).

| Run | What it does | Result, 2026-12-22 |
|---|---|---|
| `arm/kinematics.py` | forward and inverse kinematics. The inverse is exact and gives every answer (up to 8). Run as a script it checks one against the other on 2000 random poses | pass: worst error 1e-12 mm |
| `sim/check.py` | builds the MuJoCo model from the same description and compares its tool-face pose with `kinematics.py` on 1000 random poses; checks that nothing touches in the zero pose | pass: they agree to 1e-12 mm |
| `sim/reach.py` | maps where the tool face can be, pointing straight down, inside the joint limits and with nothing touching | a 250 × 250 mm area fits at tool-face heights from 100 to 300 mm, centred 260 to 360 mm in front of J1 |
| `sim/dynamics.py` | the arm's weight, speed and springiness: worst loads, stiffness, falls when the power is cut, contact forces. Needs `python CAD/fea.py` run once | see [`docs/007`](docs/007-design-review.md) |
| `sim/view.py` | MuJoCo's viewer with a slider per joint; with `--trace` the arm traces the work area's edge | the traced path is smooth (at most 0.84° of joint travel per 2 mm) and touches nothing |

![Where the tool face can be, pointing down](sim/reach-down.png)

- Joint angles are zero in the zero pose and positive right-handed about each joint's `axis` in
  `arm/arm.toml`. J1, J2 and J3 also have hard stops just outside their limits
  ([`docs/008`](docs/008-redraw-and-covers.md)).
- The reach map has no tool on the flange. A real tool's length moves the usable heights down by that length.
- **Everything bought is in the model too**, as plain shapes of the right size and weight: plugs, wires, converter, sensors,
  cameras, gripper, hotend and what stands on the bench. `load_model(fitted={"gripper", "camera"})` puts a tool on.
- **Our parts in the simulator are the ones in the CAD.** Shape, weight and balance come from the exported STEP files, and when a file changes the simulator
  takes it in by itself ([`CAD/meshes.py`](CAD/meshes.py)). `python CAD/match.py` checks that it has them.
- What touches is tested on convex pieces cut from the same files: no metal stands out of them, and they stand up to 2.5 mm off the part where it is
  hollow. The joints are touched as cylinders of their outline.
- The simulator does not test a link against the link it hangs from. The joint limits stand for
  that; they are checked on the drawn parts.

![The simulator's model in the zero pose, with the parts as they are in the CAD](sim/zero-pose.png)

## Applications in simulation

Two jobs the arm is meant for, each with its bench described in a parameter file beside its
script. Gripper, camera and hotend have the size and weight of the chosen ones ([`arm/bought.toml`](arm/bought.toml)).
**Positions and heights on the bench are assumptions** until real ones are measured; the cup's and hopper's sizes are measured
from the OpenTrickler part files.

### The trickler cup: `sim/apps/trickler.py`

The whole cycle: the gripper comes up to the cup on the scale, its two fingers close on the cup's
handle, the arm lifts the cup, carries it upright, pours it into a shell through a funnel
(`shell`) or back into the hopper (`hopper`), puts the cup back on the scale, opens and backs off.
The cup is a loose object held only by the fingers' friction, with loose balls in it for powder.

| Check, 2026-12-22 | Into the shell | Into the hopper |
|---|---|---|
| Plan: in reach, inside joint limits, working posture throughout | pass | pass |
| Plan: fastest joint against what it is allowed | J6 at 76 of 120°/s, J3 at 36 of 75 | J6 at 89 of 120°/s, J3 at 36 of 75 |
| Plan: nothing touching while the cup is carried | pass | pass |
| Run: the fingers take the cup and hold it (14 N each) | pass | pass |
| Run: 200 balls in the cup, where they land | 200 in the shell | 200 in the hopper |
| Run: most the cup moves in the fingers while carried and poured | 2.9 mm | 2.9 mm |
| Run: how far from its place the cup is put back | 0.2 mm, upright | 0.3 mm, upright |
| Whole cycle | 19.5 s | 18.8 s |

- The pour turns the cup about its lip and lowers it as it turns, so the cup's lowest point
  stays 15 mm above the rim it pours into.
- **A direction, not a measurement.** Balls roll more easily than powder kernels, and the grip
  rests on guessed friction. Two probes: with the funnel's mouth cut from 60 to 30 mm all the
  balls still landed; with the fingers' friction cut from 1.2 to 0.15 the cup was still held and
  put back within 0.3 mm.
- **The fingers must close gradually.** Commanded shut in one step, they shot through the handle
  and the cup was left on the scale; closing over half a second fixed it.
- **The cup's handle must point at the arm** for this gripper. Nothing turns the cup if it
  stands otherwise.
- Not yet simulated: the scale's shield (a 70 mm lift straight up stands in for it).
- **Where the stations can stand** (`trickler.py where`; distance from J1 to the cup's centre):
  the pan 480 to 760 mm, the funnel 400 to 770 mm, the hopper 250 to 730 mm. The lower end is set
  by the tool's length: held by its handle, the cup's centre is 243 mm beyond the wrist centre,
  and the gripper needs another 50 mm behind that to back off the handle.

![The fingers on the cup's handle](sim/apps/trickler-shell-gripped.png)

![The pour into the shell](sim/apps/trickler-shell-pouring.png)

### Printing on a hot plate: `sim/apps/printer.py`

A Rapido-size hotend with extruder, both fans and its board, **held tilted: its nozzle 70° off the flange's axis**, over a
250 × 250 mm plate whose centre is 320 mm in front of J1.

| Check, 2026-12-22 | Result |
|---|---|
| Build volume, nozzle upright: every 10 mm of the plate, at 0.2, 10, 25, 50, 100, 150 and 200 mm | pass: 100 % at every height |
| Flat layer at 60 mm/s (outline and zigzag), first layer and at 200 mm | pass, with the wrist camera on: the fastest joint runs at 22 of the 75°/s it is allowed |
| Build volume with the nozzle leaning 30° each way | 100 % of the plate from 50 to 200 mm; 96 % at 25 mm; 52 % at 10 mm |
| A dome printed in rings with the nozzle square to its surface, up to 30° of lean | pass: fastest joint J6 at 81 of 120°/s, nothing touching, J5 never under 39° |
| Rings of 50 mm radius with the nozzle leaning 30° inwards, at five places and four heights | pass, 20 of 20: fastest joint J6 at 111 of 120°/s, nothing touching |

- **Flat-layer printing works** anywhere on the plate up to 200 mm tall.
- **Printing with a leaning nozzle works, with two limits** (below). On 2026-12-21 it failed.
- **Why it failed with the nozzle on the flange's axis.** A nozzle can turn about itself without
  changing the print, so the job needs five freedoms. On the flange's axis, turning J6 only
  spins the nozzle, so five joints were left for five freedoms and nothing was spare to steer
  the wrist away from its singular pose (J5 = 0). The dome asked J4 for thousands of degrees
  per second.
- **Why the tilt fixes it.** With the nozzle off J6's axis, the turn about the nozzle moves the
  wrist. One fixed rule chooses that turn: the flange's axis leans away from the nozzle towards
  a level direction 70° to one side of the line from J1 to the nozzle. J5 then stays between
  39° and 110° on every leaning path tried, and neither J4 nor J6 winds up.
- **For leaning prints the wrist camera comes off.** With it on, the nozzle can lean only 16° towards it (the wired one: 13°).
- **Limit 1, tight curves.** At 30° of lean and 60 mm/s, rings pass down to 50 mm radius. At
  45 mm J6 needs 122°/s, at 40 mm 136, at 30 mm 177: tighter curves must print slower.
- **Limit 2, low over the plate.** The wrist now sits beside the nozzle, so leaning 30° every
  way needs about 25 mm of height. 20° of lean worked at 10 mm. A leaning print also needs a
  few flat layers under it: on the bare plate the leaning nozzle's rim digs in.
- **It uses all of J5's travel**: up to 110°, its limit. With a 105° limit three of
  the twenty rings fail. The wrist parts were changed to give that travel
  ([`docs/004-wrist-parts.md`](docs/004-wrist-parts.md)).
- **A whole boat in curved layers** (`python sim/apps/benchy.py <3DBenchy.stl>`): every point reached, with time, loads, lost motion and
  give at the nozzle, and an animation from Fusion: [`docs/014`](docs/014-printing-loads-and-accuracy.md).
- **Not checked:** the wrist against the part being printed; how cable and filament tube move.
- **Where the plate can stand** (`printer.py where`; its centre in front of J1, for prints up to
  200 mm tall), by the hotend's length along its nozzle:

  | Hotend length | Plate centre |
  |---|---|
  | 40 mm | 260 to 400 mm |
  | 80 mm | 270 to 390 mm |
  | 120 mm | 250 to 370 mm |
  | 160 mm | 270 to 350 mm |
  | 200 mm | 290 to 330 mm |
  | 250 mm | a 200 mm tall print no longer fits |

### How heavy a tool may be: `arm/tool_limits.py`

The wrist pitch joint (J5) is always what limits it, in the worst pose (arm stretched out level):

| Tool's centre of mass beyond the tool face | Heaviest tool |
|---|---|
| 50 mm | 4.0 kg |
| 100 mm | 2.9 kg |
| 150 mm | 2.3 kg |
| 200 mm | 1.9 kg |
| 300 mm | 1.4 kg |
| 400 mm | 1.1 kg |

The gripper weighs 0.6 kg with its camera, the hotend 0.45 kg: weight is far from the limit. What makes
a tool "too long" is reach: it pushes the nearest usable station outward, or eats print height.

## Map

| Where | What |
|---|---|
| [`arm/arm.toml`](arm/arm.toml) | **the one description of the arm**: joint positions, parts, payload. Every tool reads it |
| [`arm/wiring.toml`](arm/wiring.toml), [`arm/wiring.py`](arm/wiring.py) | every wire: thickness, fuse, plugs, what holds it. `python arm/wiring.py` checks it, `python arm/wiring.py list` prints the wires to cut |
| [`arm/bought.toml`](arm/bought.toml) | everything bought, as plain shapes: size, weight, place. Read by the checks, the simulator and Fusion through [`arm/bought.py`](arm/bought.py) |
| [`arm/joints.toml`](arm/joints.toml) | the joints' sizes, ratings and sockets. To try another maker's joint, add an entry here and name it in `arm.toml` |
| [`arm/sizing.py`](arm/sizing.py) | the sizing check. Run `python arm/sizing.py` |
| [`arm/kinematics.py`](arm/kinematics.py) | forward and inverse kinematics, from the description |
| [`arm/tolerance.py`](arm/tolerance.py), [`arm/measuring.py`](arm/measuring.py) | how far off the finished arm is, and what is left once it has been measured |
| [`sim/`](sim/) | the MuJoCo model built from the description, its checks, the reach map and the viewer |
| [`CAD/skeleton/`](CAD/skeleton/) | the script that draws the skeleton in Fusion from the description, and its pictures |
| [`CAD/wrist/`](CAD/wrist/), [`CAD/forearm/`](CAD/forearm/), [`CAD/shoulder/`](CAD/shoulder/), [`CAD/base/`](CAD/base/), [`CAD/covers/`](CAD/covers/) | the scripts that draw our parts in Fusion around the joint models, their STEP files and pictures |
| [`CAD/dims.py`](CAD/dims.py), [`CAD/loads.py`](CAD/loads.py), [`CAD/fea.py`](CAD/fea.py) | the drawn parts' sizes, their load check by formulas, and by stress simulation. Run `python CAD/loads.py`, `python CAD/fea.py` |
| [`CAD/machining.py`](CAD/machining.py), [`CAD/fit.py`](CAD/fit.py), [`CAD/room.py`](CAD/room.py), [`CAD/travel.py`](CAD/travel.py), [`CAD/match.py`](CAD/match.py) | checks on the drawn parts: how often each is clamped in the mill; whether every screw and key goes in; whether everything bought has its place and something to stand on, plugs come out, a key reaches the tool's screws, heat keeps its distance and the camera sees; whether every joint reaches its limit and its stop; whether the simulator has the arm that is drawn |
| [`CAD/meshes.py`](CAD/meshes.py) | takes the drawn parts, EYOU's joint models and the screws into the simulator. Runs by itself when a STEP file has changed |
| [`CAD/trials/`](CAD/trials/trials.py) | try another size on a part before drawing it: how it is cut, how it bends, what the whole arm does. No Fusion needed. Run `python CAD/trials/trials.py` |
| [`Hardware/`](Hardware/) | supplier data: the wrist joint's sheet and drawing, the message to EYOU, EYOU's own files (kept out of git) |
| [`docs/`](docs/) | decision records |

## The CAD in Fusion

The owner's Fusion project holds a folder `OpenMechArm`:

| Document | What it is | Made by |
|---|---|---|
| `OpenMechArm assembly` | the real arm: EYOU's joint models placed from the description, our parts drawn around them, every screw, and everything bought | joints: [`CAD/assembly/assembly_fusion.py`](CAD/assembly/assembly_fusion.py); parts: the `*_fusion.py` script in each of `CAD/wrist`, `CAD/forearm`, `CAD/shoulder`, `CAD/base`, `CAD/covers`; bought things: [`CAD/bought/bought_fusion.py`](CAD/bought/bought_fusion.py) |
| `OpenMechArm skeleton` | the joints' outlines in their places, kept for reference. Last redrawn before the design review | [`CAD/skeleton/skeleton_fusion.py`](CAD/skeleton/skeleton_fusion.py) |
| `vendor/EYOU … (vendor model)` × 3 | EYOU's joint models, imported from their STEP files | imported by hand through the Fusion MCP |

The scripts run inside Fusion, through the Fusion MCP: send a script whose `run()` loads the file
and calls a function in it.

- **After changing a joint's position in `arm/arm.toml`:** open `OpenMechArm assembly` and call
  `sync()`, then `check()`. `sync()` removes and inserts again each joint that moved, so anything
  fixed to that joint's faces must be attached again.
- **After changing a size in `CAD/dims.py`:** open `OpenMechArm assembly` and call `build()`,
  `report()` and `export()` in that part's script. `report()` says whether a part now cuts into
  a joint. The simulator, the weights and the checks take
  the exported file from there. Then run `python check.py`. The covers follow the metal: draw them again too.
  A new part needs its four lines in `arm/arm.toml`; `python CAD/match.py` says so if they are missing.
- **After changing `arm/bought.toml`, `arm/wiring.toml` or a screw:** run `python CAD/bought/write_steps.py`, then open `OpenMechArm assembly` and call
  `sync()` in `CAD/bought/bought_fusion.py`. `show(("hotend",))` changes the tool shown; `check(...)` looks for overlaps with
  EYOU's real joint models, which the other checks know only as plain cylinders.
- **To redraw the skeleton:** open `OpenMechArm skeleton` and call `redraw()` in the skeleton
  script. (`build()` draws it into a new, unsaved design instead.)
- **Fusion's personal licence allows ten editable documents.** Keep few open, close each once it
  is saved, and leave the vendor models closed: the assembly only links to them. A script cannot
  mark a document read-only; that is done by hand in Fusion's data panel.

![The joints in the assembly](CAD/assembly/assembly-iso.png)
