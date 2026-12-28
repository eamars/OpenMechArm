# Skin, shoulder

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/skin/shoulder-body.step)

The skin is still being worked on: this is the piece as drawn on 28 December 2026, and it may change.

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="skin-shoulder-body-on-the-bed.png" alt="on the bed" width="520"> | <img src="skin-shoulder-body-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the shoulder bracket's upright, three M3 x 10 from behind; carries four light pieces and the fan |
| Pieces | 1 |
| Material | ABS, white |
| Size | 116 x 112 x 111.5 mm |
| Height | 112 mm, 560 layers of 0.2 mm |
| On the bed | 80.3 cm² |
| Weighs | about 71 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its back wall, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 189 mm² in 30 places, at most 7 mm from side to side.

16 mm² hang over the part itself, flatter than 45 degrees, and nothing holds them: support grows from the bed only. To be drawn differently.

## What the checker says

Fails: it would not come out as drawn.

- Flat levels off the 0.2 mm layer grid (mm from bed): 17.1, 26.3, 33.1. The slicer moves each by up to 0.10 mm.
- **Fault:** Slopes flatter than 45 degrees, which the slicer will support: 4 mm² at 25.6 mm height; 4 mm² at 26.8 mm height; 4 mm² at 30.5 mm height; 4 mm² at 31.1 mm height; 10 mm² at 93.6 mm height; 5 mm² at 94.0 mm height; 13 mm² at 94.3 mm height; 4 mm² at 94.8 mm height.
- 52 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (2 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 28 December 2026.</sub>
