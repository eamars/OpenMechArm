# 013: Does the arm go together? The assembly review, and every screw

- Status: **reviewed and changed 2026-12-23.** The owner asked for the assembly review after the shop review ([`012`](012-dfm-review.md)), and for every
  fastener in the CAD, so that the screws can be bought.
- **Since [`015`](015-covers-cameras-boards.md)** every screw between metal parts is a socket head cap screw, each cover has holes of its own, and there are 264
  screws, not 227. §5 has the list as it is now. The findings below stand as they were written, with a note where 015 changed one.
- **Closes when** the small things that stand on the metal are drawn in detail: `python CAD/fasteners.py` then prints "first value" beside no screw (it does beside
  48 today), and each thing of §5 that has no screw on any list has one.
  What the real build needs before it starts is its own first step in [`arm/order.toml`](../arm/order.toml); the marks for the shop drawings (§7) are carried by
  [`009`](009-next-steps.md) step 8.
- Looked at: the written order of assembly, step by step, against the drawn parts; every screw's way in and its depth in its thread; what hides what in the
  finished arm; the weight in the hand at each step; the joint maker's manual on fitting, brakes and addresses.

## 1. The answer

**The arm goes together, by one person, with ordinary tools.** Every one of its 227 screws can be put in and reached by a straight key at the step that fits it
(`python CAD/fit.py`). Nothing in the metal had to change. What had to change is the order, what it says, and three screw lengths: fourteen findings, below. The first two would
have stopped a real build; the printed trial build of [`009`](009-next-steps.md) step 7 would not have shown them, as printed dummy joints turn by hand.

