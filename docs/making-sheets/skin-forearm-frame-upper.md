# Skin, forearm: frame, upper half

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/forearm-frame-upper.step)

The skin is still being worked on: this is the piece as drawn on 28 December 2026, and it may change.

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
| Height | 35 mm, 175 layers of 0.2 mm |
| On the bed | 3.6 cm² |
| Weighs | about 14 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on the thin strip that goes round the elbow, with a brim; the rail beside it on support. Five inserts.

Measured: 1592 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 195 mm² in 12 places, at most 14 mm from side to side.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Levels closer than one layer (mm): 19.9 / 20.0, 24.9 / 25.0. One of them vanishes in the slice.
- Flat levels off the 0.2 mm layer grid (mm from bed): 13.7, 19.7, 19.9, 24.9. The slicer moves each by up to 0.10 mm.
- Round hole through a downward-facing ceiling (h, hole dia): 21.0 / 4.7, 31.0 / 3.4. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- 24 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (6 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 28 December 2026.</sub>
