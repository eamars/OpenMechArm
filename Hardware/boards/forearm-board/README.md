# Forearm board

What it rests on is decided in [ADR-013](../../../docs/developments_plans/ADR-013-v2/README.md), with [its wiring](../../../docs/developments_plans/ADR-013-v2/wiring.md); the tool mount and its contacts are in [`electrics.md`](../../../docs/electrics.md).

One, on the forearm. Every line to the wrist and the tool starts here from a plug, so that the wrist comes off as one module. It gives J4, J5 and J6 their 48 V, each behind a fuse of its own; it gives the tool its 48 V, but only while a tool is on and locked; it passes messages on to the tool; and it senses and lights as a [T board](../t-board/README.md) does.

**Nothing that moves or stops the arm hangs on its processor.** The wrist's 48 V go through copper and fuses only, and CAN B passes as copper.

## What meets it

| Plug | Kind | Wires |
|---|---|---|
| 48 V in | XT30, pins on the board | the trunk, 16 AWG |
| 48 V to J4, to J5, to J6 | the same, upright | a pair for each joint, 20 AWG |
| Tool: 48 V | XT30, upright, **socket** on the board, so that it fits no live plug | a pair, 20 AWG |
| CAN in | GH, 6 pins, upright | 3, 4: CAN B, high and low; 5, 6: CAN C, high and low. 1, 2 stay empty: CAN A ends at the elbow |
| Wrist's CAN | GH, 3 pins, upright | 1, 2: CAN B, high and low; 3: the forearm's metal, should the bench find that the wrist's joints want it |
| Tool: its line | GH, 5 pins, upright | 1, 2: the tool's CAN, high and low; 3: its own zero; 5: "tool present" |
| Sensors | GH, 10 pins, upright | 1, 2 and 3, 4: two temperature sensors. 5 to 10 stay empty: the T board has the mark's sensor and its place resistor there |
| Shell | GH, 11 pins, upright | 1 to 4: lights, 5 V, zero, clock, data; 10, 11: a fan, plus and minus. 5 to 9 stay empty |
| Camera's trigger | GH, 2 pins, upright | isolated |
| Debug probe | SH, 3 pins, beside the module | clock, zero, data |

- **No plug looks across the arm,** so that the shell over it stays narrow: the trunk's looks to the elbow, all others stand up, and their wires turn over the board and run along the arm.
- **The plugs with 48 V snap in,** as on the T boards and the joints: Amass's XT30APW-M lying, XT30AW-M upright, each with a window for the nub of the wire's plug, XT30UW-F.
- **The tool's plug does not snap in,** as there is no socket of its kind that does. A cable tie holds it: down through one of the two slots beside it, up through the other, and closed over the plug between its two wires. The forearm's bar ends before that corner of the board, so fingers reach behind it. To take the plug off, the tie is cut; a new one goes on after.
- **On an XT30 the plus is the end with square corners.** The plug goes in one way only.
- **No two GH plugs have the same number of pins.** The four XT30 with 48 V on them do fit each other. The three joints' pairs may be changed over: each still has a fuse of its kind. With the trunk on a joint's plug everything hangs on that one fuse of 5 A, which opens in heavy work; no wire is left without one.
- **The tool's plug has no 48 V on it** until a tool is locked, and its other half fits none of the four.

## What it must stand

