# What can go wrong, weighed (DFMEA)

What can go wrong while every part does what it was built for, how bad that is, how likely, whether one would see it, and what is done about it. The rules for running the arm are in [`safety.md`](safety.md); this page says which of them, and which guards in the design, earn their place.

It is written by the master coordinator as the second pair of eyes. Whoever designed a thing gives the facts of a line. The figures and the verdict are set here, before the designer's own are read.

**So far it holds the shoulder's motor, the search for the zeros, and the hot tool after a stop.** The guards already in v2 follow after v2's cut ([`todo.md`](todo.md)).

## How a line is weighed

- **From what the arm is to do, not part by part.** Each thing a step takes for granted, turned round, is a line.
- **Three figures, 1 to 10:**
  - **S, how bad:** 1 nobody notices; 4 the job is lost; 7 a part is broken and replaced; 9 to 10 a person is hurt or something burns. S is set by what the arm can do in that step, and comes down only for something that was shown, not for a sum.
  - **O, how likely,** in the arm's life: 1 hardly ever; 4 a few times a year; 7 every week; 10 at every use. Each O says what it rests on: a count, a paper, or **(a)** for assumed.
  - **D, whether one would see it:** 1 anybody sees it at once; 5 only somebody who looks for it; 10 not seen until the harm is done.
- **Alarming lines: S of 9 or 10,** whatever O and D (owner, 2026-12-30). They stand first. Their O may not stay assumed. Their answer is that the design shuts the cause out, with what shows that, or a guard in hardware.
- **Normal lines** are ordered by S x O x D, which decides nothing. The verdict is the owner's rule ([`AGENTS.md`](../AGENTS.md), "The stage"): a guard or a look for what breaks a part and is not seen before the harm; none for the rest, which is seen and replaced.
- **A guard gets a line against itself:** it trips when nothing is wrong, and what that costs.
- **An assumed figure that decides a verdict** goes onto the bench's list.

## The shoulder's motor: PHU20 or PHU25

**What it is to do:** hold the stretched arm with 2 kg, start from there, creep, and stay on its brake when the power goes. **The owner, 2026-12-31:** "It will be risk based analysis. If the risk is too high then I will cancel PHU-20 and replace with PHU-25, accepting the longer lead time." The facts are in [the shoulder under load](developments_plans/ADR-006-shoulder_motor/under-load/README.md). Nothing is measured; where EYOU publishes nothing, Harmonic Drive's joints of the same sizes are the guide.

**The brake is the last resort** (owner, 2026-12-31), so no line here counts it as its answer. It is asked for after an emergency stop, a fault or a power cut, and while the arm is off.

**Verdict: the risk is not too high, keep the PHU20.** The owner keeps it at this stage (2026-12-31).

- **Leaving out the brake's own two lines, M1 and M10, nothing alarming is left for either motor.** The highest S is then 7, for meeting something hard at speed (M5), and it is the same for both.
- **What a PHU25 would make rarer is a nuisance, not a danger:** a motor that switches itself off while it holds the arm stretched out (M3). A small step down at the end of the move does more, for either motor, and costs nothing.
- **The two alarming lines, M1 and M10, it leaves as they are.**
- **If the PHU20 proves wrong after all,** a PHU25 is bought then: 2,680 CNY, two milled parts made a second time if they are there already, and months of waiting. Changing now costs the redrawing for certain, and no date for a PHU25 is known.

