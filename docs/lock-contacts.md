# The tool lock, contact by contact

Where two parts of the lock touch: how hard they press, how they wear over the years, what a hard hit does, and what each part is made of. How the lock works is in [`tool-change.md`](tool-change.md), why it is built that way in [`mechanics.md`](mechanics.md).

**Nothing here has been measured.** Forces and stresses are sums from the drawing. Wear is counted with handbook figures that are good to a factor of ten either way, so every "after so many changes" is an estimate. `python CAD/lock_contacts.py` prints each contact in full, with where each figure comes from; it takes two minutes.

**The measure is 20,000 tool changes,** ten a day for five and a half years.

## The answer

- **Nothing in the lock breaks in use,** and in the hits looked at only a tool's screw bends: when a tool falls on it, or when the ring jams at its head. What gets the lock in the end is wear and settling.
- **Of 23 places, 16 last** the 20,000 changes by sum, five of them only if they are greased or if the heights come out as drawn. Five are not shown either way, one is only touched in a fault, and one does not last: the small spring pins (20). Their board, the contact block, is changed after 10,000.
- **The latch, the ring's strength and its stop were the weak spots.** The lock ring is drawn anew for them, in better steel and with a hard skin. By sum all three hold now; the skin is what the first test has to show.
- **One thing needs care for good:** the tool has to slide in its holder, and bare aluminium on bare aluminium does not. A dry film on the holder does that, and somebody has to renew it.

![Where each contact is](pictures/lock/contacts.png)

## What was wrong, and what is drawn now

"x0.88" means a part stands 0.88 times what is asked of it: under x1 it is too weak.

| What was wrong | What is drawn now | What it gives | What it asks |
|---|---|---|---|
| **The latch wore unseen** (5). It is a step of 0.2 mm, it was in soft steel, and the harder screw heads cross it twice in each change | **a lock ring of 42CrMo4, bought quenched and tempered, and nitrocarburised after milling:** a salt bath that leaves a hard black skin | the skin is harder than the heads, so the wear goes to the heads, which are cheap and changed with a key. Half the latch lasts x9 at the middle estimate | a dearer steel, slower to mill, and one more step at the shop. Nothing is cut after it |
| **A hard knock could bend the ring** (23) at the most J6 stands, 42 N·m, and nothing would have told the arm | the same steel yields at 750 MPa | x2.0 instead of x0.88 | none beyond the line above |
| **"Shut" from the switch did not mean latched** | **the ring's seats longer, their edges turned by 6° so that a head's two sides leave together, and the switch on a bridge that is set with a key and can only slide** | the switch says "shut" when 1.3 to 2.8° are left, and by then the heads are in their seats, but for about one lock in 10,000. No second switch, no wire | the switch is set again, with an 8 mm key, a washer and a meter, whenever the flange or the switch was off |
| **The locked ring stopped against the tool's screws** (11, 13), whose narrow seat in the tool plate is near its limit from tightening alone | **the ring stops on the spring posts** at both ends | J6's push no longer reaches the screws | nothing |
| **A tool may jam in its holder** (15, 16). In the simulator nearly every change goes well up to a friction of 0.4, many stop at 0.6 and all at 1.0. Bare aluminium on itself has 1 and more by the handbook. The tool stays held each time | **a dry film of PTFE from a can** on the recess | such films are said to have 0.1 to 0.2; not looked up, so the fourth test decides | somebody has to renew it. If that is a nuisance: the holder's plate hard anodised with PTFE in it, or milled from POM, a slippery plastic, 25 times softer and so thicker |
| **A holder off its place both ways** brought a lever end down on a stud; one 1 mm too low let it slip over | each stud 0.55 mm further to the side, and 1 mm higher | 1 mm off and 0.8° turned at once, just, and 1 mm too low, by sum | the ring passes 1.2 mm over the studs, not 2.2 |
| **The springs' life hangs on their make** (22): 94,000 changes as drawn, 16,000 if the heights come out badly | **springs from a maker who states DIN EN 16983** | the sums hold for such springs only | a dearer pack |
| **Dry steel jams** from a friction of 0.21 on | one grease with MoS2 on ramps, seats, posts and hub; thin oil on balls and rollers | the ring turns with x1.3 to spare | two small tubes |

**The gold on the pads may wear through** (19), and nothing is changed there. They have hard gold already: by the handbook 540 to 740 changes of the 10,000 one tool sees ([its page](../Hardware/boards/pad-board/README.md)). A drop of contact lubricant would make that up to ten times as many. But a tool in its holder lies with its pads open and face up, and powder would stick to the lubricant. So the pads stay dry.
**The pins' tips go first.** They meet every tool, and always with the same spot: by the same handbook the 0.5 µm of gold on a large pin is through after 5 to 226 changes, 23 at the middle. The small ones, for CAN and "tool present", have half as much gold: about 7 at the middle. That sum hangs on the 0.3 mm by which a pin is taken to slide as a tool comes on; without any slide it lasts far longer. Gold rubbed through is not yet a bad contact: 24 V break through what grows on nickel, "tool present" and CAN carry too little for that.
What decides is a look with a loupe, at pads and pins, the small ones above all, after 100, 300 and 1,000 takings, the second test below. If the tips do not last some hundred changes, a contact block that is quick to change is no help: then it takes other pins.