| Case | What has to happen |
|---|---|
| The line at 60 V, or at 76 V; plugged onto a live line | nothing is broken. Above 63 to 71 V the tool's switch opens |
| Plus and minus of the trunk changed over | nothing is broken here, and the tool gets nothing. The joints have no protection of their own that we know of: the plug's shape is what prevents it |
| A short in the 48 V of J4, J5 or J6 | its fuse blows, within half a second. Until then the whole arm has hardly any volts: it stops, and the tool goes off. The power box's own fuse may blow as well |
| A short in the tool or in its wires | the switch lets go before the fuse, and stays off. In its first microsecond a dead short draws 100 to 400 A out of the board's own capacitors: 47 Ω before the switch's pin SENSE keep that from the controller |
| Ring not fully shut, no tool, a broken wire, a wire rubbed through to the metal | no 48 V on the tool's contacts, by circuit |
| "Tool present" touches 48 V | no 48 V for the tool; nothing is broken here. The resistor that names the tool burns if they stay |
| A wire of the tool's line, or its zero, touches 48 V | that line is dead, nothing is broken, and it may stay so for good |
| The same on CAN C | as on the T board |
| One wire of CAN C or of the tool's pair touches 48 V and the other the metal | the fuse beside that line's 120 Ω opens, as on the control board. CAN B passes here without a part |
| The processor is dead, hangs, or starts anew | the wrist keeps its 48 V. The tool's stay as they were: a hot nozzle needs its fan. The tool hears nobody then, and its own board switches the heater off |
| The board's own 5 V is gone | the wrist keeps its 48 V. The tool's go off |
| A light's or the fan's wires touch each other or metal | their fuse opens, after some 2 to 10 s. Until then the board has no 5 V: both CAN lines are silent, so the arm stops, and the tool goes off |

## The tool's 48 V

**A window decides, not the firmware.** The board sends a small current, fed from 10 V, down the "tool present" wire. In the mount it passes the switch at the lock ring, which has a resistor across it, then the tool's own resistor, and comes back by the 48 V return.

| What is there | What the wire has | 48 V |
|---|---|---|
| a tool, ring shut | 1.8 to 2.3 V for 2.2 kΩ, 3.2 to 3.7 V for 4.7 kΩ: inside the window of 1.4 to 7.7 V. The value names a tool without electronics | may go on |
| a tool plate that nobody bridged, 47 kΩ | 8.2 to 8.4 V: above it | off |
| a tool, ring not fully shut | 9.1 V or more: above it | off |
| no tool, or a broken wire | 9.9 V: above it | off |
| rubbed through to the metal | 0.5 V at most: below it | off, and a fault |
| touching 48 V | above it | off, and a fault |

