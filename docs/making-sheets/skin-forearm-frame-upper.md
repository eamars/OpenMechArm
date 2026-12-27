# Skin, forearm: frame, upper half

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/forearm-frame-upper.step)

The skin is still being worked on: this is the piece as drawn on 27 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-forearm-frame-upper-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-forearm-frame-upper-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the forearm, two M3 x 10 |
| Pieces | 1 |
| Material | ABS, black |
| Size | 149 x 47.2 x 35 mm |
| Height | 47.2 mm, 236 layers of 0.2 mm |
| On the bed | 13.8 cm² |
| Weighs | about 14 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its outer side, with about 6 cm² of support. Five inserts.

Measured: 299 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 277 mm² in 14 places, at most 19 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 3.3, 7.3, 11.3, 14.3, 16.3, 16.9, 20.3, 20.7. The slicer moves each by up to 0.10 mm.
- Round hole through a downward-facing ceiling (h, hole dia): 3.6 / 4.7, 8.8 / 3.4. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- 25 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (14 sharp, 4 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
