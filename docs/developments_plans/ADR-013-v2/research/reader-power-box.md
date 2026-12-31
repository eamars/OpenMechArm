# v2's power box, read by somebody who did not draw it

- **Asked:** Does the button still stop everything if one part or one wire of v2's power box fails?
- **Came out:** The arm, yes: in every single fault tried the 48 V goes off. The hot tool, no: some single wire faults leave its 24 V on for a while. Weighed since, and left so: H1 and H2 in the [DFMEA](../../../dfmea.md).
- **When:** 2026-12-29

**Read:** `docs/electrics.md`, "The power box" and "What its terminals have to show" (lines 47 to 121); `docs/pictures/power-box.svg` as text, wire by wire; `docs/safety.md`; the box's lines in `BOM.csv`; `Hardware/boards/control/README.md`; `Hardware/boards/hotend-board/README.md`; `docs/developments_plans/ADR-013-v2/wiring.md`, lines 85 to 89. Commits 823b154 and 5699338, the pages as they stand at a32e0c0 (unchanged at 0b8c7b8). Line numbers are of that state.

**Makers' sheets:** Omron's instruction sheet for the G9SE, fetched from Omron's own site (`assets.omron.eu/downloads/latest/manual/en/4022078_g9se-201_g9se-221-t_instruction_sheet_en.pdf`), its wiring figures looked at as pictures. Mean Well's NDR-240 and HDR-30 and Finder's 46 series: the author's copies of the makers' own files, in `out/electronics/v2/box/sheets/`. Littelfuse's site refused to be read; I have its fuse table only from a search result. Schneider's figures for direct current I did not find.

**Nothing in the repository was changed.**

## In three lines

- **The arm's stop holds.** With any one part stuck or any one wire open or touching its neighbour, earth, 48 V or 24 V, the button still takes the 48 V off, by the drawing.
- **The hot tool's part does not hold as written.** Several single wire faults leave it lit through a stop, one for good; and one sleeve now holds two supplies beside thin wires that nothing protects.
- **The terminal table does not prove the one thing the second contactor lives by:** that a reset is refused while a contactor is in.

## What can hurt a person or the arm

**1. K4 can hold itself in.**
- Where: the drawing, K4's coil on terminal "2"; `electrics.md` line 85, one sleeve for all twelve wires.
- If the wire that comes back from the control board to K4's coil touches "hot tool, plus", K4 feeds its own coil through its own contact: 24.7 V, and the coil is good for 26.4 V (Finder's sheet).
- From then on neither the button nor the watch takes the hot tool's 24 V away. Only the main switch does.
- The diode does not help: it sits before the control board, not between the coil and the outside.
- What still holds: the tool's own two switches, and no heat when nobody on CAN has said for 1 s how hot it should be (`hotend-board/README.md`, line 68). The trial before the next start with a hot tool on finds it, but cannot let K4 go.
- The same family, milder:
  - 48 V on that wire: K4 stays in until the 48 V has fallen to between 9.6 and 2.4 V (Finder: holds down to 0.4, lets go by 0.1 of 24 V). That is up to about two seconds after the button (0.5 s, then 470 Ω on 1100 µF). The control board's page knows the touch (line 34) but says "without the watch", not "through a stop". The coil then has 48 V where 26.4 V is its most.
  - 48 V on the wire that goes out to the control board (pin 1): nothing notices it at all. The trial passes, as the watch's contact still drops K4; the coil runs at 48 V whenever the watch permits.
  - "48 V is there" on K4's coil wire: lit for about a second and a half into a stop.
- So "The hot tool goes dark at once in every stop" (`electrics.md`, line 75) is true of a whole box. It is not true with any of these touches, with K4 welded, with the wire bridge left on its two terminals, or with K4's test button locked (17).

