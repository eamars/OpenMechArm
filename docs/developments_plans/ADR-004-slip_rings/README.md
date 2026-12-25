# ADR-004: slip rings

**Status:** decided, 2026-12-25, by the master coordinator for the owner, who reviews it: no ring at any joint. It changes nothing in the design.
**Closed** with that decision: no part changes, so nothing goes through DFM and DFA again. **Taken up again when** prints with something in the way become a regular job, the wrist's wires fail their 5,000 swings on the bench, or the owner has a job that needs a joint to turn without end. Then each part that section 4 names for the chosen line goes through DFM and DFA again.
**Its figures are those of the arm when it was studied.** Since then the shoulder's travel was cut to -110° to 3° and the large joints were made slower ([ADR-005](../ADR-005-shoulder_stop/README.md), [`arm/arm.toml`](../../../arm/arm.toml)). Both make a ring less needed, not more. So does a small clamp that since then holds J4's wires before they bend: they last about 32,000 full swings by sum instead of the 7,569 below, and some 180 of the hardest prints instead of 40. The decision stands.

**Decided: no ring at any joint.** Only J1, J4 and J6 can turn without end at all. No planned job asks it of J1 or J6. J4 runs out of travel only in prints with something standing beside the part. No ring on Moflon's lists carries what passes J4 or J6. The special one that would is too wide for the room behind J4 and too long for the room behind J6. And every ring puts the wrist camera's USB line through sliding contacts.

![Where a ring would sit, and how much room there is](ring-at-a-joint.svg)

## What is to be decided

| | Recommended | The other way, and what it costs | Judged by |
|---|---|---|---|
| **1. Rings or twisting wires** | Twisting wires at all six joints, as drawn | A ring at J4, the one joint a job winds up: a special order, the forearm laid out again, and the safety line, CAN B and the camera's USB through contacts | What the planned jobs gain. How long the wires last. What changes in the metal |
| **2. J4, when a print winds it up** | It turns back through the air, as the planner already does: 31 of 190 minutes in the hardest print tried | Wider travel on twisting wires: one whole turn each way lasts 1,651 full swings, and 5,000 are asked. Or the ring of line 1 | Time lost in a print. Wire life |
| **3. A tool that has to spin** | It brings its own motor, on the tool's 24 V and CAN, as the gripper does | A ring at J6: the wrist 7 mm longer or more, and the wrist camera on a line through contacts or moved off the flange | What changes on the arm for a job that is not planned |
| **4. The room under the base joint** | Stays: it is the cable's way in. A ring there is not planned | A ring at J1: three USB lines and a 20 A earth through one special ring, and the Jetson moved out from behind the base | What J1's hard stop is for. The USB line's length |

## 1. Joint by joint

Travel is `limit` in `arm/arm.toml`. The wires' life is what `python arm/wiring.py` prints; 5,000 full swings are asked of every joint.

| Joint | Travel | What ends it | Wires last, full swings | Can it turn without end? | What a ring there would gain |
|---|---|---|---|---|---|
| J1, base turn | -155 to +155° | a hard stop at ±157.6°, part of the safety case | 12,841 | yes | travel without limit. No job uses it: the most is 119°, at the gripper's holder |
| J2, shoulder | -180 to +3° | hard stops at -186.0° and +6.0° | 73,488 | no: the arm meets the bench | wire life only |
| J3, elbow | -155 to +155° | a hard stop at ±158.8° | 15,482 | no: folded right back, the wrist lies on the shoulder joint | wire life only |
| J4, forearm roll | -170 to +170° | a number in the controller, set by the wires | 7,569 | yes | travel without limit. Used only by prints with something in the way |
| J5, wrist pitch | -107 to +107° | the wrist's skin at 110°, its two brackets at 112.5° | 10,688 | no | wire life only |
| J6, tool roll | -170 to +170° | a number in the controller, set by the wires | 9,397 | yes | travel without limit. No job uses it: the most is 136° |

**What passes each bore** (`arm/wiring.toml`). Amps are steady / peak in each wire. A dot: it passes, with next to no current.

