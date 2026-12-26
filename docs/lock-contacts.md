# The tool lock, contact by contact

Where two parts of the lock touch: how hard they press, how they wear over the years, what a hard hit does, and what each part is made of. How the lock works is in [`tool-change.md`](tool-change.md), why it is built that way in [`mechanics.md`](mechanics.md).

**Nothing here has been measured.** Forces and stresses are sums from the drawing. Wear is counted with handbook figures that are good to a factor of ten either way, so every "after so many changes" is an estimate. `python CAD/lock_contacts.py` prints each contact in full, with where each figure comes from; it takes two minutes.

**The measure is 20,000 tool changes,** ten a day for five and a half years.

## The answer

- **Nothing in the lock breaks in use,** and in the hits looked at only a tool's screw bends: when a tool falls on it, or when the ring jams at its head. What gets the lock in the end is wear and settling.
- **Of 23 places, 16 last** the 20,000 changes by sum, four of them only if they are greased or if the heights come out as drawn. Six are not shown either way, and one is only touched in a fault.
- **The weak spots sit mostly on the lock ring.** It is not ordered yet, and one redraw of that one part answers four of them.
- **One thing does not work as drawn:** the tool has to slide in its holder, and bare aluminium on bare aluminium does not.

![Where each contact is](pictures/lock/contacts.png)

## What could change

Nothing of this is in the drawing, but for the gold in the last row but one. "x0.88" means a part stands 0.88 times what is asked of it: under x1 it is too weak. "Costs" is what it asks of the making; prices were not looked up.

| What is wrong | The change | What it gives | What it costs |
|---|---|---|---|
| **The latch wears unseen** (5). It is a step of 0.2 mm in soft steel, and the harder screw heads cross it twice in each change. The middle estimate is 0.06 mm lost, the worst 0.19, dry all of it in about 2,000 changes | **Lock ring of 42CrMo4, bought quenched and tempered, and nitrocarburised after milling:** a salt bath that leaves a hard black skin | the skin is harder than the heads, so the wear goes to the heads, which are cheap and changed with a key | a dearer steel, slower to mill, and one more step at the shop. It takes the place of the blackening |
| **A hard knock bends the ring** (23): 403 MPa at the most J6 stands, 42 N·m, and the steel yields at 355. From 21 N·m on it may stay bent, and nothing tells the arm | the same steel yields at 750 MPa | x1.86 instead of x0.88 | none beyond the line above |
| **"Shut" from the switch does not mean latched.** It says so from 2 to 3.5° on, the seats end at 2.3° | **the ring's seats 1.2° longer, and the step the switch feels 1° earlier** | "shut" means that the heads are in their seats. No second switch, no wire | another outline on the same part, a slightly steeper ramp, and a rule for setting the switch by hand: the ring pushed towards it, or a latched ring may read as open |
| **The locked ring stops against the tool's screws** (11, 13), whose narrow seat in the tool plate is at its limit from tightening alone | **the ring stops on the spring posts** at both ends, as it does already when it opens | J6's push no longer reaches the screws | nothing: two angles of the ring's slots |
| **A tool may jam in its holder** (15, 16). In the simulator nearly every change goes well up to a friction of 0.4, many stop at 0.6 and all at 1.0. Bare aluminium on itself has 1 and more by the handbook. The tool stays held each time | **a dry film of PTFE from a can** on the recess, renewed when worn | such films are said to have 0.1 to 0.2; not looked up, so the fourth test decides | a can on the parts list, and somebody has to renew it |
| | or the holder's plate hard anodised with PTFE in it | the same, for longer | a finish on a part that stands on the bench |
| | or the holder's plate milled from POM, a slippery plastic | slides by itself for good, no aluminium dust | 25 times softer: thicker plate and studs, a new drawing |
| **A holder that is off its place both ways** brings a lever end down on a stud; one 1 mm too low lets it slip over | each stud 0.55 mm further to the side, and 1 mm higher | 1 mm off and 0.8° turned at once, just, and 1 mm too low, by sum | the ring passes 1.2 mm over the studs, not 2.2. Same plate, same clampings |
| **The springs' life hangs on their make** (22): 91,000 changes as drawn, 16,000 if the heights come out badly | **springs from a maker who states DIN EN 16983** | the sums hold for such springs only | a dearer pack |
| **The gold on the pads may wear through** (19). They are drawn with hard gold already: by the handbook 540 to 740 changes of the 10,000 one tool sees ([its page](../Hardware/boards/pad-board/README.md)) | **a drop of contact lubricant** on the pads | up to ten times as many | a line on the parts list, and somebody has to renew it |
| **Dry steel jams** from a friction of 0.21 on | one grease with MoS2 on ramps, seats, posts and hub; thin oil on balls and rollers | the ring turns with x1.3 to spare | two lines on the parts list, which has none yet |

