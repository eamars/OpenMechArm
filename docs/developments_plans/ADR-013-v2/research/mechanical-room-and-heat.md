# Room, bores and heat for the wiring of v2

- **Asked:** Where do v2's boards, spare wire and magnet marks find room, and how warm does it get without the converter?
- **Came out:** The boards and the marks at J1, J2 and J3 all find a place on v1's metal. With only the shoulder's fan and larger openings in the skin no board passes 66 °C, in a room of 25 °C; without any fan 86 °C.
- **When:** 2026-12-29

By mechanical, 2026-12-29. Measured on v1's metal and joints with skin, boards and printed carriers taken away, as those may change. Millimetres along the arm's axes, arm stretched out. Heat is a sum; nothing in it was measured. What has been drawn since says so.

## Heat without the converter

Degrees C of each board in a room of 25 °C, printing / holding 2 kg for good. A larger opening means that a shell passes as much air as the base's opening of 126 x 58 mm does, which is assumed.

| Fans | T board, shoulder | T board, upper arm | Forearm board | Light boards, forearm |
|---|---|---|---|---|
| Shoulder, upper arm, forearm | 59 / 67 | 54 / 64 | 44 / 49 | 57 / 58 |
| Shoulder, upper arm | 59 / 68 | 55 / 65 | 55 / 62 | 67 / 69 |
| Shoulder | 61 / 69 | 62 / 73 | 57 / 65 | 69 / 72 |
| **Shoulder, larger openings everywhere** | 57 / 65 | 56 / 66 | 48 / 54 | 59 / 61 |
| None | 73 / 86 | 64 / 76 | 58 / 66 | 70 / 73 |
| v1: converter, three fans | 59 / 68 | 55 / 64 | 48 / 51 | 60 / 59 |

- **The T board at the base** has 51 to 55 / 60 to 65, whatever the fans do.
- **The joints** may be 60 over the air. J2 comes closest: 56 without any fan, 36 to 42 with the shoulder's, holding 2 kg. J6 has 47 to 52 in a print in every case.
- **The new skin must keep** the shoulder's fan with its openings, and give air a way in and out of upper arm and forearm.
- **It may leave out** the forearm's fan. The upper arm's too, if that shell gets the larger openings.
- **Not in the sum:** the clamp's resistor beside J1's T board.

## Room for the boards

**Drawn since, 2026-12-29:** the boards by electronics' outlines ([`boards.toml`](../boards.toml)). At the base both stand on one printed tray, screwed into three of the pattern's threads, so no thread hangs on an outline. The shoulder's stands on a printed frame at the bracket's rear edge, which leans on J2's back with two pads: without them it shakes at 100 a second, with them at 470. The elbow's stands on a bridge over the wires, as in v1, and the forearm's on four spacers in the bar.

| Where | Place | What it asks |
|---|---|---|
| T board, base | x -5..45, y -118..-68, flat on the base plate, plugs along x; free up to 50 high. The clamp board of 45 x 40 at x 72..117, y -62..-22, beside the post and clear of a bolt of the bench at 70, -70, which is tightened again after the first weeks. One printed tray carries both boards. The mirrored strip at +y is as free | one flat box on the base's skin, off as one piece. The probe still reaches the plate with it (below). Not yet run against the arm's jobs |
| T board, shoulder | x 10..60, z 168..218, y -50..-67, plugs up and down | the shell grows about 6 to that side. Nearer the middle the board lies over J2's hold and a plug |
| T board, elbow | on the bar's outside, its middle at x 130..184, from y 80 outwards, plugs towards shoulder and elbow | nothing: some 45 between bar and today's shell, for the trunk and the board over it |
| Forearm board, the hold behind J4 moved | x 332..406, z 144..238, that is 74 x 94, 3 over the bar; cut back from x 380 on between z 174 and 222 | J4's plugs keep their 25 behind them, J3's screws stay free |
| The same, the hold where it is | 42 x 94 or 76 x 46 | |
| The same, beside the wires | 84 x 42 at z 144..186, and a second at z 200..238 | the wires run along the middle |
| Clamp's resistor, 72 long with its tags | on the plate under J1's body, along x, its middle at x 54, y 10; four threads, as makers differ in which two holes they use | the hold below J1 still lifts out past it |
| Plug behind J6, 30 x 13 x 9 | across J6's back at x 522, z 191, with 15 of wire at each end | the shell on wrist bracket 2 grows by about 9. With 10 of wire it goes under today's, at x 537, z 174. Fingers were not tried there |
| Light boards, one stiff board a side | 150 x 15 at upper arm and forearm, 80 x 15 at shoulder and base | flat faces, which today's shells have |