**If a shop has no such bath,** the same skin made in gas does as well, and more shops have it. **If neither can be had:** the same steel without the skin, and two rings are ordered, as it then wears. The ring is then as strong, and black no longer. What is lost is the latch: the heads are the harder side again, half of the 0.2 mm lasts x4 at the middle estimate instead of x9 and x0.4 at the worst instead of x0.9, and a worn ring means the flange off J6. The grease matters more, and the ridge's bright land is looked at once a year.

**Tried and dropped:** seats 2° longer, where the ramp runs into the keyhole and one lock in eight would not let the heads in; and a flat on the latch's ridge, which makes the ramp too steep.

**One doubt about the hard skin:** it is only 0.01 to 0.02 mm thick, and the rim of a screw's head presses a track of 0.04 mm into the steel under it. The skin may crack along that track. On the ridge, which is the latch, it is pressed far less. The first test below shows it.

**Left alone:** the shoulder screws, the tool flange, the tool plate, balls and rollers. They pass in use, and in the hardest knock their seats settle by some thousandths of a millimetre, which the touch at the reference ball takes out.

## Each contact

Loads and stresses stand in this order: at rest or in use, the most in a change, the hardest hit; a dash where one of them does not apply. The last figure, after "of", is where the softer side takes its first mark: a little over it, it settles by some thousandths of a millimetre and then bears. It is not where it breaks.

| # | Contact | Softer side | Load | Stress, of the first mark | After 20,000 changes | Who notices |
|---|---|---|---|---|---|---|
| 1 | ball on roller, six places | both hard steel | 115, 213, 682 N | 3.6, 4.3, 6.4 of 4.2 GPa | lasts. A dent of 0.001 mm from the hardest knock | the touch at the reference ball |
| 2 | roller in its pocket | flange | 82, –, 482 N | 224, –, 544 of 492 MPa | lasts | the same |
| 3 | ball in its cone | tool plate | 163, –, 965 N | 244, –, 594 of 492 MPa | lasts | the same |
| 4 | head on the ramp | the steel under the ring's skin | 122 to 159, 199 N | presses itself a track of 0.04 mm at once | lasts: the ramp only leads the head | nobody, and it does not matter |
| 5 | **head on the ridge: the latch** | the heads, as long as the skin holds | 159, 199 N | the same | **not sure:** half the latch lasts 18,000 to 1,800,000 changes, 180,000 at the middle; 8,000 to 800,000 should the skin crack | nobody. J6's torque would show it |
| 6 | head in its seat | ring | 154, 193, 509 N | 14, 17, 45 of 750 MPa | lasts | – |
| 7 | spring on the ring | spring | 122 to 159, 199 N | beds in by less than 0.001 mm | lasts greased: 0.03 mm off the spring's rim. Dry 0.3 | – |
| 8 | springs on post and wall | flange | 10 to 30 N sideways | sinks by less than 0.001 mm | lasts greased | J6's torque turns ragged |
| 9 | ring's bore on the hub | flange | 0, 330, 465 N | 31 of 492 MPa | lasts greased: 0.02 mm. Dry 0.17 | nobody |
| 10 | ring's stop, open: the posts | flange | up to 605 N on three | 216, one alone 374, of 492 MPa | lasts | – |
| 11 | ring's stop, locked: the same posts | flange | the same | the same | lasts | – |
| 12 | open ring on its washers | washer | 122 N | 10 MPa | lasts | – |
| 13 | **shoulder screw on the tool plate** | tool plate | 1,875 N from tightening | 265 from tightening, 350 as the head is dragged over the ridge, of 386 MPa | **not shown:** by sum it holds, x1.1, but the screw may lose its pull as its seat settles | nobody |
| 14 | lever end on a stud | stud | 230 at every turn's end, 465 N | 820, 1,165 of 932 MPa | lasts. A flat on the stud, 1 mm wide | seen from outside |
| 15 | **tool on the recess's floor,** by its lobes | both aluminium | 10 to 30 N | under 1 MPa | **not shown:** it may jam, and its dust lies under balls and pads. Bare and dry, up to 0.8 mm of the floor are gone after 10,000 takings | the arm, at the change |
| 16 | **lobes on the recess's wall** | both aluminium | 0, 160 N with the holder 1 mm off | 564 of 492 MPa | **not shown,** as 15 | the arm, at the change |
| 17 | head in the mouth of its way | flange | 0, 90 N | scores the bevel | lasts | seen |
| 18 | what lands on the holder in a fault | both aluminium | 380, 420, 850 N | a nick of 1 to 2 mm² | – | the fault is noticed, the nick only by looking |
| 19 | **spring pins on the gold pads** | the pads, and the pins' tips | 1.2 N | 903 MPa on a spot of 0.04 mm | **not shown** | the tool's resistor reads unsteady |
| 20 | spring pin in its sleeve | – | 0.3 to 1.2 N | – | **the small ones do not last:** their maker lists 10,000 strokes, so the contact block is changed then. The large ones, listed at up to a million: not sure. Those are straight strokes; here a pin is also pushed sideways | as 19 |
| 21 | switch's lever on the ring's bore | the lever | 0.8 N | – | lasts on a milled, greased bore | the arm, at the next change |
| 22 | **the disc springs** | – | 122 to 159 N | 845 to 1,400 MPa | lasts x4.7 as drawn, x0.8 at the bad end of the heights | nobody. J6's torque would show it |
| 23 | the lock ring itself | ring | – | 206, 303 if it jams, 369 of 750 MPa | lasts, the hardest knock too | – |

