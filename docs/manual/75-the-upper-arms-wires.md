# The upper arm's wires

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp at the upper arm's shoulder end | 1 | drawn with the shoulder's new metal |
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
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Power plug, two pins | 1 |

## Tools

- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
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
| [J3's CAN reference](cables.md#j3s-can-reference) | CAN reference | J3 (its first CAN socket) | the earth lug on the upper arm | 320 mm |
| [sensors and fan, upper arm](cables.md#sensors-and-fan-upper-arm) | other | the two temperature sensors | the T board at J3 (its socket "fan, NTC") | bought as it is |
| [tap to J3](cables.md#tap-to-j3) | 48 V | the T board at J3 (red on "+", black on "-") | J3 (its first power socket) | 230 mm |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 75

- **J3's CAN reference**, CAN reference, drawn black: from J3 (its first CAN socket) to the earth lug on the upper arm.
- **sensors and fan, upper arm**, other, not drawn: from the two temperature sensors to the T board at J3 (its socket "fan, NTC").

Plugged in now, laid before:

- **earth, to the upper arm** into the earth lug on the upper arm; its other end is at the earth lug on the shoulder bracket.
- **earth, to the forearm** into the earth lug on the upper arm; its other end is at the earth lug on the forearm.

The wires on the upper arm's outer face, out of the shoulder joint and on towards the elbow: into the clamp at the shoulder's end, two ties, the pull test, then between the two rows of threads. The earth lug beside them.

With our own boards two temperature sensors first, glued to the bar, one at each end: together they tell its length as it warms.

**Bag 75**

- 4x M3 x 10, wire clamp (first value), trunk T (first value): by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 1x M3 x 10, earth lug (first value): 0.45 N·m, thread glue on its end.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [An earth lug](rules.md#an-earth-lug), [At its zero](rules.md#at-its-zero), [Temperature sensors](rules.md#temperature-sensors).

![Step 75](75-the-wires-on-the-upper.png)

*Seen from the left.*

### Step 76

- **tap to J3**, 48 V, drawn red: from the T board at J3 (red on "+", black on "-") to J3 (its first power socket).

Plugged in now, laid before:

- **CAN A, J2 to J3** into J3 (its first CAN socket); its other end is at J2.
- **safety line, J2 to J3** into J3 (its first safety socket); its other end is at J2.
- **safety line, J3 to J4** into J3 (its second safety socket); its other end is at J4.
- **J3's CAN reference** into J3 (its first CAN socket); its other end is at the earth lug on the upper arm.

J3's plugs and its tap. J3's second power socket gets an empty plug, as its pins are live. A tie round the tap and the thick bundle, just before this turns into the clamp behind the bore. Into the free CAN socket the second [plug that ends a CAN line](cables.md#plug-that-ends-a-can-line), as at J6: CAN A ends here.

Mind: [Power plugs](rules.md#power-plugs).

![Step 76](76-j3-s-plugs-and-its.png)

*Seen from the left.*

### Step 77

The hold behind the elbow joint: the printed clamp behind its bore, two M3 x 10 into the arm, without thread glue, the wires into its groove, the safety line's from J3's second plug round and in with them, two ties, and the pull test.

**Bag 77**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test).

![Step 77](77-the-hold-behind-the-elbow.png)

*Seen from the left.*

### Step 78

With our own boards: on the upper arm the printed bridge, one piece, over the wires that are already there, instead of the T: four M3 x 10 into the bar, without thread glue. The board will hide them.

**Bag 78**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 78](78-with-our-own-boards-on.png)

*Seen from the left.*

### Step 79


Plugged in now, laid before:

- **trunk, J2 to J3** into the T board at J3 (red on "+ in", black on "-"); its other end is at the T board at J2.
- **CAN C, J2 to J3** into the T board at J3 (its socket "CAN in"); its other end is at the T board at J2.
- **trunk, J3 to the forearm** into the T board at J3 (red on "+", black on "-"); its other end is at the forearm board.
- **CAN C, J3 to the forearm** into the T board at J3 (its socket "CAN on"); its other end is at the forearm board.
- **sensors and fan, upper arm** into the T board at J3 (its socket "fan, NTC"); its other end is at the two temperature sensors.
- **tap to J3** into the T board at J3 (red on "+", black on "-"); its other end is at J3.

The elbow's T board onto the bridge, its parts outwards, its plugs towards the shoulder, the 48 V lugs towards the elbow: two M3 x 10 into the plastic, as at the shoulder.

**Bag 79**

- 6x M3 x 6, ring lugs onto the terminals of the T boards: 0.45 N·m, thread glue on its end.
- 2x M3 x 10, T boards at shoulder and elbow, into their printed carriers: by hand until the head sits, no thread glue: it sits in plastic, which gives, and which thread glue cracks.

Mind: [The T board's lugs](rules.md#the-t-boards-lugs).

![Step 79](79-the-elbow-s-t-board.png)

*Seen from the left.*
