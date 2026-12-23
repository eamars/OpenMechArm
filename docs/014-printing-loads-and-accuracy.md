# 014: A whole boat in curved layers. What printing asks of the arm: loads, lost motion, give and stress

- Status: **worked out and reviewed 2026-12-23**, on the drawn parts and the joint maker's published figures. No real joint and no printed
  part was needed. The owner asked for an animation of a non-planar print, and for the loads, the backlash and the high-stress points, to
  decide with confidence.
- **Closes when** the first real joint has run on the bench, its measured lost motion and gear stiffness have replaced the maker's figures
  (`BACKLASH` in `sim/apps/benchy.py`, `stiffness` in `arm/joints.toml`), and `python sim/apps/benchy.py <3DBenchy.stl>` has been run again.
  That bench check is a line in [`009`](009-next-steps.md), under "Later".
- Looked at: a complete 3DBenchy, 239 layers, every point of its path: reach, time, joint loads, bearing loads, lost motion, sag, give and
  vibration at the nozzle, and where each metal part and each screwed joint is loaded most.

## 1. The answer

**The arm as drawn can print the boat. Strength has wide margins. Accuracy hangs on one setting of the joints. Stiffness sets the speed.**

| Question | Answer | How much room |
|---|---|---|
| Does it reach? | every one of 72,791 points, inside the joint limits; every 25th tested, nothing touches (the boat itself is not in that test) | the joints use 17° to 70° of their travel |
| Do the joints carry it? | the shoulder holds 15.7 N·m of its rated 50 | 31 % of rated at the worst joint; 16 % of peak when moving |
| Do the bearings carry it? | base joint 16.3 of 141 N·m of tilt | × 9 at the worst, × 31 and more elsewhere |
| Does the metal carry it? | about 10 MPa at the most while printing; 6061-T6 yields at 275 | × 27. Even at the joints' own limits: × 3.8 at the worst spot (§5) |
| How far off can the nozzle be? | **0.09 mm as a rule, 0.23 mm at the worst, if the joints close their position loop on the output encoder.** As EYOU ships them, on the motor's encoder: 0.14 and 0.29 mm (§3) | a quarter to somewhat over half of the 0.4 mm nozzle; as shipped a third to three quarters |
| How fast? | **92 minutes** for the boat in curved layers; 22 minutes in flat ones (§4) | set by how hard the arm may be shaken, not by the motors |

Four things to take from it:

1. **Nothing here argues against the joints or the parts as drawn.** Strength is not close anywhere. The weakest place in a crash is a screwed
   joint slipping, at about 1.3 times the knock the joint itself is allowed to take, less if its screws run dry (§5). So a crash hurts a joint
   before it bends metal.
2. **One thing becomes a condition of the joint order: the position loop closed on the output encoder, on all six joints.** EYOU ships the
   joints with the loop on the motor's encoder; the other is a setting (manual 5.8, object 0x221A = 2). Whether the small wrist joint's
   firmware has it is question 1 of [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md), and the encoders' own accuracy is
   question 4. The message has not been sent yet. Without that loop the arm prints, but the layer height wanders by more than half a layer.
3. **Stiffness is what this arm has least of,** as [`009`](009-next-steps.md) already says. At the nozzle, 10 N moves it 0.24 mm. That is why the
   arm may only be sped up at about 1 m/s², where an ordinary printer takes several. Bigger shoulder joints would raise the slowest vibration
   of the loaded arm from 19.3 to 20.8 Hz (`python sim/dynamics.py stiff`): not worth their weight.
4. **Curved layers cost four times the time of flat ones,** because the wrist has to swing the nozzle to stay square to the layer. Letting only
   the three wrist joints speed up twice as hard brings 92 minutes to 66, for less added shake than doubling all six (§4). That is a setting in
   the motion software, not a change to the arm.

## 2. The print

![The arm part way through the boat: the whole arm, and the nozzle close up](014/benchy-print-layer.png)

The animation: [`014/benchy-print.webp`](014/benchy-print.webp) (the whole boat speeded up, then layers 61 to 63 step by step), and the same,
smaller, as [`014/benchy-print.gif`](014/benchy-print.gif). It was recorded in Fusion from the drawn parts: the arm as seven rigid links with
every joint, cover, screw and the hotend, moved through the joint angles the path asks for. The Fusion document is "OpenMechArm print animation",
beside the assembly.

