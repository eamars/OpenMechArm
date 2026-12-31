# ADR-011: fewer wires through the arm

- **Asked:** Can the arm do with fewer wires: without its safety line, with fewer CAN lines and a smaller converter?
- **Came out:** The safety line goes, for a second stop contactor in the power box; the CAN lines stay. No converter on the arm: the tool mount hands out 48 V. Most wires serve lights and cameras, 64 and 52 of v1's 316. Drawn in v2: [ADR-013](../ADR-013-v2/README.md).
- **When:** 2026-12-29
- **Subject:** Wires and boards

**Status:** closed, 2026-12-29. The owner took all three lines under "The owner's to choose", and v2 is drawn with them ([ADR-013](../ADR-013-v2/README.md)). Studied on 2026-12-28 by four independent researchers, who changed nothing. The master coordinator read each report in full and ran its sums again; electronics, who drew the boards, gave its opinion.

**What closes it:** the owner's yes or no to the three lines under "The owner's to choose", and a look at the lines decided for them. What is taken becomes a line in [`docs/todo.md`](../../todo.md). What only a joint on the bench can answer stands on the bench list there, each with the choice it decides, so this page does not stay open for the bench.

**What started it (owner, 2026-12-26):** "consider the removal of some excessive wiring after the current iteration, and considered as optimization only, including but not limited to 1. Remove the hard wired safety line and rely on software control and watchdog timers. 2. Replace/reduce the number of CANs with high speed CANBUS. This is a research only topic". The reason, after reading the assembly manual: "More wire also means more chance of poor contact, and more place to fail." A third thing for it: "I also noticed a 300W DCDC converter. I think we may be able to reduce by half, to 150-200W." And on 2026-12-28, a fourth: "the overall PCB optimization researches".

## The short answer

- **The three things asked about are not where the wires come from.** The lights and the cameras bring the most, 64 and 52 of the arm's 316 wires. The safety line brings 24, the CAN lines 23.
- **The safety line can leave the arm, but not for software.** Watchdogs already do all that a watchdog can do here, and the line never did their work. It is a third way to stop on the button. That stays hardware and moves into the power box, as a second stop contactor. A joint on the bench has to bear this out first.
- **The CAN lines stay as they are.** Classic CAN is at its top speed. One faster line saves 4 of 25 wires at J1 and none in the wrist, needs a new part on every board, and puts our boards on the joints' only line.
- **The tool's power is the owner's direction for v2 (2026-12-28):** no converter on the arm and no new wire through a joint; the tool mount hands out the arm's 48 V and each tool makes what it needs; a second clamp at the arm's foot; the hot tool gets its 24 V along its filament tube. The study had recommended a 24 V supply in the power box; the owner weighed repair inside the arm above it. v1 keeps the 300 W converter on the forearm as drawn. Part 3 has the whole of it.
- **The boards as a set:** a panel for the T boards is noted for the day they are ordered. A house list of small parts is worth little: one kind in ten could go, so it is used only where a board is opened anyway. For the lights, the largest block of all, the advice is to leave them as drawn and to halve their boards and cables when the skin is next drawn.

## Where the wires come from

The arm has 121 cables with 316 wires, and 154 small contacts crimped by hand. The count comes from what the arm carries on every link, not from the boards' circuits.

| Contributor | Cables | Wires | What else it brings |
|---|---|---|---|
| Lights | 16 | 64 | 16 small boards, 32 plugs without a latch, each with a drop of glue |
| Camera wires | 20 | 52 | 12 of the 25 wires through J1; four plug pairs and three camera plugs made by hand |
| Safety line | 6 | 24 | 11 plugs, about 44 of the hand crimps |
| CAN, four lines | 12 | 23 | 22 plugs; six thin reference wires |
| 48 V tree | 11 | 22 | 26 ring lugs under 24 screws |
| Sensors and fans | 10 | 28 | 8 sensors, 3 fans, about 22 hand crimps |

