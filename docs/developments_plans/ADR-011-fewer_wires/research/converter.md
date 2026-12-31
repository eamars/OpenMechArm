# Is the arm's 48 to 24 V converter larger than it has to be?

- **Asked:** Is the 300 W converter from 48 to 24 V on the forearm larger than it has to be?
- **Came out:** Yes, as no tool takes more than 143 W. But the 150, 200 and 300 W parts are the same box, so a smaller one saves 1.4 W of heat and 20 to 55 US dollars. v2 has [no converter on the arm](../README.md).
- **When:** 2026-12-28

Research for the third part of the study "Fewer wires through the arm" (`docs/todo.md`), 2026-12-28. Nothing in the design was changed.

**Marks.** [repo] read in the repo. [sheet] read in a maker's datasheet I fetched. [search] from a search result's summary, page not opened. [sum] my own sum. [guess] an estimate with nothing behind it. [general] general knowledge, not checked.

## The question

The owner (2026-12-26): the 300 W converter could perhaps be halved, to 150 to 200 W. The owner also wants power, wires and room over-engineered rather than under (2026-12-22). So: what does halving save, what does it risk, and is 300 W margin or waste?

**Short answer.** The owner is right about the load: no tool on record takes more than 143 W. But the 150, 200 and 300 W converters of this family are the same box with the same weight. Halving the rating saves about 1.4 W of heat and 20 to 55 US dollars, and nothing else. Wires, fuses and contacts are sized by the tool's 200 W allowance, not by the converter.

## What hangs on the converter

