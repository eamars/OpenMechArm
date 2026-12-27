# Skin, forearm: rim, lower half

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/forearm-rim-lower.step)

The skin is still being worked on: this is the piece as drawn on 27 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-forearm-rim-lower-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-forearm-rim-lower-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | round the elbow, two M3 x 10 into the frame |
| Pieces | 1 |
| Material | ABS, white |
| Size | 97.7 x 49.9 x 38.8 mm |
| Height | 38.8 mm, 194 layers of 0.2 mm |
| On the bed | 3.9 cm² |
| Weighs | about 13 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its ring, with a little support along its straight end. One insert.

Measured: 107 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 547 mm² in 9 places, at most 18 mm from side to side.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Levels closer than one layer (mm): 28.7 / 28.8. One of them vanishes in the slice.
- Flat levels off the 0.2 mm layer grid (mm from bed): 28.7. The slicer moves each by up to 0.10 mm.
- Round hole through a downward-facing ceiling (h, hole dia): 3.8 / 9.0, 4.4 / 3.4. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- Flat ceilings bridging more than 20 mm (h, area mm2, short span mm): 3.8 / 472 / 38.5, 28.8 / 8 / 47.9.
- 10 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (8 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
