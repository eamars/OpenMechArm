# Forearm board

What it rests on is decided in [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md) and [ADR-003](../../../docs/developments_plans/ADR-003-who_controls_what/README.md); the tool mount and its contacts are in [`electrics.md`](../../../docs/electrics.md). Circuit and copper are drawn, and somebody who did not draw them has read both.

One, on the forearm over the converter. Every line to the wrist and the tool is broken here, so that those wires can be changed by themselves. It gives the wrist and the converter their 48 V, each behind a fuse; it gives the tool its 24 V, but only while a tool is on and locked; it passes messages on to the tool; and it senses and lights as a [T board](../t-board/README.md) does.

**Nothing that moves or stops the arm hangs on its processor.** The wrist's 48 V goes through copper and a fuse only.

## What meets it

| Place | Wires |
|---|---|
| Six terminals for ring lugs, all 48 V | plus and minus each: the trunk in, 16 AWG, **M4**; on to the wrist, 18 AWG, two lugs under each screw, and to the converter, 16 AWG, both M3 |
| Latching power plug, 6 pins | from the converter: 24 V and its return on two pins each, and the wire that lets it run |
| Latching power plug, 4 pins | to the tool: 24 V and its return on two pins each |
| GH plug, 3 pins | CAN C, which ends here |
| GH plug, 5 pins | the tool's line, its own zero, and "tool present" |
| SH plug, 4 pins, smaller | lights, as on the T board |
| GH plug, 6 pins | two temperature sensors and a fan, as on the T board. The sensors sit on the forearm: the first at its elbow end, the second at J4's |
| GH plug, 2 pins | the wrist camera's trigger, isolated |

- **The wrist's two screws hold two lugs each,** back to back: one towards J4 for its plug, one towards the elbow for the pair that runs whole through J4 to J5. An M3 x 6 still fills the terminal's thread.
- **48 V on lugs, 24 V on plugs.** So nobody puts 48 V on a tool by taking the wrong one of two screws.
- **The trunk's two are M4, the other four M3,** so that no other wire fits on them: see "The 48 V on a wrong lug". All screws are 6 long, never longer: their ends stand 0.7 mm out behind the board, live. The nuts hang on their solder: 0.45 N·m on M3, 0.7 on M4, where the maker allows 0.49 and 0.78. Behind "+ trunk" stands one of the converter's capacitors, whose can counts as bare metal: 2.6 mm from the end of an M4 x 6, 0.8 from that of an M4 x 8, 0.1 from that of an M4 x 10.
- **A lug that turns with its screw does no harm:** its plastic sleeve meets its neighbour's after 20 to 30°, and the bare metal of plus and minus is still 1.9 mm apart then at the trunk, 3.5 at the converter's and the wrist's. With both lugs askew the same way as far as they go, 0.5 to 0.7 mm are left at the trunk and more than 1 at the others, if the sleeve begins 6 to 6.5 mm from the hole's middle; 0.2 mm at the trunk if it begins at 8. This is reckoned, for lugs of the usual shape: the maker's drawing was not to be had. So only lugs with a sleeve, never bare ones.
- **No two plugs have the same number of pins,** and a joint's safety plug, 4 pins with 24 V, does not fit the lights' socket.
- **The converter has a small board of its own,** soldered onto its nine pins: [`converter-board`](../converter-board/README.md). Its wires are fixed to it and end in two lugs and the 6-pin plug.

## What it must stand

| Case | What has to happen |
|---|---|
| The line at 60 V, or at 76 V; plugged onto a live line | nothing on this board is broken. 76 V is the most there could be by sum, if a gear passed only half its torque and the braking module burnt nothing. The bought converter is made for 75 V for good and 100 V for 0.1 s, so there it stands 1 V over what its maker vouches for, for as long as the joints brake |
| Plus and minus of the trunk changed over | nothing on this board is broken. The converter has no protection of its own, so this board gives it one |
| A short in the wrist's 48 V | its fuse blows. The first three joints and CAN C go on |
| A short in the converter | its fuse blows, the rest goes on |
| A short in the tool or in its wires | the switch lets go before the fuse, and stays off |
| The converter gives too much, or 48 V gets onto its output | the tool does not get it: over 27.5 V the switch opens |
| Ring not fully shut, no tool, a broken wire, a wire rubbed through to the metal | no 24 V on the tool's contacts, by circuit |
| "Tool present" touches 24 or 48 V | no 24 V for the tool; nothing is broken |
| A wire of the tool's line, or its zero, touches 24 or 48 V | that line is dead, nothing is broken, and it may stay so for good |
| The same on CAN C | as on the T board |
| One wire of either pair touches 48 V and the other the metal | the fuse beside that line's 120 Ω opens, as on the control board. At 24 V, which only the tool's line can meet, it may not: the 120 Ω then takes 4.5 W where 2 are allowed, and gets very hot |
| The wire that lets the converter run breaks | the converter is off |
| That wire touches 24 or 48 V | the converter runs, the switch stays open. Nothing is broken |
| The processor is dead, hangs, or starts anew | the wrist keeps its 48 V. The tool's 24 V stays as it was: a hot nozzle needs its fan. The tool hears nobody then, and its own board switches the heater off |
| The board's own 5 V is gone | the wrist keeps its 48 V. Converter and tool go off |
| A light's or the fan's wires touch each other or metal | as on the T board |

