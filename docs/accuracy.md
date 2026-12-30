# How true the arm is: tolerances, printing, heat, measuring

The sums behind this page: `python arm/tolerance.py`, `python arm/measuring.py`, `python sim/heat.py`. The boat's figures, its hour and a half among them, were summed along v1's path for it, and are not summed again: the script is in v1's commit,
`git show bae1334:sim/apps/benchy.py`. All of them rest on EYOU's published figures; no joint has been measured yet.

## What decides it

1. **The position loop has to close on the output encoder** (object 0x221A = 2). EYOU ships the joints with it on the motor's encoder: then sag and play in the gears stay in the
   print. For a 3DBenchy in curved layers the sum gives 0.12 mm at the nozzle as a rule and 0.30 at worst with the loop on the output encoder, 0.22 and 0.42 as shipped. All six joints are of one family now, with one firmware (PHU11 to 40), so what the first one shows holds for all.
2. **Stiffness sets the speed,** not the motors. The arm may only be sped up at about 1 m/s², where a printer takes several. That boat takes about an hour and a half.
3. **The finished arm is measured once.** Machining and EYOU's own tolerances leave the tool about a millimetre off. All of that is fixed for good, so once found it is gone.
4. **Repeating is not being right.** Nobody has shown 0.1 mm on a printing arm of this kind. It is a target until it is measured.

## What the shop drawings must ask

Everything else stays in the general class (ISO 2768-m). That keeps risk and price down.

