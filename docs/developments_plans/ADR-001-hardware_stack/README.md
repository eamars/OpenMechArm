# ADR-001: the hardware stack

- **Asked:** Which boards, computer, cameras and sensors does the arm get, and where do its control side and its power side meet?
- **Came out:** A Jetson Orin Nano Super and a control board made for the arm, the one place where control and power meet. Motion sensors on the arm's boards, six triggered cameras. Large models run on a workstation. v2 changed cameras, lights and the tool's power: [ADR-013](../ADR-013-v2/README.md).
- **When:** 2026-12-25
- **Subject:** Wires and boards

**Status:** closed: each board has its page under `Hardware/boards/`. All six decided by the master coordinator for the owner, 2026-12-25; the lights as marks (section 4), 2026-12-26. The software on it is [ADR-002](../ADR-002-software_stack/).
**Closed when** what each board has to do is written in its folder under `Hardware/boards/`.

![The two sides, and where they meet](two-sides.svg)

## The decisions

**Decided by the owner,** 2026-12-25: a real-time control board of our own speaks to the joints, with the Jetson above it. Why, with figures: [ADR-002](../ADR-002-software_stack/), section 1. The boards on the arm take no part in that; a second processor on the control board watches the first: [ADR-003](../ADR-003-who_controls_what/).

| | Chosen | The other way, and what it costs | Judged by |
|---|---|---|---|
| **1. Where control and power meet** | In one place, the control board. Everything on the arm counts as power. A second, small wall stands in front of the tool, as a motor sits there | Isolate the processor on every board: an isolated supply and an isolated CAN part on four boards, most of all on the T boards, which have the least room. It would protect processors that only do lights and sensors | What still works after a joint hits its stop. Room on the arm |
| **2. The wrist camera's wire** | USB, on a twisted pair of thin wires through the joints | Car Ethernet on the same pair: made for such wires, but it needs a small board and firmware of our own at the wrist | Does it fit the bores. How much is new. Can we change our mind: yes, without touching a wire or the metal |
| **3. The cameras** | Six alike, with a trigger. No more than four send at a time: wrist, shoulder and mast for a policy, low ones and mast for a print. Since v2 three: the bench's two with a trigger, and a small one without at the wrist ([ADR-014](../ADR-014-wrist_camera/)) | All six at once: a Jetson for $3,499, or an extra USB card | Pictures on the joints' clock. Colour, no smear. What one computer can take in |
| **4. Where large models run** | On the workstation, over the network. The Jetson runs the small ones (ACT, SmolVLA) itself | All on the Jetson: a Thor kit, $5,499. The price of the chosen way: with the workstation off, the arm has only its small models | Memory: about 5 of 8 GB are left beside our own programs, and pi0.5 alone takes 5.4. Speed. Price |
| **5. Which Jetson** | The Orin Nano Super kit, $399 | Orin NX 16 GB, $999 more, into the same kit: twice the memory, hardly faster. We take it when memory runs short | What it runs and records at once. What a wrong choice costs: one module, nothing else changes |
| **6. The motion sensors** (the owner wants one on every board on the arm, 2026-12-25) | Raw turning rate and acceleration, 125 a second from each board, sampled on the control board's beat: ST's LSM6DSV16X | A part that works out the direction itself, like the BNO085 from two of the owner's projects. Less to do for us, but it samples when it likes, its answer comes about 4 ms late, and it does not know what the joints do | Can a sample be put on the joints' clock. What can still be worked out later. Load on the line |

## 1. The two sides

The case every board has to survive: a joint runs into a hard stop, and the 48 V line jumps to 60 V, where every joint lets go. EYOU says nothing about isolation inside a joint, so none is assumed.

**Each side has its own zero volts, and they meet nowhere.**
- **Power:** the return of the 48 V. It is tied to earth and the arm's metal at one place, in the power box.
- **Control:** the minus of the Jetson's own supply. It is tied to nothing on the arm, and `python arm/wiring.py` fails if a wire does it.

