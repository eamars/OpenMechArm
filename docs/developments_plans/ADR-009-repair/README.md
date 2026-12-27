# ADR-009: taking a part out while the rest stays in place

**Status:** open. The study is done, nothing is redrawn. The proposals under "What would make it better" wait for a yes or no.
**Closed when** each proposal has its answer, those taken are drawn and in the parts list, and `python CAD/ways_out.py` shows the shorter way.

**What started it (owner, 2026-12-27):** "I want you to focus on parts where MTBF is less than others, for example, the pogo pin, the metal to metal contact joint. At the end of the day we may going to convert the design problem to serviceability problem, and make spare parts where necessary. Of course those parts needed to be designed serviceable and replaceable."

## The short answer

- **The tool lock's electrical contacts go first,** then the wires through the wrist. Everything else that wears lasts years.
- **Most of what may fail is easy to reach.** The cameras stand free. The fans, the lights above the base and the boards in shoulder, elbow and forearm need one shell off, three or four screws, in nearly any pose and without power.
- **Three things are not:**
  1. **the board in the base,** and all else under the base's skin: that skin only opens with the arm's base turned to -135°, which needs a live arm. This is the owner's own example;
  2. **the gold pads in each tool,** which are glued in with epoxy;
  3. **the wires at the wrist's front end,** eleven of them soldered to the contact block. They have to come off for the lock ring, its springs and the last three joints.
- **The large joints cannot be made easy.** Base, shoulder and elbow are what the arm hangs on: 45 to 84 screws. What helps there is that the arm parts into pieces a person can carry.
- **Proposed: the base's cover in two pieces, silicone in place of epoxy, a page in the manual, and four spares.** No metal is cut differently.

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
| **Wrist camera, shoulder and base cameras** | nothing | 4 | its plugs; its aim is measured again |
| **Contact block** | nothing | 2 | a cable tie cut; **eleven wires to solder** |
| **The lock's switch** | contact block, left on its wires | 5 | two wires to solder; set again with its 8 mm piece |
| **Latch screws of a tool** | the tool, in the hand | 3 | – |
| **Gold pads of a tool** | nothing. The board covers the screws of what the plate carries, the gripper's motor or the probe's foot | 0 | **glued with epoxy: the board is broken to get it out,** its wires are soldered to the new one |
| **Fan or lights: shoulder** | its shell | 3, then 2 for the fan or 1 for a light | two plugs. The upper arm level, or up to about 30° up |
| **Fan or lights: upper arm, forearm** | their shell | 4, then the same | two plugs. In any pose |
| **Lights: base** | cover and front piece | 8, then 1 | one plug. **Only at -135°** |
| **Board at the shoulder** | the shell | 11 | 8 cables; its glued sensor stays, a new one is glued |
| **Board at the elbow** | the shell | 12 | 6 cables; the same |
| **Forearm board** | the shell | 14 | 12 cables; the same |
| **Converter's board** | shell, forearm board, wire clamp | 16 | 10 cables |
| **Control board** | nothing | 4 | 10 cables |
| **Board in the base** | cover and front piece | 16 | 6 cables. **Only at -135°** |
| **Rubber stops:** base, shoulder, elbow | base's skin; two shells and the elbow's stop; one shell | 9, 10, 5 | glued with epoxy. Only a fault wears them. By the drawing the base's stop screw is reached from below with an L-key |
| **Lock ring, disc springs** | contact block, switch bridge, tool flange | 14 | **the eleven wires;** J6's zero again |
| **The wrist, whole** | nothing | 6 | 13 cables at the forearm. A driver needs J5 turned aside, by the drawing an L-key does not. About 4 kg |
| **J6** | contact block, tool flange, one shell, a wire strap | 23 | **the eleven wires;** the zero |
| **J5** | J6, wrist bracket 2, the skin round J5 | 46 | the same, and two zeros |
| **J4** | the wrist off, one shell, two straps, wrist bracket 1; on the bench | 28 | **the eleven wires,** or their plugs at the forearm's end, to draw them out of its bore; the zero |
| **J3** | forearm board, converter, half the forearm's skin, then the forearm with the wrist | 64 | 12 cables; the zero |
| **J2** | the arm from the shoulder on, 9 kg, by 16 screws behind a cap; then stops, shell and board | 45 | 12 cables; the zero |
| **J1** | as J2, then J2, the shoulder bracket, 12 kg in all, and the base's top | 84 | 15 cables; two zeros |

**Putting it back is the same in reverse, and:**