**To make a wire's end again,** a flat loop of the two 16 AWG beside the board, 45 x 30 or 27 x 30 at the least, 6 thick:

| Board | Room for the loop |
|---|---|
| Base | at either end, 45 x 30 |
| Shoulder | above the board, 45 x 30 at x 30..75, z 230..260, just inside today's shell. Below it only 27 x 30, near x 60, z 146, and not inside today's shell. Towards the middle it would cover J2's hold and plugs |
| Elbow | on both sides, 45 x 30, inside today's shell |
| Forearm | on the elbow's side, 45 x 30. None towards J4 |

## A plug drawn through a bore

The bores are 13.0 at J1 and J2, 10.8 from J3 on. With the holds open nothing is narrower at J2, J3, J4 and J6. Two bores end at a corner. The figures are for a stiff plug in one plane, without the stiffness of its wires:

- **J1:** J2's body stands 13 over the bore's end. The longest plug that turns there is 30 long at 4 thick, 24 at 6, 20 at 8, 16 at 10. The saddle in the shoulder bracket has to move; it leaves 7.
- **J5:** J6's body covers half of the bore's end. Nothing thicker than 6 passes. A slot 8 deep in wrist bracket 2 lets 8 x 20 or 10 x 10 through.

## The hot tool's cable

From the power box to the mast's foot 0.5 m, up the mast 0.7, along the tube 1.30 to 1.35, ends 0.2: **2.8 m**. Two wires of 20 AWG a pole have 93 mΩ there and back: 0.56 V and 3.4 W at 6 A. It arrives on top of the extruder, in line with the nozzle, for both printheads. Moved in simulation with 66 g/m it works in the jobs tried, its tightest bend 64. With four wires of 20 AWG and an extruder's four motor wires, reckoned as 80 g/m, it still works in the jobs tried. Its tightest bend is 68 at 1.30 m and 45 at 1.35, so the heavier cable wants the shorter tube. As before it brushes the wrist's and the forearm's shells and rubs the holder's post, where a smooth sleeve belongs. V2's wires are two of 18 AWG and four of 24, so the 66 g/m, on 1.30 m of tube. If the mast moves behind the arm, all of this is run again from there.

**For a pushed filament,** the Rapido with its extruder on the mast, by sum:

- The bend does not matter: at a radius of 45 the filament's outside stretches by 2 %, at 85 by 1 %.
- The length does: 1.35 m of filament give way by 1.6 mm for each 10 N of push, a third more than the 1 m ADR-007 thought of. The nozzle answers later, and more has to be pulled back.
- The turning adds up to 0.8 mm of filament moving in the tube as it bends, as ADR-007 has it.

## Places for the marks at J1, J2 and J3

All three fit between metal and metal, without a new clamping: a hole for the magnet and one for the sensor at each.

| Joint | Passes at | Magnet, 5.2 across | Sensor | Magnet to sensor |
|---|---|---|---|---|
| J1 | **20°**, 20 before the rest pose's 40 | in the middle of the shoulder bracket's stop dog, 52 from the axis, 3.2 deep | in the base's top plate, from below | 2.2 |
| J2 | **-81.1°**, the rest pose | in the upper arm's stop dog, 50 from the axis, 3.2 deep | in the shoulder bracket, from behind | 2.7 |
| J3 | **-120.9°**, the rest pose | in the forearm's inner face, 47 from the axis, 29° below the bar's middle, 1.5 deep: half of it stands out | in the upper arm, from outside, over a boss of 2 on its inner face | 2.0 |

