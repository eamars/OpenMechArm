# ADR-016: a safe way to the zeros from any pose

**Status:** open. A study by software, 2026-12-30. Nothing in the design is changed by it.

**What closes it:** the owner has the list of hardware in section 5 and has chosen from it. What is taken becomes lines in [`docs/todo.md`](../../todo.md).

**What started it (owner, 2026-12-30):** "When zeroing, you cannot assume a safe position to begin with." And: "I'd prefer the arm can zero by itself without human supervision (ideally). We don't need precise direction, but a safe direction J1 can wiggle." And: "any change to the arm itself needed to be scoped as early as possible."

Beside this page: [`sensors.md`](sensors.md), electronics on what a sensor on the arm could tell; [`metal.md`](metal.md), mechanical on what one would cost in metal and skin; [`safe_zero.py`](safe_zero.py), the counts, each run again with one command.

## The short answer

**Up first.** The shoulder turns until the upper arm stands upright, then the elbow until the forearm does. The motion sensors on their boards feel both, whatever the joints say of themselves. Standing like that the arm needs a circle of 350 mm and nothing else, so J1 may look for its mark blind, any way round.

![As it was found; both links upright; the base to its mark; down to the resting place](way.png)

- **It works from the hard starts.** Lying low and stretched out, or within 60 mm of something, with or without a tool: the way up meets nothing in 97 to 100 of 100 poses. After it J1 is free in all of them, 120 mm clear. Two exceptions: stopped inside a tool's holder the arm is led out first, as today, and with the powder cup in its gripper it brushes the cup in 14 of 100.
- **J1 need not be known before the first move.** So no sensor has to be added for it.
- **On the arm itself nothing has to change for v3.** What the way rests on is there: the motion sensors on three boards, the three magnet marks, the limits on each joint's torque. The rest is program, and v2 could have it too.
- **Three cameras are enough, where they stand.** They do not make the way safe. They tell J1 as a second witness, and they could show what stands in the way if the front one gets a wider lens. That is on the bench and can wait.
- **What no sensor here solves is a person in the way.** The answer to that is how hard the arm may press: 34 N at the end of the turning part, not the 150 of today.

## 1. When a zero is in doubt, and what is still known before anything moves

| What happened | J1 | Shoulder, elbow | J4 to J6 |
|---|---|---|---|
| Power off, or turned without power | its own angle | its own angle, and gravity | their own angles |
| Its zero set anew, or taken without the pin | raw count less the kept zero | the same, and gravity | raw count less the kept zero |
| A new control board | the same: the computer keeps the numbers | the same | the same |
| A link slipped | right to 0.9° | right to 0.9° | right to 0.9° |
| **Another joint, or a new arm** | **nothing proved** | **gravity** | **nothing proved** |

- **The raw count** is what the sensor on the output says before any zero is taken off it. By EYOU's papers it stays when a zero is set. No real joint has shown it yet, so the way up does not lean on it.
- **EYOU's papers name no factory zero against the housing.** They know one way to a zero only: where the joint stands is 0 ([`joints.md`](../../joints.md)).
- **Gravity** gives shoulder and elbow to 8° in 997 arms of 1000, and to about 1° against a kept reading, wherever in their travel they stand. The way up was counted with links that lean by up to 10°.
- **The last line comes about only when somebody has just built the joint in.** That person is there, and the pin belongs to that step.

## 2. J1 before the first move

It is not needed for the way up. It is good to have as a witness, and it spares J1 turning the wrong way round first.

| Way | How well | Asks for | Verdict |
|---|---|---|---|
| **J1's own raw count** | 0.1° | nothing | first, once a joint has shown it |
| **The two bench cameras and the lights in the skin** | to 10° in 81 to 83 of 100 poses | a program: the lights come on one after another, so each is known by name | second witness |
| The same with one more light board, on the shoulder's open side | 97 to 99 of 100 | a seat in the shoulder's shell, a cable | good to have |
| The same with a third camera instead | sees a light in 100 of 100 from the best places | camera, post, cable, and the USB hub back | no: the board does the same |
| **A person** looks at the live picture with the arm drawn over it | every pose shows the arm; 10° wrong moves the drawing by 12 of 1280 pixels or more in 99 of 100 | a program | the way back |
| The wrist's camera sees a mark on the base plate | 9 of 100 poses | a mark | no |
| J1's stops, felt weakly | about 1° | nothing | only after the way up, and then the mark has come by |
| Coded magnets round the base | about 1° in every pose, by sum | a printed ring with some 30 magnets, six sensors, a new T board | not needed. It stays the way back |
| A ring that is north on one half and south on the other | which way to turn, not how far | 36 magnets, one sensor, a new T board | not needed: either way round is free |
| A magnetometer | ±50° in 19 of 20, and a wrong reading does not show | one part a board | no |

