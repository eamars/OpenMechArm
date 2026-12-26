# The firmware

One folder for each board, in C, and [`shared/`](shared/) for what they have in common. Why it is built this way is in [ADR-002](../docs/developments_plans/ADR-002-software_stack/README.md).

**Today it runs on the PC only.** `python Firmware/build.py` builds each program as a library that the simulator loads, and the checks in `sim/` run it there. For the processor modules there is nothing yet: the thin layer that touches the chip is not written. So no file exists that could go onto a module. What is open is in [`docs/todo.md`](../docs/todo.md), "The chip's own layer of all our programs".

## Which program goes into which module

Seven modules, all Waveshare RP2350-Zero, and five programs:

| Program | Module | How many |
|---|---|---|
| [`t-board`](t-board/) | on the T boards. All three are alike: the resistor in the plug says which joint a board serves | 3 |
| [`forearm-board`](forearm-board/) | on the forearm board | 1 |
| [`tool`](tool/) | on the gripper's board. Which tool it sits in has to be built into it, so the hotend's board gets a file of its own | 1 |
| [`control/core`](control/core/) | on the control board, the one that streams | 1 |
| [`control/watch`](control/watch/) | on the control board, the one that watches | 1 |

## The first program onto a module

**This cannot be done yet.** What is certain today, from the papers of the module and its chip:

1. The module is loose, and nothing else is connected to it. **Hold its BOOT button down while the USB cable goes into the computer,** then let go. That works whatever is on it, as it is built into the chip.
2. The computer shows a new drive named `RP2350`.
3. Copy the program's file, which ends in `.uf2`, onto that drive. The module writes it into its memory and starts anew by itself, and the drive is gone.

Not every computer says so when the copying goes wrong. The maker's program `picotool` can compare the module with the file.

**Not settled, and nobody should guess it:**

- **The command that makes the files, and what they are called.** Both come with the chip's layer.
- **Whether it is one file for each module, or two.** Later programs go over the CAN line into a second slot, so that a bad one can be taken back. The chip has such slots only once its memory is divided for them. That has to happen with the first program, as the arm has no USB later.
- **How somebody sees that the right program runs,** before the module is soldered on.

Sources: Waveshare's page of the [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero); Raspberry Pi's [datasheet of the RP2350](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), sections 5.1 and 5.5. Read on 2026-12-27; not tried on a module.
