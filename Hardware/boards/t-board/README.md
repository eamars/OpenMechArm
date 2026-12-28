# T board

What it rests on is decided in [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md) and [ADR-003](../../../docs/developments_plans/ADR-003-who_controls_what/README.md).

Three alike, one each at J1, J2 and J3. It branches the arm's 48 V to the joint beside it, senses, and drives lights, a fan and a camera's trigger. **Nothing that moves or stops the arm hangs on it.**

## What meets it

| Place | Wires |
|---|---|
| Six M3 terminals for ring lugs | plus in, on, to the joint; minus in, on, to the joint. 16 AWG, at one long edge. **The wire that brings the 48 V goes on the outermost plus, with "in" printed beside it,** as the amps are measured behind it. The other two plus are one copper, and so are the three minus: any of them. On a wrong plus nothing breaks, and the arm can tell: see "What the firmware has to keep" |
| Plug, 5 pins | CAN C in, a pair; and a resistor in the plug that says which joint this is: 22 kΩ at J1, 68 at J2, 220 at J3 |
| Plug, 3 pins | CAN C on, a pair |
| Small plug, 4 pins | lights: 5 V, zero, clock, data |
| Plug, 6 pins | two temperature sensors (100 kΩ NTC) and a 5 V fan, a pair each. The fan sits in the skin: a small plug in its wires lets it come off with the shell, while the sensors stay glued on |
| Plug, 2 pins | a camera's trigger: isolated, an open output |
| Small plug, 3 pins, beside the module | the debug probe: clock, zero, data |

- **No two of the arm's plugs have the same number of pins,** so none fits a wrong socket. The probe's is of the small kind, as the lights' is, and could go into that wider socket too, whose 5 V can cost the probe. They stand at the other long edge. All are JST GH, which latch, but the lights' and the probe's.
- **The lights' plug is a smaller kind, JST SH.** The safety line at each joint has 4 pins in a GH plug, with 24 V on the first: in the lights' socket it would kill this board. An SH plug holds by friction alone; if it comes off, the lights go dark and nothing else happens.
- **The temperature sensors,** glued on before plugs and skin hide the place. A joint reports its own warmth, so none goes on a joint:

  | Board | First sensor | Second sensor |
  |---|---|---|
  | J1 | in the air under the skin, beside the board; it steers the fan | on the base top, beside the base joint |
  | J2 | the same | on the shoulder bracket, beside the shoulder joint |
  | J3 | on the upper arm, at its shoulder end | on the upper arm, at its elbow end. The two give the bar's length as it warms |

- **Everything here is on the power side** but the trigger's two wires, which belong to the camera and the Jetson.
- **No 120 Ω:** CAN C ends at the control board and at the forearm board.
- **The screws are M3 x 6,** as on the gripper's motor, with thread glue. Their ends come out 0.7 mm below the board, live. The arm's usual M3 x 10 would reach the earthed metal.
- **A lug that turns with its screw does no harm:** plus and minus stand 10 mm apart where they meet, the lugs' plastic sleeves touch after 18 to 27°, and the bare metal is still 3.2 mm apart then. With both askew the same way as far as they go it is 0.7 to 1 mm. How that was reckoned, and for which lugs: [forearm board](../forearm-board/README.md). So only lugs with a sleeve, never bare ones.
- **All six are alike,** where the [forearm board](../forearm-board/README.md) has M4 for the trunk, so that nothing else fits there. Here an M4 nut has no room: it is 8.7 mm wide, the lugs stand 7.8 apart, and the board may not grow. And a wrong plus costs only a wrong reading, as there is no fuse behind it.

## What it must stand

| Case | What has to happen |
|---|---|
| Plugged onto a live line; the line at 60 V, or at 76 V | nothing is broken (`python Hardware/boards/t-board/line.py`) |
| Plus and minus changed over | nothing on this board is broken. What the joint does then is not known |
| A part on the board shorts the 48 V | its own fuse blows; the joints keep their power, and CAN C goes on to the next board |
| The main fuse's worst short, 19.6 A for a minute and a half | the path from terminal to terminal stands it |
| The board is dead, or its firmware hangs | CAN C works for the others |
| A light's or the fan's wires touch each other or metal | that output cuts itself off. Until it has, a second or so, the board may restart |
| 48 V touches the lights' or the fan's plus | **this board is lost;** the joints and CAN C go on. Accepted: the lights' and the fan's wires run in a sleeve where they pass the 48 V |
| A CAN wire touches 48 V | the line is dead, nothing is broken, and it may stay so for good: the firmware stops sending on it, see "What the firmware has to keep". So no protection diode that opens below 60 V |
| A USB cable on the bench, without the 48 V | runs the module alone, feeds only the small 3.3 V parts |

