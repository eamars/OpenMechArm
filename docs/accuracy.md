# How true the arm is: tolerances, printing, heat, measuring

The sums behind this page: `python arm/tolerance.py`, `python sim/heat.py`, and for the measuring [its study](developments_plans/ADR-018-v3/measuring/README.md). The boat's figures, its hour and a half among them, were summed along v1's path for it, and are not summed again: the script is in v1's commit,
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
| Place of every screw pattern and pin hole, measured from the seat it belongs to | every joint seat, the forearm's end wall; the tool plate's four M6, four plain holes Ø3.4 and five M3, all as one pattern, from its bore; the probe foot's four holes, to each other; the base plate's 54 M3 and two reference holes, all as one pattern, from its bore Ø40 | within Ø0.2 of true; a joint's two zero pin holes, the round one and the slot, within Ø0.1 | screws go in: M3 has 0.2 mm of room round it, a bought tool's M6 0.3. The pin holes set the first zeros, and every part that has one is in the class ±0.05 anyway |
| Fit of each pocket and rim that centres a joint | six pockets, one rim | +0.1 / 0 | the joint goes in and sits near the middle. EYOU grinds its rings never over their name. A joint may then sit 0.07 mm aside: a fixed error, which the measuring finds. Pocket and rim carry nothing, the clamped faces do |
| Flatness of each face an output sits on | six faces, all milled | 0.03 mm. EYOU asks 0.01 for PHU joints, which takes grinding. At the tool the two differ by 0.03 mm at worst (`python arm/tolerance.py`) | the output bearing is loaded evenly |
| **A part's two seats square or parallel to each other** | every part that sits on one joint and holds the next, or the tool | within 0.1 mm over the seat | worth the most of all: with the general class instead, the tool of the usual arm stands 1.8 mm off its place, not 0.8. Quite true seats would gain 0.01 mm once the arm is measured |
| **How far apart a part's two seats are** | the same parts: the lengths from the seat on one joint to the seat of the next, along and across | ±0.1 mm | the general class allows 0.3 to 0.5. Then an arm that is not measured yet may miss a tool's holder, and the measuring takes twice the touches |
| The hole the centring pin goes through | the upper arm at the shoulder joint, the forearm at the elbow, the wrist's three parts | Ø13.0 and Ø10.8, each +0.1 / 0, and the screw pattern is placed from it. The pins: Ø12.97 and Ø10.77 | the pin is all that centres these parts, and it carries nothing. EYOU's drawing gives the PHU14's bore as Ø10.8 +0.1 / 0, so at J4, J5 and J6 a part sits 0.13 mm aside at the most: a fixed error, which the measuring finds. For the PHU17's and the PHU20's bore it names no tolerance: there the largest of three pins that goes in is taken |
| The shoulder's pair of stops | shoulder bracket: the two M8 threads from the front, measured from the joint's pocket behind. Upper arm: the four stop faces of the two keys, measured from the hole for the centring pin | threads within Ø0.1; faces ±0.05 | both rings have to be met within 0.5 mm of each other. Of that the metal takes up to 0.25 mm this way, and 0.45 with ±0.1 everywhere |
| Holes a pin slides in | the zero pin's round hole in the part that holds each joint, and the two reference holes in the base plate (needle rollers, a hair under size) | the pin holes 4.00 to 4.10; in the 30 mm of the upper arm over the last 8 only, before that Ø4.5. The two reference holes Ø4 +0.2 / 0 | a zero pin gives a joint its first zero, good enough to fetch the touch probe, which sets it fine. A long hole that is not quite straight would pinch the pin. Nothing uses the two reference holes yet |
| The zero pin's slot | the part on each joint's output | 4.00 to 4.10 wide, 5 long, pointing at the axis | its two sides set the first zero. By the pin's play it may be off by 0.12° at J1 to 0.21° at J6 at the most, by 0.02 to 0.03° as a rule. Where the two holes stand comes on top: with all of their 0.05 mm used up it is 0.24° to 0.40°. Along it the pin is free, so the part may sit a few tenths off centre |
| The tongue on the forearm's end wall, and the slot between the fork's sides | end wall 43.6 wide, fork 44.0 | ±0.05 each; the tongue's middle within 0.1 of the middle of the screws round it | 0.2 mm of air on each side, as much as the wall's screws have in their holes: it goes in by hand and carries the wrist while it is screwed on. With less, it could hold the wall where a screw binds |
| The four posts one length, and the four grooves they stand in one depth | posts as a set; the top plate's groove floors, in one clamping, and the grooves' width | posts within 0.05 of each other; the four floors in one plane, parallel to the floor of the joint's pocket within 0.05; grooves 22.4 +0.2 / 0 | the base joint stands upright. 0.05 leans it by up to 0.06 mm in 100, posts and floors at their worst together by 0.11: a fixed error, which the measuring finds |
| The posts' ends, and the length of the tool holders' posts | the base's posts and the touch probe's: each end to the post's own axis; the two posts under the probe's plate | the base's square within 0.05 over the end, the probe's within 0.1; the two alike within 0.2 | an end that slants is pulled flat by its screw and leans the post. At 0.05 a base post stands on one edge, and then the arm gives more under load, which no measuring finds. The probe's two only have to stand where a new arm looks for them: 0.1 costs it 0.01 mm. The posts of the holders on the bench are bought, ±0.2 in length and with no word on their ends: the probe finds those holders where they stand |
| The tool mount's heights | tool flange, all from its front: the wall 5.2 thick, the pads' pockets' floor 2.8 under it, roller pockets 3.5 deep and 15.9 wide. Lock ring, all from its front: 5.0 thick, its grooves 1.2 deep, its three ramps from end to end; its back, which stays as the plate is supplied. Pads: 3.2 thick at the middle. Tool plate: how deep the balls sit, counted from the plane through the three places where its shoulder screws stand, the plate lying free | ±0.05, the ring's with its coat on; its back flat within 0.1, lying free | one lock in 1,000 then shuts outside the angles that J6 takes for shut, and gets another washer. With ±0.1 it is one in 30. A ring bowed by 0.1 loads one screw head more than the others and does no harm; bowed by 0.2, one lock in 75 would hold its tool too weakly |
| The tool mount's places | the ways, the pads' pockets and the threads in these in the flange; the ring's keyholes and grooves as one pattern; in the tool plate the places of the three balls, taken with a ball laid in, and of the M4, the six as one pattern, square to its back | within Ø0.2; the balls and the M4 within Ø0.1 | each has 0.3 to 0.75 mm of air, and all three have to fit at once. Nothing else in the tool plate is measured from them |
| The lock's pads in their pockets | tool flange: the three pockets in its back. Pads: both sides | pockets 8.1 +0.1 / 0, corners R2.1; pads 8.0 +0 / -0.1, corners R2.2 | a pad goes in by hand, and its screw and the ring's pull hold it. At the loosest it lies 0.15 mm aside, still clear of the ridge that a flat cutter leaves along each side of the ring's grooves |
| The tool plate's other sizes | the bore that centres a bought tool; the balls' holes; the ledge for the pad board; the back, which stays as the plate is supplied | bore Ø31.5 +0.1 / 0; holes Ø8.2 +0.1 / 0; ledge Ø40 +0.2 / 0; back flat within 0.1, lying free | a collar, a ball and the board go in for certain. None of them places anything exactly: a tool is measured once it is on its plate, a ball sits in the cone under its hole, and a pin may miss its pad's middle by 1 mm |
| The lock ring on its hub, and what stops it | the ring's bore; the flange's hub; the flange's stop, and the ring's lever ends | bore 53.4 ±0.1, hub 53.0 ±0.1; stop and lever ends ±0.15 | the ring must never bind. The switch is set from stop and lever, and has two degrees to spare on either side |
| Surface | every face a joint sits on; every pocket and rim that centres a joint, but not J6's in wrist bracket 2; the lock ring's ramps and its back | Ra 1.6; Ra 3.2 on every other cut face | these carry a joint, or they slide. J6's pocket lies 94 mm down beside a plate, and its wall carries nothing: marks on it do no harm |
| A tool's place in its holder | the holder's recess Ø82.2, with its tape in it 81.6; the tool plate's lobes, which end on Ø81.0; the four studs from the recess's middle | recess +0 / -0.1; lobes ±0.1; studs within Ø0.4 | wider, a knocked tool creeps further than the mount can take up. The studs have 1.25 mm of air to the lever ends |