| Circuit | Wires | J1 | J2 | J3 | J4 | J5 | J6 |
|---|---|---|---|---|---|---|---|
| 48 V trunk | 2, 16 AWG | 5.6 / 8.2 | 5.6 / 5.9 | 5.6 / 5.2 | | | |
| 48 V wrist | 2, 18 AWG | | | | 5.1 / 5.1 | 5.1 / 5.1 | |
| 24 V tool | 2, 18 AWG | | | | 6.7 / 8.3 | 6.7 / 8.3 | 6.7 / 8.3 |
| Earth, in a fault only | 1, 20 AWG | 16.5 to 19.6, up to 1.5 min | the same | the same | 13.5, up to half an hour | the same | the same |
| Safety line | 4, 28 AWG | 0.12 | 0.12 | 0.12 | 0.12 | 0.12 | |
| CAN A | 2 | · | · | | | | |
| CAN B | 2 | · | · | · | · | · | |
| CAN C | 2 | · | · | · | | | |
| CAN tool | 2 | | | | · | · | · |
| Tool's zero for its CAN | 1 | | | | · | · | · |
| Tool present | 1 | | | | · | · | · |
| Wrist camera's USB | a whole cable to the forearm, then its pair | cable | cable | cable | 2 | 2 | 2 |
| Wrist camera's 5 V | 2 | in the cable | in the cable | in the cable | 0.2 | 0.2 | 0.2 |
| Wrist camera's trigger | 2 | | | | · | · | · |
| Shoulder cameras' USB | 2 whole cables | 2 cables | | | | | |
| **Loose wires, and cables** | | 13, 3 | 13, 1 | 11, 1 | 21 | 21 | 13 |
| **Bore, of 45 % allowed** | | 35 % | 23 % | 32 % | 34 % | 34 % | 22 % |

## 2. What it buys for the arm's jobs

Counted on paths that are already planned (`python docs/developments_plans/ADR-004-slip_rings/jobs.py <folder>`). Nothing was simulated for this page.

| Job | J1 turns | J4 turns | J6 turns | Whole turns back through the air | J4's wires last |
|---|---|---|---|---|---|
| Benchy in curved layers, 134 min | -28 to 28° | -92 to 87° | -63 to 67° | none | 25,154 such prints |
| Dome of 40 mm, 84 min | -32 to 32° | -87 to 93° | -62 to 64° | none | 11,988 |
| Tool plate, flat layers, 75 min | -28 to -15° | 66 to 79° | 22 to 36° | none | more than a million |
| The dome with a post beside it, 190 min | -31 to 34° | -170 to 170° | -74 to 110° | J4: 234 times, 31 min | 40 |
| The dome with a block in the toolhead's way, 121 min | -33 to 35° | -168 to 170° | -91 to 136° | J4: 110 times, 13 min | 59 |
| Charging ten shells | -23 to 62° | -31 to 25° | -76 to 90° | none | more than a million |
| Changing tools, levelling the bed | -23 to 119° | -70 to 72° | -44 to 121° | none | more than a million |

- **J6 never comes nearer than 34° to its limit,** and is never turned back. The nozzle stands 65° off J6's axis, so turning it about itself is mostly J4's work.
- **J1 uses a fifth of its travel in a print.** The holders decide: the gripper's stands at 119°.
- **J4 is the joint that winds up,** and only with something in the way. The two prints that show it are the path generator's own hard cases; in both a piece of the part was left out as well. A J4 without limit would save the whole turns back: 16 % and 11 % of those two prints. It would also shorten some of the 405 and 433 other long ways through the air, on which J4 turns 233° and 214° as a rule. How many of those are forced by the limit was not counted.
- **Wire life is a question only in those two prints.** There J4's wires last 40 and 59 prints by the rule of `arm/wiring.py`. That rule is good to a factor of ten at best. In every other job the wires outlast the arm.
- **J5 is the joint that is short of travel in most jobs:** 0.2° left in the dome, 4.4° at the shells. No ring helps there: its brackets meet.