## How it is built

| Block | Parts | Why |
|---|---|---|
| Processor | RP2350-Zero in low sockets, a cable tie over it | ADR-001. It gets its first firmware by USB before it goes in, later ones over CAN. How it is held and changed is below. Firmware that hangs is ended by the chip's own watchdog |
| 48 V in | fuse 1 A, 125 V (Littelfuse 0451 001); diode M7; 22 µF, 100 V | the diode holds a wrong connection back: it sees 135 V then, more than a 100 V part stands. It also keeps this board's capacitor from feeding the arm after a stop |
| 48 to 5 V | LM5164, 1 A, coil 47 µH | stands 100 V. 0.6 A are needed (sum) |
| Amps | CC6920BSO-20A, a Hall sensor in the plus wire between "in" and the other two | isolated, so no part that measures touches 48 V; 40 A for good, 0.9 mΩ. On all three boards, so that they stay alike and each joint's share is known. **Its output falls as the current rises,** from half of 3.3 V by 66 mV an ampere |
| Volts, amps, warmth, which joint | TLA2528: eight inputs, 12 bit, on I2C | leaves the module's pins free. The volts are true to 3.5 % by the parts alone: set right once, on the bench |
| CAN | TCAN1042HV, ±70 V | its standby pin is the gate: a resistor holds it silent until the firmware speaks |
| Motion | LSM6DSV16X beside a mounting screw, on the beat of CAN C | ADR-001 |
| Lights | 74LVC2T45, for lights of the kind SK9822 | lifts 3.3 V to 5 V. The firmware keeps each colour at 10 mA or less: 0.24 A for eight |
| Fan | AO3400A and a diode | |
| Lights and fan | a fuse each that heals itself, 0.5 A | on a board at 70 °C it holds 0.31 A; the lights take 0.24, the fan 0.15 (assumed) |
| Trigger | LTV-217 optocoupler | ADR-001, "Two sides" |

- **No washer under its two mounting screws:** the head alone leaves 1.7 mm to the camera's pads, a washer 0.9.
- **Ordered with its holes filled and plated over,** which the maker does by default from six layers up. Some stand in small pads and would drink their solder otherwise. Four layers have no room to avoid that.
- **It has rules of its own** (`t-board.kicad_dru`), which the board check tries: 0.5 mm round bare 48 V, 0.35 between 48 V under its mask and the legs of the module's sockets, 2 mm round the camera's two wires, no feed so thin that it burns before its fuse.
- **The board's zero does not touch its mounting screws:** the power side is tied to earth once, in the power box.
- **An ESP32-S3-Zero or -C6-Zero fits the same sockets.** They have every pin used here but GP9, the motion sensor's "ready", which can be read over its data line instead. Whether the tie would press one of their buttons, and what the two spring pins meet on their underside, is not looked at; those lead to the probe's plug alone.

## The module in its sockets

**To change it, the board stays in the arm.** Power off, the skin over the board off, the tie cut, and the module is lifted straight out by the tape under it. A new program goes in by its own USB socket, at a computer; a broken one is replaced. Then back in with a new tie. [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md), section 2, says why.

