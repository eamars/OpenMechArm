# Each clamping: where it takes its place, and what has to agree

- **Asked:** From where does each clamping of each milled part take its place, and what has to agree with it?
- **Came out:** A table for all fifteen parts. Most pairs of faces forgive 0.1 mm of shift and of lean, or are measured away. Three do not: the pocket and screws of wrist bracket 2, the forearm's end threads, and both sides of the shoulder's stops.
- **When:** 2026-12-31

Behind [the page](README.md). Clampings as in `CAD/clampings.toml`, holes as `CAD/cam.py` sorts them (`which.py`), sums from `sums.py` and `driven.py`, all in this folder.

**H** harmless, **M** goes together and is measured away, **N** neither. "Raw" is sawn or supplied stock. A first clamping always takes its place from raw stock, which does no harm: nothing is there yet that it has to agree with.

## The eight parts at the joints

### Wrist bracket 2

| | Takes its place from | Cuts |
|---|---|---|
| 1, upper side | raw | both plates' shape, eight screw holes and the Ø11 bore for J5's output, the front face and the two sides of the plate for J6 |
| 2, back | lies on the plate for J6's front, jaws on its two sides, all from 1 | J6's pocket Ø70 and its floor |
| 3, front | stands on the plate for J5's rear end (1), one jaw on its upper face (1), **the other on raw stock** | J6's eight screw holes, its pin hole, the bore Ø52 |
| 4, underside | lies on the plate for J5's upper face (1), jaws on its two sides (1) | seat on J5, zero pin's slot, two spare threads |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J6's pocket and its screw holes | 2, 3 | H, all go in up to 0.12 | alone H; with the shift up to 0.2, where they bind: **N** |
| J6's pocket and its pin hole | 2, 3 | M, J6's zero by 0.19° | M |
| J5's bore, screw holes and seat | 1, 1, 4 | H | H, 0.01 over the bore's 9 mm |
| J5's bore and the zero pin's slot | 1, 4 | M, J5's zero by 0.19° | H |
| seat on J5 and J6's pocket | 4, 2 | M | M |

### Shoulder bracket

| | Takes its place from | Cuts |
|---|---|---|
| 1, front | raw | front face, bore Ø72, J2's twelve screw holes and pin hole, **the two M8 threads for the stops** |
| 2, back | lies on the front (1), jaws on the upright's sides (1). Middle: the bore Ø72, which it sees | J2's pocket Ø90 and its floor, the sensor's hole |
| 3, underside | the front on the fixed jaw (1), the upright's back on the loose one (2) | seat and rim on J1, its screw holes, slot, the base's stop, the magnet's hole |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J2's pocket and its screw holes | 2, 1 | H | H, bore and pocket touch each other: 0.02 at most |
| J2's pocket and its pin hole | 2, 1 | M, zero by 0.11° | H |
| J2's pocket and the stops' threads | 2, 1 | **N**, the rings differ by 0.2. Held by the drawing, Ø0.1 | H, 0.04 |
| J1's rim, screw holes, slot, stop | all 3 | one clamping | one clamping |
| seat on J1 and J2's pocket | 3, 2 | M | M |

### Upper arm

| | Takes its place from | Cuts |
|---|---|---|
| 1, outer face | raw | outline, J3's pocket Ø80, its twelve screw holes and pin hole; the Ø13.5 hole for the plug and sixteen screw holes for J2; the elbow's stop thread |
| 2, inner face | lies on the outer face (1), jaws on the bar's sides (1). Middle: the Ø13.5 hole, open after the first rough cut | pad on J2, **the two stop keys**, zero pin's slot, magnet's hole, twelve shallow recesses round J3's screws |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J3's pocket, screw holes, pin hole | all 1 | one clamping | one clamping |
| plug hole and J2's screw holes | both 1 | one clamping | one clamping |
| plug hole and the four key faces | 1, 2 | **N**, the rings differ by 0.2. Held by the drawing, ±0.05 | H |
| plug hole and the zero pin's slot | 1, 2 | M, zero by 0.11° | H |
| J3's screw holes and the recesses round them | 1, 2 | H, the heads have 0.5 | H |
| pad on J2 and J3's pocket | 2, 1 | M | M |

### Forearm

| | Takes its place from | Cuts |
|---|---|---|
| 1, inner face | raw | outline, the fork, its end face, the Ø11 bore and sixteen screw holes for J3, the board's threads |
| 2, outer face | lies on the bar's inner face (1), jaws on the fork's and the bar's sides (1). Middle: the Ø11 bore, open once the face is cut | seat on J3, zero pin's slot, magnet's hole, four spare threads |
| 3, end | stands against an angle plate with the seat (2). Across: the fork's two sides (1), felt up where the threads are cut. **Not said before v3** | six threads for the end wall, 213 mm up |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J3's bore and screw holes | both 1 | one clamping | one clamping |
| J3's bore and the slot | 1, 2 | M, zero by 0.13° | H |
| the fork's sides and the six threads | 1, 3 | H. The wall's tongue has 0.1 of air a side, its screws 0.14 | felt at the fork H; felt at the foot 0.2 more: **N** |
| seat on J3 and the end face | 2, 1 | M | M |

### Tool flange

