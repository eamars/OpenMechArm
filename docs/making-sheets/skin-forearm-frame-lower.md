# Skin, forearm: frame, lower half

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/forearm-frame-lower.step)

The skin is still being worked on: this is the piece as drawn on 29 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-forearm-frame-lower-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-forearm-frame-lower-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | round the forearm's lower edge; front, rim and back shell tie it to the upper half |
| Pieces | 1 |
| Material | ABS, black |
| Size | 112.2 x 47.2 x 35 mm |
| Height | 35 mm, 175 layers of 0.2 mm |
| On the bed | 3.6 cm² |
| Weighs | about 10 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts.

Measured: 1024 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 178 mm² in 13 places, at most 20 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 13.7, 19.7, 21.9, 23.7. The slicer moves each by up to 0.10 mm.
- 16 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (6 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
