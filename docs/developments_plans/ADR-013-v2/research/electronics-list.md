# Electronics' list for v2, as it stood before the owner said what v2 is

- **Asked:** Which boards and cables have to change for v2, and which parts do they take?
- **Came out:** Three boards are laid out, the forearm board and the control board anew and a small clamp board; the converter's board goes. It takes parts and heat out of the arm, not wires. Where they differ, [the wiring of v2](../wiring.md) holds.
- **When:** 2026-12-28

Written 2026-12-28 by the electronics session, brought back 2026-12-29 as research for [the wiring of v2](../wiring.md). No check reads a figure in it.

**Where the two differ, the wiring page holds.** Decided since:

- **The safety line leaves the arm** ([ADR-013](../README.md)). Its 6 cables, 24 wires, 11 plugs and 44 crimps go, and the power box gets a second stop contactor.
- **The T boards are opened.** Below they still stand as they are, with ring lugs, and so do the control board's plugs. The counts of cables and wires below are those of that state.
- **The lights become one stiff board a side,** with the skin that is drawn again.
- **The hot tool takes two printheads,** the Orbiter 3.5 on the tool and the Rapido with its extruder away from it. Its supply is sized for the Rapido, not for the 90 W below.
- **The watch holds the two new outputs,** by software's word. The trial of the clamp needs the T board's highest amps, which its program can give, as it reads them every millisecond.
- **The hot tool has no power in its holder,** by software's word. So its fan does not run on there, and the rule that it comes off only under 50 °C stays.

- **Software asks for two things on the boards:** a voltage measured between the forearm board's two transistors, for which the converter's input falls free, and a value on one of the T board's three spare inputs, so that a program knows a v2 board.

**For the day the boards and cables are drawn,** found with the wiring page and too small for it:

