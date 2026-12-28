# Wire clamp behind J4

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-clamp-behind-J4.step)

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-clamp-behind-J4-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-clamp-behind-J4-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | forearm end wall, from behind, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 92.6 x 46.1 x 28 mm |
| Height | 46.1 mm, 230 layers of 0.2 mm |
| On the bed | 10.0 cm² |
| Weighs | about 13 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its long back edge, with a little support from the bed under the column's head. An arm along J4 to a column on its axis, 22 behind it. Leaves with the wrist. Two cable ties.

Measured: 88 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 110 mm² in 7 places, at most 4 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 38.3, 40.1, 46.1. The slicer moves each by up to 0.10 mm.
- 18 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (4 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
