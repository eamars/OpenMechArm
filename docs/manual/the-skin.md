# The skin

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 3e250ea6e43ba7b803bf7490dca20f98 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Skin, base: front | 1 | Printed upside down, no support. Four inserts |
| Skin, shoulder | 1 | Printed standing on its back wall. One small spot high up hangs free and gets support from the bed, nothing else |
| Skin, upper arm: body | 1 | Printed standing on its elbow end, 204 mm high on narrow feet: with a wide brim, and a little support |
| Skin, forearm: back | 1 | Printed standing on its open end at the wrist, with a wide brim, no support |
| Skin, upper arm: cap | 1 | Printed lying flat, no support |
| Skin, upper arm: drum | 1 | Printed lying flat, no support |
| Skin, wrist: body of the first half | 1 | Printed standing on its outer end, no support. Four inserts |
| Skin, wrist: seam of the first half | 1 | Printed standing on its outer end, no support |
| Skin, wrist: cap of the first half | 1 | Printed standing on its outer end, no support |
| Skin, wrist: shell of the second half | 1 | Printed standing on its top, no support |
| Skin, forearm: frame, upper half | 1 | Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts |
| Skin, forearm: frame, lower half | 1 | Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts |
| Skin, forearm: rim, upper half | 1 | Printed lying on the face that shows, no support. One insert |
| Skin, forearm: rim, lower half | 1 | Printed lying on the face that shows, no support. One insert |
| Skin, forearm: front | 1 | Printed lying on its large face, no support |
| Skin, base: back cover, large piece | 1 | Printed upside down, no support |
| Skin, base: back cover, corner | 1 | Printed upside down with a brim, no support |
| Skin, base: cover over the T board and the clamp | 1 | Printed upside down, with a little support under one foot |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Light board: four lights, 65 x 15 mm | 8 | own board |
| Fan 25 x 25 x 10 mm, 5 V, for long life (ball bearing), at most 0.15 A, two wires are enough | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 16 |
| M3 x 10 socket head cap screw | 49 |
| Threaded insert M3, for a soldering iron: outside Ø5, 4 long | 20 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 14 |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [lights, base, to the first](cables.md#lights-base-to-the-first) | other | the T board at J1 (its socket "shell") | light 1 (its socket "in") | ready-made, 30 cm, one plug cut off, 270 mm left |
| [lights, base, 1 to 2](cables.md#lights-base-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 20 cm |
| [lights, shoulder, to the first](cables.md#lights-shoulder-to-the-first) | other | the T board at J2 (its socket "shell") | light 1 (its socket "in") | ready-made, 30 cm, one plug cut off, 140 mm left |
| [lights, shoulder, 1 to 2](cables.md#lights-shoulder-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 20 cm |
| [fan, shoulder](cables.md#fan-shoulder) | other | the fan at the shoulder | the T board at J2 (its socket "shell") | 210 mm, its own wires |
| [lights, upper arm, to the first](cables.md#lights-upper-arm-to-the-first) | other | the T board at J3 (its socket "shell") | light 1 (its socket "in") | ready-made, 30 cm, one plug cut off, 170 mm left |
| [lights, upper arm, 1 to 2](cables.md#lights-upper-arm-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 15 cm |
| [lights, forearm, to the first](cables.md#lights-forearm-to-the-first) | other | the forearm board (its socket "shell") | light 1 (its socket "in") | ready-made, 30 cm, one plug cut off, 270 mm left |
| [lights, forearm, 1 to 2](cables.md#lights-forearm-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 15 cm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 99

The skin's other printed pieces, eighteen, first on the bench. Twenty threaded inserts go in with the soldering iron, each into one of the wide holes, straight, until its end is level with the plastic: five in each half of the forearm's dark frame; one in each half of the forearm's rim; four in the body of the wrist's first half; four in the front piece of the base, beside its opening. The thin holes, 2.8 mm wide, get none: there each screw cuts its own thread.

The skin carries nothing, and it comes last, as it hides holds, plugs and boards. Whatever is still to be tightened, measured or looked at under it comes first. All its screws are turned in by hand and only until the head sits, with a long 2.5 mm key where they lie deep. The screws that get their second round after the first weeks stay in reach: none of them lies under the skin.

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

### Step 100

Two light boards into the front piece of the base's skin. It lies on its top, as it was printed; its closed side is the front. A light board is long and narrow, with four lights and two small sockets on one side. That side goes to the wall, from inside: each light behind its round hole, the board on its two posts. It fits only one way round, as its two screw holes are not equally far from its ends. Two M3 x 6 each, into the plastic. The picture says which is light 1: the order counts for the cables.

**Bag 100**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 3x M3 x 10, skin, base, front, for step 116: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 100](100-two-light-boards-into-the.png)

*Seen from below: the part lies turned over.*

### Step 101

- **lights, base, to the first**, other, drawn grey: from the T board at J1 (its socket "shell") to light 1 (its socket "in").
- **lights, base, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").

The cables of the base's lights: ready-made ones with the same small plug at both ends. One goes from 'out' of light 1 into 'in' of light 2, whose 'out' stays empty. The other has lost one of its plugs and ends in a plug with 11 pins, the shell's, as [the page on cables](cables.md) says: its small plug goes into 'in' of light 1, and the shell's plug hangs out of the piece until the piece goes onto the arm. The small plugs hold by friction alone. So each eye in the wall gets a cable tie round the cables that pass it, five here, those beside the light boards above all: only until it holds, as thin wires are easily crushed.

### Step 102

Two light boards and the fan into the shell of the shoulder's skin. It lies on its back, the wall with the fan's slots in it, its open side up. The light boards go in as those of the base: light 1 upright in the rear wall, light 2 in the slanted face in front. The fan sits behind its slots and blows away from them, onto the shoulder's motor: the air leaves a fan on the side that has its label. The corner its wires come out of lies towards the eye beside it. One M3 x 10 above it and one below, each with a wide washer, whose rim reaches over the fan's edge: only until it no longer moves.

**Bag 102**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 3x M3 x 10, skin, shoulder, body, for step 108: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 10, a fan into the skin: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the fan no longer moves.

![Step 102](102-two-light-boards-and-the.png)

*Seen from the front and the left.*

### Step 103

- **lights, shoulder, to the first**, other, drawn grey: from the T board at J2 (its socket "shell") to light 1 (its socket "in").
- **lights, shoulder, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").
- **fan, shoulder**, other, drawn grey: from the fan at the shoulder to the T board at J2 (its socket "shell").

The cables of the shoulder's lights, in the same way, and the fan's. Its own two wires, red and black, end in the same plug with 11 pins, so that the shell has only one. Four ties: one at the eye beside the fan, round its wires, one beside each light board, and one at the very top for the cable between the two.

![Step 103](103-the-cables-of-the-shoulder.png)

*Seen from the left.*

### Step 104

Two light boards into the body of the upper arm's skin, its largest white piece, open side up. They go in as those of the base: light 1 in the large face, in one row with the slots there, light 2 in the side with the ten slots, between them.

**Bag 104**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 4x M3 x 10, skin, upper arm, body, for step 110: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 104](104-two-light-boards-into-the.png)

*Seen from the right.*

### Step 105

- **lights, upper arm, to the first**, other, drawn grey: from the T board at J3 (its socket "shell") to light 1 (its socket "in").
- **lights, upper arm, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").

The cables of the upper arm's lights, in the same way, with two ties, one beside each light board.

![Step 105](105-the-cables-of-the-upper.png)

*Seen from the right.*

### Step 106

Two light boards into the deep shell of the forearm's skin, open side up. Its closed end is the elbow's, the open one the wrist's. They go in as those of the base, both near the open end: light 1 in the side without slots, light 2 in the one with them.

**Bag 106**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 4x M3 x 10, skin, forearm, back, for step 115: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 106](106-two-light-boards-into-the.png)

*Seen from the left.*

### Step 107

- **lights, forearm, to the first**, other, drawn grey: from the forearm board (its socket "shell") to light 1 (its socket "in").
- **lights, forearm, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").

The cables of the forearm's lights, in the same way, with three ties: one beside each light board, and one at the eye between them, in the shell's back, round both cables.

![Step 107](107-the-cables-of-the-forearm.png)

*Seen from the left.*

### Step 108


Plugged in now, laid before:

- **lights, shoulder, to the first** and **fan, shoulder** into the T board at J2 (its socket "shell"); their other ends are at light 1 and the fan at the shoulder.

The arm to its zero pose, stretched out level, by the buttons of its page, as in step 95. Then the stop button, and the joints' lights go out: the arm stands on its brakes. It is the same before each step of this page, and nobody has a hand at the arm while it has its power. Each piece with lights has one plug. Whoever holds it beside the arm puts that in first, and pulls it first if the piece ever comes off again: here, the shell held some 90 mm above its place, into the socket "shell" of the shoulder's T board. The shell of the shoulder comes straight down from above, its wall with the fan's slots to the right. As it passes the thin wires at the T board and those of the sensor behind J2, a finger holds them in. Three M3 x 10 from the right, through the wall's holes and some 90 mm deep, into the shoulder bracket.

**From bag 102:** 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 108](108-the-arm-to-its-zero.png)

![Step 108, the wires](108-the-arm-to-its-zero-wires.png)

*Seen from the rear and the right.*

### Step 109

The round cap over the shoulder joint's end, three M3 x 10, and the drum over the elbow joint's end, four, all from outside into the dark frame.

**Bag 109**

- 7x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 109](109-the-round-cap-over-the.png)

*Seen from the left.*

### Step 110


Plugged in now, laid before:

- **lights, upper arm, to the first** into the T board at J3 (its socket "shell"); its other end is at light 1.

The body with its lights between the two, from outside, its plug in first, into the socket "shell" of the elbow's T board. Four M3 x 10 into the dark frame, two from above and two from below.

**From bag 104:** 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 110](110-the-body-with-its-lights.png)

![Step 110, the wires](110-the-body-with-its-lights-wires.png)

*Seen from the left.*

### Step 111

The wrist's first half. The body from the right, over J5, two M3 x 10 into wrist bracket 1, beside the motor: past it with the long key, and only while the cap is off. Then the dark ring and on it the cap: four M3 x 10 through both into the body's corners. J5's power wire, which goes on to J6, is held in with a finger as the body's rear edge passes it; it then lies in the room that body and cap leave for it.

**Bag 111**

- 6x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 111](111-the-wrist-s-first-half.png)

*Seen from the front and the right.*

### Step 112

The wrist's second half, one shell, from the left. Two M3 x 10 into wrist bracket 2, the key through the round holes in its two slanted faces.

**Bag 112**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 112](112-the-wrist-s-second-half.png)

*Seen from the front and the left.*

### Step 113

The elbow to 30° on the page, and the power off again: stretched out, the upper arm's end stands where the rim of the next step has to pass. The forearm's dark frame, two halves: the upper one from above, round the wrist camera's plug and outside its thin wires, two M3 x 10 into the forearm; the lower one from below, over the two earth wires. It has no screw of its own into the metal: a hand or a strip of tape holds it until the next step ties the two halves together. The pictures of these three steps show the elbow stretched out.

**Bag 113**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 113](113-the-elbow-to-30-on.png)

