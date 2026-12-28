# The cameras

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model dfda4c946c600c8f88305115c7f4bb6b -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Post of the low camera, open side | 1 | Printed standing on its foot with a brim, no support. The camera's four M2.5 x 8 cut their thread into it. A cable tie round it holds the camera's cable |
| Post of the low camera, upper arm's side | 1 | As the other one, but not the same part |
| Bracket of the wrist camera | 1 | Printed standing on the lower edge of its plate with a brim, no support. The camera's four M2.5 x 8 cut their thread into it |
| Head of a shoulder camera | 2 | Printed standing on its foot, no support. The camera's four M2.5 x 8 cut their own threads into it |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| USB camera 38 mm, global shutter, trigger input | 5 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M2.5 x 8 socket head cap screw | 20 |
| M3 x 10 socket head cap screw | 6 |
| M8 x 25 socket head cap screw, class 12.9 | 2 |
| Lens M12, 2.1 mm, with a filter for infrared | 6 |
| Resistor 4.7 kΩ, 5 %, 0.125 W, with wires | 6 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 6 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Hex keys 1.5 to 8 mm, long, ball end at one side
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [base camera's USB, open side](cables.md#base-cameras-usb-open-side) | USB | the Jetson | the camera | bought as it is |
| [base camera's USB, upper arm's side](cables.md#base-cameras-usb-upper-arms-side) | USB | the USB hub | the camera | bought as it is |
| [base camera's trigger, open side](cables.md#base-cameras-trigger-open-side) | trigger | the control board (its socket "triggers") | the camera | 730 mm |
| [base camera's trigger, upper arm's side](cables.md#base-cameras-trigger-upper-arms-side) | trigger | the control board (its socket "triggers") | the camera | 440 mm |
| [mast's camera's trigger](cables.md#masts-cameras-trigger) | trigger | the control board (its socket "triggers") | the camera | 2540 mm |
| [shoulder camera's trigger, open side](cables.md#shoulder-cameras-trigger-open-side) | trigger | the T board at J2 (its socket "camera") | the camera | 570 mm |
| [shoulder camera's trigger, upper arm's side](cables.md#shoulder-cameras-trigger-upper-arms-side) | trigger | the T board at J2 (its socket "camera") | the camera | 690 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 91

Each camera first alone on the bench, at a computer, all with the same uncut cable, one of the low cameras'. The wider lens in place of its own, turned until the picture is sharp at the distance it will look at: the wrist's at about 130 mm, the others' at about 0.8 m. Then, soldered to its board, two thin wires for the trigger, to F and G, while S between them stays empty, and the resistor from F to the camera's own voltage, which holds F up. The wrist camera gets its two wires on the arm, where they already lie.

**Not there yet:** Where on the camera's board the resistor's other end goes. It has to be the camera's own supply, 1.8 to 3.3 V and never the 5 V of its cable. The maker does not say where that is found: it is measured on the first camera, while that runs, and this step then names the place.

### Step 92

The two printed camera posts onto the middle of the base plate's side edges, two M3 x 10 each, without thread glue, which cracks the plastic. The two are not alike, each belongs to its side.

**Bag 92**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 92](92-the-two-printed-camera-posts.png)

*Seen from the front and the right.*

### Step 93

If a wrist camera is wanted: its printed bracket onto the flange's ear, over the camera's wires in their slot. It slides on from outside: the wires come up through the slot between its two screws, which is open at the foot's end. Two M3 x 10, without thread glue.

**Bag 93**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 93](93-if-a-wrist-camera-is.png)

*Seen from the front and the right.*

### Step 94


Plugged in now, laid before:

- **wrist camera's USB and 5 V** into the camera; its other end is at the plug beside the forearm board.
- **wrist camera's trigger** into the camera; its other end is at the forearm board.

The camera's trigger first: its two wires soldered to F and G on the camera's board. The bracket still comes off later without unsoldering them, outwards, as it went on. Then the camera onto the bracket's seat, on its head, its USB plug up and away from the bracket; the software turns the picture. Four M2.5 x 8 through its inner four holes, 28 mm apart: they cut their own thread into the plastic, so no thread glue, and only until the board lies firm. The outer four carry nothing: the frame they sit in is made to break off, and it stays on. The room behind the camera stays free for a board. Last its plug.

**Bag 94**

- 4x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.

![Step 94](94-the-camera-s-trigger-first.png)

*Seen from the front and the right.*

### Step 95

- **base camera's USB, open side**, USB, drawn orange: from the Jetson to the camera.
- **base camera's USB, upper arm's side**, USB, drawn orange: from the USB hub to the camera.
- **base camera's trigger, open side**, trigger, drawn brown: from the control board (its socket "triggers") to the camera.
- **base camera's trigger, upper arm's side**, trigger, drawn brown: from the control board (its socket "triggers") to the camera.
- **mast's camera's trigger**, trigger, still coiled, not drawn: from the control board (its socket "triggers") to the camera.

The base's two cameras onto their posts, held like the wrist camera, on their heads, four M2.5 x 8 each. They keep their own cables. A cable tie round each post's column holds that camera's USB cable and its trigger's two wires. Both USB cables and the open side's trigger go down over the base plate's edge and lie on the bench; that trigger goes round behind the plate and up over its rear edge to the control board, the other side's stays on the plate. All three triggers share one plug there. The third is the mast's: its two wires go in with the others now, as one of them shares a contact, and stay coiled behind the base until the mast stands.

**Bag 95**

- 8x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.

![Step 95](95-the-base-s-two-cameras.png)

*Seen from the front and the right.*

### Step 96

- **shoulder camera's trigger, open side**, trigger, drawn brown: from the T board at J2 (its socket "camera") to the camera.
- **shoulder camera's trigger, upper arm's side**, trigger, drawn brown: from the T board at J2 (its socket "camera") to the camera.

Plugged in now, laid before:

- **shoulder camera's USB and 5 V, open side** into the camera; its other end is at its plug behind the base.
- **shoulder camera's USB and 5 V, upper arm's side** into the camera; its other end is at its plug behind the base.

The shoulder's two cameras. Each printed head onto its post on the yoke, by one M8 x 25 from above, 2 N·m and no thread glue, as it presses on plastic; the post does not turn along, as its own screw below is glued and six times as tight. Then each camera onto its head, held the same way as the base's. Their two fours of thin wires, coiled behind their tie at the carrier's foot, go up the yoke, each to the camera it is marked for, the longer one to the upper arm's side. A cable tie round each post, two joined end to end, holds them and the trigger's two wires, by hand and only until it holds. Only now they get their small plug with 4 pins, by the pattern, as the wrist camera's. The meter from each pin to the latching plug behind the base before it goes in: 5 V and zero changed over cost the camera. Their triggers share one plug with 2 pins, on the T board there, two wires in each contact.

Then each camera's place is measured, and again whenever it or its mount has been off: nothing brings it back to the same place.

**Bag 96**

- 8x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 2x M8 x 25: 2 N·m, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 96](96-the-shoulder-s-two-cameras.png)

*Seen from the rear and the right.*