**2. 48 V and the hot tool's 24 V lie in one sleeve, and a touch between the two plus wires goes past everything the box has for the hot tool.**
- Where: `electrics.md` line 85. v1 had no second supply in that sleeve.
- K4, the watch and the 7.5 A fuse are all on the box's side of the touch. Behind it there is only the 10 A fuse, which lets 13.5 A through for half an hour (line 20).
- The Rapido's heater has about 4 Ω: at 48 V that is 12 A and 570 W, where it is made for 143 W, if its switch stays shut.
- On the board's 24 V net hang two capacitors for 35 V and the motor's driver (`out/electronics/v2/hotend-board.net`, which may be the netlist from before the plug was changed). No page says what the board does at 48 V, or that it says so on CAN.
- The NDR-240 shuts its output down above 29 to 33 V and stays off until it is powered anew (its sheet). That does not take the 48 V off its own terminals.
- The button does end it, as it takes the 48 V away.

**3. The signals' return is thin and has no fuse, beside two plus wires that give 10 to 20 A for minutes.**
- Where: `arm/wiring.toml`, lines 346 to 352: 28 AWG, two of the five wires are the return. In the drawing it is joined straight to the one 0 V point. Its plug's pins are listed at 1 A (line 155).
- If the hot tool's plus rubs through onto it, the short runs through the thin wire. The supply then holds 10.2 to 13 A, on purpose, until the 7.5 A fuse goes: up to ten minutes.
- By the same sum as `arm/wiring.py` the thin wire stands about 3 A (114 °C by itself). At 10.2 A it takes 20 W a metre while cold and has no steady temperature short of melting. Even if its heat were spread over the whole bundle: 150 °C at 10.2 A and over 300 °C at 13 A. The sleeve is good for 125 °C (`arm/wiring.toml`, line 59).
- The 48 V does the same: 13.5 A for half an hour, or 16.5 to 19.6 A, at which the wire melts through like a fuse (about 16 A for this copper in free air, by Preece's rule).
- The 48 V half of this is v1's. The hot tool's supply makes it worse: it holds, by design, just under what would melt the wire open.
- The control board's "What it must stand" has no line for its zero wire touching a plus.

**4. No line of the terminal table tries a reset with a contactor held in.**
- Where: `electrics.md`, lines 87 to 121; the claim it should prove is in line 68 and in `safety.md`, line 51.
- All that K3 adds is that a stuck contactor is found at the next reset. That rests on three contacts in the reset wire: in the drawing the reset button, K1, K3 and K2 lie in a row between T31 and T32.
- With K3's contact left out of that wire, or bridged, every line of the table passes. Then the first contactor that welds stays unnoticed until the second one does.
- The table already pushes K1 and K3 in by hand, with the power off, for another line.

## Figures

**5. "Its contact stands 80 A for 5 ms: the tool's board takes 60 to 100 A"** (`electrics.md` line 63, `BOM.csv` PWR-RELAY-TOOL).
- The 80 A are Finder's: "With the AgSnO2 material the maximum peak current is 80 A - 5 ms on normally open contact."
- The page's own upper figure, 100 A, is above it. The sheet gives nothing for more than 80 A, however short.
- My rough sum gives 60 to 90 A: about 220 µF on the board's 24 V net, the pair's 0.135 Ω and what the relay, fuse and capacitors add.
- Each start with a hot tool on closes it three times, as the trial lets it go twice (`control/README.md`, line 139).
- The 80 A hold for the normally open contact only. It is drawn so; the page does not say so.

**6. "ten minutes at worst"** (line 62) holds by a hair, and for one maker's fuse.
- The supply limits at 105 to 130 % of 240 W (its sheet): 10.2 to 13 A at 24.7 V.
- 135 % of 7.5 A is 10.13 A. Littelfuse's table for its MINI fuse gives 600 s at most at 135 %, and no upper time below that: 100 hours at least at 110 %.
- So 0.1 to 0.4 A lie between "ten minutes" and "no figure at all".
- The parts list names no maker for this fuse ("a common car fuse will do"), and the repo's own sum counts half an hour at 135 % for a blade fuse (`arm/wiring.py`, line 203).
- What saves the sentence: the wires stand the supply's limit for good (7). It should rest on that and not on the fuse.

**7. What gets how hot in such a short.** By the same sum as `arm/wiring.py`, with its assumed cooling, the pair of 18 AWG by itself:

| Current | Where | Temperature |
|---|---|---|
| 7.3 A, a minute of heating | room at 25 °C | under 50 °C |
| 10.2 A, for as long as it lasts | room at 25 °C | 77 °C, reached in about three minutes |
| 13 A, until the fuse goes after half a minute to three quarters | room at 25 °C | under 90 °C |
| 10.2 A | under a cover at 60 °C, as the list assumes for the arm | 119 °C |
| 10.2 A | in the sleeve, beside a trunk at 7.5 A, room at 25 °C | 57 °C |

- Silicone takes 180 to 200 °C; the list takes 95 °C for printed clamps. So the wires and their clamps stand it in the open, where the pair runs.
- MR30 (15 A), K4 (16 A) and the fuse holder are above the 13 A.
- **What does not stand it is the tool's board.** Its own page says that with the pair changed over "the box would kill that diode within seconds, and then perhaps the heater's switch" (`hotend-board/README.md`, line 150). For a short on the board itself, its copper carries 10 to 13 A for up to ten minutes, and no page has a figure.
- And the thin wires in the same sleeve, see 3.

**8. Breaking 7 A at 24 V:** right. Finder gives 12 A at 24 V for this relay on a resistive load. Only a stop in the middle of a short asks more: up to 13 A at 24.7 V.

**9. "as its wires lose 0.9"** (line 62) is for the Rapido's 6 A. At the 7.3 A named in the same line they lose 1.0 to 1.1 V. Harmless.

**10. Checked against the sheets and right:**
- NDR-240-24: 10 A, to be set between 24 and 28 V, holds its current in a short.
- HDR-30-24: 1.5 A. The loads sum to 0.69 A (two contactors 0.45, the safety relay 0.17 at most, K2, lamp, K4 and signals the rest).
- Finder 46.61.9.024.4040 exists as a combination; coil 1200 Ω, 20 mA; socket 97.01; module 99.02.3.000.00 is the diode, plus on A1.
- G9SE: the reset is wired as Omron draws its manual reset: button and contacts between T31 and T32, T33 on the 24 V plus. 0.5 s is one of the T05's steps, 10 % more or less. Its contacts want 4 mA at least; the signals take 4.3.
- Twelve wires, eleven terminals, about 8 mm, M20.

## Words

**11. "In its holder the tool has no power"** (`electrics.md` line 23, `wiring.md` line 85): no part does that.
- By the control board's page the watch permits the hot tool's 24 V "as it opens the gates" (line 138), whatever tool is on the arm. The pair stays plugged, along the tube.
- So a hot tool in its holder has its 24 V while the arm works with another tool. Its heater stays off by its own board alone, as it has no CAN there.
- It matters because of `safety.md`, line 18: powder and a hot hotend.
- Either the watch keeps the contact open unless the hot tool is on, and its page says so, or the sentence goes.

**12. "a diode there keeps 48 V out of the 24 V supply"** (line 74) is true of K4's wire only.
- The three signal wires have no diode. 48 V on one of them reaches the stop circuit's 24 V through the closed contact until the 0.25 A fuse opens; through "48 V is there" even after the button, as that contact does not open with it.
- So for the signals it is the fuse that keeps the 48 V out, and no page says so. The button works either way: K1's and K3's coils are behind contacts that open whatever their plus is.
- `BOM.csv`, PWR-FUSE-0A25, still says "before the computer's three signals". K4's coil hangs behind it too.
- Not shown either: that the stop circuit stays up while that fuse blows, as when K4's wire touches earth. The HDR-30 goes into hiccup below half its voltage (its sheet). By my rough sum a quick fuse of 0.25 A goes in under a millisecond, fed by the supply's own capacitor, and the relay rides through; a slow one in that holder would drop the relay, and with it the arm, without braking. So "quick (F)" in the parts list carries weight, and the page should say why.

**13. "Any one part may fail, and the button still stops the arm"** (line 68) is true of the arm. The hot tool, two lines on, is cut by one contact that is not forced and not in the reset wire. Omron's sheet: "it is mandatory to use G9SE only together with contactors or relays with forcibly guided contacts", and "Use two Safety outputs". The control board's trial stands in for that. The page should say that the hot tool's cut is single and tried by firmware.

**14. The two 24 V supplies changed over** are found by the table only through 0.2 V in one column and 0.2 to 0.6 V in another (24.7 against 24.0 V).
- That works only if the hot tool's supply was set to 24.7 V before, and the other left as it came.
- Who sets "the hot tool's 24 V" by what its terminal reads sets the wrong supply, and every line passes.
- Then the stop circuit hangs on 10 to 13 A with no fuse before the coils. The drawing counts on the HDR-30's 1.5 A there; Omron asks for a fuse of 8 A at most before each contact.
- The hot tool would never heat, which is how it would be found.

**15. A miswired K3: what the table finds and what not.**

| Mistake | Found |
|---|---|
| K3 beside K1 and not behind it | yes, the line with both pushed in |
| K3's contacts bridged | yes, the same line |
| K3's coil dead | yes, the 48 V never come |
| K3's "has let go" contact missing from the reset wire | no, see 4 |
| K3's coil on K1's contact | no; little is lost |
| K3's coil on a quick contact | no: the meter "cannot time the half second". The 48 V would go with the button, with no braking under power |
| K4's coil on a delayed contact | no; the hot tool goes half a second late |
| K3's "has closed" contact missing from K2's wire | no; a spark at most |

**16. The safety relay has two switches for its half second,** one in front and one at the back. Omron: both to the same value, set with the power off; different values are "detected as a fault". The page and the drawing say only "set to 0.5 s".

**17. K4 as listed has a test button.** The 4 before the last 0 is "lockable test button + mechanical indicator" (Finder's ordering code). Pushed, it closes the contact. With its plastic pip cut off, pushed and turned, it stays closed, and K4 is as good as welded. The page could say that the pip stays on; the same sheet lists the relay with the indicator alone (a 2 in that place).

## The five questions, in short

1. **Single faults.** Tried: K1 or K3 welded, or its coil held by a stray 24 V inside the box; K2 stuck; one contact of the button or the grip bridged; the stop circuit's supply dead or shorted; each of the eleven outside wires open, on earth, on 48 V, on the hot tool's 24 V and on each neighbour. The button takes the 48 V off in every one. "No wire that leaves the box is joined to the coils of K1, K2 or K3" is true in the drawing: K1 hangs on 37-38; K3, K2 and the lamp on 47-48; every outside wire on 13-14, 23-24 or the diode module's contact, behind the 0.25 A fuse; K4 on 23-24 behind its diode. The hot tool does not go dark in the cases of finding 1.
2. **The hot tool's feed:** findings 5 to 9.
3. **What is reset by what.**
   - The hot tool's 24 V come back only with a person's reset, and only if the watch still permits them. Heat comes back only with a new order on CAN (`hotend-board/README.md`, line 68).
   - The arm cannot start with K3 welded, by the drawing. The table does not prove that it was built so (4).
   - A welded K4 is found before a start with a hot tool on, if the firmware does what `control/README.md`, line 139, says. The same trial finds the bridge left on, the two wires of the contact touching, the control board's own relay shorted and the test button locked. It does not find 48 V on the wire that goes out. Without a hot tool on the arm nothing looks.
4. **The terminal table:** every line follows from the circuit; I found none that is wrong. ("Some hundred Ω" with one contactor in is 940 Ω at most, through both emptying resistors.) What it does not find: 4, 14, 15.
5. **Figures against the sheets:** 5, 6, 9, 10.

## Not checked

- "Each breaks 20 A at 48 V with one of its three contacts": v1's sentence; Schneider's table for direct current was not found on its site.
- Littelfuse's sheet itself.
- The UPS sum ("some 500 W and 600 VA"), and the sheets of the 48 V supply, the diode module, the UPS and the braking module, which are v1's.
- The hot tool board's circuit beyond its netlist; the figures of the control board's light-switched relay.
- `sim/stop.py`, as it is known not to have v2's box yet.