**What the designer would take:** one redraw of the ring, in the better steel with the hard skin, with the longer seats and the stop on the posts; the can of PTFE; the lubricant on the pads; the studs; the springs; the grease. The ring's new shape was tried by sums, and a second reader went over them: the screw heads go in as surely as today,
J6 turns it with nearly the same torque, and its stress goes from 207 to 212 MPa as J6 turns it and from 285 to 306 if it jams. Two other shapes were tried and dropped: seats 2° longer, where the ramp runs into the keyhole and one lock in eight would not let the heads in; and a flat on the latch's ridge, which makes the ramp too steep.

**One doubt about the hard skin:** it is only 0.01 to 0.02 mm thick, and the rim of a screw's head presses a track of 0.04 mm into the steel under it. The skin may crack along that track. On the ridge, which is the latch, it is pressed far less. The first test below shows it.

**Left alone:** the shoulder screws, the tool flange, the tool plate, balls and rollers. They pass in use, and in the hardest knock their seats settle by some thousandths of a millimetre, which the touch at the reference ball takes out.

## Each contact

Loads and stresses stand in this order: at rest or in use, the most in a change, the hardest hit; a dash where one of them does not apply. The last figure, after "of", is where the softer side takes its first mark: a little over it, it settles by some thousandths of a millimetre and then bears. It is not where it breaks.

| # | Contact | Softer side | Load | Stress, of the first mark | After 20,000 changes | Who notices |
|---|---|---|---|---|---|---|
| 1 | ball on roller, six places | both hard steel | 115, 212, 688 N | 3.6, 4.3, 6.4 of 4.2 GPa | lasts. A dent of 0.001 mm from the hardest knock | the touch at the reference ball |
| 2 | roller in its pocket | flange | 82, –, 487 N | 224, –, 546 of 492 MPa | lasts | the same |
| 3 | ball in its cone | tool plate | 163, –, 973 N | 244, –, 597 of 492 MPa | lasts | the same |
| 4 | head on the ramp | ring | 122 to 159, 199 N | presses itself a track of 0.04 mm at once | lasts: the ramp only leads the head | nobody, and it does not matter |
| 5 | **head on the ridge: the latch** | ring | 159, 199 N | the same | **not sure:** half the latch lasts 5,000 to 530,000 changes, 53,000 at the middle | nobody. J6's torque would show it |
| 6 | head in its seat | ring | 154, 193, 509 N | 14, 17, 45 of 355 MPa | lasts | – |
| 7 | spring on the ring | ring | 122 to 159, 199 N | beds in by less than 0.001 mm | lasts | – |
| 8 | springs on post and wall | flange | 10 to 30 N sideways | sinks by less than 0.001 mm | lasts greased | J6's torque turns ragged |
| 9 | ring's bore on the hub | flange | 0, 100, 205 N | 21 of 492 MPa | lasts greased: 0.02 mm. Dry 0.17 | nobody |
| 10 | ring's stop, open: the posts | flange | up to 605 N on three | 216, one alone 374, of 492 MPa | lasts | – |
| 11 | ring's stop, locked: the screws' necks | ring | 114 to 202 N each | 492 of 635 MPa | lasts itself, but loads 13 | – |
| 12 | open ring on its washers | washer | 122 N | 10 MPa | lasts | – |
| 13 | **shoulder screw on the tool plate** | tool plate | 1,875 N from tightening | 265 from tightening, 401 to 584 with J6's push, of 386 MPa | **not shown:** the screw may lose its pull | nobody |
| 14 | lever end on a stud | stud | 56, 205, 465 N | 403, 773, 1,165 of 932 MPa | lasts. A flat on the stud, 1 mm wide | seen from outside |
| 15 | **tool on the recess's floor** | both aluminium | 10 to 30 N | under 1 MPa | **not shown:** it may jam, and its dust lies under balls and pads | the arm, at the change |
| 16 | **lobes on the recess's wall** | both aluminium | 0, 160 N with the holder 1 mm off | 564 of 492 MPa | **not shown,** as 15 | the arm, at the change |
| 17 | head in the mouth of its way | flange | 0, 90 N | scores the bevel | lasts | seen |
| 18 | what lands on the holder in a fault | both aluminium | 205, 420, 600 N | a nick of under 1 mm² | – | the fault is noticed, the nick only by looking |
| 19 | **spring pins on the gold pads** | the pads | 1.2 N | 903 MPa on a spot of 0.04 mm | **not shown** | the tool's resistor reads unsteady |
| 20 | spring pin in its sleeve | – | 0.3 to 1.2 N | – | **not sure:** its maker's million strokes are straight ones; here it is also pushed sideways | as 19 |
| 21 | switch's lever on the ring's bore | the lever | 0.8 N | – | lasts on a milled, greased bore | the arm, at the next change |
| 22 | **the disc springs** | – | 122 to 159 N | 845 to 1,400 MPa | lasts x4.6 as drawn, x0.8 at the bad end of the heights | nobody. J6's torque would show it |
| 23 | the lock ring itself | ring | – | 202, 285 if it jams, 403 of 355 MPa | lasts in use. The hardest knock may bend it | nobody. J6's torque would show it |