| | Takes its place from | Cuts |
|---|---|---|
| 1, front | raw | front face, rim Ø82, the rollers' pockets, the ways Ø10.5 for the tool's screws, J6's eight screw holes, the Ø11 bore, the slot, the switch's bay, the threads for the springs' screws |
| 2, back | lies on the front (1), soft jaws bored to the rim (1). Middle: the Ø11 bore; angle: one of the ways Ø10.5 | seat on J6, the hub, the back of the wall, the three spring posts |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J6's bore, screw holes and slot | all 1 | one clamping | one clamping |
| hub with the lock ring, and the ways for the tool's screws | 2, 1 | H, see below | H, see below |
| hub and the switch's bay | 2, 1 | H, the switch is set on the arm | H |
| spring posts and the threads in them | 2, 1 | H | H |
| the back of the wall and the rollers' pockets | 2, 1 | H | H, see below |
| seat on J6 and the rollers' pockets | 2, 1 | M | M |

Mounts and switches that fail, in per cent, with every other tolerance as the drawings ask:

| | allowed | as drawn | 0.1 shift | 0.2 shift | 0.1 over 100 lean |
|---|---|---|---|---|---|
| the tool's screws do not go in | 0.5 | 0.17 | – | – | 0.34 |
| the ring does not pass its ridge | 0.5 | 0.18 | – | – | 0.30 |
| a switch does not pass as it is set | 15 | 4.7 | 5.3 | 6.9 | – |
| the switch says shut too early | 0.1 | 0.01 | 0.03 | 0.04 | – |

A dash: a shift changes no height, and this lean moves the ring sideways by 0.01 mm only.

Sideways a tool's screw has 0.4 mm of room in the ring's slot. The ring's own play on the hub, 0.1 to 0.18, takes up a shift of 0.1.

### Wrist bracket 1

| | Takes its place from | Cuts |
|---|---|---|
| 1, inside of the angle | raw | both plates' inner faces, eight screw holes and the Ø11 bore for J4 |
| 2, underside | the plate for J4's inner face on the fixed jaw (1), **the loose jaw on raw stock** | J5's pocket Ø70, its eight screw holes and pin hole, the wires' opening |
| 3, back | lies on the plate for J4's inner face (1), jaws on the plate for J5's sides (1). Middle: the Ø11 bore | seat on J4, zero pin's slot |

| Have to agree | Clampings | 0.1 shift | 0.1 over 100 lean |
|---|---|---|---|
| J5's pocket, screw holes, pin hole | all 2 | one clamping | one clamping |
| J4's bore and screw holes | both 1 | one clamping | one clamping |
| J4's bore and the slot | 1, 3 | M, zero by 0.19° | H |
| seat on J4 and J5's pocket | 3, 2 | M | M |

The jaw on raw stock does no harm here: all that J5 needs is cut in that one clamping. A round bar on that side is good practice all the same.

### Forearm end wall

1, back: from raw; J4's pocket, its screw holes and pin hole, the tongue, the holes for the forearm. 2, front: lies on the back (1), jaws on its sides (1); only made flat. All that has to agree comes from the first.

### Base top

One clamping: J1's pocket, screw holes, pin hole, the posts' grooves and holes, the stop's thread. Then its own four screws hold it before the straps come off, so it is never free. After that only the outline is cut.

## The other seven

| Part | Clampings | What is cut after the hold changes or the part is turned | |
|---|---|---|---|
| Base plate | 1, its own eight screws take over from the straps | the outline | H |
| Holder foot | 1, its own two screws take over | the outline | H |
| Lock ring | 1, three screws through its slots take over | the heads' seats and ramps, the outline. The shop makes the last cuts of bore, slots and seats in one hold, as our page says | H |
| Tool plate | 1, three screws through its threads take over | the outline, the room round the rollers | H, 0.5 of air there |
| Switch bridge | 1 | nothing | H |
| Holder plate | 2 | the underside, flat. It stands on the posts: a lean tilts the waiting tool by 0.1 over 100 | H |
| Probe foot | 2 | two threads for the screws on the probe's shank | H, the probe's tip is found by touch |

## A part's own 0.1, at the tool, before measuring

| Part | 0.1 shift | 0.1 over 100 lean |
|---|---|---|
| Base top | 0.10 mm | 0.49 mm |
| Shoulder bracket | 0.10 | 0.51 |
| Upper arm | 0.10 | 0.34 |
| Forearm and its end wall | 0.10 | 0.15 |
| Wrist bracket 1 | 0.10 | 0.10 |
| Wrist bracket 2 | 0.10 | 0.01 |
| Tool flange | 0.10 | 0.00 |

After measuring, 0.06 mm over the plate is left on the usual arm, with every part's seats true to 0.1 ([measuring](../measuring/README.md)).

## Screws in a seat whose holes come from the other side

Parts in a hundred in which at least one screw binds, holes Ø3.4:

| Shift | 0 to 0.12 | 0.15 | 0.20 |
|---|---|---|---|
| J2, twelve M3 | 0 | 24 | 100 |
| J6, eight M3 | 0 | 14 | 99 |

With holes of 3.6 none binds up to 0.20. Not needed if the three sentences are kept.

## Words changed for v3

| Where | Before | Since 2026-12-31 |
|---|---|---|
| Wrist bracket 2, its page and its drawing | "J6's screw holes and pin hole (3) are placed from its pocket (2), which is found again" | the three sentences of the page |
| Forearm, its page | nothing on where the end's threads take their place across | "felt at the fork's two sides, up where they are cut" |
| Seven drawings | square or parallel 0.05 | 0.1 |
| The same seven | nothing on how far apart the two seats are | ±0.1, along and across |
| Every drawing of a part that is turned over | nothing on where a later clamping takes its place | one line for each, from the tables above, as the owner asked |

Two references are new with the ±0.1, as the tables above had none for them. Shoulder bracket, third clamping: across from the upright's two sides, the seat's height from the top of the round R55, all cut in the first. Wrist bracket 1, second clamping: across from the straight sides of the plate for J5, the pocket's depth from that plate's inner face, both cut in the first.
