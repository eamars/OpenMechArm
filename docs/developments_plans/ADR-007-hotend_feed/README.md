# ADR-007: how the hotend tool is fed

- **Asked:** How is the hotend tool built and fed: with the extruder on the tool, or away from it?
- **Came out:** One tool takes both: an Orbiter v3.5 with its extruder on the tool, or a Rapido with its extruder on the camera's mast. Both hang on one printed wedge and plate. The filament comes from the mast through some 1.2 m of tube.
- **When:** 2026-12-28
- **Subject:** Tools and their lock

**Status:** the direction is the owner's, of 2026-12-26. The tool is drawn with v2, 2026-12-29, for both printheads, and the arm takes it, prints with it and puts it back in the simulator. The whole print was rehearsed with the filament's tube in it on 2027-01-01 ("The tube and the tool's wires", below), with the Orbiter. **Closed** when the hotend tool is drawn as below, every bought unit held by all the fixing points it has, and a print has been rehearsed in the simulator with the filament's tube in it.

**What started it (owner, 2026-12-26):** in the mock-up of 2026-12-25 the extruder, a Bondtech LGX Lite, is held by two screws. It offers four on that face. No reason is on record, so it was not considered. The owner is open to a one-piece unit of extruder and hotend, the Orbiter v3.5 by name, to another extruder, or to an extruder away from the tool, which then carries only hotend and fans.

## The owner's direction (2026-12-26)

- **Two printheads, and the tool is designed for both:** an Orbiter v3.5 as it comes, extruder and hotend in one piece on the tool; and a Rapido alone, its extruder away from the tool.
- **Why the Rapido:** its nozzle is held by pins from the heatsink, so a push on the nozzle goes into the heatsink and not into the thin tube above the heater. None of the one-piece units below has that; the owner puts it down to a patent.
- **Today's design in two pieces is discarded:** the LGX Lite on top of the Rapido, with its plate, its duct and the holder of its board. It stands in the simulator only until the new tool takes its place.
- **Both hang on the same milled part.** Its metal carries a pattern, and a printed adapter joins that pattern to the printhead. Nearly every printhead is made to hang on a printer's carriage, so there are patterns to reuse, and other printheads can follow with another adapter.
- **The filament's tube is in the simulation** when the next print is rehearsed.
- **Electrically the Rapido is the ceiling,** 115 W, and the tool's supply and board were sized for it. So no electrical work is expected for either printhead.
- **The printhead on the tool needs its motor's driver there.** The [hotend's board](../../../Hardware/boards/hotend-board/README.md) has one, for up to 0.69 A, and the Orbiter asks 0.55. The owner names the other way as well: a CAN board for printer toolheads as the shops for Voron parts sell them, from Fly or BIQU. Such a board is on the shelf, cheap, and made to sit on the back of a small motor. Most of them are made to run Klipper, so their firmware is open and can be adapted to our programs: a low risk, and nothing to study beforehand (owner, 2026-12-26). What our board has that such a board has not: the second switch in the heater's wire that opens by itself, and the plug and contacts of our tools.
- **No filament sensor for now** (2026-12-28): "For the printhead let's keep it simple for now, just like the early 3d printers there is no need for the filament sensor or such. the operator need to ensure the filament is loaded." So no sensor's cable goes to the tool.

What was collected on 2026-12-26 from the makers' pages follows, with the figures of both. Nothing of the hotend tool is bought.

## What the arm asks

- **Weight:** forearm and wrist together may gain about 0.1 kg ([`mechanics.md`](../../mechanics.md)). The mock-up before it weighed 0.45 kg.
- **Slender at the nozzle:** the arm leans the nozzle by up to 30 degrees over the print.
- **What the tool's board gives** ([`hotend-board`](../../../Hardware/boards/hotend-board/README.md)): 24 V, a heater up to 115 W, one motor up to 0.69 A, two fans, a Semitec 104NT sensor.
- **What is printed:** 1.75 mm, the ABS family. No soft filament.
- **Heat: at most 1 W up into the tool plate** over a 100 °C plate. A small switch in the tool flange, which every tool's 24 V hangs on, is allowed 85 °C. With 3 W the flange may reach 92, with 1 W, or 2 at the unkind end, it stays under 84 ([heat](../../accuracy.md)). So the heatsink's fan and the way it is mounted keep the heat off the plate.

