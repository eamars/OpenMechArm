# The firmware

One folder for each board, in C, and [`shared/`](shared/) for what they have in common. Why it is built this way is in [ADR-002](../docs/developments_plans/ADR-002-software_stack/README.md).

- **For the simulator:** `python Firmware/build.py` builds each program as a library for the PC, and the checks in `sim/` run it there.
- **For the modules:** `python Firmware/build.py chip` builds the files that go onto them, five in all. **None of them has been on a module yet.**

What is open is in [`docs/todo.md`](../docs/todo.md), "The chip's own layer of all our programs".

## What each folder has

- **The board's own folder and `shared/`:** what the board does. It knows no chip, and runs unchanged on the PC and on the module.
- **`chip/` in them:** the thin layer under it for the RP2350: CAN lines, measuring part, motion sensor, lights, watchdog; on the control board the gates, the signals of the power box, both wires to the computer, and what stays with the power off.
- **`pc/` in them:** the same place taken by the simulator.
- **Which pin does what** is in [`pins.toml`](pins.toml) alone. `python Firmware/pins.py` holds the boards' circuits against it, and writes it out for the `chip/` layers.

## What it takes to build for the module

- [Raspberry Pi's pico-sdk](https://github.com/raspberrypi/pico-sdk), 2.3.0 or newer, with its submodules. Its folder in the environment variable `PICO_SDK_PATH`.
- [Arm's GNU toolchain](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads) for `arm-none-eabi`. Its folder in `PICO_TOOLCHAIN_PATH`.
- `cmake`, `ninja` and `git`, found by their names.
- [`picotool`](https://github.com/raspberrypi/picotool), as new as the pico-sdk. The folder with its `picotoolConfig.cmake` in `picotool_DIR`. Without it the pico-sdk builds one, for which it needs a compiler for the PC.

Raspberry Pi's extension for VS Code brings all of them. The CAN lines' program, [can2040](https://github.com/KevinOConnor/can2040), is fetched by itself.

## Time and memory

- **Every program runs from the chip's memory,** not from its flash, so a CAN line goes on while the flash is written. They take 30 to 80 KB of 520.
- **The leader** has 2 ms for a cycle. The cycle itself takes 0.09 ms at the most, what it says to the computer 0.12.
- **The watch** has to change its pin every 0.125 ms, and it may pause for 0.5 ms now and then. It is busy for 40 % of the time, and its longest pause is 0.31 ms, or 0.5 with all three CAN lines full.
- **What the computer says is taken in pieces,** in both. A path begins with 3 to 4 KB at once: taken whole they would hold the leader up for 5 ms and the watch for 3.3, and the gates would shut.

These are sums: a simulated run was played to the code as it is built for the chip, and its instructions were counted, each at the most it takes. To be seen on a module.

## What only a real module can show

- **The times above,** and that no frame on a CAN line stays without an answer.
- **The measuring part and the motion sensor** set up and read as their papers say: whether the one says yes to the byte that starts it anew, and what the other does when a beat is missing.
- **The watch with the Jetson off** and its USB cable in: it has to go on changing its pin.
- **The serial line to the Jetson at 3 million baud.** Ours makes that rate exactly; whether the Jetson does is not known. **Look at the Jetson's pin 8 first: it has to rest at 3.3 V.** Two people measured or saw it dead on an Orin Nano kit with JetPack 7 (L4T R39.2), as nothing there gives the pin to the serial port. NVIDIA's advice was to load the kit with its "super" configuration or to set the pin in the pinmux file; nobody wrote back whether it helped ([NVIDIA's forum](https://forums.developer.nvidia.com/t/373290), June 2026). With that pin low the watch takes the Jetson as off and never starts its USB, so the arm does not go on.
- **The flash:** how long it takes to be emptied and written.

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

**Not to be done yet,** see below. What is certain today, from the papers of the module and its chip:

1. The module is loose, and nothing else is connected to it. **Hold its BOOT button down while the USB cable goes into the computer,** then let go. That works whatever is on it, as it is built into the chip.
2. The computer shows a new drive named `RP2350`.
3. Copy the program's file onto that drive. The files are in `out/software/firmware/chip`: `t-board.uf2`, `forearm-board.uf2`, `gripper-board.uf2`, `control.uf2` for the leader and `control-watch.uf2` for the watch. The module writes it into its memory and starts anew by itself, and the drive is gone.

Not every computer says so when the copying goes wrong. The maker's program `picotool` can compare the module with the file.

**When a program for the control board comes into the wrong one of its two modules,** it drives nothing, and the module's own light blinks.

**Not settled, and nobody should guess it:**

- **Whether it is one file for each module, or two.** Later programs go over the CAN line into a second slot, so that a bad one can be taken back. The chip has such slots only once its memory is divided for them. That has to happen with the first program, as the arm has no USB later.
- **How somebody sees that the right program runs,** before the module goes onto its board.

Sources: Waveshare's page of the [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero); Raspberry Pi's [datasheet of the RP2350](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), sections 5.1 and 5.5. Read on 2026-12-27; not tried on a module.
