# The wrist

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 5b7b8ab07ad4791aefec550cd994d30b -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire strap on wrist bracket 1: holds J4's wires | 1 | Printed lying, no support. Three cable ties round its tongue hold the wires just where they come out of J4; the arch, 0.6 mm thin as J5 turns past it, only guides them |
| Wire clamp behind J5 | 1 | Printed lying on its side, no support. Two cable ties. The lower screw's key goes through its whole length |
| Wire cradle between J5 and J6 | 1 | Printed standing on its two ears, with a little support from the bed under both sides of its groove. Three cable ties: two in its groove, one at the finger |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Forearm end wall | 1 | CNC, 6061-T651, as machined |
| Joint motor, 70 mm, gear ratio 101, with brake | 3 | bought |
| Wrist bracket 1 | 1 | CNC, 6061-T651, as machined |
| Wrist bracket 2 | 1 | CNC, 6061-T651, as machined |
| Tool flange, Ø82 x 14: the arm's half of the quick tool mount | 1 | CNC, 6061-T651, as machined |
| Lock ring of the quick tool mount, Ø84 with two levers, 3 thick | 1 | 42CrMo4 steel (4140) bought quenched and tempered, about 30 HRC, cut from thicker stock and ground on both faces to 3.0. Ramps, seats, bore and lever ends milled; the other openings and the outline milled or cut by laser or water jet, as the shop likes. Nitrocarburised as the last step, in a salt bath (QPQ) or in gas |
| Bearing roller Ø6 x 10, flat ends, bearing steel (GCr15), HRC 58 or more | 6 | bought |
| Disc spring 12.5 x 6.2 x 0.35 mm, 0.8 high, spring steel | 9 | bought |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 3 | bought |
| Bridge of the lock ring's switch, 26 x 15 x 1.5 | 1 | CNC from 1.5 mm plate, 6061-T651, as machined |
| Small switch, 12.8 x 6.5 x 5.8 mm, with a lever whose bent end is round | 1 | bought |
| Contact block: round board Ø28 with eleven spring pins and the 120 Ω of the tool's CAN line | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M2 x 6 socket head cap screw | 2 |
| M3 x 6 socket head cap screw | 2 |
| M3 x 10 socket head cap screw, class 12.9 | 27 |
| M3 x 10 socket head cap screw | 9 |
| M3 x 20 socket head cap screw, class 12.9 | 24 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 11 |
| Plug housing GH 1.25, 4 pins | 1 |
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Bearing ball Ø8, bearing steel (GCr15), G20 or better | 3 |
| Spring pin 9 A, 7.3 mm over the board, 2.3 mm of stroke | 4 |
| Spring pin 9 A, 8.1 mm over the board, 2.3 mm of stroke | 1 |
| Power plug, two pins | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Bench vice with jaws 100 mm wide, and soft jaws
- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Centring plug with two ends, for bores of Ø13.0 then Ø13.5, and of Ø10.8 then Ø11.0
- Zero pin Ø4 x 60, needle roller, bearing steel
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Grease with MoS2, small tube
- Washer M3, wide: 3.2 x 9 x 0.8 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [48 V, to J5](cables.md#48-v-to-j5) | 48 V | the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") | J5 (its first power socket) | 590 mm |
| [24 V, to the tool](cables.md#24-v-to-the-tool) | 24 V | the forearm board (its socket "tool 24 V") | the contact block (blue on "+", white on "-") | 830 mm |
| [CAN, to the tool](cables.md#can-to-the-tool) | CAN | the forearm board (its socket "tool") | the contact block (yellow on "H", green on "L") | 860 mm |
| [zero of the tool's CAN](cables.md#can-to-the-tool) | CAN | the forearm board (white on "tool") | the contact block (white on "Z") | 860 mm |
| [tool present](cables.md#can-to-the-tool) | other | the forearm board (grey on "tool") | the contact block (grey on "P") | 870 mm |
| [earth, to the wrist bracket 1](cables.md#earth-to-the-wrist-bracket-1) | earth | the earth lug on the forearm | the earth lug on the wrist bracket 1 | 600 mm |
| [wrist camera's USB](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 910 mm |
| [wrist camera's 5 V](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 890 mm |
| [wrist camera's trigger](cables.md#wrist-cameras-trigger) | trigger | the forearm board (its socket "camera") | the camera | 1010 mm |
| [CAN B, J4 to J5](cables.md#can-b-j4-to-j5) | CAN | J4 (its second CAN socket) | J5 (its first CAN socket) | 560 mm |
| [safety line, J4 to J5](cables.md#safety-line-j4-to-j5) | safety line | J4 (its second safety socket) | J5 (its first safety socket) | 520 mm |
| [earth, to the wrist bracket 2](cables.md#earth-to-the-wrist-bracket-2) | earth | the earth lug on the wrist bracket 1 | the earth lug on the wrist bracket 2 | 400 mm |
| [J5's CAN reference](cables.md#j5s-can-reference) | CAN reference | J5 (its first CAN socket) | the earth lug on the wrist bracket 1 | 250 mm |
| [48 V, J5 to J6](cables.md#48-v-j5-to-j6) | 48 V | J5 (its second power socket) | J6 (its first power socket) | 350 mm |
| [CAN B, J5 to J6](cables.md#can-b-j5-to-j6) | CAN | J5 (its second CAN socket) | J6 (its first CAN socket) | 390 mm |
| [safety line, J5 to J6](cables.md#safety-line-j5-to-j6) | safety line | J5 (its second safety socket) | J6 (its first safety socket) | 390 mm |
| [earth, to the tool flange](cables.md#earth-to-the-tool-flange) | earth | the earth lug on the wrist bracket 2 | the contact block (green on "E") | 310 mm |
| [J6's CAN reference](cables.md#j6s-can-reference) | CAN reference | J6 (its first CAN socket) | the earth lug on the wrist bracket 2 | 180 mm |
| [lock ring's switch](cables.md#lock-rings-switch) | other | the contact block ("SW") | lock ring's switch | 90 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J4, laid out flat](strand-j4.png)

*The strand through J4: all of it is in at step 50.*

![The strand through J5, laid out flat](strand-j5.png)

*The strand through J5: all of it is in at step 55.*

### Step 46

The wrist is built on the bench, the end wall held upright in a vice by its edges. Which way up: round its middle are nine small holes, eight for screws and between two of them a ninth, for J4's zero pin. That one belongs in the upper half. The ledge on its straight edge stands out to the rear. J4 into it from the rear, its two power sockets in the lower half, on the side away from the ledge: the screws fit other ways too, and only this one is right. They go in from the front.

**Bag 46**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 46](46-the-wrist-is-built-on.png)

*Seen from the rear and the right.*

### Step 47

Wrist bracket 1 onto J4: it hides J4's screws. The thin end of the centring plug goes through the bracket's middle hole into J4's bore while they are tightened, then the plug comes out. Now J4 to its zero, while all its sockets are still free: on the bench lead and the service lead, until the zero pin goes through end wall and bracket. Once it has been told its zero and shows it again, the pin goes back in, from the front, and stays there while the wires go through.

**Bag 47**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 47](47-wrist-bracket-1-onto-j4.png)

*Seen from the front and the right.*

### Step 48

- **48 V, to J5**, 48 V, drawn red: from the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") to J5 (its first power socket).
- **24 V, to the tool**, 24 V, drawn blue: from the forearm board (its socket "tool 24 V") to the contact block (blue on "+", white on "-"), on through J5.
- **CAN, to the tool**, CAN, drawn yellow: from the forearm board (its socket "tool") to the contact block (yellow on "H", green on "L", white on "Z", grey on "P"), on through J5.
- **earth, to the wrist bracket 1**, earth, drawn green: from the earth lug on the forearm to the earth lug on the wrist bracket 1.

The wires for J5, J6 and the tool through J4. The tool's go in from the front, the ends for the forearm board first: the thin ones have their contacts on but no plug yet, the two of the 24 V are still bare. J5's 48 V goes in from the rear, its front ends first: its two ring lugs stay behind J4, each taped by itself. The earth, bare at both ends, goes in with it: its rear end gets into the forearm's lug later.

A power plug does not pass a bore: it is soldered on behind it.

Mind: [Measuring a cable](rules.md#measuring-a-cable).

![Step 48](48-the-wires-for-j5-j6.png)

*Seen from the right.*

### Step 49

- **wrist camera's USB and 5 V**, USB, drawn orange: from the plug beside the forearm board to the camera, on through J5.
- **wrist camera's trigger**, trigger, drawn brown: from the forearm board (its socket "camera") to the camera, on through J5.

The wrist camera's wires through J4, from the front too: its four thin wires and the trigger's pair. Behind J4 their ends lie level with the tool's, so that enough is left in front to reach the camera. They go in even if no camera is planned, as later the whole wrist would have to be opened for them.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 49](49-the-wrist-camera-s-wires.png)

*Seen from the right.*

### Step 50

- **CAN B, J4 to J5**, CAN, drawn yellow: from J4 (its second CAN socket) to J5 (its first CAN socket).
- **safety line, J4 to J5**, safety line, drawn purple: from J4 (its second safety socket) to J5 (its first safety socket).

CAN B and the safety line go on to J5 from plugs in J4's second sockets, through J4 from behind. These thin ones hang in loops behind J4 for now: all the length that is left over belongs there, for their way round into the clamp on the forearm. J4's second power socket gets an empty plug, as its pins are live.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 50](50-can-b-and-the-safety.png)

*Seen from the rear and the right.*

### Step 51

In this hold, 8 cables:

- **48 V, to J5**, 48 V, red
- **24 V, to the tool**, 24 V, blue
- **CAN B, J4 to J5**, CAN, yellow
- **safety line, J4 to J5**, safety line, purple
- **earth, to the wrist bracket 1**, earth, green
- **CAN, to the tool**, with it zero of the tool's CAN and tool present, CAN, yellow
- **wrist camera's USB and 5 V**, USB, orange
- **wrist camera's trigger**, trigger, brown

Side by side there, from the lowest up; where two are named, the first lies on the plastic and the second on it:

1. **48 V, to J5**, the red wire
2. **24 V, to the tool**, the blue wire
3. **wrist camera's 5 V**, **wrist camera's USB**
4. **CAN, to the tool**, **tool present**
5. **24 V, to the tool**, the white wire
6. **CAN B, J4 to J5**, **wrist camera's trigger**
7. **safety line, J4 to J5**, **zero of the tool's CAN**
8. **earth, to the wrist bracket 1**
9. **48 V, to J5**, the black wire

The hold on wrist bracket 1, for all wires that came through J4. The printed strap, still in the hand: three ties through the notch under its tongue, open, the middle one's head to one side, the other two's to the other. The wires' front ends, before they get a plug, come out of the bracket's hole, over the tongue and through under the strap's arch; then the strap onto the bracket, two M3 x 10, without thread glue. On the tongue, right where they come round out of J4's bore, the wires lie side by side in one row, in the nine places of the list above: only so do all of them come under all three ties and through under the arch. The row has to stick out over the tongue on both sides, or the ties press on plastic and not on the wires. The three ties, their heads beside the row and not on it, as J5 passes 1 mm over the bands. The pull test, here above all: it is the joint that wears them most. J4's zero pin comes out only now: before J5 goes in, or its bracket would strike it.

The arch only guides the wires. Later a bent key, its short end in the screw, gets to the strap's two screws with J5 no more than 60° from its zero, and the strap comes off to the left.

**Bag 51**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 51](51-the-hold-on-wrist-bracket.png)

*Seen from the front and the left.*

### Step 52

- **earth, to the wrist bracket 2**, earth, drawn green: from the earth lug on the wrist bracket 1 to the earth lug on the wrist bracket 2, on through J5.
- **J5's CAN reference**, CAN reference, drawn black: from J5 (its first CAN socket) to the earth lug on the wrist bracket 1.

Plugged in now, laid before:

- **earth, to the wrist bracket 1** into the earth lug on the wrist bracket 1; its other end is at the earth lug on the forearm.

The earth lug of wrist bracket 1. Three wires are crimped together into its sleeve only now: the earth that came through J4, the earth that goes on to wrist bracket 2, and the thin one for J5's CAN plug. Its screw goes through it into the thread that lies under the lug in the picture, right in line with the screw drawn there.

**Bag 52**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 52](52-the-earth-lug-of-wrist.png)

*Seen from the right.*

### Step 53

J5 into wrist bracket 1 from outside, its power sockets towards J4, screws from inside the angle.

**Bag 53**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 53](53-j5-into-wrist-bracket-1.png)

*Seen from the front and the right.*

### Step 54

Wrist bracket 2 onto J5, screws from inside the angle, centred by the thin end of the plug as before, then the plug out. Before any wire: the wires need the bore. J6 will lie over some of the screws. Now J5 to its zero, while all its sockets are still free: on the bench lead and the service lead, until the zero pin goes through both brackets.

**Bag 54**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 54](54-wrist-bracket-2-onto-j5.png)

*Seen from the front and the left.*

### Step 55

- **48 V, J5 to J6**, 48 V, drawn red: from J5 (its second power socket) to J6 (its first power socket), on through J5.
- **CAN B, J5 to J6**, CAN, drawn yellow: from J5 (its second CAN socket) to J6 (its first CAN socket), on through J5.
- **safety line, J5 to J6**, safety line, drawn purple: from J5 (its second safety socket) to J6 (its first safety socket), on through J5.

Plugged in now, laid before:

- **48 V, to J5** into J5 (its first power socket); its other end is at the forearm board.
- **CAN B, J4 to J5** into J5 (its first CAN socket); its other end is at J4.
- **safety line, J4 to J5** into J5 (its first safety socket); its other end is at J4.
- **J5's CAN reference** into J5 (its first CAN socket); its other end is at the earth lug on the wrist bracket 1.

J5's plugs. First the power plug that had to wait is soldered onto J5's 48 V. Then those that arrive into its first sockets, those that go on into its second ones. All wires that go on, those from its second plugs too, run round behind the joint, first back past the place of the clamp, and through its bore: besides the three cables from its second plugs these are the ones that came through J4 for the tool and the camera, and the earth from wrist bracket 1's lug. The next step lists them all, as it grips them. The three thin ones that arrive in J5's first sockets pass that hold on the outside.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Power plugs](rules.md#power-plugs), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 55](55-j5-s-plugs-first-the.png)

*Seen from the right.*

### Step 56

In the hold behind J5, 10 cables:

1. **24 V, to the tool**, 24 V, blue
2. **zero of the tool's CAN**, CAN, yellow
3. **tool present**, other, grey
4. **48 V, J5 to J6**, 48 V, red
5. **CAN, to the tool**, CAN, yellow
6. **wrist camera's USB and 5 V**, USB, orange
7. **safety line, J5 to J6**, safety line, purple
8. **earth, to the wrist bracket 2**, earth, green
9. **wrist camera's trigger**, trigger, brown
10. **CAN B, J5 to J6**, CAN, yellow

The hold behind J5: the printed clamp beside the wires, two M3 x 10, without thread glue; the key for the lower one goes through the whole post. The wires into its groove from the open side, in the order of the list above, two ties through its two pairs of slots, where they turn into the bore, and the pull test there. Two more ties for the power plugs, where the picture shows them: one round the wires of both plugs, one round the wire of the plug in the first socket and the bundle, before this reaches the clamp's groove.

**Bag 56**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Power plugs](rules.md#power-plugs).

![Step 56](56-the-hold-behind-j5-the.png)

*Seen from the right.*

### Step 57

Flat on wrist bracket 2, under the strip of tape, 8 cables:

- **48 V, J5 to J6**, 48 V, red
- **24 V, to the tool**, 24 V, blue
- **CAN B, J5 to J6**, CAN, yellow
- **safety line, J5 to J6**, safety line, purple
- **earth, to the wrist bracket 2**, earth, green
- **CAN, to the tool**, with it zero of the tool's CAN and tool present, CAN, yellow
- **wrist camera's USB and 5 V**, USB, orange
- **wrist camera's trigger**, trigger, brown

All that came through J5 lies flat on wrist bracket 2, backwards out of J5's bore, side by side, a strip of tape over it, the ends hanging out behind. J6 then stands over these wires, clear of them, and its ring sits in the bracket's pocket: its power sockets away from the bracket's floor, in from the open side, its back 14 mm further behind than it will be, so that its output clears the plate, then forwards into the pocket. None of the wires may be caught between its ring and the pocket. Screws from the front.

J6 goes in before the strap behind it, which stands in its way. If J6 ever has to come out, that strap comes off first.

**Bag 57**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 57](57-all-that-came-through-j5.png)

*Seen from the front and the left.*

### Step 58

- **earth, to the tool flange**, earth, drawn green: from the earth lug on the wrist bracket 2 to the contact block (green on "E"), on through J6.
- **J6's CAN reference**, CAN reference, drawn black: from J6 (its first CAN socket) to the earth lug on the wrist bracket 2.

Plugged in now, laid before:

- **earth, to the wrist bracket 2** into the earth lug on the wrist bracket 2; its other end is at the earth lug on the wrist bracket 1.

The earth lug of wrist bracket 2, before the printed cradle goes on. Again three wires are crimped together into its sleeve only now: the earth that came through J5, the earth that goes on to the tool flange, and the thin one for J6's CAN plug. Its screw goes through it into the thread that lies under the lug in the picture, right in line with the screw drawn there, in the bracket and not in J6. The wire that came goes through the cradle with the others, past its ties, and only then comes back beside it to the lug, in a loop as long as the strand drawn above says for it; the one that goes on joins the wires where they lie flat, and goes through the cradle with them. Both lie flat against the bracket and leave its small round hole beside them free: through that J4's zero pin is reached later.

**Bag 58**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 58](58-the-earth-lug-of-wrist.png)

*Seen from the rear and the left.*

### Step 59

In the cradle's groove, 10 cables:

1. **CAN B, J5 to J6**, CAN, yellow
2. **safety line, J5 to J6**, safety line, purple
3. **earth, to the tool flange**, earth, green
4. **wrist camera's trigger**, trigger, brown
5. **48 V, J5 to J6**, 48 V, red
6. **earth, to the wrist bracket 2**, earth, green
7. **CAN, to the tool**, with it zero of the tool's CAN and tool present, CAN, yellow
8. **wrist camera's USB and 5 V**, USB, orange
9. **24 V, to the tool**, 24 V, blue
10. **J6's CAN reference**, CAN reference, black

The hold behind J6: the printed wire cradle, one piece. At its front a strap with two ears goes over the flat wires, behind that is the cradle's groove, and a finger reaches forwards over both. Still in the hand it gets its three cable ties, open: one through each of the cradle's two slots, one into the notch under the finger. The tape off, and the strap down over the flat wires, two M3 x 10, without thread glue. In the cradle, where the wires are round again, its two ties stay open until the contact block is soldered: only so do the wires come far enough forward for that. Until then nothing grips them here, and J5 is not turned.

This piece and its ties are never left out or moved: it holds the wires of J6's 48 V plug back from the gripper motor's socket, which that plug fits and which takes 28 V at most. Whoever cuts one of these ties later has the power off until new ones are closed and J6's plug sits in J6's own socket again. A key still reaches the strap's screws later, the upper one only when the tie at the finger is cut.

**Bag 59**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires).

![Step 59](59-the-hold-behind-j6-the.png)

*Seen from the rear and the left.*

### Step 60


Plugged in now, laid before:

- **48 V, J5 to J6** into J6 (its first power socket); its other end is at J5.
- **CAN B, J5 to J6** into J6 (its first CAN socket); its other end is at J5.
- **safety line, J5 to J6** into J6 (its first safety socket); its other end is at J5.
- **J6's CAN reference** into J6 (its first CAN socket); its other end is at the earth lug on the wrist bracket 2.

J6's plugs. First the power plug that had to wait is soldered onto its 48 V wires. The power plug's wire goes beside the finger of the cradle, and the tie that waits in the notch closes round both: never round the wires below, which turn with J6. Into its free CAN socket the [plug that ends a CAN line](cables.md#plug-that-ends-a-can-line). The safety line ends here too: an empty 4-pin plug into its second socket. Now the meter, before these joints get power together: from J5's two lugs behind J4 through to J6's free power socket, plus to plus, minus to minus; and between pins 1 and 2 of J4's first CAN socket it shows 120 Ω, so the line passes all three. Then an empty plug over that free power socket. J6's bore stays free for the plug that centres the tool flange.

The 48 V wire is no longer than the page on cables says. Alone of all it never gets [length to spare](rules.md#30-mm-to-spare) at this end: its plug may reach 60 mm past the last tie at most, or it comes near the gripper motor's socket, which it fits.

Mind: [Power plugs](rules.md#power-plugs).

![Step 60](60-j6-s-plugs-first-the.png)

*Seen from the rear and the left.*

### Step 61

The tool mount, beside the arm. The six short rollers into the tool flange's three pockets, in epoxy. Before it sets, a loose Ø8 ball is pressed between each pair, one of the three that the tool plate gets later, so that they lie on the floor and against the pocket's sides, and stays there a day under a weight, greased so that it comes off again. The flange face down: three disc springs onto each of its three posts, a little grease on them: nine in all, each a shallow cone: the first with its wide rim away from the flange, the next the other way round, so that the two rims meet, the last like the first. The lock ring over the posts, its ramps up, greased. On each post a wide washer and an M3 x 10, thread glue on it, 1.2 N·m: washer and post are metal on metal, and the ring turns by hand and springs back when pressed.

**Bag 61**

- 3x M3 x 10: 1.2 N·m, thread glue on its end.

![Step 61](61-the-tool-mount-beside-the.png)

*Seen from the front and the right.*

### Step 62

Through J6 and flat in the flange's middle, 5 cables:

- **24 V, to the tool**, 24 V, blue
- **CAN, to the tool**, with it zero of the tool's CAN and tool present, CAN, yellow
- **earth, to the tool flange**, earth, green
- **wrist camera's USB and 5 V**, USB, orange
- **wrist camera's trigger**, trigger, brown

The tool flange onto J6, eight screws, centred by the thin end of the plug. Its back is wiped last of all, just where it meets J6: the lock ring that lies round there is greased. The plug out. J6 to its zero: the service lead in J6, the bench lead's safety plug in J4's first socket, its power plug in J6's free power socket, whose empty one is off meanwhile. J5's two lugs behind J4 are live then, so each stays taped by itself. When the zero pin goes through wrist bracket 2 and the flange, the power off and the empty plug back on. The pin stays in, or goes back in from the front once J6 has been told its zero, until the cradle's ties behind J6 are closed, in the step after the contact block. The loose ring for J6 onto the earth wire, then the wires through J6 and flat into the flange's middle. The earth wire gets no lug here, it goes to the contact block with the others: the lug's pocket beside the middle stays empty..

**Bag 62**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 62](62-the-tool-flange-onto-j6.png)

*Seen from the front and the right.*

### Step 63

- **lock ring's switch**, other, drawn grey: from the contact block ("SW") to lock ring's switch.

The switch that feels the lock ring, under its bridge. First, on the bench, its two short thin wires, soldered to the legs C and NO, which is the middle one, the iron at 300 °C and no longer than 3 seconds on a leg: on NC the arm would take an open ring for a shut one. The switch under the bridge, its lever towards the ring as in the picture, by two M2 x 6 through the switch's own holes, a small drop of thread glue on each. Then the bridge onto its shelf in the flange, the switch's lever towards the ring's bore, and its M3 x 10 through the slot, thread glue on it, but only so far that the bridge still slides out and in. The 0.45 N·m in the picture come in step 66. The switch goes in before the contact block, as its legs reach a little under that one's edge; and the block comes out before the switch does.

**Bag 63**

- 2x M2 x 6, the lock's switch under its bridge: 0.09 N·m, thread glue on its end.
- 1x M3 x 10: 0.45 N·m, thread glue on its end.

![Step 63](63-the-switch-that-feels-the.png)

*Seen from the front and the right.*

### Step 64

Held here with the rest, 2 cables:

- **wrist camera's USB and 5 V**, USB, orange
- **wrist camera's trigger**, trigger, brown

Plugged in now, laid before:

- **24 V, to the tool** into the contact block (blue on "+", white on "-"); its other end is at the forearm board.
- **CAN, to the tool** into the contact block (yellow on "H", green on "L", white on "Z", grey on "P"); its other end is at the forearm board.
- **earth, to the tool flange** into the contact block (green on "E"); its other end is at the earth lug on the wrist bracket 2.
- **lock ring's switch** into the contact block ("SW"); its other end is at lock ring's switch.

The wires up into the contact block, a bare board, which sits as in the picture: its two holes marked SW beside the switch. Its five large pins are soldered in before, by hand, from the top, each flat on its collar: the four of 7.3 mm in two pairs, left and right, the longest one, 8.1 mm, alone into the large hole beside E, as the earth has to touch first. First each of the arm's wires is cut where it lies, not pulled: long enough to reach its hole with the block on its seats, and 3 mm more to go through it. Then they all come forward through J6 as far as they do without force, about 25 mm, as the cradle's ties behind J6 are still open. The block stands up in front of the flange like an open lid, on the edge beside its row of small holes. The wires are bared for 3 mm, bent into their holes from below and soldered on top, by the names printed on its underside: one wire for + and one for -, each into either of its two holes, as the board joins them, and the other hole stays empty; E for earth, H, L, Z for the zero of the tool's CAN line, P for 'tool present'. 1 and 2 stay empty. Under the board the two 24 V wires lie outermost and the thin ones between them; into that hollow go the wrist camera's six thin wires, its four and the trigger's pair, or it all gets too thick for the 5 mm there. A cable tie through the board's two holes round all of them, its head on top: it is J6's hold. The wires pulled back. From the tie the camera's go back along the wall of the flange's middle to their slot, not straight across the bore, and nothing sharp may be left there; then the block straight onto its two seats, an M3 x 6 through each ear, thread glue on its end only and none under the ears, which are the flange's earth, and never a longer one: an M3 x 10 comes out behind the metal and presses on J6. The pull test, at the camera's six above all: gripped they last thousands of turns there, loose a few hundred. The two ears are what earths the flange: measure from E to its bare metal, as at every lug. Last the switch's two wires, from its legs under the block and up into the two holes marked SW, not over the bridge, with enough slack that the bridge can slide 1.5 mm each way.

The block is soldered in, and its small spring pins last about 10,000 tool changes by their maker's figure; then it is changed. To change it on the finished arm: no tool on it, the main switch off, the shell of the wrist's second half off. The block's two screws and its tie, and the cradle's two ties behind J6 cut, so that the wires come forward again. They go over to the new block one at a time, each into the hole with the same print. Then new ties, as in the next step. The switch keeps its place and need not be set again.

**Bag 64**

- 2x M3 x 6: 0.45 N·m, thread glue on its end.

Mind: [At its zero](rules.md#at-its-zero), [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test).

![Step 64](64-the-wires-up-into-the.png)

*Seen from the front.*

### Step 65

The hold behind J6 is closed, now that the block is in: the two ties that wait open in the cradle since step 59. It is J5's far hold and J6's near one, so both stand at their zeros: J6's pin is still in, J5's goes in once more, as a check. The wires are drawn back until none bulges in front of J6 or behind it; the two ties, and the pull test. [The ring](rules.md#the-ring-on-the-earth-wire) behind J6 gets its place on the earth wire, and both pins come out.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero), [The ring on the earth wire](rules.md#the-ring-on-the-earth-wire).

### Step 66

The lock switch is set. No tool is on and the arm has no power; the meter on its beeper, its tips on the two solder points SW on the block. [This picture](../pictures/lock-switch.png) shows where key and screw are; the block is left out there. Its gauges are the 8 mm hex key and one wide M3 washer, as under the camera yoke's screws. 1. The ring open, the key laid between one of its lever ends and the rest beside it, and the ring turned towards shut until it holds the key fast: now it stands a little before locked. No finger gets to the bridge past the block, so the 1.5 mm hex key is its handle: straight down in the head of the farther one of the switch's two small screws, 17 mm from the bridge's own. With it the bridge is slid outwards until the meter just beeps. Then its screw is tightened: the bridge slides between two walls of the flange, so the key need not keep it from turning. 2. As the screw may have dragged the bridge along: the ring opened, the key in again, the ring turned onto it. It has to beep. 3. The same with the washer laid beside the key, both between lever end and rest. It has to stay silent. If one of the two is wrong, the screw is loosened and all three are done again. The proof comes with the first tool, step 130: about one switch in twenty does not pass it, as they differ. That one is set again, or the spare one takes its place. Whoever takes the flange off sets the switch again.

### Step 67

The camera's plug goes onto its four wires only now, behind the last bore, by the pattern kept from its own cable. Our four, by the plug's pins: 1 and 4, the 5 V and its zero, red and black; 2 and 3, the data, white and orange. In the camera's own cable, by its data sheet, 1 is red, 2 white, 3 green and 4 black; where the pattern differs, the pattern counts. With no camera yet, tape over the ends.

### Step 68

The three wrist joints run once, one after the other, here on the bench, on the bench lead and the service lead, as at each one's first power. The bench lead's safety plug sits in J4's first socket all the while, its power plug in J4's first power socket for J4, and in J6's free one, its empty plug off meanwhile, for J5 and J6: J4 passes no 48 V on to them. The power is off whenever a plug changes over, and J5's two lugs behind J4 stay taped, each by itself, as they are live with J6's socket. Each joint goes slowly 10° one way, 20° back and 10° home, by hand on the jog buttons; J4 and J6 never further than these 10°. It passes if it turns evenly both ways, nothing knocks or scrapes, no wire is pulled, and the program shows no fault. The arm's own plugs for those come later, in the forearm. Leave J4 and J6 at their zeros, by the way they came and never round the other way, as neither has a stop, and J5 a quarter turn aside. Then the power off, and the proof that neither went round once. At J6 its zero pin goes in, and the ring behind it still looks up; the pin comes out again. J4's wires are held in front only, so a turn too many could sit nowhere but in the two thin cables from its second sockets, as all others still hang free behind it: these two plugs come out once, their wires are laid straight, clear of the others, and they go in again.

Mind: [Turning a joint](rules.md#turning-a-joint).