| Ask | Where | How tight | Why |
|---|---|---|---|
| Place of every screw pattern and pin hole, measured from the seat it belongs to | every joint seat, the forearm's end wall; the tool plate's four M6, four plain holes Ø3.4 and five M3, all as one pattern, from its bore; the probe foot's four holes, to each other; the base plate's 54 M3 and two reference holes, all as one pattern, from its bore Ø40 | within Ø0.2 of true | screws go in: M3 has 0.2 mm of room round it, a bought tool's M6 0.3 |
| Fit of each pocket and rim that centres a joint | six pockets, one rim | H7; H9 for J6's | the joint centres and still slides in |
| Flatness of each face an output sits on | six faces, all milled | 0.03 mm. EYOU asks 0.01 for PHU joints, which takes grinding. At the tool the two differ by 0.03 mm at worst (`python arm/tolerance.py`) | the output bearing is loaded evenly |
| **A part's two seats square or parallel to each other** | every part that sits on one joint and holds the next | within 0.05 mm over the seat | worth the most of all: without it the error at the tool doubles |
| The hole the centring plug sits in | the upper arm at the shoulder joint, the forearm at the elbow, the wrist's three parts | H8, and the screw pattern is placed from it. The plug itself: 0.02 to 0.05 mm under each bore's nominal size | the plug is all that centres these parts. With our hole at its largest it has 0.08 mm of play there. EYOU gives no tolerance for the joints' own bores: if one is narrower, the plug's end is rubbed down with emery cloth; if wider, the part sits a little more off, a fixed error, which the measuring finds |
| The shoulder's pair of stops | shoulder bracket: the two M8 threads from the front, measured from the joint's pocket behind. Upper arm: the four stop faces of the two keys, measured from the hole for the centring plug | threads within Ø0.1; faces ±0.05 | both rings have to be met within 0.5 mm of each other. Of that the metal takes up to 0.25 mm this way, and 0.45 with ±0.1 everywhere |
| Holes a pin slides in | the zero pin's round hole in the part that holds each joint, and the two reference holes in the base plate (needle rollers, a hair under size) | H7. In the 30 mm of the upper arm over the last 8 only, before that Ø4.5 | a pin finds the same place each time and still goes in by hand. A long hole that is not quite straight would pinch it |
| The zero pin's slot | the part on each joint's output | 4.00 to 4.03 wide, 5 long, pointing at the axis | its two sides set the zero; along it the pin is free, so the part may sit a few tenths off centre |
| The tongue on the forearm's end wall, and the slot between the fork's sides | end wall 43.8 wide, fork 44.0 | ±0.05 each; the tongue's middle within 0.1 of the middle of the screws round it | 0.1 mm of air on each side: it goes in by hand and carries the wrist while it is screwed on |
| The four posts one length, and the four grooves they stand in one depth | posts as a set; the top plate's groove floors, in one clamping, and the grooves' width | posts within 0.05 of each other; the four floors in one plane, parallel to the floor of the joint's pocket within 0.05; grooves 22.4 +0.2 / 0 | the base joint stands upright. 0.05 leans it by up to 0.06 mm in 100, posts and floors at their worst together by 0.11: a fixed error, which the measuring finds |
| The posts' ends, and the length of the tool holders' posts | the base's posts, the holders' and the probe's: each end to the post's own axis; the two posts under one holder's plate | square within 0.05 over the end; the two alike within 0.1 | an end that slants is pulled flat by its screw and leans the post. Two posts of one length hold the plate level. All are cut on one lathe against one stop, so neither costs anything |
| The tool mount's heights | tool flange: wall 5.6 thick, posts 4.8 long, roller pockets 3.5 deep and 15.9 wide. Lock ring: the heads' seats 0.2 deep. Tool plate: how deep the balls sit, counted from the plane through the three places where its shoulder screws stand, the plate lying free | ±0.05; the ring's thickness ±0.10, both measured after its hard skin is made | the springs have half a millimetre between flat and loose, and a shoulder screw may be 0.25 longer than its name |
| The tool mount's places | the posts and ways in the flange; the ring's slots, keyholes and seats as one pattern; in the tool plate the places of the three balls, taken with a ball laid in, and of the M4, the six as one pattern, square to its back | within Ø0.1; the slots' ends, which stop the ring, ±0.1 | each has 0.3 to 0.75 mm of air, all three have to fit at once, and a screw's head has to come to rest in its seat. Nothing else in the tool plate is measured from them |
| The tool plate's other sizes | the bore that centres a bought tool; the balls' holes; the ledge for the pad board; the back, which stays as the plate is supplied | bore Ø31.5 +0.1 / 0; holes Ø8.2 +0.1 / 0; ledge Ø40 +0.2 / 0; back flat within 0.1, lying free | a collar, a ball and the board go in for certain. None of them places anything exactly: a tool is measured once it is on its plate, a ball sits in the cone under its hole, and a pin may miss its pad's middle by 1 mm |
| The lock ring on its hub, and what sets its switch | the ring's bore, after its hard skin is made; the flange's hub; the first two rests and the ring's lever ends | bore 53.20 to 53.30; hub 53.0 +0 / -0.05; rests and lever ends ±0.15 | the ring must never bind. More air makes the switch speak later: up to 53.35 it still says "shut" only with the heads in their seats (`python CAD/tool_mount.py`) |
| Surface | bores with a fit, faces where joints and parts meet, the ring's bore, ramps and seats | Ra 1.6; Ra 3.2 on every other cut face | these are measured, or they slide |
| A tool's place in its holder | the holder's recess Ø81.6; the tool plate's lobes, which end on Ø81.0; the four studs from the recess's middle | recess +0 / -0.1; lobes ±0.1; studs within Ø0.4 | wider, a knocked tool creeps further than the mount can take up. The studs have 2 mm of air to the lever ends |

- **Where two pins go into two holes, one hole is a short slot,** 1 mm longer along the line between the two. Two tight pins in two tight holes may refuse.
- **Clearance holes are the wide standard size** where the wall allows it.
- **Our boards need 1.5 mm to the printed skin.** A printed part is good to 0.3 mm.

## Heat

**All of it is reckoned, nothing measured** (`python sim/heat.py`, five minutes), for a room of 25 °C. In brackets how much warmer it may turn out: each assumption taken at its bad end, one at a time, and the differences added as squares. A warmer room adds its degrees.