## The tool's 24 V

**A window decides, not the firmware.** The board sends a small current down the "tool present" wire. In the mount it passes the switch at the lock ring, which has a resistor across it, then the tool's own resistor, and comes back by the 24 V return.

| What is there | What the wire reads | 24 V |
|---|---|---|
| a tool, ring shut | the tool's resistor, 2.2, 4.7 or 10 kΩ: inside the window of 1.5 to 32 kΩ. Its value names a tool without electronics | may go on |
| a tool, ring not fully shut | 100 kΩ more, by the switch's resistor: above it | off |
| no tool, or a broken wire | the full voltage: above it | off |
| rubbed through to the metal | nothing: below it | off, and a fault |
| touching 24 or 48 V | above it | off, and a fault |

- **It never comes back by itself.** The window only allows. Then the firmware has to ask, and it has to ask anew after every loss. A part that remembers does this, not the program: "on" and "off" are a pin each, and while the processor starts anew neither says anything. When the board's own supply comes up, that memory starts at "off".
- **It goes off twice:** switch and converter. The memory holds the switch; the converter asks the memory and the window, each by itself. So a memory that is stuck, or a switch that fails shut, leaves no 24 V on open contacts. Should the window itself die while a tool is on, the firmware is the second guard: it reads the wire by a way of its own.
- **It goes off before a contact parts.** As the ring opens, its switch says so by 4.6° in 99 of 100 locks, before the screws' heads are over the ridge that latches them, at about 6°. Within 2 ms the 24 V are cut, and two resistors empty the tool, so that no spark meets powder on the bench: below 5 V within 0.13 s. The springs hold the tool with all their force until 17° and with less until 25°. J6 takes 0.4 s from 4.6 to 17°. Only a hand that got from 4.6 to 25° within 0.13 s could part the pins with more than 5 V on them, and then under 0.5 A flows, out of the tool's own capacitors. All this is reckoned (`tool.py`, `python CAD/tool_mount.py`).
- **It comes on softly,** so that a tool with a large capacitor does not look like a short. **1000 µF is the most a tool may have.**
- **It holds 11 A, 9.6 at least,** and a tool may take 8.3. Too much for 9 to 30 ms, and it is off until the firmware says "off" and "on" again.
- **One thing it does by itself:** after the converter gave too much, it closes again once the voltage is right.
- **The firmware sees** what the wire reads, whether the memory says "on", the volts on both sides of the switch, and the tool's amps.

`python Hardware/boards/forearm-board/tool.py` runs all this through with every part at the bad end of its tolerance.

## First try, on the bench, with the converter

**Needs no firmware.** The bench supply goes on by its lead with the two M4 ring lugs: red on "+ trunk", black on "- trunk". 30 V are enough for the converter too, which runs from 18 V on. Nothing else is in. Both boards lie on wood, as the screws' ends are live underneath. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not on yet, the three fuses in, the converter not connected. The beeper from "+ trunk" to "- trunk", at 1 and at 2; and between the converter's own two lugs | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 to 0.03 A. At 1: 4.7 to 5.2 V. At 2: 4.7 to 5.3 V. "+ wrist" and "+ converter" against "- trunk": 30 V |
| 3 | Off. The module soldered on, its USB socket up and towards the two big white plugs. 30 V again, limit 0.1 A | 0.02 to 0.05 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V |
| 4 | Off. The converter's two lugs on "+ converter" and "- converter", its 6-pin plug free. 30 V, limit 0.5 A | as in 3 once its capacitors are full. In the free plug, pins 1 and 2 against 4 and 5: no 24 V. It is off by itself |
| 5 | A wire from "+ trunk" to pin 3 of the free plug, which is "may run" | pins 1 and 2 against 4 and 5: 23.5 to 24.5 V, and about 0.15 A more. The wire away: the 24 V sink. Not for longer than a few minutes, as the converter has no metal under it yet and gets warm |
| 6 | Off. The 6-pin plug into the board. 30 V again | at 3 and at 4: no 24 V, as nobody has asked for them |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the fuses: a bench supply gives 30, and every part before the 5 V stands 100, the converter 75.

