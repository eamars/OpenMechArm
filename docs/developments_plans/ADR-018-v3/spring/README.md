# A spring at the shoulder that carries a part of the arm's weight, and comes off again

- **Asked:** Can a spring at the shoulder take load off its brake, and be taken off again?
- **Came out:** Yes: a coil spring with a chain leaves the brake 24 N·m at most, not 50. The metal has one M8 thread for it, and nothing else is made ready. It is built only if the shoulder's brake turns out too weak.
- **When:** 2026-12-31
- **Subject:** Joints and stops

**Verdict: it can be made to come off, and the metal needs one thread for it, which is drawn.** The chain's pin sits in a block that one M8 screw holds at the shoulder bracket's rear edge. The spring in its tube sits on the upper arm with three M3 screws, in threads that are there already. With both off, the arm is as it is today. The thread is an M8 in the place of an M3 that holds nothing and was to go anyway.

**What the spring does:** it leaves the brake 24 N·m at most in every pose, instead of 50. When the 48 V die, the stretched arm with 2 kg falls some 50 mm, not up to 190 ([`fall.py`](fall.py)). **What it costs:** a chain under 500 N in the open at the back of the shoulder, a pinch point, a tube along the upper arm's edge, and by estimate 900 to 2,300 CNY and 4 to 8 hours.

**So the metal gets the thread now, and nothing else is made ready.** The spring is built only if the shoulder's brake turns out too weak: both PHU20 slip below 65 N·m as they [try their own brakes](../../ADR-006-shoulder_motor/under-load/README.md#the-joint-tries-its-own-brake) on the bench, or the mark moves when the first arm stands stretched out for an hour with 2 kg (M1 in `docs/dfmea.md`). No part of the arm is made again for it.

**[An independent review](review.md)** came to the same: sound as a machine part, J2 keeps its whole travel, and no arm was found that has a spring as a backup for its brakes. **It found one fault, to be mended before the spring is built.** If the shoulder runs away past its rear limit, the rubber of its stop works from -114 to about -122°. The cheeks of the chain's bearings land on the base's stop ring at -117° and on its metal at -119, before the rubber has done its work. Some 10 mm off one corner of the cheeks should cure it; that is not tried.

![The same three views of the shoulder, with the spring on and with it off](spring.png)

All of it is by sum and in the simulated arm. The parts are plain blocks there, not drawn. Script: [`spring.py`](spring.py).

## Which kind

| | Leaves the brake at most | Off the cosine at most | Size | Verdict |
|---|---|---|---|---|
| No spring | 50 N·m | | | |
| The cosine itself, 29 N·m at level | 21.5 | 0 | | the best that any spring can do |
| **Coil spring in a tube on the upper arm, by a chain to a pin on the bracket** | **23.7** | **2.3** | **Schmid, like DIN 2098: wire 4, 36 across, 250 long, 4.30 N/mm, 650 N at most. 0.20 kg** | **does it** |
| Torsion spring round the shoulder's axis, 34.5 N·m at level | 24.2 | 4.1 | wire about 7.5, 82 across, 50 long, about 0.5 kg. My sum: not looked for in a catalogue | does it, but the joint's wires come out through its middle and would have to pass its coils. It also needs a longer pin, and a cap 50 mm deeper or so |
| Gas spring that pulls, on the same chain | 31.9 | 10.7 | ACE GZ-19-100: 19 across, 182 to 282 long, 350 N at most | no: its pull hardly changes, so it lifts too little at level. Good for 2,000 m by its page, some 10,000 times up and down, and 3.4 % more force for each 10 °C |

- **A strut straight from bracket to upper arm** does not go: to give nothing upright, its line has to cross the shoulder's axis there, through the joint.
- **How the coil spring lifts:** the chain comes out between four small bearings on the upper arm, 70 mm from the axis, and ends on a pin 102 mm from it. The more it is drawn out, the harder the spring pulls; together that is nearly the cosine. The pull is 490 N at level and 80 upright. The spring stays between 135 and 231 mm long, and is solid at 82.
- **Its weight with tube, bearings, chain and pin:** about 0.9 kg, estimated, 130 mm from the axis. That takes back 1 N·m, not counted above. The block is 0.11 kg of aluminium more, on the bracket.

## What holds it

| | The block, with the chain's pin | The tube, with the gate that the chain comes out of |
|---|---|---|
| **Sits** | round the bracket's rear edge, over the ear that is there: a cheek of 10 mm behind the upright, and an arm out to the pin | along the upper arm's upper edge, on three tabs that reach 5 mm thick over its outer face |
| **Leans on metal** | on the rear edge, x -55, z 157 to 188. The chain pulls it against that in every pose | with a lip on the round end, over the shoulder's axis, and with another on the bar's edge at x 185 |
| **Screws** | one M8 x 25 from behind, x -46.0, z 164: 15 mm in metal | three M3 x 10 in the upper row, x 71, 128 and 185. Neither the skin nor a board uses them |
| **Most that pulls on it** | 496 N, up and forwards | the same, down and to the rear; past 75° away from the arm |
| **Before it slips** | **x1.6** with the arm furthest back, x1.7 at level | **x2.1,** with the arm furthest back; x4 at level. x1.6 if only the lip on the round end touches |
| Without the leaning | one screw alone lets it turn | x0.5 |