## 3. Which ring

Moflon's lists, read 2026-12-25. All figures in [`facts.md`](facts.md).

| Series | Width | Length | Carries |
|---|---|---|---|
| MMC235, miniature | 12.5 mm | 23.5 mm | 18 rings of 2 A |
| MMC397, miniature | 15.5 mm | 34.1 mm | 24 rings of 2 A |
| MC573, capsule | 22 mm | 57.3 mm | 36 rings of 2 A |
| MUSB1221, with one USB 2.0 line | 22 mm | 33 mm with 13 small rings, 43.6 with 19 | rings of 5, 10 or 20 A on request; length then not listed |
| MUSB1222, with two USB 2.0 lines | 22 mm | not listed | up to 32 rings |

Common to the three read in full (MMC235, MC573, MUSB1221): gold on gold, 250 turns a minute, 10 million turns, 10 mΩ of noise at 10 turns a minute, leads of 28 AWG and 300 mm.

| Joint | What the ring has to carry | Nearest on the lists | Does it exist as listed? |
|---|---|---|---|
| J6 | 24 V, its return and earth at 8.3 A or more. 8 small ones. One USB pair | MUSB1221 with three 10 A rings and 12 small ones, which Moflon's page gives as an example of an order | no length is listed for it. The series is 26 mm long with 7 small rings and 33 mm with 13. From 2 A rings alone it takes 25, and the miniatures have 18 or 24 |
| J4 | The same, and 48 V with its return at 5.1 A, CAN B, the safety line: 5 thick, 14 small, one USB pair | MUSB1221 with five 10 A rings and 14 small ones | a special order. 43.6 mm with 19 small rings; longer with five of them thick, and by how much is not listed |
| J1 | 48 V and its return at 8.2 A. An earth that stands 16.5 to 19.6 A for a minute and a half. 10 small ones. Three USB lines | none: the 22 mm USB rings have one or two lines. Moflon says it builds up to eight lines to order | a special order. Whether it stays 22 mm wide is not known |

- **Power on rings in parallel:** Moflon allows it and counts them fully. This repo does not for spring pins ("two never share evenly", `arm/wiring.toml`), so a ring of the full current is asked for.
- **The ring kept for the base in `arm/bought.toml`** (22 mm, two circuits of 15 A, twelve small ones) is older than the wire list: it has no earth and none of the three USB lines.
- **Price:** Moflon publishes none, and its shop lists neither series. **Delivery:** listed parts in 3 to 7 days from stock, specials in 3 to 4 weeks, and then the way to the owner, about two months. One year of warranty.

## 4. Where it sits, and what it changes

The bore's tube turns with the output and ends just inside the joint's back ([`joints.md`](../../joints.md)). So the ring sits behind the back, on the axis. Moflon's rules: one half is screwed down by its flange, the other is turned by its own wires and never forced. The ring carries only its own weight, and its leads take no pull.

- **Fixed half:** on a printed holder, screwed to the part that holds the joint.
- **Turning half:** its wires run into the tube. A split printed plug in the tube's end turns them. Not designed.
- **The joint's own power plug is in the way.** On every joint it stands 10.9 to 12.0 mm from the axis and 6.4 to 6.5 mm out of the back. The small plugs sit flush. A ring up to about 20 mm wide goes beside it. A 22 mm one has to start behind it.
- **Weight:** Moflon gives none. A 22 mm ring is taken as 0.08 kg, as `arm/bought.toml` assumes; with holder and leads 0.1 kg.

