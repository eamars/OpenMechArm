# 012: Can a shop make these parts? Clamping and tools, part by part

- Status: **reviewed, changed and drawn 2026-12-23.** The owner asked for a second look at how each metal part is held and cut, because some of it
  looked hard on a CNC shop, and then for no pointed corners.
- **Closes when** the owner has weighed the three third clampings again and kept or dropped each (§1). They are allowed for now. The notes for the shop drawings (§5) are carried by
  [`009`](009-next-steps.md) step 8, the question to the joint maker by [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md).
- Looked at: every part's STEP file, hole by hole; the project's own cutting model; and the three brackets set up in Fusion's Manufacture workspace
  with real tool holders (§2).

## 1. The answer

**Nothing here is impossible to machine, and nine of the twelve kinds of part are easy or ordinary as they were. The difficulty sat in three brackets.**
Yesterday's count of two clampings each was reached by cutting deep: seats and small holes 60 to 94 mm down, beside tall walls. The project's check
counted that depth as free. A shop does not. A long tool bends, wanders and chatters, so the quote goes up or comes back with questions.

| Part | Clampings | Verdict | The hardest thing on it |
|---|---|---|---|
| Base plate | 1 | easy | its size, 300 mm square |
| Base top | 1 | easy | the Ø90 seat for the base joint: a fit |
| Four posts | lathe | easy | all four the same length |
| **Shoulder bracket** | 2, **now 3** | ordinary now | the shoulder joint's Ø90 seat, 61 to 72 mm down between the ribs |
| Upper arm | 1 | ordinary | a 400 mm plate hollowed from one side can bow |
| Stop key | 1 | easy | it is small |
| Lid and spacer | laser | easy | the spacer has to be flat and free of burrs (§4) |
| Forearm | 2 | ordinary | the second clamping stands 202 mm tall |
| End wall | 1 | easy | 0.95 mm of metal between twelve screw holes and the bore |
| **Wrist bracket 1** | 2, **now 3** | ordinary now | the leg on J4 is cut 70 mm down, past the other leg |
| **Wrist bracket 2** | 2, **now 3** | still the hardest part of the arm | J6's seat, 88 mm down, the cutter 2 mm above the floor all the way |
| Tool flange | 1 | easy | 18 tools for one small plate |

**What changed**

1. **Shoulder bracket: a third clamping, front up.** Fifteen holes, the bore and the upright's outline are cut from the flat front with short tools.
   Its two front edges are cut off at 45°.
2. **Wrist bracket 2: a third clamping, front up.** J6's bore, the zero pin's hole and now all twelve screw holes are cut from the flat front. J6 was held by nine
   screws, because three could not be drilled from behind; twelve hold ×3.0 instead of ×2.1.
3. **Wrist bracket 1: a third clamping, J4's face up.** It cuts the face that lies on J4's output, and the pin holes beside the tall wall, from the open side.
   The inside corner is R8 instead of R8.5, which a Ø16 ball cutter leaves in one pass.
4. **No pointed corners where a hand can meet them** (§6): 29 before, 13 now, and those are named for the drawing.
5. **The check now takes a standard drill in a standard chuck.** With that it asks for the third side on all three brackets by itself.

**What it costs:** 17 clampings on the mill instead of 14 (18 with the lid, where [`009`](009-next-steps.md) had 15), 157 minutes of cutting instead of 149,
and 564 instead of 526 in the "work" of [`011`](011-machining-balance.md) §4. That is 7 % more, for three brackets that a shop can quote without asking.

**Three brackets are in tier C again.** That tier is the owner's to allow. **Allowed for now** (owner, 2026-12-23), to be weighed again before the metal is
ordered; [`009`](009-next-steps.md) step 8 carries that. Dropping one changes how the part is cut, not its shape. What there is to weigh:

| Bracket | The third clamping costs | It buys | Going without it takes |
|---|---|---|---|
| Shoulder bracket | 16 of the work | two screw holes with a standard drill; the other thirteen holes, bore and outline with short tools; 6 mm less on the big cutter; the two front edges cut off | a long drill (DIN 340) for two holes; the front edges filed by hand |
| Wrist bracket 2 | 11 | J6's bore and holes from the front; the big cutter inside JLC's table (91.5 mm); twelve screws on J6, ×3.0 | a cutter of 96 mm, 1 mm past JLC's table; a slim holder for two holes; nine screws, ×2.1 |
| Wrist bracket 1 | 11 | J4's seat cut flat from above; the zero pin's hole and the pin holes drilled short; a sound way to hold the part | a slim chuck (ER11) standing 82 mm out for one reamed hole; a fixture to hold the part, or the shop adds the clamping by itself; the seat left as a face of the squared block |

