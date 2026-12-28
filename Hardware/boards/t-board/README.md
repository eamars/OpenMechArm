# T board

What it rests on is decided in [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md) and [ADR-003](../../../docs/developments_plans/ADR-003-who_controls_what/README.md).

Three alike, one each at J1, J2 and J3. It branches the arm's 48 V and CAN to the joint beside it, senses, and drives lights, a fan and a camera's trigger. **It moves nothing.** A board that falls silent brings the arm to a stand; the 48 V and the CAN lines go on through it as bare copper.

## What meets it

| Plug | Kind | Wires |
|---|---|---|
| 48 V in | XT30, pins on the board | what brings the 48 V, 16 AWG |
| 48 V on | the same | to the next board, 16 AWG |
| 48 V joint | the same | the joint beside it, 16 AWG |
| 48 V clamp | the same; **fitted at the base only** | the [clamp](../clamp/README.md), a pair |
| CAN in, CAN on | GH, 6 pins, upright | 1, 2: CAN A, high and low; 3, 4: CAN B; 5, 6: CAN C. The three pass through as copper |
| Joint's CAN | GH, 3 pins | 1, 2: CAN A, high and low; 3 stays empty |
| Sensors | GH, 10 pins, upright | 1, 2 and 3, 4: two temperature sensors (100 kΩ NTC). 5, 6, 7: the mark's sensor, 3.3 V, signal, zero. 8, 9: the resistor that says which joint this is, 22 kΩ at J1, 68 at J2, 220 at J3. 10 stays empty |
| Shell | GH, 11 pins, upright | 1 to 4: lights, 5 V, zero, clock, data; 10, 11: a fan, plus and minus. 5 to 9 stay empty |
| Camera's trigger | GH, 2 pins | isolated, an open output |
| Debug probe | SH, 3 pins, beside the module | clock, zero, data |

- **On an XT30 the plus is the end with square corners.** The plug goes in one way only.
- **No two GH plugs of this board have the same number of pins,** but for CAN in and CAN on. Those two changed over do no harm: they are one copper.
- **The four XT30 fit each other, and changed over they harm nothing either:** all are live. Only the amps are then measured wrongly, as the sensor sits behind "in", and the arm says so: see "What the firmware has to keep".
- **A shell comes off with one plug,** as its lights and its fan share it.
- **CAN A ends at the elbow:** 120 Ω sit in the housing of the plug in "CAN on" there, between pins 1 and 2, which that wire leaves empty. CAN B and C end elsewhere. This board has none.
- **The temperature sensors,** glued on before plugs and skin hide the place. A joint reports its own warmth, so none goes on a joint:

  | Board | First sensor | Second sensor |
  |---|---|---|
  | J1 | none | on the base top, beside the base joint |
  | J2 | in the air under the skin, beside the board; it steers the fan | on the shoulder bracket, beside the shoulder joint |
  | J3 | on the upper arm, at its shoulder end | on the upper arm, at its elbow end. The two give the bar's length as it warms |

- **Everything here is on the power side** but the trigger's two wires, which belong to the camera and the Jetson.
- **Each voltage and each CAN line has a hole for the meter's tip,** with its name in print, free with all plugs in.

## What it must stand

