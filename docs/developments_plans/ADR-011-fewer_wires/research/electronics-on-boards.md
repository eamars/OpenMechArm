# Electronics' opinion on the proposals of boards-as-a-set.md

Given 2026-12-28 by the electronics session, which designed the boards. For the decision record on fewer wires. Nothing was changed for it.

## Take now

1. **A house list of small parts: yes, and at once, not at each next layout.** 49 kinds of resistor, 30 of them on one board only. Where the size stays the same, a value changes on the sheet and in the parts list, and no copper moves. Values that set a voltage, a limit or a time stay. Its guess: a third to a half of the kinds go; the number follows when it has gone through them. Cost: a day's worth of care, the simulations again, one reading.
2. **A panel for the T boards: yes, when they are ordered.** Four in one panel, about 100 x 70 mm plus the rims, no change to the design. The hotend's board is not laid out one-sided for a fee.

## Take if the meter says so

3. **The six thin CAN reference wires: out,** if pin 3 of the first joint is the shell and nothing else. EYOU's manual says it is (page 43), and the shell is screwed to bare metal anyway. Until then they stay in the lists.
   **The two air sensors: not replaced by the motion sensor's thermometer.** Its sheet allows 15 °C either way. It would do after setting it against the others when cold, which is a step more for a person to save two sensors. Keep them. The base's may go, as no fan is there to steer.

## Not as proposed

4. **Lights as one strip a link: against the strip, not against the aim.** The four pieces of a link look in four directions, 28 to 47° apart on one side at shoulder, upper arm and forearm. That is on purpose: they are the marks by which the cameras find each link, and four in a line do not show how it is turned. A strip bends one way only and does not twist, and its lights do not lie at a known place to 0.3 mm. If the skin is drawn anew, ask it first for seats where the two pieces of one side can be one stiff board: 8 boards and 8 cables in place of 16. Before that, touch nothing.
5. **No T board at the base: no.** Its lights would hang on the control side and run beside the 48 V: the crossing the owner wants isolated. And the lever terminals would carry the whole arm's current where six screwed lugs do it now. It saves one of three alike boards.
6. **A hub on the yoke: no.** J1's bore is 32 % full, so four wires less buy nothing needed, and one dead hub takes both shoulder cameras. **The plug pairs behind the base:** the hour's test at J1 decides, run once with them and once without. If the pictures come through with them, they stay: with them a worn cable is changed without a soldering iron.

## Also from electronics that day

- The scripts that draw the boards' circuits are in the repo now: all nine boards are drawn again by one command, `Hardware/boards/drawing/draw.py`.
- The master coordinator's answer: the house list is counted, but no board is changed for it before the owner has spoken about the research.

## The house list, counted (electronics, later the same day)

The guess above, a third to a half of the kinds, was far too high: about one in ten. All 122 kinds of small parts and chips were gone through circuit by circuit, 74 of them on one design only. Most odd values are odd for a reason: a limit, a time or a voltage hangs on them.

| | Kinds that go | What becomes what, and on which board |
|---|---|---|
| Same pads, value or type not critical | 6 | 8.2 kΩ to 4.7 (T, forearm, hotend); 470 Ω to 330 (T, forearm); transistor AO3400A to AO3422 (T, forearm, control); diode SS310 to SS510 (control); comparator LM2903 to LM2903B (forearm); two makes of one 10 µF capacitor (converter's board, hotend) |
| Same pads, but the circuit has to be looked at again | 3 | 2.2 kΩ to 1 (control); 10 Ω to 47 (forearm); 22 µF 50 V to 100 V (control) |
| Only when copper is moved anyway | 3 | 220 kΩ in one size (hotend, gripper); a 1 µF and a 10 µF in the size the others have (control) |

**What it is worth:** little. The fee is asked for each kind on each order, and each board is its own order. Only three of these swaps leave a board with fewer kinds than before: the first two and the 2.2 kΩ. The rest help a drawer of spares, not a bill. Which parts are on the fabricator's basic list, without a fee, was not looked up.

**So the advice changes:** no round of its own. Each swap is made when its board is opened for another reason, and a new board starts from the list.
