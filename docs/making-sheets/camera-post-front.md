# Camera post front

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/camera-post-front.step)

**Post of the camera in front of the arm.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="camera-post-front-on-the-bed.png" alt="on the bed" width="520"> | <img src="camera-post-front-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | bench top, four wood screws 5 x 25 |
| Pieces | 1 |
| Material | ABS |
| Size | 218 x 70 x 44 mm |
| Height | 218 mm, 1090 layers of 0.2 mm |
| On the bed | 28.8 cm² |
| Weighs | about 0.11 kg, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its foot with a brim, no support. The camera's four M2.5 x 8 cut their thread into it. Two cable ties round it hold the camera's cable.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 65 mm² in 6 places, at most 2 mm from side to side.

## What the checker says

Fails: it would not come out as drawn.

- Flat levels off the 0.2 mm layer grid (mm from bed): 188.7. The slicer moves each by up to 0.10 mm.
- **Fault:** Slopes flatter than 45 degrees, which the slicer will support: 5 mm² at 171.6 mm height; 5 mm² at 171.6 mm height.
- Vertical holes outside the hole table: 4 x Ø5.5. Each must be a fit on purpose (bearing, locator, boss).
- 19 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (4 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
