# The elbow and the forearm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 11efbcc378183a82f26e7c9083c009a3 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp in the forearm for the elbow | 1 | Printed standing on its foot, no support. Two cable ties |
| Board spacer, 8 mm high | 4 | Its chamfer goes to the metal. An M3 x 20 through board and spacer into the bar |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Joint motor, 80 mm, gear ratio 101, with brake | 1 | bought |
| Polyurethane disc Ø70 x 20, hole Ø8, 80 Shore A | 1 | bought |
| Forearm | 1 | CNC, 6061-T651, as machined |
| Disc magnet Ø5 x 3, N35 or stronger, magnetised through its thickness | 1 | bought |
| Forearm board: processor, tool switch, four fuses, 5 V, motion sensor, lights | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 2 |
| M3 x 20 socket head cap screw, class 12.9 | 16 |
| M3 x 20 socket head cap screw | 4 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 2 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Pin gauges Ø10.77, 10.75 and 10.73, 50 long, hardened steel, one of each
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Files, flat and half-round, second cut
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Zero pin Ø4 x 60, needle roller, bearing steel
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Slim long-nose pliers, straight, about 200 mm long: 3 mm at the tip, no thicker than 7 mm at 60 mm and 14 mm at 130 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [sensors, forearm](cables.md#sensors-forearm) | other | the two temperature sensors | the forearm board (its socket "sensors") | 100 mm and 180 mm, their own wires |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 47

The elbow joint into the upper arm from outside, its sockets towards the forearm's end and about 40° down, as drawn. Screws from the inner face: the forearm will cover them.

**Bag 47**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 47](47-the-elbow-joint-into-the.png)

*Seen from the front and the left.*

### Step 48

The elbow's stop disc, 70 mm wide, over the end of its screw, which stands out of the upper arm near the shoulder, and glued to the arm with epoxy, both faces roughened with the file and wiped. Then the forearm onto the elbow joint. The thin centring pin goes through the forearm's middle hole into the joint's bore and stays there until all screws are tight. Here too the largest of the three that slides into the bore by hand, 10.77, 10.75 or 10.73 mm, with tape round its last 4 mm. Then it comes out; no wire goes through the elbow before that. Now the elbow joint to its zero, while all its sockets are still free: on the bench lead and the service lead, somebody holding the forearm, until the zero pin goes through upper arm and forearm. J3's magnet is glued into the forearm's inner face before that, and stands 1.5 mm out of it.

**Bag 48**

- 16x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 48](48-the-elbow-s-stop-disc.png)

*Seen from the front and the right.*

### Step 49

- **sensors, forearm**, other, drawn grey: from the two temperature sensors to the forearm board (its socket "sensors").

On the forearm's bar, its long flat part between the elbow and the fork. With our own boards first two temperature sensors, glued to it with epoxy, one at each end. Then, close to the elbow, the printed wire clamp, two M3 x 10, without thread glue; before it goes on, two ties through its slots, open.

**Bag 49**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Temperature sensors](rules.md#temperature-sensors).

![Step 49](49-on-the-forearm-s-bar.png)

![Step 49, the wires](49-on-the-forearm-s-bar-wires.png)

*Seen from the right.*

### Step 50


Plugged in now, laid before:

- **sensors, forearm** into the forearm board (its socket "sensors"); its other end is at the two temperature sensors.

With our own boards: the forearm board, on four printed spacers, 8 mm high, over their threads in the bar, the edge with its row of fuses up. An M3 x 20 through board and spacer at each, lightly, and without thread glue, which cracks the plastic: so tighten them once more after the first weeks. The two sensors' 10-pin plug goes into the board's lower edge, with the slim pliers. All other plugs come from the front, over the board, so nothing has to go behind it. The four fuses stay out for now.

**Bag 50**

- 4x M3 x 20: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 50](50-with-our-own-boards-the.png)

![Step 50, the wires](50-with-our-own-boards-the-wires.png)

*Seen from the right.*