| Case | What has to happen |
|---|---|
| Plugged onto a live line; the line at 60 V, or at 76 V | nothing is broken (`python Hardware/boards/t-board/line.py`) |
| Plus and minus changed over | nothing on this board is broken. What the joint does then is not known; the plug's shape is what prevents it |
| A part on the board shorts the 48 V | its own fuse blows; the joints keep their power, and the CAN lines go on to the next board |
| The main fuse's worst short, 19.6 A for a minute and a half | the path from plug to plug stands it |
| The clamp stuck on, 7 A until its fuse opens, 4 s at most | the same |
| The board is dead, or its firmware hangs | the three CAN lines work for the others |
| A light's or the fan's wires touch each other or metal | their fuse opens, after some 2 to 10 s. Until then the board has no 5 V and is silent, so the arm comes to a stand |
| A wire of a temperature sensor touches 48 V | nothing is lost: 100 kΩ stand before the converter |
| A wire in the sensors' plug comes off | that sensor alone. It reads near 0 or 3.3 V |
| The mark's 3.3 V wire touches zero or the arm's metal | **the board falls silent and the arm stands,** until that is mended. Nothing burns. With the sensors' plug out the board speaks again, which tells it from a dead module |
| 48 V touches any wire of the shell's plug but zero, or the mark's 3.3 V or signal | **this board is lost;** the joints and the CAN lines go on. Accepted: the lights' and the fan's wires run in a sleeve where they pass the 48 V |
| A CAN wire touches 48 V | the line is dead, nothing is broken, and it may stay so for good: the firmware stops sending on it, see "What the firmware has to keep". So no protection diode that opens below 60 V |
| A USB cable on the bench, without the 48 V | runs the module alone, feeds only the small 3.3 V parts |

## How it is built

| Block | Parts | Why |
|---|---|---|
| Processor | RP2350-Zero in low sockets, a cable tie over it | ADR-001. It gets its first firmware by USB before it goes in, later ones over CAN. How it is held and changed is below. Firmware that hangs is ended by the chip's own watchdog |
| 48 V in | fuse 1 A, 125 V (Littelfuse 0451 001); diode M7; 22 µF, 100 V | the diode holds a wrong connection back: it sees 135 V then, more than a 100 V part stands. It also keeps this board's capacitor from feeding the arm after a stop |
| 48 to 5 V | LM5164, 1 A, coil 47 µH | stands 100 V. 0.6 A are needed (sum) |
| Amps | CC6920BSO-20A, a Hall sensor in the plus wire between "in" and the other three | isolated, so no part that measures touches 48 V; 40 A for good, 0.9 mΩ. On all three boards, so that they stay alike and each joint's share is known. **Its output falls as the current rises,** from half of 3.3 V by 66 mV an ampere |
| Volts, amps, warmth, which joint | TLA2528: eight inputs, 12 bit, on I2C | leaves the module's pins free. The volts are true to 3.5 % by the parts alone: set right once, on the bench |
| CAN | TCAN1042HV, ±70 V | its standby pin is the gate: a resistor holds it silent until the firmware speaks |
| Which joint | a resistor in the sensors' plug | the board stays the same at all three places, and one that is exchanged needs no setting |
| Mark | DRV5055A4 at the end of its wires, 47 kΩ up to 3.3 V and 47 kΩ on into the converter, 100 nF | the magnet that gives the joint's first zero. The two resistors make a broken wire tell |
| Motion | LSM6DSV16X beside a mounting screw, on the beat of CAN C | ADR-001 |
| Lights | 74LVC2T45, for lights of the kind SK9822 | lifts 3.3 V to 5 V. The firmware keeps each colour at 10 mA or less: 0.24 A for eight |
| Fan | AO3422 and a diode | |
| Lights and fan | a fuse each that heals itself, 0.5 A | on a board at 70 °C it holds 0.31 A; the lights take 0.24, the fan 0.15 (assumed) |
| Trigger | LTV-217 optocoupler | ADR-001, "Two sides" |

- **Its two mounting screws may have washers:** no copper is nearer than 3.5 mm to their middles on the outer sides.
- **The 48 V run on three layers** up the left side and along the top. Reckoned through the copper as drawn: 10 A from "in" to "on" and back lose 0.5 W, 5 A to the joint 0.1.
- **Ordered with its holes filled and plated over,** which the maker does by default from six layers up. Some stand in small pads and would drink their solder otherwise. Four layers have no room to avoid that.
- **It has rules of its own** (`t-board.kicad_dru`), which the board check tries: 0.5 mm from bare 48 V to every other pad and track, 0.35 between 48 V under its mask and what is soldered or changed by hand here, the module's sockets and the two spring pins, 2 mm round the camera's two wires, no feed so thin that it burns before its fuse.
- **The board's zero does not touch its mounting screws:** the power side is tied to earth once, in the power box.
- **An ESP32-S3-Zero or -C6-Zero fits the same sockets.** They have every pin used here but GP9, the motion sensor's "ready", which can be read over its data line instead. Whether the tie would press one of their buttons, and what the two spring pins meet on their underside, is not looked at; those lead to the probe's plug alone.