- **The sensor's hole is blind,** 6.5 across, with a flat end and 1 of metal left in front of the sensor. So nothing falls into the gap, and the sensor needs no glue: a printed plug with one screw presses it against the metal. Aluminium does not hide a magnet that passes slowly.
- **By electronics' sum** ([`marks.py`](../marks.py)) that is 0.13, 0.16 and 0.14° at worst; 0.28, 0.26 and 0.17 are needed.
- **A hit at the end of travel does not move the magnets.** J1's lug bends to 84 MPa at its root by sum, and the magnet sits in its middle, where that is less than half: the hole widens by a few thousandths of a millimetre. The rubber ring meets the lug's side, never the magnet. Should the glue ever let go, the hole keeps the magnet within 0.1, which is 0.11° at J1 and J2. J3's is in no stop.
- **After a joint was changed, magnet and sensor do not come back to the same place beside each other.** Two seats have play: the joint in its pocket (H7 on the ground ring), and the link on the joint's output. At J1 that is a rim on the ground step, H7 on h7; at J2 and J3 the turned plug, with 0.08 in our hole and as much in the joint's bore, if that is H8, for which EYOU gives no figure. From the old place to the new one that makes at the most 0.13 mm at J1 (0.07 and 0.06), 0.23 at J2 (0.07 and 0.16) and 0.22 at J3 (0.06 and 0.16); a third of it is likely. At the marks that is 0.14, 0.26 and 0.27°, as much as they have to spare or more. So after a change of joint the mark is learnt again, as the zero is.
- **At J1 the rest pose's own angle has no place:** a post of the base stands right under it, and the hole has to come from below, as the plate is cut from there only. The zero pin's hole takes the next stretch. 20° is on the way to J1's zero, and there the magnet has 0.9 of metal on either side in the stop dog; 66° is on the other side.
- **The arm may swing there:** from the rest pose J1 turned from 8 to 48°, with J2 and J3 up to 7° and J5 up to 5° beside their angles, touches nothing in the simulator, with no tool and with each of the three.
- Round the holes stand 1.7 of metal at the least. The sensors' cables leave backwards through their holes, and nothing stands behind them.
- 0.15° is 0.13 mm at 50 and 0.12 at 47.
- Magnet and sensor lie flush or deeper at J1 and J2, so the stop rings pass over them. At J3 the boss and the magnet stand in a gap of 4.5, in which nothing else is from 43 to 51 off the axis. Electronics asks for 3 from face to face at the most.
- **Steel that turns past the sensor:** the nearest are the link's own screws on the joint, 17 or more from the mark. The screws that hold the joint stand still beside the sensor, 6 away at J1 and J2 and 7 at J3.
- **The joints' own sensors:** by figure 2-1 of EYOU's user manual both sit at the drive's end, behind the brake. In every pose the magnets stay 42 or more from the last 30 of each housing, their own joint's and the others'. J2's magnet and J5 would come nearer only in poses in which the arm touches itself.

## Three holds that a hand can reach

Drawn, 2026-12-29. By measure only, no hand has tried them.

- **At the shoulder the wires are tied as they turn to the rear,** in the trough of the bracket's foot beside J2's body, 37 from J1's axis. With the shoulder's shell off a hand reaches the two ties from the side, J2 in. The saddle in the bracket's slot stays as a guide without ties, on two screws of its own. **The wires climb out over it on a slope,** half as much up as out, and do not lie down flat first: so they turn by 63° there, not by 90, and the bend has 17 mm where a flat one has room for 12.6 below J2's body. The 16 AWG trunk lasts about 7,400 full swings through the two bends between J1's holds, by electronics' sum (`python arm/wiring.py`); flat it would be 5,400, and v1's hold right at the bore gives 7,900. **The way back for the cameras' wires, a cable with a wound screen of 2.1 across,** lasts about 5,300 there, over the 5,000 asked.
- **The hold below J1** reaches out to the -y side between two posts, to y -52, with a screw on either side. It goes in with the wires tied to it, and comes out by lifting 12 and sliding, with the base's cover off. J1's plug wire is tied to it. The +y side is as free, and stays open for the probe.
- **The hold behind J4** sits on the forearm's end wall, two screws from behind: a printed arm along the corner beside J4's body, and 22 behind the joint a column on its axis, just clear of the forearm board. The wires come to it from outside, so the board has nothing higher than 8 at x 364..380, z 182..200. It is where v1 has a light and its wires. It leaves with the wrist. The 48 V pair lasts about 7,200 full swings there; 50 behind the joint, where the hold was drawn first, it would be 11,700, but there it stood in the board's place.