- **The sockets:** strips of 9, 9 and 2 with round contacts, 2.54 mm apart, 2.1 mm above the board, legs 0.74 mm, gold on the contacts. **The pins:** round, 0.46 mm, gold, 3.2 mm long below their plastic. So the module stands 3.9 mm above the board. Common square pins of 0.64 mm do not go in, and a module bought with its pins on has those.
- **20 pins, not 23.** GP11 to GP13 (B1 to B3 on the board) carry nothing here, and the tie passes there. A module with all 23 pins does not go in. It goes in one way round only.
- **The strip of two is filed at both ends** until it stands free: one end meets the strip of nine beside it, the other the tie. The order says so.
- **The board house fits the sockets,** through holes, soldered from below. If it does not have them, a hand does it: the nearest other part is 0.5 mm away there.
- **The pins go into each module by hand,** 20 joints, on the board itself: that way they stand as the sockets do. The pins into the sockets first, then the tape across (below), as it cannot go under a module that is soldered, then the module on top. The two spring pins push it up, 4.5 mm high when free where the module has to sit at 3.9: a piece of wood holds it down on the pins' plastic until one joint in each corner is hard. Then the rest, all from above.
- **The tie,** 2.5 mm wide, comes up through one slot, goes round the module's end, over its USB socket, between its two buttons, round the other end and down through the second slot. Its head sits behind the buttons. It pulls almost straight down. Its tail is cut off.
- **The tape is the handle.** No finger gets under the module, and at the shoulder there is little above it. So a strip of the looms' cloth tape, slit to 5 mm, folded once with its glue inside and cut to 62 mm, lies under the module along the tie's way, between the two spring pins. Its two ends come up round the module's ends and lie flat on it, under the tie; they may overlap in the middle, but not over the USB socket, where the tie is highest. With the tie cut they stand up, and pulled together they lift both ends evenly. A hand or slim pliers get to them in all three places once the skin is off (searched on the drawn arm): straight from above at the shoulder and the elbow, slanting from the front at the base, under J1.
- **At the shoulder one finger holds the fan's and the sensor's wires aside** meanwhile: they pass 10.7 mm above the board, and the module's top comes up to 11.3 before its pins are free. The two spring pins push it up with less than 2 N, which is little against 20 contacts.
- **If a socket does not hold in the shaking arm,** the same pins are soldered straight into the same holes, without the sockets and without a new board. The module then stands 1.8 mm above it, and the chips on its underside 0.8. So nothing stands on the board under it but the two spring pins. **They come off first,** as they do not go below 3.5 mm; the shortest of their family take their places, 2.0 mm free and 1.65 at the least.
- **To debug, the probe plugs into the board while it runs in the arm:** the 3-pin plug marked "probe", between the left mounting screw and the module, opens upwards and is the Raspberry Pi Debug Probe's own: clock, zero, data. Two spring pins under the module carry clock and data to its debug pads. **While the 48 V is on, only through a USB isolator.** Nothing on this board notices a bare probe, and motor current would find a second way home through that computer.
- **The chip's debug port sleeps** from power-up until it gets a fixed sequence of 128 bits, so what the motor lines throw at an empty plug does not wake it. A breakpoint stops this board's program, and with it its temperatures, its lights and its beat, not the joints.
- **The spring pins** stand 4.5 mm high when free and are pressed to 3.5 at the most; the module leaves them 3.9. Their tips are 0.9 mm wide and the module's pads 1.6 mm square, so a tip may be 0.35 mm off to any side. **The pads' places come from the maker's picture,** see "Before it is ordered".
- **The module's USB socket cannot be used while it is in:** the capacitor stands in front of it.
- **The spring pins shake with the module too.** A break there costs the debugging and nothing else: no signal of the board's work goes over them.
- **Not known:** how firmly the contacts grip, so how hard one has to pull, and how often a module may be pulled. The makers' pages do not say. It is tried on the first boards.

## Before it is ordered

- **The two debug pads' places, held against a module in the hand** or against a drawing of the maker's with sizes: 2.54 mm to either side of the module's centre line, 1.28 mm from its edge at the USB end. They are read off the maker's picture. If they are more than 0.35 mm elsewhere, P1 and P2 move; nothing else on the board hangs on them.
- **Four in one panel, two by two, with a rim:** about 100 x 70 mm and more. By JLCPCB's fee pages, read on 2026-12-28, parts on both sides need its dearer class, and there a single board has to be 70 x 70 mm or larger. This one is 50 x 34. Nothing on the board changes for it.

## First try, on the bench