![Three layers step by step: the nozzle leans to stay square to the bent layer](014/benchy-print-slow.png)

| | |
|---|---|
| The boat | 3DBenchy, 60 × 31 × 48 mm, in the middle of the hot plate, 320 mm in front of the base |
| Layers | 239 of 0.2 mm. Flat for the first 2 mm, then bending into a wave: 3 mm from crest to trough along the boat, 2 mm across it |
| The nozzle | square to the layer, so it leans up to 24° |
| The path | one wall, every loop, no infill: 35.9 m of plastic, 7.8 m of hops, 72,791 points 0.6 mm apart |
| The tool | the hotend of [`sim/apps/printer.toml`](../sim/apps/printer.toml), 0.45 kg, its nozzle 70° off the flange's axis. The wrist camera is off, as for every leaning print ([`README`](../README.md)) |

**It is a plain path to see the arm on, not a slicer.** Nothing is tuned: loops are taken in the order they are found, there is no infill, no
support, and the boat itself is not in the collision check (the arm, the hotend, the hot plate and its stand are).

To run it again: `python sim/apps/benchy.py <3DBenchy.stl> path.npz` prints the figures of §1, §3 and §4 and of the joints' table in §5
(three minutes); `--waves=0` and `--waves=0.5` give the flat and the half-wave boat. The animation is made by the three small programs in
[`sim/apps/film/`](../sim/apps/film/); each says at its top how.

## 3. How far off can the nozzle be?

Each joint has two encoders: one on the motor, and one on the output that counts 2.5 arc seconds. **Which of them the position loop closes on
decides what the drive can take out.** As shipped it is the motor's. Closed on the output's ("full closed loop" in the manual, 5.8), the drive
sees what the gear does and corrects it.

