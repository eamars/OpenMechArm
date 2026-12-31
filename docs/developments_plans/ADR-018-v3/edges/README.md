# The arm put together from parts at the edge of their drawings

- **Asked:** Does the arm still go together and turn freely when every part is as far off as its drawing allows, and all of them the worst way at once?
- **Came out:** By sum nearly everywhere. Four places need more room, and each gets it without another clamping or a dearer class. The first is J4's body, which passes a corner of the forearm's fork with 0.06 mm. Of what else comes short at the worst, nothing does harm, and one sees or hears it before the first power-on.
- **When:** 2027-01-01
- **Subject:** Zeros and accuracy

**All of this is a sum over the drawn parts,** `python CAD/edges.py`, some six minutes. Nothing is made or measured, and no wrong arm has been built from solids yet to try the sum. That comes next.

## How it is reckoned

The arm is a chain from the bench to the tool flange, with 52 errors between its links: a joint aside in its pocket, a part's second seat shifted or leaning, a zero off. The script looks for every place where two hard things come within 2 mm of each other, at rest and as each joint turns to its stop. Then it adds up what each error takes from the air there.

- **At the worst:** all errors at their limits at once, each the bad way. No arm will be like that. If a place still has air then, every arm has.
- **Of 10,000:** arms made at random, each error anywhere inside its limits.

## The four places that need room

| Place | Air as drawn | All at their worst take | Of 10,000 arms | What one would notice |
|---|---|---|---|---|
| **J4's rear edge and the fork's corner** | 0.06 mm | 0.80 | 4,094 | J4 on its end wall does not go all the way into the forearm. Seen as the wrist is put on; somebody files two corners |
| **The shoulder's two rubber rings and the upper arm's face** | 0.40 mm | 0.87 | 1,212 | the rings' ends rub along the arm all the way. Felt as the shoulder is first turned by hand; later rubber dust |
| **The end of the base's stop screw and three printed feet that pass over it** | 0.90 mm | 1.25 | 126 | a scrape as the base is first turned by hand |
| **The six screws of the forearm's end wall,** with its tongue in the fork | 0.20 mm | 0.25 | 29 | one screw binds: the tongue holds the wall too high or too low |

**What is recommended.** None of it asks for another clamping. Strength is checked as it is drawn:

1. **The fork:** its corner moved back or its bed cut lower, until 1 mm is left as at the rest of J4's body.
2. **The rings:** the upper arm's face 0.6 mm lower where they pass.
3. **The screw's end:** the three printed feet 0.5 mm thinner. A washer under the screw's head would cost thread it needs.
4. **The tongue:** 43.6 wide in the place of 43.8. It only carries the wall until its screws are in.

## What comes short and stays

| Place | Left at the worst | Of 10,000 arms | Why it may stay |
|---|---|---|---|
| Each zero pin through its two holes | -0.01 mm | 0 to 2 | a pin of full size and two holes of the least. Seen at once: another pin of the pack, or a hand reamer Ø4 |
| The shoulder's screw heads and the upper arm | -0.02 mm | 0 | a scrape, heard as the shoulder is first turned by hand |
| The shoulder's two rings, one met before the other | 0.59 mm, 0.5 allowed | 0 | the manual tries both with a strip 0.5 thick. The bearing carries 1 mm |
| The stops of the base and the elbow, asked 2° past their limits | 1.2° | 1,139 and 3,730 | the ring is still met outside the travel |

**Every other screw goes in,** with 0.05 mm left at the worst. So does every joint in its pocket. No metal meets metal on the way of a joint.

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
| A part's two seats leaning | 0.10 mm over the seat | 0.07 | – | 0.57 |
| The forearm's end wall aside on its screws | 0.20 mm | – | – | 0.20 |
| A zero by its pin, both holes off their places | 0.35 to 0.59° | **0.46** | – | **3.13** |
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

**The sum for the first zeros leaves something out.** It counts the pin's play in its two holes, not where the holes stand. The drawings allow 0.1 mm for each. Used up, a zero may be 0.35° off at J1 and 0.59° at J6, not 0.12 and 0.21°, and an arm that has not measured itself is 1.38 mm off as a rule, 2.30 for the worst in twenty. A mill that cuts seat and holes in one clamping holds some 0.03 mm, by the same assumption as in [`clampings`](../clampings/README.md#what-it-rests-on). Measuring takes it away, but for J6, which the lock ring's stop tells. More new arms than one in four may then need a hand at their touch probe.

## What it rests on

- **Not in it:** wires, which bend; the printed skin, which keeps 1.5 mm; the tool lock, which `python CAD/tool_mount.py` makes a hundred thousand times with every height off.
- **One joint turns at a time,** the others as in `CAD/travel.py`. Mixed poses are the simulator's.
- **Assumed:** a joint's body within 0.2 mm of EYOU's drawing, a rubber ring within 0.25, a joint's threads within 0.05.
- **A key leans where it has to:** its straight way is looked at on the drawn arm only (`CAD/fit.py`).
