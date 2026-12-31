# Tools, their holders and the mast

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 2e0f188632084fbec31c43035c64dfc2 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Head of the mast's camera | 1 | Printed standing on the wall at its rear, no support. The camera's four M2.5 x 8 cut their thread into it |
| Post of the camera in front of the arm | 1 | Printed standing on its foot with a brim, no support. The camera's four M2.5 x 8 cut their thread into it. Two cable ties round it hold the camera's cable |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| USB camera 38 mm, global shutter, trigger input | 2 | bought |
| Tool holder, foot, 167 x 58 x 12 | 3 | CNC from 12 mm plate, 6061-T651, as machined |
| Aluminium profile 30 x 30 with an 8 mm slot, 748 long, both ends sawn square and tapped M8 in the middle, 25 deep, by the seller | 1 | bought |
| Steel strip 200 x 40 x 10, two M8 threads right through, 140 apart | 3 | flat steel bar 40 x 10, sawn, drilled and tapped by its seller |
| Tool holder, plate, 155 x 114 x 22.1: a tool waits in its recess, and its four studs hold the lock ring while J6 turns | 3 | CNC from 30 mm plate, 6061-T651, as machined |
| Touch probe's foot, the one for a shank of Ø7 x 20: screwed on from the front | 1 | CNC, 6061-T651, as machined |
| Tool plate: every tool's half of the quick tool mount, with ISO 9409-1-50-4-M6 in its front | 1 | CNC, 6061-T651, as machined |
| Washer M4, 4.3 x 9 x 0.8 mm, 300 HV | 3 | bought |
| Shoulder screw: shoulder Ø5 x 10, thread M4 x 8, head Ø9 x 4 for a 2.5 mm key, class 12.9 | 3 | bought |
| Touch probe: contact closed at rest, on two bare wires, neither joined to its body, no light or circuit of its own; gives way downwards 3 mm or more; a round shank, a threaded neck or a threaded body to hold it by; short enough for its foot (python CAD/probe/try_probes.py) | 1 | bought |
| Tool holder, round steel post Ø20 x 146, M8 in both ends, 16 of thread deep, two flats 17 across, 10 long, 4 from one end, nickel-plated | 4 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M2.5 x 8 socket head cap screw | 8 |
| M3 x 10 socket head cap screw | 3 |
| M3 x 20 socket head cap screw | 4 |
| M8 x 16 socket head cap screw, class 12.9 | 8 |
| M8 x 25 socket head cap screw, class 12.9 | 4 |
| M8 x 50 socket head cap screw, class 12.9 | 6 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 8 |
| Adapter from a USB-C plug to a USB A socket, on 10 to 15 cm of cable | 1 |
| Wood screw 5 x 25, pan head | 4 |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 2 |
| Bearing ball Ø8, bearing steel (GCr15), G20 or better | 3 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Bench vice with jaws 100 mm wide, and soft jaws
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Slip tape, UHMW polyethylene with glue on its back, 0.3 thick, 50 wide
- Utility knife, and a steel ruler to cut along
- Isopropanol, 250 ml or more, and lint-free cloth
- Adjustable spanner, 200 mm, opens to 22 mm or wider, jaws 8 to 14 mm thick
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Elastic glue in one part, black: ThreeBond 1530B, small tube
- Open spanner 17 mm, its jaws 7 to 9 mm thick

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [mast's camera's USB](cables.md#masts-cameras-usb) | USB | the Jetson | the camera | bought as it is |
| [mast's camera's trigger](cables.md#masts-cameras-trigger) | trigger | the control board (its socket "triggers") | the camera | as its entry says |
| [front camera's trigger](cables.md#front-cameras-trigger) | trigger | the control board (its socket "triggers") | the camera | as its entry says |
| [front camera's USB](cables.md#front-cameras-usb) | USB | the Jetson | the camera | bought as it is |
| [touch probe's earth](cables.md#touch-probes-earth) | earth | the touch probe's pad board (green on "E") | the earth lug on the touch probe's plate | measured in place |
| [touch probe's plug, from the pad board](cables.md#touch-probes-plug-from-the-pad-board) | other | the touch probe's pad board (its socket "B") | the touch probe's plug | measured in place |
| [touch probe's contact](cables.md#touch-probes-contact) | other | the touch probe's plug | the touch probe | bought as it is |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 125

The gripper onto the arm, by hand, the power off. The lock ring is open: one of its two lever ends lies at the stop. The gripper is held by its body and turned until its three screw heads go into the flange, which they do in one position only, and pressed on until it lies still on its three balls. One hand keeps it there. The other squeezes a lever end against the rest beside it that shuts the ring, between thumb and fingers, as hard as it goes: it ends without a click. Then a pull at the gripper: it must not rock, or the ring is squeezed once more. If it still rocks, a chip lies on one of the ring's ramps, or a pad is missing behind it. No key and no plug. Every tool goes on like this. To take it off, first hold it, as it comes loose at once; then a lever end is squeezed against its other rest, about half as hard.

![Step 125](125-the-gripper-onto-the-arm.png)

*Seen from the front and the right.*

### Step 126

- **mast's camera's USB**, USB, not drawn: from the Jetson to the camera.
- **mast's camera's trigger**, trigger, not drawn: from the control board (its socket "triggers") to the camera.
- **front camera's trigger**, trigger, still coiled, not drawn: from the control board (its socket "triggers") to the camera.

On the bench: the fixed camera's mast, a profile with an M8 thread in the middle of both ends, on a foot like those of the tools' holders. First two Ø9 holes through the bench top, for the two holes of the bare foot that are not sunk: 770 mm in front of the base plate's rear edge and 581 mm across, and 910 mm in front of that edge and 581 mm across. The first is measured, the foot is the template for the second, its three sunk holes on the side away from the arm. Then the foot onto the profile's lower end, through the sunk hole in its middle, the two for the posts stay empty: the profile in the vice between soft jaws, one M8 x 25 from below, thread glue on it, 12 N·m, the profile's sides in line with the foot's. The mast onto the bench: a steel strip under the holes, two M8 x 50 from above, 12 N·m, no glue yet, and the same second round after the first weeks as under the base plate. The printed head onto it, an M8 x 25 from above, without thread glue, about 2 N·m, and once more after the first weeks. The camera onto the head, held like the others, four M2.5 x 8. The trigger's two wires go along the bench and up the mast with the USB cable, and are soldered on. Their plug at the control board also takes the front camera's two: these go in with them now, and stay coiled until the next step. Two cable ties round the profile hold both, each of two 100 mm ties joined end to end: one just below the head, so that nothing pulls at the camera, one above the foot. There lies, too, what the USB cable is longer than its way, about 0.25 m, in one round bow. Its plug goes into the Jetson's USB-C by the small adapter, which stays on it: so it fits none of the four other sockets.

**Bag 126**

- 4x M2.5 x 8, the bench's cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 1x M8 x 25, mast's camera head to the mast: 2 N·m, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 1x M8 x 25, mast to its foot: 12 N·m, thread glue on its end.
- 2x M8 x 50: 12 N·m, no thread glue.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 126](126-on-the-bench-the-fixed.png)

*Seen from the front and the right.*

### Step 127

- **front camera's USB**, USB, not drawn: from the Jetson to the camera.

Plugged in now, laid before:

- **front camera's trigger** into the camera; its other end is at the control board.

In front of the arm: the front camera's post, printed, onto the bench top, its plate towards the arm, by four wood screws 5 x 25; a thin hole for each first, as deep as the screw goes. The camera onto the post's plate, held like the others, four M2.5 x 8, its USB plug up. The trigger's two wires, coiled since the last step, are soldered on. Two cable ties round the post hold them and the USB cable, by hand and only until they hold. The USB plug goes into one of the Jetson's four sockets.

Then the places of both cameras on the bench are measured, and again whenever one or its mount has been off: nothing brings it back to the same place.

**Bag 127**

- 4x M2.5 x 8, the bench's cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 127](127-in-front-of-the-arm.png)

*Seen from the rear and the right.*

### Step 128

The touch probe's holder. First the round recess of its plate, and of the plates in the next step, gets its slip tape, on which the tool will turn. Wiped with alcohol and dry: a piece on the floor, cut along its edges, and short pieces side by side round the side, from the floor up over the slope. One layer everywhere, no edge over another and no bubble, as the recess is cut wider and deeper by just this one layer. Then the plate, the same that every holder has, onto the two thin posts on the base plate, through the inner two of its four holes, its open side away from the arm. Two M8 x 25 from above, thread glue on them, 12 N·m, the adjustable spanner on the two flats of the post below. Nothing has to be measured here. Of new arms about one in four does not get its probe from this holder the first time: then the probe is put on by hand, like every tool. After that the arm has measured itself, and finds it.

**Bag 128**

- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 128](128-the-touch-probe-s-holder.png)

*Seen from the front and the right.*

### Step 129

- **touch probe's earth**, earth, not drawn: from the touch probe's pad board (green on "E") to the earth lug on the touch probe's plate.

The touch probe's tool plate and its foot. The probe is a tool of its own: with it the arm measures where the holders and the work stand. A second tool plate is made up as in step 118, with its balls, its shoulder screws and its earth lug. Its pad board gets no drop of solder, as the probe's own contact takes the place of bridge 'B', and is not glued in yet. Then the foot, the milled block, onto the plate's front, its higher middle away from the plate. It goes on in two ways; right is the one with the two threads in its side at the plate's slot. Four M3 x 20 from the front, down beside the higher middle into the plate's own threads, thread glue on them, the block in the vice between soft jaws. So the probe is changed later with the plate on the arm.

**Bag 129**

- 1x M3 x 10, the touch probe's earth lug onto its tool plate, with two wide washers: 0.45 N·m, thread glue on its end.
- 4x M3 x 20, the touch probe's foot onto its tool plate, from the front: 1.2 N·m, thread glue on its end.

![Step 129](129-the-touch-probe-s-tool.png)

*Seen from the front and the left.*

### Step 130

- **touch probe's plug, from the pad board**, other, not drawn: from the touch probe's pad board (its socket "B") to the touch probe's plug.
- **touch probe's contact**, other, not drawn: from the touch probe's plug to the touch probe.

First the meter, before anything is soldered or crimped. From each of the probe's two wires to its metal body: no connection. From one wire to the other: closed, and open as soon as the stylus is pushed to any side or inwards. A probe that is otherwise is not built in. A small plug pair joins it to its pad board, so that another probe goes on without a soldering iron: the half with the sockets on two thin wires from the board, the half with the pins on the probe's cable, which is cut to about 0.15 m. A screen, if there is one, is cut off where the jacket ends, covered, and joined to nothing. The board's two wires go through the plate's slot and are soldered to the two halves of bridge 'B', either way round, without closing it. The meter again, the plug closed, from the pad for 'tool present' to '-': 2.2 kΩ, and 47 as long as the stylus is pushed. Only now the pad board is glued onto its ledge, as on every tool. The probe's shank goes into the foot's bore until the probe's back lies on the foot, its cable towards the slot. Two M3 x 10 from the side press the shank against the bore's wall, thread glue on them; their heads stay just off the block. The plug lies across that side of the foot, over the two heads, the probe's cable over the plug, and one cable tie through the plain hole beside the bore holds both.

**Bag 130**

- 2x M3 x 10, the touch probe's shank in its foot: 0.45 N·m, thread glue on its end: more would only mark the shank.

Mind: [The pad board's glue](rules.md#the-pad-boards-glue).

#### Putting it together

- **Before it is glued in:** the bridge, then the wires, from the tool's side, soldered on the side of the pads and cut to 0.8 mm there. A cable tie through its two holes takes the pull, head on the tool's side, at the hole beside "E": on the gripper an earth lug lies under the other one. They leave through the slot.
- **Then its first try, with a meter alone:** it needs neither power nor firmware, and a bridge of solder at the small holes would not show in use:

| From | To | Has to read |
|---|---|---|
| "+" | "+.1A" | 1.6 to 15 Ω. Zero: the fuse is bypassed |
| "Z" | "-" | 2 kΩ |
| "-" | "E" | no connection. Joined, the tool's current would find a way through the arm's metal |
| "+" | "-" and "E" | no short |
| the pad for "tool present", on the gold side: red in the picture | "-" | the resistor that names the tool: 47 kΩ with no bridge, 4.7 with bridge A, 2.2 with bridge B, 5 % more or less. The touch probe's board has its contact in place of bridge B: 2.2 at rest, 47 when it touches |

![The pad for "tool present", and one of the return](../../Hardware/boards/pad-board/first-try.png)

- **A tool uses the wires it needs:** 48 V and its return twice each with 18 AWG, earth with 20 AWG to the lug on the plate, CAN high and low twice each.
- **A tool's own board gets four thin wires,** from the block of small holes in the middle: "+.1A", the "-" beside it, H and L. A fuse of 0.1 A sits behind that plus, as a thin wire would not stand the 5 A the forearm board lets through. It resets itself once the 48 V have been off, because nobody can change it on a board that is in its plate. It stands 72 V, and the line has 57.4 at most. It still carries 0.07 A at 60 °C and 0.055 at 85, which is the most it is made for ([Littelfuse 1206L010/72](https://datasheet.lcsc.com/datasheet/pdf/37626601feed40b36f75ec380e8ac883.pdf?productCode=C19630713)); a board like the gripper's takes about 0.02 (reckoned).
- **Z is not a return.** It is the zero of the CAN line, for a tool that needs it by a wire of its own.
- **Four dabs of elastic glue hold it, not epoxy,** so that a board with worn pads comes out again. The glue is ThreeBond 1530B, from -40 to 120 °C ([data sheet](https://conro.com/downloads/Manuals/ThreeBond-TB1530B-Black-Low-Odour-Adhesive-150ml-TDS.pdf)); the plate may come to 80, at worst 91.
  - **Where:** in the corner between the board's edge and the wall of the recess, evenly round it, each some 5 mm long. None under the board, none in the slot, none higher than the plate's face, none on the fuse beside "+.1A": liquids soak into such a fuse and change it ([Vishay](https://www.vishay.com/docs/29264/handlmount-smdpolypptc.pdf), for its own of this kind).
  - **How much it has to hold:** little. The spring pins press the board onto its ledge with some 12 N, and a pull at the wires does the same. Each dab holds about 20 N (reckoned).
  - **Then:** the board is pressed onto the ledge for five minutes and left for a day before the tool goes near the arm. The pads are wiped with isopropyl alcohol.
  - **Out again:** a thin blade through the four dabs. The board is lifted aside on its wires, and what sticks to the plate is scraped off.
- **Why this glue is safe beside the gold.** Silicone sheds light siloxanes, which settle on contacts nearby ([a silicone maker's patent against it](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4935165)) and can keep a line from closing that carries as little as "tool present", 0.8 mA. This glue is no silicone, and it has neither solvent nor plasticizer that could creep out. ThreeBond lists it as [low in those siloxanes](https://www.threebond.co.jp/product/threebond_1530b/), which is not the same as free of them, and promises nothing about contacts there. So it also cures away from the arm, stays 4 mm off the pads, and the pins wipe the pads at every taking.

*This section stands in [Hardware/boards/pad-board/README.md](../../Hardware/boards/pad-board/README.md#putting-it-together).*

![Step 130](130-first-the-meter-before-anything.png)

*Seen from the front and the left.*

### Step 131

The touch probe into its holder on the base plate, by hand: laid into the round recess, stylus down, through the opening. There it waits for the arm.

### Step 132

A holder for each tool that waits on the bench, beside the arm. First two Ø9 holes through the bench top for each, for the two holes of the bare foot that are not sunk, which lie on its side away from the arm. For the gripper's holder: 13 mm behind the base plate's rear edge and 582 mm across, and 136 mm behind that edge and 514 mm across. For the hotend's: 403 mm in front of the base plate's rear edge and 536 mm across, and 277 mm in front of that edge and 595 mm across. The first is measured, the foot is the template for the second. Then the holder is put together beside them. Two M8 x 16 up through the foot into its posts, whose two flats are at the upper end, thread glue on them, only finger-tight; the third sunk hole, in the middle between them, is for the camera's mast and stays empty. The plate onto the posts with two more, through the outer two of its four holes, its open side away from the two bench holes of the foot. Set it down on the flat bench top, so that foot and plate line up, and tighten the upper two; then lay it on its side and tighten the lower two: 12 N·m each, the 17 mm spanner on the two flats of the post whose screw it is. The four screws are alike, and each head sits down on metal: 8 mm of screw in the post under the plate, 12.5 over the foot.

**Bag 132**

- 8x M8 x 16: 12 N·m, thread glue on its end.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 132](132-a-holder-for-each-tool.png)

*Seen from the rear and the left.*

### Step 133

Each holder over its two holes, open side towards the arm, a steel strip under the bench top, two M8 x 50 from above, 12 N·m, no glue yet: the same strip, the same screws and the same second round after the first weeks as under the base plate. Before the arm takes a tool from it, the touch probe has to have measured where the holder stands, and again whenever it has been moved: holes drilled by hand are not true enough for the 1 mm that the arm forgives.

**Bag 133**

- 4x M8 x 50: 12 N·m, no thread glue.

**Not there yet:** how the touch probe measures: the arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Until it moves this one, tools go on by hand, as the gripper did.

![Step 133](133-each-holder-over-its-two.png)

*Seen from the left.*

### Step 134

The first tool, taken by the arm. First the gripper comes off by hand, the way it went on, and is laid into the recess of its holder, its motor hanging down through the opening. Then on the arm's page 'Switch on', and after it 'Take the gripper', the grip held, nobody within 1.2 m, the other hand on the stop button. J6 turns until the ring is as tight as it has to be, and only then, and if the lock switch says shut, does the gripper get its power. If the page says that the switch does not, the gripper stays in its holder and the switch is set again, step 73.

**Not there yet:** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'), and it is that program which measures the holder first, with the touch probe.

### Step 135

Nothing to do on the first arm. The hotend, the tool that prints, comes later, and with it the spool of filament, on a stub at the side of the mast. Its holder stands on the bench since step 132 and stays empty until then. How the tool is put together is written once its printhead is bought: the parts that carry it are drawn, the printhead and its fans only as blocks that keep their room.