| | Finding | Why it matters | What was done |
|---|---|---|---|
| 1 | **A real joint does not turn by hand.** All six have brakes, closed when the power is off (manual, 5.6). The order asked to "try each joint by hand" | no joint can be set to its zero or tried without the controller. And each joint needs its own CAN address before it shares a bus (manual, 4.2) | new first step: every joint alone on the bench, its address, a run, the brake by command. The zero step reworded. So the first joint has to run on the bench **before** the real build, not after |
| 2 | **An output stands wherever it was left, and the part on it fits few ways.** A wrist joint's output has two pins, opposite each other, so its bracket fits two ways, half a turn apart; a big joint's takes its bar every 22.5° | built with dead joints, the wrist comes out at a chance angle at each joint, and wires threaded through a joint that is not at its zero are twisted for good | new rule: before a joint's wires are clamped on its far side, the joint is driven until its zero pin goes in |
| 3 | **The wrist was built at the end of the arm,** 190 mm above the bench: three joints, 60 joint screws, a strap that no key reaches afterwards | the fiddliest work in the worst place, and no way to run the wrist before it is on | the wrist is built on the bench, the end wall in a vice, run there on a bench lead, and goes on as one 1.8 kg piece with six screws on two pins. **The price:** with the wrist whole, a torque driver reaches five of those six, and only with J5 a quarter turn aside; for the sixth J5 is driven to the other side, the bench lead still on. The joint they make holds four times its load (`CAD/loads.py`) |
| 4 | **A wrong screw is silent.** Every joint screw has 4 to 5 mm in a 5 or 6 mm deep thread. One length longer meets the end of the thread, one shorter holds by 2 or 3 mm (§4) | a screw that stops on the thread's end feels tight and clamps nothing. M3 comes in five lengths here | each step's screws come from their own bag (`python CAD/fasteners.py kits`, 29 bags); after the first round every head must sit on its seat, and on the wrist, where heads lie in recesses, stand no higher than its neighbours. Every M2.5 and M3 cap screw is bought in 12.9, so no weak one can end up in a joint (§5) |
| 5 | **The joint maker's way of fitting was not in the order:** medium thread glue, clean faces, a torque wrench, three rounds crosswise at 30, 60 and 100 % (manual, 3.3.1) | 142 screws go into joints. Their margins against slipping (×1.3 to ×3.0, `CAD/loads.py`) are worked out for 3.7 kN on each M3. EYOU's 2 N·m gives that at a friction of 0.12, the best case; a tenth less at 0.14, the usual figure for a screw as delivered; and half at half the torque ([`014`](014-printing-loads-and-accuracy.md) §5): no room for a forgotten round | written at the head of the order as a rule for every step |
| 6 | **Things that fit more than one way.** The top plate fits its four posts four ways. Each joint fits its seat twelve ways | wrong, the base turn's stop and zero are a quarter turn off, or a joint's sockets face away from its wires. It shows only when the wires go in or the zero pin does not | each step now says which way; and a mark on the part costs nothing (§7) |
| 7 | **Things the build needs that were on no list:** two turned centring plugs, zero pins, 13 pins, a press or a vice, torque tools, EYOU's own PC tool and lead for the addresses | the plugs have to be made with the metal or before it | listed in §5 and §6; the plugs are on the metal order's checklist now |
| 8 | **Two of the tool flange's eight screws have low heads** (over the wire clip and the earth lug). Low heads are sold in 8.8, at best 10.9, their key is 2 mm, and the clip and lug take 0.9 mm of their thread: 3.1 mm left | they cannot take 2 N·m | the step gives them 1.2 N·m. The flange's margin against slipping goes from ×2.7 to about ×2.5 |
| 9 | **33 of the 37 small screws are first values:** the clamps, lugs, holders and boards they hold exist only as outer sizes | a length can change by a step when the thing is drawn. Four things hold by less than one and a half diameters as they stand (§5) | each is now the longest sold length that goes no deeper than `CAD/fit.py` has checked; the list marks them; this page stays open until they are settled |
| 10 | **Some things have no screw on any list:** the cap over J5 (since 015 a cover on four screws), the forearm's board and its clamp, the camera on its bracket, the clamps on the backs of J2 and J3 with the shoulder's T, nuts and a backing plate under the bench bolts | they cannot be bought or checked | named in §5; each gets its line in `CAD/mounts.py` or `arm/items.toml` when it is drawn |
| 11 | **Three screws came too near the end of their thread:** top plate to posts, M6 × 25, 13 mm into a 15 mm hole; shoulder and forearm covers, M3 × 10, 7.0 and 7.4 mm into 8 mm | a tap does not cut to the bottom of its hole: the screw binds before it clamps | now M6 × 20 and M3 × 8: 8 mm, and 5.0 and 5.4 mm, in the thread |
| 12 | **The lid's 17 holes were counted as 17 lid screws,** but nine of them take the covers' screws | nine screws too many on the list, and a step that fitted screws the next one had to take out | counted once: 227 screws, not 236. The lid goes on with its own eight |
| 13 | **Two of the shoulder bracket's fourteen screws have 90 mm above their heads,** under the upright | a key reaches them, a torque screwdriver does not, and this is the joint with the smallest margin | a low torque wrench that takes bits (§6); the step names it |
| 14 | **The covers' nine screws are part of the arm.** They go through the lid into the upper arm, and the stiffness sums count them (`CAD/fea.py`). Under each head lie 2.6 mm of printed plastic | with the covers off the upper arm is 38 % softer in twist and 9 % sideways. And plastic under a head creeps, so those nine may hold the lid less firmly than the sums take | the covers go on before the arm is run hard. **Answered by the owner, 2026-12-23:** no bush. Each cover gets holes of its own and the lid keeps all 17 screws; drawn in [`015`](015-covers-cameras-boards.md) |

**Looked at and not taken:**

- *The two bars built as one piece on the bench, then hung on the shoulder joint.* The keys reach everything in that order too. But the piece weighs 2.9 kg
  and has to be held on the centring plug with one hand while the first screws go in. As written, the upper arm alone weighs 1.2 kg.
