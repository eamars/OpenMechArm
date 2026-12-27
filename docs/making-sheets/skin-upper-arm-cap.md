# Skin, upper arm: cap

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/upper-arm-cap.step)

The skin is still being worked on: this is the piece as drawn on 27 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-upper-arm-cap-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-upper-arm-cap-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | over the shoulder joint's end, three M3 x 10 into the frame |
| Pieces | 1 |
| Material | ABS, white |
| Size | 116 x 116 x 42 mm |
| Height | 42 mm, 210 layers of 0.2 mm |
| On the bed | 74.8 cm² |
| Weighs | about 44 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying flat, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 1136 mm² in 38 places, at most 20 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Round hole through a downward-facing ceiling (h, hole dia): 33.21 / 111.98. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- Flat ceilings bridging more than 20 mm (h, area mm2, short span mm): 33.2 / 4 / 112.0.
- Vertical holes outside the hole table: 1 x Ø112. Each must be a fit on purpose (bearing, locator, boss).
- Bottom outer edge not fully chamfered (2 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 27 December 2026.</sub>
