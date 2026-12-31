# ADR-012: the arm's zeros, checked before the first tool

- **Asked:** How does the arm check that its zeros are right before it takes its first tool?
- **Came out:** In two steps: first by gravity and magnet marks at the three large joints, J1 to J3, then fine by the touch probe, with the pins as the way back. No switches: by EYOU's papers the joints lose nothing without power. Drawn in v2: [ADR-013](../ADR-013-v2/README.md).
- **When:** 2026-12-29
- **Subject:** Zeros and accuracy

**Status:** closed, 2026-12-29. The owner chose the zero in two steps for v2: first by gravity and by magnet marks at J1, J2 and J3, then set fine by the touch probe, with the pins as the way back ([ADR-013](../ADR-013-v2/README.md)). Studied on 2026-12-28 by an independent researcher, who changed nothing. The master coordinator read the report in full and ran its sums again.

**What closes it:** the owner's choice among the three schemes below. What is taken becomes lines in [`docs/todo.md`](../../todo.md), in software's order of work. What only the bench can answer stands on the bench list there, each with what it decides, so this page does not stay open for the bench.

**What started it (owner, 2026-12-28):** "other than the pin based absolute zeroing process, can we have a more automatic approach, for example, limiter based, switch based, hall effect based or even optical (like sensor based) or even IMU based approach to establish its positional control? I would like you to do some research after the current iteration, and compare with industrial versus hobby robots. Given this project is a cross over between the industrial and hobby robots, it would be good if we can propose something that is easier to operate and use."

**What it is for (owner, the same day):** "The calibration is to solve the problem before the arm grabs the touch probe. I don't want a crash when picking up the probe due to the poor or incorrect calibration." And: "I'm open to a broader means of research, including the optical/camera based calibration, or the sensor on the toolchanger etc."

So the way sought works with the bare flange, before any tool is taken. How the zeros are set, kept and found again today is on [the zeroing page](../../zeroing.md).

## The short answer

- **The arm needs no homing.** A switch or a mark at each joint finds a place that power-off loses. By EYOU's papers this arm loses nothing: each joint has an absolute sensor on its output and needs no battery. So limit switches, hall sensors and optical marks answer a loss the arm does not have.
- **What it lacks is a check that nothing has changed** since the pins were in. Two things can change with nothing to see them: a link that slipped on its joint, and "this is zero" pressed without the pin in.
- **For fetching the probe, a remembered reading is enough.** The arm goes back to joint angles it has been at before. So a check may compare with a reading kept from a good day, and nothing has to be mounted exactly, only firmly.
- **Recommended: the pins stay as the rare way, and the arm checks itself before its first tool,** in three ways that need no metal, board or wire: gravity at shoulder and elbow, the wrist camera's picture of a mark at the probe's holder, and a first fetch that is slow and weak the whole way. The third is what keeps a missed error from being a crash: it makes it a touch.
- **Kept open: a fixed touch post on the base plate,** the way to an arm with no pin in daily use.

## The gap, in numbers

**How exact a pin is:** ±0.03° to ±0.06° a joint, 0.26 mm at the tool with all six.

**What the probe's holder takes:** it forgives 1 mm, and the flange's bevelled mouths catch 1.75 mm. Beyond that the arm mostly goes up again without the tool, or a lever end meets a stud.

| Joint | Millimetres at the probe's holder for one degree | Error that makes 1 mm there | Largest error that nothing sees today | That is, at the holder |
|---|---|---|---|---|
| J1 | 3.6 | 0.28° | 10°, the pin not in | 36 mm |
| J2 | 3.9 | 0.26° | about 12°: the 8° allowed, and gravity's own reading up to 4.6° beside the truth | 49 mm |
| J3 | 6.0 | 0.17° | about 12°, the same | 75 mm |
| J4 | 0.3 to 0.8 | 1.3° to 3° | 10° | 3 to 8 mm |
| J5 | 1.6 | 0.63° | 10° | 16 mm |
| J6 | 0, it only turns the flange | none | 10° | a lever end meets a stud from about 2° |

**The two unseen errors:**

