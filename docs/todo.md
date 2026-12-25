# What is open

The one list. A line goes when it is done; git keeps it. What has to be bought and is not chosen yet is not here: `python arm/bom.py` prints it.

## For the owner's review

Decided on the owner's behalf while nothing is bought. Each line says where the options and the reasons are. A line goes when the owner has seen it; the owner may change any of them.

- **Software stack** ([ADR-002](developments_plans/ADR-002-software_stack/README.md), its first table): CANopen on our own line too; everything recorded as MCAP, the LeRobot set made from it; Python on plain Linux on the Jetson, no ROS; one HTTP interface for people and agents. That the control board speaks to the joints is the owner's own decision.
- **How the thirteen milled parts are held and cut** ([`making.md`](making.md), the table of clampings): approved after real CAM, 26 clampings and 377 minutes of cutting in all. Forearm 3, upper arm 2, forearm end wall 2, base plate 1, base top 1, shoulder bracket 3, wrist bracket 1 3, wrist bracket 2 4, tool holder's plate 2, its foot 1, lock ring 1, tool flange 2, tool plate 1. The page says why each third and fourth cannot be saved.
- **The arm changes its tools at holders round its base,** one for each tool ([`mechanics.md`](mechanics.md), "Changing tools"), with these changes in metal: lock ring 84 mm wide instead of 82, its lever ends and the flange's rests turned by 45°, two more lobes on the tool plate.
- **Control stays central, with a watch** ([ADR-003](developments_plans/ADR-003-who_controls_what/README.md)): the control board alone leads all six joints, and a second small processor beside it, with its own program, knows the path, hears the joints and stops the arm when the leader is alive but wrong. Simulated on 96 runaway cases: without a watch the arm hits something in 11, and 67 more run a joint to its end or do not stop; with it, running its own firmware, all 96 stand within 0.35 s (`python sim/watch_check.py`). The boards on the arm sense and report, and nothing that moves or stops the arm hangs on them. Moving control out to the arm (the forearm board leading the wrist, or a board at each joint) would fill our own CAN line to 91 % and more, and put motion onto boards that share their supply with the motors.
- **Four joints are held back so that a runaway breaks no gear and no bearing** ([`mechanics.md`](mechanics.md); `arm/arm.toml`): the base at 60°/s and 20 N·m instead of 75 and 30, the elbow at 57°/s and 27 N·m instead of 65 and 30, J5 at 8 N·m instead of 10, J6 at 9 instead of 10. EYOU does not say what its gears lose, so the hard stops are now summed for a gear that loses only 10 %. All jobs still pass in the simulator. The elbow's stop is a larger rubber disc now, which leaves its gear at 77 % of what it takes, and at 81 % if the gear loses nothing; before it was 96 and 102 %. **It costs travel:** the elbow folds to 150.5° instead of 155°, about 1 % of the working poses, all close to the base. J6 gets a second limit, 16 N·m, only while it turns the tool lock at a holder. The shoulder's stop does not hold a runaway yet; it is being designed anew.
- **The shoulder no longer turns over its back, and its hard stop becomes a pair** (to be drawn; the options with their figures go into an ADR): two rubber rings on opposite sides of the axis, met at the same moment by two keys on the upper arm, so that the joint's bearing gets only what the two differ by. The single stop it had would put over 4,000 N sideways on a bearing that EYOU allows 2,826 N, and no rubber cures that. Summed for a full runaway: bearing 50 to 57 % and gear 74 to 84 % of what they take. **It costs travel:** from 3° below level to 20° past upright (-110° to 3°) instead of level over the back (-180°); 9.2 % of the working poses, most of them behind the arm, where the base joint turns the arm instead. No job so far goes further back than -100°. **It needs torque limits by direction:** 33 N·m downwards, always; upwards 66 N·m in front of upright and 40 past it. The drive wakes up with 40 and the control board grants the 66, so a forgotten change leaves the arm weak, not dangerous. Chosen over two wings on the shoulder bracket, which keep the full travel but stand 90 mm out beyond the skin, where a hand can be caught. Seen of it: a bump of about 8 mm in the shoulder's skin at the upper rear.
- **No slip ring at any joint,** which is not what the owner expected ([ADR-004](developments_plans/ADR-004-slip_rings/README.md)). Only J1, J4 and J6 could turn without end. In the jobs planned so far only J4 runs out of travel, and only in prints with something standing in the way, where turning back through the air costs 31 of 190 minutes at worst. No ring on Moflon's lists carries what passes J4 or J6; the special one that would is too wide behind J4 and too long behind J6; and every ring puts the wrist camera's USB line through sliding contacts. **The next best is a ring at J4 alone:** a special order, the forearm and the forearm board's room laid out again, and three questions only the bench answers. The room under the base joint stays as the cable's way in.
- **The smaller gripper has two short rails side by side,** one jaw on each, with the same motor: about 136 x 94 x 75 mm instead of 148 x 184 x 59 ([`mechanics.md`](mechanics.md)). In the simulator it can grip a 30 mm part in 48 % of the places counted, against 31 %. **It gives up one promise:** 50 N for seconds instead of 80, as the rack's teeth are printed with the jaw. The lasting 40 N and the 2 kg stay, and no job on record needs more than 10 N.
- **The touch probe waits on the base plate,** at its rear corner on the open side, low, on two short posts ([`mechanics.md`](mechanics.md), "Changing tools"). Counted in the simulator against the bench and against a place behind the shoulder: it costs 0.1 % of the working poses in front, where the bench costs 3.5 %, and its place belongs to the arm, so it stays true when arm or bench is moved. Kept on the wrist for good it would cost no reach, but it would add weight and wires, and put a thin stylus beside heat and powder in every job.
- **Hardware stack** ([ADR-001](developments_plans/ADR-001-hardware_stack/README.md), its first table), six decisions:
  - **Control and power meet in one place, the control board.** Everything on the arm counts as power and is built to stand it; a second, small wall stands in front of the tool. The other way, an isolated processor on every board, costs room the boards at the joints do not have.
  - **The wrist camera's wire is USB,** on a twisted pair of thin wires through the joints. Its signal passes our sum with good and with poor parts and fails with every assumption at its worst, so the twist test on the bench decides. The way back is car Ethernet on the same wires, with a small board of ours at the wrist.
  - **Six cameras alike, with a trigger, four sending at a time.** All six at once would take a larger Jetson or an extra USB card.
  - **Large models run on the workstation, over the network;** the Jetson runs the small ones itself. **This touches the owner's wish that the Jetson carries the trained models:** all on the Jetson would take a kit for $5,499, and with the workstation off the arm has only its small models.
  - **The Jetson is the Orin Nano Super kit.** The Orin NX 16 GB fits the same kit when memory runs short.
  - **A motion sensor on every board on the arm, as the owner asked, giving raw turning rate and acceleration** 125 times a second on the control board's clock. A part that works out its direction itself samples when it likes and answers late; from raw values and the joints' angles the direction can still be worked out afterwards. It measures tilt and shaking, not position: that comes from the joints, and from the lights as the cameras see them.
