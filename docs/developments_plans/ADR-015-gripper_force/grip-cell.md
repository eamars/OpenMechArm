# A load cell for the grip, if the bench test asks for one

- **Asked:** Which load cell could measure how hard the gripper grips, and would it fit?
- **Came out:** A 10 kg beam cell, the kind in kitchen scales, behind each finger, about ¥50 for both jaws with their amplifier. By sum it feels 0.1 to 0.2 N, and it fits the drawn gripper. It is designed only if the motor proves too coarse.
- **When:** 2026-12-30

**Not designed now.** The owner decided on 2026-12-30 that the gripper motor's own feedback comes first, and that the test on a kitchen scale decides ([ADR-015](README.md)). This page says what to take if that test finds the motor too coarse. It is a study from sheets, sums and one trial in the drawn gripper: nothing is drawn, bought or changed for it.

## The short answer

- **A small beam cell behind each finger, about ¥50 for both jaws with their amplifier.** By sum it feels the grip to 0.1 or 0.2 N. From the motor's current, 1.4 to 4.8 N on each jaw are lost in the motor's friction alone, with gear and rails on top.
- **The cell is the kind in kitchen scales:** 55 x 12.7 x 12.7 mm, 10 kg, 20 g. It measures the push and not the bending, so it hardly matters where along the finger a thing is touched.
- **It fits.** The gripper gets no longer and the fingers keep their length. As blocks in the drawn gripper, cell, wall and foot touch nothing at any of seven openings.
- **What it asks for:** a jaw in two printed pieces, a new layout of the gripper's board, and four thin wires that move with each jaw. No milled part changes.
- **Waiting costs little:** the gripper's board and the jaws would be made a second time. Nothing has to be prepared for it now.

![The gripper with a cell behind each finger](grip-cell.png)

## 1. Which sensor

It has to take 50 N, and the 78 N at which the motor trips. It should also feel outwards, as the gripper can hold a ring from inside.

