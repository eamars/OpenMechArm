# Camera plug post

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/camera-plug-post.step)

**Post for the wrist camera's plug at the shoulder.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="camera-plug-post-on-the-bed.png" alt="on the bed" width="520"> | <img src="camera-plug-post-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | right edge of the shoulder bracket's foot, near its front end, one M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 46.8 x 9.3 x 7.6 mm |
| Height | 7.6 mm, 38 layers of 0.2 mm |
| On the bed | 0.5 cm² |
| Weighs | about 1 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its side, no support. A cable tie holds the plug to it.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 25 mm² in 2 places, at most 3 mm from side to side.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Levels closer than one layer (mm): 0.0 / 0.1. One of them vanishes in the slice.
- Flat levels off the 0.2 mm layer grid (mm from bed): 0.1, 1.1, 6.1, 7.1. The slicer moves each by up to 0.10 mm.
- 9 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (8 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 30 December 2026.</sub>
