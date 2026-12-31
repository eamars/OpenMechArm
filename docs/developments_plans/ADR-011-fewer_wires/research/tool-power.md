# Where the tool's 24 V is made, and how much a tool may take

- **Asked:** How much power may a tool take, and where is its 24 V made?
- **Came out:** Recommended were 120 W while warming up and 100 W for good, from a 24 V supply of its own in the power box. The owner took another way for v2: [48 V at the tool mount](../README.md), and each tool makes what it needs.
- **When:** 2026-12-28

Research for the study "Fewer wires through the arm" (`docs/todo.md`), 2026-12-28. It folds in the converter study of the same day (`converter.md`, beside this file). Nothing in the repository was changed.

**Marks.**
[repo: file] read there.
[tried] a run of the repo's own script, or of a scratch copy of it. Scripts and outputs are in the scratch folder `research-toolpower`.
[fetched n] a page I opened myself, n under Sources.
[helper n] a page one of my two helper agents opened. I did not open it again.
[search] a search result's summary only.
[own] general knowledge, not checked.
[sum] my own arithmetic.

**State read.** Commit 0e93892. The working folder held unfinished software files (firmware, `sim/stop.py`, `sim/power_box.py`, `arm/buses.toml`). I used none of them. The hotend tool is as mechanical committed it in cba04af (the Orbiter's printed plate and the wedge).

## 1. The question, and the short answer

The owner asks three things that turn out to be one:

- How much may a tool take? "Nothing will need 300 W. It was sized for the previous print head."
- Where is the tool's 24 V made? The owner's proposal: a 24 V supply of its own in the power box, beside the 48 V one, and two wires to the tool. No converter on the arm.
- Does the gripper need 24 V at all? If not, the tool line could be 48 V, and only a tool that needs 24 V makes it or gets it.

### Sizing first

**What tools take.**

| Tool | While warming up | For good | Mark |
|---|---|---|---|
| Gripper | under 20 W | under 20 W | [repo: converter.md] |
| Printhead drawn today, Orbiter v3.5, heater 72 W | about 90 W | 40 to 80 W | [repo: converter.md, ADR-007] |
| Rapido, heater 115 W plus 8 %, a later round | 137 to 143 W for about a minute | 40 to 80 W | [repo: converter.md] |
| Bought tools for small arms | 4.5 A at the most (a screwdriver) | 0.6 to 2 A | [helper 16] |

**Where the 300 W came from.** The first record (commit 89a6a07, 2026-12-23) reads: "Today's strongest tool: first Rapido at 124 W with its tolerance, fans, extruder, board | 143 W, 6.0 A". From it: "160 W for good, 200 W (8.3 A) while warming up", and "Converter | 300 W, 12.5 A: runs at half its rating today". It was taken as it had "the same size and screw pattern as the 150 W one planned before" [repo: git history]. So the owner remembers rightly: it was sized for the Rapido.

**Why 200 W makes 300 W.** The forearm's switch must act before the source gives up [repo: converter.md]. The switch lets pass 16 % more than the allowance, and its own spread is 29 % (9.6 to 12.4 A today). So the source's own limit must begin above 1.5 times the allowance. Sources begin to limit at 105 to 110 % of their rating. That gives one rule [sum]:

**The source is rated about 1.4 times what a tool may take while warming up.**

| A tool may take (warming up / for good) | Source needed | Parts that fit | Fuse | Thinnest wrist pair that passes | Heat in a worn pin of 0.05 Ω |
|---|---|---|---|---|---|
| 200 / 160 W (today) | 280 W | 300 W only | 10 A | 18 AWG, 74 °C. 20 AWG fails: 193 °C in J6 at worst | 0.86 W |
| 150 / 120 W | 210 W | 200 W, with the switch's margin cut from 16 to 13 % | 7.5 A | 20 AWG, 73 °C | 0.49 W |
| **120 / 100 W** | 170 W | 200 W, with room on both sides | 7.5 A | 20 AWG, 69 °C | 0.31 W |
| 100 / 80 W | 140 W | 150 W | 5 A | 20 AWG, 67 °C | 0.22 W |
| 300 / 240 W | 420 W | none found | fails | 16 AWG, bores at 45 %, a third pair of pins, and the 10 A main fuse fails | - |

Heat and bores [tried], the rest [sum]. With 20 AWG the bores J4, J5 and J6 fall from 38, 38 and 22 % to 35, 35 and 18 %.

So the owner's point holds at its root. No tool asks 300 W. The 300 W follows from the 200 W, and the 200 W from a printhead that is not the one drawn. With the Orbiter as the head, 120 W leaves a third to spare, and a 200 W source is the right size.

One thing does not follow: on the forearm, a smaller rating saves almost nothing. The 150, 200 and 300 W parts of that family are one box of 114 g [repo: converter.md]. A smaller box (68 g) fits only at 110 W or less.

### The decision I recommend, in three parts

1. **A tool may take 120 W while warming up and 100 W for good from the mount** (5 A and 4.2 A at 24 V). A heater stronger than that takes its power along its own filament tube, which costs the arm nothing.
2. **The 24 V is made in the power box,** by a supply of its own, and comes to the forearm board on one unbroken pair of 18 AWG. This is the owner's proposal. Fuse, switch and the tool's CAN wall stay on the forearm board.
3. **The part is a Mean Well HRPG-200-24** (24 V, 8.4 A, no fan). The forearm's switch gets a sense resistor of 8.2 mΩ in place of 5.

At 200 W the proposal fails the repo's own rules. At 120 W it passes them. That is why the three parts hang together.

**Next best:** the same 120 W, made on the forearm as today by a 200 W part. It costs 89 to 114 g and 4 to 10 W on the forearm, and the converter stays on the motors' line. It saves two wires in three bores and all work on the power box.

Both hold on one condition, said in section 5. The owner need not choose the far future now: section 4 says which tools each way suits and what keeps each way open for nothing.

## 2. Where the arm stands

- **48 V trunk:** 16 AWG pair, power box to forearm board, 3,075 mm. Forearm board to the contact block: 704 mm [tried].
- **Converter:** XP Power QSB30048S24 on the forearm's metal. 114 g, 91 %, 3.8 W idle. It loses 4 W for good with the gripper, 10 W while printing, 20 W while a hotend warms up [repo: converter.md, sim/heat.py].
- **Its board:** nine soldered pins, seven soldered wires, two lugs, a 6-pin plug, about 25 parts [repo: converter-board; tried: its schematic].
- **Switch on the forearm board:** holds 9.6 to 12.4 A, opens above 27.5 V, all parts for 100 V [repo: forearm-board].
- **Wrist:** 18 AWG pair through J4, J5, J6, fuse 10 A. It adds 11 to 15 °C there and sets the arm's hottest case: 74 to 75 °C for good, 113 to 129 °C until the fuse blows [tried].
- **Bores:** J1 32 %, J2 24 %, J3 33 %, J4 38 %, J5 38 %, J6 22 % full, of 45 % allowed. With the cameras' screened cables J1 38 %, J3 36 % [tried].
- **Contacts:** four large spring pins, 12 A a pair as counted. Power is cut before they part [repo: electrics.md].
- **Stop:** the 48 V is cut half a second after the button. The tool's 24 V falls with it [repo: electrics.md].
- **Weight:** forearm and wrist together may gain about 0.1 kg [repo: ADR-007].
- **The whole list passes `arm/wiring.py` today** [tried].

## 3. How others do it

| Machine | Its own line | What the tool gets | Where that is made | Mark |
|---|---|---|---|---|
| Universal Robots | 48 V through every joint | 12 or 24 V, 0.6 A, up to 2 A on newer ones | "generated locally on the Tool", from the 48 V | [fetched 1], [helper 4, 5] |
| EYOU EC arms (our joints' maker) | 48 V | 24 V, 1 A at each of two ports | a board in the arm's end | [repo: ec-arm-manual-v1.1.md] |
| Franka Production 3 | 48 V | 48 V, 0.5 A, raw | the tool makes what it needs | [helper 6] |
| Kinova Gen3, UFACTORY xArm | 24 V arm | 24 V, 0.5 A and 1.8 A | the arm's own voltage | [helper 7] |
| Doosan, JAKA, Elite | not found | 24 V, 0.6 to 3 A | not said | [helper], [search] |
| ATI tool changers | - | power block 5 A at 11 to 26 V, switched off while coupling | passed through, never broken live. From 50 V: "NO contact should be attempted before removing power" | [helper 8, 9] |
| OnRobot Sander (150 W) | - | 30 to 36 V | its own supply and cable, past the arm | [helper 16] |
| StealthChanger, Jubilee, Prusa XL, Snapmaker U1 | - | 24 V | a cable from the frame to every tool | [helper 10, 11] |
| Bondtech INDX, Bambu H2C | - | nothing | the tool is passive, heated by induction | [helper 12, 13] |
| Toolhead boards (EBB36, SHT36) | - | 12 to 24 V | Duet's staff declined a 48 V board | [helper 14] |

What it shows:

- **No arm found makes the tool's voltage at the base and carries it on wires of its own.** Arms on 48 V convert at the flange, or hand out the 48 V. But what they hand out is small: 12 to 72 W. None would feed a heater.
- **A tool that needs real power gets a cable of its own, past the arm.** The sander does. Five of seven tool-changing printers do. The other two make the tool passive.
- **Nobody found passes a heater's current through a coupling that opens.** Snapmaker passes only a fan through spring pins and calls it "inevitably not 100% reliable" [helper 11].
- **Industry passes power through changers but never breaks it live,** and forbids live contact from 50 V [helper 9].

Not found: Dobot, AUBO, Mecademic; a spring pin maker's word on switching under voltage; how heated tools on industrial changers are fed.

## 4. The ways

| Way | Where the 24 V is made | Wires added in J1 to J3 | On the forearm | Through the wrist and the pins | Most a tool can get | Verdict |
|---|---|---|---|---|---|---|
| **A** today | forearm, 300 W | none | 114 g, 4 to 20 W, 23 joints | 24 V, 8.3 A | 200 W | works, oversized |
| **A, sized** | forearm, 200 W | none | 89 to 114 g, 4 to 10 W | 24 V, 5 A | 120 W | next best |
| **P** owner's proposal | power box | two of 18 AWG | fuse and switch only | 24 V, 5 A | 120 W by rule, see 4.2 | **recommended at 120 W** |
| **B** converter in each tool | in the tool | none | fuse and switch only | 48 V, 2.8 A for 120 W | 270 W in, less its loss | no for a hot tool |
| **T48** the tool line is 48 V | nowhere on the arm | none | fuse and switch only | 48 V | 270 W for good, 350 W for a minute | the door to keep open |
| **C** one at the flange | wrist | none | - | 24 V, short | 50 W | only as a small one |
| **D** along the tube | power box | none | small or nothing | little or nothing | what the cable gives | the way for hot tools |

### 4.1 A: one converter on the forearm (today)

For:

- Nothing is added to a bore or to the power box.
- The stop cuts it for free.
- It passes every check as it is [tried].
- It is what arm makers do: the arm's own line feeds a converter near the tool.

Against:

- 114 g and 4 to 20 W on the forearm, under the skin.
- 23 joints and a part that is hard to get at.
- The converter sits on the line that jumps. The repo's worst case is 76 V by sum; the part is rated 75 V for good [repo: converter.md].
- The tool's power rides the trunk: 4.5 of its 5.6 A for good are the tool's [repo: arm/wiring.toml].

Sized to 120 W: the QSB20048S24 fits the same four holes and weighs the same. The Mornsun URF4824QB-200WR3 weighs 89 g, needs other holes, and stands 90 V for a second [helper 17]. The small Cincon CQB150W-48S24 (68 g, 0.4 W idle) limits from 6.9 A and so fits only up to 110 W [sum].

### 4.2 P: a 24 V supply in the power box (the owner's proposal)

**What the repo's rules say** [tried, each a variant of the wire list run through `arm/wiring.py`]:

| Pair from the box to the forearm | Bores J1, J2, J3 | With the cameras' screened cables | Lost on the way to the tool | Verdict |
|---|---|---|---|---|
| 18 AWG, 200 W | 38, 30, 42 % | 44, 32, 45 % | 1.81 V, the rule allows 1.2 | fails |
| 16 AWG, 200 W | 43, 34, **48 %** | **48**, 36, **51 %** | 1.21 V | fails |
| 14 AWG, 200 W | **47**, -, **54 %** | - | 0.87 V | fails |
| **18 AWG, 120 W** | 38, 30, 42 % | 44, 32, 45 % | **1.09 V** | **passes** |
| 18 AWG, 120 W, safety line out of the arm | 34, 26, 36 % | 40, 27, 38 % | 1.09 V | passes with room |

- **Heat:** 63 to 64 °C in J1 to J3 for good at 120 W, 71 °C at 200 W. Today's hottest bore is 74 °C. No fault here.
- **Life:** an 18 AWG wire lasts 10,300 full swings in J1, 44,000 in J2, 14,100 in J3. The trunk beside it lasts 7,900 in J1. 5,000 are asked. The new pair is not the weakest wire.
- **The gland fails in every case:** the bundle grows from 7.0 to 7.9 mm, 8.1 with the sleeve. The M16 gland grips 4 to 8.
- **Weight:** the pair weighs 65 g, 20 g of it on the arm. The forearm loses about 130 g: 114 g and its board, whose weight I guessed [tried, sum].
- **The drop is the limit.** 18 AWG all the way has 0.218 Ω. The rule (5 % of 24 V) allows 5.5 A, that is 132 W [sum]. With the supply set to 25.0 V the tool would see 25.0 V idle and 23.2 V at 200 W, inside 24 V plus or minus 5 %. The rule as written does not allow that. It is a reading the owner could take.
- **A heater's pulse** of 3 A (72 W) moves the tool's volts by 0.65 V ten times a second, against 0.12 V today [sum].

**What leaves the forearm:** the converter, its board, its heat pad, its fuse, the 16 AWG feed. The four threads in the forearm bar stay as spare threads. **What stays:** the tool's fuse, the switch, the bleed resistors and the tool's CAN wall. They cannot move to the box: the switch must sit near the contacts to empty the tool in 0.13 s and to know that a tool is there.

**Joints:** the pair has two terminals in the box and two plug pins on the forearm board, plus fuse and stop contact in the box. The converter's way has 23 soldered and plugged joints. So the proposal trades 17 joints and a brick for two wires in three bores.

**What the power box would need.** Its build is the owner's.

1. **A supply of its own, not the 24 V one that is there.** That one gives 36 W, feeds the safety line, and "when it falls, every joint lets go" [repo: electrics.md]. A short in a tool must never pull it down. Its return is also bonded in the box. The tool's return is bonded at the forearm board. Two bonds would make a loop.
2. **Its output floats.** No bond in the box. Mean Well's outputs stand 500 V AC to earth [fetched 2].
3. **It holds its current, it does not hiccup,** and its limit lies above the switch's. The HRPG-200-24 limits at 105 to 135 %: 8.8 to 11.3 A [fetched 2]. The switch with 8.2 mΩ holds 5.9 to 7.6 A [sum]. The RSP-320, UHP and LRS kinds hiccup and are the wrong kind [helper 18].
4. **A fuse of 7.5 A in its plus.** In a short before the forearm the supply gives up to 11.3 A for good. The pair stays under about 87 °C then [sum from the tried 99 °C at 13.5 A].
5. **A contact that the stop opens.** The stop contactor's three poles are all in the 48 V. The supply's own input is not safe for this: "open = power on", short = off [fetched 2]. A broken wire would leave it on. So one more contactor or forced relay, on the delayed pair, so the gripper keeps its force while the arm brakes.
6. **Two more terminals** (13 in place of 11), **a wider gland** (M20) or a second one.
7. **Room:** 199 x 98 x 38 mm, 0.77 kg, no fan [fetched 2].
8. **The UPS carries about the same:** 143 W for a 120 W tool at the supply's 88 % [fetched 2], against 146 W through the 48 V supply and the converter [sum, the 48 V supply's 90 % assumed].

**What a short does.** Behind the switch: the switch opens in 9 to 30 ms, as today. Before it: the supply holds its limit and the fuse or the wire carries it. Between the 48 V trunk and the pair, rubbed through in a bore: the switch opens above 27.5 V and stands 100 V, so the tool is safe. The supply sees 48 V at its output and shuts down at 30 to 34.8 V [fetched 2]. Whether it lives is not said.

**The isolation rule.** "The tool's supply never touches the line that jumps to 60 V" is true in P, and it ends the 75 against 76 V question. But it is mostly the wall moved, not a wall gained. Today's converter is isolated, and its 24 V return is tied to the 48 V return on the forearm board all the same [repo: arm/wiring.toml]. In P the mains supply is the wall, and the pair lies beside the trunk for three metres.

**The earlier refusal.** Commit 89a6a07: "At the base | no. The tool may take 8 A at 24 V, so two more strong slip ring circuits and a second thick pair through every bore." Two reasons. The slip ring is gone [repo: ADR-004]. "Every bore" is three bores now, as J4 to J6 carry the pair already. And it was reckoned at 8 A. At 5 A it passes.

### 4.3 B: a converter in each tool

**Does it fit?** Sizes [helper 17]:

| Converter | Size, mm | Weight | Loses |
|---|---|---|---|
| 20 W, Mornsun URB4824YMD-20WR3 | 25.4 x 25.4 x 11.7 | 15 g | under 2 W |
| 60 W, Mornsun URB4824LD-60WR3 | 50.8 x 25.4 x 11.8 [own] | 40 g | 4 W |
| 150 W, Cincon CQB150W-48S24 | 57.9 x 36.8 x 12.7 | 68 g | 9 to 12 W at 90 to 120 W |
| 200 W, Mornsun URF4824QB-200WR3 | 61.8 x 40.2 x 12.7 | 89 g | 10 to 14 W |

- **Gripper:** its board is 48 x 26 mm with parts 4 mm high [repo: gripper-board]. The 20 W module is as wide as the board and three times as high. The tongue would grow by about 27 mm. I did not measure the free room in the model.
- **Hotend tool:** its board is 46 x 44 mm behind the motor [repo: hotend-board]. The 150 W part alone is longer than the board. With its capacitors it adds about 100 g to a tool reckoned at 270 g, where the wrist may gain 60 g [repo: ADR-007, docs/mechanics.md]. It loses 9 to 12 W in a printed tool that may send 1 W into the tool plate. There is no metal to carry that off. **It does not fit.**
- A step-down of our own without isolation needs 35 to 50 cm² by TI's boards [helper 19], and would sit beside a sensor that reads 1.9 mV for a degree.

**Capacity on demand.** The owner is right: each tool sizes its own.

| Way | What sets the limit | Most at the tool, the arm untouched |
|---|---|---|
| A, P | 18 AWG pair, 10 A fuse, two pairs of pins, the source | 200 W; P 132 W by the drop rule |
| B, T48 | the same pair at 48 V; the 10 A main fuse | 350 W for a minute, about 270 W for good [tried, sum] |
| D | the cable along the tube and the supply | the arm sets none |

The same wrist wires and pins pass 1.7 times the watts at 48 V, at the same warmth as today [tried]. The form "the tool takes the joints' own pair" (two wires in all) fails: its fuse would be larger than the plug and the main fuse, wires reach 232 °C and more at worst, and nothing cuts the power before the contacts part [tried].

### 4.4 T48: the tool line is 48 V

**The gripper's motor for 48 V** [fetched 3, the maker's manual]:

