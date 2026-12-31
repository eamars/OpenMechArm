# ADR-015: feeling force at the gripper

- **Asked:** Does the gripper need a force sensor, for grasping and for training models later?
- **Came out:** Not settled: a bench test with a kitchen scale decides whether the gripper motor's own torque reading is fine enough. The six-axis cell that this page recommends was not taken. Published trials show that recorded force helps wherever something is pushed, turned or opened.
- **When:** 2026-12-30
- **Subject:** Tools and their lock

**Status:** open. Studied on 2026-12-30 from papers, data sheets and sums. Nothing is drawn, bought or changed for it.

**The owner, on reading it (2026-12-30):** "I was thinking about the load cell just for the gripper, not 6axis. We may be able to read torque feedback from each joint motor but grip force is what matters." So the six-axis cell recommended below is not taken, and this page answered more than was asked. What stays of it: what force adds in published trials, what the arm feels today, and the options side by side. And then: "If the bldc used by gripper supports force feedback then no load cell I needed I guess?" The motor does report its torque and its place, so no cell is designed now: the bench test of the gripper's force on a kitchen scale against what the motor reports decides whether one is needed (`docs/todo.md`, section 4). What a cell for the grip would be, should that test ask for one, is in [`grip-cell.md`](grip-cell.md), by electronics.

**What closes it:** that bench test.

**What started it (owner, 2026-12-30):** "a load cell at the gripper is definitely going to be extremely helpful for the later world model training so I want one of the coordinator to take on that research."

## The short answer

- **Yes, force is worth recording.** With it, trained arms do much better wherever something is pushed in, wiped, turned or opened. For plain picking and placing it adds next to nothing.
- **Recommended: a bought cell for six axes between the gripper's body and its tool plate.** It feels what the held thing meets: its weight, a touch, a push, a twist. A cell for one axis would see one of these and miss the rest.
- **The grip needs no new part.** The gripper's motor already tells it to a few newtons, by its current.
- **When: after v2's cut, and before the first recording that is meant for training.** v2 needs nothing for it now: the gripper comes off whole, and the cell can speak on the tool's own CAN line. It comes before the recordings because a training set needs the same senses throughout.
- **What it costs:** 1,650 dollars at the one reseller whose page names the model, some 12,000 CNY at 7 to the dollar. The gripper gets 30 to 40 mm longer, the arm carries 0.2 to 0.4 kg less when stretched out, and the powder job's stations have to stand further out.

## What force adds, by published trials

Successes in 100 trials, or as the paper gives them.

