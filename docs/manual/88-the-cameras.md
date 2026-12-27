# The cameras

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 268d332375630f6637c4655b4b77852e -->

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
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Hex keys 1.5 to 8 mm, long, ball end at one side
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [base camera's USB, open side](cables.md#base-cameras-usb-open-side) | USB | the Jetson | the camera | bought as it is |
| [base camera's USB, upper arm's side](cables.md#base-cameras-usb-upper-arms-side) | USB | the USB hub | the camera | bought as it is |
| [base camera's trigger, open side](cables.md#base-cameras-trigger-open-side) | trigger | the control board (its socket "triggers") | the camera | measured in place |
| [base camera's trigger, upper arm's side](cables.md#base-cameras-trigger-upper-arms-side) | trigger | the control board (its socket "triggers") | the camera | measured in place |
| [shoulder camera's trigger, open side](cables.md#shoulder-cameras-trigger-open-side) | trigger | the T board at J2 (its socket "camera") | the camera | measured in place |
| [shoulder camera's trigger, upper arm's side](cables.md#shoulder-cameras-trigger-upper-arms-side) | trigger | the T board at J2 (its socket "camera") | the camera | measured in place |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 88

Each camera first alone on the bench, at a computer, all with the same uncut cable, one of the low cameras'. The wider lens in place of its own, turned until the picture is sharp at the distance it will look at: the wrist's at about 130 mm, the others' at about 0.8 m. Then, soldered to its board, two thin wires for the trigger, to F and G, while S between them stays empty, and the resistor that pulls F up to the camera's own voltage: where on the board that is fetched, the first camera shows. The wrist camera gets its two wires on the arm, where they already lie.

**Its wires are being redrawn:** see [the first page](README.md).

### Step 89

The two printed camera posts onto the middle of the base plate's side edges, two M3 x 10 each, without thread glue, which cracks the plastic. The two are not alike, each belongs to its side.

**Bag 89**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 89](89-the-two-printed-camera-posts.png)

*Seen from the front and the right.*

### Step 90

If a wrist camera is wanted: its printed bracket onto the flange's ear, over the camera's wires in their slot. It slides on from outside: the wires come up through the slot between its two screws, which is open at the foot's end. Two M3 x 10, without thread glue.

**Bag 90**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 90](90-if-a-wrist-camera-is.png)

*Seen from the front and the right.*

### Step 91


Plugged in now, laid before:

- **wrist camera's USB and 5 V** into the camera; its other end is at the plug beside the forearm board.
- **wrist camera's trigger** into the camera; its other end is at the forearm board.

The camera's trigger first: its two wires soldered to F and G on the camera's board. The bracket still comes off later without unsoldering them, outwards, as it went on. Then the camera onto the bracket's seat, on its head, its USB plug up and away from the bracket; the software turns the picture. Four M2.5 x 8 through its inner four holes, 28 mm apart: they cut their own thread into the plastic, so no thread glue, and only until the board lies firm. The outer four carry nothing: the frame they sit in is made to break off, and it stays on. The room behind the camera stays free for a board. Last its plug.

**Bag 91**

- 4x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 91](91-the-camera-s-trigger-first.png)

*Seen from the front and the right.*

### Step 92

- **base camera's USB, open side**, USB, drawn orange: from the Jetson to the camera.
- **base camera's USB, upper arm's side**, USB, drawn orange: from the USB hub to the camera.
- **base camera's trigger, open side**, trigger, drawn brown: from the control board (its socket "triggers") to the camera.
- **base camera's trigger, upper arm's side**, trigger, drawn brown: from the control board (its socket "triggers") to the camera.

The base's two cameras onto their posts, held like the wrist camera, on their heads, four M2.5 x 8 each. They keep their own cables. A cable tie round each post's column holds that camera's USB cable and its trigger's two wires. Both USB cables and the open side's trigger go down over the base plate's edge and lie on the bench; that trigger goes round behind the plate and up over its rear edge to the control board, the other side's stays on the plate.

**Bag 92**

- 8x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 92](92-the-base-s-two-cameras.png)

*Seen from the front and the right.*

### Step 93

- **shoulder camera's trigger, open side**, trigger, drawn brown: from the T board at J2 (its socket "camera") to the camera.
- **shoulder camera's trigger, upper arm's side**, trigger, drawn brown: from the T board at J2 (its socket "camera") to the camera.

Plugged in now, laid before:

- **shoulder camera's USB and 5 V, open side** into the camera; its other end is at its plug behind the base.
- **shoulder camera's USB and 5 V, upper arm's side** into the camera; its other end is at its plug behind the base.

The shoulder's two cameras. Each printed head onto its post on the yoke, by one M8 x 25 from above, 2 N·m and no thread glue, as it presses on plastic; the post does not turn along, as its own screw below is glued and six times as tight. Then each camera onto its head, held the same way as the base's. Their two fours of thin wires, coiled beside the foot since the base joint, go up the yoke, each to the camera it is marked for, the longer one to the upper arm's side, and only now get their small plug with 4 pins, by the pattern, as the wrist camera's. The meter from each pin to the latching plug behind the base before it goes in: 5 V and zero changed over cost the camera. Their triggers share one plug with 2 pins, on the T board there, two wires in each contact.

Then each camera's place is measured, and again whenever it or its mount has been off: nothing brings it back to the same place.

**Bag 93**

- 8x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 2x M8 x 25: 2 N·m, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

**Its wires are being redrawn:** see [the first page](README.md).

![Step 93](93-the-shoulder-s-two-cameras.png)

*Seen from the rear and the right.*
