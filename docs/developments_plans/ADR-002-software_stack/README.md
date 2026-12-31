# ADR-002: the software stack

- **Asked:** Who speaks to the joints, in which language, and what runs on the arm's computer?
- **Came out:** The control board speaks to them 500 times a second, in CANopen, as on every line; the Jetson plans and sends the path 0.2 s ahead, in plain Python without ROS. One HTTP interface serves people and agents; every job is recorded in one file.
- **When:** 2026-12-25

**Status:** decided, 2026-12-25; being built. The boards themselves are [ADR-001](../ADR-001-hardware_stack/).
**Closed when** the whole chain moves the simulated arm: a job on the computer, the control board's firmware, simulated joints on simulated lines, with every rule of [`todo.md`](../../todo.md), section 5, shown to hold.

![What runs where](stack.svg)

## The decisions

| | Decided | The other way, and what it costs | |
|---|---|---|---|
| **1. Who speaks to the joints** | The control board, 500 times a second. The Jetson works out the path and sends it 0.2 s early | The Jetson does it all, one program less. Then a held-up Jetson jolts the arm, and a restart ends the job | decided by the owner, 2026-12-25 |
| **2. The language on our own line** | CANopen, the joints' own, for our boards and tools too. Only the small part we need | A protocol of our own: shorter messages, but a second thing to write, to simulate and to learn | decided 2026-12-25 |
| **3. What is recorded** | Everything as it happened, one file a job (MCAP). The training set (LeRobot) is made from it on the workstation | Straight into the training format: one step less, but its picture rate and choice of data are fixed for good on the day of recording | decided 2026-12-25 |
| **4. The Jetson's programs** | Python, plain Linux, no ROS | C++: nothing here needs its speed, and planner and simulator are in Python already. ROS 2 brings ready planners and viewers, and ties us to its versions, its messages and its way of starting | decided 2026-12-25 |
| **5. The door for people and agents** | One HTTP interface that explains itself, after the owner's [principles](https://github.com/eamars/OpenTrickler-RP2040-Controller/blob/main/docs/articles/agent-facing-interface-design-principle.md). The web page uses the same one | A separate one for each: two to keep in step | decided 2026-12-25 |

Settled before this page: RP2350 first, CAN by can2040, the Jetson, no training here, GPL v3.

**Which Jetson** is chosen in [ADR-001](../ADR-001-hardware_stack/). The programs here ask little of it: about 1.5 GB of memory and one or two processor cores, estimated from the simulator's own (0.6 GB at most, 0.35 ms for each pose tested, on a PC).

## 1. Who speaks to the joints

![A late computer](late.svg)

`python docs/developments_plans/ADR-002-software_stack/late.py` makes these figures with the simulated joints, and with the control board's own firmware for its half. How fast the joints' own loops are is assumed, so read them as sizes.

