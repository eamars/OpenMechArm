# Facts behind ADR-001

- **Asked:** Which processor modules, CAN parts, supplies, sensors, cameras and Jetsons were compared for the arm's boards, and what are their figures?
- **Came out:** A collection, no decision: makers' figures for the RP2350-Zero and two ESP32 modules, CAN parts that stand ±70 V, 5 V supplies up to 100 V, motion sensors, lights, cameras and four Jetsons. What was chosen from them: [ADR-001](README.md).
- **When:** 2026-12-25

Read on 2026-12-25 from the pages named. For whoever draws the boards. **Sum** = our own arithmetic. **Index** = from a parts index or a search result, not from the maker's sheet.

## The processor modules

18.00 x 23.50 mm, pads 2.54 apart, the first 1.59 from the top edge. Seen from above, USB up. The RP2350-Zero carries its chip, flash and crystal **on the underside**; the ESP32 ones have nothing there but pads.

| Pad | RP2350-Zero | ESP32-S3-Zero | ESP32-C6-Zero |
|---|---|---|---|
| L1, L2, L3 | 5V, GND, 3V3 | the same | the same |
| L4 | GP29, analog | 1 | 0 |
| L5 | GP28, analog | 2 | 1 |
| L6 | GP27, analog | 3, read at start | 2 |
| L7 | GP26, analog | 4 | 3 |
| L8 | GP15 | 5 | 4, read at start |
| L9 | GP14 | 6 | 5, read at start |
| R1, R2 | GP0, GP1 | 43, 44: serial port | 16, 17: serial port |
| R3 | GP2 | 13 | 14 |
| R4 | GP3 | 12 | 15, read at start |
| R5 to R9 | GP4 to GP8 | 11, 10, 9, 8, 7 | 18, 19, 20, 21, 22 |
| Bottom, left to right | GP13, 12, 11, 10, 9 | none, the antenna is there | none, the antenna is there |
| CAN lines | three, by PIO | 1 | 2 |

- **Free on all three:** L4, L5, L7, R3, R5 to R9. CAN and anything that switches power goes there, not on R1 and R2.
- **The debug pads are on the underside,** by the USB plug: reached from below through the window in our board.
- **5V is joined to the USB plug's 5 V with nothing between.** 3V3 gives 800 mA at most, the module's own needs included.
- **Chip stepping A2 on the maker's photo:** an input with only the inner pull-down can stick (erratum E9). Such an input gets 8.2 kΩ or less outside.
- The ESP32-C5-Zero is 4.5 mm longer. No ESP32-P4 of this size was found. Seeed's XIAO RP2350 is flat underneath, but has 11 pins at its edge and 2 MB of flash (index).

