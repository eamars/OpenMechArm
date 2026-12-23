# 010: Power, tool interface, gripper and cameras

- Status: **reviewed 2026-12-22: "go with changes".** The changes are in this text (see the end). The tool's power was made larger
  after that review; the wiring review, the same day (at the end too), went over its wires and fuses. **How warm its converter gets in the forearm is an estimate** until the
  bench test. Answers the owner's five questions. It sets which holes, slots and
  spaces the metal needs, so it comes before the redraw ([`009`](009-next-steps.md)).
- **Closes when** the wiring check and the print-and-build step of 009 pass with these parts in place.
- Marked *(assumed)* where a figure is not from a data sheet, a simulation or a page that was read.
- **Since [`015`](015-covers-cameras-boards.md):** this page is the first arm's wiring, on bought parts. Our own boards later take the place of
  the lever terminals at each T and of the loose parts beside the supply; their places, sizes and threads are in the metal already. Four
  cameras stand on the shoulder and the base plate, each on a cable of its own. All of that is in 015.

![Power and data from the bench to the tool](010/power.svg)

## 1. Power: one trunk, with a T at each big joint

| | How it is built |
|---|---|
| **Trunk** | one 48 V pair, 16 AWG with very fine strands, through the bores of J1, J2 and J3 to the forearm |
| **T at J1, J2, J3** | two three-way lever terminals (WAGO 221-413) in a printed clip, and a short pair to the joint's own plug. The trunk is cut there, so a joint comes off by itself |
| **Wrist** | EYOU's own leads, joint to joint, as they come: J4, J5, J6. Own 5 A fuse at the forearm |
| **Forearm board** | every line is broken here. The wrist's wires wear first; this way they are changed without touching the rest |
| **Data** | CAN A: J1 to J3. CAN B: J4 to J6. **CAN C: the tool and the forearm's board**, never a joint, so swapping a tool cannot disturb one. Twisted pairs, 120 Ω at both ends of each |
| **Safety line** | two channels with their returns, in one socket and out of the next, J1 to J6 |

**Every wire is in one list**, [`arm/wiring.toml`](../arm/wiring.toml): thickness, fuse, plugs, where it runs, what holds it. The bundles in the CAD
and the simulation take their thickness and weight from it. `python arm/wiring.py` checks it; `python arm/wiring.py list` prints
the wires to cut.

**Which wire.** The thin ones are Teflon, 28 AWG, as planned. **The thick ones (16, 18, 20 AWG) are soft silicone wire with strands of
0.08 mm**, not Teflon: common Teflon wire has 19 strands of 0.25 to 0.36 mm, and those break about five times sooner where the
wire is twisted *(hand sum)*. It is the strands that count, not the skin.

**EYOU's manual says the same** on power: a tree for the big joints, a chain for small ones only.

**How others do it.** Read: two humanoids and one open arm. No industrial arm's wiring was found. All three chain
each limb; none gives every motor its own cable from the base.
Unitree's G1 runs power and signals in series through the middle of the joints. Asimov, an open humanoid, has a
power board in the body and one chain per limb, on plugs with two power and two CAN pins. OpenArm has a hub
board and chained motors at 24 V.

**Why a T and not EYOU's chain all the way.** In a chain, J2's circuit board carries the current of everything
after it. EYOU's papers give no figure for how much it may pass on. With a T the question does not arise. The cost
is three pairs of terminals.

**Current, 48 V side.** Simulated: all joints at 120°/s and speeding up at 180°/s², the worst of 20,000 poses, each tool
at its own weight. *(Assumed: gears and iron 70 % efficient, winding loss 40 / 40 / 30 / 10 W at rated torque, 5 W
electronics per joint.)* J1's own current does not pass through J1: its body stands on the base.

