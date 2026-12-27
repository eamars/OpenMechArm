# The arm's zero: how it is set, kept and found again

For whoever sets the arm up or has to find a joint's zero again. The first half says what to do, the second what the arm looks after by itself and why.

**Nothing here has been tried on a real joint yet.** What the joints do is from EYOU's papers ([`joints.md`](joints.md)), what the arm does was tried in the simulator with the control board's own program (`python sim/limits_check.py`). Where something is decided but not built, it says so.

## In short

- **Each joint has one place where it says 0°.** All six at 0°: the arm lies stretched out level, pointing forward. If a joint is wrong about its 0°, the arm goes elsewhere than it thinks.
- **A steel pin shows that place,** the zero pin, Ø4 x 60 mm. It goes through a hole in the part that holds the joint and a slot in the part that turns, and only fits when the joint stands at 0°.
- **The zero is set twice:** once for each joint alone while the arm is built, and once for all six on the finished arm.
- **Switching the power off loses nothing.** Every joint has a sensor on its output that knows the angle again as soon as there is power. No battery is needed, and nothing has to be driven to a stop at the start.
- **When the arm doubts a joint's zero, it says so and runs no job** until that joint's pin has been in.
- **Never switch the arm on with a pin in.** It cannot feel the pin.

**Words used here:** *left, right, front* are the arm's own, as if one sat on it and looked forward. The *grip* is the handle on a cable that has to be held in its middle position for the arm to have power; let go or squeezed hard, it cuts it. *Reset* is the lamp button on the power box that gives the arm its power again. *The page* is the arm's own web page, opened on a laptop or tablet. *The travel* of a joint is all it may turn, from one limit to the other.

## Setting the zeros for the first time

### 1. Each joint alone, while the arm is built

A new joint shows any angle. It is told its zero as soon as the part on its output is screwed on, before any wire goes through it. That is done with the joint maker's program on a Windows computer, because the arm's own program does not run yet at that point.