| | What goes wrong | What follows | S | PHU20: O and D | PHU25: O and D | What it rests on | Verdict |
|---|---|---|---|---|---|---|---|
| **M1, alarming** | The shut brake slips under the stretched arm with 2 kg | the arm sinks with the power off, onto a hand that is under it | **9** | 2 (a), 8 | 2 (a), 8 | EYOU gives no figure for either brake. Asked are 50 N·m at the most, less what the gear's friction holds. Harmonic Drive's joints of this size hold 61 and 90, and EYOU's own arm asks 54 N·m or more of the same joint and is to keep its pose without power. The PHU25's brake weighs 0.19 kg, the PHU20's 0.16: it may hold little more | **no reason to change the motor. The bare joints show it first:** each of the two pushes against its own shut brake, up to 1.3 times the load, and the stronger one goes to the shoulder ([how](developments_plans/ADR-006-shoulder_motor/under-load/README.md#the-joint-tries-its-own-brake)). **Then the arm itself:** at its first power-off with a load it stands stretched out a few centimetres over foam, 2 kg in the gripper, for an hour, with a mark across the joint. Until that mark has held, nobody reaches under a loaded arm. Switched off, the arm stands at its rest pose, where the brake holds 10 to 16 N·m |
| **M10, alarming** | The 48 V die without a warning while the arm is stretched out with 2 kg | every joint lets go. The brakes bite after 0.15 s and slip until they have caught the arm: the tool falls 110 to 190 mm, up to 300 if it was going down, onto a hand that is under it. One that lies on something gets 500 to 900 N, where 140 are allowed. The brakes help it only if it is more than some 100 mm lower ([`bite.py`](developments_plans/ADR-018-v3/spring/bite.py)), so S takes no credit for them | **9** | 2 (a), 10 | 2 (a), 10 | simulated with the two brakes of Harmonic Drive's ([`fall.py`](developments_plans/ADR-018-v3/spring/fall.py)). What is left for it: the 48 V supply, the main fuse, the trunk, and the main switch turned off while the arm is on. The mains alone is bridged by the UPS, and every stop brakes with the motors first | **no guard: the owner took this fall as it is on 2026-12-28,** when our pages gave 45 to 115 mm, the way until the brakes bite. The rules stand against it: no hand between the arm and the bench while it is on, and the stop button before the main switch ([`safety.md`](safety.md#rules-for-running-it)) |
| M11 | The brakes bite on the falling arm, as in M10 (the owner's question, 2026-12-31: "did you account for braking force?") | a knock through the gears: 106 to 143 N·m in the shoulder's, 54 in the elbow's, 21 in J5's, if the brake holds in full at once; less if it takes some 20 ms | 7 | 2 (a), 7 | 2 (a), 7 | by sum ([`bite.py`](developments_plans/ADR-018-v3/spring/bite.py)). EYOU lets the PHU20's gear take 102 at each start and 182 in a rare shock, and warns of brakes that shut on a loaded arm that moves. A brake slips, so its knock does not grow with the speed, only with what it holds | none: within what the gears take, for something rare. The stop button does not do it: there the motors bring the arm to a stand before the brakes shut. A brake of 120 N·m would reach the 182 |
| M2 | It cannot lift 2 kg | the arm stops with a fault | 4 | 1, 1 | 1, 1 | asked are 73 to 85 N·m with friction, counted at the output. The motor gives 258 at its peak; the 94 of today are our own limit. The teeth see 50 of the 102 that they may at each start | none |
| M3 | With the brake open, the motor gets too warm as it holds the arm stretched out for long | it switches itself off at 86 °C: the job is lost, and only the last resort, the brake, holds the arm | 4 | 4, 1 | 2, 1 | after lifting 2 kg a PHU20's motor comes to 76 to 111 °C, a PHU25's to 66 to 89. If things go badly, the PHU20 is off 36 minutes after a cold start and 6 after the hardest job, the PHU25 after 3 hours and 80 minutes. The aluminium arm is in that sum as a heatsink | **a small step down ends the move,** 0.1° at the shoulder and at the elbow: the gears' friction then carries a part of the arm, and the shoulder's motor stays at 51 to 61 °C for good, by sum. O is 1 for both then. The first arm shows it, and it goes into the engine. If it does not help, the arm goes to its rest pose before it waits, where the shoulder carries 10 to 16 N·m |
| M4 | The same in a job | the same | 4 | 2, 1 | 1, 1 | the hardest job on record: 47 %, the motor near 67 °C in a room of 25 | none |
| M5 | The tool meets something hard at speed | a gear takes more than it may, and the joint is replaced | 7 | 3 (a), 3 | 3 (a), 3 | PHU20: from 36° a second on if the shoulder turns alone, 26 with base and elbow; jobs turn it at up to 42. PHU25: 62 and 30, and then the elbow's gear gives | none new: the rules for speed and for the look after a knock are in [`safety.md`](safety.md#avoiding-a-crash) |
| M6 | A low torque limit does not move the arm: its zero in doubt, the search for its zeros, J1's hardest move | it waits for a person | 4 | 3, 1 | 3, 1 | every limit counts the gear's loss as a share, 30 %. Most of it is a fixed amount: 23 N·m in Harmonic Drive's joint, 31 in the next size, so a PHU25 is worse here | none: a figure. The friction is read on the first bare joint of each size, and every limit goes up by it |
| M7 | The loaded joint swings by itself while it moves | 5 to 6 mm at the tool, and 137 N·m in the gear | 5 | 10, 1 | 5, 1 | position from the output's encoder, with EYOU's gain of 48 as shipped; two sums agree | none: a setting. A gain of 20 and the feed forward go in before a joint carries the arm |
| M8 | It sticks while creeping | jumps under 0.1 mm at the tool | 2 | 10, 5 | 10, 5 | simulated with the friction of M6 | none |
| M9 | The arm or its tools get heavier | M3 comes sooner | 4 | 3, 1 | 1, 1 | 2 kg in the gripper stand at the PHU20's rated 50 N·m, and at 53 with all that the skin may weigh | none: the load stays at 2 kg, and `arm/sizing.py` counts what is added |

**How much room there is,** by what a line asks for and what the PHU20 should give, in N·m at the output:

| | Asked for | The PHU20 gives | Room |
|---|---|---|---|
| Lifting 2 kg, stretched out (M2) | up to 87 | 258 at its peak | 3 times |
| A long hold after a small step down (M3) | 35 | 86 for good | 2.5 |
| The hardest job on record (M4) | 40 | 86 for good | 2 |
| The gear's teeth at each start | 50 | 102 | 2 |
| **The shut brake (M1)** | **50** | **61 to 90, if it is like Harmonic Drive's; EYOU gives no figure** | **1.2 to 1.8** |

**So the brake is the one place where the design rests on the quality of the motor.** The owner, 2026-12-31: "understanding the risk, and design for it would be the first step to actually test", and "if safe margin is needed then I'd overengineer rather than gambling on the quality of the motor." That the first arm shows whether the brake holds, as M1 has it, is no such margin. **Weighed for v3, as one of the solutions (owner, 2026-12-31): a spring at the shoulder that carries a part of the arm.** One from a catalogue finds room and leaves the shut brake 24 N·m at the most, so at least 2.5 times what it needs in place of 1.2 ([mechanical's study](developments_plans/ADR-018-v3/spring/README.md); the sum over all poses: [`balance.py`](developments_plans/ADR-006-shoulder_motor/under-load/balance.py)). It brings lines of its own:

| | What goes wrong with a spring | What follows | S | O, D | Verdict |
|---|---|---|---|---|---|
| **G1, alarming** | A finger is where the spring's holder passes its pin, or where the chain runs in, as the arm comes upright | it is crushed | **9** | 2 (a), 1 | not shut out: a cover would need a slot over the whole travel. The rules for running the arm are all that stands against it |
| **G2, alarming** | Somebody takes the joint or the upper arm off and does not know that the spring is drawn | up to 29 J come free, and 80 N are left even upright | **9** | 2 (a), 7 | the manual's first step for it, and words on the tube |
| **G3, alarming** | Chain, pin or bearing breaks, or the screw of the block works loose under the shell | the chain's end whips. The brake is back at what it carries today | **9** | 1 (a), 1; the screw 2 (a), 8 | a chain far stronger than it has to be; glue in the thread, and a mark on the screw that is looked at whenever the shell is off |
| G4 | The spring breaks or grows weak | the brake gets back what is lost, 3 N·m for each tenth | 5 | 2 (a), 8 | a look at the motor's current while the arm holds still, once a month |
| G5 | The brake is opened with nothing in the hand and the elbow folded | the arm may go up, not down: 21 N·m against some 23 of friction | 5 | 3 (a), 3 | a word on the page that opens a brake |
| G6 | A program does not know of the spring | the search for the zeros pushes up to 28 N·m too hard one way, and does not move the other | 4 | 1, 1 | the spring stands in the model, which these programs read |

**So a spring makes one alarming line rarer, M1, and another milder, M10: some 50 mm of fall in place of 190. And it brings three. It is optional (owner, 2026-12-31): all of it is screwed on and comes off again.** The metal gets one thread for it now, and nothing else is made ready. It is built only if the brakes prove too weak: both joints slip in their trial on the bench, or the mark of M1 moves. That is margin kept in reach, not a gamble: no part of the arm is made again for it ([ADR-018](developments_plans/ADR-018-v3/README.md)). While it is off, none of its lines is there. [An independent review](developments_plans/ADR-018-v3/spring/review.md) came to the same.

**What would turn the verdict:** a brake that holds less than 50 N·m by EYOU's own word while the PHU25's holds more, a load over 2 kg, or a longer arm.

**M6 and M7 are faults of our set-up, not of the motor.** They hold for either size, and no part changes for them.

## The search for the zeros

**What it is to do:** find every joint's zero from any pose, with nobody needed, and meet nothing on the way.

**The way weighed** is "up first" of [ADR-016](developments_plans/ADR-016-safe_zero/README.md), software's study: the shoulder turns until the upper arm feels upright, then the elbow until the forearm does, then J1 looks for its mark, then down past the marks of shoulder and elbow. Each joint may use the weight it holds plus 5 N·m. The facts and counts below are that study's; I ran its count from the hard starts again on 100 poses each, and it agrees.

**How often it runs.** By EYOU's papers a joint keeps its angle through power off. Then a search runs only after a joint or a control board was changed: a few times in the arm's life, and somebody is at the arm then. No real joint has shown it. If it does not hold, the search runs at every start, and every O below goes to 10. That reading is first on the bench's list.

### Alarming

| | What goes wrong | What follows | S | Why | O | What shows it | D | Answer |
|---|---|---|---|---|---|---|---|---|
| A1 | A person is at the arm while it searches, and a joint presses on what is in its way | today's way: up to 150 N, and held. Up first, by sum, at the far end of what turns: 7 to 34 N if the gear loses the 30 % we assume, up to 49 if it loses nothing; going down up to 51, or 57 if it loses nothing, as the arm's weight presses too: most where the shoulder goes level to take its zero, the elbow folded up. Nearer the axis it is more. 65 N are allowed for a face | **9** | the arm feels no push; after a repair the person who did it stands at the arm | 2, from how often a search runs | nothing before the push; after it the joint falls behind and stops | 8 | **the grip, which is there in hardware:** a search with somebody at the arm runs with the grip held. S comes down to 4 once a real joint has pressed a scale with less than 65 N, lifting and going down. Only then the plug with the two bridges may take the grip's place |
| A2 | A joint may push harder than the search believes | A1 with today's push | **9** | the low limit was never asked for, or reckoned from a wrong pose or load; the joint does not take it | 2 (a) | that a joint took what it was told: its own word within 0.1 s, or the board stops the arm. That the right figure was asked for: nothing | 8 | the same grip. In the program: no joint moves in the search before its low limit is asked for and it has said so, shown by the way's check. On the bench: a new limit taken while the joint moves |
| A3 | A finger lies between upper arm and forearm as the elbow turns | sheared: at an edge near the axis 5 N·m are enough | **9** | the two pass each other at 3 mm | 1 | nothing | 8 | **not the search's own:** every job does this, with more torque. It goes to the arm's own table, where distance, the grip and those edges are weighed. Here: the lights blink before the first move |
| A4 | The gripper holds a cup of powder when the arm goes up | the forearm ends pointing up, so the cup is turned over by 108 to 180°: all its powder lies on the bench and the arm, with nobody there; near anything hot it burns | **9** | the wrist cannot make up for it; the way up was made for an empty hand | 1 (a): a zero lost in the middle of the powder job | nothing shows it to anybody. The arm could know: the job's record says what it holds, and the gripper's motor stands on something | 8 | **shut out by the way itself: an arm that holds or touches something does not go up by itself.** It waits for a person. Either witness is enough to wait: the job's record, or jaws that are neither open nor shut. Shown by the way's check in the simulator, with the cup held |

### Normal

| | What goes wrong | What follows | S | Why | O | What shows it | D | SxOxD | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| N1 | J4 or J6 was built in a whole turn off | its wires are twisted and wear out early, inside the arm | 6 | built in without its pin | 2 (a) | the stripe on the earth wire, to whoever looks | 6 | 72 | **a look, which is there:** the stripe is read after any wrist joint is built in |
| N2 | Something stands in the arm's circle that the drawing does not have: a shelf, a lamp, a print on the plate, a thing left there | pushed or scraped with up to 50 N | 4 | the way was counted against the bench as drawn | 3 (a) | the joint falls behind and stops | 3 | 36 | none. The room goes into the set-up page: 350 mm round J1's axis, 1 m high, kept free |
| N3 | A motion sensor is wrong or its board askew, or two of the three alike T boards are taken for each other | another pose is taken for upright; the shoulder's limit opens when it should not, and its rear stops get more than they stand | 7 | a screw left out, a part gone, a board set up for the wrong place | 1 (a) | of the board behind the shoulder: its own lean, before the first move. Of the upper arm's: the arm stops on its way | 3 | 21 | none new. The board behind the shoulder stands upright however the arm lies, so more than 8° of lean there keeps the arm on its brakes before anything moves. The upper arm's board has nothing to be held against while the shoulder's zero is lost. Simulated with that one 10, 15, 25 and 180° askew, ten starts: no wrong zero was taken. Shoulder or elbow fell behind, as their limits are reckoned from the wrong pose, or at the latest the elbow's magnet mark and gravity disagreed. The arm ended on its brakes each time; once it had touched the bench |
| N4 | A wrist joint was built in without its pin | up to 10° wrong, 3 to 16 mm at the probe's holder | 3 | the arm cannot feel the pin | 2 (a) | the probe's slow fetch touches and stops | 3 | 18 | none |
| N5 | The way up meets a holder or the bench | a touch of 7 to 34 N; the joint goes back 5°, shuts its brake and waits | 3 | up to 0.4 of 100 starts within 60 mm of something, the printed skin on | 2, counted | the joint falls behind | 2 | 12 | none |
| N6 | The arm holds more than the program believes: a load in the gripper, or a tool that did not say it is on | the shoulder cannot lift it, or sinks as its brake opens; it stops and waits. By the simulator the gripper, forgotten, is just held; with 1 kg the flange sinks by 96 mm before the brake shuts, with 2 kg by 204 | 4 | stopped in the middle of a job; a tool's board that does not answer | 2 (a) | the joint falls behind | 1 | 8 | none: a load in the jaws makes the arm wait by A4, and a tool alone is held |
| N7 | J1 turns the wrong way round to its mark | it comes to its rubber stop softly and turns back | 1 | nothing says on which side the mark is | 5 | the stop | 1 | 5 | none |
| N8 | The way up meets the arm's own skin | a shell is touched with up to 34 N | 3 | the counts leave the skin out; without it 2 of 320 poses met the shoulder's board | **(a)** | the joint falls behind | 2 | | none, but counted again with the skin once its shells are drawn again |
| N9 | **The limit against itself:** the gear loses more than the 30 % that every limit allows for | the arm does not lift itself from level, or a joint does not move at all, and the search ends waiting for a person | 4 | most of the loss is a fixed amount: 23 N·m in Harmonic Drive's joint of the shoulder's size, where the search leaves 7 for it | 2: at every search, if our joints are like that one | at once | 1 | 8 | none: M6 above |
| N10 | The arm stopped in the middle of a print, and its nozzle is frozen into the plastic | it pulls at the print with up to 34 N, or stands still at once | 4 | the hotend went cold where it stood | 1 (a) | the joint falls behind | 2 | 8 | none, and no warming by itself: it waits, as A4 has it. The print is lost already |
| N11 | J1's magnet or its sensor is gone | J1 turns all round and finds no mark; it waits for a person with the pin | 4 | the way has this one mark | 1 (a) | the search ends without it, at once | 1 | 4 | none: seen and replaced |

### What the weighing changed

- **Where I differ from the designer:**
  - **A1:** the study takes the low limit as the guard and S as 4. A sum does not bring S down. Until the scale has shown it, the guard is the grip.
  - **A2, N6, N8 and N9** were not in the study's table.
  - **A4 and N10 were not in mine.** Software found both after I had weighed: the cup turned over, and the frozen nozzle. For the nozzle the study warms it first; I do not take that: a heater switched on with nobody there, for a print that is lost.
  - **N3:** a difference between the two boards that the way rests on has to stop the arm.
  - **N1:** the study has "none"; it is silent and inside the arm, so it gets its look.
- **The gear's loss, looked into when software asked for higher limits:** the 30 % are in every limit already, as the motor is told the wanted torque over 0.7. So the arm does lift itself from level, and nothing goes up. **Set right on 2026-12-31:** that holds only for a loss that is a share. Most of it is a fixed amount, so software was right to ask, and the limits do go up, by the friction that the first joint shows (M6). What had been left out is the other side: a better gear presses harder than reckoned, and so does the arm's own weight on its way down. Both are in A1 now.
- **A2, set right:** I had written that nothing shows a joint that ignores its limit. The board does, within 0.1 s. Software found the one hole in that, limits that change all the time, and closed it.
- **Against today's way,** each joint straight to its mark: that meets something in 8 to 82 of 100 starts near something, by the order of the joints, and J1 sweeps the bench stretched out. Up first takes these lines away without a new part.
- **Coded magnets at J1** would mend N7 and one line of S 2, touch none of the alarming ones, and bring a new line: their field at the shoulder joint's own sensor, 1.7 mT by sum where 0.2 is kept today. Not taken.
- **For the guards' table after v2's cut:** today's check of gravity against the joint, 8°, doubts a zero that is right in 3 of 1,000 arms, by the study's sum. That is its line against itself.
- **To the bench:** a joint says where it stands when its power comes back, which the bench's list in [`todo.md`](todo.md) has; what the gear loses, from the motor's torque while a joint lifts a weight and while it lowers it; and from ADR-016, section 6: the scale under 65 N both ways, a new limit every 20 ms, two boards feel upright alike.

## The hot tool after a stop

**What the circuit is to do:** the emergency stop takes the arm's drive away, and the hot tool's 24 V with it. Software tried it on v2's power box with every part and every thin wire broken in turn (`python sim/stop.py`, 2026-12-30). The arm's half holds with any one part broken. The hot tool's half does not in eight cases, and nothing is added for them.

| | What goes wrong | What follows | S | Why | O | What shows it | D | SxOxD | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| H1 | The hot tool's 24 V go 1.6 to 3.6 s after the button, not at once | its board goes on holding the temperature that it was told, for so long. The nozzle stays hot for minutes after any stop | 2 | contact 23-24 of the safety relay stuck shut, or one of six pairs of thin wires to the control board touching | 2 (a) | three of the seven cases the control board finds at the next start; the other four nobody | 8 | 32 | none. One more condition in the watch would take five of the eight away and change nothing for anybody |
| H2 | The hot tool's relay K4 has welded: its 24 V stay on until the main switch | its board stays awake, and stops heating 1 s after nobody tells it a temperature | 3 | the tool's board takes 60 to 100 A for 0.1 ms each time K4 closes; its contact stands 80 A for 5 ms (paper) | 2 | the control board tries K4 before each start with a hot tool, and does not heat | 3 | 18 | none |

- **Why S is low:** on its own board the heater has two more switches, one after the other. One regulates. The other opens without any program, above 320 °C or when the program's beat stops ([its page](../Hardware/boards/hotend-board/README.md)). So one broken part in the power box leaves a heater that is still held.
- **That board's program is not written yet.** The 1 s of H2 is one of the things it has to keep, on that page.
- **A heater that nobody holds any more,** as with its sensor slipped out, is another line, of S 9. It is weighed with the guards after v2's cut, and K4 is one of them.
