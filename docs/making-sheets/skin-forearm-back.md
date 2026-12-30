# Skin, forearm: back

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/forearm-back.step)

The skin is still being worked on: this is the piece as drawn on 30 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-forearm-back-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-forearm-back-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | the deep shell over the forearm's board, four M3 x 10; carries two light boards |
| Pieces | 1 |
| Material | ABS, white |
| Size | 233.3 x 99 x 73.9 mm |
| Height | 233.3 mm, 1166 layers of 0.2 mm |
| On the bed | 4.2 cm² |
| Weighs | about 82 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its open end at the wrist, with a wide brim, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 1238 mm² in 18 places, at most 20 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 26.45, 32.15, 65.45, 71.15, 77.1, 231.3, 233.3. The slicer moves each by up to 0.10 mm.
- 60 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (8 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 30 December 2026.</sub>