## Hard hits

- **A knock on the tool.** From about 7 N·m a ball begins to lift. At 17 N·m everything holds, the ring with x1.22. At 42 N·m, the most J6's bearing stands, the ring passes its yield, and balls and rollers settle by about 0.001 mm. The lock stays shut.
- **The arm comes down on a holder that is full or off its place:** 205 N at most. A nick; the arm notices and stops.
- **The 48 V die as a tool slides in:** over its place the tool lands with up to 420 N, a press that the lock's ring and screws do not feel. A little earlier the wrist lands on the holder's plate with 500 to 600 N. Nothing of that goes through the lock, but the base joint's bearing is a fifth over its limit for some hundredths of a second.
- **The ring jams and J6 pushes with all it has:** the studs take it, with a flat of 0.2 mm. If it jams at a screw's head, that screw bends.
- **A tool dropped from 0.3 m onto a screw's head** bends the screw or sinks its seat. After any fall: the three heads' heights with a calliper, a new screw where one leans, the tip measured again.
- **A grain under a ball:** up to 0.3 mm thick the lock shuts over it, and the tip is up to 0.5 mm off. A soft one leaves no mark, sand leaves pits. So oil on the balls, not grease.

## The tests that settle it

The finished arm runs the first four by itself, at one holder, in about two hours.

1. **J6 opens and shuts its own lock 1,000 times** and writes down its torque. The torque from 5 to 16° is the friction, the bump before it is the latch. Wear goes with the square root of the count, so 1,000 turns show 22 % of what 20,000 do. Good if the bright land on each ridge is under 0.32 mm wide afterwards and the friction stayed under 0.15.
2. **The pads** in the same run, with a look at 100, 300 and 1,000. Good if the readings stay steady and no grey nickel shows.
3. **The screws' seats:** a paint line over each head and its height, before and after. Good if no line has turned and no head has moved by more than 0.02 mm.
4. **The recess:** a tool put back 1 mm high and 1 mm off, twenty times. Good if it slides home every time.
5. **The knock,** by hand: 10 kg on a bar at 0.43 m, in six directions. Good if the tip comes back within 0.02 mm.

The springs' life is not settled by any of them: 20,000 turns would take J6 28 hours and prove one set.

## Not known

- The real friction and wear. The tests give them.
- How far a ring that has passed its yield stays bent.
- What a lever end of the ring does when it comes down on a stud as the 48 V die. That can happen only in a very short part of the way, and is not summed.
- Whether the shops offer the hard skin or the hard gold, and at what price.
