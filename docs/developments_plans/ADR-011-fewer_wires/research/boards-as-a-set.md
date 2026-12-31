# The arm's boards as a set

- **Asked:** Looked at together, what could be fewer or simpler on the arm's nine board designs?
- **Came out:** Twelve proposals. First: one strip of lights a link in place of four boards, the converter's board built into the forearm board, and ten wires that can go without touching a board. The strip was not taken. What became of each: [ADR-011](../README.md), part 4.
- **When:** 2026-12-28

Independent study, 2026-12-28. Nothing in the design was changed.

## The question

Nine board designs sit on the arm and in its tools. Looked at together: what could be fewer, simpler, cheaper, or easier to build and service, without giving up what they are for? The owner's reason: "More wire also means more chance of poor contact, and more place to fail." The safety line, the CAN lines and the converter have studies of their own; this one says where it touches them.

**How a claim is marked:** [repo: file] read there. [count] counted by me from the repo's files, by scripts that only read. [fetched n] a page I opened, n under Sources. [search n] a search result's summary, the page not opened. [own] my general knowledge, not checked.

The T board's files and pages were being changed while I read. Its figures are those of about 16:00.

## 1. The set as it is

| Board, how many | Where | Size in mm, copper | Parts placed, kinds | Places for wires | Cables, wire ends | Without it |
|---|---|---|---|---|---|---|
| T board, 3 | base plate, shoulder bracket, upper arm | 50 x 34, six layers, both sides | 79, 52 | 6 screw terminals, 6 sockets; the sixth, for a debug probe, is new today | 7 to 10, 18 to 24 each | The branch could be two lever terminals, the drawn stand-in. Lost: that link's motion sensor, volts and amps, two temperatures, fan, lights, a camera's trigger |
| Control board, 1 | base plate, behind the arm | 120 x 75, four layers, one side | 146, 56 | 10 sockets, 2 USB on its modules | 10, 28 | Nothing speaks to the joints. The one wall between control and power |
| Forearm board, 1 | forearm, 30 mm over the bar | 146 x 80, four layers, one side | 163, 87 | 6 screw terminals for 8 lugs, 7 sockets | 14, 35 | The wrist's and the converter's fuses, the tool's 24 V switch by circuit, the bridge to the tool's CAN, where the wrist's wires part |
| Converter's board, 1 | on the converter's nine pins | 58 x 61, two layers | 33, 18 | 7 soldered wires | 2, 7 | The capacitors the converter asks for, and "off unless told" |
| Contact block, 1 and a spare | tool flange | Ø28 with ears, two layers, 1.2 thick | 31, 19 | 13 holes for wires, 9 used; 11 spring pins | 6, 9 | No tool gets power or data |
| Pad board, 1 a tool, 2 spares | each tool plate | Ø39.6, two layers, 1.0 thick, hard gold | 34, 19 | up to 9 soldered wires, 11 pads | 3, 9 on the gripper | No contact, and the tool has no name |
| Gripper's board, 1 | gripper's body | 48 x 26, four layers, one side | 28, 22 | 1 socket | 1, 4 | The gripper is not named on CAN; no motion sensor at the wrist |
| Hotend's board, 1, later | hotend tool | 46 x 44, six layers, both sides | 109, 56 | 4 sockets | 6, 18 | No print. Looked at again with the new tool [repo: docs/todo.md] |
| Light piece, 16 | skin, four a link | 57 x 10, two layers | 12, 7 | 2 sockets | 2, 8 | No marks for the cameras |

