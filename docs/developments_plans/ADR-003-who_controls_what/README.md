# ADR-003: who controls what

- **Asked:** What stops the arm when its control board is alive but wrong, and do the boards on the arm take part?
- **Came out:** A second small processor on the control board. It can only stop, never lead. In 96 simulated faults the arm then stood within 0.35 s and touched nothing; without it 11 hit something. The boards on the arm sense and report, no more.
- **When:** 2026-12-25

**Status:** decided by the master coordinator for the owner, 2026-12-25: B. Built and closed the same day, in simulation; nothing has run on a chip yet. That a real-time control board leads the arm, with the Jetson above it, is decided ([ADR-002](../ADR-002-software_stack/)). This is about the processors on the arm: do they take part?
**Closed when** a watch in real firmware passes the failures below in `check.py`. It does: `python sim/watch_check.py`.

**One board leads all six joints, and a second small processor beside it watches.** The boards on the arm sense and report, and nothing that moves or stops the arm hangs on them.

![Who leads, who watches](watch.svg)

## The one failure that was open

A control board that hangs, a broken wire, a failed joint, a lost Jetson: the arm stands by itself within half a second in each case (`python sim/bus_check.py`). What nobody caught is a control board that is **alive but wrong**: it goes on beating and sends a joint somewhere else.

![One joint runs away](runaway.svg)

Both watches in the picture know the path.

- **Opening the emergency stop's loop is too slow for this.** The loop waits half a second for the controller to brake, and this controller is the one that is wrong. Then the power is cut and the arm falls until the brakes bite.
- **Taking the leader off the lines is quick and gentle.** Whatever the leader sends passes a gate, and the watch holds the gates open by a signal that has to keep changing. When it stops, they shut within 4 ms. Each joint then misses the leader's beat, slows down under power and brakes, by itself, as it does when the leader hangs. How the gates are built, and what happens when one of their parts fails: [the control board's page](../../../Hardware/boards/control/README.md).
- **The watch can only stop, never lead.** It has no way to send on any line. It hears all three, so a jolt or a hot housing that a board on the arm reports reaches it too.
- **A heartbeat of its own, that the joints need besides the leader's, would be as quick, but not safe:** a wrong leader can reset the joints and switch them on again. A joint watches a heartbeat only from the moment it hears it, so it does not miss the watch any more. Tried on the simulated joints: they come on and stay on.
- **The watch has to know the path.** One that knows only limits, speeds and the bench notices some cases seconds later, and the arm still hits something in 3 of 96. So the Jetson sends the path to both, and the leader gets no point that the watch has not confirmed.
- **It must not stop an arm that does nothing wrong.** Forty seconds of swinging with one frame and one message in a hundred lost, and a whole print (`python sim/job_check.py`): it says nothing. Nor when the Jetson goes, the arm slows down on its path and stands, and goes on later.

Figures: `python docs/developments_plans/ADR-003-who_controls_what/failures.py`, two minutes. Leader and watch run their own firmware; the ways that were not taken are stand-ins. The arm is empty-handed and swings all six joints over a bare bench; its shape and limits are those of 2026-12-25.

## What the watch goes by

Its program is `Firmware/control/watch/`. It says yes only while all of this holds; what it says when something does not is in [`arm/buses.toml`](../../../arm/buses.toml), `[no]`.

| | |
|---|---|
| **The gates shut when they should** | tried at every start: with its pin low, with it high, and with the leader's own no. Only then do both say yes, and it has to hear the leader on every line |
| **Each joint would stop by itself** | it has heard the joint take the heartbeat's setting, and the joint has not started anew since. Otherwise shutting the gates would not stop it |
| **Each joint is switched on where it stands** | within 0.2° |
| **Every target is on the path** | to two of the joint's counts. The leader does not say where on the path it is, so the watch keeps every place where it can be by now: never backwards, no faster than the clock, both lines at the same place |
| **Every joint goes where it is sent** | it may lag twice what the joint itself allows. The joint counts from its own smoothed way, which comes later than the target |
| **No joint may push harder than it should where it stands** | by what each joint says itself, every 20 ms. The shoulder's rear stops do not stand its full torque ([ADR-005](../ADR-005-shoulder_stop/)): with it behind -95°, the gates shut at once. The same when another joint moves while J6 has the lock ring's torque, or J6 keeps that for more than ten seconds |
| **The shoulder gets its full torque only when gravity bears out where it stands** | by the two boards on the shoulder's links, whose motion sensors the watch hears on our own line. It works the angle out for itself, with its own code. Full torque without that: the gates shut, at once if the shoulder has moved by 0.2°, else after two thirds of a second, as the leader may be a moment ahead |
| **The leader stops the arm when it should** | a joint that fails or falls silent, or the Jetson asks for a stop: the leader has 50 ms, then the watch does it |
| **The leader stops the arm when the power box says so** | the emergency stop, the grip and the heat switch open two contacts, which the watch reads at pins of its own. The leader has 10 ms, as the joints lose their power 0.45 s after the button ([`safety.md`](../../safety.md), "The emergency stop, in two steps"). Neither lets the arm be set up before it has seen both contacts open and shut again |
| **Nothing is changed in a joint while the arm is on** | no setting, no restart |
| **The computer's side and the arm are apart** | no monitor's earth and no rubbed-through wire joins them ([how it sees that](../../../Hardware/boards/control/README.md)). Tried with a join made on purpose when the board gets its power, 15 s, then looked at every 5 s. Found while the arm moves: the Jetson brings it to a stand on its path, and ten seconds later the gates shut. That stays so until a person sets the arm up again, or a wire that touches now and then would stop the arm and start it again |