Through the joints pass 25 wires at J1, 17 at J2, 15 at J3, 21 at J4, 21 at J5 and 13 at J6. The bores are 32, 24, 33, 38, 38 and 22 % full, where 45 % is allowed, and the thin wires outlast the thick ones in every bore. So wires cost handwork and contacts here; room and life are not short.

The commercial arms the study read about pass 4 to 6 wires through a joint. They carry no cameras, no lights and no board on each link.

## 1. The safety line

**What it is.** Four thin wires that bring 24 V from the power box to the two safe-stop inputs of every joint, in one socket and out of the next. No board of ours is in it.

**What it does not do.**

- **It does not cut the 48 V.** The stop contactor and the supply's relay do that, in the box.
- **It plays no part when a program hangs or a board dies.** A hung control board is caught by each joint's own watchdog after 50 ms, a wrong one by the watch's gates within 4 ms.
- **It is not a rated safe torque off.** A setting of the joint switches the input off, EYOU's papers give no rating, and one of its modes is "stop the machine with a ramp-down", which only a program in the joint can do.

**What it does.** It is the third way to stop on the button, behind the contactor and the supply's relay. With the joints' inputs bridged in a copy of `sim/stop.py`, every single failure still ends without drive: after 0.67 s where it is 0.57 s today, and after 0.76 s with the contactor stuck, where the script's own rule allows 0.7 s.

**What it costs beside the wires.** One of its 48 contacts opening for a moment is the worst kind of stop: the joints behind it let go at once, unbraked, and the tool falls 45 to 115 mm until the brakes bite.

| Option | Line's wires in a bore | Button pressed and the arm keeps its drive: what must fail | Costs |
|---|---|---|---|
| 1. As it is | 4 in J1 to J5 | three things: contactor, the supply's switch-off, the joints' safe stop | nothing |
| 2. Three wires, one return for both channels | 3 | the same three | six plugs wired otherwise |
| 3. Our boards feed the inputs, by bus and watchdog | none in J1 to J3, 4 in J4 and J5 | three, the third through two programs | safety firmware on boards that were kept out of safety on purpose; a board that starts anew drops its joint |
| 4. No line, the box as drawn | none | two things | one setting against EYOU's warning |
| 5. No line, a second contactor in the box | none | three things, both contactors tried at every reset | as 4, and one contactor |

**Recommended: option 5, once a joint has been on the bench; the line stays as drawn until then.** "Software and watchdog timers" taken literally is option 3, which costs the most and protects the least. Option 5 meets the aim behind it: 4 wires less in five bores, 44 crimps less, the unbraked drop gone, and the third way to stop put where nothing twists.

**What would turn it round:**

- The bench shows that the input takes the torque away by circuit, at once, in every mode. Then the line is a true channel of its own and stays, as option 1 or 2.
- A joint does not run with nothing in its safety sockets. Then options 4 and 5 need 24 V at six joints, and option 1 is cheaper.
- People are to come nearer than today's rules allow. Then none of these is enough; that takes rated joints.

**Found on the way, and taken whatever is chosen:** one fault in the box was found by nothing. If the two wires that switch the 48 V supply touch, the supply always runs and the next reset passes. The control board gets a wire that says "48 V is there". Since 2026-12-28 its program reads that wire before the arm is set up, and when the 48 V is there unasked it does not set the arm up and says why (`docs/safety.md`). The reset itself is wired in the power box, and no program can refuse it. That is software's, and on the to-do list.

## 2. The CAN lines

**Where it stands.** Four lines of classic CAN at 1 Mbit/s: two for three joints each, one for our boards, and the tool's own behind an isolating wall. The joint lines are 46 % busy at worst, the boards' line 20 %, where 60 % is allowed.

**What EYOU's papers allow.** 1 Mbit/s is the most for classic CAN. The papers name a faster kind, CAN FD at 5 Mbit/s, and do not say whether a joint sends its cyclic answers that way. No board of ours can speak it: the CAN in software that all of them use is classic only.