## The module in its sockets

**To change it, the board stays in the arm.** Power off, the shell over the board off, the tie cut, and the module is lifted straight out by the tape under it. A new program goes in by its own USB socket, at a computer; a broken one is replaced. Then back in with a new tie. [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md), section 2, says why.

- **The sockets:** strips of 9, 9 and 2 with round contacts, 2.54 mm apart, 2.1 mm above the board, legs 0.74 mm, gold on the contacts. **The pins:** round, 0.46 mm, gold, 3.2 mm long below their plastic. So the module stands 3.9 mm above the board. Common square pins of 0.64 mm do not go in, and a module bought with its pins on has those.
- **20 pins, not 23.** GP11 to GP13 (B1 to B3 on the board) carry nothing here, and the tie passes there. A module with all 23 pins does not go in. It goes in one way round only.
- **The strip of two is filed at both ends** until it stands free: one end meets the strip of nine beside it, the other the tie. The order says so.
- **The board house fits the sockets,** through holes, soldered from below. If it does not have them, a hand does it: the nearest other part is 0.5 mm away there.
- **The pins go into each module by hand,** 20 joints, on the board itself: that way they stand as the sockets do. The pins into the sockets first, then the tape across (below), as it cannot go under a module that is soldered, then the module on top. The two spring pins push it up, 4.5 mm high when free where the module has to sit at 3.9: a piece of wood holds it down on the pins' plastic until one joint in each corner is hard. Then the rest, all from above.
- **The tie,** 2.5 mm wide, comes up through one slot, goes round the module's end, over its USB socket, between its two buttons, round the other end and down through the second slot. Its head sits behind the buttons. It pulls almost straight down. Its tail is cut off.
- **The tape is the handle.** No finger gets under the module, and at the shoulder there is little above it. So a strip of the looms' cloth tape, slit to 5 mm, folded once with its glue inside and cut to 62 mm, lies under the module along the tie's way, between the two spring pins. Its two ends come up round the module's ends and lie flat on it, under the tie; they may overlap in the middle, but not over the USB socket, where the tie is highest. With the tie cut they stand up, and pulled together they lift both ends evenly. With the shell off nothing stands above the module in any of the three places, 90 mm out (looked at on the drawn arm at rest). The two spring pins push it up with less than 2 N, which is little against 20 contacts.
- **If a socket does not hold in the shaking arm,** the same pins are soldered straight into the same holes, without the sockets and without a new board. The module then stands 1.8 mm above it, and the chips on its underside 0.8. So nothing stands on the board under it but the two spring pins. **They come off first,** as they do not go below 3.5 mm; the shortest of their family take their places, 2.0 mm free and 1.65 at the least.
- **To debug, the probe plugs into the board while it runs in the arm:** the 3-pin plug marked "probe", between the module and the right mounting screw, opens upwards and is the Raspberry Pi Debug Probe's own: clock, zero, data. Two spring pins under the module carry clock and data to its debug pads. **While the 48 V is on, only through a USB isolator.** Nothing on this board notices a bare probe, and motor current would find a second way home through that computer.
- **The chip's debug port sleeps** from power-up until it gets a fixed sequence of 128 bits, so what the motor lines throw at an empty plug does not wake it. A breakpoint stops this board's program, and with it its temperatures, its lights and its beat, not the joints.
- **The spring pins** stand 4.5 mm high when free and are pressed to 3.5 at the most; the module leaves them 3.9. Their tips are 0.9 mm wide and the module's pads 1.6 mm square, so a tip may be 0.35 mm off to any side. **The pads' places come from the maker's picture,** see "Before it is ordered".
- **The module's USB socket is not used while it is in:** a mounting screw's head and the 48 V stand in front of it, and a computer's cable would join the arm's zero to earth.
- **The spring pins shake with the module too.** A break there costs the debugging and nothing else: no signal of the board's work goes over them.
- **Not known:** how firmly the contacts grip, so how hard one has to pull, and how often a module may be pulled. The makers' pages do not say. It is tried on the first boards.