| Ring at | Room there | What it adds | Parts that change, and so go through DFM and DFA again |
|---|---|---|---|
| **J1** | kept: a 40 mm hole in the base plate. The ring hangs 39 mm below the plate, through the bench top | nothing on the arm. 0.08 kg on the bench | `slip ring`, `slip ring, holder`, `slip ring, holder's flange` drawn again for the real ring. `wire clamp, base` goes, with its foot in that hole. A hole in the bench top under it. If J1 is to turn without end: `stop ring 1` and its screw go, `base top` loses that thread, and the Jetson leaves its place behind the base |
| **J4** | 25 mm behind J4's back are free all round. Further back the converter stands 9.8 mm from the axis and the forearm board's room 7.5 mm: 15 mm wide at most | no length. 0.1 kg at 0.35 m from the shoulder: 0.3 N·m more on J2, which holds 42.3 of 50 | for a 22 mm ring: `forearm` (the converter's face 1.2 mm further out, or the converter elsewhere), `forearm board` with its ears and standoffs (a strip 3.5 mm deep), `wire clamp, forearm, wrist end` and `wire clamp, forearm, arm` (become the holder). The forearm has been through CAM with three clampings: that is done again |
| **J6** | the wrist's own rule (`SWING` in `CAD/dims.py`): nothing that swings with J6 reaches further than 36 mm from J5's axis. That leaves 14 mm in front of wrist bracket 1 for J4's wires. The power plug ends 8.2 mm from that axis. So a 22 mm ring may be 26 mm long: one USB line and 7 rings of 2 A (sum) | J6 needs 11 rings, three of them thick. At 33 mm the ring reaches 7 mm too far (sum): the wrist 7 mm longer or more. That puts 0.2 to 0.3 N·m more on J2 and J3 with a 2 kg load (sum). The ring itself: 0.1 kg at 0.53 m, 0.5 N·m on J2 | `wrist bracket 1` or `wrist bracket 2` (longer), with it `forearm` or `wrist_to_tool_face` in `arm/arm.toml`, every planned path, the skin's `wrist-1-body`, `wrist-1-cap`, `wrist-1-seam`, `wrist-2-shell`. `wire strap, wrist bracket 2` becomes the holder. If the camera leaves the flange: `camera bracket`, and the flange's slot for its wires |
| **J2, J3 or J5** | the open side of the joint; 35, 35 and 30 mm are kept there | 40 mm or more sideways at J2 and J3, 50 or more at J5 (sum). J5's would end 176 mm from the arm's middle | a holder each. Nothing is gained but wire life |

## 5. Signals through a ring

| Signal | Rings it would pass | What is known | Not known |
|---|---|---|---|
| CAN, 1 Mbit/s | CAN tool: J6, and J4. CAN B: J4, and J1 | an earlier machine of the owner's ran classic CAN at 1 Mbit/s through its Moflon ring, 1,000 messages a second. Three rings add 0.4 Ω to each wire of a 60 Ω line (sum). A lost bit is sent again by CAN itself | how often a contact opens for an instant. Moflon gives noise as resistance only |
| Safety line | J4, and J1. Not J6: it ends at J6's back | 0.12 A at most, as the wire list assumes. An open wire stops the joints behind it, and the fault waits for a reset by hand. So a contact that opens stops the arm: safe, but a stop for nothing | how short an opening EYOU's input ignores. On the first joint: open one wire for 0.1, 1 and 10 ms |
| USB 2.0, 480 Mbit/s | J6, J4, J1 | Moflon gives no loss and no impedance, only an error rate, "10E-11". At the camera's 31 to 61 Mbit/s that is one damaged packet in 27 to 54 minutes if it means 1 in 10^11, and ten times as often if it means what it says (sum). The stack's test asks for no lost picture in an hour | whether the camera loses a picture for it |
| The same, as a shape in the line | | with a guessed ring the signal stays at 297 to 307 mV with good parts and 184 to 235 with poor ones; 150 are asked (`python docs/developments_plans/ADR-004-slip_rings/usb-ring.py`). So the ring's shape does not decide; its contacts do | noise from the 24 V and 48 V rings beside the pair in one housing |
| Wrist camera's trigger | J6, and J4 | a pulse of 0.1 ms, 25 a second; the camera wants 2 µs or more. A missed one is a missed picture, and the pictures' times show it | |
| Tool present | J6, and J4 | the forearm board gives 24 V only while it reads the tool's resistor, and never gives it back by itself. A contact that opens switches the tool off | how long that circuit waits |
| 24 V, 48 V | J6, J4, J1 | five 2 A rings side by side lose 0.5 V of the tool's 24 V at 8.3 A (sum); 1.2 V are allowed, 0.29 are used | the leads of a 10 A ring |
| Earth | every ring | it needs a ring of its own, rated like the supply's | whether a sliding contact may be the earth's only way. Moflon says nothing |

**The other ways round for the camera:**

- **The wrist camera before J6,** on wrist bracket 2. A ring at J6 then carries no USB, and Moflon's capsule with three thick rings is enough. The cost: the picture no longer turns with the tool, and the gripper's jaws turn in it.
- **Car Ethernet through the ring.** It is the stack's way back already, on the same pair. Its signal sits near 33 MHz where USB sits at 240, and it is made for 15 m of plain pair. Moflon lists Ethernet rings from 22 mm with one line, for 10, 100 and 1000 Mbit/s; of the one-pair kind it says nothing.

## 6. The joints themselves

- **EYOU's joint counts far past one turn.** Position is a 32-bit count, 524,288 to a turn of the output: 4,096 turns each way (sum). Its own turning limits are off as shipped.
- **After 4,096 turns one way the count is full.** What the joint does then, the papers do not say. At J4's 120°/s that is 3.4 hours of turning one way.
- **With the power off the output encoder knows the angle within one turn** ([`mechanics.md`](../../mechanics.md)). With a ring that is all a joint needs. Whether the joint itself comes back with its count of turns is a question for the first joint on the bench ([`todo.md`](../../todo.md), section 3).
- **EYOU's own arms with these joints do not do it:** J1, J4, J5 and J6 of the EC05 turn ±175°.
- **Other arms:** Universal Robots gives ±360° at every joint of the UR5e. Only its smallest arm turns its last joint without end.
- **What would have to learn of a joint without a limit:** `limit` is read in `arm/kinematics.py`, `arm/buses.py`, `arm/wiring.py`, `sim/model.py`, `sim/bus_arm.py`, `sim/bus_check.py`, `sim/supply.py`, `sim/check.py`, `sim/apps/tool_change.py`, `toolpath/generate.py`, `toolpath/machine.py`, `CAD/travel.py` and `Firmware/control/describe.py`. `arm/kinematics.py` already takes a whole turn more or less as the same pose, where that brings a joint inside its limits; without a limit it would take the nearest. The controller would set no turning limit in that joint and count the turns itself. `arm/wiring.py` knows a ring at J1 only.
- **J1 without its stop.** The stop is what keeps the arm out of the 45° behind the base. The stack puts the Jetson there, "where J1 never points", to keep the camera's line at 2.2 m. Without the stop nothing in the metal keeps the arm from sweeping round, and a runaway ends only with the emergency stop: within 0.65 s, which is 49° at J1's 75°/s (sum). So either the stop stays, and a ring at J1 buys only wire life it does not need, or the Jetson moves and the line grows to 3.4 m.

## 7. An earlier machine of the owner's

Its yaw axis turns without end through a Moflon ring. Read in that project's own records; which Moflon part it is, is written nowhere there.

- **It carried** the yaw motor's 24 V, classic CAN at 1 Mbit/s, and the computer's 5 V.
- **CAN came through:** the motor's 1,000 messages a second. One fault is on record, both CAN controllers stopping in the same instant; the owner puts it down to a motor at its end stop, the record does not prove it, and both shared the weak 5 V ([ADR-001](../ADR-001-hardware_stack/)). CAN FD is kept for a test of its own.
- **The 5 V sagged.** The computer recorded under-voltage, and its notes put it down to the 5 V that came through the ring. Here only the camera's 0.2 A would pass, 0.05 V a ring (sum).
- **The terminals had no names.** Any wire fitted any hole, so a reversed one could not be seen. Its answer: marks on the terminals, power and CAN on separate blocks, a fuse in the power, and a check of the bus before anything is commanded.
- **Its friction changed with the angle,** as the yaw drive's settings note. 0.3 N·m was allowed for the ring's drag. Moflon gives 0.02 to 0.2 N·m for the rings here; J4 is limited to 10 N·m and J6 to 9.
- **Its rule for cameras:** "Camera links (CSI, USB 3) do not survive a slip ring." Its plan puts the computer on the turning side, with the cameras. Here that would be a Jetson on the forearm.
- **Free turning needed a drive that counts turns,** or one that is commanded across the seam without a fault. That became a gate in its choice of servos.

## 8. The options

| Option | Gain in the planned jobs | Wire life | Length, width, weight | Signals through contacts | Safety | Parts that change | Ring and delivery |
|---|---|---|---|---|---|---|---|
| **No ring** | none lost: J4 turns back, 31 of 190 min at worst | 7,569 full swings at worst, 5,000 asked. The bench's twist test decides | none | none | as it stands | none | none |
| **J1 only** | none: 119° of 155° used | J1's go from 12,841 to no limit | none on the arm | three USB lines, CAN A, B, C, safety line, earth | the stop stays, or the Jetson moves | the base's small parts, a hole in the bench | special: 3 to 4 weeks, then about two months on the way |
| **J6 only** | none: J6 is never turned back | J6's go from 9,397 to no limit | wrist 7 mm longer or more, 0.1 kg at the wrist | wrist USB, CAN tool, tool present, earth | none of the joints' own lines pass | a wrist bracket, the arm's lengths, the wrist's skin, every path | a USB ring with three thick rings; length not listed |
| **J4 only** | up to 16 % and 11 % of the two prints with something in the way | J4's go from 7,569 to no limit | no length, 0.1 kg in the forearm | wrist USB, CAN B, CAN tool, safety line, tool present, earth | a contact that opens stops J5 and J6 | forearm, forearm board's room, two printed clamps | special: 3 to 4 weeks, then about two months on the way |
| **J4 and J6** | as J4 only | J5's wires still twist | both of the above | wrist USB through two rings | as J4 only | both of the above | two specials |
| **J1, J4 and J6** | as J4 only | J2, J3 and J5 still twist | both, and the base | wrist USB through three rings, CAN B and safety line through two | both of the above | all of the above | three specials |
| **All six** | as J4 only | no wire twists | and 40 to 50 mm sideways at J2, J3 and J5 | every line through up to five rings | as above | and three holders more | six specials |

**Recommended: no ring.**

- **The gain is one joint in one kind of print,** and it is time, not reach: the planner already brings J4 round.
- **The wires are not the weak point by the sum.** They pass with 7,569 full swings where 5,000 are asked, and the planned jobs use almost none of that. The twist test of the wrist's wires is on the bench list anyway.
- **Every ring puts the stack's weakest line through contacts.** The camera's USB fails already when every assumption is at its worst.
- **Taken up again when** prints with something in the way become a regular job, or the wrist's wires fail their 5,000 swings on the bench.

**Next best: a ring at J4 alone.** It costs a special ring, 22 mm wide and 43.6 mm long or more, the forearm through DFM, DFA and CAM again, the forearm board's room cut before that board is drawn, a place in `arm/arm.toml` for a joint without a limit, with every file that reads `limit` to follow it (section 6), and three bench questions that are open: the safety input, the count of turns, and USB through contacts.

## Not known

| What | What would tell |
|---|---|
| Length and weight of a Moflon ring with 10 A rings and a USB line | its drawing, which comes with an order; the shop is not asked at this stage |
| What such a ring costs | the same |
| Whether three USB lines and a 20 A earth fit a 22 mm ring | the same |
| How short an opening EYOU's safety input ignores | the first joint on the bench |
| Whether a joint keeps its count of turns with the power off, and what it does when the count is full | the first joint on the bench |
| How often a ring's contact opens, at J4's and J6's speeds | one ring on the bench, with CAN and a camera through it for an hour |
| How many of the long ways through the air J4's limit forces | the path generator run with J4's limit taken off: a change to its inputs, not done here |
| Which Moflon part that machine has | the owner |

Every figure's source: [`facts.md`](facts.md).
