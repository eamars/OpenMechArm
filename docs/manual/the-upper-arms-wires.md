# The upper arm's wires

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 593062242e717510236955253ab1711b -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp at the upper arm's shoulder end | 1 | Printed standing on its foot, no support. Two cable ties |
| Wire clamp behind the elbow joint | 1 | Printed lying on its side, no support. Two cable ties |
| Carrier of the elbow's T board | 1 | Printed lying on its feet, no support. The board's two M3 x 10 cut their thread into it |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| T board, three alike | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 6 |
| M3 x 10 socket head cap screw | 11 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 5 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Power plug, two pins | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Isopropanol, 250 ml or more, and lint-free cloth
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Zero pin Ø4 x 60, needle roller, bearing steel
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [J3's CAN reference](cables.md#j3s-can-reference) | CAN reference | J3 (its first CAN socket) | the earth lug on the upper arm | 400 mm |
| [sensors, upper arm](cables.md#sensors-upper-arm) | other | the two temperature sensors | the T board at J3 (its socket "fan, NTC") | 180 mm and 100 mm, their own wires |
| [fan's plug, upper arm, from the board](cables.md#sensors-upper-arm) | other | fan's plug, upper arm | the T board at J3 (its socket "fan, NTC") | 190 mm |
| [tap to J3](cables.md#tap-to-j3) | 48 V | the T board at J3 (red on "+", black on "-") | J3 (its first power socket) | 250 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 79

Held here with the rest, 7 cables:

1. **CAN C, J2 to J3**, CAN, yellow
2. **safety line, J2 to J3**, safety line, purple
3. **earth, to the upper arm**, earth, green
4. **trunk, J2 to J3**, 48 V, red
5. **CAN A, J2 to J3**, CAN, yellow
6. **wrist camera's USB and 5 V, to the forearm**, USB, orange
7. **CAN B, to J4**, CAN, yellow
- **J3's CAN reference**, CAN reference, drawn black: from J3 (its first CAN socket) to the earth lug on the upper arm.
- **sensors, upper arm**, other, drawn grey: from the two temperature sensors to the T board at J3 (its socket "fan, NTC").

Plugged in now, laid before:

- **earth, to the upper arm** into the earth lug on the upper arm; its other end is at the earth lug on the shoulder bracket.
- **earth, to the forearm** into the earth lug on the upper arm; its other end is at the earth lug on the forearm.

The wires on the upper arm's outer face, as they come out of the shoulder joint and go on towards the elbow. The printed clamp at the shoulder's end, by two M3 x 10; two ties through its slots, still open. Into its groove go all the wires that come out of the joint, in the order of the list above; the two ties, the pull test. From there they run between the two rows of threads to the elbow, where they hang until the next step. Beside them the earth lug: its three wires are crimped into it together only now, then it goes under its screw.

With our own boards two temperature sensors first, on one plug, glued to the bar: the one with its whole wire at the shoulder's end, the one cut to 100 mm at the elbow's, close to where the T board will sit. Together they tell the bar's length as it warms.

**Bag 79**

- 2x M3 x 10, wire clamp (its length is not settled yet): by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 1x M3 x 10, earth lug (its length is not settled yet): 0.45 N·m, thread glue on its end.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [An earth lug](rules.md#an-earth-lug), [At its zero](rules.md#at-its-zero), [Temperature sensors](rules.md#temperature-sensors).

![Step 79](79-the-wires-on-the-upper.png)

*Seen from the left.*

### Step 80

- **tap to J3**, 48 V, drawn red: from the T board at J3 (red on "+", black on "-") to J3 (its first power socket).

Plugged in now, laid before:

- **CAN A, J2 to J3** into J3 (its first CAN socket); its other end is at J2.
- **safety line, J2 to J3** into J3 (its first safety socket); its other end is at J2.
- **safety line, J3 to J4** into J3 (its second safety socket); its other end is at J4.
- **J3's CAN reference** into J3 (its first CAN socket); its other end is at the earth lug on the upper arm.

J3's plugs and its tap. The wires that came along the arm for J3 have had only their contacts until now, as they had to go through the shoulder's bore: here they get their housings, each wire in the pin that its entry on the cables' page gives, then they go in. J3's second power socket gets an empty plug, as its pins are live. Into the free CAN socket goes the second [plug that ends a CAN line](cables.md#plug-that-ends-a-can-line), made like J6's: CAN A ends here. Last one tie round the tap's two wires and the bundle that lies along the arm, where the picture shows it: it keeps the power plug, which has no latch, in its socket.

Mind: [Power plugs](rules.md#power-plugs).

![Step 80](80-j3-s-plugs-and-its.png)

*Seen from the left.*

### Step 81

In the hold behind the elbow joint, 6 cables:

1. **earth, to the forearm**, earth, green
2. **CAN B, to J4**, CAN, yellow
3. **trunk, J3 to the forearm**, 48 V, red
4. **wrist camera's USB and 5 V, to the forearm**, USB, orange
5. **CAN C, J3 to the forearm**, CAN, yellow
6. **safety line, J3 to J4**, safety line, purple

The hold behind the elbow joint: the printed clamp behind its bore, two M3 x 10 into the arm, without thread glue; two ties through its slots, still open. Into its groove go all the wires that go through the elbow, in the order of the list above. The safety line from J3's second plug, the trunk and CAN C from the T board's place come from outside, round and in with the others. The zero pin goes in once more, as a check, and comes out; the two ties, and the pull test.

**Bag 81**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 81](81-the-hold-behind-the-elbow.png)

*Seen from the left.*

### Step 82

With our own boards: the printed carrier of the elbow's T board, one piece, like a bridge over the wires on the upper arm: four M3 x 10 into the bar, without thread glue. The board will hide the wires, so before it each is pulled and measured once more. Without our boards the T that parts the trunk sits there instead, on two of the four threads.

**Bag 82**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

![Step 82](82-with-our-own-boards-the.png)

*Seen from the left.*

### Step 83


Plugged in now, laid before:

- **trunk, J2 to J3** into the T board at J3 (red on "+ in", black on "-"); its other end is at the T board at J2.
- **CAN C, J2 to J3** into the T board at J3 (its socket "CAN in"); its other end is at the T board at J2.
- **trunk, J3 to the forearm** into the T board at J3 (red on "+", black on "-"); its other end is at the forearm board.
- **CAN C, J3 to the forearm** into the T board at J3 (its socket "CAN on"); its other end is at the forearm board.
- **sensors, upper arm** into the T board at J3 (its socket "fan, NTC"); its other end is at the two temperature sensors.
- **tap to J3** into the T board at J3 (red on "+", black on "-"); its other end is at J3.

The elbow's T board onto its carrier, its parts outwards, its plugs towards the shoulder, the 48 V lugs towards the elbow: two M3 x 10 into the plastic, as at the shoulder. From its 6-pin plug come, beside the sensors' wires, two thin ones for the fan in the skin; they end in one half of a small plug and hang out until its shell comes.

**Bag 83**

- 6x M3 x 6, ring lugs onto the terminals of the T boards: 0.45 N·m, thread glue on its end.
- 2x M3 x 10, T boards at shoulder and elbow, into their printed carriers: by hand until the head sits, no thread glue: it sits in plastic, which gives, and which thread glue cracks.

Mind: [The T board's lugs](rules.md#the-t-boards-lugs).

![Step 83](83-the-elbow-s-t-board.png)

*Seen from the left.*
