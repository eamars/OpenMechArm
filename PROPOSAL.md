# OpenMechArm: project proposal

- Date: 2026-12-21. A proposal for the owner to accept, change or reject. Nothing here is built yet.
- **What it is:** a 6-axis arm for learning and AI research, later for OpenTrickler automation and
  non-planar 3D printing.
- **Where it starts from:** the joint study in OpenAutoTurret,
  `Hardware/eyou-6dof-arm.md` (2026-12-21). Its result:
  - a 2 kg arm with about 680 mm reach and about 7.7 kg of its own mass;
  - joints: PHU20-101 (base), PHU20-101 B (shoulder), PHU17-101 B (elbow), RHU14L-52-100 × 3
    (wrist);
  - each arm section held from one side on the joint's own bearing, no extra bearings;
  - CANopen on two buses of three joints; every joint set to close its position loop on the
    output encoder (0x221A = 2).
- **The owner's decisions, 2026-12-21:**
  1. Parts: a printed full-size fit check first, then a CNC service.
  2. Joints: all six in one order. Shipping from Taobao takes about two months, so the mechanical
     design runs beside the simulation, to have the assembly parts ordered while the joints travel.
  3. Software: our own light stack, not ROS 2.
  4. First goal: motion in a safe place, touching nothing. Contact work (OpenTrickler, printing)
     follows once the arm's model of the physical world is good enough.

## 1. Where you stand

Read from your past projects.

| Field | Evidence | For the arm |
|---|---|---|
| Firmware and real-time control | OpenTrickler controller, the rifle computer, the turret's 200 Hz control service with pinned threads | you lead; I build |
| CAN and motor drives | GM6020 and CyberGear on SocketCAN, your CAN hub board, Klipper CAN toolheads | reused directly. CANopen is new, and the turret plan needs it too |
| Control loops, calibration, plant models | the turret's position loop, its simulated servo, inertia and friction identification | the same method, on six axes |
| Electronics | your motor expansion and CAN boards, hand soldering | the wiring is well inside it |
| Vision and local AI | Hailo and YOLO on the turret, the Jetson vision work, a 5090 and a 4090 | the research side is ready |
| CAD and printing | Fusion models of the turret and mounts, your own design rules for printing | you can review any part I draw |
| **Machined parts** | none found | **gap.** Fits, tolerances, drawings and ordering from a CNC shop |
| **Arm kinematics and motion planning** | none found; the turret is two axes | **gap.** Six joints to one tool pose, and its limits |

So the project is about one-third new to you. I carry the two gaps and explain each mechanical
decision with a picture and the numbers, as the study did for loads and bearings.

## 2. Project structure

### 2.1 One description of the arm, used by everything

The main rule of the repository: **the arm is described once**, in one file: link lengths, joint
axes, masses, limits, and which EYOU joint sits where. Everything else reads that file:

