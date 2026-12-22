# 011: Weight, stiffness and machine work of the metal parts

- Status: **drawn 2026-12-22.** The owner asked for the right balance, part by part, with data and simulation, and took all nine changes. What changed while
  drawing: §8.
- **Closes when** the printed fit check has gone together with these shapes. What the shop drawings must say is in [`009`](009-next-steps.md) step 8.
- **Changed since:** the shop review of 2026-12-23 ([`012`](012-dfm-review.md)) gave three brackets a third clamping back, so that no seat or small hole
  is cut at the end of a long tool: 17 clampings on the mill, 157 minutes, work 564. The numbers below are those of 2026-12-22.
- "Before" is the drawing of the morning of 2026-12-22; all versions in §6 are measured against it. To try the next idea on today's parts:
  [`CAD/trials/trials.py`](../CAD/trials/trials.py) draws a part with other sizes, cuts it out of its block on a grid, bends it by finite elements, and puts
  the result into the whole arm.

## 1. The answer

| The milled parts together | Before | Before, with one note on the drawings | Recommended | **Drawn** |
|---|---|---|---|---|
| Times a part is clamped | 20 | 16 | 13 | **14**: the stop's key is milled |
| Machine cutting *(compare, do not quote)* | 197 min | 181 min | 150 min | **149 min** |
| Aluminium bought for them | 18.2 kg | 17.4 kg | 14.9 kg | **14.7 kg** |
| Work: cutting, clamping and metal together (§4) | 634 | 597 | 519 | **526** |
| Different tools | 36 | 36 | 27 | **28** |
| 10 N sideways at the tool, at work | 163 µm | 163 µm | 151 µm | **153 µm** |
| The same, arm stretched out | 370 µm | 370 µm | 353 µm | **360 µm** |
| Weakest part, against yield | ×2.9 | ×2.9 | ×4.0 | **×3.9** |
| Payload the shoulder motor gains | | | +47 g | **+49 g** |

**The note:** "this face stays as the plate was supplied". It needs no redrawing. Without it four flat parts are turned over only to skim the face they were held by.

The 28 tools count on the three wide cable holes being milled round and on bevels cut with the spot drill; counted plainly it is 32. The lid, which a laser cuts, is not in the table; the count in
[`009`](009-next-steps.md) has it as the fifteenth.

![Block and part in section, before and as recommended](011/blocks.png)

Orange is what becomes chips. The upper arm and the forearm were thick only because of small rims that stuck out of them.

## 2. The nine changes

| | Change | What it gives | What it costs |
|---|---|---|---|
| 1 | **Flat parts from plate, its own surface left on:** base plate 12 mm, base top 12 instead of 13, end wall 12, tool flange's back | 4 clampings, 18 min of cutting, 1.0 kg of block | a note on the drawing. The base's posts grow by 1 mm |
| 2 | **Upper arm: one flat 30 mm plate.** Rim, pad and stop key come off. A 4 mm spacer, laser cut with the lid, and an 8 mm key, a small milled block, take their place. The elbow joint's screw heads lie on the flat face instead of sunk | 1 clamping, 19 min, 1.7 kg of block, 12 recesses | two loose parts; no rim to centre it (§5). The key needs two Ø4 dowels and two screws |
| 3 | **Forearm: one flat 30 mm plate**, without its rim | 1 clamping, 6 min, 0.5 kg of block | no rim to centre it |
| 4 | **Wrist bracket 1: the leg on J4 12 mm instead of 10** | 6 µm of 163, and the weakest part goes from ×2.9 to ×4.0 | 20 g of payload, since J5 and all beyond it move 2 mm outwards |
| 5 | **Wrist bracket 2: its side walls a quarter as high** | 69 g off the wrist, worth 57 g of payload. No thin walls 60 mm tall, no 60 mm deep corners | 0.6 µm; ×5.0 instead of ×6.4. Only together with change 4, or the two brackets touch at ±108° |
| 6 | **Shoulder bracket: the cable's slot right through the foot**, cut from below; the foot's low middle 80 mm wide instead of 70; some square corners round | 1 clamping. The third one was there for little more than that slot, 2 cm³ | 0.4 µm. A printed saddle fills the open slot under the wires |
| 7 | **Posts Ø30 instead of Ø25** | 3 µm at work, 12 stretched | 0.24 kg on the bench, where weight costs nothing |
| 8 | **Lid 2 mm instead of 1.5** | 4 µm | 40 g near the shoulder: 7 g of payload |
| 9 | **Fewer tools:** M3 wherever a thread is ours to choose (no M2.5), cable holes milled instead of drilled, the hand screws M6 like the ISO pattern (no thread inserts) | 36 tools become 27; the tool flange's 22 become 16 | sensor boards sit on a printed holder; the M6 threads can take an insert when worn |

