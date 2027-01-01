# Shop drawings

An A3 sheet or more for each part that a shop makes for us, with the same name as the part's STEP file. The shape is the STEP file's; the sheet says what has to be hit. Each PDF is in English and Chinese. They are drawn anew one by one, every size on its own line and every hole with its data beside it, as [a shop wants them](../../.claude/skills/design-for-cnc/SKILL.md#the-2d-drawing): a sheet with a table of its holes is still of the old kind. A click on a picture opens the PDF. How each part is best held and cut is in [How each part is made](../making-sheets/README.md).

They are written by [`CAD/drawing.py`](../../CAD/drawing.py): it measures every size on the drawn part, takes every tolerance from [the table of tolerances](../accuracy.md#what-the-shop-drawings-must-ask), and stops at a face of the part that no word names. So nothing is changed here by hand. `python CAD/drawing.py current` tells which drawing is older than its part.

**No drawing goes to a shop before a second reader has gone over it.** Where little changed after the reader's yes, the master coordinator may go over just that and accept it. A sheet loses that word by itself when anything on it changes, and is open again.

## Settled: 16

|  | Part | Cut from | Second reader |
| --- | --- | --- | --- |
| <a href="forearm.pdf"><img src="forearm.png" alt="Forearm" width="300"></a> | [Forearm](forearm.pdf)<br>MET-FOREARM | block 219 x 98 x 35, 6061-T651 | 1 January 2027 |
| <a href="upper-arm.pdf"><img src="upper-arm.png" alt="Upper arm" width="300"></a> | [Upper arm](upper-arm.pdf)<br>MET-UPPER-ARM | block 410 x 102 x 45, 6061-T651 | 1 January 2027 |
| <a href="forearm-end-wall.pdf"><img src="forearm-end-wall.png" alt="Forearm end wall" width="300"></a> | [Forearm end wall](forearm-end-wall.pdf)<br>MET-FOREARM-END-WALL | 25 mm plate, 6061-T651 | 1 January 2027 |
| <a href="base-plate.pdf"><img src="base-plate.png" alt="Base plate" width="300"></a> | [Base plate](base-plate.pdf)<br>MET-BASE-PLATE | 12 mm plate, 6061-T651 | 1 January 2027 |
| <a href="base-top.pdf"><img src="base-top.png" alt="Base top" width="300"></a> | [Base top](base-top.pdf)<br>MET-BASE-TOP | 15 mm plate, 6061-T651 | 1 January 2027 |
| <a href="wrist-bracket-1.pdf"><img src="wrist-bracket-1.png" alt="Wrist bracket 1" width="300"></a> | [Wrist bracket 1](wrist-bracket-1.pdf)<br>MET-WRIST-BRACKET-1 | block 108 x 100 x 81, 6061-T651 | 1 January 2027 |
| <a href="wrist-bracket-2.pdf"><img src="wrist-bracket-2.png" alt="Wrist bracket 2" width="300"></a> | [Wrist bracket 2](wrist-bracket-2.pdf)<br>MET-WRIST-BRACKET-2 | block 106 x 93 x 81, 6061-T651 | 1 January 2027 |
| <a href="holder-plate.pdf"><img src="holder-plate.png" alt="Tool holder, plate" width="300"></a> | [Tool holder, plate](holder-plate.pdf)<br>MET-HOLDER-PLATE | 30 mm plate, 6061-T651 | 1 January 2027 |
| <a href="holder-foot.pdf"><img src="holder-foot.png" alt="Tool holder, foot" width="300"></a> | [Tool holder, foot](holder-foot.pdf)<br>MET-HOLDER-FOOT | 12 mm plate, 6061-T651 | 1 January 2027 |
| <a href="lock-ring.pdf"><img src="lock-ring.png" alt="Lock ring" width="300"></a> | [Lock ring](lock-ring.pdf)<br>MET-LOCK-RING | 6 mm plate, 7075-T651 | 1 January 2027 |
| <a href="tool-flange.pdf"><img src="tool-flange.png" alt="Tool flange" width="300"></a> | [Tool flange](tool-flange.pdf)<br>MET-TOOL-FLANGE | 20 mm plate, 6061-T651 | 1 January 2027 |
| <a href="tool-plate.pdf"><img src="tool-plate.png" alt="Tool plate" width="300"></a> | [Tool plate](tool-plate.pdf)<br>MET-TOOL-PLATE | 8 mm plate, 6061-T651 | 1 January 2027 |
| <a href="base-post-1.pdf"><img src="base-post-1.png" alt="Base post" width="300"></a> | [Base post](base-post-1.pdf)<br>MET-BASE-POST | round bar Ø35, 6061-T6 | 1 January 2027 |
| <a href="probe-post.pdf"><img src="probe-post.png" alt="Probe post" width="300"></a> | [Probe post](probe-post.pdf)<br>MET-PROBE-POST | round bar Ø20, 6061-T6 | 1 January 2027 |
| <a href="bench-strip.pdf"><img src="bench-strip.png" alt="Bench strip" width="300"></a> | [Bench strip](bench-strip.pdf)<br>MET-BENCH-STRIP | flat steel bar 40 x 10 | 1 January 2027 |
| <a href="lock-pad.pdf"><img src="lock-pad.png" alt="Lock pad" width="300"></a> | [Lock pad](lock-pad.pdf)<br>MET-LOCK-PAD | POM plate | 1 January 2027 |

## Open: 2, not for a shop as they stand

What is open on each stands beside it, with the way out of it. A row is a row of the table on the sheet.

|  | Part | Cut from | What is open |
| --- | --- | --- | --- |
| <a href="shoulder-bracket.pdf"><img src="shoulder-bracket.png" alt="Shoulder bracket" width="300"></a> | [Shoulder bracket](shoulder-bracket.pdf)<br>MET-SHOULDER-BRACKET | block 127 x 126 x 85, 6061-T651 | Somebody who had never seen the part built it from this sheet alone, and no size was missing. What made them stop was then put right: where datum C's line ends, a hole that was placed twice, the inside corners, the bevels' ends, the recess behind the M8. The master coordinator goes over that. |
| <a href="probe-foot.pdf"><img src="probe-foot.png" alt="Probe foot" width="300"></a> | [Probe foot](probe-foot.pdf)<br>MET-PROBE-FOOT | 20 mm plate, 6061-T651 | It is the foot for the probe that is drawn as the example. Which probe is bought is open, and another one takes another foot of the same family. A second reader has found its figures right. |
