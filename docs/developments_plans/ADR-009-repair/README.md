# ADR-009: taking a part out while the rest stays in place

- **Asked:** Which parts wear out first, and can they be changed without taking the arm apart?
- **Came out:** The tool lock's contacts go first, then the wires through the wrist. Most parts need one shell off, three or four screws; the joints J1 to J3 take 45 to 84. The wrist comes off whole. For v2's boards and wires: [its wiring](../ADR-013-v2/wiring.md).
- **When:** 2026-12-28
- **Subject:** The whole arm

**Status:** closed, 2026-12-28. The five questions are answered (master coordinator, 2026-12-28). The base's cover is redrawn, the pad boards have their glue, the manual has its page on the wrist, the spares are on the parts list. No spare joint for now, says the owner.

**What started it (owner, 2026-12-27):** "I want you to focus on parts where MTBF is less than others, for example, the pogo pin, the metal to metal contact joint. At the end of the day we may going to convert the design problem to serviceability problem, and make spare parts where necessary. Of course those parts needed to be designed serviceable and replaceable."

## The short answer

- **The tool lock's electrical contacts go first,** then the wires through the wrist. Everything else that wears lasts years.
- **Most of what may fail is easy to reach.** The cameras stand free. The fans, the lights above the base and the boards in shoulder, elbow and forearm need one shell off, three or four screws, in nearly any pose and without power.
- **Three things were not:**
  1. **the board in the base,** and all else under the base's skin: that skin only opened with the arm's base turned to -135°, which needs a live arm. This was the owner's own example. It opens at every angle now;
  2. **the gold pads in each tool,** which were to be glued in with epoxy. Now a blade gets them out;
  3. **the wires at the wrist's front end,** eleven of them soldered to the contact block. The lock ring, its springs and the last three joints only come free when these wires are off, there or at the forearm.
- **The large joints cannot be made easy.** Base, shoulder and elbow are what the arm hangs on: 45 to 84 screws. What helps there is that the arm parts into pieces a person can carry.
- **Taken: the base's cover in two pieces, pads held by something a knife opens, the wrist mended on the bench, and spares.** No metal is cut differently.

## What fails soonest

Reckoned with ten tool changes and eight hours a day. Nothing is measured; the sums for gold and wires are good to a factor of ten either way.

| Part | Why it goes | How long | Who notices |
|---|---|---|---|
| **Spring pins in the tool flange** | the gold on their tips is rubbed off; the small ones' springs are made for 10,000 strokes | gold: 5 to 226 changes. Springs: 2.7 years | the arm reads the tool's resistor at every change, and the reading wanders |
| **Gold pads in each tool** | the same | 540 to 740 takings, some 4 months | the same |
| **Wires through J4, J5, J6** | twist, and the bends beside the bores | 6,000 to 12,000 full swings. Everyday work: 10 years and more. Prints with something in the way and nothing else: 200 hours at J4 | nobody, before one breaks |
| Battery of the UPS | age | 3 to 5 years | it says so |
| Safety relay of the emergency stop | its contacts, at each let-go of the grip | 50,000 at full load, 7 years at 20 a day | it does not let the arm start |
| Capacitors on the converter's board | warmth | 5 to 16 years | nobody |
| Fans in the skin | bearings | 30,000 to 60,000 hours with ball bearings, 10 years and more | the board beside it gets warmer |
| The lock's disc springs | fatigue | 94,000 changes as drawn, 16,000 (4 years) if the heights come out badly | nobody. J6's torque would show it |
| Brakes in the joints | closings | 100,000: 14 years at 20 a day, 3 at 100 a day | with the power off a joint sinks |
| Gears in the joints | teeth, grease | decades, by their turns | noise, play |

- **Gold rubbed off is not yet a bad contact.** What it means shows in the lock's second test ([the tool lock](../../lock-contacts.md)). That test decides how often the pins and pads are changed, so both have to be easy to change.
- **A joint is lost to a crash sooner than to wear.** A new one takes two months to come.
- **Without a stated life:** lights, cameras, the dry film on the holders, rubber on the fingers, the ties at J4, the touch probe's contact.

## What comes off for each

Read out of the order of assembly backwards, with a straight key for every screw. Screws are counted with those of the part itself.

