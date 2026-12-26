# The elbow and the forearm

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp in the forearm for the elbow and J4 | 1 | Printed lying on its side, with support from the bed under the block for the elbow's wires. Two cable ties for the elbow's wires, two at the end of its arm for J4's |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Joint motor, 80 mm, gear ratio 101, with brake | 1 | bought |
| Polyurethane disc Ø70 x 20, hole Ø8, 80 Shore A | 1 | bought |
| Forearm | 1 | CNC, 6061-T651, as machined |
| Converter 48 to 24 V, 300 W half-brick | 1 | bought |
| Converter's board: its large capacitors, and what keeps it off | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 2 |
| M3 x 20 socket head cap screw, class 12.9 | 16 |
| M3 x 20 socket head cap screw | 4 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 2 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Heat pad 61 x 58, 0.5 mm | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Centring plug with two ends, for bores of Ø13.0 then Ø13.5, and of Ø10.8 then Ø11.0
- Files, flat and half-round, second cut
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Zero pin Ø4 x 60, needle roller, bearing steel
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [48 V, to the converter](cables.md#48-v-to-the-converter) | 48 V | the forearm board (red on "+ converter", black on "- converter") | the converter board (red on "48 V +", black on "48 V 0") | measured in place |
| [24 V, from the converter](cables.md#24-v-from-the-converter) | 24 V | the converter board (blue on "24 V +", white on "24 V 0", blue on "run") | the forearm board (its socket "converter 24 V") | as its entry says |
| [sensors and fan, forearm](cables.md#sensors-and-fan-forearm) | other | the two temperature sensors | the forearm board (its socket "fan, heat") | as its entry says |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 43

The elbow joint into the upper arm from outside, its sockets towards the forearm's end and about 40° down, as drawn. Screws from the inner face: the forearm will cover them.

**Bag 43**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 43](43-the-elbow-joint-into-the.png)

*Seen from the front and the left.*

### Step 44

The elbow's stop disc, 70 mm wide, over the end of its screw, which stands out of the upper arm near the shoulder, and glued to the arm with epoxy, both faces roughened with the file and wiped. Then the forearm onto the elbow joint. The centring plug, a turned pin with a thick and a thin end, goes with its thin end through the forearm's middle hole into the joint's bore and stays there until all screws are tight; no wire goes through the elbow before that. Now the elbow joint to its zero, while all its sockets are still free: on the bench lead and the service lead, somebody holding the forearm, until the zero pin goes through upper arm and forearm.

**Bag 44**

- 16x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 44](44-the-elbow-s-stop-disc.png)

*Seen from the front and the right.*

### Step 45

- **48 V, to the converter**, 48 V, drawn red: from the forearm board (red on "+ converter", black on "- converter") to the converter board (red on "48 V +", black on "48 V 0").
- **24 V, from the converter**, 24 V, drawn blue: from the converter board (blue on "24 V +", white on "24 V 0", blue on "run") to the forearm board (its socket "converter 24 V").
- **sensors and fan, forearm**, other, not drawn: from the two temperature sensors to the forearm board (its socket "fan, heat").

On the forearm's bar, its long flat part between the elbow and the fork, with our own boards first two temperature sensors glued to it with epoxy, one at each end. Then the converter on its heat pad, its small board already on its pins and facing outwards, four screws without washers in that board's cut-out corners: crosswise, all four to about half first, then to their full torque, and dry. They get their thread glue in a second round, when the wrist comes onto the forearm. The printed wire clamp, two M3 x 10, without thread glue: before it goes on, two ties through the slots at the end of its long arm, still open, their heads on the side away from the converter, as beside the converter none can be pushed through any more.

**Bag 45**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 4x M3 x 20: 0.45 N·m, thread glue on its end: the first time dry, as the heat pad still gives; the thread glue goes on in the second round.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [Temperature sensors](rules.md#temperature-sensors).

![Step 45](45-on-the-forearm-s-bar.png)

*Seen from the right.*
