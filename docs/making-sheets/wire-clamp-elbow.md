# Wire clamp elbow

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-clamp-elbow.step)

**Wire clamp behind the elbow joint.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-clamp-elbow-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-clamp-elbow-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | upper arm's outer face, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 63.6 x 52.9 x 39.4 mm |
| Height | 39.4 mm, 197 layers of 0.2 mm |
| On the bed | 8.3 cm² |
| Weighs | about 10 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its side, no support. Two cable ties.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 25 mm² in 3 places, at most 3 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 25.9. The slicer moves each by up to 0.10 mm.
- 8 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (12 sharp, 1 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
