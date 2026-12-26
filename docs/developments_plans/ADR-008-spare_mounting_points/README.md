# ADR-008: spare mounting points in the metal

**Status:** decided, 2026-12-26, by the master coordinator for the owner, who reviews it: the rule as proposed. The 40 places are final only when making and assembly has held each one against the order of assembly (owner, 2026-12-26): one that fails is moved or left out. No part is changed yet, and the one pass over the metal waits for that review. **Closed** when the threads are drawn on the parts below and have been through CAM with them.

**What started it (owner, 2026-12-26):** "A good design practise is to add some backup mounting points in case something went wrong, or we are planning to run upgrades in the future [...]. With some spare features we should at least be able to 3d print some fixtures before the new parts arrives."

## The rule

**One rule for every part: M3 threads, 38 mm apart.** A printed fixture with two holes at that distance fits the base plate, both bars and the wrist. It is also what our T board has between its own two holes, so that board can go straight onto any such pair.

- **The screw** is the one the arm uses everywhere for printed parts: M3 x 10, through 4 mm of plastic, 6 mm into the metal.
- **40 new threads** on four parts. Free today are 23: 13 in the upper arm's two rows, which were drawn with this in mind; six at the base plate's corners, 36 mm apart for a camera's post; three on the forearm for the skin; one on the tool flange. Along the upper arm's rows a thread comes every 19 mm, so every second one fits the rule.

![The base plate and the two bars with the pattern](spare-mounting-points.png)

| Part | New | Where | What could hang there | Room above it |
|---|---|---|---|---|
| **Base plate** | 28 | a band along three sides, 38 mm in both directions | a board that has to move, cable clamps, the base's skin, a camera, a sensor | open |
| **Upper arm,** outer face | none | the two rows are there, 13 threads free | a board, a wire clamp, the skin | open |
| **Forearm,** towards the upper arm | 6 | three on each arm of the fork | the skin's other half, a light | open; one of the six has only 4.5 mm in the last degrees of folding |
| **Forearm,** the wires' side | 2 | beside the three that wait for the skin | the skin, a clamp | open |
| **Wrist bracket 1,** front | 2 | beside the wires' strap | something flat: a clamp, a light | 9 mm, then wrist bracket 2 passes |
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

**The shoulder bracket's rear edge** is the one place left on that part. It is decided when the bracket is drawn again for the shoulder's motor and the camera yoke.

**The tools' own plates** get the same rule when they are drawn, the one for two printheads first ([ADR-007](../ADR-007-hotend_feed/README.md)).

## What it costs

- **Strength:** next to nothing. The parts were bent with and without the new threads, at the limits of the joints they hold (`python CAD/fea.py`'s sum):

| Part | Times stronger than needed, today | With the threads |
|---|---|---|
| Wrist bracket 1 | 5.3 | 5.3 |
| Wrist bracket 2 | 3.3 | 3.2 |
| Forearm | 8.9 | 9.2, the difference is the sum's own scatter |

  Two is asked. The base plate was not bent: it lies on the bench, and the band is outside the four posts that carry the arm.
- **Time:** about 10 seconds a thread, 7 minutes for all 40, and some 6 USD if a machine hour costs 60 (making's estimate; no shop publishes a rate). No shop was found that charges from a certain number of holes on.
- **Clampings:** none more. In five of the six places the M3 drill and tap are in the machine already; wrist bracket 2's two threads go right through its 9 mm, from the side where the tap is. Only the forearm's side towards the upper arm has nothing drilled today: three more tools there, half a minute.

## The other ways

| | New threads | For | Against |
|---|---|---|---|
| **Leave it** | 0 | nothing to change | on the forearm, the wrist and most of the base plate a mistake waits weeks for a new part |
| **The rule above** (decided) | 40 | one distance to remember, on every face where a fixture has room | the parts it touches go through CAM again, which they do anyway with the shoulder's motor and the yoke |
| **A thread every 19 mm on every free face** | some 200 | a fixture fits anywhere | half an hour of tapping, and most of them on faces where nothing taller than 4 to 8 mm has room |

## What follows

What the review asks of each: a key reaches it with the arm together, nothing lies over it, a fixture has room beside it, and it is said which piece of the skin comes off for it.

1. The threads go into `CAD/mounts.py` as spares, in one pass with those the skin needs and with what changes anyway for the shoulder's motor and the camera yoke. The drawings, the drawing notes and the checks follow from there.
2. Making runs the changed parts through CAM once.
3. The rule has its line in [`docs/mechanics.md`](../../mechanics.md), so that whoever draws a fixture finds it.
