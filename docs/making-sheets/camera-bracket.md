# Camera bracket

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/camera-bracket.step)

**Bracket of the wrist camera.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="camera-bracket-on-the-bed.png" alt="on the bed" width="520"> | <img src="camera-bracket-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the tool flange's ear, two M3 x 10 |
| Pieces | 1 |
| Material | ABS |
| Size | 44.6 x 39.4 x 37.6 mm |
| Height | 39.4 mm, 197 layers of 0.2 mm |
| On the bed | 2.5 cm² |
| Weighs | about 7 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed standing on its long edge beside the first screw, with a brim, no support. Five M2 x 6 cut their thread into it: four for the camera's own board, one that holds its head. To be measured on the camera before it is printed: how deep the head is.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 106 mm² in 11 places, at most 7 mm from side to side.

35 mm² hang over the part itself, flatter than 45 degrees, and nothing holds them: support grows from the bed only. To be drawn differently.

## What the checker says

Fails: it would not come out as drawn.

- **Fault:** Levels closer than one layer (mm): 10.8 / 10.9. One of them vanishes in the slice.
- Flat levels off the 0.2 mm layer grid (mm from bed): 10.9, 20.5, 26.7, 30.1, 31.3, 39.181. The slicer moves each by up to 0.10 mm.
- **Fault:** Slopes flatter than 45 degrees, which the slicer will support: 6 mm² at 0.3 mm height.
- 51 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (23 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 30 December 2026.</sub>
