# The wrist

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire strap on wrist bracket 1: holds J4's wires | 1 | Printed lying, no support. Two cable ties round its tongue hold the wires just where they come out of J4; the arch, 0.6 mm thin as J5 turns past it, only guides them |
| Wire clamp behind J5 | 1 | Printed lying on its side, no support. Two cable ties. The lower screw's key goes through its whole length |
| Wire cradle between J5 and J6 | 1 | Printed standing on its two ears, no support. Two cable ties |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Forearm end wall | 1 | CNC, 6061-T651, as machined |
| Joint motor, 70 mm, gear ratio 101, with brake | 3 | bought |
| Wrist bracket 1 | 1 | CNC, 6061-T651, as machined |
| Wrist bracket 2 | 1 | CNC, 6061-T651, as machined |
| Tool flange, Ø82 x 14: the arm's half of the quick tool mount | 1 | CNC, 6061-T651, as machined |
| Lock ring of the quick tool mount, Ø84 with two levers, 3 thick | 1 | from 3 mm plate, C45 steel (45#), blackened. Ramps and seats milled; outline and openings milled or cut by laser or water jet, as the shop likes |
| Bearing roller Ø6 x 10, flat ends, bearing steel (GCr15), HRC 58 or more | 6 | bought |
| Disc spring 12.5 x 6.2 x 0.35 mm, 0.8 high, spring steel | 3 | bought |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 3 | bought |
| Small switch, 12.8 x 6.5 x 5.8 mm, with a lever whose bent end is round | 1 | bought |
| Contact block: round board Ø28 with eleven spring pins and the 120 Ω of the tool's CAN line | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 2 |
| M3 x 10 socket head cap screw, class 12.9 | 27 |
| M3 x 10 socket head cap screw | 8 |
| M3 x 20 socket head cap screw, class 12.9 | 24 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 11 |
| Plug housing GH 1.25, 4 pins | 1 |
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Power plug, two pins | 2 |

## Tools

- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Centring plug with two ends, for bores of Ø13.0 then Ø13.5, and of Ø10.8 then Ø11.0
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [48 V, to J5](cables.md#48-v-to-j5) | 48 V | the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") | J5 (its first power socket) | 540 mm |
| [24 V, to the tool](cables.md#24-v-to-the-tool) | 24 V | the forearm board (its socket "tool 24 V") | the contact block (blue on "+", white on "-") | 810 mm |
| [CAN, to the tool](cables.md#can-to-the-tool) | CAN | the forearm board (its socket "tool") | the contact block (yellow on "H", green on "L") | 810 mm |
| [zero of the tool's CAN](cables.md#can-to-the-tool) | CAN | the forearm board (white on "tool") | the contact block (white on "Z") | 810 mm |
| [tool present](cables.md#can-to-the-tool) | other | the forearm board (grey on "tool") | the contact block (grey on "P") | 810 mm |
| [earth, to the wrist bracket 1](cables.md#earth-to-the-wrist-bracket-1) | earth | the earth lug on the forearm | the earth lug on the wrist bracket 1 | 530 mm |
| [wrist camera's USB](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 940 mm |
| [wrist camera's 5 V](cables.md#wrist-cameras-usb-and-5-v) | USB | the plug beside the forearm board | the camera | 940 mm |
| [wrist camera's trigger](cables.md#wrist-cameras-trigger) | trigger | the forearm board (its socket "camera") | the camera | 970 mm |
| [CAN B, J4 to J5](cables.md#can-b-j4-to-j5) | CAN | J4 (its second CAN socket) | J5 (its first CAN socket) | 510 mm |
| [safety line, J4 to J5](cables.md#safety-line-j4-to-j5) | safety line | J4 (its second safety socket) | J5 (its first safety socket) | 500 mm |
| [earth, to the wrist bracket 2](cables.md#earth-to-the-wrist-bracket-2) | earth | the earth lug on the wrist bracket 1 | the earth lug on the wrist bracket 2 | 370 mm |
| [J5's CAN reference](cables.md#j5s-can-reference) | CAN reference | J5 (its first CAN socket) | the earth lug on the wrist bracket 1 | 170 mm |
| [48 V, J5 to J6](cables.md#48-v-j5-to-j6) | 48 V | J5 (its second power socket) | J6 (its first power socket) | 360 mm |
| [CAN B, J5 to J6](cables.md#can-b-j5-to-j6) | CAN | J5 (its second CAN socket) | J6 (its first CAN socket) | 370 mm |
| [safety line, J5 to J6](cables.md#safety-line-j5-to-j6) | safety line | J5 (its second safety socket) | J6 (its first safety socket) | 370 mm |
| [earth, to the tool flange](cables.md#earth-to-the-tool-flange) | earth | the earth lug on the wrist bracket 2 | the contact block (green on "E") | 280 mm |
| [J6's CAN reference](cables.md#j6s-can-reference) | CAN reference | J6 (its first CAN socket) | the earth lug on the wrist bracket 2 | 150 mm |
| [lock ring's switch](cables.md#lock-rings-switch) | other | the contact block ("SW") | lock ring's switch | measured in place |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 46

The wrist is built on the bench, the end wall held in a vice by its edges. J4 into it from behind, its power sockets on the open side, away from the forearm, screws from the front.

**Bag 46**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 46](46-the-wrist-is-built-on.png)

*Seen from the rear and the right.*

### Step 47

Wrist bracket 1 onto J4, centred by the same end of the plug while its screws are tightened, as every part on a wrist joint: it hides J4's screws.

**Bag 47**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 47](47-wrist-bracket-1-onto-j4.png)

*Seen from the front and the right.*

### Step 48

- **48 V, to J5**, 48 V, drawn red: from the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") to J5 (its first power socket).
- **24 V, to the tool**, 24 V, drawn blue: from the forearm board (its socket "tool 24 V") to the contact block (blue on "+", white on "-"), on through J5.
- **CAN, to the tool**, CAN, drawn yellow: from the forearm board (its socket "tool") to the contact block (yellow on "H", green on "L", white on "Z", grey on "P"), on through J5.
- **earth, to the wrist bracket 1**, earth, drawn green: from the earth lug on the forearm to the earth lug on the wrist bracket 1.

The wires for J5, J6 and the tool through J4. From the front, their bare ends first towards the forearm: the tool's. From behind, as their other end stays on the forearm: J5's 48 V, a pair of its own with its two ring lugs already on, each lug taped by itself, and the earth that goes on from the forearm's lug.

A power plug does not pass a bore: it is soldered on behind it.

Mind: [Measuring a cable](rules.md#measuring-a-cable).

![Step 48](48-the-wires-for-j5-j6.png)

*Seen from the right.*

### Step 49

- **wrist camera's USB and 5 V**, USB, drawn orange: from the plug beside the forearm board to the camera, on through J5.
- **wrist camera's trigger**, trigger, drawn brown: from the forearm board (its socket "camera") to the camera, on through J5.

The wrist camera's wires through J4, from the front too: its four thin wires and the trigger's pair. They go in even if no camera is planned, as later the whole wrist would have to be opened for them.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 49](49-the-wrist-camera-s-wires.png)

*Seen from the right.*

### Step 50

- **CAN B, J4 to J5**, CAN, drawn yellow: from J4 (its second CAN socket) to J5 (its first CAN socket).
- **safety line, J4 to J5**, safety line, drawn purple: from J4 (its second safety socket) to J5 (its first safety socket).

CAN B and the safety line go on to J5 from plugs in J4's second sockets, through J4 from behind. These thin ones hang in loops behind J4, as long as the wire list makes them, for their way round into the clamp on the forearm. J4's second power socket gets an empty plug, as its pins are live.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 50](50-can-b-and-the-safety.png)

*Seen from the rear and the right.*

### Step 51

The hold on wrist bracket 1. The printed strap, still in the hand: three ties through the notch under its tongue, open, the middle one's head to one side, the other two's to the other. The wires' front ends, before they get a plug, come out of the bracket's hole, over the tongue and through under the strap's arch; then the strap onto the bracket, two M3 x 10, without thread glue. On the tongue, right where they come round out of J4's bore, the wires lie side by side in one row, the thick ones in the middle, the thin ones at both edges, two high if the row then still goes through under the arch, three high at the most, as the ties grip them less the higher they lie. The row has to stick out over the tongue on both sides, or the ties press on plastic and not on the wires. The three ties, their heads beside the row and not on it, as J5 passes 1 mm over the bands. The pull test, here above all: it is the joint that wears them most.

The arch only guides the wires. Later a key gets to the strap's two screws only with the cradle on wrist bracket 2 taken off: to one with J5 turned 70° or more to one side, to the other with J5 turned to the other side.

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

The earth lug onto wrist bracket 1. Its three wires are in its sleeve already.

**Bag 52**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 52](52-the-earth-lug-onto-wrist.png)

*Seen from the right.*

### Step 53

J5 into wrist bracket 1 from outside, its power sockets towards J4, screws from inside the angle.

**Bag 53**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 53](53-j5-into-wrist-bracket-1.png)

*Seen from the front and the right.*

### Step 54

Wrist bracket 2 onto J5, centred by the plug, screws from inside the angle, then the plug out. Before any wire: the wires need the bore. J6 will lie over some of the screws.

**Bag 54**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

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

J5's plugs, those that arrive into its first sockets, those that go on into its second ones. The wires go round behind the joint and through its bore, those from its second plugs too, first back past the place of the clamp.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Power plugs](rules.md#power-plugs), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 55](55-j5-s-plugs-those-that.png)

*Seen from the right.*

### Step 56

The hold behind J5: the printed clamp beside the wires, two M3 x 10, without thread glue; the key for the lower one goes through the whole post. The wires into it from its open side, two ties where they turn into the bore, and the pull test there. Two more ties for the power plugs: one round the wires of both, one round the first one's wire and the bundle, before this reaches the clamp's groove.

**Bag 56**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Power plugs](rules.md#power-plugs).

![Step 56](56-the-hold-behind-j5-the.png)

*Seen from the right.*

### Step 57

The wires flat on wrist bracket 2, backwards out of J5's bore, side by side, a strip of tape over them, their ends hanging out behind. Over them J6 into the bracket, its power sockets away from the bracket's floor: in from the open side, its back 14 mm further behind than it will be, so that its output clears the plate, then forwards into the pocket. No wire may lie under it. Screws from the front.

J6 goes in before the strap behind it, which stands in its way. If J6 ever has to come out, that strap comes off first.

**Bag 57**

- 8x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 57](57-the-wires-flat-on-wrist.png)

*Seen from the front and the left.*

### Step 58

- **earth, to the tool flange**, earth, drawn green: from the earth lug on the wrist bracket 2 to the contact block (green on "E"), on through J6.
- **J6's CAN reference**, CAN reference, drawn black: from J6 (its first CAN socket) to the earth lug on the wrist bracket 2.

Plugged in now, laid before:

- **earth, to the wrist bracket 2** into the earth lug on the wrist bracket 2; its other end is at the earth lug on the wrist bracket 1.

The earth lug onto wrist bracket 2, before the strap goes on. Its first wire will leave the bundle above the cradle and come back down behind it; the one that goes on joins the wires where they lie flat, and goes through the cradle with them. Both lie flat against the bracket, clear of the hole for J4's zero pin.

**Bag 58**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 58](58-the-earth-lug-onto-wrist.png)

*Seen from the rear and the left.*

### Step 59

The hold behind J6: the strap, one printed piece with the cradle behind it and a finger that reaches forwards over them. Still in the hand it gets its three cable ties, open: one through each of the cradle's two slots, one into the notch under the finger. The tape off, and the strap down over the flat wires, two M3 x 10, without thread glue. In the cradle, where the wires are round again, its two ties and the pull test: here J5's turning ends and J6's begins.

This piece and its ties are never left out or moved: it holds the wires of J6's 48 V plug back from the gripper motor's socket, which that plug fits and which takes 28 V at most. A key still reaches the strap's screws later, the upper one only when the tie at the finger is cut.

**Bag 59**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 59](59-the-hold-behind-j6-the.png)

*Seen from the rear and the left.*

### Step 60


Plugged in now, laid before:

- **48 V, J5 to J6** into J6 (its first power socket); its other end is at J5.
- **CAN B, J5 to J6** into J6 (its first CAN socket); its other end is at J5.
- **safety line, J5 to J6** into J6 (its first safety socket); its other end is at J5.
- **J6's CAN reference** into J6 (its first CAN socket); its other end is at the earth lug on the wrist bracket 2.

J6's plugs, with an empty one over the free power socket. The power plug's wire goes beside the finger of the cradle, and the tie that waits in the notch closes round both: never round the wires below, which turn with J6. Into its free CAN socket a plug with a resistor of 120 Ω and, beside it, a fuse of 0.125 A, both under one shrink tube: this CAN line ends here. The safety line ends here too: an empty 4-pin plug into its second socket. J6's bore stays free for the plug that centres the tool flange.

The 48 V wire is cut no longer than the wire list says: past the strap it may have 30 mm to spare at most, or its plug reaches the gripper motor's socket.

Mind: [Power plugs](rules.md#power-plugs).

![Step 60](60-j6-s-plugs-with-an.png)

*Seen from the rear and the left.*

### Step 61

The tool mount, beside the arm. The six short rollers into the tool flange's three pockets, in epoxy. Before it sets, a loose Ø8 ball is pressed between each pair, so that they lie on the floor and against the pocket's sides, and stays there a day under a weight, greased so that it comes off again. The flange face down: three disc springs onto each of its three posts, a little grease on them: the first with its wide rim away from the flange, the next the other way round, the last like the first. The lock ring over the posts, its ramps up, greased. On each post a wide washer and an M3 x 10, thread glue on it, 1.2 N·m: washer and post are metal on metal, and the ring turns by hand and springs back when pressed.

**Bag 61**

- 3x M3 x 10: 1.2 N·m, thread glue on its end.

![Step 61](61-the-tool-mount-beside-the.png)

*Seen from the front and the right.*

### Step 62

- **lock ring's switch**, other, drawn grey: from the contact block ("SW") to lock ring's switch.

The tool flange onto J6, centred by the plug: eight screws. Its back is wiped last of all, as the lock ring on its front is greased. The plug out, the wires through J6 and flat into the flange's middle. The earth wire gets no lug here, it goes to the contact block with the others: the lug's pocket beside the middle stays empty. Two short thin wires soldered onto the lock switch, to its legs C and NO, which is the middle one: on NC the arm would take an open ring for a shut one. The switch into its pocket. It is set with the ring shut: moved outwards until it clicks, then 0.3 mm more. It has to click back before the ring has opened by 5 degrees. The meter between its two wires tells: with the ring shut it beeps, with the ring open it must not.

**Bag 62**

- 8x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 62](62-the-tool-flange-onto-j6.png)

*Seen from the front and the right.*

### Step 63


Plugged in now, laid before:

- **24 V, to the tool** into the contact block (blue on "+", white on "-"); its other end is at the forearm board.
- **CAN, to the tool** into the contact block (yellow on "H", green on "L", white on "Z", grey on "P"); its other end is at the forearm board.
- **earth, to the tool flange** into the contact block (green on "E"); its other end is at the earth lug on the wrist bracket 2.
- **lock ring's switch** into the contact block ("SW"); its other end is at lock ring's switch.

The wires up into the contact block, a bare board. Its five large pins are soldered in before, by hand, from the top, each flat on its collar. The arm's wires are pulled 40 mm forward through the wrist, bared for 3 mm, bent up into their holes from below and soldered on top, by the names printed there: one wire for + and one for -, each into either of its two holes, as the board joins them, and the other hole stays empty; E for earth, H, L, Z for the zero of the tool's CAN line, P for 'tool present'. 1 and 2 stay empty. Under the board the two 24 V wires lie outermost and the thin ones between them; into that hollow go the wrist camera's six thin wires, its four and the trigger's pair, or it all gets too thick for the 5 mm there. Behind J4 their ends are level with the tool's, so that enough is left in front to reach the camera. A cable tie through the board's two holes round all of them, its head on top: it is J6's hold. The wires pulled back. From the tie the camera's go back along the wall of the flange's middle to their slot, not straight across the bore, and nothing sharp may be left there; then the block straight onto its two seats, an M3 x 6 through each ear, thread glue on its end only and none under the ears, which are the flange's earth, and never a longer one: an M3 x 10 comes out behind the metal and presses on J6. The pull test, at the camera's six above all: gripped they last thousands of turns there, loose a few hundred. The two ears are what earths the flange: measure from E to its bare metal, as at every lug. Last, over the board's edge from above, the switch's two wires into SW..

**Bag 63**

- 2x M3 x 6: 0.45 N·m, thread glue on its end.

Mind: [At its zero](rules.md#at-its-zero).

![Step 63](63-the-wires-up-into-the.png)

*Seen from the front.*

### Step 64

The camera's plug goes onto its four wires only now, behind the last bore, by the pattern kept from its own cable. Our four, by the plug's pins: 1 and 4, the 5 V and its zero, red and black; 2 and 3, the data, white and orange. In the camera's own cable, by its data sheet, 1 is red, 2 white, 3 green and 4 black; where the pattern differs, the pattern counts. With no camera yet, tape over the ends.

### Step 65

The three wrist joints run once, one after the other, here on the bench, on the bench lead. Its safety plug sits in J4's first socket all the while. Its power plug goes into J4's first power socket for J4 alone; J5 and J6 get theirs from the other end, as J4 passes none on to them: power off, the plug over into J6's free power socket, whose empty one is off meanwhile, power on. Then J5's two lugs behind J4 are live, so each stays taped by itself. Before all this the meter from those two lugs through to J6's free power socket: plus to plus, minus to minus; and 120 Ω between pins 1 and 2 of J4's first CAN socket, which is J6's resistor: so the line passes all three. The arm's own plugs for those come later, in the forearm. Leave J4 and J6 at their zeros and J5 a quarter turn aside.
