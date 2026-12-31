# Setting and checking the arm's zeros with less work: a study

- **Asked:** How can the arm set and check its zeros with less work, and never crash at the probe's holder?
- **Came out:** Recommended: the pins stay for rare use, and before its first tool the arm checks itself by gravity, by a slow and weak first fetch and by the wrist camera's picture of a mark. The owner chose [magnet marks and the touch probe](../README.md) for v2.
- **When:** 2026-12-28

Researcher's report, 2026-12-28. Nothing in the repo was changed. Each claim carries its source: **[repo: file]** read there; **[web n]** fetched from source n at the end; **[web n, summary]** only a search engine's summary of that page was seen; **[sum]** my own sum from the repo's figures and `arm/kinematics.py`; **[known]** my general knowledge, not checked.

## The question

How can the arm set and check its joints' zeros with less work for the operator, and surely enough that a wrong zero never ends in a crash at the touch probe's holder? The way has to work with the bare flange, before any tool is taken. [repo: docs/todo.md]

## Where the arm stands

**What sets a zero.** A Ø4 pin through a round hole and a slot 4.00 to 4.03 mm wide. The operator presses "It is in: this is zero"; the joint takes that place as 0 and saves it. [repo: zeroing.md, accuracy.md] The joint knows one homing method only, 35, "the current position is zero": none to a switch or a mark. [repo: communication manual v1.12, 4.7.4] The arm cannot feel the pin. The page offers the button only while the joint reads within 10° of its pin. [repo: zeroing.md]

**What keeps it.** An absolute sensor on each output, 19 bits, no battery. The control board keeps where each joint last stood. No real joint has shown it yet. [repo: joints.md, zeroing.md]

**How exact the pin is.** ±0.033° at J1 to ±0.057° at J6 [sum, from arm/tolerance.py]; 0.26 mm at the tool with all six. [repo: zeroing.md]

**What the arm notices before its first tool** [repo: zeroing.md, arm/buses.toml]: a joint past its travel; a joint that wakes more than 1° from where it stood on its brake (8° and more if it was driven); a shoulder or elbow more than 8° beside gravity; a new control board.

**What nothing sees:**

1. A link that slipped on its joint, or a joint turned in its seat: the sensor inside says the same. At J1, J4, J5, J6 by any amount; at J2 and J3 below 8°. [repo: zeroing.md]
2. "This is zero" pressed with the pin not in, or forced in: up to 10° at any joint. [the arm cannot feel the pin, repo: zeroing.md; the conclusion is mine]
3. A spare or re-zeroed joint that wakes within 1° of the old one. [repo: zeroing.md]
4. Anything, when the control board lost its own power in a move: nothing is compared then. [repo: zeroing.md]

**In millimetres at the bare flange** [sum; flange pointing down, one branch of the inverse kinematics]:

| Joint | mm per degree over the probe's holder | The same at a bench holder | Error that makes 1 mm at the probe's holder | Largest error nothing sees today | At the probe's holder that is |
|---|---|---|---|---|---|
| J1 | 3.6 | 6.3 | 0.28° | 10° (pin not in) | 36 mm |
| J2 | 3.9 | 6.3 | 0.26° | just under 8° | 31 mm |
| J3 | 6.0 | 5.5 | 0.17° | just under 8° | 48 mm |
| J4 | 0.3 to 0.8 | 1.2 | 1.3 to 3° | 10° | 3 to 8 mm |
| J5 | 1.6 | 1.6 | 0.63° | 10° | 16 mm |
| J6 | 0: it only turns the flange | 0 | none | 10° | a lever end meets a stud from about 2° [repo: tool-change.md, case 23] |

