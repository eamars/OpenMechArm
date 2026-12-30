# Skin, wrist: shell of the second half

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/wrist-2-shell.step)

The skin is still being worked on: this is the piece as drawn on 30 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-wrist-2-shell-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-wrist-2-shell-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on wrist bracket 2, two M3 x 10 |
| Pieces | 1 |
| Material | ABS, white |
| Size | 88.4 x 87.4 x 77.2 mm |
| Height | 88.4 mm, 442 layers of 0.2 mm |
| On the bed | 28.9 cm² |
| Weighs | about 36 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its top, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 233 mm² in 13 places, at most 15 mm from side to side.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Slopes flatter than 45 degrees, which the slicer will support: 149 mm² at 3.0 mm height.
- 18 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (1 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 30 December 2026.</sub>
