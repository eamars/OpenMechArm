# The arm put together from parts at the edge of their drawings

- **Asked:** Does the arm still go together and turn freely when every part is as far off as its drawing allows, and all of them the worst way at once?
- **Came out:** Yes. Four places had too little room and have it now, without another clamping or a dearer class. The worst was a corner of the forearm's fork, where J4 would not have gone all the way in on 4 arms of 10. What still comes short at the very worst does no harm. Ten arms put together wrong from the solids say the same as the sum.
- **When:** 2027-01-01
- **Subject:** Zeros and accuracy

**All of this is reckoned on the drawn parts,** `python CAD/edges.py`, some ten minutes. Nothing is made or measured.

## How it is reckoned

The arm is a chain from the bench to the tool flange, with 52 errors between its links: a joint aside in its pocket, a part's second seat shifted or leaning, a zero off. The script looks for every place where two hard things come within 2 mm of each other, at rest and as each joint turns to its stop. Then it adds up what each error takes from the air there.

- **At the worst:** all errors at their limits at once, each the bad way. No arm will be like that. If a place still has air then, every arm has.
- **Of 10,000:** arms made at random, each error anywhere inside its limits.

## The four places that had too little room

| Place | Air, first drawn | All at their worst take | Of 10,000 arms | What one would have noticed | Changed on 2027-01-01 | Air now |
|---|---|---|---|---|---|---|
| **J4's rear edge and the fork's corner** | 0.06 mm | 0.80 | 4,094 | J4 on its end wall does not go all the way into the forearm. Seen as the wrist is put on; somebody files two corners | the fork's bed goes on 4.5 mm behind the joint, and two of its steps lie 0.6 deeper | 0.76, of which 0.71 may be taken |
| **The shoulder's two rubber rings and the upper arm's face** | 0.40 mm | 0.87 | 1,212 | the rings' ends rub along the arm all the way. Felt as the shoulder is first turned by hand; later rubber dust | the arm's inner face lies 0.6 lower round the shoulder, out to 73 mm | 1.00 |
| **The end of the base's stop screw and three printed feet that pass over it** | 0.90 mm | 1.25 | 126 | a scrape as the base is first turned by hand | the feet end 0.4 higher. Not 0.5: under their screw holes one printed line has to be left | 1.30 |
| **The six screws of the forearm's end wall,** with its tongue in the fork | 0.20 mm | 0.25 | 29 | one screw binds: the tongue holds the wall too high or too low | the tongue is 43.6 wide, not 43.8 | 0.20, of which 0.15 |

Each is cut in a clamping that is there anyway (`python CAD/machining.py`). Strength is as before: x2.90 by finite elements, x1.31 by the hand sums.

## What comes short and stays

| Place | Left at the worst | Of 10,000 arms | Why it may stay |
|---|---|---|---|
| Each zero pin through its two holes | -0.01 mm | 0 to 2 | a pin of full size and two holes of the least. Seen at once: another pin of the pack, or a hand reamer Ø4 |
| The shoulder's screw heads and the upper arm | -0.02 mm | 0 | a scrape, heard as the shoulder is first turned by hand |
| The shoulder's two rings, one met before the other | 0.59 mm, 0.5 allowed | 0 | the manual tries both with a strip 0.5 thick. The bearing carries 1 mm |
| The stops of the base and the elbow, asked 2° past their limits | 1.3° | 969 and 3,212 | the ring is still met outside the travel |

**Every screw goes in,** with 0.05 mm left at the worst. So does every joint in its pocket. But for that scrape no metal meets metal on the way of a joint.

## Arms put together wrong, from the solids

A sum can be wrong, or miss a place. So ten arms were put together from the drawn solids, each with every error at its limit: the worst way for one tight place, and any way for all others. Only how the base stands on its posts was left out, as the whole arm goes with it. A part that carries the next joint is cut in two, and each half goes with its own seat. Then every joint was turned to its stop and on as far as a runaway presses it, and every screw and its key were put in (`CAD/travel.py`, `CAD/fit.py`).

| Made to be worst for | Left there by the solids | By the sum |
|---|---|---|
| The shoulder's screw heads and the upper arm | 0.09 mm | 0.08 mm |
| J4's body in the forearm's fork, at rest | 0.54 mm | 0.54 mm |
| The T board's foot over the base's stop screw | 0.07 mm | 0.05 mm |
| The elbow mark's magnet and the upper arm | 0.49 mm | 0.48 mm |
| J4's output and the end wall | 0.80 mm | 0.80 mm |
| The two wrist brackets, J5 bent to its limit | 0.84 mm | 0.84 mm |
| J6's output and wrist bracket 2 | 0.93 mm | 0.93 mm |
| The base's stop, over the 2° asked past its limit | 0.19° | 0.17° |
| The elbow's stop, the same | -0.38° | -0.41° |
| The shoulder's stop, the same | 0.75° | 0.71° |