| Option | CAN wires saved, J1 to J6 | Costs |
|---|---|---|
| 1. As it is | none | nothing |
| 2. Six joints on one classic line | 2, 2, 0, 0, 0, 0 | the cycle goes from 2 ms to 4 ms; at 2 ms the line would be 88 % busy |
| 3. Six joints on one CAN FD line | 2, 2, 0, 0, 0, 0 | two new CAN parts on the control board, for a side of the joints that no paper describes |
| 4. Joints and boards on one CAN FD line | 4, 4, 2, 0, 0, 0 | that part on every board in the arm; a board that starts anew is then on the joints' only line |
| 5. The tool on it too | 4, 4, 2, 3, 3, 1 | the isolation before the tool goes |

**Decided: option 1, no change.** Contacts follow the number of devices, not of lines: there are ten cables in every option, and 21 plugs in place of 22. The split is worth more than the wires: when the boards' line dies today, the control board still leads all six joints and stops the arm on its path.

**What would open it again:** a slip ring taken up after all, where each CAN pair costs two circuits; the boards getting another processor anyway; or the bench showing the joints' cyclic messages running over CAN FD through the arm's own wires.

## 3. The tool's power: how much, where it is made, and by which part

**Open, on the owner's word (2026-12-28):** "One of the biggest push back is nothing will need 300W. It was sized for previous print head." The owner asked for the study of the converter's size and a wider one on where the tool's 24 V is made to be joined, "so we can make single decision onwards", and proposed their own way: "moving the DCDC to the base, running with the dedicated 24V PSU like the 48V ones." And of the tool line: "Do gripper need 24V? If not then we can go straight to 48V, and leave 24V to those actually needed." The owner does not choose yet: "at this stage I cannot make decision with limited visibility and the intended use cases." So this part gives one recommended combination, the next best, which tools each way suits, and what keeps each way open at no cost.

**What tools take.** The gripper under 20 W. The printhead that is drawn, the Orbiter, about 90 W while warming up and 40 to 80 W in a print. The Rapido, a later round, 137 to 143 W for about a minute.

**Where the 300 W came from.** The first record sized the tool line for the Rapido: 143 W today, so 160 W for good and 200 W while warming up, and a 300 W converter that "runs at half its rating", taken because it had the size and screw pattern of the 150 W one. So the owner remembers rightly. The 300 W follows from the 200 W by one rule: the forearm board's switch has to act before the source gives up, so the source is rated about 1.4 times what a tool may take while warming up.

| A tool may take, warming up and for good | Source needed | Fuse | Thinnest pair through the wrist |
|---|---|---|---|
| 200 and 160 W, today | 300 W | 10 A | 18 AWG, 74 °C |
| 150 and 120 W | 200 W, with less margin at the switch | 7.5 A | 20 AWG, 73 °C |
| **120 and 100 W** | 200 W, with room on both sides | 7.5 A | 20 AWG, 69 °C |
| 100 and 80 W | 150 W | 5 A | 20 AWG, 67 °C |

So the lever is what a tool may take, not the converter. On the forearm a smaller rating alone saves almost nothing, as the 150, 200 and 300 W parts of that family are one box of 114 g.

**The ways.**

| Way | Where the 24 V is made | Wires added in J1 to J3 | On the forearm | Most a tool can get | The study's verdict |
|---|---|---|---|---|---|
| Today | forearm, 300 W | none | 114 g, 4 to 20 W of heat, 23 joints | 200 W | works, oversized |
| Today's, sized | forearm, 200 W | none | 89 to 114 g, 4 to 10 W | 120 W | next best |
| The owner's proposal | power box, a supply of its own | two of 18 AWG | fuse and switch only | 120 W by the rules | recommended at 120 W |
| A converter in each tool | the tool | none | fuse and switch only | about 270 W in | not for a hot tool: 9 to 12 W lost in a printed tool that may pass 1 W |
| The tool line is 48 V | nowhere on the arm | none | fuse and switch only | about 270 W for good | the door to keep open |
| One converter at the flange | the wrist | none | none | 50 W | only for a small supply |
| The hot tool fed along its tube from the mast | power box | none | little or nothing | what the cable gives | the way for hot tools |