| | 24 V kind (in the BOM) | 48 V kind, "DM-J4310-2EC V1.2 (48V)" |
|---|---|---|
| Runs on | 24 to 28 V, 28 at most | 24 to 48 V, 58 at most |
| Over-voltage trip, as recommended | 32 V or less | 60 V or less |
| Rated, phase and supply | 4.9 A, 3.1 A | 4.8 A, 1.6 A |
| Peak, phase and supply | 20 A, 16.5 A | 20 A, 12.8 A |
| Torque | 3.5 N·m, 12.5 at peak | the same |
| Speed with no load | 200 rpm | 450 rpm |
| Winding | 0.58 Ω, 320 µH | the same |

- **The gripper's design changes little.** The teeth's limit of 2.5 A is a phase current and stays. The jaws' speed must be capped by the driver's setting, as the motor could run twice as fast.
- **58 V is the weak point.** The braking module clamps at 54 V, the sum says under 57 V, the joints alarm at 60 V [repo: electrics.md]. The repo's rule is 100 V parts on this line. This motor has 1 to 4 V of room. The forearm's switch would have to open at about 57 V. A trip takes the motor out of drive. The springs then hold with 8 to 25 N a side in place of 40 [repo: docs/mechanics.md]. That may happen while the arm brakes hard.
- **"Hot-plugging is recommended to be avoided when the voltage exceeds 36V"** [fetched 3]. The mount cuts power first and starts softly, which meets that.
- **The motor as a generator:** the springs' 1.4 J go back through the switch into the 48 V line, where a standing load takes them. The bench question of today (the switch going off above 25.9 V) goes away. A real gain, a small one.
- **A hazard goes:** J6's 48 V plug fits the gripper motor's socket, "which 48 V kill" [repo: electrics.md].
- **The gripper's board** already has the 100 V block for its 5 V [repo: gripper-board].
- **The contacts:** pads are 2.2 mm apart [tried], enough. But the pad board's resettable fuse is a 48 V type [tried], the small pins are listed for 12 V [repo: electrics.md], and the bleed resistors would take 46 W for a moment and need 0.2 s to empty 1000 µF from 48 V, against 0.2 s allowed [sum]. From 50 V up, industry allows no live contact [helper 9]. All of it rests on the switch.
- **The hotend truly needs 24 V:** its driver stands 36 V, its capacitors 35 V, its fans are 24 V, and no 48 V fan of that size was found [repo: hotend-board; helper]. So it gets 24 V along its tube (D) or makes it (B, which does not fit).
- **A bought 24 V tool** no longer just screws on. It needs the 20 W module in its adapter.

