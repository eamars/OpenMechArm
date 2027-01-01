# Fasteners and small parts: the review

**Done on every part of our own metal (owner, 2026-12-24), on the cameras, the gripper and the hot tool.** Open: the touch probe's foot, as it is drawn again in v3.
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
| 8 M8 nuts and washers under the bench | nothing locks them, and wood shrinks | gone (2026-12-24): there is no bench yet, so it is chosen to suit. M8 x 50 through a 30 mm top into threads in steel strips, 10 thick; under the base four in two strips. The threads are glued when the screws are tightened again after the first weeks |

## Pins

A pressed pin rests on the shop's hole: a Ø8 pin (m6) in an N7 hole takes 2 to 7 kN to press in, and in an H7 hole it can fall out. None is left on the arm.
A thread holds but does not locate: there is about 0.2 mm of play round a screw. Where a place matters, a step milled into our own part gives it.

| Pins | Job | Proposal |
|---|---|---|
| 6 bearing rollers Ø6 x 10 in the tool flange | the seats that every tool's balls sit on | new with the quick mount (2026-12-24): hard, round and cheap. Set in epoxy in milled pockets, no press fit. Dowel pins are softer: the balls would dent them |
| Zero pin, one Ø4 x 60, a loose tool | finds each joint's zero | kept (owner, 2026-12-24): it slides in by hand and comes out again, and a tight hole is opened with a hand reamer. A thread would leave the zero a few tenths of a degree off. One of its two holes at each joint is a slot ([`mechanics.md`](mechanics.md)) |

**What it costs:** after the wrist or a camera has been off, it is measured again. That is already the rule for every other part.

## Washers

Two kinds. Wide M3: two lie under each tool's earth lug screw, where the usual M3 x 10 would otherwise come out behind and touch the flange. M4 of 300 HV: one under each of a tool's three shoulder screws. It passes the lock's pull on to the soft plate, and it sets how high the screw's head sits: a lock that shuts too early or too late gets another one.

## Where the design trusts a printed part's position

Nowhere any more. The cameras' seats had a pin each; now two screws hold a camera, and its place is measured after it is mounted ([`electrics.md`](electrics.md)). The hotend's tip is treated the same way: it is found again after the head has been off ([`accuracy.md`](accuracy.md)).

**Room for a printed part to sit a little off,** each joint turned alone from the zero pose, the gripper and the wrist camera on: moving parts keep 3 mm or more from every printed one, but for one place. What
hangs on the right edge of the shoulder bracket's foot, a wire clamp and the T board's carrier, passes 1.0 mm over the end of J1's stop screw: its screws sit in the middle of that edge, which is 5 mm high, so it cannot go higher. The skin keeps clear there too. The wrist camera may point 8° off and still see its work, by the least its lens covers.

## What it adds up to

Eleven kinds of socket head screw, two of washer and one of insert are left in the BOM, and no nut. Before the first of these parts was done, screws, nuts, washers, pins and inserts took 28 lines.

Gone from the upper arm and the forearm (2026-12-24):

- the elbow stop's pressed pin and the washer under its ring: an M8 x 40
- the shoulder stop's separate key, its two pressed pins and two screws: the key is part of the upper arm
- the spacer between the shoulder joint and the upper arm: a pad on the arm itself
- the two pressed pins in the forearm's end wall: a tongue milled on the wall
- the six M4 x 20 there: M3 x 20
- the lid with its 17 screws and two nuts

Gone from the bracket between J4 and J5: the countersunk M3 x 6 in its wire strap. Now M3 x 10 cap heads with 2 mm of plastic under them, and on the next
bracket the same screws with 4 mm. So the countersunk screws are gone from the arm.

New with the wedge ring: three M2 x 3 for its pads. Gone with it: nine disc springs, three M3 x 10 and their washers.

Gone from the tool flange:

- the two low heads M3 x 20: all eight screws on J6 are the same cap head at 2 N·m, as nothing lies over them any more
- the captive hand screws, then the M6 x 16 cap heads: a tool goes on without a screw
- the steel wire clip, then the plug and its printed holder
- the gripper's two pins, and the hotend's

New with the gripper: four M3 x 6, because the threads in its motor's back are only 4 deep, and four threaded inserts in its printed body, for its rails. Its other screws are the arm's M3 x 10 and M3 x 20.

New with the camera in front of the arm: four wood screws 5 x 25, as its post stands on the bench's wooden top and carries nothing else. The power box's angles take the same.

New with our own boards, the same M3 x 6 again: two through the contact block's ears, where the metal is 8 thick and an M3 x 10 would press on J6. The boards' power wires are plugged, not screwed, so no small screw can fall between live terminals.

New with the cameras: M2.5 x 8, four for each of the bench's two, straight into its printed mount. The camera is bought and its four inner holes are 2.8 wide, so no M3 goes through. Pegs and a clamp would
have spared the size, but they hold a board loosely, and a camera must not move on its mount.

**The cameras' screws, gone through: nothing changes.**