**The owner's proposal against the repo's own rules,** each a variant of the wire list run through `arm/wiring.py`:

| Pair from the box to the forearm | J1, J2, J3 full | Lost on the way to the tool | |
|---|---|---|---|
| 18 AWG, 200 W | 38, 30, 42 % | 1.81 V, where 1.2 V is allowed | fails |
| 16 AWG, 200 W | 43, 34, 48 % | 1.21 V | fails: 45 % is allowed |
| 18 AWG, 120 W | 38, 30, 42 % | 1.09 V | passes |
| 18 AWG, 120 W, the safety line out of the arm | 34, 26, 36 % | 1.09 V | passes with room |

- **It trades** about 130 g, 4 to 20 W of heat and 17 joints on the forearm for two wires in three bores, and for a supply, a fuse and a stop contact in the box. The new pair is not the weakest wire in a bore: it lasts 10,300 full swings in J1, where the trunk lasts 7,900.
- **Fuse, switch and the tool's CAN wall stay on the forearm board.** The switch has to sit near the contacts.
- **The earlier no to the base had two reasons:** two more slip ring circuits, which are gone, and a thick pair through every bore, which is three bores today. It was reckoned at 8 A; at 5 A it passes.
- **What the power box would need,** whose build is the owner's: a supply of its own that holds its current in a short and does not switch off and on, the Mean Well HRPG-200-24 being of that kind; its output not bonded in the box; a 7.5 A fuse; a contact that the stop opens, as the supply's own on/off input reads "open" as "on"; two more terminals and a wider gland; about 200 x 100 x 40 mm of room.
- **It is not "only two wires from the base to the tool":** the joints still need their 48 V, so it is two wires more in three bores.

**The gripper on 48 V.** Its motor is sold for 24 to 48 V with the same torque. That kind stands 58 V at most, on a line whose braking module clamps at 54 V and whose joints alarm at 60 V, so it has 1 to 4 V of room where the rule on that line is parts for 100 V. The hotend truly needs 24 V: its driver, capacitors and fans. So a 48 V tool line needs the hot tool fed along its tube.

**How others do it.** Arms on 48 V convert at the flange or hand out the 48 V, but only 12 to 72 W, which would feed no heater. A tool that needs real power gets a cable of its own past the arm; five of seven tool-changing printers cable every tool. None found makes the tool's voltage at the base, and none passes a heater's current through a coupling that opens.

**The arm's boards stay on 48 V.** A 24 V feed would save about 5 dollars and 79 mm² a board and cut no layer or side, as each T board still branches and measures the 48 V. It would cost joints in a pair that is otherwise unbroken, or two more wires.

**The owner's leaning (2026-12-28, evening), not a choice yet:** "my biggest fear is the repairability, with DCDC on the arm for which adds another risk of failure. The modelling of the cable did prove that if anything went wrong the pair will become the nightmare. SO I'm actually leaning towards letting the toolhead to solve its power supply issue, and the power spike should be resolved by its voltage limiting diode or mov. My intention is to make the part, the wiring modular if possible." By this measure the ranking turns: the study counted grams, watts and joints, not the hours a repair inside the arm takes. A converter under the forearm's skin and a new pair through three bores both lose. What wins is a mount that hands out the arm's own 48 V, switched and fused on the forearm board as today, with each tool making what it needs. The master coordinator's thought on that form, which electronics and mechanical check before it is recommended:

- **The gripper** keeps its 24 V motor behind a small converter of its own, 15 to 40 g and 2 to 4 W lost. A converter made for 48 V lines stands the line's worst case by its own rating, so the motor's 58 V is no longer the limit, and electronics' reason to shut the 48 V tool line does not apply to this form.
- **The hot tool cannot make its 24 V inside itself:** 9 to 12 W would be lost in a printed tool. For it, solving its own power means two wires along its filament tube from a supply at the bench.
- **A limiting diode or a varistor alone does not hold the line's worst case.** That is the joints feeding the line for tenths of a second, not a short spike, and a part across the line in a tool would take the whole of it. What holds is a part rated for it, and the forearm board's switch, which opens on overvoltage and stands 100 V. The diode is right behind those, and for the energy the gripper's springs return.
- **The arm:** nothing is added to a bore, the converter and its board leave the forearm, and the wrist's pair stays as drawn, which passes about 270 W at 48 V for a later tool.
- **A failed converter comes off with its tool,** and the arm is not opened.

**Electronics' check of that form:** it works, and by the owner's measure electronics puts it before the supply at the base.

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

**Two further ideas of the owner (the same evening), with the master coordinator's thought, for electronics' sums:**

- "Instead of implementing the back emf suppressor all the way to the PSU, can each T board implement the suppression circuit?" The braking module sits in the box on the arm's side of the stop contactor, and with it working the line stays under 57 V at the far end, so the distance costs about 3 V. The 76 V is the case in which that one module burns nothing. What removes it is a second clamp that does not depend on the first. Inside the links it would be a part that gets hot and can fail where the arm has to be opened, on a board that is full, and one stuck on would burn about 230 W without blowing the main fuse. So: a second clamp, yes; in the box or at the arm's foot, where a pulled plug is covered too; on a T board at most a small diode against fast edges.
- "If the tool is accepting 48V, parts needed to be rated for 60V anyway. For a hotend only the microcontroller is sensitive to the voltage spike, for which is already under multiple stages of DCDC already." Not only the processor: the motor's driver, the capacitors, the fans and the heater itself are 24 V parts today. But the thought gives a split that answers the heat: the heater is a resistor and minds no spike, so it can be switched straight from the 48 V, and only motor, fans and logic, about 20 W, go through a small converter. Then the hot tool needs no cable along its tube. It needs a heater made for 48 V and a hotend board of our own; a 24 V heater switched on for a quarter of the time is not taken, as a transistor that fails shut gives it four times its power. Parts on the line stay rated for 100 V, as today: 60 V is where the joints alarm, not a margin.

**The owner on these (later that evening):** "Yes we can put the suppression circuit to the base. And without the DCDC converter we can save much more space on the arm." And of the heater on 48 V: "I think the smartorbiter 3.5 that we picked don't have a 48V solution though." So for the head that is drawn the heater straight from the 48 V is out unless its maker offers one. What is left for the hot tool: its 24 V along the tube, which works with the head and a bought board as they are, or a step-down for the heater alone inside the tool, which electronics sizes.

**Electronics' sums on these, for the next revision:**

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

**When it goes in (owner, 2026-12-28):** "I want the decision to go in after the current iteration, so we don't end up with v1 and v2 in the same design. I want a clear cut of between the revision." So the arm that is drawn stays whole as it is, with the converter on the forearm and a 24 V tool line, and the forearm board lands as drawn. The form above, which the owner confirmed as the direction for the next refinement, v2, "after the current CAD, manuals, DFM stuff are updated", goes in after that as one change across boards, cables, metal, firmware and pages: no converter on the arm and no new wire in a bore; 48 V at the mount, each tool making what it needs; a second clamp at the base; the hot tool fed along its tube until a step-down in the tool is shown to fit. Until then it is studied, not drawn. **The cut,** as the master coordinator proposes it: the commit on which the whole check passes and `python behind.py` names nothing, with all shop drawings read; the owner marks it.

**Recommended by the study, as one decision:**

1. A tool may take 120 W while warming up and 100 W for good from the mount. A stronger heater takes its power along its tube.
2. The 24 V is made in the power box, by a supply of its own, on one unbroken 18 AWG pair to the forearm board.
3. The part is a 200 W supply of the kind named above.

