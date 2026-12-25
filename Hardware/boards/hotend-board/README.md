# Hotend's board

One, on the hotend tool behind the extruder's motor. It heats, reads the nozzle's temperature, turns the extruder, runs both fans, and says on the tool's CAN line that this tool is the hotend.

## What it does

- **One cable from the tool plate is enough:** 24 V and CAN. Everything else on the tool ends here.
- **The heater has a switch in each of its two wires.** One regulates. The other is held on by a small circuit that trusts nobody: see "What keeps the heater from running away".
- **The heatsink's fan runs as long as there are 24 V,** with or without a processor. Its amps are read, so a missing or dead fan shows.
- **The extruder's motor** gets up to 0.69 A for good (RMS), 0.98 A at the peak. The LGX Lite is made for 0.45 to 0.65 A.
- **It measures the tool's motion** 1000 times a second, on the same beat as the other boards.

## Plugs

No two are of the same kind, so nothing goes into a wrong socket.

| Plug | Kind | Pins |
|---|---|---|
| J1, 24 V and CAN | Molex Micro-Fit 3.0, two rows of three (43025-0600) | 1 and 4: 24 V; 2 and 5: zero; 3: CAN high; 6: CAN low |
| J3, heater | Molex Micro-Fit 3.0, two pins (43645-0200) | either way round |
| J2, extruder's motor | JST XH, 4 pins (XHP-4) | 1 and 2: one coil; 3 and 4: the other. The LGX Lite's wires in the order blue, yellow, green, red |
| J4, fans and sensor | JST GH, 9 pins (GHR-09V-S) | 1 and 2: heatsink's fan, plus and minus; 3 and 4: cooling fan, plus and minus; 5 to 7 empty; 8 and 9: sensor, either way round |

- **Contacts:** Micro-Fit 43030-0007 for 20 to 24 AWG and 43030-0004 for the two thin CAN wires (26 to 30 AWG); XH SXH-001T-P0.6; GH as in all our plugs.
- **J1's cable** has two wires of 20 AWG each for plus and zero, from the [pad board](../pad-board/README.md)'s "+" and "-", and two thin ones from its H and L. The pad board gets no bridge: that is the hotend's sign.
- **There is no 120 Ω here,** as in no tool.
- **The sensor has to be a Semitec 104NT-4-R025H42G** (100 kΩ at 25 °C; Slice, Phaetus and others sell it as "104NT"). With another one the board's own limit sits at a wrong temperature; with a PT1000 there is none.

## What keeps the heater from running away

Left on, the heater goes far beyond what nozzle and sensor stand, and it has no cut-off of its own. So:

1. **U5, in the plus wire, regulates.** It limits its own current, and switches off when it gets too hot.
2. **Q1, in the minus wire,** is on only while the firmware gives a beat **and** the sensor reads less than 320 °C. Without a beat it opens within 0.15 s, whether the firmware's pin stays high or low. Both conditions work without the processor.
3. **The forearm board** can take the 24 V away.

- **Each switch can be tried by itself** before every heating, and so can the 320 °C: Q3 lays 47 Ω beside the sensor, which then reads a little too hot.
- **51 failures were tried in a simulation** ([`heater.py`](heater.py)), each run through the six steps below: every small part round Q1 open or shorted, neighbouring legs bridged, both switches stuck or dead, a heater's wire broken or on zero. The steps show 47. With the other 4 the heater still goes off when it has to.
- **What this does not see:** both guards believe the same sensor. 30 Ω too much in its wires, a bad crimp, and the nozzle is 261 °C when it should be 250, and the limit opens at 375. If the sensor slips out of the heater's block, there is no limit. The rules below are for that.

## What the firmware has to keep

AIN0 to AIN6 are the measuring part's inputs, listed under "Pins".

**The beat**

- The loop that has just read the sensor turns the beat's pin over, 1000 to 10,000 times a second. Never by PWM, PIO, DMA or a timer: those go on when the firmware hangs. A reading that failed counts as none, and the pin does not turn over.
- No beat and no heat after a restart, nor when for 1 s nobody on CAN has said how hot it should be. The 24 V may come back by themselves.

**Six steps before each heating, and once an hour while hot**

1. HEAT low, beat on. Within 0.1 s AIN5 reads 2.1 to 2.7 V.
2. LIMIT_TEST high. Within 0.2 s AIN5 is under 0.5 V and AIN2 under 0.1 V. More on AIN2: U5 is stuck on.
3. LIMIT_TEST low. Within 0.1 s AIN5 is back in its window. Do not go on before that, or step 4 proves nothing.
4. The beat stops **with its pin high.** Within 0.2 s AIN5 is under 0.5 V.
5. HEAT high for 4 ms, beat still stopped. AIN2 reads what AIN0 reads, within 0.1 V: U5 closes, Q1 is open, the heater is whole. HEAT low.
6. Beat on, wait for AIN5's window, HEAT high. After 50 ms AIN2 is under 0.02 V, and AIN1 reads 0.4 to 2.5 V.

If one of them fails, it does not heat, and says which. None may be left out or cut short: only step 2 shows a U5 that is stuck on or a dead 320 °C limit, only step 5 a Q1 that is stuck on or a heater's wire on zero. While LIMIT_TEST is high and 10 ms after, the sensor's reading counts for nothing.

