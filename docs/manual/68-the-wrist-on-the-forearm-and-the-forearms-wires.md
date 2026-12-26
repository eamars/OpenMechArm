# The wrist on the forearm, and the forearm's wires

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Hexagonal standoff M3, 30 mm long, a stud 6 long at one end, thread at the other | 4 | bought |
| Forearm board: processor, tool switch, three fuses, 5 V, motion sensor, lights | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 4 |
| M3 x 10 socket head cap screw | 5 |
| M3 x 20 socket head cap screw, class 12.9 | 6 |
| M4 x 6 socket head cap screw | 2 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 3 |
| Blade fuse MINI, 10 A, 58 V | 1 |
| Blade fuse MINI, 7.5 A, 58 V | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Zero pin Ø4 x 60, needle roller, bearing steel
- Crimping tool for JST GH contacts, 26 to 30 AWG
- Crimping tool for 4.2 mm power contacts (Mini-Fit Jr, 5556), 18 to 24 AWG
- Open spanner 5.5 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [trunk, J3 to the forearm](cables.md#trunk-j3-to-the-forearm) | 48 V | the T board at J3 (red on "+", black on "-") | the forearm board (red on "+ trunk", black on "- trunk") | 400 mm |
| [CAN C, J3 to the forearm](cables.md#can-c-j3-to-the-forearm) | CAN | the T board at J3 (its socket "CAN on") | the forearm board (its socket "CAN C") | 460 mm |
| [safety line, J3 to J4](cables.md#safety-line-j3-to-j4) | safety line | J3 (its second safety socket) | J4 (its first safety socket) | 370 mm |
| [earth, to the forearm](cables.md#earth-to-the-forearm) | earth | the earth lug on the upper arm | the earth lug on the forearm | 650 mm |
| [48 V, to J4](cables.md#48-v-to-j4) | 48 V | the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") | J4 (its first power socket) | 80 mm |
| [J4's CAN reference](cables.md#j4s-can-reference) | CAN reference | J4 (its first CAN socket) | the earth lug on the forearm | 160 mm |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 68

First the converter's four screws once more, before wires lie over them, as the heat pad has settled since, which takes an hour at least: one at a time out, thread glue on it, back in to the same torque as then, 0.45 N·m, crosswise, the other three holding meanwhile. Then the wrist onto the forearm as one piece: its wires over the bar first, then the wall's tongue between the fork's two sides, where it carries the wrist, and six screws, thread glue on them, 2 N·m. Prop the forearm from below while pushing. With J5 a quarter turn aside a driver with a 100 mm bit reaches three of them. For the other three J5 is driven to the other side, the bench lead still on as for J5 before, in J6's power socket, and J5's two lugs still taped. The prop stays until all six are in. Then the power off, the lead out, the empty plug back onto J6. A dummy joint is turned by hand.

**Bag 68**

- 6x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Turning a joint](rules.md#turning-a-joint).

![Step 68](68-first-the-converter-s-four.png)

*Seen from the front and the right.*

### Step 69

- **trunk, J3 to the forearm**, 48 V, drawn red: from the T board at J3 (red on "+", black on "-") to the forearm board (red on "+ trunk", black on "- trunk").
- **CAN C, J3 to the forearm**, CAN, drawn yellow: from the T board at J3 (its socket "CAN on") to the forearm board (its socket "CAN C").
- **safety line, J3 to J4**, safety line, drawn purple: from J3 (its second safety socket) to J4 (its first safety socket).
- **earth, to the forearm**, earth, drawn green: from the earth lug on the upper arm to the earth lug on the forearm.

The wires through the elbow and over the bar towards J4. Until now none could go through it, as the plug that centres the forearm was in its bore. The four above go in from the forearm's side, their ends for the upper arm first, as those have no housing yet; there they hang free until the elbow joint gets its plugs. CAN B and the wrist camera's four thin wires, which the picture does not show, have come all the way from the base and hang out of the shoulder joint: they go in from the upper arm's side, their front ends first.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 69](69-the-wires-through-the-elbow.png)

*Seen from the right.*

### Step 70

- **48 V, to J4**, 48 V, drawn red: from the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") to J4 (its first power socket).
- **J4's CAN reference**, CAN reference, drawn black: from J4 (its first CAN socket) to the earth lug on the forearm.

Plugged in now, laid before:

- **CAN B, to J4** into J4 (its first CAN socket); its other end is at the control board.
- **earth, to the wrist bracket 1** into the earth lug on the forearm; its other end is at the earth lug on the wrist bracket 1.
- **safety line, J3 to J4** into J4 (its first safety socket); its other end is at J3.
- **earth, to the forearm** into the earth lug on the forearm; its other end is at the earth lug on the upper arm.

J4's first sockets, and the earth lug with its wires onto its screw. J4's own 48 V hangs out towards J4 until the forearm board is on.

**Bag 70**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [An earth lug](rules.md#an-earth-lug), [Power plugs](rules.md#power-plugs).

![Step 70](70-j4-s-first-sockets-and.png)

*Seen from the right.*

### Step 71

In the hold at the elbow's end, 6 cables:

- **trunk, J3 to the forearm**, 48 V, red
- **CAN C, J3 to the forearm**, CAN, yellow
- **safety line, J3 to J4**, safety line, purple
- **earth, to the forearm**, earth, green
- **CAN B, to J4**, CAN, yellow
- **wrist camera's USB and 5 V, to the forearm**, USB, orange

In the hold at J4's end, 8 cables:

- **48 V, to J5**, 48 V, red
- **24 V, to the tool**, 24 V, blue
- **CAN B, J4 to J5**, CAN, yellow
- **safety line, J4 to J5**, safety line, purple
- **earth, to the wrist bracket 1**, earth, green
- **CAN, to the tool**, CAN, yellow
- **wrist camera's USB and 5 V**, USB, orange
- **wrist camera's trigger**, trigger, brown

The holds on the forearm, one at each end of the printed clamp. Into the groove at the elbow's end goes what comes out of the elbow. Into the one at the end of its long arm goes what comes out of J4, one by one from its open side, and each has to come to it from the elbow's side: the earth from the lug goes under the converter and up between it and the clamp; the thin loops from J4's second plugs turn round in front of the clamp; J5's 48 V, the tool's and the trigger's come down from where the board's upper edge will be. Two ties at each end, and the pull test at both. At J4's end they are the two that wait in their slots; their heads end low beside the groove, as the forearm board comes close there. The outer half of the thin loops stays outside the ties and is laid along the clamp afterwards, where the board's back holds it. J3 stands at its zero for the first hold, J4 for the second.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 71](71-the-holds-on-the-forearm.png)

*Seen from the right.*

### Step 72


Plugged in now, laid before:

- **wrist camera's USB and 5 V, to the forearm** into the plug beside the forearm board; its other end is at its plug behind the base.
- **wrist camera's USB and 5 V** into the plug beside the forearm board; its other end is at the camera.

The last plugs on the forearm. The wrist camera's four thin wires from the base get their plug here, behind the last bore on their way, beside the forearm board and never on it; the four that go on to the camera begin there with the other half. Without a camera the two stay apart. The camera's trigger and the tool's line get plugs for the board, and so do the tool's 24 V: behind that plug each of the two wires forks into two contacts, soldered, under shrink tube. The housings and contacts are those in the lists of [these cables](cables.md). Then the meter from each contact of the contact block, at the wrist's other end, to its pin: in the plug with 4 pins 1 and 2 are +, 3 and 4 -; in the one with 5 pins 1 is H, 2 L, 3 Z, 5 P, and 4 stays empty.

The board will hide all this, and its wires come round its edges from behind. So until it is on they hang out: upwards the trunk, CAN C, the tool's, the trigger's and J5's 48 V; downwards the converter's and the sensors'; towards J4 its own 48 V.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

![Step 72](72-the-last-plugs-on-the.png)

*Seen from the right.*

### Step 73

The forearm board over all of it. Its four standoffs into the bar, thread glue on their studs; the board onto them with four M3 x 10, each standoff held with the 5.5 mm spanner meanwhile, so that it does not turn in the bar. The wires come round its edges from behind.

**Bag 73**

- 4x M3 x 6, ring lugs onto the terminals of the forearm board, for step 75: 0.45 N·m, thread glue on its end.
- 4x M3 x 10, forearm board onto its standoffs: 0.45 N·m, thread glue on its end.
- 2x M4 x 6, the trunk's ring lugs onto the forearm board, for step 74: 0.7 N·m, thread glue on its end.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 73](73-the-forearm-board-over-all.png)

*Seen from the right.*

### Step 74


Plugged in now, laid before:

- **24 V, to the tool** into the forearm board (its socket "tool 24 V"); its other end is at the contact block.
- **CAN, to the tool** into the forearm board (its socket "tool"); its other end is at the contact block.
- **wrist camera's trigger** into the forearm board (its socket "camera"); its other end is at the camera.
- **trunk, J3 to the forearm** into the forearm board (red on "+ trunk", black on "- trunk"); its other end is at the T board at J3.
- **CAN C, J3 to the forearm** into the forearm board (its socket "CAN C"); its other end is at the T board at J3.

What comes round the forearm board's upper edge, in the board's own order from the elbow towards the wrist: 5 pins, the tool's line; 2 pins, the camera's trigger; the power plug with 4 pins, 24 V to the tool; 3 pins, CAN C; the trunk's two lugs, minus, then plus. The lugs carry 48 V: they are M4, the only ones on the arm, so that no other wire's lug fits there. Each under an M4 x 6 with thread glue, never a longer one, flat on the board, its sleeve outwards.

**From bag 73:** 2x M4 x 6: 0.7 N·m, thread glue on its end.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 74](74-what-comes-round-the-forearm.png)

*Seen from the right.*

### Step 75


Plugged in now, laid before:

- **48 V, to the converter** into the forearm board (red on "+ converter", black on "- converter"); its other end is at the converter board.
- **24 V, from the converter** into the forearm board (its socket "converter 24 V"); its other end is at the converter board.
- **sensors and fan, forearm** into the forearm board (its socket "fan, heat"); its other end is at the two temperature sensors.
- **48 V, to J5** into the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs"); its other end is at J5.
- **48 V, to J4** into the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs"); its other end is at J4.

What comes round its lower edge, from the elbow towards the wrist: 6 pins, the sensors and the fan; the power plug with 6 pins, 24 V from the converter; the socket with 4 smaller pins stays empty, it is for the lights, which come with the skin; the converter's two lugs, minus, then plus. Then, towards J4, the wrist's two screws, plus below, minus above, two lugs under each, back to back: J4's with its sleeve towards J4, J5's with its sleeve towards the elbow. J5's pair comes over the upper edge with the tool's wires and down over the board's face; the tape comes off its lugs only now. An M3 x 6 with thread glue on every lug, never a longer one, the sleeves of all but J5's outwards.

**From bag 73:** 4x M3 x 6: 0.45 N·m, thread glue on its end.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 75](75-what-comes-round-its-lower.png)

*Seen from the right.*

### Step 76

First a look at the forearm board's six screws for lugs: none is empty, and only the trunk's two lugs sit under the larger M4 screws. Then the meter, while the trunk's other end still hangs free on the upper arm's side: its two loose lugs apart from each other, red tip on the screw of '+ trunk', black on '- trunk', on ohms. It climbs for up to half a minute and stays between 100 and 250 kΩ. Any other reading, or none: no fuse goes in. Under 10 kΩ, look for a strand or a piece of metal between the two; nothing at all, for a lug that has no contact; anything else, and the board is tried by itself again, as before it went on. Only now its three fuses. They go in from the front, into the holders in the board's lower half, by the figures printed beside them: 7.5 A for the wrist, 7.5 A for the converter, 10 A for the tool. Never 10 A in place of 7.5: it does not blow before the one in the power box, and then the whole arm is without power.

The same look after every repair in which one of these lugs was opened: a lug under a wrong screw breaks nothing at once, but one fuse then carries what three should.