- *Fewer lengths of M3 by making walls alike.* The elbow joint's seat 7 mm thick instead of 6 would turn its M3 × 10 into M3 × 12. It would also move the
  joint by 1 mm or eat most of the 1.5 mm between those heads and the forearm. Bags do the same job without touching the metal.
- *Merging loose pieces* (the spacer, the stop key, the four posts). Each is loose because that saves a clamping on the mill ([`011`](011-machining-balance.md)).
  None is fiddly to fit: the spacer hangs on the plug, the key slides over two dowels.

## 2. The arm in numbers

| | |
|---|---|
| Metal parts | 16, of 13 kinds |
| Printed covers | 9 since 015: five on the arm, four panels round the base |
| Joints | 6 |
| Screws | 264 since 015, in 15 kinds to buy. 212 between parts, joints and covers, 52 small ones for clamps, lugs, boards and camera mounts |
| Screws into joints | 142: each with glue, each tightened three times |
| Pins | 13 pressed or pushed in |
| Steps | 39, of them 10 on the wrist and 5 on other pieces beside the arm |
| Heaviest piece lifted onto the arm | 2.1 kg, the top plate with the base joint; then the wrist, 1.8 kg, and the shoulder joint, 1.7 kg |

![Every screw of the arm, coloured by its kind](013/screws.png)

*Every screw as it is drawn in the Fusion assembly (component "bought, screws": one group for each thing held). Purple is M2.5, the wrist joints' rings.
The orange and yellow rows are the long M3 that go through a bar or a bracket into a big joint's output.*

## 3. Step by step

The steps are those of `python CAD/order.py`. "Hides" is what cannot be reached again without taking the next thing off: the last chance to check it.

| Steps | What | Located by | Held while the screws go in | Hides |
|---|---|---|---|---|
| 1 | each real joint on the bench | | | |
| 2 to 4 | base plate, posts, bench, what stands on the plate | the posts by their screws; the plate by the bench holes | lies flat | |
| 5 to 7 | stop pin into the top plate; base joint into it from below; top plate onto the posts | the joint by its ground seat in the plate; the plate **four ways, one right**: stop pin to the front | on the bench for the joint, then 2.1 kg lowered onto the posts | |
| 8 | the base joint's plugs and wires | | | |
| 9 to 11 | stop pins into the shoulder bracket; bracket onto the base joint; wires, saddle and strap in its foot | the bracket by its rim in the joint's seat | lies on the joint, screws from above | the bracket's 14 screws and the strap, both under the shoulder joint; the base joint's 12 ring screws |
| 12, 13 | shoulder joint into the upright from behind | its ring in the upright's pocket | 1.7 kg pushed in level with one hand, the pocket carries it; screws from the front | |
| 14, 15 | pins and key onto the upper arm; spacer and upper arm onto the shoulder joint | **a turned plug** through both bores: the bar has no rim | 1.2 kg hangs on the plug and is steadied by one hand until two screws are in | the shoulder joint's 12 ring screws |
| 16 | elbow joint into the upper arm | its ring in the bar's pocket | 1.25 kg pushed in level, the pocket carries it | |
| 17 | stop ring; forearm onto the elbow joint | a turned plug, as above | 0.6 kg on the plug | the elbow joint's 12 ring screws |
| 18 | converter, clamp and earth lug in the forearm | | | the earth lug, behind J4 |
| 19 to 28 | **the wrist, on the bench:** end wall in a vice, J4, wrist bracket 1, wires and strap, J5, wrist bracket 2, cradle, J6, tool flange, tool plug; then a run on a bench lead | each joint by its Ø52 seat; each bracket by the output's boss and two pins | in the vice, turned as needed. Each joint is driven to its zero pin before its wires are clamped | each joint's 12 ring screws under the bracket on it; the strap under J5; three of wrist bracket 2's screws under J6 |
| 29 | the wrist onto the forearm | two Ø4 pins | 1.8 kg onto the pins, then six screws at 3 N·m, J5 a quarter turn aside. The forearm propped from below | |
| 30 to 33 | plugs and board in the forearm; wires, lid and plugs at the upper arm | | | |
| 34 | every zero checked and stored; every joint from stop to stop | zero pins | under power, or brake opened by command with the arm held | |
| 35 to 39 | covers, camera, tool, bench | | | |