What the arm then no longer carries: the converter, and with D for the hot tool every thick tool wire. The price of the 48 V motor was not looked up, as the shop's listing was not to be opened.

### 4.5 C: one converter at the flange

It is what Universal Robots and EYOU do, for 14 to 48 W. For 120 W it puts 68 to 114 g and 9 to 12 W at the wrist, where 60 g may be added and the lock's switch is allowed 85 °C [repo: ADR-007]. Right for a small tool supply, wrong for a heater.

### 4.6 D: the hot tool is fed along its filament tube

The hot tool hangs on a tube from the mast already, also in its holder [repo: ADR-007]. D adds two wires to that tube.

- **What the cable carries:** 24 V and return, 18 AWG, about 1.5 m. It loses about 0.4 V at 5 A and weighs 32 g, half of it on the tool [sum]. The tool's CAN stays on the small pins. The supply is the one of P, in the box, with the same fuse and stop contact. A second pair leaves the box for the mast.
- **How it is held:** in one sleeve with the tube. For the Rapido the record already recommends the motor's four wires that way [repo: ADR-007]. Printers stiffen the bundle with a spring steel strip and give it a set arc; "any entanglement will jostle the parked toolheads out of their dock" [helper 10].
- **A tool in its holder** stays fed. Its fan runs on. Today a tool may come off only under 50 °C, as the fan stops with the 24 V [repo: hotend-board]. With D it can be put down hot.
- **The arm's own supply** then feeds only the gripper and small tools: 50 W on 20 AWG passes with bores at 35, 35 and 18 % [tried]. The pins carry 2 A, not 8.
- **A stronger heater** costs the arm nothing.