The three together are the 38 between 526 and 564.

**One piece, not two.** Wrist bracket 2 as a floor and an end wall screwed together would be easier to cut: every cut shallow, the same three clampings. But the
corner between them carries the whole bending load, 35 N·m at the joint's limit. Screws in a 9 mm edge resist it with a lever of about 4.5 mm, so they are pulled
with about 7.8 kN; [`009`](009-next-steps.md) step 2 has two M4 in a 12 mm edge at ×1.3, against ×5.0 for the one piece. Making that corner strong puts metal at the
wrist, where 100 g costs about 75 g of payload, and adds a part, screws and pins to line up. More parts are not always weaker: the shoulder bracket in two
pieces came out stronger, and 160 g heavier. A screwed joint is weak where it must carry bending across a thin edge.

**Found on the way, and not changed:** the joint maker's manual asks for a rim and a flat, burr-free face under each output, tighter than a plate as supplied or a
laser-cut spacer promises. §4 has it, with a question for the maker.

## 2. The three brackets

![Sections through the three brackets with the cutter that reaches their deepest work, to scale](012/reach.png)

Dark is metal cut through the middle, light grey the rest of the part behind it. Orange is a Ø20 cutter, grey its holder (an ER32 collet chuck, 48 mm across).
Green is what the front clamping, or the new corner, does.

**Why depth is not free.** A cutter that stands twice as far out of its holder bends eight times as much. A standard Ø20 cutter stands out 45 mm.
At 96 mm it gives way about ten times as much, and the seat it cuts is a fit. The shop then needs light cuts, a boring head, or a special holder.

**Fusion, with the holder kept 2 mm clear of the part,** says how far the Ø20 cutter must stand out. JLC's table ends at 95 mm for Ø20.

| Bracket | Clamping | Two clampings, as planned | With the front cut first |
|---|---|---|---|
| Wrist bracket 2 | rear up: J6's seat, bore, holes | **96 mm** | **91.5 mm**, and only the seat is left to cut |
| | open side up | 71 mm | 71 mm |
| | front up | | standard, 45 mm |
| Wrist bracket 1 | the leg on J4 up | 84 mm | 84 mm |
| | J5's pocket up | standard | standard |
| Shoulder bracket | rear up: seat, ribs, holes, outline | 80.5 mm | **74.5 mm** |
| | underside up | standard | standard |
| | front up | | standard |

### Shoulder bracket

- **Was:** from behind, everything. That included fifteen holes through the upright: twelve of Ø3.4 for the joint's ring, one Ø4, and two of Ø8 that hold the
  stop pins by a press fit.
- **What forced the change:** two of the twelve. They lie 78 mm down beside the ribs, and a standard Ø3.4 drill stands 42 mm out of its chuck. The others,
  and the Ø8 pair with a standard reamer (78 of 93 mm), could be reached from behind.
- **Now:** all fifteen from the flat front, where nothing stands beside them.
- **What the third side buys:** no long drill, 6 mm less on the big cutter, the pins' press fit made where it can be measured, and the two front edges cut off
  (§6), which face down in every other clamping.
- **Without it:** a long drill (DIN 340) for those two holes would do, and saves 16 of the work. The front edges would then be filed by hand.
- **Still deep:** the Ø90 seat for the shoulder joint's ring lies 61 to 72 mm down between the ribs. That is the nature of this bracket. A boring head
  finishes it.

### Wrist bracket 2

- **Was:** from behind, J6's ring seat, its bore and nine Ø2.7 holes, 85 to 94 mm from the rear end. Fusion asks for a cutter of 96 mm, JLC's longest is 95.
  Two of the holes have 70 mm of metal beside them, and three more were left out because no drill reached them at all.
- **Now:** bore and all twelve holes from the flat front. From behind only the ring's seat is left, a pocket Ø52 and 3 mm deep.
- **What the third side buys:** the cutter is back inside JLC's table, the holes need no slim holder, J6 has all its screws, and what is left at depth is one round pocket.
- **Still hard:** that pocket centres J6. It is cut 88 mm down with the cutter 2 mm above the floor. The drawing should ask for no tighter fit than it needs (§5):
  J6 is the last joint, so a seat that is off centre moves the tool by the same small amount and nothing more.
