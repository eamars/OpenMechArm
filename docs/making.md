# Making the milled parts: what real CAM shows

Each part goes through the same steps a shop takes: a block, a way to hold it, tools, tool paths. The paths are made by script in Fusion's Manufacture workspace. Then the block is cut along them in our own simulation, move by move, with tool, holder and jaws. The simulation is ours because Fusion lets no script run its own.

How a part is cut stays the shop's business. What this page is for: can the part be held, reached and finished, and what in its shape should change.

## How to run it

1. `python CAD/cam.py plan forearm` reads [`CAD/clampings.toml`](../CAD/clampings.toml), where each part's block, clampings and steps are written, and the part's STEP file.
2. In Fusion: `work("forearm", log)` in [`CAD/cam_fusion.py`](../CAD/cam_fusion.py), called until it says "finished". Two calls, half a minute.
3. `python CAD/cam.py check forearm` cuts the block and ends in pass or fail. `python CAD/cam.py show forearm` draws `out/making/forearm/forearm.png`.

It fails when a tool cuts into the part, a tool or its holder meets a jaw, a holder meets the metal, an end mill is driven straight down, a pass takes far more than planned, a jaw hardly touches, or metal is left standing. It tries itself on four moves with a known answer first.

**What it does not tell:** chatter, how much a part springs when it is let go, the finish, and what a shop charges. Feeds are ours, for a small mill of 10 000 rpm. The time to clamp and find zero is not in the minutes; we count 10 min a clamping, a guess.

## Two rules it taught

- **A part cut from a plate needs its second side anyway.** The vice has to hold something, and what it held is still there when the first side is done. So the second clamping is not there for a skim: it takes off the 3 to 5 mm the jaws had. A plate as thick as the part does not help either, as then nothing is left to hold while the outline is cut, unless the part is screwed down through its own holes.
- **Seats come last, lying on a milled face.** The part is laid on a face cut in the same clamping as the faces the seat has to be true to, never on the plate's supplied face.

## Clampings

Minutes are cutting and tool changes.

| Part | Clamping | How it is held | Tools | Minutes | Approved |
|---|---|---|---|---|---|
| Forearm, block 219 x 98 x 35 | 1. Over the inner face: all of the shape and every hole but six | Vice, on the block's lowest 3.5 mm | end mills 20, 10, 6, 4; drills 10, 6.5, 3.4, 2.5; centre drill; tap M3; bevel | 17 | asked |
| | 2. Over the outer face: the seat on the elbow joint, and the zero pin's slot | Vice, on the fork's sides near its root and with packers on the bar. It lies on the bar's milled face | end mills 20, 3 | 5 | asked |
| | 3. Over the end: six M3 threads for the wall | On end, 213 mm tall, its seat against an angle plate, two clamps over the bar | centre drill, drill 2.5, tap M3 | 1 | asked |

## The forearm

- **It can be made as drawn,** in three clampings and about 23 minutes. No long tool: the longest reach used is 30 mm, by the Ø20 and the Ø10.
- **The second clamping cannot be saved.** It removes 107 cm³, a third as much as the first, because the whole foot the vice held is still there.
- **The third is six holes and nothing else.** To save it, the wall would have to be screwed on from the side. The threads would then be in the wall's edges, which gives the wall a second clamping: nothing won.
- **For the shop drawing:** in the second clamping the part lies on the bar's milled inner face, not on the fork's two supplied ones. And the vice does not press on the fork's free ends: a normal vice force bends them by 0.05 mm or more.

## Against the quick estimate

`CAD/mill.py` said 31 minutes for the forearm, 8 of them added for fits; without those 23, as found here. It stays the quick way to compare two shapes. What it cannot see is how a part is held: it took the second clamping for a skim of 20 cm³.