- **CAN A ends at J3's T board,** no longer in J3's free socket: 120 Ω in the housing of the CAN plug towards J3's bore, on the two pins that line leaves empty there. So a joint that is unplugged does not take the line's end with it.
- **The six CAN reference wires,** if the meter asks for them, go through each joint's short cable to its board. No earth lug then has more than one wire crimped in it.
- **In and on changed over at a T board** harm nothing. At J1 the clamp's trial then fails, so that message names this cause.
- **Plugs, by kind and pins, for the whole arm.** GH 2 trigger, 3 one CAN line, 5 the tool's signals, 6 CAN in and on, 10 sensors with the mark and the resistor that tells the place, 11 a shell's lights and fan, 12 the watch's two outputs and the clamp's trial. 10, 11 and 12 are on no board today. The control board's triggers have 6 as well: changed over, no line answers and nothing breaks. Micro-Fit 6 is the plug behind J6. The joints' free 4-pin sockets keep their empty plugs.
- **XT30, the parts:** on the board XT30APW-M where the wires leave along it, XT30AW-M where they leave upwards, and XT30UW-F on the wire for all that is live; XT30UPB30-F on the board and XT30U-M on the wire for the tool's pair, which does not snap and gets a tie. Amass's sheets: [the lying one with a window](https://www.china-amass.net/uploads/XT30APW-M-SPEC.pdf), 20 A at 85 K, 100 matings, 120 °C; [the upright one with a window](https://datasheet.lcsc.com/datasheet/pdf/1ae9dea928b50851941573ac93dbd439.pdf?productCode=C19268026), 20 A, the same as on the joints; [the upright kind without one](https://atta.szlcsc.com/upload/public/pdf/source/20230412/7B5DFEF57C9EA5273853390C734B3AC5.pdf), 15 A at under 60 K, 1.2 to 3.5 kg to pull it off. That the nub snaps is read from the first one's drawing and the picture in EYOU's user manual, PDF page 41, not from a word of the maker.
- **XT30 with a CAN pair (2+2):** not taken. It saves no plug at J1 and J2, where three CAN lines pass, has pins only on the board side, and is the gripper motor's own.
- **Soldering an XT30:** a spare half plugged in keeps its pins straight, the sleeves wait 25 mm back, the board lies under a cloth, power off. One end of each section is soldered at the bench, the other behind the bore.
- **J6's plug** reaches 60 mm at most past its last tie, as v1 has it; its spare lies before that tie. The remake is done at the bench with the wrist.
- **The other plugs looked at:** WAGO picoMAX 5.0 ([sheet](https://static.rapidonline.com/pdf/57-0916_v1.pdf)): 16 A, latches, "mismating protection: no", 35.4 mm long; how thick a wire's skin may be is not said. Phoenix MSTB with flange ([sheet](https://mouser.com/datasheet/2/324/4/1777989-1443156.pdf)): 12 A, 25 matings, 20 mm wide.
- **How a loose CAN plug is found [sum, to be tried]:** alone on its line the control board repeats its message without end, so a meter for direct volts reads some tenths of a volt between the line's two pads up to the loose plug, and next to nothing behind it. The control board needs a command that calls on one line. A contact that opens only at times is not found so.
- **The four boards' outlines, holes and plugs** stand in [`boards.toml`](../boards.toml), as tried on the drawn arm with all plugs in: the boards and their parts stand in nothing but v1's wire hold in the forearm, which moves. Fingers reach every plug and hold its housing: a lying one over and under it, an upright one on its two long sides, so plugs may stand close side by side. Only J1's CAN at the base wants slim pliers (`BLD-PLIERS`, 3 mm at the tip), as a base camera's post stands before it. For that some thin plugs open upwards (JST's BM kind in place of SM, the same housing on the wire): mated 7.3 mm over the board by JST's catalogue ([page 29](https://www.farnell.com/datasheets/5438.pdf)), some 13 with the first of their wires (assumed).
- **For the layouts, from making:** the marked pads for the 48 V are used at each repair, so a probe has to reach them with all plugs in. A plug that got hot has heated the board's half too, and that half cannot be changed at the arm.
- **The 3.0 mm plugs** (cameras, behind J6) need a release tool of their own; the one on the parts list is for 4.2 mm.
- **The forearm board on 74 x 94 mm** is enough by area: its parts take about 36 of today's 105 cm², and some 57 are left with the notch. Small parts then go on both sides. A layout has to bear it out.
- **The hot tool's cable:** two of 18 AWG and the motor's four, about 66 g/m. Mechanical has run 66 and 80 in simulation, with 1.30 m of tube. Its 24 V plug is Amass's MR30, three pins, 15 A.
- **The feed for the safety sockets, if it is ever needed:** one small board a joint, XT30 in, GH 4 out, about 24 V from 48. What EYOU's input draws is in none of its papers. Its converter has to stand the 60 V of a hard stop.
- **The new skin,** from the wiring: the base's shell ends about 5 mm lower or leaves the shoulder's lower plugs free; flat faces of 150 x 15 mm on upper arm and forearm and 80 x 15 on shoulder and base for the light boards; the loom through J3 opens five pieces with 16 screws today, so holds and plugs belong under the same shell.
- **The touch probe's contact gets too little today.** The wire "tool present" is fed with 3.3 V over 9.4 kΩ: the contact sees 1.7 V open and carries 0.22 mA shut, and with the pad board's 47 kΩ below 2.75 V and 0.27 mA. A probe rated for 5 to 24 V and 20 mA at most wants more. As the forearm board is laid out anew, that wire is fed with 10 V: 8 V open and 0.9 mA shut [sum]. The measuring input then reads it through a divider.
- **The touch probe's plug:** Molex Micro-Fit 3.0, two pins, wire to wire, latching: 43025-0200 with sockets on the pad board's two wires, which have the 10 V, and the 43020 of two pins without ears on the probe's cable. It is the pair on the parts list for the fans (`PLG-FAN`), which v2 no longer needs there. About 9 x 7 x 30 mm with the first of its wires, as the fan's is drawn. Contacts for 26 to 30 AWG or for 20 to 24, by the probe's wires; each new probe gets its half once, at the bench. The hotend's heater has a two-pin one of another housing, on another tool. It passes the holder on all three feet, tried by mechanical in simulation. The pad board's two wires are cut for the tallest foot, 60 mm from the plate's slot to the plug, so that one tool plate takes any foot; what is over lies beside the foot. The pull is taken by the tie through the pad board's two holes on one side, by a tie at the foot on the other.
- **The joint's encoders** sit at the drive's end, behind the brake, magnetic or inductive: EYOU's user manual, figure 2-1, PDF page 34.
- **The mark's sensor:** TI [DRV5055A4](https://www.ti.com/lit/ds/symlink/drv5055.pdf) in the case with legs (LPG), 7.5 mV/mT at 3.3 V, good to 176 mT. Its sister A3, good to 88, was named here first: the magnet gives 84 to 123 mT in front of it, so it would stand at its end just where J2 and J3 rest, and look like a wire that is off. It senses 0.49 mm under its bevelled face, which looks to the magnet. It lies flat on the floor of a blind hole of 6.5 mm, legs bent back, with 1 mm of aluminium before it; that does not weaken a field that moves this slowly. From the magnet's face to the sensor's: 2.2 mm at J1, 2.7 at J2, 2.0 at J3. Only the edges count, 3.1 to 3.7° from the middle. [`marks.py`](../marks.py) has the sum and all it takes for granted: likely figures have the motor's field at one edge only, the worst ones against each other at both. The magnet is surely told from 4.9 to 5.4° off. The sweep that ends by itself, and the page's word that it sees the mark, are software's to build.
- **The clamp's resistor:** 6.8 Ω in the usual aluminium case for 50 W, holes 39.7 x 21.4 mm, 72.5 long with its tags ([Vishay RH50](https://www.vishay.com/docs/50013/rh.pdf)). It stands 250 W for 5 s, 1.25 kJ; a clamp stuck on puts 340 W into it. So its fuse has to open within some 4 s: a blade fuse of 3 A for 58 V direct does, and stands a stop.
- **Two other ways, weighed:** a thermal cut-off on the resistor's case comes too late, as the wire inside is hot long before the case. A second transistor in series, opened by the T board, would hang a clamp that works without any program on one. It is not needed, as the fuse does it.

**Taken as given,** the form the owner confirmed:

- no converter on the arm, and no new wire in a bore;
- 48 V at the tool mount, each tool making what it needs;
- a second clamp at the arm's foot;
- the hot tool's 24 V along its filament tube.

**Marks.** [tried] a run of the repo's own simulation with changed values, in scratch. [sum] arithmetic. [open] hung on a choice the owner had not made then; most are answered above.

## In short

- **Three boards are laid out:** the forearm board anew, the control board anew, and a small new one for the clamp. One goes: the converter's. The pad board gets four other parts on the same copper. The T board, the contact block, the gripper's, the hotend's and the light piece keep circuit and copper.
- **v2 takes parts and heat out of the arm, not wires.** The new ones lie in the base, at the bench and in the tools, none in a bore. Fewer wires in the arm come with the safety line, whose 24 go. The cables are counted again when they are written.

## Found while writing it

Six things the studies did not say, or that I had said wrongly.

1. **The forearm board needs a new layout, so the "short cable to the converter's plug" falls away.** The second transistor cannot be added without moving copper. Once copper moves, the 48 V go to the tool's switch by copper, and the converter's lugs, plug and fuse go.
2. **The converter's going takes a protection with it.** The transistor that saves the converter from a trunk with plus and minus changed over (Q1) sits in the converter's minus wire. Without it such a trunk is a short through the tool's diode (D7) and the switch's transistor (Q2). The new circuit needs that protection in front of the switch.
3. **The control board's first processor has no free pin.** The hot tool's contact and the clamp's trial are two outputs. The watch has seven free pins at its edges. Which processor holds them touches [ADR-003](../../ADR-003-who_controls_what/README.md), so it is the master coordinator's word, with software. I recommend the watch: it moves no joint, and a leader that hangs cannot then keep the heater fed.
4. **The clamp belongs behind the T board at J1, not before it as I wrote.** The T board measures the amps between its "in" screw and the others. A clamp before "in" would draw its trial current past the sensor. So it has a socket of its own on the base's board, behind the sensor: the trial is seen, and the clamp stays with the arm when the trunk's plug is pulled. Not J1's second socket: up to 8.3 A would pass through that joint's board, for which EYOU gives no figure.
5. **That trial is too short for today's program.** It lasts 5 ms, and the T board tells its amps ten times a second. It has to keep the highest reading in between. Software's.
6. **A forgotten solder bridge must no longer mean "power".** Today a pad board without a bridge reads 10 kΩ, the hotend, and gets the supply. With 48 V there, "as it comes" has to mean "none". 47 kΩ does that by circuit, see the pad board.

## Board by board

| Board | Circuit | Copper | What becomes of it |
|---|---|---|---|
| Converter's | goes | goes | with the converter, its heat pad and its seven soldered wires |
| Forearm | changed | new | next table |
| Control | two outputs more | new | below |
| Clamp | new | new | below |
| Pad | four values | as it is | below |
| Hotend's | as it is | a new plug | its 24 V come from the tube by a plug of their own; it loses one guard, below |
| Gripper's | as it is | as it is | its own supply takes 48 V already, its parts are for 100 V |
| T | as it is, but for the mark | as it is, but for the plugs | the base's loses one sensor and gets a fourth XT30, for the clamp; its place is empty on the other two. The mark's sensor comes to the free input AIN2 through 47 kΩ and 100 nF, with 47 kΩ from its wire up to 3.3 V: with any one of its three wires off it reads within 0.15 V of 0 or 3.3 V |
| Contact block | as it is | as it is | its power pins carry 48 V; they still part without power. Its wires, soldered at the bench, end in one plug behind J6 |
| Light piece | as it is | as it is | [open] |

### Forearm board

| | Today | v2 |
|---|---|---|
| Fed by | converter: two lugs out (J3, J6), a 6-pin plug back (J8), fuse F2 | the trunk, by copper. All four go |
| Second way to cut the tool's power | the converter's "may run" wire | two P-channel transistors back to back (Q1, Q9: WSF50P10 as the assembler stocks it, or SUD50P10-43L) in front of the switch's controller (U12). They obey the same signal: memory and window agree |
| Trunk changed over | Q1, in the converter's minus | the same two, as they stand back to back: no current flows |
| Too many volts: the switch opens | over 27.5 V: 47 kΩ and 4.7 kΩ | over 63 to 71 V: 100 kΩ and 3.9 kΩ |
| Too few volts | on above about 20 V: 47 kΩ and 7.15 kΩ | open below 31 to 34 V: 47 kΩ and 3.9 kΩ. A hard start leaves 47 |
| Current it holds | 5 mΩ: 9.6 to 12.4 A | 12 mΩ: 4.0 to 5.2 A. A tool takes 2.6 A at 120 W |
| Limit in watts, timer | 39 kΩ, 330 nF | 100 kΩ, 2 x 100 nF |
| Most a tool may have across its supply | 1000 µF | 100 µF. Until its 48 V have stood for 20 ms it draws no more than 1 A |
| Tool's fuse | 10 A | 5 A, as J5's and J6's, each with a pair of its own, so one kind on this board |
| Emptying the tool | two of 100 Ω, a resettable fuse for 60 V | two of 1 kΩ, no fuse: they stand the 48 V. Below 5 V within 0.16 s |
| "Tool present" and its window | 3.3 V | 10 V, from a reference (LM4040-10) fed by the 48 V. The comparators live on it too, so that the window says no without it |
| Measured volts, two dividers | 13 to 1, full at 43 V | 25 to 1, as the 48 V here and on the T boards |

- **These values are settled in simulation:** [`tool.py`](../../../../Hardware/boards/forearm-board/tool.py), parts at the bad ends. A tool starts from 46 to 60 V. A short is let go after 17 ms at 100 W at most, 1.4 times under what the transistor stands. Each part stuck one way and the other, 14 ways: 48 V stand on open contacts in none, unless the window is stuck and the program asks all the same.
- **The first switch sits in front of the controller on purpose.** After its supply comes, the controller waits some 90 to 280 ms before it begins [sum]. So the firmware's trial, "on" for 1 ms with no tool there, still brings no volts to the open contacts. Today the converter's slow start sees to that.
- **Gone from its page:** the cases "a short in the converter", "the converter gives too much", "the wire that lets the converter run"; steps 4 to 6 of the first try; the converter's part of "The 48 V on a wrong lug", whose count of 35 ways is made anew with two plus screws fewer.
- **"48 V on lugs, 24 V on plugs" holds no longer.** The tool's plug carries 48 V. `python arm/cables.py plugs` has to say whether it can do harm elsewhere.
- **Swapped while it was open,** from the [house list](../../ADR-011-fewer_wires/research/electronics-on-boards.md): LM2903 to LM2903B, AO3400A to AO3422, 8.2 kΩ to 4.7, 470 Ω to 330. The 10 Ω at the second switch's gate stay: a short has to be let go fast, and 47 Ω would not save a kind here.
- **Its plugs' pins,** which the T board and the cables have to match, stand on [its page](../../../../Hardware/boards/forearm-board/README.md#what-meets-it).
- **Its room:** the 30 mm of air below it was the converter's. How low it may sit is mechanical's, and has to be known before the layout, as pins and tall parts follow from it.

### Control board

- **Comes:** two isolated outputs, each a relay switched by light of the kind the board has already (K1). One closes the hot tool's contact in the power box, one tries the clamp.
- **Their plug:** the power box's has seven pins and only its fourth signal is free, an input. So the outputs need more pins or a plug of their own, with a number of pins that no other has.
- **That free input stays:** way C of [ADR-012](../../ADR-012-zeros/README.md) would use it [open].
- **Without a program both rest open:** the hot tool is without power, the clamp works by itself.
- **While it is open:** a row of named test pads, and the house list's swaps: AO3400A to AO3422, SS310 to SS510, 22 µF 50 V to 100 V, 2.2 kΩ to 1, the two capacitors of an odd size.
- **Simulated again:** `zeros.py`, as two more parts then bridge the gap between control and power; `watch.py`, if the watch gets the pins.

### Clamp, new

- **Its circuit is settled in simulation, with its fuse:** [`Hardware/boards/clamp`](../../../../Hardware/boards/clamp/README.md). On at 56.2 to 57.4 V, by itself. What follows was the way there.
- **It holds without the converter's capacitors too.** The hard stops were run again with 220 µF less on the line: the clamp alone keeps it at 56.5 V from the set limits and 56.6 V from the joints' rated speed, as before [tried].
- **Stuck on, it draws 7 A and turns 339 W into heat until its fuse opens** [sum]. The main fuse of 10 A does not see that. A slow fuse of 2 A, reckoned first, would take some 13 s, 4.3 kJ: too much for the resistor.
- **What sees it meanwhile:** J1's T board, 7 A with the arm at rest. Without that board the clamp cannot be tried, so the arm starts only by hand, weak. Software's to take up.
- **A blown fuse shows at the next trial,** before each start. The module in the box is tried once only, on the bench.
- **The rule in `docs/safety.md` stays true:** above 55 V in a stop, the box's module does not work. The clamp begins above that, so it does not hide a dead module.
- **Room:** the board of 45 x 40 mm beside the T board, the resistor of 50 x 30 x 16 where the T board stood, on metal. Both by mechanical's measure.

### Pad board

| | Today | v2 |
|---|---|---|
| No bridge | 10 kΩ: the hotend, gets power | 47 kΩ: no power, by circuit |
| Bridge A | 4.7 kΩ (8.87 beside the 10) | 4.7 kΩ (5.23 beside the 47) |
| Bridge B | 2.2 kΩ (2.87 beside the 10) | 2.2 kΩ (2.32 beside the 47) |
| Fuse behind "+.2A" | 0.2 A for 48 V | the same amps for 100 V, if one fits the pads |

- **47 kΩ reads 2.69 to 2.86 V with all parts at their worst.** The window ends at 2.62 V at most, and "ring not shut" begins at 2.99. So it is told from both [sum].
- **The hot tool's pad board stays without a bridge:** known, no power through the mount. "+", "-" and "+.2A" stay empty.
- **The part between the CAN line's zero and "-" becomes 1 kΩ, with 10 nF across it, on every tool,** in place of 0 Ω that had to come off for a tool with its own supply. So nothing has to be remembered. If the hot tool's own return breaks, 24 mA seek that way, 0.6 W: its size is chosen for that.
- **The touch probe** reads 2.2 kΩ at rest as today, and 47 while it touches. Its table of an ageing contact is made anew.

### Hotend's board

- **Two plugs in place of one:** the tube's 24 V by the MR30, CAN and its zero from the mount by a GH of 3. Both zeros meet on this board.
- **Lost: "the forearm board can take the 24 V away",** one of its three guards against a heater that stays on. In its place comes the contact in the box. `heater.py` and the page's list say so.
- **In its holder the hot tool still has its 24 V** while the watch permits them, but no CAN: its own board alone keeps the heater off there. The rule that it comes off only under 50 °C stays.

### Gripper

- **Comes:** a converter of its own, Traco THN 30-4815WI, 30 W, between pad board and motor, and a limiting diode on its 24 V side for the springs' 1.4 J. Its place in the gripper is mechanical's. Whether it sits on a board of ours follows from that place.
- **To be answered first:** the motor's own capacitors. The converter starts 375 µF at most.
- **Judged again:** "a blocked jaw without its limit". Today the forearm's switch lets go at 9.6 to 12.4 A. In v2 the converter limits from 45 W and the switch sees nothing.

## Cable by cable

Names as in `arm/cables.toml`.

| Cable | v2 |
|---|---|
| "48 V, to the converter" and "24 V, from the converter" | go: 2 cables, 7 wires |
| "24 V, to the tool" | cut anew, 20 AWG behind 5 A, and carries 48 V; gets a new name; ends in the plug behind J6 |
| "sensors, base" | two of its four wires go, those of the sensor in the air |
| the trunk (4) | as they lie, 16 AWG, with an XT30 at each end in place of lugs |
| "48 V, J5 to J6" | goes; J6 gets a pair of its own from the forearm board, 20 AWG, as J5 |
| New: clamp's 48 V | the base's T board to the clamp, 2 wires, an XT30 at the T board, soldered at the clamp |
| Clamp's resistor | stands apart on the base plate, at +x of the posts; 2 wires soldered at both ends, so board and resistor come out together |
| New: clamp's trial | control board to the clamp, 2 thin wires, on the base plate |
| New: hot tool's contact | control board to the power box, 2 thin wires, in the woven sleeve |
| New: hot tool's 24 V, to the mast | power box to a plug at the mast, 2 wires |
| New: hot tool's 24 V, along the tube | from that plug to the hotend's board, 2 wires, in one sleeve with the tube |
| "hotend board's cable" | three thin wires in place of six: CAN and its zero |
| "gripper motor's cable" | parts in three: 48 V to the converter, 24 V on to the motor, CAN |
| "gripper board's cable" | as it is, with 48 V on it |
| "safety line, ..." (6) and "bench lead, safety line" | [open] |
| lights' cables (16) | eight: in each part of the arm one from the board there to the first light board, its four wires in the shell's plug, and one on to the second |

**The tool's pair keeps blue and white.** Red and black mean the joints' 48 V, which are always live, and J6's pair runs beside it. Blue then means "the tool's supply, switched", at the mount and along the tube. The line in `docs/electrics.md` that says "24 V blue" changes with it.

**In `arm/wiring.toml`:**

- **Go:** the line "converter's feed", the fuse "converter".
- **New values:** the line "24 V tool", by 2.5 A steady and 2.8 at most in place of 6.7 and 8.3; the fuse "tool", 5 A at 48 V, its switch at 4.6; the trunk's amps, as the tool may take 120 W and no longer 200.
- **Come:** lines for the clamp and for the hot tool; a fuse for each; a figure for the MR30.
- **Where returns meet:** at the forearm board the tool's return is the 48 V return now, no longer a second one joined to it. In the power box the hot tool's return joins the others, and nowhere on the arm.

## Checks and simulations that change with it

| What | Why |
|---|---|
| `Hardware/boards/forearm-board/tool.py` | no converter behind the switch, a second transistor, all values, "tool present" with 47 kΩ |
| `Hardware/boards/hotend-board/heater.py` | the third guard is another one |
| `Hardware/boards/control/zeros.py`, perhaps `watch.py` | above |
| a new one in the clamp's folder | on and off, its trial, stuck on, a stop's 43 J |
| `Hardware/boards/first_try.py`, `plugs.py`, `drawing/small_pages.py` | the converter's board goes, the clamp's comes; the base's sensor is named in `plugs.py` |
| `Hardware/cables/lay.py`, `holds.py`, `spare.toml` | the converter is named in `lay.py` and in `spare.toml`, the tool's pair in `holds.py`. Then laid, drawn and checked anew |
| `Hardware/cables/check.py`, a line more | the ring with the stripe on the green earth wire behind J4 and J6 has to turn by at least 0.222 of the joint's turn, so that a whole turn shows. As laid: 0.23 and 0.33. J6's tie, 30 mm behind the joint, comes no nearer. Software's sum |
| `arm/wiring.py` | asks for the line "24 V tool" by name, and for the safety line [open] |
| `arm/cables.toml`, what a wire carries, and `python arm/cables.py plugs` | 48 V on the plugs of the tool, of the gripper's board and of the pad board: which socket would they harm? The gripper board's plug has the 4 pins of a joint's safety plug |
| `sim/supply.py` | the second clamp in the hard stops; the converter's 220 µF leave the sum of how long the arm runs on after a stop. Mechanical's |
| `sim/heat.py` | the converter's 4 and 10 W leave the forearm. Mechanical's |
| `sim/stop.py` | the hot tool's contact; the safety line [open]. Software's |
| `sim/own_boards.py`, `boards_check.py`, `tool_check.py` | the converter's 0.55 s, wrong lugs with two plus fewer, which tool gets which supply. Software's |
| `Firmware/pins.toml` | the two dividers, 13 to 25; the control board's new pins. Software's |
| `arm/buses.toml` | `[tool_power]`: from when on the tool "has it", how long it may take; each tool's resistor; a tool that is fed along its tube; the words for amps that do not rise. Software's |

**The base's sensor and the firmware:** a board that misses a sensor lets its fan run and goes without that sensor. The base has no fan, so nothing has to change for it.

## Pages, parts list, power box

- **Pages:** `docs/electrics.md` ("Tool power", "Converter", the colours, the sockets by the contact block, what each contact carries, the change of a tool, "What every tool keeps to", the boards' tables); `docs/safety.md` (what lifts the line, the tool's supply going off by itself, a tool that stays hot in its holder); ADR-001; each changed board's page.
- **`BOM.csv`, go:** `PWR-CONVERTER`, `PWR-PAD`, `BRD-CONVERTER`, `WIR-24-BLUE`, `PLG-POWER-6`, the converter's four screws. **Fewer:** `PLG-POWER-PIN` 9 to 4, `PWR-FUSE-10A` 2 to 1, `SEN-NTC` 8 to 7. **Come:** the clamp's board, resistor and fuse; the gripper's converter and diode; the hot tool's supply, fuse, contact, cable and the plug at the mast. **As it is:** `BRD-FUSE-7A5`, two, now for the wrist and the tool.
- **`arm/ready.toml`:** the converter and its board go, the clamp comes.
- **The power box is the owner's own.** v2 asks of it: a 24 V supply for the hot tool, of the kind that holds its current in a short; its fuse; a contact that opens with the stop and when the control board says so; that supply's return joined there; four terminals more, two for the hot tool's pair and two for the contact; an M20 gland.

## What was open then

| Choice | Now |
|---|---|
| Safety line | goes, above |
| Lights | one stiff board a side, above |
| The base's air sensor | goes when ADR-011 is closed |
| Setting the zeros | with the owner. A touch post would take one wire from the power box and one to the control board's fourth input, which this list keeps free |

What the bench decides stands in ADR-011: the six CAN reference wires, the plug pairs behind the base, the glue on the lights' plugs. None of them touches a board.

## The order it can go in

1. **From the others first:** the height under the forearm board, the gripper converter's place (mechanical); the motor's capacitors (its maker, or a meter).
2. **Values before copper:** `tool.py`, the clamp's simulation, `zeros.py`, `sim/supply.py`.
3. **Circuits and layouts:** clamp, forearm, control. The pad board's four parts.
4. **Wires and cables:** `arm/wiring.toml`, `arm/cables.toml`, then laid anew.
5. **Then what follows:** first tries, pages, parts list. Firmware can begin once 2 is done.

## Not checked

- Whether a small resettable fuse of 0.2 A for 100 V exists for the pad board's place.