- **A processor on every board that does something,** as an RP2350 module on a base board; only the boards at the joints keep an ESP32 open ([ADR-001](developments_plans/ADR-001-hardware_stack/README.md), section 2).
- **The same camera with a trigger input everywhere,** the mast included, so that every picture can be put on the joints' clock ([ADR-001](developments_plans/ADR-001-hardware_stack/README.md), section 4).

- **The arm does not start while the computer's side is joined to earth or to the arm's metal** ([`Hardware/boards/control`](../Hardware/boards/control/README.md), "Are the two sides apart?"): an earthed monitor or charger on the Jetson, an earthed debug probe on the control board, or a camera's wire rubbed through. Such a join harms nothing by itself, but the next fault, 48 V on a camera wire, would then drive up to 19 A through that wire and the Jetson. The watch looks for it every five seconds: joined before a start, no joint is switched on; joined while the arm moves, the arm is brought to a stand on its path; the screen says what to look for, and it stays off until a person sets the arm up again. It takes the place of a rule that somebody would have had to remember. **What it costs at the bench:** no monitor on the Jetson and no earthed probe on the control board while the arm is to move. **Debugging with the arm on** goes through a USB isolator in the debug probe's cable, the same part as for the UPS's cable, and a debug plug on the control board's edge for each of its two processors. Chosen over an isolated port on the board, which would cost a second isolated supply and serve that one board only; the probe plugged into the Jetson is the second way. A breakpoint still stops the arm, as it should; to look on while the joints move, the firmware's messages are read without halting the chip. On a board of the arm's side the watch cannot see a bare probe, so there the isolator stays a rule: "only through the USB isolator" takes the place of "no probe while the 48 V is on" in ADR-001.
- **The T board has six layers of copper, not four** ([`Hardware/boards/t-board`](../Hardware/boards/t-board/README.md)): with the distances its reviewer asked for between 48 V and the small signals, four layers left seven connections open, and the board may not grow: at the shoulder it fits one way only, with 2 mm to spare. Six layers cost more for each board; no shop was asked.

