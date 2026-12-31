# ADR-008: spare mounting points in the metal

- **Asked:** Where does the metal get spare threads, so that a printed fixture can bridge a mistake or an upgrade?
- **Came out:** 33 new M3 threads, 38 mm apart: 25 on the base plate, 4 on the forearm, 2 on each wrist bracket. The upper arm has its own two rows already. They cost some 6 minutes of tapping and next to no strength.
- **When:** 2026-12-26
- **Subject:** Metal and prices

**Status:** decided, 2026-12-26, by the master coordinator for the owner, who reviews it: the rule as proposed. Making and assembly has held each of the 40 places first proposed against the finished arm (owner, 2026-12-26): 33 stay and seven are left out, see "What the review left out". **They are drawn** (2026-12-26), in one pass over the metal with the skin's threads and the camera yoke. **Closed, 2026-12-28:** the parts have been through CAM with them. Making and assembly held each of the 33 places against the tool paths themselves: drill and tap go down at every one, 25 on the base plate, 4 on the forearm and 2 on each wrist bracket. The assembly manual shows them, face by face ([Spare threads](../../manual/spare-threads.md)). One figure of this page holds for the bare metal only: in front of wrist bracket 1 the room is 7.3 mm with the skin on, where 9 is given below; the manual's page says what fits there.

**What started it (owner, 2026-12-26):** "A good design practise is to add some backup mounting points in case something went wrong, or we are planning to run upgrades in the future [...]. With some spare features we should at least be able to 3d print some fixtures before the new parts arrives."

## The rule

**One rule for every part: M3 threads, 38 mm apart.** A printed fixture with two holes at that distance fits the base plate, both bars and the wrist. It is also what our T board has between its own two holes, so that board can go straight onto any such pair.

- **The screw** is the one the arm uses everywhere for printed parts: M3 x 10, through 4 mm of plastic, 6 mm into the metal.
- **33 new threads** on four parts. 17 of those drawn today are free and can be reached with the arm together: 11 in the upper arm's two rows, which were drawn with this in mind; four at the base plate's corners, 36 mm apart for a camera's post; two on the forearm for the skin. Six more are free but covered: two under the control board, two under the elbow's T board, one under the forearm's earth wire, and the tool flange's while a tool is on. Along the upper arm's rows a thread comes every 19 mm, so every second one fits the rule.

![The base plate and the two bars with the pattern](spare-mounting-points.png)

| Part | New | Where | What could hang there | Room above it |
|---|---|---|---|---|
| **Base plate** | 25 | a band along three sides, 38 mm in both directions | a board that has to move, cable clamps, the base's skin, a camera, a sensor | open; over two of them the touch probe's holder, 84 mm up |
| **Upper arm,** outer face | none | the two rows are there, 11 threads free, five once the skin's frame is on | a board, a wire clamp, the skin | open |
| **Forearm,** towards the upper arm | 4 | two on each arm of the fork, at x 418 and 456 | the skin's other half, a light | open; over the two at x 418 the upper arm passes at 4.5 mm in the last three degrees of folding, over one to each side |
| **Wrist bracket 1,** front | 2 | beside the wires' strap | something flat: a clamp, a light | 9 mm, then wrist bracket 2 passes. The wires to J5 run between the two, 2.4 high. A key gets there with J5 turned 45° away, and only by its short arm |
| **Wrist bracket 2,** underneath | 2 | at the end below J6 | the skin, a light | open |

"Room above it" is measured on the drawn parts, through the whole travel of the joints on both sides of the part.

## Where it does not pay

| Face | Why not |
|---|---|
| Upper arm, inner face | the forearm passes 4.5 mm from it, and near the shoulder a stop's ring 0.8 mm |
| Forearm, middle of the bar | one side is full of the converter and its wires, the other passes the upper arm at 4.5 mm |
| Shoulder bracket, top and front of its foot | the shoulder's motor lies 5 to 8 mm above it, and the base's stop ring passes 4 mm in front |
| Wrist bracket 2, inside | J6 lies 8 mm above it |
| Base top plate, forearm's end wall, lock ring | hidden under a joint, or moving past one |
| Tool flange | full |
| Tool plate | has the standard pattern for tools already, four M6 (ISO 9409-1-50-4-M6) |