**Only the tool.** The fans in the skin, the lights and the arm's boards run from each board's own 48 to 5 V part; the cameras from the Jetson. [repo: `docs/electrics.md`, ADR-001, forearm board's page]

**One tool at a time.** A tool in its holder has no power, so heater and gripper motor never add up. [repo: `docs/tool-change.md`]

| Load | For good | At most | How long | Source |
|---|---|---|---|---|
| Heater, Rapido HF (the ceiling) | 30 to 50 W mean in a print, as full pulses of 4.8 to 5.2 A, ten a second or slower | 115 W ± 8 %: 124 W, 5.2 A | all of a heat-up, about a minute | [repo: ADR-007, hotend board's page]; [search]: a shop gives under 51 s to 280 °C for a sister model. The mean is a [guess] |
| Heater, Orbiter v3.5 (the first head) | less | 72 W, 3.0 A | the same | [repo: ADR-007]; the maker's page I fetched does not state it |
| Extruder's motor | 2 W | 5 W | while it feeds | [sum], coil resistance a [guess] |
| Heatsink's fan | 1.6 W | 1.6 W | always | [repo: "a fan of 65 mA"] |
| Cooling fan | 2.4 W | 4.8 W | in a print | [guess], none is chosen |
| Hotend's board | 1 W | 1.5 W | always | [guess] |
| **Hotend tool, all at once** | 40 to 80 W | **137 W by these items; 143 W by the repo's first sum** | a minute at each heat-up | [sum]; [repo: git history, below]. `sim/heat.py` assumes 60 to 80 W |
| Gripper's board | 1 W | 1 W | always | [repo: pad board's page] |
| Gripper's motor, as the gripper is designed | 4 to 13 W holding 40 to 50 N | 5 W more while the jaws move | seconds | [sum] from the maker's 0.58 Ω and 3.5 N·m at 4.9 A [sheet] |
| Gripper's motor, as its maker allows | 3.1 A: 74 W | **16.5 A: 396 W** | while nothing limits it | [sheet: Damiao, V1.2] |
| Touch probe | 0 | 0 | | gets no 24 V [repo] |
| The converter itself, idle | 3.8 W | | whenever a tool has its 24 V | [sheet: 80 mA at 48 V] |

Not found: how a heater's resistance changes from cold to hot.

## The sums

| Case | Watts | Of 300 W | Of 200 W | Of 150 W |
|---|---|---|---|---|
| Gripper at work | under 20 | 7 % | 10 % | 13 % |
| Printing, mean | 40 to 80 | 13 to 27 % | 20 to 40 % | 27 to 53 % |
| Orbiter heating up | about 90 | 30 % | 45 % | 60 % |
| **Rapido heating up: the worst that can really happen** | **143** | **48 %** | **72 %** | **95 %** |
| The tool allowance, for good | 160 | 53 % | 80 % | 107 % |
| The tool allowance, warming up | 200 | 67 % | 100 % | 133 % |

**What the 300 W were sized for.** Today's pages no longer say. The first commit does (`git show 89a6a07:docs/010-electrical-and-tool-interface.md`) [repo]:

- A tool may take 200 W, by the owner: the 115 W hotend with room for a stronger one.
- Wires, plug and fuse: 160 W for good, 200 W while warming up.
- The converter: 300 W, "runs at half its rating today", which leaves a heater of about 170 W for later.
- The 300 W part has "the same size and screw pattern as the 150 W one planned before".

So the step from 150 to 300 W was taken because it cost no room.

## What a smaller converter saves

### The same family, 150 or 200 W

From XP Power's own sheets [sheet]; prices from distributors' pages [search], undated, nobody asked.

| | QSB15048S24 | QSB20048S24 | QSB30048S24 (today) |
|---|---|---|---|
| Output | 6.5 A | 8.3 A | 12.5 A; 14.6 A for 3 s |
| Size, pins, holes | 57.9 x 61.0 x 12.7 mm | the same | the same |
| Weight | 114 g | 114 g | 114 g |
| Loss when idle | 2.4 W | 2.9 W | 3.8 W |
| Efficiency at full load | 90 % | 88 % | 91 % |
| Its own current limit | 7.2 to 9.1 A | 9.1 to 12.5 A | 15.0 to 17.5 A |
| Life by its maker (MTBF, 25 °C) | 1,000,000 h | 1,000,000 h | 300,000 h |
| Price, one piece | 146 to 180 USD | about 179 EUR | about 200 USD |

| | Saved with 150 or 200 W |
|---|---|
| Size, weight | nothing |
| Heat | 0.9 to 1.4 W when idle. Under load not known: no curve for these models. The 200 W part is the least efficient of the three at full load |
| Wires | nothing. The 24 V pair is 18 AWG for the tool's 8.3 A |
| Fuses | nothing. At 150 W the feed is 3.9 A at 43.2 V; a 5 A blade fuse carries 3.75 A for good, so the 7.5 A one stays [sum; repo: `arm/wiring.toml`] |
| Tool's contacts | nothing. They carry 4.2 A each and are listed at 9 [repo] |
| Cost | 20 to 55 USD |

### What it risks

- **Switch and converter change places.** The forearm board's switch holds 9.6 to 12.4 A and lets go after 9 to 30 ms [repo]. Today the converter's own limit lies above that, so the switch always acts first. A 150 W part limits from 7.2 A, below the switch; a 200 W part overlaps it. The switch's limit would be set anew and `tool.py` run again.
- **150 W ends the allowance.** The Rapido alone is 95 % of it.
- **The heater's own steps, not a motor.** The extruder takes a few watts, and the gripper is never on with the heater. But the heater switches 4.8 to 5.2 A, up to ten times a second. Each sheet promises a dip of 5 % at most for a step of 25 % of the rating [sheet]. This step is 40 % of the 300 W part, 60 % of the 200 W one, 77 % of the 150 W one [sum]. By plain scaling, which is crude, a 150 W part could dip towards 20 V for under a millisecond [guess]. The forearm board's program, as written, takes one reading under 20 V for a failure and switches the tool off [repo: `Firmware/forearm-board/forearm.c`]. The bench decides.
- **Warm air: no risk for any of them.** They cool through the base plate, which may be 100 °C [sheet]; the forearm's board is reckoned at 48 to 51 °C [repo: `docs/accuracy.md`].
- **Life:** a part at half its rating runs cooler and lasts longer [general]; not counted.

### A smaller box: a quarter-brick of 150 W

Example: Cincon CQB150W-48S24 [sheet]. 18 to 75 V in, 100 V for 100 ms, as today's. 24 V, 6.3 A, 91 %. 57.9 x 36.8 x 12.7 mm, 68 g. Idle: 8 mA, 0.4 W. Limit 6.9 to 10.1 A. About 95 USD [search].

- **Saves:** 46 g; 40 % of the footprint; 3.5 W whenever a tool is on and idle, which is all of a gripper job; about 100 USD. How many degrees that is, `sim/heat.py` tells with its figure changed; I did not run it.
- **The weight hardly counts:** 57 mm from the elbow's axis it is 0.03 N·m of the elbow's 27 [sum].
- **Costs:** two holes in the forearm where today there are four others. That is metal, which this study was not to touch. A new board on its eight pins; cables laid again. The allowance falls to 150 W and the switch's limit with it. The Rapido keeps 5 %.

### Looked at and not fit

- **TDK-Lambda i7A,** not isolated, 25 g: stands 60 V, 65 V for 100 ms [sheet]. The arm's line jumps to 60 V and the rule asks for 100 V parts [repo].
- **Vicor DCM3623,** isolated, 320 W, 24 g: wants 1,000 µF or more behind it, and its output rises by up to 5 V at light load [sheet]. That passes the board's 27.5 V guard and the gripper motor's 28 V.
- Not searched: quarter-bricks of 200 W or more with 24 V out; parts of 100 W.

## How other machines do it

- **Printers at 24 V heat with 30 to 50 W:** E3D's and Prusa's cartridges 30 and 40 W, the Prusa XL's 40 W [search]. Bambu's X1: 48 W [general]. The Rapido's 115 W is the hobby's upper end.
- **A Prusa XL with two tools** is listed with a 240 W supply for the whole printer [search]. Each tool has its own board [fetched: Prusa's blog].
- **A common toolhead board gives its heater 4 A** [repo: `docs/electrics.md`].
- **The newest tool changer passes no heater power to the tool.** Bondtech's INDX heats the nozzle by induction from the head; its tools hold no heater, wire or sensor [search].
- **Cobots offer a tool far less.** UR20: 24 V, 2 A, 48 W [sheet]. Doosan: 24 V, 1.5 to 3 A by series [search]. This arm's 200 W is three to six times that: a heater is an unusual tool.
- **48 V in printers is for motors.** A 24 V heater on 48 V makes four times its power, and 48 V cartridges are rare [search: Duet's forum].

## Other ways to the owner's aim

- **Limiting the heater's duty in firmware.** It lowers the mean power and the heat, not the current: a heater that is on takes all of it, and at ten switches a second nothing smooths that [general; search: Klipper's forum says the same of `max_power`]. So it makes no smaller converter safe. Holding the heater off while a motor starts is not needed: the only motor beside a heater takes 5 W.
- **A heater for 48 V.** The converter would shrink to some 30 W. But the tool's contacts would carry the raw motor line, 43 to 60 V, which doubles the heater's power from one end to the other. The hotend's board would need 100 V parts. Neither chosen head is sold so. No.
- **The converter off the arm.** Then the 24 V pair, 8.3 A, passes J1, J2 and J3 too: two more thick wires through three more bores. The opposite of this study's aim, and refused once before [repo: git history].
- **Our own step-down circuit on the forearm board,** not isolated. It takes away the converter, its board, nine soldered pins, two lugs and a cable, and loses 3 to 4 % where the brick loses 9 [general]. Isolation is not needed: the two returns are joined at the forearm board anyway [repo: `arm/wiring.toml`]. But it is 200 W of new power electronics on a line that jumps to 60 V, its heat goes into the air under the skin, and it switches beside unscreened CAN and USB pairs. Not for this stage.

## The options

| | Changes | Saves | Costs and risks |
|---|---|---|---|
| **A. Keep the 300 W half-brick** | nothing | nothing | nothing new |
| **B. The same brick, 150 or 200 W** | one part, the switch's limit, `tool.py` | 20 to 55 USD, about 1 W | the switch no longer sure to act first; at 150 W no room over the Rapido; a deeper dip at each heater pulse |
| **C. A quarter-brick, 150 W** | converter, its board, two holes in the forearm, cables, the allowance | 46 g, 40 % of the footprint, 3.5 W idle, about 100 USD | metal changes; allowance 150 W; 5 % over the Rapido |
| **D. Our own step-down on the forearm board** | the forearm board; converter, its board and cable go | the most parts and joints; 114 g; heat | unproven power stage; noise; heat in the wrong place |

## Recommendation

**A: keep the 300 W converter, and close this part of the study with no change.** It is margin and not waste. Against its 150 W sister it costs no room, no weight, no wire and no fuse, only about 1.4 W and some 50 dollars. For that the switch always acts before the converter, the heater's pulses are 40 % of the rating and not 77 %, and the 200 W allowance stays whole.

B is the one I would rule out: it spends the margin and buys almost nothing.

**What would change it:**

- The forearm is redrawn anyway, or its room gets tight: then C in the same pass.
- The owner settles on heads of 90 W or less and gives up the room for a stronger one: then C keeps 60 % of margin.
- The bench shows the forearm too warm in long gripper jobs: then the idle loss counts, and C saves most of it.
- The boards get a second round with the first arm running: then D is worth an ADR of its own.

## What only the bench tells

1. The dip of the 24 V at the tool as the heater switches, through the real 1.4 m and the contacts.
2. The heaters' real watts cold and hot, and the real mean while printing ABS with the fan on.
3. The converter's real loss at 5, 25 and 50 % load, and the forearm's warmth with the skin on.
4. The gripper motor's real current as it closes and opens, and how far it lifts the 24 V when the springs drive it.
5. What the converter puts onto the CAN and USB pairs beside it.

## Found in the repo on the way

- **I found no line that limits the gripper motor's current.** The BOM takes driver version V1.2. Its manual gives a peak of 16.5 A from 24 V, with the limit at 80 % as delivered [sheet]. The tool's switch lets go at 9.6 to 12.4 A, and no converter here gives 16.5 A. The limit belongs in the motor's set-up, and on a page.
- **"200 W" means two things.** `docs/electrics.md` gives a tool 200 W without a time. `arm/wiring.toml` reckons 160 W for good and 200 W only while warming up; the 10 A fuse carries 180 W for good.
- **76 V.** The forearm board's page asks that nothing breaks at 76 V. The converter's sheet allows 75 V for good and 100 V for 100 ms.
- **One reading under 20 V switches the tool off,** in the program as written. Worth a look with the heater's pulses in mind, whatever the converter.
- **An idea, not checked:** XP sells the same converter with its on/off pin the other way round (suffix N). If "open" then means "off", its small board may lose the parts that hold it off. The sheet names the option and gives no levels for it.

## Sources

**Repo:** `docs/todo.md`, `docs/electrics.md`, `docs/accuracy.md`, `docs/skin.md`, `docs/mechanics.md`, `docs/tool-change.md`; `arm/wiring.toml`, `arm/buses.toml`, `arm/bought.toml`; `BOM.csv`; the pages of forearm-board (with `tool.py`), converter-board, hotend-board, gripper-board, pad-board, contact-block; `Firmware/forearm-board/forearm.c`; ADR-001, ADR-007; `sim/heat.py`; commit 89a6a07.

**Fetched and read** (copies and my sums in the scratch folder `research-converter`):

- XP Power QSB300, QSB150, QSB200: https://www.xppower.com/portals/0/pdfs/SF_QSB300.pdf , https://www.xppower.com/storage/portals/0/pdfs/SF_QSB150.pdf , https://www.xppower.com/storage/portals/0/pdfs/SF_QSB200.pdf . The QSB300's efficiency curve is drawn for its 28 V model; read for the 24 V one it gives 4 W lost when nearly idle and 9 to 10 W at 60 to 80 W, which is what `sim/heat.py` takes.
- Cincon CQB150W, a distributor's copy of the maker's sheet: https://static.chipdip.ru/lib/309/DOC011309055.pdf
- TDK-Lambda i7A: https://www.farnell.com/datasheets/3327391.pdf
- Vicor DCM3623: https://www.vicorpower.com/documents/datasheets/DCM3623x75H26C2yzz_ds.pdf
- Damiao DM-J4310-2EC V1.2, user manual V1.4: https://github.com/dmBots/DM-J4310-2EC , folder `manual`
- Universal Robots UR20: https://www.universal-robots.com/manuals/latest/en/datasheets/ur20/
- Prusa on the XL's electronics: https://blog.prusa3d.com/xl-update-2-more-timelapses-a-closer-look-at-the-electronics-nextruder-news-and-schedule-update_72475/

**Search results only:**

- Rapido: https://matterhackers.com/store/l/phaetus-rapido-high-flow-hotend/sk/MP6CCWLZ , https://geekbuying.com/item/Phaetus-Rapido-Plus-HF-Hotend-Black-519612.html
- Prusa XL: https://www.partsbuilt.com/heater-24v-40w-120-mm-for-prusa-xl-original-prusa/ , https://www.3djake.com/prusa/xl-assembled
- Cartridges: https://www.prusa3d.com/en/product/hotend-heater-cartridge-e3d-24v-40w/
- INDX: https://www.bondtech.se/home/tech/induction-dynamic-extruder-automatic-tool-changer
- Doosan: https://manual.doosanrobotics.com/en/user-manual/3.4.0/2-a-series/flange-i-o
- 48 V heaters: https://forum.duet3d.com/post/326277
- Duty limit: https://klipper.discourse.group/t/prevent-ac-bed-from-tripping-breaker/25851
- Prices: https://www.edinventory.com/parts/qsb30048s24_xp-power , https://www.electronicsdatasheets.com/manufacturers/xp-power/parts/qsb15048s24 , https://ie.rs-online.com/web/p/dc-dc-converters/1718696 , https://octopart.com/part/cincon/CQB150W-48S24