**Four end mills do nearly all of it: Ø20, 10, 6 and 4.** With all eight
sizes of JLC's table to choose from it goes no faster. With only
three (Ø16, 8, 4) the parts before would take 36 min longer, the recommended ones 26.

## 3. What I advise against

- **Lightening holes.** Three holes in the upper arm's floor (Ø40, 40, 30) save 52 g and cost 2.5 µm at work and 7.9 stretched. That saves 11 g of payload. A floor
  1.5 mm thinner saves 83 g, costs less (1.5 and 6.3 µm), and no extra cutter path. The forearm shows the same.
- **Thinner bars at all.** 100 g off the upper arm is worth only 22 g of payload, and stiffness is what this arm is short of.
- **The shoulder bracket as two plates** *(a separate trial, not in the script)*. It saves 2 kg of block, and on paper about 10 % of the work, but needs four clampings instead of two and six more screws.
  Without the ribs, metal drops from ×5.6 to ×2.3. Which one wins depends on the price of a clamping, so the simpler assembly decides.
- **The forearm without its end holes.** Worked out in [`009`](009-next-steps.md): the tool gives 0.18 mm instead of 0.16, over the limit of 0.165.

**What 100 g costs in payload, by place:** base and shoulder bracket 0 g, upper arm 22 g, forearm 54 g, wrist 72 to 81 g, tool flange 88 g. So weight is worth
fighting from J5 outwards, and nowhere else.

## 4. How each part is held and cut

"Work" adds cutting, 10 min for each clamping, 13 min for each kg of block, and 7.5 min for screwing a plate down through its own holes before its outline is cut.

| Part | Block | Held and turned | Tools | Work now | Work then |
|---|---|---|---|---|---|
| Base plate | plate 306 × 306 × 12 | underside up, once: all holes, the screw heads' recesses, outline last* | 12 | 91 | 65 |
| Base top | plate 130 × 130 × 12 | underside up, once: Ø90 pocket, bore, holes, outline last* | 8 | 38 | 32 |
| Shoulder bracket | 122 × 80 × 127 | 1. on its flat front, rear up: the space for the joint, its pocket, holes. 2. underside up: rim, stop lug, foot screws, slot | 12 | 113 | 97 |
| Upper arm | plate 402 × 102 × 30 | outer side up, once: pocket, elbow joint's seat, all holes, outline last* | 10 | 132 | 88 |
| Forearm | plate 208 × 88 × 30 | 1. pocket side up: everything but the end, outline last*. 2. stood on its round end: eight holes | 10 | 77 | 63 |
| End wall | plate 90 × 88 × 12 | J4's side up, once, outline last* | 8 | 33 | 28 |
| Wrist bracket 1 | 88 × 86 × 60 | 1. the leg on J4 up. 2. J5's pocket up | 14 | 57 | 57 |
| Wrist bracket 2 | 105 × 75 × 70 | 1. open side up. 2. rear up: J6's seat | 12 | 58 | 56 |
| Tool flange | plate 90 × 86 × 10 | tool side up, once, outline last*; its back stays as supplied | 16 | 36 | 32 |
| **All** | | | **27** | **634** | **519** |

\* Once the holes are in, the plate is screwed down through them, so nothing has to grip the edge that is being cut.

**The order of tools is the same everywhere:** Ø20 clears the bulk, Ø10 the corners and faces, Ø6 and Ø4 the small seats; then spot drill, drills, reamers and taps; the outline comes last.

The table is the recommendation; the milled key adds one short clamping and 13 to the work. Beside these: four posts turned from Ø30 bar, and lid and spacer from the laser cutter.

