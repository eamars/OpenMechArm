# Which uses need a joint that turns without end?

- **Asked:** Which uses of a robot arm need a joint that turns without end?
- **Came out:** None that is worth a slip ring in the forearm. Screws, lids and valves wind up the last joint, J6, and a tool with a motor of its own does them 20 to 50 times faster. For work round a part a turntable is better.
- **When:** 2026-12-28

Study for ADR-004, 2026-12-28. Nothing in the design was changed.

**Marks.** **repo**: read in this repo, in the working folder as it stood. **fetched**: I opened the page. **index**: from a search result's summary; the page was not opened, or it refused me. **own**: my general knowledge, not checked. **sum**: my own arithmetic or a small script on `arm/kinematics.py`; joint limits only, no collisions, not a planned path.

## The question

ADR-004 decided against slip rings. Only J1, J4 and J6 could turn without end. In the jobs counted, only J4 ran out of travel, in two hard prints (repo: ADR-004). The owner asked whether uses that were not counted would change that. This page lists such uses, the joint each winds up, by how much, and what else does the job.

## 1. What such arms are used for

| Group | Uses | Source |
|---|---|---|
| A. Moving things | pick and place, sorting, packing, palletizing, loading a machine, lab work with tubes and plates, weighing, dosing, pipetting | Universal Robots' list (fetched); Mecademic (index) |
| B. Joining | driving screws, inserting parts, plugging, closing and opening lids and vial caps | Universal Robots (fetched); Mecademic, Festo (index) |
| C. Laying material | beads of glue and sealant, 3D printing, soldering, welding, painting, winding fibre or wire, taping | Universal Robots, RotBot (fetched); winding (index) |
| D. Taking material off | sanding, polishing, deburring, light milling and drilling, laser engraving, cutting with a knife | Universal Robots (fetched); desktop arms (index) |
| E. Looking and measuring | inspection by camera, 3D scanning, probing, pressing buttons and screens in a test | Universal Robots (fetched); a scanner (index) |
| F. Research and teaching | learning from demonstrations (open a jar, screw a lid on, turn a tap), grasping by vision, assembly by force, an arm on a moving base | Kinova's sheet (fetched); benchmarks (index) |
| G. Hobby and show | pen drawing, laser engraving, camera moves, pouring drinks, board games | desktop arms (index); own |

- Handling, assembly and pick and place made 72 % of cobot sales in 2019 (index). Newer shares by use are in the IFR's paid report; I did not get them.
- Groups A, E and most of F and G turn nothing round: they move, point and hold.

## 2. The motion each use asks

**Four rules from this arm's shape** (sum):

- **J6 winds** when the tool has to turn about J6's own axis.
- **J4 winds** when the tool looks at a part from all sides, and steeply. Then J6's axis goes round the forearm.
- **J1 winds** only when the work goes right round the base.
- **A circle without turning winds nothing:** stirring, printing the wall of a tube, a crank whose knob spins.

**J6: turning about the tool's axis**

- **A screw.** An M3 with 6 mm in the thread is 12 turns (own). J6 turns 120°/s, 20 turns a minute (repo: `arm/arm.toml`). Without end that is 36 s. As a ratchet over J6's 340° it is 13 strokes of 2.8 s there, 2.8 s back and about 2 s to let go and grip: about 100 s (sum). A cobot's screwdriver tool turns 340 to 500 times a minute (index): 2 s.
- **J6's wires.** Each ratchet stroke is one full swing. They last 7,100 by sum, 5,300 as laid (repo: `docs/electrics.md`). That is 400 to 550 screws, good to a factor of ten (sum).
- **A lid.** One to two turns (own): one re-grip, about 5 s. The grip gives out before J6 does: 40 N a side on rubber is about 1 N·m on a 40 mm lid (sum, from repo: `docs/mechanics.md`).
- **A tool that follows its path:** a knife, a roller, a scraper, a tape head. On a closed outline it turns once a round (sum).

**J4: looking at a part from all sides**

Reckoned for a part 350 mm in front of the base, 100 to 200 mm over the bench (sum).

- **A tool on J6's axis, pointing level at a standing pipe,** tip 100 mm out: the arm gets 150° of the way round, in any posture. J5's ±107° ends it, not J4. Pointing 45° down it gets 245 to 305°. From 60 to 75° down it gets right round, and then J4 does not wind at all.
- **The hotend, its nozzle 65° off J6's axis,** gets round at nearly every lean, by limits alone. Up to about 40° off upright a lap closes: no joint has turned. That fits the dome in ADR-004 (repo). Beyond that, each lap leaves one whole turn in J4 or in J6.
- **So a print leaning more than 40° to all sides** winds one turn a layer: 250 turns in 50 mm of height. Today the path generator leans 30° at most (repo: `docs/toolpath.md`).
- **Printing a pipe is not such a job.** The nozzle points along the pipe, not at it. ADR-007 tried it, and the wrist did not turn over (repo).

