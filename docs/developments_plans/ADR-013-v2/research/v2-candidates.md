# What could go into v2: the candidates, from the record

- **Asked:** What could go into v2, by everything on record up to v1's cut?
- **Came out:** One change already chosen: the tool's power, with no converter on the arm. v1's open findings in the metal come before it. It takes heat out of the arm, not wires: 121 cables become 127. The owner's answer came later: [ADR-013](../README.md) holds.
- **When:** 2026-12-28
- **Subject:** The whole arm

Written 2026-12-28 for the master coordinator, by a researcher who took no part in the design. A study of the record: nothing was changed or run, no shop asked, no web. Each row names its source.

- "msg 122" is message 122 in `out/coordinator/v2/owner-messages.md`.
- Areas: mech (mechanical), making (making and assembly), elec (electronics), soft (software).
- "Rec" is what the record recommends.

## 1. The short answer

- **v2 is one change the owner chose: the tool's power.** No converter on the arm, 48 V at the tool mount, each tool makes what it needs, a second clamp at the arm's foot, the hot tool fed along its filament tube.
- **Before it come the metal's open finds from v1,** so that each part is drawn and cut once.
- **It takes parts and heat out of the arm, not wires:** 121 cables become 127. Fewer wires come only with the safety line, and that needs a bench.
- **Three boards are laid out** (forearm, control, a new clamp board) and one goes (the converter's).
- **The printhead's unfinished pieces belong with it,** as the tube now carries the hot tool's power too.
- **Four choices wait for the owner:** the safety line, the lights, how the zeros are checked, the slip ring's last word.
- **Nothing is ordered, and software only follows the hardware.**

## 2. The candidates

### A. Already the owner's direction for v2

| # | What | Source | Areas | Depends on | Still unknown |
|---|---|---|---|---|---|
| A1 | The tool mount hands out the arm's 48 V. No converter on the arm, no new wire through a joint, each tool makes what it needs | msg 124: "What we discussed are for the next refinement (v2)". msg 122: "without the DCDC converter we can save much more space on the arm". ADR-011 part 3, "When it goes in" | elec, mech, soft, making | the height under the forearm board (mech) | the board's values are "a first try, not a design" (`out/electronics/v2/v2-electronics.md`); no small fuse for 100 V found yet for the pad board |
| A2 | A second clamp at the arm's foot: it holds the line at 56.5 V when the power box's braking module is dead or the trunk is unplugged. A small board of ours, its resistor on the base plate | msg 122: "Yes we can put the suppression circuit to the base." ADR-011 part 3 | elec, mech, soft | two new threads in the base plate; B4 | its fuse is not reckoned against its resistor: stuck on, it makes 339 W |
| A3 | The hot tool gets its 24 V along its filament tube, from a supply at the bench, "until a step-down in the tool is shown to fit" | ADR-011 part 3, "When it goes in". msg 117: "your D is also appealing". msg 122: the head has no 48 V heater | elec, mech, soft; the power box, the owner's own build | the box gets a supply, a fuse, a contact, four terminals, a wider gland | the supply's size; one pin of the hotend's plug would carry 3.8 A where the wire list allows 2 A. One of three guards against a heater that stays on is lost; the box's contact takes its place |
| A4 | The tool's power sized over what tools really take | msg 119: "nothing will need 300W. It was sized for previous print head." | elec | the tools in view | no figure is the owner's. The study's: 120 W warming up, 100 W for good, through the mount. msg 117: "I cannot make decision with limited visibility" |

### B. Follows from A, or from a fault found in v1

| # | What | Source | Areas | Depends on | Still unknown |
|---|---|---|---|---|---|
| B1 | One pass over the metal settles nine of v1's ten open drawings (the tenth is C6): deeper holes for the earth lug on four parts and under the posts' lower thread, the tool plate's two M6 beside a pocket, three proposed values | `docs/drawings/README.md`; `out/coordinator/reader-drawings-4.md`; to-do, "Shop drawings": "as the first piece of v2" | mech, making | nothing: first | drafted outside git (`out/yoke/metal-v2.patch`, eight parts): not landed, not through CAM, not read |
| B2 | The tool paths let a tap that goes right through run on, on nine parts | to-do section 1: "Done once, together with the next change of metal" | making | B1 | none |
| B3 | The forearm board laid out anew: 48 V to the tool's switch by copper, a second transistor, a guard against a trunk put on the wrong way round, new limits. The converter's board goes | `v2-electronics.md` | elec, mech | A1; how low the board may sit | at 60 V a tool with the weakest parts does not start |
| B4 | The control board laid out anew: two isolated outputs, for the hot tool's contact and the clamp's trial; a plug for them; test pads | `v2-electronics.md` | elec, soft | which processor holds them (touches ADR-003). Electronics recommends the watching one | the wall between control and power is simulated again |
| B5 | The pad board: four values, so that a forgotten bridge reads as "no power" | `v2-electronics.md` | elec | A1 | A1's fuse |
| B6 | The gripper gets its own converter (30 W, 17 g), a limiting diode and a printed hold. It keeps its 24 V motor | msg 120: "Do gripper need 24V?" ADR-011 part 3; `out/coordinator/v2/mechanical-on-tool-power.md`: it fits | elec, mech | A1 | the motor's own capacitors: the converter starts 375 µF at most |
| B7 | Wire list and cables: two cables go, six come, all laid and checked anew | `v2-electronics.md` | elec, making | B3 to B6 | 48 V on the tools' plugs: the gripper board's plug has the four pins of a joint's safety plug |
| B8 | Firmware and simulations that follow: the T board keeps its highest reading for the clamp's trial, the tool's settings, the stop with the hot tool's contact | `v2-electronics.md` | soft | B3's values | no program yet for the hotend's board or the gripper's motor. Only what the hardware needs |
| B9 | Pages, parts list, manual, making pages, drawings and the owner's Fusion model made again, once | `v2-electronics.md`; AGENTS.md, "Before a push" | all | all above | none |
| B10 | The printhead's open pieces: the print rehearsed with its tube, the slicer for the bent pipe, the Rapido's plate, the print's film | msg 41: "Please consider the PTFE tube in the simulation in the next rehearsal." msg 42, 70; to-do section 0; ADR-007 | mech, soft | A3: the tube carries two power wires | the slicer cannot lay such layers yet |
| B11 | Cameras final: one chosen, each with place, mount and cable | msg 3: "I want you to make them final". To-do, "Cameras final" | mech, elec, making | none | in the films the wrist hides the funnels from the shoulder cameras |
| B12 | The tools' leftovers: twelve tool cables without a drawn way, the probe's steps in the manual, flange and holder's foot through CAM again | to-do section 0 | mech, making, elec | B6, B7 | the last may be stale: `docs/making.md` has all sixteen milled parts through CAM |
| B13 | Small outlines: a hold for the lights' and fans' plugs, the mount's small parts, the tools' and cameras' screws, the slip ring's line in the parts list | to-do sections 0 to 2 | mech, elec | C4 for the last | none |

### C. Asked of the owner and not chosen

| # | The choice | Source | Rec | Areas | Depends on, unknown |
|---|---|---|---|---|---|
| C1 | The safety line out of the arm, with a second stop contactor in the power box | msg 63: "Remove the hard wired safety line and rely on software control and watchdog timers." ADR-011, "The owner's to choose", 1 | yes, once a joint on the bench bears it out; as drawn until then. Not by software | elec, soft, making; the power box | E1. The only way to fewer wires, 24 of them. After the bench it is a change of its own, after v2 |
| C2 | The lights: 16 small boards, 16 cables | ADR-011, "The owner's to choose", 2. msg 64: "More wire also means more chance of poor contact" | as drawn; one stiff board a side, 8 and 8, when the skin is next drawn | elec, mech | whether v2 draws the skin again: not said |
| C3 | How the arm checks its zeros before it fetches the probe | msg 107: "can we have a more automatic approach". msg 108: "I don't want a crash when picking up the probe". ADR-012 | scheme B: pins as the rare way; gravity against a remembered reading, a first fetch slow and weak, the wrist camera's picture of a mark. A fixed touch post (C) kept open | soft; a mark (mech) | it is software, though asked for. The camera's step needs B11 and E9 |
| C4 | No slip ring at any joint | msg 105: "today we haven't explored all use cases". ADR-004 section 9; to-do: "It waits for the owner's word" | no ring. At most a place on the bench for a turntable and a line from the control board | none, or elec | whether the new control board gets that line: not said |
| C5 | Decided for the owner in ADR-011, waiting for their look: the CAN lines and the base's T board stay, no camera hub, the base's air sensor goes with two wires | msg 63: "Replace/reduce the number of CANs with high speed CANBUS". ADR-011, "Decided for the owner" | as decided | elec | "nothing is changed before the owner has spoken" |
| C6 | Which touch probe | to-do, review line on the passive probe | none needed now: drawn to one maker's sizes, another is two numbers | mech, making | its foot is the tenth open drawing; the pick comes with ordering |
| C7 | The shell block, its funnel lid, the shorter powder cup | to-do section 4: "once you have agreed to them" | none on record | mech | prints for the bench, not parts of the arm |

### D. Wishes voiced earlier, not taken up or put off

| # | The wish | The owner's words | What the record did | Areas | Depends on, unknown |
|---|---|---|---|---|---|
| D1 | A stronger motor at the shoulder, the PHU25 | msg 29: "to be evaluated after the current work". msg 94: "We may going to switch to PHU-25 later but not in this run." | ADR-006: opens again only with a realistic date from a shop; none is on record. It draws shoulder bracket and upper arm again | mech, making, soft | a date from outside; no shop is asked now. Whether v2 is still "this run": not said. Both parts are in B1 |
| D2 | The owner's Fusion model grouped into components | msg 130: "can the mechanical agent group the parts in components at hierarchy?" msg 131: "v66 is not yet grouped." | nothing; not on the to-do list | mech | falls on the model's next rebuild (B9). How to group: only "hide all skins" is said |
| D3 | A better or a special tool | msg 105: "We can design the better, or specialized toolhead in the future" | nothing drawn. ADR-004 section 9: a first screw job wants a screwdriver with its own motor | mech, elec | which tool; A4's figure |
| D4 | The whole arm glows | to-do section 0, "The skin's engineering": "owner's idea, 2026-12-26" | decided as marks; `docs/skin.md`: "Still possible later, with a new print" | mech, elec | pulls against fewer wires and the 0.1 kg left on forearm and wrist |

**Voiced earlier and taken up in v1, so not candidates:** msg 3 (probe near the arm, smaller gripper), 5, 19, 39, 61, 71, 82 (cable length to spare), 77, 79 (repair), 94, 99, 106.

### E. Only a bench can answer

Not v2 work. The last column says what v2 must not close.

| # | The question | Source | What it decides | v2 keeps the door by |
|---|---|---|---|---|
| E1 | Does a joint's safe-stop input cut the torque at once, and does a joint run with empty safety sockets? | to-do section 3; ADR-011 | C1 | leaving the line as drawn |
| E2 | Is pin 3 of a joint's CAN socket only its shell? | ADR-011 part 4 | six thin wires go | – |
| E3 | Do the cameras lose pictures without the plug pairs behind the base? | to-do section 4 | three plug pairs | – |
| E4 | Do drops of glue hold the lights' plugs in a shaken shell? | ADR-011 | lights soldered in a chain | holes for wires on the light piece's next layout |
| E5 | Do the modules' sockets hold when shaken? | to-do section 4. msg 105: "consider building the RP2350 and auxiliary circuits on each board as the backup plan" | modules soldered in, or the processor built onto the board | room for that on the new layouts |
| E6 | How fast do the tool lock's pins and gold pads wear? | ADR-009 | small pins that plug; a contact block that plugs | the flange's floor, which can give 3 mm |
| E7 | Do the wrist's wires hold 5,000 full swings? | to-do section 4; ADR-004 | another line for the wrist camera; a ring at J4 again | – |
| E8 | Does a joint know its angle at once after a power cut? | ADR-012 | whether marks at all six joints come back | – |
| E9 | Is the wrist camera sharp at 100 to 200 mm? | ADR-012 | C3's camera step, or the touch post | the control board's free input; the base plate's spare threads |
| E10 | How far a tool's supply dips and rises: heater, the gripper's springs, a hard stop | ADR-011; `v2-electronics.md` | the forearm board's final limits | limits set by resistors |

### F. Not for v2

| # | What | Source | Why not |
|---|---|---|---|
| F1 | A new look for the arm; a finish on the metal | `docs/looks.md`: all four proposals rejected | not proposed unasked |
| F2 | Anything for training large models | msg 105: "I'd like to get the conventional control mechanism working first." | explicitly later |
| F3 | Who on the network may move the arm; software polish | msg 34: "The software security and polishing is not the right priority for this stage." | parked |
| F4 | A filament sensor | msg 100: "there is no need for the filament sensor or such" | parked; the input stays unused |
| F5 | A load cell in the gripper | msg 36: "this is not the priority though" | parked |
| F6 | Measuring the arm with a ball plate; the printed trial build | to-do, "Parked by the owner, 2026-12-23" | parked. Scheme C of the zeros hangs on the first |
| F7 | A slip ring, or room for one | ADR-004 | decided no; C4 |
| F8 | A spare small joint | msg 105: "I will not buy the spare PHU14 for now." | not now |
| F9 | Lifting what the owner accepted: 2 kg at most; four joints held back, the gripper's force, a 48 V loss in mid tool change | msg 37; msg 105: "Acceptable for now" | accepted |
| F10 | Studied and not taken: a faster CAN line, lights as a strip, the arm's boards on 24 V, a converter in the hot tool, a 48 V heater, Mean Well's NID65 (msg 125), switches or marks at the joints, a stop at J4 and J6, doors in the skin | ADR-011; ADR-012; ADR-009 | each has its reason there |
| F11 | Software ideas: the arm counts what wears, fewer steps to a zero pin, how long programs think | to-do section 5, "Parked until the owner takes it up" | parked |
| F12 | How the arm is taught, how long joints and wires live in printing, lifting and moving the arm | to-do: "Not looked at yet" | nobody asked |

## 3. Conflicts and order

**The order on record** (to-do, "Shop drawings"; `v2-electronics.md`, "The order it can go in"):

1. Mechanical's pass over the metal (B1); tool paths, making pages and drawings once; then the reader.
2. Mechanical gives electronics three sizes (under the forearm board, for the clamp, for the gripper's converter). The master coordinator says which processor holds the two outputs.
3. Values before copper: the simulations. Firmware may begin after this.
4. Layouts: clamp, forearm, control; the pad board's parts.
5. Wire list and cables, laid once.
6. Pages, parts list, manual, Fusion model.

**Changed by more than one item, so drawn together:**

- **Base plate:** its open value (B1) and two threads for the clamp's resistor (A2). The drafted patch does not change the base plate's STEP file.
- **Shoulder bracket and upper arm:** B1's holes; D1 would draw both again.
- **Forearm:** B1's hole; the converter leaves, its four threads stay as spares; how low the board sits (B3).
- **Forearm board:** A1's circuit, and the small-part swaps electronics kept for the day it is opened.
- **Control board:** the two outputs, test pads, the free input kept for a touch post (C3), a turntable's line if C4 asks for one.
- **The hot tool's tube:** one rehearsal, with the two power wires on it (B10, A3).
- **Cables, then manual, making pages and the Fusion model (grouped, D2):** once, after the boards' plugs are fixed. If the safety line goes later the cables are laid again; by the to-do that costs little.

**Items that pull against each other:**

- **Fewer wires against the chosen form:** v2 adds wires, 316 to 318, none in a joint.
- **Repair first against a hot tool tied to the bench:** it cannot work far from the mast.
- **"Size it properly" against the Rapido:** ADR-007 calls it the ceiling. At 120 W it does not go through the mount, so the bench supply's size decides whether it is still served.
- **Control and power kept apart (msg 9) against two more parts across that wall** on the control board.
- **The lights:** fewer wires would count most there, and the remedy needs a new skin, which nobody asked for.
- **C3's camera step against hardware before software polish.** Its first two steps are a few lines of firmware.
- **One revision at a time against the bench:** C1 and what E decides cannot land in v2.

**Where the record disagrees with itself:**

- **The tool's power.** ADR-011's short answer, its "owner's to choose" 3 and the to-do's first review line still call it open and recommend 24 V from the power box. ADR-011 part 3 says the owner confirmed 48 V at the mount.
- **A 48 V tool line.** In ADR-011 part 3 electronics shuts that door, and further up the same reason falls.
- **The tool plate.** The drawings' page names two ways out; the drafted patch takes a third, the pocket carried round the two threads.
- **The Rapido.** ADR-007: the ceiling, "no electrical work is expected". ADR-011: "a later round". The to-do: its plate "in the same round".
- **Slip rings.** ADR-004 is "Closed"; the to-do says it "waits for the owner's word".
- **Cameras.** The to-do closes them "when a camera is chosen"; ADR-001 has one camera for all six places.
- **The tools' CAM.** The to-do's section 0 still asks for the tool flange and the holder's foot; its review line and `docs/making.md` have all sixteen parts through.
- **The contact block** has "eleven wires" in ADR-009, nine by the cable list (a reader's find, `boards-as-a-set.md`); no answer found.

## 4. What the record does not settle

1. Is the Rapido still to be fed in v2, so that the bench supply is sized for its 143 W, or is v2 sized for the Orbiter's 90 W?
2. Does v2 include a skin drawn again? Only then do the lights become one board a side.
3. Is v2 still "this run" for the shoulder's motor, so that the PHU20 stays whatever date a PHU25 gets?
4. The Fusion model: grouped by link, or by kind (metal, skin, boards, cables, bought parts)?
5. Should the new control board get a line for a turntable on the bench?
6. v2 as directed adds six cables, none through a joint. Is that accepted, with fewer wires waiting for the safety line and a bench?

## 5. Not read, not checked

- **Read whole:** the owner's messages, the to-do, ADR-006, 008, 009, 011, 012, the two v2 notes, the drawings' page, the fourth reader's note, the release notes, `docs/looks.md`.
- **Read in part:** ADR-001, 002, 003, 005, 010 (status, headings); ADR-004 (status, options, section 9); ADR-007 (direction, choices); the research notes (recommendations and finds, not sums); the earlier readers' notes.
- **Not read:** `facts.md`, `lights.md`, the boards' pages, the lock's report. The other pages in `docs/` were only searched.
- **`out/yoke/metal-v2.patch`:** its file list and its changes outside the STEP files.
- **No figure was run again.**
- **Not in the message file, but quoted in the repo:** the owner's leaning on repair ("my biggest fear is the repairability", ADR-011); the glowing arm and "let's wait for the probes" (to-do); everything before 2026-12-24.
- **The notes on how the owner works:** the index and eleven notes.
