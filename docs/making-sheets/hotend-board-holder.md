# Hotend board holder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/hotend-board-holder.step)

**Holder of the hotend's board.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="hotend-board-holder-on-the-bed.png" alt="on the bed" width="520"> | <img src="hotend-board-holder-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the hotend tool, under the heads of the cooling fan's two upper screws, M3 x 30 |
| Pieces | none yet: later |
| Material | ABS |
| Size | 47.6 x 16.4 x 6.6 mm |
| Height | 6.6 mm, 33 layers of 0.2 mm |
| On the bed | 3.2 cm² |
| Weighs | about 2 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on the face that touches the fan, no support. The board's two M3 x 10 cut their thread into it. A cable tie round it holds the wires of the heater's sensor.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 16 mm² in 1 place, at most 3 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- 4 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (1 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 25 December 2026.</sub>
