# The arm's zero: how it is set, kept and found again

For whoever sets the arm up or has to find a joint's zero again. The first half says what to do, the second what the arm looks after by itself and why.

**Nothing here has been tried on a real joint yet.** What the joints do is from EYOU's papers ([`joints.md`](joints.md)), what the arm does was tried in the simulator with the control board's own program (`python sim/limits_check.py`). Where something is decided but not built, it says so.

## In short

- **Each joint has one place where it says 0°.** All six at 0°: the arm lies stretched out level, pointing forward. If a joint is wrong about its 0°, the arm goes elsewhere than it thinks.
- **A steel pin shows that place,** the zero pin, Ø4 x 60 mm. It goes through a hole in the part that holds the joint and a slot in the part that turns, from whichever side there is room, and only fits when the joint stands at 0°.
- **The zero is set twice:** once for each joint alone while the arm is built, and once for all six on the finished arm.
- **Switching the power off loses nothing.** Every joint has a sensor on its output that knows the angle again as soon as there is power. No battery is needed, and nothing has to be driven to a stop at the start.
- **When the arm doubts a joint's zero, it says so and runs no job** until that joint's pin has been in and the touch probe has set it fine.
- **Never switch the arm on with a pin in.** It cannot feel the pin.
- **Never press "It is in: this is zero" unless the pin is in, all the way.** The arm cannot feel the pin. Without it the joint takes a wrong zero and keeps it. The page asks back only when the new zero would lie more than 2° from the last one.

**Words used here:** *left, right, front* are the arm's own, as if one sat on it and looked forward. The *grip* is the handle on a cable that has to be held in its middle position for the arm to have power; let go or squeezed hard, it cuts it. *Reset* is the lamp button on the power box that gives the arm its power again. *The page* is the arm's own web page, opened on a laptop ([how](../Software/README.md)). *The travel* of a joint is all it may turn, from one limit to the other.

As a film: `out/film/the-arms-zeros.mp4`, 109 seconds: all six pins on the finished arm, a power cut, and a joint in doubt. [`film/`](../film/README.md) says how it is made.

## Setting the zeros for the first time

### 1. Each joint alone, while the arm is built

A new joint shows any angle. It is told its zero as soon as the part on its output is screwed on, before any wire goes through it. That is done with the joint maker's program on a Windows computer, because the arm's own program does not run yet at that point.

