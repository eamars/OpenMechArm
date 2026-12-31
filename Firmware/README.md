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

Raspberry Pi's extension for VS Code brings all of them, and what it brought is found without any of these variables. So is a pico-sdk in `out/software/chip/pico-sdk`. The CAN lines' program, [can2040](https://github.com/KevinOConnor/can2040), is fetched by itself.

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
- **New programs over the line:** three in a row on a loose module, so that each of its two places gives way to the other, with the power pulled once during a trial and once just as the program is to be kept. After each the module has to run one of the two.

## Which program goes into which module

Seven modules, all Waveshare RP2350-Zero, and five programs. **A loose module says which one it has: its own light flashes that often, again and again.**

| File | Module | How many | Flashes |
|---|---|---|---|
| `t-board.uf2` | on the T boards. All three are alike: the resistor in the plug says which joint a board serves | 3 | 1 |
| `forearm-board.uf2` | on the forearm board | 1 | 2 |
| `gripper-board.uf2` | on the gripper's board. Which tool it sits in is built into it, so the hotend's board gets a file of its own, which does not exist yet | 1 | 3 |
| `control.uf2` | on the control board, the leader, which streams to the joints | 1 | 4 |
| `control-watch.uf2` | on the control board, the watch | 1 | 5 |

The light goes out with the first word the program hears on a CAN line, so it is dark while the arm works. **When it goes on flashing on the control board while the arm is on,** either the leader and the watch sit in each other's place, and then neither drives anything, or no CAN line says a word.

## The first program onto a module

From the papers of the module and its chip, and from the chip's own start-up program. **Not tried on a module yet.**

1. The module is loose, and nothing else is connected to it. **Hold its BOOT button down while the USB cable goes into the computer,** then let go. That works whatever is on it, as it is built into the chip.
2. The computer shows a new drive named `RP2350`.
3. Copy the program's file from `out/software/firmware/chip` onto that drive. The module writes it into its memory and starts anew by itself, and the drive is gone.
4. **Count the flashes** of the module's light, up to the pause, and compare them with the table. Dark, or another number: once more from step 1.
5. Write on the module what it is. Two of them look alike.

**One file does it all.** It divides the module's memory into two places for programs and puts this one into the first. Later programs come over the CAN line into the other place, so that a bad one can be taken back. The same file puts a module right again when one of our programs has gone wrong on it, and leaves alone what the control board remembers of the joints' zeros.

Before each start the chip looks whether a program is whole. If not, it takes the one in the other place.

Sources: Waveshare's page of the [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero); Raspberry Pi's [datasheet of the RP2350](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), sections 5.1 and 5.5; its [start-up program](https://github.com/raspberrypi/pico-bootrom-rp2350). Read on 2026-12-28.

## A new program for a board that is in the arm

`python Firmware/build.py chip` writes a second file for each board that hangs on the boards' CAN line: `t-board.new`, `forearm-board.new`, `gripper-board.new`. It goes from the arm's computer over the control board to the board, while the arm rests on its brakes. Nothing can switch it on until the board has kept the new program or has its old one back.

**The arm's page does it** ([how the files get onto the arm's computer](../Software/README.md)). It offers a board the program that lies on the computer when the board runs another one, and gives all of them theirs one after the other, some 13 s each. Each board says two numbers for that:

- **Which program it runs:** a sum over what that was made from. It only tells whether the computer has another one for it. Until the board has that, it works with the one it has.
- **From which text the program was made,** which is how the boards speak to each other. When that differs from the control board's, the control board takes nothing from that board, and the page does not switch the arm on before the board has its new program.

**Stop on the way** is the arm's stop as ever, and nothing more is sent. A board that does not have all of its new program goes on with its old one. One that tries it already ends its trial first.

What happens on the board:

1. The board writes it into the place it does not run from, and reads each page back. A file for another kind of board is refused before anything is written.
2. When all of it is there and its sum is right, the board starts it on trial.
3. After 10 s in which it was there without a break, the control board tells it to keep it. Otherwise the old one is back within 17 s.

In the simulator a program of 20 KB is there in 2 s and kept after 12. With the slowest flash its maker allows it takes 15. Whatever ends it early, a power cut too, leaves the old program running, and it can be sent again (`python sim/boards_check.py`). **Not tried on a module yet.**

The three T boards take the same file, one after the other. **The control board's own two programs come by USB,** as the first ones do: hold BOOT, then copy the file. They come before the boards' when `arm/buses.toml` has changed, as the control board keeps only a program that was made from its own text. The arm's page says so when it is the case, and hands the two files out.