**Waits for the firmware,** which runs on a PC only today: the 24 V for the tool, which only the program can ask for, with a tool's resistor in its place, with the ring open and without; both CAN lines; volts, amps, motion, warmth, lights, fan and trigger.

## What it takes from the boards already drawn

- **From the T board:** 48 to 5 V, CAN part, motion sensor beside a mounting screw, eight inputs, lights, fan, trigger, and the current sensor, twice.
- **From the control board:** the isolated CAN part, its isolated 5 V supply with the load it needs, and the resistors that let a signal wire stand 48 V for good.
- **The CAN rule of both:** a board stops sending on a line where nothing is acknowledged or most frames come broken, and goes on listening ([T board](../t-board/README.md), "What the firmware has to keep"). It holds for each of the two lines by itself.

## What the firmware has to keep

The pins are those of the T board, with these five in place of its one "ready" and four free ones:

| Pin | What |
|---|---|
| GP9, GP10 | the tool's CAN, out and in; a resistor to 3.3 V keeps the line quiet until the program runs. On the T board GP9 is the motion sensor's "ready", which this board does without |
| GP11 | "on": a high pulse of 10 µs or more |
| GP12 | "off": the same |
| GP13 | reads high while the memory says "on". Never drive it |

| Input of the TLA2528 | What | How it reads |
|---|---|---|
| 0, 1 | trunk's volts and amps | as on the T board. The amps are all that comes in by "+ trunk": the wrist's three joints, the converter and this board |
| 2 | "tool present" | 0.60 to 0.94 V, 1.06 to 1.37 V, 1.65 to 1.91 V for a tool of 2.2, 4.7 and 10 kΩ; over 3.0 V ring not shut or nothing there; under 0.45 V the wire touches metal |
| 3, 4 | the first and the second temperature sensor | as on the T board |
| 5, 6 | volts of the converter, volts at the tool | 24 V as 1.85 V |
| 7 | tool's amps | as the trunk's |

- **Before "on":** the wire has read the same tool for 50 ms.
- **After "on":** the tool has its 24 V within 0.6 s. If not within 1 s, it is a short or a blown fuse: "off", and tell the computer.
- **Between "a tool" and "nothing there" the wire has to read "ring not shut"** (3.0 to 3.16 V), as nobody gets a tool off without opening the ring. If it does not, the ring's switch is stuck shut or the wire broke: tell the computer, and no "on" until somebody has looked.
- **"Off" as soon as input 2 leaves the tool's range,** although the circuit does the same. This is what helps when the circuit's window is broken.
- **The touch probe changes what the wire reads:** 2.2 kΩ at rest, 10 kΩ while it touches. Both lie inside the window, and it needs no 24 V. Input 2 has a filter of 10 ms: a touch passes 1.0 V after 3.3 to 5.3 ms, and the 10 kΩ range only after 18 to 34. So stop at 1.0 V, and look 50 ms later whether it was a touch, the ring or a broken wire.
- **After a loss:** at least 1.5 s of "off" before the next "on". The switch forgets no sooner.
- **At its own start** it leaves the 24 V as they are.
- **Now and then, with no tool on,** it asks for "on" for 1 ms and then "off". GP13 has to stay low: if not, the part that forbids it is broken, and the computer is told. The converter needs 120 ms to start, so no 24 V appear.
- **The CAN rule holds for both lines,** each by itself.

## The 48 V on a wrong lug

The amps are measured behind "+ trunk", and behind that the wrist and the converter each have a fuse. With the trunk on another plus, one fuse of 7.5 A would carry all, where it carries 5.6 for good and up to 7.9 may flow. With J4's wire under the trunk's screw, only the main fuse would stand before it, and a short would heat it to 182 °C, more than the 180 we allow. The wires are long enough to reach a wrong place, and the wrist's wear first, so these lugs are opened again.