**Not decided for the owner, as it changes a rule of their own:**

- **"3-axis, one side" does not hold for a part held in a vice.** Real CAM on thirteen parts ([`making.md`](making.md)): what the vice held has to come off from the other side, so two clampings are the normal case. One is enough only for a flat plate as thick as the plate on sale, screwed down through its own holes while its outline is cut (base plate, base top, tool plate, lock ring, the tool holder's foot). A bracket with joints on two faces at right angles takes three (shoulder bracket, wrist bracket 1); wrist bracket 2 takes four. Proposed wording for "Rules for machining" in [`mechanics.md`](mechanics.md): "3-axis, and all of the shape from one side where it can be. What the vice held comes off from the other side, so two clampings are the normal case and one is for flat plates screwed down through their own holes. A third needs a written reason." The same is proposed for the owner's `design-for-cnc` skill, with: "Give the block 3 mm or more below the part for the vice. Cut a seat last, with the part lying on a face milled together with the faces the seat has to be true to." Neither text has been changed.

## 0. The design phase (owner, 2026-12-25)

Design, simulation and verification only: nothing is ordered. Earlier work may be changed where it has to fit. These are the owner's eight points. Each names the area that has it ([`AGENTS.md`](../AGENTS.md)) and what closes it; the details stay in the sections below.

- [ ] **Tool changing, as parts** (mechanical, then making and assembly). The holders, the touch probe's own on the base plate among them, and the changed ring, flange, tool plate and base plate are drawn, and the simulated changes run from those parts. Closed when the holders' four parts and the four changed ones have been through DFM, DFA and real CAM, and the holders have their steps in `arm/order.toml`.
- [ ] **Each tool analysed, and a smaller gripper** (mechanical, then making and assembly). The owner finds the gripper, 148 x 184 mm, oversized. Closed when a smaller one does both powder jobs in the simulator and reaches more places than today's, by count; and every tool's metal has been through DFM, DFA and CAM. The smaller one is drawn since 2026-12-25 and does both; left are its step in the order of assembly and the CAM of the tool plate with its four new holes.
- [ ] **The hardware stack, then each board** (electronics). First the stack, researched from the owner's earlier projects, as ADR-001. Then every board designed, fully laid out and fitted into the arm. The T board is done (2026-12-25); left are the control board, the forearm board with contact block and pads, the light piece and the tools' boards. Closed when each board passes its checks, sits in the arm's model as its own STEP file, and has had an independent review.
- [ ] **Wiring, last** (electronics, with making and assembly). After skin, boards and metal are in good shape. Closed when every wire in `arm/wiring.toml` starts and ends on a real board's plug, and the order of assembly has been checked with them.
- [ ] **The software, from nothing** (software). Firmware for each board and for the control board, and what runs on the arm's computer. No training. Its stack is ADR-002. Closed when the whole chain moves the simulated arm through simulated joints on a simulated bus, keeping the rules of section 5.
- [ ] **Cameras final** (mechanical, with electronics). Closed when a camera is chosen, and each has its place, its mount as a part and its cable drawn.
- [ ] **The skin's engineering** (mechanical, then making and assembly). Cooling for the boards, wire channels, hooks, seats for the lights, its own DFM and DFA. Closed when each piece is held, split and printable, and the boards' heat has been checked with it on. The look stays the owner's.
- [ ] **What the slip ring study left to tidy** (mechanical, with electronics). The ring kept as an option under the base joint is older than the wire list: `arm/bought.toml`, the BOM's SLIP-RING line and `arm/wiring.py` give it no earth ring and none of the three USB lines. The comment on `board` in `arm/joints.toml` reads either way. Closed when the owner has reviewed ADR-004 and the three say what is decided.

Decided with it (owner, 2026-12-25):

- **The arm's computer is an NVIDIA Jetson.** It runs trained models and records. Training is done on the workstation.
- **Sensors are placed for recording,** as there is no training data yet. Their places are part of ADR-001.
- **Lights the cameras can see:** addressable LEDs seated in the skin, wired to the board in that part of the arm and switched over CAN.
- **A processor on every board that does something,** as a module on a base board that carries the CAN transceiver. The RP2350 first; the footprint keeps an ESP32 open.
- **Control and power are isolated from each other wherever they meet,** above all at a motor.
- **Boards are ordered assembled.** A module the board house cannot fit is soldered on by hand.

## 1. Before the metal is ordered

- [ ] The look is with the owner ([`looks.md`](looks.md)).
- [ ] The skin's engineering is in section 0. All sections have their first shape. What it has to settle: the forearm's back shell passes the elbow's screw heads at only 0.8 mm; the base's shell runs through the control board; what holds each piece, the camera holders' way out (they go through the shoulder's shell and touch the base's top edge), how it is split and printed, the air slots, and the forearm board's room, as the skin takes two corners of the block kept for it. Only the upper arm and the forearm have threads to spare for it; the other parts need holes. With it: seats for two small fans, 1.5 mm to the boards, and the loads summed again with its weight.
- [ ] The review of fasteners and small parts, with the owner ([`fasteners.md`](fasteners.md)). What is left: the tools' and cameras' screws. Closed when each is decided and drawn.
- [ ] **The milled parts go through real CAM before the metal is settled (owner, 2026-12-24).** All thirteen parts have been through it (2026-12-25, [`making.md`](making.md)): 26 clampings, none of which can be saved. All are approved. These go through again, as their metal changed or will: the shoulder bracket and the upper arm (the shoulder's new hard stop), and the base plate (the touch probe's holder, the boards, the box for the computer). Closed when every milled part has tool paths and a way to be held, the parts are changed for what that shows, and the clampings are approved (since 2026-12-25 by the master coordinator, for the owner).
- [ ] The finishing pass on the milled parts, once every part's bulk shape is settled (owner, 2026-12-24): the edges that wires bend over. On the tool flange it is the inner mouth of the camera wires' slot: a 1 mm bevel there. Until then `check.py` has that one check red. With it: the shoulder bracket's two front edges, which sweep over the base, and the 0.5 mm lead-in of its rim; wrist bracket 1's bevels, whose ends leave two slivers 0.6 mm wide. Closed when no wire lies against a sharp edge (`python CAD/room.py`).
- [ ] Shop drawings, with the notes of [`mechanics.md`](mechanics.md), the table of [`accuracy.md`](accuracy.md) and, part by part, the one in [`making.md`](making.md), "For the shop drawings". An independent reviewer checks each against the STEP file and the joint's drawing.
- [ ] The centring plug, one piece with two ends, drawn and ordered with the parts: each diameter 0.02 to 0.05 mm under its bore, nearer 0.05, as nothing here can turn it down.
- [ ] The owner has nothing yet: no bench, no tools, no small parts (2026-12-24). Every one has its line in `BOM.csv` with a size; no product is chosen yet. If the bench bought has a top of another thickness than 30 mm, its eight M8 change: 20 mm longer than the top is thick.
- [ ] The rules for milled parts: written up as the skill `design-for-cnc`. Closed when the owner has read it and agrees.

## 2. Things that are only outlines yet

- [ ] The cameras' printed head, the posts and the yoke drawn as parts, for the Arducam B0385 (ADR-001). Behind the wrist's, 38 x 38 x 12 mm stay free for the car-Ethernet board that may have to come. Its four holes, 34 mm apart, are only 2.6 mm wide: M2.5 screws, a size nothing else on the arm takes, or a head that clamps the board's edges. Then `python CAD/fasteners.py` prints "first value" beside none of their screws.
- [ ] The shoulder cameras' cables, and those of the low ones, drawn.
- [ ] A holder or clamp within 30 mm of each friction plug, and that rule in `CAD/room.py`.
- [ ] **The contact block, the pad board and the lock switch laid out before the tool flange and the tool plate are ordered.** Their room is only just enough: 8 mm of height for spring pins, board and wires, and a pocket for the switch. The first tool needs all three, and the switch's own drawing has to be read.
- [ ] The toolhead's milled plate, with the foot that tilts it by 25° against the tool plate, drawn as a part. It is a mock-up in Fusion ("OpenMechArm tool, hotend toolhead (mock-up)"); in the simulator it is two boxes.
- [ ] The tool mount's small parts chosen: disc springs, shoulder screws, rollers, balls, switch, epoxy. The shop's own tolerance on the shoulder's length is asked for.
- [ ] Small pieces that have no line in `BOM.csv` yet (found 2026-12-24). Each gets one, or a reason why not:
  - the cameras: the screws that hold each to its mount, now that the camera is chosen
- [ ] A thin sleeve over the four safety wires through the bores of J1 to J3, so that the trunk cannot rub through to them. It fits: J1 would be 38 % full.

## 3. With the first joint on the bench

EYOU is not asked; the joint is. The arm is not put together before one runs. What EYOU's papers already answer is in [`joints.md`](joints.md).

| Not known | How it is found | What hangs on it |
|---|---|---|
| Does it hold still with the position loop on the output encoder? | set 0x221A = 2, turn, hold | printing |
| Does it run smoothly with a command every 2 ms? What does it do when one is missed, or when they stop coming? | on the bus | the controller |
| How much of its motor's torque comes out of the gear? | a known weight on a lever, read 0x6077 | every torque limit, and the power that braking sends back. 70 % is assumed (`arm/buses.toml`) |
| Does it slow down on a fault, or let go? Does its current limit hold meanwhile? | give it a fault while it turns, with 0x605E at 0 and at 1 | whether the arm falls until the brakes bite, and how much the braking module must burn |
| Do its own turning limits work? | bare joint, nothing on it: 0x607D set and 0x2532 at 0, then at 1, targets sent past the limit slowly, then at full speed; how far it goes, and whether it holds there or lets go. What 0x2534 and 0x2535 count in | a second fence behind the controller's. If it holds the target at the limit, a wrong target no longer brings the elbow to its stop |
| Does a torque limit take effect while it is on? | 0x2408 raised and lowered without 0x2130, a lever on a scale; power off and on: is the old one back? | J6's higher torque at the tool lock (`lock_torque` in `arm/arm.toml`) |
| Does the safe-stop input cut the drive at once? | set 0x253B = 3; pull the wire while the drive is busy | the emergency stop |
| Is the turn count kept with the power off? | turn past 180°, power off and on | travel limits |
| Holding torque of the brake | a known weight on a lever, well under the rating | long holds on the brakes |
| Does the brake open by command while the safe stop is pulled? | 0x2110 = 0, then 0x2111 = 0 | freeing a trapped hand |
| Is the power return joined to the housing? | a meter, also from pin 3 of the CAN socket | the earth wire. If so, the thin CAN reference wires are left out: a broken trunk would send its current through them |
| How true the bore runs to the ground Ø50 and Ø70 | dial gauge | how well the plug centres the forearm and the wrist's parts |
| Lost motion, gear stiffness, the encoders' error | dial gauge and lever | printing accuracy |
| Tilt stiffness and wander of the output bearing | a known weight on a lever, dial gauge | whether the spare RU124 bearing is ever needed |
| Power when enabled and still, warmth after an hour at a known torque | meter, thermometer | heat |
| How far braking lifts the line, and how far running into a stop does | brake a flywheel; then a padded stop, slowly at first; a scope on the line | whether a second braking switch is needed. Our boards stand 100 V, their CAN parts 70 |
| Does its CAN part stand the 48 V, should the 48 V return break in the arm? | joint off, 48 V through 10 kΩ on a CAN wire against pin 3: hardly any current flows, and CAN works afterwards | whether a broken return costs the joints behind it |
| Can an RP2350 speak to it with can2040? | a bare module, a bought isolated CAN part, this joint: an hour at 500 commands a second, no frame lost | the control board. No board is ordered before |
| Does the gap between its two encoders show a push early? | push it, read 0x2776 | noticing a crash |

## 4. Other bench tests

- [ ] The power box alone, the arm unplugged. The mains side is looked over by someone who may work on 230 V. Then: supplies set to 48.0 and 24.7 V, both delay switches of the safety relay to 0.5 s. The button,
      the grip and each heat switch, one at a time: both safety wires and the 48 V are gone half a second later, and nothing comes back without reset.
- [ ] The stop contactor: does it have a spark suppressor inside? The sheet read is that of the LC1D09BD, and ours is the BDC. If not, one is clipped on.
- [ ] The main switch, with a meter: it has to cut both wires.
- [ ] The braking module, the arm still unplugged: its knob set so that it starts burning at 54 V, seen by turning the supply's knob up slowly. Then back to 48.0 V, and the knob sealed.
- [ ] One stop ring and the elbow's disc, each squeezed in a vice on a scale.
- [ ] The wrist's wires twisted in a printed copy of the path: 5,000 full swings must hold, then on until the first breaks. A camera runs through them beside a loaded 48 V pair, an hour before and an hour after the 5,000: not one picture lost.
      Otherwise its wires become car Ethernet, with a small board behind the camera ([ADR-001](developments_plans/ADR-001-hardware_stack/README.md), section 3).
- [ ] The first camera: the voltage on its trigger pad, how long after the pulse it takes its picture, and what it reserves on the USB line (`lsusb -v`).
- [ ] The Jetson's power brick and the UPS's USB socket, with a meter: is their minus joined to earth? The brick's must not be; the UPS's cable has an isolator for that.
- [ ] A meter between the Jetson's shell and the arm's metal: open, after assembly and after each repair of a wire. The control board looks for the same thing all the time; this is the first proof that it is right.
- [ ] The three USB cables through J1's twist.
- [ ] CAN an hour without an error, all joints speeding up and the heater switching.
- [ ] What the T boards feel in the hardest motion of a job, when the brakes open, and when the arm runs slowly into something padded: is 1 g of knock right? And how warm they get in a long job: is 70 °C right? Both stand in `arm/buses.toml`, "own", as first values.
- [ ] One wire pulled at a time while the arm holds a pose: all joints stop each time.
- [ ] The UPS's plug pulled at the wall, holding 2 kg and moving. Then the emergency stop with the safety line left connected.
- [ ] The converter on the forearm with the skin on, 30 minutes at a long print's load: below 60 °C beside J3 and J4.
- [ ] The powder cup printed 47 mm high (OpenTrickler, CommunityContributions/ian99rt, `cup_base_3mm_Shorter.3mf`), before the arm takes a cup from the real trickler. The standard one is 50: 0.7 mm of room on either side when the arm lifts it out, less than it sinks in the jaws.
- [ ] The shell block and its funnel lid printed (`python sim/apps/shell_tray.py write`), once you have agreed to them. With real powder: does all of it run down, does a kernel cling to the cup's outside, does the block stay put when the probe touches it (rubber feet, or a weight)? The simulation used 200 balls of 2 mm a shell; a real charge is over a thousand kernels.
- [ ] The gripper with the power cut: a full cup stays held, upright, for a minute. Then its force on a kitchen scale against what the motor reports, at 10, 20 and 40 N, opening and closing.
- [ ] A tool taken off and put back ten times: the tip returns within 0.06 mm. The ring turned by hand 200 times: how deep is the heads' track?

## 5. When the controller is written

- [ ] What the control board's firmware does on the simulated joints, shown on real ones: it refuses a joint with a wrong setting (all of them: `python arm/buses.py settings`), has each joint stand where it stands when it is switched on, lets no path past a limit, takes no untried path that moves the tool faster than 0.15 m/s, and the arm stands on its brakes when a joint, a wire or the board itself fails. The list is what `sim/bus_check.py` prints. Why these settings: [`joints.md`](joints.md).
- [ ] What is left of the rules in [`safety.md`](safety.md): the UPS's message; no more than 0.15 m/s, tried path or not, with a person near; the button to hold for first runs; what else lies on the bench today, told to the planner.
- [ ] Every joint's temperature read, long holds handed to the brakes, the two bars' lengths corrected for warmth.
- [ ] The measuring of the arm, if the owner takes it.
- [ ] Path and extruder driven by one program on one clock.
- [ ] The arm changes its tools by itself, at the holders round its base (section 0). It measures each holder with the touch probe; a holder forgives 1 mm. Taking a tool, it presses down by a few tenths, so that the balls sit before J6 turns, and J6 turns until it feels the ring's end, with its higher torque limit (`lock_torque` in `arm/arm.toml`), which is set back and read back before the arm leaves. Closed after 100 changes in a row without a hand.

## 6. Parked by the owner, 2026-12-23

Taken up again when the owner says so, one at a time.

- **One decision:** the ball plate and the stick for measuring the arm ([`accuracy.md`](accuracy.md)).
- **The printed trial build.** It needs a print set of the parts, dummy joints that turn by hand but stay where they are left, and the upper arm in two halves.
- **Not looked at yet:** how the arm is taught (gears of 100 to 1 do not follow a hand); how long joints and wires live in printing; lifting and moving the arm.
