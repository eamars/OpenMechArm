# Fasteners and small parts: the review

**Done on the upper arm, the forearm, the two brackets of the wrist and the tool flange (owner, 2026-12-24); open on every other part,** which the design and [`BOM.csv`](../BOM.csv) still show as before.
When a point is decided, it goes into the drawing, the BOM and [`mechanics.md`](mechanics.md). When all are, this page is deleted.

## What the owner asks

- Nothing that can shake loose. A nut needs a reason, and something that locks it.
- Standard screws. Any other head needs a reason.
- Few different parts to keep in stock, washers and pins included. Our metal may be redrawn for that.
- Preferred: a thread, or anything else that does not rest on a tight fit between a hole from a shop and a part off the shelf. Pressed pins are the worry.
- A printed part may be located by slots or by two screws. That it comes back to the same place is never assumed, and the design has to cope with wherever it ends up.

## Screws and nuts

| Now | Finding | Proposal |
|---|---|---|
| 8 M8 nuts and washers under the bench | nothing locks them, and wood shrinks | tap M8 into the steel strips under the bench: no nuts, no washers. The threads are glued when the screws are tightened again after the first weeks. Needs strips about 8 mm thick, without the Ø9 holes. Otherwise lock nuts (DIN 985) |
| M8 x 40 through the bench | with a lock nut it reaches through 16 mm of bench top and strip together | not bought before both are measured |
| 8 M6 at the posts | thread glue is asked for only in the joints, at the elbow's stop and at the forearm's end wall | the same medium glue. Not where a screw holds printed ABS: it can crack it |
| 5 M4 on the base plate: 4 M4 x 12 at wire clamps, 1 M4 x 10 at the earth lug | the last M4 on the arm | M3, and no M4 at all |

## Pins

A Ø8 pin (m6) in an N7 hole is 0.010 to 0.034 mm tight, and takes 2 to 7 kN to press into 12 mm of aluminium. If the shop makes the hole H7, the same pin can fall out.
A thread holds but does not locate: there is about 0.2 mm of play round a screw. Where a place matters, a step milled into our own part gives it.

| Pins | Job | Proposal |
|---|---|---|
| 1 of Ø8, pressed: hard stop of J1 | carries the ring that takes a runaway, up to 1.0 kN | an M8 x 25 in a tapped hole, the ring on its thread, as J2's stops have it now |
| 2 of Ø4, pressed: reference in the base plate | a point to find the bench by | two bored holes do the same |
| 2 of Ø4: camera posts | bring a camera back to its place | none: a pin cannot do that through a printed mount (below) |
| 2 of Ø6 on the hotend's tool plate | bring it back within 0.06 mm | taken up again with the hotend, the one place where a pin may be worth it. The flange has the two holes, as they cannot be added well later |
| Zero pin, one Ø4 x 60, a loose tool | finds each joint's zero | kept (owner, 2026-12-24): it slides in by hand and comes out again, and a tight hole is opened with a hand reamer. A thread would leave the zero a few tenths of a degree off |

**What it costs:** after the wrist or a camera has been off, it is measured again. That is already the rule for every other part.

## Washers

| Washers | Job | Proposal |
|---|---|---|
| 8 M8 under the bench | spread the load | go with the nuts |
| 6 toothed M3, one under a screw of each joint | earth the joint's shell | probably none: the teeth bite our part, not the shell, which is reached through the screw's thread either way. Measured on the first joint, thread glue on |
| 6 toothed M3 and 1 M4 under the earth lugs | earth each part | the same measurement decides |

## Where the design trusts a printed part's position

The cameras, and only there as far as found:

- [`electrics.md`](electrics.md) says every camera seat has a pin, "so a camera comes back to its place and the place is known from the drawing". On a printed mount neither is true.
- The metal has six pin holes for it, all in the base plate, four of them for seats not used yet.
- No step anywhere says that a camera's place is measured after it is mounted.

**Proposal:** no pins. The two screws that every camera seat has already locate it well enough. Each camera's place is a measured value, taken again whenever it or its mount has been off. The hotend's tip is already treated so: it touches a ball.

**Room for a printed part to sit a little off,** each joint turned alone from the zero pose, gripper and wrist camera on: moving parts keep 3 mm or more from every printed one, but for one place. The wire clamp
on the shoulder bracket's foot passes 1.0 mm over J1's stop pin. The shoulder bracket drawn anew (2026-12-24) leaves that as it is: the clamp's screws sit in the middle of the foot's 5 mm edge, so the clamp cannot go higher. The new skin has to keep clear there too. The wrist camera may point 5° off and still see its work (its lens is assumed).

## What it adds up to

Screws, nuts, washers and pins take 19 lines of the BOM; before the first of these parts was done it was 28. With all of the above it is about 14.

Gone from the upper arm and the forearm (2026-12-24):

- the elbow stop's pressed pin and the washer under its ring: an M8 x 40, the size the bench bolts have already
- the shoulder stop's separate key, its two pressed pins and two screws: the key is part of the spacer
- the two pressed pins in the forearm's end wall: a tongue milled on the wall
- the six M4 x 20 there: M3 x 20
- the four washers under the converter: its sheet asks for none
- the lid with its 17 screws and two nuts

Gone from the bracket between J4 and J5: the countersunk M3 x 6 in its wire strap. Now M3 x 8 cap heads on ears 2 mm thick. The same strap sits on the next
bracket, so the countersunk screws are gone from the arm.

Gone from the tool flange:

- the two low heads M3 x 20: all eight screws on J6 are the same cap head at 2 N·m, as nothing lies over them any more
- the captive hand screws: M6 x 16 cap heads, the size the base posts have. Not captive, and a 5 mm key at each tool change
- the steel wire clip: the plug's printed holder clamps the wires
- the gripper's two pins

Gone from the shoulder bracket (2026-12-24):

- the two pressed pins of the shoulder's stops: M8 x 25 from behind, the rings on their thread
- the base's own stop ring: all three rings at the base and the shoulder are one kind
- the twelve M3 x 12 that hold the shoulder joint: M3 x 10, their heads sunk 2 mm
- the camera yoke's pin and its two M3 x 16: M3 x 10, further apart

Gone from the whole arm: the Ø3 zero pin. The Ø4 x 60 of the big joints now does all six. At J5 and J6 its holes sit in another place than the Ø3's did, or less
than 1 mm of metal would be left beside them.

Still on all of them: a toothed washer under each earth lug and under one ring screw of J3, J4, J5 and J6. The first joint on the bench decides them.

**Only worked out,** to be drawn first: everything still open above.
