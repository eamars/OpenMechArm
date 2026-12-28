# Room, bores and heat for the wiring of v2

By mechanical, 2026-12-29. Measured on v1's metal and joints with skin, boards and printed carriers taken away, as those may change. Millimetres along the arm's axes, arm stretched out. Heat is a sum; nothing in it was measured. Nothing here is drawn.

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

| Where | Place | What it asks |
|---|---|---|
| T board, base | x -5..45, y 68..118, flat on the base plate, plugs along x; free up to 50 high. The clamp board of 45 x 40 beside it at x 70..115. The mirrored strip at y -66..-125 is free too | one flat box on the base's skin, off as one piece. Not yet run against the arm's jobs |
| T board, shoulder | x 10..60, z 168..218, y -50..-67, plugs up and down | the shell grows about 6 to that side. Nearer the middle the board lies over J2's hold and a plug |
| T board, elbow | on the bar's outside, its middle at x 130..184, from y 80 outwards, plugs towards shoulder and elbow | nothing: some 45 between bar and today's shell, for the trunk and the board over it |
| Forearm board, the hold behind J4 moved | x 332..406, z 144..238, that is 74 x 94, 3 over the bar; cut back from x 380 on between z 174 and 222 | J4's plugs keep their 25 behind them, J3's screws stay free |
| The same, the hold where it is | 42 x 94 or 76 x 46 | |
| The same, beside the wires | 84 x 42 at z 144..186, and a second at z 200..238 | the wires run along the middle |
| Clamp's resistor | 50 x 30 x 16 inside the base's skin at about x 0, y 50..65 | one of 70 goes outside |
| Plug behind J6, 30 x 13 x 9 | across J6's back at x 522, z 191, with 15 of wire at each end | the shell on wrist bracket 2 grows by about 9. With 10 of wire it goes under today's, at x 537, z 174. Fingers were not tried there |
| Light boards, one stiff board a side | 150 x 15 at upper arm and forearm, 80 x 15 at shoulder and base | flat faces, which today's shells have |

## A plug drawn through a bore

The bores are 13.0 at J1 and J2, 10.8 from J3 on. With the holds open nothing is narrower at J2, J3, J4 and J6. Two bores end at a corner. The figures are for a stiff plug in one plane, without the stiffness of its wires:

- **J1:** J2's body stands 13 over the bore's end. The longest plug that turns there is 30 long at 4 thick, 24 at 6, 20 at 8, 16 at 10. The saddle in the shoulder bracket has to move; it leaves 7.
- **J5:** J6's body covers half of the bore's end. Nothing thicker than 6 passes. A slot 8 deep in wrist bracket 2 lets 8 x 20 or 10 x 10 through.

## The hot tool's cable

From the power box to the mast's foot 0.5 m, up the mast 0.7, along the tube 1.30 to 1.35, ends 0.2: **2.8 m**. Two wires of 20 AWG a pole have 93 mΩ there and back: 0.56 V and 3.4 W at 6 A. It arrives on top of the extruder, in line with the nozzle, for both printheads. Moved in simulation with 66 g/m it works in the jobs tried, its tightest bend 64. With four wires of 20 AWG and an extruder's four motor wires, reckoned as 80 g/m, it still works in the jobs tried. Its tightest bend is 68 at 1.30 m and 45 at 1.35, so the heavier cable wants the shorter tube. As before it brushes the wrist's and the forearm's shells and rubs the holder's post, where a smooth sleeve belongs. If the mast moves behind the arm, all of this is run again from there.

**For a pushed filament,** the Rapido with its extruder on the mast, by sum:

- The bend does not matter: at a radius of 45 the filament's outside stretches by 2 %, at 85 by 1 %.
- The length does: 1.35 m of filament give way by 1.6 mm for each 10 N of push, a third more than the 1 m ADR-007 thought of. The nozzle answers later, and more has to be pulled back.
- The turning adds up to 0.8 mm of filament moving in the tube as it bends, as ADR-007 has it.

## Places for the marks at J1, J2 and J3

All three fit between metal and metal, without a new clamping: a hole for the magnet and one for the sensor at each.