1. **A link slips on its joint with nothing broken.** An M3 screw has 0.2 mm of room in its hole. That lets a link turn 0.64° at J1 and J2, 0.73° at J3 and 0.88° at J4 to J6. At the probe's holder that is 2.3 mm from J1, 2.5 mm from J2, 4.4 mm from J3 and 1.4 mm from J5. The sensor inside the joint says the same as before. So one knock at J1, J2 or J3 already puts the flange past the mouths.
2. **"This is zero" is pressed without the pin in.** The arm cannot feel the pin, and the page offers the button while the joint reads within 10° of it. The joint then keeps a zero that is up to 10° wrong. That window is the page's alone: the firmware takes any angle from a program that says the pin is in.

Today the arm notices, before its first tool: a joint past its travel, a joint that woke elsewhere than it stood, and a shoulder or elbow more than 8° beside gravity. A larger unseen error, 30 to 75 mm, would meet the surroundings of the probe's holder at full speed.

## How others do it

- **Industrial arms keep an absolute count and set it anew only after a collision or a repair.** First a mark by eye, then a reference. KUKA drives each axis slowly across a notch with a probe screwed on. ABB has the operator push a pin tool into a bushing, and the robot drives the axis until the tools touch. FANUC offers a camera that finds a grid before a repair and again after it, and restores the zeros by itself. Universal Robots uses a spirit level and two bolts, or two robots bolted together.
- **Hobby arms find their place at every start, because they keep nothing.** The AR4 has a limit switch on each joint, the PAROL6 inductive sensors, the Niryo drives each axis to its end.
- **Arms with an absolute sensor on each output,** such as the SO-101, are set once by hand and eye and keep it, as ours does.

This arm keeps its place like the industrial ones. What it can take from them is the driven touch and the remembered picture, not the switch.

## The ways weighed

| Way | Needs | Sees 0.2° before any tool? | Verdict |
|---|---|---|---|
| 1. A limit switch at each joint, or driving to a stop | six switches, or nothing | no; stops are good to about 1°, and J4 and J6 have none | not taken: it answers a loss this arm does not have |
| 2. A hall or optical mark at each joint | six sensors and marks on metal, a plug and an input on each board, four wires more through J4 and J5 | yes, once each joint has swept past its mark | not taken: the most parts for the least gain, and the wrist has no board near |
| 3. Gravity, as a remembered difference | firmware | no; 0.5° to 1°, and shoulder and elbow only | taken into A, B and C |
| 4. The fixed cameras on the links' lights | software | J1 to J3 perhaps | not relied on: the lights sit in the printed skin, which comes off |
| 5. The wrist camera on a mark at the probe's holder, remembered | a printed or engraved mark, software | yes: 0.2° moves the mark 3.7, 2.9, 7.2, 2.6, 4.2 and 0.7 pixels for J1 to J6 | taken into B |
| 6. A fixed touch post on the base plate | a second probe on spare threads, and two wires: one brings 24 V from the power box to the post, one goes from the post to the control board's free input | yes, ten times over | the later way, C |
| 7. A sensor in the holder or on the flange | wires to a holder, or four more through the wrist | yes | not taken: the flange already tells a tool 0.9 mm away, and it carries the camera |
| 8. A slow, weak first way to the probe | software | it does not measure; it makes a miss a touch of about 130 N | taken into A, B and C |
| 9. The touch probe on the base plate's faces | decided already | no: the probe is on by then | stays, as the finer look afterwards |
| 10. The joint feels its pin: the drive pushes gently both ways | software, and the drive on with the pin in | it proves a zero as it is taken | an option for later; it breaks today's rule that no drive is on with a pin in |

**Gravity today and remembered.** Today's 8° comes from boards that sit up to 3° askew and sensors that read a little off. A reading kept from the day the pin was in takes both away, and about 1° is left. That narrows the unseen band at J2 and J3 from 49 and 75 mm to 4 and 6 mm, for a few lines of firmware. It never sees J1, whose axis stands upright, nor the wrist.

**The camera's picture.** With the flange 150 mm above the waiting probe, the wrist camera looks at the holder's plate from 131 mm, and one pixel is 0.2 mm there. The picture is taken near the pose of the pickup itself, so what it cannot see cannot hurt the pickup. Not known: whether the lens is sharp that near, and how far its printed bracket moves as it warms.

## Three schemes