Against:

- A hot tool works only on its line. It does so today.
- The cable pulls on the tool. That pull is not reckoned.
- A plug at the mast, a second way out of the box.
- The cable supply's return must be bonded once, and not on the arm. The tool's CAN wall on the forearm board allows that [repo: pad-board].

### 4.7 Which tools each way suits

| Use | A | P | B | T48 | C | D |
|---|---|---|---|---|---|---|
| Heater of 70 to 115 W | good | good to 90 W, Rapido only with the supply set up | bad: heat and weight | bad alone, good with D | bad | **best** |
| A stronger heater later | bad: 16 AWG, more pins | bad | bad | with D | bad | **best** |
| Gripper | good | good | fair: a module | good, with the 58 V watched | good | not its job |
| Tool with its own motor | fair, 160 W | fair, 100 W | good | **best**, 270 W | bad | fair, if it stays near the mast |
| Tool with no line to the bench | good | good | good | good | fair, 50 W | **cannot** |
| Tool carried far from the mast | good | good | good | good | fair | **bad** |
| Bought 24 V tool | good | good | needs a module | needs a module | good | - |

### 4.8 What keeps each way open for nothing, and what would be dear

| Way | Costs nothing today | Dear later |
|---|---|---|
| A | keep the forearm's four threads and the fuse's place on the forearm board | a forearm bar without them |
| P | an M20 gland; two spare terminals and 200 x 100 mm in the box; no new wire into J3 | a full J3; a box with no room |
| T48 | keep the switch's 100 V parts; a 60 V fuse on the pad board; bleed resistors sized for 48 V; a guard set by two resistors | 24 V parts creeping in behind the switch |
| D | a way for two wires up the mast; two pads on the hotend board for a cable | a mast with no way up |
| B, C | the pad board's free pads | nothing |

