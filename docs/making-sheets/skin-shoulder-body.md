# Skin, shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/shoulder-body.step)

The skin is still being worked on: this is the piece as drawn on 29 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-shoulder-body-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-shoulder-body-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the shoulder bracket's upright, three M3 x 10 from behind; carries two light boards and the fan |
| Pieces | 1 |
| Material | ABS, white |
| Size | 133.6 x 123.5 x 115 mm |
| Height | 115 mm, 575 layers of 0.2 mm |
| On the bed | 116.7 cm² |
| Weighs | about 83 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its back wall, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 190 mm² in 28 places, at most 5 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 51.1, 57.9. The slicer moves each by up to 0.10 mm.
- 92 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (2 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
