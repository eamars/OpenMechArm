# The wrist

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model be235f100f5f1a576621921217707d12 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire strap on wrist bracket 1: holds J4's wires | 1 | Printed lying, no support. Three cable ties round its tongue hold the wires just where they come out of J4; the arch, 0.6 mm thin as J5 turns past it, only guides them |
| Wire clamp behind J4 | 1 | Printed lying on its long back edge, no support. An arm along J4 to a column on its axis, 22 behind it. Leaves with the wrist. Two cable ties |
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
| Bridge of the lock ring's switch, 26 x 15 x 1.5 | 1 | CNC from 1.5 mm sheet, 6061-T6, as machined |
| Small switch, 12.8 x 6.5 x 5.8 mm, with a lever whose bent end is round | 1 | bought |
| Contact block: round board Ø28 with eleven spring pins and the 120 Ω of the tool's CAN line | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M2 x 6 socket head cap screw | 2 |
| M3 x 6 socket head cap screw | 2 |
| M3 x 10 socket head cap screw, class 12.9 | 27 |
| M3 x 10 socket head cap screw | 11 |
| M3 x 20 socket head cap screw, class 12.9 | 24 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 14 |
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Bearing ball Ø8, bearing steel (GCr15), G20 or better | 3 |
| Spring pin 9 A, 7.3 mm over the board, 2.3 mm of stroke | 4 |
| Spring pin 9 A, 8.1 mm over the board, 2.3 mm of stroke | 1 |
| Power plug, two pins | 3 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Bench vice with jaws 100 mm wide, and soft jaws
- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Centring plug, thin, for bores of Ø10.8 then Ø11.0
- Zero pin Ø4 x 60, needle roller, bearing steel
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Grease with MoS2, small tube
- Washer M3, wide: 3.2 x 9 x 0.8 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [48 V, to J5](cables.md#48-v-to-j5) | 48 V | the forearm board (its socket "J5") | J5 (its first power socket) | 430 mm |
| [48 V, to J6](cables.md#48-v-to-j6) | 48 V | the forearm board (its socket "J6") | J6 (its first power socket) | 640 mm |
| [tool's 48 V, to the plug behind J6](cables.md#tools-48-v-to-the-plug-behind-j6) | tool's power | the forearm board (its socket "tool 48 V") | the plug behind J6 | 640 mm |
| [earth, to the wrist bracket 1](cables.md#earth-to-the-wrist-bracket-1) | earth | the earth lug on the forearm | the earth lug on wrist bracket 1 | 400 mm |
| [tool's CAN, to the plug behind J6](cables.md#tools-can-to-the-plug-behind-j6) | CAN | the forearm board (its socket "tool CAN") | the plug behind J6 | 650 mm |
| [zero of the tool's CAN, to the plug behind J6](cables.md#tools-can-to-the-plug-behind-j6) | CAN | the forearm board (white on "tool CAN") | the plug behind J6 | 650 mm |
| [tool present, to the plug behind J6](cables.md#tools-can-to-the-plug-behind-j6) | other | the forearm board (grey on "tool CAN") | the plug behind J6 | 660 mm |
| [wrist camera's USB](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 810 mm |
| [wrist camera's 5 V](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 790 mm |
| [48 V, to J4](cables.md#48-v-to-j4) | 48 V | the forearm board (its socket "J4") | J4 (its first power socket) | 140 mm |
| [CAN B, to J4](cables.md#can-b-to-j4) | CAN | the forearm board (its socket "wrist CAN") | J4 (its first CAN socket) | 150 mm |
| [CAN B, J4 to J5](cables.md#can-b-j4-to-j5) | CAN | J4 (its second CAN socket) | J5 (its first CAN socket) | 470 mm |
| [earth, to the wrist bracket 2](cables.md#earth-to-the-wrist-bracket-2) | earth | the earth lug on wrist bracket 1 | the earth lug on wrist bracket 2 | 360 mm |
| [CAN B, J5 to J6](cables.md#can-b-j5-to-j6) | CAN | J5 (its second CAN socket) | J6 (its first CAN socket) | 360 mm |
| [lock ring's switch](cables.md#lock-rings-switch) | other | the contact block ("SW") | the lock ring's switch | 90 mm |
| [tool's 48 V, on to the contact block](cables.md#tools-48-v-on-to-the-contact-block) | tool's power | the plug behind J6 | the contact block (blue on "+", white on "-") | 260 mm |
| [tool's CAN, on to the contact block](cables.md#tools-can-on-to-the-contact-block) | CAN | the plug behind J6 | the contact block (yellow on "H", green on "L") | 270 mm |
| [zero of the tool's CAN, on to the contact block](cables.md#tools-can-on-to-the-contact-block) | CAN | the plug behind J6 | the contact block (white on "Z") | 260 mm |
| [tool present, on to the contact block](cables.md#tools-can-on-to-the-contact-block) | other | the plug behind J6 | the contact block (grey on "P") | 270 mm |
| [earth, to the tool flange](cables.md#earth-to-the-tool-flange) | earth | the earth lug on wrist bracket 2 | the contact block (green on "E") | 280 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J4, laid out flat](strand-j4.png)

*The strand through J4: all of it is in at step 54.*

![The strand through J5, laid out flat](strand-j5.png)

*The strand through J5: all of it is in at step 60.*

### Step 51

The wrist is built on the bench, the end wall held upright in a vice by its edges. Which way up: round its middle are nine small holes, eight for screws and between two of them a ninth, for J4's zero pin. That one belongs in the upper half. The ledge on its straight edge stands out to the rear. J4 into it from the rear, its two power sockets in the lower half, on the side away from the ledge: the screws fit other ways too, and only this one is right. They go in from the front.

**Bag 51**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 51](51-the-wrist-is-built-on.png)

*Seen from the rear and the right.*

### Step 52

Wrist bracket 1 onto J4: it hides J4's screws. The thin centring plug goes through the bracket's middle hole into J4's bore while they are tightened, then it comes out. Now J4 to its zero, while all its sockets are still free: on the bench lead and the service lead, until the zero pin goes through end wall and bracket. Once it has been told its zero and shows it again, the pin goes back in, from the front, and stays there until the hold behind J4 is closed.

**Bag 52**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 52](52-wrist-bracket-1-onto-j4.png)

*Seen from the front and the right.*

### Step 53

- **48 V, to J5**, 48 V, drawn red: from the forearm board (its socket "J5") to J5 (its first power socket).
- **48 V, to J6**, 48 V, drawn red: from the forearm board (its socket "J6") to J6 (its first power socket), on through J5.
- **tool's 48 V, to the plug behind J6**, tool's power, drawn blue: from the forearm board (its socket "tool 48 V") to the plug behind J6, on through J5.
- **earth, to the wrist bracket 1**, earth, drawn green: from the earth lug on the forearm to the earth lug on wrist bracket 1.
- **tool's CAN, to the plug behind J6**, CAN, drawn yellow: from the forearm board (its socket "tool CAN") to the plug behind J6, on through J5.
- **tool present, to the plug behind J6**, other, drawn grey: from the forearm board to the plug behind J6, in one plug with **tool's CAN, to the plug behind J6**.
- **wrist camera's USB and 5 V**, USB, drawn orange: from the plug beside the forearm board to the camera, on through J5.

The wires through J4, all from the rear, their front ends first. Their rear ends are finished before: the power plugs, the small plugs and the camera's half of its latching plug, all for the forearm board or beside it, and the lug on the green wire. The front ends are bare or have their contacts on, and no housing. J5's and J6's 48 V look alike: a flag of tape at both ends of each. [The ring](rules.md#the-ring-on-the-earth-wire) for J4, still loose, goes onto the green wire first. Then the three thick pairs, the green one, the thin ones, and last the camera's four, whose Teflon sleeve stays inside the bore. The camera's wires go in even if no camera is planned, as later the whole wrist would have to be opened for them.

No power plug passes a bore: at J5 and J6 it is soldered on behind it.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore), [The ring on the earth wire](rules.md#the-ring-on-the-earth-wire).

![Step 53](53-the-wires-through-j4-all.png)

*Seen from the right.*

### Step 54

- **48 V, to J4**, 48 V, drawn red: from the forearm board (its socket "J4") to J4 (its first power socket).
- **CAN B, to J4**, CAN, drawn yellow: from the forearm board (its socket "wrist CAN") to J4 (its first CAN socket).
- **CAN B, J4 to J5**, CAN, drawn yellow: from J4 (its second CAN socket) to J5 (its first CAN socket).

J4's sockets, from behind. Its own CAN plug into the first CAN socket; into the second, beside it, the plug of the line that goes on to J5. That line's other end, with contacts only, goes through J4 with the rest. J4's power plug into the upper power socket, an empty one onto the lower, as its pins are live. The far ends of J4's own two cables, with their plugs for the forearm board, hang out behind.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Power plugs](rules.md#power-plugs).

![Step 54](54-j4-s-sockets-from-behind.png)

*Seen from the rear and the right.*

### Step 55

In this hold, 7 cables:

- **48 V, to J5**, 48 V, red
- **48 V, to J6**, 48 V, red
- **tool's 48 V, to the plug behind J6**, tool's power, blue
- **CAN B, J4 to J5**, CAN, yellow
- **earth, to the wrist bracket 1**, earth, green
- **tool's CAN, to the plug behind J6**, with it zero of the tool's CAN, to the plug behind J6 and tool present, to the plug behind J6, CAN, yellow
- **wrist camera's USB and 5 V**, USB, orange

Side by side there, from the lowest up; where two are named, the first lies on the plastic and the second on it:

1. **48 V, to J5**, the red wire
2. **48 V, to J5**, the black wire
3. **tool's 48 V, to the plug behind J6**, the blue wire
4. **tool's 48 V, to the plug behind J6**, the white wire
5. **wrist camera's 5 V**, **wrist camera's USB**
6. **tool's CAN, to the plug behind J6**
7. **CAN B, J4 to J5**, **zero of the tool's CAN, to the plug behind J6**
8. **earth, to the wrist bracket 1**, **tool present, to the plug behind J6**
9. **48 V, to J6**, the red wire
10. **48 V, to J6**, the black wire

The hold on wrist bracket 1, for all wires that came through J4. The printed strap, still in the hand: three ties through the notch under its tongue, open, the middle one's head to one side, the other two's to the other. The wires' front ends, before they get a plug, come out of the bracket's hole, over the tongue and through under the strap's arch; then the strap onto the bracket, two M3 x 10, without thread glue. On the tongue, right where they come round out of J4's bore, the wires lie side by side in one row, in the ten places of the list above: only so do all of them come under all three ties and through under the arch. The row has to stick out over the tongue on both sides, or the ties press on plastic and not on the wires. The three ties, their heads beside the row and not on it, as J5 passes 1 mm over the bands. The pull test, here above all: it is the joint that wears them most. J4's zero pin is still in.

The arch only guides the wires. Later a bent key, its short end in the screw, gets to the strap's two screws with J5 no more than 60° from its zero, and the strap comes off to the left.

**Bag 55**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 55](55-the-hold-on-wrist-bracket.png)

![Step 55, the wires](55-the-hold-on-wrist-bracket-wires.png)

*Seen from the front and the left.*

### Step 56

In the hold behind J4, 7 cables:

1. **wrist camera's USB and 5 V**, USB, orange
2. **tool's 48 V, to the plug behind J6**, tool's power, blue
3. **earth, to the wrist bracket 1**, earth, green
4. **48 V, to J6**, 48 V, red
5. **tool's CAN, to the plug behind J6**, with it zero of the tool's CAN, to the plug behind J6 and tool present, to the plug behind J6, CAN, yellow
6. **48 V, to J5**, 48 V, red
7. **CAN B, J4 to J5**, CAN, yellow

The hold behind J4: a printed arm that reaches back past the joint, with a column at its end. Two ties through the slots of the column first, open. Then the arm onto the end wall from behind, two M3 x 10, without thread glue. The column's groove is open upwards, and the wires go into it from above, in the order of the list above. Each has to come to it from the rear: also the loop from J4's second CAN socket, which turns round behind the column and in with the others. J4's own two cables pass this hold on the outside, and a third tie, through the two small slots in the column's side, holds the red and black one of them there. The wires run straight on into the bore, none wound round the others, and J4 has not turned since its pin went in. The two ties, and the pull test. Then the ring gets its place on the green wire behind J4, and only now the zero pin comes out: before J5 goes in, or its bracket would strike it.

**Bag 56**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero), [The ring on the earth wire](rules.md#the-ring-on-the-earth-wire).

![Step 56](56-the-hold-behind-j4-a.png)

![Step 56, the wires](56-the-hold-behind-j4-a-wires.png)

*Seen from the rear and the right.*

### Step 57

- **earth, to the wrist bracket 2**, earth, drawn green: from the earth lug on wrist bracket 1 to the earth lug on wrist bracket 2, on through J5.

Plugged in now, laid before:

- **earth, to the wrist bracket 1** into the earth lug on wrist bracket 1; its other end is at the earth lug on the forearm.

The earth's two lugs on wrist bracket 1, one on the other in a V, under one M3 x 10: that of the wire that came through J4, crimped on only now, and that of the wire that goes on through J5. That one keeps its other end bare. The screw goes into the thread that lies under the lug in the picture, right in line with the screw drawn there.

**Bag 57**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 57](57-the-earth-s-two-lugs.png)

*Seen from the right.*

### Step 58

J5 into wrist bracket 1 from outside, its power sockets towards J4, screws from inside the angle.

**Bag 58**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 58](58-j5-into-wrist-bracket-1.png)

*Seen from the front and the right.*

### Step 59

Wrist bracket 2 onto J5, screws from inside the angle, centred by the thin plug as before, then the plug out. Before any wire: the wires need the bore. J6 will lie over some of the screws. Now J5 to its zero, while all its sockets are still free: on the bench lead and the service lead, until the zero pin goes through both brackets.

**Bag 59**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 59](59-wrist-bracket-2-onto-j5.png)

*Seen from the front and the left.*

### Step 60

- **CAN B, J5 to J6**, CAN, drawn yellow: from J5 (its second CAN socket) to J6 (its first CAN socket), on through J5.

Plugged in now, laid before:

- **48 V, to J5** into J5 (its first power socket); its other end is at the forearm board.
- **CAN B, J4 to J5** into J5 (its first CAN socket); its other end is at J4.

J5's plugs. The ends that came through J4 for it are finished here: a 48 V plug is soldered onto its pair, as [Ends made at the arm](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) says, and the CAN pair goes into its 3-pin housing. The power plug into the first of the two power sockets, the lower one, an empty plug onto the other, as its pins are live. The CAN plug into the first CAN socket; from the second the line goes on to J6. All that goes on runs round behind the joint, first back past the place of the clamp, and through its bore: this new pair, J6's 48 V, the tool's and the camera's wires, and the green one from wrist bracket 1's lug. The next step lists them all, as it grips them. What ends at J5 itself passes that hold on the outside.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Power plugs](rules.md#power-plugs), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 60](60-j5-s-plugs-the-ends.png)

*Seen from the right.*

### Step 61

In the hold behind J5, 6 cables:

1. **tool's 48 V, to the plug behind J6**, tool's power, blue
2. **earth, to the wrist bracket 2**, earth, green
3. **tool's CAN, to the plug behind J6**, with it zero of the tool's CAN, to the plug behind J6 and tool present, to the plug behind J6, CAN, yellow
4. **wrist camera's USB and 5 V**, USB, orange
5. **48 V, to J6**, 48 V, red
6. **CAN B, J5 to J6**, CAN, yellow

The hold behind J5: the printed clamp beside the wires, two M3 x 10, without thread glue; the key for the lower one goes through the whole post. The wires into its groove from the open side, in the order of the list above, two ties through its two pairs of slots, where they turn into the bore, and the pull test there. One more tie for the power plug, where the picture shows it: round its wire and the bundle, before this reaches the clamp's groove.

**Bag 61**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Power plugs](rules.md#power-plugs).

![Step 61](61-the-hold-behind-j5-the.png)

![Step 61, the wires](61-the-hold-behind-j5-the-wires.png)

*Seen from the right.*

### Step 62

Flat on wrist bracket 2, under the strip of tape, 6 cables:

- **48 V, to J6**, 48 V, red
- **tool's 48 V, to the plug behind J6**, tool's power, blue
- **CAN B, J5 to J6**, CAN, yellow
- **earth, to the wrist bracket 2**, earth, green
- **tool's CAN, to the plug behind J6**, with it zero of the tool's CAN, to the plug behind J6 and tool present, to the plug behind J6, CAN, yellow
- **wrist camera's USB and 5 V**, USB, orange

All that came through J5 lies flat on wrist bracket 2, backwards out of J5's bore, side by side, a strip of tape over it, the ends hanging out behind. J6 then stands over these wires, clear of them, and its ring sits in the bracket's pocket: its power sockets away from the bracket's floor, in from the open side, its back 14 mm further behind than it will be, so that its output clears the plate, then forwards into the pocket. None of the wires may be caught between its ring and the pocket. Screws from the front.

J6 goes in before the strap behind it, which stands in its way. If J6 ever has to come out, that strap comes off first.

**Bag 62**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 62](62-all-that-came-through-j5.png)

![Step 62, the wires](62-all-that-came-through-j5-wires.png)

*Seen from the front and the left.*

### Step 63

In the cradle's groove, 6 cables:

1. **earth, to the wrist bracket 2**, earth, green
2. **CAN B, J5 to J6**, CAN, yellow
3. **wrist camera's USB and 5 V**, USB, orange
4. **tool's CAN, to the plug behind J6**, with it zero of the tool's CAN, to the plug behind J6 and tool present, to the plug behind J6, CAN, yellow
5. **tool's 48 V, to the plug behind J6**, tool's power, blue
6. **48 V, to J6**, 48 V, red

The hold behind J6: the printed wire cradle, one piece. At its front a strap with two ears goes over the flat wires, behind that is the cradle's groove, and a finger reaches forwards over both. Still in the hand it gets its three cable ties, open: one through each of the cradle's two slots, one into the notch under the finger. The tape off, and the strap down over the flat wires, two M3 x 10, without thread glue. In the cradle, where the wires are round again, its two ties stay open until the contact block's wires lie there too. Until then nothing grips them here, and J5 is not turned. The green wire goes through the groove with the others and hangs out behind until its lug is on.

This piece and its ties are never left out or moved: it holds the wires of J6's 48 V plug back from the gripper motor's socket, which that plug fits and which takes 28 V at most. Whoever cuts one of these ties later has the power off until new ones are closed and J6's plug sits in J6's own socket again. A key still reaches the strap's screws later, the upper one only when the tie at the finger is cut.

**Bag 63**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires).

![Step 63](63-the-hold-behind-j6-the.png)

![Step 63, the wires](63-the-hold-behind-j6-the-wires.png)

*Seen from the rear and the left.*

### Step 64


Plugged in now, laid before:

- **48 V, to J6** into J6 (its first power socket); its other end is at the forearm board.
- **CAN B, J5 to J6** into J6 (its first CAN socket); its other end is at J5.

J6's plugs. A 48 V plug is soldered onto its pair, as at J5, and goes into the first of J6's two power sockets, the lower one. Its wire lies beside the finger of the cradle, and the tie that waits in the notch closes round both: never round the wires below, which turn with J6. The CAN pair into its housing and into the first CAN socket; into the second the [plug that ends a CAN line](cables.md#plug-that-ends-a-can-line). Now the meter, before these joints get power together. From the three power plugs for the forearm board, which hang out behind J4, to the free power sockets of J4, J5 and J6, whose empty plugs come off for it: each pair goes to its own joint, plus to plus, minus to minus, and to no other. And between pins 1 and 2 of the 3-pin plug for that board 120 Ω: so the line passes all three. Then the empty plugs go on again, J6's now too. J6's bore stays free for the plug that centres the tool flange.

The 48 V wire is no longer than the page on cables says. Alone of all it never gets [length to spare](rules.md#30-mm-to-spare) at this end: its plug may reach 60 mm past the last tie at most, or it comes near the gripper motor's socket, which it fits.

Mind: [Power plugs](rules.md#power-plugs).

![Step 64](64-j6-s-plugs-a-48.png)

*Seen from the rear and the left.*

### Step 65

The tool mount, beside the arm. The six short rollers into the tool flange's three pockets, in epoxy. Before it sets, a loose Ø8 ball is pressed between each pair, one of the three that the tool plate gets later, so that they lie on the floor and against the pocket's sides, and stays there a day under a weight, greased so that it comes off again. The flange face down: three disc springs onto each of its three posts, a little grease on them: nine in all, each a shallow cone: the first with its wide rim away from the flange, the next the other way round, so that the two rims meet, the last like the first. The lock ring over the posts, its ramps up, greased. On each post a wide washer and an M3 x 10, thread glue on it, 1.2 N·m: washer and post are metal on metal, and the ring turns by hand and springs back when pressed.

**Bag 65**

- 3x M3 x 10: 1.2 N·m, thread glue on its end.

![Step 65](65-the-tool-mount-beside-the.png)

*Seen from the front and the right.*

### Step 66

The tool flange onto J6, eight screws, centred by the thin centring plug. Its back is wiped last of all, just where it meets J6: the lock ring that lies round there is greased. The plug out. J6 to its zero: the service lead in J6, the bench lead's power plug in J6's free power socket, whose empty one is off meanwhile. J6's own plug for the forearm board, behind J4, is live then: a strip of tape over it. When the zero pin goes through wrist bracket 2 and the flange, the power off and the empty plug back on. The pin stays in, or goes back in from the front once J6 has been told its zero, until the cradle's ties behind J6 are closed, in the step after the contact block. The lug's pocket beside the flange's middle stays empty: the earth goes to the contact block.

**Bag 66**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 66](66-the-tool-flange-onto-j6.png)

*Seen from the front and the right.*

### Step 67

- **lock ring's switch**, other, not drawn: from the contact block ("SW") to the lock ring's switch.

The switch that feels the lock ring, under its bridge. First, on the bench, its two short thin wires, soldered to the legs C and NO, which is the middle one, the iron at 300 °C and no longer than 3 seconds on a leg: on NC the arm would take an open ring for a shut one. The switch under the bridge, its lever towards the ring as in the picture, by two M2 x 6 through the switch's own holes, a small drop of thread glue on each. Then the bridge onto its shelf in the flange, the switch's lever towards the ring's bore, and its M3 x 10 through the slot, thread glue on it, but only so far that the bridge still slides out and in. The 0.45 N·m in the picture come in step 72. The switch goes in before the contact block, as its legs reach a little under that one's edge; and the block comes out before the switch does.

**Bag 67**

- 2x M2 x 6, the lock's switch under its bridge: 0.09 N·m, thread glue on its end.
- 1x M3 x 10: 0.45 N·m, thread glue on its end.

![Step 67](67-the-switch-that-feels-the.png)

*Seen from the front and the right.*

### Step 68

- **tool's 48 V, on to the contact block**, tool's power, drawn blue: from the plug behind J6 to the contact block (blue on "+", white on "-").
- **tool's CAN, on to the contact block**, CAN, drawn yellow: from the plug behind J6 to the contact block (yellow on "H", green on "L", white on "Z", grey on "P").
- **tool present, on to the contact block**, other, drawn grey: from the plug behind J6 to the contact block, in one plug with **tool's CAN, on to the contact block**.
- **earth, to the tool flange**, earth, drawn green: from the earth lug on wrist bracket 2 to the contact block (green on "E").

The contact block with its wires, on the bench beside the wrist: a bare board, whose five large pins are soldered in first, by hand, from the top, each flat on its collar: the four of 7.3 mm in two pairs, left and right, the longest one, 8.1 mm, alone into the large hole beside E, as the earth has to touch first. Then its seven wires, bared for 3 mm, bent into their holes from below and soldered on top, by the names printed on its underside: one wire for + and one for -, each into either of its two holes, as the board joins them, and the other hole stays empty; E for earth, H, L, Z for the zero of the tool's CAN line, P for 'tool present'. 1 and 2 stay empty. At their other ends the thin ones and the two thick ones get their contacts now, and no housing; the green one stays bare.

Mind: [Measuring a cable](rules.md#measuring-a-cable).

![Step 68](68-the-contact-block-with-its.png)

*Seen from below.*

### Step 69

Held here with the rest, 1 cable:

- **wrist camera's USB and 5 V**, USB, orange

Plugged in now, laid before:

- **lock ring's switch** into the contact block ("SW"); its other end is at the lock ring's switch.

The contact block onto the flange, its two holes marked SW beside the switch, and all wires through J6. First the wrist camera's four, forwards, their Teflon sleeve inside the bore. Then the block's seven wires, backwards, the two thick ones first, until the block stands up in front of the flange like an open lid, on the edge beside its row of small holes. Under the board the two thick wires lie outermost and the thin ones between them; into that hollow go the camera's four, or it all gets too thick for the 5 mm there. A cable tie through the board's two holes round all of them, its head on top: it is J6's hold. From the tie the camera's go back along the wall of the flange's middle to their slot, not straight across the bore, and nothing sharp may be left there. Then the block straight onto its two seats, the wires drawn back behind J6 meanwhile, an M3 x 6 through each ear, thread glue on its end only and none under the ears, which are the flange's earth, and never a longer one: an M3 x 10 comes out behind the metal and presses on J6. The pull test, at the camera's four above all: gripped they last thousands of turns there, loose a few hundred. The two ears are what earths the flange: measure from E to its bare metal, as at every lug. Last the switch's two wires, from its legs under the block and up into the two holes marked SW, not over the bridge, with enough slack that the bridge can slide 1.5 mm each way.

Its small spring pins last about 10,000 tool changes by their maker's figure; then the block is changed, with its wires, which are made ready on the bench. On the finished arm: no tool on it, the main switch off, the shell of the wrist's second half off. The plug behind J6 is parted, the block's contacts come out of its housing, and the block's green wire is cut at its lug. The cradle's two ties behind J6 and the block's own are cut, the switch's two wires taken off, the two screws out, and the block comes forward with its wires. The new one goes in as here and in the next step. The switch keeps its place and need not be set again.

**Bag 69**

- 2x M3 x 6: 0.45 N·m, thread glue on its end.

Mind: [At its zero](rules.md#at-its-zero), [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 69](69-the-contact-block-onto-the.png)

![Step 69, the wires](69-the-contact-block-onto-the-wires.png)

*Seen from the front.*

### Step 70

Into the cradle's groove, over the others, 3 cables:

1. **tool's 48 V, on to the contact block**, tool's power, blue
2. **tool's CAN, on to the contact block**, with it zero of the tool's CAN, on to the contact block and tool present, on to the contact block, CAN, yellow
3. **earth, to the tool flange**, earth, green

The hold behind J6 is closed, now that the block is in. [The ring](rules.md#the-ring-on-the-earth-wire) for J6, still loose, onto the green wire that came through J6. Then the block's seven wires into the cradle's groove, over those that wait there with open ties since step 63. It is J5's far hold and J6's near one, so both stand at their zeros: J6's pin is still in, J5's goes in once more, as a check. The wires are drawn back until none bulges in front of J6 or behind it; the two ties, and the pull test. The ring gets its place on that green wire behind J6, and both pins come out.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero), [The ring on the earth wire](rules.md#the-ring-on-the-earth-wire).

![Step 70](70-the-hold-behind-j6-is.png)

*Seen from the rear and the left.*

### Step 71


Plugged in now, laid before:

- **tool's 48 V, to the plug behind J6**, **tool's CAN, to the plug behind J6** and **tool present, to the plug behind J6** into the plug behind J6; their other ends are at the forearm board.
- **earth, to the wrist bracket 2** and **earth, to the tool flange** into the earth lug on wrist bracket 2; their other ends are at the earth lug on wrist bracket 1 and the contact block.
- **tool's 48 V, on to the contact block**, **tool's CAN, on to the contact block** and **tool present, on to the contact block** into the plug behind J6; their other ends are at the contact block.

Behind J6 the last ends of the wrist. The tool's wires that came through J5 go into one half of the latching plug with 6 pins, the block's into the other, each wire into the pin that [the page on cables](cables.md) gives, and the two halves are joined. The green wire from J5 and the one from J6 come back beside the cradle, the first in a loop as long as the strand drawn above says for it. Each gets its lug, and both go under one M3 x 10 onto wrist bracket 2, one on the other in a V. Its screw goes into the thread that lies under the lug in the picture, right in line with the screw drawn there, in the bracket and not in J6. The two wires lie flat against the bracket and leave its small round hole beside them free: through that J4's zero pin is reached later. Now the meter, from the contact block's pins to the plugs behind J4: + and - to the two of the tool's power plug, H, L, Z and P to pins 1, 2, 3 and 5 of the plug with 5 pins, and E to the lug that goes to the forearm. Each beeps to its own and to no other. Last a cable tie round the plug and the tool's wires that pass under it: round the block's half, as the other has the latch's lever, its head on top or on the side away from J6, as on J6's side the block's wires turn past it.

**Bag 71**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 71](71-behind-j6-the-last-ends.png)

*Seen from the rear and the left.*

### Step 72

The lock switch is set. No tool is on and the arm has no power; the meter on its beeper, its tips on the two solder points SW on the block. [This picture](../pictures/lock-switch.png) shows where key and screw are; the block is left out there. Its gauges are the 8 mm hex key and one wide M3 washer, as under the lock ring's stops. 1. The ring open, the key laid between one of its lever ends and the rest beside it, and the ring turned towards shut until it holds the key fast: now it stands a little before locked. No finger gets to the bridge past the block, so the 1.5 mm hex key is its handle: straight down in the head of the farther one of the switch's two small screws, 17 mm from the bridge's own. With it the bridge is slid outwards until the meter just beeps. Then its screw is tightened: the bridge slides between two walls of the flange, so the key need not keep it from turning. 2. As the screw may have dragged the bridge along: the ring opened, the key in again, the ring turned onto it. It has to beep. 3. The same with the washer laid beside the key, both between lever end and rest. It has to stay silent. If one of the two is wrong, the screw is loosened and all three are done again. The proof comes with the first tool, step 133: about one switch in twenty does not pass it, as they differ. That one is set again, or the spare one takes its place. Whoever takes the flange off sets the switch again.

### Step 73

The camera's plug goes onto its four wires only now, behind the last bore, by the pattern kept from its own cable. Our four, by the plug's pins: 1 and 4, the 5 V and its zero, red and black; 2 and 3, the data, white and orange. In the cable of the bench's cameras, by its data sheet, 1 is red, 2 white, 3 green and 4 black; where the pattern differs, the pattern counts. With no camera yet, tape over the ends.

### Step 74

The three wrist joints run once, one after the other, here on the bench, on the bench lead and the service lead, as at each one's first power. The bench lead's power plug goes into the second power socket of the joint that runs, its empty plug off meanwhile. The power is off whenever a plug changes over, and that joint's own plug for the forearm board, behind J4, is live meanwhile: a strip of tape over it. Each joint goes slowly 10° one way, 20° back and 10° home, by hand on the jog buttons; J4 and J6 never further than these 10°. It passes if it turns evenly both ways, nothing knocks or scrapes, no wire is pulled, and the program shows no fault. The arm's own plugs for those come later, in the forearm. Leave J4 and J6 at their zeros, by the way they came and never round the other way, as neither has a stop, and J5 a quarter turn aside. Then the power off, and the proof that neither went round once. At J4 and at J6 the zero pin goes in, and the ring behind it still looks up; the pin comes out again.

Mind: [Turning a joint](rules.md#turning-a-joint).