Three things in this table deserve a second look:

- **Steps 12 to 17 are done level, not from above.** The shoulder and elbow axes lie level whenever the base stands on the bench, so two joints and two bars
  go in sideways. It works because a pocket or a plug carries the weight each time, and the heaviest of them is 1.7 kg. Laying the base on its side would
  turn them into work from above, but then 8 kg rests on plate edges with the shoulder joint's sockets underneath.
- **The plug carries the bar while it centres it.** The bar's weight takes up the plug's play downward: a few hundredths of a millimetre, always the same way,
  and the arm's calibration takes it out.
- **The arm is built stretched out and held by brakes.** From step 15 the upper arm stands out level, held by the shoulder joint's brake. A block 150 mm high
  under the forearm takes the load off it whenever something is pushed on.

## 4. How deep each joint screw goes

Measured on the drawn parts: the metal under the head, then the joint's own hole as EYOU draws it.

| Where | Screw | Our metal under the head | In the thread | One length shorter | One length longer |
|---|---|---|---|---|---|
| Base joint's ring, shoulder joint's ring | M3 × 12 | 7.0 mm | 5.0 of 6 mm | × 10: **3.0 mm, and nothing shows** | × 16: meets the end, head 3 mm proud |
| Shoulder bracket on the base joint | M3 × 25 | 8.5 mm, then 11.5 mm of plain hole in the joint | 5.0 of 6 mm | × 20: does not reach the thread | × 30: meets the end, head 4 mm proud |
| Upper arm on the shoulder joint | M3 × 25 | 9.0 mm with the spacer, then 11.5 mm | 4.5 of 6 mm | × 20: does not reach the thread | × 30: meets the end, head 3.5 mm proud |
| Elbow joint's ring | M3 × 10 | 6.0 mm | 4.0 of 6 mm | × 8: **2.0 mm, and nothing shows** | × 12: **meets the end just as the head lands** |
| Forearm on the elbow joint | M3 × 20 | 6.0 mm, then 9.5 mm | 4.6 of 6 mm | × 16: 0.6 mm, falls out | × 25: meets the end, head 3.6 mm proud |
| Wrist joints' rings, three times | M2.5 × 10 | 6.0 mm | 4.0 of 5 mm | no other M2.5 is on the bench | |
| Brackets and flange on the wrist joints' outputs, three times | M3 × 8 | 4.0 mm | 4.0 of 5 mm | × 6: not on the bench | × 10: **meets the end, head 1 mm proud, down in a recess where that hardly shows** |

The places in bold are where a wrong screw leaves no sign, or hardly any. Three are ring screws of the big joints, where M3 × 10 and M3 × 12 lie side by side.
The fourth is on the wrist: its heads lie 4 to 8 mm down in recesses, and M3 × 10 is in the wrist's bags for the cradle and a clamp. That is what the bags
are for. The check after the first round of tightening catches the rest: every head down on its seat, none higher than its neighbours.

The other 85 screws were measured the same way. Three came too near the end of a thread and are shorter now (finding 11). The rest end 2 mm or more
short of the drilled end, but for one: the cradle's screw on wrist bracket 2, 6.0 mm into a hole drilled 7.5 mm, where a tap leaves the last 1 to 1.5 mm
without full thread. Its hole needs the full thread depth on the drawing (§7).

One known exception to the rule of one and a half diameters in the thread, when this was written: the top plate's M6 × 20 button heads had 8 mm, 1.3 diameters, in the
posts. Since 015 they are M6 × 16 socket heads sunk 6.5 mm into the plate, with 10.5 mm in the thread.

