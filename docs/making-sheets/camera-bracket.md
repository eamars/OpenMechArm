# Camera bracket

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/camera-bracket.step)

**Bracket of the wrist camera.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="camera-bracket-on-the-bed.png" alt="on the bed" width="520"> | <img src="camera-bracket-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the tool flange's ear, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 57.3 x 47.7 x 20.4 mm |
| Height | 47.69 mm, 238 layers of 0.2 mm |
| On the bed | 3.5 cm² |
| Weighs | about 11 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on the lower edge of its plate with a brim, no support. The camera's four M2.5 x 8 cut their thread into it.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 75 mm² in 6 places, at most 3 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 6.7. The slicer moves each by up to 0.10 mm.
- 13 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (10 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
