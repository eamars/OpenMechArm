# What other arms do: the notes behind 015

Read on 2026-12-23. Each fact says how it is known: **read** (the page or the manual's text was read), **summary** (seen only in a
search result's summary) or **memory** (not checked). What was looked for and not found is listed at the end of each part: an empty
answer is not a "no".

The lessons drawn from these notes are in [`015`](../015-covers-cameras-boards.md).

## Part 1: power, data, boards, cameras, lights

### Power and data along the arm

| Arm | Voltage and bus | How it runs along the arm | Where the protection is | Boards that are not drives |
|---|---|---|---|---|
| **Universal Robots UR3** (CB3 series, service manual; read) | 48 V; RS-485 | joint to joint through the hollow joints as loose wires with a small plug on each joint's board: "1 x red wire = 48V DC, 1 x black wire = GND, White and black = bus connector". Only the last wrist joint has a slip ring. The manual has the bus pair twisted "1.5 to 2 full rounds" at each joint against noise | all in the control box: a safety board with two processors, one 5 A fuse for all 48 V, an "energy eater" for braking, a "current distributor". At start-up 48 V is applied for a second as a test | an EMC filter in the base |
| **Kinova Gen3** (user guide; read) | 24 V (20 to 30); Ethernet, 100 Mbit, two channels | one 41-pin flat cable from actuator to actuator carries power and both channels | the emergency stop sits in the power cable and simply cuts the 24 V. Controller inside the base | an "interconnect board" in the base; an "interface module" at the wrist with its own processor, motion sensor, temperature sensors, two lights, two buttons, and 24 V at 0.5 A for a tool |
| **UFactory 850** (online manual; read) | 48 V; RS-485 | two separate bus pairs in the cable to the arm: one for the joints, one for the tool | control box; emergency and protective stops on two channels each | not given |
| **OpenArm 2.0** (its documents; read) | 24 V; CAN, CAN FD at 5 Mbit recommended | the motors' own leads, motor to motor | none on the arm; a computer with a USB adapter | none found |
| **Berkeley Humanoid Lite** (build guide; read) | CAN at 1 Mbit, several lines, each on its own USB adapter | a trunk with a tap to each actuator: XT60 on the trunk, XT30 on the taps. **Lever terminals are used "for easier debugging"; for a permanent build the guide recommends soldering** | not found | none; its own protocol copies CANopen's numbering |
| **mjbots power_dist** (its repository; read) | 10 to 44 V; CAN | one board with six XT30 outputs | on the board: soft start, current limit, energy counting, a soft power switch. Load capacitance up to 4000 µF | this is one. It was first rated to 54 V and then taken back to 44 V |
| **MAB Robotics PDS** (its documents; read) | 10 to 54 V, 50 A; CAN FD | modules side by side: control, power stage, brake resistor, converter | **power stage:** no fuse, the current is measured and the limit set in software; soft start through two 5 Ω resistors, fully on after about 60 ms, then good for 10 mF of load. **Brake module:** 420 W for a moment, switched on when the bus of its power stage rises above a level set in software | this is one |
| **Open Dynamic Robot Initiative, master board** (its repository; read) | up to 30 V in practice; SPI to eight drives, Ethernet or radio to the computer | a star from one board | not found | one board gathers every sensor and drive, with a motion sensor port and a plug for a chain of coloured lights. 1 kHz control over Ethernet, 0.2 ms there and back |
| **Mecademic Meca500** (summary) | 24 V; EtherCAT | controller in the base | in the supply module. On its newer version the emergency stop cuts only the drives, not the logic | not found |

Not found: Franka's inner wiring; the UR e-Series service manual (too large to fetch); xArm's inner wiring; any teardown of Dobot, Realman,
Elephant, AgileX Piper, Unitree Z1, ARX, Galaxea, Standard Bots, Reachy 2 (not searched once the above were in hand); how Kinova's flat cable
passes a turning joint.

### Small boards on CAN, and sensors on links

- **Which arms carry motion sensors.** Kinova Gen3 has one in the base and one in the wrist module, none in the links between (read). Universal
  Robots gives a tool accelerometer and each joint's temperature over its data interface (summary). **No arm was found with one on every link.**
  A 2019 paper uses accelerometers on links to detect collisions where there are no torque sensors (summary).
- **Ready boards to copy from.** The toolhead boards of 3D printers: BigTreeTech EBB36 and EBB42 with an STM32G0B1, an ADXL345 accelerometer, a
  5 A heater switch, a PT1000 input and a port for coloured lights; Mellow SHT36 V3 with an RP2040, a LIS2DW accelerometer and an XT30(2+2)
  plug (both read). **All are 12 to 24 V boards: none may sit on the 48 V trunk.**
- **Classic CAN and CAN FD on one line.** A classic-only device answers an FD frame with an error frame, so "using CAN FD on a legacy CAN bus
  ... will almost certainly not work"; the other way round is fine (HMS; read). Whether EYOU's joints stand FD frames was not found.
- **Stubs at 1 Mbit.** Each under 1 m and all together under 5 m; with several from one point, each under 0.3 m. An end resistor at each end
  even on a short line (Beckhoff's CANopen wiring page; read).
- **How full the joints' lines get** (a sum, not a source): a frame of 8 bytes is 111 to 135 bits. Three joints, one command and one answer
  each, 1000 times a second: 67 to 81 % of a 1 Mbit line. 500 times a second: 33 to 41 %. All six on one line at 1000 a second do not fit.
- **Parts for 48 V.** Electronic fuses rated 60 V (TI TPS1663, TPS2663) leave little room above a line that rises to 56 V in braking; TPS1685
  goes to 80 V and 20 A (summaries).
- **EYOU's braking module PD50** (a seller's page, summary): 24 to 70 V, 50 W built in, 500 W with a resistor added, 75 × 58 × 30 mm, 130 g.
  EYOU's own manual says 550 W, and gives 5 Ω and 50 W as the added resistor for a PHU17 or PHU20 (table 4-4; read). The voltage at
  which it starts was not found.

### Cameras for learning

| Data set or kit | Cameras | Pictures |
|---|---|---|
| **DROID** (read) | two stereo cameras on tripods beside the robot, moved for every scene, and one on the wrist | 1280 × 720, 15 a second |
| **BridgeData V2** (read) | one fixed looking over the shoulder, two webcams moved about, one on the wrist. Most of the data, and the paper's own models, use only the fixed one | 640 × 480, 5 a second |
| **ALOHA** (read) | four webcams: one on each wrist, one in front, one on top | 640 × 480, 30 a second |
| **Trossen's kit** (summary) | high, low and two wrists | 640 × 480, 30 a second |
| **OpenArm 2.0** (read) | a stereo camera behind the chest cover, one in the hand | not given |
| **Kinova Gen3** (read) | a module on the wrist | up to 1920 × 1080 |

What studies found:
- **Moving the camera is the hardest change for a trained model.** "New camera positions are the hardest to generalize to while new backgrounds
  are the easiest" (Xie and others 2023; summary).
- **Telling the model where the camera is wins much of it back,** in one simulated test with cameras looking on from outside: with the
  camera's place given as an input, one model's success on a lifting task rose from 33.6 to 60.6 %, another's from 19.6 to 54.4 %. Without it, models "infer camera pose using visual cues from static backgrounds",
  which fails when the scene changes ("Do You Know Where Your Camera Is?", 2025; read).
- **A camera on the hand helps as well as one looking on** (Hsu and others 2022; summary).
- **Calibrating with a chequered board did not hold up** over DROID's many sites: the places had to be corrected afterwards and were checked
  with a network that finds the robot in the picture (read).
- What world models are trained on: one maker's data is first-person video from the robot's own head at 30 a second with the joint angles
  beside each picture; NVIDIA's has a three-view version for robots (summaries).

Cameras to buy: small USB cameras with a global shutter and a trigger input exist (Arducam's OV9782, about 90 pictures a second when triggered; e-con's AR0234);
RealSense D405 has a global shutter (summaries). Several cameras on one USB hub fail for lack of bandwidth: one guide says two per hub at most (summary).

Not found: any published height or angle for cameras fixed to an arm's own base; how DROID keeps its cameras in step.

### Lights and marks that cameras use

- **Professional trackers** light infrared LEDs (850 nm) only while the cameras' shutters are open and tell them apart by which pictures each is
  lit in; exposure 0.4 to 0.75 ms (OptiTrack; read).
- **Meta's hand controllers:** the lights are matched by their pattern, starting from where the controller is expected to be, with at
  least four needed. The article does not say whether the lights also blink a code. Ceiling lamps are sometimes taken for LEDs (Meta; read). **An arm always knows where its links are**, so the same
  matching applies.
- **A printed mark on every link** gives the camera's place and the joint angles from one picture ("Fiducial Exoskeletons", 2026; its summary read).
- **A small ready example:** the Crazyflie marker deck: four 850 nm LEDs, a receiver for the cameras' sync flash and a small processor (summary).
- **Status lights on arms:** a ring at the base on Universal Robots' UR20, at the flange on some Doosan arms, two at the wrist on Kinova's, there
  "as useful visual reference cue for the orientation of the wrist" (UR and Doosan: summaries; Kinova: read).
- **Not found: any study of lights or marks on the robot helping or harming a trained model.** Related: models do pick up on such side cues
  (the background, above), and some work repaints the robot in the picture to make models carry over between robots (summaries).
- From memory, not checked: common colour webcams filter infrared out, so 850 nm lights show only to cameras without that filter; a dimmed LED
  makes stripes in a rolling-shutter picture.

### Sources, part 1

[UR3 service manual](https://www.crossco.com/wp-content/uploads/2019/07/Universal-Robots-3-Service-Manual.pdf),
[Kinova Gen3 user guide](https://www.kinovarobotics.com/uploads/User-Guide-Gen3-R07.pdf),
[UFactory 850](https://docs.850.ufactory.cc/3.controller_electrical_interface.html),
[OpenArm](https://docs.openarm.dev/setup/openarm-setup/can-setup),
[Berkeley Humanoid Lite](https://berkeley-humanoid-lite.gitbook.io/docs/getting-started-with-hardware/building-the-robot),
[mjbots power_dist](https://github.com/mjbots/power_dist),
[MAB power stage](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/power_stage.html) and [brake resistor](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/brake_resistor.html),
[ODRI master board](https://github.com/open-dynamic-robot-initiative/master-board),
[BigTreeTech EBB](https://github.com/bigtreetech/EBB), [Mellow SHT36 V3](https://fly-docs-next.pages.dev/en/docs/ProductDoc/ToolBoard/fly-sht36/sht36_v3),
[HMS on CAN FD](https://www.hms-networks.com/tech-blog/blogpost/hms-blog/2023/11/13/can-vs-can-fd-compatibility),
[Beckhoff on CAN wiring](https://infosys.beckhoff.com/content/1033/cx7051/14426959883.html),
[TPS1685](https://www.ti.com/product/tps1685),
[DROID](https://arxiv.org/html/2403.12945v2), [BridgeData V2](https://arxiv.org/html/2308.12952), [ALOHA](https://ar5iv.labs.arxiv.org/html/2304.13705),
[camera position hardest](https://arxiv.org/abs/2307.03659), [Do You Know Where Your Camera Is?](https://arxiv.org/html/2510.02268v1),
[see from their hands](https://arxiv.org/abs/2203.12677),
[OptiTrack active markers](https://docs.optitrack.com/virtual-reality/active-marker-tracking),
[Meta on LED matching](https://developers.meta.com/horizon/blog/tracking-technology-explained-led-matching/),
[Fiducial Exoskeletons](https://arxiv.org/abs/2601.08034),
[Arducam OV9782 trigger](https://docs.arducam.com/UVC-Camera/Appilcation-Note/External-Trigger-Mode/OV9782-Global-Shutter/).

## Part 2: structure, making, accuracy

Here **read** means read through a tool that reports what a page says; where two readings of one maker disagreed, both are given.

### What the links are, and how joints are held

| Arm | Links | How a joint is fastened | What it reaches |
|---|---|---|---|
| **Universal Robots e-Series** (service pages; read) | cast housings and tubes | small joints by screws, large ones by a clamp ring. M3 and M4 only: 0.9 to 1.3 N·m at the wrist, 2 to 3 N·m on the UR3e's large joints, 4 N·m (one page: 5) on the clamps. "Always use new pre-coated screws when possible"; old thread lock is cut out of the holes first. Marks on both halves must line up. Zero is set with a spirit level by hand, or better by bolting two robots together | repeats to 0.03 mm (memory) |
| **Kinova Gen3** (user guide; read) | a carbon fibre shell that is the structure | not given; "none of the components of the robot are field replaceable" | 7.2 kg, 2 kg at 891 mm; no brakes |
| **Mecademic Meca500** (manual; read) | machined aluminium, controller in the base | not given | repeats to 0.005 mm; 0.5 kg payload |
| **Berkeley Blue** (paper; read) | **printed plastic shells that are the structure**, each clamped by two bolts | | repeats to 0.9 to 2.2 mm. The shell with its coupling is as soft as the belt drive. The authors want a fibre-filled shell "to avoid long-term structural creep", and say "repeatability could improve with output joint encoders". 66 hours to build one |
| **OpenArm 2.0** (its documents; read) | bought motor modules, metal parts ordered from an on-demand machining service, printed covers | nearly all M3. "Motors with cross-roller bearings are used in joints supported on one side" | 5.5 kg, 4.1 kg payload, 606 mm. Repeatability not stated |
| **Dummy-Robot** (its page; read) | machined aluminium, bought harmonic gears, stepper motors | one line of four wires through all joints; power wires soldered, which the author calls "inconvenient" and means to replace by a plug | zero is found by driving gently into a stop, then refined from the motor's encoder |
| **SO-100 and SO-101** (their page; read) | all printed, hobby servos | | SO-101's listed changes: wiring, easier assembly, new motors on the leader arm |
| **AR2 to AR4** (summaries) | machined aluminium or printed, steppers and belts | | over five versions: encoders added, more precise gearboxes, homing switches replaced by Hall sensors |
| **PAROL6** (its page; read) | printed | | 5.5 kg, 408 mm, 0.1 mm claimed |

What changed between versions:
- **OpenArm 1.0 to 2.0:** "The arm structure, motors, and electronics are the same". Changed: the gripper, one wrist bracket, the printed cable
  holders at J4, a cover, and the covers round the new head camera. Covers printed before a camera mount changed "can interfere with the camera
  mount" and are printed again (read).
- **SO-100 to SO-101:** wiring (read); a seller's comparison names wires breaking at one joint and travel limited by them (summary).
- **AR4's last version:** the homing switches, at the request of teachers using it (summary).

Not found: how Franka, Fanuc CRX, Dobot, Realman, igus, Unitree Z1, AgileX Piper or Trossen fasten a joint to a link; how any commercial arm
builds its hard stops.

### Accuracy, shaking, warming up

Arms of 440 to 900 mm reach, as their makers or sellers state them (mostly summaries):

| Arm | Weight | Payload | Reach | Repeats to | Controller |
|---|---|---|---|---|---|
| UFactory xArm 6 | 12.2 kg | 5 kg | 700 mm | 0.1 mm | box |
| UFactory Lite 6 | 7.2 kg | 0.6 kg | 440 mm | 0.5 mm (one source 0.2) | in the base |
| UFactory 850 | 17 to 20 kg | 5 kg | 850 mm | 0.02 mm | box |
| AgileX Piper | 4.2 kg | 1.5 kg | 626 mm | 0.1 mm | built in |
| Unitree Z1 | 4.3 to 4.5 kg | 2 to 3 kg | 740 mm | about 0.1 mm | |
| Realman RM65-B | 7.2 kg | 5 kg | 610 mm | 0.05 mm | in the base |
| Dobot CR3 | 16.5 kg | 3 kg | 620 mm | 0.02 mm | box |
| Franka Research 3 | about 18 kg (memory) | 3 kg | 855 mm | under 0.1 mm | box |
| Kinova Gen3, 6 joints (read) | 7.2 kg | 2 kg | 891 mm | not stated | in the base |
| **Ours, as drawn** | 9.7 kg | 2 kg | 680 mm | nothing measured. Worked out: lost motion at the nozzle 0.06 mm as a rule, 0.14 at worst ([`014`](../014-printing-loads-and-accuracy.md)) | proposed: in the base |

- **Repeating is not being right.** A Meca500, which repeats to 0.005 mm, was on average 1.272 mm from where it was told to be before
  calibration and 0.271 mm after. The model had 34 values, one of them a joint's give under gravity; the arm ran half an hour first. The
  calibration tool: three precision balls on the flange, a probe of three dial gauges, a coupling that seats the probe the same way each time; a
  laser tracker only checked the result (Rolland, Bonev and others 2026; read).
- **Universal Robots** calibrates at the factory by bolting two robots together; "if a joint is replaced on a calibrated robot the calibration
  is no longer valid" (read).
- **Shaking.** A UR5e with 5 kg shakes at 6.7 Hz stretched out and 15 Hz folded; "mechanical flexibility comes primarily from gear flexibility
  in the joints". Shaping the commands, changing with the pose, cut what is left by 79 to 89 % for 34 to 74 ms of delay (Thomsen and others
  2019; read). A later comparison: that shaping cut 98 % but followed the path about seven times worse; a model-based filter cut 87 % and
  followed the path 22 to 29 % better (Pereira and others 2024; its summary read).
- **Warming up.** A UR5 drifted 0.07 mm over eight hours from cold (read). Small Fanuc and KUKA arms scattered by 0.27 and 0.15 mm cold and
  under 0.005 mm after four hours; an ABB arm's scatter fell from 0.15 to 0.05 mm with a model of its temperature (summaries).
- **An encoder on the output:** Blue's authors want one; Dummy-Robot chose the motor's on purpose for finer steps and homes against a stop.
  A measured before and after in an arm like ours was not found.

### Covers, plugs and wires

- **Plastic under a screw that holds metal.** In a 2026 master's thesis with a car maker, PC-ABS under an M6 screw keeps "approximately half" of its
  clamping force after 1000 hours at 23 °C, and shows "severe clamp load decay" at 60 °C. The figures are simulated (read).
- **The usual cure is a metal sleeve** in the plastic, as long as the plastic is thick or slightly less, with the screw's head bearing on both (a
  sleeve maker's paper; read). **The other is the cover having screws of its own**, which is what Universal Robots does: joint to joint is
  metal on metal, and lids and seals are separate (read).
- **Kinova** advises that a tool's own interface "be machined from solid aluminium", a printed one only "where no payload will be attached" (read).
- **Plugs without a latch came loose.** On OpenArm, the unlatched power-and-CAN plugs on the smaller motors came loose "after about half a day of
  use"; the larger motors, whose plugs latch, had none. A cable or plug failed about every 2 hours as delivered, about every 20 hours after ties
  and silicone, and it is not solved at the last joint and the gripper (its issue 660; read).
- **Wires near a turning part.** On OpenArm a motor's wires "caught on a bolt" beside its output and broke; the fix was another route and a
  changed cover (issue 309; read). Elsewhere insulation wore through at one sharp bend under the covers and shorted; the owner took covers off
  "to give the cables more room" (issue 468; read).
- **How much twist a cable stands.** Robot cables are rated for 180 to 360° per metre. Twist per metre is the joint's swing divided by the free
  length between the two clamps, so a joint that swings 180° each way needs 0.5 to 1 m of free cable (an article citing the cable maker; read).
  Ours swing 155 to 170° over 0.09 to 0.13 m, four to ten times that: no sheathed cable is rated for it, which is why
  [`010`](../010-electrical-and-tool-interface.md) uses loose fine wires and a twist test.
- **"Thread it first, join it second":** wires go through a bore before their plugs go on (the same article; read).

Not found: how any commercial arm vents its covers, builds its wrist cover, or how often covers come off in service.

### What builders report

- **OpenArm's tracker** is the best evidence found for an arm of bought modules and own brackets, and its failures are wiring: the three above,
  and setting zero by hand, which was "prone to human errors" and was replaced by a script (issue 323; read).
- **Dummy-Robot's author** calls his machined arm with harmonic gears costly and hard to copy, and announced a printed version (read).
- **Berkeley Blue:** 66 hours to assemble one arm, parts for 3,328 dollars each in a run of 77 (read).
- **What a machine shop accepts** (a machining marketplace's guide; read): "three or four setups is often acceptable"; "to achieve maximum
  relative positional accuracy, two features must be machined in the same setup"; pockets up to four times as deep as wide; inside corners
  rounded by at least a third of the pocket's depth; threads at least 1.5 diameters long; plus or minus 0.1 mm without a drawing.
- **What a gear maker asks of the screws** (a catalogue copy; summary only): class 12.9, and flat washers under every screw whose head sits on
  aluminium.
- **A table clamp moves.** Kinova: it "may affect repeatability and accuracy, since the base may move" (read).

Not found: any builder's account of a machine shop pushing back on an arm's part; part counts and quotes for an arm like ours.

### Printing with an arm

| Who | Arm | What happened |
|---|---|---|
| Kubalak and others 2016 (read) | ABB IRB 1200, own extruder, 2.25 mm nozzle | 20 to 40 mm/s; small parts stayed soft and needed 20 s between layers |
| Nayyeri and others 2023 (read) | KUKA KR10 | moves sent one at a time over the network do "not result in smooth and continuous movements": the whole path has to run in the robot's controller. A stock printer board could not run the extruder at a commanded speed, so its firmware was rewritten |
| A master's thesis, 2021 (read) | ABB IRB 120, a printer board beside it | "the results of the 3D printed objects are not satisfactory": extrusion commands did not arrive in time with the motion |
| A student project, 2017 (read) | ABB IRB 1200 | 0.4 mm layers at 40 mm/s worked; on circles "the robot cannot move such close distances without hiccups" |
| Zhang and others 2021 (summary) | | near a singular pose a smooth path becomes jerky joint motion, and the plastic comes out too thick and too thin |
| A UR5 study, 2024 (read) | UR5 | called "well suited" for printing: drift over 8 hours 0.03 to 0.07 mm. Only one point was measured, standing still |

**Not found: any arm of this size printing with a measured accuracy near 0.1 mm.** Every case is an industrial arm laying thick beads, or a
hobby arm without figures.

### Bases, and cameras on the product

- **Coming back to the same place is done with pins:** Mecademic recommends "three kinematic positioners" under the base; Universal Robots' large
  bases have a round hole and a slot for two Ø8 pins "if accurate remounting is required"; Kinova offers two shoulder screws (all read).
- **Controller in the base:** Kinova, Mecademic, UFactory's Lite 6, Realman (read or summary).
- **Where the cameras sit:** OpenArm's on aluminium frame pillars, chosen because they make it "easy to adjust dimensions and add cameras or sensors";
  Trossen's high and low ones on a frame clamped to the table; Kinova's and SO-101's on the wrist (read).
- **One study compared places** on a walking robot's arm: a camera at the middle of the arm's base, and one on the wrist, had the arm in the
  way of the gripper; one beside the arm, at a set height, turning with the arm, gave a usable view (2022; read; no figures).
- **Not found: any small arm sold with cameras on its own base or on a mast on it.**

### Sources, part 2

[UR e-Series torques](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-joint_replace/e-series/torquevalues.htm),
[screw assembly](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-joint_replace/e-series/assembly_screw.htm),
[clamp assembly](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-serv-man/E-series/serv-man-clamp-assembly.htm),
[two-robot calibration](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-serv-man/E-series/serv-man-dual-calib.htm),
[securing the arm](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/guide-inst_man_e-series/securing_arm.htm),
[Berkeley Blue](https://ar5iv.labs.arxiv.org/html/1904.03815),
[Meca500 manual](https://uploads.unchainedrobotics.de/media/file_upload/Meca500-R4_User_Manual_9.3_cac96a56.pdf),
[OpenArm 2.0](https://docs.openarm.dev/hardware/openarm-2.0/general) and [its changes from 1.0](https://docs.openarm.dev/hardware/openarm-2.0/upgrade-from-1.0),
OpenArm issues [309](https://github.com/enactic/openarm/issues/309), [323](https://github.com/enactic/openarm/issues/323), [468](https://github.com/enactic/openarm/issues/468), [660](https://github.com/enactic/openarm/issues/660),
[Dummy-Robot](https://github.com/peng-zhihui/Dummy-Robot), [SO-100 and SO-101](https://github.com/TheRobotStudio/SO-ARM100), [PAROL6](https://github.com/PCrnjak/PAROL6-Desktop-robot-arm),
[calibration with balls and gauges](https://espace2.etsmtl.ca/31044/1/Bonev-I-2025-31044.pdf),
[UR5e shaking](https://scitepress.org/PublishedPapers/2019/78345/pdf/index.html), [shaping against a model-based filter](https://par.nsf.gov/biblio/10537874),
[UR5 for printing](https://www.mdpi.com/2076-3417/14/21/9845),
[plastic under screws, thesis](https://odr.chalmers.se/bitstreams/273044b7-21b7-4b1f-b314-3341d8974866/download), [sleeves in plastic](https://www.spirol.com/resources/white-papers/how-to-ensure-bolted-joint-integrity/),
[cables through hollow joints](https://humanoid.guide/hollow-shaft-cable-routing-humanoid-joints/),
[machining guide](https://www.hubs.com/knowledge-base/how-design-parts-cnc-machining/),
[Kubalak](https://utw10945.utweb.utexas.edu/sites/default/files/2016/107-Kubalak.pdf), [Nayyeri](https://www.avestia.com/CDSR2023_Proceedings/files/paper/CDSR_216.pdf),
[thesis, ABB IRB 120](https://www.diva-portal.org/smash/get/diva2:1556281/FULLTEXT01.pdf), [student project](https://www.novia.fi/assets/Projectsites/EPS/projects/EPS-2017/Final-Report-3D-Printing-with-Robotic-Arm.pdf),
[Trossen's stationary kit](https://docs.trossenrobotics.com/aloha_docs/1.0/getting_started/stationary/hardware_setup.html),
[camera places compared](https://ar5iv.labs.arxiv.org/html/2209.10314).