## 5. What to buy

**Every socket head cap screw in class 12.9, black.** The joint maker asks for 12.9 at its torques, and the margins against slipping are worked out with it.
Only M2.5 and M3 go into joints. Their other places would do with less, but one class per size means that every cap screw on the bench is a strong one.
A stainless screw (class 70) is stretched past its limit by the 2 N·m a joint asks for, so none of those near the arm. "Any" in the list means any class
of steel screw, 8.8 or better: still no stainless, so that none can stray into a joint.

Since [`015`](015-covers-cameras-boards.md) every head is a socket head: the lid's, the end wall's and the top plate's were button heads when this review was written.

| Screw | Head | Class | On the arm | Buy | For |
|---|---|---|---|---|---|
| M2.5 × 10 | cap (DIN 912) | 12.9 | 36 | 50 | the three wrist joints' rings |
| M3 × 6 | cap | any | 5 | 10 | earth lugs |
| M3 × 8 | cap | 12.9 | 66 | 90 | on the wrist joints' outputs (22); the lid (17); shoulder, forearm, J5 and base covers (19); bush, clamps, tool plug holder (8) |
| M3 × 10 | cap | 12.9 | 46 | 60 | elbow joint's ring (12); stop key (2); upper arm and elbow covers (10); T pieces, supply board, camera posts, strap, clamps, carrier, cradle, camera bracket (22) |
| M3 × 12 | cap | 12.9 | 26 | 40 | base and shoulder joints' rings (24); motion sensor (2) |
| M3 × 16 | cap | any | 2 | 10 | camera yoke |
| M3 × 20 | cap | 12.9 | 22 | 30 | forearm on the elbow joint (16); converter, each with a washer (4); braking resistor (2) |
| M3 × 25 | cap | 12.9 | 30 | 40 | shoulder bracket on the base joint (14); upper arm on the shoulder joint (16) |
| M4 × 10 | cap | any | 1 | 10 | earth lug on the base plate |
| M4 × 12 | cap | any | 4 | 10 | clamps on the base plate |
| M4 × 20 | cap | 12.9 | 6 | 10 | end wall to the forearm |
| M6 × 16 | cap | 12.9 | 8 | 10 | posts to the base plate (4); top plate to the posts, heads sunk (4) |
| M8 × 40 | cap | 12.9 | 8 | 10 | base plate to the bench: 12 mm of plate and 28 mm below it. They go through the bench top onto a backing plate ([`002`](002-base-and-foundation.md)), so measure the bench before buying, and add eight nuts and washers |
| M3 × 8 | low cap (DIN 7984) | 8.8 or 10.9 | 2 | 10 | tool flange, over the clip and the lug |
| M3 × 6 | countersunk (DIN 7991) | any | 2 | 10 | wire strap on wrist bracket 1 |
| | | | **264** | **400** | |

`python CAD/fasteners.py` prints this list from the drawn parts, and the same screws place by place. "Buy" is a quarter more, in tens.

**First values.** Of the 52 small screws only the converter's four are settled. The others hold things that are drawn as plain boxes, so what lies under
each head is an estimate: 4 mm of plastic under the sunk head of a printed holder, a lug and a toothed washer under an earth screw. Each is the longest
length that goes no deeper into the metal than `CAD/fit.py` has checked. Six things hold by less than one and a half diameters that way, and need a
thinner foot or a deeper thread when they are drawn: the motion sensor on the base (4.1 mm), the wire clamps at the forearm's elbow end and the
upper arm's shoulder end (4.0 mm each), the strap on wrist bracket 1 (4.2 mm), and since 015 the braking resistor and the camera yoke (4.0 mm each). The
strap's ear is drawn 1.8 mm thick and a sunk M3 head is 1.7 mm high, so the ear has to grow or the head become a low one.

**No screw on any list yet:**