- **Looked at and dropped,** by judgement, not worked out in numbers:
  - Two pieces: §1.
  - The seat cut from the front through the bore, with an undercutting (T-slot) cutter. It would save the third clamping, but the seat is a fit, cut blind
    behind a wall and hard to measure.
  - Moving the wall forward: J5 loses its ±110°.
  - A trough in the floor under the cutter, a shorter rear, a thinner wall: each takes metal from where the bracket is loaded, for a few millimetres less reach.

### Wrist bracket 1

- **Was:** two clampings, the leg on J4 up and J5's pocket up.
- **Why that does not work:**
  - The vice has nothing to hold. Once the leg's sloped edges and round end are cut, its flat sides are 1 mm high. A shop leaves stock under the part to
    grip, and faces it off afterwards: a third clamping, counted or not.
  - J4's zero pin hole, Ø3 and reamed, is 12 mm from the other leg, which stands 70 mm high. A standard collet chuck (ER16, 28 mm across) does not fit beside it.
  - The face that lies on J4's output was cut in no clamping at all: it was the bottom of the block.
- **Now:** the third clamping is that facing cut, with J4's face up. It makes the seat flat, as the joint maker asks (§4), and drills the zero pin's hole and
  the two holes for the joint's own pins from the open side, with short tools.
- **The inside corner between the legs lies across the cutter,** so only a ball cutter makes it. It was R8.5. R10, for a Ø20 ball, was tried first: the two
  brackets then come within 0.47 mm of each other at ±110°. R8 gives more room than before, and bends and holds the same (153 µm at work, ×3.9).
- **The two slopes on the leg's edges** can only be cut from this side. The Ø16 ball can smooth most of them; beside the wall they end 81 mm down, past what
  JLC lists for Ø16 (80 mm), so there they stay in steps (§5).
- **J5's pocket has a rim 2 mm thick.** The vice must not squeeze across it (§3).

## 3. Every part: which way up, what holds it, which tools

The order of tools is the same everywhere: Ø20 clears the bulk, Ø10 the corners and faces, Ø6 and Ø4 the small seats; then spot drill, drills, reamers
and taps; the outline last. Only what differs from that is named here.

| Part, block | Which way up, and what holds it | Tools and cautions |
|---|---|---|
| **Base plate**, plate 306 × 306 × 12 | Underside up, once. Clamped at its edges on a spare board; when the holes are in, screwed down through them and the outline cut | 13 tools. Both faces stay as supplied. M3 threads 7 mm deep and no deeper |
| **Base top**, plate 130 × 130 × 12 | Underside up, once, the same way | 9 tools. The Ø90 pocket centres the base joint: a fit, finished with a boring head or a measured last pass |
| **Posts**, Ø30 bar, four | Lathe: one end faced, drilled and tapped M6, cut off, the other end the same | One length for all four, or the top plate rocks |
| **Shoulder bracket**, 116 × 80 × 127 | **1. Front up,** lying on the rough rear, vice on the two sides: outline of the upright, bore, fifteen holes, the two front edges. **2. Rear up,** lying on the flat front, vice on the sides: the space for the joint, ribs, window, the Ø90 seat, five M3 in the foot's edge. **3. Underside up,** the upright hanging in the vice: rim, stop lug, foot screws, slot | 13 tools. Ø20 standing 74.5 mm out for clamping 2; boring head for the Ø90 seat; short reamer Ø8 in clamping 1. The ribs' 45° slopes come out in steps. A cutting tap for the M3 in the rear edge, where 1 mm of metal is left |
| **Upper arm**, plate 402 × 102 × 30 | Outer side up, once: clamped at its edges, then screwed down through its own holes for the outline | 12 tools. The pocket's R8 corners suit a Ø10 or Ø12 cutter. **It may bow** when 2 kg comes out of one side: rough, loosen, clamp again, finish. Reamer Ø8 for the stop pin, Ø4 for the key's dowels |
| **Stop key**, 34 × 8 × 45 | Once, cut out of a longer strip so that the vice has something to hold | 6 tools |
| **Lid, spacer** | Laser | The spacer lies under the shoulder joint's output: §4 |
| **Forearm**, plate 208 × 88 × 30 | **1. Pocket side up,** as the upper arm. **2. Stood on its round end,** against an angle plate or in a vice on its two flat faces: six M4 and two Ø4 pin holes in the end | 12 tools. The second clamping needs 202 mm under the drill, plus the drill. The two pin holes are blind: a slide fit here, the press fit in the end wall |
| **End wall**, plate 89 × 88 × 12 | J4's side up, once, outline last | 9 tools. Drill the twelve Ø2.7 before the bore is opened beside them: 0.95 mm of metal is left between |
| **Wrist bracket 1**, 88 × 88 × 60 and stock to grip | **1. The leg on J4 up** (seen from the open end of the other leg), held by the stock left under J4's face: the space between the legs, the leg's recesses, the corner, the slopes, the outline. **2. J5's pocket up,** vice on the leg that hangs down, a support under the far end. **3. J4's face up,** vice across the other leg's two faces, a support under the free end: the stock faced off, zero pin's hole, the two pin holes | 16 tools. Ø20 standing 84 mm out; Ø16 ball 73 mm out for the corner. **Never grip across J5's pocket** once it is cut: its rim is 2 mm |
| **Wrist bracket 2**, 100 × 75 × 70 | **1. Open side up,** vice on the two sides: floor, low walls, outline with its round edges. **2. Front up:** bore, twelve holes, zero pin's hole. **3. Rear up,** standing on the finished front: J6's ring seat | 13 tools. Ø20 standing 91.5 mm out and a boring head for clamping 3 |
| **Tool flange**, plate 90 × 86 × 10 | Tool side up, once, outline last | 18 tools, none of them deep. Its back stays as supplied. The two Ø6 pin holes are blind with 2 mm of floor left: milled, a drill's point would come through |

