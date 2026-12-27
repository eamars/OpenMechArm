# The wrist on the forearm, and the forearm's wires

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 76e1323695aece5c1e4991ad52068cb9 -->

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
- Paint marker, fine tip, white or yellow
- Crimping tool for JST GH contacts, 26 to 30 AWG
- Crimping tool for 4.2 mm power contacts (Mini-Fit Jr, 5556), 18 to 24 AWG
- Open spanner 5.5 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [trunk, J3 to the forearm](cables.md#trunk-j3-to-the-forearm) | 48 V | the T board at J3 (red on "+", black on "-") | the forearm board (red on "+ trunk", black on "- trunk") | 440 mm |
| [CAN C, J3 to the forearm](cables.md#can-c-j3-to-the-forearm) | CAN | the T board at J3 (its socket "CAN on") | the forearm board (its socket "CAN C") | 530 mm |
| [safety line, J3 to J4](cables.md#safety-line-j3-to-j4) | safety line | J3 (its second safety socket) | J4 (its first safety socket) | 400 mm |
| [earth, to the forearm](cables.md#earth-to-the-forearm) | earth | the earth lug on the upper arm | the earth lug on the forearm | 690 mm |
| [48 V, to J4](cables.md#48-v-to-j4) | 48 V | the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") | J4 (its first power socket) | 80 mm |
| [J4's CAN reference](cables.md#j4s-can-reference) | CAN reference | J4 (its first CAN socket) | the earth lug on the forearm | 210 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J3, laid out flat](strand-j3.png)

*The strand through J3: all of it is in at step 70.*

### Step 69

First the converter's four screws once more, before wires lie over them, as the heat pad has settled since, which takes an hour at least: one at a time out, thread glue on it, back in to the same torque as then, 0.45 N·m, crosswise, the other three holding meanwhile. Then the wrist onto the forearm as one piece: its wires over the bar first, then the wall's tongue between the fork's two sides, where it carries the wrist, and six screws, thread glue on them, 2 N·m. Prop the forearm from below while pushing. With J5 a quarter turn aside a driver with a 100 mm bit reaches three of them. For the other three J5 is driven to the other side, so that the wrist ends up pointing down and J4's zero pin can be reached later, the bench lead still on as for J5 before, in J6's power socket, and J5's two lugs still taped. The prop stays until all six are in. Then the power off, the lead out, the empty plug back onto J6. A dummy joint is turned by hand.

**Bag 69**

- 6x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Turning a joint](rules.md#turning-a-joint).

![Step 69](69-first-the-converter-s-four.png)

*Seen from the front and the right.*

### Step 70

- **trunk, J3 to the forearm**, 48 V, drawn red: from the T board at J3 (red on "+", black on "-") to the forearm board (red on "+ trunk", black on "- trunk").
- **CAN C, J3 to the forearm**, CAN, drawn yellow: from the T board at J3 (its socket "CAN on") to the forearm board (its socket "CAN C").
- **safety line, J3 to J4**, safety line, drawn purple: from J3 (its second safety socket) to J4 (its first safety socket).
- **earth, to the forearm**, earth, drawn green: from the earth lug on the upper arm to the earth lug on the forearm.

The wires through the elbow and over the bar towards J4. Until now none could go through it, as the plug that centres the forearm was in its bore. The four above go in from the forearm's side, their ends for the upper arm first, as those have no housing yet; there they hang free until the elbow joint gets its plugs. CAN B and the wrist camera's four thin wires, in outline in the picture, have come all the way from the base and hang out of the shoulder joint: they go in from the upper arm's side, their front ends first. Out of the elbow they all turn towards J4 at once. The trunk and CAN C then go up, to where the board's upper edge will be; the earth goes down beside the printed clamp and along below the converter, to where its lug will be; the other two go straight on over the bar.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 70](70-the-wires-through-the-elbow.png)

*Seen from the right.*

### Step 71

- **48 V, to J4**, 48 V, drawn red: from the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs") to J4 (its first power socket).
- **J4's CAN reference**, CAN reference, drawn black: from J4 (its first CAN socket) to the earth lug on the forearm.

Plugged in now, laid before:

- **CAN B, to J4** into J4 (its first CAN socket); its other end is at the control board.
- **earth, to the wrist bracket 1** into the earth lug on the forearm; its other end is at the earth lug on the wrist bracket 1.
- **safety line, J3 to J4** into J4 (its first safety socket); its other end is at J3.
- **earth, to the forearm** into the earth lug on the forearm; its other end is at the earth lug on the upper arm.

J4's first sockets, and the forearm's two earth lugs. First everything that has come through J4 is laid over towards the elbow, close to the bar, as J4's power plug goes in over two of these: J5's 48 V and the tool's 24 V. Then the lugs. Both earth wires, the one from the elbow and the one that goes on to the wrist, first go down through the gap of 5 mm between the printed clamp and the converter, and along below the converter, their ends still bare: a lug is wider than that gap. Only then they get their lugs, two on this link: the wire from the elbow and J4's CAN reference together in one, the wire to the wrist alone in the other. Both go under the one screw, one on the other in a V, the sleeves side by side: flat back to back, one sleeve would press on the metal and lift them. The meter from each of the two to the bare metal. So the wrist comes off one day without a cut wire. J4's own 48 V hangs out towards J4 until the forearm board is on.

**Bag 71**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug), [Power plugs](rules.md#power-plugs).

![Step 71](71-j4-s-first-sockets-and.png)

*Seen from the right.*

### Step 72

In the hold at the elbow's end, 6 cables:

1. **CAN C, J3 to the forearm**, CAN, yellow
2. **earth, to the forearm**, earth, green
3. **CAN B, to J4**, CAN, yellow
4. **safety line, J3 to J4**, safety line, purple
5. **wrist camera's USB and 5 V, to the forearm**, USB, orange
6. **trunk, J3 to the forearm**, 48 V, red

The hold on the forearm at the elbow's end, for all that comes out of the elbow. The list above has the wires in the order in which they go in: what lies nearest the groove's floor first, so that none has to be pushed in under another. The groove is open on the side away from the bar. J3 stands at its zero: the zero pin goes in once more, as a check, and comes out. Two ties, and the pull test.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 72](72-the-hold-on-the-forearm.png)

*Seen from the right.*

### Step 73

In the hold at J4's end, 8 cables:

1. **earth, to the wrist bracket 1**, earth, green
2. **wrist camera's trigger**, trigger, brown
3. **safety line, J4 to J5**, safety line, purple
4. **CAN, to the tool**, with it zero of the tool's CAN and tool present, CAN, yellow
5. **CAN B, J4 to J5**, CAN, yellow
6. **48 V, to J5**, 48 V, red
7. **24 V, to the tool**, 24 V, blue
8. **wrist camera's USB and 5 V**, USB, orange

The hold at the other end of the same clamp, for all that comes out of J4. Its groove is open upwards, and each wire has to come to it from the elbow's side: the earth out of its gap beside the converter and over in a bow, first of all, as it lies at the bottom; the thin loops from J4's second plugs turn round in front of the clamp; J5's 48 V, the tool's, the trigger's and the camera's come down from where the board's upper edge will be. The two that go to J4's first plugs, CAN B and the safety line, pass this hold on the outside. The outer half of the thin loops stays outside the ties and is laid along the clamp afterwards, where the board's back holds it. J4 stands at its zero: its zero pin goes in from the front, past the wrist, which points down, and the wires behind J4 run straight on, none wound round the others. J4 has not turned since the wrist joints ran. It stays in until both ties are closed and [the ring](rules.md#the-ring-on-the-earth-wire) sits on the earth wire behind J4. Then it comes out. The two ties wait in their slots; their heads end low beside the groove, as the forearm board comes close there. The pull test.

Mind: [The ring on the earth wire](rules.md#the-ring-on-the-earth-wire), [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 73](73-the-hold-at-the-other.png)

*Seen from the right.*

### Step 74


Plugged in now, laid before:

- **wrist camera's USB and 5 V, to the forearm** into the plug beside the forearm board; its other end is at its plug behind the base.
- **wrist camera's USB and 5 V** into the plug beside the forearm board; its other end is at the camera.

The last plugs on the forearm. The wrist camera's four thin wires from the base get their plug here, behind the last bore on their way, beside the forearm board and never on it. It lies along the bar's upper side: the four from the base go on past it, turn back and enter it from J4's side; the four that go on to the camera begin in the other half, on the elbow's side. Without a camera the two stay apart. The camera's trigger and the tool's line get plugs for the board, and so do the tool's 24 V: behind that plug each of the two wires forks into two contacts, soldered, under shrink tube. The housings and contacts are those in the lists of [these cables](cables.md). Then the meter from each contact of the contact block, at the wrist's other end, to its pin: in the plug with 4 pins 1 and 2 are +, 3 and 4 -; in the one with 5 pins 1 is H, 2 L, 3 Z, 5 P, and 4 stays empty.

The board will hide all this, and its wires come round its edges from behind. So until it is on they hang out: upwards the trunk, CAN C, the tool's, the trigger's and J5's 48 V; downwards the converter's and the sensors'; towards J4 its own 48 V.

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

![Step 74](74-the-last-plugs-on-the.png)

*Seen from the right.*

### Step 75

The forearm board over all of it. Its four standoffs into the bar, thread glue on their studs; the board onto them with four M3 x 10, each standoff held with the 5.5 mm spanner meanwhile, so that it does not turn in the bar. Before the board goes on, the wrist camera's plug is tied to the upper standoff at J4's end with one cable tie. All other wires stay out of the way of the four standoffs and come round the board's edges from behind.

**Bag 75**

- 4x M3 x 6, ring lugs onto the terminals of the forearm board, for step 77: 0.45 N·m, thread glue on its end.
- 4x M3 x 10, forearm board onto its standoffs: 0.45 N·m, thread glue on its end.
- 2x M4 x 6, the trunk's ring lugs onto the forearm board, for step 76: 0.7 N·m, thread glue on its end.

![Step 75](75-the-forearm-board-over-all.png)

*Seen from the right.*

### Step 76


Plugged in now, laid before:

- **24 V, to the tool** into the forearm board (its socket "tool 24 V"); its other end is at the contact block.
- **CAN, to the tool** into the forearm board (its socket "tool"); its other end is at the contact block.
- **wrist camera's trigger** into the forearm board (its socket "camera"); its other end is at the camera.
- **trunk, J3 to the forearm** into the forearm board (red on "+ trunk", black on "- trunk"); its other end is at the T board at J3.
- **CAN C, J3 to the forearm** into the forearm board (its socket "CAN C"); its other end is at the T board at J3.

What comes round the forearm board's upper edge, in the board's own order from the elbow towards the wrist: 5 pins, the tool's line; 2 pins, the camera's trigger; the power plug with 4 pins, 24 V to the tool; 3 pins, CAN C; the trunk's two lugs, minus, then plus. The lugs carry 48 V: they are M4, the only ones on the arm, so that no other wire's lug fits there. Each under an M4 x 6 with thread glue, never a longer one, flat on the board, its sleeve outwards.

**From bag 75:** 2x M4 x 6: 0.7 N·m, thread glue on its end.

![Step 76](76-what-comes-round-the-forearm.png)

*Seen from the right.*

### Step 77


Plugged in now, laid before:

- **48 V, to the converter** into the forearm board (red on "+ converter", black on "- converter"); its other end is at the converter board.
- **24 V, from the converter** into the forearm board (its socket "converter 24 V"); its other end is at the converter board.
- **sensors, forearm** into the forearm board (its socket "fan, heat"); its other end is at the two temperature sensors.
- **48 V, to J5** into the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs"); its other end is at J5.
- **48 V, to J4** into the forearm board (red on "+ wrist, 2 lugs", black on "- wrist, 2 lugs"); its other end is at J4.

What comes round its lower edge, from the elbow towards the wrist: 6 pins, the sensors, and two thin wires more that end in one half of a small plug: they are for the fan in the skin, and hang out until its shell comes; the power plug with 6 pins, 24 V from the converter; the socket with 4 smaller pins stays empty, it is for the lights, which come with the skin; the converter's two lugs, minus, then plus. The 24 V wires lie inside the loop of these two, so their plug goes in before the lugs are screwed on. Then, towards J4, the wrist's two screws, plus below, minus above, two lugs under each, back to back: J4's with its sleeve towards J4, J5's with its sleeve towards the elbow. J5's pair comes over the upper edge with the tool's wires and down over the board's face; the tape comes off its lugs only now. An M3 x 6 with thread glue on every lug, never a longer one, the sleeves of all but J5's outwards.

**From bag 75:** 4x M3 x 6: 0.45 N·m, thread glue on its end.

![Step 77](77-what-comes-round-its-lower.png)

*Seen from the right.*

### Step 78

First a look at the forearm board's six screws for lugs: none is empty, and only the trunk's two lugs sit under the larger M4 screws. Then the meter, while the trunk's other end still hangs free on the upper arm's side: its two loose lugs apart from each other, red tip on the screw of '+ trunk', black on '- trunk', on ohms. It climbs for up to half a minute and stays between 100 and 250 kΩ. Any other reading, or none: no fuse goes in. Under 10 kΩ, look for a strand or a piece of metal between the two; nothing at all, for a lug that has no contact; anything else, and the board is tried by itself again, as before it went on. Only now its three fuses. They go in from the front, into the holders in the board's lower half, by the figures printed beside them: 7.5 A for the wrist, 7.5 A for the converter, 10 A for the tool. Never 10 A in place of 7.5: it does not blow before the one in the power box, and then the whole arm is without power.

The same look after every repair in which one of these lugs was opened: a lug under a wrong screw breaks nothing at once, but one fuse then carries what three should.