**Where the time went before:** 51 min clearing bulk, 45 finishing, 68 on 318 holes and their tools, 33 on seats, slopes and the like, and 200 min of clamping. So chips are not
the problem; clampings, holes and tools are.

**What the cutters leave standing** is under 0.3 cm³ on every part: inside corners that come out a little rounder, clear of everything else.

## 5. What going without the two rims means

The rims centre the bars on the joints' ground seats, to a few hundredths. Without them the screws' play decides.

- **How much:** up to 0.2 mm sideways. The zero pin sets the bar's angle, and that play turns it as well: at worst 2.7 mm at the tool from the shoulder and 1.7 mm from the elbow.
- **It is a fixed error, not play.** Friction holds the bars: ×1.5 at the shoulder and ×1.8 at the elbow, at the joints' own limits, and ×1.6 when a stop is hit. The rims were never counted there.
- **Calibrating the arm once takes it out.** The arm needs that anyway.
- **The price: after a bar has been off, zero and calibration are done again.** With the rims it comes back by itself.
- **A turned plug makes this much smaller.** It fits the joint's bore and the bar's, sits there while the screws are tightened, and comes out again. One plug for each bar.
- The base joint's rim stays: that side is cut anyway.
- As supplied, a plate is not perfectly flat. 0.1 mm across the shoulder joint's output tilts the arm by about 1 mm at the tool *(estimate)*, fixed as well.

## 6. All versions tried

One change at a time, for the whole arm. "At work" and "stretched": sideways movement of the tool under 10 N, against the arm before. "Metal": margin to yield at the joints' own limits.