Sizes and layers: [repo: each board's README, docs/electrics.md], held against the layout files. Parts, kinds, wire ends: [count, the .kicad_pcb files and arm/cables.toml].

- **In all:** 9 designs. 26 boards on the first arm with gripper and touch probe, 28 with the hotend. About 900 placed parts. 7 processor modules, 8 with the hotend.
- **What a board house charges is hardly in the repo.** Five bare pad boards: US$48.82 at PCBWay, 18.80 at JLCPCB [repo: pad-board README]. The T board: "Six layers cost more for each board; no shop was asked" [repo: docs/todo.md]. A module: about 5 dollars [repo: ADR-001].
- **JLCPCB's own fee pages** [fetched 16, 17]: one-sided assembly in its cheap class costs $8.18 to set up, $1.53 for the stencil, $3.07 for each kind of part outside its basic list. Parts on both sides need its standard class: $51.12, $16.42, and $1.53 for every kind of part. A single board there must be 70 x 70 mm or more.
- **So the T board and the hotend's board are in the dear class** and too small to be ordered singly: about $140 of fixed fees for a T board order before boards and parts, by my sum. No quote was asked.

## 2. Where the counts come from

The arm has 121 cables with 316 wires [count, arm/cables.toml]; 154 small contacts are crimped by hand [repo: BOM.csv]. Through the joints pass 25 wires at J1, 17 at J2, 15 at J3, 21 at J4, 21 at J5, 13 at J6 [count, arm/wiring.toml].

The figures below are my counts from `arm/cables.toml`, `arm/wiring.toml`, `BOM.csv` and the boards' layout files, where no other source is named.

| | Contributor | Numbers |
|---|---|---|
| 1 | Lights | 16 boards, 16 cables, 64 wires, 32 plugs without a latch, each with a drop of glue. The largest block of boards and of cables |
| 2 | Camera wires | 20 cables, 52 wires. 12 of the 25 wires through J1, 6 of 21 through J4 and J5, 6 of 13 through J6. Four plug pairs and three camera plugs made by hand, 8 of the 13 sleeve pieces, 6 resistors soldered at the cameras |
| 3 | Safety line | 6 cables, 24 wires, 4 wires in five bores, about 44 hand crimps. 13 empty plugs of its kind, 12 of them only so that a safety plug cannot go into a joint's service socket [repo: docs/electrics.md]. The safety study's |
| 4 | CAN, four lines | 12 cables, 23 wires. 6 wires through J1 and J2. Six thin reference wires. Two end plugs made by hand from a resistor and a fuse. On the boards 4 isolated and 6 plain CAN parts. The CAN study's |
| 5 | 48 V tree | 11 cables, 22 wires. 26 ring lugs under 24 screws with thread glue, on four boards. 8 soldered power plugs |
| 6 | Sensors and fans | 10 cables, 28 wires: 8 sensors, 3 fans, 3 plug pairs in the fans' wires, about 22 hand crimps |
| 7 | The forearm | Forearm board and converter's board: 196 parts, 20 places for wires, 14 cables, 42 wire ends. Two wires fork into two contacts each, soldered under shrink tube. To take the board out, 6 to 12 cables come off [repo: ADR-001] |
| 8 | Modules fitted by hand | 7 modules, about 150 solder joints by hand. 83 socket contacts on the four buried boards once the forearm board follows |
| 9 | Tool mount | Contact block: 9 wires and 5 large pins by hand. Each pad board: up to 9 wires, a solder bridge, glue |
| 10 | Kinds of part | About 200 over the nine designs, about 140 on one design only. The chips are shared well: the 5 V part, the CAN part, the motion sensor and the ADC are each on three or four designs. The spread is in small parts: 49 kinds of resistor, 30 on one board only. Plugs come from about ten families, with five crimping tools and a release tool [repo: BOM.csv] |

## 3. How other arms lay out their electronics

**Industrial arms and cobots: the drive is in the joint, the joints are chained, little passes a joint.**

- Universal Robots: the cable to the arm has two wires of 48 V, two of 0 V and one RS-485 pair [search 1].
- Synapticon's ring-shaped drive loops bus, logic supply, safe stop and brake through from joint to joint [search 2].
- HEBI: a power terminal with two ports for chaining, Ethernet in and out, the stop input on the same terminal [fetched 3].
- Kinova's Gen3 runs Ethernet inside [search 4; repo: ADR-001].
- EYOU's own arm: one power cable and one bus cable to the arm [repo: Hardware/vendor/manuals/ec-arm-manual-v1.1.md]. EYOU's joints have paired sockets, joined inside, for power, CAN and the safe stop [repo: docs/joints.md].
- Humanoids with such joints: four conductors a joint, power and CAN, in one plug [fetched 5].

**What follows for this arm.** Its joints already are the junctions for CAN and the safety line. The T boards exist because EYOU advises a tree, not a chain, for the big joints' power [repo: docs/electrics.md], and because the owner wants sensing and lights on every link. None of those arms carries cameras, lights and a board on each link as well. That, more than the boards' circuits, makes 25 wires at J1 where the simplest of them have 4 to 6.

**Open and hobby arms: two patterns.**

- All electronics in a box, a cable to each motor: AR4 [search 6], and PAROL6 with one board for processor, stepper drivers, CAN and a stop input [fetched 7]. Many wires in the arm, one board to service.
- Actuators chained on a bus. SO-101: three wires from servo to servo [search 8]. OpenArm: motors on CAN FD [search 9]. moteus: a power plug and a 3-pin CAN plug on each controller [search 10]. Printer toolhead boards: four wires back, 24 V, ground and the CAN pair [search 11]. This arm's tool side is built that way already.

**How well-regarded open hardware keeps a family of boards simple.**

- One plug, one pin order, one colour code on every board: SparkFun's Qwiic [fetched 12]. Pixhawk: one plug family, supply on the first pin, ground on the last [search 13].
- Two alike sockets, in parallel, on every bus node. T pieces are avoided, as each is one more place to fail. Every power input has a fuse [fetched 14].
- The same page calls the small JST GH plug "not suitable for safety-critical hardware" [fetched 14]. The arm's safety line uses it because EYOU's joints do.
- Debugging without a socket: pads for a cable with spring pins [search 15]. The T board got its own form of this today.

**Not found:** how Universal Robots and Kinova wire joint to joint inside; OpenArm's wiring diagram; whether a board house fits these lights on a flexible strip; a price for any board of ours.

## 4. Proposals

**Cheap and safe: inside electronics' own area**

1. **A house list of small parts.** Resistors and capacitors rounded to one short list, and near-twins looked at circuit by circuit (LM2903 and LM2903B, SS310 and SS510, AO3400A and AO3422). Each kind saved is a fee on every order [fetched 16] and one thing less to stock. Costs a second look at each swapped part, at each board's next layout.
2. **The fan steered by the board's own warmth.** At the base and the shoulder the first sensor hangs in the air on two wires to steer the fan; the base has no fan [repo: t-board README, docs/todo.md]. The motion sensor has a thermometer inside, and three inputs of the board's ADC are tied to zero. Saves 2 sensors, 4 wires, 4 crimps. Risk: ST promises no accuracy for that thermometer [search 18]; it is set against the other sensors when cold, or a chip sensor goes on a free input.
3. **The six thin CAN reference wires left out.** By the repo's own words they give each joint's shell "a second way to earth" beside its screws, and are "too thin for a short" [repo: docs/electrics.md, arm/wiring.toml]. Saves 6 wires, 6 crimps, and each earth lug holds two wires, not three. The meter on the first joint decides, as planned. Risk: one path less for interference. Touches the CAN study.
4. **The hotend's board one-sided when it is drawn again; the T boards ordered as one panel of four.** One-sided, the hotend's board moves to the cheap class. The T board cannot: it may not grow.
5. **One row of test pads, named in print, on each board that has room:** 5 V, 3.3 V, zero, CAN high, CAN low, the firmware's text. Today no names are printed, and a picture shows where the meter goes [repo: the boards' READMEs]. Saves time at every first try and repair. Not on the T board.
6. **The scripts that drew the boards kept in git.** The blocks several boards share (processor, motion sensor, CAN, 5 V) are drawn by `out/electronics/draw/circuits.py`, and `out/` is not in git. Whoever lays out the next board has only the copies inside each KiCad file.

