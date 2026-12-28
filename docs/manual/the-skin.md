# The skin

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 1132b2854d296505bc1d941a4de7e280 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Skin, base: front | 1 | Printed upside down, no support. Four inserts |
| Skin, shoulder | 1 | Printed standing on its back wall, no support |
| Skin, upper arm: body | 1 | Printed standing on its shoulder end, 204 mm high on narrow feet: with a wide brim, and support |
| Skin, forearm: back | 1 | Printed lying on its large face, no support |
| Skin, upper arm: band, shoulder end | 1 | Printed lying flat, no support |
| Skin, upper arm: band, elbow end | 1 | Printed lying flat, no support |
| Skin, upper arm: frame, shoulder end | 1 | Printed lying flat, no support. Two inserts |
| Skin, upper arm: frame, elbow end | 1 | Printed lying flat, no support. Two inserts |
| Skin, upper arm: cap | 1 | Printed lying flat, no support |
| Skin, upper arm: drum | 1 | Printed lying flat, no support |
| Skin, wrist: body of the first half | 1 | Printed standing on its outer end, no support. Four inserts |
| Skin, wrist: seam of the first half | 1 | Printed standing on its outer end, no support |
| Skin, wrist: cap of the first half | 1 | Printed standing on its outer end, no support |
| Skin, wrist: shell of the second half | 1 | Printed standing on its top, no support |
| Skin, forearm: frame, upper half | 1 | Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts |
| Skin, forearm: frame, lower half | 1 | Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts |
| Skin, forearm: rim, upper half | 1 | Printed standing on its ring, with a little support along its straight end. One insert |
| Skin, forearm: rim, lower half | 1 | Printed standing on its ring, with a little support along its straight end. One insert |
| Skin, forearm: front | 1 | Printed lying on its large face, no support |
| Skin, base: back cover, large piece | 1 | Printed upside down, no support |
| Skin, base: back cover, corner | 1 | Printed upside down with a brim, no support |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Light piece: two lights, 57 x 10 mm | 16 | own board |
| Fan 25 x 25 x 10 mm, 5 V, for long life (ball bearing), at most 0.15 A, two wires are enough | 3 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 16 |
| M3 x 10 socket head cap screw | 67 |
| Threaded insert M3, for a soldering iron: outside Ø5, 4 long | 24 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 17 |
| Washer M3, wide: 3.2 x 9 x 0.8 mm | 6 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Elastic glue in one part, black: ThreeBond 1530B, small tube

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [lights, base, to the first](cables.md#lights-base-to-the-first) | other | the T board at J1 (its socket "LEDs") | light 1 (its socket "in") | ready-made, 25 cm |
| [lights, base, 1 to 2](cables.md#lights-base-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 10 cm |
| [lights, base, 2 to 3](cables.md#lights-base-2-to-3) | other | light 2 (its socket "out") | light 3 (its socket "in") | ready-made, 25 cm |
| [lights, base, 3 to 4](cables.md#lights-base-3-to-4) | other | light 3 (its socket "out") | light 4 (its socket "in") | ready-made, 10 cm |
| [lights, shoulder, to the first](cables.md#lights-shoulder-to-the-first) | other | the T board at J2 (its socket "LEDs") | light 1 (its socket "in") | ready-made, 16 cm |
| [lights, shoulder, 1 to 2](cables.md#lights-shoulder-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 10 cm |
| [lights, shoulder, 2 to 3](cables.md#lights-shoulder-2-to-3) | other | light 2 (its socket "out") | light 3 (its socket "in") | ready-made, 16 cm |
| [lights, shoulder, 3 to 4](cables.md#lights-shoulder-3-to-4) | other | light 3 (its socket "out") | light 4 (its socket "in") | ready-made, 10 cm |
| [fan, shoulder](cables.md#fan-shoulder) | other | the fan, shoulder | fan's plug, shoulder | 90 mm, its own wires |
| [lights, upper arm, to the first](cables.md#lights-upper-arm-to-the-first) | other | the T board at J3 (its socket "LEDs") | light 1 (its socket "in") | ready-made, 16 cm |
| [lights, upper arm, 1 to 2](cables.md#lights-upper-arm-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 10 cm |
| [lights, upper arm, 2 to 3](cables.md#lights-upper-arm-2-to-3) | other | light 2 (its socket "out") | light 3 (its socket "in") | ready-made, 16 cm |
| [lights, upper arm, 3 to 4](cables.md#lights-upper-arm-3-to-4) | other | light 3 (its socket "out") | light 4 (its socket "in") | ready-made, 10 cm |
| [fan, upper arm](cables.md#fan-upper-arm) | other | the fan, upper arm | fan's plug, upper arm | 80 mm, its own wires |
| [lights, forearm, to the first](cables.md#lights-forearm-to-the-first) | other | the forearm board (its socket "lights") | light 1 (its socket "in") | ready-made, 25 cm |
| [lights, forearm, 1 to 2](cables.md#lights-forearm-1-to-2) | other | light 1 (its socket "out") | light 2 (its socket "in") | ready-made, 10 cm |
| [lights, forearm, 2 to 3](cables.md#lights-forearm-2-to-3) | other | light 2 (its socket "out") | light 3 (its socket "in") | ready-made, 16 cm |
| [lights, forearm, 3 to 4](cables.md#lights-forearm-3-to-4) | other | light 3 (its socket "out") | light 4 (its socket "in") | ready-made, 10 cm |
| [fan, forearm](cables.md#fan-forearm) | other | the fan, forearm | fan's plug, forearm | 90 mm, its own wires |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 97

The skin's twenty printed pieces, first on the bench. Twenty-four threaded inserts go in with the soldering iron, each into one of the wide holes, straight, until its end is level with the plastic: two in each half of the upper arm's dark frame, in its two long sides; five in each half of the forearm's dark frame, four in its long side and one in its tongue; one in each half of the forearm's rim; four in the body of the wrist's first half; four in the front piece of the base, beside its opening. The thin holes, 2.8 mm wide, get none: there each screw cuts its own thread.

The skin carries nothing, and it comes last, as it hides holds, plugs and boards. Whatever is still to be tightened, measured or looked at under it comes first. All its screws are turned in by hand and only until the head sits, with a long 2.5 mm key where they lie deep. The screws that get their second round after the first weeks stay in reach: none of them lies under the skin.

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

### Step 98

Four lights into the front piece of the base's skin. It lies on its top, as it was printed; its closed side is the front. A light is a small board with two lights on it. Each goes in from inside, the two lights in the two round holes of the wall, one long edge along the ledge beside it, which keeps it from turning, and one M3 x 6 through its middle into the plastic. Which way round matters for its cables: the end that has 'in' printed beside it lies where the picture says so. The place for a fan, on the left between the two, stays empty.

**Bag 98**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 4x M3 x 10, skin, base, front, for step 115: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 98](98-four-lights-into-the-front.png)

*Seen from below: the part lies turned over.*

### Step 99

- **lights, base, to the first**, other, drawn grey: from the T board at J1 (its socket "LEDs") to light 1 (its socket "in").
- **lights, base, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").
- **lights, base, 2 to 3**, other, drawn grey: from light 2 (its socket "out") to light 3 (its socket "in").
- **lights, base, 3 to 4**, other, drawn grey: from light 3 (its socket "out") to light 4 (its socket "in").

The cables of the base's lights, ready-made with the same plug at both ends, from light to light in the order of their numbers, always from 'out' of one to 'in' of the next. A fourth goes into 'in' of light 1; its other end hangs out of the piece until the piece goes onto the arm. A cable tie through each eye in the wall that a cable passes, seven here: only until it holds, as thin wires are easily crushed.

![Step 99](99-the-cables-of-the-base.png)

*Seen from below: the part lies turned over.*

### Step 100

Four lights and the fan into the shell of the shoulder's skin. It lies on its back, the wall with the four slots in it, its open side up. The lights go in as those of the base. The ends marked 'in' lie where the picture says so. The fan sits behind the four slots and blows away from them, onto the shoulder's motor: the air leaves a fan on the side that has its label. The corner its wires come out of lies towards the eye for their plug. One M3 x 10 on either side of it, each with a wide washer, whose rim reaches over the fan's edge: only until it no longer moves.

**Bag 100**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 3x M3 x 10, skin, shoulder, body, for step 106: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 10, a fan into the skin: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the fan no longer moves.

![Step 100](100-four-lights-and-the-fan.png)

*Seen from the front and the left.*

### Step 101

- **lights, shoulder, to the first**, other, drawn grey: from the T board at J2 (its socket "LEDs") to light 1 (its socket "in").
- **lights, shoulder, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").
- **lights, shoulder, 2 to 3**, other, drawn grey: from light 2 (its socket "out") to light 3 (its socket "in").
- **lights, shoulder, 3 to 4**, other, drawn grey: from light 3 (its socket "out") to light 4 (its socket "in").
- **fan, shoulder**, other, drawn grey: from the fan, shoulder to fan's plug, shoulder.

The cables of the shoulder's lights, in the same way: the three from light to light, the one into 'in' of light 1, and two ties. The fan's own two wires, red and black, end in the other half of the small plug that hangs at the shoulder's T board; a third tie round that half, only until it holds, keeps it at the eye beside the fan.

![Step 101](101-the-cables-of-the-shoulder.png)

*Seen from the left.*

### Step 102

Four lights and the fan into the body of the upper arm's skin, its largest white piece, open side up. Its end with the slots for the fan is the elbow's. The ends marked 'in' lie where the picture says so. The fan goes in as in the shoulder's shell, its label away from the slots, the corner its wires come out of towards the eye for their plug: two M3 x 10, each with a wide washer.

**Bag 102**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 4x M3 x 10, skin, upper arm, body, for step 109: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 10, a fan into the skin: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the fan no longer moves.

![Step 102](102-four-lights-and-the-fan.png)

*Seen from the right.*

### Step 103

- **lights, upper arm, to the first**, other, drawn grey: from the T board at J3 (its socket "LEDs") to light 1 (its socket "in").
- **lights, upper arm, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").
- **lights, upper arm, 2 to 3**, other, drawn grey: from light 2 (its socket "out") to light 3 (its socket "in").
- **lights, upper arm, 3 to 4**, other, drawn grey: from light 3 (its socket "out") to light 4 (its socket "in").
- **fan, upper arm**, other, drawn grey: from the fan, upper arm to fan's plug, upper arm.

The cables of the upper arm's lights, in the same way: the three from light to light, the one into 'in' of light 1, and one tie. The fan's two wires, red and black, end in the fan's half of a small plug; one more tie round that half, only until it holds, keeps it at the eye beside light 3.

![Step 103](103-the-cables-of-the-upper.png)

*Seen from the right.*

### Step 104

Four lights and the fan into the deep shell of the forearm's skin, open side up. Its wide end is the elbow's. The ends marked 'in' lie where the picture says so. The fan goes in as in the shoulder's shell, its label away from the slots, the corner its wires come out of towards the eye for their plug: two M3 x 10, each with a wide washer.

**Bag 104**

- 4x M3 x 6: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 4x M3 x 10, skin, forearm, back, for step 114: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 2x M3 x 10, a fan into the skin: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the fan no longer moves.

![Step 104](104-four-lights-and-the-fan.png)

*Seen from the left.*

### Step 105

- **lights, forearm, to the first**, other, drawn grey: from the forearm board (its socket "lights") to light 1 (its socket "in").
- **lights, forearm, 1 to 2**, other, drawn grey: from light 1 (its socket "out") to light 2 (its socket "in").
- **lights, forearm, 2 to 3**, other, drawn grey: from light 2 (its socket "out") to light 3 (its socket "in").
- **lights, forearm, 3 to 4**, other, drawn grey: from light 3 (its socket "out") to light 4 (its socket "in").
- **fan, forearm**, other, drawn grey: from the fan, forearm to fan's plug, forearm.

The cables of the forearm's lights, in the same way: the three from light to light, the one into 'in' of light 1, and four ties. The fan's two wires, red and black, end in the fan's half of a small plug; one more tie round that half, only until it holds, keeps it at the eye beside the fan.

![Step 105](105-the-cables-of-the-forearm.png)

*Seen from the left.*

### Step 106


Plugged in now, laid before:

- **lights, shoulder, to the first** into the T board at J2 (its socket "LEDs"); its other end is at light 1.
- **fan, shoulder** into fan's plug, shoulder; its other end is at the fan, shoulder.

The arm to its zero pose, stretched out level, by the buttons of its page, as in step 90. Then the stop button, and the joints' lights go out: the arm stands on its brakes. It is the same before each step of this page, and nobody has a hand at the arm while it has its power. Whoever holds a piece with lights beside the arm first plugs its lights in, here, the shell held some 70 mm above its place, into the socket "LEDs" of the shoulder's T board. Then the small plug that hangs at the board goes into its other half, at the eye beside the fan, two fingers behind that half. If the piece ever comes off again, these two plugs are parted first; the one at light 1 stays in. The shell of the shoulder comes from above, its wall with the slots to the right, 9 mm further to the right than its place; 40 mm above its place it goes those 9 mm to the left, and then down. As the fan passes J2's thin wires and those of the sensor behind it, a finger holds them in. Three M3 x 10 from the right, through the wall's holes and some 90 mm deep, into the shoulder bracket.

**From bag 100:** 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [The lights' plugs](rules.md#the-lights-plugs).

![Step 106](106-the-arm-to-its-zero.png)

*Seen from the rear and the right.*

### Step 107

The upper arm, from outside. First the white band, whose two halves meet in a fine joint, then the dark frame over it, also in two halves: each bridges the band's joint or the other's. Three M3 x 10 through each half of the frame into the bar, then ten more through the frame into the band. The frame passes beside the elbow's T board without touching it. Two things there are kept from under it: the tap to J3, a red and a black wire between board and joint, and the lead with the small plug for the fan, which stays outside, over the frame, as the piece with the lights needs it. As band and frame come past the thin wires of the sensor at the elbow's end, a finger holds these against the bar.

**Bag 107**

- 16x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 107](107-the-upper-arm-from-outside.png)

*Seen from the left.*

### Step 108

The round cap over the shoulder joint's end, three M3 x 10, and the drum over the elbow joint's end, four, all from outside into the dark frame.

**Bag 108**

- 7x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 108](108-the-round-cap-over-the.png)

*Seen from the left.*

### Step 109


Plugged in now, laid before:

- **lights, upper arm, to the first** into the T board at J3 (its socket "LEDs"); its other end is at light 1.
- **fan, upper arm** into fan's plug, upper arm; its other end is at the fan, upper arm.

The body with its lights between the two, from outside, its lights plugged in first, into the socket "LEDs" of the elbow's T board. Then the small plug that hangs at the board goes into its other half, at the eye in the shell. Four M3 x 10 into the dark frame, two from above and two from below.

**From bag 102:** 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [The lights' plugs](rules.md#the-lights-plugs).

![Step 109](109-the-body-with-its-lights.png)

*Seen from the left.*

### Step 110

The wrist's first half. The body from the right, over J5, two M3 x 10 into wrist bracket 1, beside the motor: past it with the long key, and only while the cap is off. Then the dark ring and on it the cap: four M3 x 10 through both into the body's corners. J5's power wire, which goes on to J6, is held in with a finger as the body's rear edge passes it; it then lies in the room that body and cap leave for it.

**Bag 110**

- 6x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 110](110-the-wrist-s-first-half.png)

*Seen from the front and the right.*

### Step 111

The wrist's second half, one shell, from the left. Two M3 x 10 into wrist bracket 2, the key through the two holes in its face.

**Bag 111**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 111](111-the-wrist-s-second-half.png)

*Seen from the front and the left.*

### Step 112

The elbow to 30° on the page, and the power off again: stretched out, the upper arm's end stands where the rim of the next step has to pass. The forearm's dark frame, two halves: the upper one from above, round the wrist camera's plug and outside its thin wires, two M3 x 10 into the forearm; the lower one from below, over the earth wire, one M3 x 10. That one screw does not keep it from turning a little until the next step ties the two halves together. The pictures of these three steps show the elbow stretched out.

**Bag 112**

- 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 112](112-the-elbow-to-30-on.png)

*Seen from the left.*

### Step 113

Round the elbow the two halves of the forearm's rim, one after the other: each is brought in from the right, 115 mm behind its place, and then goes forwards along the arm. Two M3 x 10 each into the frame, from above and from below. Then the front shell, from the upper arm's side: four M3 x 10 into the frame, two from above and two from below.

**Bag 113**

- 8x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 113](113-round-the-elbow-the-two.png)

*Seen from the left. Some of what is there already is left out.*

### Step 114


Plugged in now, laid before:

- **lights, forearm, to the first** into the forearm board (its socket "lights"); its other end is at light 1.
- **fan, forearm** into fan's plug, forearm; its other end is at the fan, forearm.

The deep shell with its lights, from the other side, over the forearm board, its lights plugged in first, into the board's socket "lights". Then the small plug that hangs at the board goes into its other half, at the eye in the shell. Four M3 x 10 from outside, down the long holes: two into the frame, two into the rim.

**From bag 104:** 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [The lights' plugs](rules.md#the-lights-plugs).

![Step 114](114-the-deep-shell-with-its.png)

*Seen from the right.*

### Step 115


Plugged in now, laid before:

- **lights, base, to the first** into the T board at J1 (its socket "LEDs"); its other end is at light 1.

The elbow back to 0°, and the power off again. The front piece from the front, its lights plugged in first, into the socket "LEDs" of the base's T board. Its four feet go just above the base plate until the hole in its top lies round the base joint. Four M3 x 10 from above into the base plate, two in front and one on either side..

**From bag 98:** 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [The lights' plugs](rules.md#the-lights-plugs).

![Step 115](115-the-elbow-back-to-0.png)

*Seen from the front and the right.*

### Step 116

The base's cover over the control board, in two pieces, from behind. First the large one, straight forwards: two M3 x 10 into the front piece, on the side of the bench wires. Then the corner, which goes round the posts of the touch probe's holder: in at a slant between post and control board, and the last 50 mm straight forwards, until its wall lies over the lip of the large one. Two M3 x 10. Both come off again with the base joint at any angle, the corner first. The control board's plugs stay in reach through the opening.

**Bag 116**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 116](116-the-base-s-cover-over.png)

*Seen from the rear and the right.*
