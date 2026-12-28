# Wire clamp base

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/wire-clamp-base.step)

**Wire clamp below the base joint.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="wire-clamp-base-on-the-bed.png" alt="on the bed" width="520"> | <img src="wire-clamp-base-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | in the base plate's cable hole and out to the open side, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 71.8 x 52 x 21 mm |
| Height | 21 mm, 105 layers of 0.2 mm |
| On the bed | 11.8 cm² |
| Weighs | about 18 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its foot, with support from the bed under the ears and the lip. Two cable ties hold the bare wires against its column, a third holds J1's plug wire beside them.

Measured: 1330 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 143 mm² in 5 places, at most 5 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 17.5. The slicer moves each by up to 0.10 mm.
- Round hole through a downward-facing ceiling (h, hole dia): 12.0 / 3.4. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- Flat ceilings bridging more than 20 mm (h, area mm2, short span mm): 12.0 / 1334 / 37.0.
- 8 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