| Joint | Passes at | Magnet | Sensor | Gap as drawn |
|---|---|---|---|---|
| J1 | **22°**, 18 before the rest pose's 40 | under the shoulder bracket's stop dog, 52 from the axis | in the base's top plate, 2 below its face | 1 |
| J2 | **-81.1°**, the rest pose | in the upper arm's stop dog, 50 from the axis | in the shoulder bracket's face, 1.5 below it | 1.5 |
| J3 | **-120.9°**, the rest pose | in the forearm's inner face, 47 from the axis, 26° below the bar's middle | in the upper arm's face, standing 1.5 proud | 4.5 |

- **At J1 the rest pose's own angle has no place:** a post of the base stands right under it, and the hole has to come from below, as the plate is cut from there only. The zero pin's hole takes the next stretch. 22° is the nearest that is free on the way to J1's zero; 66° is on the other side.
- **The arm may swing there:** from the rest pose J1 turned from 8 to 48°, with J2 and J3 up to 7° and J5 up to 5° beside their angles, touches nothing in the simulator, with no tool and with each of the three.
- Each magnet has 1 of metal round it and each sensor 2. The sensors' cables leave backwards through their holes, and nothing stands behind them.
- 0.15° is 0.13 mm at 50 and 0.12 at 47.
- Magnet and sensor lie flush or deeper at J1 and J2, so the stop rings pass over them.
- **Steel that turns past the sensor:** the nearest are the link's own screws on the joint, 17 or more from the mark. The screws that hold the joint stand still beside the sensor, 6 away at J1 and J2 and 7 at J3.
- **The joints' own sensors:** by figure 2-1 of EYOU's user manual both sit at the drive's end, behind the brake. In every pose the magnets stay 42 or more from the last 30 of each housing, their own joint's and the others'. J2's magnet and J5 would come nearer only in poses in which the arm touches itself.

## Three holds that a hand can reach

Room measured, shapes only thought through; each needs its drawing.

- **The saddle in the shoulder bracket** can move out along the bracket's foot to x 38..56, beside J2's body. There 25 are free above the foot, and with the shoulder's shell off it is open from outside with J2 in. The wires leave the slot straight on and turn at the hold.
- **The hold below J1** can move to its +y side, y 30..66 between two posts, where nothing stands once the T board has left. It is reached from outside with the base's box off, and the control board stays. The clamp's resistor then goes to the +x side, where the T board stood.
- **The hold behind J4** can sit on the wrist's end wall: a printed arm of about 90 along the corner beside J4's body, at y -48..-36, z 146..160, where v1 has a light and its wires. It leaves with the wrist.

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

**The tip and J6's axis:** the tip stands on it by the drawing, and beside it by 0.6 at worst, some 0.25 likely, without the probe's own error. So the probe does not feel J6. The new foot could hold the probe 8 to 10 beside the axis and still pass the holder's mouth; then 0.1 at the tip is 0.6° of J6.

## The probe from Taobao, MT25-2-PLus

- **It fits, but not with a stylus of 30.** Behind the 71 of its body and neck stands the pad board with its parts, and the cable has to turn in between. With the two wires led off right behind the probe, about 8 is enough, and a stylus of **10** keeps the tip where it is drawn. With one of 30 the tip would stand about 8 below the bench's top.
- **The holder can rise by 8,** as the camera yoke passes 10.5 over it. That allows a stylus of about 20. If the yoke changes with the cameras, more.
- **What changes:** the foot, about 40 high in place of 20, bored for the neck and open at one side for the wires; the three lines of sizes in `CAD/dims.py`; the two posts, if the holder rises. The body of 26 passes the holder's mouth.
- **The ball of 2** is the better one for the holes. At an edge its rod of 1.5 leaves 0.25: touch no deeper than 2 under the edge, with the tool upright to 7°.
- **Ask for the MT27-1mini too:** 42 long in place of 71, so a stylus of 40 has room, at 650 yuan. Its page does not say whether it is sold with two wires and closed at rest without a supply.
- **To ask the seller:** whether the 71 hold the cable's stub, and how sharply the cable may bend.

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
