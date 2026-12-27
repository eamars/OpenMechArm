# Gripper pinion

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/gripper/gripper-pinion.step)

**Gripper's pinion, module 2, 18 teeth.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="gripper-pinion-on-the-bed.png" alt="on the bed" width="520"> | <img src="gripper-pinion-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the gripper motor's output |
| Pieces | 1 |
| Material | ABS |
| Size | 42 x 41.5 x 9.6 mm |
| Height | 9.6 mm, 48 layers of 0.2 mm |
| On the bed | 8.9 cm² |
| Weighs | about 7 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed flat.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

## What the checker says

Prints. Look at these on purpose:

- Vertical holes outside the hole table: 1 x Ø14. Each must be a fit on purpose (bearing, locator, boss).
- 252 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (270 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 25 December 2026.</sub>