| Asked | Found |
|---|---|
| Is a Jetson late? | Yes. The standard system on an Orin Nano, its processor busy: about one round in a hundred more than 1 ms late, and [2 to 8 ms](https://wiki.seeedstudio.com/deploy_preempt_rt_kernel_with_prebuilt_deb_package_on_recomputer_jetson/) at worst. The real-time system: 0.01 to 0.15 ms, but NVIDIA calls it a [developer preview](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/SD/Kernel/RealTimeKernel.html). We found no measurement on an Orin with a trained model running. A restart is always late |
| Has it the lines? | No. [One CAN line](https://docs.nvidia.com/jetson/archives/r39.2.2/DeveloperGuide/HR/ControllerAreaNetworkCan.html) on Orin Nano and NX, two on AGX Orin. We need three |
| Can the RP2350 do it? | Yes. can2040 runs [three lines](https://github.com/KevinOConnor/can2040/blob/master/docs/Features.md) on one, and a full line takes 15 % of one of its two cores. Each joint line is busy 46 % of the time at worst (`python arm/buses.py`). Not tried on a chip yet |
| Does the path get worse on the Jetson? | Hardly: 0.1 mm for 20 ms late, and each time a jolt. How hard hangs on what it does next: 40 % of the rated torque if it goes on where it was, up to 128 % if it catches up |
| When is the job lost? | On the Jetson: when it restarts, and after 50 ms of silence as the joints are set. They could wait longer, but then they also wait longer when something is really wrong. With the control board: not by this. The arm stands on its path and can go on from there once the Jetson is back |
| What speaks for the Jetson? | One program less, and no delay. The 0.2 s in hand are a delay: fine for a known path, too long for a model that reacts to what it sees. It is one number, and may go down to about 0.05 s |

**Who does what, then**

| Control board | Jetson |
|---|---|
| Sets up each joint, reads it back, refuses a wrong one | Plans, and tries each path against the arm's shapes, the bench and the growing print before it sends it |
| Streams; with 0.1 s of path left it slows down **along it** and stands. After a minute without the Jetson it hands over to the brakes | Sends the path early, marked as tried. Without that mark the board takes no point that moves the tool faster than 0.15 m/s |
| Stops all joints when one fails or is silent | Shows why, and what to do |
| Switches the tool's 24 V; heat goes off when the Jetson has been away for a minute | Sets temperatures |
| Never starts anything by itself after a stop | Asks the person |

The emergency stop cuts the power without either of them. The control board hears of it half a second before, from the power box, and has the arm on its brakes by then ([`safety.md`](../../safety.md)). If the control board itself hangs, every joint stops by itself: 0.35 s in the simulation.

## 2. The joints

EYOU's library is not used: it comes compiled, for Linux and Windows, not for the RP2350. What we need of the protocol is small, and written down once in [`arm/buses.toml`](../../../arm/buses.toml): each joint's number, what goes round every 2 ms, and what each joint must be set to.

| Rule (`todo.md`, section 5) | How it is kept | Shown in simulation |
|---|---|---|
| Refuse a joint with wrong settings | 27 settings, written and read back at each start (`python arm/buses.py settings`) | yes: a joint as shipped is found out |
| Joints stop when the controller hangs or a wire breaks | heartbeat every 10 ms; a joint waits 50 ms | yes: 0.35 s, and 0.45 s for a broken wire |
| Stop on any fault | the board stops the other five | yes: 0.45 s, slowing down under power |
| Nothing starts by itself after a stop | the board switches nothing on until the joints are set up again, on purpose | yes |
| No joint is sent past its turning limit, or faster than its speed limit | the board refuses such a path before it moves | yes, each joint both ways |
| No joint pushes harder than its hard stops stand ([ADR-005](../ADR-005-shoulder_stop/)) | the board tells each joint every 20 ms how hard it may push, each way, by where it stands, and each joint says which limits are in force. Another answer, or none for 0.1 s: the arm stops. The watch goes by the joints' own word too | yes: `python sim/limits_check.py`, with a joint, the board and a job that do it wrong |
| A wrong zero does not leave the shoulder its full torque at the rear stops | after each set-up it stays at 33 N·m, lifting near level at 40, until gravity agrees: the boards behind the shoulder joint and on the upper arm feel which way is down, and the angle between the two has to be the joint's, within 8° (the watch: 9°). The boards themselves are 6.9° beside the truth at most in 997 arms of 1000, so up to 15.9° can go unnoticed, and 24° were every error at its worst at once. A wrong zero alone does harm from 25° on; from 18.6° if the shoulder also keeps its torque, which takes a second fault. In doubt, or without one of the boards, the arm stays on its brakes and the computer says why. Only a person's own second command, "switch on weak", switches it on then, to look for the zero pin; no job and no program gives it, and the interface has to ask a person for it. Looked at again whenever shoulder and base stand, as a base that brakes shifts what the boards feel: a link that has slipped stops the arm | yes: the same check, with wrong zeros, crooked boards, a leaning bench, a base that brakes hard and a slipped link |
| J6 has the lock ring's torque only at a holder | the computer may ask for it while the arm stands at one (section 3, "Changing a tool"), for 10 s at most. Until J6 has said that it is gone, no other joint is sent anywhere. That does not hang on the computer remembering it | yes |
| Speed rule | the board works out itself how fast elbow, tool face and tool tip go, and refuses an untried path that is faster | yes, against the arm's geometry in 400 poses with as many tools |
| A path is tried before it runs | the planner looks at every 1.5 mm of motion: nothing nearer than 1 mm, the print as it grows, each joint's torque | yes, with a print 8 mm too high, a post, a wire in the way |
| UPS, warmth, tools | control board and Jetson, as above | comes with them |

**2 ms stays.** On paper a joint runs smoothly on it: it draws a straight line between two targets and averages over 4 ms, which is two of ours. If the bench says otherwise, 4 ms is EYOU's own example, and only a number changes.

**Found in EYOU's papers on the way, and dangerous if missed:**

- As shipped a joint slows down on a fault at about 5,900°/s², 10 to 20 times what our sums for the 48 V line count with. We set it.
- Their worked example sends target 0 while it switches a joint on. A joint that stands elsewhere would run there at full speed. We always send where it stands.
- As shipped a joint may let go on a fault, and the arm falls until the brakes bite. The papers contradict each other, so we set every option that has a say.
- A joint's torque limit is counted at its motor, before the gear, and EYOU does not say how much the gear loses. We assume 30 %; the bench has to measure it.
- Its turning limits are forgotten with the power off, and may not work at all as shipped. The control board keeps them itself.

**Between the Jetson and the board** nothing is confirmed. The board says every 2 ms how things stand and which point of the path it waits for; whatever got lost is sent again. So a bad wire, a late Jetson and a program that starts anew are all the same case. The messages stand in [`arm/buses.toml`](../../../arm/buses.toml) too, and a computer whose `arm/` is not the board's is not listened to.

## 3. Our own boards and the tools

- **Each board is a CANopen device like a joint,** with its number, a heartbeat and faults. One piece of code speaks to all, one simulation covers all. **It has nothing to set up:** firmware and control board are made from the same `arm/buses.toml`, and a board made from another one is not started.
- **When one of them has something to say:** a knock while the arm moves stops the arm at once, and the watch sees to it that it does. A board that gets too hot, falls silent, or cannot tell any more how warm it is, brings it to a stand on its path first. What was missing already when it was switched on, a board or a temperature sensor, the arm goes without, and the computer is told: nothing that moves or stops the arm hangs on one. But without the board behind the shoulder or the one on the upper arm nobody vouches for the shoulder's zero, and only a person can switch the arm on, weak (section 2).
- **A knock is speed lost in a moment:** 50 mm/s within 8 ms. Not how hard something pushes: a hard thing touched at 15 mm/s pushes with up to 1.6 g, nearly as much as a pinned hand hit at 250. So a touch on purpose needs no exception, only a speed: 20 mm/s at most. It then costs less speed than a knock does, whatever is touched.

  | In the simulator, at the board that feels it most | Speed lost |
  |---|---|
  | quickest moves, all joints at 150 degrees/s² | 20 mm/s |
  | a hard thing touched at 15 mm/s; at 20 | 31; 43 |
  | a hand that cannot give way, hit at 100 mm/s: **not noticed**; at 150; at 250 | 49; 78; 141 |
  | a free forearm, upper arm, chest or belly, hit at 150 mm/s; at 250: **not noticed** | 19; 28 |
  | a hard thing hit at 80 mm/s | 158 |
  | a loose block of 5 kg pushed away at 320 mm/s: not noticed | 27 |

  **It guards the arm and the work, not a person.** Somebody who can give way is pushed aside without the arm noticing. A hand that cannot is squeezed: at 100 mm/s without the arm noticing, at 150 it is noticed when about 300 N are on it. How hard it is squeezed follows from the joints' torque limits, 280 N at 100 mm/s with the arm in front of itself. What protects a person is the hold-to-run grip and the emergency stop ([`safety.md`](../../safety.md)). How stiff a body is comes from a [table after ISO/TS 15066](https://inmotion-v2-preview.pages.dev/resources/cobot-safety/iso-ts-15066-body-region-force-limits/): hand 75 N/mm, forearm 40, upper arm 30, chest 25, belly 10. Assumed: 0.6 kg of hand, 2 of forearm, 3 of upper arm, 40 of the rest, and how hard a joint's drive pushes on.
- **A move can end at a touch.** The path names the sign it looks for: J6's torque at the lock ring's end, the touch probe's contact, or a tool under the bare flange. The control board looks every 2 ms, brings the arm to a stand along the path and says where it was felt: 1 mm further at 10 mm/s.
  - **No touch by the path's end is a fault,** and the computer is told. So such a path ends soon after where the touch should come: a contact that never opens does not tell, and the arm would press on.
  - **The probe's contact is taken at its first word,** as its wire is filtered and every millisecond counts. Is it shut again once the arm stands, it was no touch, and the search goes on. It goes at 20 mm/s at most.
  - **Onto a tool the flange goes down at 8 mm/s,** and stops for whatever pushes back as well, before the wire can tell: the arm's own ring that is shut, for one.
- **All lines beat together.** The control board sends its sync on the three lines at one instant, so the extruder, the lights and the sensors keep step with the joints.
- **The tool has a line of its own behind the forearm board** ([ADR-001](../ADR-001-hardware_stack/)), which passes on what is meant for it. It serves the isolation, keeps a broken tool off our boards, and lets a bought part with its own protocol, like the gripper's motor, sit there without disturbing anyone.
- **A line on which nothing gets through is left alone.** When for 100 ms nobody has acknowledged anything, or more frames were broken than whole, a program of ours stops sending there and tries one frame a second, for 5 ms. It goes on listening, and the first whole frame brings the line back. The reason is a wire that touches 48 V: it is the sending that would burn the CAN part ([`Hardware/boards/control`](../../../Hardware/boards/control/README.md)). The computer says which line it is. One piece of code does this for the control board, all boards and the tools ([`Firmware/shared/lines.h`](../../../Firmware/shared/lines.h)). It counts broken frames, not attempts: a frame that has to let a more urgent one go first is an attempt too, and a busy line would look dead.
- **To the control board the tool is one more board.** The forearm board lets only the tool's own messages through, four for each sync at most, so that one that babbles, or takes itself for the control board, stays on its side.
- **A tool is named twice:** by a resistor in it, which is read also without power, and by itself once it has its 24 V: kind, version, number. The two have to agree. A tool without a board of its own, the touch probe, has only the resistor, and gets no 24 V. Its contact changes what the wire reads, from 2.2 to 10 kΩ, which is how a touch is told; 10 kΩ is the hotend's as well, so only a tool that was read at rest first counts as a probe. **So the resistor alone is not enough for a tool with a board of its own:** a probe with a worn contact reads like the gripper, one that presses on something as the power comes back like the hotend. The control board takes a path for such a tool only once its board has answered since the tool came on, for a job, a tool change and a move by hand alike. If it was not asked yet, the computer gives it the 24 V for that. Its power may go afterwards, it is still known. Only within 20 mm of a holder the resistor is enough, as the place says the same. Its weight, tip and limits stay in `arm/`.
- **A tool that comes or goes without its ring being seen open is in doubt.** No tool can do that, so the ring's switch is stuck shut or the wire that tells is broken. The forearm board says so; no tool gets its 24 V, and the arm takes no path, not even as a bare one, as a tool may hang there. At a holder it may still lift clear of the tool. The doubt ends by itself when the ring is seen open, which neither fault can feign. It is forgotten when the forearm board starts anew (`python sim/tool_check.py`).
- **Paths are made for one tool,** and the control board takes them only while just that one is firmly on. Another one, an unknown one or a ring that is not shut: no path. When a tool comes loose or falls silent while the arm moves, the arm comes to a stand on its path. While the arm stands, a tool may be changed by hand; the arm itself has a rule for that, next.
- **Changing a tool.** The program for it, [`change.py`](../../../Software/change.py), looks after each step whether what should be so is so, and undoes what it began when it is not. What must hold whatever that program does, the control board sees to:
  - The computer says "at a holder" while the arm stands there. Only then may the ring be open and J6 have its higher torque. It ends by itself when the tool face is 20 mm away, and points of a path from before are forgotten.
  - A tool that still hangs on the flange with its ring open is carried no further than that: the arm stops. Nor can the computer name a new place while a ring is open under a tool, or it could carry one anywhere, 20 mm at a time. After a stop the board takes the same place again, as it remembers where it was.
  - There every path counts as untried, 0.15 m/s at most, as the arm is meant to touch and nobody can try that beforehand.

  The board cannot know whether a holder is really there. A computer that says so elsewhere gains slow moves of 20 mm, and J6's higher torque for 10 s.
- **A hot hotend is not taken off,** as its fan stops with its 24 V. It says its nozzle's temperature itself. Unknown counts as hot, and it is asked twice: before the arm sets off, and in the holder, just before the 24 V go.
- **After a stop inside a holder the arm does not go on by itself.** A new change sees that and says so; a person has the arm led out ("lead out" in [`by_hand.py`](../../../Software/by_hand.py)). How the arm stands, how far J6 is turned and the wire that tells of a tool say all that is needed, so nothing has to be remembered: it works after the power has failed too. A ring that stopped half way is opened, and the tool stays in its holder; a tool that is firmly on comes along.
- **The tool's 24 V** is asked for by the job and never comes back by itself. It takes up to 0.6 s to come. When it does not come within one second, as with a short in the tool, the job asks once and then for a person. It stays on while the control board or the forearm board starts anew, as a hot hotend needs its fan. When a tool loses it on the way, the arm comes to a stand on its path.
- **No 24 V on open contacts: the circuit forbids it, and the forearm board's program is a second guard** ([its page](../../../Hardware/boards/forearm-board/README.md)). It reads the wire that names the tool by a way of its own and takes the 24 V away 6 ms after that leaves the tool's range. With no tool on, it tries for a millisecond whether the circuit still refuses them: at its start, when a tool has gone, and once a minute. If the circuit does not, no tool gets its 24 V any more, and the computer says why (`python sim/tool_check.py`).
- **Lights** take a colour, a pattern and a brightness, not single LEDs. The arm shows its state with them, the same way everywhere: standing, moving, waiting for a person, fault.
- **New firmware goes over the line,** some 12 s a board and 10 of them its trial, into a second slot beside the program that runs. The board starts it once, on trial. **It is kept only when the control board says so:** after the board has been there for 10 s without a break, with a program made from the control board's own text, and while the arm is on its brakes. Whatever starts the board anew before that brings the old program back, a power cut too. The RP2350 has all this built in, and restarts by itself after 16.7 s at the latest, whatever the program does ([its maker's start-up program](https://github.com/raspberrypi/pico-bootrom-rp2350)). The owner's trickler already uses the two slots. No USB on the arm: a laptop plugged in there would join the two sides that are kept apart.
  - **Shown in the simulated firmware** (`python sim/boards_check.py`): a program that does not start, that hangs, that starts anew over and over, that hears nothing or says nothing, or that was made from another text. The old one is back within 17 s, and the arm goes on. A program for another kind of board, or half a one, is never started: the one that runs looks first.
  - **What it does not find:** a fault that shows only after those 10 s. As long as such a program still hears its line, it gets the next one like any other. If it does not even do that, the board has to come out, and the arm is opened for it.
  - **The control board gets its own new program first,** as it judges the others by its text. So a board has to take a new program whatever text its old one was made from.
  - **The sending is built** ([the firmware's page](../../../Firmware/README.md), "A new program for a board that is in the arm") and shown in the simulator: parts lost on the line, a flash that does not take a page, a power cut, and a board, a control board or a computer that goes away in the middle. The old program goes on, and the new one can be sent again. A person has the arm's page do it: it offers, and shows how each board stands (`python sim/serve_check.py`). Not tried on a module yet.
- **All messages stand in `arm/buses.toml`** beside the joints'. Firmware, Jetson and simulator read them there.

## 4. One clock

The control board's. Its sync goes out on all lines every 2 ms, numbered. On every 20th the board nearest to each camera gives it its pulse: 25 pictures a second, at most 0.14 ms late, as long as the control board lets nothing wait in front of its sync. Only the wrist camera's pulse goes through joints, J4 to J6, on a pair from the forearm board. A picture belongs to its sync, so it does not matter when it reaches the Jetson. Its instant is the pulse, plus the camera's own delay, plus half the exposure: the delay is one figure for each type of camera and is recorded with every job. So every camera needs a trigger input. One without it only has its pictures' time of arrival: good to look at, not to train on.

## 5. Recording

| | |
|---|---|
| **Asked** | the job, and who gave it: a person, an agent, a model |
| **Done** | every joint's target, angle and torque, 500 a second; warmth, line voltage |
| **Seen** | every camera's pictures, by sync |
| **Felt** | the motion sensor on each board on the arm, 125 a second, each value the mean of four samples and with the number of its sync; the tool's own values |
| **Under what** | the tool on, each camera's measured place, delay and exposure, each motion sensor's place and direction on its link, versions of software and of `arm/` |
| **How it went** | good or not, and who said so |

- **It runs by itself with every job.** No one has to think of it, and a failed job is worth as much as a good one.
- **Pictures are kept as the camera sends them,** already compressed one by one. The workstation makes the video.
- **Room, by our own sums:** joints and sensors about 0.2 GB an hour, each camera 14 to 27 at 25 pictures a second. So each job names its cameras and how often they look: a ten-hour print with two cameras and one picture a second takes 11 to 22 GB.
- **A training set needs the same cameras throughout,** so teaching and running a model always use the same ones.
- **Why two formats:** [MCAP](https://mcap.dev) keeps every stream at its own times, and a file cut off by a power failure can still be read. [LeRobot's](https://huggingface.co/docs/lerobot/lerobot-dataset-v3) has one picture rate for a whole set and works out the times itself. NVIDIA's own [workflow](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-data-export.html) goes from the one to the other too.

## 6. The Jetson's side

- **Three programs:** the link to the control board with the recorder, the planner, the interface. Each may restart without the others.
- **What exists moves in, not again:** `arm/kinematics.py`, the simulator's shapes and `toolpath/` are the planner's core.
- **A trained model,** wherever it runs, gives targets to the planner, like anyone else. It never speaks to a joint.
- **A joint that was found past its travel is in doubt until its zero pin has shown its zero.** Its stop may have turned it in its seat, and only the shoulder and the elbow have a second opinion.
  - Past its travel is 0.5° past its limit by its own count (`arm/buses.toml`, "new_zero"). In ordinary running a joint reads less than 0.01° past it, and the nearest stop is 2.1° away.
  - No job runs then. On a person's word the arm is switched on weak: any joint may come back within its travel, none goes further out.
  - The control board remembers it, not the computer: it reads the joints every 2 ms, it is what refuses to switch on, and it stays with the arm when the computer is changed. It writes that down once the arm is on its brakes, in a place of its own that new firmware leaves alone.
  - A new control board has seen no zero pin yet, so it asks for all six. The same goes for a joint whose power went while it was taking its zero.
  - Not covered: a joint that ran into its stop while the control board had no power, and was moved back before it had any.
- **A joint that wakes elsewhere than it stood is in doubt as well.** The control board writes down where each joint stood once the brakes have shut, and strikes it out before the arm is switched on. How that works, and how far beside its place a joint may wake: [`zeroing.md`](../../zeroing.md), "What the arm remembers".
- **Gravity bears out the elbow too,** by the boards on the upper arm and on the forearm, within the same 8°. It only brings a doubt: the elbow keeps its torque, and without those boards the arm goes all the same.
- **A person can put any joint in doubt,** when something was off the arm or has hit it: no sensor sees a link that slipped on J1, J4, J5 or J6. Then that joint's pin is asked for.
- **A person moves the arm by hand** with [`by_hand.py`](../../../Software/by_hand.py), and an agent does it for one: set up, switch on, turn one joint slowly, have a joint take its zero from its pin, lead the arm out of a holder, stop. It says how the arm stands, and for each of these whether it may be now, or why not.
  - A move is tried in the simulator first. Where that cannot be, as nobody can tell where a joint stands or the arm is too near to something already, it goes 5° at a time, and the reply says that nobody has tried it.
  - Switched on weak it is only on a person's word that no tool is on the arm, and not when the arm sees one all the same.
  - While the shoulder's zero is in doubt its turning limits do not hold it: they count from that same zero, and its pin may lie past one. What guards its stops then is its low torque, which they stand at any speed ([ADR-005](../ADR-005-shoulder_stop/README.md)). The control board goes by its own doubt, the watch by its own and by the joint's word that it is weak.
  - With a joint's zero pin in, and on a person's word that it is, where the joint stands becomes its zero. The arm is on its brakes for that. The joint keeps it, starts anew, and has to say 0 again; then gravity judges the shoulder's and the elbow's as always. What the joint keeps with it: [`joints.md`](../../joints.md).
  - The watch has to be asked for a new zero as well, and for which joint. Otherwise it shuts the gates before the joint has taken it: a wrong zero is a fault that nothing but the pin would find.
- **The same over HTTP** is [`serve.py`](../../../Software/serve.py), with the simulated arm behind it or, on the arm's computer, the real one: [how a person gets to its page](../../../Software/README.md). An agent finds the [guide](../../../Software/guide.md), the index and the description of every field at the one address it is given; index and description come from the tables that `by_hand.py` runs on. Reading changes nothing, and what is refused is refused with the reason. The arm cannot see whether a hand is near, so the guide has the agent ask.
  - It answers on the arm's own computer only. A web page from elsewhere that is open in a browser there could send requests to it as well: those are refused by where the browser says they come from.
  - A log keeps who asked for what, what came of it, and each time the arm changed its state. It is kept as long as the program runs.
  - While a path is tried, up to two seconds, the program hears nobody. The arm stands then, and [`link.py`](../../../Software/link.py) does not take that time for a silence of the control board.
  - **On the real arm** nothing but the two wires' bytes lies between the program and the control board. A wire that comes out is named on the page. The arm stands then, and does not go on by itself when the wire is in again. The program finds the arm again after it was ended, and the arm holds meanwhile. Tried with the simulated arm in a program of its own: `python sim/real_check.py`.
  - Proof: `python sim/serve_check.py`. And two agents that had nothing but the address and a person's sentence led an arm out of a tool's holder, and began to bring one with a wrong zero to its pin, the elbow first. What they could not tell the first time, where the tool had stayed and whether the arm was at rest, it says now.

- **The page for a person at the arm** is [`page.html`](../../../Software/page.html), served at the same address. `python Software/serve.py --open` opens it, with the simulated arm behind it. The owner agreed to how it looks on 2026-12-26, and it is held against this picture:

![The page in three situations: stopped in a tool's holder, on its way to the shoulder's zero pin, and at the pin](web-page.png)

  - **One frame for every situation:** what the arm looks like now, what is the matter, the one thing to do next, the joints, Stop. The dot is amber when the arm needs somebody and green when it does not. Red is Stop and nothing else.
  - **Which way a joint goes is seen before it is pressed.** Shoulder, elbow and wrist carry the word for what that part does as the arm stands: up, down, out, in. With the mouse on a button the arm is drawn in blue where it would stand after that step. The big picture turns with the base, so that out is always to the right; the small one from above stays with the bench, and shows which way the base will swing.
  - **A word on a button does not change under the mouse:** only once the arm stands, and only when the old one would no longer be true. A button that has just changed its word takes no press until the mouse has left it.
  - **A shoulder in doubt is drawn where the arm feels it by gravity,** with its own count and a question mark beside it. The page does not say that the count is wrong: a board that came loose looks the same. The pin settles it.
  - **"Not yet"** leads back to the second situation: on again at half strength, the step at 1°.
  - **The arm takes a tool and puts it back** from the page once it is on. It offers the tools that are on the bench while none is on, and "Put the tool back" while one is. What it says is what [`change.py`](../../../Software/change.py) says, refusals too.
  - **"I have set the lock switch"** is offered while the arm is on its brakes, and asks whether it was done by the gauge. That counts only once the arm has taken a tool, so the page leads there. As long as the arm has read that switch out of place it offers no tool, and what comes next instead:

![Six more situations: no tool on, taking one, one on; the lock switch out of place, the question, and set](tool-and-lock-switch.png)

  - **"Lead the arm out"** sets the arm up, switches it on and leads it out, in one. Switching on sets it up as well.
  - **It knows no more than an agent does:** the arm's state, the log and the picture, over the same interface. What it goes by is a fact there, never read out of a sentence. When the program does not answer, the picture turns grey and the page says that nothing on it can be trusted.
  - **The simulated arm can be put into four situations,** from a menu at the top: at rest, stopped in the hotend's holder, its lock switch set without the gauge, its shoulder's zero wrong by 18°. On its bench lie the hotend and the touch probe; the gripper has a bench of its own, without the hot plate. Whoever says there that the lock switch is set has set it. The simulated zero pin goes in only where a real one would, and otherwise says how far the joint has to go: the drawn arm alone does not show it, as the simulated motion sensors sit a few degrees askew, like real ones.

## 7. Proof without hardware

![The same programs, real or simulated](proof.svg)

- **The firmware is C, one folder a board, and everything that touches the chip is in one thin layer,** as in the owner's trickler. That layer exists for the RP2350, for the PC, and later for the ESP32.
- **What there is:** the lines with their true frame lengths, the joints from EYOU's papers, the arm underneath, and on top the control board's firmware ([`Firmware/control/`](../../../Firmware/control/)), the same C that goes onto the chip. EYOU's worked example is answered frame by frame. `python sim/bus_check.py`, 15 s. A whole print goes through the same chain, from the path generator to the simulated arm: `python sim/job_check.py`, half a minute. Our own boards run their firmware ([`Firmware/`](../../../Firmware/)) on their simulated line, with motion sensors that feel the simulated arm move: `python sim/boards_check.py`, and the tools: `python sim/tool_check.py`, 15 s each. A second reader went through it with the papers, and what that found is worked in.
- **All of it runs in `check.py`.** The powder job follows, through the whole chain.
- **What it cannot show:** can2040's timing on the chip, and the joints' true smoothness. Both are the first things on the bench.

## 8. In which order

| Step | Done when |
|---|---|
| 1. Simulated joints and lines | done: `sim/bus_check.py` passes |
| 2. The control board's firmware, on the PC | done: it passes `sim/bus_check.py` |
| 3. Path from the computer, the planner's test, the speed rule | done: `sim/job_check.py` passes. A small print runs through it whole, though computer, board and a joint fail on the way |
| 4. The watch beside the control board's processor | done: `sim/watch_check.py` passes with the watch's own firmware, and [ADR-003](../ADR-003-who_controls_what/) is closed |
| 5. Our own line: T boards, forearm board, tool | T boards, forearm board and the way to the tool are done, a wrong tool with them: `sim/boards_check.py` and `sim/tool_check.py` pass. A T board whose 48 V come in on the wrong plus lug is named to the person when the drives go on. The arm changes its tools at their holders, with its forces, also with a holder 1 mm off, a ring that jams, an empty holder: `sim/change_check.py` passes. Left: what each tool does. The arm finds how each motion sensor sits on its link: from ten still poses, and the shoulder's from one swing of J1 |
| 6. Recorder, and the way into the training format | a recorded job is read back by LeRobot on the workstation |
| 7. Interface and web page | an agent that knows nothing but the address runs a job on the simulated arm. Done so far: it sets the arm up, moves it, has it take a tool and put it back, brings a joint to its zero pin and leads the arm out of a holder, and a person does the same on the page; `sim/serve_check.py` passes |

Then each firmware is also built for the chip, which needs no board either.
