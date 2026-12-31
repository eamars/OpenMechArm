# Before the arm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 6d006e097a8d8ba7ab879f9142b65242 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Emergency stop button in a yellow case, two opening contacts | 1 | bought |
| Hold-to-run grip, three positions, two contacts | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| Plug housing GH 1.25, 4 pins | 26 |
| Plug housing GH 1.25, 3 pins | 1 |
| Crimp contact for GH 1.25 | 9 |
| USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins | 1 |
| USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it | 1 |
| Processor module Waveshare RP2350-Zero, without pins | 7 |
| Pin strip 2.54 mm, one row, 32 round pins of 0.46 mm with gold, 3.2 mm long below and 2.7 mm or more above, its plastic and collar 1.8 mm high | 3 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 6 |
| Pin strip 2.54 mm, one row, 40 pins, plastic 2.5 mm high, long ends 6 mm or more | 2 |
| Foam pad 5 mm, self-adhesive, about 10 x 12 mm | 1 |
| Blade fuse MINI, 3 A, 58 V | 1 |

## Tools

- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Paint marker, fine tip, white or yellow
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ferrules of 0.25 to 6 mm²
- Screwdrivers: slotted 3 mm, cross PH1 and PH2
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Bench supply, 0 to 30 V, with a limit for the current that can be set down to 0.1 A
- Files, flat and half-round, second cut
- Utility knife, and a steel ruler to cut along
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more

### Step 1

The power box under the bench's front edge, the emergency stop button, the hold-to-run grip and the controller. The box is built from the circuit in [docs/electrics.md](../../docs/electrics.md); this manual begins at its terminals. They sit inside it, each with its label, and beside them its one 48 V socket. In that sits the arm's plug, on a short pair of wires from the arm's two 48 V terminals. Before any cable of the arm, or the bench lead, goes onto them, each terminal has to show what stands below: first on ohms, with the main switch off, then on volts, state by state.

With the main switch off, and with the wall plug out as well, there are still 230 V inside the box, from the UPS. Before it is opened its mains lead comes out of the box itself.

#### What its terminals have to show

Before any cable of the arm, the hot tool's wires or the bench lead go on. The arm's 48 V plug is in its socket, the stop button and the grip are connected, a piece of wire joins the two terminals "hot tool's contact" in place of the control board, the meter's black tip is on "48 V, return". **Four terminals are one point, 0 V in every state:** the 48 V return, the earth, the return of the signals and the hot tool's.

First with the main switch off, on ohms:

| Between | Has to show | If not |
|---|---|---|
| those four, the case, the door and the earth pin of the mains lead's plug | under 1 Ω, each to each | an earth or the joint is open: no mains before it is found |
| "48 V, plus" and "48 V, return" | climbs, and stays near 470 Ω or somewhat below | about 10 Ω: the braking module is stuck on. Near 0: a short |
| behind the 10 A fuse and "48 V, plus", with K1 pushed in by hand, then K3, then both | some hundred Ω with one, under 1 Ω with both | under 1 Ω with only one: they sit side by side and not in a row, or the other one is stuck |
| "hot tool, plus" and "hot tool, return" | open | near 0: a short. Anything else: K4 is stuck shut |

Then on volts, in this order:

| State | 48 V, plus | contacts 13-14 and 23-24 | hot tool, plus | 48 V is there |
|---|---|---|---|---|
| Main switch on, reset not pressed | 0 | 0 | 0 | 0 |
| Grip held in its middle, reset pressed and let go: the lamp in it is lit | 47.5 to 48.3 within two seconds | 23.5 to 24.5 | 24.4 to 25 | 23.5 to 24.5 |
| Stop button pressed, at once | still 48 | **0** | **0** | still 24 |
| half a second later | falls, 0 after three seconds | 0 | 0 | 0 after about a second |
| Stop button let go, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the grip let go; the same once more with the grip squeezed hard | as with the button | as with the button | as with the button | as with the button |
| The grip back in its middle, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the wire between the two terminals "hot tool's contact" taken off at one end | as before | as before | **0** | as before |
| The wire back on, then the UPS alone: the **switch** at the wall off, its plug stays in | as before, without a flicker | as before | as before | as before |
| Main switch off | falls, 0 after three seconds | 0 within a second | 0 within a second | 0 within a second |