## The first fetch of the probe

- **A touch on a miss,** straight down on the waiting tool, does no harm, by sum. The holder's nearer post gets the moment below at worst, with all of the force also pushing sideways on the bevelled mouth. It begins to lift at 18.8 N·m and tips at 75.

  | Touch | At the post |
  |---|---|
  | 35 N | 4.1 N·m |
  | 66 N | 7.8 N·m |
  | 124 N, as v1 is set | 14.6 N·m |

  The probe hangs under the plate, out of the force's way, its tip 10.5 over the bench. A screw's head can leave a dent of 0.1 to 0.2 mm² in the flange's aluminium.
- **Four dots** of 6 on the holder's plate, in the holder's own axes: (-60, -38), (-51, -74), (-45, -2) and (-27, -74). In the simulator the wrist's camera as v1 has it sees all four whole from 200 and from 100, and again with J6 turned by -90°. Turned by +90° it does not: from 100 only one corner of the plate is left in view. If the camera moves, the dots move with it.

## What the probe can touch on the base plate

Tried in the simulator with the probe as drawn, arm, skin and holders as in v1, the tool leaned by up to 45° on the top and 10° at edges and holes.

| Feature | Reached | Not reached |
|---|---|---|
| Top face, for the height | the whole front strip, x 75 to 150, at 11 to 25 ways of holding the wrist; the +y side; the rear corner at +y | at -y behind x 0, under the probe's own holder; hardly at x 0 on either side |
| Edges, milled in one clamping with all holes | front, all of it; both sides from x 60 on, +y also at x -50 | the rear |
| Holes from inside, four touches each | the two reference holes Ø4 at (130, ±50), with a ball of 2 only; the spare Ø9 at (125, ±125) and (-125, 125) | the Ø9 at (-125, -125) |

- **To each other** these places are good: one clamping, 0.3 to 0.5 by the drawing's general class at worst, a tenth of that likely. The top face is the plate's own, never milled, and no flatness is asked of it.
- **To J1's seat** they are not. The four posts stand in holes with 0.5 of air at either end: 1 sideways and 0.9° about J1's axis at worst, about a third of it likely. The height is good to about 0.5. Only the lean is held, to 0.06 in 100.
- **So the plate's place belongs into the fit,** or better: the probe touches the plate once right after the six pins, and later touches are held against that. Then no tolerance counts, only how well arm and probe repeat.
- **All of it lies in one plane.** The probe holder's own plate is a second height, 100 over it, its place known only by touch.
- **At no cost in clampings** the metal's pass can add more holes right through, as the plate is cut from below and never turned over. A milled step on its top would be a second clamping. Useful places: (-100, 120) and (60, ±120), reached at 3 to 6 ways. The new boards' box takes one of the two sides; then the other side and the front are left.

**With the base's new boards at -y,** in a box over x -20..122, y -126..-63 and 66 high, no place is lost: front strip, front edge and both sides from x 60 on are touched as before, at -y at about half as many ways of holding the wrist. The same box at +y costs the same there.

**The tip and J6's axis:** the tip stands on it by the drawing, and beside it by 0.6 at worst, some 0.25 likely, without the probe's own error. So the probe does not feel J6. It stays so with every foot: a tip held beside the axis on purpose was tried by software and dropped ([`fine-zero.md`](fine-zero.md)).

## Any touch probe on one tool plate

