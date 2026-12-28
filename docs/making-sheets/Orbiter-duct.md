# Orbiter duct

Making sheet, printed. [All sheets](README.md) · [the part as a STEP file](../../CAD/carriers/Orbiter-duct.step)

**Hotend tool's duct, from the cooling fan to the nozzle.**

| On the bed, as it is printed. One square is 10 mm | The same seen from below |
| --- | --- |
| <img src="Orbiter-duct-on-the-bed.png" alt="on the bed" width="520"> | <img src="Orbiter-duct-from-below.png" alt="from below" width="290"> |

Orange is held at one end and gets support from the bed, yellow is held on both sides and bridged by the printer, red is held by nothing.

| | |
| --- | --- |
| Place | between that fan and its post, one of the fan's two M3 x 30 through it |
| Pieces | none yet: later |
| Material | ABS |
| Size | 60.9 x 44.1 x 32.9 mm |
| Height | 32.9 mm, 164 layers of 0.2 mm |
| On the bed | 4.1 cm² |
| Weighs | about 6 g, without support |
| Profile | 4 walls, 5 layers above and below, 40 % grid |

## How it lies, and what needs support

Printed lying on its flat side, no support. Drawn round the size of a GDB4020 that nobody has measured: the fan is measured before the duct is printed. Not needed for the first arm.

Measured: nothing larger than 5 mm² hangs over the bed, so it needs no support.

The printer bridges 166 mm² in 2 places, at most 9 mm from side to side.

## What the checker says

Prints. Look at these on purpose:

- Flat levels off the 0.2 mm layer grid (mm from bed): 31.7, 32.7, 32.9. The slicer moves each by up to 0.10 mm.
- 13 sharp outside vertical edges. Fillet them (r0.8-1 small parts, more on large flat parts).
- Bottom outer edge not fully chamfered (11 sharp, 0 filleted). 45 deg chamfer, 0.3-0.4 mm; a bottom fillet is an overhang.

<sub>Written by script from the drawn part. The part as drawn on 28 December 2026.</sub>