- **The bench cameras' M2.5 x 8 stay,** although nothing else on the arm takes them. The hole is the camera's, so none of our parts can spare it. M2 would be on the list already, but its head would lie on a rim of half a millimetre and leave the camera 0.4 mm to slip, where M2.5 leaves 0.15.
- **No lock nut behind them,** although a camera must not move. All eight can be seen and tightened again. A screw that has cut its own thread does not turn out by itself, and if the plastic gives with time, the camera can shift by those 0.15 mm only. Nuts would add a kind and ask for longer screws.
- **The wrist camera's five M2 x 6 stay.** The holes in its board are as wide as the screw, so it cannot shift at all.
- **One M8 x 25 holds the head on the mast.** It turns on that screw alone, so its hold is friction. With two thirds of the pull gone into the plastic (assumed) it still stands twice what 10 N at the camera's cable ask. It is tightened once more after the first weeks, as the manual says.
- **The rest is the arm's usual:** two M3 x 10 into the flange's ear for the wrist's bracket, four wood screws for the front camera's post.


The lock's switch is held by two M2 x 6 (2026-12-26): its own two holes take no other. The wrist's small camera takes the same screw, as the holes in its board are 2 wide too: four for that board and one that holds its head in its seat. They hold it to a small printed bridge, in place of glue: a switch that is glued in cannot be set again.

New with the tool mount: shoulder screws Ø5 x 10 with an M4 thread, three in every tool plate. They are the only special screws. The part around them could not change instead: the ring pulls at
their heads, and only a shoulder sets a head's height closely.

Gone from the shoulder bracket (2026-12-24):

- the two pressed pins of the shoulder's stops: M8 x 25 from behind, the rings on their thread
- the twelve M3 x 12 that hold the shoulder joint: M3 x 10, their heads sunk 2 mm

Gone from the base (2026-12-24):

- the pressed pin of its stop: an M8 x 25 from below, the ring on its thread
- the eight M6 x 16 at the posts: M8 x 25 as well, thread glue on them
- the twelve M3 x 12 that hold the base joint: M3 x 10, as the wall under the ring is 5 mm now
- all five M4, their toothed washer and their earth lug: M3
- the two pressed reference pins: two bored holes, in which a zero pin can stand
- the pins of the low cameras and of the four empty camera seats

Gone from the whole arm: the Ø3 zero pin. The Ø4 x 60 of the big joints now does all six. At J5 and J6 its holes sit in another place than the Ø3's did, or less
than 1 mm of metal would be left beside them.

Gone from the whole arm (2026-12-24, last round):

- M3 x 6 and M3 x 8: M3 x 10, as every place had the metal for it. M3 x 6 is back for the gripper and our own boards. M3 comes in 6, 10, 20 and 25
- the thirteen toothed washers: the metal is bare, and a tightened screw's thread joins lug, housing and metal. A meter shows it at every lug
- the gauge block for the elbow's stop: the screw's length sets it
- the M2 screws or foam tape behind J2 and J3: each clamp is one printed piece with a bridge to our own metal
- the Ø8.4 holes for the posts' M8: Ø9, as at every other M8

Every M8 is drawn to 12 N·m: the torque wrench goes no further, and the posts hold with x1.6. Only the shoulder's two stop screws take 8 N·m, as a hit bends those the most and their own pull adds to it. One M8 has only 10 mm of thread, less than one and a half diameters: the base's stop. Drawn to 12 N·m that holds with x2.7. **No shims anywhere:** the four posts are made one length, as a set.

## Round posts, and what keeps them from turning

A screw in a post's end also turns the post. Tightened to 12 N·m, 5 to 8 N·m of that go through the thread into the post, and only friction under its end holds against them; before the screw bites, nothing does. Undoing asks for more, as cured thread glue has to break first: up to 42 N·m.

| Post | Held by | Why this way |
|---|---|---|
| The base's four, Ø34 | their upper ends, flat on two sides, 22 mm across, stand in a groove 22.4 wide and 3 deep, straight across each corner of the top plate's underside. So the posts go onto the top plate first. Of each flat 15 mm stay free below the plate, for a 22 mm spanner | no tool and no third hand. A groove along the plate's side leaves too thin a lip, as the plate's corner is as round as the post |
| The tool holders' four and the touch probe's two, Ø20 | two flats near the upper end, 17 mm across, for a spanner: 15 long on the touch probe's, 10 on the others, which are bought and need an open spanner with thin jaws | their plate ends 10 mm from the post's middle: outside a groove there would be too little metal, however it is cut. Near the foot, boards and cables are in the spanner's way at the touch probe's posts |

![The base's posts in their grooves, and a holder's post held by a spanner](pictures/round-posts.png)

`python CAD/posts.py` has the sums, `python CAD/part_pictures.py` the picture. The top plate's corner, bent by a post that turns in its groove with 42 N·m, sees 241 of 275 MPa. What that stands on:

- **The 42 N·m** are from Henkel's sheet for Loctite 243 (November 2020): what breaks a nut loose that nobody had tightened, 3 N·m for an M6, 26 for an M10, 44 for an M16. The highest of the three is taken, by area of thread, for an M8 glued along all of its 21 mm. The manual asks for glue on the screw's end only, which is a fraction of that.
- **The sheet is for steel.** It gives nothing for aluminium.
- **In the plate** the post is taken as rigid, with all its play to one side and no friction. 5 mm³ of metal may be over the limit, a dent where the post's edge presses.

`python CAD/fit.py` looks at every round part that a screw goes into along its axis: something it stands in has to stop it within 4°, or a spanner has to reach two flats on it past everything already fitted.