- **It never comes back by itself.** The window only allows. Then the firmware has to ask, and it has to ask anew after every loss. A part that remembers does this, not the program: "on" and "off" are a pin each, and while the processor starts anew neither says anything. When the board's own supply comes up, that memory starts at "off".
- **Two switches, one behind the other.** The first is a pair of P-channel transistors back to back, the second the one that holds the current. The memory holds the second; the first asks the memory and the window, each by itself. So a memory that is stuck, or a switch that fails shut, leaves no 48 V on open contacts. Should the window itself die while a tool is on, the firmware is the second guard: it reads the wire by a way of its own.
- **It is off before a contact parts.** When the arm changes a tool, its program has taken the 48 V away before J6 turns the ring. Should the ring open with them on, its switch says so and 5 ms later this board has let go. The first screw head comes free 3.5° after the switch's word, in 99 locks of 100, and J6 takes 0.12 s for that. Until then the heads hold the tool so near that the spring pins follow.
  What still flows through the contacts goes into the two resistors that empty the tool, 0.12 A at most, and gold holds no arc with less than 0.38 ([a patent that quotes the literature](https://patents.google.com/patent/US7129434B2/en)). All this is reckoned (`tool.py`, with the lock from `CAD/tool_mount.py`).
- **A hand that snaps the ring open,** faster than 0.6 m/s at the lever's end, may part the contacts while the tool still draws its current: a small burn on the gold, which a loupe shows. It is rare and nothing else comes of it, so nothing is added.
- **What a tool may take:** 120 W, 2.6 A. **100 µF by the label is the most across its supply, and until its 48 V have stood for 20 ms it draws no more than 1 A.** With more the switch takes it for a short.
- **It holds 4.6 A,** 4.0 to 5.2. Too much for up to 17 ms, and it is off until the firmware says "off" and "on" again.
- **It opens by itself below 31 to 34 V and above 63 to 71 V,** and closes again when the line is right.

`python Hardware/boards/forearm-board/tool.py` runs all this through with every part at the bad end of its tolerance.

## The module in its sockets

**As on the [T board](../t-board/README.md#the-module-in-its-sockets):** the same low sockets and round pins, the tie, the tape under the module that lifts it out, the two spring pins and the probe's plug, and the way back, with the pins soldered straight into the holes. What differs:

- **22 pins, not 23:** strips of 9, 9, 2 and 2, broken off alike from the socket strip and from the pin strip. The middle one at the end, GP11 (B3 on the board), is left out, and the tie passes there. A module with all 23 pins does not go in, and one of the T boards' lacks two that are needed here.
- **Both strips of two are filed at both ends** until they stand free: on one side is a strip of nine, on the other the tie.
- **The probe's plug stands beside the module,** by the board's inner corner, and "debug" is printed beside it. Only through a USB isolator while the 48 V are on, as on the T board.
- **A program goes into the module outside its sockets,** as on the T board.
- **No program may talk on GP14:** a serial output rests high, and that means "on" for the tool here. The debug plug can carry the firmware's text.
- **A breakpoint stops this board's program,** and with it the messages to the tool; the tool's own board then switches its heater off. The tool's and the wrist's 48 V stay as they are.

## Before it is ordered

- **The two debug pads' places,** as on the [T board](../t-board/README.md#before-it-is-ordered).
- **The first transistors' maker:** the assembler's stock has the WSF50P10, whose sheet says 100 V, 40 mΩ and 136 A for a moment. Its twin with a known name is Vishay's SUD50P10-43L, on the same pads.

## First try, on the bench

**The module already has its [program](../../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes to "48 V in" by a lead with an XT30. Nothing else is in. The board lies on wood, as its pins' ends are live underneath. The six holes with a ring beside the CAN plug, the two below them and the one at the lower edge, beside the tool's plug, are for the meter's tip; their names are printed there.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet, the four big fuses in. The beeper from "0 V" to "48 V", to "5 V", to "3.3 V" and to "tool" | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 to 0.04 A. "48 V" has 30 V, "5 V" 4.7 to 5.2 V. The plugs to J4, J5 and J6: 30 V each. "tool": nothing |
| 3 | Off. The module into its sockets, its USB socket towards the board's edge. 30 V again, limit 0.1 A | 0.02 to 0.06 A. "3.3 V" has 3.2 to 3.4 V. The module's light flashes **twice**, pauses, and so on without end: the forearm board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the fuses: a bench supply gives 30.

**Not tried here,** as it takes the control board on the other end of the CAN line: the tool's 48 V, which only the program can ask for; both CAN lines; volts, amps, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

## What the firmware has to keep

The pins are those of the T board, with these five in place of its "ready", its test pad and three free ones:

| Pin | What |
|---|---|
| GP9, GP10 | the tool's CAN, out and in; a resistor to 3.3 V keeps the line quiet until the program runs |
| GP14 | "on": a high pulse of 10 µs or more |
| GP12 | "off": the same |
| GP13 | reads high while the memory says "on". Never drive it |

GP11 has no contact here: the module's cable tie passes in its place.

| Input of the TLA2528 | What | How it reads |
|---|---|---|
| 0, 1 | trunk's volts and amps | as on the T board. The amps are all that comes in by "48 V in": the wrist's three joints, the tool and this board |
| 2 | "tool present", 0.31 of what the wire has | 0.55 to 0.74 V for a tool of 2.2 kΩ, 0.97 to 1.19 for 4.7; 2.49 to 2.70 for 47 kΩ, a plate nobody bridged or a probe that touches; 2.75 to 3.01 ring not shut; 3.02 to 3.18 nothing there; under 0.45 V the wire touches metal |
| 3, 4 | the first and the second temperature sensor | as on the T board |
| 5 | volts between the two switches | 48 V as 1.92 V |
| 6 | volts at the tool | the same |
| 7 | tool's amps | as the trunk's |

- **Before "on":** the wire has read the same tool for 50 ms, the line has less than 54 V, and no hard stop runs.
- **After "on":** the tool has its 48 V within 0.35 s. If not within 1 s, it is a short or a blown fuse: "off", and tell the computer.
- **The tool's 48 V count as gone** after ten readings in a row under 30 V, 10 ms. A short is not the program's business, the switch lets go by itself.
- **After a loss:** at least 0.7 s of "off" before the next "on". The switch forgets no sooner.
- **After every "off", input 6 has to be under 5 V within 0.3 s.** If not, the part that empties the tool is dead: its contacts would part with 48 V on them. Tell the computer, and no "on" until somebody has looked.
- **"Off" as soon as input 2 leaves the tool's range,** although the circuit does the same. This is what helps when the circuit's window is broken.
- **Between "a tool" and "nothing there" the wire has to read "ring not shut",** as nobody gets a tool off without opening the ring. If it does not, the ring's switch is stuck shut or the wire broke: tell the computer, and no "on" until somebody has looked.
- **With "off", input 5 has to read nothing.** 48 V there mean that the first switch is stuck: tell the computer, and no "on".
- **Now and then, with no tool on,** it asks for "on" for 1 ms and then "off". GP13 has to stay low: if not, the part that forbids it is broken, and the computer is told. The second switch waits 0.07 s at least after its supply comes, so no 48 V appear.
- **At its own start** it leaves the tool's 48 V as they are.
- **The touch probe changes what the wire reads:** 2.2 kΩ at rest, 47 kΩ while it touches. It needs no 48 V. Input 2 has a filter of 10 ms: a touch passes 1.0 V after 1.3 to 3.1 ms. So stop there, and look 60 ms later whether it was a touch, the ring or a broken wire.
- **The CAN rule holds for both lines,** each by itself: a board stops sending on a line where nothing is acknowledged or most frames come broken, and goes on listening ([T board](../t-board/README.md), "What the firmware has to keep").
- **The amps have to rise as the wrist's drives go on,** by 0.075 A in the mean over 0.3 s: [`arm/buses.toml`](../../../arm/buses.toml), `[amps.flat]`. If they do not, the sensor is dead or the trunk sits on a joint's plug.

## Room

- **74 x 92 x 1.6 mm,** cut back to 48 mm between the two ends where J4's plugs come out. Six layers of copper, parts on both sides. It stands 8 mm off the forearm's bar on four M3 screws, 34 x 38 mm apart.
- **The plugs stand along three edges,** each with its name printed beside it. The four big fuses stand in a row at the upper edge, each with the name of what it feeds: the tool, J5, J4, J6.

  | Edge | From one end to the other |
  |---|---|
  | towards the elbow, from above | CAN in; 48 V in; shell |
  | upper, from the elbow's end | 48 V to J5, below the fuses; to J6; to J4, at the corner |
  | lower, from the elbow's end | sensors; the tool's 48 V; the tool's line; the wrist's CAN; the camera's trigger |

- **Above the board** the four big fuses stand 16.2 mm high in their holders, the supply of the tool's side 12.5, the module 9.2. An upright XT30 with its plug in has 17; its wires come out there and turn, all within 39. **Below it** nothing comes out further than 2.2 mm.
- **The lower screw on the wrist's side joins pin 3 of the wrist's CAN to the forearm's metal,** by a bare ring under its head. No other copper is near a screw, and the board's zero touches the metal nowhere.
- **A splash of solder must not switch the tool on:** the 3.3 V parts' tracks keep 0.25 mm from every bare pad at the tool's 48 V, before its switch and after it, and the wire that switches it on 0.3 mm. No track behind a fuse comes nearer than 0.5 mm to a bare pad before it.
- **The tool's isolated side keeps 0.4 mm from the board's own** on every layer, but for 0.27 at its line's plug, where "tool present" comes in beside it. Only that wire crosses. The camera's two wires keep 2 mm from everything else, as on the T board.
- **The large currents,** reckoned through the copper as drawn: 5 A in each branch and 10 A in the trunk heat no way with more than 0.17 W, and all of them together with 1 W.

## Done when

- `python Hardware/boards/check.py forearm-board` passes, and its STEP file sits in the arm's model.
- Each case above has been gone through on the finished circuit, the tool's 48 V in each of its states by simulation.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
