# Electronics' opinion on the proposals of boards-as-a-set.md

- **Asked:** Which of the proposals for simpler boards are worth it, in the eyes of those who designed them?
- **Came out:** Yes to the T boards ordered as one panel. A house list of small parts brings little, as only one kind in ten could go. No to one strip of lights a link: rather one stiff board a side, with the next skin.
- **When:** 2026-12-28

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

## The lights soldered in a chain (electronics, later the same day, on mechanical's idea)

Possible, but advised against: it takes away 28 of the 32 plugs and puts 112 joints made by hand in their place. That is more work and not surely fewer failures.

**What the light piece has today.** Two sockets and no holes for wires. A socket's pads are 0.6 x 1.55 mm, 1 mm apart: a steady hand can solder a thin wire there, but nothing holds it but the pad. Its next layout would need four holes at each end and a pair of holes for a tie. There is room for them in the same 57 x 10 mm with some parts moved; the places were looked at, not laid out. Holes and sockets can both be on it, so the choice can wait until the shaking test.

|  | Boards | Cables | Plugs | Joints by hand |
|---|---|---|---|---|
| As drawn | 16 | 16 | 32, each with a drop of glue | none |
| A soldered chain in each shell, one plug a link | 16 | 16 | 4 | 112, 28 a link |
| One stiff board a side, with the next skin | 8 | 8 | 16 | none |
| A stiff board a side, the two joined by soldered wires | 8 | 8 | 8 | 32, 8 a link |

- **Against the arm's shaking:** the wires lie in one shell with the boards and are tied into its eyes, so they hardly move against each other. A soldered wire breaks where the solder ends in the strand. So each end needs its tie through the board or a drop of the same elastic glue, as each plug needs today: the glue does not go away.
- **What a plug costs today:** no crimping. The cables are bought ready-made at both ends. What is weak in them is the grip, and the drop of glue answers that.
- **A dead board:** today, the shell off, a blade through two drops of glue, two plugs, one screw. In a chain, eight wires unsoldered and eight soldered, on the bench with the shell. Either way a dead piece takes those behind it along.

**Its order:** 1. as drawn now; 2. a stiff board a side with the next skin; 3. the chain only if the drops of glue fail when the first shell is shaken.

## On the study of the tool's power (electronics, 2026-12-28, evening)

- **The rule holds,** and a 7.5 A fuse fits; the board has that kind already. But the sense resistor of 8.2 mΩ alone fails: it lowers the switch's limit in watts too, and with weak parts a tool with 1000 µF never comes on. One more resistor on the forearm board changes with it (39 to 64.9 kΩ); then the board's own simulation passes. The same goes for the next best.
- **Missed: the second way to cut the tool's 24 V is lost.** Today the switch and the converter each cut it. Without the converter, a switch that fails shut leaves 24 V on open contacts, beside powder. So the base way gets a second transistor on the forearm board. In the base way's favour: if the stop contact in the box sticks, the switch still opens, as its logic dies with the 48 V.
- **Wrong: the supply set to 25.0 V.** After an overvoltage the switch closes again for sure only below 24.5 V. So the supply stays at 24.0 V, and the Rapido through the mount is not saved that way.
- **The 48 V tool line: shut that door.** The gripper's 48 V motor stands 58 V, and the line reaches 76 V at worst by electronics' sum.
- **The study's six finds on the repo:** none is a fault of today. The reason against the base was a wrong sentence and is corrected; the tool's window in volts is a gap that is written with the choice; the gland fits today and any added pair wants an M20; the small pins carry signals and see 24 V only in a fault; 76 V against the converter's 75 V is known and on the forearm board's page.
- **Kept open already:** the forearm board has the fuse's place, the 100 V parts and the converter's plug, which would take the pair from the box, so the base way needs three values there and the second transistor. The hotend board's plug takes a cable along the tube as it is. Nothing is taken in advance on a board. For the box, as advice to the owner: an M20 gland and two spare terminals from the start.

The board's own simulation with the changed values is `tool.py` in the forearm board's folder; the values were tried, not committed.

## The owner's form: each tool makes what it needs from the arm's 48 V (electronics, 2026-12-28, evening)

It works, and by the owner's measure of repair it comes before the supply at the base. The converter named for the gripper is a Traco THN 30-4815WI, which limits from 45 W.

- **The gripper's converter: true.** With the jaws' speed limit the motor needs about 11 W, without it some 43 W. So a 30 W part of 25 x 25 x 10 mm and 17 g, which by its sheet takes 18 to 75 V for good and 100 V for 1 s: 76 V passes. Electronics' reason to shut the 48 V tool line falls for this form; it was the motor's 58 V. Unknown: the motor's own capacitors, as the part starts 375 µF at most.
- **The springs' 1.4 J cannot go back through the converter.** Closing slowly, the motor uses them up, as today; what is left needs a limiting diode on the 24 V side. There the owner's diode is right.
- **A diode alone against the line's worst case: no.** A stop from the set limits gives back up to 14 J, from the joints' rated speed 43 J; such a diode takes one or two. The braking module burns it. Behind the switch a diode is good against short spikes.
- **What would change on the boards:**