**The count leaves out squaring the block.** A shop first mills a sawn block square, and that is where one seat still gets its face: the underside of
wrist bracket 2, which lies on J5's output. No clamping in the table cuts it from above. The drawing has to ask for its flatness (§5).

## 4. What the joint maker asks of the faces its joints sit on

EYOU's user manual (v1.27, §3.3.2) wants the part that is screwed to a joint's output to have a rim that fits over the output. It gives the rim two jobs:
to centre the part, and to pass the load's bending on to the output bearing. Its figures:

| | Big joints (J1, J2, J3) | Wrist joints |
|---|---|---|
| Flatness of the face | 0.01 mm | 0.03 mm |
| Roundness of the rim | 0.01 mm | 0.03 mm |
| What the rim fits | the output's own diameter (Ø70, Ø60), over 3/5 of its length or more | the Ø32 boss, 2 mm high |
| Burrs | none on the face, none where a hole comes out on it | none |

The figures are to be met "as close as possible". It adds that a poor fit loads the output unevenly, gives noise and vibration, and that a wrongly fitted
flange can bend the output shaft for good.

**Where the drawing stands**

| Output of | Sits on | Flat? | Rim? |
|---|---|---|---|
| J1 | the shoulder bracket's underside, milled, with a rim over 3/5 | yes | yes |
| J2 | a laser-cut spacer on the upper arm's face as supplied | not promised | none: a plug centres it while the screws are tightened |
| J3 | the forearm's face as supplied | not promised | none: a plug |
| J4 | wrist bracket 1, milled in its third clamping | yes | none: the joint's two pins |
| J5 | wrist bracket 2's underside, a face of the squared block | yes, if the drawing asks | none: the pins |
| J6 | the tool flange's back, as supplied | not promised, but only Ø32 wide | none: the pins |

[`011`](011-machining-balance.md) §5 weighed the two missing rims as a matter of where the arm points, which calibration takes out. It did not have the maker's
flatness, the rim's second job, or the warning. So five outputs out of six have no rim, and whether their bearings may carry the arm that way is a question
of strength that only the maker can answer. A rolled plate is flat to a few hundredths over 70 mm when it is good, and a laser leaves a burr and some heat
bend. Neither is 0.01 mm.

**On five of the six seats every hole is drilled from the far side and comes out on the seat,** which is where the manual expects burrs. §5 asks for them to be taken off.

**What is done about it now:** the notes in §5, and question 18 in the message to EYOU: may an output sit on a flat face without a rim, do its tilting moments
still hold then, and how flat must the face be.