**These need a decision**

7. **Lights: one strip for each link, not four pieces and four cables.** Each link's four pieces sit in one printed shell [repo: BOM.csv]. A flexible strip with eight lights and one plug makes 4 parts and 4 plugs of 16 boards, 16 cables and 32 glued plugs [own: such strips are common; not checked at a board house]. Two boards a link, one a side, is the smaller step. Cost: the skin's seats drawn again; a dead light means a new strip; each light must still lie at a known place. Touches ADR-001, section 4, and the skin.
8. **The converter's board folded into the forearm board, in one new layout.** If the converter study ends in a smaller part, it can stand under the forearm board with its pins in it. Saves a design, 7 soldered wires, 2 lugs, the 6-pin power plug with 5 crimps. Cost: the heat's way and the wires now under the board, which mechanical must agree. The forearm board is being laid out anew for the socket now. If the converter's and the CAN study are decided soon, one layout and one reading serve all three; that is the coordinator's call.
9. **No T board at the base.** J1's branch by the two lever terminals drawn already; the base's lights on the control board's light socket, which is free and counted in its 5 V [repo: control README]. Saves a board, a module with its socket, 6 lugs under screws and a node on CAN C, in the place that takes 16 screws to reach [repo: docs/todo.md]. Lost: the bench's motion sensor, J1's own share of the amps, two temperatures. Risk: the base's lights then belong to the control side and lie near 48 V; a wire rubbed through joins the two sides, which the watch finds.
10. **The two shoulder cameras behind one small USB hub on the yoke.** Saves 4 of the 25 wires through J1, one plug pair, one sleeve. Cost: a bought part on the moving shoulder that can fail, both cameras on one USB line, about 0.2 V lost in the thin 5 V pair (my sum). ADR-001 dropped a hub at the forearm, but for the signal, not for wires.
11. **No plug pairs behind the base.** Each camera's thin wires end in a USB plug at the Jetson, 0.3 to 0.6 m on, in a sleeve. Saves 3 plug pairs with 24 crimps, and a junction in a line whose signal has little to spare [repo: ADR-001]. Cost: three USB plugs soldered by hand.
12. **The sensors on the base top and the shoulder bracket dropped.** A joint reports its own warmth, and only the two bars' sensors correct a length [repo: t-board README, docs/accuracy.md]. With 2, the base then needs no sensor plug. Saves 2 sensors, 4 wires, 2 glued spots. Lost: the one measurement that could bear out the heat sum there, of which "Nothing of it is measured" [repo: docs/todo.md]. Mechanical's call.