| Joint | When | In the assembly manual |
|---|---|---|
| all | first power, alone on the bench | [step 3](manual/01-before-the-arm.md#step-3) |
| J1, J2 | the shoulder bracket is on; the upper arm is on | [the shoulder and the upper arm](manual/29-the-shoulder-and-the-upper-arm.md) |
| J3 | the forearm is on | [the elbow and the forearm](manual/43-the-elbow-and-the-forearm.md) |
| J4, J5, J6 | each wrist part is on | [the wrist](manual/46-the-wrist.md) |

What is done each time is in the manual's rules, ["At its zero"](manual/rules.md#at-its-zero). In short: turn the joint slowly until the pin goes in without force, brake shut, tell it "this is zero", save, **pin out**, power off and on, and it has to show about 0.

**Do not skip this.** The arm's own page offers a joint's zero only if the joint already shows less than 10° at its pin.

**J4 and J6 have no stop.** Their pin also fits after a whole turn, and then the wires through the joint are twisted by that turn. So the pin goes in before the wires go through. A line of paint along the cable, where it can be seen, and turning these two only from the arm's page from then on, will join the manual; they are not in it yet.

### 2. All six on the finished arm

**Before it:** steps [84 and 85](manual/82-the-first-power.md) are done, the wires do not pull anywhere, no tool is on the arm.

**Two people.** One is at the page, holds the grip and presses. The other has the pin. **Nobody is within 1.2 m while the arm moves**, and it goes on by up to 20° when the grip is let go in a move.

**A new control board asks for all six pins.** It has never seen them, and lets no job run before.

For each joint, in the order J2, J1, J3, J4, J5, J6:

1. **At the page:** "No tool is on: switch on". From the second joint on the button also asks whether the last pin is out. The arm is on now, the shoulder at half strength.
2. **At the page:** turn the joint with the buttons until hole and slot stand in line. Look before each press: the arm does not know yet where it stands, so it cannot try a move first and refuse it, as it does later.
3. **At the page:** "Brakes on". The drives are off now. The grip may be let go, too; then reset and "Set the arm up" come before 5.
4. **At the arm,** only now: put the pin in. It has to go in **without force and all the way**. If it does not: **take the pin out again**, go away from the arm, press "Not yet", and go on with 2.
5. **At the page:** "It is in: this is zero". The joint takes this place as 0° and saves it. Then its electronics start anew, with the drive off, and it is asked whether it says 0. That takes a few seconds.
6. **At the arm: take the pin out.** Then the next joint.

**In the pictures:** on the left how the arm stands, with a ring where the pin goes in. On the right the same place from near by. The pin is red and half way in; blue is the part that holds the joint, orange the part that it turns.

![J2: the forearm points up, the pin goes in from the arm's left side](pictures/zeroing/J2.png)

**J2, the shoulder: from the arm's left.** The upper arm lies level then. **First turn J3 until the forearm points up:** hanging or stretched out it would meet the bench on the way.

![J1: the pin goes in at the base](pictures/zeroing/J1.png)

**J1, the base: from below, through the top plate,** beside the base's post at the rear on the right. Hold it until it is taken out again. From above there are less than 40 mm between the bracket's foot and the shoulder joint's body, too little for this pin. How the other joints stand does not matter; in the picture the arm is folded up, so that the place can be seen.

![J3: the arm stretched out level, the pin goes in from the arm's left side](pictures/zeroing/J3.png)

**J3, the elbow: from the arm's left,** close beside the elbow joint's round body, on the side towards the tool. The forearm lies in line with the upper arm then: that space has to be free.

![J4: the wrist turned aside, the pin goes in from the front](pictures/zeroing/J4.png)

**J4, the forearm's turn: from the front. First turn J5 to 45°,** as in the picture, or J6's body is in the pin's way. The arm's page does not ask for this.

![J5: the pin goes in from the arm's left side, under J6's body](pictures/zeroing/J5.png)

**J5, the wrist: from the arm's left,** low, between J6's body and the forearm's end. The hole itself lies behind J6's body, in the orange bracket.

![J6: the pin goes in from the front, through the tool flange](pictures/zeroing/J6.png)

**J6, the tool's turn: from the front,** through the tool flange. It is the small slot half way out from the middle; the picture shows which.

**It is done** when the page shows "The arm stands where it says". Then each joint is turned slowly from limit to limit once, as [step 87](manual/82-the-first-power.md#step-87) says.

**Try it without an arm:** `python Software/serve.py --open`, and in the menu at the top choose the arm whose shoulder stands 18° from where it says. The page leads through the same steps for one joint.

## Every start

Nothing has to be zeroed. Power on, reset, "Set the arm up", "Switch on".

Meanwhile the arm looks after this by itself, in up to 20 seconds:

1. Each joint says where it stands, from the sensor on its output.
2. The control board brings that into the joint's travel. Whether a joint counts from -180° to 180° or from 0° to 360° when it wakes is in no paper, so -20° may arrive as 340°. As no joint travels a whole turn, only one of the two can be meant.
3. A joint that says it stands past its travel is in doubt.
4. For the shoulder, the boards on both sides of the joint feel which way is down. If that is more than 8° from what the joint says, its zero is in doubt.

If the page says that a zero is in doubt, see the next table. It names the joint, and leads through steps 1 to 6 above for that one. The buttons turn that joint also when it stands past its travel.

| The page says | What has happened | What to do |
|---|---|---|
| "What the shoulder says of its angle and what the arm feels of gravity do not agree" | the shoulder's zero is wrong, the upper arm has slipped on the joint, or one of the two boards is loose | power off, and look whether both boards sit firmly: the one behind the shoulder joint and the one on the upper arm at the elbow. Then the pin of J2 |
| "… was found past its travel" | the joint was driven or pushed beyond its limit, and may have been turned in its seat there | with the power off, look at the screws of that joint and at the wires through it. Then its pin |
| "The zero of … is not known to the arm" | a new control board, or taking the zero was cut short | the pin of each joint it names |
| "The arm does not feel which way is down" | a board on the arm or its wire does not answer | mend that first; no pin helps |

**With a doubt about the shoulder take the tool off before switching on.** The shoulder has only half its strength then ([`safety.md`](safety.md)).

## When the power goes

The arm loses its 48 V at every emergency stop and whenever the grip is let go. So this is not a rare case, it happens every day.

| When | What happens | Afterwards |
|---|---|---|
| **While the arm stands on its brakes** | nothing moves | a start like every other |
| **While it is switched on or moves** | the brakes bite after about 0.15 s. Until then a joint goes on with its speed, and shoulder and elbow fall a little: in the simulator, without any friction, at their top speeds and with 2 kg in hand, 8° at J1, 12° at J5, 15° at J2 and J3, 20° at J4 and J6 | look whether the arm touches anything, then a start like every other. The joints say where they stand **now**, so the way they went on is known. If the arm stopped in a tool's holder, the page offers "Lead the arm out": it goes back the way it came |
| **While a joint takes its zero** | the joint has its old zero again, or the new one | the arm does not trust either, and asks for the pin again |
| **The control board loses its power too** (it hangs on the computer's supply, behind the UPS) | it still remembers which joints were in doubt | a start like every other |

**Nobody has to turn the arm to any place after a power cut.**

## When something was off the arm

| What was off, or what happened | Which pins | Does the arm notice by itself? |
|---|---|---|
| a joint, or another joint in its place | that joint: first as when it was built (above, 1), then on the page | J2 yes. The others only when it says it stands past its travel. **Else no, so do not forget it** |
| a link taken off its joint and put back | that joint | J2 from about 8° on. The others no |
| the T board behind the shoulder or the one on the upper arm | none. If the page then doubts the shoulder, the board sits askew | yes |
| the control board | all six | yes, it asks for them |
| a tool, the forearm board, wires that do not go through a joint | none | |
| the wires through J4 or J6 | that joint: its pin goes in **before** the new wires go through, and stays in until they are tied on both sides | no |
| a hard knock | the joint that was hit; if nobody knows which, all six | a knock stops the moving arm. Whether a link has slipped it sees at J2 only |

## Can a joint be a whole turn wrong?

| A whole turn of | Can it be lost? | Why |
|---|---|---|
| **the motor** (3.56° at the joint) | no, by EYOU's papers | the sensor on the output decides, not the motor's count. The joint is set to that, and the setting is read back at every start |
| **the joint, as it counts** | it does not matter | the control board brings the reading into the joint's travel |
| **the joint itself, J1, J2, J3, J5** | no | stops are in the way, at J5 its own brackets |
| **the joint itself, J4, J6** | **yes, and no sensor sees it** | they have no stop. The joint stands right and the arm goes right, but the wires through it are twisted by a turn |

When a twisted J4 or J6 can come about, and what is against it:

- **At assembly or after a repair:** the joint is turned by hand or with the maker's program. Against it: the pin in before the wires go through.
- **With a wrong zero:** the limits lie wrong with it. Nothing is against it today; the comparison with the last place will be, once it is built (below).
- **When the arm runs away:** the limit is at 170°. A joint that is cut off there at full speed goes on by up to 20°, past 180° then. It wakes and says the angle from the other side: at 185° it says -175°, which is past its travel and is noticed, but the control board does not know on which side. At 190° it says -170°, and **today nothing notices that.** The same comparison will.

## Decided, and not built yet

### The page's buttons get finer, and any joint's pin can be asked for

The slot is 0.03 mm wider than the pin. That is 0.03 to 0.06° at the joint, and the page's finest step is 1°. It gets steps of 0.1° and 0.02° for this. And a joint that the arm does not doubt, but a person does, after new wires or a knock, gets a way in: today the page offers the pin only for a joint in doubt.

### The control board compares where a joint stands with where it stood

**What for:** a joint whose zero is not ours any more, a spare or one that was set back to its factory state. In the simulator J1, J3, J4 and J5 with a zero that is 20° wrong are switched on without a word. And it tells on which side J4 or J6 went past its travel.

| | How it is meant to be |
|---|---|
| **What is written down** | for each joint the last angle it said, and how far it may have gone on from there |
| **When** | once the arm is on its brakes, or its joints have fallen silent. Into the memory that keeps the shown pins too, which holds without power |
| **When it is struck out** | before the arm is switched on. So a control board that loses its own power in the middle of a move finds no record afterwards, instead of an old one that would accuse six good joints |
| **When it is compared** | at the next set-up, as soon as a joint says where it stands. Of the turns that could be meant it takes the one nearest to the record |
| **What may differ** | 1° if the joint was on its brake when it last spoke: in the simulator it moves less than 0.1° then. If it was driven, 8° and the way of 0.15 s at its last speed: that covers every power cut tried in the simulator, at all six top speeds. Once the arm has been set up, there is a new record, with 1° |
| **When it differs more** | the joint's zero is in doubt, and its pin is asked for |
| **When there is no record** | as today: nothing is compared, and the page says so |
| **When it is thrown away for one joint** | when that joint takes a new zero. The next one is written when the arm next stands on its brakes |

**What it costs:** no part and no wire. Somebody who turns a joint with its brake opened by hand is asked for its pin afterwards, although its zero is right.

**What it does not see:** a link that slipped on its joint. The sensor sits inside the joint and says the same as before.

### Gravity bears out the elbow too

The boards on the upper arm and on the forearm feel which way is down, as they do on both sides of the shoulder. That shows a wrong zero or a slipped link at J3 from about 8° on. No part and no wire.

### The touch probe looks at the base plate

At the day's first start and after a knock it touches a few faces of the base plate whose place is known. It is the only way that sees a slip of a millimetre, at all joints together. It waits for the probe to be chosen.

### What stays open even then

A link that slips a little on J1, J4, J5 or J6 is seen by nothing until the probe has looked.

### What was not taken

- **A battery or a held-up supply for a count of turns:** there is no count to lose. And 48 V held up behind the emergency stop would drive the arm on after it.
- **Looking for the stops at every start:** J4 and J6 have none, and the rubber on the others gives by about a degree.
- **Cameras and marks:** later, once the cameras are chosen.
- **A metal stop at J4 and J6:** more metal on a forearm that has 0.1 kg to spare, against something that one step at assembly prevents.

## What only a joint on the bench can tell

The tests are in [`todo.md`](todo.md), with the other bench tests.

| Question | What we do until then |
|---|---|
| Does it know its angle at once when the power comes back, at any place of its travel? | we count on it, as EYOU's papers say so. **If not, this page is wrong in its main point** |
| In which range does it count when it wakes? | the control board takes any |
| Does it take a zero with its drive off, and keep it? | the pin bears no load then. If the drive has to be on, it does |
| At what torque does its brake slip? | after a hard push on a standing arm: the pin |

## How exact it is

The slot is up to 0.03 mm wider than the pin. By sum the six zeros together put the tool about 0.26 mm off its place (`python arm/tolerance.py`); what else adds to that, and how the finished arm is measured, is in [`accuracy.md`](accuracy.md). The boards that feel gravity are for gross faults only. The zero itself comes from the pin alone.