| Tool fitted | From the supply | Through J1 | Through J2 | Through J3 |
|---|---|---|---|---|
| Gripper at its limit, 2 kg in all | 8.2 A | 7.4 A | 4.1 A | 2.8 A |
| Hotend, 115 W heater (first Rapido), 0.5 kg | 7.5 A | 7.0 A | 4.8 A | 4.0 A |
| **A later tool at the full 200 W, 0.5 kg** | **8.7 A** | **8.2 A** | **5.9 A** | **5.2 A** |

- These are peaks of a second or less. **Main fuse: 10 A, a 58 V type** (common car fuses are for 32 V). Such a fuse carries 75 % of its
  rating for good and may take half an hour to blow at 135 %, so every wire behind it has to stand 13.5 A.
- **A short:** the supply (Mean Well LRS-600-48) limits itself to 13 to 19 A and shuts down after 3 seconds, until it is
  switched off and on. So a short cannot smoulder, with or without the fuse.
- At full load the last joint still gets 46.1 V; EYOU wants 43.2 V.
- Holding still takes about 50 W without a tool.
- Faster starts cost current: at 600°/s² the reviewer finds 12 A through the base. So 180°/s² is a limit set in the
  controller.
- The emergency stop cuts the trunk, and with it the converter and the heater. The hotend's fan stops too, so a hot
  hotend will probably clog. Accepted.

## 2. Converter: one, 48 to 24 V, on the forearm

**Only 48 V crosses the slip ring.** One 300 W converter sits on the forearm and feeds the tool plug.

**How much power a tool may take: 200 W** (owner: plan for the 115 W hotend and leave room for a stronger one).

| | Needs | Built for |
|---|---|---|
| Today's strongest tool: first Rapido at 124 W with its tolerance, fans, extruder, board | 143 W, 6.0 A | |
| Wires, plug and fuse to the tool | | 160 W for good, 200 W (8.3 A) while warming up: 18 AWG, 15 A plug, 10 A fuse. The board's switch lets go at 9 A |
| Converter | | 300 W, 12.5 A: runs at half its rating today |
| Left for a stronger hotend | | a heater of about 170 W |

| Where | Verdict |
|---|---|
| At the base | no. The tool may take 8 A at 24 V, so two more strong slip ring circuits and a second thick pair through every bore |
| **On the forearm** | **yes.** One serves every tool, the forearm carries off its heat, and the weight is near the elbow |
| In each tool | no. One per tool, and its weight sits where the wrist joint J5 is weakest |

- **The arm is its heatsink (owner).** The brick is screwed flat onto the floor of the forearm's pocket, with a heat pad or
  paste between: 3516 of its 3538 mm² touch aluminium. It cuts neither forearm nor cover, and leaves about 22 mm under
  the cover for its board and the cable. Its four threads go right through the floor.
- **Heat:** 14 W at today's 143 W; the forearm would settle 30 to 40 °C above the room *(estimate)*. At 200 W it is 20 W and 45 to 55 °C. EYOU allows the joints
  surroundings of 60 °C, so **full load for long is too hot beside J3 and J4**. A heater only draws full power while warming
  up. The load test decides.
- A warm forearm grows about 0.2 mm, so the arm warms up before it prints.
- **Type:** a half-brick such as XP Power QSB30048S24: 18 to 75 V in, 24 V and 12.5 A out, 91 %, 61 × 58 × 12.7 mm, 114 g. The same
  size and screw pattern as the 150 W one planned before, so the room and the threads in the forearm stay. Order it without the
  "-T" ending: its holes are then plain and the screws go into the forearm.
- **Its board, our own, on CAN C:** switches and measures the tool's 24 V, makes 5 V for the camera, carries the forearm's
  motion sensor and three fuses: 7.5 A to the converter, 5 A to the wrist joints, 10 A to the tool.
  It also carries the 220 µF, 100 V capacitor that the converter's sheet asks for at its input; it is the tallest part, about 16 mm.
  **The converter is on when its on/off pin is left open**, so the board has to hold the pin down until it is told otherwise.
  On the bench any ready-made converter will do.