| Joint | When | In the assembly manual |
|---|---|---|
| all | first power, alone on the bench | [step 3](manual/before-the-arm.md#step-3) |
| J1, J2 | the shoulder bracket is on; the upper arm is on | [the shoulder and the upper arm](manual/the-shoulder-and-the-upper-arm.md) |
| J3 | the forearm is on | [the elbow and the forearm](manual/the-elbow-and-the-forearm.md) |
| J4, J5, J6 | each wrist part is on | [the wrist](manual/the-wrist.md) |

What is done each time is in the manual's rules, ["At its zero"](manual/rules.md#at-its-zero). In short: turn the joint slowly until the pin goes in without force, brake shut, tell it "this is zero", save, **pin out**, power off and on, and it has to show about 0.

**Do not skip this.** The arm's own page offers a joint's zero only if the joint already shows less than 10° at its pin.

**J4 and J6 have no stop.** Their pin also fits after a whole turn, and then the wires through the joint are twisted by that turn. So the pin goes in before the wires go through. J6's stays in until they are tied; J4's goes in twice, as the wrist moves in between. Behind each of the two joints the green earth wire gets [a ring with a stripe](manual/rules.md#the-ring-on-the-earth-wire). With the pin in and the arm stretched out the stripe looks up; if it looks more than an eighth of a turn elsewhere, the joint stands a whole turn off. From then on these two are turned only by the maker's program, with its jog buttons, and on the finished arm only from the arm's page.

### 2. All six on the finished arm

**Before it:** no tool is on the arm, and the wires do not pull anywhere. On an arm that was just built two steps of ["The first power"](manual/the-first-power.md) come first: the power comes on for the first time, and J1, J2 and J3 are turned from stop to stop by hand. After a new control board they are not done again.

**Two people.** One is at the page, holds the grip and presses. The other has the pin. **Nobody is within 1.2 m while the arm moves**, and it goes on by up to 16° when the grip is let go in a move.

**When the arm wears its skin,** it stays on for every joint but J1 ([`skin.md`](skin.md)). J1's pin goes in from below, inside the base: the two pieces of the base's back cover come off first, two screws each, the corner before the other, with J1 at any angle. The other pins go in through a hole in the skin or past its edge, J4's with J5 at about 30°.

**A new control board has never seen a pin.** On an arm that has run with this computer that needs none either: the computer knows the joints, and the page asks whether they are as they were ("What the arm remembers", below). On a new arm, or with another computer, it asks for all six.

For each joint, in the order J2, J1, J3, J4, J5, J6:

1. **At the page:** "No tool is on: switch on". From the second joint on the button also asks whether the last pin is out. The arm is on now, the shoulder at half strength.
2. **At the page:** "5° towards its 0", as often as it is offered, then "To its 0". Each joint took its zero from its pin while the arm was built, so there hole and slot stand in line. Look before each press: the arm does not know yet where it stands, so it cannot try a move first and refuse it, as it does later.
3. **At the page:** "Brakes on". The drives are off now. Keep holding the grip. If it is let go, nothing is lost: once the pin is in and nobody has a hand at the arm, press reset and "Set the arm up", then go on with 5.
4. **At the arm,** only now: put the pin in. It has to go in **without force and all the way**. If it does not: see "When the pin does not go in", below.
5. **At the page:** "It is in: this is zero". **If the page asks back,** the joint says that it stands more than 2° from its last zero. A link that slipped makes less than 1°, so look again: is the pin in all the way, and in this joint? If it is, the last zero was wrong, and "Yes, I looked again" is right. The joint takes this place as 0° and saves it. Then its electronics start anew, with the drive off, and it is asked whether it says 0. That takes a few seconds. **It says 0 wherever it stood, with the pin or without.** Of a zero taken without the pin the arm notices only the shoulder's and the elbow's, and those from about 8° on, or only from 12° on when the two boards that feel gravity sit askew by all their screws allow. If the button was pressed too early, go on with the other joints until the page offers "A joint was off, or was hit". Choose that joint there, and the page asks for its pin again. Its 0 is wrong then, so hole and slot are brought in line by eye, as below.
6. **At the arm: take the pin out.** Then the next joint.

**When the pin does not go in at the joint's own 0,** its link has moved on the joint since its first pin, or the joint is another one. **Take the pin out again**, go away from the arm, press "Not yet", and turn the joint by smaller steps until hole and slot stand in line: 1°, then 0.1°. By eye one gets to about 0.1 mm. The rest is trying: slot and round hole together leave the pin 0.01 to 0.05 mm of room, that is 0.01 to 0.04° each way. So on from there by 0.02° (twice 0.01°), a try after each, first to the one side and then to the other. By sum that takes 5 to 8 tries, seldom more than 20.

**In the pictures:** on the left how the arm stands, with a ring where the pin goes in. On the right the same place from near by. The pin is red and half way in; blue is the part that holds the joint, orange the part that it turns.

![J2: the forearm points up, the pin goes in from the arm's left side](pictures/zeroing/J2.png)

**J2, the shoulder: from the arm's left,** through the upper arm into the shoulder bracket. The upper arm lies level then. **The page first asks for the elbow, J3:** its two buttons turn it until the forearm points up, at about 90°. Hanging or stretched out it would meet the bench on the way.

![J1: the pin goes in at the base](pictures/zeroing/J1.png)

**J1, the base: from below, through the top plate** into the shoulder bracket's foot, beside the base's post at the rear on the right. Hold it until it is taken out again. From above it goes only while the arm is built: on the finished arm there are less than 40 mm between the bracket's foot and the shoulder joint's body. How the other joints stand does not matter; in the picture the arm is folded up, so that the place can be seen.

![J3: the arm stretched out level, the pin goes in from the arm's left side](pictures/zeroing/J3.png)

**J3, the elbow: from the arm's left,** through the upper arm into the forearm, close beside the elbow joint's round body, on the side towards the tool. The forearm lies in line with the upper arm then: that space has to be free.

![J4: the wrist turned aside, the pin goes in from the front](pictures/zeroing/J4.png)

**J4, the forearm's turn: from the front,** through the first wrist bracket into the forearm's end wall. **The page first asks for the wrist, J5:** its two buttons turn it down to about 30°, as in the picture. There a hole in the wrist's printed shell lets the pin through, 4° to either side. Nearer to 0 J6's body is in the pin's way, and further round the wires behind J6 are. It need not go back: J5 is next, and goes to its own 0 then.

![J5: the pin goes in from the arm's left side, under J6's body](pictures/zeroing/J5.png)

**J5, the wrist: from the arm's left,** low, between J6's body and the forearm's end. It goes first through the orange bracket behind J6's body, then into the blue one.

![J6: the pin goes in from the front, through the tool flange](pictures/zeroing/J6.png)

**J6, the tool's turn: from the front,** through the tool flange into the second wrist bracket. It is the small slot half way out from the middle; the picture shows which.

**On the arm's page the joints are called** base (J1), shoulder (J2), elbow (J3), forearm (J4), wrist (J5) and tool (J6).

**It is done** when the page shows "The arm stands where it says". Then each joint is turned slowly from limit to limit once, as the last step of ["The first power"](manual/the-first-power.md) says.

**Try it without an arm:** `python Software/serve.py --open`, and in the menu at the top choose the arm whose shoulder stands 18° from where it says. The page leads through the same steps for one joint.

## Every start

Nothing has to be zeroed. The computer on, the power box on, reset, "Set the arm up", "Switch on". If the page asks for the emergency stop to be pressed once more, the control board was not awake yet when reset was pressed.

Meanwhile the arm looks after this by itself, in up to 20 seconds:

1. Each joint says where it stands, from the sensor on its output.
2. The control board brings that into the joint's travel. Whether a joint counts from -180° to 180° or from 0° to 360° when it wakes is in no paper, so -20° may arrive as 340°. As no joint travels a whole turn, only one of the two can be meant.
3. A joint that says it stands past its travel is in doubt.
4. Each joint says its own number. One with another number than the joint whose pin was in is in doubt, wherever it stands. So is one that wakes somewhere else than it stood when it last spoke ("What the arm remembers", below).
5. For the shoulder and the elbow, the boards on both sides of the joint feel which way is down. If that is more than 8° from what the joint says, its zero is in doubt.

If the page says that a zero is in doubt, see the next table. It names the joint, and leads through steps 1 to 6 above for that one. The buttons turn that joint also when it stands past its travel.

| The page says | What has happened | What to do |
|---|---|---|
| "What the shoulder says of its angle and what the arm feels of gravity do not agree", or the elbow | its zero is wrong, the link has slipped on the joint, or one of the two boards is loose | power off, and look whether both boards sit firmly. For the shoulder: the one behind its joint and the one on the upper arm at the elbow. For the elbow: that one and the one on the forearm. Then the pin of that joint |
| "Turned without power" | the joints it names are the same as before and stand elsewhere, by more than 1°. No hand does that by the way: the joints have no lever that opens a brake. It takes the maker's program, or a push so hard that the brake slips | nothing, if nobody has set a zero with the maker's program since the arm last ran: say so there, and the arm goes on. Else the pins. For the forearm and the tool also a look at the stripe behind them; more than 45° from its 0 the joint is turned nearer first |
| "A new control board" | it has not seen the zeros of these joints, but this computer has | the same |
| "… is another joint" | its own number is not that of the joint whose pin was in | its pin |
| "… does not stand where it stood when the power went" | the joint does not tell its number. So nobody knows whether it is another one, or was only turned | its pin |
| "… was found past its travel" | the joint was driven or pushed beyond its limit, and may have been turned in its seat there | with the power off, look at the screws of that joint and at the wires through it. Then its pin |
| "The zero of … is not known to the arm", or "This control board has not seen the zero of …" | taking the zero was cut short, or neither the control board nor the computer has seen it | the pin of each joint it names |
| "The arm does not feel which way is down" | a board on the arm or its wire does not answer | mend that first; no pin helps |

**A joint that is another one, or whose zero was set anew, has no turning limits** until its zero is known: it counts from anywhere, and so would they. Its pin may lie beyond them. So watch it, and go in small steps.

**With a doubt about the shoulder take the tool off before switching on weak.** The shoulder has little more than half its strength then ([`safety.md`](safety.md)). When the arm looks for its marks by itself, the tool stays on.

## When the power goes

The arm loses its 48 V at every emergency stop and whenever the grip is let go. So this is not a rare case, it happens every day. The arm is warned half a second before, and stands on its brakes by then. Only when the 48 V supply dies, a fuse blows or a wire breaks does the power go without a warning.

| When | What happens | Afterwards |
|---|---|---|
| **While the arm stands on its brakes** | nothing moves | a start like every other |
| **At an emergency stop, or as the grip is let go, while it moves** | it slows down, stands and shuts its brakes, and then its power goes. At their top speeds J4 and J6 go on by up to 16° until they stand, the others by up to 8° | look whether the arm touches anything, then a start like every other |
| **Without a warning, while it is switched on or moves** | the brakes bite after about 0.15 s. Until then a joint goes on with its speed, and shoulder and elbow fall a little: in the simulator, without any friction, at their top speeds and with 2 kg in hand, 8° at J1, 12° at J5, 15° at J2 and J3, 20° at J4 and J6 | look whether the arm touches anything, then a start like every other. If it leans on something, that does not matter for the start: it stays where it is, and is turned away from there on its page, by small steps. If it holds somebody fast: [`safety.md`](safety.md), the first rule. The joints say where they stand **now**, so the way they went on is known. If the arm stopped in a tool's holder, the page offers "Lead the arm out": it goes back the way it came |
| **While a joint takes its zero** | the joint has its old zero again, or the new one | **take the pin out first.** The arm trusts neither, and asks for the pin again |
| **The control board loses its power too** (it hangs on the computer's supply, behind the UPS) | it still remembers which joints were in doubt. If it happened in the middle of a move, it does not know where the joints stood | a start like every other, but first look at J4 and J6 on the page. If one of them shows 165° or more, to either side, it may have gone past its limit and say so from the other side. So far from 0 a look at [the ring on its earth wire](manual/rules.md#the-ring-on-the-earth-wire) does not tell the two apart. Turn the joint slowly towards 0 and watch the stripe: it has to come up towards the top. If it goes further down, stop: the joint is a turn off, and its wires come off on one side first |

**Nobody has to turn the arm to any place after a power cut.**

## When something was off the arm

**Tell the arm:** set it up, then on its page "A joint was off, or was hit", and choose the joint. From then on it runs no job until that pin has been in, and leads through steps 1 to 6. It notices some of this by itself, but not all.

| What was off, or what happened | Which pins | Does the arm notice by itself? |
|---|---|---|
| a joint, or another joint in its place | that joint, in the order below | another joint yes, by its own number. The same one put back only if it wakes more than 1° from where it stood |
| a link taken off its joint and put back | that joint | J2 and J3 from about 8° on, at worst from 12°. The others no |
| a T board or the forearm board | none. If the page then doubts the shoulder or the elbow, that board sits askew | yes |
| the control board | none, if this computer has seen the joints before. The page asks about them, with a look at the two stripes. Else all six | yes |
| a tool, wires that do not go through a joint | none | |
| the wires through J4 or J6 | that joint: its pin goes in **before** the new wires go through, and stays in until they are tied on both sides | no |
| a hard knock | the joint that was hit; if nobody knows which, all six | the joint that falls behind stops the moving arm. Whether a link has slipped it feels at J2 and J3 only |

**Another joint in its place,** or the same one put back:

1. The arm's main switch off. Its wires come out of the joint, the joint comes off; J4, J5 and J6 are done with the wrist on the bench.
2. A new joint gets its number and its brake setting first, alone on the bench: [step 4](manual/before-the-arm.md#step-4). All come with the same number; J5 gets 5.
3. The part on its output is screwed on, and before any wire goes through, its zero with the maker's program: ["At its zero"](manual/rules.md#at-its-zero). The arm's page cannot do this one: it takes a zero only from a joint that already shows less than 10° at its pin. The other settings the control board writes at every start.
4. The wires go through again. Where they go through J4 or J6, that joint's pin is in until they are tied, and the stripe on the earth wire has to look up.
5. "Set the arm up". The page says that it is another joint. If the same one was put back, "A joint was off, or was hit" tells it.
6. The pin once more, as the page leads through it. For J1, J2 and J3 the arm finds a first zero by itself, once it has learnt their magnet marks ("The magnet marks", below).

## Can a joint be a whole turn wrong?

| A whole turn of | Can it be lost? | Why |
|---|---|---|
| **the motor** (3.56° at the joint) | no, by EYOU's papers | the sensor on the output decides, not the motor's count. The joint is set to that, and the setting is read back at every start |
| **the joint, as it counts** | it does not matter | the control board brings the reading into the joint's travel |
| **the joint itself, J1, J2, J3, J5** | no | stops are in the way, at J5 its own brackets |
| **the joint itself, J4, J6** | **yes, and no sensor sees it** | they have no stop. The joint stands right and the arm goes right, but the wires through it are twisted by a turn |

When a twisted J4 or J6 can come about, and what is against it:

- **At assembly or after a repair:** the joint is turned by hand or with the maker's program. Against it: the pin in before the wires go through.
- **With a wrong zero:** the limits lie wrong with it. Against it: a joint that wakes elsewhere than it stood, or is another one, is in doubt.
- **Turned right round without power:** the stripe tells it, near the joint's 0. By the wires as they are laid the ring turns by 83° for a whole turn of J4 and by 120° for one of J6. Up to 45° from the joint's 0 the stripe is then at least 73° from the top, and at most 15° when all is well: an eighth of a turn, 45°, tells them apart. Against it: the page asks for a look.
- **When the arm runs away:** the limit is at 170°. A joint that is cut off there at full speed goes on by up to 20°, past 180° then. It wakes and says the angle from the other side: at 190° it says -170°, which would be just inside its travel. The control board knows where it stood before and takes it for 190°, so it is led back the way it went. That fails only if the control board loses its own power in the same moment.

## What the arm remembers

A joint's sensor sits in the joint, and knows its angle also after it was turned without power. But is it the joint whose pin was in, and has nobody set its zero since? By EYOU's papers each joint has a number of its own, which answers the first. For the second there is its raw count, the sensor's reading before any zero is taken off it: less the angle that the joint says, that is the zero itself, wherever the joint stands. The control board keeps both from the moment the pin was in, and where each joint stood, and compares.

**No real joint has shown yet that the raw count does what those papers say.** Until one has, the arm reads it and does not go by it (`shown` in `arm/buses.toml`, `[own_data]`).

| | How it works |
|---|---|
| **What is written down** | for each joint its number and its raw zero as its pin was in; the last angle it said, and how far beside that it may wake |
| **When** | the first two with the pin. The angle once the arm is on its brakes, or its joints have fallen silent. Into the memory that keeps the shown pins too, which holds without power |
| **When it is struck out** | before the arm is switched on. So a control board that loses its own power in the middle of a move finds nothing afterwards, instead of an old place that would accuse six good joints |
| **When it is compared** | when a joint has woken and says where it stands for the first time. Of the turns that could be meant the one nearest to its last place is taken |
| **How far beside it may be** | 1° if the joint was on its brake when it last spoke: in the simulator it moves less than 0.1° then. If it was driven, 8° and the way of 0.15 s at its last speed: that covers every power cut tried in the simulator, at all six top speeds |
| **When it is further** | the joint's zero is in doubt, and stays so without power, until its pin has been in or a person has said that nobody has set it anew. That word counts only for the same joint, by its number |
| **What the arm's computer keeps** | the number and raw zero of each joint that the control board trusts. A new control board has seen no pin; for the joints that the computer knows, the same word of a person is enough. A joint in doubt is struck out there too |
| **When nothing is written down** | nothing is compared: with a new control board, and after its own power went in the middle of a move. The first goes by what the computer keeps. For the second there is one thing to look at, above in "When the power goes" |
| **How often it is written** | up to three times each time the arm is switched on and off again. With 100 stops a day that is 300 a day, 100 bytes each. Chips of this kind stand about 100,000 erasures of each part; 16 records go into a part before it is erased. So one part alone would last 14 years, and the program uses 16 in turn ([`kept.c`](../Firmware/control/chip/core/kept.c), tried on a simulated flash by `python Firmware/control/kept_check.py`). It has not run on a chip yet |
| **When it is thrown away for one joint** | when that joint takes a new zero, or somebody asks for its pin |

**What it does not see:** a link that slipped on its joint, as the sensor inside says the same as before. For J2 and J3 gravity tells a large one; the rest shows when the arm next [looks at its base plate](#the-touch-probe-sets-the-zeros-fine).

## The magnet marks

J1, J2 and J3 each get a small magnet in the part that turns and a sensor in the part that holds the joint. As the magnet passes, the arm sees at which angle that is. The place belongs to the metal and not to the joint: another joint between the same two parts has it at the same angle. So it finds its zero by itself, without a pin and without a cover taken off. The marks are part of the arm's second version ([ADR-013](developments_plans/ADR-013-v2/README.md)). What follows runs in the simulator (`python sim/marks_check.py`, `python sim/up_first_check.py`), with a sensor and a magnet as they are assumed there; neither has been on a bench.

| | How it works |
|---|---|
| **Learning them** | once, when all six pins have shown their zeros, never on a zero that came from a mark itself. And again each time the pin of one of the three has shown its zero: a link that was off comes back a little beside its old centre, and its mark with it. Each of the three turns slowly past its mark. Takes some 70 s. The arm's computer keeps the place, how wide the field is, and what the sensor says without a magnet |
| **When they serve** | for another joint, and for one that has lost its zero: set anew, elsewhere than it stood, or against what gravity says. Not when somebody has said that a joint was off or hit, as a link may have been changed then: that is for the pin |
| **What it is worth** | a first zero, good enough to fetch the touch probe. The arm switches on and moves with it, but runs no job until the probe has set it fine. The arm's computer remembers that with the power off. The first fetch goes down onto the probe slowly, feeling for it: a mark that is a little off ends in a stop |
| **How it goes** | up first, from however the arm lies: "The way up", below. At its mark the joint turns past the magnet, back and forth. The middle between the two edges of the field is the mark. Then it turns to its true 0, stands on its brake there and takes its zero |
| **The shoulder** | cannot go straight to its 0: the folded arm would meet its base. The elbow swings over first, and the base turns to 0 |
| **How exact** | the same joint that has lost its zero comes to within 0.08° in the simulator, with 0.05 mm of creep since. **Another** joint sits a little beside the old one in its pocket, the link a little beside its old place on the joint, up to 0.27 mm together at J1 and 0.4 at J2 and J3, and its motor bends the field its own way. The table below says what that comes to |
| **When it does not work** | the magnet is lost or weak, the sensor's wire is off, or the two passes do not agree: the page says which, and the pin is left. When J4, J5 or J6 is in doubt as well, their pins come first |

**After a joint was changed,** how far the tool face comes from its old place over the touch probe's holder, whose mouths catch 1.75 mm. By sum over 400,000 changes, nothing measured (`python sim/marks_check.py how_often`):

| Another | Its zero from | Within 1 mm | Within 1.75 mm | All at its worst together |
|---|---|---|---|---|
| J1 | mark | all | all | 1.9 mm |
| J1 | pin | all | all | 2.2 mm |
| J2 | mark | 998 of 1000 | all | 3.0 mm |
| J2 | pin | 999 of 1000 | all | 3.1 mm |
| J3 | mark | 98 of 100 | all but 1 in 10,000 | 4.1 mm |
| J3 | pin | 96 of 100 | all but 3 in 10,000 | 5.1 mm |

So the pin is no truer than the mark then: each holds the link at one point some 50 mm from the axis. An arm that misses the probe feels that and stops, and somebody puts the probe on by hand.

**What the marks do not see:** they were learnt from the zeros that the pins showed. A pin that was not in all the way is wrong in the mark too; more than 1.5° beside the drawing, and the arm does not learn it.

## The way up

**On the page:** "Find its zero". One press, and the arm finds the zeros of all of J1, J2 and J3 that have lost theirs. No tool has to come off. Whoever is there stands 1.2 m away and holds the grip until it is done. Nobody has to be there for the arm to find its way; but the grip may only be replaced by the plug with the two bridges ([`electrics.md`](electrics.md)) once a real joint has pressed a scale with less than 65 N, lifting and going down.

1. **The lights blink blue for 10 seconds,** and nothing moves yet.
2. **The arm goes upright,** at 5° a second: first the upper arm, then the forearm. The boards on the two links feel which way is up, so this needs no zero. J4, J5 and J6 stay as they are.
3. **The base turns** until it sees its mark, up to its rubber stop and back if it has to. Upright the arm stays within 153 mm of the base's axis, and the nearest holder is 105 mm further out.
4. **It comes down past the marks** of the elbow and the shoulder. Now it knows where it stands, so each of these moves is tried in the simulator first.
5. **It goes to its rest pose** and onto its brakes. The touch probe is next.

It takes 6 to 6.5 minutes when all three have lost their zeros, 2.4 for the base alone.

**It pushes no harder than it must:** each of the three joints gets what the weight on it asks and 5 N·m more. When something is in its way, the joint falls behind. The arm then goes back by 5°, stands on its brakes, and the page says which joint it was. It does not look for a way round. Clear the way and press again. In the simulator it pressed on a bar over the forearm with 31 N as it rose. Going down its own weight presses as well: by sum up to 57 N at the far end of what turns, and more nearer to the joint.

**It does not go up by itself, and waits for a person, when:**

- **the gripper is on.** The way up turns what it holds upside down, and no program can tell yet whether it holds something. Take that out, then press "It holds nothing".
- **the hot tool is on and the arm may have stopped in a print.** Its nozzle may be stuck in the plastic. Free it, then press "Its nozzle hangs free".
- **the boards do not agree about gravity,** or one of them says nothing.
- **a tool hangs in its holder by half,** or nobody can tell.

Why this way and what was counted for it: [ADR-016](developments_plans/ADR-016-safe_zero/README.md).

## The touch probe sets the zeros fine

A zero that was newly set, by its pin or by its magnet mark, is a **first zero:** good enough to fetch the touch probe, and no job runs on it. The probe then touches the base plate at 18 places, and from that the arm reckons what is left in its zeros. A zero that a joint has proved by its own data is unchanged and needs nothing. It runs in the simulator, with the drawn plate and the drawn probe (`python sim/fine_check.py`); no real probe has touched a real plate yet.

| | How it works |
|---|---|
| **What it is held against** | the arm's own first touches, not the drawing: the plate is loose against the base by more than the zeros are wrong. So a new arm feels the plate once, right after its six pins, and keeps that |
| **Where it touches** | the plate's top, its front edge and its two sides. Chosen by a sum, for telling the joints apart best, and kept in `arm/touches.toml`; `python behind.py` says when the drawing has left them behind |
| **How it goes** | the arm fetches the probe slowly, feeling for it, or begins with one that somebody has put on by hand. Each place is found at 8 mm/s and then felt three times at 2 mm/s. Then the probe goes back into its holder, and each newly set joint turns to its true 0 and takes that. About 5 minutes; up to 8 with a probe put on by hand |
| **What it tells** | J1 to J5 to 0.03°, by the sum. J6 it cannot tell, as the tip stands on its axis: that joint is held against the stop of the probe's open lock ring, which it feels twice, the second time gently: to some 0.05° |
| **When nothing is taken** | a touch that misses by more than 0.1 mm: the plate has moved, or it is another probe. A joint that nobody has set and that stands more than 0.1° beside: its link may have slipped. A new zero more than 1° beside: its pin was not in all the way |
| **What it needs** | a whole probe. With a broken one an arm with a first zero runs no job |

**On the page:**

- **All six pins were in:** "All six zeros are newly set", and one button, "Feel the base plate". From this the arm knows its plate. It is never learnt while one of the zeros comes from a mark: then the page asks for that joint's pin first.
- **The plate was off, or there is another probe or stylus:** "The base plate does not fit", and the page asks which it was. "Yes: feel it anew" takes 5 minutes. If a zero was newly set since the plate last fitted, all six pins go in again, as nothing true is left to hold that zero against.
- **The arm missed the probe:** brakes on, put the probe on by hand and shut its lock ring, as the page's picture shows, switch on, "Set the elbow fine". The arm puts the probe into its holder itself once J1 to J5 are fine, and only there J6 is told.

**The arm looks for itself, each time it takes the probe:** at three of the places, on the plate's top, its front edge and a side, before the probe is used for anything. That takes some 20 seconds. By sum that finds a stylus 0.3 mm longer or knocked aside by as much, a plate that has moved by 0.5 mm, and a link that has slipped by 0.2° on any of J1 to J5; a plate moved by 0.2 mm in nine of ten cases. If something does not fit, the arm touches all 18 places, which tells a slipped link from a moved plate, and no job runs until that is settled. So a change shows at the probe's first use after it, while all zeros are still good, and not only when a joint has been changed as well.

## The arm measures itself, once

A zero says where a joint begins. It does not say that a milled part sits a tenth of a millimetre beside where it was drawn, or leans. Those errors stay for good once the arm is screwed together, so the arm finds them once. It runs in the simulator (`python sim/measure_check.py`); no real arm has done it.

| | How it works |
|---|---|
| **When** | after the arm has felt its base plate, from a button on the page: "Measure the arm". About 20 minutes, with the bench as for a print and the gripper's holder empty |
| **What it does** | it takes the touch probe, touches the base plate's top and the posts of the two holders on the bench 140 times, each place with the probe held in many ways, and puts the probe back. The places are in `arm/measures.toml`; `python behind.py` says when the drawing has left them behind |
| **What comes of it** | from 100 of the touches the arm reckons how far each joint's axis is beside its drawn place and leans, and where plate and posts really stand. The other 40 are kept out, and show on the real arm how well it came out |
| **What goes by it** | every path. Jobs, tool changes and the touch probe go on thinking in the drawn arm; on the way to the control board each path is turned into this arm's own angles, and what the joints say is turned back. Only what is about one joint alone, its pin, its mark, a single move, goes by what the joint itself says |
| **When nothing is taken** | the touches that were kept out miss by more than 0.05 mm as a rule: something has moved meanwhile. The arm then goes by what it went by before |

**How long the numbers last:**

- **They outlast the power and a restart.** They lie on the arm's computer, in `measured.json`.
- **A joint, a link or a joint's wires were off:** they are gone once somebody asks for that joint's pin, or another joint is heard in its place. The arm goes by the drawing again, and is measured anew. The page shows the button again.
- **A zero is newly shown, and nothing was off:** they stay. The touch probe sets that zero fine against the base plate as before, and what it leaves, a few hundredths of a degree, is taken into the numbers.
- **All six zeros are new and the plate is learnt anew:** they are gone, as nothing true is left to hold them against.
- **The arm is drawn otherwise:** they are not taken, as they say how far an arm is off that one drawing.

What it is worth, and what it rests on: [the study](developments_plans/ADR-018-v3/measuring/README.md).

## Decided, and not built yet

The arm is to look at its plate also at the day's first start, and not only when it takes the probe: nothing else sees a link that has slipped by a millimetre, on whichever joint ([`todo.md`](todo.md)).

## What stays open, and what was not taken

A link that slips a little on J1, J4, J5 or J6 is seen by nothing until the arm next takes the probe.

- **A battery or a held-up supply for a count of turns:** there is no count to lose. And 48 V held up behind the emergency stop would drive the arm on after it.
- **Looking for the stops at every start:** J4 and J6 have none, and the rubber on the others gives by about a degree.
- **A metal stop at J4 and J6:** more metal on a forearm that has 0.1 kg to spare, against something that one step at assembly prevents. Nor could the free threads beside J4 take one: a stop 45 mm from the axis would get 1.0 to 1.4 kN, more than spare M3 threads hold and than the joint's bearing may bear.

## What only a joint on the bench can tell

The tests are in [`todo.md`](todo.md), with the other bench tests.

| Question | What we do until then |
|---|---|
| Does it know its angle at once when the power comes back, at any place of its travel? | we count on it, as EYOU's papers say so. **If not, this page is wrong in its main point** |
| In which range does it count when it wakes? | the control board takes any |
| Does it take a zero with its drive off, and keep it? | the pin bears no load then. If the drive has to be on, it does |
| At what torque does its brake slip? | after a hard push on a standing arm: the pin |

## How exact it is

The pin has up to 0.21 mm of room, in its slot and in the round hole together, so it may stand 0.11 mm to either side at the most, and some 0.02 as a rule. Where the two holes stand comes on top, up to 0.05 mm each ([`accuracy.md`](accuracy.md)). By the play alone the six zeros together put the tool about 0.38 mm off its place (`python arm/tolerance.py`); what else adds to that, and how the finished arm is measured, is in [`accuracy.md`](accuracy.md). The boards that feel gravity are for gross faults only. The first zero comes from the pin alone, or from its mark; what the touch probe does to it is said [above](#the-touch-probe-sets-the-zeros-fine).