- **Where the cameras fail today is one place:** with J1 between 93 and 124° the shoulder's open side faces the front camera, and that side has no lights. There J1 is told in 0 of 100 poses. In six of ten equal parts of its travel it is told in all.
- **The cameras prove themselves:** a light of the base, which stands still, is seen in all but 2 of 1000 poses.
- **Without lights** a program can also hold the drawn arm against the picture. In a published trial that came to 5.5° at each joint on average, from one picture of a small toy arm. The lights are simpler and surer.
- **How a person is asked:** "Does the drawing lie on the arm?" If not, a slider turns the drawn base until it does. A quarter turn wrong costs little: the way chosen for it meets something in 1 or 2 of 100 starts near something.

## 3. The way, step by step

Nobody has to be there; the plug with the two bridges is in the grip's place then ([`electrics.md`](../../electrics.md)). Whoever is there stands 1.2 m away, as always.

| | What moves | How it is watched | Time at most |
|---|---|---|---|
| 0 | nothing. The brakes are shut, the lights blink | raw counts, gravity, the lights in the cameras' pictures. What disagrees is written down, not a reason to stop | 10 s |
| 1 | **shoulder** until the upper arm feels upright, 5° a second | its own board. The joint may use 5 N·m more than the arm's weight asks | 20 s |
| 2 | **elbow** until the forearm feels upright | the forearm's board, the same limit | 30 s |
| 3 | **J1** to its magnet mark: the way the witnesses say, or either way as far as its rubber stop and back | the mark; 5 N·m | 60 s |
| 4 | elbow and shoulder **down past their marks** to the resting place | tried in the simulator first, as every joint is known now | 25 s |
| 5 | the slow, feeling fetch of the touch probe, and the fine zero | as today | 5 min |

- **J4, J5 and J6 do not turn before step 4.** They need not be known until then: upright, the arm is free with those three anywhere, 1,600 poses with each tool and without. If one of them is another joint, its pin is asked for there.
- **When something is in the way** the joint falls behind its command, as it may not push harder. It stops, goes back 5°, shuts its brake and waits for a person. The page shows the picture and which joint it was. The arm does not look for a way round.
- **An arm that stopped inside a tool's holder** is led out the way it came, as today. Up first would push against the holder in more than half of those cases.
- **With a tool on it goes all the same.** Stretched out the shoulder holds 30 N·m with a bare flange and 33 to 35 with a tool, and today's weak limit is 33. That limit guards the rear stops against a wrong zero. If it hangs on the upper arm's board instead of the joint's zero, the shoulder may lift with up to 40 as long as the board feels that it is well in front of upright, and falls back to 33 before that. The stops ask for no more ([ADR-005](../ADR-005-shoulder_stop/README.md)).
- **Room above the bench:** nothing hangs or stands within 350 mm of J1's axis, up to 1 m high.

**Free of everything drawn, of 100 poses:**

| The arm is found | Today: each joint straight to its mark | Up first | One of three simple ways up | J1 blind after that |
|---|---|---|---|---|
| anywhere, bare | 63 to 98, by the order | 99.7 | not counted | 100 |
| within 60 mm of something, bare | 22 to 81 | 98 | 99 | 100 |
| lying low and stretched out | not counted | 99.7 | 99.7 | 100 |
| near something, with the hot tool, the probe, the gripper | not counted | 98, 98, 97 | 99 to 100 | 100 |
| stopped at work: bare, hot tool, probe | not counted | 100 | 100 | 100 |
| stopped at work with the gripper | not counted | 86: the powder cup's handle | 86 | 100 |
| stopped in a holder: hot tool, gripper | not counted | 38, 48 | the same | 100 |

Folded at its resting place the bare arm lets J1 turn blind too, 66 mm clear. Upright is taken because it is reached safely and takes half the room.

Today's figures even take J1 as known. If J1 looks for its mark with the arm as it was found, all round, it meets nothing in 85 of 100 poses, and in 35 of those near something.

**How hard it presses,** by sum, one joint moving:

| | Today, switched on weak | On this way |
|---|---|---|
| The knock on a hand at 5° a second | 25 to 40 N | the same |
| What the joint goes on pressing with, at the far end of what it turns | 32 to 150 N | 7 to 34 N |
| What ISO/TS 15066 allows for a hand, the face | 140, 65 N | |

**What was not counted:** things that somebody left on the bench; a print on the plate, which the nozzle may scrape on its way up; the powder job's things but with the gripper; cables in the air.