- **How that is reckoned:** as at the stops, by the whole part moving, not by its first screw; there x1.3 is asked. The M8 is drawn to 12 N·m like every M8 on the arm, as the torque wrench goes no further, and pulls with 7.5 kN. The M3 are of class 8.8, to three quarters of what they stand. Friction 0.15; where a part leans, the metal only pushes and does not rub.
- **Drawn to 25 N·m the M8 would hold x3.3,** but the corner does not stand that, see below.
- **Out of the arm's plane:** the pin stands 25 mm out of the block, the chain runs 50 mm in front of the cheek's seat. That tilts the block with 25 N·m. The screw's pull gives way at 68. The pin, 12 mm of steel, carries 73 N/mm².
- **The block's screw is an M8,** as the bracket has two such threads already, and an M8 x 25 is on the parts list. An M6 would hold a little better, x1.9 at its own 10.5 N·m, and ask for a drill and a tap more.

**Other ways looked at:**

- **A longer ear on the bracket,** the first version: out, as it stays on the arm for good, and the bracket's plate would be 169 mm wide instead of 126.
- **No thread at all at the bracket:** screws through the upright find no room for a head or a nut in front, where the stop's key passes with 1.5 mm. A clamp round the ear would hold, by a rough sum, but sits where the shoulder's shell has its third foot.
- **Four new M3 in the upper arm,** the first version: x1.4.

## Where it finds room

Checked with skin, laid wires, stops, boards, holders and the hot plate. The nearest that anything comes, one joint turned at a time:

| | Air |
|---|---|
| Tube to the rubber of the shoulder's upper stop | 3.4 mm |
| Bearings' cheeks to the pin, as they pass each other upright | 7 mm |
| Tube to the block, the upper arm furthest back | 5.0 mm |
| Block to the key of the shoulder's stop | 2.0 mm, where the bracket itself has 1.5 |
| Block and pin to the base's stop, as the base turns | 11.5 mm |
| Cheeks to the base's skin, the upper arm furthest back | 4.5 mm |
| Chain to the black band round the upper arm, at level | 0.4 mm: the band gives way there |
| Tube to the forearm, over the elbow's whole travel | 5.4 mm |
| Block's screw to the motor | 2.1 mm |
| Tabs to the camera's plug, the elbow's stop screw, the T board's carrier | 2.9, 3.6 and 7.0 mm |

- **T boards, wires, zero pins and magnets are not touched.**
- **All joints at random, poses that the arm can stand in today:** 1 in 100 is lost, bare, with the hotend and with the gripper, 3,000 poses each. It is mostly the wrist's skin that would meet the new parts.

## What the metal has for it

| Part | What | What it changes |
|---|---|---|
| **Shoulder bracket** | **one M8, right through, from behind, at x -46.0, z 164** | stands in the place of an M3 at x -48, z 172, which held nothing. The two stop screws' threads are M8 too, cut from the front, and this one is open on both sides: so no tool and, by my reading, no clamping is added; making has to say so. The plate stays 126 mm wide |
| **Upper arm** | **nothing** | |

- **Round the thread** stay 5.0 mm of metal to the edge and 4.3 to the joint's pocket. In front the bevel takes some of it: 4.0 where the screw ends, 2.0 at the hole's mouth, where no screw reaches.
- **That corner by finite elements** (`python docs/developments_plans/ADR-018-v3/spring/spring.py corner`), in N/mm² of the 275 where it yields:

  | | Stress | Margin | With the joints at their own limits at the same moment |
  |---|---|---|---|
  | The screw alone, 12 N·m | 118 | x2.3 | 146, x1.9 |
  | **The screw and the chain, the arm level, the worst pose** | **160** | **x1.7** | 192, x1.4 |
  | The screw drawn twice as tight, and the chain | 262 | x1.0 | 287, x1.0 |

  It is highest behind, right under the block's cheek, on the narrow strip between hole and pocket: with the chain at full pull the cheek presses there with up to 246 N/mm². With the arm 30° up it is x2.0, above that more. A mesh coarser by 40 % gives 152 instead of 160. **So this screw gets its 12 N·m and no more,** and the cheek, once it is drawn, should press as wide as the motor lets it.
- **Two places beside it, tried:** x -46.5 has x2.0 there, but only 1.5 mm of metal at the hole's mouth, where 2.0 are asked. At z 163 it is x1.8, but the block holds only x1.3 before it slips, not x1.6.
- **The shoulder's bearing** gets 496 N more, of 2,826, and 17 N·m across its axis, of 141.

## On and off