**How far a link can slip with nothing broken.** An M3 has 0.2 mm of room in its 3.4 hole. Over the screw circles of ring and output together that is 0.64° at J1 and J2, 0.73° at J3, 0.88° at J4 to J6; twice that if the screws stood at the far end of their room. [sum, from arm/tolerance.py's screw table] At the probe's holder: 2.3 mm from J1, 2.5 from J2, 4.4 from J3, 1.4 from J5.

**What the holder takes.** It forgives 1 mm; the bevelled mouths catch 1.75. At 2 mm the simulated arm mostly "goes up again without the tool"; a lever end on a stud presses with up to 300 N and leaves a flat. [repo: tool-change.md] The flange comes in at 200 mm/s to 60 mm above the tool, then at 15 mm/s. [repo: sim/apps/tool_change.toml] The probe's holder stands low, under the camera yoke's path and beside the control board's box. [repo: CAD/dims.py, mechanics.md]

**So the gap:** one slipped link at J1, J2 or J3, inside its screws' room, already puts the flange past the mouths. A larger unseen error, 30 to 50 mm, meets the surroundings at full speed.

**Two things follow, and they decide the rest.**

- **The arm needs no homing at each start.** Switches and index marks find a place that power-off loses. This arm, by paper, loses nothing. What it lacks is a check that nothing has *changed*.
- **For the probe's pickup only change counts, not truth.** The arm goes back to joint angles it has been at. So a check may compare with a *remembered* reading, which needs nothing mounted exactly, only firmly. A zero taken anew from its pin puts the link back where it was, so the remembered reading stays good.

## How others do it

| Who | How the zero is set | How it is kept | How exact | Operator's work | On the arm |
|---|---|---|---|---|---|
| **KUKA** | a probe (EMD) screwed onto a gauge cartridge at each axis; the axis is driven slowly across a V-notch; scratch marks give the start. Again after a collision or a gear change [web 1, 2, summaries; third-party pages] | counts in the controller [known] | ±0.1° with the probe, ±0.5 to 1° by feel [web 1, summary; a blog's figure] | fit the probe six times | notch and cartridge on every axis |
| **FANUC** | by jig, by witness marks at 0°, one axis alone, or "quick" from a stored reference [web 3]. **Vision master recovery:** a camera finds a grid before a repair and again after it; the mastering is restored by itself [web 4] | absolute coders on a battery; lost when it dies [web 3] | ±0.1° named [web 3; a blog] | marks by eye; none with vision | marks; a camera for vision |
| **ABB** | **Axis Calibration:** a bushing on every axis, the operator pushes in a pin tool, the robot drives the axis until the tools touch, several times [web 5]. Older: a sensor kit, the "Calibration Pendulum" [web 6, summary], which reads gravity [known] | counts on a battery [known] | no figure [web 5] | one pin tool per axis; the robot does the touching | a bushing on every axis |
| **Universal Robots** | after a joint is changed: by spirit level and two bolts in the tool holes, or, recommended, two robots bolted together that measure each other [web 7] | "true absolute encoders" [web 8, summary; staff reply in a forum] | not stated | level and eye, or a second robot | nothing |
| **EYOU's EC arm**, our joints | jogged to its zero pose by eye, then "Calibrate zero point" [repo: ec-arm-manual v1.1, pages 78 to 81] | the sensors we have | not stated | by eye | nothing named |
| **AR4** (hobby) | a limit switch on each joint, found at every start; hall sensors at J1 to J3 in its last version; a digital level to trim [web 9, summary] | nothing [known] | not found | none daily | six switches, wired |
| **PAROL6** (hobby) | homing at every start; inductive sensors at joints 1, 4, 6; the place comes from the CAD [web 10, summary] | nothing | 0.1 mm repeat claimed | set the sensors once | six sensors, wired |
| **Niryo Ned2** | each axis driven to its end, 20 to 30 s, before any use [web 11, summary] | nothing | not found | clear the space | nothing |
| **Dobot Magician** | tilt sensors on rear arm and forearm, set once lying level; the base swings to find its place [web 12, summary] | the tilt sensors | not found | none daily | two tilt sensors |
| **SO-101, Dynamixel arms** | an absolute magnetic sensor on each output, 0.088° a step. Once: the arm held in a middle pose, each joint swept by hand [web 13, 14; the SO-101's sensor is known, not checked] | the sensor, as ours | 0.09° at best | once, by hand and eye | nothing more |
| **OpenArm** | placed near zero by hand, or each joint led to its stop, then a script [web 15, summary; two guides that differ] | one motor turn only [known] | not found | by hand at each loss | nothing |
| **Research** | the flange held in a printed ball socket, or a probe on three balls, and a fit finds the zeros: 10 mm down to 0.2 mm on Franka and KUKA cobots [web 16]; ten times better on a small FANUC [web 17, summary] | | 0.2 mm | once | a ball, a plate |

**What this says.** The large makers keep an absolute count and re-master only after a collision or a repair: a mark by eye first, then a mechanical or optical reference. Hobby arms home at each start because they keep nothing. This arm keeps its place like the first group. What it can take from them is the *driven touch* (ABB, KUKA) and the *remembered picture* (FANUC), not the switch.

## The candidates

| | Needs: metal, boards, wires | How exact | Sees 0.2° before any tool? | When it is wrong |
|---|---|---|---|---|
| 1. Limit switch, or driving to a stop | six switches, or nothing | stops: about 1°; J4, J6 have none [repo: zeroing.md] | no | a wrong zero, silently |
| 2. Hall or optical index at each joint | six sensors and marks on metal; a plug and an input on each T board; four wires more through J4 and J5 | hall 0.05 to 0.1°, optical 0.02 to 0.05° [known; web 18 is weak] | yes, after each joint has swept past its mark | a moved magnet: false alarm |
| 3. Gravity, as a remembered difference | firmware | 0.5 to 1° [sum, from web 19] | no; J2 and J3 only | a loose board: false alarm, as today |
| 4. Fixed cameras on the links' lights | software | 0.04 to 0.07° [sum, from ADR-001's untried 0.3 mm] | J1 to J3 perhaps; not J4 to J6 | skin off and on: false alarm |
| 5. **Wrist camera on a mark at the probe's holder, remembered** | a printed or engraved mark; software | about 0.4 mm [sum, known; not tried] | **yes** | bracket knocked, light, dirt: the arm refuses and asks |
| 6. **A fixed touch post on the base plate** | a second probe on spare threads; two wires to the control board's free 24 V input [repo: control README] | 0.05 to 0.1 mm [repo: mechanics.md for the probe; known for the arm] | **yes, ten times over** | a bent post: every touch off, the arm asks |
| 7. A sensor in the holder or on the flange | wires to a holder, or four more through J4 to J6 | 0.05 to 0.1 mm [known] | yes | |
| 8. **A slow, weak first way to the probe** | software | it does not measure | no: it makes a miss a touch | a touch, about 130 N in the simulator [repo: tool-change.md, case 28] |
| 9. The probe on the base plate's faces | decided already [repo: zeroing.md] | 0.05 to 0.1 mm | no: the probe is on by then | |
| 10. The joint feels its pin | software; the drive on with the pin in | better than the pin alone | it proves a zero as it is taken | |

The operator does nothing by hand in 1 to 9; in 10 the pin, as today.

**1. Switches and stops** answer a loss this arm does not have. Not advised.

**2. Index marks** would see a slipped link. But the joint has no input for one, so six sensors go to our boards. A T board has three analogue inputs tied to zero and one free pin, but no plug for them and no room to grow; the forearm board has no free pin; J5 and J6 have no board near, and J6's bore has the least life to spare. [repo: boards' READMEs, electrics.md] The most parts for the least gain.

**3. Gravity.** Today's 8° comes from boards up to 3° and 2° askew and sensors 12 mg off. [repo: arm/buses.toml] A reading kept from the day the pin was in takes both away. What stays is drift: ±0.07 mg per degree of warmth, typical [web 19], about 0.2° for two sensors over 40 degrees [sum]. A limit of 1° looks safe. That narrows the unseen band at J2 and J3 from 31 and 48 mm to 4 and 6 mm, for nothing. The to-do list hints at it. [repo: todo.md, the shoulder's bench line] It never sees J1, whose axis is upright, nor J4 to J6 on a bare flange: the wrist has no board. [repo: ADR-001]