*Seen from the left.*

### Step 114

Round the elbow the two halves of the forearm's rim, one after the other: each is brought in from the right, 115 mm behind its place, and then goes forwards along the arm. Two M3 x 10 each into the frame, from above and from below. Then the front shell, from the upper arm's side: four M3 x 10 into the frame, two from above and two from below.

**Bag 114**

- 8x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 114](114-round-the-elbow-the-two.png)

*Seen from the left. Some of what is there already is left out.*

### Step 115


Plugged in now, laid before:

- **lights, forearm, to the first** into the forearm board (its socket "shell"); its other end is at light 1.

The deep shell with its lights, from the other side, over the forearm board, its plug in first, into the board's socket "shell". Four M3 x 10: two at the elbow's end, one in each of its two slanted faces, into the rim; two at the wrist's end, one from above and one from below, into the frame.

**From bag 106:** 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 115](115-the-deep-shell-with-its.png)

![Step 115, the wires](115-the-deep-shell-with-its-wires.png)

*Seen from the right.*

### Step 116


Plugged in now, laid before:

- **lights, base, to the first** into the T board at J1 (its socket "shell"); its other end is at light 1.

The elbow back to 0°, and the power off again. The front piece from the front, its plug in first, into the socket "shell" of the base's T board. Its three feet go just above the base plate until the hole in its top lies round the base joint. On the right its lower edge passes over the wires at the T board, and a hand keeps them down. Three M3 x 10 from above into the base plate, one at the front on the left and two on the left side.

**From bag 100:** 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 116](116-the-elbow-back-to-0.png)

![Step 116, the wires](116-the-elbow-back-to-0-wires.png)

*Seen from the front and the right.*

### Step 117

The base's other three pieces. First its cover over the control board, in two pieces, from behind. The large one goes straight forwards: two M3 x 10 into the front piece, on the side of the bench wires. Then the corner, which goes round the posts of the touch probe's holder: in at a slant between post and control board, and the last 50 mm straight forwards, until its wall lies over the lip of the large one. Two M3 x 10. The control board's plugs stay in reach through the opening. Last the low cover, from above, over the T board and the clamp: four M3 x 10 into the base plate, two in front and two on the right. It comes off by itself when a plug there or the clamp's fuse is wanted. For the zero pin of J1 the corner comes off and then the large one, with the base joint at any angle.

**Bag 117**

- 8x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 117](117-the-base-s-other-three.png)

*Seen from the rear and the right.*