- **Where two pins go into two holes, one hole is a short slot,** 1 mm longer along the line between the two. Two tight pins in two tight holes may refuse.
- **Clearance holes are the wide standard size** where the wall allows it.
- **Our boards need 1.5 mm to the printed skin.** A printed part is good to 0.3 mm.

- **The sums below take a joint's two pin holes as standing right.** Their drawings allow each 0.05 mm. Used up, an arm that has not measured itself is 1.0 mm off its place as a rule, 1.6 at worst, not 0.8 and 1.3 (`python arm/tolerance.py`). Cut in one clamping with the seat, a hole stands within some 0.03 mm.
- **With every size at its worst at once the arm still goes together and turns:** `python CAD/edges.py`, by sum and with arms put together wrong from the solids, and [what it found](developments_plans/ADR-018-v3/edges/README.md).
- **A size asked finer than ±0.10 has its reason in the table,** or in the notes for the drawings in [`mechanics.md`](mechanics.md#notes-for-the-shop-drawings). A shop puts a whole part into the class of its tightest size, so no part asks for the dearest one, ±0.02. How flat a face is does not count for the class ([which sizes, and what each does](developments_plans/ADR-018-v3/tight-sizes/README.md)).

## Heat

**All of it is reckoned, nothing measured** (`python sim/heat.py`, five minutes), for a room of 25 °C. In brackets how much warmer it may turn out: each assumption taken at its bad end, one at a time, and the differences added as squares. A warmer room adds its degrees.

- **One fan, at the shoulder.** Under the printed skin the heat stays in. The aim for our boards is 70 °C at most; their weakest parts stand 85. The fan runs once a sensor reads 45. A warm board does not stop the arm: the page shows what each sensor reads ([why](dfmea.md#what-comes-out)). The shoulder's two sit in the air behind the motor and on the bracket, not on the board: at work with 2 kg, where the board comes to 65, they would read 41 and 56. A joint's housing may be 60 degrees over the air round it (EYOU).

  | | No fan | As fitted, one at the shoulder |
  |---|---|---|
  | **Shoulder's motor,** degrees over the room: 2 kg held stretched out for good | 41 (+14) | 30 (+9) |
  | at work with 2 kg | 43 (+14) | 32 (+10) |
  | **Boards while printing,** °C: shoulder | 78 (+11) | 64 (+10) |
  | upper arm | 67 (+10) | 66 (+10) |
  | forearm | 70 (+8) | 69 (+8) |
  | base | 63 (+9) | 61 (+8) |
  | **Boards while 2 kg are held** in the gripper, stretched out for good, °C: shoulder | 77 (+12) | 64 (+10) |
  | upper arm | 67 (+11) | 66 (+11) |
  | forearm | 64 (+8) | 63 (+8) |
  | base | 64 (+9) | 62 (+9) |

- **The light boards** come to 64 to 76 °C while printing, the forearm's warmest, over a hot plate. Nothing on them stops the arm.
- **The gears' friction is in the sum,** 23 N·m at a PHU20, 13.8 at the PHU17, 4.4 at a PHU14: [assumed](developments_plans/ADR-006-shoulder_motor/under-load/README.md#friction) until a joint has shown it, and not in the brackets. With 32 at a PHU20, the most that is published for a unit of that size, and the others in proportion, the boards come 1 to 3 degrees warmer at work, the forearm's to 70 °C.
- **A long stretched hold ends with a small step down,** 0.1° at the shoulder and at the elbow. Friction then carries a part of the arm, and the shoulder's motor gives at most 35 N·m. [That is simulated](developments_plans/ADR-006-shoulder_motor/under-load/README.md#with-the-brake-open); the first arm shows it. Without the step the shoulder's board would come to 68 to 78 °C.
  If the elbow did not step down too, the upper arm's board would come to 70 to 71 °C, not 66.
- **Least certain: what the motors lose in their windings while they hold.** EYOU gives no figure. It is reckoned from the rating of the motor inside each joint, at an assumed efficiency of 85 %: 16 W for a PHU20 at 50 N·m, 10 to 23 for 90 to 80 %.
  A second way gives less: EYOU's CE paper has 6.6 A in the PHU20 for every gear ratio, so at the motor's own rating; with 0.1 to 0.2 ohm a phase (assumed) that makes 4 to 9 W at 50 N·m. So the sum is more likely too warm than too cool here. The first joint
  on the bench tells its winding's resistance itself (0x2013). And a motor that stands still may heat one of its three windings twice as much as the others: the housing stays as given here, the winding's warmest spot is warmer.
- **How far the check goes:** a second reader found faults in the first version of this sum and made one of their own, which came within 4 degrees, both without friction. Both use the same formula for rising air and the same watts for the boards.
- **Heat spoils a print more than it endangers a joint.** A 300 mm bar grows 0.007 mm for each degree. With a temperature sensor on each bar the controller corrects the two lengths.
  Without it, the arm stands enabled for two hours before a print that has to be true.
- **Printed parts at the wrist are of the ABS family, not PLA.** Over a 100 °C plate the tool flange comes to about 73 °C, somewhere between 62 and 85. Without a hot plate it comes to some 50 °C, with the gripper to 63.
- **The hotend decides that figure, so it has a limit: at most 1 W up its mount into the tool plate.** The drawn tool's two prints pass 0.4 to 0.6 W, 0.7 at most ([the hotend's page](developments_plans/ADR-007-hotend_feed/README.md)). The sum takes 1 W for it, 2 at the unkind end, as warm air from the plate also reaches the tool plate past the mount. So the lock's switch, allowed 85, stays within what it may. With 3 W, the guess for the mock-up before it, the flange would come to 82 °C, at worst 94.

## Measuring the arm: once, with the touch probe

The arm takes its own touch probe and touches the top of the base plate and the posts of the two tool holders on the bench, 140 times in 18 minutes. A fit finds the one arm that explains the touches, and from then on every job goes by that. **Nothing is made for it.**

| By sum, over the printing plate | Usual arm | Worst in twenty |
|---|---|---|
| Not measured, the zeros set by their pins | 0.34 mm | 0.65 |
| Measured | 0.06 mm | 0.11 |

Small arms that others measured ended at 0.2 to 0.3 mm. **Plan with 0.1.** One arm in ten stays over that, up to 0.16, so [the printing plate is to be touched before a print](todo.md).

The program is built and passes in the simulator, on arms that are made wrong (`python sim/measure_check.py`). What is left is the real arm: no joint and no probe has been measured yet. How it was reckoned, and what it rests on: [the study](developments_plans/ADR-018-v3/measuring/README.md).

- **It rests on the two seats of each part being within 0.1 mm,** in distance and in angle, as asked above.
- **Forty of the touches are kept out of the fit.** If they miss by 0.03 mm at most as a rule, the arm is good; one alone may miss by 0.05. Over that, something is wrong that the sum does not know.
- **What it never sees: how J6 leans.** That leaves the tool leaning by about 0.1°, which does no harm.
- **Each tool's tip is found with that tool,** as before.
- **All of it again** when a bar, a wrist part or a joint has been off.