## 5. The boards: 48 V or 24 V?

**What 24 V would buy,** board by board:

| Board | 48 V parts today | On 24 V | Saved |
|---|---|---|---|
| T board, three alike | LM5164, 47 µH, 22 µF 100 V, two 2.2 µF 100 V, fuse 125 V | the control board's block: AP63205, 4.7 µH, 50 V parts | 79 mm² of 1,317 [tried]; about 4.6 USD; 2.3 mm of height [helper 20] |
| Forearm board | the same block; switch and fuses for 100 V | the block only. The wrist's fuses and the tool's switch stay 100 V | the same, once |
| Gripper's board | the same block | on the tool side already | nothing |
| Hotend's board | none: a true 24 V board | - | nothing |
| Lights, fans | 5 V from the T board [repo: t-board] | no change | nothing |

- **It cuts no layer and no side.** The T board is full because of its lugs, its plugs and the 48 V it branches and measures [repo: t-board]. That 48 V stays on the board whatever feeds its processor. So the board would carry two supplies.
- **The lower-rated block exists already,** on the control board [repo]. Nothing new would be drawn. But the rule "the same blocks on every board" would break [repo: ADR-001].
- **Which side of the wall:** all of it is the power side. No wall is crossed.

**Three ways to feed them:**

| | On the tool's pair | A small supply of their own from the box | 48 V, as today |
|---|---|---|---|
| Wires added in J1 to J3 | none beyond P's | two thin ones | none |
| Joints added | six: the unbroken pair is cut at three boards. The T board has no room for more lugs | six or more | none |
| What the boards see | 0.65 V steps ten times a second; a dip whenever a tool shorts | clean | 48 V that jumps, which they stand |
| A rubbed-through wire to the 48 V | all boards lost at once, or 100 V parts kept and nothing saved | the same | cannot happen |
| At a stop | die with the tool's 24 V | stay awake, can say the 48 V is gone | die with the 48 V |
| Load | about 0.6 A more on the pair, 0.13 V more drop [sum] | about 15 W | as today |