**4. Lights and fixed cameras.** The lights sit in the printed skin, good to 0.3 mm, which comes off for four of the six pins. [repo: accuracy.md, zeroing.md] The wrist has none. A cross-check for J1 at best.

**5. The wrist camera** sits on the flange's ear, turns with J6 and looks 32° towards the tool's axis. [repo: arm/bought.toml] With the flange 150 mm above the waiting probe, the middle of its picture lies on the holder's plate, 48 mm beside the tool's axis and 131 mm away; one pixel is 0.20 mm. A slip of 0.2° moves a mark there by 3.7 pixels from J1, 2.9 from J2, 7.2 from J3, 2.6 from J4, 4.2 from J5, 0.7 from J6. [sum, with 90° over 1280 pixels] A mark is found to a fraction of a pixel in good light [known]; I count with 2 pixels. The picture is taken near the pickup's own pose, so what it cannot see cannot hurt the pickup. A second pose rules out errors that cancel. Not known: whether the lens is sharp that near, and how far the printed bracket moves as it warms.

**6. A fixed touch post** is the probe turned round: it stands on the base plate, stylus up, and the bare flange touches it. It needs no tool, so nothing has to be fetched before the arm is checked. With six to nine touches in different poses the arm can also say which joint moved, and by how much. Open: which face of the flange touches, as the lock ring has 0.1 to 0.18 mm of play. [repo: mechanics.md] J1's zero then rests on the post's drawn place.