- the forearm's board and the clamp on it: nothing says what holds them;
- the camera on its bracket: two M3 in its back;
- the clamps on the backs of J2 and J3 and the shoulder's T: EYOU's M2 threads if they may be used (asked), tape until then;
- nuts, washers and a backing plate under the eight bench bolts.

**Pins, washers and nuts**

| What | Size | How many | Where |
|---|---|---|---|
| Stop pins, hardened dowels | Ø8 × 20 | 1 | top plate |
| | Ø8 × 24 | 2 | shoulder bracket |
| | Ø8 × 32 | 1 | upper arm |
| Dowels | Ø4 × 12 | 2 | stop key |
| | Ø4 × 20 | 4 | end wall (2), reference pins in the base plate (2) |
| Pin | Ø3, 6 mm in the metal | 1 | the cradle's foot in wrist bracket 2 |
| Tool pins | Ø6, 6 mm in the flange | 2 | tool flange. Their length is settled with the tool plate |
| Zero pins, kept as tools | Ø4 × 60 and Ø3 × 40 | 2 each | one is used at a time |
| Washer | M8 | 1 | under the elbow's stop ring |
| Washers | M3 | 4 | converter |
| Nuts | M3 | 2 | the T on the lid |
| Toothed washers | M3, three M2.5 and one M4 | about 13 | one under each of the seven earth lugs and one at each joint, as [`009`](009-next-steps.md) step 8 has it |

The three M6 hand screws of each tool are captive in the tool's plate and come with the tool.

## 6. Tools, and taking it apart again

**Tools the build needs beyond hex keys (2, 2.5, 3, 4, 5, 6 mm):**

- A torque screwdriver for 0.4 to 3 N·m, with 100 mm bits of 2 and 2.5 mm: 1.2 N·m for M2.5, 2 N·m for M3, 3 N·m for M4.
- A low torque wrench that takes bits: for two screws under the shoulder bracket's upright, which have 90 mm above their heads, and for the M6 at about 10 N·m.
- EYOU's own PC tool and its serial lead, to give each joint its address.
- Medium thread glue.
- A vice with soft jaws: for the wrist, and to press the pins. A stop pin needs about 2.8 kN.
- **Two turned plugs,** Ø13.0 in the joint and Ø13.5 in the bar for the shoulder, Ø10.8 and Ø11.0 for the elbow. Made with the metal; printed ones do for the trial build.
- The controller, its supply and a lead to one joint, from the first step.
- A printed 16 mm gauge, a block 150 mm high, a meter, a lint-free cloth and cleaner.

**What comes off to change a joint.** Each joint's ring screws lie under the part on its output, so the arm comes apart from the tool inward.

| To take out | What comes off first | Screws undone |
|---|---|---|
| J6 | the tool; the tool plug unsoldered; the tool flange (8) | 20 |
| J5 | J6 as above; wrist bracket 2 (8) | 40 |
| J4 | the forearm's board and J4's plugs; the whole wrist as one piece (6); then on the bench J6, wrist bracket 2 and J5 as above (40); wrist bracket 1 (8) | 66 |
| J3 | the forearm with the wrist on it, 2.6 kg (16) | 28, and a cover |
| J2 | cover and lid (17); everything from the upper arm outward, about 5.5 kg (16) | 28, and the lid's 17 |
| J1 | all of the above for J2; the shoulder joint; the shoulder bracket (14); the top plate off its posts (4) | 58, and the lid's 17 |

Wrist bracket 1's eight screws lie behind J5 and what it carries: with the wrist whole a key reaches two or three of them at best, however J5 stands. That is why J4
is the costliest joint to change after J1 and J2. **The whole wrist still comes off as one piece with six screws,** so a spare wrist can be swapped in.
The wires add to this: a plug's housing goes on only after its wires are through a bore, so it comes off again before they are drawn back.
The three wrist joints are one model, so one spare covers three places.

## 7. Marks for the shop drawings, and for the trial build