**Its condition:** the safety line leaves the arm, as part 1 recommends. If it stays, J3 stands at 42 %, and at the 45 % limit with the cameras' screened cables; then the next best is taken.

**Next best:** the same 120 W, made on the forearm by a 200 W converter in the same four holes. It touches no bore and no box, and keeps the weight, the heat and the converter on the line that jumps.

**What would turn it round:** a Rapido through the mount brings back 200 W; a tool over 130 W with no line to the bench speaks for the 48 V tool line; thick wires that wear early in J1 or J3 on the bench speak for the forearm; an arm that mostly prints speaks for the cable along the tube.

**Electronics' word on it,** who drew the boards: it agrees with the combination, and names two things the study missed and one it got wrong.

- **The rule holds,** and a 7.5 A fuse fits; the board has that kind already. But the sense resistor of 8.2 mΩ alone fails: it lowers the switch's limit in watts too, and with weak parts a tool with 1000 µF never comes on. One more resistor on the forearm board changes with it (39 to 64.9 kΩ); then the board's own simulation passes. The same goes for the next best.
- **Missed: the second way to cut the tool's 24 V is lost.** Today the switch and the converter each cut it. Without the converter, a switch that fails shut leaves 24 V on open contacts, beside powder. So the base way gets a second transistor on the forearm board. In the base way's favour: if the stop contact in the box sticks, the switch still opens, as its logic dies with the 48 V.
- **Wrong: the supply set to 25.0 V.** After an overvoltage the switch closes again for sure only below 24.5 V. So the supply stays at 24.0 V, and the Rapido through the mount is not saved that way.
- **The 48 V tool line: shut that door.** The gripper's 48 V motor stands 58 V, and the line reaches 76 V at worst by electronics' sum. This holds for a 48 V motor fed straight from the line; for a 24 V motor behind a converter of its own the reason falls, as electronics says further down.
- **The study's six finds on the repo:** none is a fault of today. The reason against the base was a wrong sentence and is corrected; the tool's window in volts is a gap that is written with the choice; the gland fits today and any added pair wants an M20; the small pins carry signals and see 24 V only in a fault; 76 V against the converter's 75 V is known and on the forearm board's page.
- **Kept open already:** the forearm board has the fuse's place, the 100 V parts and the converter's plug, which would take the pair from the box, so the base way needs three values there and the second transistor. The hotend board's plug takes a cable along the tube as it is. Nothing is taken in advance on a board. For the box, as advice to the owner: an M20 gland and two spare terminals from the start.

**What keeps each way open at no cost:** the forearm's four threads and the fuse's place on its board; a wider gland, two spare terminals and the room in the box; the tool switch's 100 V parts; a way for two wires up the mast and two pads on the hotend's board.

**What the master coordinator checked:** the first record's words in the git history; the bores and the heat of today's wire list by `arm/wiring.py`; the researcher's own runs of the variants for how full J3 gets. The rule of 1.4 and the switch's new limits were reckoned again and hold: with 8.2 mΩ the switch holds 5.9 to 7.6 A, below the 8.8 A at which the named supply begins to limit. The volts lost, summed again from the script's own wire figures, come out about 7 % under the report's (1.02 V at 120 W, 1.69 V at 200 W) and give the same verdicts. What it took from makers' sheets was not opened again. Which tools each way suits is in the report, section 4.7.

## 4. The boards as a set

Nine board designs, 26 boards on the first arm, about 900 placed parts and 7 processor modules. Twelve proposals came from the study; one of them is two lines below. The third column is the word of electronics, who drew the boards; the master coordinator has not checked its figures.

