# Before the arm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model d5eb461c852838415e075fa8dc91f860 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Emergency stop button in a yellow case, two opening contacts | 1 | bought |
| Hold-to-run grip, three positions, two contacts | 1 | bought |
| Converter 48 to 24 V, 300 W half-brick | 1 | bought |
| Converter's board: its large capacitors, and what keeps it off | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| Plug housing GH 1.25, 4 pins | 14 |
| Crimp contact for GH 1.25 | 8 |
| USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins | 1 |
| USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it | 1 |
| Processor module Waveshare RP2350-Zero, without pins | 7 |
| Pin strip 2.54 mm, one row, 32 round pins of 0.46 mm with gold, 3.2 mm long below and 2.7 mm or more above, its plastic and collar 1.8 mm high | 3 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 6 |
| Pin strip 2.54 mm, one row, 40 pins, plastic 2.5 mm high, long ends 6 mm or more | 2 |
| Foam pad 5 mm, self-adhesive, about 10 x 12 mm | 1 |

## Tools

- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Paint marker, fine tip, white or yellow
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ferrules of 0.25 to 6 mm²
- Screwdrivers: slotted 3 mm, cross PH1 and PH2
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Bench supply, 0 to 30 V, with a limit for the current that can be set down to 0.1 A
- Files, flat and half-round, second cut
- Utility knife, and a steel ruler to cut along
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more

### Step 1

The power box under the bench's front edge, the emergency stop button, the hold-to-run grip and the controller. The box is built from the circuit in [docs/electrics.md](../../docs/electrics.md); this manual begins at its terminals. They sit inside it, each with its label, and beside them its one 48 V socket. In that sits the arm's plug, on a short pair of wires from the arm's two 48 V terminals. Before any cable of the arm, or the bench lead, goes onto them, each terminal has to show what stands below: first on ohms, with the main switch off, then on volts, state by state.

With the main switch off, and with the wall plug out as well, there are still 230 V inside the box, from the UPS. Before it is opened its mains lead comes out of the box itself.

#### What its terminals have to show

Before any cable of the arm, or the bench lead, goes on. The arm's 48 V plug is in its socket, the stop button and the grip are connected, the meter's black tip is on "48 V, return". **Five terminals are one point, 0 V in every state:** the 48 V return, the earth, the returns of both safety lines and that of the signals.

First with the main switch off, on ohms:

| Between | Has to show | If not |
|---|---|---|
| those five, the case, the door and the earth pin of the mains lead's plug | under 1 Ω, each to each | an earth or the joint is open: no mains before it is found |
| "48 V, plus" and "48 V, return" | climbs, and stays near 470 Ω or somewhat below | about 10 Ω: the braking module is stuck on. Near 0: a short |

Then on volts, in this order:

| State | 48 V, plus | both safety lines, plus | contacts 13-14 and 23-24 | 48 V is there |
|---|---|---|---|---|
| Main switch on, reset not pressed | 0 | 0 | 0 | 0 |
| Grip held in its middle, reset pressed and let go: the lamp in it is lit | 47.5 to 48.3 within two seconds | 24.0 to 24.6 | 24.5 to 24.9 | 24.5 to 24.9 |
| Stop button pressed, at once | still 48 | still 24 | **0** | still 24.7 |
| half a second later | falls, 0 after three seconds | **0** | 0 | 0 after about a second |
| Stop button let go, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the grip let go; the same once more with the grip squeezed hard | as with the button | as with the button | as with the button | as with the button |
| The grip back in its middle, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the UPS alone: the **switch** at the wall off, its plug stays in | as before, without a flicker | as before | as before | as before |
| Main switch off | falls, 0 after three seconds | 0 within a second | 0 within a second | 0 within a second |

- **The button is pressed once for each column,** as only half a second lies between its two rows and there is one meter: the red tip on that column's terminal first, then the button; then let go, reset, and the next. The meter cannot time the half second. It shows what counts: the contacts fall with the button, the safety lines and the 48 V a moment after it. The same with the grip.
- **Once, to see that the safety relay finds a crushed cable of the button:** the main switch off, a piece of wire across one of the button's two contacts, at its terminals in the box; the main switch on, reset, the lamp is lit. The button pressed: the lamp goes out. The button let go and reset pressed: the lamp has to stay dark. Then the main switch off, the wire away, and the button and reset once more: it lights again.
- **The bench lead's five terminals show what the arm's of the same name show.**
- **Any other value: the main switch off, the lead out of the box, and no cable of the arm before it is found.**
- **The safety lines read a little less than the contacts,** because of the diode in each. With the arm on it is about 0.8 V.
- **"48 V is there" speaks of the supply,** not of the terminal: when it is off, the terminal may still be falling.
- **Reckoned from the makers' sheets, not measured.** The braking module's sheet was not found; its 1100 µF and 10 Ω are the figures its choice rested on.