| Work | Where the force came from | Without | With |
|---|---|---|---|
| [CW-WAM](https://arxiv.org/abs/2610.30117), a **world model** that foresees pictures, motion and force | a six-axis cell at the wrist, 150 a second (in the paper's body, not in its abstract) | peg into a hole 25, adapter into a socket 40 | 70 and 95 |
| [TA-VLA](https://arxiv.org/abs/2509.07962) | the joints' motor currents, no sensor | five tasks with contact 23, five without 85 | 78 and 87 |
| [FACTR](https://arxiv.org/abs/2502.17432), things it had not seen before | the arm's own torque sensors; the gripper motor's torque for soft fruit | 21 | 61, and 88 with a training that makes it heed the force |
| [UMI-FT](https://arxiv.org/abs/2601.09988) | a six-axis cell in each finger | wiping 16, skewering 30, a bulb into its socket 0 | 28, 70 and 60; 92, 80 and 95 when the arm also gives way to force |
| [ForceVLA](https://arxiv.org/abs/2505.22159) | force worked out by the arm | 37 | 40 as a plain extra input, 61 with a part of the model made for it |
| [VT-WM](https://arxiv.org/abs/2602.06001), a **world model** | small cameras in the fingertips | | up to 35 % more successes in tasks with contact |

**Three things to take from them:**

- **Pictures do not show force.** Of the models tried in [one study](https://arxiv.org/abs/2611.34422), none could tell more than 17 % of how a contact's force varies from its pictures. In [another](https://arxiv.org/abs/2612.30334), a world model without force let the gripper pass through a solid block in 65 of 100 imagined pushes, and with it in 5. What was not recorded cannot be won back later.
- **Force alone is no gift.** Fed in plainly it helped ForceVLA's model little, and another model in the same paper got worse, from 31 to 14.
- **[ThinkWorld](https://arxiv.org/abs/2610.37666), the owner's reference, uses colour pictures and the arm's position, and no force.** To use force it would have to be extended.

## What the arm feels today, without a new part

| Signal | How fine | What it cannot tell |
|---|---|---|
| **Grip,** from the motor's current | 1.4 to 4.8 N on each jaw are lost in the motor's friction, by [OpenArm's figures](https://github.com/enactic/openarm_teleop/blob/main/config/follower.yaml) for motors of this size; our printed gear, the rails and the springs' 2 N come on top. One step of its torque count is 0.14 N | a light touch; anything the held thing meets |
| **Push at the jaws,** from the six joints' torque | about 1 to 2.5 N, **if** each joint is known to 0.55 N·m. That is what [a learned estimate](https://arxiv.org/abs/2606.12406) reached on another arm, from motor current and ten minutes of free motion. Should 30 % of a joint's torque stay unknown, as we assume of the gears today, it is up to 16 N in the worst pose of the powder job | a cup's 0.35 N; small forces as the arm starts or turns round, when friction changes sides |
| **Motion sensor** on the gripper's board | a hard touch, as speed lost in a moment | a force that stays |

- **The joints' torque is recorded already,** 500 times a second ([ADR-002](../ADR-002-software_stack/README.md), "Recording"). So the learned estimate can be made later, from old recordings too.
- **The grip is not recorded yet,** as no program drives the gripper's motor. Whoever writes it keeps the motor's answers in the recording.

## The options

The gripper weighs 0.62 kg. The tool's contacts bring 48 V and CAN, and no more; a jaw slides 43 mm.

| | Feels | Range and fineness | Size and price class | What speaks against it |
|---|---|---|---|---|
| **A. A gauge or a button cell in one jaw** | the grip, one axis | 50 to 100 N. [One kind](https://ksensors.co.kr/en/?p=45731) begins at 5 kg; Ø13 x 7 mm by a search result | small; not priced, surely the cheapest beside D | a second opinion on what the motor tells already; a wire that slides with the jaw; a converter on the gripper's board, so a new layout |
| **B. Six axes between body and tool plate, recommended** | weight, touch, push and twist on what is held. Not the grip | two examples below: 0.05 to 0.2 N, 1,000 a second | Ø46 to 75, 20 to 24 mm high, 60 to 190 g; 1,080 to 7,598 dollars seen, some 8,000 to 53,000 CNY | length and weight |
| **C. Six axes at the wrist, before the tool mount** | the same, for every tool | the same | the same | new wires through J4 to J6, the wrist's metal drawn again, every tool further out |
| **D. Pads on the jaws' faces** | where and how the thing is touched | a [simple pressure pad](https://www.pololu.com/product/1696) tells force to 5 to 25 %. A [magnetic skin](https://arxiv.org/abs/2410.17246) gives 15 numbers | millimetres thin; simple ones cheap | they wear, and every other pair of printed jaws needs its own. The kind with a camera inside, which the world models used, needs USB, and the mount has none |
| **E. Six axes in each finger** | everything, grip too | [MMS101](https://product.minebeamitsumi.com/en/product/category/sensor/6-axis_force_torque/parts/MMS101.html): ±40 N, but only ±0.4 N·m and 5 % | Ø9.6 x 9 mm, 3 g; over 1,200 dollars by [a paper's table](https://arxiv.org/abs/2503.19225). That paper's own costs 11 dollars and is made by hand | two moving cables, a jaw no longer just printed, and 0.4 N·m is soon passed at a finger 50 mm long |

**Why B:**

- **What training gains:** the closest case found, CW-WAM, is a world model with this kind of cell in this place.
- **It asks for no wire through the arm and no pad on the mount.**
- **It is a module:** screws and one plug, and the printed jaws stay as simple as they are.
- **It feels the held thing nearly alone.** Only the gripper hangs on it. The gripper's own weight and swing can be taken off, as its motion sensor sits on the same side of the cell.

**Two examples.** Figures from the pages linked here, both resellers', unless a line says "by a search result": then the page behind it could not be opened. The makers' own sheets were not at hand.

| | [Kunwei KWR46](https://www.roboticscenter.ai/store/product/kunwei-kwr46), model B | PaXini PX6D-75, model C ([ranges](https://www.robotuo.com/robots/9e92d5e2-c3fa-4a33-a033-559f630e9b0f/), [price and weight](https://www.roboticscenter.ai/store/product/paxini-px6d)) |
|---|---|---|
| Range | 150 N, 5 N·m by a search result; the page has the sheet of model A, 50 N and 2 N·m | 200 N, 8 N·m |
| Resolution; accuracy | 0.03 %; 0.5 % of range | 0.1 %; 0.5 % of range |
| Size, weight | Ø46 x 20.4 mm, 60 g | Ø75 x 24 mm; 180 g is given for model A and 190 for E, none for C |
| Overload | three times | three times |
| CAN; supply | listed, though by a search result it needs a box of its own; 12 to 48 V | a version with CAN; 9 to 24 V by a search result |
| Price | on request; 5,830 and 7,598 dollars at two resellers by a search result, model B not named | 1,650 dollars, on back order. Model A costs 1,080, but its 2 N·m are fewer than the 3 needed here |

**PaXini's is the one to begin with, for its price.** Kunwei's is easier to fit, but costs three times as much or more. An opening offer in China at 1,688 CNY was named by a search result; its page is gone, it was not found again, and by the ranges beside it it was for model A. So it is not counted. PaXini's works by magnetism and would sit against a motor: whether that disturbs it is to be asked before it is bought, and whether its CAN runs at our 1 Mbit/s with numbers that can be set.

## What it does to the arm

By sum and by a trial in the simulator, with adapters of a guessed thickness.

| | Ø46 | Ø75 |
|---|---|---|
| Gripper longer by | about 30 mm | about 41 mm: the holder's mouth lets only Ø64 through for the first 11 mm |
| Part it carries stretched out, 2 kg today | about 1.8 kg | about 1.6 kg |
| Fingertips over the bench in the holder, 33 mm today | 3 | none: the gripper's holder has to stand higher |
| Twist on the cell with 2 kg held level | 3.0 N·m | 3.2 N·m |

- **The powder job fails as the bench stands,** with a gripper longer by 10 mm or more: the cup on the scale is 503 mm from J1, and the arm needs 550 with the smaller cell and 570 with the larger. Scale, shells and hopper can stand that much further out and stay within reach. The reach was looked at, the job was not run there.
- **On our line C** six numbers 125 times a second add 3 % to the 21 % in use, and 500 times a second 12 %. 60 % are allowed. The recording takes them as one more stream among "the tool's own values".
- **The tool's wires pass by the cell** and carry a little of the force. They need a loose loop there.
- **How it fails:** a hard sideways knock at the jaws, from about 110 N on for the smaller cell and 180 N for the larger, is more than its overload. It is rare and shows as a zero that has moved. The cell is replaced; it gets no guard.

## Recommendation, and when

**Option B, with PaXini's 200 N, 8 N·m cell as the example, after v2's cut and before the first recording meant for training.**

- **Not into v2:** training is three to six months away at the least, and it would open the gripper, its holder and the powder bench again just before the manual.
- **One check before the order, on the finished arm:** ten minutes of free motion, then known weights in the jaws. If the learned estimate from the joints comes within 1 N, the cell is not bought.

**What each area would do:**

| Area | |
|---|---|
| Mechanical | two adapters, the gripper further out, its holder higher, the powder job's stations further out |
| Electronics | the cell's cable. The gripper motor's second socket, unused, may give it 24 V and CAN: to be checked in the motor's manual. That 24 V rises to 28.7 for moments, and a search result names 24 as the most for PaXini's cell. Its sheet has to say; if so, it needs a small regulator |
| Software | the gripper's board hears the cell, takes off the gripper's own weight and says six numbers; the recorder keeps them |
| Making and assembly | the gripper's pages and its step in the order of assembly |

**One more use, an idea and not counted above:** with such a cell a person can lead the arm by its gripper, although its gears do not follow a hand. How the arm is taught is still open in the to-do list, and training needs somebody to show it things. The hand's push and the work's push then arrive in one reading, which that study would have to solve.

## What was not checked

- **The papers' trials are their authors' own,** mostly some 20 a task, on other arms and other jobs than ours.
- **The joints' friction is unknown** until one stands on a bench, and with it how good the free signals are.
- **Prices move fast** and are to be looked up again on the day.