| Proposal | Saves | Electronics | Decided |
|---|---|---|---|
| A house list of small parts; the study counted about 200 kinds of part, 49 of them resistors | fees at every order, stock | worth little. Gone through circuit by circuit, 12 of 122 kinds of small parts and chips could go: 6 as they are, 3 with their circuit looked at again, 3 only when copper is moved anyway. Most odd values are odd for a reason, as a limit, a time or a voltage hangs on them. Only three swaps leave a board with fewer kinds, and the fee is asked for each board's order | no round of its own: each swap is made when its board is opened for another reason, and a new board starts from the list |
| The T boards ordered as one panel of four | fixed fees: the board is two-sided and under 70 x 70 mm, the dearer class at JLCPCB | yes, when they are ordered | taken, a note for that day |
| The scripts that drew the boards kept in git | how the boards were made | yes: one command draws all nine again | taken; they go in with the forearm board |
| The six thin CAN reference wires left out | 6 wires, 6 crimps | yes, if a meter shows pin 3 of a joint's CAN socket is its shell and nothing else | the bench decides; it was on the list already |
| The lights as one flexible strip a link | 16 boards, 16 cables and 32 glued plugs become 4 parts and 4 plugs | no: a link's four pieces look four ways on purpose, as the marks by which the cameras find the link, and a strip neither twists nor lies at a known place. With the next skin, the two pieces of one side as one stiff board: 8 boards and 8 cables. Mechanical would not draw the seats again for a strip either, and names a way that keeps the seats: a link's four boards never part from their shell, so they are joined by soldered wires in a chain with one plug at its end | the owner's |
| The air sensors at base and shoulder, which steer the fans, replaced by the board's own thermometer | 2 sensors, 4 wires | no: that thermometer may be 15 °C off. The base's can go at any time, as no fan is there and the board need not change: a sensor and two wires fewer | the shoulder's is kept; the base's goes when this record is closed |
| The metal's sensors on the base top and the shoulder bracket dropped | 2 sensors, 4 wires | not its to say | kept: they are the one measurement that can bear out the heat sum there |
| The converter's small board folded into the forearm board | a design, 7 soldered wires, the 6-pin power plug | only with a smaller converter | open with the converter, see part 3 |
| No T board at the base | a board, a module, 6 lugs | no: the base's lights would hang on the control side beside the 48 V, the crossing that is to be isolated | not taken |
| The two shoulder cameras behind one hub on the yoke | 4 of the 25 wires through J1 | no: J1's bore is 32 % full, and one dead hub takes both cameras | not taken |
| No plug pairs behind the base | 3 plug pairs, 24 crimps | the hour's test at J1 decides, run with them and without | the bench decides |
| The hotend's board one-sided | the dearer assembly class | no, not for a fee | not taken |
| One row of named test pads on each board that has room | time at every first try and repair | yes for the control board, the gripper's and the hotend's; no room on the T board and hardly any on the forearm board | with those three boards' next layout |

## The owner's to choose

1. **The safety line: out of the arm, with a second stop contactor in the power box, if the bench bears it out.** Recommended. The other way is to keep the line whatever the bench says, for four thin wires and their crimps. The power box is the owner's own, so the contactor is theirs to take.
2. **The lights: four pieces a link as drawn, and one stiff board a side when the skin is next drawn.** Recommended, as electronics proposes: 8 boards and 8 cables then, in place of 16 and 16. The lights are the largest block of boards, cables and plugs on the arm, so this is where the owner's reason weighs most. The other ways are a flexible strip a link, which electronics and mechanical advise against, or fewer lights a link, which gives up marks the cameras are to find. A third way needs no new seats, by mechanical: the four boards of a link soldered into a chain inside their shell, with one plug at its end. Electronics advises against it; the count is below.
3. **The tool's power: chosen by the owner for v2 (2026-12-28).** No converter on the arm and no new wire through a joint; the tool mount hands out the arm's 48 V and each tool makes what it needs; a second clamp at the arm's foot; the hot tool gets its 24 V along its filament tube. Still to be set with it: how much a tool may take through the mount, and for which printhead the supply along the tube is sized.

