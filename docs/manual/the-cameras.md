# The cameras

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 266f498456b5d09ed3566e5cdc5d61d2 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Bracket of the wrist camera | 1 | Printed standing on its long edge beside the first screw, with a brim, no support. Five M2 x 6 cut their thread into it: four for the camera's own board, one that holds its head. To be measured on the camera before it is printed: how deep the head is |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| USB camera, its lens head of 8.5 x 8.5 mm on a flat cable of 175 mm, its board 30 x 15 mm with four holes | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M2 x 6 socket head cap screw | 5 |
| M3 x 10 socket head cap screw | 2 |
| Resistor 4.7 kΩ, 5 %, 0.125 W, with wires | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Hex keys 1.5 to 8 mm, long, ball end at one side

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 96

The bench's two cameras, first alone at a computer, both with the front camera's uncut cable. Each lens is turned until the picture is sharp at about 0.8 m, the distance it will look at. Then, soldered to its board, two thin wires for the trigger, to F and G, while S between them stays empty, and the resistor from F to the camera's own voltage, which holds F up.

**Not there yet:** Where on the camera's board the resistor's other end goes. It has to be the camera's own supply, 1.8 to 3.3 V and never the 5 V of its cable. The maker does not say where that is found: it is measured on the first camera, while that runs, and this step then names the place.

### Step 97

The wrist's camera onto its printed mount, on the bench. Its lens head and its small board hang together by a flat cable. This comes out of its connector on the board now, once; how that opens, the camera itself shows. The head goes into the seat on top of the wall, from the front, the flat cable to the side where the seat is open, and one M2 x 6 from the side holds it: only until it no longer moves. The cable's free end goes down the wall, through the slit in the shelf and back into its connector, the same side up as before. Then the board under the shelf, in from outside, the socket for its plug towards the foot, and what the cable is longer rolled up between the two, in wide bends and never folded sharply: four M2 x 6 through the board's holes. All five screws cut their own thread into the plastic: no thread glue. From now on camera and mount are one piece.

**Bag 97**

- 5x M2 x 6, the wrist camera's board, four, and its head, one, in their printed bracket: by hand until the head sits, no thread glue: they cut their own thread into the plastic: only until board and head lie firm.

![Step 97](97-the-wrist-s-camera-onto.png)

*Seen from the rear and the right.*

### Step 98


Plugged in now, laid before:

- **wrist camera's USB and 5 V** into the camera; its other end is at the plug beside the forearm board.

The camera and its mount onto the flange's ear. First, with the mount held beside the ear, the four wires, which come up out of their slot, go through the opening in its foot, and their plug into the camera's board. Then the mount onto the ear, from outside, the wires drawn along without a kink: two M3 x 10, without thread glue. It comes off the same way, two screws and one plug. An arm without this camera goes without these two steps.

**Bag 98**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 98](98-the-camera-and-its-mount.png)

![Step 98, the wires](98-the-camera-and-its-mount-wires.png)

*Seen from the front and the right.*
