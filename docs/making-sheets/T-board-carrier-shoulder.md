# T board carrier shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/T-board-carrier-shoulder.step)

**Carrier of the shoulder's T board, with the wire clamp at the joint's bore.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="T-board-carrier-shoulder-on-the-bed.png" alt="on the bed" width="520"> | <img src="T-board-carrier-shoulder-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | rear edge of the shoulder bracket's foot, three M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 54.5 x 54.4 x 14.2 mm |
| Height | 54.4 mm, 272 layers of 0.2 mm |
| On the bed | 3.6 cm² |
| Weighs | about 9 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its foot with a brim, no support. The board's two M3 x 10 cut their thread into it.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 310 mm² in 15 places, at most 5 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 46.85, 48.65. The slicer moves each by up to 0.05 mm.
- 24 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (6 sharp, 6 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
