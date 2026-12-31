# T board carrier shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/T-board-carrier-shoulder.step)

**Carrier of the shoulder's T board, with the wire clamp at the joint's bore.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="T-board-carrier-shoulder-on-the-bed.png" alt="on the bed" width="520"> | <img src="T-board-carrier-shoulder-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | right edge of the shoulder bracket's foot, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 86.6 x 61.6 x 14.2 mm |
| Height | 14.2 mm, 71 layers of 0.2 mm |
| On the bed | 2.0 cm² |
| Weighs | about 17 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying, the board's side up, with support from the bed under its frame. Two pads on it press on the joint's back. The board's two M3 x 10 cut their thread into it.

Measured: 2253 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 53 mm² in 3 places, at most 2 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Round hole through a downward-facing ceiling (h, hole dia): 2.6 / 6.0. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- Flat ceilings bridging more than 20 mm (h, area mm2, short span mm): 2.6 / 2203 / 61.6.
- 17 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (8 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 1 January 2027.</sub>