Does anything rely on the boards dying with the 48 V? Yes: the forearm board's memory of the tool's switch starts at "off" when its supply comes up [repo: forearm-board]. So after a stop the tool is off without firmware. A board that stays awake must do that itself.

**Recommendation: the boards stay on 48 V.** The saving is about 18 USD and 79 mm² a board. It costs joints in a pair that is otherwise unbroken, or two more wires, and one fault that takes every board. What would change it: a wish to have the boards awake after a stop. Then a small supply of their own, with the 100 V parts kept.

## 6. The recommendation

**How much:** 120 W while warming up, 100 W for good.
**Where:** in the power box, on 18 AWG to the forearm board.
**Which part:** Mean Well HRPG-200-24, with an 8.2 mΩ sense resistor and a 7.5 A fuse.

Why:

- It is the right size for the head that is drawn, with a third to spare.
- It takes 130 g and 4 to 10 W off the forearm, and 17 joints out of the tool's way.
- It takes the tool off the motors' line, the trunk and the main fuse.
- Its supply is the one D needs. So a hotter head later is a cable along the tube, and nothing on the arm changes.
- It leaves T48 open, as the forearm's switch keeps its 100 V parts.

**The condition:** the safety line leaves the arm, as the fewer-wires record leans to already [repo: ADR-011]. Then J1 to J3 hold two wires fewer than today, and J3 stands at 36 %. If it stays, J3 stands at 42 %, and at the 45 % limit with the cameras' screened cables. Then take the next best.

