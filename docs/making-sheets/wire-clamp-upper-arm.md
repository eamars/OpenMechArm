# Wire clamp upper arm

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-clamp-upper-arm.step)

**Wire clamp at the upper arm's shoulder end.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-clamp-upper-arm-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-clamp-upper-arm-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | upper arm, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 24 x 15.6 x 11.6 mm |
| Height | 11.6 mm, 58 layers of 0.2 mm |
| On the bed | 3.2 cm² |
| Weighs | about 2 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its foot, no support. Two cable ties.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 53 mm² in 2 places, at most 3 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 5.85. The slicer moves each by up to 0.05 mm.
- 4 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (4 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