- the sizing check (the study's §3 table, as a script instead of a hand calculation);
- the simulator's model;
- the kinematics the planner uses;
- a check that the CAD agrees with it.

Why: the study says "redo the sizing once the links are drawn", and it will need redoing again when
tools are weighed. With one description, a changed length is one edit, and nothing can drift apart
unseen.

### 2.2 Repository layout

```
README.md      what the arm is, its current stage, a map of the rest
AGENTS.md      rules for agents: safety, which machine each job runs on
PROPOSAL.md    this file, until the stages below replace it
arm/           the one description of the arm (§2.1), and the sizing script
Hardware/      plans and supplier data: joints, electronics, bills of material
CAD/           one folder per part: STEP, the drawing for the shop, the STL for a print
Software/
  armd/        the joint service (C++): talks CANopen to the six joints
  planner/     Python: kinematics, paths, the safe zone, recording
  sim/         the MuJoCo model and scenes
docs/          decision records, one per decision
```

- Hardware plans and software decision records stay apart, as in the turret.
- The study and the EYOU datasheet transcription move here, since this repository is now their
  main reader. The turret keeps a link.

### 2.3 The order of work: shipping is the long pole

Shipping from Taobao takes about two months (the owner, 2026-12-21). So the plan is built around
one aim: **the day the joints land, everything else is already waiting for them**: the machined
parts, the electronics, and software that has run for weeks on the simulator.

That also settles the buying question. Two joints first and four later would cost a second two
months. All six at once is right.

```
EYOU answers ──► joint order ──► about 2 months in transit ──► bench ──► assembly ──► first motion
                     ▲                      │
     skeleton CAD ───┘                      │ during the transit:
                                            ├─ mechanical track: detail CAD, printed fit check,
                                            │    CNC order, the assembly parts order
                                            └─ software track: simulator, planner, armd
```

**The mechanical track** (each step ends in something you can see):

| # | Step | Closes when |
|---|---|---|
| M1 | EYOU's 3D models and outline drawings for the three joint types | they are in the repository's working folder and open in Fusion |
| M2 | The wrist layout (§3.1), drawn in real geometry | you have chosen one |
| M3 | Skeleton CAD: six joints placed, links as plain shapes; the arm description gets real numbers and the sizing is re-run | every joint keeps the study's margins. **This is the last check before the joint order is paid** |
| M4 | Detail CAD: base, brackets, flanges, the cable path; a load check per part | every part has its STEP file and its load check |
| M5 | **The assembly parts list:** everything else that must be bought, with where from | you can place the orders. What comes from China joins the joints at the forwarder if it is ready in time |
| M6 | Printed fit check, with printed copies of the joints made from EYOU's models | the printed arm is assembled, the cables pass every bore, every screw can be reached |
| M7 | CNC order | the parts are on their way |

**The software track** runs beside it and needs no hardware until the bench:

| # | Step | Closes when |
|---|---|---|
| S1 | The arm description, sizing script and simulator model, first from the study's numbers, then from M3 | in simulation the arm covers a 250 × 250 mm print area and the trickler positions with no joint at its limit and no self-collision, and you have watched it |
| S2 | The joint interface, the planner and the safe zone, on the simulator | a path file is checked, runs in simulation, and is recorded |
| S3 | armd, built against EYOU's CANopen description file and a simulated joint on a virtual CAN bus | armd brings a simulated joint through start-up, cyclic motion and a fault |

**Once the joints arrive:**

| # | Stage | What gets done | Closes when |
|---|---|---|---|
| 3 | **Bench: the joints alive on the table** | each joint alone on a plate, then all six on two buses, driven by the same planner as the simulator | six joints follow a path rehearsed in simulation, and the measurements of §4.4 are logged |
| 4 | **Assembly** | the machined parts and joints, by EYOU's mounting rules | the arm stands, and its brakes hold it at full stretch with the power off |
| 5 | **First goal: motion in a safe place** | low torque limits, a safe zone, an emergency stop; paths rehearsed in simulation, then run | the arm runs rehearsed paths with nothing in reach, and the log shows how far the real joints differ from the simulated ones |
| 6 | **Modelling the physical world** | calibration, a joint model fitted from the logs, cameras, the scene | its own plan, written when stage 5 closes. OpenTrickler and printing each follow as their own plan |

**Two costs of ordering the machined parts before a real joint is on the table:**
- The parts are designed to EYOU's drawings and 3D models, not to a measured joint. The toleranced
  features on the drawings (the centring diameters, the bolt circles) are the maker's commitment;
  connector positions and cable exits are less certain, so the design leaves room around them.
- With real joints two months away, the printed arm of §3.3 cannot move before the machined parts
  arrive. It stays a fit check.

**Because a missing part costs two months:** order a spare of anything cheap that only China sells
(connector leads, the screws EYOU's table names), and consider one spare RHU14L, which fits all
three wrist positions.

## 3. Mechanical construction

### 3.1 The parts of the arm, from the bench up

| Part | What it does | Made by |
|---|---|---|
| Base plate and pedestal | holds J1 upright. Bolted to the bench or to an aluminium-extrusion table: the stretched arm tips with about 29 N·m, so it must not stand free | CNC |
| Shoulder bracket | sits on J1's output and holds J2 on its side | CNC |
| Upper arm, 300 mm | aluminium tube with a flange at each end, J2 to J3 | tube bought, flanges CNC |
| Forearm, 230 mm | the same, J3 to J4 | tube bought, flanges CNC |
| Wrist brackets | join J4, J5 and J6 | CNC |
| Tool flange | the standard robot pattern ISO 9409-1-50-4-M6 (four M6 on a 50 mm circle, as on a UR3), so bought grippers and tool changers fit | CNC |
| Covers, cable guides, tool mounts | keep dust and fingers out (the joints have no IP rating), hold the cables | printed |

**The first mechanical decision: the wrist layout.** The study sized J4 as a roll along the forearm,
J5 as a pitch and J6 as a roll at the flange. There are two common ways to arrange those three
joints, and they differ in how compact the wrist is, where the arm gets "stuck" (singular poses),
and how the cables run. I will bring both as drawings in the simulator, with a recommendation,
before any part is drawn. It is the one choice that is expensive to change later.

### 3.2 Rules the design follows

- **Each section is held from one side**, straight on the joint's output flange (study §3.2).
- **Rigid and repeatable matters more than perfect.** A link that is 0.2 mm long or slightly
  twisted is fine if it stays that way: the calibration of stage 6 measures the arm as built. So
  only the faces that locate a joint get tight tolerances. That keeps the machining cheap.
- **Every part gets a load check before it is ordered**: the worst case it sees (full stretch,
  2 kg, a fast stop), against what its material and screws carry, as the study did for the
  bearings.
- **Cables are designed, not added.** 48 V, CAN and the safety line run through the joints' bores
  (13, 10.8 and 8 mm). Each joint's rotation is limited in software so no cable twists past what
  it survives. The printed fit check proves the path.
- **EYOU's mounting rules** apply to every joint face: clean faces, the centring step at the
  depth in their table, threadlocker, screws torqued in a cross pattern in three steps.

### 3.3 The printed fit check

- The whole arm at full size: printed links, and printed copies of the six joints made from EYOU's
  3D models, with their bores, bolt circles and connector positions.
- It proves the layout, the reach, the cable path through every bore, and that a tool reaches
  every screw.
- It cannot move: the real joints are in transit. If the machined parts are ever late, the printed
  links can carry the real joints slowly and without payload, after a load check of the printed
  shoulder bracket. That is a fallback, not the plan.

### 3.4 What you will learn on the way

Short, each tied to a real part when it comes up:
- how a part is located (a centring step, a dowel) and how it is only clamped (screws);
- which tolerances cost money and which are free;
- thread depth in aluminium, and when to use a steel insert;
- why anodising changes a fit;
- how to read and check a shop drawing.

I propose to write these down as a design-for-CNC skill, as you did for printing, so the next
agent starts from it.

## 4. Software: control and simulation

### 4.1 Three layers, one interface

```
planner (Python)       paths, kinematics, the safe zone, recording
      │  joint targets down, joint states up, 250–500 times a second
      ▼
joint interface        the one contract
      ├─ armd (C++)    real joints over CANopen, on the arm's controller
      └─ sim (MuJoCo)  simulated joints, on your workstation
```

**The rule: the simulator and the real arm answer the same interface.** The planner cannot tell
which it is talking to. Two things follow:

- everything above the interface is built and tested before a joint arrives;
- **nothing runs on the real arm that has not just run in simulation.** The simulator is the dry
  run for every path.

### 4.2 armd, the joint service

- Runs on a small Linux computer next to the arm (§6), with real-time threads as on the turret.
- Per joint: the CANopen drive state machine (CiA 402), cyclic position targets on a SYNC, and
  telemetry back in the same cycle: output and motor position, velocity, torque, temperatures,
  status.
- **Fails early:** at start it reads each joint's settings and refuses to run one that is not in
  full closed loop (0x221A = 2), has the wrong limits, or reports a fault.
- Holds the last line of safety below the planner: joint limits, speed limits, the torque limit
  (0x6072), and a stop if the planner goes silent.
- The turret's plan needs the same CANopen master for its two EYOU joints. Build it once here as a
  library; the turret uses it later.

### 4.3 The planner and the simulator

- **MuJoCo** as the one physics and geometry engine: it runs on Windows, and gives forward
  kinematics, collision checks and the gravity torque of any pose from the same model.
- **Inverse kinematics** (tool pose to six joint angles): a small solver on top of that model.
- **Smooth paths:** jerk-limited joint moves (the Ruckig library) and straight lines of the tool.
- **The safe zone:** joint limits, a box the tool must stay in, the bench and the arm's own body
  as forbidden volumes. Checked for the whole path before it is sent.
- **Recording:** every cycle's joint states and the camera frames on one clock, saved in the
  LeRobot dataset format, which robot-learning tools read directly. This is the world-model data.

### 4.4 Simulation gets more real in steps

| Step | The simulator knows | Good for |
|---|---|---|
| 1, before the joints arrive | geometry, limits, masses from the datasheets and CAD | reach, collisions, rehearsing paths, sizing |
| 2, stage 3 | each joint's measured behaviour on the bench: following error, friction, the gear's wind-up | believing its torques and timing |
| 3, stage 6 | the arm as built: calibrated lengths and offsets, the joint model fitted from logs | accuracy work: OpenTrickler, printing |

The bench measurements that feed step 2 (from the turret plan's own list): that full closed loop
holds still without hunting; the shortest command period the joints accept on the bus; what the
two encoders report in each mode.

## 5. Manufacturing

| Process | Parts | How |
|---|---|---|
| **CNC service** | base, pedestal, shoulder bracket, four tube flanges, wrist brackets, tool flange | I export a STEP file and a drawing per part. The service quotes online from the STEP. You place the order |
| **Bought stock** | two aluminium tubes, cut to length | the flanges clamp onto the tube, so the cut length is not a precision dimension |
| **Printed** (your printer, ABS) | the fit-check arm, covers, cable guides, tool and camera mounts | designed to your printing rules |
| **Bought hardware** | screws of the grade EYOU's table asks for, dowel pins, threadlocker | one list with the CNC order |

The path of one machined part:
1. Model in Fusion, around EYOU's 3D model of its joint.
2. Load check.
3. Print it; assemble the fit check.
4. Drawing: only the tolerances that locate a joint, plain finish elsewhere.
5. Quotes from two services, then the order.

I will not guess the machining cost: the quotes decide it, and they are free once the STEP files
exist.

## 6. Electrical parts

### 6.1 Before the joint order

All six go in one order (§2.3). Two cheap protections, neither a delay, since EYOU's quote takes
time anyway:

- **EYOU answers in writing first.** The message is drafted in
  [`Hardware/eyou-order-message.md`](Hardware/eyou-order-message.md); sending it is yours. It asks:
  1. price and lead time of RHU14L-52-100, with and without brake;
  2. that the shipped firmware supports full closed loop (0x221A = 2) on RHU as well as PHU;
  3. CANopen in classic CAN frames at 1 Mbit/s, and the shortest command period;
  4. the brakes' holding torque;
  5. mating connectors or cable sets for every joint;
  6. the output encoder's accuracy. It decides whether printing at 0.1 mm is reachable.
- **The skeleton CAD (step M3) re-runs the sizing** on real joint positions and masses before the
  order is paid, because the lengths and offsets set every joint's load.

Worth considering: the turret's two joints (PHU20-101, PHU17-101 B) in the same order. One
shipment, one bench test.

When the joints arrive, each is tested alone on the bench before it is built into anything.

### 6.2 Candidates

| Function | Candidate | Note |
|---|---|---|
| Joints | as in the study, six units | ¥7,025 for J1–J3; the wrist is unpriced |
| 48 V supply | a 600–750 W enclosed supply (Mean Well LRS-600-48 or RSP-750-48 class) | sized in the study |
| Braking energy | a clamp that burns off bus voltage above about 54 V into a resistor | a lowering arm pushes under 100 W back into the bus; the drives trip at 60 V. Ask EYOU whether they sell one |
| 24 V | a small supply for the joints' safety inputs, later the tool | separate from 48 V |
| Emergency stop | a two-channel mushroom button that cuts the 24 V safety line (STO) to all six joints | within reach of where you stand |
| Controller | Raspberry Pi 5 with the two-channel CAN HAT the turret uses | known to you, quirks included. Give it a solid 5 V supply |
| Third CAN bus | a USB CAN adapter | for the tool board, at the tool stage |
| Workstation | your PC | simulation, planning, training; Ethernet to the controller |
| Bus wiring | twisted pair, 120 Ω at both ends of each bus | as on your CAN hub |
| Power wiring | high-flex silicone wire, thicker at the base than at the wrist | sized in CAD against each bore |
| Cameras | one USB camera at the wrist, one fixed on the scene | at stage 6 |

**Left for the stage that needs them:** the tool board, gripper, suction, hotend and extruder; a
leader arm for teleoperation; a force sensor at the flange. The study leaves one question open
there: a Klipper tool board suits the simple tools, but printing needs the arm's own planner to
drive the extruder. It is decided when the first tool is.

## 7. Safety

This is a UR3-class machine: the shoulder can push with about 100 N·m, and a geared joint does not
give when you push back.

- Emergency stop wired before the first joint is enabled.
- First motion at low torque and speed limits, raised only after a stage closes.
- The safe zone enforced in two places: the planner and armd.
- Brakes on every joint that carries gravity (J2 to J5), as the study picked.
- Stay outside the arm's reach while it is enabled.

## 8. Who does what

| I do | You do |
|---|---|
| the arm description, sizing script, simulator model | watch the simulation and say what looks wrong |
| every part in Fusion, with its load check and drawing | review parts as a designer who prints; print the fit check |
| armd, the planner, the recorder | be the hands on the bench: wire, power, replug |
| the EYOU message, bills of material, quote comparisons | send messages, place orders, pay |
| the explanation behind each mechanical decision | decide: wrist layout, link lengths, when a stage has closed |
| bring ideas you did not ask for | push back |

## 9. How to start

In the order that shortens the wait for the joints:

1. **You send the EYOU message** ([`Hardware/eyou-order-message.md`](Hardware/eyou-order-message.md)).
   Their answer and quote start the two-month clock, so it goes first.
2. **I fetch EYOU's 3D models and outline drawings** (M1), with your go-ahead for the download.
3. **I bring the wrist layout** as drawings in real geometry, with a recommendation (M2). You choose.
4. **I build the skeleton CAD and re-run the sizing** (M3). You pay the joint order.
5. **Beside all of it, I build the simulator** (S1): you see the arm move on your PC.
6. **You weigh the tools you already own**, and decide where the arm will stand and what it bolts
   to.

## 10. Known unknowns

- The output encoder's accuracy is not published. Until it is measured or EYOU answers, printing
  at 0.1 mm is a hope, not a plan.
- The wrist joints' price.
- The joints have no IP rating: covers are needed, and printing fumes and powder dust are a
  question for the tool stages.
- An EYOU drive switches off on every fault. The brakes then hold the arm, so brake holding torque
  matters.