**The shoulder bracket's rear edge** gets none: the T board's carrier, a wire clamp, the earth lug and the post of a camera's plug take nearly all of it. Two threads that the shoulder's cameras left are spare: one in that edge and one in the ear on the upright, 60 mm further forward. A fixture there hangs on both.

**The tools' own plates** get the same rule when they are drawn, the one for two printheads first ([ADR-007](../ADR-007-hotend_feed/README.md)).

## What it costs

- **Strength:** next to nothing. The parts were bent with and without the new threads, those for the skin among them, at the limits of the joints they hold (`python CAD/fea.py`'s sum):

| Part | Times stronger than needed, today | With the threads |
|---|---|---|
| Wrist bracket 1 | 5.3 | 5.3 |
| Wrist bracket 2 | 3.5 | 3.4 |
| Forearm | 8.9 | 8.9 |

  Two is asked. The base plate was not bent: it lies on the bench, and the band is outside the four posts that carry the arm.
- **Time:** about 10 seconds a thread, 6 minutes for all 33, and some 5 USD if a machine hour costs 60 (making's estimate; no shop publishes a rate). No shop was found that charges from a certain number of holes on.
- **Clampings:** none more. In three of the four places the M3 drill and tap are in the machine already; wrist bracket 2's two threads go right through its 9 mm, from the side where the tap is. Only the forearm's side towards the upper arm has nothing drilled today: three more tools there, half a minute.

## The other ways

| | New threads | For | Against |
|---|---|---|---|
| **Leave it** | 0 | nothing to change | on the forearm, the wrist and most of the base plate a mistake waits weeks for a new part |
| **The rule above** (decided) | 33 | one distance to remember, on every face where a fixture has room | the parts it touches go through CAM again, which they do anyway with the camera yoke |
| **A thread every 19 mm on every free face** | some 200 | a fixture fits anywhere | half an hour of tapping, and most of them on faces where nothing taller than 4 to 8 mm has room |

## What the review left out

Asked of each place on the finished arm: nothing lies over it, a screw and its key get there, and it has a partner 38 mm away with room between the two for a bar 48 x 10 mm.

| Left out | Why |
|---|---|
| Base plate, x -97, y -133 and -95 | the camera plugs' plate lies over them |
| Base plate, x -21, y 133 | under the foot of a low camera's post |
| Forearm towards the upper arm, x 449, both | 19 mm from their neighbours, so without a partner |
| Forearm, the wires' side, x 468, z 151 | the earth lug sits between it and its partner |
| Forearm, the wires' side, x 468, z 231 | it would run into the end wall's screw, which lies across it 4 mm down |

Two on the base plate, x -97 and -59, y 133, stay because a camera's thin wire now runs along the plate's edge instead of over them. The review ran again on the drawn parts, with the same result. Over one, x -59 and y -95, two thin camera wires now run; they are loose there and move aside. **The forearm's four towards the upper arm moved 12 mm towards the elbow** when the skin's screws were laid out: at x 468 two of them would have run into the end wall's screws. The first review had looked at what lies over a thread and not at what lies in the metal. All 33 have been held against that too, and the four at their new places once more against the finished arm. Which piece of the skin comes off for a thread: [`docs/skin.md`](../../skin.md#spare-threads-under-the-skin).

## What follows

1. The threads go into `CAD/mounts.py` as spares, in one pass with those the skin needs and with what the camera yoke changes. The drawings, the drawing notes and the checks follow from there.
2. Making runs the changed parts through CAM once.
3. The rule has its line in [`docs/mechanics.md`](../../mechanics.md), so that whoever draws a fixture finds it.
