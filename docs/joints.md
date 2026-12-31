# What EYOU's papers say about the joints

Questions about the joints that EYOU's own files answer. EYOU was not asked. The files are in [`Hardware/vendor/`](../Hardware/vendor/README.md); page numbers are the PDF's.
No joint has been on a bench yet: this is what the maker states. What the papers leave open is in [`todo.md`](todo.md), section 3.

**U** = user manual v1.27, **C** = communication manual v1.12, **E** = manual of EYOU's own EC arms v1.1.

## Settled

| Question | Answer | Where | What follows |
|---|---|---|---|
| Can the position loop close on the output encoder? | Yes. Set 0x221A = 2, save with 0x2130 = 1. As shipped it closes on the motor's | U 92, C 199 | set once in every joint, read back at each start |
| Does it say how far its gear is wound up? | Yes, in two ways. 0x2776 is the difference between its two encoders; 0x2775 is what the motor's one counts, at the output, so less the angle it is the same. By the manual both may ride in a telegram, by the EDS file only 0x2775 | C 236, 237 | the control board gets 0x2775 every 4 ms and takes the difference itself |
| What does a joint know of its place when its power comes back? | It has two absolute encoders, on the motor and on the output, 19 bits each, and no paper names a battery for a count of turns. 0x221A says which counts: 0, as shipped, takes the output's as the starting place only; 1 does not look at it; 2 has it in the position loop. Each knows its place within one turn. In which range a joint counts when it wakes, -180° to 180° or 0° to 360°, is not said | U 31, 32; C 199 | with 2, as we set it, there is no count that a power cut could lose. No joint of ours travels 360°, so a reading a whole turn off lies outside its travel, and the control board brings it back in. What that means for whoever uses the arm is in [`zeroing.md`](zeroing.md). The bench reads the range |
| Classic CAN frames at 1 Mbit/s? | Yes. 1 Mbit/s is the default, and EYOU's library opens the bus with classic frames unless told otherwise. The user manual calls that speed fixed; by the communication manual 0x26A1 can set it lower, to 500, 250, 125, 100, 50 or 20 kbit/s | U 76, C 230, `eu_canopen.h` line 310 | CAN A and B as planned, at the speed they ship with |
| Do they speak CAN FD? | On paper yes, and that is nearly all it says. The socket is named "CAN FD (In, Out)". 0x26AD holds a speed, 5 Mbit/s as shipped and 8 at most, and EYOU's library can open the bus so. **Left open:** whether CANopen's cyclic telegrams run over it, what switches a joint to it, and whether both kinds of frame may share a line. The one cyclic telegram named with it, a "CAN FD broadcast" in the MIT mode, is not described | U 19, C 88, 232, `eu_canopen.h` lines 108 to 113 | nothing is built on it. Our boards could not follow: can2040 knows classic frames only |
| Does it answer CANopen's sync message? | Yes, by the CANopen rule: a PDO's transmission type 1 to 240 means "at every Nth sync" | C 26 to 32, example C 262 | one clock for all angles |
| Which command period? | EYOU shows 1 ms in the manual and 4 ms in the library's example, and names no shortest one. Three joints with one full frame each way fill about 0.85 ms of a 1 Mbit/s bus, so below 1 ms is out anyway | C 262, `test_csp_mode.cpp` | plan for 2 ms |
| Does a joint stop by itself when CAN goes silent? | Yes, once it is told to listen: with a time in 0x1016 it raises fault E406 when the controller's heartbeat stays away. The EDS file gives 0, which is off, so do not count on it as shipped | C 34, 35, 139 to 141, the EDS file | the controller sends a heartbeat and sets 0x1016 at each start. No relay for a hung computer in the button's loops, as long as pulling the plug stops every joint (todo, section 4) |
| May its torque limit be changed while it is on? | Yes, on paper: 0x2408 takes effect "immediately", and is only kept with the power off when 0x2130 is written: we do that once a joint, with its zero (below). It counts the same current (mA, peak) as the rated one in 0x2008 | C 214, 194 | J6 may have 16 N·m at the output while it turns the tool lock, and 9 otherwise. 0x2408 itself stays at the most a joint ever has, as a second fence; what changes are the two limits below. The bench confirms it |
| May the limit differ by direction? | Yes, on paper: 0x2409 forwards and 0x240A backwards, in the same mA and "immediately" too. The joint says in 0x2735 and 0x2736 which limit is in force each way. How the two stand beside 0x2408 is not said, nor whether "forwards" is our plus. 0x60E0 and 0x60E1 say the same in thousandths of the rated current, but are missing in the EDS file | C 214, 215, 235, 251 | a joint can be held back towards the nearer of its stops. The control board sends both to every joint every 20 ms, and stops the arm when a joint says others in 0x2735 and 0x2736 or says nothing. 0x2736 may come with a minus sign by its range, so only its size counts. The bench shows which limit counts |
| Does its own turning limit stop it? | On paper it holds the target at 0x607D in the mode we use, once 0x2532 is 1; as shipped that is 0, off. Whether 1 counts with 0x607D or with 0x2534 and 0x2535 is not said | C 63, 221, 247 | off until the bench has shown it. Switched on, it would also keep a joint with a wrong zero from its zero pin, when that lies past the limit by the joint's own count. In the simulator the elbow at full speed then goes 0.8° past its limit at most; the stop is 2.1° away |
| How does a joint get a new zero? | With 0x6060 at 6, 0x10 in the control word makes 0 of where it stands. 0x2130 = 1 keeps it, and it counts after a restart. A restart can be ordered over the line: NMT 0x81 is "equivalent to hardware reset". Whether the drive has to be on for it, and how long saving takes, is not said | C 86, 194, 19; U 87 | the control board does it with the zero pin in and the drive off, and looks after the restart whether the joint still says 0. The bench confirms it |
| Is pin 3 of the CAN socket the return of the power line? | It is named the metal shell's earth (E_GND), not a signal return | U 43, 77 | our reference wire from pin 3 to the link's lug is right. Whether the shell meets the power return inside is still measured |
| Are the paired sockets joined inside? | Yes: power, CAN and safety line are each drawn with the same pins on both sockets, and EYOU chains joints through them | U 41, figures 4-3 and 4-4 on U 76, the outline drawings | chain at the wrist as planned |
| Does the bore's tube turn with the output? | Yes. In EYOU's models of the PHU14 and PHU17 the tube and the output's cap are one body, from the output face to 4.4 mm before the back. The PHU20's model has no inner parts; EYOU's exploded view shows the same build | the models, U 34 | the wires twist at the joint's back, where they leave the turning tube. A slip ring's rotor is turned from there |
| How is a brake opened by hand? | There is no lever or screw for it in the papers. It opens by command, without the drive being enabled: 0x2110 = 0, then 0x2111 = 0. EYOU's own program does the same with P01.10 and P01.11. **Nothing is saved in the joint while it is on manual:** it would wake that way at every power-on, on paper with its brake open. Our set-up puts 0x2110 back to 1 and reads it back, but only after that. It needs at least 22 V. Without power EYOU's advice for its own arms is to push the arm with 700 N or more, which may damage the joint | U 73, 88, C 193, E 9 | [a brake opened by hand](#a-brake-opened-by-hand), below |
| Does EYOU stand behind an output that sits on a flat face without a rim? | No. It asks for a rim over at least 3/5 of the register and warns that a badly fitted output may bend for good | U 60 | known and accepted, see [`mechanics.md`](mechanics.md) |
| What does the output bearing take in a knock? | Half its static rating: safety factor 2 "during vibrations and impacts" | U 69 | `sim/dynamics.py` already uses it |

## Where the papers disagree

The controller sets and reads back each of these, so that it does not matter which paper is right.

| Setting | User manual | Communication manual | We set |
|---|---|---|---|
| Safe stop, 0x253B | ships as 0, off (U 88). Knows a mode 4, fault and a stop with a ramp (U 89, 90), though its own table ends at 3. Forbids 0 in normal operation (U 91) | ships as 1, on; 0 to 3 exist (C 222) | 0, off: no wire runs to its two sockets ([`safety.md`](safety.md)). Whether a joint drives so for good is for the bench ([`todo.md`](todo.md)) |
| What a joint does when it stops, 0x2103 | ships as 3: slow down, then brake; only 0 and 3 exist (U 115) | ships as 0: coast; 0 to 5 exist (C 191) | 3 |
| What it does on a fault, 0x605E | slows down, then brakes (U 115) | 0 lets the motor turn freely, and no value as shipped is given (C 241); the EDS file says 0 | 1: slow down |
| What it does when it is switched off, 0x605C, or shut down, 0x605B | - | 0x605C ships as 0: the power is cut at once (C 240). Its own figure 4-2 shows it slowing down (C 48), and the EDS file says 1 for both | 1: slow down |

**All of these have a say in how a joint stops.** With one of them left as shipped it may let go on a fault, and the arm falls until the brakes bite. None of the last three is kept with the power off, so the controller sets them at each start, and with them how hard to slow down (0x6084, 0x6085, 0x2107). All the settings and their values: `python arm/buses.py settings`.

The defaults in the EDS file prove nothing here: it says 0 nearly everywhere, also where both manuals say otherwise.

## What a joint keeps with its zero

0x2130 keeps everything the joint is set to at that moment, not only its zero. Whatever that is, the joint wakes with it after each power cut, until somebody sets it up again.

- **It keeps the weak torque limits:** forwards and backwards (0x2409, 0x240A) what a set-up gives it before anybody knows where it stands, for the shoulder 33 N·m each way. So a joint that starts anew without us can do its stops no harm. The working limits come later and go round all the time, and are never what is kept.
- **It keeps the other settings of a set-up** as far as the joint can: listening to CANopen, the loop on the output encoder, how it stops. 0x2408, the ceiling of the torque, stays at the most the joint ever has.
- **How that is made sure:** taking a zero begins with a set-up of its own, which writes these settings and reads them back. Nothing else is said to the joint until it has saved (`Firmware/control/core/control.c`; `python sim/limits_check.py`).
- **It changes nothing for the arm at work:** each set-up writes all of them again.

**The safe stop is not a rated one.** A setting switches it off, though the manual forbids that in normal operation. In mode 4 the joint slows down after the input has opened, which takes current: so there, at least, the joint's program reads the input, and the input does not cut the motor by itself. Whether it does in mode 3 is for the bench. And no paper gives a safety rating (SIL or PL), and the SGS verification names only EN 60204-1 and EN ISO 12100. So the 48 V is cut besides.

## A brake opened by hand

For a joint that has to be turned by hand: a trapped hand, a joint that does not come on any more, an arm to be folded for a repair. On the arm's page, "Open a brake by hand", while the arm stands on its brakes. Tried on the simulated arm (`python sim/brake_check.py`), on no real joint yet.

- **One joint at a time, and only while the button is held.** The page says ten times a second that the finger is down. The control board leaves the brake open for 0.3 s each time it hears that, and no other joint is switched on meanwhile.
- **Shoulder and elbow** open only after a person has said that somebody holds the arm: it falls with them.
- **What shuts it:** the button let go, the page hidden, Stop, the grip or the emergency stop, each within 0.2 s, of which the brake itself takes 0.15. The page or its network gone: 0.7 s.
- **The control board's own program hangs:** then nothing on the line shuts the brake. The grip does, or the emergency stop, 0.6 s after it is let go, as the joint loses its power. So whoever has the page has one of the two in the other hand. When the program starts anew, the first thing it does is to shut all six.
- **A joint that does not say that its brake is shut** is told so again and again, and the page asks for the grip to be let go.
- **Afterwards** the arm is set up anew before it can be switched on, and says so if the joint was turned past its travel.

## An arm to compare with: EYOU's EC05

EYOU sells an arm built from the same six joint sizes as ours: PHU20H twice, PHU17H, and PHU14H three times.

From its [sheet](../Hardware/vendor/manuals/ec-arm-spec-sheet-v1.1.md), page 2: 5 kg at up to 100 mm from the flange, 700 mm reach, 13.3 kg, ±0.03 mm repeatability, 180°/s, 2 m/s at the tool, 350 W on average and 400 at most.
From its [manual](../Hardware/vendor/manuals/ec-arm-manual-v1.1.md), page 39: an 800 W supply at 48 V. Repeating is not being right: no paper says how true it is.

From its [drawing](../Hardware/vendor/drawings/EC-05-700-N.pdf), mm. Ours is [`arm/arm.toml`](../arm/arm.toml):

| | EC05 |
|---|---|
| Shoulder axis above the mounting face | 137.5 |
| J1's axis to the upper arm's middle, sideways | 129.5 |
| Shoulder axis to elbow axis | 320 |
| Upper arm's middle to forearm's middle, sideways | 119 |
| Elbow axis to J5's axis | 283.5 |
| Wrist | J4, J5 and J6 do not meet in one point as ours do: 96.5 sideways, 96.5 on, then 94.5 to the tool face |
| Tubes | upper arm Ø82, forearm Ø70 |
| Housings round the joints | Ø100 (PHU20), Ø90 (PHU17), Ø78 (PHU14): 8 to 10 more than the joint. Each has a cap over the joint's back |
| Base | four M8 on Ø126, two Ø6 pin holes beside them (manual, page 53) |

**What the [model](../Hardware/vendor/models/EC-05-700-N.STEP) does not show:** its two arm tubes are filled solid and there are no cables in it. So wall thickness, weight of the metal and stiffness cannot be taken from it, only the outside shape.

**Why its figures are higher than ours, with the same joints** (sums, both arms through the same program; nothing measured; ours with its boards, the camera at its wrist and its printed skin):

| | EC05 | Ours |
|---|---|---|
| Heaviest load, its weight 100 mm in front of the flange, any pose, no joint over its **rated** torque | about 2 kg | 2.7 kg |
| The same, no joint over its **average load** torque | 3 to 4 kg | 4.3 kg |
| With 5 kg stretched out, its weight at the same place, the shoulder holds, of its rated 50 N·m | 121 % if its housings weighed nothing, about 150 % as it is | 135 % |
| Reach with the tool pointing down | 700 mm | 552 mm |
| Reach with the tool pointing straight out | 698 mm | 643 mm |
| Beyond the shoulder joint, without a load | about 7.3 kg | 8.7 kg |

- **The 5 kg is another way of rating, not a stronger arm.** EYOU gives each joint a rated torque (PHU20: 50 N·m, for 10,000 hours at 20 turns a minute) and an average load torque (61). Its arm goes over both at full stretch.
  We have kept within the first one.
- **Its reach is real,** from longer links and a wrist that adds 96.5 mm when the tool points down. The same joints pay for it: ours with links long enough for 700 mm would carry about 1.5 kg by the rated torque, not 2.7.
- **Its 180°/s are the joints' own limit.** Ours are set lower so that a runaway into a hard stop breaks nothing. At 180°/s the elbow's stop would load its gear to twice what it may take. Its manual names only limits in software.
- **Its housings' weight is an estimate:** what its 13.3 kg leave after the joints and 0.4 kg of cables, spread over the housings' surface. That makes walls of 2.9 mm on average.
