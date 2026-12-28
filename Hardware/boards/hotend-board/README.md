# Hotend's board

One, on the hotend tool behind its printhead, an Orbiter v3.5 or a Rapido. It heats, reads the nozzle's temperature, turns the extruder, runs both fans, and says on the tool's CAN line that this tool is the hotend.

## What it does

- **The 24 V come along the filament's tube,** from a supply in the power box, and only CAN from the tool plate. So the heater's 6 A never run through the arm. Everything else on the tool ends here.
- **The heater has a switch in each of its two wires.** One regulates. The other is held on by a small circuit that trusts nobody: see "What keeps the heater from running away".
- **The heatsink's fan runs as long as there are 24 V,** with or without a processor. Its amps are read, so a missing or dead fan shows.
- **The extruder's motor** gets up to 0.69 A for good (RMS), 0.98 A at the peak. The Orbiter's maker drives it with 0.85 A, and with 0.5 to 0.6 where it is warm round it, above 60 °C. So 0.55 A here.
- **It measures the tool's motion** 500 times a second, on the same beat as the other boards.

## Plugs

No two are of the same kind, so nothing goes into a wrong socket.

| Plug | Kind | Pins |
|---|---|---|
| J1, 24 V | Amass MR30, three pins (on the cable MR30-FB) | 1: 24 V, printed "+"; 2: free; 3: zero, printed "-" |
| J5, CAN | JST GH, 3 pins (GHR-03V-S) | 1: CAN high; 2: CAN low; 3: its zero |
| J3, heater | Molex Micro-Fit 3.0, two pins (43645-0200) | either way round |
| J2, extruder's motor | JST XH, 4 pins (XHP-4) | 1 and 2: one coil; 3 and 4: the other |
| J4, fans and sensors | JST GH, 9 pins (GHR-09V-S) | 1 and 2: heatsink's fan, plus and minus; 3 and 4: cooling fan, plus and minus; 5, 6 and 7: filament switch, its zero, its signal and 5 V for it; 8 and 9: temperature sensor, either way round |

- **Contacts:** Micro-Fit 43030-0007 for 20 to 24 AWG; XH SXH-001T-P0.6; GH as in all our plugs. The MR30's are soldered.
- **J1's cable** has two wires of 18 AWG, 2.8 m from the power box, 0.9 V lost with the Rapido at full heat. The cable gets the half with the closed sockets, as it is the live side. The plug does not latch: the tube's two ties on the head's plate take the pull.
- **J5's cable** has three thin wires from the [pad board](../pad-board/README.md)'s H, L and Z. The pad board gets no bridge: that is the hotend's sign, and so its large pads get no 48 V. Between its Z and the arm's return lie 2 kΩ, so that no heater's current goes back through the arm.
- **There is no 120 Ω here,** as in no tool.
- **The Orbiter's motor:** its maker names no colours. The meter finds the two wires of a coil: a few ohms between them, nothing to the other two. If it turns backwards, the two wires of one coil change places.
- **The Orbiter's heater and sensor** may come in one 4-pin Micro-Fit plug, as its maker's own board has it: 1 and 2 the heater, 3 and 4 the sensor. It belongs into none of the sockets here and is taken apart: the heater's two into J3's plug, the sensor's into J4's at 8 and 9. **The meter first:** cold, the heater has a few ohms, the sensor some 100 kΩ.
- **The Rapido** takes up to 143 W, 6 A, for about a minute; the board turns about 1 W into heat then, most of it in U5 [sum]. Its extruder stands on the camera's mast: that motor's four wires run back along the tube from J2. Never plug or unplug a motor with the 24 V on: that can kill the driver.
- **The heatsink's fan has a third wire,** yellow, which tells its speed. It is not used: cut back and covered. Red is plus, black is minus.
- **The sensor has to be a Semitec 104NT-4-R025H42G** (100 kΩ at 25 °C; Slice, Phaetus and others sell it as "104NT"). With another one the board's own limit sits at a wrong temperature; with a PT1000 there is none. The Orbiter's maker names this type in one place and a 104GT-2 in another: they read alike within 2 °C up to 320, so either will do.

### The filament's switch

**Not used:** the owner prints without a filament sensor (2026-12-28), so no wire goes to pins 5, 6 and 7 of J4. What follows is for the day one is wanted.

The Orbiter has one built in, on a small board of its own. Pins 5 to 7 are for it; without one they stay empty.

- **It gets 5 V,** as its maker asks, less the 0.3 V that D7 takes. By the circuit of the v3.0 its output pulls to zero, or lets go and is drawn to its own supply over 22 kΩ. R40 and R41, 47 kΩ each, halve that: 1.9 V. An output that drives up by itself gives 2.4. **Above 1 V there is filament.**
- **Without a switch, or with the plug out, it reads "no filament".** So the computer asks for it only with an extruder that has one.
- **The Orbiter's plug, v3.0, by its maker's list:** the Orbiter's 4 is the switch and goes to pin 6 here; its 6 is 5 V, to pin 7 here; its 7 is zero and its 5 the data of its coloured light, and both go to pin 5 here, or the light may come on by chance. Its white light, its button and its own temperature sensor (1, 3 and 2) are not joined. The wires are 28 AWG, as for the sensors.
- **For the v3.5 the maker gives no list. So it is measured on the part before the cable is made:** 5 V from a bench supply set to 50 mA on the two pins taken for plus and zero, and the meter on the switch's pin. It has to go from 0 to nearly 5 V as filament is pushed in. If it does not, the pins stay empty and the print goes without.
- **Its three wires get a sleeve of their own,** apart from the fans' and the sensor's. 24 V from a fan's wire would kill the switch's board; ours is safe behind D7. The switch's wire on the sensor's would make 280 °C read as 271, and no step below shows that.
- **When neighbours touch in the plug:** 4 and 5, the cooling fan runs; 5 and 6, "no filament"; 6 and 7, always "filament". 7 and 8, the sensor reads as none, and the board does not heat; if the nozzle was hot, the sensor is replaced, as the 5 V have overheated it.
- **If the 5 V wire touches zero,** the board goes out, and the heater with it, until it no longer does. D7 gets too hot meanwhile and is replaced: the board may well work again without it, but then nothing holds 24 V back.