- **One fan, at the shoulder.** Under the printed skin the heat stays in. The aim for our boards is 70 °C at most; their weakest parts stand 85. The control board stops the arm when a sensor reads 70. The shoulder's two sit in the air behind the motor and on the bracket, not on the board: with 2 kg held for good, where the board comes to 68, they would read 45 and 62, 8 degrees below the stop. A joint's housing may be 60 degrees over the air round it (EYOU).

  | | No fan | As fitted, one at the shoulder |
  |---|---|---|
  | **Shoulder's motor,** degrees over the room, 2 kg held stretched out for good: on the flange | 48 (+16) | 35 (+11) |
  | The same in the gripper, further out | 53 (+18) | 39 (+12) |
  | **Boards while printing,** °C: shoulder | 74 (+11) | 62 (+10) |
  | upper arm | 65 (+11) | 64 (+10) |
  | forearm | 68 (+8) | 68 (+8) |
  | base | 60 (+9) | 58 (+8) |
  | **Boards while 2 kg are held** in the gripper, stretched out for good, °C: shoulder | 84 (+14) | 68 (+11) |
  | upper arm | 71 (+11) | 69 (+11) |
  | forearm | 66 (+8) | 65 (+8) |
  | base | 66 (+9) | 64 (+9) |

- **The light boards** come to 62 to 75 °C, the forearm's warmest, over a hot plate. Nothing on them stops the arm.
- **A long hold belongs to the brakes.** Then the shoulder's motor is 14 degrees over the room, and its board comes to 57 °C.
- **Least certain: what the motors lose in their windings while they hold.** EYOU gives no figure. It is reckoned from the rating of the motor inside each joint, at an assumed efficiency of 85 %: 16 W for a PHU20 at 50 N·m, 10 to 23 for 90 to 80 %.
  A second way gives less: EYOU's CE paper has 6.6 A in the PHU20 for every gear ratio, so at the motor's own rating; with 0.1 to 0.2 ohm a phase (assumed) that makes 4 to 9 W at 50 N·m. So the sum is more likely too warm than too cool here. The first joint
  on the bench tells its winding's resistance itself (0x2013). And a motor that stands still may heat one of its three windings twice as much as the others: the housing stays as given here, the winding's warmest spot is warmer.
- **An older sum said 38 and 46 for the shoulder's motor with its fan.** It was near only because two faults cancelled: it let the metal give its heat straight into the room, where the skin covers three quarters or more of what is open from shoulder to forearm, and it took 40 W for the winding. It knew no boards.
- **How far the check goes:** a second reader found faults in the first version of this sum and made one of their own, which comes within 4 degrees. Both use the same formula for rising air and the same watts for the boards.
- **Heat spoils a print more than it endangers a joint.** A 300 mm bar grows 0.007 mm for each degree. With a temperature sensor on each bar the controller corrects the two lengths.
  Without it, the arm stands enabled for two hours before a print that has to be true.
- **Printed parts at the wrist are of the ABS family, not PLA.** Over a 100 °C plate the tool flange comes to about 71 °C, somewhere between 60 and 83. Without a hot plate it stays under 60.
- **The hotend decides that figure, so it has a limit: at most 1 W up its mount into the tool plate.** The drawn tool's two prints pass 0.4 to 0.6 W, 0.7 at most ([the hotend's page](developments_plans/ADR-007-hotend_feed/README.md)). The sum takes 1 W for it, 2 at the unkind end, as warm air from the plate also reaches the tool plate past the mount. So the lock's switch, allowed 85, stays within what it may. With 3 W, the guess for the mock-up before it, the flange would come to 81 °C, at worst 92.

## Measuring the arm: parked, one decision open

A steel ball on the arm touches three steel balls on a plate, about 200 times. Each touch closes a circuit, the six angles are read, and a fit finds the one arm that explains them all.
The sum leaves hundredths of a millimetre; small arms that others measured this way ended at 0.2 to 0.3 mm. **Plan with 0.1.** The arm's own metal needs nothing for it.

- **To make:** a ball plate (aluminium, about 280 × 250 × 10 mm, three posts with a Ø10 bearing ball each) and a stick with a ball on a tool plate. Tongue and feet of the plate are plastic,
  so that only a touch joins it to earth.
- **A calliper across two balls** sets the scale. Nothing else shows when the scale is wrong.
- **Forty touches are kept out of the fit.** If they miss by 0.015 mm the arm is good; over 0.03 mm something is wrong that the sum does not know.
- **Each tool touches one ball** to find its tip. A dozen touches after a crash show whether anything moved. All of it again when a bar, a wrist part or a joint has been off.