**While it heats**

The figures are a first choice; the bench settles them.

| What it sees | What it does |
|---|---|
| AIN3 over 3.28 V | no sensor: no heat |
| Full heat for 10 s, more than 10 °C below what was asked, and the sensor rises by less than 10 °C | off. The sensor has slipped out, or is a wrong one |
| The sensor falls by 20 °C in 0.5 s | off. A broken wire, not a cold nozzle |
| 15 °C above what was asked for 2 s, and not falling | stop the beat, not only HEAT: that is the way out when U5 is stuck |
| AIN1 over 3 V | a short. Off, and it stays off until somebody has looked |
| AIN6 under 0.05 V for 1 s | the heatsink's fan is missing or dead: off. A jammed one may still draw enough to pass |

- **290 °C is the most it accepts.** With all tolerances the board's own limit may open at 301 °C in the metal.
- HEAT switches at 10 Hz or slower.

**The motor**

- The driver stays in its lowest range of current. With the two higher ones this board would let the motor have more than it stands.
- After a dip of the 24 V the driver has forgotten its settings, and shows it by its reset flag.

**Taking the tool off:** not above 50 °C, as the fan stops with the 24 V. So the board says on CAN how hot the nozzle is, in the telegram "heat" of [`arm/buses.toml`](../../../arm/buses.toml), or "no value" when the sensor gives nothing, which counts as hot. During the six steps it goes on saying the last reading from before them.

## Pins

CAN part and motion sensor as on the [T board](../t-board/README.md).

| Pin | For |
|---|---|
| GP2, GP3, GP4 | CAN: send, receive, silent (high is silent, and a resistor holds it there) |
| GP26, GP27, GP28, GP29 | motion sensor (SPI1): clock, data out, data in, select |
| GP15, GP9 | motion sensor: the beat it samples on; "a sample is ready" |
| GP13 | HEAT: U5 on |
| GP12 | LIMIT_TEST: makes the sensor read too hot |
| GP11 | the beat that holds Q1 |
| GP10 | the motor driver's one wire (UART both ways, by PIO) |
| GP5, GP6, GP8 | motor: off (high is off, and a resistor holds it there), step, direction |
| GP7 | cooling fan |
| GP0, GP1 | the measuring part (I²C) |
| GP14 | a test pad: text from the firmware |

The measuring part, a TLA2528, against 3.3 V:

| Input | What | Volts |
|---|---|---|
| AIN0 | the 24 V | 1.85 at 24 V |
| AIN1 | the heater's amps, only while HEAT is high | 0.31 for each ampere, give or take 18 % at 2 A |
| AIN2 | the heater's minus wire | as AIN0 when only U5 is on |
| AIN3 | sensor | against 2.2 kΩ to 3.3 V: 0.12 at 300 °C, 1.9 mV for a degree there |
| AIN5 | Q1's gate, halved: is it held on? | 2.4 |
| AIN6 | the heatsink fan's amps | 2.2 for each ampere: 0.14 for a fan of 65 mA |
| AIN4, AIN7 | not used, on zero | 0 |

How warm the board is, the motion sensor beside the heater's switch and the motor's driver say.

## Room

- **46 x 44 x 1.6 mm, six layers of copper,** parts on both sides: up to 9 mm on the outer one, 4.2 on the one towards the motor.
- **Two M3 holes near its upper edge, 38 apart,** the motion sensor beside one of them. Two M3 x 10 hold it on the printed holder under the cooling fan's screws. What presses on the board there may be 6.8 mm wide at most.
- **Ordered with its holes filled and plated over,** as the maker does from six layers up: many stand in small pads and would drink their solder otherwise.
- **Power and heater plug in at one side, motor, fans and sensor at the other.** The USB socket looks away from the nozzle. The first firmware goes in by it on the bench, later ones over CAN. With the arm's 48 V on, only through a USB isolator.
- Where it goes: [`place.toml`](place.toml).

## Putting it together

- **First the supply, then the module.** Before the module is soldered on, the board gets 24 V from a bench supply set to 0.1 A, and C8 has to show 5 V. A splash of solder at the supply's small parts could otherwise put 24 V on the module.
- **Measure J1's cable before it is plugged in,** from the pads to its plug. With plus and minus changed over a diode takes the current until the forearm board switches off; that saves the board, but it is no way to find out.
- **Tie the sensor's two wires to the holder,** so that a pull on them cannot draw the sensor out of the heater's block.
- **Check the heater's two wires against the sensor's and against the block:** no connection.
- **The cooling fan's two wires must not touch:** Q2 would not stand that. All other shorts on a plug end in a fuse or a switch that protects itself.

## To see on the bench

- Whether the ripple of the heatsink fan's amps tells a stuck fan from a turning one. The input lets 400 to 1000 Hz pass; what this fan gives, nobody has measured.
- How warm U5, Q1 and the driver get with the nozzle at 300 °C. Reckoned: U5 1 W for the first seconds, then a tenth to a fifth of it.

## Done when

- `python Hardware/boards/check.py hotend-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
