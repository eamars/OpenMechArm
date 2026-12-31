# Facts behind ADR-004

- **Asked:** Which slip rings does Moflon sell, how large are they and what can they carry?
- **Came out:** Small ones carry 1 to 4 A a ring. With a USB 2.0 line they are 22 mm wide and up to 43.6 mm long, with 19 small rings. No price or weight is given. The sums for [ADR-004](README.md) are on this page.
- **When:** 2026-12-25

Read on 2026-12-25 from the pages and files named. **Sum** = our own arithmetic, shown. **Index** = from a search result, not from the maker's own page. A figure of this repo is named by its file and key, not by a line number, as the lines move.

## Moflon

No shop was asked. Every figure is from [moflon.com](https://www.moflon.com/slip-ring/) as it stood on that day.

**The lists**

| Part | Width, mm | Length, mm | Rings | A a ring | Page |
|---|---|---|---|---|---|
| MMC088 | 6 | 8.8 | 1 to 4 | 1 | [mmc.html](https://www.moflon.com/mmc.html) |
| MMC118 | 6 | 11.9 | 1 to 8 | 1 | the same |
| MMC119 | 6.5 | 11.9 | 1 to 8 | 1 | the same |
| MMC172 | 6.5 | 17.2 | 1 to 12 | 1 | the same |
| MMC146 | 10 | 14.6 | 1 to 10 | 2 in the list, 1 in its own parts list | [mmc146.html](https://www.moflon.com/mmc146.html) |
| MMC181 | 11.6 | 18.2 | 1 to 6 | 2 or 4 | mmc.html |
| MMC132 | 12.5 | 13.2 | 1 to 6 | 2 or 4 | the same |
| MMC182 | 12.5 | 18.2 | 6 | 2, or all six at 4 | [mmc182.html](https://www.moflon.com/mmc182.html) |
| MMC195 | 12.5 | 19.5 | 1 to 12 | 2 | mmc.html |
| MMC235 | 12.5 | 23.5 | 18 | 2 | [mmc235.html](https://www.moflon.com/mmc235.html) |
| MMC397 | 15.5 | 34.1 | 1 to 24 | 2 | mmc.html |
| MC190 | 22 | 19 | 1 to 6 | 2 | [mc.html](https://www.moflon.com/mc.html) |
| MC260 | 22 | 26 | 1 to 12 | 2 | the same |
| MC330 | 22 | 33 | 1 to 18 | 2 | the same |
| MC400 | 22 | 43.6 | 1 to 24 | 2 | the same |
| MC573 | 22 | 57.3 | 36 | 2; its parts list has columns for 4, 8 and 15 A, empty | [mc573.html](https://www.moflon.com/mc573.html) |
| MC857 | 25 | 85.7 | 1 to 56 | 2 | mc.html |
| MUSB1221-S01 | 22 | 19 | one USB line and 1 | 2 | [musb1221.html](https://www.moflon.com/musb1221.html) |
| MUSB1221-S07 | 22 | 26 | one USB line and 7 | 2 | the same |
| MUSB1221-S13 | 22 | 33 | one USB line and 13 | 2 | the same |
| MUSB1221-S19 | 22 | 43.6 | one USB line and 19 | 2 | the same |
| MUSB1222 | 22 | not listed | two USB lines and 1 to 32 | not listed | [musb.html](https://www.moflon.com/musb.html) |
| ME1221 | 22 | not listed | one Ethernet line (10, 100, 1000 Mbit/s) and 1 to 27 | 5 and 10 A named for the series | [me.html](https://www.moflon.com/me.html) |

**Read in full**

| | MMC235 | MC573 | MUSB1221 |
|---|---|---|---|
| Fastest | 250 turns a minute | 250 | 250 |
| Life | more than 10 million turns | 10 million | 10 million |
| Noise | 10 mΩ at 10 turns a minute | 10 mΩ | less than 0.01 Ω |
| Contacts | gold on gold | gold on gold | gold on gold |
| Leads | 28 AWG Teflon, 300 mm | 28 AWG, 300 mm | 28 AWG Teflon, 300 mm; the USB line ends in a type A socket |
| Drag | 0.005 N·m and 0.02 for every 6 rings | 0.02 N·m in one table, 0.05 and 0.01 for every 6 rings in another | 0.1 N·m and 0.03 for every 6 rings |
| Housing | plastic | plastic | aluminium |
| Protection, warmth | IP51, -30 to 80 °C | the same | the same |
| USB | | | "USB1.0, USB2.0", error rate "10E-11". No speed, loss or impedance given |

- **Thick rings in the USB series:** the page's own example of an order is "MUSB1221-P0310-S12", 12 small wires and 3 of 10 A. Its sheet ([musb1221.pdf](https://www.moflon.com/pdf/musb1221.pdf)) says that N rings of 5 A in parallel count as one of N times 5 A, and that 5, 10 and 20 A can be combined on request. No length is given for any of these.
- **More USB lines:** the series page says up to 8 can be built with power and signal wires.
- **The better grade** of each part (a 9 at the end of its name): 1,000 turns a minute, 20 to 30 million turns, 4 mΩ.
- **CAN:** named only for the bus series MB, 69 mm wide and more, without a bit rate ([mb.html](https://www.moflon.com/mb.html)).
- **Through bores** (MT): from a 3 mm bore in a 17 mm ring; 12.7 mm in 33 mm ([mt.html](https://www.moflon.com/mt.html)). Not useful here: a wire through the ring's bore still twists.
- **Rotor and brushes apart** (MSP): bores of 9.5 mm with 6 or 12 rings of 2 A, 30 mm with 12 of 10 A ([msp.html](https://www.moflon.com/msp.html)). No sizes given.
- **Weight:** on none of the pages read. Drawings are pictures without text.
- **Fitting** ([install.pdf](https://www.moflon.com/pdf/install.pdf)): the flange is screwed to the fixed side. A small ring's other half may be turned by its own cable, not fixed, up to 500 turns a minute. A pin that keeps a half from turning must leave it some freedom. The ring carries only its own weight, and its leads take no pull. The two halves may change roles.
- **Price:** none on the site. Its shop, linked from the home page, lists neither MUSB1221 nor MMC235.
- **Delivery:** from stock in 3 to 7 days ([tech_faq.html](https://www.moflon.com/tech_faq.html)) or 3 to 5 (slip-ring page). Specials in 3 to 4 weeks (the FAQ) or 7 to 25 days (the slip-ring page). Payment in advance. Warranty one year.

## This repo's own figures

| Figure | Where |
|---|---|
| Travel of each joint | `arm/arm.toml`, `limit` |
| Bores 13.0, 13.0, 10.8, 10.8, 10.8, 10.8 mm; room kept behind each joint 35, 35, 35, 30, 30, 30 mm | `arm/joints.toml`, `bore_d`, `rear_room` |
| Where the stops are met: J1 ±157.6°, J2 -186.0 and +6.0°, J3 ±158.8°; J5's brackets at ±112.5° | `python CAD/travel.py` |
| Full swings the wires last, how full each bore is | `python arm/wiring.py`, lines "turning" and "bores" |
| Every circuit and its amps | `arm/wiring.toml`; `python arm/wiring.py list` |
| The bore's tube turns with the output | `docs/joints.md`, "Does the bore's tube turn with the output?" |
| J4 and J6 held to ±170°; the output encoder knows one turn after a power cut | `docs/mechanics.md`, "Hard stops and zero pins" |
| The ring kept for the base: 22 mm, 55 mm long, 0.08 kg, length and weight assumed | `arm/bought.toml`, `slip ring`; `BOM.csv`, SLIP-RING; `CAD/dims.py`, `CABLE_ENTRY_D` |
| A short on the trunk: 16.5 to 19.6 A for up to a minute and a half | `docs/electrics.md`; `arm/wiring.toml`, `[supply]` |
| J2 holds 42.3 of 50 N·m with 2 kg stretched out; J6 carries 2.19 kg with that load | `python arm/sizing.py` |
| The arm has lost its drive within 0.7 s of the button | `docs/safety.md` |
| The Jetson behind the base; the USB line 2.2 m, or 3.4 m beside the power box; the test of an hour without a lost picture | [ADR-001](../ADR-001-hardware_stack/README.md), section 3 |
| The trigger: our boards let go for 0.1 ms or more; the camera wants 2 µs or more; 25 pictures a second | the same, and its `facts.md` |
| "Tool present": 24 V only while a tool's resistor is read, by circuit; it never comes back by itself | `docs/electrics.md` |
| The nozzle 65° off the flange's axis | `docs/electrics.md` |
| J5: the wrist's skin has 0.3 mm of air at 110° | `docs/mechanics.md`, "Hard stops and zero pins" |
| The forearm's three clampings | `docs/making.md` |
| Four cameras write 55 to 110 GB an hour | the same, section 4 |

## Sums

- **Where a joint's plugs stand.** From `arm/joints.toml` (`plugs`, `board`, `back_out`) and `arm/bought.toml` (`[plug.power]`, size 10.2 x 5.6 x 17.2), placed as `arm/bought.py` places them: the sockets lie `board` deep inside the body's rear. PHU14: the power plug's middle is 15.98 mm from the axis, its near edge 15.98 - 5.1 = 10.9 mm. It ends 17.2 - 7.47 = 9.7 mm behind the rear, and the back stands 3.2 mm out of the rear: 6.5 mm out of the back. PHU17: 11.0 mm, and 9.7 - 3.3 = 6.4. PHU20: 12.0 mm, and 17.2 - 6.96 - 3.8 = 6.4. The small plugs are 7.3 mm high and end inside the rear.
- **Room behind J6.** Its rear is at x = 628.9 - 10.0 - 65.4 = 553.5 mm, its back's end at 550.3, the power plug's end at 553.5 - 9.7 = 543.8. J5's axis is at 552.0. Wrist bracket 1's leg on J4's output is 12 mm thick and begins at 502.0: 50 mm behind J5's axis. Of these, `SWING` in `CAD/dims.py` gives 36 to what swings with J6 and leaves 14 for the cable.
- **A 22 mm ring behind J6.** It starts 552.0 - 543.8 = 8.2 mm behind J5's axis. With a length L its far corner is sqrt((8.2 + L)² + 11²) from that axis: 35.9 mm for 26 mm, inside the rule; 42.6 for 33 mm, 6.6 too far; 53.0 for 43.6, 17 too far and inside the bracket's leg. The 12.5 mm ring beside the plug, 3 mm behind the axis: sqrt(26.5² + 6.25²) = 27.2 mm.
- **Room behind J4.** Its back end is at 490 - 10.0 - 65.4 - 3.2 = 411.4, the power plug's end at 404.9. The converter begins at 386 and its face is at y = 9.8; the forearm board's room begins at 385 and reaches y = -7.5; the axis is at y = 0. A 22 mm ring is 11 mm in radius: 1.2 mm into the converter, 3.5 mm into the board's room.
- **Rings at the other joints.** J5 passes what J4 passes, so 6.5 mm of plug and 43.6 mm of ring or more: 50.1 mm behind its back, which is 125.6 mm from the arm's middle: 175.7 mm. J2 and J3, with a 33 mm ring: 6.4 + 33 = 39.4 mm.
- **J3 right round.** Folded by 180°, the wrist's centre is 300 - 252 = 48 mm from J2's axis, and J2's body is 45 mm in radius.
- **Rings of 2 A for J6.** 8.3 A needs 5. Three times 5 for 24 V, its return and earth, 8 small ones, 2 for the USB pair: 25.
- **Earth past the forearm.** The tool's 10 A fuse may hold 135 % for half an hour (`arm/wiring.py`, `HOLDS`): 13.5 A.
- **Weight on the joints.** 0.1 kg x 9.81 x 0.35 m = 0.34 N·m (behind J4). 0.1 x 9.81 x 0.53 = 0.52 N·m (behind J6). A wrist 6.6 mm longer. In wrist bracket 2: J6, 0.89 kg, and what it carries, 2.19 kg with a 2 kg load: 3.08 kg x 9.81 x 0.0066 m = 0.20 N·m. In wrist bracket 1: J5, 0.89 kg, and what it carries, 3.31 kg: 4.20 x 9.81 x 0.0066 = 0.27 N·m.
- **Leads.** 28 AWG copper is 0.213 Ω a metre. A ring with 300 mm on each side: 0.128 Ω, and 0.01 for the contact: 0.14 Ω. Three in a row: 0.41 Ω. Five side by side, there and back, at 8.3 A: 2 x 8.3 x 0.138 / 5 = 0.46 V. The camera's 0.2 A there and back through one: 0.055 V.
- **USB errors.** 55 to 110 GB an hour for four cameras is 30.6 to 61.1 Mbit/s each. At 1 error in 10^11 bits: one in 3,268 to 1,636 s, 54 to 27 minutes. As written, "10E-11" is 1 in 10^10.
- **EYOU's count.** 2^31 / 524,288 = 4,096 turns. At 120°/s: 4,096 x 3 s = 3.4 hours.
- **J1.** 360 - 2 x 157.6 = 44.8° behind the base. 0.7 s x 75°/s = 52.5°.
- **Car Ethernet against USB.** 100BASE-T1 sends 66.7 million symbols a second, so its fastest steady tone is 33 MHz. USB 2 sends 480 million bits a second: 240 MHz. Both rates from memory of their standards.
- **The tool's 24 V.** `arm/wiring.py` allows 5 % of 24 V on the way to the tool: 1.2 V.
- **Wider travel on twisting wires.** `arm/wiring.py` run on a copy of `arm/` with one limit changed:

| Joint | Travel | Full swings | Of 5,000 asked |
|---|---|---|---|
| J4 | ±180° | 6,684 | passes |
| J4 | ±270° | 2,886 | fails |
| J4 | ±360° | 1,651 | fails, and 2 mm of slack no longer do |
| J6 | ±270° | 3,622 | fails |
| J6 | ±360° | 2,130 | fails, and 2 mm of slack no longer do |
| J1 | ±180° | 9,114 | passes |
| J1 | ±270° | 3,816 | fails, and 2 mm of slack no longer do |

## The jobs

`python docs/developments_plans/ADR-004-slip_rings/jobs.py <folder> ...` on paths that were already planned. The wires' life in a job: the strain `arm/wiring.py` finds for a full swing, taken in proportion for each smaller swing of the job, and the swings added up as shares of a life. It is no better than that rule: a factor of ten.

| Path | Made by | J1 | J4 | J5 | J6 | J4 a whole turn back |
|---|---|---|---|---|---|---|
| Benchy, 133.8 min | `python toolpath/generate.py out/benchy/3DBenchy.stl --out=<folder>`, run for this page | -27.5 to 28.3 | -91.9 to 87.2 | 52.5 to 98.3 | -63.2 to 67.4 | 0 |
| dome, 83.8 min | saved in `out/toolpath/dome`, 2026-12-25 02:20 | -32.3 to 32.4 | -87.3 to 93.1 | 55.2 to 106.8 | -61.9 to 63.7 | 0 |
| tool-plate, 75.1 min | saved in `out/toolpath/tool-plate`, 02:21 | -27.9 to -15.3 | 66.2 to 78.5 | 67.6 to 75.1 | 21.6 to 35.8 | 0 |
| dome-post, 190.2 min | saved in `out/toolpath/dome-post`, 02:27: a post 15 x 50 x 200 mm beside the dome. 1,798 mm³ left out | -30.7 to 33.5 | -169.7 to 170.0 | 9.2 to 106.0 | -73.7 to 109.6 | 234, 30.6 min |
| dome-blocked, 120.8 min | saved in `out/toolpath/dome-blocked`, 02:26: a block 18 x 20 x 35 mm, 40 mm above the plate. 6,638 mm³ left out | -33.4 to 34.5 | -168.4 to 169.9 | -3.8 to 106.6 | -91.3 to 135.7 | 110, 13.0 min |
| Ten shells, about half a minute each | saved in `out/shells`, 02:26 to 02:34 | -23.4 to 62.3 | -31.4 to 24.6 | -102.6 to 87.2 | -76.3 to 90.0 | none |
| Tool changes, levelling | `python sim/apps/tool_change.py --out=<folder>`, run for this page | -23.2 to 119.0 | -70.2 to 72.2 | 19.4 to 76.8 | -43.9 to 121.0 | 0 |

| Path | Such jobs until the wires are worn: J1 | J4 | J5 | J6 |
|---|---|---|---|---|
| Benchy | 789,737 | 25,154 | 170,195 | 79,573 |
| dome | 624,445 | 11,988 | 177,666 | 39,368 |
| dome-post | 646,577 | 40 | 1,887 | 2,401 |
| dome-blocked | 343,021 | 59 | 10,176 | 3,082 |
| charging shell 10 | 682,782 | more than a million | 48,020 | 71,219 |

- **The saved paths are not in git.** The two prints with something in the way were planned before the path generator was first committed, and were not planned again for this page: their part's file is not in the repo.
- **The other long ways through the air:** 405 in dome-post (49.5 min), 433 in dome-blocked (39.6 min). On the middle one of them J4 turns 233° and 214°.
- **The Benchy as saved** (`out/toolpath/3DBenchy`) had J4 from -110.8 to 87.5°; planned again it is -91.9 to 87.2°.

## USB with a ring in the line

`python docs/developments_plans/ADR-004-slip_rings/usb-ring.py`. It takes the line's model from [ADR-001's sum](../ADR-001-hardware_stack/usb-line.py) and puts a guessed ring into it. Both guesses are assumed.

| Rings at | Ring | Good parts | Poor parts |
|---|---|---|---|
| none | | 310 mV | 243 mV |
| J6 | 50 mm of 100 Ω, 1 pF at each end | 307 | 208 |
| J6 | 80 mm of 150 Ω, 3 pF at each end | 303 | 235 |
| J4, J6 | the first | 307 | 234 |
| J4, J6 | the second | 304 | 214 |
| J1, J4, J6 | the first | 303 | 224 |
| J1, J4, J6 | the second | 297 | 184 |

150 mV are asked. Not in it: a contact that opens, and noise from the power rings in the same housing.

## EYOU's papers

Page numbers are the PDF's, as in [`docs/joints.md`](../../joints.md). **U** = user manual v1.27, **C** = communication manual v1.12.

| Fact | Where |
|---|---|
| 524,288 counts to a turn of the output | U 35 |
| Target position 0x607A and actual position 0x6064 are 32-bit | C 246, C 242 |
| The joint's own turning limits: 0x2532 ships as 0, off | C 221 |
| A count of whole turns exists, 0x2770. Whether it is kept without power is not said | C 235 |
| Both safety inputs need 24 V for the joint to run | U 79 |
| What a joint does when a safety input opens, 0x253B; reset by hand, 0x253C. No time is given for how long an input must be open | U 89, U 90 |
| EC05, the same joint sizes: J1 ±175°, J2 ±120°, J3 ±150°, J4, J5, J6 ±175° | EC arms' sheet v1.1, page 2 |

## An earlier machine of the owner's

Read only, in that project's own records.

| Fact | Where it stands there |
|---|---|
| Yaw turns without end through a slip ring; CAN goes through it; the ring's drag budget is 0.3 N·m | its hardware design page |
| Camera links are not to cross the ring, which is to carry power, CAN and Ethernet; the computer goes onto the turning side | the same, "What crosses the slip ring" |
| CAN FD through the ring only after a test | the same |
| A yaw drive must command and report across more than one turn | its page on choosing the drive |
| The terminal block without names; labels, separate blocks, a fuse, a bus check before any command | a record of the ring's wiring fault |
| Classic CAN at 1 Mbit/s to the yaw motor, feedback 1,000 a second | its hand-over notes, and the record above |
| Under-voltage on record, from the 5 V that came through the ring | its operating notes |
| The ring makes the axis's resistance depend on the angle | its settings, a note at the yaw drive's limit |
| Free turning, no counting of turns needed for the ring | its operating notes |
| The name Moflon, or a part number | in none of its documents, lists or settings |

## Other arms

- **Universal Robots UR5e:** every joint ±360° ([its sheet](https://universal-robots.com/media/1807465/ur5e_e-series_datasheets_web.pdf), index). Only the UR3e turns its last joint without end ([brochure](https://www.universal-robots.com/media/1802432/e-series-brochure.pdf), index).
- **Kinova Gen3:** every joint turns without end: its maker's [sheet](https://www.kinovarobotics.com/uploads/Kinova_Onepager_Gen3_2024_EN.pdf) gives the joints' range as infinite. It runs Ethernet inside ([ADR-001's facts](../ADR-001-hardware_stack/facts.md)).