| Part | What is off first | Screws | Also |
|---|---|---|---|
| **Wrist camera, the two on the bench** | nothing | 4 | its plugs; its aim is measured again |
| **Contact block** | the shell of the wrist's second half | 4 | the two ties behind J6 cut; **eleven wires to solder;** new ties, with the zero pins of J5 and J6 in |
| **The lock's switch** | that shell; contact block, left on its wires | 7 | the same ties; two wires to solder; set again with an 8 mm key |
| **Latch screws of a tool** | the tool, in the hand | 3 | – |
| **Gold pads of a tool** | nothing. The board covers the screws of what the plate carries, the gripper's motor or the probe's foot | 0 | four dabs of elastic glue, cut with a thin blade; **its wires are soldered** to the new one |
| **Fan or lights: shoulder** | its shell | 3, then 2 for the fan or 1 for a light | two plugs. The upper arm level, or up to about 30° up |
| **Fan or lights: upper arm, forearm** | their shell | 4, then the same | two plugs. In any pose |
| **Lights: base** | the cover's two pieces and the front piece | 8, then 1 | one plug. In any pose |
| **Board at the shoulder** | the shell | 11 | 10 cables, a screwdriver is enough. Its temperature sensors are glued to the metal and stay: they unplug |
| **Board at the elbow** | the shell | 12 | 8 cables; the same |
| **Forearm board** | the shell | 14 | 14 cables; the same |
| **Converter's board** | shell, forearm board, wire clamp | 16 | 10 cables, two of them soldered; a new heat pad if the converter itself comes off |
| **Control board** | nothing | 4 | 10 cables |
| **Board in the base** | the same | 16 | 6 cables and the lights' plug. In any pose |
| **Rubber stops:** base, shoulder, elbow | base's skin; two shells and the elbow's stop; one shell | 9, 10, 5 | glued with epoxy. Only a fault wears them. By the drawing the base's stop screw is reached from below with an L-key |
| **Lock ring, disc springs** | that shell, contact block, switch bridge, tool flange | 16 | **the eleven wires;** J6's zero again |
| **The wrist, whole** | the forearm's shell and board | 20 | its wires at the forearm; see point 4 below. About 4 kg |
| **J6** | contact block, tool flange, one shell, a wire strap | 23 | **8 cables through its bore;** the zero |
| **J5** | J6, wrist bracket 2, the skin round J5 | 46 | **11 cables;** two zeros |
| **J4** | the wrist off, one shell, two straps, wrist bracket 1; on the bench | 28 | **11 cables;** the zero |
| **J3** | forearm board, converter, half the forearm's skin, then the forearm with the wrist | 64 | 7 cables; the zero |
| **J2** | the arm from the shoulder on, 9 kg, by 16 screws behind a cap; then stops, shell and board | 45 | 8 cables; the zero |
| **J1** | as J2, then J2, the shoulder bracket, 12 kg in all, and the base's top | 84 | 12 cables; two zeros |

**The wires through a joint's bore come out towards the tool.** At J1, J2 and J3 the small contacts are pushed out of their housings at one end, and one earth lug is cut off and crimped new. No soldering iron is needed. At J4, J5 and J6 it is the same work at the forearm's end, and the contact block can then stay on its wires. Only two joints in the 24 V wires, and at J5 one power plug, are soldered. Making keeps the list, cable by cable.

**What a repair uses up:** cable ties, thread glue, earth lugs, a heat pad when the converter was off. Elastic glue holds the pad boards. Epoxy holds the rollers in the flange, the balls of a tool, two of the rubber stops and the temperature sensors; what it holds is broken out.

**Putting it back is the same in reverse, and:**

