# Fasteners and small parts: the review

**Open. Nothing here is decided, and the design and [`BOM.csv`](../BOM.csv) still show the arm as it was before.** Begun by the owner on 2026-12-24.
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
| 14 screws between our own metal parts: 8 M6 at the posts, 6 M4 at the end wall | thread glue is asked for only in the joints and at the stop key | the same medium glue. Not where a screw holds printed ABS: it can crack it |
| 4 countersunk M3 x 6, the wrist's wire straps | the head is as wide as the strap's ear. A cap head keeps 4.2 mm to the nearest moving part | M3 x 8 cap heads, ears 2.0 mm thick |
| 2 low heads M3 x 20, tool flange | they take 1.2 N·m instead of 2, which leaves x1.3 against slipping instead of x1.5 | cap heads. The one on the earth lug needs its recess and wire slot 0.8 mm deeper |
| 3 captive M6 hand screws on each tool, no product chosen | a special part | M6 x 16 cap heads. Not captive, and a 5 mm key at each tool change. With the hotend that key touches the outline of its frame at one screw |
| M4: three screw lengths, a toothed washer and a ring lug | in the end wall M3 of class 12.9 holds as much as the M4, which are counted as 8.8: x2.4 against x2.5 | M3 everywhere, no M4 at all |

## Pins

A Ø8 pin (m6) in an N7 hole is 0.010 to 0.034 mm tight, and takes 2 to 7 kN to press into 12 mm of aluminium. If the shop makes the hole H7, the same pin can fall out.
A thread holds but does not locate: there is about 0.2 mm of play round a screw. Where a place matters, a step milled into our own part gives it.

| Pins | Job | Proposal |
|---|---|---|
| 4 of Ø8, pressed: hard stops of J1, J2, J3 | carry the ring that takes a runaway, up to 2.2 kN | M8 cap screws in tapped holes, the ring on the thread. Bent to 390 MPa at most; class 12.9 yields near 1,080. The head sets how far the screw stands out, so the 16 mm gauge goes too. Room: free at J3; at J2 the heads need a recess, as they meet the bracket's rib |
| 2 of Ø4, pressed: stop key | carry the shoulder's stop | key and spacer milled as one piece, held by the joint's own 16 screws. The key, its pins and its two screws go. The web between them clears the screw heads by 2.5 mm over the whole turn; about x1.7 against slipping |
| 2 of Ø4, pressed: forearm's end wall | place the wrist, and carry it while it is screwed on | a step on the wall that hooks over the forearm. The six screws hold without the pins |
| 2 of Ø4, pressed: reference in the base plate | a point to find the bench by | two bored holes do the same |
| 2 of Ø4, 1 of Ø3: camera posts and yoke | bring a camera back to its place | none: a pin cannot do that through a printed mount (below) |
| 2 of Ø6 on each tool plate | bring a tool back within 0.06 mm | none for the gripper. Taken up again with the hotend, the one place where a pin may be worth it |
| Zero pins, Ø4 and Ø3, loose tools | find each joint's zero | kept: they slide, and a tight hole is opened with a hand reamer. Ø4 fits at the wrist too (2 mm of metal left), so one kind does |

**What it costs:** after the wrist or a camera has been off, it is measured again. That is already the rule for every other part.

## Washers

| Washers | Job | Proposal |
|---|---|---|
| 8 M8 under the bench | spread the load | go with the nuts |
| 1 M8 under the elbow's ring | sets the ring's height | a ring 15 mm high instead of 14. No ring is chosen yet |
| 4 M3 under the converter's screws | none on record | none: the screw then goes 0.5 mm deeper, which is clear. The maker's sheet to be read first |
| 6 toothed M3, one under a screw of each joint | earth the joint's shell | probably none: the teeth bite our part, not the shell, which is reached through the screw's thread either way. Measured on the first joint, thread glue on |
| 6 toothed M3 and 1 M4 under the earth lugs | earth each part | the same measurement decides |

## Where the design trusts a printed part's position

The cameras, and only there as far as found:

- [`electrics.md`](electrics.md) says every camera seat has a pin, "so a camera comes back to its place and the place is known from the drawing". On a printed mount neither is true.
- The metal has seven pin holes for it: six in the base plate, four of them for seats not used yet, and one in the shoulder bracket.
- No step anywhere says that a camera's place is measured after it is mounted.

**Proposal:** no pins. The two screws that every camera seat has already locate it well enough. Each camera's place is a measured value, taken again whenever it or its mount has been off. The hotend's tip is already treated so: it touches a ball.

**Room for a printed part to sit a little off,** each joint turned alone from the zero pose, gripper and wrist camera on: moving parts keep 3 mm or more from every printed one, but for one place. The wire clamp
on the shoulder bracket's foot passes 1.0 mm over J1's stop pin. It gets more room when it is next drawn, and the new skin has to keep clear there too. The wrist camera may point 5° off and still see its work (its lens is assumed).

## What it adds up to

Screws, nuts, washers and pins take 28 lines of the BOM today. With all of the above it is about 14.
Already gone, with the upper arm's lid (2026-12-24): its 17 screws and the two M3 nuts behind it.

**Checked** on the drawn parts, in a copy: cap heads at the straps, the tool's M6. **Only worked out,** to be drawn first: everything that changes the metal.
