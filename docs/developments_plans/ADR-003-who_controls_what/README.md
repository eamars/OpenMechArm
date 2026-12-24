# ADR-003: who controls what

**Status:** proposed, 2026-12-25. That a real-time control board leads the arm, with the Jetson above it, is decided ([ADR-002](../ADR-002-software_stack/)). This is about the processors on the arm: do they take part?
**Closed when** it is decided, and a watch in real firmware passes the failures below in `check.py`.

**Recommended: one board leads all six joints, and a second small processor beside it watches.** The boards on the arm sense and report, and nothing that moves or stops the arm hangs on them.

![Who leads, who watches](watch.svg)

## The one failure that is still open

A control board that hangs, a broken wire, a failed joint, a lost Jetson: the arm stands by itself within half a second in each case (`python sim/bus_check.py`). What nobody catches today is a control board that is **alive but wrong**: it goes on beating and sends a joint somewhere else.

![One joint runs away](runaway.svg)

- **Opening the emergency stop's loop is too slow for this.** The loop waits half a second for the controller to brake, and this controller is the one that is wrong. Then the power is cut and the arm falls until the brakes bite.
- **Falling silent is quick and gentle.** Each joint has room for five heartbeats that it needs to hear (EYOU's 0x1016). Ours need two: the leader's and the watch's. Without one of them a joint slows down under power and brakes, by itself. No contact, no added wire.
- **The watch has to know the path.** One that knows only limits, speeds and the bench notices some cases seconds later, and the arm still hits something in 9 of 96. So the Jetson sends the path to both.
- **It must not stop an arm that does nothing wrong.** Six seconds of swinging with one frame in a hundred disturbed: it says nothing.

Figures: `python docs/developments_plans/ADR-003-who_controls_what/failures.py`, two minutes. The control board's part is its real firmware; the watch is a stand-in. The arm is empty-handed and swings all six joints over a bare bench.

**What the watch does not catch:** a path that is wrong already when the Jetson sends it, as both get the same one. Against that stand the planner's test, the limits in both processors, and the speed rule. Nor a mistake in what both take from `arm/`. So the watch gets its own small program, and shares with the leader only the numbers.

## The options

| | A. One board leads, nobody watches | **B. One board leads, one watches** | C. The forearm board leads J4 to J6 | D. A board at each joint |
|---|---|---|---|---|
| **Leader alive but wrong** | 20 of 96 cases hit something, 63 more run a joint to the end of its travel, or still move after 4 s | all 96 stand within 0.84 s, nothing touched | as A, on two boards | as A, on six |
| **Leader hangs** | stands after 0.35 s | the same | the same for its joints; the others about 0.05 s later | the same |
| **A board on the arm fails** | the motion does not notice | the same | the wrist stops, then the rest: about 0.5 s | that joint stops, then the rest |
| **The watch fails** | - | hangs: stands after 0.48 s. Talks nonsense: 0.35 to 0.55 s | - | - |
| **Firmware that has to be right** | one | either of two | two, and the handing over between them | seven |
| **Joints in step** | all from one processor | the same | 0.02 mm beside the path if one frame late, 0.07 mm for 0.5 ms | about the same as C |
| **Our own line, busy at worst** | 49 % | 49 % | 91 % at 500 a second, so the forearm has to fill in the path itself | 133 %, so every board has to |
| **Wires in the bores, J1 to J3** | 10, 10, 8 thin ones | the same | two fewer | four, four, two fewer. The thick 48 V wires wear out first in every option |
| **Walls between control and power** | as [ADR-001](../ADR-001-hardware_stack/) has them | none more | the forearm board now moves joints, so it needs an isolated supply and three isolated lines | the same on six boards |
| **What it adds** | nothing | one processor module and a few gates | - | two boards where no room is kept |

**Simulated:** the leader's failures in A and B, the watch's own, the steps (`steps.py`, geometry of the hardest print). C's and D's failures are put together from the same runs, not run as such. Wires, load and walls are the electronic coordinator's sums. That the watch fits on the control board, with its transmit wires joined to the leader's by gates, is reasoned and waits for the electronic coordinator's word.

**D with fewer boards** (T boards for J1 to J3, the forearm board for all of the wrist) needs no new boards and is C four times over: the same walls and the same split of the path, on four boards.

## Why not the others

- **C and D** win a little room in the bores, which does not run out in any option. They pay with moving power into boards that share their supply with the motors.
- **A** is the simplest, and good enough for every failure but one. What it leaves open is a crash at up to 0.6 m/s, and a joint takes two months to replace.
- **The watch on the arm**, on the T board at J1, does the same. It would need both joint lines and an RP2350 on that board only, and a jump on the 48 V line that trips it would stop the arm. Beside the leader it needs neither.

## What the boards on the arm still do for safety

They see what the lines do not: a jolt the planned motion does not explain, a housing that gets hot, the trunk's volts. They report it, and the control board stops the arm. That takes one frame and one cycle, about 2 ms. If such a board is silent, the job ends in an orderly stop.

## What stays possible later

- **A force sensor in the tool, or a model that reacts faster than the path in hand:** corrections go in on the control board, behind the path, and reach all six joints 2 to 3 ms after the sensor. The watch then has to be told how far a correction may go.
- **A second arm** gets its own control board. The Jetson's side does not change.
- **Without the watch** the arm runs as A: its place stays empty and one setting per joint falls away.

## For the bench, with the first joint

- Does it obey two heartbeats, and stop when either is missing? Without that, B has to stop the arm by a message instead.