## 4. The risks, as in a DFMEA

S, O and D from 1 to 10 as in [`todo.md`](../../todo.md), section 0. O counts for one search for the zeros, which happens at a new arm's first start and after a repair. **A line with S 9 stands apart, whatever its product.** The figures are software's judgement on the counts above.

**Today**

| Step | What goes wrong | What follows | S | Why it happens | O | What shows it today | D | SxOxD | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1. Before a move | J1 stands elsewhere than the arm believes | the simulator tries another arm's way | 5 | another joint, its pin step left out | 3 | nothing at J1 | 9 | 135 | answered by up first |
| 2. Each joint to its mark | the arm meets a holder, the bench or itself | a holder bent, a link slipped | 5 | the order was made for a pose chosen for it | 7 | whoever watches | 5 | 175 | answered by up first |
| 3. J1 looks for its mark | it turns the wrong way round, stretched out | it sweeps the bench | 5 | nothing says on which side the mark is | 5 | whoever watches | 5 | 125 | answered by up first |
| **4. Any move** | **a hand or a head is in the way** | **pressed with up to 150 N, and held** | **9** | the arm feels no push | 2 | nothing; the grip, if somebody holds it | 8 | 144 | **guard: the lower limit** |
| **5. Elbow** | **a finger between upper arm and forearm** | **sheared off** | **9** | the two pass each other at 3 mm | 1 | nothing | 8 | 72 | **stay 1.2 m away; the lights blink first** |
| 6. Any move | a cup or a tool was left on the bench | knocked over | 4 | nobody cleared it | 4 | whoever watches | 5 | 80 | lower limit |
| 7. Switched on weak | a tool is still on | the shoulder sinks up to 7.5° | 5 | it holds hardly more than itself | 3 | the page asks | 3 | 45 | the limit by gravity |
| 8. Zero pin | "this is zero" without the pin in | up to 10° wrong | 5 | the arm cannot feel the pin | 3 | asks from 2° off | 6 | 90 | marks and probe for J1 to J3 |
| 9. Wires | J4 or J6 a whole turn off | wires twisted | 6 | built in without its pin | 2 | the stripe, by eye | 4 | 48 | none |
| 10. Probe's fetch | it misses the holder's mouths | a slow touch, and a stop | 3 | links sit a little beside | 3 | the touch itself | 2 | 18 | none |

**Up first (recommended)**

| Step | What goes wrong | What follows | S | Why it happens | O | What shows it | D | SxOxD | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1. Before a move | J1 stands elsewhere than believed | nothing: the way up does not ask | 2 | as today | 3 | the lights | 3 | 18 | none |
| 2. Up | the arm meets a holder | a touch of 7 to 34 N | 4 | 2 or 3 of 100 starts near something | 2 | the joint falls behind and stops | 2 | 16 | none |
| 3. J1 looks for its mark | it turns the wrong way round | nothing: it comes to its rubber softly | 1 | nothing says which side | 5 | the stop | 1 | 5 | none |
| 4. Any move | a hand or a head is in the way | a knock of 25 to 40 N, then up to 34 | 4 | as today | 2 | the joint falls behind and stops | 3 | 24 | the limit is the guard |
| **5. Elbow** | **a finger between upper arm and forearm** | **still sheared: at an edge near the axis 5 N·m are enough** | **9** | as today | 1 | nothing | 8 | 72 | **stay 1.2 m away; the lights blink first** |
| 6. Any move | a cup was left on the bench | pushed, seldom knocked over | 3 | as today | 4 | the joint falls behind, if the thing is heavy | 5 | 60 | the wide lens, later |
| 7. Shoulder's limit by gravity | the board says "in front", and it is not | the rear stops get more than they stand | 6 | board loose, sensor wrong | 1 | the board behind the shoulder feels another angle | 3 | 18 | none |
| 8. Upright | a board sits more than 10° askew | the arm leans, J1 sweeps wider | 3 | a screw left out | 1 | the joint's own angle, when it is known | 5 | 15 | none |
| 9. Zero pin | without the pin in, at J4 to J6 | up to 10° wrong, 3 to 16 mm at the holder | 4 | as today | 2 | asks from 2° off; the probe's fetch | 5 | 40 | none |
| 10, 11. Wires; fetch | as today's 9 and 10 | | 6; 3 | | 2; 3 | | 4; 2 | 48; 18 | none |

**Up first, with J1 told by coded magnets.** All lines as above but these:

| Step | What goes wrong | What follows | S | Why it happens | O | What shows it | D | SxOxD | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1. Before a move | J1 stands elsewhere than believed | nothing | 2 | two sensors wrong at once | 1 | the raw count | 2 | 4 | |
| 3. J1 looks for its mark | it turns the wrong way round | nothing | 1 | | 1 | | 1 | 1 | |
| 12. The ring | a magnet lost, a sensor's wire off | J1 is unknown again, as in the table above | 2 | some 30 magnets glued in, a cable more | 2 | no code fits | 2 | 8 | |
| 13. The ring | its field reaches J2's own sensor | the shoulder's angle is off, and all rests on it | 5 | up to 1.7 mT there by electronics' sum, 0.2 today; no paper says what it stands | 3 | the probe's fine zero, later | 6 | 90 | a trial on a bare joint first |

So the magnets better two lines that are small already, touch neither of the two with S 9, and bring one that is worse than any they mend.

## 5. The hardware for v3

**What changes the arm itself: nothing is needed.**

| What | Where | Needed? | Price | What it changes |
|---|---|---|---|---|
| Motion sensors | the shoulder's, the upper arm's and the forearm's board | **needed, there** | none | nothing drawn. Without the forearm's board the arm goes today; the way up asks for it |
| Magnet marks | J1, J2, J3 | **needed, there** | none | nothing |
| Limits on each joint's torque, each way | the joints | **needed, there** | none | firmware: the weight held plus 5 N·m, and the shoulder's by gravity |
| Lights in the skin | 32, as drawn | **needed, there** | none | firmware: one at a time, and blinking before the first move |
| **One more light board** | the shoulder's open side | **good to have** | small (assumed) | the shoulder's shell gets a seat, on the side where the fan is; one cable; no wire through a joint. Twelve lights would draw 0.36 A with all colours on, and the board's fuse holds 0.31 on a warm day: one colour at a time, electronics' to judge. Worth it when that shell is drawn again, not for its own sake |
| Coded magnets for J1 | a printed ring on the base's shell | not needed | small parts, and a new T board | the way back, if the way up fails on the bench ([`sensors.md`](sensors.md), [`metal.md`](metal.md)). No metal |
| Magnetometer; motion sensor at the flange; force sensor | | not needed | | |

**What stands on the bench, later:**

| What | Where | Needed? | Price | What it changes |
|---|---|---|---|---|
| Front camera, mast's camera | where they stand | **as they are** | none | nothing |
| **A lens of 105°** in place of 70 | the front camera | **good to have** | small (assumed) | the two cameras see 50 to 63 % of the room that the arm goes through on its way up and round; with the lens 90 to 96. The work in its picture gets about half as large, so it is tried on the bench first. It tells J1 a little less well: 74 to 80 of 100, with the light board more 91 to 97 |
| A third camera | the bench's rear corner on the arm's open side, 800 high, with that lens | not needed | a camera, a post, the USB hub | 81 to 93 % of that room, so less than the lens does |
| A mark on the base for the wrist's camera | | not needed | | |

**The wrist's camera** has no part before the first move. It comes in at the probe's holder, as it does today.

## 6. What a bench has to show

Before v3 leaves the magnets out for good. Each ends in yes or no.

| Try | It has to come out | If not |
|---|---|---|
| Two T boards on a bar that is turned by hand through a full circle | both feel upright to within 5°, at 20 and at 60 °C | the way up needs a kept reading |
| A joint with a bar and a weight, at 5° a second, its limit at the weight held plus 5 N·m; then the bar comes against a kitchen scale | it moves without sticking, and the scale stays under 65 N | the limit goes up, and with it line 4 of the table. What the gear's own friction eats is not known |
| The same joint: does it take a new limit every 20 ms while it moves? | yes, by the papers | the limit is set once for each step |
| Raw count and angle read together, a new zero set in between ([`todo.md`](../../todo.md) has it) | the raw count stays | the lights are J1's only witness. The way up is the same |
| One light board behind a printed wall, a bench camera 1 m away, the room lit, a picture with the light and one without | the light is found in the difference, seen straight and from 45° aside | a person's look, or the magnets if J1 has to be known |

## Read for this

- Universal Robots' arms keep the last angles and compare them at the start. If they do not fit, a person has to confirm the pose at the panel ([its forum](https://forum.universal-robots.com/t/bypass-robot-position-verification/1940), a user's words)
- Labbé and others, [joint angles from a single picture](https://arxiv.org/abs/2104.09359), table 3
- The limits of ISO/TS 15066 as [another paper](https://arxiv.org/abs/2311.13814) lists them, table 1. The standard itself was not read
- Our own: [`sensors.md`](sensors.md), [`joints.md`](../../joints.md), [`zeroing.md`](../../zeroing.md), [`safety.md`](../../safety.md), [ADR-012](../ADR-012-zeros/README.md)