- **The hotend's own board must switch at least 6 A, better 10 A.** The common BTT EBB36 Gen2 gives its heater 4 A, too little
  for 115 W. The Fly SHT36 V3's own page says 5 A in one place and 10 A in another: asked before one is bought.
- The safety line's 24 V is a separate small supply on the bench, **on the same UPS as the 48 V supply:** when it falls, every joint lets go.
- **The joints' second power socket is covered.** On J1, J2 and J3 the power block is two XT30 sockets with bare pins side by side, joined
  inside (EYOU's manual draws them so). The T uses one; the other would stand open with 48 V on it. An empty plug goes over it, as the
  two are only 5.8 mm apart and a rubber cap does not fit.

**Slip ring, if fitted:** three circuits of 15 A or more (the trunk's two and the earth) and twelve small ones: three CAN pairs, four for the
safety line, two spare. The wired camera would need a ring with a USB 2.0 channel, which exists in 22 mm.
**No maker's list that was read has this mix**: ATO's 22 mm rings come with 2 × 10 A and twelve small, or 3 × 20 A and four small,
both 40 mm long. So it is a special order, and 55 mm of length is reserved *(assumed)* until a maker answers.

### Earth, returns and braking

- **All returns are tied together, and to earth in one place:** at the supply box, the 48 V return, the safety line's return, the
  controller's and the earth wire. At the forearm board, the 24 V and 5 V returns are tied to the 48 V return, as the converter
  separates its two sides. Without these ties 48 V on the metal would go unnoticed, and CAN C would have no common ground.
- **The earth wire** (20 AWG) goes from lug to lug, one on the metal of every link. It takes the supply's 19 A for the 3 seconds with 26 °C of
  warming. Parts screwed onto a lugged one get a toothed washer under one screw: the metal stays as machined ([`018`](018-tolerances.md) §6), but bare
  aluminium grows a thin skin that a flat face does not reliably break.
- **Each joint's own shell** is earthed by a toothed washer on a bare spot under one of the screws that hold it. A thin wire also runs from pin 3 of its CAN plug to
  the lug beside it, as reference for CAN only: a short would burn it off.
- **Braking** pushes current back. The supply may shut down above 55.2 V, and stay off. So a **diode** behind the supply keeps the
  arm's push away from it, and a **braking module on the arm's side**, set to about 56 V, burns it off before the joints alarm
  at 60 V. EYOU sells one (PD50); its voltage is asked.
- **A UPS in front of the supply** (owner, 2026-12-23), an ordinary mains one of about 2000 VA. It switches over in 10 ms at most, and the supply bridges 20 at
  full load by itself. The stop line's 24 V supply and the computer are on it too. What it covers and what not is in [`016`](016-failure-modes.md) §2.
- **The order along the line: wall, UPS, main switch, supply, diode, main fuse, stop relay, braking module, arm.** The main switch is what makes the arm dead for work on
  the wiring: with a UPS, pulling the wall plug does not.

### When one wire breaks

| Wire | What happens | What must catch it |
|---|---|---|
| Safety line | only the joints behind the break stop | **the controller stops all joints when any one reports a fault or goes silent** |
| Trunk or its return | everything behind it loses power, brakes close | the same; and any joint that reports low voltage |
| CAN | the joints on that line go silent and stop by themselves | the same |
| Earth | **nothing, and nobody notices** | measured from base to tool flange at each service |

### How the wires pass the joints

- **Straight through each bore, bent only just outside, held on both sides.** They twist only between the two holds, 90 to 130 mm.
- **Laid with each joint in the middle of its travel** (J2 at −88°, all others at zero) and **2 mm of slack**, so they wind up equally each way.
- **The bends:** 6 to 8 mm radius where the bundle lies down flat over a bore's mouth, 10 mm elsewhere. Flat means the wires lie side by side
  under a thin strap: over J1 the shoulder joint leaves 9 mm, over J4 the bent J5 leaves 5 mm.
- **How long they last** *(hand sum, good to a factor of ten at best)*: J6 is the worst, with about 7,000 full swings from end to end, or 37,000 half ones.
  J4 follows with 8,300; the others last 11,000 full swings or more. Pouring uses half of J6's travel or less, once per cup; printing with a leaning nozzle
  uses half of it once per layer.
- **Asked of them: 5,000 full swings**, in the sum and in the twist test alike.
- **Changing the wrist's wires means taking the wrist apart as far as J5**, 37 screws: J5 covers the strap over them. The tool plug is soldered on last, as it does
  not pass the bores.
- **No cable maker rates a sheathed cable for this:** igus gives ±180 to 360° a metre, and our joints reach 1900. So loose wires, and the twist test
  below decides.

## 3. Gripper: our own, on a robot motor

| | |
|---|---|
| **Motor** | Damiao DM-J4310-2EC: 24 V, 3 N·m rated and 7 peak, 300 g, Ø57 × 46 mm. OpenArm's gripper uses it |
| **Jaws** | printed, on linear rails, opening about 85 mm, with exchangeable fingers |
| **Spring** | closes the jaws with about 10 N, so a filled cup does not slide when the power goes |
| **Ledge** | under the cup's handle, on one finger: 10 N alone would let the cup tip over |
| **Control** | CAN C. Position with a force limit; the motor's current tells how hard it grips |
| **Supply** | 24 V from the tool plug. Limited to 3 A in software (the motor's peak is 7.5 A) |

- 10 N holds a 0.15 kg cup with about 4 times to spare *(assumed friction 0.3)*. **It does not hold a heavy object**: after a
  power cut that will slip.
- **The alternative** is a bought one, such as DH-Robotics PGC-50-35: 0.5 kg, 24 V, 15 to 50 N, ready to use. It opens
  only 37 mm and speaks RS485. Good for the cup, too small for general objects. The gripper most used in training data
  (Robotiq 2F-85, in DROID) opens 85 mm.

## 4. One interface for every tool

| Layer | What it is |
|---|---|
| **Pattern** | ISO 9409-1-50-4-M6, already on the tool flange. Bought tools and changers fit it |
| **Quick change** | flat face on flat face, two pins, **three captive hand screws** (M6) on ears, 38 mm out, at 55°, 195° and 325°, straight into the aluminium (a worn thread can take an insert), each with a hex socket. Further in, the gripper's motor covers them; the angles leave the nozzle, the camera and the plug free, and room for a key under the extruder |
| **Plug** | one XT30(2+2): 24 V, return, CAN high, CAN low. 15 A power pins, about 1 g |
| **Identity** | each tool answers on CAN C with its own number. The controller loads its weight, tip and limits, and refuses an unknown one. **It will not heat a hotend while the powder job is loaded** |

To change: software switches the 24 V off; pull the plug; three screws, spun by hand and nipped with a 4 mm hex key, as fingers alone do not reach 1 N·m on a knob this small. The CAN end resistor stays on the arm.

**Rigidity**

| | Weight | Height added | Repeats to | Tip error 150 mm out |
|---|---|---|---|---|
| **Two pins, three hand screws** | the tool's plate only | that plate | 0.02 mm *(assumed)* | about 0.06 mm |
| OnRobot Quick Changer | 0.20 kg | not found | 0.02 mm and up to 0.1° | up to 0.26 mm |
| ATI MC-50 | 0.57 kg | 42.5 mm | 0.01 mm | not given |

- Three screws at a light 1 N·m press the faces together with about 2400 N. The middle is cut back so that the rim carries.
  The joint starts to open near 28 N·m if the pressure spreads evenly, and near 17 in its weakest direction, as the screws are not evenly spaced *(hand sum)*; the heaviest tool at full speed makes about 6. Two
  screws were too weak about the line joining them. The flange's own metal holds ×8.6 at J6's limit (stress simulation); the opening of the joint is not simulated.
- For printing, the nozzle is probed again after every change.
- **Not automatic.** A self-locking changer adds weight at the wrist. The ISO pattern keeps that door open.
- **What is left to lift:** wrist joint J5 sets it. Gripper and camera weigh 0.6 kg, which leaves about **1.8 kg** in the jaws, 160 mm out.

## 5. Cameras: one on the toolhead is enough to look, not enough to train

| Use | What it needs | Is one Wi-Fi toolhead camera enough? |
|---|---|---|
| A model that looks and reasons ("where is the cup?") | one sharp still picture now and then | **yes** |
| Training a policy (picture in, motion out) | wrist view **and** a fixed view, steady 15 to 30 pictures a second, joint and gripper readings on the same clock | **no** |
| Training a world model | the same, many hours of it, and the commands sent | **no** |

DROID, a large public robot data set, records two fixed cameras and one on the wrist, with commands at 15 Hz. The
openpi models trained on it take one fixed view plus the wrist view. LeRobot calls 640 × 480 at 30 pictures a second enough
for most tasks.

**Decision**
1. **Now:** the OV5640 board on Wi-Fi at the wrist, plus one USB camera on a mast at the front corner, which sees the
   whole arm and bench.
2. **For training:** a wired global-shutter camera at the wrist, for example RealSense D405: 42 × 42 × 23 mm, 60 g, sees from
   7 to 50 cm, gives depth, and has USB 2.0 modes. Its place, screw holes and cable path are in the metal from the start.
3. **The camera sits on the arm's side of the quick change**, on ears of the tool flange, so it turns with the tool and every
   tool gets it. It sits 70° round from the nozzle and 65 mm out, turned so that its lower edge runs along the flange's ear. There it sees both tools' tips. Straight above
   the nozzle it would hang lower than the nozzle; at 90° the hotend hides the tip.
   **Two limits, measured on the mock-ups:** in a few turns of the wrist it meets the forearm once J5 is bent past 102°, so the planner must
   know its shape; and with it on, the nozzle can lean only 16° towards it (the wired one 13°) before it meets the plate. Flat layers print with it on; for
   leaning ones it comes off.
4. **The gripper is turned so that its jaws open across the camera's view**, and the hotend's blower sits on the far side. The
   camera then looks between the fingers and beside the nozzle with nothing in the way.
5. **Every record** holds pictures, joint position, speed and current, gripper opening and current, the command sent
   and the task in words, all time-stamped.

**Two gaps cameras do not fill**
- **Showing the arm what to do.** Training needs demonstrations, and joints geared 100 to 1 cannot be led by hand.
  OpenArm uses a second, light arm that is moved by hand; DROID used a VR headset. Ours is still to be chosen. It does
  not touch the metal.
- **Touch.** Joint current shows contact only roughly behind such gears. The gripper's motor does better.

## What the metal has for it

Cut in step 5b of [`009`](009-next-steps.md). Every hole for something bolted on is in one list, [`CAD/mounts.py`](../CAD/mounts.py).

| Part | Has |
|---|---|
| Tool flange | ears with three M6 threads, and a second pin hole at 296°, 26 mm out; two M3 for the camera's bracket; two M3 for the plug's holder; two wire slots, level with the floor of the middle: 7 mm wide to the plug, 5 mm to the camera. All from the front |
| Both wrist brackets and the tool flange | the hole over the joint's bore is Ø12: EYOU's lead comes out there with its plug on, 11.6 mm across |
| Forearm | four M3 threads in the pocket's floor for the converter, smooth metal under it |
| Every joint | two screws for what holds the wires on each side of the bore. At the shoulder and elbow joints' backs only EYOU's own M2 threads could take one: asked in the order message, foam tape until then |
| Base | two M3 beside the 40 mm hole for the bush or a slip ring's holder, and two reference pins (Ø4, standing 8 mm out at the front) that a probe on the arm can find |
| Every link | a thread for its earth lug. The metal stays as machined, so the spot is bare already |
| Base plate, upper arm, forearm | two M3, 20.3 mm apart, for a motion sensor board on a printed holder: the board's own holes are M2.5 |

**Bore filling:** J1 30 %, J2 17 %, J3 23 %, J4 and J5 43 %, J6 26 %. With the wired camera J1 36 %, J2 23 %, J3 32 %, J4 and J5 45 %, J6 28 %. J1 carries the
shoulder cameras' two USB cables and their trigger pair since [`015`](015-covers-cameras-boards.md); in the slot of the shoulder bracket's foot the wires lie flat in two
layers for that, 15.6 mm wide when the wrist's cable is there too, in a slot widened from 17 to 20 mm. The limit is 45 %: the common 40 %
is for pulling wires through long pipes with bends, and ours are straight and 60 to 90 mm long. **J4 and J5 are full; nothing more goes in.** This replaces the
figures in [`007`](007-design-review.md) §7.

**The wired camera's USB cable** goes whole as far as the forearm. A sheathed cable does not fit J4 and J5 beside the rest, so from there its
twisted pair goes on alone, and the camera's 5 V comes from the board. Whether USB works over that half metre is a bench test. **It needs a USB isolator on the forearm board:** the trunk's return stands up to 0.34 V higher there than at the base, and
without one that current would look for a way through the USB cable's ground. The Wi-Fi camera needs none of this.

**CAN without a screen.** EYOU asks for screened pairs. On the arm ours are only twisted, about 18 mm a turn: a screen is the first thing to break when a cable is twisted, and
the pairs run beside earthed metal for a metre. The 1.5 m from the supply box to the base is screened. It has to show no error with all
joints speeding up and the heater switching.

## Checks

- [ ] Each drive's speed and torque limits are set to those in `arm/arm.toml`, and the controller refuses to move a joint until it has read
      them back: the hard stops are sized for them ([`009`](009-next-steps.md) step 5a).
- [x] Every wire and plug is rated above the fuse in front of it, and no wire, fuse, end resistor or earth tie is missing (`arm/wiring.py`).
- [ ] **Twist test on the bench:** the wrist's wires in a printed copy of the path through J6, ±170°, by a motor, with the camera running: 5,000 full swings
      must hold, then on until the first wire breaks, which tells when to change them. If only the USB pair fails, the wrist camera stays on Wi-Fi or a small computer goes on the forearm.
- [ ] On the first joint: is its power return joined to its shell? If so, the earth wire carries part of the return current all the time.
- [ ] CAN runs an hour without an error, all joints speeding up and the heater switching.
- [ ] The UPS's plug pulled at the wall, once while the arm holds 2 kg stretched and once while it moves at its set limits: neither the 48 V nor the stop line's 24 V drops out,
      and the computer is told. Then the emergency stop with the safety line
      left connected: the 48 V at the arm is gone as soon as the relay opens.
- [ ] Pulled one at a time, with the arm holding a pose: a safety wire, a CAN pair, the trunk. All joints stop each time.
- [ ] Converter on the forearm (or a plate its size) with the cover on, 30 minutes at the load a long print needs: below 60 °C
      beside J3 and J4. The same during a warm-up at full load.
- [ ] Gripper with the power cut: a full cup stays held, upright, for a minute.
- [ ] Tool taken off and put back ten times: the tip returns within 0.06 mm on a dial gauge.
- [ ] Wrist and fixed camera recorded together with a blinking light: their time stamps agree within one picture.
- [x] Pouring and printing pass in the simulation with the real sizes and weights of both tools.

## For the electrical record, later

- **A short anywhere on 48 V drops the whole arm** until the brakes bite, and the supply then needs four minutes before it starts again (its sheet).
- **The diode** loses about 5 W at full load and needs a small heatsink.
- **Soft start:** the converter stays off until the 48 V is up. A start resistor above about 19 Ω would never get there with the
  joints' electronics running.

## What the review changed, 2026-12-22

- The converter was shown where it cut into the cover and hung in the air: the first test had left out the forearm and its cover.
- The camera had no place to be mounted; 150 mm of free wire does not exist at J6; two hand screws became three.
- Added: who switches the 24 V, the camera's 5 V, the ledge under the cup, and the points for the electrical record.

## Sources, read 2026-12-22

- Chains in other robots: [hollow joints, with the G1 teardown](https://humanoid.guide/hollow-shaft-cable-routing-humanoid-joints/), [Asimov](https://docs.menlo.ai/asimov/1/reference/electronics-and-wiring), [OpenArm](https://roboticscenter.ai/wiki/openarm/hardware).
- Converter: [XP Power QSB300](https://www.xppower.com/storage/portals/0/pdfs/SF_QSB300.pdf). Hotend board: [BTT EBB36 Gen2](https://neo.bttwiki.com/en/docs/board-docs/ebb-series/ebb-36-gen2/). Slip ring: [ATO M220](https://www.ato.com/Content/Images/uploaded/ato-m220-series-miniature-slip-ring-catalog-pdf.pdf). USB slip ring: [Moflon](https://www.moflon.com/pdf/musb_catalog.pdf).
- Heater: [first Rapido, 115 W ±8 %](https://matterhackers.com/store/l/phaetus-rapido-high-flow-hotend/sk/M2VDHFDN), [Rapido 2, 90 W](https://www.3djake.com/phaetus/rapido-hotend-2-hf). Shop pages, seen in search results.
- Changers: [OnRobot](https://onrobot.com/en/products/quick-changer) and its data sheet, [ATI MC-50](https://www.ati-ia.com/library/documents/ATI_MC-50_Manual%20_Tool_Changer_flyer.pdf). Plug: [XT30(2+2)](https://bto.pl/en/pakiety-akumulatorow/komponenty-do-pakietow/zlacza-wtyczki-gniazda/657,amass-xt30-f-2-2-female-connector), from search results.
- Gripper: [OpenArm's motor](https://roboticscenter.ai/wiki/openarm/hardware), [PGC-50-35](https://www.welectron.com/DH-Robotics-PGC-50-35-Collaborative-Electric-Parallel-Gripper), from search results.
- Cameras: [DROID](https://arxiv.org/html/2403.12945v2), [openpi](https://github.com/Physical-Intelligence/openpi/blob/main/examples/droid/README.md), [LeRobot](https://huggingface.co/docs/lerobot/en/cameras), [D405](https://realsenseai.com/products/stereo-depth-camera-d405/).

## What the wiring review changed, 2026-12-22

- No return was tied to earth, so the earth wire protected nothing; braking could have switched the supply off for good. Both put right above.
- EYOU's leads could not have been threaded: their plugs are wider than the holes in the wrist parts.
- The T's were bigger than the bores they had to pass; they are terminals now, fitted on the arm.
- The wiring check let 17 of 30 planted faults through. Since the sixth review it catches 40 of 41, end resistors in the wrong place, loose twists and too much slack
  among them. The one it lets
  through is no failure by its own limit: with the shoulder's wires clamped at zero instead of mid-travel they last 7,400 full swings
  instead of 38,000, and 5,000 are asked.

Sources: EYOU's user manual v1.27 (chapters 2.4, 4, 5.7); [Mean Well LRS-600](https://www.solosatoshi.com/wp-content/uploads/2025/11/mean-well-lrs-600-series-datasheet.pdf);
[Littelfuse blade fuses](https://assets.rs-online.com/v1699472555/Datasheets/f24505588d0e19707e4a6c8b56c60a45.pdf) (the 32 V type; the 58 V one's sheet was not read);
[igus on twist](https://www.igus.com/chainflex/robot-cable); [Teflon wire sizes](https://nepp.nasa.gov/npsl/wire/22759/22759_11.htm);
[WAGO 221-413](https://static6.arrow.com/aropdfconversion/7d028879692ae6a99f6205e344941d36c8db6e58/wago221413en.pdf).
