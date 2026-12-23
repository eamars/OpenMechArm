# 006: The upper arm, the shoulder bracket and the base

- Status: **fourth design, 2026-12-22**: flat plates where possible, and fewer clampings ([`011`](011-machining-balance.md)). Drawn in
  Fusion around EYOU's real base, shoulder and elbow joint models, checked by formulas and stress
  simulation. Not printed, not ordered.
- **Closes when** the printed fit check has put the three joints into these parts in the order
  below, and what had to change is written here.
- The sizes are in [`CAD/dims.py`](../CAD/dims.py); the STEP files are in `CAD/base/` and
  `CAD/shoulder/`.

![The whole arm as drawn](../CAD/assembly/arm-iso.png)

From the right: the base (plate, four posts, top plate) with the base joint hanging in it; the
shoulder bracket under its cover; the upper arm under its two covers; then the forearm
([`005`](005-forearm.md)) and wrist ([`004`](004-wrist-parts.md)).

| Part | Mass | Size | Made by |
|---|---|---|---|
| Base plate | 2.84 kg | 300 × 300 × 12 | cut plate, holes drilled |
| Base post, four alike | 0.196 kg each | Ø30 × 103.3, an M6 thread in each end | turned |
| Base top | 0.305 kg | 124 × 124 × 12 plate | CNC, one clamping |
| Shoulder bracket | 0.411 kg | 110 × 79 × 121 | CNC, two clampings |
| Upper arm | 1.107 kg | 396 × 96 × 30 plate, one pocket 25 deep | CNC, one clamping |
| Upper arm key, the shoulder's stop | 0.020 kg | 28 × 39 × 8 plate, one end round | CNC, one clamping |
| Upper arm spacer | 0.038 kg | Ø70 × 4 sheet | laser cut |
| Upper arm lid | 0.159 kg | 396 × 96 × 2 sheet | laser cut |

## How it goes together

**Every joint is held the same way**, as on the wrist: its ring sits in a pocket that centres it
(Ø90 for the base and shoulder joints, Ø80 for the elbow joint) and against a wall, with twelve
M3 screws through the wall into the ring. Their heads lie on the flat front; at the elbow the forearm passes 1.5 mm in front of them.

**The shoulder bracket has a rim** that centres it on the base joint's output, on the ground seat EYOU's drawing marks as the place to
locate on. That seat (Ø70) starts 4.4 mm behind the output's face, so the rim is 7.5 mm deep and turns inside a wider hole in the base's
top plate. **The upper arm and the forearm have none:** a turned plug centres each while its screws are tightened
([`011`](011-machining-balance.md) §5).

**The base and shoulder joints' output holes are not plain threads**, like the elbow joint's:
each of the sixteen is a Ø3.5 hole 11.5 mm deep with 6 mm of M3 thread below it (EYOU's
drawing). The screws are therefore M3 × 25.

- **The base.** The base joint hangs from the top plate, between the four posts, with its
  connectors 35 mm above the base plate and open to all four sides. The base plate has eight
  9 mm holes for M8 bolts through the bench: four at the corners, 250 mm apart as
  [`002`](002-base-and-foundation.md) asks, and four close to the posts.
- **The shoulder bracket** is one piece: a foot, an upright and a rib at each edge. The foot bolts onto the base joint's output with
  fourteen screws. The upright holds the shoulder joint, which lies over the foot. It is open below its middle, so that a key
  reaches the two screws behind it.
- **The upper arm** is one plate on edge with a pocket for the cable. One end bolts onto the
  shoulder joint's output with sixteen screws through a loose 4 mm spacer, their heads on the pocket's floor; the other holds
  the elbow joint. A flat lid closes the pocket. **The arm needs it on**: open, it twists three
  times as much.
- **The cable.** It comes up through the base joint's bore into a slot in the foot, 17 mm wide. There it lies on a printed saddle, leaves sideways, rises over the
  screw heads and goes round the back of the shoulder joint. The rest of the way is in [`008`](008-redraw-and-covers.md); how it is held
  is in [`010`](010-electrical-and-tool-interface.md).

**Order of assembly:** [`arm/order.toml`](../arm/order.toml), or `python CAD/order.py`. Four things in it are easy to get wrong:

