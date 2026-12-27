# The elbow and the forearm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 278737613b46417c4207f165af4056b4 -->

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
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [48 V, to the converter](cables.md#48-v-to-the-converter) | 48 V | the forearm board (red on "+ converter", black on "- converter") | the converter board (red on "48 V +", black on "48 V 0") | 140 mm |
| [24 V, from the converter](cables.md#24-v-from-the-converter) | 24 V | the converter board (blue on "24 V +", white on "24 V 0", blue on "run") | the forearm board (its socket "converter 24 V") | 280 mm |
| [sensors, forearm](cables.md#sensors-forearm) | other | the two temperature sensors | the forearm board (its socket "fan, heat") | 100 mm and 250 mm, their own wires |
| [fan's plug, forearm, from the board](cables.md#sensors-forearm) | other | fan's plug, forearm | the forearm board (its socket "fan, heat") | 310 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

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
- **sensors, forearm**, other, drawn grey: from the two temperature sensors to the forearm board (its socket "fan, heat").

On the forearm's bar, its long flat part between the elbow and the fork, with our own boards first two temperature sensors glued to it with epoxy, one at each end. Then the converter on its heat pad, its small board already on its pins and facing outwards, four screws without washers in that board's cut-out corners: crosswise, all four to about half first, then to their full torque, and dry. They get their thread glue in a second round, when the wrist comes onto the forearm. The printed wire clamp, two M3 x 10, without thread glue: before it goes on, two ties through the slots at the end of its long arm, still open, their heads on the side away from the converter, as beside the converter none can be pushed through any more.

**Bag 45**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 4x M3 x 20: 0.45 N·m, thread glue on its end: the first time dry, as the heat pad still gives; the thread glue goes on in the second round.

Mind: [Temperature sensors](rules.md#temperature-sensors).

![Step 45](45-on-the-forearm-s-bar.png)

*Seen from the right.*