**What if the control side is earthed after all,** by a monitor, an earthed computer or a debug probe? One tie by earth is no loop: the isolation still holds, and nothing flows. What changes is a camera wire rubbed through to the 48 V. Without earth, the control side only takes on that voltage. With earth, the supply drives up to 19 A through that thin wire, the Jetson and the monitor. The wire is the fuse: it melts after about two seconds, beside the others. So the rule:
- **While the 48 V is on, nothing earthed hangs on the Jetson or the control board.** Nobody has to remember it: the control board looks every five seconds whether the two sides are joined, and the arm does not start, or comes to a stand, until they are apart again ([how](../../../Hardware/boards/control/README.md), `python Hardware/boards/control/zeros.py`). One looks at them over the network, by a cable without a screen or by Wi-Fi. A monitor, a USB hub with a supply of its own, a workstation that loads software: only with the 48 V off, or from a laptop on its battery. Since 2027-01-01 the page only says that the sides are joined, and the arm goes on ([why](../../dfmea.md#what-comes-out), C5).
- **The UPS's USB cable goes through a bought isolator,** as it stays plugged in for good.
- **A debug probe goes through such an isolator too,** in its USB cable, on every board. The control board has a debug plug for each of its two processors, within reach from above, so the firmware can be debugged while the arm is on. A breakpoint stops the arm, as it should.

  | Way | Costs | |
  |---|---|---|
  | **An isolator in the probe's cable** | one more bought part | serves every board, on both sides, with the tools one is used to |
  | An isolated port on the control board | an isolating part, a second isolated supply and the room for them | serves this board only |
  | The probe on the Jetson, the computer on the network | a USB port, and the debugger's server on the Jetson | the second way, with the same probe and plugs |
- **The Jetson's power brick is measured before its first use:** if its minus is joined to earth, it is replaced by one where it is not.
- **The Jetson, the control board and all cameras sit on plastic,** with no copper round their screw holes. A camera wire rubbed through to the earthed metal shows no sign by itself; the same check finds it. A meter between the Jetson's shell and the arm's metal is the first proof: open, after assembly and after each repair of a wire.

| | Crossing | What isolates it |
|---|---|---|
| 1 | Three CAN lines, control board to arm | an isolated transceiver each. One isolated, regulated 5 V converter feeds their arm side, and one wire from the power box gives it its zero. So no 48 V comes to this board at all |
| 2 | Signals of the power box to the control board, 24 V | optocouplers on the control board. The bought isolating board falls away |
| 3 | Trigger from a board on the arm to a camera | an optocoupler on that board, as an open output. The resistor that pulls it up sits at the camera, on the camera's own voltage, so no board has to know that voltage. It rests pulled down and lets go for 0.1 ms or more: the camera wants a rising edge |
| 4 | The tool's own CAN line, forearm to tool | an isolated transceiver, with an isolated 5 V of its own and a wire to the tool's zero volts. The "tool present" wire is the other way across, so its input stands 24 V |

- **The cameras on the arm belong to the control side.** They get their 5 V and their data from the Jetson and touch neither the arm's metal nor its supply: printed holders, and plastic between camera and screw wherever the screw goes into metal. So a jump on the 48 V line has no way in, and the USB isolator planned until now is not needed. What remains is a wire rubbed through. So a sleeve goes over the wrist camera's thin wires as a second skin, and they pass the forearm plug to plug, never over our board.
- **On the arm, parts stand more than those 60 V:** 100 V for whatever sits on the 48 V line, ±70 V for CAN parts. Many common CAN parts stand only ±58 V. How high the line really jumps is for the bench.
- **If the 48 V return breaks,** everything behind the break rises to the line's voltage. Our parts stand that, CAN fails there, and the arm stops. Whether the joints' own CAN parts survive it is not known.
- **If the converter of the three CAN lines dies,** all three are silent at once, and every joint stops by itself (ADR-002).
- **The boards on the arm may trip and start again.** Nothing that keeps the arm safe hangs on them: the joints have two lines of their own, and the safety line goes through no board.
- **The tool has a CAN line of its own.** The forearm board passes messages on, 0.14 ms later. A broken or half-seated tool then cannot stop the other boards.
- **What an earlier machine of the owner's taught:** both its CAN controllers stopped in the same instant, and one came back only with a reboot. The owner puts it down to a motor hitting its end stop; the record does not prove it, and both also shared the computer's weak 5 V. Here the lines are isolated, and their board has a supply of its own.
- **No bare USB plug or debug probe on the arm.** The control board does not see it there, as the arm's side is earthed anyway. Motor current would find a second way home through that computer, and if the 48 V return broke, the computer would get the 48 V. So: only through an isolator, one for each probe, as two probes on one hub behind one isolator would join the two sides. New firmware goes over CAN, and the debug pads lie under the module, out of reach in the arm; the board says it in print beside them.

**Braking.** The motors may send back 285 W in the first instant; the bought braking module burns 290. That is enough, as the power falls while the joints slow down: even with a gear that loses 40 % the line stays under 57 V. It counts on the torque limit holding during a fault stop, which EYOU does not say. That is on the bench list.

## 2. The boards

| Board | How many | What it does | Wires that meet it |
|---|---|---|---|
| **Control board** | 1, behind the arm on the base plate | streams to the joints, stops the arm, keeps the clock. A second processor on it listens, and makes the first one mute when it goes wrong | USB and a serial line to the Jetson; its own feed from the Jetson's supply; CAN A, B, C; four signals from the power box; triggers of the low cameras and the mast's |
| **T board** | 3 alike: J1, J2, J3 | branches the trunk to the joint; senses motion, warmth, volts and amps; lights | trunk in, on and to the joint; CAN C in and out; lights; two temperature sensors; a fan; a camera's trigger |
| **Forearm board** | 1 | fuses; the tool's 24 V, given only while a tool is there and locked, by circuit; all that a T board senses | trunk; 48 V to the wrist; the converter; CAN C, which ends here; the tool's line; "tool present"; a camera's trigger, unused since the wrist's camera has none |
| **Converter's board** | 1, soldered onto the converter's pins | the capacitors its maker asks for; keeps the converter off until the forearm board lets it run. No processor | 48 V from the forearm board; 24 V and its return back to it, and the wire that lets it run |
| **Contact block, pad board** | 1, and 1 in each tool | spring pins against gold pads. No processor | as now. One of the three free contacts becomes the tool line's zero volts |
| **Tool's board** | in each tool with electronics, the gripper too; not in the touch probe, whose contact shows on the wire "tool present" | heater, extruder; says who the tool is; motion sensor | 24 V and the tool's line |
| **Light piece** | 16, four each on the base, the shoulder, the upper arm and the forearm, at known places in the skin | two lights, 30 mm apart: two pieces on either side of a link show a camera four lights that are not in one row | four thin wires, in and out |

**No supply board of ours:** soft start, fuse, diode and braking module are bought parts in the power box, and their failures were tried one by one (`python sim/stop.py`). No board of ours has a part in the emergency stop.

**Every board with a processor is built from the same blocks:**

| Block | Choice | Why |
|---|---|---|
| Processor | Waveshare RP2350-Zero: on the T boards and the forearm board in low sockets, on the control board on pin strips, on the others soldered on by its edge | 20 usable pins at the edge. Its chip sits **underneath**, so a board it is soldered to has a window there. The control board has room above it: on pins, a USB plug clears the board |
| Staying open to an ESP32 | The ESP32-S3-Zero and ESP32-C6-Zero have the same size, and the supply on the same three pads | Only on the T boards, with no pin to spare. The forearm board needs about 20 pins and the control board three CAN lines: both stay an RP2350 |
| Supply on the arm | 48 to 5 V, 1 A, a part for 100 V | a T board needs about 0.6 A with its lights and a fan |
| CAN | a part for ±70 V, and a gate on its transmit wire that is shut until the firmware opens it | the RP2350's CAN never leaves a line by itself. A restart shuts the gate |
| Lights, motion sensor, fan, trigger | the same circuit everywhere | drawn once, checked once |

- **The T boards grew** from 46 x 22 to 50 x 34 mm, as the processor alone takes half of the first figure. All three places have that room, through the joints' whole travel and under the skin; behind the shoulder there are 2 mm to spare.
- **Two ways from the control board to the Jetson:** USB, and a plain serial line to the Jetson's pins, on a plug of its own. The serial line shares nothing with the cameras; there is one unexplained report of USB replies lost on this Jetson while a model runs. It goes through a part that lets go when either side has no power. The USB cable carries no 5 V, as that pin is joined to the board's own supply.

### When a board's program is dead

The owner, 2026-12-28: "Do we have enough height? If so, you can use socket to install the RP2350. Alternatively, please consider building the RP2350 and auxiliary circuits on each board as the backup plan." **Decided** (master coordinator for the owner, 2026-12-28): the module goes into a low socket on the T board and the forearm board, 1 below; 2 is the backup plan. **Closed, 2026-12-28:** both boards are laid out so, have passed their checks and were read by somebody who did not draw them. The T board has 20 of the 23 contacts, the forearm board 22: the tie needs the place of the middle one at the end, so its signal went to the pin that was kept for the firmware's text. Whether the sockets hold in the shaking arm is tried on the first boards. If they do not, the same pins are soldered straight into the same holes, without a new board.

**Yes, there is enough height, with low sockets.** All from the drawn arm in its zero pose:

| Board | Free above it, over the module | Module now | In a low socket | In a common one, 8.5 mm |
|---|---|---|---|---|
| T board, base | 29 mm, to J1 | 4.2 | 8.1, fits | 15.2, fits |
| T board, shoulder | 16.3 to the skin, wires at 10.7 | 4.2 | 8.1, fits | 15.2: 1 mm to the skin, and the wires have to go elsewhere |
| T board, elbow | 19, to wires and fan | 4.2 | 8.1, fits | 15.2, fits |
| Forearm board | 25 to wires, 38 to the skin | 4.2 | 8.1, fits | 15.2, fits |
| Gripper's board | nothing above it on the tool; the tool's holder is not looked at | 4.2 | 8.1 | 15.2 |
| Hotend's board | not known, its tool is not drawn | 4.2 | | |

The low socket is a strip of round contacts, such as Samtec SL with the pin strip BBL: 3.9 mm from board to module. It takes round pins of 0.41 to 0.51 mm, so the common square pins of 0.64 do not go in, nor does a module bought with its pins on.

| | 1. The module in a socket | 2. The processor built onto the board | 3. As it is, soldered |
|---|---|---|---|
| **When a program is dead** | the skin off, the module pulled, a new one in, or the old one loaded at a computer by its own USB: 3 to 8 screws, no cable | the skin off, a probe or a USB cable into the board, if their sockets find a place on the face that shows | the board out: 11 to 16 screws, 6 to 12 cables |
| **When the processor itself is broken** | the same, a module for about 5 dollars | the board is replaced | the board is replaced, or 23 joints unsoldered |
| **Debugging in the running arm** | yes: two spring pins under the module touch its debug pads, and the probe plugs in on the face that shows | yes | no, or three soldered wires |
| **Room** | the module's own outline. The window of 20 x 14 mm under it closes, which gives room for low parts | about 180 mm² for the parts, coil and memory estimated, perhaps twice that with their tracks, and 95 for a USB socket. The module and its margin take 494 today | |
| **Layers** | as now | as now, four or six; Raspberry Pi's own smallest board has two | |
| **By hand** | 23 pins into each module, once. The board house or a hand solders the strips | nothing. The board house has the RP2350A on its list, as an extended part | 23 joints at the module's edge |
| **Laid out anew** | the 23 soldering places become holes, 1.1 mm further in, through all layers. On the T board 146 pieces of track are in their way, on the forearm board 45 | the whole place of the module, on every board. One circuit, drawn once, but its supply is touchy: the coil's place and even its direction count | nothing |
| **What can go wrong** | 23 contacts more in an arm that shakes. One that opens for a moment starts the program anew | a fault in that circuit is on all boards at once, and shows only on the first real one | as above |

- **What holds the module in its socket:** the contacts alone are not enough to count on, their grip is not on the sheet's page. So a cable tie goes round it, through two slots in the board. Contacts and pins are gold on both sides, as tin wears through where it is shaken.
- **The debug pins** (owner, 2026-12-28: "How about the debug pins? those are at the back of the PCB and I guess they are hard to access?"): the socket lifts the module 3.9 mm, and that is room for two spring pins of the contact block's family. They carry clock and data to the plug the Raspberry Pi Debug Probe uses; zero comes by the module's own contact. A lead soldered to the module was the other way: the probe's plug has no counterpart that goes on a wire, and its end would hang loose in the arm.
- **USB with the module in its low socket** stays shut on the T board: the capacitor beside it is 7.7 mm high. That does not matter, as the module comes out.
- **Most dead programs mend themselves.** A new one goes into a second place in the memory, and the old one comes back if it does not answer ([ADR-002](../ADR-002-software_stack/README.md)); not built yet. The above is for when neither runs.

**Why 1, and why on the T board and the forearm board:** those are the four boards that are buried in the arm. **It changes two boards that are finished and checked:** each gets a new layout round the module, all its checks and a second reading again; the drawn arm changes only by the module's height, and the T board's stays inside the 10 mm kept above it. The other three stay soldered: on the control board both modules are reached from behind, by USB and by a debug plug each; the gripper's board comes off with two screws and one plug once the tool is off, and then its USB is free; the hotend's sits beside the heater, and comes off the arm with its tool.

**2 is the backup plan,** as the owner says, and is taken up if the sockets fail when the first boards are shaken, or if the module is no longer sold. Until then nothing is drawn for it. It would take the RP2354A, the same chip with its memory inside, or the RP2350A with a memory beside it.

## 3. The wrist camera's way

**The camera's pair runs loose, without a screen, from the base to the wrist** (decided for the owner, 2026-12-26), and so do the shoulder cameras' through J1. No arm we found sends USB inside through six joints: Kinova's Gen3 runs Ethernet inside, Universal Robots leads the cable outside and warns that turning the joints fully will damage it.

- **How:** the end of the camera's own cable comes from the Jetson, 0.3 m, to a plug behind the base; from the USB hub, for one of the shoulder's, 0.6 m. From there on it is four thin wires: the twisted pair and the camera's 5 V, with a piece of sleeve over them in each joint, between its two holds. The wrist's have one more plug beside the forearm board, so that the part that wears first comes out by itself.
- **It has to be fast USB:** a camera sends 30 to 60 Mbit/s, and the slower kind carries 12.
- **The wires fit.** The fullest bore is 38 % full; 45 % is allowed.
- **The signal should get through, by our sum.** At worst it arrives 250 mV high, and 180 where the wires lie very unevenly; USB asks for 150 (`python docs/developments_plans/ADR-001-hardware_stack/usb-line.py`). With poor parts it is 160, but with poor parts and very uneven wires only 110, which fails. That is the worst of sixty ways, each up to 10 cm longer or shorter than drawn. For the earlier line, with a screen as far as the forearm, a second reader put every assumption at its worst together and got 75 to 122: that failed too.
- **So we stay on the good side:** the Jetson stands right behind the base, where J1 never points. That makes the line 2.6 m instead of 3.8.
- **Tried and dropped: a USB hub at the forearm,** to cut the line in two. The parts at the ends decide, not the length, so it would gain about 30 mV for one more board.

**Why no screen**

- **No part has to be found.** The pair is made of wires, sleeve and plugs that the arm has anyway. A thin cable whose screen is wound and not braided has not been found.
- **The screen is the weak part of a cable that twists,** and once broken it protects no more without anyone seeing it. The CAN pairs on the arm have none for the same reason.
- **The wires last far longer than such a cable,** as the holds grip them bare ([`electrics.md`](../../electrics.md#wires)).

**What it costs**

- **Noise that hits both wires alike.** What hits them unequally the twist cancels: 8 mV are left of a jump of 1 V in 5 ns on the 48 V beside them. On both wires together the same jump puts 145 mV, so some 2 V would use up what the receiver allows (sum). What the joints really put on the 48 V is not known.
- **Three more plugs made by hand,** behind the base.

**What decides:** the bench. A camera runs through the bare pair at J1, beside a loaded 48 V pair and with the joints working, before and after 5,000 full swings. Passed when it loses no picture in an hour each time. If it does lose some:

1. **A cable with a wound screen as far as the forearm.** The bores keep its room, so no metal changes.
2. **Car Ethernet, on the same wires,** if the wrist's own part is to blame, which is bare either way. Its board, 38 x 38 mm and 12 mm deep (estimate), needs a place found for it: the room behind the camera went with the large camera ([ADR-014](../ADR-014-wrist_camera/)).

## 4. Cameras, lights, and what is recorded

- **The bench's cameras: Arducam B0385.** Colour, global shutter, 1280 x 800, compresses by itself. 38 x 38 mm, held by its four inner holes, 28 mm apart: the outer four, 34 apart, sit in a frame that is made to be broken off ([its sizes](facts.md#cameras)). They keep the lens they come with. The trigger's voltage is not published; our boards do not depend on it, and the bench confirms it.
- **The wrist's camera is a small one,** a lens head of 9 mm on a flat cable with its board apart, 120° and without a trigger. The computer notes when each of its pictures arrives ([why that is enough](../ADR-014-wrist_camera/README.md#4-what-is-lost-for-recording)).
- **25 pictures a second.** Lamps on our mains flicker 100 times a second, so every fourth flicker is a picture and one is as bright as the next. The mains is never exact, so over many pictures the brightness still wanders; an exposure of 10 ms ends that, where there is light enough.
- **Pictures go to disk as the camera sends them,** onto an NVMe drive in the Jetson: 55 to 110 GB an hour for four. The Orin Nano has no video encoder and needs none. Each job names its cameras and its rate: two at one picture a second make 11 to 22 GB of a ten-hour print.
- **Teaching and running a model use the same four,** or what was learnt does not fit what is seen.
- **The trigger comes from the nearest board,** timed by CAN, at most 0.14 ms late as long as the control board lets nothing wait in front of its sync. No pulse goes through a joint: the bench's two cameras get theirs from the control board.
- **One light for every place:** SK9822-A, 5 x 5 mm. It dims by current and switches 27,000 times a second, so a picture taken in 2 ms sees it change by 2 % at most. The common NeoPixel would change by 25 to 100 %.
- **The light pieces stay as marks, in a colour for each link; no lights on the boards** (decided for the owner, who agreed, 2026-12-26). A board lights only the side it looks to, and a T board would grow and move holes in metal. A mark says where a point is and which part it is on. Whether the whole arm glows is decided with the skin: it takes some 20 lights a link close behind it, on the plug each board has, and changes no board ([why, with figures](lights.md)).

| Recorded | Where it is sensed | Read by |
|---|---|---|
| Angle, speed, torque, warmth of each joint | in the joints | control board |
| Motion of bench, shoulder, upper arm, forearm | one sensor on each T board and the forearm board: one per link | that board |
| Motion of the tool, force of the gripper | in the tool | the tool's line |
| Warmth of the two long bars | two sensors on each | T board at J3, forearm board |
| Volts and amps of the trunk and of the tool | each T board, forearm board | that board. The difference between two T boards is what the joint between them takes |
| Pictures | the cameras | Jetson |
| **Kept free: force at the wrist** | between flange and tool, or in the tool | the tool's line. 24 V and CAN are there already, so it needs no new wire |

All of it carries the control board's clock.

**Where each part of the arm really is**

| Asked | Answered by | How well |
|---|---|---|
| Where is each link? | the joints' angles, through the arm's geometry | the main answer, always there |
| Is that true? | the lights, seen by the cameras that never move | about 0.3 mm across the picture for one light 0.8 m away, much worse along the line of sight. By our own sum, not tried |
| How is a link tilted, how does it shake? | its motion sensor | tilt to 0.1 to 0.2° while it stands still; shaking up to about 50 a second. The arm's own is 17 to 24 a second (`python sim/dynamics.py`) |

- **A motion sensor gives no position,** and its heading drifts. It adds what the angles cannot show: bending, shaking, knocks.
- **On one beat with the pictures:** the same 40 ms beat that the cameras' pulses come from sets when the sensors sample. It is just the shortest beat this sensor takes.
- **How it is held:** beside one of the board's screws, on something stiff enough that at 50 a second, the fastest shaking we want to see, it adds 5 % to a reading at most. So what the board stands on shakes at 230 a second or more by itself: it sags 0.0047 mm at most under the board's weight. That figure is for a sensor that moves as much as the whole board. Where it sits right at a screw and moves less, its own share counts, and that may be 5 % at most. The arm itself shakes at 17 to 24 a second, where that adds about 1 %. Metal does it, and so does a short printed piece.
- **How it sits on its link is found by the arm itself,** after assembly and after each repair: ten still poses, far apart, and gravity gives its direction and its offsets (`python docs/developments_plans/ADR-001-hardware_stack/still-poses.py`). Not on the base and the shoulder, as gravity never turns there: they show changes of tilt only. Which way the shoulder's faces comes from one swing of J1.
- **The gripper has a small board for it** ([`gripper-board`](../../../Hardware/boards/gripper-board/README.md)). Its motor speaks on the tool's line by itself, but without the board the wrist, where it matters most, would have no sensor in just the jobs that are trained.
- **The lights as marks:** at least four on each link that the mast's camera can see, not in one row, 30 mm or more apart. The angles already say within millimetres where each has to be, so none is mistaken for its neighbour.

## 5. New ground, and how each piece is proven without hardware

There is no earlier board of ours to copy from that runs at 48 V, stops a motor, or speaks CAN from a microcontroller.

| New | Shown before an order | Left for the bench |
|---|---|---|
| Boards on a 48 V line that jumps to 60 | the input circuit simulated in KiCad: plugged in live, and the jump. Then a second reader with the datasheets | how high the jump really is |
| The tool's switch, by circuit | simulated in each state: tool on, ring open, no tool, wire broken, wire on the metal | the same five, by hand |
| Isolated CAN | the way there and back takes 0.47 µs; the bit is read at 0.81 | which CAN part EYOU uses |
| CAN from the RP2350 to a servo joint | the firmware runs against simulated joints (ADR-002) | no report found of anyone doing it. First thing on the bench, before any board is ordered: one module, one bought isolated transceiver, one joint |
| USB through six joints | the sum above | the twist test |
| Each board in its place | `python Hardware/boards/check.py`: circuit, copper, and its room in the arm | |

**Parked, for software:** once a light's colour names the part, blinking has to say what the arm is doing. Today the colour does (`look` in [`arm/buses.toml`](../../../arm/buses.toml)).

## In which order

The [T board](../../../Hardware/boards/t-board/README.md) came first, as it is the simplest and we need three: it is laid out, reviewed and fits. Then the [control board](../../../Hardware/boards/control/README.md), laid out, reviewed and fitting as well. After them the forearm board with the converter's small board, which v2 no longer has, contact block and pads, the gripper's board, the [light piece](../../../Hardware/boards/light-piece/README.md), the [hotend's board](../../../Hardware/boards/hotend-board/README.md).

Every figure's source, and the pin table: [`facts.md`](facts.md).
