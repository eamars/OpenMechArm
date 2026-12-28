# T board carrier shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/T-board-carrier-shoulder.step)

**Carrier of the shoulder's T board, with the wire clamp at the joint's bore.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="T-board-carrier-shoulder-on-the-bed.png" alt="on the bed" width="520"> | <img src="T-board-carrier-shoulder-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | rear edge of the shoulder bracket's foot, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 60.8 x 60 x 14.2 mm |
| Height | 14.2 mm, 71 layers of 0.2 mm |
| On the bed | 1.1 cm² |
| Weighs | about 15 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying, the board's side up, with support from the bed under its frame. Two pads on it press on the joint's back. The board's two M3 x 10 cut their thread into it.

Measured: 2090 mm² hang over the bed, flatter than 45 degrees, and need support from it.

The printer bridges 119 mm² in 4 places, at most 20 mm from side to side.

5 mm² hang over the part itself, flatter than 45 degrees, and nothing holds them: support grows from the bed only. To be drawn differently.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Levels closer than one layer (mm): 3.5 / 3.6, 6.5 / 6.6. One of them vanishes in the slice.
- Flat levels off the 0.2 mm layer grid (mm from bed): 3.5, 6.5. The slicer moves each by up to 0.10 mm.
- Round hole through a downward-facing ceiling (h, hole dia): 2.6 / 6.0. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- Flat ceilings bridging more than 20 mm (h, area mm2, short span mm): 2.6 / 2077 / 55.0.
- 16 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (8 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