- **Top plate:** a mark at its front edge. It fits its posts four ways.
- **Each joint's seat:** a dot where the joint's sockets go. Each joint fits its seat every 30°. In the zero pose: base joint to the rear, shoulder joint
  down, elbow joint towards the forearm's end and about 40° down, the three wrist joints up.
- **The two centring plugs** drawn and made with the parts.
- **Full thread depth on every blind tapped hole:** the depth `CAD/mounts.py` gives for its screw, with the drill 1.5 mm or more deeper. The
  tightest is the cradle's hole on wrist bracket 2: full thread to 6.5 mm, where the hole is drawn 7.5 mm deep.
- **For the printed dummy joints of the trial build:** they should turn by hand but stay where they are left, as a real joint stays under its brake.
  Then the trial shows how the arm behaves while it is built stretched out.

## 8. What changed in the project

- [`arm/order.toml`](../arm/order.toml): six rules that hold at every step; a first step for real joints on the bench; the wrist as a unit built
  beside the arm; which way the top plate and each joint face; 1.2 N·m for the two low heads; the zero step.
- `CAD/order.py` prints the rules before the steps.
- `CAD/fasteners.py`, new: the buy list, and `kits` for one bag per step. It takes the small screws from `CAD/mounts.py`, each the longest sold
  length that goes no deeper into the metal than that file says.
- `CAD/screws.py`: top plate to posts M6 × 20, shoulder and forearm covers M3 × 8, the lid's group is its own eight. `CAD/fit.py` leaves out of a
  group any hole that another group's screw comes through from further out, so a screw is counted once: 190.
- `CAD/bought/write_steps.py` draws the 37 small screws beside the 190 others; they are in the Fusion assembly.
- [`009`](009-next-steps.md): the real build needs a joint running on the bench first; the plugs and the marks are on the metal order's checklist.

## 9. How sure

- **Measured on the drawn parts:** that each screw goes in and a straight 90 mm key reaches its head at its step, in the zero pose; the depth in each
  thread; what lies over each screw in the finished arm; the reach of the wrist's six screws with J5 turned; the weights, with aluminium at 2.70.
- **From the joint maker's manual:** the brake closes without power and opens by command; each joint needs its own address; glue, torque and
  the three rounds; the two pins on a wrist joint's output.
- **Assumed:** that a joint arrives with its output at no known angle. If EYOU ships them at a marked zero the rule of finding 2 is quicker to follow,
  and nothing else changes. That the joints' threads are as deep as drawn: at nine of the twelve places a screw ends 1 mm short of its thread's end, so a
  thread 1 mm shallower than drawn would stop it there.
- **Not looked at:** how long the build takes; crimping and lengths of the wires beyond what the order says.
- **Reviewed 2026-12-23** by an independent agent, with its own measurements on the drawn parts. It found the double count at the lid, the things without
  screws, the bench run without plugs, the poor reach of the wrist's six screws, small screws that went deeper than checked, three screws too near the end
  of their threads, and the two screws under the upright. All of it is in the text above.
- **Reviewed a second time the same day,** after the corrections. Found then: the bench run still lacked the plugs that carry CAN on from J4;
  no key reaches the wrist's sixth screw while J5 stands aside; each wrist joint's own lead was listed before its joint; some small screws went
  0.25 mm deeper than checked; and the covers' screws are part of the arm's stiffness (finding 14). All of it is in the text above.
- **The real test** is the printed trial build of [`009`](009-next-steps.md) step 7: it goes together in the written order, or the order is wrong.

## Sources

- EYOU, joint user manual v1.27: 3.3.1 fitting steps, 3.3.3 screw torques, 4.2 CAN address, 5.6 brake.
- [`Hardware/eyou-rhu14l.md`](../Hardware/eyou-rhu14l.md): the wrist joint's holes and pins.
- `python CAD/fit.py`, `python CAD/fasteners.py`, `python CAD/order.py`, `python CAD/loads.py`.