**What turning back costs**

- J4 and J6 make a whole turn in 3 s (repo: `arm/arm.toml`). With lifting off and coming back it was 7 to 8 s in the two planned prints: 30.6 min for 234 turns, 13.0 min for 110 (repo: ADR-004).
- Going the other way on the next lap costs nothing, where the work allows it.
- A lap with its turn back is about one full swing. J4's wires last 11,700 (repo: `docs/electrics.md`): about 47 prints of 250 laps, twice that if every other lap goes the other way (sum).

**A line to the tool ends it before a ring helps.** The hotend's filament comes through a tube from the mast to the tool, past no joint (repo: ADR-007). A ring passes current, not a tube: a joint that keeps turning one way would wrap the tube round the wrist. That is my reasoning, not tried in the simulator. The same holds for a glue hose, an air hose or welding wire. Only a tool that lives on the mount's 24 V and CAN alone could use a joint without end.

**J1: places all round the base**

- J1 has 310° of 360°. The saved tool changes use -125° to 119° (repo: `out/software/turns`, not in git): 4.4 s at 55°/s (sum).
- Without a limit, two places either side of the gap behind the base would be 50° apart instead of 310°: 4.7 s saved a move, and only for places put there. The Jetson and the hard stop are in that gap (repo: ADR-004).

## 3. Other ways than a ring

| Way | Good for | Normal in industry? |
|---|---|---|
| The tool has its own motor | screws, lids, polishing, drilling, winding | Yes. Screwdriver tools with torque control, sanders, lab grippers that turn without end (index) |
| A turntable under the part | beads, prints, scans, polishing round a part | Yes. Welding turns the part on a positioner that runs as one more axis of the robot. A museum scanner pairs a UR10 with a turntable. Printing onto a turning mandrel (all index) |
| A tool that is round about its axis | nozzles, needles, spindles, probes | Yes: nothing can wind |
| A swivel in the tool | knives, rollers, crank knobs | Yes: the drag knife (own) |
| The other way on each lap | beads, layers | Yes, in slicers (own) |
| Turning back in the air | where every lap must go one way | Yes. A 5-axis mill with a limited table lifts, turns back and comes down again (index) |
| Re-gripping | lids, valves | Yes, in research: one arm turned a valve 286° at a time (index) |
| A ring in the tool, not in the arm | a nozzle that leans and turns | RotBot: a 45° nozzle on a slip ring that carries heater and fan (fetched). Welding torches that turn without end on axis 6 (index). Schunk's feed-through at the flange: Ø63, 56 mm high, 0.5 kg, four lines of 1 A (fetched) |

**The pattern:** industry puts the endless turn where the work is, in the tool or under the part. There it carries only what that one job needs. This arm's mount already offers a tool 24 V, 200 W and CAN (repo: `docs/electrics.md`). ADR-004's line 3 says the same.

## 4. What other arms do

| Arm | J1 | J4 | J6 | Source |
|---|---|---|---|---|
| This arm | ±155° | ±170° | ±170° | repo: `arm/arm.toml` |
| EYOU EC05, the same joints | ±175° | ±175° | ±175° | repo: ADR-004 |
| Universal Robots e-Series | ±360° | ±360° | ±360°; without end on the UR3e only | fetched |
| UFACTORY xArm 6 | ±360° | ±360° | ±360° | fetched |
| ABB IRB 1200 | ±170° | ±270° | ±400° as shipped, up to ±242 turns | fetched |
| KUKA KR 6 R900 | ±170° | ±185° | ±350° | index |
| FANUC LR Mate 200iD | not read | ±190° | ±360° | index |
| Franka Research 3, seven joints | not read | not read | last joint ±173° | index |
| Mecademic Meca500 | not read | not read | ±100 turns | index |
| Kinova Gen3 | without end | without end | without end | fetched: its sheet gives the actuators' range as infinite |

- **Only Kinova turns J4 without end.** Where the others give more than one turn, they give it at J6.
- **How.** Most twist cables over a long free length. ABB runs four air lines, ten signals and Ethernet inside from flange to foot (fetched). Kinova's older arm had slip rings of its own make in every joint (index). Its Gen3 runs Ethernet inside and offers the tool 1 A at 24 V (fetched). The UR3e's ring is said to sit between its last joint and the flange (index, a forum). On ABB, endless turning of axis 6 is an option (fetched, a forum).
- **What it is for.** Universal Robots names screwdriving, dispensing and polishing, and says it "removes the need for unwind and reset moves" (fetched).
- **Cable life.** igus rates robot cables for ±180° a metre, the best for ±360° (fetched), twisted five million times (index). This arm twists 1,138° a metre at J4 and 1,502° at J6, and asks 5,000 swings (repo: `docs/electrics.md`). A torch maker claims longer cable life for its endless torch (index).
- **Not found:** how FANUC and KUKA sell endless turning of axis 6; any hobby arm with a ring in J4; any maker's count of cable life at a wrist joint.