## What keeps the heater from running away

Left on, the heater goes far beyond what nozzle and sensor stand, and it has no cut-off of its own. So:

1. **U5, in the plus wire, regulates.** It limits its own current, and switches off when it gets too hot.
2. **Q1, in the minus wire,** is on only while the firmware gives a beat **and** the sensor reads less than 320 °C. Without a beat it opens within 0.15 s, whether the firmware's pin stays high or low. Both conditions work without the processor.
3. **The contact in the power box** takes the 24 V away: with every stop, and when the watch on the [control board](../control/README.md) hangs or no longer permits the heater. This board goes dark with it. So in the trial before a start the proof is that it falls silent and then reports that it starts anew.

- **Each switch can be tried by itself** before every heating, and so can the 320 °C: Q3 lays 47 Ω beside the sensor, which then reads a little too hot.
- **52 failures were tried in a simulation** ([`heater.py`](heater.py)), each run through the six steps below: every small part round Q1 open or shorted, neighbouring legs bridged, both switches stuck or dead, a heater's wire broken or on zero, the sensor's pin on 5 V. The steps show 48. With the other 4 the heater still goes off when it has to.
- **What this does not see:** both guards believe the same sensor. 30 Ω too much in its wires, a bad crimp, and the nozzle is 261 °C when it should be 250, and the limit opens at 375. If the sensor slips out of the heater's block, there is no limit. The rules below are for that.

## What the firmware has to keep

AIN0 to AIN7 are the measuring part's inputs, listed under "Pins".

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
| AIN3 over 3.28 V | no sensor: the beat stops, no heat, and the six steps are not begun |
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
| AIN7 | the filament's switch, halved | 1.9 with filament, 0 without or with the plug out |
| AIN4 | not used, on zero: it lies beside the sensor's, and a bridge of solder there has to read as too hot | 0 |

How warm the board is, the motion sensor and the motor's driver say. Neither sits near the heater's switch U5, which protects itself when it gets too warm.

## Room

- **46 x 44 x 1.6 mm, six layers of copper,** parts on both sides: up to 9 mm on the outer one, 4.2 on the one towards the motor.
- **Two M3 holes near its upper edge, 38 apart,** the motion sensor beside one of them. Two M3 x 20 hold it, through two 4 mm printed spacers, on a post of the head's printed plate, behind the motor's end. What presses on the board there may be 6.8 mm wide at most.
- **On its back the coil stands out furthest:** 4.2 mm at most, and its solder. The post has a recess for it, so that nothing touches.
- **Ordered with its holes filled and plated over,** as the maker does from six layers up: many stand in small pads and would drink their solder otherwise.
- **The 24 V plug in at the upper edge,** towards the tube, and their plug stands 2 mm out over it. **Heater and CAN plug in at one side, motor, fans and sensor at the other.** The USB socket looks away from the nozzle. The first firmware goes in by it on the bench, later ones over CAN. While the 24 V or the arm's 48 V are on, only through a USB isolator.
- Where it goes: [`place.toml`](place.toml).

## Putting it together

- **First the supply, then the module.** Before the module is soldered on, the board gets 24 V from a bench supply set to 0.1 A, and C8 has to show 5 V. A splash of solder at the supply's small parts could otherwise put 24 V on the module.
- **Measure J1's cable before it is plugged in,** from the power box to its plug, plus to "+". Then it feeds the board for the first time from a bench supply set to 1 A. With plus and minus changed over a diode takes that current for as long as it lasts; the box's supply gives more than the diode stands for good.
- **Then once more when its other end sits on the power box's terminals:** the plug still open, the box's 24 V on. The meter's red tip in the hole that meets "+", the black one in the hole that meets "-": 23 to 25 V, and no minus sign. Only then is it plugged in, with the 24 V off. Changed over at the terminals the box would kill that diode within seconds, and then perhaps the heater's switch.
- **Tie the sensor's two wires to the head's plate,** so that a pull on them cannot draw the sensor out of the heater's block.
- **Check the heater's two wires against the sensor's and against the block:** no connection.
- **The cooling fan's two wires must not touch:** Q2 would not stand that. All other shorts on a plug end in a fuse or a switch that protects itself.

## To see on the bench

- Whether the ripple of the heatsink fan's amps tells a stuck fan from a turning one. The input lets 400 to 1000 Hz pass; what this fan gives, nobody has measured.
- How warm U5, Q1 and the driver get with the nozzle at 300 °C. Reckoned: U5 1 W for the first seconds, then a tenth to a fifth of it.

## Done when

- `python Hardware/boards/check.py hotend-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