Drawn in the arm since 2026-12-29 ([`mechanics.md`](../../../mechanics.md#the-touch-probe)). Three probes are in a table with their own figures; foot, tip and room in the holder follow from the row, and one check runs the arm with each.

![Three kinds of probe on their feet, on the same tool plate](probe-feet.png)

- **The foot of v1 does not come off again.** Its four screws go in from the tool plate's back, and the pad board is glued over their heads. So the tool plate gets four M3 threads in its front, at ±21.5 and ±11, with 2 of metal round each at least. The foot is screwed on from the front by four M3 x 20, which a key reaches with the probe in place. The plate stays the same for every tool, and its own four M6 threads stay free.
- **Three ways to hold a probe:** a round shank up to 12, by two M3 x 10 from the side; a threaded neck behind a thicker body, by one nut that the foot's legs keep from turning; a body threaded all along, by two nuts. A nut may be up to 33 over its flats.
- **A small plug joins the pad board's two wires to the probe's cable,** so a probe is changed without a soldering iron. It is the two-pin Micro-Fit that v1 has in the fans' wires, 9 x 7 x 30, black in the picture. It lies across the foot at the plate's slot. The probe's cable goes over it under the same cable tie and turns back into it, so a pull at the cable ends at the tie. With it, all three probes pass the holder as before.

| Probe | Foot, high | Stylus | Tip over the bench while it waits | Assumed |
|---|---|---|---|---|
| Amastone, as in v1 | 20 | 31 | 10.5 | weight, where the cable leaves |
| MT25-2-PLus | 41 | 10 | 11 | weight, its nut, how much of its neck is threaded |
| MT27-1mini | 22 | 40 | 10 | weight, its nuts, that it is sold closed at rest with two wires |

With each of them the arm fetches the probe, puts it back and levels the hot plate, in its skin, and nothing touches. Each reaches the places on the base plate named above. The check was also given probes that cannot work: a tip below the bench, a holder too high, a body of 130, a thread of 40. It refused all four.

- **The longest probe:** 91 from the foot's back to the tip, or 83 from where a cable leaves backwards. That keeps the tip 9 over the bench. With the holder 5 higher it is 96 and 88. More than 5 is not possible: at 8 the tool's shoulder screws touch the camera yoke. For the MT25-2-PLus that means a stylus of 12 at most, or 17 with the holder raised.
- **The thickest body tried is 80.** It hangs below the holder's plate, so the holder's mouth does not limit it.
- **If the holder is raised,** its two posts get longer, and the camera yoke's two, which are the same part today, do not. Then there is one kind of post more. None of the three needs it.
- **Printed while a probe is tried, milled for the one that stays:** yes. All feet have one outline along their whole width, so they print lying on their side without support, with the layers along the legs. A probe pushes with 1 to 5 N, which moves a printed foot by a thousandth or so. But plastic gives way under a nut or a screw in time, and then the tip shifts without anybody noticing. After any change of foot or probe the tip is measured again, printed or milled.
- **The ball:** 4, as on Amastone's, does not go into the base plate's reference holes of 4. A ball of 2 does. At an edge a rod of 1.5 under it leaves 0.25: touch no deeper than 2 under the edge, with the tool upright to 7°.
- **To ask the seller of the MT25-2-PLus:** whether the 71 hold the cable's stub, how sharply the cable may bend, whether a nut comes with it and how wide that is.

## Zero pins with the skin on

| Joint | Today | With a new skin |
|---|---|---|
| J1 | two pieces of the base's skin off | the pin comes from below, inside the base. An opening for a hand in the rear corner at -y, about 60 x 60, reaching up to z 110. Post and control board leave the way to it narrow; not tried |
| J2 | the upper arm's cap off | a hole of 10 in the cap, in line with the pin: 76 from the shell to the metal |
| J3 | the elbow's drum off | a hole of 10 in the drum, 69 to the metal |
| J4 | the shell on wrist bracket 2 off | with J5 at 45° two holes of 10 in that shell, in line |
| J5, J6 | free | free |

- So all but J1 are reached with nothing off. J2 to J4 ask for a second pin, some 120 long, thick but for its last 30.
- With the marks at J1 to J3 and the joints' own numbers, the pins are seldom asked for.

## Which views were bad

From the films of the powder job, each taken from its camera's place:

- **Both shoulder cameras, and the low one on the open side:** while the cup pours, the arm's own wrist hides most of the funnels. With the skin on, what moves covers 51 % of each shoulder camera's picture, against 44 and 42 % without.
- **The wrist's camera:** sees the cup's mouth, and little of the funnel below it.
- **The mast's camera:** sees both, but small and in the lower part of its picture.