## Hard hits

- **A knock on the tool.** From about 7 N·m a ball begins to lift. At 17 N·m everything holds, the ring with x2.8. At 42 N·m, the most J6's bearing stands, the ring holds with x2.0, and balls and rollers settle by about 0.001 mm. The lock stays shut.
- **The arm comes down on a holder that is full or off its place:** 380 N at most, straight down. A nick; the arm notices and stops.
- **The 48 V die as a tool slides in:** over its place the tool lands with up to 420 N, a press that the lock's ring and screws do not feel. A little earlier the wrist lands on the holder's plate with up to 850 N. Nothing of that goes through the lock, but the base joint's bearing gets twice its limit for some hundredths of a second ([`mechanics.md`](mechanics.md)).
- **J6 pushes with all it has at the end of the ring's way,** in every change: 465 N at the studs, both together, and up to 1,130 for two thousandths of a second as it comes, with a holder 1 mm off and turned: that is what the holder is counted with. That is J6's limit in `arm/arm.toml` with a gear that loses 10 %, over the ring's lever (`hardest()` in `CAD/tool_mount.py`, `pushed()` in `CAD/ring.py`). The simulator has 17 N·m there for as long as it pushes, against 21 counted here. The holder's plate stands it x1.8 and more, its posts x1.5 with the arm pressing down as well; at that moment a post's end may lift at one edge, and it closes again (`CAD/loads.py`).
- **How hard the arm presses down on a waiting tool** is another load, and is counted by itself: 380 N, the simulator's highest with a holder 1.5 mm off its place (`PRESSES` in `CAD/loads.py`).
- **The ring jams and J6 pushes with all it has:** the studs take it, with a flat of 0.2 mm. If it jams at a screw's head, that screw bends.
- **A tool dropped from 0.3 m onto a screw's head** bends the screw or sinks its seat. After any fall: the three heads' heights with a calliper, a new screw where one leans, the tip measured again.
- **A grain under a ball:** up to 0.3 mm thick the lock shuts over it, and the tip is up to 0.5 mm off. A soft one leaves no mark, sand leaves pits. So oil on the balls, not grease.

## The tests that settle it

The finished arm runs the first four by itself, at one holder. All but the second take about two hours; the second runs on for some hours more.

1. **J6 opens and shuts its own lock 1,000 times** and writes down its torque. The torque from 6 to 17° is the friction, the bump before it is the latch. Wear goes with the square root of the count, so 1,000 turns show 22 % of what 20,000 do. Good if the bright land on each ridge is under 0.3 mm wide afterwards, the skin beside it is not cracked, and the friction stayed under 0.15.
2. **The pads and the pins' tips,** with a tool that is really taken and put back 1,000 times: as J6 turns alone, no pin slides. A look with a loupe at 100, 300 and 1,000, at the six small pins first, and the reading of "tool present" written down at every change. Good if the readings stay steady and no grey nickel shows on the pads. On the tips it may.
3. **The screws' seats:** a paint line over each head and its height, before and after. Good if no line has turned and no head has moved by more than 0.02 mm.
4. **The recess:** a tool put back 1 mm high and 1 mm off, twenty times. Good if it slides home every time.
5. **The knock,** by hand: 10 kg on a bar at 0.43 m, in six directions. Good if the tip comes back within 0.02 mm.

The springs' life is not settled by any of them: 20,000 turns would take J6 28 hours and prove one set.

## Not known

- The real friction and wear. The tests give them.
- What a lever end of the ring does when it comes down on a stud as the 48 V die. That can happen only in a very short part of the way, and is not summed.
- Whether the shops offer the steel as plate that thin, the hard skin and the hard gold, and at what price.
