# How true the arm is: tolerances, printing, heat, measuring

The sums behind this page: `python arm/tolerance.py`, `python arm/measuring.py`, `python sim/heat.py`, `python sim/apps/benchy.py <3DBenchy.stl>`. All of them rest on
EYOU's published figures; no joint has been measured yet.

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
| Place of every screw pattern and pin hole, measured from the seat it belongs to | every joint seat, the forearm's end wall | within Ø0.2 of true | screws go in: M3 has 0.2 mm of room round it |
| Fit of each pocket and rim that centres a joint | six pockets, one rim | H7; H9 for J6's | the joint centres and still slides in |
| Flatness of each face an output sits on | six faces, all milled | 0.03 mm. EYOU asks 0.01 for PHU joints, which takes grinding. At the tool the two differ by 0.03 mm at worst (`python arm/tolerance.py`) | the output bearing is loaded evenly |
| **A part's two seats square or parallel to each other** | every part that sits on one joint and holds the next | within 0.05 mm over the seat | worth the most of all: without it the error at the tool doubles |
| The hole the centring plug sits in | the upper arm at the shoulder joint, the forearm at the elbow, the wrist's three parts | H8, and the screw pattern is placed from it. The plug itself: 0.02 to 0.05 mm under each bore | the plug is all that centres these parts |
| The shoulder's pair of stops | shoulder bracket: the two M8 threads from the front, measured from the joint's pocket behind. Upper arm: the four stop faces of the two keys, measured from the hole for the centring plug | threads within Ø0.1; faces ±0.05 | both rings have to be met within 0.5 mm of each other. Of that the metal takes up to 0.25 mm this way, and 0.45 with ±0.1 everywhere |
| Holes a pin slides in | the zero pin's round hole in the part that holds each joint, and the two reference holes in the base plate (needle rollers, a hair under size) | H7 | a pin finds the same place each time and still goes in by hand |
| The zero pin's slot | the part on each joint's output | 4.00 to 4.03 wide, 5 long, pointing at the axis | its two sides set the zero; along it the pin is free, so the part may sit a few tenths off centre |
| The tongue on the forearm's end wall, and the slot between the fork's sides | end wall 43.8 wide, fork 44.0 | ±0.05 each | 0.1 mm of air on each side: it goes in by hand and carries the wrist while it is screwed on |
| The four posts one length, and the four grooves they stand in one depth | posts as a set; the top plate's groove floors, in one clamping | within 0.05 of each other, the posts and the floors each | the base joint stands upright. 0.05 leans it by up to 0.06 mm in 100, posts and floors at their worst together by 0.11: a fixed error, which the measuring finds |
| The tool mount's heights | tool flange: wall 5.6 thick, posts 4.8 long, roller pockets 3.5 deep and 15.9 wide. Lock ring: the heads' seats 0.2 deep. Tool plate: how deep the balls sit | ±0.05; the ring's thickness ±0.10, both measured after its hard skin is made | the springs have half a millimetre between flat and loose, and a shoulder screw may be 0.25 longer than its name |
| The tool mount's places | the posts and ways in the flange, the slots in the ring, the ball holes and M4 in the tool plate | within Ø0.1 | each has 0.3 to 0.75 mm of air, and all three have to fit at once |
| The lock ring on its hub, and what sets its switch | the ring's bore, after its hard skin is made; the flange's hub; the first two rests and the ring's lever ends | bore 53.20 to 53.30; hub 53.0 +0 / -0.05; rests and lever ends ±0.15 | the ring must never bind. More air makes the switch speak later: up to 53.35 it still says "shut" only with the heads in their seats (`python CAD/tool_mount.py`) |
| A tool's place in its holder | the holder's recess Ø81.6; the tool plate's lobes, which end on Ø81.0; the four studs from the recess's middle | recess +0 / -0.1; lobes ±0.1; studs within Ø0.4 | wider, a knocked tool creeps further than the mount can take up. The studs have 2 mm of air to the lever ends |

- **Where two pins go into two holes, one hole is a short slot,** 1 mm longer along the line between the two. Two tight pins in two tight holes may refuse.
- **Clearance holes are the wide standard size** where the wall allows it.
- **Our boards need 1.5 mm to the printed skin.** A printed part is good to 0.3 mm.

## Heat

- **One fan from the start, on the shoulder's motor.** EYOU allows a housing 60 degrees over the air round it. Holding 2 kg stretched out for good, that motor is the one that comes near it:

  | Shoulder's motor over the room, expected | Bare | Under the skin | Under the skin, with its fan |
  |---|---|---|---|
  | The load on the flange | 46 | 55 | 38 |
  | The same load in the gripper, further out | 55 | **66, too warm** | 46 |

- **With every assumption unkind** it passes 60 even with the fan, at 74 and 91, and the elbow's reaches 64 and 67 under a skin. At work both hold much less: in the working pose the shoulder's comes to 28 bare. A long hold can still be handed to the brakes; the fan does not count on that.
- **The other sections keep a fan's place in the skin, without a fan,** until a board's sensor asks for one.
- **Heat spoils a print more than it endangers a joint.** A 300 mm bar grows 0.007 mm for each degree. With a temperature sensor on each bar the controller corrects the two lengths.
  Without it, the arm stands enabled for two hours before a print that has to be true.
- **Printed parts at the wrist are of the ABS family, not PLA.** Over a 100 °C plate the tool flange may pass 80 °C.

## Measuring the arm: parked, one decision open

A steel ball on the arm touches three steel balls on a plate, about 200 times. Each touch closes a circuit, the six angles are read, and a fit finds the one arm that explains them all.
The sum leaves hundredths of a millimetre; small arms that others measured this way ended at 0.2 to 0.3 mm. **Plan with 0.1.** The arm's own metal needs nothing for it.

- **To make:** a ball plate (aluminium, about 280 × 250 × 10 mm, three posts with a Ø10 bearing ball each) and a stick with a ball on a tool plate. Tongue and feet of the plate are plastic,
  so that only a touch joins it to earth.
- **A calliper across two balls** sets the scale. Nothing else shows when the scale is wrong.
- **Forty touches are kept out of the fit.** If they miss by 0.015 mm the arm is good; over 0.03 mm something is wrong that the sum does not know.
- **Each tool touches one ball** to find its tip. A dozen touches after a crash show whether anything moved. All of it again when a bar, a wrist part or a joint has been off.
