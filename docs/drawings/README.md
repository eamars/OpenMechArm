# Shop drawings

One sheet for each metal part that a shop makes for us, A3, with the same name as the part's STEP file. The shape is the STEP file's; the sheet says what has to be hit. A click on a picture opens the PDF. How each part is best held and cut is in [How each part is made](../making-sheets/README.md).

They are written by [`CAD/drawing.py`](../../CAD/drawing.py): it measures every size on the drawn part, takes every tolerance from [the table of tolerances](../accuracy.md#what-the-shop-drawings-must-ask), and stops at a face of the part that no word names. So nothing is changed here by hand. `python CAD/drawing.py current` tells which drawing is older than its part.

**No drawing goes to a shop before a second reader has gone over it.** The last column says for which that is done; it empties by itself when anything on the sheet changes.

|  | Part | Cut from | Second reader |
| --- | --- | --- | --- |
| <a href="tool-plate.pdf"><img src="tool-plate.png" alt="Tool plate" width="300"></a> | [Tool plate](tool-plate.pdf)<br>MET-TOOL-PLATE | 8 mm plate, 6061-T651 | not yet |

## Without a drawing so far

Forearm, upper arm, forearm end wall, base plate, base top, shoulder bracket, camera yoke, wrist bracket 1, wrist bracket 2, holder plate, holder foot, lock ring, tool flange, switch bridge, probe foot, base post 1, holder post, probe post, thick centring plug, thin centring plug, bench strip.
