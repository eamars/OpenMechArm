# Wire cradle wrist

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-cradle-wrist.step)

**Wire cradle between J5 and J6.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-cradle-wrist-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-cradle-wrist-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | wrist bracket 2, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 38 x 32 x 14.6 mm |
| Height | 38 mm, 190 layers of 0.2 mm |
| On the bed | 1.0 cm² |
| Weighs | about 2 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its two ears, with a little support from the bed under both sides of its groove. Three cable ties: two in its groove, one at the finger.

Measured: 18 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 172 mm² in 5 places, at most 17 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 9.5, 10.5. The slicer moves each by up to 0.10 mm.
- 11 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (9 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