Sources: [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero), [its circuit](https://files.waveshare.com/wiki/RP2350-Zero/RP2350_Zero.pdf), [S3-Zero](https://docs.waveshare.com/ESP32-S3-Zero), [C6-Zero](https://docs.waveshare.com/ESP32-C6-Zero), [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), appendix D.

### In a socket, or the bare chip (read on 2026-12-28)

- **Low socket strips, 2.54 mm:** [Samtec SL](https://suddendocs.samtec.com/catalog_english/sl.pdf): down to 2.11 mm above the board; takes pins of 0.41 to 0.51 mm, 1.65 to 3.81 mm deep, by its kind; 3.89 mm from board to board with the strip BBL. Gold on contact and shell is one of its choices. [Mill-Max 315](https://www.digikey.co.uk/en/product-highlight/m/millmax/super-low-profile-sockets): 2.11 mm, pins of 0.38 to 0.56 (index). Grip and rated cycles are on neither page.
- **The module with its pins soldered on** is sold too ([Waveshare](https://www.waveshare.com/rp2350-zero.htm), 4.79 to 5.79 dollars). What pins they are is not said.
- **The module's debug pads:** three on its underside at the USB end, clock, zero, data, 2.54 mm apart, about 1.6 mm square, their middles 1.28 mm from the edge; clock on GP0's side. Measured on the maker's picture ([its page](https://www.waveshare.com/wiki/RP2350-Zero)), no drawing with sizes was found.
- **A spring pin between board and module:** [YTC1P-3015-01](https://datasheet.lcsc.com/datasheet/pdf/463d33d6e2f9c02c90bffbcde6f8fb06.pdf?productCode=C5221284): 4.5 mm free, 3.5 at the least, 0.9 mm wide at its tip, 100 g pressed down, 10,000 strokes. The shortest of the family, 1510: 2.0 and 1.65.
- **The chip's debug port sleeps** from power-up and reset until it gets a fixed sequence of 128 bits ([RP2350 data sheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), 3.5.1).
- **The bare chip:** [Raspberry Pi's guide](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) has a smallest board of two layers with all parts on top. The chip is 7 x 7 mm with 0.4 mm between its pins. It needs a coil for its core supply, which has to lie the right way round, a crystal of 12 MHz, a 3.3 V supply, and a memory, which the RP2354A has inside (2 MB). Room (sum, from KiCad's outlines): chip 65 mm², crystal 15, 24 small parts 38, supply 12, debug socket 30, USB socket 95; coil and memory not in the sum.
- **Who fits it:** JLCPCB has the [RP2350A](https://jlcpcb.com/partdetail/RaspberryPi-RP2350A/C42411118) as an extended part. The RP2354A was to follow; not seen there.
- **Stepping A4 mends erratum E9** ([Raspberry Pi](https://www.raspberrypi.com/news/rp2350-a4-rp2354-and-a-new-hacking-challenge/)), and the RP2354 came with it.

## CAN

**[can2040](https://github.com/KevinOConnor/can2040/blob/master/docs/Features.md):** one PIO block a line, three on an RP2350; up to 15 % of a core for a full line; four frames wait to be sent, first in first out; sends no error frames and never goes bus-off. Its interrupt served more than 7 µs late: an acknowledge may be missed. More than 80 µs: frames are lost. Several lines on one chip: its author has not tried it, users have (issue 81).

| Part | Isolated | On the bus | Common mode | Delay there and back, most | Package | LCSC (index) |
|---|---|---|---|---|---|---|
| [ISO1042](https://www.ti.com/lit/ds/symlink/iso1042.pdf) | yes, needs 5 V on the far side, 73 mA at most | ±70 V | ±30 V | 215 ns | SOIC-8 wide | C484409, $2.53 |
| [TCAN1042HV](https://www.ti.com/lit/ds/symlink/tcan1042hv.pdf) | no | ±70 V | ±30 V | 175 ns | SOIC-8 | C485807, $1.09 |
| CA-IS3062VW, supply built in | yes | ±58 V | ±30 V | 210 ns | SOIC-16 wide | C5338808, $3.00 |
| ISO1044, ISOW1044, TCAN1044, MCP2562FD | | ±58 V | | | | not taken |
| ADM3053, ADM3055E, CA-IS2062A | yes | ±36 to 42 V | | | | not taken |

- **Protection diodes on a CAN pair** have to stay quiet above 60 V, or are left out: the usual ones for CAN work at about 24 V (from memory) and would burn where our CAN parts do not.
- **One wire of a line on 48 V** (sum). Current flows only while somebody pulls the line, 100 mA at most by the parts' own limit. A frame has at most three quarters of its bits like that, and a part whose firmware hangs lets go after 3.8 ms.

  | Somebody sends without end | CAN part that sends | Each 120 Ω |
  |---|---|---|
  | the lower wire on 48 V | 3.6 W | 0 |
  | the upper one, the line whole | 3.2 W | 0.23 W |
  | the upper one, the far end lost | 2.7 W | 0.9 W |
  | **nobody sends** | 0.29 W, a leak of 6 mA through both pins | 0 |

  So a board stops sending on a line that does not answer. can2040 does not do that by itself: it has no "bus off". What a joint does, EYOU does not say.
- **These figures reach beyond the parts' sheets:** those give the current up to 40 V and the leak up to 32. The pins themselves stand 70 V. So the first board gets 48 V on one wire and then on the other, from a supply that gives 0.2 A at most.
- **One wire on 48 V and the other on the metal** put 19 W into each 120 Ω of the line. So each has a fuse beside it: 0.125 A, 125 V (Littelfuse 0466.125, its sheet), which opens within 0.2 s at three times its current. A wire on the metal alone may go unnoticed, as the line often works on.
- **The ISO1042 has no pin to switch it off;** the TCAN1042HV has one. So each transmit wire gets a gate, shut at rest.
- **The far side of three ISO1042** takes 220 mA at most and wants 4.5 to 5.5 V: a regulated isolated converter for 300 mA or more, 5 to 5 V. Part not chosen.
- **Time (sum):** 215 ns for ours, 215 assumed for the joint's, 40 for 4 m of wire: 470 ns. can2040 reads a bit after 812.
- **A CAN repeater without a processor** ([TIDA-01487](https://www.ti.com/lit/ug/tidudb5a/tidudb5a.pdf)) in front of the tool: 515 ns as a rule, 810 at worst. No margin, so the forearm's processor passes messages on instead.

## 48 to 5 V

| Part | Up to | Gives | LCSC (index) |
|---|---|---|---|
| [LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf) | 100 V | 1 A | C477928, $2.36 |
| [LMR38010](https://www.ti.com/lit/ds/symlink/lmr38010.pdf) | 80 V, 85 at the very most | 1 A | C5219310, $0.93 |

100 V is taken: how high the line jumps is not measured, and the difference is $1.43 a board. The LMR16006 and MAX17501 stand only 60 V.

A T board's 5 V (sum): module 100 mA and fan 150 (both assumed), CAN 70, eight lights at the advised 12 mA a colour 288. Together 0.6 A.

## Motion sensors

| | [LSM6DSV16X](https://www.st.com/resource/en/datasheet/lsm6dsv16x.pdf) | [ICM-42688-P](https://media.digikey.com/pdf/Data%20Sheets/TDK%20PDFs/ICM-42688-P_DS_Rev1.2.pdf) | [BNO085](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf) |
|---|---|---|---|
| Gives | raw | raw | direction worked out, raw besides |
| Kept in step from outside | yes: an edge on INT2 sets instant and rate ([AN5763](https://www.st.com/resource/en/application_note/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf), 3.3) | a clock of 31 to 50 kHz, and it marks when an edge came | no. Its reports say how old they are, in steps of 0.1 ms; 3.7 ms late at 200 a second |
| Offset at rest | 12 mg, 0.07 mg more for each °C | 20 mg, 0.15 | tilt right to 1.5° standing, 2.5° moving |
| Size | 2.5 x 3 mm, 14 pads | the same | 3.8 x 5.2 mm, 28 pads |
| LCSC (index) | C5267406, $3.60 | C1850418 | not found there |

- **LSM6DSV16X on our beat:** 40 ms is the shortest beat it takes. With 20 samples in each, it samples 500 times a second, within the 33 % it may be off its 400. In this mode its own direction sums do not run; we do not use them. The edge lasts 5 µs or more, and the sensor is in step after four of them. A resistor in that wire, as the pin may start as an output.
- **What goes over the line:** the mean of four samples, 125 a second, right after every fourth sync. Six values of 16 bits are 12 bytes: one full frame and a half one, 230 bits at worst.
- **Load on CAN C at worst (sum),** five sensors with the tool's, the tool's messages passed on, a force sensor later:

| From each sensor | Sensors alone | All of line C |
|---|---|---|
| **125 a second** | **14 %** | **49 %** |
| 250 | 29 % | 63 % |
| 500 | 58 % | 92 % |

- **To measure shaking,** one board may be told to send all 500 for a while: 8.6 % more.
- **Ten still poses (`still-poses.py` beside this page):** a sensor 2° askew and 12 mg off, each pose read to 1 mg. Found to 0.2° and 3.5 mg on the upper arm with J2 swung over 120°, 0.1° and 1.5 mg on forearm and tool, in 95 of 100 tries. Over 60° only, it is 0.8° and 14 mg: the poses have to be far apart.
- **The shoulder's one swing of J1** pushes its sensor by 14 to 26 mg only (sum). So what counts is the change from standing still, not the reading.
- **Lights as marks (sum):** a 100° lens on 1280 pixels sees 1.5 mm a pixel at 0.8 m; the middle of a spot is found to about a fifth of one.

## Lights

| Light | Switches | Change between pictures of 2 ms (sum) |
|---|---|---|
| SK6812 | 1.2 kHz | 42 % |
| WS2812B-V5 | 2 kHz; older ones "not less than 400 Hz" | 25 % |
| [SK9822-A](https://datasheet.lcsc.com/datasheet/pdf/67720c5cc6abfd58bd021a2b86352a05.pdf) | 27 kHz | 2 % |

- **SK9822-A, LCSC C5378730** ($0.11, index), 5 x 5 mm, 5 V. Clock and data, plain SPI. It wants 3.4 V for a one, so two level shifters (74AHCT1G125) stand before the chain.
- **Order by that number, not by name:** other parts sold as SK9822 switch at 1.2 to 4.7 kHz.
- Dimmed with its 5-bit brightness, which sets the current. The colours stay high.

## Cameras

| | [Arducam B0385](https://core-electronics.com.au/attachments/localcontent/B0385_OV9782_Global_Shutter_UVC_Camera_Datasheet_19190316e78.pdf) | [ELP-USBGS1200P02](https://svpro.cc/product/elp-120fps-90fps-global-shutter-usb-camera-module-support-external-triggeruvc-software-trigger-no-distortion-85-degree-lens-mini-usb2-0-webcam-module/) |
|---|---|---|
| Sensor | OV9782, 3.84 mm wide | AR0234 |
| Compressed | 1280 x 800, 100 a second | 1920 x 1200 at 90, 1280 x 720 at 120 |
| Board, holes | 38 x 38, 34 or 28 apart | 38 x 38, not published |
| Lens | M12, 70°. Changed for the maker's [M27210H08](https://www.arducam.com/blog/best-m12-c-cs-mount-lenses/), below | 101 or 112° as sold |
| Trigger | pads F and G, a rising edge, high for 2 µs or more; voltage not published, nor where on the board to fetch it for the pull-up ([note](https://web.archive.org/web/20261026145821/https://docs.arducam.com/UVC-Camera/Appilcation-Note/External-Trigger-Mode/OV9782-Global-Shutter/)) | 1.8 V, 3 ms or more, 1.5 ms delay |
| Takes | 200 mA at most | 160 to 190 mA |
| Price | AUD 97 (index) | $78.50 |

- **The B0385's sizes,** seen from the lens, its USB plug at the lower edge. From the data sheet's drawing, those with * read off the [maker's photo](https://cdn.arducam.com/wp-content/uploads/2021/12/OV9782-B0385.png), give or take 0.3 mm:
  - Board 38 x 38, the lens in its middle. Lens holder 7 high.
  - **Hold it by the inner four holes,** 28 x 28 apart, 2.8 wide. The outer four, 34 x 34 and 2.6 wide, sit in a frame 1.8 wide* that hangs on the board by thin bridges with a hole in each, to be broken off. Neither these holes nor the board's edges hold a camera still. Without the frame the board is 32 x 32*.
  - USB plug JST ZH, 4 pins, on the back: 8.2 to 15.8 from the left edge, 3.5 to 7.3 from the lower one. From the left: 5 V, data minus, data plus, zero.
  - Trigger: three soldered holes 4.4 from the left edge*, G at 19.2, S at 21.6 and F at 24.1 from the lower one*. F is the trigger, G zero. What S does the note does not say.
  - **Which way that socket opens is not settled.** The data sheet's text names JST's S4B-ZR, which lies: 3.7 high, and the wires leave along the board, to its lower edge. Its drawing shows the outline of the standing one, B4B-ZR: 5.6 high with the plug in, wires to the rear. A buyer writes that the back needs 8 for plug and wires, which fits the standing one ([shop](https://www.newegg.ca/p/0ZK-0BUR-001F8), known only from a search result). So a mount leaves room for both. Sizes from [JST's sheet](https://datasheet.lcsc.com/datasheet/pdf/ea5d0349a6c3a16363d489da6a84290b.pdf?productCode=C157924).
  - Not known: how thick the board is. JST sells the socket named in the data sheet for boards of 0.6 to 1.2, and one with longer pins for 1.6. That speaks for a thin one and proves nothing. Nor how high the other parts on its back are.
- **The lens M27210H08:** 2.1 mm, F 2.0, with a filter for infrared, 14 mm thick and 15.2 long like the one it takes the place of (14 x 15.6, whose front stands 15.9 over the sensor). The maker gives 120 to 130° on larger sensors; on this one, 3.84 mm wide, that makes 94° across and 62 up and down (sum). Set to 130 mm it is sharp from about 110 to 160, set to 0.8 m from 0.4 on (sum), so the wrist camera's is turned to its own distance. The maker says 0.3 m is the closest: whether the wrist's picture is good at half of that, the first one shows. Not known: whether it is sold singly or only in the maker's lens kit LK005.
- **Under Linux the B0385's trigger mode** is switched on with `v4l2-ctl -c auto_exposure=1`, then `-c exposure_dynamic_framerate=1`.
- **Our trigger output:** open, resting pulled down, let go for 0.1 ms or more, as an optocoupler needs tens of µs to let go (from memory). A board that loses its power gives one stray edge and then none, so pictures are matched by time, not by count.
- **The RealSense D405** has [no trigger input](https://realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf), section 7.13, and over USB 2 gives 1280 x 720 only 15 times a second.
- **Two cameras to a USB line:** a camera reserves up to 196 of the 384 Mbit/s there are for pictures, whatever it sends. What the B0385 reserves is not known: read with `lsusb -v` on the first one. The Orin Nano kit has two such lines: its four ports share one, its USB-C is the other ([NVIDIA's forum](https://forums.developer.nvidia.com/t/319740)). A small hub on the USB-C gives that one its ports.

## Jetson

| | Orin Nano Super | Orin NX 16 GB | AGX Orin 64 GB | Thor T5000 |
|---|---|---|---|---|
| Memory, its speed | 8 GB, 102 GB/s | 16 GB, 102 GB/s | 64 GB, 205 GB/s | 128 GB, 273 GB/s |
| Video encoder | none | yes | yes | yes |
| Takes | 7 to 25 W | 10 to 40 W | 15 to 60 W | 40 to 130 W |
| CAN lines | 1 | 1 | 2 | 4 |
| Price ([NVIDIA's list](https://developer.nvidia.com/embedded/faq)) | $399, kit | $999, module only | $3,499, kit | $5,499, kit |

| One answer of a model, ms | Orin Nano | AGX Orin | Thor |
|---|---|---|---|
| ACT | 25 | | 3.4 |
| SmolVLA | 120 | | 30 |
| pi0.5 | 452, with 5.4 GB | 172 | 78 |
| GR00T N1.7 | 208 | 149 | 36 to 77 |

- Sources: [modules](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/), [speeds](https://pytorch.org/blog/executorch-tensorrt-pytorch-robot-policies-at-nvidia-tensorrt-speed/), [GR00T](https://github.com/NVIDIA/Isaac-GR00T), [no encoder on the Orin Nano](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/Multimedia/SoftwareEncodeInOrinNano.html). Setups differ, so these are sizes.
- **Models on the workstation:** openpi documents a [server for it](https://github.com/Physical-Intelligence/openpi/blob/main/docs/remote_inference.md).
- **Memory (the software side's estimate):** our own programs about 1.5 GB plus the system, so about 5 of 8 GB are left for a model.
- **USB replies lost while a model runs:** [one report](https://forums.developer.nvidia.com/t/389689), unresolved.
- The kit is 100 x 79 x 21 mm without its feet and plugs, and takes 9 to 20 V.

## The wrist camera's wire

| | USB 2 | Car Ethernet, 100BASE-T1 | GMSL |
|---|---|---|---|
| Wires | a pair, and 5 V | a pair, and 5 V | one thin coax |
| Made for | 90 Ω ± 15 % cable up to 5 m | [15 m of unshielded pair](https://www.ti.com/lit/SZZY009), 100 Ω | coax up to 15 m |
| At the wrist | the camera | the camera, and a board of ours with firmware | a special camera |
| At the Jetson | a USB port | an adapter | a board and a driver, $699 for one |

- **Our pair** (0.71 mm outside, 0.42 of copper) comes to 95 Ω among other wires, 106 in free air (sum).
- **Found in other arms:** [Kinova Gen3](https://www.kinovarobotics.com/uploads/User-Guide-Gen3-R07.pdf), Ethernet inside, 2 x 100 Mbit/s with a switch in every joint. [Universal Robots](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-ai-acc/external_cbl-robot-setup.htm) and [Franka](https://franka.de/hubfs/Setup%20Guide%20for%20Camera%20Mount%20on%20Franka%20Robots_1.1_EN.pdf), outside.
- **The car-Ethernet board, should it come (estimate):** an ESP32-P4 takes the camera's USB and sends over the pair. Processor 10 x 10 mm, its flash, the line part 6 x 6, two supply parts and two plugs fit on 38 x 38 mm, parts on both sides, 12 mm deep. Whether that processor passes on 30 to 60 Mbit/s is not checked.
- **If noise is the trouble but not the wire:** a USB isolator chip exists that carries full speed ([ISOUSB211](https://www.ti.com/lit/gpn/ISOUSB211)), and an amplifier for long USB lines ([TUSB216](https://www.ti.com/lit/gpn/TUSB216)).

## Braking (sum)

200 W at the outputs, by the limits in `arm/arm.toml`. At the motors 285 W if the gear passes 70 %, 333 W with 60 %. The braking module burns 54² / 10 = 292 W. The most energy that can come back is 17.8 J (`python sim/supply.py`), so the stop lasts about 0.1 s and its power falls evenly. With 60 % the line peaks at 55 to 56 V, with 50 % at 59 to 60 V: the first figure with the module's own capacitors counted, the second with the arm's alone. The losses in the gear while braking are not counted, and they help.

## For the T board's requirements

- **A fuse on the board's own branch of the 48 V.** Without one, a shorted supply part gets 16.5 to 19.6 A for up to a minute and a half ([`electrics.md`](../../electrics.md)).
- **Amps are measured at J1 only,** by a resistor of about 1 mΩ in the trunk: 9 mV at 8.7 A. It has to stand that same short. The other two boards have a bridge there.
- **100 V holds for all that sits on the 48 V:** supply part, capacitors, the part that measures volts and amps.
- **Capacitors on the trunk:** 22 to 220 µF a board ([`safety.md`](../../safety.md)).
- **No 120 Ω here.** CAN C ends at the control board and at the forearm board.
- **Which joint it sits at,** the board learns from its harness: a resistor in the plug.
- **The motion sensor sits beside one of the board's screws,** its axes along the board's edges.
- **Pins (count):** CAN 2, its gate 1, lights 2, motion sensor 5 with the beat it samples on, one I2C for warmth, volts and amps 2, fan 1, trigger 1, harness 1: 15. An ESP32 has 13 without its serial port: there the gate goes, as its CAN leaves a broken line by itself, and the sensor's beat shares the camera's trigger pin.
- **CAN C only,** in and out.