- **The button is pressed once for each column,** as only half a second lies between its two rows and there is one meter: the red tip on that column's terminal first, then the button; then let go, reset, and the next. The meter cannot time the half second. It shows what counts: the contacts and the hot tool's 24 V fall with the button, the 48 V a moment after it. The same with the grip.
- **Once, to see that the safety relay finds a crushed cable of the button:** the main switch off, a piece of wire across one of the button's two contacts, at its terminals in the box; the main switch on, reset, the lamp is lit. The button pressed: the lamp goes out. The button let go and reset pressed: the lamp has to stay dark. Then the main switch off, the wire away, and the button and reset once more: it lights again.
- **The bench lead's earth terminal shows what the arm's shows.**
- **Any other value: the main switch off, the lead out of the box, and no cable of the arm before it is found.**
- **The wire between the two terminals goes before the control board's plug goes in.** Left there, the watch could not take the hot tool's 24 V away.
- **"48 V is there" speaks of the supply,** not of the terminal: when it is off, the terminal may still be falling.
- **Reckoned from the makers' sheets, not measured.** The braking module's sheet was not found; its 1100 µF and 10 Ω are the figures its choice rested on.

*This section stands in [docs/electrics.md](../../docs/electrics.md#what-its-terminals-have-to-show).*

### Step 2

With real joints, before any wire comes near one. First each gets its name in paint: the two largest, 90 mm across, are only A and B for now, the one of 80 mm is J3, the three of 70 mm are J4, J5 and J6. Among alike ones any may be which, but from now on it stays so, and whatever is found on a joint is written down under its name. Which of A and B becomes J1 and which J2, their brakes say, in step 4. Then its four 4-pin sockets, all alike: two are for a safety line, which this arm does not have, one is the maker's service socket, one is for a torque sensor. Each gets an empty 4-pin plug, at once, and keeps it when the joint is screwed on: no cable of the arm goes there. Only for the maker's own program the service socket's comes out, and goes back in afterwards. The [bench lead](cables.md#bench-lead-48-v), three cables tied together, 2 m long, is measured before it goes into the first joint, above all plus to plus and minus to minus: what a joint does with them changed over, nobody knows. Last, two measurements on every joint, with nothing connected and no power, to bare metal in one of its screw holes: from the wire of the 3-pin [test plug](cables.md#test-plug-for-a-joint) in its CAN socket, which is pin 3, it has to beep; from the minus of the bench lead, its power plug in the joint and its far end lying free, it must not. What to do when it is otherwise stands below.

#### Pin 3 of a joint's CAN socket

**It is the joint's metal shell,** by EYOU's user manual: "Metal Shell Ground" (page 43), a "low-impedance" way out for interference and static (page 77). So from pin 3 to bare metal it has to beep. What to do when it does not, no paper of theirs says.

**The arm does not need it for CAN.** The lines have their zero on the 48 V return: the control board gets it with the power box's signals, each joint with its 48 V. That a joint's CAN part hangs on that return inside is what we assume; no paper says it. So no wire goes to pin 3: the screws that hold the joint earth its shell.

| Pin 3 to bare metal | Pin 3, or the metal, to the power's minus | What to do |
|---|---|---|
| beeps | silent | as planned, pin 3 stays empty |
| silent | silent | Again, on the other CAN socket and on another spot, scraped bare: anodised metal does not conduct. Still silent, and the other joints are the same: build it in with a thin wire from pin 3 to the nearest earth lug, and write it down. Only this one is silent: put it aside and ask EYOU, as something inside it is not as in the others |
| either | beeps | never a wire to pin 3, at any joint: a broken trunk would send its current through it |

Between pin 3 and the power's **plus** it never beeps. If it does, that joint gets no power and EYOU is asked.

*This section stands in [docs/electrics.md](../../docs/electrics.md#pin-3-of-a-joints-can-socket).*

![Step 2](02-with-real-joints-before-any.png)

*Seen from below.*

### Step 3

With real joints, before anything is screwed together: each joint alone on the bench, held so that it cannot roll, for its first power. It comes from the power box through the bench lead, so that the emergency stop holds here too. While anything is moved in the box, the main switch is off and the mains lead out of it, as in step 1. The lead goes through a gland of its own in the box's wall, now, and stays in it for good: the 48 V pair and the earth, with 100 mm of the woven sleeve round them where the gland grips. Its CAN pair stays outside. Inside, the pair gets its plug, the earth its ferrule, 0.5 mm². The arm's plug comes out of the 48 V socket and the lead's goes in: there is only one such socket, so that the arm and the lead never both have 48 V. The earth goes onto the terminal 'lead: earth'. Then the meter, from each of the three to its other end at the lead's far end, and the box is shut. The main switch is off, too, whenever a plug goes into the joint or comes out of it. In this order: the ring lug under an M3 x 6 in one of the joint's free mounting holes, on bare metal, finger-tight. An empty power plug onto one of the two power sockets, as the pins of the one that stays free are bare and carry the 48 V as well. Last the lead's power plug onto the other. The program is the joint maker's own, EYouServoStudio, for a Windows computer (Hardware/vendor/README.md says where it is). Between the computer and the joint come the USB isolator, always, then the serial adapter, then the service lead. Which of the four sockets with an empty plug is the service socket, the maker's picture decides: [there](../../Hardware/vendor/manuals/user-manual-v1.27-figures/p042-1.png) it is the one called UART, at the small tab on the edge of the sockets' frame. On the first joint a test plug goes into it before the power is on, its ends apart, and the meter on ohms between wires 1 and 2: about 120 Ω would mean that it is the torque sensor's socket after all, and any other reading says nothing. Then its ends taped apart, the power on, and the meter on volts, black tip on wire 3, red tip on wire 1. This says only how the adapter is set, which the maker does not state: 3.0 to 3.5 V, it is set to 3.3 V; 4.5 to 5.3 V, it is set to 5 V. With the 120 Ω, or any other volts, none included: the power off, and nothing goes into that socket until the maker has said what it is. The power off, and the service lead in the test plug's place, its three wires from the joint's pin 1 to the adapter's RX, 2 to TX, 3 to GND; pin 4 carries 5 V and stays empty. It goes in and out only with the 48 V off, or the joint's serial port may burn (the maker's warning). The power on again: that it is the right socket is proved when the program finds the joint, and its empty plug then gets a dot of paint: on the built arm that dot says which of the four it is. If it does not, the power off, the lead out, the empty plug back in, and the maker is asked.

### Step 4

With real joints, that program on each joint. It takes control first (P01.00 to PC). Then P05.3B, what the joint does when its safety line is open: it has to read 0, which is off. Any other number is set to 0 and saved, or the joint does not turn, as nothing is in those two sockets. The joint both ways, slowly, with its jog buttons. Its brake by hand: P01.10 to manual, then P01.11 opens and shuts it. Then P01.11 to shut and P01.10 back to automatic, and only after that anything is saved: a joint saved on manual opens its brake by itself at every power-on. Now the two of 90 mm, A and B, before either gets a number: each tries its own brake. Its output bare and the brake shut, the motor pushes against the brake, slowly, up to what makes 65 N·m at the output, as [the page on the shoulder's motor](../developments_plans/ADR-006-shoulder_motor/under-load/README.md#the-joint-tries-its-own-brake) has it, point by point; its 0x2110 and 0x2111 are P01.10 and P01.11 here. The torque mode it speaks of, this program has only for joints with a torque sensor. For ours it has a current mode ([its manual](../../Hardware/vendor/manuals/servo-studio-manual-v1.0.md), 3.3.1.3), which takes the motor's current in amperes and puts it on at once, so it goes up in small steps. The joint has a speed limit for that, 0x240D, which is P04.0D here. Whether that limit holds in this program's current mode is not known yet: the maker's papers do not say, and nobody has tried. It shows with the brake open and a small current: the bare joint then turns no faster than the limit. If it does turn faster, the trial waits for our own board. What was set for the trial is set back before anything is saved. The one whose brake held more becomes J2, the shoulder, the other J1; if both held the 65, either may be which. Both get their names in paint now, in place of the letters. If neither holds 50, nobody goes on before the shoulder has its spring ([ADR-018](../developments_plans/ADR-018-v3/README.md)). Then each joint gets its number on our line, 1 for J1 to 6 for J6, as all come with the same one: P06.A0 in the program's list, which is 0x26A0 in the maker's papers. The number typed, Enter, then the Save button above the list; power off and on. Read back the number, P05.3B and P01.10, and try by hand that the brake holds. Last, control back to CANopen, the power off, the lead out, the empty plug back in. Before the arm is built, one joint answers a list of questions about how it behaves: [docs/todo.md](../../docs/todo.md), 'With the first joint on the bench'. That is a job of its own, and nothing waits for that list before the base joint is screwed on. The trial of the two brakes is on it too, and that one is waited for: without it nobody knows which of the two is the base joint.

The maker allows P05.3B at 0 for trials and forbids it for work. This arm leaves the line out all the same, as its emergency stop takes the 48 V away; whether a joint runs so for good is one of the questions to the first one.

### Step 5

With our own boards, before any of them goes onto the arm: the seven processor modules, still loose. Each gets its program now, once, one module after the other, as the table and the points below say. The programs' files are made first, on the same computer: [what that takes](../../Firmware/README.md#what-it-takes-to-build-for-the-module). Any USB cable with a C plug does that carries data and not only power. The one that later joins the arm's computer and the control board does too, but only until its red wire is cut in step 7: without that wire a loose module gets no power. The modules all look alike, so each is marked as soon as its light has been counted.

**Not there yet:** no module has gone through this yet: it is taken from the papers of its makers (docs/todo.md, 'The chip's own layer of all our programs').

#### Which program goes into which module

Seven modules, all Waveshare RP2350-Zero, and five programs. **A loose module says which one it has: its own light flashes that often, again and again.**

| File | Module | How many | Flashes |
|---|---|---|---|
| `t-board.uf2` | on the T boards. All three are alike: the resistor in the plug says which joint a board serves | 3 | 1 |
| `forearm-board.uf2` | on the forearm board | 1 | 2 |
| `gripper-board.uf2` | on the gripper's board. Which tool it sits in is built into it, so the hotend's board gets a file of its own, which does not exist yet | 1 | 3 |
| `control.uf2` | on the control board, the leader, which streams to the joints | 1 | 4 |
| `control-watch.uf2` | on the control board, the watch | 1 | 5 |

The light goes out with the first word the program hears on a CAN line, so it is dark while the arm works. **When it goes on flashing on the control board while the arm is on,** either the leader and the watch sit in each other's place, and then neither drives anything, or no CAN line says a word.

*This section stands in [Firmware/README.md](../../Firmware/README.md#which-program-goes-into-which-module).*

#### The first program onto a module

From the papers of the module and its chip, and from the chip's own start-up program. **Not tried on a module yet.**

1. The module is loose, and nothing else is connected to it. **Hold its BOOT button down while the USB cable goes into the computer,** then let go. That works whatever is on it, as it is built into the chip.
2. The computer shows a new drive named `RP2350`.
3. Copy the program's file from `out/software/firmware/chip` onto that drive. The module writes it into its memory and starts anew by itself, and the drive is gone.
4. **Count the flashes** of the module's light, up to the pause, and compare them with the table. Dark, or another number: once more from step 1.
5. Write on the module what it is. Two of them look alike.

**One file does it all.** It divides the module's memory into two places for programs and puts this one into the first. Later programs come over the CAN line into the other place, so that a bad one can be taken back. The same file puts a module right again when one of our programs has gone wrong on it, and leaves alone what the control board remembers of the joints' zeros.

Before each start the chip looks whether a program is whole. If not, it takes the one in the other place.

Sources: Waveshare's page of the [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero); Raspberry Pi's [datasheet of the RP2350](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), sections 5.1 and 5.5; its [start-up program](https://github.com/raspberrypi/pico-bootrom-rp2350). Read on 2026-12-28.

*This section stands in [Firmware/README.md](../../Firmware/README.md#the-first-program-onto-a-module).*

### Step 6

With our own boards, the three T boards, one after the other, each with its module. The module sits in low sockets here, which come fitted, so that it can be changed while the board stays on the arm. One of the three, the one for the base, gets its fourth power socket first, '48 V clamp', soldered in by hand. Then the board's own supply alone, with no module in: the first two rows of the table below. Then, with the power off, the module gets its pins on the board itself, so that they stand exactly as the sockets do. They are the round pins; common square ones do not go in. Two strips give the pieces for all three boards, six of 9 and three of 2. Each piece of 2 is filed at both ends until it stands free, as its neighbour and the cable tie are close. The pieces go into the sockets, the ends that are 3.2 mm long down. Now the handle by which the module comes out again, as no finger gets under it: cloth tape slit to 5 mm, folded once with its glue inside and cut to 62 mm. It lies on the board along the module's middle, between the two spring pins, and looks out at both ends. The module on top, its USB socket up and towards the capacitor; three of its holes, at the other end, stay empty. The spring pins push it up, so a piece of wood holds it down on the pins' plastic until the first joints are hard. Soldered from above, first one pin in each corner; a look from the side that it lies flat; then the rest, 20 in all. Now the table's last row. When that is right, the tape's two ends are laid flat on the module, but not over its USB socket, and a cable tie holds it all: from below up through one slot of the board, over the USB socket, between the two buttons and down through the other slot, its head behind the buttons, its tail cut off. The three boards are alike: the resistor in the 10-pin plug says which joint a board serves, 22 kΩ at J1, 68 at J2, 220 at J3. Mark the three plugs.

A new program needs nothing taken off: it goes [over the CAN line](../../Firmware/README.md#a-new-program-for-a-board-that-is-in-the-arm), from the arm's page, while the arm rests on its brakes; that is not tried on a module yet. To change the module itself, or when its board no longer answers: the power off, the skin over the board off, the tie cut, and the tape's two ends pulled together, straight up. Then a new tie.

#### First try, on the bench

**The module already has its [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes to "48 V in" by a lead with an XT30. Nothing else is in. The board lies on wood, as its pins' ends are live underneath. The holes with a ring are for the meter's tip; their names are printed beside them.

![Where the meter goes](../../Hardware/boards/t-board/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet. The beeper from "0 V" to "48 V", to "5 V" and to "3.3 V" | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. "48 V" has 30 V, "5 V" 4.7 to 5.2 V. The plugs "on" and "joint": 30 V each |
| 3 | Off. The module into its sockets, its USB socket towards the board's edge with the two 48 V plugs. 30 V again, limit 0.1 A | 0.01 to 0.04 A. "3.3 V" has 3.2 to 3.4 V. The module's light flashes **once**, pauses, and so on without end: the T board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the board's own fuse of 1 A: a bench supply gives 30, and every part before the 5 V stands 100.

**Not tried here,** as it takes the control board on the other end of the CAN line: which joint it is, the CAN lines, volts and amps, the mark, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/t-board/README.md](../../Hardware/boards/t-board/README.md#first-try-on-the-bench).*

### Step 7

With our own boards, the control board. All its parts come fitted but the two processor modules. First the first three rows of the table below, on its [supply cable](cables.md#control-boards-supply), of which only the end with the plug is made so far. When all three are right, the modules. Three short straight wires onto the debug pads under each, at its USB end, those of the watching module 2.5 mm longer. The pin strips, 9, 9 and 5 pins for each module, into the board with their short ends down. The watching module gets a second layer: from a spare piece of the same strip the pins are pulled out with pliers, 9, 9 and 5, and the bare plastic is slid down over its long ends before the module goes on. So it stands 2.5 mm higher than the other, and its USB plug passes over the supply's socket. Each module onto the long ends, lowered so that its three wires find their holes. Soldered from below, the long ends cut off above. The foam pad under the place of the watching module's USB plug. The red wire in that plug's cable is cut, as the board feeds this module itself: between the 5 V of its two plugs the meter must find nothing. Then the last three rows. For the sixth the cable of the power box's signals goes onto the box's terminals, for this once by itself: the main switch off and the mains lead out of the box first, as in step 1, and again when it comes off.

#### First try, on the bench

**The two modules already have their [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while they were loose. No computer is needed here. The bench supply goes on the board's own supply cable, whose other end is still bare: the two red wires, pins 7 and 8 of its plug, on plus, the two black ones, pins 1 and 2, on zero. No other plug is in, no Jetson, nothing of the arm. The board lies on wood. The meter's tips go into the holes with a ring; their names are printed beside them: three holes for the computer's side, under the board's name, and two for the arm's, beside the words "arm's side". The picture shows them, and names the pins of the two modules: once they are on, each has its pins in the same places.

![Where the meter goes](../../Hardware/boards/control/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the modules not on yet. The beeper from plus to zero of the supply cable, from "0 V" to "5 V" and to "3.3 V", and on the arm's side from "0 V" to "5 V" | no beep that stays |
| 2 | The same, on ohms: from one "0 V" to the other | 1 MΩ or more: the two sides are apart |
| 3 | 12 V, limit 0.3 A | 0.03 to 0.07 A. "5 V" has 4.7 to 5.2 V. On the arm's side, from its own "0 V", "5 V" has 4.7 to 5.3 V |
| 4 | Off. The modules on. 12 V again, limit 0.3 A | under 0.2 A. "3.3 V" has 3.2 to 3.4 V. On the watch, from its pin GND: 3V3 has the same. The first module's light flashes **four times**, the watch's **five times**, each with a pause and without end. The other way round: off, they sit in each other's place |
| 5 | The same, black tip on GND of the module meant | first module, pin 9: under 0.5 V, the arm's side has its 5 V. Watch, pin 3: over 2.5 V, all three CAN lines are shut: the watch opens them only when the Jetson asks |
| 6 | Off. The power box's main switch off and its mains lead out of the box: then the cable of its signals onto its terminals, and into the board's socket "power box". The box shut and on, then the board | first module, pins 10, 11 and 12: over 2.5 V before the box's reset, under 0.5 V after it, over 2.5 V again once the stop button is pressed. Low means "go" |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**Not tried here,** as it takes the Jetson: the six steps of "Tried at every start", for which a joint and the 48 V are needed too, both lines to the Jetson, the lights and the triggers. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/control/README.md](../../Hardware/boards/control/README.md#first-try-on-the-bench).*

### Step 8

With our own boards, the forearm board, by itself, as the table below says. It lies on wood, and the [bench supply's lead](cables.md#bench-supplys-lead) brings the volts. Its four fuses, 5 A each, go into their holders by hand first, and nothing else is on it. The module goes in only after the second row, with its pins, its tape and its cable tie as in step 6. Two things differ. Its pins are two pieces of 9 and two of 2, from a strip of their own, and both pieces of 2 are filed. And only one hole stays empty, the middle one at the end, between the two pieces of 2, where the tie passes. So this module does not go into a T board, and one of theirs lacks two pins that are needed here: mark it. The tie comes after the table's last row. Afterwards the four fuses come out again.

A new program goes to this module, too, [over the CAN line](../../Firmware/README.md#a-new-program-for-a-board-that-is-in-the-arm), with nothing taken off. To change the module itself, or when the board no longer answers, only the deep shell of the forearm's skin comes off, four screws, with its one plug.

#### First try, on the bench

**The module already has its [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes to "48 V in" by a lead with an XT30. Nothing else is in. The board lies on wood, as its pins' ends are live underneath. The six holes with a ring beside the CAN plug, the two below them and the one at the lower edge, beside the tool's plug, are for the meter's tip; their names are printed there.

![Where the meter goes](../../Hardware/boards/forearm-board/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet, the four big fuses in. The beeper from "0 V" to "48 V", to "5 V", to "3.3 V" and to "tool" | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 to 0.04 A. "48 V" has 30 V, "5 V" 4.7 to 5.2 V. The plugs to J4, J5 and J6: 30 V each. "tool": nothing |
| 3 | Off. The module into its sockets, its USB socket towards the board's edge. 30 V again, limit 0.1 A | 0.02 to 0.06 A. "3.3 V" has 3.2 to 3.4 V. The module's light flashes **twice**, pauses, and so on without end: the forearm board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the fuses: a bench supply gives 30.

**Not tried here,** as it takes the control board on the other end of the CAN line: the tool's 48 V, which only the program can ask for; both CAN lines; volts, amps, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/forearm-board/README.md](../../Hardware/boards/forearm-board/README.md#first-try-on-the-bench).*

### Step 9

With our own boards, the clamp, by itself. Its resistor and its power wires are soldered on for good: two short thick wires to the resistor's tags, either way round, and the pair for the T board, red to '+', whose power plug waits. One tie goes round each pair, through the two holes beside it. The fuse of 3 A by hand into its holder. Then the table below, the resistor on bare metal or a tile, as it gets warm. When all is right, the power plug onto the pair's free end: from now on board, resistor and wires are one piece.

#### First try, on the bench

The resistor is soldered on and lies on metal or on a tile, the fuse is in, nothing at "trial". The bench supply goes on the two wires at "48 V", plus on "+".

![Where the meter goes](../../Hardware/boards/clamp/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power. The beeper from "0 V" to "48 V", to "12 V" and to "2.5 V"; then from "48 V" to "after the fuse" | no beep that stays; at the fuse it beeps |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. "48 V" and "after the fuse" have 30 V, "12 V" 11.2 to 12.6, "2.5 V" 2.48 to 2.52 |

**Off at once** when the supply sits at its limit: the transistor is on or dead, or plus and minus are changed over.

**Not tried here:** that it switches on. A bench supply does not reach 56 V, and the trial gives too short a push at 30 to be seen on a meter. The arm tries it before every start, and the T board says whether it answered.

*This section stands in [Hardware/boards/clamp/README.md](../../Hardware/boards/clamp/README.md#first-try-on-the-bench).*