**If the answer is no,** in order of cost. None of it is drawn.

1. **For flatness only:** plate that is milled flat by its supplier for the upper arm and the forearm, and a spacer that is turned instead of laser cut. No clamping more.
2. **For flatness only:** the two seats skimmed, one clamping more on each bar, which is what [`011`](011-machining-balance.md) saved.
3. **For the rim at the shoulder:** a turned ring with a rim in place of the spacer. The shoulder bracket's bore grows from Ø72 to Ø78 for it. The elbow has no room for one.
4. **For the rim at the wrist:** a recess 2 mm deep round the boss, cut from the seat's side. Wrist bracket 1 has that side up now; wrist bracket 2 and the tool
   flange would each need one clamping more.

## 5. Notes for the shop drawings

[`009`](009-next-steps.md) step 8 points here. How tight each place, fit and seat has to be is in one list, [`018`](018-tolerances.md) §3. It asks one thing more than
this section: a part's two seats square or parallel to each other within 0.05 mm.

**Edges and corners**

- Every edge broken, 0.2 to 0.5 mm.
- Every corner where three faces meet that is not drawn round: blunted by hand to R1. These are named in §6.
- Tool flange: where a wire slot runs into the centre recess, the tip rounded to R0.5. The cutter does it.
- A lead-in of 0.3 mm at the mouth of each joint pocket (Ø52, Ø80, Ø90), so that a ring starts square.

**Seats and fits**

- Flatness on every face a joint's output lies on, from the maker's table; on wrist bracket 2 that is a face of the squared block.
- No burr where a hole comes out on a seat.
- The spacer: both faces flat and parallel, no burr, however the shop gets there.
- The Ø70 rim in the shoulder bracket's underside is a fit on the base joint's output: roundness from the maker's table.
- J6's ring seat in wrist bracket 2: a fit that centres, but a loose one (H9). The worst it gives is 0.05 mm at the tool, fixed, and there is 0.2 mm of room
  round the turning part.
- The stop pins' Ø8 holes in the shoulder bracket are reamed from the front.
- The forearm's two end pin holes: slide fit in the forearm, press fit in the end wall.
- The four posts: one length, as a set.

**How some cuts are made**

- Wrist bracket 1: stock for the vice is left under J4's face and faced off last.
- Slopes may be left in steps: the ribs of the shoulder bracket, the two cut-back edges of wrist bracket 1.
- The Ø2.7 holes round each wrist joint's bore (end wall, both wrist brackets) are drilled before the bore is opened: 0.95 mm of metal lies between. The same
  for J6's zero pin hole, 0.98 mm from the Ø52 seat.
- The tool flange's two Ø6 pin holes are milled flat at the bottom.

The note about holes that need a slim tool holder is gone from step 8: there are none left.

## 6. Pointed corners

The owner saw pointed corners in the CAD and wants no harm from them, in assembly or at work. Breaking the edges stops cuts. It does nothing for a
corner where three faces meet on a moving arm. Counted on the assembled arm, a corner as pointed as a box's or more, that a hand can meet:

| Part | Before | Now | What was done |
|---|---|---|---|
| Wrist bracket 2 | 12 | 2 | the end wall's four upright edges round (R3), the side walls' rear ends round (R2) |
| Tool flange | 6, and 3 knife edges | the same | nothing drawn: the drawing asks (§5) |
| Wrist bracket 1 | 4 | 2 | the heel, where the legs' outer faces meet, cut off at 45°, 3 mm |
| Shoulder bracket | 3, and 1 knife edge | 1, and the knife edge | its two front edges cut off at 45°, 3 mm. They sweep 1 mm above the base's top |
| Stop key | 2, and 2 knife edges | 0, and the knife edges | its two outer corners round (R3) |
| End wall | 2 | 2 | nothing drawn |
| The rest | 0 | 0 | |

**Why these cost almost nothing.** An edge that runs along the cutter, in the clamping that cuts the outline, is rounded by the path alone. An edge that
faces up takes a chamfer from the tool that already bevels the holes. All of it adds about a minute of cutting, no tool and no clamping.

**What is left, for the hand and the drawing:**

- **Tool flange:** tips 2 mm high where the wire slots run into the centre recess. Taking them off in the model means laying the slots out again, which
  belongs to the tool interface ([`010`](010-electrical-and-tool-interface.md)).
