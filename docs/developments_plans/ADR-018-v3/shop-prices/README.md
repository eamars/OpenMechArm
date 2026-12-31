# What the shops ask for our metal

**Six parts at JLC, 31 December 2026:** the metal of today's tool mount, uploaded to [JLC's quote page](https://jlccnc.com/cnc-machining-quote) only to see the prices. Nothing was ordered or put into the cart, and nobody there was asked anything.

**Without the lock ring they come to US$484,** delivery not counted. **JLC does not take the lock ring:** its steels begin at 4 mm, and the ring is 3 mm thick. PCBWay has not been asked yet.

**Its analysis looks at one thing only, thin walls,** and finds none that has to change. [What it marks, and what we make of it](#what-their-analysis-says).

All prices are in US dollars, for "Standard: 6 days". They are the page's own, "for reference only", until a person at JLC has reviewed the part. Aluminium 6061, no surface finish.

| Part | Pieces | Class picked | One piece | All pieces | What the quote page says |
|---|---|---|---|---|---|
| Tool flange | 1 | ±0.02 | 115.27 | **115.27** | nothing |
| Tool plate | 2 | ±0.05 | 45.55 | **76.30** | nothing |
| Tool holder, plate | 3 | ±0.05 | 59.41 | **149.58** | nothing |
| Tool holder, post | 4 | ±0.05 | 33.53 | **98.36** | nothing |
| Tool holder, foot | 3 | ISO 2768 medium | 19.52 | **44.64** | nothing |
| Lock ring, in 45# steel as a stand-in | 1 | ±0.05, the tightest it offers for steel | 46.29 | not to be had | "Your model thickness exceeds the material's limit range of 4mm-220mm. Try to select other materials." |

At these numbers of pieces one more tool costs 38 for its plate, and its place on the bench 114: a holder's plate, two posts and a foot.

## What our tolerances cost

The page has four classes and multiplies the cutting by them. It was the same on all five parts where more than one class was tried: medium 1, ±0.10 1.1, ±0.05 1.3. **±0.02 takes 2.5 times,** seen on the flange alone. Material and "engineering fee" stay.

| | As drawn | One class looser | Difference |
|---|---|---|---|
| Tool flange, 1 | 115.27 at ±0.02 | 66.87 at ±0.05 | 48.40, or 42 % |
| Tool holder, plate, 3 | 149.58 at ±0.05 | 133.47 at ±0.10 | 16.11, or 11 % |

**Five places put the flange into the dearest class:** the hole for the centring plug (Ø11 H8), the hub (Ø53 +0 / -0.05), the bay of the switch (+0.05 / 0), the zero pin's slot (4.00 to 4.03) and the face that must be flat to 0.03. All its other sizes are asked to ±0.05 or wider.

## What their analysis says

After the upload the page works out size, volume and "thin wall: yes or no", which was "no" for all six. A click on a part's picture opens a 3D view with "Analysis Results": a map of thin metal, yellow from 0.5 to 1.2 mm, red below 0.5. It gives no words and no sizes, and it colours whole facets, so a mark is larger than the thin place. The view belongs to JLC's 3D printing site, so its limits may be meant for prints. For milled metal JLC's own guide advises 0.8 mm.

![The tool flange from both sides and the lock ring, with what JLC marks as thin](jlc-thin-walls.png)

The tool plate and the holder's plate, post and foot have no mark. The sizes below are measured in our own STEP files.

| Marked | What is there | Ours |
|---|---|---|
| Tool flange, outside of the three roller pockets, yellow | A wall 1.6 mm thick, 1.05 at four of the pockets' six outer corners, 3.5 deep. The rollers end 1.2 mm before it and do not press on it | **Taken up, as a word to the shop:** in our second clamping soft jaws press on just this rim. They should press between the pockets. The shape stays |
| Tool flange, the three ways for the shoulder screws' heads, yellow | 1.75 mm to the rim. Only at the very front does the bevel, which helps the heads in, leave 0.75 | Turned down: a lip, not a wall |
| Tool flange, its hub and the pockets' inner side, yellow | 1.25 mm beside the recesses of J6's screw heads, over 2.4 mm of height. 1.1 mm between one pocket and the hole beside it | Turned down: more than the 0.8 advised, and the heads press on the floor, not on this wall |
| Lock ring, beside the bay of the switch, red and yellow | A ridge 0.2 mm high and about 2 long, left between the seat of a screw's head and the bay, down to 0.2 wide | Turned down for the shape: it goes when the edges are broken, as the drawing asks. If the ring is drawn anew, let that seat run out into the bay |
| Lock ring, on the quote page | Steel only from 4 mm | **Taken up:** the ring needs another shop, or another thickness |

**What they mark and our check did not:** all of the thin walls. `CAD/machining.py` measures only the metal between two holes that lie side by side. The six parts are measured now; the other nine are not.

**What we flag and they pass over:**

- The flange's small tools: corners of R1.5 in the roller pockets and a slot 4 mm wide, both for a 3 mm end mill, and the 4.5 mm between hub and posts.
- How often a part has to be clamped, and how: two sides for the flange and the holder's plate.
- The tool plate's four holes of Ø3.4, which need a drill of their own.
- The lock ring's 86 minutes.
- Everything on the drawings. Nothing showed that a program reads them, and sizes finer than ±0.02 brought no remark.

So "no remark" from this page does not mean that a part is easy to make. The rest takes a person's review there, which we have not asked for.

## What surprised us

- **±0.02 is the finest they do.** Anything tighter "shall be processed as ±0.02mm". The plug's hole has 0.027 mm in all and the zero pin's slot 0.03, where ±0.02 may use 0.04. So JLC does not promise these two, and they have to be asked about before an order.
- **Threads cost nothing,** and neither does the drawing. Fixturing stood at 0 on every part, however often it has to be clamped.
- **Our minutes do not tell their price.** At the medium class the flange's cutting costs 40 for our 69 minutes, the foot's 10 for not quite 2.
- **More of the same saves a quarter to a third:** the second to fourth piece of a part cost 64 to 76 % of the first.
- **A price can be wrong.** In aluminium without a finish the ring came out at 7.84, with 0 for the cutting. Look at "Detail" beside each price.

## How it is done

About a minute and a half for each part, signed in at JLC in the app's own browser.

1. The STEP files go into the page's first file field, one after the other, some 8 seconds each. The page's sizes are held against ours.
2. "Edit Specifications" on a part. Surface finish "No". Threads "Yes" where it has any: a box opens, and the PDF drawing goes in there. Without threads the PDF goes in under the tolerance, where a field appears from ±0.05 on. A part with neither has no place for its drawing: the foot went without.
3. The class, by the tightest size of the drawing: half of the whole width counts, so +0 / -0.1 is ±0.05. Then the pieces. The price at the bottom changes at once, and "Detail" takes it apart.
4. The window is closed with "Discard". "Save" wants a description for the customs, so nothing was saved. The page therefore showed the other delivery times only for its own settings: the flange at 55.73 in 6 days would be 75.90 in 3 days and 49.68 in 11.
5. The map of thin walls: a click on the part's picture opens it in a new window, which the app's browser blocks when a program clicks. Its address stands as `previewUrl` in the page's answer `pollAnalysisFileResult`. Opened in a tab of its own, "Analysis Results" can be clicked about half a minute later; before that the click does nothing. Look at both sides of the part.

The lock ring's drawing was not uploaded, as the page turned the part down before.

**For the big run:** whoever orders in the end needs those descriptions for the customs. If they are given then, the 11 days can be priced as well.