<!-- table -->
| Part | Version | Weight | At work | Stretched | Payload | Metal |
|---|---|---|---|---|---|---|
| Base | posts Ø20 instead of Ø25 | -195 g | +8.0 µm | +27.9 µm | +0 g | – |
| Base | plate 10 instead of 12 | -464 g | +0.9 µm | +3.0 µm | +0 g | – |
| Base | plate 15 | +696 g | -0.9 µm | -3.2 µm | +0 g | – |
| Base | **proposed: posts Ø30** | +239 g | -3.4 µm | -11.8 µm | +0 g | – |
| Shoulder bracket | no ribs | -30 g | +1.0 µm | +3.8 µm | +0 g | ×2.3 |
| Shoulder bracket | ribs 8 instead of 5.5 | +14 g | -0.3 µm | -1.1 µm | +0 g | ×6.8 |
| Shoulder bracket | foot 11 instead of 8.5 | +31 g | -0.5 µm | -1.9 µm | +0 g | ×6.8 |
| Shoulder bracket | **proposed: cable slot right through** | -15 g | +0.4 µm | +1.6 µm | +0 g | ×5.6 |
| Upper arm | floor 4.5 instead of 6 | -83 g | +1.5 µm | +6.3 µm | +17 g | ×6.8 |
| Upper arm | floor 8 | +111 g | -1.6 µm | -5.2 µm | -22 g | ×7.4 |
| Upper arm | edges 7 instead of 10 | -121 g | +3.7 µm | +14.1 µm | +26 g | ×5.9 |
| Upper arm | edges 13 | +119 g | -2.3 µm | -9.1 µm | -24 g | ×7.8 |
| Upper arm | three holes in the floor | -52 g | +2.5 µm | +7.9 µm | +11 g | ×7.2 |
| Upper arm | lid 1.0 instead of 1.5 | -40 g | +7.3 µm | +7.6 µm | +7 g | ×6.3 |
| Upper arm | lid 2.0 | +40 g | -4.3 µm | -5.8 µm | -7 g | ×7.5 |
| Upper arm | lid 2.5 | +80 g | -7.2 µm | -10.3 µm | -14 g | ×8.2 |
| Upper arm | floor 4.5, edges 7, lid 2.0 | -172 g | +1.1 µm | +15.9 µm | +39 g | ×6.2 |
| Upper arm | **proposed: one flat plate, lid 2.0** | -16 g | -3.5 µm | -1.5 µm | +5 g | ×7.5 |
| Forearm | floor 4.5 instead of 6 | -40 g | +1.6 µm | +1.5 µm | +21 g | ×7.1 |
| Forearm | floor 8 | +54 g | -1.5 µm | -1.4 µm | -29 g | ×7.2 |
| Forearm | edges 8 instead of 10 | -53 g | +4.2 µm | +4.1 µm | +28 g | ×6.7 |
| Forearm | edges 13 | +77 g | -4.0 µm | -4.0 µm | -41 g | ×8.0 |
| Forearm | two holes in the floor | -23 g | +1.9 µm | +2.0 µm | +12 g | ×7.0 |
| Forearm | end wall 10 instead of 12 | -15 g | +1.0 µm | +1.1 µm | +11 g | ×6.4 |
| Forearm | end wall 15 | +23 g | -1.0 µm | -1.1 µm | -17 g | ×8.5 |
| Forearm | **proposed: no rim** | -10 g | +0.7 µm | +0.7 µm | +6 g | ×7.1 |
| Wrist bracket 1 | leg on J4 8 instead of 10 | -14 g | +13.3 µm | +15.5 µm | +19 g | ×2.0 |
| Wrist bracket 1 | leg on J4 12 | +14 g | -5.7 µm | -6.0 µm | -19 g | ×4.0 |
| Wrist bracket 1 | leg on J4 14 | +29 g | -8.0 µm | -7.8 µm | -38 g | ×4.3 |
| Wrist bracket 1 | leg on J5 10 instead of 12 | -10 g | +4.2 µm | +5.2 µm | +7 g | ×2.9 |
| Wrist bracket 1 | leg on J5 14 | +10 g | -2.6 µm | -3.2 µm | -7 g | ×3.0 |
| Wrist bracket 1 | **proposed: leg on J4 12, inside corner 8.5** | +15 g | -6.4 µm | -6.9 µm | -20 g | ×4.0 |
| Wrist bracket 2 | floor 7 instead of 9 | -24 g | +1.0 µm | +1.0 µm | +20 g | ×5.5 |
| Wrist bracket 2 | floor 11 | +24 g | -0.5 µm | -0.5 µm | -19 g | ×8.8 |
| Wrist bracket 2 | side walls 3 thick instead of 4 | -28 g | +0.0 µm | +0.0 µm | +23 g | ×6.6 |
| Wrist bracket 2 | a window in each side wall | -17 g | +0.1 µm | +0.1 µm | +14 g | ×6.3 |
| Wrist bracket 2 | side walls half as high | -48 g | +0.1 µm | +0.1 µm | +39 g | ×6.3 |
| Wrist bracket 2 | no side walls | -78 g | +3.3 µm | +3.3 µm | +64 g | ×3.4 |
| Wrist bracket 2 | **proposed: side walls a quarter as high** | -69 g | +0.6 µm | +0.6 µm | +57 g | ×5.0 |
| All together | **the 6 proposed** | +144 g | -11.7 µm | -17.5 µm | +47 g | ×4.0 |
<!-- end of table -->

## 7. How sure is this

- **The cutting model** steps a cutter of each diameter over a 0.5 mm grid, with its holder, to the depth JLC allows for it. It finds what each can take and what stays. Its minutes rest on one
  published roughing setting and on assumed feeds, clamping times and metal price.
- **Which version wins does not hang on that.** The proposal saves 18 % of the work. With cutting twice as slow, clampings of 5 or 20 minutes, metal at 5 or 25 min per kg, or screwing
  down in 5 or 10, it saves between 15 and 22 %.
- **The bending** is compared in one mesh. In a finer one the four proposed parts tried come out within 0.3 µm of it.
- **Reviewed 2026-12-22** by an independent agent with its own measurements. It confirmed the clampings, minutes and kilograms, and found two foot screws' heads on metal the cutter could no longer reach,
  no fixing for the loose key, and a saving that looked too good (25 %). All three are corrected above. It did not repeat the bending.
- **Not simulated:** chatter, warping when much metal is cut away, the loose spacer's joint, the turned posts.

## 8. What the redraw added

![The redrawn parts: shoulder bracket from behind and from below, wrist brackets, upper arm with its spacer and key](011/parts.png)

**Changed while drawing**

- **The stop's key is milled, not laser cut.** Its dowel holes need to be round and square to the plate, and the screw heads sink into it.
- **A saddle under the wires instead of a longer strap.** With the slot open below, the wires would have bent over the edge of the joint's bore. A printed saddle carries
  them where the metal did.