**Next best:** 120 W, made on the forearm by the QSB20048S24 (same holes) or the Mornsun 200 W (89 g). It costs the weight and heat named above and keeps the converter on the jumping line. It needs nothing in a bore or in the box.

**What would change it:**

- A Rapido through the mount: back to 200 W. Then P needs the 25.0 V setting and the HRPG-300-24, or the converter stays on the forearm at 300 W.
- A tool over 130 W with no line to the bench: T48, on the same pair.
- The bench shows thick wires in J1 or J3 wearing early: back to the forearm.
- Mostly printing, rarely gripping: D, and the arm's supply shrinks to 50 W.

Where I push back on the proposal: it is not "only two wires from the base to the tool". The joints still need their 48 V, so it is two wires more in three bores. And no arm maker found does it. Their reason is that a flange gives only 12 to 72 W, for which a converter at the flange is trivial. Here the load is 100 W and the converter weighs 114 g. So the common practice does not settle it; the numbers above do.

## 7. What only the bench tells

- How the 18 AWG pair wears in J1 and J3 beside the trunk.
- How high the 48 V line really jumps. T48 lives or dies by it.
- Whether a supply survives 48 V on its 24 V output.
- Spring pins at 48 V: none of the makers found gives a voltage.
- The pull of a cable along the tube on the nozzle's place.
- Whether 0.65 V steps on the tool's 24 V show in the hotend's readings.