## 5. The table

Figures and marks as in section 2. A camera sees half a part at once, so 340° of J6 shows all of it (own).

| Use | Joint | Turns in a job | Turning back costs | Better answer than a ring? |
|---|---|---|---|---|
| Driving a screw | J6 | 12 for an M3 | 100 s a screw by re-gripping, 36 s with a ring; wires worn after 400 to 550 screws | Yes: a screwdriver tool with its own motor, 2 s |
| Lid, vial cap | J6 | 1 to 2 | one re-grip, 5 s | Yes: re-grip |
| Valve, knob, tap | J6 | a quarter to several | re-grip every 340° | Yes: re-grip |
| Winding onto a bobbin | J6 | hundreds | not practical | Yes: a spindle on the bench |
| Wrapping or taping round a bar | J6 | 1 a wrap | 7 to 8 s a wrap | Yes: a taping head with its own motor, or turn the bar |
| Knife, roller, scraper on a closed outline | J6 | 1 a round | 7 to 8 s a round | Yes: a swivel in the tool |
| Part turned before a camera | J6 | up to 1 | none: 340° is enough | No ring needed |
| Bead round a standing part, tool level | J4 in principle | 1 a lap | cannot be done: reach ends at 150° of the round | Yes: a turntable |
| Print or bead leaning over 40° to all sides | J4 or J6 | 1 a layer | 7 to 8 s a layer, or none going the other way | Yes: the other way each layer, or a turntable |
| Print leaning up to 30°, tube walls, vases | none | 0 | none | No ring needed |
| Print with something in the way | J4 | 110 to 234 whole turns back | 11 to 16 % of the print (repo) | Not a ring while a tube hangs on the tool: move what is in the way, or turn the part |
| Polishing, deburring a round part | none with an upright spindle | 0 | none | Yes: the tool's own spindle; the part turns |
| Scanning round a part | J6, if the picture stays upright | 1 a lap | none: 340° is enough | Yes: a turntable; from level the arm sees 150° |
| Stirring, a crank with a spinning knob | none | 0 | none | No ring needed |
| Pick and place, tending, lab handling | J1 swings | under 1: 244° today | 4.4 s for the longest swing | Yes: lay the places out inside the 310° |
| Work right round the base | J1 | 1 a round | up to 5.6 s the long way round | Not on this bench: the gap holds the Jetson and the stop |

## 6. Judgement

**No use on this list makes a ring at J4, or room kept for one, worth drawing the forearm again.**

- **The uses that go round and round wind J6, not J4:** screws, lids, valves, tools that follow their path. A ring at J4 does nothing for them. A tool with its own motor does them 20 to 50 times faster, through the mount as it is.
- **J4 winds only when a tool leans in from all sides by more than about 40°.** There the arm runs out of reach or of J5 first. A turntable gives the reach and the endless turn at once, and no wire of it passes a joint.
- **The one job in which J4's winding was counted is printing,** and the printing tool now hangs on a filament tube. A ring cannot unwind a tube.
- **Room for a ring cannot be sized.** No length is listed for a ring with J4's five thick and fourteen small circuits (repo: ADR-004).

**What would change this**

- A regular job that leans more than 40° to all sides, on a part that cannot be turned, with a strand that may neither stop nor go the other way (continuous fibre, wire), and a tool with no line to the bench. All four at once.
- J4's wires failing the bench's twist test far below 5,000 swings.
- The count ADR-004 left open, how many long ways through the air J4's limit forces, coming out large. Even then the tube is in the way.

**Suggestions, not actions**

- If a hedge is wanted, hedge for a turntable: a place for it on the base plate and a way to drive it from the control board. It costs no metal on the arm.
- Against other arms J6 is the tight joint, not J4: ±170° where ±350° to ±400° is common. Its wires also have the least life. The first screwdriving job should bring its own motor.

## Found in the repo

