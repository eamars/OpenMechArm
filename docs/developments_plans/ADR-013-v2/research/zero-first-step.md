# The zero's first step: what software found

- **Asked:** How does the arm get its first rough zero without pins, and know that a zero is still its own?
- **Came out:** A joint proves its zero by its own data: its unique number, and its sensor's raw count less its position. For a joint that lost it, magnet marks at J1 to J3. By sum the wrist camera could find J1 to J5 too, to 0.25°.
- **When:** 2026-12-29
- **Subject:** Zeros and accuracy

By software, 2026-12-29, in two notes to the master coordinator, for the owner's points 10 and 11 in ADR-013. Proposals and sums, not code on main. The master coordinator's reading is at the end.

## 1. A joint proves by its own data that its zero is ours

**The papers.**

- **0x2248 is not safe.** The manual calls it "Position Offset", the device file of the same joint "Position Error Time". Where homing method 35 puts the zero is not said.
- **It need not be known.** 0x2771 is named as the raw count of the output's sensor, 0x2772 as its count within a turn. If homing moves only the second, the raw count minus the position (0x6064) is the zero itself, the same wherever the joint stands. The manual's text on 0x2771 contradicts its name.
- **For the joint itself:** 0x26A4 to 0x26A7, "Uid 0" to "Uid 3", four words that fit our short messages. 0x2082 is too long for them, and 0x1018:04 has 1 as its default.

**The start in v2.**

1. Read Uid, raw count and position of each joint.
2. Uid and difference as kept with the pin: the zero is ours, wherever the joint woke. The page says "J3 was turned by 14 degrees without power", and asks for no pin.
3. Either differs: another joint, or set anew. Pin.

Kept on the computer as well, a new control board no longer asks for six pins.

**Stays in doubt:** a link that slipped; a joint found past its travel; J4 or J6 turned far, whose wires may be twisted: look at the stripe.

**For the bench, some minutes:** read the three counts before and after a zero, after a power cut, and turned.

**Until then:** same Uid, and the page asks whether anybody set that zero with the maker's program. "No" replaces the pin.

## 2. The hall marks, from the firmware's side

The T board sends its reading with each sync. The leader allows one slow, weak sweep while a zero is in doubt, which no path may do today. The rest pose suits it: 7 degrees are free each way at J1 to J3 even with the worst zeros.

## 3. The witnesses before the first fetch

- **Gravity stands before step 1, on the brakes:** J2 and J3 against their remembered reading, to 1 degree. It needs no light and also guards the way to the first look. It does not see J1 or the wrist, nor less than 4 to 6 mm at the holder. The dots see those, but need light and a lens.
- **The camera checks itself.** At 200 and at 100 mm it looks twice, the second time with J6 turned by 90 degrees. A knocked camera turns with the flange, a wrong zero does not. At 200 mm the turned pose touches nothing either, with the worst zeros.

## 4. By sum, the wrist camera could give the rough zero by itself

With four dots the looks need no remembered picture any more. The whole sum ([`camera_zero.py`](camera_zero.py)) on random cases, 150 for each size of error, with half a pixel of noise and the bracket off by up to 2 degrees and 2 mm:

- **Zeros wrong by up to 10 to 12 degrees at all six joints:** 7 of 150 see too few dots and stop. The others land within 0.7 mm, 95 % within 0.45 mm; the holder forgives 1 mm. Of 450 more with other errors and other chance the worst was 0.84.
- **J1 to J5 come out to 0.07 to 0.25 degrees (95 %).** J6 only to 1.8 degrees, where a lever end meets a stud from about 2.

**Not in the sum:** the lens's own errors, which have to be measured once; sharpness that near; finding dots in a real picture. The hall marks do not hang on any of that.

## 5. The touch on a miss

"About 50 N plus the stopping" was too kind. Simulated, with the ring shut so that metal meets metal:

| Limit at the joints | Speed | Force of the touch |
|---|---|---|
| 10 N·m, as today | 8 mm/s | 124 N |
| 10 N·m | 4 mm/s | 77 N |
| 5 N·m | 4 mm/s | 66 N |
| 3 N·m | 2 mm/s | 35 N |

Speed counts more than the limit. The arm's weight is no floor: the way down in pieces of 20 mm changes the reading by 0.9 N·m each. The real floor is the joints' friction, which only the bench tells. Proposed for the first fetch: 5 N·m, and 4 mm/s over the last 15 mm.

## 6. The film

One case more: the dots covered, the arm refuses and asks for the pins.

## The master coordinator's reading

- **Point 1 is taken as v2's start.** Checked in the maker's papers: Uid 0 to 3 and the two counts are in the manual's list, and the device file does name 0x2248 otherwise. It answers the owner's case, a joint moved without power, with no part at all.
- **Hall marks and camera are not weighed against each other as rivals.** The marks need a hole in three metal parts and an input on three boards, which cannot be added once metal and boards are made; the camera's way is a program, needs a camera that is chosen and a lens that has been seen, and can come at any time. So v2's hardware gets the marks at J1, J2 and J3, and the camera's way is proved beside them. If a bench bears it out, it takes the wrist's rough zero over from the pins, and the marks become the second witness for the big joints.
- **The touch:** mechanical says what 66 N, and 35 N, do to the probe in its holder before a figure is fixed.
