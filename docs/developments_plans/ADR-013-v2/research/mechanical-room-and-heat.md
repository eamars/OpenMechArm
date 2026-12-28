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

From the power box to the mast's foot 0.5 m, up the mast 0.7, along the tube 1.30 to 1.35, ends 0.2: **2.8 m**. Two wires of 20 AWG a pole have 93 mΩ there and back: 0.56 V and 3.4 W at 6 A. It arrives on top of the extruder, in line with the nozzle, for both printheads. Moved in simulation with 66 g/m it works in the jobs tried, its tightest bend 64. Four of 20 AWG with an extruder's four motor wires come to about 80 g/m by estimate; that was not run.

## Places for the marks at J1, J2 and J3

All three fit between metal and metal, without a new clamping: a hole for the magnet and one for the sensor at each.

| Joint | Magnet | Sensor | Gap as drawn |
|---|---|---|---|
| J1 | under the shoulder bracket's stop dog, 51 from the axis | in the base's top plate, 2 below its face, up to 30° beside where the dog stands at J1 = 0 | 1 |
| J2 | in the upper arm's stop dog, 51 from the axis | in the shoulder bracket's face, 1.5 below it, where the dog passes at about J2 = -60° | 1.5 |
| J3 | in the forearm's inner face, 47 from the axis | in the upper arm's face, standing 1.5 proud | 4.5 |

- 0.15° is 0.13 mm at 51 and 0.12 at 47.
- Magnet and sensor lie flush or deeper at J1 and J2, so the stop rings pass over them.
- **Open:** the magnets are about 10 from the joints' housings. Where in a housing its own sensors sit is not known here. If they sit in the rear half, they are 40 away or more.

## The first fetch of the probe

- **A touch of 50 N,** reckoned as 80 with the stopping, straight down on the waiting tool: the holder's nearer post gets 5.6 N·m, and 3.8 more if all of it also pushes sideways on the bevelled mouth, 9.4 in all. It begins to lift at 18.8 and tips at 75. The probe itself is not in the way of the force: it hangs under the plate, its tip 10.5 over the bench. A screw's head can leave a dent of about 0.1 mm² in the flange's aluminium. Nothing bends.
- **Three dots** of 6 on the holder's plate, seen by the wrist's camera as v1 has it from 200 and from 100 above the seat, in the simulator: (-25, -75), (-60, -45) and (-50, 20) in the holder's own axes. They are 94 to 218 from the lens. The first is near the picture's edge from 100. If the camera moves, they move with it.
- **A fixed touch post,** if it is ever wanted: at the base plate's front corner on the open side, about x 125, y -125. Today's skin ends well before it. Its reach from several sides was not tried.

## Which views were bad

From the films of the powder job, each taken from its camera's place:

- **Both shoulder cameras, and the low one on the open side:** while the cup pours, the arm's own wrist hides most of the funnels. With the skin on, what moves covers 51 % of each shoulder camera's picture, against 44 and 42 % without.
- **The wrist's camera:** sees the cup's mouth, and little of the funnel below it.
- **The mast's camera:** sees both, but small and in the lower part of its picture.