**7.** The holders have no wire, on purpose. [repo: tool-change.md] The flange already tells a tool 0.9 mm away by its shortest pin [repo: contact-block README], and it carries the camera. No new sensor is needed there.

**8. Slow and weak.** The last millimetres are a touch already; the fast way in is not. A first fetch that goes the whole way at 20 to 30 mm/s, each joint held to little more than it needs to carry the arm, costs half a minute a day. The joints take a torque limit for each direction at once. [repo: joints.md]

**9.** The probe on the base plate stays as the finer look.

**10. The joint feels its pin,** ABB's way: the drive pushes gently both ways, and a joint that does not move has its pin in. It turns the operator's word into a reading. It breaks today's rule that no drive is on with a pin in. An option beside the schemes.

## Three schemes

| | A. Pins as now, plus what costs nothing | B. The arm checks itself by camera | C. No pin in daily use |
|---|---|---|---|
| Sets a zero | pins | pins | marks by eye to about 1°, then touches on the fixed post and a fit |
| Checks before the first tool | gravity remembered at J2, J3; the first fetch slow and weak | the same, and the wrist camera's remembered picture at two poses | the fixed post, six to nine touches, two minutes |
| After a knock, a doubt, a new control board | pins, as today | the check first; pins only if it disagrees. The remembered readings are kept on the computer too | the post; pins as the last resort |
| Cost | firmware and software | a mark; software on the Jetson | a second probe (299 euros for the kind drawn [repo: mechanics.md]), a post, two wires, the fit |
| Leaves open | J1, J4 to J6 seen by nothing; a slipped J1 ends in a touch, then in pins | the camera on a real arm; a wrong pin press is caught only afterwards | the fit is the parked measuring study; the arm's geometry leaks into the zeros; a wrong fit is a wrong zero unless fresh touches bear it out |

## Recommendation

**Take B, and keep the way to C open.** The pins stay as drawn: the cheapest sure reference, and industry keeps its marks too. In this order:

1. Gravity as a remembered difference: a few lines of firmware.
2. The first fetch of the probe slow and weak, the whole way.
3. The wrist camera's check, tried in the simulator on links that slipped by 1 mm, beside the probe's own check. [repo: todo.md has that test for the probe]
4. A doubt goes to the check first, to the pins only when the check disagrees.

B changes no metal, board or wire. C needs nothing now either: the base plate has spare threads and the control board a free 24 V input. Keep both free.

**What would change it:**

