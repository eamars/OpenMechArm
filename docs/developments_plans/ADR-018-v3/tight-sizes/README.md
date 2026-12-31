# Which tight sizes the arm really needs

- **Asked:** Which sizes on our milled and turned parts are asked finer than ±0.10 mm, what does each do for the arm, and which can be looser?
- **Came out:** No part needs the dearest class. With looser fits, pins and seats a measured arm is 0.06 mm off over the printing plate, not 0.05. That saves US$420 at JLC, or ¥1,311 at 嘉立创. US$291 of it hang on one size that is still open: how flat the faces on the joints' outputs are.
- **When:** 2026-12-31

**A proposal, nothing is changed yet.** Mechanical design decides, size by size. Left out are the tool changer's parts, which wait until it is decided: tool flange, lock ring, switch's bridge, tool plate, holder's plate.

A shop puts a whole part into the class of its tightest size. The dearest class, ±0.02, makes the cutting 2.5 times as dear as the plainest, ±0.05 only 1.3 times ([the prices](../shop-prices/README.md#what-our-tolerances-cost)). So a part gets cheaper only when its **last** tight size goes.

## What it saves

| Part | Class now | Class proposed | Less at JLC, US$ | Less at 嘉立创, ¥ | Needs the yes on [the faces](#the-one-to-think-about-the-face-on-a-joints-output)? |
|---|---|---|---|---|---|
| Base plate | ±0.02 | **±0.10** | 25 | 101 | no |
| Base top | ±0.02 | **±0.05** | 25 | 99 | no |
| Forearm's end wall | ±0.02 | **±0.05** | 38 | 151 | no |
| Centring plug, thick | ±0.02 | **±0.05** | 15 | 51 | no |
| Centring plug, thin | ±0.02 | **±0.05** | 14 | 49 | no |
| Tool holder's posts, 4 | ±0.05 | **±0.10** | 13 | about 63 | no |
| **These, for certain** | | | **129** | **514** | |
| Shoulder bracket | ±0.02 | **±0.05** | no price yet | no price yet | yes |
| Upper arm | ±0.02 | **±0.05** | 91 | no price yet | yes |
| Forearm | ±0.02 | **±0.05** | 59 | 211 | yes |
| Wrist bracket 1 | ±0.02 | **±0.05** | 77 | 320 | yes |
| Wrist bracket 2 | ±0.02 | **±0.05** | 64 | 266 | yes |
| **These, with the yes** | | | **291** | **797** | |
| **All** | | | **420** | **1,311, or US$197** | |

- That is 420 of the 1,155 dollars these parts cost at JLC, and 197 of the 607 at 嘉立创, there without the upper arm and before tax.
- The shoulder bracket comes on top, perhaps with another 100 at JLC. That is a guess from the other parts, as no page prices it.
- **Not on the list,** as nothing on them is asked finer than ±0.10: tool holder's foot, touch probe's foot, bench strip.
- **Stay in ±0.05:** the four base posts and the two posts under the touch probe's holder. [Why](#what-stays-tight).

## What the arm loses

By sum, 300 made arms for each row, the usual one and the worst in twenty. The flange's own pin slot and plug hole are counted as looser too. In mm:

| | As drawn today | All of this looser |
|---|---|---|
| A new arm, never measured: nozzle over the printing plate | 0.30, at worst 0.58 | 0.34, 0.68 |
| The same arm at its touch probe's holder | 0.61, 1.18 | 0.70, 1.29 |
| **Measured once: nozzle over the printing plate** | **0.05, 0.10** | **0.06, 0.12** |
| of 100 such arms, under 0.1 mm there | 95 | 92 |
| The shoulder's two stops, one met before the other. 0.5 is allowed | 0.05; one arm in 100 over 0.20 | 0.08; one in 100 over 0.28 |
| Another elbow joint put in: the tool beside the probe's holder, which catches 1.75 | 0.21, never too far | 0.39, too far in 5 of 1,000 |

- **Why so little:** a part that sits 0.05 mm aside sits there for good, and the arm finds that when it measures itself. Beside the 0.1 mm that is allowed between a part's two seats, the fits hardly count.
- **What nobody measures away** is what comes out differently each time a part goes back on. That happens only when a part has been off, and then the whole arm is measured again anyway.
- **A new arm still gets its probe as often as today:** of 24 made arms that had never been measured 22 took it, with the looser sizes and with today's, through the whole simulated chain with our boards' own firmware. For the others somebody puts it on by hand, once, as [today](../measuring/README.md#5-built-and-tried).

## The places, one by one

| Place | Asked now | What it is for | What the arm needs, and what says so | Proposed | What gets worse |
|---|---|---|---|---|---|
| **Pocket that centres a joint** | H7, 0.030 to 0.035 wide; J6's H9 | the joint goes in and sits in the middle | It only has to go in: EYOU grinds its rings to h7, never over their name. The pocket carries no load, the screws' friction does, with x1.3 or more in hand (`python CAD/loads.py`) | **+0.1 / 0** | the joint may sit 0.07 mm aside, today 0.035 |
| **Rim under the shoulder bracket,** round J1's output | H7 | the same, and by EYOU's manual it passes bending load to the bearing | The clamped face alone carries 3.2 times the bearing's limit, reckoned for its 14 screws as `CAD/loads.py` does it for the other outputs. The five other outputs have no rim at all ([why](../../../mechanics.md)) | **+0.1 / 0** | the same |
| **Face under a joint's fixed ring,** the pocket's floor | flat to 0.03 | the joint stands straight | EYOU asks nothing here. Its 0.01 is for the part on the output. The lean is found by measuring | **0.05** | the lean, by 0.02 mm over the seat |
| **Face on a joint's output** | flat to 0.03 | the output's bearing is loaded evenly | EYOU asks 0.01. [Below](#the-one-to-think-about-the-face-on-a-joints-output) | **0.05** | perhaps a rougher run |
| **Hole for the centring plug** | H8, 0.027 wide | centres a part on the output while its screws are tightened | It never carries anything | **+0.1 / 0** | together with the plug: the part may sit up to 0.2 mm aside, today 0.1 |
| **The two plugs** | ±0.015 | the same | Their other end sits in the joint's own bore, and that is no better: on the PHU14 it is Ø10.8 **+0.1 / 0** by [EYOU's drawing](../../../../Hardware/vendor/drawings/). So most of the plug's exactness is lost there | **±0.05,** drawn 0.07 under each bore, not 0.035 | the same |
| **The zero pin's slot** | 4.00 to 4.03 | sets a joint's 0° | The pin gives a first zero, good enough to fetch the touch probe, which then sets J1 to J5 to 0.03° ([how](../../../zeroing.md#the-touch-probe-sets-the-zeros-fine)) | **4.00 to 4.10** | the pin's 0° may be off by 0.12 to 0.21° at the most, 0.02 to 0.03° as a rule. J6 is told by the probe only to some 0.15°: the tool then stands turned by as much |
| **The zero pin's round hole** | Ø4 H7, 0.012 wide | the same | The same | **4.00 to 4.10** | counted with the slot |
| **The base plate's two reference holes** | Ø4 H7 | a zero pin can stand in them | Nothing uses them: no program, no step of the build, no measuring | **+0.2 / 0** | a pin in them stands loosely |
| **Ends and lengths of the tool holder's posts** | square within 0.05 over the end; two alike within 0.1 | the holder's plate lies level | A holder's place is found with the probe, and it forgives 0.8°. With the looser sizes the plate leans 0.1° | **0.1, and 0.2** | the holder stands up to 0.7 mm aside, before it is found |

## The one to think about: the face on a joint's output

Five parts lie with a milled face on a joint's turning output. **This is what keeps them in the dearest class.** If it stays at 0.03, loosening everything else on these five saves nothing.

- **EYOU asks 0.01** for this kind of joint, and 0.03 for its other family, RHU. It warns that a worse face loads the output unevenly, "leading to abnormal noise or vibration" (manual v1.27, page 60). We ask 0.03 today, so we are past its figure already.
- **It does not bend the joint for good.** If the output took the whole shape of a face 0.05 out of flat, it would be strained by 51 to 81 MPa, today 31 to 49. Steel takes several times that and springs back when the screws are loosened. It is reckoned as a full steel disc, and as if our part did not give at all, so it is less in truth.
- **What no sum can say** is how rough the bearing runs with it. EYOU gives no figure.
- **At the tool it does not show:** 0.05 instead of 0.03 changes none of the measured arm's figures by more than 0.01 mm.

**I would take 0.05,** because it is seen at once if it goes wrong, and can be undone. Each joint runs alone on the bench first. It is then turned once more with its part screwed on, the axis upright so that the part's weight does not count. If it hums or takes clearly more current than before, that one part is made again, or its face is ground.

**If mechanical wants to keep 0.03,** these five stay in ±0.02. 嘉立创 names [0.02 mm for a face of up to 100 mm](https://www.jlc-cnc.com/serviceGuidance/detail?id=61278&orderType=cnc) on its precise parts, so it can hold that.

## What stays tight

All of these fit into the class ±0.05, so they cost nothing extra on their parts.

| Place | Asked | Why it stays |
|---|---|---|
| The shoulder's stops: two M8 threads in the bracket, four faces of the keys on the upper arm | Ø0.1; ±0.05 | Both rubber rings have to be met within 0.5 mm of each other, and no measuring helps |
| Tongue of the end wall and slot of the fork, 43.8 and 44.0 | ±0.05 | 0.1 mm of air on each side: it goes in by hand and carries the wrist meanwhile. Wider gains nothing, as the faces keep both parts in this class |
| The base's four posts, one length; the four groove floors, one plane | 0.05 | The top plate stands on four legs. Unequal ones twist it, and with it J1's seat. ±0.10 would save 14 dollars at JLC |
| Ends of the base's and the touch probe's posts, square | 0.05 over the end | A new arm has to find its probe before it has measured anything. Every tenth counts there |
| The holes for the marks' magnets, Ø5.2 | +0.1 / 0 | A magnet drops in and does not rattle |

**Would 嘉立创's ±0.01 on request do,** if a size stays as it is today? For the pockets, the slot, the plugs and their holes: yes. For the flat faces: yes for our 0.03, no for EYOU's 0.01. For the Ø4 H7: no, it is 0.012 wide and ±0.01 may use 0.02. A hand reamer would do that one: all six holes can be reached with it on the bare parts. By sum it gains 0.02 to 0.03 mm before the arm is measured, and nothing after.

## Part by part

What is asked today finer than ±0.10, and what is proposed. "Stays" means as above.

| Part | Place | Now | Proposed |
|---|---|---|---|
| **Base plate** | two reference holes Ø4 | H7 | +0.2 / 0 |
| **Base top** | pocket Ø90 for J1 | H7 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J1 | H7 | 4.00 to 4.10 |
| | four groove floors in one plane | 0.05 | stays |
| **Base post** | four of one length | 0.05 | stays |
| | both ends square | 0.05 | stays |
| **Shoulder bracket** | face on J1's output | flat to 0.03 | 0.05 |
| | rim Ø70 round it | H7 | +0.1 / 0 |
| | pin slot, J1 | 4.00 to 4.03 | 4.00 to 4.10 |
| | pocket Ø90 for J2 | H7 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J2 | H7 | 4.00 to 4.10 |
| | two M8 threads for the stops | Ø0.1 | stays |
| | magnet's hole Ø5.2 | +0.1 / 0 | stays |
| **Upper arm** | face on J2's output | flat to 0.03 | 0.05 |
| | plug's hole Ø13.5 | H8 | +0.1 / 0 |
| | pin slot, J2 | 4.00 to 4.03 | 4.00 to 4.10 |
| | four faces of the stops' keys | ±0.05 | stays |
| | pocket Ø80 for J3 | H7 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J3, its last 8 mm | H7 | 4.00 to 4.10 |
| | magnet's hole Ø5.2 | +0.1 / 0 | stays |
| **Forearm** | face on J3's output | flat to 0.03 | 0.05 |
| | plug's hole Ø11 | H8 | +0.1 / 0 |
| | pin slot, J3 | 4.00 to 4.03 | 4.00 to 4.10 |
| | slot of the fork, 44.0 | ±0.05 | stays |
| | magnet's hole Ø5.2 | +0.1 / 0 | stays |
| **Forearm's end wall** | pocket Ø70 for J4 | H7 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J4 | H7 | 4.00 to 4.10 |
| | tongue, 43.8 | ±0.05 | stays |
| **Wrist bracket 1** | face on J4's output | flat to 0.03 | 0.05 |
| | plug's hole Ø11 | H8 | +0.1 / 0 |
| | pin slot, J4 | 4.00 to 4.03 | 4.00 to 4.10 |
| | pocket Ø70 for J5 | H7 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J5 | H7 | 4.00 to 4.10 |
| **Wrist bracket 2** | face on J5's output | flat to 0.03 | 0.05 |
| | plug's hole Ø11 | H8 | +0.1 / 0 |
| | pin slot, J5 | 4.00 to 4.03 | 4.00 to 4.10 |
| | pocket Ø70 for J6 | H9 | +0.1 / 0 |
| | its floor | flat to 0.03 | 0.05 |
| | round pin hole Ø4, J6 | H7 | 4.00 to 4.10 |
| **Tool holder's post** | both ends square | 0.05 | 0.1 |
| | two alike | 0.1 | 0.2 |
| **Touch probe's post** | both ends square | 0.05 | stays |
| | two alike | 0.1 | stays |
| **Thick plug** | Ø13.5 and Ø13.0, each under its bore by | 0.02 to 0.05 | 0.02 to 0.12 |
| **Thin plug** | Ø11.0 and Ø10.8, each under its bore by | 0.02 to 0.05 | 0.02 to 0.12 |

## What follows from a yes

- **No shape changes** but the two plugs, which are drawn 0.07 under their bores (`PLUG_UNDER` in `CAD/dims.py`).
- **Mechanical's:** the rows in [`accuracy.md`](../../../accuracy.md), and `FLAT` and the pin's 0.03 in `arm/tolerance.py`. One sentence there is out of date in any case: EYOU does give a tolerance for the PHU14's bore. None is on its drawings of the PHU17 and PHU20.
- **Software's:** `sim/marks_check.py`, `sim/situations.py` and [`zeroing.md`](../../../zeroing.md) hold today's fits as figures. The first one counts every fit at its widest at once, and would turn red: too far in 40 % at the elbow and 19 % at the shoulder, where fits that lie anywhere in their tolerance give 0.5 and 0 %. If it does miss after a change of joint, somebody puts the probe on by hand once.
- **Making's:** the words on the drawings, and trying each joint with its part on in the manual.

## What it rests on

- **By sum and in the simulator. No joint, no probe and no milled part has been measured.** The bores of the PHU17 and PHU20 are taken as good as the PHU14's.
- **That shape counts for the class too** is what a member of 嘉立创's staff wrote [under its page on standards](https://www.jlc-cnc.com/serviceGuidance/detail?id=36114&orderType=cnc) in March 2025: at ±0.05 shapes are held to 0.05 as well. JLC's page does not say.
- **The savings are reckoned** from the prices of 31 December and the classes' factors, for the numbers in our parts list.

`python docs/developments_plans/ADR-018-v3/tight-sizes/sums.py` has the arm's sums, `saves.py` beside it the prices.
