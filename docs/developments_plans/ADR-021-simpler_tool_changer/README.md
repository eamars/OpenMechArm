# ADR-021: a simpler tool changer

- **Asked:** Can the tool changer be made simpler and cheaper to mill without a weak place in it, and is there one to buy that does the job?
- **Came out:** Accepted: a wedge ring in the place of today's latch and springs. All of it can be ordered online, the tool lifts off at 8.2 N·m at the least where 4.1 are needed, and the arm's half costs some US$ 190 instead of 280. Nothing bought does the job for under US$ 1,000.
- **When:** 2026-12-31
- **Subject:** Tools and their lock

**Status:** accepted by the owner, 2026-12-31: "you can ask the mechanical session to draw the new design". It is drawn with its bought parts ([as it is drawn](#as-it-is-drawn)), and in the simulator the arm changes all three tools with it (`python sim/change_check.py`).
**Closed on 2027-01-01:** the wedge ring is drawn, and the arm changes its tools with it in the simulator. Its parts' prices are taken with those of all other parts, in v5 ([`todo.md`](../../todo.md)).

**What started it (owner, 2026-12-31):** "how to optimize and simplify the design so it will reach the target strength without adding fragile path. And if any part if prone to fail, then we should design the part easily replaceable and low cost to make."

The study with its pictures, sums and sources: [the wedge ring](research/README.md), [what stands behind it](research/more.md), [the market as it was looked at on 24 December](research/market-2026-12-24.md), and [what can be bought ready-made](research/off-the-shelf.md).

## The proposal

**Today's principle stays, its lock goes.** J6 turns while a holder on the bench keeps a ring still, and the ring pulls the tool onto its three balls. There is no motor and no air, and no program can open it away from a holder.

![Today's lock and the wedge ring, open and shut](research/lock-unrolled.png)

The ring gets three flat ramps, 4° steep. As it turns, they run up on three small pads of plastic, POM, screwed into the back of the flange, and friction holds them there. (The picture is the study's, which has rollers in the place of the pads; [why not](#what-the-ramps-run-on).) The ring bends by some 0.1 mm and is its own spring. So the latch of 0.2 mm, the nine disc springs, their posts and the fine setting of the switch all go.

| | Today | Wedge ring |
|---|---|---|
| Can be ordered at JLC | no: the ring is 3 mm of steel with a hard skin, and JLC's steel begins at 4 mm | yes: aluminium, and [POM](https://jlccnc.com/help/article/pom-cnc-machining) for the pads |
| The tool lifts off its seat at, with 4.1 N·m needed | 6.9 N·m | 8.3 N·m at the least |
| Weakest part in the hardest knock that J6 stands, 42 N·m | the seat of the tool's screws, x1.1 | the ring, x1.5 |
| What wears | the latch and the springs, and nobody sees it | the pads, which are changed by hand, and J6 feels it at every change |
| Sizes of the lock closer than 0.1 mm | 13 | 3 |
| A part cut to fit another | the flange's hub, to the finished ring | none |
| The arm's half | some US$ 280 | some US$ 190 |
| Each tool's half | US$ 51 | US$ 51 |

The prices are estimated from what JLC asks for today's parts, good to a third. JLC does not make today's ring, so its 110 of the 280 are assumed.

## The other ways

| Way | Why not |
|---|---|
| Today's lock without its latch | the springs stay, with their heights to 0.05 mm, and the ring stays steel, which one of the shops lists |
| A ring in front of the flange, which comes off in five minutes | it needs a hard steel ring that no online shop lists, and the mount grows by 5 mm |
| Balls pressed outwards by a turned cam | the strongest, but every tool needs a hard steel seat, some US$ 45 more each, and a patent on it holds until 2030 |
| A dovetail slide | the cheapest, but a push to the side opens it, and a knock pushes harder than that |
| Bought whole | those that the arm can open by itself cost well over US$ 1,000 for three tools. The small Chinese ones need compressed air at the wrist |

## What was checked, and what is changed for it

The pull, the hold by friction and the torque to open were worked out a second time from statics and agree. The study's programs gave the same figures again. Five of its sources were opened and say what the study says. Three things are drawn otherwise than in the study:

1. **The ring is 5.0 mm thick, not 4.6.** In the hardest knock it then keeps x1.55 to its yield instead of x1.33. That costs 0.4 mm of length.
2. **The ramps are cut like the flank of a screw thread, not as tilted planes.** As the ring turns on, a plane meets what it runs on askew and bears at one end only. A thread's flank meets it alike at every angle, and a milling machine cuts one as easily as the other.
3. **The ramps run on pads of POM, not on rollers glued into the flange,** as the next part says.

Today's lock got its latch because its ramps are steep: friction only just holds them. Ramps of 4° hold themselves 2.3 times over at the lowest friction that is assumed.

## What the ramps run on

**What started it (owner, 2026-12-31):** "I have concern of the glued roller in terms of its manufacturability and the tolerance." And then: "Have you considered other material, like POM?"

![The ring, the flange with the study's rollers, and the flange with the pads, seen from J6](research/roller-or-bump-solids.png)

| | Rollers, glued in (the study) | Bumps, milled on | **Pads of POM, each under a screw** |
|---|---|---|---|
| Can be made as sized | **no:** a round cutter leaves round corners, and a roller has square ends. A slot that fits is 12 mm long and leaves 1 mm to the rim | yes | yes: the pad's corners are as round as its pocket's |
| Pieces more | 3 rollers and glue | none | 3 pads, 3 screws M2 |
| How far the three stand out, as a rule to | 0.09 mm: slot, roller and glue, by hand | 0.05 mm: one cut | 0.07 mm: pocket and pad |
| Pressed at rest, and in the hardest knock | 650 and 900 MPa, on a line. The ring yields from 806, and such a line [can make its coat flake off](https://www.finishing.com/36/78.shtml) | 137 and 190 MPa. The bump yields from 490 | 8 and 15 MPa. [POM](https://s3.amazonaws.com/static.entecpolymers.com/v3/uploads/pdfs/POM-Hostaform-Product-Manual.pdf) yields from 54 at 60 °C, and 14 may press on it for a year |
| The flange's wall in that knock | x1.9 | x1.8 | x1.9 |
| What wears in 20,000 changes | the ring's coat | the flange itself, the dearest part, by 0.06 to 0.3 mm | the pads, by 0.01 to 0.13 mm |
| Once the grease is gone | the coat wears through | bare aluminium may score on it | POM slides dry too |

**Taken: the pads.** The wear goes into the cheapest piece of the mount, and nothing is glued. Jubilee, a 3D printer that changes its tools, does the same: a disc of Delrin, which is POM, on each tool, [with no wear seen after 10,000 changes](https://jubilee3d.github.io/faqs/e3d_toolplates.html). The maker of the plastic asks for one thing where it slides on aluminium: that the aluminium is anodised. The ring has its hard coat.

![The pad cut through, and its pocket seen from the ring](research/pad-of-pom.png)

- **Each pad is screwed on** (owner, 2026-12-31: "so the part is not just relying on the friction and no chance of being knocked out"). An M2 x 3 goes through the pad into the flange's wall, its head 0.4 mm under the pad's face. It carries no load. Its steel head also gives the magnet of the open ring something to pull on, as the study's rollers did.
- **What the pads cost:** two kinds of part more, and plastic gives way slowly under a load. While a tool stays on, the pull sinks by 5 to 19 %, over years and up to 80 °C. The tool then lifts off at 6.6 N·m at the least, not at 8.2, where 4.1 are needed. The next change brings it back.
- **The tolerance was never the trouble.** 0.1 mm at all three places moves J6's stop by 2.4°, and 0.1 mm at one place alone shifts 72 N of some 235 there. Both are allowed for.
- **The ring itself is not made of POM.** It is the lock's spring. POM is 27 times softer than the aluminium, so the ring would be 15 mm thick in the place of 5, and it would lose half its pull within six weeks.
- **If POM disappoints,** the same pocket takes a pad of another material, bronze for one. The flange stays.

![The glued roller and the milled bump, cut through; the roller's slot; the size that counts](research/roller-or-bump.png)

**What stays glued:** the six rollers in the flange's front and the three balls in each tool plate, as today. They place the tool, and their pockets are wide enough for the cutter.

## As it is drawn

Drawn on 2026-12-31 and 2027-01-01 ([`mechanics.md`](../../mechanics.md#the-tool-mount)), and it passes its sums (`python CAD/tool_mount.py`). Four things came out otherwise than in the study:

| | Study | Drawn | Why |
|---|---|---|---|
| The flange's wall | 5.6 mm, x1.9 in the hardest knock | 5.2 mm, x1.4, where 1.3 is asked. The ring keeps x1.4 too | The ring needs room to turn between the wall and the screws' heads. A second washer under each head gives more, but then the heads pass J6's own screws with 0.7 mm of air in the place of 1.5 |
| The pads | 7 x 10, the screw in the middle | 8 x 8, the screw 0.6 mm beside the middle | A flat cutter leaves a small ridge along both sides of a groove in the ring, and a longer pad would ride on it. A pad is slanted, so it may go on one way round only |
| The ring | cut from both sides | cut from the front alone, out of 6 mm plate, its back as the plate comes | One clamping less. The back may be 0.1 mm out of flat, which changes the pull by little |
| The nozzle may lean | from 12 mm of flat layers on | from 13 mm on | The thicker ring stands 1 mm nearer to the printing plate |

The closest margin is a pad's: in the hardest knock, at 80 °C and with only 4 parts in 10 of its face bearing, it is just at its limit. It is the cheap part, and a key changes it.

## What can be bought ready-made

**What started it (owner, 2026-12-31):** "how many parts can be bought off the shelf? Or closed to the off the shelf part so we can adjust our design to accommodate?"

[The study](research/off-the-shelf.md) went through 13 kinds of parts: those of the tool changer, and the posts, strips and plugs of the same sort elsewhere.

- **Nothing of the lock.** A dozen ready-made ones were looked at. Each needs a milled plate of ours on both sides all the same, so none saves money. One, ATI's hand-worked MC-6, holds its tools just as the wedge ring does and is rated at 13.6 N·m. It adds a flat at the end of each ramp and a catch, so that it cannot shake loose. The wedge ring has neither: a flat lies at one height, and there 0.1 mm more or less would change the pull by some 780 N, so the close sizes would be back. It turns until it is tight, wherever that is, and how tight is one number, J6's `shut_torque` in `arm/arm.toml`. The wedge ring hangs on friction, and what watches over that stands [below](#what-nobody-knows-yet).
- **Four kinds are bought, for some US$ 33 in the place of 194:** the tool holders' posts as round steel posts with flats for a spanner, the steel strips under the bench, and both centring plugs as plain pin gauges.
- **Two kinds of posts stay milled for now,** the base's and the touch probe's. A new arm has to find its probe before anything on it has been measured, so their ends have to be square, and the shop promises only their length. If a person there does promise it, another 92 dollars go.

## What nobody knows yet

**The friction between the greased pads and the ring's hard coat.** It is taken as 0.08 to 0.15, and no measured figure was found for the two. Dry POM has [0.35 at the most](https://www.mcmaster.com/product/2638T971/) by a dealer's list: the tool then lifts off at 5.2 N·m at the least, and J6 opens the lock with half the torque it has. So both ways of being wrong are mild, and both are noticed:

| | What happens | S | O | What shows it | D | |
|---|---|---|---|---|---|---|
| **More friction,** or the ring sticks after days | J6 cannot open the lock. The job stops, and somebody turns the ring with a short bar. The tool still holds: even at 0.30 it lifts at 4.6 N·m only | 3 | 4 | J6, at once | 1 | 12 |
| **Less friction,** and the ring creeps open as the tool works | the tool would fall in the end | 7 | 2 | the switch: it takes the 48 V away and stops the arm before the first screw can come free | 2 | 28 |

**The slope is in the ring and the pads, the cheap parts,** the ring some US$ 60. If the friction turns out otherwise, a ring with another slope and pads to match cure it: 6° opens with a quarter less torque. Flange, tools and holders stay as they are. So the design need not wait for a test.

**The first test on the bench,** with parts that are ordered anyway: shut it five times and tip the tool with a lever and a luggage scale until it gapes, 8 N·m or more is good. Leave it shut for three days, then open it, under 11 N·m is good. Shake it for an hour, and the ring has not moved. Shut and open it 1,000 times, and look at the pads and the ramps with a loupe.

**Not solved by it:** the gold on the small spring pins. That hangs on the test with a loupe that is planned already ([`lock-contacts.md`](../../lock-contacts.md)).

## What it asks of whom

- **Mechanical:** done. The holders' posts and the centring plugs are the bought round ones.
- **Software:** done. "Shut" is no longer a place but a torque, 7.5 N·m, that J6 reaches between 12 and 29.5° from open. The arm remembers that angle for each tool. The reading of the switch's setting is gone.
- **Making:** drawings, tool paths, pages and pictures of these parts, and their prices at the shops, the pads' among them.
- **Electronics:** the cables laid once more, as the flange has changed. No board does.
- **The DFMEA:** line W9 is weighed again, 28 in the place of 56. New is W11: somebody leans on a lever end of the ring and opens it by mistake, as the new lock has no edge to press over. Of the six guards that waited for this, two went with the latch and the set switch (88, 93), and four stay (40, 41, 77, 92).