- **ADR-004 against ADR-007.** ADR-004 counts a ring's only gain in two prints, 16 % and 11 %. ADR-007, written after it, feeds the hotend through a tube from the mast, and ADR-004 does not mention it. With the tube, by my reasoning, that gain cannot be had as written.
- **J1's travel in ADR-004 is out of date.** It says the most is 119°. The saved tool changes go to -125° for the touch probe's holder, 244° in all, as ADR-007 also says. Still inside ±155°.
- **ADR-004's header says the later changes make a ring less needed.** That holds for J4, whose wires rose to 11,700. J6's fell from 9,397 to 7,100, and 5,300 as laid; J1's from 12,841 to 7,900 (`docs/electrics.md`). Section 8 still calls J4's 7,569 the worst; today the worst is J6.
- **ADR-004's tables show the arm as it was:** J2 to -180°, J3 ±155° (now ±150.5°), J1 at 75°/s (now 55°/s). The header says so in general, but names neither J3 nor the wire figures.
- **`facts.md` says Kinova's own papers were not read.** Its own sheet gives the actuators' range as infinite.

## Sources

**Fetched**

- Universal Robots, uses: https://www.universal-robots.com/applications and https://www.universal-robots.com/applications/assembly
- Universal Robots, UR3e: https://www.universal-robots.com/products/ur3e-540/
- Universal Robots, screws with the flange: https://universal-robots.com/articles/ur/programming/ur3-and-ur3e-screw-driving-with-the-tool-flange
- Kinova Gen3 sheet: https://www.kinovarobotics.com/uploads/Kinova_Onepager_Gen3_2024_EN.pdf
- ABB IRB 1200 sheet: https://library.e.abb.com/public/a2343909f52f463794af0380c8525df7/IRB1200%20datasheet_220308.pdf
- ABB forum, axis 6: https://tech-community.robotics.abb.com/t/can-robot-axis-6-continously-rotate/6485
- xArm: https://docs.xarm.ufactory.cc/8.technical_specifications.html
- Schunk DDF 2-031: https://schunk.com/us/en/p/000000000000323034
- igus robot cables: https://www.igus.com/chainflex/robot-cable
- RotBot: https://hackaday.com/2022/10/09/rotbot-adds-a-extra-dimension-to-3d-printing-with-a-twist

**Index only**

- Mecademic, uses and joint 6: https://www.mecademic.com/en/applications and https://resources.mecademic.com/en/doc/MC-UM-MECA500/latest/manual/technical-specifications.html
- KUKA KR 6 R900-2: https://datasheet.sic-components.com/K_6_R900-2.pdf
- FANUC LR Mate 200iD: https://www.fanucamerica.com/cmsmedia/datasheets/LR%20Mate%20200iD%20Series_187.pdf
- Franka: https://frankarobotics.github.io/docs/robot_specifications.html
- Kinova's slip rings: https://www.automate.org/tech-papers/service-robots-use-flat-motors/boa
- UR3e's ring, a forum: https://forum.universal-robots.com/t/rotation-limit-of-wrist3-of-ur5e/37753
- Screwdriver tools: https://onrobot.com/storage/datasheets/screwdriver/datasheet_screwdriver_v1.7_en.pdf and https://elearning.robotiq.com/mod/resource/view.php?id=635
- Sander: https://onrobot.com/us/products/onrobot-sander
- Festo EHMD: https://www.festo.com/us/en/p/rotary-gripper-module-id_EHMD
- Positioner as an axis: https://robodk.com/doc/en/General-Synchronize-Additional-Axes.html and https://www.evsint.com/headstock-tailstock-positioner-long-cylindrical-parts/
- Scanner with a turntable: https://www.igd.fraunhofer.de/content/dam/igd/flyer/kultur-und-kreativ/3d-scanning/2018-10-04_Flyer_CHD_CultArm3D-P_EN_web.pdf
- Printing on a mandrel: https://arxiv.org/pdf/1910.04037
- Winding with a spindle: https://www.amrc.co.uk/files/wp_images/Robotic-Filament-Winding-Capability-PDF2.pdf
- Endless torches: https://www.automate.org/products/abicor-binzel/abirob-cyclone and https://www.automation.com/en-us/products/product10/esab-introduces-aristo-rt-robotic-torches
- Turning back on 5-axis mills: https://www.icam.com/?p=18135
- Re-gripping: https://arxiv.org/pdf/1810.01345 and https://arxiv.org/pdf/2208.11845
- Benchmarks' tasks: https://arxiv.org/pdf/2209.05451 and https://arxiv.org/pdf/2305.05706
- Cobot sales by use, 2019: https://www.robots.com/articles/introduction-to-collaborative-robots
- Desktop arms: https://futurism.com/rotrics-dexarm-robot-arm
- igus, five million twists: https://www.igus.co.uk/info/robotcable-tests

**My sums:** `orbit.py`, `orbit2.py`, `orbit3.py` and `ranges.py` in the researcher's scratch folder `research-rings`, which is not kept. They read `arm/kinematics.py` and the saved paths, and write nothing.
