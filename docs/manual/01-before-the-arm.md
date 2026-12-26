# Before the arm

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Rail terminals 2.5 mm² | 1 | bought |
| Emergency stop button in a yellow case, two opening contacts | 1 | bought |
| Hold-to-run grip, three positions, two contacts | 1 | bought |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| Plug housing GH 1.25, 4 pins | 14 |
| Crimp contact for GH 1.25 | 8 |
| USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins | 1 |
| USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it | 1 |
| Pin strip 2.54 mm, one row, 40 pins, plastic 2.5 mm high | 2 |
| Foam pad 2 mm, self-adhesive, about 10 x 12 mm | 1 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 2 |

## Tools

- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Paint marker, fine tip, white or yellow
- Bench supply, 0 to 30 V, with a limit for the current that can be set down to 0.1 A
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Wire stripper for 0.08 to 2.5 mm², and a side cutter

### Step 1

On the bench, before any joint gets power: the power box under the front edge, the emergency stop button, the hold-to-run grip and the controller. With no joint on the 48 V, try both: the button pressed, then the grip let go. Each time the 48 V is gone within five seconds, by the meter, and stays away until the reset button is pressed.

### Step 2

With real joints, before any wire comes near one: find its safety sockets. A joint has four 4-pin sockets, all alike. Two are for the safety line; the other two are the maker's service socket and one for a torque sensor, and a safety plug in one of them puts 24 V on the joint's own electronics and most likely destroys it. The test, on every joint: it lies alone on the bench, nothing connected, no power. Two 4-pin plugs, made for this, with four bare-ended pieces of any of the thin wires each, 100 mm long, marked 1 to 4. They go into two of the four sockets, and the meter on its beeper from 1 to 1, 2 to 2, 3 to 3 and 4 to 4; then into the next two, until all six pairs were tried. The one pair in which all four beep is the safety line, as its two sockets are joined inside. If no pair does so, or more than one, no 4-pin plug with wires goes into that joint until the maker has said which is which. A second look: from the power's minus to pin 3 the other two should beep. Those two get an empty 4-pin plug each, at once, and keep it when the joint is screwed on. For the maker's own program the service socket's comes out, and goes back in afterwards. The picture shows J1's underside, as it is on J2 too, with the safety plugs in the pair of sockets next to the CAN sockets, and the empty ones in the pair beside it, 9 mm further from them. The test may find it the other way round: then the safety plugs and their wires sit those 9 mm further, and the empty ones take their place. Two more measurements on each joint, to bare metal in one of its screw holes: from pin 3 of a CAN socket it has to beep, from the power's minus it must not. If the minus does beep, the thin wires from the CAN plugs to the earth lugs are left out: a broken trunk would send its current through them..

![Step 2](02-with-real-joints-before-any.png)

*Seen from below.*

### Step 3

With real joints, before anything is screwed together: each joint alone on the bench, held so that it cannot roll, for its first power. It takes a Windows computer with the joint maker's own program, EYouServoStudio (Hardware/vendor/README.md says where it is), a USB isolator, a serial adapter, and the service lead. The bench lead is a few cables tied together, 2 m long, from the power box's terminals, so that the emergency stop holds here too: 48 V, the safety line, and the earth, whose ring lug goes under an M3 x 6 in one of the joint's free mounting holes, on bare metal, finger-tight, with the thin wire from pin 3 of the lead's CAN plug. The CAN pair in that same plug stays off the control board, as this program does not use it. The lead is measured before it goes into the first joint, above all plus to plus and minus to minus: what a joint does with them changed over, nobody knows. Whenever it is used, now and in later steps, the arm's own wires are off those terminals, never both at once. Which of the two sockets with an empty plug is the service socket: in the maker's picture the one at the small tab on the edge of the sockets' frame (user manual, page 42). On the first joint the meter confirms it, and the volts, which the maker does not state: one of the plugs with bare wires into it, their ends taped apart, power on, pin 1 against pin 3. About 3.3 V: it is the one, and the adapter is set to 3.3 V. 5 V: the adapter is set to 5 V. Nothing: it is the other socket, and the power goes off before the plug changes over. The service lead then has three wires, from the joint's pin 1 to the adapter's RX, 2 to TX, 3 to GND; pin 4 carries 5 V and stays empty. It goes in and out only with the 48 V off, or the joint's serial port may burn (the maker's warning), and between adapter and computer always sits the isolator.

### Step 4

With real joints, that program on each joint. First each gets its name in paint: the two largest, 90 mm across, are J1 and J2, the one of 80 mm is J3, the three of 70 mm are J4, J5 and J6. Among alike ones any may be which, but from now on it stays so. The program takes control first (P01.00 to PC). The joint both ways, slowly, with its jog buttons. Its brake by hand: P01.10 to manual, then P01.11 opens and shuts it. Then P01.11 to shut and P01.10 back to automatic, and only after that anything is saved: a joint saved on manual opens its brake by itself at every power-on. The joint gets its number on our line, 1 for J1 to 6 for J6 (0x26A0), as all come with the same one: save, power off and on. Read back the number and P01.10, and try by hand that the brake holds. Last, control back to CANopen, the power off, the lead out, the empty plug back in. What the first joint is asked besides is in [docs/todo.md](../../docs/todo.md), 'With the first joint on the bench'.

### Step 5

With our own boards, before any of them goes onto the arm: each processor module, still loose, gets its first firmware through its own USB socket. They all look alike, so mark which is which: three for the T boards, one for the forearm board, one for the gripper's board, and for the control board one that streams and one that watches. On the T boards, the forearm board and the gripper's board the module is soldered on last. The gripper's board is tried before that: 24 V from a bench supply set to 0.1 A, and C3 has to show 5 V. On each T board then look between the module and the lights' plug, 0.6 mm apart: a splash of solder there puts 5 V on the module. The three T boards are alike: the resistor in the 5-pin plug says which joint a board serves, 22 kΩ at J1, 68 at J2, 220 at J3. Mark the three plugs.

### Step 6

With our own boards, the control board's handwork. Three short straight wires onto the debug pads under each module, at its USB end. The pin strips, 9, 9 and 5 pins for each module, into the board with their short ends down; the module onto the long ends, lowered so that its three wires find their holes. Soldered from below, the long ends cut off above. The small black converter that feeds the CAN side, VRB0505S, upright on its one row of pins, soldered too. The foam pad under the place of the watching module's USB plug. The red wire in that plug's cable is cut, as the board feeds this module itself: between the 5 V of its two plugs the meter must find nothing. Then the board is tried, here on the bench.

### Step 7

With our own boards, the converter's small board. First its seven wires onto it, their ends below cut to 1 mm: two thick ones with ring lugs, and five that end in the 6-pin plug. Two cable ties through its holes hold them, heads on top. Now the meter, from each hole to its lug or its pin in the 6-pin plug: 1 and 2 are 24 V, 3 is 'may run', 4 and 5 zero, 6 stays empty. Two strips 1.5 mm thick onto the converter's face, clear of its pins and of the wires' end; two pieces of bare circuit board do. Then the board from above onto the nine pins, its cut-out corners over the four screw holes, down onto the strips: the ends of the wires and the ties need that room below. About 1.5 mm of each pin comes through. Solder, then draw the strips out sideways: nothing stays under the board. This is done here and not on the arm, whose metal would draw the heat out of the pins. Then converter and forearm board are tried together, here on the bench, with the forearm board's three fuses in; afterwards they come out again.