- **A joint that was off gets its zero again,** with its pin. At most two pieces of the skin are in the way ([the arm's zero](../../zeroing.md)). A new joint is first turned alone, on the bench.
- **Wires that go through J4 or J6** go in with the joint's pin in its hole, and the white mark is set again on the earth wire.
- **Holds for wires get new ties,** with the joint at zero, and a pull by hand.
- **An earth lug or a joint that was off** is measured to the bare metal with a meter; a CAN line that was open, its ohms.
- **The converter's screws** are tightened again after an hour, as its pad gives.
- **The lock's switch** is set again after the lock ring, the switch or the flange was off, not after the contact block alone.
- **Screws that had thread glue get new glue.**
- **A plug counts.** The makers of the camera, fan and power plugs allow 30 matings, of the XT30 at the joints 100. So plugs are not pulled to have a look.
- **A tool's tip, a camera's aim** and the probe's place are measured again when their part was off.

## What would make it better

### 1. The base's skin: the cover in two pieces. Taken, and drawn

![The base from behind. Left: the cover, orange, meets the touch probe's holder, red. Right: the cover in two pieces](base-cover.png)

In one piece the cover had to come 60 mm backwards before it could go anywhere, and there the touch probe's holder stands. At most angles the cameras' bar or the upper arm was over it too.

| | The base opens with its arm at | What it costs |
|---|---|---|
| As it was | -135° to -150°, and 150°. Else the holder has to go first: two screws, and one post with a spanner | nothing. An arm that does not turn stays shut, and that is when its board is wanted |
| **The cover cut 45 mm from the middle, on the probe's side** | **every angle that was tried, all the way round.** The small corner goes out between the holder's post and the control board, then the large piece straight back | one more printed piece and one more seam, behind, under the holder. No screw more: the corner laps over the large piece and holds its edge |
| The holder 10 mm further back | 0° too, not 45 or 90 | two holes in the base plate, the cameras' plugs moved, the probe's place in all data |
| The holder 25 mm further out | every angle | the same, and the holder's posts stand 11 mm from the plate's edge |

**The front piece has to come off too for the base's board,** and between about 65 and 115° to either side it did not: the foot of the shoulder bracket reaches down behind its top there. Two answers:

| | What it takes |
|---|---|
| The board out through the back alone | not looked for further, as the second is so cheap. The control board and its wires lie there |
| **The front's top open further forwards at its two rear corners,** 32 x 17 mm each | nothing else. The holes are over the base's top plate, under the shoulder, and no board lies below them. **Drawn** |

Tried in steps of 4 mm: the front piece at 16 angles, the corner at 12, free at each. `python CAD/ways_out.py` counts 4 screws until the base is open from behind and 16 for the board, all of them with a straight key.

### 2. The gold pads: held by something a knife opens, not epoxy. Taken

The spring pins press the board onto its ledge, so nothing pulls at it but its own wires. Four dabs at its edge, none under it, keep it in place, and a thin blade gets it out again. That also frees the four screws under it: the board is lifted aside on its wires, which get 30 mm more for it. Screws of its own do not fit: the smallest head would stand out of the tool's face.

**It is an elastic glue, ThreeBond 1530B** (electronics; why, and how it is put on: [the board's page](../../../Hardware/boards/pad-board/README.md)). Not silicone: it creeps over surfaces and spoils contacts that carry next to nothing, here 0.2 mA.

### 3. The eleven wires: soldered, as drawn, with a spare block. Taken, until the lock's second test

| | What a change takes | What it costs |
|---|---|---|
| **As drawn** | the shell over J6, 2 screws; the two ties behind J6; 2 screws. The wires then come 25 mm forward, the block stands up like a lid, and they are moved one by one to the new one, from the front, with the arm standing | nothing. Good for once in some years |
| Small pins that last as long as the large ones | the same, but hardly ever for the springs' sake | the board drawn anew; "tool present" has 0.06 mm to spare at the bad end of all tolerances, 0.08 as drawn |
| A plug, or a block in two halves | 2 screws | 3 to 4 mm more under the block, or a plug of 40 x 17 x 11 mm behind J6, where wrist bracket 2 is |

**No room is kept for a plug, but 3 mm can be had later from the same flange.** The wires take 4.4 of the 5 mm under the block. Below lies only the bay's floor, a disc of Ø33 and 3 mm, well inside J6's screws. Bored out, one clamping on any mill, it makes 8 mm of the 5, without a ring behind the flange or a thicker one. For strength it is not needed: x10.0 without it, x10.2 with it, at the most J6's bearing takes. What it does is centre the flange on J6; without it that takes a turned disc of Ø33 round the centring plug. Whether 3 mm do for a block in two halves is electronics' to say when it is wanted.

**If the test shows that the pins have to go after some hundred changes,** a quick swap is no help either: then the block gets other pins.

**An idea for that day, not worked out:** small pins that are plugged, not soldered. The board carries a small socket for each; a worn pin is pulled out from the front and a new one pushed in, and no wire is touched. It works only if pin and socket together stand no higher than today's pin, as the flange is not to grow, and if the socket holds the pin and its contact while the wrist shakes. Both are to be looked for then.

### 4. The wrist as the piece that is mended on the bench. Taken

The wrist comes off whole by six screws, and was built on the bench to begin with. So whatever is wrong at J4, J5, J6 or their wires is mended there, not on the arm. It asks for nothing new in the drawing, only for its own page in the manual.

**Before the six screws:** the forearm is propped from below. Its shell and the forearm board come off, the shell over J6 too. Undone at the forearm: the lugs of J4's and J5's 48 V, the 24 V plug, the tool's line, the camera's plug and trigger, J4's first plugs, the ties at the hold behind J4, and the wrist's own earth lug.

**It has to come off when a joint is dead** and cannot be turned out of the way:

| Dead | Screws that a key reaches |
|---|---|
| J5, at any angle, J4 near its zero | **all six.** With J5 near zero by a straight 100 mm bit, else three of them by a common L-key |
| J4 within about 45° of its zero | all six, but for J5 at its very end |
| J4 further round | one to four: wrist bracket 1 stands in front of the rest |

In the last case wrist bracket 1 comes off first, on the arm, with all that is beyond it: ten screws, reached at every angle of J4 as long as J5 is within 60° of its zero (making). So no metal is changed for it. Reckoned at 72 poses with bare keys, without the hand that holds them; making found the same for J5. Putting the wrist back asks for its torque, and a torque driver wants J5 turned aside. So J5 is mended first.

### What does not pay

- **Doors in the skin** for boards and fans: a shell is off by three or four screws, a door would have as many.
- **J3 without the forearm's board:** its 16 screws lie under that board. To free them the board would have to move, and there is no other place for it.
- **J1 without taking the arm apart:** the arm stands on it.
- **The disc springs without the flange:** the ring they push on is held from behind.

## Spares

What is worth having in the drawer: what wears first, what stops the arm for weeks, and little else.

| Spare | On the list before | Taken |
|---|---|---|
| **Contact block,** its pins soldered in | none | **1** |
| **Gold pad board** | none: two are bought, both are used | **1 for each tool, 2** |
| **Wires for the wrist,** a set cut and crimped | none | **1,** made together with the first, while the lengths are at hand. Some housings go on only after the bore |
| **Heat pad under the converter** | none: one is bought and used | **1** |
| **One joint PHU14** | none | none for now (owner, 2026-12-28). It would cost CNY 2,180, fit J4, J5 and J6, where a crash hits first, and save two months |
| Lock switch, fan, lights, shoulder screws, disc springs, large pins, rubber stops, the 48 V relay | one or more of each | enough |
| Safety relay, CNY 1,100 | none | none: a stock part of a large maker, and it fails on the safe side |
| Joints PHU17, PHU20 | none | none, by the same reckoning as the small one: one place, or two, and they are hit less |
| Printed pieces | – | printed again when wanted |

## Seen while looking

- **Nothing counts what wears.** The arm knows its tool changes, its let-gos and how far each joint has turned. If it kept those counts, it could say "the contact block is due". The same goes for J6's torque at each change, which alone shows a tired spring or a worn latch. It is a few numbers in the arm's computer.
- **The lock's switch has little to spare in the warmth:** its maker's current sheet allows 85 °C, an older copy said 65. Over a hot plate the flange comes to about 71, at worst 83, because the hotend tool is drawn to send no more than 1 W up its mount ([heat](../../accuracy.md)).
- **An arm that hangs on its brakes often uses them up.** At 100 closings a day they last three years.

## How it was reckoned

`python CAD/ways_out.py` takes the finished arm and the order of assembly. For each part it tries the way it came in and the straight ways out, sees what stands in between and before the keys, takes that off first, and so on. It prints the list with screws and cables. It knows no ties, no glue and no wires held aside, and it turns nothing on its way, so a clever hand may find a shorter one. What wires, glue and solder ask is making's and electronics' part, read from the list of cables and the order of assembly. The study had no other second reader.

The lives are the makers' where they state one; gold, wires, springs and latch are the sums on [the tool lock](../../lock-contacts.md) and [the wires](../../electrics.md).