| Where it comes from | At the nozzle | Loop on the output encoder | Loop on the motor's, as shipped |
|---|---|---|---|
| Sag through the gears, under the arm's own weight | 0.16 to 0.24 mm down; it changes by 0.085 mm across the boat | seen and taken out | **stays:** the layer height wanders by 0.085 mm |
| Lost motion when a joint turns back, 20 arc seconds (EYOU's limit) | J1 0.034, J2 0.035, J3 0.036, J4 0.016, J5 0.016, J6 0.005 mm: 0.135 mm if all six fall the same way, 0.063 as a rule | seen, but only after it has happened: a short step at each turn-back, until the drive has taken it up | **stays** as a steady error that changes side with the direction |
| The gears' own turning error | not published by EYOU | seen and taken out | stays |
| The output encoders' own error | **not known.** Each 10 arc seconds at a big joint is 0.018 mm | stays: the nozzle is as true as these encoders | does not count |
| One count of the output encoders, all six | 0.017 mm | the finest step the arm can make | does not count |
| Sag through bearings and metal | 0.07 to 0.10 mm down, up to 0.05 sideways | no encoder sees it. The steady part shifts the whole boat and is gone once the plate is probed with the nozzle. What changes across the boat stays: **0.030 mm in height, 0.022 sideways** | the same |
| Give when the arm is sped up, at the 180 °/s² assumed | **0.04 mm**, ringing at 26 Hz | ripple after sharp corners, about 1.5 mm long at 38 mm/s. The gears' half is seen by the output encoder; whether the drive is quick enough to act on it is not known | the same ripple |
| Warming up | 0.007 mm for each degree, on each 300 mm bar | a slow drift over minutes. Worked out in [`017`](017-heat.md) §6: the two bars grow 0.13 and 0.16 mm over this print | the same |

Each joint turns back 4,200 to 5,100 times in this print.

**Added up**, for the errors that change within one print (`benchy.py` prints both lines):

| | As a rule | At the worst | Not in the sum |
|---|---|---|---|
| **Loop on the output encoders** | **0.09 mm** | **0.23 mm** | the encoders' own error |
| Loop on the motors' encoders, as shipped | 0.14 mm | 0.29 mm | the gears' turning error |

"As a rule" takes the errors as independent; "at the worst" lets every one fall the same way.

**In height alone** it is somewhat less, because J1, a quarter of the lost motion, turns about an upright axis and moves the nozzle sideways
only, and speeding up shakes the nozzle mostly sideways too. By the same sum without those two: 0.07 mm as a rule and 0.16 at the worst with
the output loop, 0.13 and 0.22 as shipped, of a 0.2 mm layer.
That is why the output loop is a condition: as shipped the layer height is off by more than half a layer as a rule.

**A hopeful case, not counted on.** EYOU measures its backlash between ±3 % of rated torque. If a joint that gravity loads harder than that
stayed pressed to one side of its gear, it would have nothing to take up when it turns back. That holds on this path for J2, J3 and J5 all
the time and for J4 on 88 % of it, and would leave 0.055 mm in place of 0.135. But the manual calls the figure a loss by friction inside the
gear, and friction follows the direction of turning, not the load. So the sums above count all six. A joint on the bench settles it.

**What does not matter much for printing: how exactly the arm knows where it is.** A zero that is off by 0.01° at one of the big joints puts
the nozzle 0.06 mm away, but it puts the whole boat there: over the boat's 60 mm it bends the shape by 0.01 mm. Zero errors and link lengths
shift and tilt the print as a whole, and probing the plate takes the tilt out.

## 4. Stiffness sets the speed

A 10 N push on the nozzle, in the pose of the print, moves it 0.24 mm along the arm, 0.21 mm sideways and 0.13 mm in height. About half of that
is the joints' gears, the rest bearings and metal. Along the softest way of all, at a slant between those, it is 37 N/mm. The slowest
vibrations are 26 to 29 Hz and 30 to 32 Hz, rising as the print grows.

(Two other figures of this project are for other cases. The limit of 0.165 mm in [`009`](009-next-steps.md) is for the tool's face in the
working pose, and still holds: 0.153 mm. The 19 Hz of §1 is the arm with 2 kg on its flange. The nozzle stands off the flange on the hotend,
a longer lever, the print's pose is a softer one, and the hotend weighs 0.45 kg.)

From that follows how hard the arm may be sped up. 180 °/s² at a big joint is 1.2 m/s² at the nozzle, 366 mm away. An arm that rings at
26 Hz gives 1.2 m/s² ÷ (2π × 26 Hz)² = 0.04 mm under that. **So the acceleration the sizing assumed is about what the stiffness allows, for a
0.05 mm class print.** The motors are nowhere near it: the hardest-worked one moves at 16 % of its peak torque.

| The same boat | Time | Speed while laying plastic |
|---|---|---|
| at an even 60 mm/s, if nothing had to speed up | 12 min | 60 mm/s |
| **flat layers, nozzle upright** | **22 min** | 31 mm/s |
| waves half as high (leaning up to 13°) | 64 min | 10 mm/s |
| **the waves of this page (up to 24°)** | **92 min** | 7 mm/s, and 38 mm/s in the flat first layers |
| ... the wrist joints alone at twice the acceleration | 66 min | 10 mm/s |
| ... the wrist joints alone at four times | 59 min | 11 mm/s |
| ... all six at twice | 65 min | 10 mm/s |
| ... all six at four times | 47 min | 14 mm/s |

Where the time goes: in the bent layers the nozzle's lean changes all along the path, and J5 and J6 swing to follow it. They are held back by
the acceleration limit (168 and 172 of 180 °/s²), not by their speed (64 and 78 of 120 °/s) and not by torque (4 % of peak).

**The wrist joints can be allowed more than the big ones.** They act on the nozzle through 161, 166 and 52 mm and move little weight; the big
joints act through 350 to 366 mm and move the whole arm. Twice the acceleration at the wrist alone gives 66 minutes, the same as doubling all
six, and adds less shake: by the reviewer's sum of the inertia forces through the same springs, a third more at the worst, where doubling all
six doubles it. Gentler waves and a lean that is smoothed along the path are the other two handles. All three are choices in the path and
motion software, for when the path is tuned.

## 5. Loads and high-stress points

### The joints

| Joint | Holding, printing | of rated | Moving, printing | of peak | Tilt on its bearing, printing | bearing's limit | The same with a 2 kg load at full speed: torque of peak, tilt margin |
|---|---|---|---|---|---|---|---|
| J1 base | 0.0 N·m | 0 % | 0.8 N·m | 1 % | 16.3 N·m | × 9 | 16 %, × 3.0 |
| J2 shoulder | 15.7 | 31 % | 16.2 | 16 % | 1.6 | × 88 | 43 %, × 5.4 |
| J3 elbow | 3.1 | 10 % | 3.1 | 5 % | 2.3 | × 34 | 27 %, × 6.4 |
| J4 | 0.5 | 9 % | 0.5 | 2 % | 1.1 | × 31 | 28 %, × 4.4 |
| J5 | 0.8 | 15 % | 0.8 | 4 % | 0.4 | × 82 | 29 %, × 5.7 |
| J6 | 0.0 | 1 % | 0.0 | 0 % | 0.2 | × 140 | 0 %, × 11.7 |

Printing is light work for this arm. The last column is the arm's heaviest job, from `python sim/dynamics.py loads`: 2 kg at the flange, over
6,000 poses, every joint at full speed and acceleration at once. The most used rating anywhere is the shoulder's holding torque with 2 kg at
full stretch, 65 % of rated ([`README`](../README.md)).

### The metal

![Where each part is stressed most, from the side and from above](014/stress.png)

Each part was loaded with the most its joints are allowed to take from outside: the bearing's tilt limit, or the "momentary" torque EYOU allows
for a knock (`python CAD/fea.py`; the picture is drawn by `docs/014/stress.py`). The work never reaches those. The heaviest job uses at most
34 % of a bearing's tilt limit and 24 % of a momentary torque; printing 12 % and 9 %.

| Part | Stress at the joint's limit | below yield | The sharpest edge there | With 2 kg at full speed, about | Printing, about |
|---|---|---|---|---|---|
| **Wrist bracket 1** | **72 MPa** | **× 3.8** | 166 MPa | 28 MPa | 4 MPa |
| Wrist bracket 2 | 53 MPa | × 5.2 | 116 MPa | 18 MPa | 2 MPa |
| Shoulder bracket | 48 MPa | × 5.7 | 64 MPa | 28 MPa | 10 MPa |
| Forearm | 40 MPa | × 6.9 | 51 MPa | 15 MPa | 2 MPa |
| Upper arm | 37 MPa | × 7.3 | 70 MPa | 16 MPa | 4 MPa |
| Tool flange | 31 MPa | × 8.8 | 52 MPa | 3 MPa | under 1 MPa |

"Stress" is the level that all but the worst 0.05 % of the part's metal stays under. A sharp inside corner has no true value in such a sum, so
the highest single figure is given beside it. **The two right-hand columns are estimates, not runs of their own:** the first column times the
largest tilt share plus the largest torque share of the two joints the part sits between. Those two do not peak in the same pose, so the
true figures are lower.

**The highest-stressed spot of the arm is on wrist bracket 1,** at the edge of the face that is screwed to J4's output, 16 mm off the axis on
J5's side (the mark in the picture). At the limit of J5's bearing it stands at 72 MPa, with 166 MPa at the edge itself. The sum takes that
seat as rigid, which makes its edge look sharper than a screwed face is.

Metal tires under loads that come and go. The handbook figure for 6061-T6, about 95 MPa over 500 million cycles, is for polished test bars; a
clamped edge stands less. By the estimate above that edge sees up to about 64 MPa at the arm's heaviest job and about 9 MPa in printing. So
ordinary work does not tire it. A life spent at the heaviest job might, and repeated crashes to the joint's limit would; the hard stops and
the drives' torque limits keep those rare, and the drawing note that breaks sharp edges ([`012`](012-dfm-review.md) §5) is what this spot wants.

### The screwed joints

These are the smallest margins of the whole arm, all against slipping (`python CAD/loads.py`).

| Screwed joint | A knock from outside, at EYOU's momentary limit | A runaway into the hard stop | The joint's own peak torque | The heaviest job |
|---|---|---|---|---|
| **Shoulder bracket on J1's output, 14 × M3** | **× 1.3** | × 1.7 | × 2.3 | × 15 |
| Upper arm on J2's output, 16 × M3 | × 1.5 | × 2.0 | × 2.7 | × 6 |
| J1's and J2's rings, 12 × M3 each | × 1.5 | × 1.7 | × 2.7 | × 6 |
| Elbow joint, ring and output | × 1.8 | × 1.5 | × 3.6 | × 13 |

**These stand on the screws' pull, and that on thread friction.** The sum takes 3.7 kN for an M3, 75 % of what a class 12.9 screw may carry.
EYOU's 2 N·m gives that if the friction in the thread and under the head is 0.12, the best case. At 0.14, the usual figure for a black screw
as delivered, it is a tenth less and × 1.3 becomes × 1.2; at 0.17, × 1.0. What the friction really is, with glue in the thread and the head
on clean aluminium, is not known here. So read × 1.3 as × 0.9 to × 1.5: enough against everything the arm can do to itself, close against
the hardest knock from outside.

What that means: at work nothing is near slipping. In a crash that takes J1 to the 182 N·m EYOU allows for a moment, the bracket's foot may
turn on the joint. If it ever does, J1's zero is off by the slip and has to be set again; nothing breaks. It is the reason the assembly order
insists on glue, clean faces and the full torque in three rounds ([`013`](013-assembly-review.md)).

## 6. What this rests on

| Taken as given | From | If it is wrong |
|---|---|---|
| The position loop can be closed on the output encoder, on all six | the manual, 5.8, as a setting. For the wrist joint's firmware: **not confirmed, question 1 to EYOU** | the second line of §3's sum: 0.14 mm as a rule, and a layer height that wanders |
| The output encoders are true to a few arc seconds | **not known, question 4 to EYOU.** The manual gives only their grain | 0.018 mm for each 10 arc seconds at a big joint |
| Lost motion at most 20 arc seconds, each joint | EYOU's manual, tables 1-3 and 1-6 | the lost-motion row of §3 grows in step |
| Gear stiffness 23, 13 and 5 kN·m/rad | EYOU's manual | half of the give in §4 moves with it |
| Bearing stiffness | not published by EYOU: Harmonic Drive's figure for bearings of the same size (`arm/joints.toml`), question 10 to EYOU | a tenth of the give |
| The hotend weighs 0.45 kg | [`sim/apps/printer.toml`](../sim/apps/printer.toml) | loads go with it; all are small |
| Acceleration 180 °/s² at every joint | the sizing's assumption (`arm/sizing.py`) | time and give trade against each other as in §4 |
| The push of laying plastic on the nozzle | **not known, left out** | each newton moves the nozzle 0.02 mm |
| Screwed faces do not slip or settle | the margins of §5 | lost motion that no encoder sees |
| The covers are on | the upper arm's stiffness counts the nine cover screws that go through its lid (`CAD/fea.py`) | with the covers off the upper arm is softer: 38 % in twist, 9 % sideways (the reviewer's run) |

Not looked at: the warmth of the joints and what the hot plate does to the wrist above it, and what the drives' control loops do with the
26 Hz vibration. Those need a joint on the bench.

## 7. How sure

- **Worked out on the drawn parts:** reach on every point and touching on every 25th, with the simulator's shapes of the arm, hotend and
  plate; loads and sag with the weights of the drawn parts; stresses by finite elements on the STEP files.
- **Taken from the maker:** every joint figure. None of it is measured here.
- **Estimates, not sums:** the stresses "with 2 kg" and "printing" of §5, the warming figure, and the scatter of the screws' pull.
- **The animation shows the path, not the physics:** the links are moved to the joint angles; nothing in it bends or shakes.
- The same boat was run with flat layers and with waves half as high (§4): it is reached, no joint's load differs from the figures here by more than 1 N·m,
  and the sum of §3 is 0.08 mm as a rule for both, with the output loop.
- **Reviewed 2026-12-23** by an independent agent with its own sums. It checked every figure, and that the timing keeps each joint inside its
  limits. It found that the first version counted on the output loop as if it were shipped, left out the encoders' own error, counted on
  gravity to hide lost motion, and gave the stress estimates as bounds. All of it is in the text above.

## Sources

- `sim/apps/benchy.py`: the path and the figures of §1, §3 and §4. `sim/apps/film/`: the animation. `docs/014/stress.py`: the stress picture.
- `sim/dynamics.py`, `arm/sizing.py`: loads and stiffness of the arm at work. `CAD/fea.py`, `CAD/loads.py`: the metal and the screwed joints.
- EYOU, user manual for the PHU and RHU joint modules, v1.27: tables 1-3 and 1-6 (lost motion, stiffness), the page on backlash (a loss by
  friction, measured braked between ±3 % of rated torque), 3.3.3 (screw class and torque), 5.8 (full closed loop).
- 3DBenchy, the model as shipped with the owner's slicer. It is not in this repository.
