# Gripper body

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/gripper/gripper-body.step)

**Gripper's body: carries both rails, the springs' far ends and the gripper's two boards.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="gripper-body-on-the-bed.png" alt="on the bed" width="520"> | <img src="gripper-body-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | on the gripper motor's front |
| Pieces | 1 |
| Material | ABS |
| Size | 99.2 x 75.1 x 46 mm |
| Height | 46 mm, 230 layers of 0.2 mm |
| On the bed | 29.3 cm² |
| Weighs | about 36 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed with the rails' face on the bed, no support.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 507 mm² in 40 places, at most 20 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Round hole through a downward-facing ceiling (h, hole dia): 5.0 / 3.4. Add stacked bridge layers (slot, then square, 0.2 mm each) or print it the other way up.
- 20 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (12 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 29 December 2026.</sub>
