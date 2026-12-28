# The shoulder and the upper arm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 7678a52193d6931214288d1b667d8067 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire saddle above the base joint | 1 | Printed as it lies, no support. The bare wires bend over its nose and are tied down on it, twice |
| Strap over the wire saddle | 1 | Printed lying on its flat side, no support. It keeps the saddle down and does not touch the wires |
| Carrier of the shoulder's T board, with the wire clamp at the joint's bore | 1 | Printed standing on its foot with a brim, no support. The board's two M3 x 10 cut their thread into it |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Shoulder bracket | 1 | CNC, 6061-T651, as machined |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |
| Upper arm, 404 x 96 x 38, with its pad and two stop keys | 1 | CNC, 6061-T651, as machined |
| Polyurethane ring Ø30 x 7.5, hole Ø8, 95 Shore A | 2 | bought |
| Camera yoke, 16 thick | 1 | CNC from 16 mm plate, 6061-T651, as machined |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 3 | bought |
| Post, Ø20 x 84, M8 in both ends, two flats 17 across | 2 | turned, 6061 |
| T board, three alike | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 6 |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 8 |
| M3 x 20 socket head cap screw | 1 |
| M3 x 25 socket head cap screw, class 12.9 | 30 |
| M3 x 25 socket head cap screw | 2 |
| M8 x 25 socket head cap screw, class 12.9 | 4 |
| M8 x 40 socket head cap screw, class 12.9 | 1 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 6 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Power plug, two pins | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Bench vice with jaws 100 mm wide, and soft jaws
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Zero pin Ø4 x 60, needle roller, bearing steel
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Centring plug, thick, for bores of Ø13.0 then Ø13.5
- Files, flat and half-round, second cut
- Metal strip, 0.5 mm thick, 8 mm wide, 0.1 m or longer, brass or soft steel
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Adjustable spanner, 200 mm, opens to 22 mm or wider, jaws 8 to 14 mm thick

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [tap to J1](cables.md#tap-to-j1) | 48 V | the T board at J1 (red on "+", black on "-") | J1 (its first power socket) | 150 mm |
| [earth, to the upper arm](cables.md#earth-to-the-upper-arm) | earth | the earth lug on the shoulder bracket | the earth lug on the upper arm | 440 mm |
| [J2's CAN reference](cables.md#j2s-can-reference) | CAN reference | J2 (its first CAN socket) | the earth lug on the shoulder bracket | 260 mm |
| [tap to J2](cables.md#tap-to-j2) | 48 V | the T board at J2 (red on "+", black on "-") | J2 (its first power socket) | 130 mm |
| [sensors, shoulder](cables.md#sensors-shoulder) | other | the two temperature sensors | the T board at J2 (its socket "fan, NTC") | 100 mm and 150 mm, their own wires |
| [fan's plug, shoulder, from the board](cables.md#sensors-shoulder) | other | fan's plug, shoulder | the T board at J2 (its socket "fan, NTC") | 190 mm |
| [trunk, J2 to J3](cables.md#trunk-j2-to-j3) | 48 V | the T board at J2 (red on "+", black on "-") | the T board at J3 (red on "+ in", black on "-") | 610 mm |
| [CAN C, J2 to J3](cables.md#can-c-j2-to-j3) | CAN | the T board at J2 (its socket "CAN on") | the T board at J3 (its socket "CAN in") | 580 mm |
| [CAN A, J2 to J3](cables.md#can-a-j2-to-j3) | CAN | J2 (its second CAN socket) | J3 (its first CAN socket) | 680 mm |
| [safety line, J2 to J3](cables.md#safety-line-j2-to-j3) | safety line | J2 (its second safety socket) | J3 (its first safety socket) | 680 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J2, laid out flat](strand-j2.png)

*The strand through J2: all of it is in at step 41.*

### Step 30

The shoulder's two stop screws, M8 x 25, into the bare shoulder bracket from the side its foot is on, that foot in the vice between soft jaws. Their ends stand 8 mm out on the other side, where the upper arm comes.

**Bag 30**

- 2x M8 x 25: 8 N·m, thread glue on its end: less than every other M8, as a hit bends these two the most.

![Step 30](30-the-shoulder-s-two-stop.png)

*Seen from the front and the left.*

### Step 31

The shoulder bracket onto the base joint, fourteen screws. It fits on in sixteen ways: right is the one that brings its upright nearest to the arm's left side, its foot reaching to the right, so that the base joint has only a few degrees to turn to its zero. The shoulder joint will lie over the screws. Four stand under the upright, two of them with only 89 mm above their heads: the low torque wrench with its short 2.5 mm bit for those four; the driver for the other ten. The wrench cannot be set below 2 N·m, so in the first two rounds it draws the four only lightly, well before it clicks. Now the base joint to its zero, before its own 48 V plug is on, so that nothing else on the arm is live. The bench lead's safety plug goes into J1's first safety socket, for which the plug of the line from the power box comes out meanwhile; its power plug into J1's first power socket, with the empty plug on the second; the service lead into the service socket, whose empty plug is off meanwhile. The zero pin goes in from above, through the only small slot in the bracket's foot, in its rear corner on the right, into the round hole of the top plate. Then the power off, the leads out, and the two plugs back where they were.

**Bag 31**

- 14x M3 x 25: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 31](31-the-shoulder-bracket-onto-the.png)

*Seen from the front and the right.*

### Step 32

- **tap to J1**, 48 V, drawn red: from the T board at J1 (red on "+", black on "-") to J1 (its first power socket).

Plugged in now, laid before:

- **sensors, base** into the T board at J1 (its socket "fan, NTC"); its other end is at the two temperature sensors.

J1's 48 V: its tap from the T board, its two lugs under the last two M3 x 6 of that bag, into J1's first power socket, the one nearer the rear. The plug's wire lies on the ear of the clamp in the base plate, and the tie that waits there closes round both, from outside. J1's second power socket keeps its empty plug, as its pins are live from now on.

With our own boards the 6-pin plug with the two temperature sensors goes into the T board from the front, between the posts: one of them is glued beside the joint already, the other, on its short wire, hangs free beside the board, glued to nothing: it feels the air. The plug's two pins for a fan stay empty, as none is fitted.

Mind: [Power plugs](rules.md#power-plugs), [Temperature sensors](rules.md#temperature-sensors).

![Step 32](32-j1-s-48-v-its.png)

*Seen from the front and the right. Some of what is there already is left out.*

### Step 33

In the saddle's groove, 7 cables:

1. **safety line, J1 to J2**, safety line, purple
2. **CAN A, J1 to J2**, CAN, yellow
3. **CAN C, J1 to J2**, CAN, yellow
4. **trunk, J1 to J2**, 48 V, red
5. **CAN B, to J4**, CAN, yellow
6. **wrist camera's USB and 5 V, to the forearm**, USB, orange
7. **earth, to the shoulder bracket**, earth, green

The printed saddle: first two ties through its slots, still open, one head on each side, where the block is cut wider. Lift the wires, and set it down into the foot's slot beside them. They bend over its nose into its groove, in the order of the list above. Both ties, the pull test. Then the strap over it, two M3 x 10, which only presses the saddle down. The wires go out behind over the foot, where they hang until the joint is in. The shoulder cameras' two fours do not go into it, as it is full: they stay coiled beside the foot, without plugs, and get a tie of their own when the T board's carrier comes. Once the shoulder joint is in, nobody gets to strap or ties.

**Bag 33**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [At its zero](rules.md#at-its-zero), [Before it is hidden](rules.md#before-it-is-hidden).

![Step 33](33-the-printed-saddle-first-two.png)

*Seen from the front and the right.*

### Step 34

- **earth, to the upper arm**, earth, drawn green: from the earth lug on the shoulder bracket to the earth lug on the upper arm, on through the shoulder joint.
- **J2's CAN reference**, CAN reference, drawn black: from J2 (its first CAN socket) to the earth lug on the shoulder bracket.

Plugged in now, laid before:

- **earth, to the shoulder bracket** into the earth lug on the shoulder bracket; its other end is at the earth lug on the base plate.

The earth lug onto the rear edge of the shoulder bracket's foot. Three wires are crimped together into its sleeve only now: the earth that came through the base joint, the earth that goes on to the upper arm, and the thin one for J2's CAN plug.

**Bag 34**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 34](34-the-earth-lug-onto-the.png)

*Seen from the right.*

### Step 35

The shoulder joint into the upright from the arm's right, where it lies over the foot, screws from the left. Its CAN and safety sockets to the rear of the arm, its two power sockets on top: the screws fit the other ways too, and only this one is right.

**Bag 35**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 35](35-the-shoulder-joint-into-the.png)

*Seen from the front and the right.*

### Step 36

The elbow's stop screw, M8 x 40, into the upper arm from its outer face, the arm in the vice between soft jaws. Its head disappears in the recess, its end stands 18.5 mm out of the inner face.

**Bag 36**

- 1x M8 x 40: 12 N·m, thread glue on its end.

![Step 36](36-the-elbow-s-stop-screw.png)

*Seen from the front and the left.*

### Step 37

The two rings put aside, and the two places on the bracket where they will sit, are roughened with the file and wiped. The rings go over the ends of the shoulder's stop screws, the mark of each towards the joint's axis, not glued yet. The upper arm onto the shoulder joint: its pad on the joint's output, each of its two keys between the two rings, screws from outside. The thick centring plug, a turned pin, goes through the arm's hole into the joint's bore, its end with the thread outwards, and centres the arm until all screws are tight. Then it comes out; any M3 screw in that thread is a handle to pull it by.

**Bag 37**

- 16x M3 x 25: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 37](37-the-two-rings-put-aside.png)

*Seen from the front and the left.*

### Step 38

Are both rings met together? That is felt with a piece of the 0.5 mm strip, cut 20 mm long, and a piece of paper as large, each with a tail of tape to hold it by. The shoulder joint on the bench lead, its brake opened by command, somebody holding the arm all the time; a dummy joint has no brake to open. The arm is turned to a hand's breadth before one end of its travel. The metal piece is laid on the flat of the one key, where that will meet its ring, half of it standing out; the paper on the other key in the same way. Then the arm is pushed gently by hand until it stops. Right is: the metal is held fast. Now metal and paper change places, and again it has to be the metal that is held. The same two tries at the other end of the travel. If once the metal is loose and the paper held, the ring at the paper is met too early. It is turned on its screw, or another one taken: the screw comes out to the right, the ring sideways out of the gap, and the screw goes back with new thread glue. When all four tries are right, the arm is turned away from both rings, each ring is pushed 1 mm off the bracket, epoxy goes under it from the side, and it is pushed back. Then the shoulder joint to its zero, while all its sockets are still free, somebody holding the arm, until the zero pin goes through shoulder bracket and upper arm; and the leads off. All of this again whenever the upper arm has been off.

Mind: [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

### Step 39

- **tap to J2**, 48 V, drawn red: from the T board at J2 (red on "+", black on "-") to J2 (its first power socket).
- **sensors, shoulder**, other, drawn grey: from the two temperature sensors to the T board at J2 (its socket "fan, NTC").

Plugged in now, laid before:

- **CAN A, J1 to J2** into J2 (its first CAN socket); its other end is at J1.
- **safety line, J1 to J2** into J2 (its first safety socket); its other end is at J1.
- **J2's CAN reference** into J2 (its first CAN socket); its other end is at the earth lug on the shoulder bracket.

J2's first sockets, and its tap. The tap's lugs hang free until the T board is there. J2's second power socket gets an empty plug, as its pins are live.

With our own boards a temperature sensor first, glued to the shoulder bracket beside the joint, where the picture shows it: the plugs hide the place.

Mind: [Power plugs](rules.md#power-plugs), [Temperature sensors](rules.md#temperature-sensors).

![Step 39](39-j2-s-first-sockets-and.png)

*Seen from the rear and the right.*

### Step 40

- **trunk, J2 to J3**, 48 V, drawn red: from the T board at J2 (red on "+", black on "-") to the T board at J3 (red on "+ in", black on "-"), on through the shoulder joint.
- **CAN C, J2 to J3**, CAN, drawn yellow: from the T board at J2 (its socket "CAN on") to the T board at J3 (its socket "CAN in"), on through the shoulder joint.
- **CAN A, J2 to J3**, CAN, drawn yellow: from J2 (its second CAN socket) to J3 (its first CAN socket), on through the shoulder joint.
- **safety line, J2 to J3**, safety line, drawn purple: from J2 (its second safety socket) to J3 (its first safety socket), on through the shoulder joint.

The pieces for the next stretch, to the elbow. CAN A and the safety line start at J2's second sockets. The trunk and CAN C start at the T board, which comes later: until then their lugs and their plug hang free behind the joint.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 40](40-the-pieces-for-the-next.png)

*Seen from the rear and the right.*

### Step 41

In the tie at the left end of the carrier's foot, 2 cables:

- **shoulder camera's USB and 5 V, open side**, USB, orange
- **shoulder camera's USB and 5 V, upper arm's side**, USB, orange

In the hold behind the shoulder joint, 7 cables:

1. **earth, to the upper arm**, earth, green
2. **CAN A, J2 to J3**, CAN, yellow
3. **CAN B, to J4**, CAN, yellow
4. **wrist camera's USB and 5 V, to the forearm**, USB, orange
5. **trunk, J2 to J3**, 48 V, red
6. **safety line, J2 to J3**, safety line, purple
7. **CAN C, J2 to J3**, CAN, yellow

The hold behind the shoulder joint. The wires that came up from the base go over the foot and flat up the joint's back, the trunk's two thick ones side by side and nothing more than 6 mm deep, until they are past the T board's upper edge, about 186 mm above the bench: as a round bundle they do not fit between board and joint. Over them, from behind, the printed carrier with both wire clamps in it, one piece, with a cable tie already in the slot at the left end of its foot, still open: down through the slot and out below it, where nobody gets to once the carrier is on. Three M3 x 10 into the foot's rear edge, without thread glue and gently, as only 1 mm of metal stands beside two of the threads. Its low wall keeps the wires against the joint, and a cable tie through the wall's two slots holds them there. The tie at the foot's end goes up round the shoulder cameras' two fours, which pass there: by hand and only until it holds, as the plastic is thin. Behind it they stay coiled until the cameras are on. The hold at the bore is a round groove, open at the top: the wires are laid into it from above, in the order of the list above, those from J2's second plugs too, round and in with the others, and go through the joint and the arm. Two more ties, through the slots below the groove, close it. The pull test there.

Without our boards the T sits on the carrier, with its tap.

**Bag 41**

- 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test).

![Step 41](41-the-hold-behind-the-shoulder.png)

*Seen from the rear and the right.*

### Step 42

The camera yoke. First on the bench its two posts, both alike, each by an M8 x 25 from below, the side of the yoke with the milled pockets; the adjustable spanner on the post's two flats holds it against the torque wrench. Then onto the shoulder bracket, by three M3 from behind, two M3 x 25 into the bracket's rear edge and one M3 x 20 into the ear on its upright. The yoke's three slots are open below, so these screws go in first, each with a wide washer under its head and only four turns deep. The yoke comes from behind, high enough to pass over the T board's carrier, down between bracket and washers onto the three screws, and forward against the bracket, where a hand keeps it while they are tightened: to 1.2 N·m and no more, as beside two of the threads stands only 1 mm of metal. First the two in the rear edge. Before the third, a strip of writing paper is tried between the yoke and the ear: if it goes in, that screw alone cannot close the gap, and kitchen foil is laid in beside it, folded until it fills the gap. Then the third. Later the T board's plugs hide one of them.

**Bag 42**

- 1x M3 x 20: 1.2 N·m, thread glue on its end.
- 2x M3 x 25: 1.2 N·m, thread glue on its end.
- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 42](42-the-camera-yoke-first-on.png)

*Seen from the rear and the right.*

### Step 43


Plugged in now, laid before:

- **trunk, J1 to J2** into the T board at J2 (red on "+ in", black on "-"); its other end is at the T board at J1.
- **CAN C, J1 to J2** into the T board at J2 (its socket "CAN in"); its other end is at the T board at J1.
- **tap to J2** into the T board at J2 (red on "+", black on "-"); its other end is at J2.
- **sensors, shoulder** into the T board at J2 (its socket "fan, NTC"); its other end is at the two temperature sensors.
- **trunk, J2 to J3** into the T board at J2 (red on "+", black on "-"); its other end is at the T board at J3.
- **CAN C, J2 to J3** into the T board at J2 (its socket "CAN on"); its other end is at the T board at J3.

With our own boards: the shoulder's T board onto its carrier from behind, its parts to the rear, its plugs down, the 48 V lugs on top beside the bore. Two M3 x 10, which cut their own thread into the plastic: no thread glue, and only until the board lies firm. A second temperature sensor hangs free beside it, glued to nothing: it feels the air. From the same 6-pin plug come two thin wires that end in one half of a small plug: they are for the fan in the skin, and hang out until its shell comes. Not before the clamp at the bore is closed: the lugs' wires lie over it.

**Bag 43**

- 6x M3 x 6, ring lugs onto the terminals of the T boards: 0.45 N·m, thread glue on its end.
- 2x M3 x 10, T boards at shoulder and elbow, into their printed carriers: by hand until the head sits, no thread glue: it sits in plastic, which gives, and which thread glue cracks.

Mind: [The T board's lugs](rules.md#the-t-boards-lugs).

![Step 43](43-with-our-own-boards-the.png)

*Seen from the right. Some of what is there already is left out.*