**The lights' ways in numbers,** by electronics' count:

| Way for the lights | Boards | Cables | Plugs | Joints by hand |
|---|---|---|---|---|
| As drawn | 16 | 16 | 32, each with a drop of glue | none |
| A soldered chain in each shell, one plug a link | 16 | 16 | 4 | 112, 28 a link |
| One stiff board a side, with the next skin | 8 | 8 | 16 | none |
| A stiff board a side, the two joined by soldered wires | 8 | 8 | 8 | 32, 8 a link |

The chain takes away 28 of the 32 plugs and puts 112 joints made by hand in their place, on a board that has no holes for a wire today. The lights' cables are bought ready-made at both ends, so a plug costs no crimp; what is weak in it is its grip, which the drop of glue answers, and a soldered wire needs the same glue or a tie where the solder ends. So electronics' order is: as drawn now; one stiff board a side with the next skin; the chain only if the glue fails when the first shell is shaken. The light piece's next layout can carry holes for wires beside its sockets, so that choice can wait for the shaking.

**Decided for the owner, for their review:** the CAN lines stay; the T board at the base stays; no hub on the yoke; the panel is a note for the day the T boards are ordered, and the house list is used only where a board is opened anyway; the air sensor at the base goes, with its two wires. Nothing but that sensor changes a wire of the arm, and nothing is changed before the owner has spoken.

## What only the bench tells

| Question | How | What it decides |
|---|---|---|
| What is a joint's safe-stop input? | one input pulled, then both, with the drive busy, in modes 3 and 4: does the torque go at once, or does the joint slow down first? | whether the line is a channel of its own: part 1 |
| Does a joint run with nothing in its safety sockets? | the setting 0x253B at 0 and at 2; is there a lasting alarm, also after the power was off? | whether the line can go at all |
| How long does the arm keep its drive when only the supply's relay acts? | the contactor bridged, the button pressed | the 0.76 s above, which rests on 0.1 s assumed for the supply |
| How often does the line trip by itself? | the twist test at J1 with a joint on the line, its safe-stop faults counted over 5,000 swings | how much the line costs in false stops |
| Is pin 3 of a joint's CAN socket its shell and nothing else? | a meter | the six thin reference wires |
| Do the cameras lose pictures without the plug pairs behind the base? | the hour's test at J1, with them and without | three plug pairs |
| Do the drops of glue hold the lights' plugs? | the first shell with its four lights, shaken | whether the lights are soldered into a chain after all |
| Do the joints send their cyclic messages over CAN FD at 5 Mbit/s? | the first joint and a bought adapter | whether part 2 is opened again |
| How far does the 24 V dip at the tool as the heater switches, and for how long? | the real 1.4 m and the contacts | whether ten low readings in a row, 10 ms, are the right rule for switching the tool off. One reading used to do it and stopped a simulated print; that is mended |

## The reports

They lie beside this page in [`research/`](research/), as their writers left them: [`safety-line.md`](research/safety-line.md), [`can-lines.md`](research/can-lines.md), [`converter.md`](research/converter.md), [`tool-power.md`](research/tool-power.md), which folds the converter's study in, [`boards-as-a-set.md`](research/boards-as-a-set.md), and electronics' opinion in [`electronics-on-boards.md`](research/electronics-on-boards.md). Each marks what it read in the repo, what it fetched and what it only knows.

**What the master coordinator checked:** `arm/wiring.py` gives the bores' filling as above; `arm/buses.py` gives 46, 46 and 20 % and 43 % with a tool that says all it can; `sim/stop.py` gives 0.57 s and shows the unfound fault; `arm/cables.toml` holds 121 cables and 316 wires, 16 and 64 of them the lights'; the parts list names the gripper motor's driver; the first commit says that the 300 W part has the size and screw pattern of the 150 W one. Software read the safety and CAN reports against EYOU's papers and found no mistake.

**What nobody here checked:** what the reports took from the web, and every price. No shop was asked.