*This section stands in [docs/electrics.md](../../docs/electrics.md#what-its-terminals-have-to-show).*

### Step 2

With real joints, before any wire comes near one. First each gets its name in paint: the two largest, 90 mm across, are J1 and J2, the one of 80 mm is J3, the three of 70 mm are J4, J5 and J6. Among alike ones any may be which, but from now on it stays so, and whatever is found on a joint is written down under its name. Then its safety sockets. A joint has four 4-pin sockets, all alike. Two are for the safety line; the other two are the maker's service socket and one for a torque sensor, and a safety plug in one of them puts 24 V on the joint's own electronics and most likely destroys it. The test, on every joint: it lies alone on the bench, nothing connected, no power. Two [test plugs](cables.md#test-plug-for-a-joint), 4-pin, with four short bare wires each, marked 1 to 4. They go into two of the four sockets, and the meter on its beeper from 1 to 1, 2 to 2, 3 to 3 and 4 to 4; then into the next two, until all six pairs were tried. The one pair in which all four beep is the safety line, as its two sockets are joined inside. A second look has to agree, with the [bench lead](cables.md#bench-lead-48-v), a few cables tied together, 2 m long. Here its far end lies free on the bench, on nothing. It is measured before it goes into the first joint, above all plus to plus and minus to minus: what a joint does with them changed over, nobody knows. Its power plug and its CAN plug go in, its safety plug stays out. So no tip has to go into a socket: at the far end red is the power's plus and black its minus, and the ring lug beside the two plugs, still on nothing, is pin 3 of the CAN socket. From the minus to wire 3 of a test plug: in the two sockets that are not the safety line's it beeps, in the safety line's it does not. If no pair was found, or more than one, or the second look says otherwise, no 4-pin plug with wires goes into that joint until the maker has said which is which. The two sockets that are not the safety line's get an empty 4-pin plug each, at once, and keep it when the joint is screwed on. For the maker's own program the service socket's comes out, and goes back in afterwards. The picture shows J1's underside, as it is on J2 too, with the safety plugs in the pair of sockets next to the CAN sockets, and the empty ones in the pair beside it, 9 mm further from them. The test may find it the other way round: then the safety plugs and their wires sit those 9 mm further, and the empty ones take their place. Last, two more measurements with the same lead, to bare metal in one of the joint's screw holes: from the ring lug it has to beep, from the minus it must not. What to do when it is otherwise stands below.

#### Pin 3 of a joint's CAN socket

**It is the joint's metal shell,** by EYOU's user manual: "Metal Shell Ground" (page 43), a "low-impedance" way out for interference and static (page 77). So from pin 3 to bare metal it has to beep. What to do when it does not, no paper of theirs says.

**The arm does not need it for CAN.** The lines have their zero on the 48 V return: the control board gets it with the power box's signals, each joint with its 48 V. That a joint's CAN part hangs on that return inside is what we assume; no paper says it. The thin wire from pin 3 to the earth lug only gives the shell a second way to earth, beside the screws that hold the joint.

| Pin 3 to bare metal | Pin 3, or the metal, to the power's minus | What to do |
|---|---|---|
| beeps | silent | as planned, with the thin wire |
| silent | silent | Again, on the other CAN socket and on another spot, scraped bare: anodised metal does not conduct. Still silent, and the other joints are the same: build it in, with the thin wire, and write it down. Only this one is silent: put it aside and ask EYOU, as something inside it is not as in the others |
| either | beeps | no thin wire at any joint: a broken trunk would send its current through it |

Between pin 3 and the power's **plus** it never beeps. If it does, that joint gets no power and EYOU is asked.

*This section stands in [docs/electrics.md](../../docs/electrics.md#pin-3-of-a-joints-can-socket).*

![Step 2](02-with-real-joints-before-any.png)

*Seen from below.*

### Step 3

With real joints, before anything is screwed together: each joint alone on the bench, held so that it cannot roll, for its first power. It comes from the power box through the bench lead, so that the emergency stop holds here too. While anything is moved in the box, the main switch is off and the mains lead out of it, as in step 1. The lead goes through a gland of its own in the box's wall, now, and stays in it for good: the 48 V pair, the four wires of the safety line and the earth, with 100 mm of the woven sleeve round them where the gland grips. Its CAN pair stays outside. Inside, the pair gets its plug, the other five their ferrules: 0.5 mm² the earth, 0.25 mm² the thin ones, their strands folded back once. The arm's plug comes out of the 48 V socket and the lead's goes in: there is only one such socket, so that the arm and the lead never both have 48 V. The five go onto the terminals whose labels begin with 'lead'. Then the meter, from each of these five to its pin at the lead's far end, and the box is shut. The main switch is off, too, whenever a plug goes into the joint or comes out of it. In this order: the safety plug, into one of the two sockets found in step 2. The CAN plug; its pair stays off the control board, as the maker's program does not use it. The ring lug under an M3 x 6 in one of the joint's free mounting holes, on bare metal, finger-tight. An empty power plug onto one of the two power sockets, as the pins of the one that stays free are bare and carry the 48 V as well. Last the lead's power plug onto the other. The program is the joint maker's own, EYouServoStudio, for a Windows computer (Hardware/vendor/README.md says where it is). Between the computer and the joint come the USB isolator, always, then the serial adapter, then the service lead. Which of the two sockets with an empty plug is the service socket, the maker's picture decides: [there](../../Hardware/vendor/manuals/user-manual-v1.27-figures/p042-1.png) it is the one called UART, at the small tab on the edge of the sockets' frame. On the first joint a test plug goes into it before the power is on, its ends apart, and the meter on ohms between wires 1 and 2: about 120 Ω would mean that it is the torque sensor's socket after all, and any other reading says nothing. Then its ends taped apart, the power on, and the meter on volts, black tip on wire 3, red tip on wire 1. This says only how the adapter is set, which the maker does not state: 3.0 to 3.5 V, it is set to 3.3 V; 4.5 to 5.3 V, it is set to 5 V. With the 120 Ω, or any other volts, none included: the power off, and nothing goes into that socket until the maker has said what it is. The power off, and the service lead in the test plug's place, its three wires from the joint's pin 1 to the adapter's RX, 2 to TX, 3 to GND; pin 4 carries 5 V and stays empty. It goes in and out only with the 48 V off, or the joint's serial port may burn (the maker's warning). The power on again: that it is the right socket is proved when the program finds the joint, and its empty plug then gets a dot of paint: on the built arm that dot says which of the two it is. If it does not, the power off, the lead out, the empty plug back in, and the maker is asked.

### Step 4

With real joints, that program on each joint. It takes control first (P01.00 to PC). The joint both ways, slowly, with its jog buttons. Its brake by hand: P01.10 to manual, then P01.11 opens and shuts it. Then P01.11 to shut and P01.10 back to automatic, and only after that anything is saved: a joint saved on manual opens its brake by itself at every power-on. The joint gets its number on our line, 1 for J1 to 6 for J6, as all come with the same one: P06.A0 in the program's list, which is 0x26A0 in the maker's papers. The number typed, Enter, then the Save button above the list; power off and on. Read back the number and P01.10, and try by hand that the brake holds. Last, control back to CANopen, the power off, the lead out, the empty plug back in. Before the arm is built, one joint answers a list of questions about how it behaves: [docs/todo.md](../../docs/todo.md), 'With the first joint on the bench'. That is a job of its own, and nothing waits for it before the base joint is screwed on.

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

**One file does it all.** It divides the module's memory into two places for programs and puts this one into the first. Later programs come over the CAN line into the other place, so that a bad one can be taken back; the sending is not built yet. The same file puts a module right whatever has happened to it, and leaves alone what the control board remembers of the joints' zeros.

Before each start the chip looks whether a program is whole. If not, it takes the one in the other place.

Sources: Waveshare's page of the [RP2350-Zero](https://www.waveshare.com/wiki/RP2350-Zero); Raspberry Pi's [datasheet of the RP2350](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), sections 5.1 and 5.5; its [start-up program](https://github.com/raspberrypi/pico-bootrom-rp2350). Read on 2026-12-28.

*This section stands in [Firmware/README.md](../../Firmware/README.md#the-first-program-onto-a-module).*

### Step 6

With our own boards, the three T boards, one after the other, each with its module. The module sits in low sockets here, which come fitted, so that it can be changed while the board stays on the arm. First the board's own supply alone, with no module in: the first two rows of the table below. Then, with the power off, the module gets its pins on the board itself, so that they stand exactly as the sockets do. They are the round pins; common square ones do not go in. Two strips give the pieces for all three boards, six of 9 and three of 2. Each piece of 2 is filed at both ends until it stands free, as its neighbour and the cable tie are close. The pieces go into the sockets, the ends that are 3.2 mm long down. Now the handle by which the module comes out again, as no finger gets under it: cloth tape slit to 5 mm, folded once with its glue inside and cut to 62 mm. It lies on the board along the module's middle, between the two spring pins, and looks out at both ends. The module on top, its USB socket up and towards the capacitor; three of its holes, at the other end, stay empty. The spring pins push it up, so a piece of wood holds it down on the pins' plastic until the first joints are hard. Soldered from above, first one pin in each corner; a look from the side that it lies flat; then the rest, 20 in all. Now the table's last row. When that is right, the tape's two ends are laid flat on the module, but not over its USB socket, and a cable tie holds it all: from below up through one slot of the board, over the USB socket, between the two buttons and down through the other slot, its head behind the buttons, its tail cut off. The three boards are alike: the resistor in the 5-pin plug says which joint a board serves, 22 kΩ at J1, 68 at J2, 220 at J3. Mark the three plugs.

To change a module later, or to give it another program at a computer: the power off, the skin over the board off, the tie cut, and the tape's two ends pulled together, straight up. Then a new tie.

#### First try, on the bench

**The module already has its [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes on by its lead with the two M3 ring lugs: red on the outermost plus, with "in" beside it, black on any minus. Nothing else is in. The board lies on wood, as the screws' ends are live underneath. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](../../Hardware/boards/t-board/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet. The beeper from plus to minus, and at 1 | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. At 1: 4.7 to 5.2 V. The other two plus: 30 V |
| 3 | Off. The module into its sockets, its USB socket up and towards the capacitor. 30 V again, limit 0.1 A | 0.01 to 0.04 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. Its light flashes **once**, pauses, and so on without end: the T board's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the board's own fuse of 1 A: a bench supply gives 30, and every part before the 5 V stands 100.

**Not tried here,** as it takes the control board on the other end of the CAN line: which joint it is, CAN C, volts and amps, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/t-board/README.md](../../Hardware/boards/t-board/README.md#first-try-on-the-bench).*

### Step 7

With our own boards, the control board. All its parts come fitted but the two processor modules. First the first three rows of the table below, on its [supply cable](cables.md#control-boards-supply), of which only the end with the plug is made so far. When all three are right, the modules. Three short straight wires onto the debug pads under each, at its USB end, those of the watching module 2.5 mm longer. The pin strips, 9, 9 and 5 pins for each module, into the board with their short ends down. The watching module gets a second layer: from a spare piece of the same strip the pins are pulled out with pliers, 9, 9 and 5, and the bare plastic is slid down over its long ends before the module goes on. So it stands 2.5 mm higher than the other, and its USB plug passes over the supply's socket. Each module onto the long ends, lowered so that its three wires find their holes. Soldered from below, the long ends cut off above. The foam pad under the place of the watching module's USB plug. The red wire in that plug's cable is cut, as the board feeds this module itself: between the 5 V of its two plugs the meter must find nothing. Then the last three rows. For the sixth the cable of the power box's signals goes onto the box's terminals, for this once by itself: the main switch off and the mains lead out of the box first, as in step 1, and again when it comes off.

#### First try, on the bench

**The two modules already have their [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while they were loose. No computer is needed here. The bench supply goes on the board's own supply cable, whose other end is still bare: the two red wires, pins 7 and 8 of its plug, on plus, the two black ones, pins 1 and 2, on zero. No other plug is in, no Jetson, nothing of the arm. The board lies on wood. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It names the pins of the two modules as well: once they are on, each has its pins in the same places.

![Where the meter goes](../../Hardware/boards/control/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the modules not on yet. The beeper from plus to zero of the supply cable, and at 1, 2 and 3 | no beep that stays |
| 2 | The same, on ohms: from zero of the supply cable to the black dot at 3 | 1 MΩ or more: the two sides are apart |
| 3 | 12 V, limit 0.3 A | 0.03 to 0.07 A. At 1 and 2: 4.7 to 5.2 V. At 3: 4.7 to 5.3 V |
| 4 | Off. The modules on. 12 V again, limit 0.3 A | under 0.2 A. On each module, from its pin GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. The first module's light flashes **four times**, the watch's **five times**, each with a pause and without end. The other way round: off, they sit in each other's place |
| 5 | The same, black tip on GND of the module meant | first module, pin 9: under 0.5 V, the arm's side has its 5 V. Watch, pin 3: over 2.5 V, all three CAN lines are shut: the watch opens them only when the Jetson asks |
| 6 | Off. The power box's main switch off and its mains lead out of the box: then the cable of its signals onto its terminals, and into the board's socket "power box". The box shut and on, then the board | first module, pins 10, 11 and 12: over 2.5 V before the box's reset, under 0.5 V after it, over 2.5 V again once the stop button is pressed. Low means "go" |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**Not tried here,** as it takes the Jetson: the six steps of "Tried at every start", for which a joint and the 48 V are needed too, both lines to the Jetson, the lights and the triggers. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/control/README.md](../../Hardware/boards/control/README.md#first-try-on-the-bench).*

### Step 8

With our own boards, the converter's small board. First its seven wires onto it, their ends below cut to 1 mm: two thick ones with ring lugs, and five that end in the 6-pin plug. Two cable ties through its holes hold them, heads on top. Now the meter, from each hole to its lug or its pin in the 6-pin plug: 1 and 2 are 24 V, the two thick wires in blue; 3 is 'may run', the one thin wire; 4 and 5 are zero, white; 6 stays empty. By their wires the pins are known again later, when the plug hangs free. Two strips 1.5 mm thick onto the converter's face, clear of its pins and of the wires' end; two pieces of bare circuit board do. Then the board from above onto the nine pins, its cut-out corners over the four screw holes, down onto the strips. It fits one way round only, as one end of the converter has four pins and the other five. The strips keep it off the converter: the ends of the wires and the ties need that room below. About 1.5 mm of each pin comes through. Solder, then draw the strips out sideways: nothing stays under the board. This is done here and not on the arm, whose metal would draw the heat out of the pins. Then converter and forearm board are tried together, as the table below says. The forearm board's module goes in only after the second row, with its pins, its tape and its cable tie as in step 6. Three things differ. Its pins are two pieces of 9 and two of 2, from a strip of their own, and both pieces of 2 are filed. Only one hole stays empty, the middle one at the end, between the two pieces of 2, where the tie passes. And its USB socket points to the two big white plugs. So this module does not go into a T board, and one of theirs lacks two pins that are needed here: mark it. The tie comes after the table's last row. Afterwards the three fuses come out again.

To change this module later, or its program, only the deep shell of the forearm's skin comes off, four screws, with the fan's and the lights' plugs.

#### First try, on the bench, with the converter

**The module already has its [program](../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes on by its lead with the two M4 ring lugs: red on "+ trunk", black on "- trunk". 30 V are enough for the converter too, which runs from 18 V on. Nothing else is in. Both boards lie on wood, as the screws' ends are live underneath. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](../../Hardware/boards/forearm-board/first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not in yet, the three fuses in, the converter not connected. The beeper from "+ trunk" to "- trunk", at 1 and at 2; and between the converter's own two lugs | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 to 0.03 A. At 1: 4.7 to 5.2 V. At 2: 4.7 to 5.3 V. "+ wrist" and "+ converter" against "- trunk": 30 V |
| 3 | Off. The module into its sockets, its USB socket up and towards the two big white plugs. 30 V again, limit 0.1 A | 0.02 to 0.05 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. Its light flashes **twice**, pauses, and so on without end: the forearm board's program. Another number: off, this module belongs on another board |
| 4 | Off. The converter's two lugs on "+ converter" and "- converter", its 6-pin plug free. 30 V, limit 0.5 A | as in 3 once its capacitors are full. In the free plug, pins 1 and 2 against 4 and 5: no 24 V. It is off by itself |
| 5 | A wire from "+ trunk" to pin 3 of the free plug, which is "may run" | pins 1 and 2 against 4 and 5: 23.5 to 24.5 V, and about 0.15 A more. The wire away: the 24 V sink. Not for longer than a few minutes, as the converter has no metal under it yet and gets warm |
| 6 | Off. The 6-pin plug into the board. 30 V again | at 3 and at 4: no 24 V, as no tool is there |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**48 V come for the first time on the arm,** behind the fuses: a bench supply gives 30, and every part before the 5 V stands 100, the converter 75.

**Not tried here,** as it takes the control board on the other end of the CAN line: the 24 V for the tool, which only the program can ask for, with a tool's resistor in its place, with the ring open and without; both CAN lines; volts, amps, motion, warmth, lights, fan and trigger. None of the programs has been on a module yet; what to see is written once one has.

*This section stands in [Hardware/boards/forearm-board/README.md](../../Hardware/boards/forearm-board/README.md#first-try-on-the-bench-with-the-converter).*

![Step 8](08-with-our-own-boards-the.png)

*Seen from the right.*
