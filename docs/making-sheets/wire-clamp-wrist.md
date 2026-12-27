# Wire clamp wrist

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-clamp-wrist.step)

**Wire clamp behind J5.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-clamp-wrist-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-clamp-wrist-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | wrist bracket 1, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 73.5 x 44 x 30 mm |
| Height | 44 mm, 220 layers of 0.2 mm |
| On the bed | 9.6 cm² |
| Weighs | about 8 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its side, no support. Two cable ties. The lower screw's key goes through its whole length.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 380 mm² in 5 places, at most 4 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 10.3, 12.1, 18.1. The slicer moves each by up to 0.10 mm.
- 10 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (11 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
