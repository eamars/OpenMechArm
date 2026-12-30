# Skin, shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/shoulder-body.step)

The skin is still being worked on: this is the piece as drawn on 30 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-shoulder-body-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-shoulder-body-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the shoulder bracket's upright, three M3 x 10 from behind; carries two light boards and the fan |
| Pieces | 1 |
| Material | ABS, white |
| Size | 136.5 x 115 x 113 mm |
| Height | 115 mm, 575 layers of 0.2 mm |
| On the bed | 128.8 cm² |
| Weighs | about 94 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its back wall. One small spot high up hangs free and gets support from the bed, nothing else.

Measured: 12 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 186 mm² in 27 places, at most 6 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 36.1, 48.5, 51.35, 74.65, 90.35. The slicer moves each by up to 0.10 mm.
- 101 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (5 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 30 December 2026.</sub>