## Before it is drawn: what the pipe asks, and the choices

The demo print is a pipe that bends from upright to level (owner, 2026-12-27). Tried on the arm as it is drawn, with its skin, the hot plate and the two printheads as outlines (mechanical, 2026-12-28). It is a coarse search, a ring of the pipe every 15 degrees. Not in it: the cooling duct, the wires, the filament's tube. The drawn tool gets a check of its own.

![The arm printing a pipe with a 90 degree bend, the nozzle at 15, 60 and 90 degrees off upright](pipe.png)

**It can be printed, with either printhead,** Ø40 with a bend of 30 to 90 mm radius, at about two thirds of the places and directions tried on the plate. The nozzle goes round each ring without the wrist turning over.

- **The nozzle stays at 65° to the flange's axis, as today.** From 55 to 70° everything works: the whole plate upright, leaning 30 and 60° to all sides, and the pipe. At 45° and less some steep leans are out of reach; from 75° on the wrist meets the plate's edge; at 90° no pipe can be begun.
- **The Orbiter's four threads look at the wrist.** Its maker's 3D model (of the v3.0; the v3.5 is 0.5 mm wider) shows why: they are 16.5 x 23 mm apart, M3, 4.6 deep, on the side opposite the slim one. On the slim side the head stands out only 13 mm from the nozzle, against 28 at the fan and 42 at the motor. Mounted so, the slim side looks at the plate when the nozzle lies level.
- **The pipe's level end may come down to 20 mm over the plate,** its lower edge; lower was not tried.
- **The bend's radius is at least twice the pipe's own radius,** for the slicer: its layers may be 0.1 to 0.3 mm thick, and in a bend they are thicker outside than inside.
- **The wrist camera may stay on** for the pipe. For flat prints that lean it still comes off.
- **There is room for the hotend's board behind the motor's end,** as today, and for a blower beside it or beside the wedge. Behind the filament's inlet, at the fan or on the slim side the board costs most of the places for a tight bend.
- **The filament's tube comes from the camera's mast** beside the plate. Hung there 0.7 m over the bench, it is about 1 m long, changes by 54 mm over the whole pipe, turns by 78° at most at the inlet and passes the arm by 26 mm or more. From above the shoulder it would lie on the forearm.
- **Weight,** without the tool plate: 0.34 kg with the Orbiter as drawn, some 0.15 with the Rapido, by estimate; the mock-up before it had 0.4.

### The choices

Taken as recommended (master coordinator, 2026-12-28); the first was then held against a third way and changed.

