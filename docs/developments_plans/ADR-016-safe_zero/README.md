# ADR-016: a safe way to the zeros from any pose

- **Asked:** How does the arm find its zeros from any pose, safely and with nobody there?
- **Came out:** Up first: shoulder and elbow turn upright by motion sensors, then the base looks for its mark. In 99.6 to 100 of 100 hard starting poses that touches nothing. No new hardware on the arm. With a cup in the gripper it waits for somebody.
- **When:** 2026-12-30
- **Subject:** Zeros and accuracy

**Status:** a study by software, 2026-12-30, taken into v2 the same day by the master coordinator for the owner: up first, and nothing changes on the arm for it. Built in the simulator ([`up_first.py`](../../../Software/up_first.py), `python sim/up_first_check.py`). Open until the owner has seen the list in section 5.

**What closes it:** the owner has the list of hardware in section 5 and has chosen from it. What is taken becomes lines in [`docs/todo.md`](../../todo.md).

**What started it (owner, 2026-12-30):** "When zeroing, you cannot assume a safe position to begin with." And: "I'd prefer the arm can zero by itself without human supervision (ideally). We don't need precise direction, but a safe direction J1 can wiggle." And: "any change to the arm itself needed to be scoped as early as possible."

Beside this page: [`sensors.md`](sensors.md), electronics on what a sensor on the arm could tell; [`metal.md`](metal.md), mechanical on what one would cost in metal and skin; [`safe_zero.py`](safe_zero.py), the counts, each run again with one command.

## The short answer

**Up first.** The shoulder turns until the upper arm stands upright, then the elbow until the forearm does. The motion sensors on their boards feel both, whatever the joints say of themselves. Standing like that, with the wrist as it was found, the arm needs a circle of 350 mm and nothing else, so J1 may look for its mark blind, any way round.

![As it was found; both links upright; the base to its mark; down to the resting place](way.png)