## Before it is ordered

- **The two debug pads' places, held against a module in the hand** or against a drawing of the maker's with sizes: 2.54 mm to either side of the module's centre line, 1.28 mm from its edge at the USB end. They are read off the maker's picture. If they are more than 0.35 mm elsewhere, P1 and P2 move; nothing else on the board hangs on them.
- **Four in one panel, two by two, with a rim:** about 116 x 112 mm. By JLCPCB's fee pages, read on 2026-12-28, parts on both sides need its dearer class, and there a single board has to be 70 x 70 mm or larger. This one is 52 x 50. Nothing on the board changes for it.
- **The fourth XT30, "48 V clamp", is soldered in by hand** on the board for the base, and on no other: the three come alike from the board house.

## First try, on the bench

**The module already has its [program](../../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes to "48 V in" by a lead with an XT30. Nothing else is in. The board lies on wood, as its pins' ends are live underneath. The holes with a ring are for the meter's tip; their names are printed beside them.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet. The beeper from "0 V" to "48 V", to "5 V" and to "3.3 V" | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. "48 V" has 30 V, "5 V" 4.7 to 5.2 V. The plugs "on" and "joint": 30 V each |
| 3 | Off. The module into its sockets, its USB socket towards the board's edge with the two 48 V plugs. 30 V again, limit 0.1 A | 0.01 to 0.04 A. "3.3 V" has 3.2 to 3.4 V. The module's light flashes **once**, pauses, and so on without end: the T board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the board's own fuse of 1 A: a bench supply gives 30, and every part before the 5 V stands 100.

**Not tried here,** as it takes the control board on the other end of the CAN line: which joint it is, the CAN lines, volts and amps, the mark, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

## Pins

| Pin | For |
|---|---|
| GP0, GP1 | the eight inputs (I2C0): data, clock |
| GP2, GP3, GP4 | CAN C: send, receive, silent (high is silent, and a resistor holds it there) |
| GP5, GP6 | lights: data, clock. The program puts them out itself, as these pins have no SPI that fits |
| GP7 | fan |
| GP8 | trigger |
| GP26, GP27, GP28, GP29 | motion sensor (SPI1): clock, data out, data in, select |
| GP15, GP9 | motion sensor: the beat it samples on; "a sample is ready" |
| GP14 | a test pad, left alone. The firmware's text goes out by the debug plug: with this module in the forearm board's sockets by mistake, a pin that rests high here would ask for the tool's 48 V |

GP10 to GP13 are free. Each part has the pins that face it.

**The eight inputs** (TLA2528, its address pin open), all against 3.3 V:

| Input | For |
|---|---|
| AIN0 | the 48 V, which reads as 1.92 V |
| AIN1 | the amps: 1.65 V at none, 66 mV less for each ampere that goes on. All that hangs behind "48 V in": this board, the joint beside it, the clamp and every joint beyond. Its zero may be off by 17 mV, 0.26 A, and wanders by half of that as it warms by 40 °C |
| AIN3, AIN4 | first and second temperature sensor: 100 kΩ up to 3.3 V, the NTC down to zero |
| AIN2 | the mark: 1.65 V with no magnet near, 0.6 to 1 V away from that in front of one, to the side its pole gives. Within 0.15 V of 0 or of 3.3 V: a wire is off, or the sensor is dead |
| AIN5 | which joint: 100 kΩ up, the resistor in the sensors' plug down. 0.60 V at J1, 1.34 at J2, 2.27 at J3; 0 or 3.3 V is no answer |
| AIN6, AIN7 | 3.3 V and zero: they tell the program that this T board reads a mark |

**The trigger rests with GP8 high** and goes low for the pulse. At a restart it is low for a moment, so the camera may take one picture nobody asked for.

## What the firmware has to keep

- **It reads which joint it is only 100 ms after the start,** twice, and the two must agree. The input has 100 nF behind 100 kΩ: a board at J2 or J3 passes through J1's voltage in its first milliseconds, and two boards would then answer to one number.
- **Only within 0.15 V of one of the three voltages is it an answer.** Anything else is a plug that is missing or sits badly: the board stays silent and shows a fault with its lights.
- **A temperature sensor near an end of its range is none.** Over 3.1 V the wire is broken, which would read as deep frost; under 0.05 V it is shorted. The board says "no value" then, not a temperature.
- **When nothing is acknowledged for 100 ms, or more frames were broken than whole in 100 ms, it stops sending:** it drops the frames that wait and tries one a second, for 5 ms at most, starting can2040 anew each time, until one is acknowledged or it hears another. It goes on listening and acknowledging meanwhile. Broken frames are can2040's `parse_error`, whole ones those sent and heard. With a wire of CAN C on 48 V, sending without end would put up to 3.6 W into the CAN part.
- **At most 10 mA for each colour of a light,** see above.
- **The amps are the mean of at least 50 readings,** as one alone is noisy by 0.1 A.

- **It keeps the highest amps it read since it was last asked,** besides the mean: the clamp's trial lasts 4 to 8 ms.

**The 48 V on a plug other than "in" are found when the drives are switched on.** The control board or the computer looks for it, as this board does not know when that is:

- **Each T board's amps have to rise as the drives go on,** from the mean over 0.3 s just before to the same once the brakes are open and the arm stands. If they do not, the arm says which board and what to look at: "The amps of the T board at J2 did not rise. Is the plug that brings the 48 V in '48 V in'?" It is a message, not a stop: nothing is at risk. A dead sensor shows in the same way.
- **Why this works:** with the plug in "in" everything flows through the sensor one way. In another only what hangs on "in" does, and the other way, so the amps fall. By sum, with the sensor at its worst and only 2.5 W more for each joint: at least 0.15 A up when it is right, and at least 0.01 A down when it is wrong.
- **Why not at the first power-up:** joints that only wait take 3 to 5 W each (a guess), no more than the sensor's zero may be off.
- **Not known yet:** how much more a joint takes with its drive on. The first one on the bench shows it, and half of that is the limit.
- **At the base the clamp's trial fails as well** then, as its amps do not pass the sensor. So that message names this cause too.

## Room

- **52 x 50 x 1.6 mm,** six layers of copper, parts on both sides. Two M3 holes, 36 mm apart.
- **Every plug is at an edge or opens upwards,** and its name is printed beside it. Seen on the side with the plugs, "T board 2" upright:

  | Edge | From one end to the other |
  |---|---|
  | upper, from the left | 48 V on; 48 V joint; CAN on; 48 V clamp |
  | lower, from the left | 48 V in; CAN in; sensors; camera |
  | right, from above | joint's CAN; shell |

- **Above the board** the tie over the tape and the module's USB socket reaches 9.7 mm, the module 9.2, the highest capacitor 7.7. The upright plugs reach some 13 with their wires. The room is 14.
- **Below it** the lowest is its fuse, live at 48 V: 2.8 mm from the parts' side, 1.2 below the board. The room is 6 mm.
- **It stands on two screws,** and a carrier may hold it up at two places more, 6 mm across: under "CAN on", and between "CAN in" and "sensors". No part and no bare metal is there.
- **All that carries it is printed,** so its zero touches the arm's metal nowhere.

- Where each of the three goes: [`place.toml`](place.toml).

## Done when

- `python Hardware/boards/check.py t-board` passes, and its STEP file sits in the arm's model at all three joints.
- Each case above has been gone through on the finished circuit.
