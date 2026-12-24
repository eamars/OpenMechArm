# Control board: what it must do

What it rests on is decided in [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md). It counts on this board alone streaming to all six joints, and keeps a place for a second processor that watches the first. Both are proposed in [ADR-003](../../../docs/developments_plans/ADR-003-who_controls_what/README.md) and not decided. Not drawn before.

One a machine, on the base plate behind the arm. It speaks to the joints 500 times a second, stops them on a fault, and gives the clock. Its firmware is `Firmware/control/`; what that does is [ADR-002](../../../docs/developments_plans/ADR-002-software_stack/README.md).

## What meets it

| Plug | Wires | Side |
|---|---|---|
| Its own supply | 9 to 20 V from the Jetson's power brick, branched off before the Jetson, so that a Jetson restart does not touch it | control |
| Jetson, first way | the module's USB plug. The cable carries no 5 V, and a clamp on the board holds it, so that no common cable takes its place unnoticed | control |
| Jetson, second way | serial, 3.3 V: send, receive, zero, and the Jetson's own 3.3 V, which feeds the part in between | control |
| Triggers | three pairs: two low cameras, the mast's. Open outputs that only pull down, for up to 5 V. They rest pulled down and let go for the pulse. The resistor that pulls up sits at the camera, on the camera's own voltage. Not isolated: both ends are on the control side | control |
| Lights | 5 V, zero, clock, data | control |
| Power box | three signals of 24 V: the safety relay's two quick contacts, and "48 V is there". A fourth is free. With them the power side's zero | power |
| CAN A, B, C | a pair each, to the arm. 120 Ω on this board for each | power |

- **Every plug latches,** and no two that could be swapped with harm have the same number of pins.
- **No 48 V comes to this board.**
- **It stands on plastic,** and no copper lies round its four holes: the base plate is earthed.
- **Nothing earthed is plugged in while the 48 V is on,** a debug probe least of all (ADR-001, section 1). The probe's pads are on the module's underside, reached from below through its window; the board says so in print beside it.

## What it must stand

| Case | What has to happen |
|---|---|
| Any wire of the power side at 60 V against the control side, for good | nothing on the control side notices |
| A CAN wire touches 48 V | that line is dead, the other two go on, nothing is broken. So no protection diode that opens below 60 V, and 120 Ω that stand 1.2 W |
| The power side's zero wire breaks | CAN may fail, the joints stop by themselves. Nothing is broken |
| A signal wire from the power box breaks | reads as "stop" |
| The firmware hangs, or the module restarts | all three transmit gates shut by themselves. The chip's own watchdog runs before a gate is opened, and is fed only while both cores run |
| The Jetson is off and this board on, or the other way round | neither feeds the other through a signal pin. USB is started only once the Jetson's serial line shows that it is on |
| A common USB cable, with its 5 V | nothing is broken |
| Its supply plugged in the wrong way round, or live | nothing is broken |

## How it is built

- **Module:** Waveshare RP2350-Zero. Three CAN lines need its three PIO blocks, so no ESP32 fits here.
- **CAN:** three ISO1042, each with a gate on its transmit wire. A resistor holds the gate shut; the firmware has to open it.
- **Power side of the three:** one isolated, regulated 5 to 5 V converter for 300 mA or more. The module hears whether it gives its 5 V.
- **Gates:** each opens only while the first processor says yes and, with a watch, while the watch gives a sign of life: a pin that keeps changing. Hanging at high or low both shut them.
- **Signals:** optocouplers. A signal that is there means "go"; none means "stop".
- **The gap:** no copper on any layer between the two sides, as wide as the isolating parts themselves. Only those parts cross it, and the board says so in print.
- **5 V needed (sum):** each module 100 mA (assumed), converter 315 (three lines at their most, 70 % efficient, assumed), eight lights 288, the rest 30: 0.75 A, with a watch 0.85. A supply part for 2 A, from up to 20 V. Not chosen.

## Pins

All 20 at the module's edges are used, so there is none left for a wish. The watch brings its own.

| Pin | For |
|---|---|
| GP0, GP1 | serial to the Jetson (UART0) |
| GP2, GP3, GP4 | CAN A: send, receive, gate |
| GP5, GP6, GP7 | CAN B: the same |
| GP8, GP14, GP15 | CAN C: the same |
| GP9 | the converter gives its 5 V |
| GP10 to GP13 | the four signals from the power box |
| GP26, GP27 | lights: clock, data (SPI1) |
| GP28, GP29 | trigger for the two low cameras; for the mast's |

Checked against the chip's datasheet: GP0/1 can be UART0, GP26/27 SPI1. Any pin can do CAN.

**The watch,** a second RP2350-Zero, if ADR-003 is decided that way. Left unfitted, a bridge gives its yes.

| Pin | For |
|---|---|
| its USB plug | the path, straight from the Jetson. The first processor then has the serial line |
| GP2, GP5, GP8 | listens to CAN A, B, C, each through 1 kΩ, so that a dead watch cannot hold a line |
| GP4 | its sign of life to the gates |
| GP9 to GP12 | the same as the first one's: the converter's 5 V and the three signals from the power box |

ADR-003 lets the watch stop the arm by a heartbeat of its own instead. Then it also sends on A and B, by GP3 and GP6, joined to the first one's in front of the gates.

## Room

120 x 75 mm, holes Ø3.2 at 112 x 67. Parts to 30 on top, 6 underneath ([picture](../../../docs/pictures/board-budgets.svg)). In `arm/bought.toml` it still has the name "supply board". The plugs to the arm are at the front, those from the bench at the left.

## Done when

- `python Hardware/boards/check.py control` passes, and its STEP file sits in the arm's model.
- Each case above has been gone through on the finished circuit, by simulation where volts move fast and by the datasheets otherwise.
- A reader who did not draw it has gone through circuit and copper with the datasheets.
- The firmware is built for exactly these pins.