| Board | Change |
|---|---|
| Forearm | the guard at 61 to 69 V, by one resistor: the tool then never sees 76 V |
| Forearm | a new current limit, watt limit and timer: with today's values and 48 V a tool does not surely start, tried in simulation |
| Forearm | two dividers that read the volts; a higher fuse in the emptying path, 60 V today |
| Forearm | a second transistor, as the converter's "off" is gone |
| Forearm | 48 V to the converter's plug by a short cable |
| Pad | a higher fuse than its 48 V one |
| Contact block | nothing: contacts part without power by circuit, as today |
| Rule for tools | about 100 µF in place of 1000 µF; 220 µF did not surely start |

- **The hot tool along its tube:** its supply floats, with its own fuse and a contact the stop opens, and its return is bonded once, in the box; the tool's CAN wall then holds. Lost: the forearm board can no longer take the hot tool's 24 V away, which is one of its three guards against a heater that stays on. So the control board must be able to open that contact too. Gained: in its holder the fan runs on, and the heater goes off by itself as nobody speaks to it.
- **Worse than today:** 48 V on open contacts if the switch fails, hence the second transistor; a 24 V tool put on by mistake is destroyed, so its resistor must read as "no power"; a bought 24 V tool needs a converter in its adapter; a cable drags along the tube.
- **Better for repair:** no converter, no 23 joints and no heat under the forearm's skin, no new wire in a bore, and a dead supply comes off with its tool or sits in the box.
- **Not checked:** the room for the converter in the gripper, which is mechanical's.

## The second clamp and the hot tool's 24 V, for the next revision (electronics, 2026-12-28, evening)

Nothing was changed for it. The bought isolated converter named is a Traco TER 75-4812WIR.

**The second clamp: yes, at the arm's foot, a small circuit of ours.** By the stops of `sim/supply.py`, with nothing lost on the way and the clamp on at 56.5 V:

| Stop | Comes back | The box's module alone, 10 Ω | The foot's clamp alone, the box's dead | Neither |
|---|---|---|---|---|
| from the set limits | 14 J, 136 W | 54 V | 56.5 V | the joints let go at 60 V |
| from the joints' rated speed | 43 J, 409 W | the joints let go at 60 V | 56.6 V with 6.8 Ω | the joints let go at 60 V |

- **What:** a comparator, a 100 V transistor, a 6.8 Ω resistor in a metal case and a slow fuse. The fuse ends a clamp that sticks on, so it needs no heat switch and no wire. Electronics prefers it to a second bought module, as the control board can try it before each start: 5 ms on, and the T board at J1 sees some 7 A.
- **Where:** in the base, where the trunk comes in, before J1's T board, with the resistor on the base plate. The room is mechanical's word.
- **A pulled trunk plug is a case of its own:** the box's module is cut off then and the joints let go at 60 V. With the foot's clamp the line stays at 56.5 V.
- **With two, any one of them dead,** a stop from the set limits stays under 57 V.
- **The 76 V was used wrongly above, by electronics and the master coordinator alike.** It is not braking energy with the module dead; then the joints let go at 60 V. By its wording it is what a joint makes by itself at its peak speed with its drive off, four to five times the set speeds. Its sum is not on record; a rough one of electronics' gives the same size. So it stays the ceiling, a second clamp does not lower it, and parts on the line stay at 100 V.

**The hot tool: its 24 V along the tube; a step-down in the tool is second.** The head's maker names no 48 V heater, and its tool board's manual reckons with 24 V, so the owner is right. With a 48 V heater the direct switch would be the best way: no loss, and stuck on it gives only its own 72 W.

| Way for the drawn head | Lost in the tool | Weight on it | If its switch fails shut |
|---|---|---|---|
| Along the tube | none | some 16 g of cable | 72 W |
| A step-down of ours | about 3 W | 30 to 40 g with the logic's converter, by estimate | 288 W |
| A bought isolated converter, 75 W | 7 W at full heat | 84 g with it | no output, no heat |

- **A step-down of ours** takes 10 to 15 cm² by estimate, on a board of 20. Stuck, it heats four times as fast. Left then are the transistor in the minus wire at 320 °C, a fuse in the heater's branch and the forearm's switch, but the nozzle overshoots.
- **The temperature reading** is 1.9 mV for a degree at 300 °C. A step-down wants its coil away from the sensor's plug and a zero of the sensor's own: solvable, not free.
- **Mean Well's NID65-24,** which the owner asked about: 30 to 53 V at its input, under what the line reaches in every hard stop, and 65 W, under the heater's 72 W; not isolated, so the 288 W apply to it too. Of the bought kind with 18 to 75 V and 100 V for 1 s, the 75 W part is 58 x 37 x 13 mm and 67 g: too heavy and too warm for this tool.