| | A. Pins as now, and what costs nothing | B. The arm checks itself by camera | C. No pin in daily use |
|---|---|---|---|
| Sets a zero | pins | pins | marks by eye to about 1°, then touches on a fixed post and a fit |
| Checks before the first tool | gravity remembered at J2 and J3; the first fetch slow and weak | the same, and the wrist camera's remembered picture at two poses | the fixed post, six to nine touches, two minutes |
| After a knock, a doubt, a new control board | pins, as today | the check first; pins only if it disagrees | the post; pins as the last resort |
| Costs | firmware and software | a mark, and software on the arm's computer | a second probe, a post, two wires, the fit |
| Leaves open | J1 and the wrist seen by nothing; a slipped J1 ends in a touch, then in pins | the camera on a real arm; a wrong press of "this is zero" is caught only afterwards | the fit is the parked measuring study; a wrong fit is a wrong zero unless fresh touches bear it out |

## The owner's to choose

**Recommended: B, with the way to C kept open.** In this order, each step useful without the next:

1. **Gravity as a remembered difference** at shoulder and elbow.
2. **The first fetch of the probe slow and weak the whole way:** 20 to 30 mm/s, each joint held to little more than it needs to carry the arm. It costs half a minute a day. This is new firmware with its own cases, not a setting: today's weak mode halves the shoulder only, is for a person, and no job runs on it.
3. **The wrist camera's check,** tried first in the simulator on links that slipped by 1 mm.
4. **A doubt goes to the check first,** to the pins only when the check disagrees.

B changes no metal, board or wire. C needs nothing now either: the base plate has spare threads for a post, and the control board has one isolated 24 V input that no wire goes to today, the fourth signal in its socket for the power box. Both stay free.

**The other ways:** A alone, if the camera is not to be counted on yet; it is steps 1 and 2. C, if the pins are to go from daily use, which takes a second probe and the measuring study that is parked.

**Decided for the owner, for their review:** no switch and no mark at the joints.

**What would turn it round:**

- The joints do not keep their angle through a power cut. Then every start needs a reference, and marks at all six joints come back.
- The camera is not sharp or steady enough. Then the fixed post.
- The owner wants the pins gone at assembly too. Then C.

**Taken whatever is chosen, as it needs no part:** a new zero that lies more than 2° from the old one is asked twice, of the page and of any program. A link can slip 0.88° at most by its screws, so a good pin never asks. It asks when gravity doubts the zero, when the joint is another one, or when an earlier wrong press is being mended. The 10° stay as the outer limit, as the shoulder's pin is found by gravity, which may be 8° beside.

## What only the bench tells

| Question | What it decides |
|---|---|
| Does a joint know its angle at once after a power cut? | whether the arm needs homing after all |
| How steady is the difference between two boards' gravity over days and 40 degrees of warmth? | the 1° of step 1 |
| Is the wrist camera sharp at 100 to 200 mm, and how far does a mark wander in its picture from cold to warm? | whether step 3 holds, or the post is needed |
| How weak can a joint be and still move, and with what force does the flange then touch? | the 130 N of step 2 |
| Does a link slip under a knock at all, with dry faces and its screws tight, and how far? | how often the check will find something |
| At what torque does a joint break away, and does it feel its pin? | way 10 |

## The report

It lies beside this page as its writer left it: [`research/zeroing.md`](research/zeroing.md). It marks what it read in the repo, what it fetched and what it only knows.

**What the master coordinator checked:** the report's two sums were run again on `arm/kinematics.py` and give its figures for millimetres a degree and for the pixels; the zeroing page says that nothing checks the pin; the tool change's page gives the mouths' 1.75 mm. Software read this page against the zeroing page and the firmware, and two figures were mended by it: what gravity leaves unseen at J2 and J3, and whose the 10° window is. The 130 N of a slow, weak touch is the tool change's simulated figure and was not run again.

**What electronics confirmed:** the control board's free input. The processor that reads the six joints reads it too, so a touch and the angles come together. The board gives out no 24 V, which is why the post's first wire comes from the power box. The post's contact would rest closed and open at the touch, so that a broken wire reads as a touch. How late the input is has not been summed.

**What nobody here checked:** what the report took from the web, among it how the makers named set their zeros.
