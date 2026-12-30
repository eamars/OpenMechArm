# A spring at the shoulder that carries a part of the arm's weight

**Verdict: make the metal ready for it, do not build it now.** A spring that does the job exists in a catalogue and finds room. It leaves the brake 24 N·m at most in every pose, instead of 50. But it costs a chain under 500 N in the open at the back of the shoulder, a pinch point, and a tube along the upper arm's edge. The metal for it costs one longer ear and five threads, with no other clamping. **Decided once the first arm has stood stretched out for an hour with 2 kg on its brake (M1 in `docs/dfmea.md`):** if the mark holds, it is never built; if it moves, the spring goes on without a new metal part from the shop but the small ones of the spring itself.

**Two threads alone are not enough,** see "What it asks of the metal".

![The spring on the arm, level and upright, and what it leaves](spring.png)

All of it is by sum and in the simulated arm. The parts are plain blocks there, not drawn. Script: [`spring.py`](spring.py).

## Which kind

| | Leaves the brake at most | Off the cosine at most | Size | Verdict |
|---|---|---|---|---|
| No spring | 50 N·m | | | |
| The cosine itself, 29 N·m at level | 21.5 | 0 | | the best that any spring can do |
| **Coil spring in a tube on the upper arm, by a chain to a pin on the bracket** | **23.7** | **2.3** | **Schmid, like DIN 2098: wire 4, 36 across, 250 long, 4.30 N/mm, 650 N at most. 0.20 kg** | **does it** |
| Torsion spring round the shoulder's axis, 34.5 N·m at level | 24.2 | 4.1 | wire about 7.5, 82 across, 50 long, about 0.5 kg. My sum: not looked for in a catalogue | does it, but the joint's wires come out through its middle and would have to pass its coils. It also needs a longer pin on the same ear, and a cap 50 mm deeper or so |
| Gas spring that pulls, on the same chain | 31.9 | 10.7 | ACE GZ-19-100: 19 across, 182 to 282 long, 350 N at most | no: its pull hardly changes, so it lifts too little at level. Good for 2,000 m by its page, some 10,000 times up and down, and 3.4 % more force for each 10 °C |

- **A strut straight from bracket to upper arm** does not go: to give nothing upright, its line has to cross the shoulder's axis there, through the joint.
- **How the coil spring lifts:** the chain comes out between four small bearings on the upper arm, 70 mm from the axis, and ends on a pin 102 mm from it. The more it is drawn out, the harder the spring pulls; together that is nearly the cosine. The pull is 490 N at level and 80 upright. The spring stays between 135 and 231 mm long, and is solid at 82.
- **Its weight with tube, bearings, chain and pin:** about 0.9 kg, estimated, 130 mm from the axis. That takes back 1 N·m, not counted above.

## Where it finds room

Checked with skin, laid wires, stops, boards, holders and the hot plate. The nearest that anything comes, one joint turned at a time:

| | Air |
|---|---|
| Tube to the rubber of the shoulder's upper stop | 3.4 mm |
| Bearings' cheeks to the new pin, as they pass each other upright | 7 mm |
| Cheeks to the base's skin, the upper arm furthest back | 4.5 mm |
| New ear to the screws of the base's stop, as the base turns | 9.9 mm |
| Chain to the black band round the upper arm, at level | 0.4 mm: the band gives way by 2 there |
| Tube to the forearm, over the elbow's whole travel | 5.4 mm |

- **The T board, the wires, the zero pins and the magnets are not touched.** It lies on the other side of the upper arm's bar from the forearm, and outside the skin.
- **Skin to draw again if it is built:** the band and the frame's shoulder end, where tube and feet stand.
- **All joints at random, poses that the arm can stand in today:** 1 in 100 is lost, bare, with the hotend and with the gripper, 3,000 poses each. It is mostly the wrist's skin that would meet the new parts.

## What it asks of the metal

| Place | Load | What is there | Asked for |
|---|---|---|---|
| **Shoulder bracket:** the pin, at x -96, z 156, on the side away from the work | 496 N, 32 mm in front of the bracket's face: 16 N·m on the pin, 20 N·m on the ear | an ear that ends at x -65 with one M3, which holds the skin | **the ear longer: to x -108, z 145 to 167, 17 thick as today, with one M8 right through.** 53 g more. The ear carries 29 of 275 N/mm², the pin of 12 mm 95 |
| **Upper arm:** foot of the bearings | 574 N | nothing | **four M3 in the outer face,** in a row about 40 mm from the axis, between the joint's screws and the frame. They hold 1.3 kN before they slip: x2.3 |
| **Upper arm:** the tube's second foot | 84 N | the free M3 of the upper row, 128 mm from the axis | nothing |

- **Why not two threads in the corner as it is:** beside the skin's screw there is room for two M6, 16 mm apart, and the pin stands 45 mm away. Each would get 1.3 kN and slips at 1.35: x1.0, where the stops have to keep x1.3.
- **What it costs now:** the bracket's block is 169 mm wide instead of 126, 1.25 kg more plate. Same clampings, by my reading: the ear is cut from the front as today's is, and the arm's four threads lie beside others in the same face. Making has to say so. The skin's lower edge goes round the longer ear: it would cut 3 mm into the shell as drawn.
- **Not bent by finite elements:** the 10 mm of metal between the ear's root and the joint's pocket. That is to be done with the drawing.
- **The shoulder's bearing** gets 496 N more, of 2,826, and 17 N·m across its axis, of 141.

## Facts for the DFMEA

| What | What follows | Does anybody see it? |
|---|---|---|
| **The spring breaks** | it is pressed, not drawn, and sits in a tube on a rod: its halves still push, and a part of the lift is lost | a noise perhaps. After that only the motor's current |
| **Chain, pin or bearing breaks** | the brake gets back what it has today, up to 50 N·m. If the motor is holding, it gets up to 28 N·m more at once. That is within its limit of 66. The rod shoots back into the tube with up to 29 J, and the chain's end whips | yes: the chain hangs |
| **It grows weak** | the brake gets as much more as is lost: 10 % is 3 N·m | no. The motor's current while it holds would tell, and nothing reads that today |
| **It wears out** | the catalogue's force is for a load that rests or seldom changes. Here it goes from 120 to 745 N/mm² at each full travel. I have not summed for how many it lasts | see above |
| **It pinches** | behind the shoulder, where the cheeks pass the pin with 7 mm as the arm comes upright, at up to 90 mm a second, and where the chain runs in between the bearings. Today nothing stands there. A cover needs a slot over 110° | it lies open |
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

- **A part's two seats 0.1 mm to each other instead of 0.05, on the seven drawings: yes.** The stops keep their own tolerances, as making says. One thing to know: at the probe's holder, before the arm is measured, 5 arms in 100 then stand further beside it than the 1.75 mm that the mouths catch; today it is 3 in 100. So the first fetch has to be watched, as today.
- **The plug post's screw: its thread 1.2 mm higher, at z 140.0 instead of 138.8, and the post's foot cut off 1.1 mm at its lower edge.** Then screw and foot both pass with 2.0 mm. The metal there goes from z 136.3 to 142.7, so 1.2 mm stay over the thread and 2.2 under it, where 1.0 is the least today. Same clamping, same screw.