- **End wall:** its two outer top corners. Rounded, they would leave the forearm's own square corner standing proud at the seam.
- **Small ones:** the stop key's two hit faces, which must keep their width for the rubber ring; two cusps between recesses on wrist bracket 2's floor, under J6;
  the ends of wrist bracket 1's cut-backs; one rib end and one short edge at the foot's rear on the shoulder bracket.

## 7. What changed in the project

| File | Change |
|---|---|
| `CAD/dims.py` | `FILLET` 8.0 instead of 8.5; `BLUNT` 3.0, new; `J6_FREE` gone. The comment at `POCKET_CORNER` named a Ø16 cutter, which does not turn in an R8 corner |
| `CAD/parts_fusion.py` | `round_edge` and `chamfer_edge`, new |
| `CAD/wrist/wrist_fusion.py`, `CAD/shoulder/shoulder_fusion.py` | the corners of §6; all twelve ring holes for J6 |
| `CAD/screws.py` | twelve M2.5 for J6 |
| `CAD/machining.py` | a standard drill (DIN 338) in an ER16 chuck; three sides for the three brackets, each with its reason; a corner's depth counts only from a side that sees it |
| All STEP files | drawn and exported again in Fusion |
| [`004`](004-wrist-parts.md), [`009`](009-next-steps.md), [`011`](011-machining-balance.md), `README.md` | the counts, the screws, step 8's list |
| `Hardware/eyou-order-message.md` | question 18 |

**The check was wrong in two places.**

- It let a Ø2.7 drill stand 80 mm out of its holder, thirty times its diameter, because such drills exist, in a holder slimmer than a shop's common one. So holes
  beside tall walls passed that no shop drills without a special tool. With a standard drill in an ER16 chuck the check finds the third side on all three
  brackets itself, and nothing else changes on any part.
- With the front added as a side, it measured the depth of a corner from a side that cannot see it: the shoulder bracket's window corners, 70 mm down from
  behind, counted as 17 mm from the closed front. Now only a side that looks into the corner counts.

**Still not looked at by the check:** how a part is held, how far an end mill stands out short of JLC's limit, fits, and whether a ball cutter of the right
radius is long enough for a rounding that lies across the cutter.

## 8. How sure is this

- **The shapes** were read from the STEP files: every hole with its depth and what stands beside it, every round and flat face, and a search for thin metal.
  Thin places: 0.95 mm beside the wrist bores, 0.98 mm beside J6's zero pin hole, the 2 mm rim.
- **The lengths in §2** are Fusion's, from a roughing pass with a Ø20 cutter in an ER32 chuck and 1 mm of stock on top. Another holder gives other numbers; the order
  between the clampings stays. The ball cutter's 73 mm in §3 is a hand sum: 70 mm of wall, 1 mm of stock, the holder 2 mm clear. The setups are kept in Fusion as
  `OpenMechArm DFM cam check`, with copies of the three brackets as they were on 2026-12-22.
- **Every change was drawn into a copy of the project first.** All 19 checks pass there and on the real parts. R8 bends and holds as R8.5 did.
- **Reviewed 2026-12-23** by an independent agent with its own measurements. It confirmed the holes, depths, thin places and counts, that every face of the
  shoulder bracket and wrist bracket 2 is reached from its three sides, and the reading of the maker's table. It found that wrist bracket 1 cannot be held or
  finished in two clampings, that two holes alone force the shoulder bracket's third, the rim's second job, the corner's depth measured from a blind side,
  the third thin place and the tool flange's blind pin holes. All are in the text above. **It has not seen the corrections, the corners of §6 or the twelve screws.**
- **How to hold each part** is the natural way for its shape. A shop may choose another, and knows its own vices better.
- **Not tried:** chatter, the bow of the upper arm, a real shop's answer. No quote was asked for.
- **The flatness of plate and laser parts** in §4 is from general knowledge, not measured.

## Sources

- EYOU user manual v1.27, §3.3.2 "Flange Connection Requirements", tables 3-3 and the note on the register's depth: in the owner's downloads, not in this repository.
- Cutter reach and the 95 mm for Ø20: [JLCCNC design guideline](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline).
- Drill lengths: DIN 338 (standard) and DIN 340 (long), as tool makers list them. Ø2.7 is 61 mm long as standard, Ø3.4 is 70 mm.