- **A joint that was off gets its zero again,** with its pin. One piece of the skin is in the way at most ([the arm's zero](../../zeroing.md)).
- **Screws that had thread glue get new glue.**
- **A plug counts.** The makers of the camera, fan and power plugs allow 30 matings, of the XT30 at the joints 100. So plugs are not pulled to have a look.
- **A tool's tip, a camera's aim** and the probe's place are measured again when their part was off.

## What would make it better

### 1. The base's skin: the cover in two pieces. Recommended

![The base from behind. Left: the cover, orange, meets the touch probe's holder, red. Right: the cover in two pieces](base-cover.png)

The cover has to come 60 mm backwards before it can go anywhere, and there the touch probe's holder stands. At most angles the cameras' bar or the upper arm is over it too.

| | The base opens with its arm at | What it costs |
|---|---|---|
| As drawn | -135° to -150°, and 150°. Else the holder has to go first: two screws, and one post with a spanner | nothing. An arm that does not turn stays shut, and that is when its board is wanted |
| **The cover cut 45 mm from the middle, on the probe's side** | **every angle that was tried, all the way round.** The small corner goes out sideways, then the large piece straight back | one more printed piece and one more seam, behind, under the holder. No screw more: the corner laps over the large piece and holds its edge |
| The holder 10 mm further back | 0° too, not 45 or 90 | two holes in the base plate, the cameras' plugs moved, the probe's place in all data |
| The holder 25 mm further out | every angle | the same, and the holder's posts stand 11 mm from the plate's edge |

The front piece then comes off forwards, but not between about 65 and 115° to either side, where the shoulder bracket is over it. That is so today and stays so.

### 2. The gold pads: held by silicone, not epoxy. Recommended

The spring pins press the board onto its ledge, so nothing pulls at it but its own wires. A bead of the neutral silicone that is on the list for the lights' plugs, round the edge and none under the board, keeps it in place, and a knife gets it out again. That also frees the four screws under it. Screws of its own do not fit: the smallest head would stand out of the tool's face.

Cost: a line in the board's page and in the order of assembly.

### 3. The eleven wires: as drawn, with a spare block. Decided for good by the lock's second test

| | What a change takes | What it costs |
|---|---|---|
| **As drawn, for now** | 2 screws, a tie, eleven wires moved one by one to the new block, from the front, with the arm standing | nothing. Good for once in some years |
| Small pins that last as long as the large ones | the same, but hardly ever for the springs' sake | the board drawn anew; "tool present" has 0.01 mm to spare at the bad end of all tolerances |
| A plug, or a block in two halves | 2 screws | room under the block, 5 mm today and full, for contacts that carry 4 A |

If the test shows that the pins have to go after some hundred changes, the third row is worth its trouble. It would also spare the wires at the lock ring and at the last three joints.

### 4. The wrist as the piece that is changed. Recommended, as a way of working

The wrist comes off whole by six screws, with nothing in front of them, and was built on the bench to begin with. So whatever is wrong at J4, J5, J6 or their wires is mended on the bench, not on the arm. It asks for nothing new in the drawing, only for its own page in the manual. Its wires end at the forearm board already, in plugs and lugs.

### What does not pay

- **Doors in the skin** for boards and fans: a shell is off by three or four screws, a door would have as many.
- **J3 without the forearm's board:** its 16 screws lie under that board. To free them the board would have to move, and there is no other place for it.
- **J1 without taking the arm apart:** the arm stands on it.
- **The disc springs without the flange:** the ring they push on is held from behind.

## Spares

What is worth having in the drawer: what wears first, what stops the arm for weeks, and little else.

| Spare | On the list today | Proposed |
|---|---|---|
| **Contact block,** its pins soldered in | none | **1** |
| **Gold pad board** | none: two are bought, both are used | **1 for each tool, 2** |
| **Wires for the wrist,** a set cut and crimped | none | **1,** made together with the first, while the lengths are at hand |
| **One joint PHU14** | none | **1, CNY 2,180.** It fits J4, J5 and J6, where a crash hits first, and saves two months |
| Lock switch, fan, lights, shoulder screws, disc springs, large pins, rubber stops, the 48 V relay | one or more of each | enough |
| Safety relay, CNY 1,100 | none | none: a stock part of a large maker, and it fails on the safe side |
| Joints PHU17, PHU20 | none | none, by the same reckoning as the small one: one place, or two, and they are hit less |
| Printed pieces | – | printed again when wanted |

## Seen while looking

- **Nothing counts what wears.** The arm knows its tool changes, its let-gos and how far each joint has turned. If it kept those counts, it could say "the contact block is due". The same goes for J6's torque at each change, which alone shows a tired spring or a worn latch. It is a few numbers in the arm's computer.
- **The lock's switch may get too warm:** its maker allows 65 °C, and over a hot plate the flange may pass 80 ([heat](../../accuracy.md)).
- **An arm that hangs on its brakes often uses them up.** At 100 closings a day they last three years.

## How it was reckoned

`python CAD/ways_out.py` takes the finished arm and the order of assembly. For each part it tries the way it came in and the straight ways out, sees what stands in between and before the keys, takes that off first, and so on. It prints the list with screws and cables. It knows no ties, no glue and no wires held aside, and it turns nothing on its way, so a clever hand may find a shorter one.

The lives are the makers' where they state one; gold, wires, springs and latch are the sums on [the tool lock](../../lock-contacts.md) and [the wires](../../electrics.md).