| | Feels outwards | If the finger is touched elsewhere | Size, mm | Price, December 2026 |
|---|---|---|---|---|
| **Beam cell as the finger's root,** type 635, 10 kg | yes | ±0.1 N, by [one maker's sheet](https://ksensors.co.kr/en/?p=27002) | 55 x 12.7 x 12.7 | [from ¥14.5](https://item.taobao.com/item.htm?id=602099675867) |
| [Tiny beam cell 2808](https://item.taobao.com/item.htm?id=672115644058), 10 kg | no: its load end has no thread | needs a guide of its own | 28 x 8 x 7.5 | ¥21.4 |
| [S-shaped cell HZC-MS1](https://item.taobao.com/item.htm?id=553317267148), 10 kg | yes | needs a guide, whose friction comes into the reading | 19 x 16 x 5 | from ¥108 |
| Button cell behind the jaw's face | no | wrong, unless two sit under one plate | 6.5 across, 8 high | ¥166 seen |
| Gauges glued on the printed finger | yes | wrong: they feel the bending. The plastic also creeps | nothing | not looked up |
| [Pressure pad](https://www.pololu.com/product/1696) under the rubber | no | depends on how much of it is covered; off by 5 to 25 % | flat | not looked up |

**How well the beam cell reads,** by sum for 10 kg on 3.3 V:

| | |
|---|---|
| Signal | 34 µV for each newton |
| Noise at 125 readings a second | 0.01 N, from peak to peak 0.06 |
| Zero, for 10° of warmth | 0.1 N, gone each time the zero is taken |
| Creep; coming back from a load | 0.05 N each |
| The finger's own weight, about 0.2 N | taken off, as the board's motion sensor knows which way is down |

**Why 10 kg:** it is safe to 118 N and may break from 147 on. A 5 kg cell feels twice as finely but is past its safe load at 78 N.

## 2. Where it sits

**In both jaws, the same parts twice.** One cell alone is off by half of what the held thing pulls along the jaws: 2.5 N for a part of 0.5 kg when one jaw stands above the other. With two, the mean is the grip and the difference is that pull.

**For mechanical:** the +y jaw, closed, in mm, in the frame of `CAD/gripper/gripper_fusion.py`.

| | x | y | z |
|---|---|---|---|
| Cell, lying across behind the finger | -27.5 to 27.5 | 14 to 26.7 | 87.2 to 99.9 |
| Wall on the jaw's plate, holds the cell's one end | 8 to 26.5 | 1.5 to 14 | 86.5 to 99.9 |
| Foot of the finger, holds the other end | -27.5 to 7 | 1.5 to 14 | 86.9 to 99.9 |
| Finger above it, as today | -11 to 11 | 1.5 to 14, at the tip 7 | up to 136.5 |

- **One screw at each end,** along y from the gripping side into the cell's own thread. The rubber then begins above the heads.
- **Strength, by sum:** the wall sees 4.5 MPa at 50 N and 7 at 78, of the 10 a print may see along its layers. The screw is pulled with some 340 N at 50, so it needs a washer, and a pocket round the cell's end has to take the twist.
- **Room:** from 37 mm behind the fingertips on, each jaw is 13 mm thicker. Fully open the jaws span 139 mm instead of 118. The gripper gets some 0.05 kg heavier.
- **For an odd part** only another finger is printed, no longer the whole jaw.

## 3. The amplifier

**One [ADS1220](https://www.ti.com/lit/ds/symlink/ads1220.pdf) on the gripper's board, some ¥16 at LCSC.** It has an input for each cell and reads both in turn, 125 times a second each.

- **Pins, all free today and all on one side of the module:** GP6 clock, GP7 to it, GP0 from it, GP5 select, GP8 "a reading is ready".
- **The board needs a new layout, not only a plug:** it has no room left for the amplifier and two latching plugs with 4 pins (JST GH). At 58 x 26 mm, the size of the supply board across from it, it should have; that is not laid out.
- **Not on the jaw:** that saves no moving wire.

## 4. The wire

**The cell's own four thin wires, in one flat bow beside the jaw's outer wall.** One end is tied to the body's spring post, the other to the jaw.

- **How long it lasts:** some 20,000 full openings with a bow of 8 mm radius, 35,000 with 10. That is the sum used for the arm's own wires, good to a factor of ten, for strands of 0.08 mm. The cell's strands are not known.
- **Repair:** the cell comes with its wire. Two screws, one plug, two ties.
- **There is no good way without a moving wire.** Motor, springs and rails sit on the body, and the friction to be got rid of lies between them and the finger. Two magnetic strips on a springy finger could be read from the body by [chips made for it](https://cdn.sparkfun.com/assets/f/6/2/4/4/AS5311.pdf), but over a gap of 0.3 mm along the jaw's whole way, between printed parts. The wrist camera is too coarse: a dot of its picture is about 0.2 mm at the fingertips.

## 5. What it says

- **On the tool's CAN line:** one more message from the gripper's board, 125 times a second beside its motion, with both forces in hundredths of a newton. It adds 1.4 % to the 21 % in use at worst; 60 are allowed.
- **To the recording:** both numbers with their time, beside the motor's own answers.
- **Its zero** is taken before each grip, while the jaws are open and touch nothing.
- **Its scale** is set once for each cell, with a known weight hung on the finger.

## 6. When it breaks

| | How bad | How likely | Seen? |
|---|---|---|---|
| A wire breaks | the grip goes on by springs and current | in the long run, yes | at once: the reading jumps or stands at its end |
| A knock past 118 N | the reading is off by a fixed amount | seldom | at the next zero, which has moved |
| A screw works loose | the reading is unsteady | seldom | the two cells differ with the jaws level |

**No guard.** The limits that save the printed teeth stay in the motor, and the grip never depends on the cell. A broken one is replaced for ¥15.

## 7. If it is taken

**After v2's cut, as one change to the gripper, and before the first recording meant for training,** as a training set needs the same senses throughout. It is too much for v2: jaws, board, firmware, cables and their pages.

| Area | |
|---|---|
| Mechanical | the jaw in two pieces with the cell between them, a tie point for the wire on jaw and spring post, the tongue for a longer board, the powder job with the thicker jaws |
| Electronics | the board's new layout, the two wires, the parts list |
| Software | reading the amplifier, the message, zero and scale, the recording; whether the cells stand in the wrist camera's sight |
| Making and assembly | one more printed part for each jaw, two screws, the gripper's steps in the manual |

**Price:** two cells with postage ¥33, amplifier and two sockets ¥20.

## What is not known

- **The place of the touch:** ±0.1 N is one maker's figure, and another maker's cheap cell may be worse. The first cell shows it in a minute: the same weight hung at the finger's root and at its tip.
- **The cell's threads:** M4 by one maker, M5 by another, and the distance between them in no listing found.
- **The 10 kg cell's own price:** the listing says "from ¥14.5" for four sizes.
- **How much the moving wire pulls** as the jaw slides.
- **LCSC's prices** were read in dollars and turned into yuan at 7 to the dollar.