**The module already has its [program](../../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes on by its lead with the two M3 ring lugs: red on the outermost plus, with "in" beside it, black on any minus. Nothing else is in. The board lies on wood, as the screws' ends are live underneath. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet. The beeper from plus to minus, and at 1 | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. At 1: 4.7 to 5.2 V. The other two plus: 30 V |
| 3 | Off. The module into its sockets, its USB socket up and towards the capacitor. 30 V again, limit 0.1 A | 0.01 to 0.04 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. Its light flashes **once**, pauses, and so on without end: the T board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the board's own fuse of 1 A: a bench supply gives 30, and every part before the 5 V stands 100.

**Not tried here,** as it takes the control board on the other end of the CAN line: which joint it is, CAN C, volts and amps, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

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
| GP14 | a test pad, left alone. The firmware's text goes out by the debug plug: with this module in the forearm board's sockets by mistake, a pin that rests high here would ask for the tool's 24 V |

GP10 to GP13 are free. Each part has the pins that face it.

**The eight inputs** (TLA2528, its address pin open), all against 3.3 V:

| Input | For |
|---|---|
| AIN0 | the 48 V, which reads as 1.92 V |
| AIN1 | the amps: 1.65 V at none, 66 mV less for each ampere that goes on. All that hangs behind the "in" lug: this board, the joint beside it and every joint beyond. Its zero may be off by 17 mV, 0.26 A, and wanders by half of that as it warms by 40 °C |
| AIN3, AIN4 | first and second temperature sensor: 100 kΩ up to 3.3 V, the NTC down to zero |
| AIN5 | which joint: 100 kΩ up, the plug's resistor down. 0.60 V at J1, 1.34 at J2, 2.27 at J3; 0 or 3.3 V is no answer |
| AIN2, AIN6, AIN7 | tied to zero |

**The trigger rests with GP8 high** and goes low for the pulse. At a restart it is low for a moment, so the camera may take one picture nobody asked for.

## What the firmware has to keep

- **It reads which joint it is only 100 ms after the start,** twice, and the two must agree. The input has 100 nF behind 100 kΩ: a board at J2 or J3 passes through J1's voltage in its first milliseconds, and two boards would then answer to one number.
- **Only within 0.15 V of one of the three voltages is it an answer.** Anything else is a plug that is missing or sits badly: the board stays silent and shows a fault with its lights.
- **A temperature sensor near an end of its range is none.** Over 3.1 V the wire is broken, which would read as deep frost; under 0.05 V it is shorted. The board says "no value" then, not a temperature.
- **When nothing is acknowledged for 100 ms, or more frames were broken than whole in 100 ms, it stops sending:** it drops the frames that wait and tries one a second, for 5 ms at most, starting can2040 anew each time, until one is acknowledged or it hears another. It goes on listening and acknowledging meanwhile. Broken frames are can2040's `parse_error`, whole ones those sent and heard. With a wire of CAN C on 48 V, sending without end would put up to 3.6 W into the CAN part.
- **At most 10 mA for each colour of a light,** see above.
- **The amps are the mean of at least 50 readings,** as one alone is noisy by 0.1 A.

**The 48 V on a wrong plus lug is found when the drives are switched on.** The control board or the computer looks for it, as this board does not know when that is:

- **Each T board's amps have to rise as the drives go on,** from the mean over 0.3 s just before to the same once the brakes are open and the arm stands. If they do not, the arm says which board and what to look at: "The amps of the T board at J2 did not rise. Is the wire that brings the 48 V on the + with 'in' beside it?" It is a message, not a stop: nothing is at risk. A dead sensor shows in the same way.
- **Why this works:** on the right lug everything flows through the sensor one way. On a wrong one only the wire on "in" does, and the other way, so the amps fall. By sum, with the sensor at its worst and only 2.5 W more for each joint: at least 0.15 A up on the right lug, and at least 0.01 A down on a wrong one.
- **Why not at the first power-up:** joints that only wait take 3 to 5 W each (a guess), no more than the sensor's zero may be off. A right board could then read -0.04 A and a wrong one +0.3 A.
- **Not known yet:** how much more a joint takes with its drive on. The first one on the bench shows it, and half of that is the limit.

## Room

- **50 x 34 x 1.6 mm,** six layers of copper, parts on both sides. It may not grow: behind the shoulder there are 2 mm to spare. Small plugs at one long edge, 15 mm free in front of them. Lugs at the other, their wires leave over it.
- **Two M3 holes, 38 apart,** on a line 10.3 mm from the plugs' edge. The upper arm's threads are 19 apart, so that is two steps.
- **10 mm above the board:** the tie over the tape and the module's USB socket reaches 9.7, its head 8.4, the module 8.1, the highest capacitor 7.7. **Above that room:** 29 mm to J1 at the base and 19 to the first wires at the elbow. **At the shoulder the fan's and the sensor's wires pass 10.7 mm above the board,** 1.0 over the tie. The skin is at 16.3.
- **5 mm below the board, 4 on the base plate:** parts to 2.8, the tie 1.1, the sockets' legs 0.5. The lowest is the fuse, live at 48 V: 1.2 mm to the earthed plate there, 0.6 with a bent board and every tolerance against it.
- **Metal under it is earthed.** The terminals end flush with the underside.
- Where each of the three goes: [`place.toml`](place.toml).