- The joints do not keep their angle through a power cut. Then every start needs a reference, and index marks at all six joints come back.
- The camera is not sharp or steady enough. Then the fixed post.
- The owner wants the pins gone at assembly too. Then C, once the measuring study is taken up again.

## What only the bench tells

- Does a joint know its angle at once after a power cut? [repo: todo.md has this test]
- How steady the difference between two boards' gravity stays over days and 40 degrees of warmth.
- Whether the wrist camera is sharp at 100 to 200 mm, and how far a mark wanders in its picture from cold to warm.
- How weak a joint can be and still move, and with what force the flange then touches.
- Whether a link slips under a knock at all, with dry faces and screws at 2 N·m, and how far.
- For 10: at what torque a joint breaks away, and whether it feels its pin.

## What I could not find

- KUKA's and FANUC's own text on mastering, and any maker's figure for how exact it is.
- How exact EYOU's output sensor is, beyond its 19 bits.
- A controlled test of how well switches, hall and optical sensors repeat; how near the cameras' lens focuses.

## Found in the repo, for the owning areas

- zeroing.md gives the pin's room as "0.01 to 0.05 mm" in the steps and "up to 0.03 mm" under "How exact it is"; arm/tolerance.py reckons ±0.03 mm.
- zeroing.md and todo.md leave cameras out "until the cameras are chosen"; ADR-001 names the camera.
- The lens is "about 94°" in ADR-001 and 90°, assumed, in arm/bought.toml.
- Fetching the probe takes 21 s in mechanics.md and 25 s in zeroing.md.
- ADR-001 gives a motion sensor's tilt as 0.1 to 0.2°. That needs the ten still poses, which the same page says do not work on the base and the shoulder. The shoulder's check uses the shoulder's board, so only a remembered reading can narrow its 8°.
- ADR-001 calls the lights' places in the skin "known"; the skin is printed and comes off.
- Nowhere is it written that nothing checks the pin was in when "this is zero" is pressed.

## Sources

1. industrialmonitordirect.com/blogs/knowledgebase/kuka-robot-mastering-without-dial-indicator-emergency-method
2. scribd.com/document/428587844/kuka-semd (the text itself could not be fetched)
3. industrialmonitordirect.com/blogs/knowledgebase/fanuc-robot-mastering-methods-when-to-use-each-type (fetched)
4. fanucamerica.com/products/software/robot/ircalibration-mastering (fetched)
5. manualslib.com/manual/2532790/Abb-Irb-1200.html?page=818 (ABB's manual, fetched)
6. manualslib.com/manual/3312224/Abb-Irb-7600.html?page=377
7. universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/E-series/serv-man-joint-zeroing.htm (fetched)
8. forum.universal-robots.com/t/power-loss-safe-shutdown/14410
9. hackster.io/news/chris-annin-calls-the-open-source-ar4-robot-arm-done-with-the-new-final-mark-5-revision-62b51e0ae555 ; scribd.com/document/655187152/AR4-Robot-Manul-V1-5
10. source-robotics.github.io/PAROL-docs/page3_2 and page2_2
11. docs.niryo.com/product/niryo-studio/source/specification.html ; academy.niryo.com/mod/page/view.php?id=454
12. forum.dobot.cc/t/tutorial-1-sensor-calibration/27 ; libhelp.singaporetech.edu.sg/faq/279016
13. huggingface.co/docs/lerobot/so101 (fetched)
14. emanual.robotis.com/docs/en/dxl/x/xm430-w350/ (fetched)
15. roboticscenter.ai/hardware/openarm/setup ; daipom.github.io/OpenArm/software/setup/motor-config
16. arxiv.org/abs/2503.12584 (fetched, abstract)
17. journals.pan.pl/Content/132450/PDF/BPASTS-04449-EA.pdf
18. all3dp.com/2/3d-printer-endstop-switch-optical-endstop/ ; forum.duet3d.com/post/142279
19. cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf (ST's datasheet DS13510, table 3; fetched and read as text)