- **It works from the hard starts.** Lying low and stretched out, or within 60 mm of something, with or without a tool: the way up meets nothing in 99.6 to 100 of 100 poses. After it J1 is free in all of them, 105 mm clear. Two exceptions: stopped inside a tool's holder it is led out first, as today. **And with a cup in its gripper it waits for a person,** as the way up would turn the cup upside down.
- **J1 need not be known before the first move.** So no sensor has to be added for it.
- **On the arm itself nothing has to change for v3.** What the way rests on is there: the motion sensors on three boards, the three magnet marks, the limits on each joint's torque. The rest is program, and v2 could have it too.
- **Three cameras are enough, where they stand.** They do not make the way safe. They tell J1 as a second witness, and they could show what stands in the way if the front one gets a wider lens. That is on the bench and can wait.
- **What no sensor here solves is a person in the way.** The answer to that is how hard the arm may press. By sum, at the far end of what turns: 34 N at most as it rises or turns, and 51 as it goes down, where today it is 150. If the gear loses nothing, 49 and 57 ([section 3](#3-the-way-step-by-step)).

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

| Way | How well | With nobody there | Asks for | Verdict |
|---|---|---|---|---|
| **J1's own raw count** | 0.1° | yes, for the same joint | nothing | first, once a joint has shown it |
| **The two bench cameras and the lights in the skin** | to 10° in 81 to 83 of 100 poses | yes | a program: the lights come on one after another, so each is known by name | second witness |
| The same with one more light board, on the shoulder's open side | 97 to 99 of 100 | yes | a seat in the shoulder's shell, a cable | good to have |
| The same with a third camera instead | sees a light in 100 of 100 from the best places | yes | camera, post, cable, and the USB hub back | no: the board does the same |
| **A person** looks at the live picture with the arm drawn over it | every pose shows the arm; 10° wrong moves the drawing by 12 of 1280 pixels or more in 99 of 100 | **no** | a program | the way back |
| The wrist's camera sees a mark on the base plate | 9 of 100 poses | yes | a mark | no |
| J1's stops, felt weakly | about 1° | yes | nothing | only after the way up, and then the mark has come by |
| Coded magnets round the base | about 1° in every pose, by sum | yes | a printed ring with some 30 magnets, six sensors, a new T board | not needed. It stays the way back |
| A ring that is north on one half and south on the other | which way to turn, not how far | yes | 36 magnets, one sensor, a new T board | not needed: either way round is free |
| A magnetometer | ±50° in 19 of 20, and a wrong reading does not show | yes | one part a board | no |

- **How well the cameras tell J1 was counted before the skin was drawn again,** and not since.
- **Where the cameras fail today is one place:** with J1 between 93 and 124° the shoulder's open side faces the front camera, and that side has no lights. There J1 is told in 0 of 100 poses. In six of ten equal parts of its travel it is told in all.
- **The cameras prove themselves:** a light of the base, which stands still, is seen in all but 2 of 1000 poses.
- **Without lights** a program can also hold the drawn arm against the picture. In a published trial that came to 5.5° at each joint on average, from one picture of a small toy arm. The lights are simpler and surer.
- **How a person is asked:** "Does the drawing lie on the arm?" If not, a slider turns the drawn base until it does. A quarter turn wrong costs little: the way chosen for it meets something in fewer than 1 of 100 starts near something.

## 3. The way, step by step

Nobody has to be there; the plug with the two bridges is in the grip's place then ([`electrics.md`](../../electrics.md)). Until a real joint has pressed a scale with less than 65 N, a search with somebody at the arm runs with the grip held ([`dfmea.md`](../../dfmea.md), A1). Whoever is there stands 1.2 m away, as always.

**Steps 0 to 4 run in the simulator,** with the boards' own firmware (`Software/up_first.py`; `python sim/up_first_check.py`). From eight poses low over the bench and less than 10 mm from something, bare, with the probe and with the hot tool, with other joints in the base, the shoulder and the elbow, the arm came to rest untouched, each time within 0.1° of its zeros. That took 6 to 6.5 minutes, as each joint also turns to its 0 and takes it there; with only the base changed 2.4. Against a bar over the forearm it pressed with 31 N, went back and waited. The simulated gears lose 30 %, just what every limit reckons with; a real one may lose less or more.

| | What moves | How it is watched | Time at most |
|---|---|---|---|
| 0 | nothing. The brakes are shut, the lights blink | raw counts, gravity, the lights in the cameras' pictures. The boards behind the shoulder and on the upper arm have to agree about gravity, or the arm stays on its brakes ([`dfmea.md`](../../dfmea.md), N3). What else disagrees is written down | 10 s |
| 1 | **shoulder** until the upper arm feels upright, 5° a second | its own board. The joint may use 5 N·m more than the arm's weight asks | 20 s |
| 2 | **elbow** until the forearm feels upright | the forearm's board, the same limit | 30 s |
| 3 | **J1** to its magnet mark: the way the witnesses say, or either way as far as its rubber stop and back | the mark; 5 N·m | 60 s |
| 4 | elbow and shoulder **down past their marks** to the resting place | tried in the simulator first, as every joint is known now | 25 s |
| 5 | the slow, feeling fetch of the touch probe, and the fine zero | as today | 5 min |

- **J4, J5 and J6 do not turn before step 4.** They need not be known until then: upright, the arm is free with those three anywhere, 1,600 poses with each tool and without. If one of them is another joint, its pin is asked for there.
- **When something is in the way** the joint falls behind its command, as it may not push harder. It stops, goes back 5°, shuts its brake and waits for a person. The page shows the picture and which joint it was. The arm does not look for a way round.
- **An arm that stopped inside a tool's holder** is led out the way it came, as today. Up first would push against the holder in more than half of those cases.
- **An arm with a cup in its gripper stays where it is** until a person has taken the cup. The forearm ends pointing up, so what stood upright in the grip ends 108 to 180° over. No program can tell yet whether the gripper holds something, as none drives its motor. So the arm waits whenever the gripper is on, until a person says that it is empty.
- **An arm that stopped in a print waits for a person too,** by the job's record, and with the hot tool on also when there is no record to ask. Its nozzle may be frozen into the plastic, and no heater is switched on with nobody there ([`dfmea.md`](../../dfmea.md), N10). The print itself is not in the way: at 96 moments of the bent pipe's print the way up met nothing of what stood by then.
- **With a tool on it goes all the same.** Stretched out the shoulder holds 30 N·m with a bare flange and 33 to 35 with a tool, and today's weak limit is 33. That limit guards the rear stops against a wrong zero. So the shoulder may lift with up to 40 while gravity itself says that the upper arm lies within 45° of level, and with 33 otherwise. This runs in v2's simulated firmware ([ADR-005](../ADR-005-shoulder_stop/README.md), `python sim/limits_check.py`).
- **Room above the bench:** nothing hangs or stands within 350 mm of J1's axis, up to 1 m high.

**Free of everything drawn, the printed skin included, of 100 poses:**

| The arm is found | Today: each joint straight to its mark | Up first | One of three simple ways up | J1 blind after that |
|---|---|---|---|---|
| anywhere, bare | 63 to 98, by the order | 100 | not counted | 100 |
| within 60 mm of something, bare | 18 to 92 | 100 | 100 | 100 |
| lying low and stretched out | not counted | 100 | 100 | 100 |
| near something, with the hot tool, the probe, the gripper | not counted | 99.6, 100, 99.6 | 100 | 100 |
| stopped at work: bare, hot tool, probe | not counted | 100 | 100 | 100 |
| stopped at work with the gripper | not counted | 88: the powder cup's handle. With the cup in its grip it does not go | 88 | 100 |
| stopped in a holder: hot tool, gripper | not counted | 31, 41 | the same | 100 |

Folded at its resting place the bare arm lets J1 turn blind too, 68 mm clear. Upright is taken because it is reached safely and takes half the room.

**The smallest circle round J1's axis,** wrist straight: 153 mm with a bare flange and with each of the three tools, and the holder nearest to it stays 105 mm away. That is upright too: no fold is smaller. Folded at the resting place it is 309 mm, and there 68 mm are left with a bare flange, 15 with the hot tool, 21 with the probe and none with the gripper.

Today's figures even take J1 as known. If J1 looks for its mark with the arm as it was found, all round, it meets nothing in 83 of 100 poses, and in 61 of those near something.

**How hard it presses,** by sum, one joint moving, at the far end of what it turns; nearer the axis it is more (`python docs/developments_plans/ADR-016-safe_zero/safe_zero.py push`):

| | Today, switched on weak | On this way |
|---|---|---|
| The knock on a hand at 5° a second | 25 to 40 N | the same |
| Goes on pressing, lifting or across, if the gear loses the 30 % that is assumed | 4 to 150 N | 7 to 34 N |
| the same, if it loses nothing | up to 215 N | up to 49 N |
| Goes on pressing, going down, at 30 % | up to 125 N | up to 51 N |
| the same, at none | up to 167 N | up to 57 N |
| What ISO/TS 15066 allows for a hand, the face | 140, 65 N | |

- **A limit is told to the motor, before the gear,** and is reckoned for a gear that passes 70 % (`passes` in [`arm/buses.toml`](../../../arm/buses.toml)). A better gear passes more of it on, and the joint presses harder.
- **Going down the arm's own weight presses as well.** It is most where the shoulder goes level to take its zero, the elbow folded up. With a tool on it is no more than that, as the tool reaches further out.

**What was not counted:** things that somebody left on the bench; another print than the bent pipe; the powder job's things but with the gripper; cables in the air.

## 4. The risks: the facts for the DFMEA

Facts only. The figures and the verdicts are the master coordinator's, who weighs them as the second pair of eyes. **"What O rests on"** says where the likelihood comes from: a count on the simulated arm, a sum, a paper, or "assumed". The weighing that decides is in [`dfmea.md`](../../dfmea.md).

**How often a search runs decides every likelihood.** If a joint says where it stands when its power comes back, as EYOU's papers have it, a search comes only at a new arm's first start and after a repair or a hard knock: a few times in the arm's life. If a real joint does not, it comes at every start. That reading is on the bench's list ([`todo.md`](../../todo.md)).

**Today:** each doubted joint turns to its mark from where it was found, weak, a person at the page with the grip in hand.

| Step or part | What goes wrong | What follows, at its worst and to whom or what | Why it happens | What O rests on | What shows it today, and when | The designer's note |
|---|---|---|---|---|---|---|
| T1. The simulator tries the move first | it tries it with the very zero that is in doubt | a move called free meets a holder or the bench: a holder bent, a link slipped | the try takes the joint's word for where it stands | assumed: whenever J1's zero is the wrong one | nothing at J1; for shoulder and elbow gravity, before | |
| T2. Shoulder, elbow, base go straight to their marks | the arm meets a holder, the bench or itself | the same | the order suits the pose it was made for | counted: 2 to 37 of 100 poses anywhere, 8 to 82 of 100 near something, by the order | whoever watches, as it happens | |
| T3. J1 looks for its mark as the arm was found | it sweeps the bench, stretched out | the same, and what stands there is thrown down | nothing says on which side the mark is | counted, all the way round: 17 of 100 anywhere, 39 of 100 near something | whoever watches, as it happens | this is the owner's example |
| T4. Any move | a hand or a head is in the way | a person is pressed with up to 150 N, and held | no joint feels a push | the person there: assumed. The force: by sum | the person, too late; the grip let go ends it | |
| T5. The elbow | a finger between upper arm and forearm | the finger is sheared off | the two pass each other at 3 mm | the finger there: assumed. The gap: drawn | nothing | no limit on the torque helps here |
| T6. Any move | a cup or a tool was left on the bench | it is knocked over; powder on the bench | nobody cleared it | assumed | whoever watches, before if they look | |
| T7. Switched on weak | a tool with a load is still on | the arm sinks until its brake shuts, onto a hand or the bench | weak the shoulder lifts with 40 N·m at the most | simulated: while both boards at the shoulder are heard, 1 kg on the flange is held in every pose, and with 2 kg the shoulder sinks by 7°, 72 mm at the flange. With one of them silent it keeps 33 N·m: level it holds 0.35 kg, and sinks with the hot tool. Left on: assumed | the page asks for it, before | |
| T8. "This is zero" | the pin is not in, or not all the way | the joint keeps a zero up to 2° wrong without a question, more after one | the arm cannot feel the pin | assumed | asks back from 2° on, before; the probe's fine zero, after | |
| T9. J4 or J6 | it stands a whole turn off | its wires are wound up and tear in a job | built in or turned without its pin | assumed | the stripe on its wires, if somebody looks, before | |
| T10. The first fetch of the probe | it misses the holder's mouths | a slow touch, and a stop | links sit a little beside after a repair | by sum: 2 of 1,000 after a change of the elbow's joint, else never ([`zeroing.md`](../../zeroing.md)) | the touch itself, as it happens | |
| T11. *Guard:* the grip in the hand | the hand lets go with nothing wrong | the arm stops; it is switched on again | a hand tires | assumed | seen at once | with nobody there a plug takes its place, and this guard is gone |
| T12. *Guard:* gravity against the joint, 8° | it doubts a zero that is right | no job until that joint's pin has been in: a cover off, a person needed | boards sit askew by more than counted on | by sum: 3 of 1,000 arms | the page says it, before | |
| T13. *Guard:* no mark with a second joint in doubt | the marks would have done | both pins by hand | the marks' search takes the other joints as known | assumed | the page says it, before | up first does not need it |

**Up first:** nobody there, the plug in the grip's place. T9, T10 and T12 stay as above.

| Step or part | What goes wrong | What follows, at its worst and to whom or what | Why it happens | What O rests on | What shows it, and when | The designer's note |
|---|---|---|---|---|---|---|
| U1. The boards say what is upright | one sits loose or feels wrongly | the arm leans, and J1 sweeps a wider circle: it meets a holder at 7 to 34 N, 49 at most if the gear loses nothing | the way takes their word, and no zero is there to hold it against | lean up to 10° is in the counts; by sum 997 of 1,000 arms stay within 8°. A loose board: assumed | raw count against gravity, before, if the joint is the same one | |
| U2. Shoulder, then elbow | the arm meets a holder or the bench | a push of 7 to 34 N, 49 at most if the gear loses nothing, then it stands | it starts close to something | counted: up to 0.4 of 100 starts within 60 mm, none lying low. In a holder: 59 to 69 of 100 | the joint falls behind, as it happens | in a holder it is led out first, as today |
| U3. J1 all round | the bench is not as drawn: a shelf, a lamp, a taller thing | the same push | the way takes the bench as drawn | counted free in all poses, 105 mm left. Something else there: assumed | the bench's cameras, if a person looks, before | a rule for the bench: nothing within 350 mm of J1's axis, up to 1 m |
| U4. Any move | somebody came near an arm that nobody watches | a knock of 25 to 40 N, then a push of up to 34 N as it rises or turns, 51 as it goes down, also against the bench; 49 and 57 if the gear loses nothing | nobody is asked whether the place is clear | the person there: assumed. The forces: by sum | the lights blink before; the joint falls behind, as it happens | the limits read for this: 140 N at a hand, 65 at the face |
| U5. The elbow | a finger between upper arm and forearm | the finger is sheared off: near the axis 5 N·m are enough | the two pass each other at 3 mm | the finger there: assumed. The gap: drawn | the lights blink, before | |
| U6. Any move | a thing left on the bench | a light one is pushed over, a heavy one stops the arm | nobody cleared it | assumed | a light one: nothing | |
| **U7. The gripper holds a cup** | **the way up turns it upside down** | **all its powder lies on the bench and the arm, with nobody there; near anything hot it burns** | **the forearm ends pointing up, and the wrist cannot make up for it** | **by sum at each moment of the powder job: 108 to 180° of tilt. That a zero is lost just then: assumed** | **the job's record says what it holds, and the motor's current could, before. No program asks either yet** | **it must not go up by itself then. It waits for a person** |
| U8. It stopped in the middle of a print | the nozzle is frozen into the plastic | the arm pulls at the print, or stands still at once | the hotend went cold where it stood | assumed. The standing print itself is not met: counted at 96 moments of one print | the joint falls behind, as it happens | it waits for a person |
| U9. What is on the flange | the arm takes its flange for bare, and a tool or a load is on it | the shoulder cannot lift it, or sinks until its brake shuts | the limit is the weight it believes in and 5 N·m; the gripper alone takes 4.8 of them | simulated, from 25° over level: 0.7 kg is held, 1 kg sinks by 9° and 96 mm at the flange, 2 kg by 17° and 204 mm. A tool that does not answer: assumed | the joint falls behind, as it happens | |
| U10. The shoulder's limit by gravity | the board says "in front", and the arm is behind | the rear stops get more than they stand: a bracket bent | the board is loose or wrong | assumed | the board behind the shoulder, before | |
| U11. J1's mark | the magnet or its sensor is gone | J1 turns all round and finds nothing; a person with the pin | the way has only this one mark | assumed | the search ends without it, at once | |
| U12. Down past the marks | J4 to J6 are not where they say | the tool meets a holder on the way down, at up to 51 N, 57 if the gear loses nothing | they are taken at their word from here on | assumed: after a wrist joint was changed | another joint's number, before | |
| U13. Nobody is there | the arm stands somewhere on its brakes, against what stopped it | the job waits until somebody comes | it does not look for a way round | assumed | the page and the lights, after | |
| U14. *Guard:* a joint that falls behind | it stops with nothing in the way | the zero is not found; a person is needed after all | the gear's friction, cold grease or a cable's pull eat the 5 N·m | **not known.** The limits allow for a gear that loses 30 % ([ADR-002](../ADR-002-software_stack/README.md) assumes it). By sum the bare arm still lifts itself from level up to a loss of 40 % | the page, at once | the weakest spot of this way |
| U15. *Guard:* the lights blink first | nothing | 10 s | | | | |

**Up first, with J1 told by coded magnets.** U3 and U11 lose their weight, as J1 goes the short way and is known without its mark. New lines:

| Step or part | What goes wrong | What follows, at its worst and to whom or what | Why it happens | What O rests on | What shows it, and when | The designer's note |
|---|---|---|---|---|---|---|
| M1. The ring | a magnet falls out, a sensor's wire comes off | J1 is not known, as without the ring | some 30 magnets glued into printed plastic, a cable more | assumed | no code fits, before | |
| M2. The ring's field | it reaches the shoulder's own sensor | the shoulder's angle is off, in every job, not only in the search | up to 1.7 mT there, where 0.2 is kept today | the field: by electronics' sum. What the sensor stands: no paper says | the probe's fine zero, after | |
| M3. *Guard:* the ring against the raw count | they disagree with nothing wrong | J1 in doubt, a person needed | the ring's shell was off and sits elsewhere | assumed | the page, before | |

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
| A joint lifts a bar with a weight and lowers it again, at 5° a second, and the motor's torque is read both ways | the two together give what the gear passes: 70 % or more | that figure goes into `passes`, whichever it is, and every limit follows it. Under 60 % the arm does not lift itself from level with today's |
| The same joint, its limit at the weight held plus 5 N·m; then the bar comes against a kitchen scale, once lifting and once going down | it moves without sticking, and the scale stays under 65 N both ways | the 5 N·m are set anew. Until then the grip stays in the hand |
| The same joint: does it take a new limit every 20 ms while it moves? | yes, by the papers | the limit is set once for each step |
| Raw count and angle read together, a new zero set in between ([`todo.md`](../../todo.md) has it) | the raw count stays | the lights are J1's only witness. The way up is the same |
| One light board behind a printed wall, a bench camera 1 m away, the room lit, a picture with the light and one without | the light is found in the difference, seen straight and from 45° aside | a person's look, or the magnets if J1 has to be known |

## Read for this

- Universal Robots' arms keep the last angles and compare them at the start. If they do not fit, a person has to confirm the pose at the panel ([its forum](https://forum.universal-robots.com/t/bypass-robot-position-verification/1940), a user's words)
- Labbé and others, [joint angles from a single picture](https://arxiv.org/abs/2104.09359), table 3
- The limits of ISO/TS 15066 as [another paper](https://arxiv.org/abs/2311.13814) lists them, table 1. The standard itself was not read
- Our own: [`sensors.md`](sensors.md), [`joints.md`](../../joints.md), [`zeroing.md`](../../zeroing.md), [`safety.md`](../../safety.md), [ADR-012](../ADR-012-zeros/README.md)

## Software's own figures

For after the master coordinator has set theirs. S, O, D from 1 to 10, O for one search and not for a year.

| | S, O, D | | S, O, D | | S, O, D |
|---|---|---|---|---|---|
| T1 | 5, 3, 9 | T12 | 3, 1, 2 | U10 | 6, 1, 3 |
| T2 | 5, 7, 5 | T13 | 3, 2, 1 | U11 | 2, 2, 1 |
| T3 | 5, 5, 5 | U1 | 4, 1, 5 | U12 | 4, 2, 5 |
| T4 | 9, 2, 8 | U2 | 4, 2, 2 | U13 | 2, 2, 2 |
| T5 | 9, 1, 8 | U3 | 4, 2, 3 | U14 | 2, 4, 1 |
| T6 | 4, 4, 5 | U4 | 4, 2, 3 | U15 | 1, 1, 1 |
| T7 | 5, 3, 3 | U5 | 9, 1, 8 | M1 | 2, 2, 2 |
| T8 | 5, 3, 6 | U6 | 3, 4, 5 | M2 | 5, 3, 6 |
| T9 | 6, 2, 4 | U7 | 9, 1, 5 | M3 | 2, 2, 2 |
| T10 | 3, 3, 2 | U8 | 4, 2, 3 | | |
| T11 | 2, 4, 1 | U9 | 4, 2, 4 | | |