- **Press the stop pins into the bare parts**, on a press, before any joint is in. Through a mounted joint its bearing would take the blow.
- **Each bar's plug goes in before its screws are tightened,** and out again before the wires.
- **What stands on the base plate goes on before the top plate:** then the base joint hangs over its screws.
- **The strap over the wires in the foot goes on before the shoulder joint**, which covers it for good.

Screws: 30 × M3 × 25, 24 × M3 × 12, 14 × M3 × 10, 4 × M6 × 16, all socket head cap; 4 × M6 × 16 more for the top plate, their heads sunk 6.5 mm into it so that the upper arm passes ([`015`](015-covers-cameras-boards.md)); and
eight M8 bolts to suit the bench. The lid, stops and covers: [`008`](008-redraw-and-covers.md).

## Load check

`python CAD/loads.py`, 2026-12-22, at the joints' own limits. Base and shoulder joint: 141 N·m
across the bearing, 182 N·m momentary about the axis, 102 N·m at the joint's own peak. Elbow
joint: 78 and 134 N·m.

| What | Load | Carries | Margin |
|---|---|---|---|
| Upper arm, the elbow joint's 12 ring screws slipping | 134 N·m | 244 N·m | ×1.8 |
| Upper arm, the 16 screws on the shoulder joint's output slipping | 182 N·m | 272 N·m | ×1.5 |
| Upper arm, stress simulation of the drawn shape with spacer and lid | 37 MPa | 275 MPa | ×7.3 |
| Shoulder bracket, the shoulder joint's 12 ring screws slipping | 182 N·m | 277 N·m | ×1.5 |
| Shoulder bracket, the 14 screws on the base joint's output slipping | 182 N·m | 238 N·m | ×1.3 |
| Shoulder bracket, stress simulation of the drawn shape | 49 MPa | 275 MPa | ×5.7 |
| Hard stops hit by a runaway, the tightest: the elbow joint's screws, twisted and pushed sideways | 163 N·m | 244 N·m | ×1.5 |
| The key's two dowels under that hit at the shoulder, sheared | 87 MPa | 400 MPa | ×4.6 |
| Base, the base joint's 12 ring screws slipping | 182 N·m | 277 N·m | ×1.5 |
| Base, a post pulled by the base bearing's limit | 0.8 kN | 8.7 kN | ×11 |
| Base, a post's end starting to lift at one edge, base joint at its peak | 21 N·m | 33 N·m | ×1.6 |
| Base, a post's end tipping over, base joint knocked to its limit | 37 N·m | 131 N·m | ×3.6 |

**Verdict: pass.**

- **These margins need class 12.9 screws into the joints**, tightened to 75 % of proof (about
  2 N·m for M3). That is the ordinary black socket head cap screw. With class 8.8, or with
  stainless screws, the screws on the three big joints would slip before the joint's own limit
  (×0.8 on the base joint's output). The whole check now takes 12.9 for every screw into a
  joint, the wrist's too. EYOU's manual has a table of screw grade and torque (section 3.3); it
  is not in this project yet, and it replaces these figures when it is.
- Each screw has 4 to 5 mm in a thread that EYOU's drawings give as 6 mm deep. A longer screw would bottom.
- **Stiffness** of the whole arm: [`008`](008-redraw-and-covers.md). The wooden bench is not in it.

## Checked on the drawn parts in Fusion

- **Nothing cuts into a joint or into another part.**
- **Each joint meets its stop before anything else touches**, a runaway's hit included (`python CAD/travel.py`). The angles are in
  [`009`](009-next-steps.md) step 5a.
- The simulator checks the forearm and wrist against the shoulder bracket and the base in
  every run; its checks all pass on these shapes.

## What it costs

The arm weighs 10.01 kg without its base, with covers, screws, wires, plugs, boards and the shoulder's two cameras. The
shoulder then holds 32.3 N·m, 65 % of its rating.

## Still to find out

- **EYOU's screw table** (above).
- **Tolerances** for the pockets, the rim and the holes the plugs centre, on the shop drawings.
- **The cable's bend out of the base joint's bore**, with the cable itself.
- **A cover** over the base joint's connectors, if the bench is a dirty place.
