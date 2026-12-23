# What is open

The one list. A line goes when it is done; git keeps it. What has to be bought and is not chosen yet is not here: `python arm/bom.py` prints it.

## 1. Before the motors are ordered

- [ ] The three motor links in `BOM.csv` opened once and compared with the cart (needs the owner's Taobao sign-in).

## 2. Before the metal is ordered

- [ ] The look is with the owner ([`looks.md`](looks.md)). Until it is settled, only what the new motors force is redrawn.
- [ ] The owner weighs the three third clampings again.
- [ ] The ISO 9409 pattern checked against the standard or a bought tool.
- [ ] Shop drawings, with the notes of [`mechanics.md`](mechanics.md) and the table of [`accuracy.md`](accuracy.md). An independent reviewer checks each against the STEP file and the joint's drawing.
- [ ] The two kinds of centring plug drawn and ordered with the parts.
- [ ] The rules learnt for one-sided, 3-axis parts written up as a skill.

## 3. Things that are only outlines yet

- [ ] A camera chosen, and its printed head, the posts and the yoke drawn as parts. Then `python CAD/fasteners.py` prints "first value" beside none of their screws.
- [ ] The shoulder cameras' cables, and those of the low ones, drawn.
- [ ] A holder or clamp within 30 mm of each friction plug, and that rule in `CAD/room.py`.
- [ ] What holds the forearm board, and the clamps on the backs of J2 and J3. EYOU's M2 threads there are not used unless its manual allows it; until then a printed bridge under the covers' screws.
- [ ] Each of our boards laid out inside its room (the owner).
- [ ] When the covers are next redrawn: seats for two small fans, and 1.5 mm to the boards.

## 4. With the first joint on the bench

EYOU is not asked; the joint is. The arm is not put together before one runs.

| Not known | How it is found | What hangs on it |
|---|---|---|
| Does the position loop close on the output encoder, and hold still? | set 0x221A = 2, turn, hold | printing |
| Classic CAN frames at 1 Mbit/s, and the shortest command period | on the bus | the controller |
| Does it answer CANopen's sync message? | on the bus | one clock for all angles |
| Is the safe-stop input on as shipped, and does it cut without firmware? | read 0x253B; pull the wire while the drive is busy | the emergency stop |
| Is the turn count kept with the power off? | turn past 180°, power off and on | travel limits |
| Holding torque of the brake | a known weight on a lever, well under the rating | long holds on the brakes |
| How to open the brake by hand | the manual, then tried | freeing a trapped hand |
| Is the power return joined to the housing? | a meter | the earth wire |
| Are the two power sockets, CAN sockets and safety sockets joined inside? | a meter | chain or T at the wrist |
| Does the bore's tube turn with the output? | look | what turns a slip ring |
| How true the bore runs to the ground Ø50 and Ø70 | dial gauge | how well the plug centres the forearm and the wrist's parts |
| Lost motion, gear stiffness, the encoders' error | dial gauge and lever | printing accuracy |
| Tilt stiffness and wander of the output bearing | a known weight on a lever, dial gauge | whether the spare RU124 bearing is ever needed |
| Power when enabled and still, warmth after an hour at a known torque | meter, thermometer | heat |
| How far braking lifts the line | brake a flywheel | whether a second braking switch is needed |
| Does the gap between its two encoders show a push early? | push it | noticing a crash |

**Cannot be found on the bench, and accepted:** what the output bearing takes in a single knock, and whether EYOU stands behind an output that sits on a flat face without a rim.

## 5. Other bench tests

- [ ] One stop ring squeezed in a vice on a scale.
- [ ] The wrist's wires twisted in a printed copy of the path: 5,000 full swings must hold, then on until the first breaks.
- [ ] The three USB cables through J1's twist.
- [ ] CAN an hour without an error, all joints speeding up and the heater switching.
- [ ] One wire pulled at a time while the arm holds a pose: all joints stop each time.
- [ ] The UPS's plug pulled at the wall, holding 2 kg and moving. Then the emergency stop with the safety line left connected.
- [ ] The converter on the forearm with the cover on, 30 minutes at a long print's load: below 60 °C beside J3 and J4.
- [ ] The gripper with the power cut: a full cup stays held, upright, for a minute.
- [ ] A tool taken off and put back ten times: the tip returns within 0.06 mm.

## 6. When the controller is written

- [ ] It reads each joint's settings at start and refuses to move one with the wrong limits, the loop on the wrong encoder, or the safe-stop input switched off.
- [ ] The rules of [`safety.md`](safety.md): the speed rule, the growing print in the path test, stop on any fault, the UPS's message.
- [ ] Every joint's temperature read, long holds handed to the brakes, the two bars' lengths corrected for warmth.
- [ ] The measuring of the arm, if the owner takes it.
- [ ] Path and extruder driven by one program on one clock.

## 7. Parked by the owner, 2026-12-23

Taken up again when the owner says so, one at a time.

- **One decision:** the ball plate and the stick for measuring the arm ([`accuracy.md`](accuracy.md)).
- **The printed trial build.** It needs a print set of the parts, dummy joints that turn by hand but stay where they are left, and the upper arm in two halves.
- **Not looked at yet:** how the arm is taught (gears of 100 to 1 do not follow a hand); how long joints and wires live in printing; lifting and moving the arm.
