# ADR-011: fewer wires through the arm

**Status:** open. Studied on 2026-12-28 by four independent researchers, who changed nothing. The master coordinator read each report in full and ran its sums again; electronics, who drew the boards, gave its opinion. Nothing in the design is changed by this page.

**What closes it:** the owner's yes or no to the three lines under "The owner's to choose", and a look at the lines decided for them. What is taken becomes a line in [`docs/todo.md`](../../todo.md). What only a joint on the bench can answer stands on the bench list there, each with the choice it decides, so this page does not stay open for the bench.

**What started it (owner, 2026-12-26):** "consider the removal of some excessive wiring after the current iteration, and considered as optimization only, including but not limited to 1. Remove the hard wired safety line and rely on software control and watchdog timers. 2. Replace/reduce the number of CANs with high speed CANBUS. This is a research only topic". The reason, after reading the assembly manual: "More wire also means more chance of poor contact, and more place to fail." A third thing for it: "I also noticed a 300W DCDC converter. I think we may be able to reduce by half, to 150-200W." And on 2026-12-28, a fourth: "the overall PCB optimization researches".

## The short answer

- **The three things asked about are not where the wires come from.** The lights and the cameras bring the most, 64 and 52 of the arm's 316 wires. The safety line brings 24, the CAN lines 23.
- **The safety line can leave the arm, but not for software.** Watchdogs already do all that a watchdog can do here, and the line never did their work. It is a third way to stop on the button. That stays hardware and moves into the power box, as a second stop contactor. A joint on the bench has to bear this out first.
- **The CAN lines stay as they are.** Classic CAN is at its top speed. One faster line saves 4 of 25 wires at J1 and none in the wrist, needs a new part on every board, and puts our boards on the joints' only line.
- **The converter is open again, on the owner's word:** nothing needs 300 W. The worst that can really happen is 143 W. But the 150, 200 and 300 W parts of its family are the same box of the same weight, so a smaller rating alone saves about 1.4 W and some 50 dollars. The real saving lies in where the 24 V is made. So how much a tool may take, where its 24 V is made and which part makes it are decided as one, after a wider study.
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

**Found on the way, and taken whatever is chosen:** one fault in the box was found by nothing. If the two wires that switch the 48 V supply touch, the supply always runs and the next reset passes. The control board already gets a wire that says "48 V is there", which no program reads yet. It is to read that wire before the arm is set up, and when the 48 V is there unasked it does not set the arm up and says why. The reset itself is wired in the power box, and no program can refuse it. That is software's, and on the to-do list.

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

## 3. The converter

**Only the tool hangs on it,** one tool at a time. The worst that can really happen is the Rapido heating up, 143 W for about a minute. The gripper at work takes under 20 W.

| | 150 W | 200 W | 300 W, today |
|---|---|---|---|
| Size, pins, holes | 57.9 x 61.0 x 12.7 mm | the same | the same |
| Weight | 114 g | 114 g | 114 g |
| Loss when idle | 2.4 W | 2.9 W | 3.8 W |
| Its own current limit | 7.2 to 9.1 A | 9.1 to 12.5 A | 15.0 to 17.5 A |

**What the study advised: keep the 300 W part.** It called it margin and not waste, as it costs no room, weight, wire or fuse. A smaller one puts the converter's own limit below the forearm board's switch, which lets go at 9.6 to 12.4 A, so the switch would no longer be sure to act first. At 150 W the Rapido alone takes 95 %.

**Open again (owner, 2026-12-28):** "One of the biggest push back is nothing will need 300W. It was sized for previous print head." The owner wants the tool's supply sized properly, and this study joined with a wider one on where the tool's 24 V is made, "so we can make single decision onwards". The wider one compares today's way with a 24 V supply of its own at the base, which is the owner's proposal, with a converter in each tool, with one at the flange, and with the hot tool fed from outside the arm along its tube; and it asks whether the arm's boards should then live on 24 V. The one decision has three parts that hang together: how much a tool may take, where its 24 V is made, and which part makes it. This part of the page is written anew when that study is in.

**The one real saving is a smaller box:** a 150 W quarter-brick saves 46 g, 40 % of the footprint and 3.5 W when idle. It needs other holes in the forearm, so it belongs to the day the forearm is drawn again.

**Found on the way, and taken:** nothing limited the gripper motor's current. Its maker allows 16.5 A from 24 V, more than the tool's switch lets through. The limit goes into the motor's set-up, which is software's, and on the to-do list. What sets it is the printed teeth, not the switch, by software's sum: 50 N on each jaw is 2.5 A, and as delivered the motor would press with about 280 N a jaw, 18 MPa in teeth that are allowed 5.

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
3. **The tool's power: how much a tool may take, where its 24 V is made, and which part makes it.** One decision, taken when the wider study is in and the uses are clearer. Nothing is recommended yet, and the arm goes on as drawn.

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

They lie beside this page in [`research/`](research/), as their writers left them: [`safety-line.md`](research/safety-line.md), [`can-lines.md`](research/can-lines.md), [`converter.md`](research/converter.md), [`boards-as-a-set.md`](research/boards-as-a-set.md), and electronics' opinion in [`electronics-on-boards.md`](research/electronics-on-boards.md). Each marks what it read in the repo, what it fetched and what it only knows.

**What the master coordinator checked:** `arm/wiring.py` gives the bores' filling as above; `arm/buses.py` gives 46, 46 and 20 % and 43 % with a tool that says all it can; `sim/stop.py` gives 0.57 s and shows the unfound fault; `arm/cables.toml` holds 121 cables and 316 wires, 16 and 64 of them the lights'; the parts list names the gripper motor's driver; the first commit says that the 300 W part has the size and screw pattern of the 150 W one. Software read the safety and CAN reports against EYOU's papers and found no mistake.

**What nobody here checked:** what the reports took from the web, and every price. No shop was asked.