| | Ways | Recommended |
|---|---|---|
| **The 25° between tool plate and head** | 1. In the metal: a milled wedge, and on it a printed plate for each head. 2. In the print, on the tool plate itself: 2a one print for each head, 2b a printed wedge that stays on the tool plate, and on it a printed plate for each head. 3. A flat milled block with the patterns, and the angle in the print on it | **2b.** The metal wedge was taken first and drawn; then it turned out to need three clampings, one of them tilted, and to buy nothing for them ([below](#the-angle-in-the-metal-or-in-the-print)). The milled part that all heads share is the tool plate, the same as every other tool's |
| **The threads in the wedge** | 1. M3 at 20 x 20 mm, as on the carriage of an MGN12H rail, which most printers' toolheads are made for. 2. Our own pair 38 mm apart ([ADR-008](../ADR-008-spare_mounting_points/README.md)). 3. Both | **3.** They do not get in each other's way |
| **The board** | 1. Ours, 46 x 44 mm. It gives 0.69 A, the Orbiter needs 0.55, and it reads the Orbiter's sensor type. The filament switch of the Orbiter comes in by three pins of its plug. 2. A bought toolhead board: BIGTREETECH's EBB36 or EBB42, with CAN, v2.1, with a small board of ours between it and the tool plate's contacts | **1,** for its second switch in the heater's wire. The owner is happy for us to try ours (2026-12-28) and names 2 as the other way |
| **The Rapido's extruder** | 1. On the camera's mast beside the spool, a tube of about 1 m to the tool. 2. On the forearm, a short tube | **1.** With 2 the tool could not stay in its holder with its line on, and the forearm would carry some 0.15 kg more. What 1 costs is written above: more pull-back, and up to 0.8 mm of filament moving in the tube as it bends |
| **The pipe** | 1. Ø40 with a bend of 45 mm. 2. Smaller, down to Ø30 with 30 mm: it goes as well, but shows less | **1.** Its end's lower edge then hangs 35 mm over the plate, and it is 75 mm high in all |
| **Which head first** | the Orbiter or the Rapido | **The Orbiter** is rehearsed and filmed: its maker gives a 3D model, and there is no second machine for the filament. The Rapido's printed plate is drawn in the same round, to show that the one wedge takes both |

### The angle: in the metal or in the print

(Mechanical, 2026-12-28, asked by the master coordinator.)

| | 1. Milled wedge, printed plate | 2a. One print for each head | 2b. Printed wedge, printed plate |
|---|---|---|---|
| **Clampings** | three, the second tilted by 25° | none | none |
| **Metal and print** | 110 g and 18 g | 41 g | 48 g |
| **The nozzle gives under a push of 10 N,** cold, and warm after weeks | 0.02 and 0.08 mm | 0.02 and 0.07 | 0.04 and 0.16 |
| **It sags under the tool's own weight,** warm after weeks | 0.007 mm | 0.004 | 0.013 |
| **It moves while the tool warms up** | 0.06 mm | 0.09 | 0.09 |
| **Heat up the mount,** the head 30° warmer | 0.9 W | 0.35 | 0.35 |
| **Another head** | four screws, all in reach | the glued pad board has to come off first | four screws, all in reach |
| **Another angle** | another milled part | another print | another print |

- **The metal's angle buys no stiffness that counts.** The arm itself gives 0.17 mm under the same 10 N, and a nozzle that lays plastic pushes with a tenth or two of that. What a print gives comes mostly from the spots round its screws, and those the plate on the metal has as well.
- **Plastic is clamped in every one of them,** at the same warmth: over a 100 °C bed the tool plate itself comes to about 80°, and a metal wedge on it no less. So "a printed wedge's screws clamp warm plastic" was no reason against it. What each screw has to hold is small, 22 N for a push of 10 N and the tool's weight together; under a nut that is 2 MPa.
- **How the joints keep their hold in 2b.** The plate: four M3 into threaded inserts in the wedge, in sight and in reach with the head on, so they are tightened again after the first warm hours. The wedge: four M3 through the tool plate's back, in the holes that gripper and touch probe use, into lock nuts. The glued pad board covers their heads, so nobody tightens them again, and it holds without that:
  - **a lock nut does not turn,** also when the plastic under it has settled. It is a new kind of part, for the one place where a screw in plastic is out of reach;
  - **there is little that can settle:** 2 mm of plastic under each nut, ten layers, solid;
  - **it is tightest while it prints:** warm, the plastic grows several times as much as the steel. Cold, after weeks, 0.01 mm of air may be left, which is 0.02 at the nozzle;
  - **it needs little:** 7 N a screw while it prints, 22 for a push of 10 N. What is left after weeks at 80° is estimated at 35 to 50 N, from the 2 to 3 MPa that such plastic may stand for good at that warmth.
  - **No liquid thread glue** on either joint: it cracks the plastic.
- **The nozzle's place is measured after every mounting, with the tool warm,** never taken from the print. That takes up the settling and the 0.09 mm as well.
- **No screw joins metal to metal across the print.** Four steel M3 through 10 mm would carry 1 W by themselves. The head's screws end in the printed plate, the plate's in the wedge.
- **Why not 2a,** which gives least: the way in to two of the head's screws and to all of the wedge's is from behind, under the pad board, and that is glued in. Each time a head comes off, the glue would be cut.
- **Why not a flat block (3):** its screws from the front would lie under the head, where no key reaches, and the tool plate has the four holes already. The 20 x 20 mm pattern has no room in the tool plate, whose middle is open.

**How sure:** the gives are a coarse finite-element sum of the two prints alone, held only round their screws, with assumed plastic: 1000 MPa cold with 40 % filling, 250 warm after weeks. Weights are for 4 walls and 40 % filling. The heat is counted through solid plastic, on the head's own back.

#### The wedge as it is drawn

[`hotend-wedge.step`](../../../CAD/carriers/hotend-wedge.step), by [`carriers_fusion.py`](../../../CAD/carriers/carriers_fusion.py): a foot of 52 x 50 mm, 7 mm high at one end and 39 at the other, where it grows out by 19 mm at 45 degrees; at most 45 g. Printed standing on its foot, without support.

- **The nuts drop into their pockets from the slope,** and the head's plate then covers them. The wedge is screwed on before the pad board is glued in.
- **Both patterns for the plates are in its slope,** so a later head needs only a plate: our own four at 59 x 38 mm, and four at 20 x 20, for a printhead that comes with a mount of its own.
- **They sit 18 mm further out along the slope than the wedge's middle.** That holds the flange off the hot plate. With the head straight over the middle, as first drawn, the wrist's camera stood 2.8 mm too low for a first layer. A nozzle that leans by 30 degrees on 10 mm of flat layers would have put the lock ring 11 mm into the plate. Now both go (`python sim/apps/printer.py`), and the pipe loses nothing: 29 of the 36 places tried with 15 mm, 28 with 20.
- **All four of our own can be reached with the head on.** Held against the maker's model of the Orbiter, one of the upper two lies behind the heater's soft wires. They are held aside by 3 mm while the screw goes in.
- **Round each hole at least 1.9 mm of plastic is left,** four full walls.
- **The nozzle's tip then stands** 83 mm in front of the tool face and 40 beside the flange's axis. The first 11 mm fit through a holder's mouth.

#### The Orbiter's plate as it is drawn

[`Orbiter-plate.step`](../../../CAD/carriers/Orbiter-plate.step), by the same script: 67.5 x 46.5 mm, 9.4 mm thick under the head and 6 at the edges, with two posts beside the filament's inlet and one behind it; at most 42 g. Printed lying on the face that goes on the wedge, without support.

![The printhead on its plate, the plate on the wedge](printhead.png)

- **First the head on the plate, then the plate on the wedge.** The head's four M3 x 10 come from behind and are 4.0 mm in its threads, which are 4.6 deep. The plate's four M3 x 10 go in from the front, with the head on. With the wedge's four that makes twelve screws of one size.
- **What keeps them tight:** the head's four lie 0.4 mm under the plate's back, and the wedge then stands behind them. That is less than one turn of the thread, so none can work itself out. The plate's four are in sight and are tightened again after the first warm hours.
- **The head's screws end in the plate.** Between their heads and the wedge is air, and no screw passes from the head to the wedge or on to the metal.
- **Heat up into the tool plate,** with the head's back 30° warmer than the tool plate. Reckoned twice, by two methods and two readers, with every screw, nut and insert in it:

  | | First sum, W | Second, W |
  |---|---|---|
  | through the plastic alone (0.2 W/mK) | 0.41, now 0.32 | 0.42 |
  | with the twelve steel screws, the four nuts and the four brass inserts | 0.47, now 0.35 | 0.48 |
  | with the air right beside them as well, still or moving and radiating | 0.56 to 0.73, now 0.43 to 0.61 | 0.53 to 0.75 |

  Both were made for the first shape. "Now" is the first sum for the plate and wedge as they are, with the head further out. The limit is 1 W. The metal adds little of it, as every screw ends in plastic. With plastic that conducts a
  quarter better the most is 0.70. Not in it: the warm air of the bed and the heater all round the tool, which reaches the tool plate past the mount. The arm's own heat sum (`python sim/heat.py`) therefore takes 1 W, 2 at the unkind end.
- **The nozzle gives 0.09 mm under a push of 10 N,** cold, and 0.36 warm after weeks, plate and wedge together, held only round their screws. That is twice what the rough shapes in the table above gave; a third of it is the price of the head further out. The arm itself gives 0.17. A nozzle that lays plastic pushes with a tenth or two of that.
- **The nozzle's place is measured after every mounting,** with the tool warm. By the drawing its tip stands 83 mm in front of the tool face and 40 beside the flange's axis; no program takes it from there. That is the v3.0's tip, by its maker's model; of the v3.5 there is none.
- **Held against the maker's model of the v3.0:** the head's back lies flat on the plate, and the rest of it stays 0.6 mm off or more. The v3.5 is 0.5 mm wider.

#### The board, the cooling fan and its duct

- **The tool sits half round on its tool plate,** so that the wrist's camera sees the nozzle's tip and the line just printed. Turned as first drawn, or by a quarter, the printhead or its plate stood in the way. The four holes in the tool plate are the same either way. J5 gains room by it: the Ø40 pipe with a bend of 45 degrees goes whole at 29 of 36 places tried, against 24.
- **The board stands behind the motor's end,** on two of the arm's printed spacers of 4 mm, held by two M3 x 20 that cut their thread into the plate's post. The coil on its back, 4.2 mm high at most, lies in a recess of the post 1.2 deep: 0.9 mm of air as drawn, 0.6 or more with the highest coil and its solder. Its heater's and supply's plugs look at the flange, the others away from it.
- **The post is stiff enough for the board's motion sensor:** it reads 3.0 % too much at 50 shakes a second, 3.8 with a print a fifth softer than reckoned; 5 are allowed (`python CAD/carriers/try_carriers.py`).
- **The cooling fan,** 40 x 40 x 20, stands 11 mm off the printhead's own fan, so that this one can breathe. Two M3 x 30 go through it. [Its duct](../../../CAD/carriers/Orbiter-duct.step), 6 g, passes under that fan and ends in a slot of 18 x 5 mm, 6 mm beside the heater's sock.
- **The blower is drawn after a maker's sheet,** [Same Sky's for its CBM-4020B](https://www.sameskydevices.com/product/resource/cbm-40b.pdf), a 12 V one of the same size ([`blower.py`](../../../CAD/bought/blower.py)). Our plate and duct fit it as they are: its holes are 35 mm apart, its inlet looks away from the printhead, and its outlet ends on the duct's rim. For the 24 V one, GDSTIME's GDB4020, only dealers give sizes: the same 35 mm, and an outlet of the same width. So the one that is bought is measured before the duct is printed: the rim leaves it no room, and the sheet allows 0.5 mm.
- **The printhead is shown by its maker's own model of the v3.0** ([`models.toml`](../../../CAD/bought/models.toml)). The v3.5 is 0.5 mm wider, and its maker gives no model of it (looked for on 2027-01-01).
- **The wires from the tool plate's pads** go round the wedge's low end, in front of what a holder's plate reaches, and under the board to its plug.

#### The Rapido on the same plate

![The hot tool with the Orbiter, and the same with the Rapido](../../pictures/hot-tool.png)

[`Rapido-block.step`](../../../CAD/carriers/Rapido-block.step), by the same script: 45 x 40 x 35 mm, 23 g, printed standing on its upper face, without support.

- **One plate serves both heads.** The Rapido hangs in a printed block that takes the Orbiter's place: the same four M3 x 10 from behind, here into four inserts. Wedge, plate, board, cooling fan and duct stay as they are, and the nozzle's tip stands 1.65 mm further out. A plate of its own would have repeated both posts for nothing.
- **The heatsink hangs from above by its own four M2.5 threads,** which its maker gives for that; four M2.5 x 8 go 3.2 mm into them. So a push on the nozzle goes into the heatsink and on into the block, as the owner wants it.
- **A fan of 30 x 30 x 10 blows across the heatsink,** where the Orbiter has its motor, and the air leaves on the other side. Four M3 x 20 hold it. The block and its screws keep 6 mm from the heater's sock.
- **The tube is held by a coupling of the usual kind,** PC4-M6, which cuts its thread into the top of the block. The tube goes on through it into the heatsink, as far as it goes. The coupling's size is assumed: 10 mm across its flats.
- **Heat up into the tool plate** is less than with the Orbiter, for the same warmth of the head: it goes the same way through plate and wedge, and through the block before that.
- **The tool weighs 0.1 kg less** with it.

#### The tube and the tool's wires

- **Tube and wires come in one braided sleeve,** 1.15 to 1.18 m from the mast to the tool, tried on the arm before it is cut: two wires of 18 AWG with the tool's 24 V, and for the Rapido the four of its extruder's motor.
- **They are tied to the plate, not to a plug.** A third post on it has a groove in line with the nozzle, 78 to 90 mm behind its tip, and two cable ties. So neither the plugs nor the inlet feel the tube's pull. Every other wire of the tool has a tie before its plug as well: the three for CAN on the back of that post, the heater's on the edge of the arm that leads to the board, both fans' on the tops of the other two posts, and the sensor's on the board's.
- **At the mast it ends in a printed bracket,** tied down at 700 mm over the bench, and leaves it downwards. The same bracket carries the spool, and the plug of the 24 V behind the tie. From the mast's front, beside the camera, the same tube caught on the upper arm. Level, from the mast's side, it turned the waiting tool.
- **It turns the waiting tool all the same,** a little. A springy finger beside the wedge holds the tool against it ([`mechanics.md`](../../mechanics.md#changing-tools)).
- **In the whole simulated print the tube is calm while the pipe grows:** it pulls with 0.7 N at most, bends no tighter than 68 mm and touches nothing, at any length from 1.10 to 1.20 m. **The delicate moments are the ways to the print and back,** as the wrist turns far and fast. With 1.15 and 1.18 m it then pulled with 6 N at most and bent to 39 mm, and leaned on the wrist's skin or on the holder with up to 17 N. With 1.20 m it caught behind the wire clamp on the wrist. Held nearer to the mast it caught as well. So its length matters, and that is why it is tried on the arm.
- **Not tried so: the Rapido's heavier bundle.** From the earlier place at the mast it pulled with up to 7 N.
- **The post on the tool is reckoned for 30 N,** for a hand or a knot: 2.5 MPa, of 5 allowed.
- **In its holder the tube leans on the holder's plate and one of its posts** and slides along them, whenever the tool is taken or put back, and lies there while the tool waits. The sleeve takes that and is replaced when it is worn; the post is round and gets nothing on it.
- **The 24 V go to a plug on the edge of the board that looks at the tube.** On the edge beside the flange, where the old plug sat, the wrist camera's lens leaves no room for one so long. How far it stands out is assumed.
- **CAN comes from the mount,** by three thin wires round the wedge's low end, to a small plug where the old one was.

`python CAD/carriers/try_heads.py` takes the tool with each head from its holder, prints with it and puts it back.

### The filament sensor: it comes in by the plug that is there

**Not used for now:** the owner prints without one (2026-12-28). The input stays on the board as a provision.

(Electronics.) The Orbiter has a switch that feels the filament, on a small board inside it. It is drawn into the hotend's board; what each pin carries and what the firmware reads is on [the board's page](../../../Hardware/boards/hotend-board/README.md#the-filaments-switch).

- **What it is:** a switch behind an open output with 22 kΩ up to its own supply, by the maker's [circuit of the v3.0](https://github.com/LorinczElectronics/Smart-Orbiter-SO3/blob/718cb277c9c5e609928fa1459d07fe4538af0b1d/Integrated%20Board/SO3%20schematic.pdf).
- **It gets 5 V, as its maker asks,** and two resistors halve its signal for our input. The other way was 3.3 V and no divider. It would have saved nothing, and left open whether the v3.5 runs on it.
- **It took** the three pins of J4 that were empty, a free input of the measuring part, two resistors and a diode, all of kinds the board already had. No part and no other track moved.
- **The first print can do without it:** then the three pins stay empty.

Open: for the v3.5 its maker gives no list of pins, so they are measured on the part itself before the cable is made. The board's page says how.

### The Rapido's extruder on the mast: where its driver sits

(Electronics.) The motor stands on the mast, about 1 m of tube away from the tool. The driver is on the hotend's board, on the tool.

| | What it takes | What speaks against it |
|---|---|---|
| **1. The motor's four wires along the tube, to the tool** (recommended) | about 1.5 m of four soft wires, in a sleeve with the tube. No board, no new program. They cost the motor nothing: about 0.25 Ω for each of its coils, and their weight is some 15 g, half of it on the tool | they move with the tube, and the driver may die if one of them breaks while the motor runs. So they are of the fine-stranded kind, held at both ends, with no plug on the way; the only one is at the board, and it is pulled with the 24 V off |
| **2. A driver of its own at the mast** | a second hotend board, of which only the motor's part is used; 24 V and CAN there, which neither has today: a supply, and about 3 m of cable from the base; a cover | the filament then comes from another board than the heat. That it never pushes cold, and stops when the tool stops, has to pass over two lines, where today one board sees to it by itself. It saves four wires in a tube that is there anyway |

**The tool is tied to the mast by its tube in both cases,** also in its holder. So the wires take away nothing that way 2 would keep.

Closed when the Rapido's round begins and its motor is chosen: ours gives 0.69 A for good, enough for the LGX Lite and the Orbiters.

## The options

Figures are the makers' own unless marked (r): then they come from a shop or a forum.

### One piece: extruder and hotend together

| | Weight | Size, mm | How it is fixed | Motor | Hotend | Price |
|---|---|---|---|---|---|---|
| [Orbiter v3.5](https://www.orbiterprojects.com/orbiter-v3-5/), sold as LDO Smart Orbiter v3.5 | 175 g with motor and hotend | 36.5 x 58.6 x 66, from the v3.0's drawing | 4 x M3 on one side face (16.5 x 23), 2 x M3 on the other, 2 x M2.5 below | its own, 0.55 A | LDO, 72 W, 104NT; also takes E3D's Revo | 99.90 USD (r) |
| [BIQU H2 V2S Lite](https://biqu.equipment/products/h2-v2s-lite) | 175 g with heater, sensor and fan | 72.1 x 37.9 x 80.6 | 10 x M3 on several faces | its own, 0.8 A recommended | 70 W (r), another sensor than ours | 88.95 USD (r) |
| [E3D Revo Roto](https://e3d-online.com/pages/revo-support-roto-standard-sensored) | 157 g with hotend | 38.5 wide, about 57 x 78 | only 2 holes | its own, 0.42 A | Revo, 40 or 60 W (r) | sold out; shops call it ended (r) |
| [E3D Revo Hemera XS](https://e3d-online.com/pages/revo-support-hemera-xs) | 256 g (r) | 44 wide, 85.5 tall | 4 slots on each side | its own, about 1.0 A | Revo | sold out (r) |

Left out: Creality Sprite Pro and Micro Swiss NG (far heavier), Bondtech INDX (345 g (r), and needs its own board).

### An extruder on a separate hotend, as today

| | Weight | How it is fixed | Price |
|---|---|---|---|
| [Bondtech LGX Lite V2](https://www.bondtech.se/downloads/TDS/Bondtech_EXT01LGX41003.pdf), today's | 147 g with motor | 10 x M3: **4 below** (19 x 10; two 5 deep, two 10), 2 right, 1 left, 2 at the motor, 1 on top | 69.90 USD |
| [Bondtech LGX Lite PRO](https://www.bondtech.se/downloads/TDS/Bondtech_EXT01LGX41012.pdf) | 187 g with motor | the same faces and count | 119.90 USD |
| [Orbiter v2.5](https://www.orbiterprojects.com/orbiter-v2-5/) | about 135 g | 2 screws from below, by the v2.0's drawing | 55 to 65 USD (r) |

With today's hotend, a Phaetus Rapido HF of about 47 g (r), the LGX Lite V2 comes to 194 g before its heatsink's fan.

### The extruder away from the tool

The tool then carries a hotend and its fans only. The lightest hotend found is [E3D's Revo Voron](https://e3d-online.com/pages/revo-support-voron): 25 g, 40 W, 4 x M3.

- **What it saves:** 110 to 150 g at the wrist, estimated.
- **What the tube then is:** the way the push takes. It has to be narrow, 1.9 to 2.0 mm inside, held at both ends against the push, and as short as the reach allows. With the extruder on the tool the same line only leads the filament: it may be wide and loose, and what it does changes nothing at the nozzle.
- **What it costs in the print:** more pull-back, 5 to 7 mm against 1 to 2 (r). And as the arm bends the tube, the filament moves in it: with a 2.0 mm tube and a half turn of bend about 0.8 mm, some 24 mm of a 0.4 x 0.2 line, estimated. No setting can foresee that.
- **What others do:** tool changers carry a whole extruder on each tool (Prusa XL), or offered both (E3D's ToolChanger). On robot arms both exist. A student build on an ABB arm put the extruder on the arm, and gave up a feed tube from the spool because its friction stopped the filament.

## The filament's line, in every option

A line from the spool to the tool is there whichever way is chosen (owner, 2026-12-26). How it runs now: "The tube and the tool's wires", above. What it had to do:

- **It goes to the tool, not along the arm.** The tool is set down in its holder with its line on, and the arm leaves to take another tool. A line clipped to the arm could not stay behind.
- **Where it comes from:** the spool stands on the bench. From where the line hangs, a point above and behind the arm, decides how much of it lies slack and what it can catch on.
- **What turns it:** the base swings by 244 degrees between the tool holders, and the last joint turns to and fro all through a print (`python sim/turns.py`).
- **What the simulator has to show:** the line in a print, in a tool change, and while its tool waits in the holder.

## Where the collected figures alone pointed

Written before the owner's direction. Of the three ways below the tool takes the first and the third; the second, today's pair, is discarded.


1. **Orbiter v3.5.** One piece with a face of four M3, 36.5 mm wide, slender at the nozzle, at least 20 g lighter than today's pair and with its heatsink's fan and a filament sensor in it. Its motor and its sensor suit the tool's board as it is. Against it: 72 W instead of 115. A line of 0.4 x 0.2 mm at 60 mm/s is under 5 mm³/s, and it is rated for 30 to 40, so that is no loss for this arm. To be checked: its motor stands 42 mm beside the nozzle and about 23 mm up, which is close under a lean of 30 degrees; it has to point away from the lean.
2. **Stay with the LGX Lite and the Rapido, held by all four holes below.** Those four carry the way to the hotend. Nothing else changes, and the 115 W stay. No weight is saved.
3. **The extruder away from the tool** only if the wrist cannot carry 175 to 195 g. It is not the first choice here, for what the bending tube does to the print.

## Not found

- A hobby arm with six joints whose builder measured one way against the other.
- How long a feed tube may be.
- A drawing of the v3.5 itself; its maker has the v3.0 as a [3D model](https://github.com/LorinczElectronics/Smart-Orbiter-SO3) (public domain), 0.5 mm narrower. A notice from E3D that the Roto and the Hemera XS are ended; the Rapido's holes from Phaetus.
- A one-piece unit with a heater of 115 W at this weight.