| To put it on | Screws | Tool |
|---|---|---|
| 1. The shoulder's shell off, with its one plug | 3 M3 | 2.5 mm key |
| 2. The block pushed against the bracket's rear edge, and screwed on. The key's short arm goes in between the motor and the T board; the thin wires of a sensor are pushed 3 mm aside | 1 M8, with thread glue | 6 mm key |
| 3. Off the upper arm: cap, body with its plug, then band and frame at the shoulder's end | 12 M3 | 2.5 mm key |
| 4. The other band and frame on, the tube pushed against the round end and the bar, and screwed on | 3 M3, with thread glue | 2.5 mm key |
| 5. The shells back on; the arm upright, the chain hung on the pin and drawn by the nut at the elbow's end | | |

**Off** goes the other way round, and begins with the arm upright and the nut let go.

**The skin:**

- **Shoulder's shell: a cut of 33 x 27 mm in its side,** open to the front, where the block comes out. With the spring off a small printed cover fills it: it slides in from the front before the shell goes on, and an edge behind the bracket's upright keeps it there, without a screw. It carries the six slots for the air that are there today. With the spring on, those six are gone and the six on the other side are left; not reckoned yet.
- **Upper arm, shoulder's end: band and frame are exchanged,** two prints. The tube lies up to 5 mm deep in the band, too much to leave open while the spring is off.
- **Upper arm, elbow's end: one notch in frame and band** for the tab at 185. It can stay, as it lies in the black groove.

## Facts for the DFMEA

| What | What follows | Does anybody see it? |
|---|---|---|
| **The spring breaks** | it is pressed, not drawn, and sits in a tube on a rod: its halves still push, and a part of the lift is lost | a noise perhaps. After that only the motor's current |
| **Chain, pin or bearing breaks** | the brake gets back what it has today, up to 50 N·m. If the motor is holding, it gets up to 28 N·m more at once. That is within its limit of 66. The rod shoots back into the tube with up to 29 J, and the chain's end whips | yes: the chain hangs |
| **It grows weak** | the brake gets as much more as is lost: 10 % is 3 N·m | no. The motor's current while it holds would tell, and nothing reads that today |
| **The block's screw comes loose** | the block turns and climbs, and the chain comes off the pin, as if it had broken. Thread glue is all that keeps the screw | no: it sits under the shell |
| **It wears out** | the catalogue's force is for a load that rests or seldom changes. Here it goes from 120 to 745 N/mm² at each full travel. I have not summed for how many it lasts | see above |
| **It pinches** | behind the shoulder, where the cheeks pass the pin with 7 mm as the arm comes upright, at up to 90 mm a second, where the tube comes down to 5 mm from the block, and where the chain runs in between the bearings. Today nothing stands there. A cover needs a slot over 110° | it lies open |
| **It pushes with the power off** | with nothing in the hand and the elbow folded, it pushes the arm up with 21 N·m at most. The gear's friction, 23 by assumption, just holds that. Who opens the brake by hand has to expect the arm to go up, not down | only who knows |
| **Somebody takes the joint or the upper arm off** | at level 29 J are in it. It has to be let go first, by the nut at the elbow's end; upright 80 N are still in it | only who reads the manual |

## What it changes elsewhere

| Job | Shoulder carries | Its motor makes | Motor, °C in a room of 25 |
|---|---|---|---|
| Holding 2 kg in the gripper stretched out, after a small step down | 50, then 22 N·m | 17, then 9 W | 48, then 42 |
| Working with 2 kg in the working pose | 25, then 10 | 16.5, then 13 | 49, then 46 |
| Printing | 20, then 5 | 15, then 12.5 | 48, then 46 |

- **Without the step down** the motor would have to give up to 73 N·m for good after lifting 2 kg, friction counted, and 45 with the spring, of its rated 86.
- **The check of the zeros by gravity is not disturbed:** it reads which way is down by the boards' motion sensors, not a weight.
- **What would read it wrong, all software's:** the search for the zeros. It lets the shoulder push 5 N·m more than the weight that it reckons, and 5 the other way. With a spring that it does not know, that is up to 28 off: the arm pushes too hard one way and does not move the other. The trial before each motion counts the weight too.
- **One place mends both:** a spring in `sim/model.py`. The search's weight (`planner.weighs`) and the trial take the model's springs into account already, by their code; not tried. `arm/sizing.py` reckons the weight by itself and needs it told.
- **The fixed limits, 66, 40 and 33 N·m, still stand.** They only have more to spare.

## The two small things

- **A part's two seats 0.1 mm to each other instead of 0.05, on the seven drawings: yes.** The stops keep their own tolerances, as making says. One thing to know: before the arm is measured, one in twenty does not get its touch probe by itself ([tried](../measuring/README.md#5-built-and-tried)). So the first fetch has to be watched, as today.
- **The plug post's screw stays where it is, at z 138.8.** Higher up, at z 140.0, it would break out of the top of the bracket's foot, which ends at z 141.3 there. And there is no need for it: the end of the base's stop screw reaches up to z 135.3, and the bracket itself passes it with 1.0 mm, the post's foot with 0.9, the two screws of the wires' hold beside it with 0.75.
