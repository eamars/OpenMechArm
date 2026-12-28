# The gripper

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model cf47b6a75a71e334079e8a742a83a680 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Gripper's body: carries both rails, the springs' far ends and the gripper's board | 1 | Printed with the rails' face on the bed, no support |
| Jaw of the gripper: finger, plate and rack in one piece | 2 | Printed lying on the rack's back, support from the bed under the finger. For an odd part, print another pair |
| Gripper's pinion, module 2, 18 teeth | 1 | Printed flat |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Tool plate: every tool's half of the quick tool mount, with ISO 9409-1-50-4-M6 in its front | 1 | CNC, 6061-T651, as machined |
| Shoulder screw: shoulder Ø5 x 10, thread M4 x 8, head Ø9 x 4 for a 2.5 mm key, class 12.9 | 3 | bought |
| Gripper motor, 24 V, CAN | 1 | bought |
| Pad board, round, Ø39.6, with gold pads and the resistor that names the tool | 1 | own board |
| Miniature rail MGN9, 90 mm long, with one long carriage MGN9H | 2 | bought |
| Extension spring, wire 1.0, outside 10, 50 long over its loops, stainless 304 | 2 | bought |
| Gripper's board: processor, motion sensor | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 4 |
| M3 x 10 socket head cap screw | 26 |
| M3 x 20 socket head cap screw | 4 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 2 |
| Bearing ball Ø8, bearing steel (GCr15), G20 or better | 3 |
| Threaded insert M3, for a soldering iron: outside Ø5, 4 long | 4 |
| Rubber sheet 1.5 mm, about 60 Shore A, with glue on its back, 100 x 100 mm or more | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Isopropanol, 250 ml or more, and lint-free cloth
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Thread glue, medium strength, 10 ml
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Elastic glue in one part, black: ThreeBond 1530B, small tube
- Utility knife, and a steel ruler to cut along
- Bench supply, 0 to 30 V, with a limit for the current that can be set down to 0.1 A
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [gripper motor's cable](cables.md#gripper-motors-cable) | 24 V | the gripper's pad board ("+", "-", "H", "L") | gripper's motor | bought as it is |
| [gripper board's cable](cables.md#gripper-boards-cable) | 24 V | the gripper's pad board ("+.2A", "-", "H", "L") | the gripper's board (its socket "+ - H L") | measured in place |
| [gripper's earth](cables.md#grippers-earth) | earth | the gripper's pad board (green on "E") | the gripper, earth lug | measured in place |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 117

A tool plate, made up once for each tool. The side on which its middle opening has a step faces the arm: balls, shoulder screws and pad board belong there, the motor and the earth lug on the other, the tool's side. Holes clean and free of oil. Three balls into the three wide holes, 8 mm, in epoxy, each pressed to the bottom. Three shoulder screws into the M4 threads in the lobes between them, thread glue on them, 1.5 N·m and no more: the shoulder stands on a narrow ring of aluminium, and its height counts. The pad board is made ready first: the drop of solder that names the tool, on the side with the printed names, for the gripper on the bridge 'A 4.7k', for other tools by the pad board's page; then its wires, put in from the tool's side, soldered on the side of the pads and cut to 0.8 mm there; a cable tie through its two holes round them, its head on the tool's side at the hole beside E. Now the meter, as later nobody gets there: what the table below says, in its last row 4.7 kΩ for the gripper, and from each pad to its pin in the plugs at the wires' other end. Then it is glued onto its ledge, the two printed lines at its edge over the edges of the slot, its wires out through the slot. No glue and no solder on the gold pads. For the gripper it is not glued in yet, as the motor's screws lie under it. On every tool but the gripper the earth lug now goes onto the thread in the lobe beside the slot, on the tool's side: M3 x 10 with two wide washers under its head. The gripper's has another place, in the next step.

Mind: [The pad board's glue](rules.md#the-pad-boards-glue).

#### Putting it together

- **Before it is glued in:** the bridge, then the wires, from the tool's side, soldered on the side of the pads and cut to 0.8 mm there. A cable tie through its two holes takes the pull, head on the tool's side, at the hole beside "E": on the gripper an earth lug lies under the other one. They leave through the slot.
- **Then its first try, with a meter alone:** it needs neither power nor firmware, and a bridge of solder at the small holes would not show in use:

| From | To | Has to read |
|---|---|---|
| "+" | "+.2A" | 0.3 to 3 Ω. Zero: the fuse is bypassed |
| "-" | "E" | no connection. Joined, the tool's current would find a way through the arm's metal |
| "+" | "-" and "E" | no short |
| the pad for "tool present", on the gold side: red in the picture | "-" | the resistor that names the tool: 10 kΩ with no bridge, 4.7 with bridge A, 2.2 with bridge B, 5 % more or less. The touch probe's board has its contact in place of bridge B: 2.2 at rest, 10 when it touches |

![The pad for "tool present", and one of the return](../../Hardware/boards/pad-board/first-try.png)

- **A tool uses the wires it needs:** 24 V and its return twice each with 18 AWG, earth with 20 AWG to the lug on the plate, CAN high and low twice each.
- **A tool's own board gets four thin wires,** from the block of small holes in the middle: "+.2A", the "-" beside it, H and L. A fuse of 0.2 A sits behind that plus, as a thin wire would not stand the 8 A the forearm board lets through. It resets itself once the 24 V has been off, because nobody can change it on a board that is in its plate. Warm, at 60 °C, it still carries 0.14 A; a board like the gripper's takes about 0.04 (reckoned).
- **Z is not a return.** It is for a tool that isolates its CAN line itself: then the 0 Ω part comes off.
- **Four dabs of elastic glue hold it, not epoxy,** so that a board with worn pads comes out again. The glue is ThreeBond 1530B, from -40 to 120 °C ([data sheet](https://conro.com/downloads/Manuals/ThreeBond-TB1530B-Black-Low-Odour-Adhesive-150ml-TDS.pdf)); the plate may come to 80, at worst 91.
  - **Where:** in the corner between the board's edge and the wall of the recess, evenly round it, each some 5 mm long. None under the board, none in the slot, none higher than the plate's face, none on the fuse beside "+.2A": liquids soak into such a fuse and change it ([Vishay](https://www.vishay.com/docs/29264/handlmount-smdpolypptc.pdf), for its own of this kind).
  - **How much it has to hold:** little. The spring pins press the board onto its ledge with some 12 N, and a pull at the wires does the same. Each dab holds about 20 N (reckoned).
  - **Then:** the board is pressed onto the ledge for five minutes and left for a day before the tool goes near the arm. The pads are wiped with isopropyl alcohol.
  - **Out again:** a thin blade through the four dabs. The board is lifted aside on its wires, and what sticks to the plate is scraped off.
- **Why this glue is safe beside the gold.** Silicone sheds light siloxanes, which settle on contacts nearby ([a silicone maker's patent against it](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4935165)) and can keep a line from closing that carries as little as "tool present", 0.2 mA. This glue is no silicone, and it has neither solvent nor plasticizer that could creep out. ThreeBond lists it as [low in those siloxanes](https://www.threebond.co.jp/product/threebond_1530b/), which is not the same as free of them, and promises nothing about contacts there. So it also cures away from the arm, stays 4 mm off the pads, and the pins wipe the pads at every taking.

*This section stands in [Hardware/boards/pad-board/README.md](../../Hardware/boards/pad-board/README.md#putting-it-together).*

![Step 117](117-a-tool-plate-made-up.png)

*Seen from the rear and the right.*

### Step 118

- **gripper motor's cable**, 24 V, not drawn: from the gripper's pad board ("+", "-", "H", "L") to gripper's motor.
- **gripper board's cable**, 24 V, not drawn: from the gripper's pad board ("+.2A", "-", "H", "L") to the gripper's board (its socket "+ - H L").
- **gripper's earth**, earth, not drawn: from the gripper's pad board (green on "E") to the gripper, earth lug.

First the motor alone, unplugged: the meter between CAN high and CAN low in its socket. If it shows 120 Ω, that resistor in the motor has to come off, as the line has its two already. The gripper's pad board, made ready like any other, gets two cables and an earth wire. The motor's own cable, which comes with it: its plug stays on, the other end is cut to about 100 mm, power into the big + and -, CAN high into H, low into L. The cable to the gripper's board: four thin wires of about 110 mm in the block of small holes in the middle, 24 V in '+.2A', zero in the small - beside it, CAN in the other H and the other L; at its end a 4-pin plug, from pin 1 on 24 V, zero, CAN high, CAN low. Z stays empty. One tie round both, its head beside E: under the other hole the lug will lie. The short earth wire ends in a ring lug. Then the motor onto a tool plate of its own, by its back, its socket beside the slot: four M3 x 6 through the plate, never longer, thread glue on them. The pad board still hangs loose meanwhile, as its earth lug goes under the head beside the slot, where the pocket is deeper; not onto the lobe, where the motor's plug is in the way. Only now the pad board is glued onto its ledge over the four heads, both cables laid into the slot from behind. The motor's plug goes in at once.

**Bag 118**

- 4x M3 x 6, the gripper's motor onto its tool plate: 0.45 N·m, thread glue on its end: its threads are only 4 mm deep, and one small drop goes on the screw, none into the hole.

Mind: [The pad board's glue](rules.md#the-pad-boards-glue).

![Step 118](118-first-the-motor-alone-unplugged.png)

*Seen from the front and the right.*

### Step 119

From here on no thread glue: it cracks printed parts. The pinion onto the motor's output, six M3 x 10: the body will hide them. Four threaded inserts with a soldering iron into the body's front, the flat face on which the rails will lie: into the wide holes near its two ends, two at each, where the rails' screws will hold. The thin hole between each two stays free, for a stop. The body over the pinion, its long tongue on the side where the two cables leave the plate, four M3 x 10 into the motor: the rails will hide them. The two rails, each with its carriage in the middle, two M3 x 10 at the ends of each. The carriages stay on their rails, as their balls may fall out. The two M3 x 20 that stop the carriages, up through the two thin holes from the motor's side, beside the motor: each then stands 7 mm out of the body's front, beside the end of a rail.

**Bag 119**

- 14x M3 x 10, the gripper's pinion, six, and its body, four, onto the motor, the gripper's rails into its body: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 20, the gripper's stops for its jaws: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 119](119-from-here-on-no-thread.png)

*Seen from the front and the right.*

### Step 120

The rubber onto the fingers: a piece of 21 x 43 mm on the flat side of each with which it grips, wiped clean first, 5 mm away from the jaw's plate and in the middle between the finger's edges. Now each carriage is pushed along its rail until it meets the M3 x 20 that stands up beside that rail, one to the one end, the other to the other. At a rail's other end nothing stops it: never push it there. The jaws go on along their rails, from the two outer ends: never from the front, as each rack lies partly under its own carriage. Both are slid in at once, each plate over its carriage, each rack between the body and the post outside it and beside the pinion, which turns by hand and takes the two racks with it, until their holes stand over the carriages' threads, both carriages still at their stops. If one jaw's holes are 6 mm off by then, it sits one tooth wrong: both back out, and in again. Only then four M3 x 10 each, which have 2.6 mm in the carriage. Pushed together, the two fingers meet; pulled open, both carriages reach their stops at the same moment.

**Bag 120**

- 8x M3 x 10, the gripper's jaws onto their carriages: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 120](120-the-rubber-onto-the-fingers.png)

*Seen from the front and the right.*

### Step 121

The springs, with the jaws closed, where they pull least: one along the outside of each jaw, from the jaw to the post at the far end of its rack, as in [this picture](../pictures/gripper.png), where they are red. At the jaw an M3 x 20 goes through the spring's loop into the hole in the jaw's outer side, and the loop hangs on what stands out of it. At the post the other loop goes into the slit, and an M3 x 10 across through both. Now by hand: pulled open, both jaws move alike, 43 mm each, and let go, the springs close them.

**Bag 121**

- 2x M3 x 10, the gripper's springs, in the body: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 20, the gripper's springs, in the jaw: by hand until 12 mm of its shank still stand out, no thread glue: the spring hangs on that, and further in the screw's end runs into the pinion.

![Step 121](121-the-springs-with-the-jaws.png)

*Seen from the front and the right.*

### Step 122


Plugged in now, laid before:

- **gripper board's cable** into the gripper's board (its socket "+ - H L"); its other end is at the gripper's pad board.

First the gripper's board by itself, on the bench, as the table below says: its module is soldered on only after the second row. One of the two [test plugs](cables.md#test-plug-for-a-joint) brings the bench supply to it, by its wires 1 and 2. Then the board onto the body's tongue beside the motor, two M3 x 10, and its one small plug, until it latches. A tie round both cables, 23 mm before the motor's plug. Pull the jaws open by hand and let go: the springs close them.

**Bag 122**

- 2x M3 x 10, the gripper's board onto its body: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Power plugs](rules.md#power-plugs).

#### First try, on the bench

**The module already has its [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes on the board's 4-pin plug: plus on pin 1, zero on pin 2; 3 and 4 stay free. The board lies on wood. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](../../Hardware/boards/gripper-board/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not on yet. The beeper from plus to zero, and at 1 | no beep that stays |
| 2 | 24 V, limit 0.1 A | 0.01 A at most. At 1: 4.7 to 5.2 V |
| 3 | Off. The module soldered on, its USB socket up. 24 V again, limit 0.1 A | 0.01 to 0.05 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. Its light flashes **three times**, pauses, and so on without end: the gripper's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**Not tried here,** as it takes the forearm board on the other end of the tool's line: that it says "gripper" there, and that it feels motion. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/gripper-board/README.md](../../Hardware/boards/gripper-board/README.md#first-try-on-the-bench).*

![Step 122](122-first-the-gripper-s-board.png)

*Seen from the left.*
