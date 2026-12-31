# ADR-021: a simpler tool changer

- **Asked:** Can the tool changer be made simpler and cheaper to mill without a weak place in it, and is there one to buy that does the job?
- **Came out:** Proposed: a wedge ring in the place of today's latch and springs. All of it can be ordered online, the tool lifts off at 8.3 N·m at the least where 4.1 are needed, and the arm's half costs some US$ 190 instead of 280. Nothing bought does the job for under US$ 1,000.
- **When:** 2026-12-31

**Status:** proposed, 2026-12-31, by the master coordinator, for the owner to decide. Nothing is drawn.
**Closed when** the wedge ring is drawn, each of its parts has a shop's price, and the arm changes its tools with it in the simulator; or when the owner says no.

**What started it (owner, 2026-12-31):** "how to optimize and simplify the design so it will reach the target strength without adding fragile path. And if any part if prone to fail, then we should design the part easily replaceable and low cost to make."

The study with its pictures, sums and sources: [the wedge ring](research/README.md), [what stands behind it](research/more.md), and [the market as it was looked at on 24 December](research/market-2026-12-24.md).

## The proposal

**Today's principle stays, its lock goes.** J6 turns while a holder on the bench keeps a ring still, and the ring pulls the tool onto its three balls. There is no motor and no air, and no program can open it away from a holder.

![Today's lock and the wedge ring, open and shut](research/lock-unrolled.png)

The ring gets three flat ramps, 4° steep. As it turns, they run up on three low bumps on the back of the flange, and friction holds them there. (The picture is the study's, which has rollers in the place of the bumps; [why not](#rollers-or-bumps).) The ring bends by some 0.1 mm and is its own spring. So the latch of 0.2 mm, the nine disc springs, their posts and the fine setting of the switch all go.

| | Today | Wedge ring |
|---|---|---|
| Can be ordered at JLC | no: the ring is 3 mm of steel with a hard skin, and JLC's steel begins at 4 mm | yes, all of it in aluminium |
| The tool lifts off its seat at, with 4.1 N·m needed | 6.9 N·m | 8.3 N·m at the least |
| Weakest part in the hardest knock that J6 stands, 42 N·m | the seat of the tool's screws, x1.1 | the ring, x1.5 |
| What wears | the latch and the springs, and nobody sees it | the bumps, and J6 feels it at every change |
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
2. **The ramps are cut like the flank of a screw thread, not as tilted planes.** On a plane a roller bears with one end only as the ring turns on: a third of its length, some 1,100 MPa, and the metal under the hard coat gives way from 800. On a thread's flank it bears with its whole length. A milling machine cuts one as easily as the other.
3. **The ramps run on bumps of the flange's own metal, not on rollers glued into it,** as the next part says.

Today's lock got its latch because its ramps are steep: friction only just holds them. Ramps of 4° hold themselves 2.3 times over at the lowest friction that is assumed.

## Rollers or bumps

**What started it (owner, 2026-12-31):** "I have concern of the glued roller in terms of its manufacturability and the tolerance."

![The glued roller and the milled bump, cut through; the roller's slot; the size that counts](research/roller-or-bump.png)

- **The slot cannot be made as the study sized it.** A cutter is round and leaves round corners, and a roller has square ends. For a roller 10 mm long the slot has to be 12 long. That leaves 1 mm of metal to the flange's rim.
- **A roller presses on a line.** That is 650 MPa on the ring's coat at the most, 900 in the hardest knock, and the metal under it yields from 806. A line load on soft aluminium [can make a hard coat flake off](https://www.finishing.com/36/78.shtml). A bump with the curve of a roller of 60 mm presses with 137 and 190 MPa, and yields from 490.
- **The size that counts is how far the three stand out.** With rollers it is made up of slot, roller and glue, by hand, 0.09 mm as a rule. The bumps are one cut in one clamping, 0.05 mm, and all three alike. Both would do: 0.1 mm at all three moves J6's stop by 2.4°, and 0.1 mm at one place alone shifts 72 N of some 235 there.
- **The flange is as strong either way,** x1.8 and x1.9 in the hardest knock.
- **What the bumps cost:** they are softer than the ring's coat, so they wear, by sum 0.06 mm in 20,000 greased changes and 0.3 badly greased. J6 then turns 1.5 to 7° further, and has room for it. A new ring with higher ramps would take it up. The three small magnets that held the open ring on the steel rollers need another way.

![The ring, and the flange both ways, seen from J6](research/roller-or-bump-solids.png)

**What stays glued:** the six rollers in the flange's front and the three balls in each tool plate, as today. They place the tool, and their pockets are wide enough for the cutter.

## What nobody knows yet

**The friction between the greased bumps and the ring's hard coat, and whether aluminium scores there.** The friction is taken as 0.08 to 0.15. No measured figure was found for a greased coat; a handbook's table has [0.22 for a dry one](https://aluminumsurface.blogspot.com/2011/02/coefficient-of-friction-between.html). But both ways of being wrong are mild, and both are noticed:

| | What happens | S | O | What shows it | D | |
|---|---|---|---|---|---|---|
| **More friction,** or the ring sticks after days | J6 cannot open the lock. The job stops, and somebody turns the ring with a short bar. The tool still holds: even at 0.30 it lifts at 4.6 N·m only | 3 | 4 | J6, at once | 1 | 12 |
| **Less friction,** and the ring creeps open as the tool works | the tool would fall in the end | 7 | 2 | the switch: it takes the 48 V away and stops the arm before the first screw can come free | 2 | 28 |

**The slope is in the ring alone, one of the cheap parts,** some US$ 60. If the friction turns out otherwise, a ring with another slope cures it: 6° opens with a quarter less torque. Flange, tools and holders stay as they are, and the ring's coat can be changed the same way. So the design need not wait for a test.

**The first test on the bench,** with parts that are ordered anyway: shut it five times and tip the tool with a lever and a luggage scale until it gapes, 8 N·m or more is good. Leave it shut for three days, then open it, under 11 N·m is good. Shake it for an hour, and the ring has not moved. Shut and open it 1,000 times, and look at the ramps with a loupe.

**Not solved by it:** the gold on the small spring pins. That hangs on the test with a loupe that is planned already ([`lock-contacts.md`](../../lock-contacts.md)).

## What it asks of whom

- **Mechanical:** the flange with its bumps, the ring and the washers drawn anew, another way to keep the open ring in its place, the holder's recess wider by the slip tape and its studs 0.3 mm further apart. The flange's seat on J6 is looked at on the same drawing: its three sizes to ±0.02 alone keep the flange in JLC's dearest class, some US$ 40.
- **Software:** "shut" is no longer a place but a torque that J6 reaches within a range of angles. The arm remembers that angle for each tool. The reading of the switch's setting goes.
- **Making:** drawings, tool paths, pages and pictures of these parts, and their prices at the shops.
- **Electronics:** nothing.
- **The DFMEA:** line W9 is weighed again. Of the six guards that wait for this, two go with the latch and the set switch (88, 93).