**What the watch does not catch:** a path that is wrong already when the Jetson sends it, as both get the same one. Against that stand the planner's test, the limits in both processors, and the speed rule. Nor a mistake in what both take from `arm/`. Nor a wrong zero of any joint but the shoulder: all else goes by the angle that the joint says. So the watch has its own small program, and shares with the leader only the numbers, the packing of the Jetson's messages and, since the arm can be led by hand, the speed rule. A mistake there would be in both.

## The options

| | A. One board leads, nobody watches | **B. One board leads, one watches** | C. The forearm board leads J4 to J6 | D. A board at each joint |
|---|---|---|---|---|
| **Leader alive but wrong** | 11 of 96 cases hit something, 66 more run a joint to the end of its travel, or still move after 4 s | all 96 stand within 0.35 s, nothing touched | as A, on two boards | as A, on six |
| **Leader hangs** | stands after 0.35 s | the same | the same for its joints; the others about 0.05 s later | the same |
| **A board on the arm fails** | the motion does not notice | the same | the wrist stops, then the rest: about 0.5 s | that joint stops, then the rest |
| **The watch fails** | - | stands after 0.35 s. If it says yes for ever: as A | - | - |
| **Firmware that has to be right** | one | either of two | two, and the handing over between them | seven |
| **Joints in step** | all from one processor | the same | 0.02 mm beside the path if one frame late, 0.07 mm for 0.5 ms | about the same as C |
| **Our own line, busy at worst** | 49 % | 49 % | 91 % at 500 a second, so the forearm has to fill in the path itself | 133 %, so every board has to |
| **Wires in the bores, J1 to J3** | 10, 10, 8 thin ones, without the cameras' | the same | two fewer | four, four, two fewer. The thick 48 V wires wear out first in every option |
| **Walls between control and power** | as [ADR-001](../ADR-001-hardware_stack/) has them | none more | the forearm board now moves joints, so it needs an isolated supply and three isolated lines | the same on six boards |
| **What it adds** | nothing | one processor module, a gate for each line and a second cable to the Jetson | - | two boards where no room is kept |

**The figures are those of the day of the decision, 2026-12-25.** On 2026-12-28 the bores of J1 to J3 hold 22, 14 and 12 thin wires (`arm/wiring.toml`). All that came are the cameras', which pass there in every option. Our own line is busy 20 % of the time at worst, 43 with a tool that says whatever it can (`python arm/buses.py`).

**Simulated:** the leader's failures in A and B, the watch's own, the steps (`steps.py`, geometry of the hardest print). C's and D's failures are put together from the same runs, not run as such. Wires, load and walls are the electronic coordinator's sums.

**D with fewer boards** (T boards for J1 to J3, the forearm board for all of the wrist) needs no new boards and is C four times over: the same walls and the same split of the path, on four boards.

## Why not the others

- **C and D** win a little room in the bores, which does not run out in any option. They pay with moving power into boards that share their supply with the motors.
- **A** is the simplest, and good enough for every failure but one. What it leaves open is a crash at up to 0.5 m/s, and a joint takes two months to replace.
- **The watch on the arm**, on the T board at J1, does the same. It would need both joint lines and an RP2350 on that board only, and a jump on the 48 V line that trips it would stop the arm. Beside the leader it needs neither.

## What the boards on the arm still do for safety

They see what the lines do not: a jolt the planned motion does not explain, a housing that gets hot, the trunk's volts. They report it, and the control board stops the arm. That takes one frame and one cycle, about 2 ms. If such a board is silent, the job ends in an orderly stop.

## What stays possible later

- **A force sensor in the tool, or a model that reacts faster than the path in hand:** corrections go in on the control board, behind the path, and reach all six joints 2 to 3 ms after the sensor. The watch then has to be told how far a correction may go.
- **A second arm** gets its own control board. The Jetson's side does not change.
- **Without the watch** the arm runs as A: its place stays empty.
