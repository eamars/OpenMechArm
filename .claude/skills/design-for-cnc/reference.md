# Design for CNC: tables, measurements, sources

Read on 2026-12-24, what is said about drawings on 2027-01-02. Shops change their pages; look again before relying on a limit.

## JLCCNC

| Subject | What it says | Page |
|---|---|---|
| Inside corner | at least depth/10 + 0.5 mm. R0.5 only down to 3 mm deep | [design guideline](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) |
| Pocket depth | best at 2 to 3 cutter diameters; from 5 on, special tools or 5-axis | same |
| Metal walls | 0.8 mm advised, 0.5 the limit. A 2 mm wall takes 4 to 6 roughing passes, a 5 mm wall 1 to 2 | same; [design for cost](https://jlccnc.com/blog/design-for-cost-manufacturing) |
| Deep pockets | a pocket five diameters deep takes 3 to 4 times as long as one of two | [design for cost](https://jlccnc.com/blog/design-for-cost-manufacturing) |
| Threads | at most 3 diameters deep; half a diameter plain at the bottom of a blind hole | [design guideline](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline) |
| Tolerance if none is given | ISO 2768-m. An older page still says ±0.1 mm | [order guidelines](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines) |
| Outside edges | broken by about 0.2 mm unless marked sharp | same |
| 2D drawing, what counts | threads with pitch and depth, tolerances and roughness are taken from it. PDF, DWG or DXF, named like the STEP file | same |
| 2D drawing, how | sizes, tolerances and threads on dimension lines and at the holes. One that only says them in text cannot be used | its answer to an order, by mail, 2027-01-01, with a sample drawing |
| How it writes a hole | the sample: `4 x M5↧12`, `3 x Ø5 +0.10/0`. Its guide: `Ø8 THRU`, `M8 × 1.25`, `Ø20 × 5 DP`, a place in a frame with its datums | the same mail; [reading drawings](https://jlccnc.com/blog/how-to-read-engineering-drawings) |
| How it writes a thread | size and pitch, class 6H, depth of the full thread; the drilled hole goes deeper | [threaded holes](https://jlccnc.com/help/article/threaded-hole-guideline) |
| Finish | "no tool marks" only blasted and anodised, at the Strict or Premium grade. Blasted walls over 1.5 mm | [appearance standard](https://jlccnc.com/help/article/appearance-standard-guidelines) |
| Anodising | natural about 8 µm thick, coloured 15, hard 25 to 30. Half grows outward, so a bore closes by one full thickness | [thickness](https://jlccnc.com/blog/anodizing-thickness) |

| Cutter Ø, mm | 3 | 4 | 6 | 8 | 10 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|
| reaches, mm | 12 | 15 | 25 | 35 | 45 | 55 | 75 | 95 |
| smallest inside radius | 2 | 2.5 | 3.5 | 4.5 | 5.5 | 6.5 | 8.5 | 10.5 |

The table gives the length JLCCNC advises for each cutter; its formula (depth/10 + 0.5) is for the longest one,
5 diameters. Design to the table.

ISO 2768-m, ± mm: 0.1 up to 6 mm, 0.2 up to 30, 0.3 up to 120, 0.5 up to 400.

**A cheap offer with narrow terms:** 2 to 7 USD a part, up to 20 parts a month, 6061, blasted and
anodised unless changed. Up to 200 x 200 x 15 mm without features in the sides, or 100 x 90 x 55 mm
with them. Not taken: curved faces, steps on both sides, engraving, parts wanted for their looks,
threads in parts thicker than 14 mm. [Offer](https://jlccnc.com/events/monthly-cnc-prototyping-subsidy),
[terms](https://jlccnc.com/help/article/special-deal-design-guidelines).

## PCBWay, where it differs

Inside radius at least a third of the depth. Depth at most 4 cutter diameters, 6 in special cases.
One bevel size throughout, none that only decorates.
[Cost page](https://www.pcbway.com/helpcenter/cnc_engineering_questions/How_to_Reduce_CNC_Machining_Costs_with_Better_Part_Design.html).

## What others say about price

- 5-axis machine time costs 60 to 100 % more than 3-axis: [Hubs](https://www.hubs.com/guides/cnc-machining/).
- Five pieces instead of one roughly halve the price of each; stock at least 3 mm larger than the part:
  [Hubs, tips](https://www.hubs.com/knowledge-base/reducing-cnc-machining-costs-design-tips/).
- Rounded edges need a ball cutter taking 0.25 to 0.5 mm a pass; bevels are cheap:
  [Protolabs](https://www.protolabs.com/resources/blog/fillets-and-chamfers/).
- Walls no taller than ten times their thickness: [Xometry](https://www.xometry.com/blog/cnc-machining-thin-walls).
- A closed section for twisting, and what thin plates do: [Slocum, MIT](https://pergatory.mit.edu/resources/FUNdaMENTALs%20Book%20pdf/FUNdaMENTALs%20Topic%208.PDF).
- Small triangular pockets pay for their heavy corners: [NASA CR-124075](https://ntrs.nasa.gov/citations/19730011184).

No shop publishes what a clamping, a tool, a finish or a looks grade costs. Only its quote shows it.
The order of the price drivers in SKILL.md is therefore a judgement.

## The two comparisons

Both use one made-up link, 300 mm between its joints, 30 mm thick, 6061. One end is bolted flat on a
joint, the other holds the next joint in a round seat. Finite elements for the give, with the lid
touching only round its screws. The push is 10 N sideways, 300 mm beyond and 200 mm beside the far joint.
Two of the links meshed finer changed by less than 1 %. The links were not built or measured.

Pushed upright instead of sideways, the solid block gives 5.5 µm, the open pocket 10.5, the pocket with a lid 9.6 and the bones
24 (52 mm) and 37 (44 mm). Twisted by the same moment,
the open pocket turns 14 times as far as the solid block, and 2.9 times with the lid on.

Milling minutes come from cutting the part on a grid with cutters of 20, 10, 6 and 4 mm at assumed
speeds. They leave out clamping (about 10 minutes each) and programming. A shop's price will differ.

| Light and stiff | kg | gives, µm | minutes |
|---|---|---|---|
| Solid block | 2.49 | 51 | 15 |
| One pocket, rim 10, floor 5 | 1.08 | 237 | 21 |
| The same with ribs, rim 8, floor 4 | 1.07 | 214 | 30 |
| Pockets from both sides, 5 mm web in the middle | 1.22 | 372 | over 40, two clampings |
| One pocket and a 2 mm lid | 1.24 | 120 | 21 |
| Narrow solid bone, 52 mm wide, 30 thick | 1.52 | 94 | 28 |
| Narrow solid bone, 44 mm wide, 30 thick | 1.38 | 109 | 29 |
| Ribs and lid, rim 8, floor 4 | 1.24 | 147 | 30 |
| Lid, and 10 mm of floor at the bolted joint | 1.30 | 100 | 25 |
| Lid, rim 7, floor 4 | 1.05 | 178 | 21 |
| The same, 84 mm wide instead of 96 | 0.95 | 154 | 24 |
| The same, and 10 mm of floor at the bolted joint | 1.01 | 127 | 29 |

The narrower link is also stiffer than the wide one here, because its walls stand closer to the bolts.

| Looks, each step on top of the one before | kg | gives, µm | minutes |
|---|---|---|---|
| Plain plate, lid as large as the face | 1.35 | 97 | 29 |
| Sides run from a large circle to a smaller one | 1.24 | 100 | 28 |
| Lid let in 2 mm, 3 mm rim round it | 1.20 | 115 | 31 |
| 1.5 mm bevel on both outer edges | 1.19 | 115 | 33, plus turning over |
| A cup 45 mm higher round the motor, from one block | 1.41 | 113 | 54; block 8.8 kg instead of 3.8 |

The cup's larger block is probably the bigger part of its price: 5 kg of plate at 4 to 15 USD a kilo, against 21
minutes of a mill.

The let-in lid gives more because the whole link is then 2 mm thinner. A cup made as a separate ring
was not worked out; its own block would be under 1 kg.

## The robot arm behind the examples

Six axes, reach just under 0.7 m, 2 kg payload. At a tool pointing down, a push up or down moves the tool by 79 % in the gears
and 15 % in the metal, a push sideways by 34 % in the gears and 58 % in the metal, the rest in the bearings. All computed.

Its upper arm, tried on the same joints. Movement of the tool under 10 N, working pose:

| Upper arm | kg | sideways, µm | up and down, µm | slowest vibration, Hz |
|---|---|---|---|---|
| Pocket and 2 mm lid, 17 screws | 1.30 | 170 | 94 | 16.7 |
| The same without its lid | 1.14 | 324 | | |
| Without lid, printed flat skin 5 mm thick, joined at its screws | 1.14 + 0.16 | 254 | | |
| Without lid, printed shell 45 mm high, 3 mm wall | 1.14 + 0.22 | 278 | | |
| Solid bone, 44 wide | 1.41 | 170 | 104 | 16.7 |
| Solid bone, 52 wide | 1.55 | 162 | 99 | 17.1 |

Printed ABS was taken as 1.8 GPa, metal as 69. The two rows with a skin only show how little it carries;
no design should count on them.

## Arms worth looking at

- [Mecademic Meca500](https://mecademic.com/industrial-robots-mecademic/meca500-industrial-robot-arm/):
  milled aluminium, links side by side, yet one body. Deep links, lids let in, small screws that follow
  the edge. The nearest model for a small milled arm.
- [Universal Robots](https://www.universal-robots.com/): plain tubes between round joints of the same
  metal. Offset links, constant width, and still calm.
- [Dummy robot](https://github.com/peng-zhihui/Dummy-Robot): eight milled parts, a round shoulder with
  the link running off it, panels let in with an even border.
- [Unitree Z1](https://www.unitree.com/z1): links that swell into the joints. Not a 3-axis shape.
- [Annin AR4](https://anninrobotics.com/): the counter-example. Straight-cut plates, screws in rows in
  the middle of a face, motors outside.
- [MEVIUS](https://arxiv.org/html/2409.14721v1), a milled walking robot: parts split so that each is cut
  from two faces only, because that was cheaper.

Makers' own pictures flatter. No source was found in which a designer explains bevel widths,
proportions or screw patterns, and no maker of a milled arm gives its wall thickness.