**What the standing wishes cost** (none is proposed for removal)

- **A processor on every board:** 7 modules, about 150 joints by hand. The gripper's board exists for a name and a motion sensor: 28 parts, four layers, one cable.
- **The module in a socket:** 83 more contacts in an arm that shakes. The shake test decides [repo: docs/todo.md].
- **Isolation:** 4 isolated CAN parts, 2 isolated supplies, 9 optocouplers.
- **Boards ordered assembled:** by hand remain the modules, the large spring pins, and the wires on contact block, pad boards and converter's board.
- **A motion sensor on every board:** one small part each. **Lights:** see 7.

## 5. The three I would do first

1. **Lights as one strip a link (7).** The largest cut in boards, cables and plugs without a latch. It touches no metal and no other board, and the skin is still open.
2. **One new layout of the forearm board, with the converter's board in it (8).** The forearm is the busiest node and the hardest to service. The saving is real only if that board is laid out once, so the order of the decisions matters more than the idea.
3. **The wires that go without touching a board (2 and 3).** Ten wires, ten crimps and two sensors less, for a meter reading that is planned anyway and a few lines of firmware.

Not among the first: the base's T board (9) and the camera changes (10, 11). They save wires at J1, where it counts most, but each gives something up and wants the bench.

## 6. What only the bench tells

- Whether the low sockets hold in the shaking arm [repo: docs/todo.md].
- Whether pin 3 of a joint's CAN socket is its shell and nothing else (3).
- How far the motion sensor's thermometer is off, and how late it follows the air (2).
- Whether a strip of lights lies where the cameras need it, also after the shell was off (7).
- Whether cameras lose pictures through a hub, or without the plugs behind the base (10, 11): the hour's test planned at J1.
- How warm a forearm board gets right over the converter (8).
- How many hand-crimped contacts fail the pull test: the true rate of "poor contact".

## 7. Found stale or contradictory in the repo

- **`docs/electrics.md`, "Our own boards":** still says the module is "soldered onto a base board". Its table of what can be reached has no line for the T board's new probe plug.
- **`docs/todo.md`, the review line on reaching the plugs:** its heading says no board in the arm gets a debug plug; its last sentences, and the T board's page, say it does.
- **`BOM.csv`:** socket strips and round pins are counted for the three T boards only, though the forearm board is decided to get them. The T boards and their stand-ins, 6 lever terminals and 3 clips, are both counted as on the arm.
- **The forearm board's page** gives its room, 131 x 92, and never its outline, 146 x 80, which is longer than that room.
- **The contact block's page and `docs/todo.md`** speak of eleven wires soldered to the block. By the block's own list of holes and by `arm/cables.toml` there are nine, as the 24 V has one wire each way.

## Sources

1. Universal Robots, the robot cable: https://www.universal-robots.com/articles/ur/changingrepair-or-modifying-the-robot-cable (gave 404 when opened)
2. Synapticon Circulo: https://www.automate.org/products/synapticon-inc/somanet-servo-node-circulo-7-700
3. HEBI, hardware: https://docs.hebi.us/hardware.html
4. Kinova Gen3: https://www.kinovarobotics.com/uploads/Kinova_Onepager_Gen3_2026_EN.pdf
5. Hollow-shaft joints: https://humanoid.guide/hollow-shaft-cable-routing-humanoid-joints/
6. AR4 kit: https://www.omc-stepperonline.com/ar2-robot-package-kit-stepper-motor-driver-power-supply-and-bracket.html
7. PAROL6 control board: https://hackaday.io/project/191860-parol6-desktop-robotic-arm/log/222400-parol6-control-board
8. SO-101: https://huggingface.co/docs/lerobot/en/so101
9. OpenArm: https://github.com/enactic/openarm
10. moteus: https://mjbots.github.io/moteus/reference/pinouts
11. CAN toolhead boards: https://github.com/maz0r/klipper_canbus/blob/main/toolhead/ebb36-42_v1.0.md
12. Qwiic: https://www.sparkfun.com/qwiic
13. Pixhawk pinouts: https://docs.holybro.com/autopilot/pixhawk-6x/pixhawk-baseboard-pinout
14. DroneCAN, hardware: https://dronecan.github.io/Specification/8._Hardware_design_recommendations
15. Tag-Connect: https://www.tag-connect.com/info
16. JLCPCB, assembly's price: https://jlcpcb.com/help/article/pcb-assembly-price
17. JLCPCB, what assembly can do: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
18. ST, the LSM6DSV16X's thermometer: https://community.st.com/edge-ai-134/lsm6dsv16x-temperature-sensor-and-learning-tools-for-mlc-and-fsm-147087

My counting scripts: the researcher's scratch folder `research-boards`, which is not kept.
