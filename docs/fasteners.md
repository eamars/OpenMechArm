# Fasteners and small parts: the review

**Done on every part of our own metal (owner, 2026-12-24).** Open: what the tables below still list.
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

## Pins

A pressed pin rests on the shop's hole: a Ø8 pin (m6) in an N7 hole takes 2 to 7 kN to press in, and in an H7 hole it can fall out. Only the hotend's tool plate still has two.
A thread holds but does not locate: there is about 0.2 mm of play round a screw. Where a place matters, a step milled into our own part gives it.

| Pins | Job | Proposal |
|---|---|---|
| 2 of Ø6 on the hotend's tool plate | bring it back within 0.06 mm | taken up again with the hotend, the one place where a pin may be worth it. The flange has the two holes, as they cannot be added well later |
| Zero pin, one Ø4 x 60, a loose tool | finds each joint's zero | kept (owner, 2026-12-24): it slides in by hand and comes out again, and a tight hole is opened with a hand reamer. A thread would leave the zero a few tenths of a degree off |

**What it costs:** after the wrist or a camera has been off, it is measured again. That is already the rule for every other part.

## Washers

| Washers | Job | Proposal |
|---|---|---|
| 8 M8 under the bench | spread the load | go with the nuts |

## Where the design trusts a printed part's position

Nowhere any more. The cameras' seats had a pin each; now two screws hold a camera, and its place is measured after it is mounted ([`electrics.md`](electrics.md)). The hotend's tip is treated the same way: it touches a ball.

**Room for a printed part to sit a little off,** each joint turned alone from the zero pose, gripper and wrist camera on: moving parts keep 3 mm or more from every printed one, but for one place. The wire clamp
on the shoulder bracket's foot passes 1.0 mm over the end of J1's stop screw. The shoulder bracket drawn anew (2026-12-24) leaves that as it is: the clamp's screws sit in the middle of the foot's 5 mm edge, so the clamp cannot go higher. The new skin has to keep clear there too. The wrist camera may point 5° off and still see its work (its lens is assumed).

## What it adds up to

Screws, nuts, washers and pins take 10 lines of the BOM; before the first of these parts was done it was 28. With the bench's nuts and washers gone it is 8.

Gone from the upper arm and the forearm (2026-12-24):

- the elbow stop's pressed pin and the washer under its ring: an M8 x 40, the size the bench bolts have already
- the shoulder stop's separate key, its two pressed pins and two screws: the key is part of the spacer
- the two pressed pins in the forearm's end wall: a tongue milled on the wall
- the six M4 x 20 there: M3 x 20
- the four washers under the converter: its sheet asks for none
- the lid with its 17 screws and two nuts

Gone from the bracket between J4 and J5: the countersunk M3 x 6 in its wire strap. Now M3 x 10 cap heads on ears 2 mm thick. The same strap sits on the next
bracket, so the countersunk screws are gone from the arm.

Gone from the tool flange:

- the two low heads M3 x 20: all eight screws on J6 are the same cap head at 2 N·m, as nothing lies over them any more
- the captive hand screws: M6 x 16 cap heads. Not captive, and a 5 mm key at each tool change
- the steel wire clip: the plug's printed holder clamps the wires
- the gripper's two pins

Gone from the shoulder bracket (2026-12-24):

- the two pressed pins of the shoulder's stops: M8 x 25 from behind, the rings on their thread
- the base's own stop ring: it takes the shoulder's
- the twelve M3 x 12 that hold the shoulder joint: M3 x 10, their heads sunk 2 mm
- the camera yoke's pin and its two M3 x 16: M3 x 10, further apart

Gone from the base (2026-12-24):

- the pressed pin of its stop: an M8 x 25 from below, the ring on its thread
- the eight M6 x 16 at the posts: M8 x 25 as well, thread glue on them
- the twelve M3 x 12 that hold the base joint: M3 x 10, as the wall under the ring is 5 mm now. The motion sensor takes M3 x 10 too
- all five M4, their toothed washer and their earth lug: M3
- the two pressed reference pins: two bored holes, in which a zero pin can stand
- the pins of the low cameras and of the four empty camera seats

Gone from the whole arm: the Ø3 zero pin. The Ø4 x 60 of the big joints now does all six. At J5 and J6 its holes sit in another place than the Ø3's did, or less
than 1 mm of metal would be left beside them.

Gone from the whole arm (2026-12-24, last round):

- M3 x 6 and M3 x 8: M3 x 10, as every place has the metal for it. M3 comes in 10, 20 and 25
- the thirteen toothed washers: the metal is bare, and a tightened screw's thread joins lug, housing and metal. A meter shows it at every lug
- the elbow's own stop ring: two of the same Ø30 x 7.5 rings on each other. One kind for all three stops, so one squeezed in a vice stands for all
- the gauge block for the elbow's stop: the screw's length sets it
- the M2 screws or foam tape behind J2 and J3: each clamp is one printed piece with a bridge to our own metal
- one of the two centring plugs: one plug with two ends

Every M8 is drawn to 12 N·m: the torque wrench goes no further, and the posts hold with x1.6. **No shims anywhere:** the four posts are made one length, as a set.