- **Nothing met** on the way in any of the ten, no two parts shared space, and every screw went in and had its key.
- **Not tried this way:** how far a face or a joint's own body is off by itself. The sum has that, and it is left out of both columns.

## Each error alone

The worst of its kind. "Takes" is the most it takes from the air at any near place, "stops" what it adds between the shoulder's two rings, and "tool" how far it puts the tool off over the printing plate before the arm has measured itself.

| Error | At most | Takes, mm | Stops, mm | Tool, mm |
|---|---|---|---|---|
| A joint aside in its pocket | 0.07 mm | 0.07 | 0.14 | 0.07 |
| A part aside on its pin, or on J1's output | 0.07 mm | 0.07 | 0.13 | 0.07 |
| The pin aside in a joint's bore | 0.07 mm | 0.06 | 0.13 | 0.07 |
| How far out a joint's output stands, EYOU's | 0.30 mm | **0.30** | – | 0.30 |
| The face on an output not flat | 0.03 mm | 0.03 | – | 0.22 |
| A part's two seats shifted | 0.10 mm each way | 0.17 | – | 0.27 |
| A part's two seats leaning | 0.10 mm over the seat | 0.09 | – | 0.57 |
| The forearm's end wall aside on its screws | 0.20 mm | – | – | 0.20 |
| A zero by its pin, both holes off their places | 0.24 to 0.40° | **0.31** | – | **2.11** |
| Threads of the shoulder's stops, and the faces that meet them | 0.05 mm each | – | 0.20 | – |
| A hole of a joint's screws off its place | 0.10 mm | of the 0.20 round an M3: 0.10 | – | – |
| A face of ours, the general class | 0.10 to 0.30 mm | **0.30** | – | – |
| A thing bolted on | 0.50 mm | **0.50** | – | – |
| How long an M8 is | 0.42 mm | **0.42** | – | – |
| A stop's rubber ring | 0.45 mm, assumed | **0.45** | – | – |
| A joint's own body | 0.20 mm, assumed | 0.20 | – | – |
| The base top on its posts, by the air in their holes | 1.0 mm and 0.9° | – | – | 7.7, against the bench only |

**What takes most is not our tight sizes** but what nobody asks to be exact: the general class, how far out EYOU's outputs stand, bolted-on things and the length of a screw. So no size needs its tolerance back.

**All together, the tool:** 0.80 mm off as a rule before the arm has measured itself, 1.30 for the worst in twenty (`python arm/tolerance.py`). After measuring 0.06 and 0.11 over the printing plate ([the study](../measuring/README.md)).

## What it showed besides

**The sum for the first zeros left something out.** It counts the pin's play in its two holes, not where the holes stand. The drawings allowed 0.1 mm for each. Used up, an arm that has not measured itself was 1.38 mm off as a rule, 2.30 for the worst in twenty, not 0.80 and 1.30.

All parts that have such a hole are ordered in the class ±0.05 anyway. So since 2027-01-01 the holes are asked within 0.05 of their place, which costs nothing. Then it is **0.96 and 1.60 at the most,** and a zero may be 0.24° off at J1 and 0.40° at J6. A mill that cuts seat and holes in one clamping holds some 0.03 mm, by the same assumption as in [`clampings`](../clampings/README.md#what-it-rests-on). Measuring takes it away, but for J6, which the lock ring's stop tells.

**A new arm still gets its touch probe, five times out of six** ([tried](../../../mechanics.md#changing-tools)). With the holes off by all of that it comes 1.2 mm beside the holder as a rule and 2.5 in the worst of twenty, against 1.1 and 2.4 with the holes in their places. With the 0.1 of before it was 1.4 and 2.6. Most of it is the air round the M8 at the posts ([`tight-sizes`](../tight-sizes/README.md#what-the-posts-need)). Where it misses, somebody puts the probe on by hand, once.

## What it rests on

- **Not in it:** wires, which bend; the printed skin, which keeps 1.5 mm; the tool lock, which `python CAD/tool_mount.py` makes a hundred thousand times with every height off.
- **One joint turns at a time,** the others as in `CAD/travel.py`. Mixed poses are the simulator's.
- **Assumed:** a joint's body within 0.2 mm of EYOU's drawing, a rubber ring within 0.25, a joint's threads within 0.05.
- **A key leans where it has to:** its straight way is looked at on the drawn arm only (`CAD/fit.py`).
