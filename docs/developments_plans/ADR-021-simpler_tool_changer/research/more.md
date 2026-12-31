# Behind the wedge ring: others' ways, prices, sums

- **Asked:** How do other tool changers hold, what do they cost, which patents stand, and which sums carry the wedge ring?
- **Came out:** Changers that the arm can open by itself cost well over US$ 1,000 for three tools, or need compressed air at the wrist. The wedge holds itself 2.3 times over at a friction of 0.08. Six patents are in force; as read here, by no lawyer, none covers it.
- **When:** 2026-12-31

The answer is on [the first page](README.md). Here is what it rests on.

Links marked * were read only as a search engine's summary. All others were opened and read on 31 December 2026.

## How others do it

| Kind | What it teaches | What wears or breaks | Here |
|---|---|---|---|
| **Factory changers, by air.** [ATI](https://www.ati-ia.com/Library/documents/ati_qc_cat.pdf), [SCHUNK SWS](https://d16vz4puxlsxm1.cloudfront.net/asset/076200133045-Prod/document_6vmj4tqbah0tp7o3edf4ggma69/SWS%20Catalog%20section.pdf), [RSP](https://www.bibus.nl/media/wysiwyg/robot-accessories/external.pdf) | Hard balls and a cone hold much in little room: ATI's QC-5 690 N and 12 N·m in 0.37 kg | Balls, race and pins get a look every week or month. ATI reads worn pins as a badly taught pose | strong enough; the air is not there |
| **Opened by the arm's own motion at a stand.** WINGMAN, [GRIP](https://uploads.unchainedrobotics.de/media/file_upload/42-TD-AC_DE_1.02_7915c4d5.pdf), SmartShift, [Zimmer FWR](https://www.zimmer-group.com/fileadmin/pim/MER/GD/PG/MER_GD_PG_FWR40F-00-B__SEN__APD__V1.pdf) | No air, no motor, no sensor needed: the holder lets go only what is locked | Kits of sliders, pads and springs. GRIP names 100,000 changes for its lock and 50,000 for its contacts | the principle is in use here already; the price shuts it out |
| **Locked by the arm's last joint.** [ST Robotics](https://www.einpresswire.com/article/624143131/the-energy-free-tool-changer-for-bench-top-robot-arm) for a small bench arm | It is sold as "energy-free": today's principle has a market | not said | the same idea |
| **By hand.** [OnRobot](https://onrobot.com/storage/datasheets/quick-changers/datasheet_quick_changers_v2.0_en.pdf), SCHUNK CMS, [Millibar](https://vention.com/parts/manual-tool-changer-tool-robot-sides-2023) | A lever over a cam or a slide: 400 N and 40 N·m are common | OnRobot names 5,000 changes | not by the arm alone |
| **Electric.** [ATI](https://www.ati-ia.com/app_content/Documents/9620-20-B-18%20Electric%20Tool%20Changer.pdf) | A motor turns the cam; it holds without power | not said | 1.82 kg, and a motor with its wires at the wrist |
| **3D printers, a turned lock.** [Jubilee](https://jubilee3d.github.io/faqs/e3d_toolplates.html), after E3D | A lock that stops at a torque and not at a place makes up for its own wear, as [its users say](https://forum.duet3d.com/post/141475) | the plastic disc on each tool. No wear seen after 10,000 changes | **taken** |
| **3D printers, others.** [StealthChanger](https://github.com/DraftShift/StealthChanger/blob/main/README.md), Prusa XL, [Snapmaker U1](https://forum.snapmaker.com/t/frequent-pogo-pin-error/42039), [Bambu H2C](https://blog.bambulab.com/bambu-lab-h2c-where-multi-material-vortek-system-meets-engineering-precision) | Bambu heats by induction and talks to the hotend without touching it. Snapmaker puts the pins on a [small board that is changed](https://shop.snapmaker.com/products/toolhead-pcb-for-snapmaker-u1)*, good for 250,000 swaps | Dirt on the contacts, cured by cleaning. StealthChanger's pins and bushes can be changed without printing anew; their life is still being tested. At Prusa [pins that run dry and docks that work loose](https://help.prusa3d.com/article/toolchanger-problem-17813-xl-multi-tool_802566)* | made for light heads; no moment is given |
| **Open changers for small arms.** [SO-101's](https://github.com/chaseab/so101-toolchanger), [Monash](https://researchdata.edu.au/3d-printed-robot-tool-changer/false), [Berkeley](https://goldberg.berkeley.edu/pubs/CASE2018-ron-tool-changer-submitted.pdf) | The wrist turns three pins up ramps into steel V seats: 100 of 100 went well. Monash's is printed for under AUD 25: 300 changes on a UR5 without a failure | Berkeley got 92 of 100 | strength not stated; SO-101's turns the whole tool, so J6's own torque pulls at the lock |
| **Machine spindles.** [Pull studs and drawbars](https://www.ctemag.com/articles/role-drawbar-force-machining) | Disc springs hold for about a million clampings | They wear and crack inside, and one learns of it from bad work | why disc springs were left |
| **Zero point clamps.** [SCHUNK NSE mikro](https://schunk.com/no/en/workpiece-clamping-technology/quick-change-pallet-systems/quick-change-pallet-system-for-micro-machining-applications/individual-modules-nse-mikro/nse-mikro-49/p/000000000000436100), [LANG](https://lang-technik.de/en/node/1041) | Hard studs in hard bodies take the wear and come back within 0.005 mm. LANG's are drawn in by a screw or a lever, SCHUNK's small one opens with 6 bar of air | - | see "Bought whole" below |
| **Lathe chucks with cams.** [Grizzly's manual](https://www.manualslib.com/manual/62895/Grizzly-G0670.html?page=28) | A cam is right when it comes tight between two marks. If not, the stud is set | - | **taken:** J6 has to stop between 12 and 29.5°, or a washer is changed |
| **Hose couplings with balls.** [Stauff](https://stauff.com/en/blog/knowledge/brinelling-of-hydraulic-quick-couplings) | - | Shocks press the balls into the groove until it leaks or lets go | why balls need a hard race in every tool |
| **Camera bayonets** | Flat springs pull the lens on | [They tire, and are bent or changed](https://www.photrio.com/forum/threads/how-to-fix-a-loose-nikon-lens.110427/)* | springs out of sight again |
| **Bicycle cleats.** [BikeRadar](https://www.bikeradar.com/advice/workshop/when-should-you-replace-cleats) | The cheap half wears, and shows it | the cleat | **taken** as a rule |
| **Cones pressed on spheres.** [Culpepper, 2004](https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/10/culpepper-2004.pdf) | Turned parts can place to micrometres and carry load | the first pressing leaves its marks | balls on bought rollers do it without a shaped cutter |

## Bought whole

**The limit:** over some US$ 1,000 for the whole set it is out. The set is the arm's half, three tools' halves and what the holders need.

| Changer | Arm's half | A further tool's half | Three tools | Opened by |
|---|---|---|---|---|
| WINGMAN | [€795 with one tool](https://unchainedrobotics.de/en/products/end-of-arm-effectors/end-of-arm-accessories/triplea-robotics-wingman-one-way-manual-kit) | €483, from the [kit with two](https://shop.wiredworkers.io/en_GB/shop/triplea-robotics-wingman-two-way-manual-kit-robot-part-two-tool-parts-186) | some €1,760, holders some €227 each besides | its holder |
| GRIP AC063 | [kit with two tools and trays €2,115 to 3,017](https://unchainedrobotics.de/en/products/end-of-arm-effectors/end-of-arm-accessories/tool-changers/grip-auto-connector) | US$ 855* | over €2,900 | its holder |
| SmartShift | [kit with two tools and pockets €2,885 to 3,785](https://unchainedrobotics.de/en/products/end-of-arm-effectors/end-of-arm-accessories/tool-changers/smartshift-automatic-tool-changer) | [US$ 430](https://vention.com/parts/automatic-pneumatic-tool-changer-tool-side-2101) | over €3,200 | its holder |
| Zimmer FWR50 | US$ 883* | [US$ 920](https://vention.com/parts/manu-matic-tool-changer-fwr50-tk50-flange-loosetool-side-3146) | some US$ 3,600 | its holder |
| OnRobot Quick Changer | €572 to 786* | €606 to 799* | €2,400 to 3,200 | a hand |
| Millibar | [US$ 905 with one tool](https://vention.com/parts/manual-tool-changer-tool-robot-sides-2023) | [US$ 90](https://vention.com/parts/manual-tool-changer-tool-side-2020) | US$ 1,086, contacts besides | a hand |
| ATI QC-5, SCHUNK SWS-007, RSP | not found | not found | - | air at the arm |
| CRG's QCA family, to which QCA-05 seems to belong | US$ 80 to 3,999, from four pieces on (Alibaba)* | - | not found | air at the arm |
| QC-90, a hand disc | US$ 158 (Newegg)* | - | - | a hand |

Prices without tax, from shops' pages.

**Those under the line, against what the changer has to do.** "Not stated" means the maker's page does not say it.

| | QCA-05 | A bought core: NSE mikro 49 in plates of its own | Monash's printed one | SO-101's |
|---|---|---|---|---|
| Holds 4.1 N·m | 23.4 at rest | **no:** 150 N over 49 mm make some 3.7 | not stated | not stated |
| 42 N·m, or gives way harmlessly | not stated | no | not stated | not stated |
| Holds without power | not stated | yes, by springs | yes | yes |
| Never opens by a program's mistake | a valve opens it | a valve opens it | not stated | J6's own torque can |
| Not locked is noticed | magnetic switch, sold apart | no | not stated | not stated |
| Opened by the arm alone | **only with air at the arm** | with air at the holder | yes | yes |
| Opened by hand | with air | with air | not stated | yes |
| Holder 1 mm off | ±1° stated, no mm | not stated | not stated | locks even 30° askew |
| Comes back within 0.1 mm | 0.015 | 0.005 | measured; no figure on its page | not stated |
| 48 V at 5.2 A, earth, CAN, "present" | not stated | none, and the core fills the middle | not stated | small spring pins |
| On J6 | a plate of its own | a plate of its own | a plate of its own | a plate of its own |
| Height, weight | not found, 0.3 kg | 12 mm and a stud, 0.2 kg and more | not found | not found |

**What air would mean.** A changer like QCA-05 needs air in the arm's half to shut and to open. A hose would have to go through six joints whose bores are full of wires. Air at the holder alone can open a core that springs keep shut: a nozzle that meets the arm's half as it comes down, and a small pump of 6 bar on the bench. But such a small core pulls with 150 N where 500 are wanted, and it sits where the wires and contacts are.

**To look for them in Chinese shops:** 机器人快换盘 QCA-05 (by air), 协作机器人 机械式 自动快换 无气源 and 无源快换 (opened by the arm), 电动快换盘 (electric), 协作机器人 手动快换 ISO 9409-1-50 (by hand), 零点定位器 小型 弹簧锁紧 (cores), 球头螺栓 DIN 71803 (ball studs for the ring in front).

## The other ways, a little closer

- **Today, slimmed.** The step of 0.2 mm becomes a flat place, and friction alone holds the ring: 2.5 N·m, or 45 N at a lever end. So the ring needs no hard skin: 4140 steel at 28 to 32 HRC, blackened, bore opened. The springs, their posts and their heights stay.
- **Ring in front.** Three bought ball studs of 10 mm in the tool sit in three holes of the flange and are pulled in by a ring that lies in front. One part places and holds, and the ring comes off without taking the flange from J6. But each ball runs in a narrow track: 1.7 GPa at rest, 2.2 in the knock. Only a hard ring stands that, and it is 5 mm longer.
- **Ball lock.** Six balls of 8 mm sit in a collar of 44 mm. A cam ring turned by the holder presses them outwards into a cone in the tool. The halves meet on a wide face, so it holds most of all. But in the knock a ball presses the cone with 3.7 GPa: every tool needs a hard race.
- **Wedge slide.** A dovetail with a taper of 1 in 20, as on a camera plate. The arm pushes the tool home in its holder. Two plain parts, nothing else. But 70 to 270 N to the side open it, and the knock pushes with 420 at the end of a tool of 100 mm. A second lock against that would cost what the slide saves.

**Out before that:** magnets alone (200 N at the rim make 3.4 N·m, and they let go at once); turning the whole tool (J6's own torque then works on the lock, and the contacts scrape); one pull stud in the middle (the bore is full of wires); a motor at the wrist (weight, wires, and a program that can open it).

## The sums

`scripts/sums.py` prints all of them, `scripts/wedge_ring.py` bends the ring.

**The wedge.** Ramp angle a = 4°, radius r = 34 mm, friction µ on the ramp and under the heads.

- shutting: torque = pull x r x (tan(a + atan µ) + µ)
- opening: torque = pull x r x (tan(atan µ - a) + µ). While that is above zero it stays shut
- a ball lifts: pull x r / 2, when the three heads pull alike

| Friction | Pull for each N·m | Stays shut, times | Opening over shutting |
|---|---|---|---|
| 0.04, a paste with MoS2 or PTFE | 196 N | 1.1 | 0.07 |
| 0.08 | 128 N | 2.3 | 0.39 |
| 0.12 | 94 N | 3.4 | 0.54 |
| 0.15 | 79 N | 4.3 | 0.62 |
| 0.20 | 62 N | 5.7 | 0.69 |
| 0.30, quite dry | 43 N | 8.6 | 0.78 |

Ramps of 3° would hold 3 times over and pull by 5 to 8 % more, but need a third more turn for the same tolerances. Ramps of 5° would open by themselves with a slippery paste.

**The ring,** by finite elements, 23,000 nodes. It lies on three rollers and is pulled by three heads, so it bends like a plate. "Knock" is 42 N·m from the worst side, with a tool that gapes by up to 0.5 mm and falls back.

| J6 stopped at | At rest, 1,230 N | In the knock | To the yield of 450 |
|---|---|---|---|
| 13° | 146 MPa | 338 MPa | 1.33 |
| 21° | 115 | 256 | 1.7 |
| 29° | 99 | 219 | 2.0 |

Small changes of its outline moved the worst figure between 314 and 338. The project asks 1.3 at a joint's own limit (`CAD/loads.py`). A ring of 5.0 mm would have some 1.6, for 0.4 mm more height. In the knock one head pulls with 820 N, one ball presses with 1,000, one roller with 840.

**The flange's wall,** by finite elements, 54,000 nodes, with pockets, slots, ways, the switch's bay and J6's screws. For today's wall the same model gives 71 MPa where the project's own sum has 70. With the slots: 47 MPa at rest, x5.8 to the yield of 275; 146 in the knock from the worst side, x1.9, beside the switch's bay.

**Where things touch**

| Contact | At rest | In the knock | Limit |
|---|---|---|---|
| roller 4 x 10 on the ramp | 650 MPa | 900 | 7075 yields under its skin from 800 |
| head on the ring's back | 16 MPa | 31 | 450 |
| ball on its rollers | 4.9 GPa | 6.6 | 4.2 leaves no dent at all. Today 6.0 to 6.4 in the knock: a few micrometres |
| shoulder on its washer | 370 MPa | 530 | some 960 at 300 HV, 640 at 200 HV |
| washer on the tool plate | 38 MPa | 55 | 386 |

**The lot of heights.** 200,000 mounts, each height somewhere within 0.1 mm, the shoulder's length +0.25 / 0, 0.03 mm between the three places of one part, friction 0.08 to 0.16. J6 stops between 12 and 29.5° in 98 of 100. The heads then pull with 140 to 410 N each. A ball lifts from 7.0 N·m in the worst of 100, from 11.5 in the middle. In steel it would be 3.1 and 10.

**The open ring.** Its stop, its play on the hub and the three patterns add up to 0.32 mm at a head as a rule and to 0.62 in one of 1,000. A head has 0.75.

**The switch.** Its lever runs down a flank of 1.8 mm between 12 and 3° from open. Set once with a 6 mm key, at 7.2°, it says "shut" at 4.4 to 10° and "open" at 2.7 to 8.7°. It has from 1.5°, where the first head could come free, to 12°, where the earliest lock is tight.

**Wear,** by Archard, 20,000 changes under 250 N a roller: 0.8 µm of the coat if greased, 26 if badly, 77 dry. Bare 7075: 18 greased, 180 badly. Each 41 µm move J6's stop by one degree. The factors are handbook bands, good to a power of ten.

**The wrist.** 1 mm more length asks 0.02 N·m more of the shoulder, 100 g ask 0.62 (`arm/sizing.py`). A bought changer of 30 mm and 260 g on a plate of its own would bring the shoulder from 44.0 to 45.0 of 50 N·m, and J5 from 3.7 to 4.2 of 9.6.

**Cost.** JLC's five prices for today's mount lie, within a third, on one line: 15 for metal and handling, then 10 and 0.45 for each simulated minute, times the factor of the tolerance class. New parts are put on that line. Assumed beside it: 20 for 7075 and the hard coat, 110 for a hard steel ring by special order, 45 for a hard race in a tool, 22 for the contact block, 13 for a tool's pad board and small parts.

## For whoever draws it

Angles as in the tool face's frame, from up, larger ones to the left as seen from the tool. Heights over J6's output.

- **Heights:** ring 4.3 to 8.9 when shut, 4.6 to 9.2 when open; wall 9.2 to 14.8; tool face 15.1; tool plate's front 23.1. The three pockets for the balls' rollers stay 3.5 deep from the front.
- **The rollers of the ramps** lie 23° behind each ball. Slot and ball's pocket together are deeper than the wall is thick, so they must not meet: they pass each other with 1.5 mm between them.
- **The first touch** comes at about 18°, the stop at about 21°, 41 µm for each degree.
- **The open ring's stop:** one rest at 317°, from 43 to 47 mm out, 9 wide, from 5 mm over J6's output up to the wall. The lever's neck gets a root of 3 mm on that side, so that it meets flat metal. It takes J6's whole push at a holder, 460 N, with some 20 MPa. Like the rests it passes a holder's studs.
- **Lever ends:** at -30 and 150° when open, as today. Shut they stand at about -9°, between -18 and 0. The rests for shutting stay at 19.4 and 199.4°.
- **The switch's bay** in the bore lies over the lever until the ring has turned 3° from open. From there to 12° the flank presses the lever in.
- **Setting it:** no tool on, a 6 mm key between the open stop and the lever's neck, slide the bridge until the switch clicks, tighten.
- **The coat** grows half outwards, some 0.02 mm a face. Thread and glue places need no masking: the ring has none but the magnets' holes.
- **The recess** gets tape of 0.13 or 0.3 mm (3M 5425 or 5423), so it is cut wider and deeper by that. No friction figure for it was found; the project's fourth test stays.
- **To check once drawn:** ring and wall again on the drawn parts; the lever ends between a holder's studs over J6's whole way; the arm's clearances with the lever ends at -9°.

## Patents

As read on Google Patents, whose dates are its own reckoning. No lawyer has looked at them.

| Number | Whose | What it covers, in short | Until |
|---|---|---|---|
| [US 12,441,007](https://patents.google.com/patent/US12441007B2/en) | the WINGMAN's makers | slides in the tool's half, moved apart and together by turned discs, gripping notched studs | 2042 |
| [US 12,397,448](https://patents.google.com/patent/US12397448B2/en) | SCHUNK | a head turned at a station, toggles that press springy receptacles | 2042 |
| [US 12,090,638](https://patents.google.com/patent/US12090638B2/en) | ATI | gaps round the balls that let dirt out | 2043 |
| [US 9,724,830](https://patents.google.com/patent/US9724830B2/en) | ATI | a changer worked by hand: a screw moves the cam that presses the balls | 2035 |
| [US 8,209,840](https://patents.google.com/patent/US8209840B2/en) | ATI | a turned cam that presses balls outwards: **the ball lock with a cam ring** | 2030 |
| [US 8,005,570](https://patents.google.com/patent/US8005570B2/en) | ATI | the cone with a flat that keeps the balls out without air | 2029 |
| [US 5,044,063](https://patents.google.com/patent/US5044063A/en) | NASA | notched wheels with a wedge, turned by the holster's claws | lapsed |
| [US 10,076,844](https://patents.google.com/patent/US10076844B2/en) | RE2 | joints turned against each other to open a ring | lapsed |

## The files

- `scripts/wedge_ring.py` builds the ring, writes it as a STEP file and bends it. Some five minutes.
- `scripts/sums.py` makes all other sums from that. A minute.
- `scripts/flange_wall.py` presses the flange's wall, with rollers, bumps or pads of POM under the ramps. A minute.
- `scripts/pictures.py` draws the pictures.
- `scripts/roller_or_bump.py` draws the three pictures of the glued roller, the milled bump and the pad of POM. Half a minute.

The first three use `CAD/fea.py` and `arm/sizing.py`. Run the ring first: the others read what it writes into `out/mechanical/wedge-ring/`.