**So the trunk's two terminals are M4 and the other four M3:** no M3 lug goes over an M4 screw, and nothing but the trunk fits there. The four red wires can be put wrong on the three plus in 35 ways that leave no screw empty; 5 of them are left, and in those every wire has its fuse.

| What can still go wrong | What it does | What finds it |
|---|---|---|
| the trunk's lug clamped under an M3 head elsewhere, "+ trunk" empty | one fuse carries all, or a wire of the wrist has only the main fuse before it | **no screw on the board is empty:** looked at when the last lug is on, and after each repair. And the arm, see below |
| the same with the minus, on "- converter" | all works until the converter's fuse blows; then the wrist and this board lose their zero | the same look; and the meter before the first power: from the trunk's minus to a joint's minus it finds a diode, not 0 Ω |
| wires of the wrist and of the converter changed over | each still has a fuse, but the names beside the two are wrong, and one may blow in heavy work | nothing |

**The arm finds an empty "+ trunk", or a dead sensor, as on the [T boards](../t-board/README.md)** ("What the firmware has to keep"): this board's amps have to rise as the drives go on. A message, not a stop: is the trunk's wire on "+ trunk", and is no screw on the board empty? It says too what it cannot tell: whether the wrist's and the converter's wires lie right. In full it stands in [`arm/buses.toml`](../../../arm/buses.toml), under `[amps.flat]`.

- **By sum** they rise by 0.10 A at least, and by 0.04 at most with nothing on "+ trunk". The limit is 0.075 A, half of what three joints take more, at 2.5 W each.
- **It takes the mean over 0.3 s,** before and after. The sensor's noise then shakes the difference by 0.035 A at most, and the board's own fan, should it stop just then, takes off 0.02. One mean of 50 readings would shake by 0.085, more than the limit.
- **Not known yet:** what these joints take. They are the arm's smallest, and 2.5 W is a guess for all six. The rule holds down to 1.7 W each, with its limit at half of what is measured.

## Room

- **The board is 146 x 80 mm** with its two ears at J4's end, and 131 without them. **The room kept for it is 131 x 92 x 40 mm** over the converter; the 12 mm more across are for plugs and wires. It stands on four standoffs 95 x 69 mm apart, 30 mm high. The two at J4's side stand 10 mm outside that room, with an ear of the board at each.
- **Four layers of copper,** the outer ones 35 µm; the one under the parts is the return, whole but for the tool's isolated corner.
- **Its edges stand back where wires come round them from behind,** so that wires and plugs stay inside the room:

  | Edge | What is there |
  |---|---|
  | upper, from the elbow's end | the tool's line; the camera's trigger; the tool's 24 V; CAN C; the trunk, minus and plus |
  | lower, from the elbow's end | temperatures and fan; 24 V from the converter; lights; the converter's 48 V, minus and plus |
  | towards J4 | the wrist's 48 V, minus and plus |

- **Pins poke through only where the gap behind is free:** not over the converter's capacitors and not over the wire clamp. They end 2 mm behind the board.
- **No track passes between two bare pads at 24 or 48 V** that stand less than 1.4 mm apart, and the wire that switches the tool on keeps 0.3 mm from every one: a splash of solder must not switch the tool on. For the same reason no track behind a fuse comes nearer than 0.5 mm to a bare pad before it.
- **The tool's isolated side keeps 0.4 mm from the board's own** on every layer. Only "tool present" crosses it.
- **Beside each fuse stands its size,** beside each lug its wire.
- **At the trunk's two terminals bare 48 V end 0.4 mm from the board's upper edge.** So the outline is milled all round, never scored and broken: that stands in the board's line in `BOM.csv`. On the arm only wires pass that edge, each in its insulation. The nearest metal is the can of the capacitor behind "+ trunk", 5.8 mm away.
- **The wrist camera's USB wires pass it in a plug of their own,** off the board. Only the trigger's pair starts here, and it belongs to the computer's side: 2 mm from everything else, as on the T board.
- **No copper near the screws,** and nothing of the board's zero on the forearm's metal.

## Done when

- `python Hardware/boards/check.py forearm-board` passes, and its STEP file sits in the arm's model. The same for the converter's small board.
- Each case above has been gone through on the finished circuit, the tool's 24 V in each of its states by simulation.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