## 8. What I found wrong or contradictory in the repo

1. **The reason against the base is given wrongly.** `docs/electrics.md` and `converter.md` say "two more thick wires through every bore". The first record gave two reasons, and the slip ring came first. "Every bore" is three bores today. And it was reckoned at 8 A.
2. **The drop rule says what is lost, not what the tool must see.** `arm/wiring.py` allows 5 % from the forearm. No page gives the tool a window in volts. The gripper motor (20 to 28 V), the switch's guard (27.5 V) and the hotend board define one. A supply set to 25 V passes the window and fails the rule.
3. **The 200 W and the head no longer match.** "What every tool keeps to" in `docs/electrics.md` says 200 and 160 W. They come from the Rapido. The head drawn is the Orbiter, about 90 W.
4. **The box's gland has no room left.** Twelve wires make about 7 mm in a gland that grips 4 to 8. Any added pair fails it [tried].
5. **The small spring pins are listed for 12 V** on a 24 V tool line. A fault that puts 24 V on a signal pin is counted as stood by the forearm board; the pin's own listing is not answered.
6. Still open from `converter.md`: 76 V by sum against the converter's 75 V, and "200 W" meaning two things.

## 9. Sources

Opened by me:

1. Universal Robots forum, "Electrical interfaces": https://forum.universal-robots.com/t/electrical-interfaces/25
2. Mean Well HRPG-200 and HRPG-300 datasheets, page 1 of each read as a picture: https://www.meanwell.com/Upload/PDF/HRPG-200/HRPG-200-SPEC.PDF and https://www.meanwell.com/Upload/PDF/HRPG-300/HRPG-300-SPEC.PDF
3. Damiao, DM-J4310-2EC V1.2 user manual V1.4, from the maker's folder https://github.com/dmBots/DM-J4310-2EC/tree/master/manual . I listed the folder and read the text copy the converter study had made in the scratch folder `research-converter`. The file size matches.

Opened by my helper agents only:

4. UR tool connector: https://universal-robots.com/products/ur-developer-suite/hardware-and-motion/electrical-interfaces-tool-connector
5. UR3 service manual: https://www.crossco.com/wp-content/uploads/2019/07/Universal-Robots-3-Service-Manual.pdf
6. Franka Production 3 manual: https://download.franka.de/documents/110010_Product%20Manual%20Franka%20Production%203_1.5_EN.pdf
7. xArm electrical interface: https://docs.xarm.ufactory.cc/4.robotic_electrical_interface.html
8. ATI DU3 module: https://www.ati-ia.com/app_content/Documents/9620-20-C-DU3.pdf
9. ATI SA10 module: https://www.ati-ia.com/app_content/Documents/9620-20-C-SA10.pdf . I fetched the file, but could not read its text.
10. StealthChanger umbilicals: https://sdylewski.github.io/StealthChanger/CableManagement/Umbilicals
11. Snapmaker forum: https://forum.snapmaker.com/t/kopf-wird-mehrfach-aufgenommen/42482
12. Bondtech INDX: https://bondtech.se/indx-by-bondtech
13. Bambu Lab forum on the H2C: https://forum.bambulab.com/t/h2c-is-on-the-way-here-s-how-it-all-started/191677
14. Duet forum, 48 V toolboard declined: https://forum.duet3d.com/post/326291
15. TE on contact arcs: https://www.te.com/en/products/relays-and-contactors/relays/intersection/contact-arc-phenomenon.html
16. OnRobot's tool datasheets (addresses in the helper's report, not kept here).
17. Datasheets of Mornsun, Cincon, Traco, RECOM and XP Power converters (as 16).
18. Mean Well datasheets of the RSP, HRP, HRPG, UHP, LRS, SDR and NDR families (as 16). The HRPG-200 and HRPG-300 I read myself, see 2.
19. TI's evaluation boards for LM5146 and PMP31431 (as 16).
20. LCSC part pages for prices and sizes (as 16).

From search summaries only: UR18g's second connector, Techman, Unitree Z1, gold's least arc current, 48 V heater cartridges, 48 V fans, the Rapido's 115 W.

**Not found:** the price of the 48 V motor; the motor's true maximum and what it does with returned energy; the HRPG-200-24's price; how full the 24 V supply in the box is today; the free room in the two tools' models, which I did not measure; the length of a pair from the box to the mast, which is not drawn.