- **The shoulder bracket's foot is flat between the ribs, with one 12 mm round corner up into each.** A Ø20 cutter makes it from behind. No step is left for a small one.
- **The foot is 110 mm wide instead of 116,** flush with the ribs, or a square step beside them would have asked for a third side.
- **Corners of radius 7 and 8, 60 to 70 mm deep, are now 10.5 or more:** Ø20 again, 95 mm long.
- **Wrist bracket 2 is cut flat at the back,** 28 mm behind J5's axis. It was 99.5 mm deep from there to its front, and a Ø20 cutter ends at 95. Metal would have
  stayed in J6's bore.
- **The key has a round inner end,** so that the whole width of the stop's rubber ring meets it. Its dowels are pressed into the arm and slide in the key, as two tight pairs would not line up.
- **An M8 washer under the elbow's stop ring** sets its height, now that the pin's hole goes right through.
- **The wires go through the shoulder and elbow joints after the bars are on,** as the centring plug needs the bore first. The order is in [`arm/order.toml`](../arm/order.toml).

**Reviewed 2026-12-22** by the same independent agent, on the drawn parts. It found six things: the bracket that was too deep, the ring that hung over the key's end,
the centring plugs without a size, the key's dowels, the pin's height, and thin threads in the foot's rear edge. The first five are changed as above; the threads are
to be tightened gently, and the order of assembly says so. It has not seen the changes themselves.

**Checks that were wrong**

- **How deep a cutter reaches was never checked.** The cutting simulation had shown the metal left in wrist bracket 2, and it was read as harmless. It is now part of `CAD/machining.py`:
  nothing may stay standing where another part or a joint has to be, and no lump over 150 mm³ anywhere.
- **The hard stops took the whole ring as hit,** also where the face ends under it. Now only what the face covers counts.
- Whether a wire lies on a sharp edge was judged by the middle of that edge. An edge that is sharp in one place and gentle in another came out wrong either way.
  It is now judged where the wire touches.

**The shops' tool lengths.** JLC lists how deep each cutter goes: Ø3 12 mm, Ø4 15, Ø6 25, Ø8 35, Ø10 45, Ø12 55, Ø16 75, Ø20 95, and 5 mm more at most. PCBWay gives a rule: a pocket up to 4 times the
cutter's diameter, 6 in special cases. Neither gives a length for drills. The project's check takes a standard long drill (DIN 340) and a holder 10 mm wider all round. What is left at the edge:

- Wrist bracket 2 is 94 mm deep where J6's seat is cut from the rear, 1 mm less than the Ø20 reaches.
- Small holes beside tall walls: two of Ø2.7 on wrist bracket 2 and two of Ø3.4 on the shoulder bracket. In a normal holder the drill hangs out 76 to 78 mm, in a slim one about 10.
- JLC advises threads no longer than 3 diameters. The base plate's M3 are drilled wider from below and threaded for 7 mm only.

## Sources

- Cutter diameters and reach, corner radii, walls, threads: [JLCCNC design guideline](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) and [threads](https://jlccnc.com/help/article/Threaded-Hole-Guideline).
  Special machine work at 20 USD an hour, 0.20 USD per thread above ten: [JLCCNC quotation guide](https://jlccnc.com/help/article/cnc-machining-quotation-guide).
- One clamping where possible, standard drills and radii, chamfers only where needed: [PCBWay](https://www.pcbway.com/helpcenter/cnc_engineering_questions/How_to_Reduce_CNC_Machining_Costs_with_Better_Part_Design.html).
- Roughing: 12.7 mm three-flute cutter, 8000 rpm, 5 mm deep, 20 % wide: [CGS Tool](https://www.cgstool.com/cgs-tool-carbide-end-mill-blog/milling-aluminum-with-cgs-ferocious-end-mills/).
- 6061 at about 4 USD per kg wholesale: [Alibaba seller guide](https://seller.alibaba.com/blogs/2026/southeast-asia/aluminum-alloy/procurement-guide-weight-strength-pricing-surface-treatment-alibaba-b2b); a weak source, so §7 varies it.
