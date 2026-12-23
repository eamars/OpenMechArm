# 015: Covers, cameras and boards, after a look at other arms

- Status: **drawn, 2026-12-23, and closed.** It answers the owner's five remarks of that day: the cover over J5, plastic under structural
  screws, cameras on the base, own boards with sensors on CAN, and what other projects teach. The owner then asked for socket heads on
  every metal joint, a size budget for each board, and the camera seats as a mock-up with a wide-angle camera. All of it is in the CAD,
  the wire list and the simulator, and `python check.py` passes.
- What is left has its own step in [`009`](009-next-steps.md), each with what ends it. Section 9 lists them.
- Marked *(assumed)* where a figure is not from a sheet, a simulation or a page that was read. The notes on other arms, with how each
  fact is known, are in [`015/survey.md`](015/survey.md).

## 1. The answer

![The arm as drawn, from the open side](015/drawn-front.png)

![The same from behind](015/drawn-rear.png)

Cameras, their posts and the yoke are blue; the supply board's budget is the green block behind the base.

| The owner's point | Drawn | What it costs |
|---|---|---|
| 1. The cover over J5 is under-developed | A cover in the other four's shape, on four screws of its own, with air slots, checked through the wrist's travel. Four panels round the base | five printed parts, twelve threads |
| 2. No plastic inside a metal joint | **Every cover has holes of its own.** The lid keeps all 17 of its screws, metal on metal; the two covers on it have ten threads beside them. A check fails if a cover's screw ever holds metal again | ten threads in the upper arm, ten holes in the lid, ten screws. No special part |
| Socket heads on every metal joint (the owner, after the proposal) | Every screw between metal parts is a socket head cap screw, class 12.9. Two kinds stay different, with their reasons: section 3 | the base's top plate is cut from both sides: one clamping more |
| 3. Cameras around the base | **Four cameras as mock-ups, and four spare seats:** two on a yoke on the shoulder, turning with the base joint, and two on posts at the middle of the base plate's side edges. Spare seats at the plate's four corners. The simulator saves every camera's picture beside the joint angles | fourteen threads and seven pin holes; two more USB cables and a thin pair through J1 |
| 4. Own boards with sensors, on CAN | **Six boards of four designs, each with a size budget:** outline, holes, standoffs, room for parts above and below, where plugs and wires leave. Drawn as solid blocks, so the checks prove the room | nine threads. The circuits are the owner's work |
| 5. Learn from other arms | Some forty arms, kits, boards, data sets and papers looked at. What is taken from them is in section 2; the one thing they show that ours lacks is in section 6 | a holder at every plug that has no latch: not drawn yet |

## 2. What other arms do, and what is taken from it

The notes, arm by arm, are in [`015/survey.md`](015/survey.md).

| | What they do | What it means here |
|---|---|---|
| **Wires along the arm** | Universal Robots' UR3 runs 48 V and one bus pair from joint to joint as loose wires through the hollow joints, with a small plug at each. Kinova uses one flat cable and boards instead | **confirmed:** loose wires through the bores, a plug at every joint |
| **Lever terminals** | Berkeley's open humanoid uses them "for easier debugging" and recommends soldering for a permanent build. An open arm with soldered power wires calls that "inconvenient" and plans a plug | **taken:** the T's become boards with plugs. Neither terminals nor solder |
| **Where the protection sits** | In the box, not on the arm: UR has one fuse, a braking resistor and a safety board with two processors there. One maker's power stage for up to 54 V shows the pattern: soft start through resistors, the current measured, a braking module switched by the line's voltage | **taken:** the supply board does this, at the base. The boards up the arm protect nothing; they pass the trunk on |
| **CAN** | A classic-only device throws an error at every CAN FD frame. Three joints at 1000 messages a second fill a 1 Mbit line to 67 to 81 % *(a sum)* | **confirmed:** two lines for the joints, a third for everything else |
| **Sensors on the arm** | Kinova has a motion sensor in the base and one at the wrist. UR is said to have one at the tool and each joint's temperature *(search summary)*. **No arm was found with one on every link** | base and flange matter most. The others are cheap on boards that are there anyway; whether they pay shows in use |
| **Cameras for learning** | Two fixed views of the scene and one on the wrist is the usual set (DROID, ALOHA, BridgeData). A camera that has moved is the hardest change for a trained model. In one simulated test, a model that was told where its camera stood succeeded in 61 % of tries with the camera moved, the same model not told in 34 %. DROID's makers found their chequered-board calibration unreliable | **taken:** every camera on pins, so its place is known from the drawing, and the fixed view from above stays |
| **Where cameras sit** | On frames beside the arm or on the wrist. **No small arm was found with cameras on its own base or shoulder.** One study tried places on an arm: at the middle of its base the arm was in the way; beside it, at a set height and turning with it, the view was usable | **not taken from anyone:** cameras on the shoulder are the owner's idea of eyes that see their hands. They turn with the base joint, so their view of the bench moves; what speaks for them is that their place is always known from one joint angle |
| **Lights for cameras** | Trackers light infrared LEDs only while the shutter is open. Meta finds its hand controllers by matching their lights to where the controller is expected to be. An arm always knows that | **taken:** plain lights at known places should be enough to find and to time the cameras. Not shown here yet. No study was found on whether lights on a robot help or harm a trained model, so they must switch off |
| **What the links are** | Printed shells as structure repeat to 1 or 2 mm, and their authors want another material "to avoid long-term structural creep" (Berkeley Blue). UR holds its joints with M3 and M4 at 0.9 to 4 N·m, new thread-locked screws each time, and marks that must line up | **confirmed:** machined links, M3 at 2 N·m, zero pins |
| **Plugs** | On OpenArm the plugs without a latch came loose "after about half a day of use"; the latched ones never did. As delivered, a cable or plug failed about every 2 hours | **warning:** our power plugs are the same friction-only kind. Section 6 |
| **Screws on aluminium** | A gear maker asks for class 12.9 and a washer under every head that sits on aluminium *(search summary)* | ours are 12.9 without washers, and the sum allows it. Section 6 |
| **What forces a new version** | Of the printed SO-100: its wiring, with wires breaking at a joint by one seller's account. Of OpenArm from 1.0 to 2.0: covers, cable holders and camera mounts; "the arm structure, motors, and electronics are the same". Of AR2 to AR4: gear backlash and the homing sensors | covers, cable holders and camera seats are where the changes will come. They are printed or bolted on, so that is cheap |
| **Repeating is not being right** | A small arm that repeats to 0.005 mm was 1.27 mm off before calibration and 0.27 mm after. The researchers calibrated it with three balls and three dial gauges; a laser only checked the result | **warning:** the 0.1 mm of [`014`](014-printing-loads-and-accuracy.md) is how well the nozzle comes back and how little it gives, not where it is. That is enough for one layer to land on the one below. The print's outer size needs the calibration that [`PROPOSAL.md`](../PROPOSAL.md) has in its sixth stage |
| **Shaking** | A UR5e with 5 kg shakes at 7 to 15 Hz, "primarily from gear flexibility", as ours. Shaping the commands cut it by 79 to 98 % but bent the path; a model-based correction cut 87 % and followed the path better | **taken:** this is what the motion sensors are for. A printer's usual shaper is the wrong kind for an arm |
| **Printing with an arm** | Every attempt found that sent moves one at a time, or ran the extruder from a second controller, printed badly: "does not result in smooth and continuous movements"; "not satisfactory". **None was found printing to a measured 0.1 mm** | **confirmed:** the plan already has the arm's own planner drive the extruder. Nobody has shown our accuracy target on an arm, so it stays a target until measured |
| **Warming up** | Small industrial arms scattered by 0.15 to 0.27 mm cold and under 0.005 mm after hours of running *(search summary)* | **taken:** temperature on every link; warm up before printing, as [`010`](010-electrical-and-tool-interface.md) says |

## 3. Covers and screws (points 1 and 2)

![One screw for cover and lid before; a hole each now](015/cover-screw.svg)

**The rule: a cover's screw holds the cover and nothing else.** The owner's worry has a number: in one study, plastic under
a screw kept about half its clamping force after 1000 hours at room temperature, and less when warm *(simulated, a master's thesis)*.

- **Upper arm.** Nine of the lid's 17 holes took the covers' screws before ([`013`](013-assembly-review.md), finding 14). All 17 are the
  lid's own now, M3 × 8, metal on metal. The upper arm's cover has six threads of its own and the elbow's four, in the same edges, and
  the lid ten holes for them to pass.
- **With the covers off the arm is whole.** That matters more now: with boards under them, the covers will come off often.
- **Every other cover has its own holes too:** the shoulder's two in the foot's rear edge, the forearm's five in the forearm, J5's four
  in wrist bracket 1, the base's eight in the base plate.
- **A check for it.** `CAD/fit.py` fails when a screw with its head on a printed part also holds a metal part. This fault was silent once.
- A metal sleeve in each hole, the other usual cure, is not needed.

**Socket heads on every metal joint.** The owner asked for them, for strength.

- Every screw between metal parts, and into a joint, is a socket head cap screw (DIN 912), class 12.9: one class to buy for each size
  (`python CAD/fasteners.py`). The lid's, the end wall's and the top plate's were button heads before.
- **What it buys:** a larger key that does not round out (2.5 mm in an M3 cap head, 2 mm in a button head) and the stronger class.
- **What it does not buy by itself:** more hold. A joint holds by how hard its screws are tightened, and the torques are unchanged.
- **How far they could be tightened harder later** is set by the aluminium under the head, not by the screw (`python CAD/loads.py`):
  as tightened now, an M4 head leaves ×2.3 and an M6 head ×2.0 there. At the full torque of class 12.9 an M4 would leave ×1.4 and
  an M6 ×1.2, less than the ×1.3 asked. So the M6 stay at about 10 N·m unless they get washers.
- **What it cost:** the top plate's four M6 heads stand 6 mm high, where the upper arm passes just beyond its stop. They are sunk
  6.5 mm into the plate, which is cut from both sides now: 18 clampings on the mill, where there were 17. The other way, not taken:
  one long screw from below through each post into the top plate, which keeps one clamping and needs four M6 × 120.
- **Two kinds stay as they are:**
  - two low-head socket screws (DIN 7984) on the tool flange, over the wire clip and the earth lug, where a full head does not fit
    ([`013`](013-assembly-review.md), finding 8). They are sold in 10.9 at best and are tightened to 1.2 N·m;
  - two countersunk socket screws on the wrist's wire strap. They hold a thin strap, no joint.

**The cover over J5** was a plain box with no screw on any list. Now:

| | |
|---|---|
| Shape | as the other four: round about J5's axis with flat facets, 2 mm walls, about 83 × 60 × 58 mm |
| Held by | four M3 × 8 in wrist bracket 1, their heads in recesses |
| Covers | J5's back, its plugs, the leads down to the bracket. Open to the bracket, so that it comes off without unplugging |
| Air | slots low and high, as on the elbow's |
| Checked | J3, J4 and J5 through their travel with it on (`CAD/travel.py`). One of its threads had to move 6 mm: it came 0.15 mm from J5's zero pin hole, and the machining check caught it |

**Round the base: four flat panels,** one between each pair of posts, 2 mm thick, light like the other covers.

- Each stands on the base plate on a foot, with two M3 × 8 from above, and ends 0.4 mm under the top plate. Nothing printed is clamped
  between the two plates.
- Air slots low and high. The rear panel has a door, 52 × 24 mm, for the cable.
- Each comes off by itself with the arm standing.

J6 gets no cover.

## 4. Cameras (point 3)

![What three pairs of cameras see](015/camera-views.png)

Each row is one pair. The film [`015/camera-film.webp`](015/camera-film.webp) shows the whole test print (the small boat of
[`014`](014-printing-loads-and-accuracy.md)) as three of the cameras see it.

**How they were compared.** Every place was tried in the simulator:
- 268 places of the gripper over the bench in front, pointing straight down, with a point 150 mm beyond the tool's face standing for
  the thing held; the same places a quarter turn to either side;
- 1820 points of the boat's print, for the nozzle's tip.

A thing counts as seen when it is in the picture and nothing stands in the line to it. The tables were made with simple shapes
for the arm; the pictures show the true ones. Repeated on 2026-12-23 with the drawn parts themselves, no figure moved by more than 6 points and the choice
stays the same. The lens is 90° wide, the picture 1280 × 800 *(assumed)*. `python docs/015/camera_study.py`
repeats it. The study was made before anything was drawn, with rods for mounts; what is drawn stands a little differently, see below.

| Pair | mm per pixel at the middle of the work | Thing held: one sees it / both | Gripper: one / both | Nozzle tip: one / both | Arm's poses lost to the mount |
|---|---|---|---|---|---|
| **A. On the shoulder**, one each side, turning with the base joint | 0.70 | 100 % / 98 % | 82 % / 59 % | 33 % / 0 % | none |
| **B. Low on the base plate's front corners** | 0.37 | 94 % / 42 % | 78 % / 23 % | 93 % / 75 % | 0.3 % |
| C. Raised on booms behind the base, 300 mm out, 400 up | 0.99 | 100 % / 68 % | 87 % / 48 % | 52 % / 21 % | 11 % |
| D. One on a mast at the bench's far corner (today's plan) | 1.78 | 100 % / none | 98 % / none | 17 % / none | none |

**What the pictures and numbers say**

1. **No pair does both jobs.** From above, the tool hides its own tip: raised cameras see what the hand holds but not the nozzle. Low
   ones see the nozzle and the first layers, but look along the bench, not onto it.
2. **The upper arm stands in front of one eye.** It sits to one side of the shoulder, so the camera on that side has half its picture
   filled by it (second and fourth pictures in rows A and C). The open side has the clear view.
3. **A camera on the shoulder keeps the hand in view when the base joint turns,** because it turns with it. Fixed cameras see only
   the front: with the arm a quarter turn aside, the two low ones find the thing held in 18 % of places.
4. **Booms cost the arm room:** 11 % of its poses in front, and 600 mm of bench. A shoulder camera gives a like view for none.

**Sets, smallest first.** Seen by one / two / three cameras:

| Cameras on the arm | Thing held, in front | The same, arm turned aside | Gripper | Nozzle |
|---|---|---|---|---|
| 1: shoulder, open side | 99 % / none / none | 99 % / none / none | 71 % / none / none | 33 % / none / none |
| 2: both on the shoulder | 100 % / 98 % / none | 100 % / 98 % / none | 82 % / 59 % / none | 33 % / none / none |
| 3: shoulder's open side, both low in front | 100 % / 94 % / 41 % | 99 % / 18 % / none | 83 % / 73 % / 16 % | 95 % / 85 % / 20 % |
| **4: both on the shoulder, both low in front** | **100 % / 100 % / 94 %** | **100 % / 98 % / 18 %** | **85 % / 81 % / 62 %** | **95 % / 85 % / 20 %** |
| 6: the same, and two low on the rear corners, looking to the sides | 100 % / 100 % / 94 % | 100 % / 100 % / 66 % | 86 % / 82 % / 69 % | 95 % / 85 % / 20 % |
| 6: the four, and both booms | 100 % / 100 % / 100 % | 100 % / 99 % / 50 % | 93 % / 88 % / 80 % | 98 % / 91 % / 45 % |

**What the study does not tell**
- **What the hand reaches for** (a cup, the scale, the plate) was not scored. The fixed camera on the bench's mast is the only view
  from above that does not move, the kind the usual data sets have. It stays.
- **A gripper that pours or lies on its side** was not tried: only straight down.
- **Sharpness away from the middle.** The 0.37 mm a pixel holds at the middle of the work, not across the bench.

**Drawn: four cameras as mock-ups and four spare seats. The wrist camera and the mast's stay as planned.**

![One moment of the boat's print, as the four cameras on the arm and the one on the mast see it](015/camera-job.png)

- **Two on the shoulder,** 300 mm above the bench, on one yoke. It is screwed to the rear edge of the shoulder bracket's foot:
  two M3 and a Ø3 pin, drilled in the clamping that cuts that edge already, and clear of the foot's own screws. The yoke runs back under the shoulder's
  cover and then out to both sides. On the upper arm's side it lies flat, 130 to 140 mm up: over the base's top plate, and under
  the upper arm when that points straight back.
- **The open side's camera stands 150 mm out, not 120 as in the study.** At 120 the cover over J5 met it with the elbow folded
  right up.
- **Two low at the middle of the base plate's side edges,** 85 mm up, each on a printed post: two M3 and a Ø4 pin in the plate.
- **Not on the front corners, where the study had them.** With cameras of real size there, the wrist touched the one on the upper
  arm's side while printing near the plate's near edge, by up to 29 mm (`python sim/apps/printer.py`). The study's mounts were thin
  rods, and it had not run the printing job's own test moves. A map of the whole printing volume then showed that the wrist and the
  tool sweep the base plate's front third. At the middle of the side edges a camera is 25 mm clear on the upper arm's side and
  80 mm on the other. From there the nozzle is seen as often and the hand more often; a pixel covers 0.53 mm at the middle of the
  work, where it was 0.35.
- **What the move costs at the sides.** With the arm turned a quarter to either side, each low camera sees the thing held in 8 % of
  places, and three or more cameras see it in 12 %, where the study's corner seats gave 18 %. The two on the shoulder still see it
  in 100 % and 98 %. The gripper meets a low camera or its post in 0.4 % of random poses with the tool in front.
- **Four spare seats at the plate's corners,** the same holes, empty. The front two are nearer the work and do for the gripper's
  jobs, not while printing. The rear two are for work at the arm's sides.
- **Every seat has a pin,** so a camera taken off comes back to its place, and the place is known from the drawing. The mounts are
  printed, which also keeps a camera's case off the arm's metal.
- **The camera is a mock-up:** a 38 mm board camera with a wide-angle lens, its four holes 34 apart *(assumed, a common pattern)*, in
  a printed head of 44 × 44 × 16 mm. A RealSense D405 takes the same room. Another camera needs another printed head, not other
  holes in the metal. A first choice to buy: a small USB one with a global shutter and a trigger input, so that all take their
  picture at the same instant.
- **Checked** with yoke, posts and cameras on: J1, J2 and J3 through their travel (`CAD/travel.py`), every screw's way in and its
  key, the shoulder cover's among them (`CAD/fit.py`), and the room round everything bought (`CAD/room.py`).

**The yoke is the room a yoke takes, not a finished part.** By beam sums, checked by the reviewer:

| The yoke, in the shapes drawn | It shakes at about |
|---|---|
| all printed | 9 Hz |
| its long arm in aluminium, the rest printed | 10 Hz |
| all in aluminium | 40 Hz |

The arm itself shakes at 7 to 15 Hz (section 2), so a printed yoke would shake with it and blur the pictures. The whole yoke is a
metal part when it is made, from its seat on: what gives way is not the long arm but the short pieces between the seat and the arm.
The seat on the bracket is the same either way.

**What a wider lens changes.** With the cameras where they are drawn, the same count as above:

| Lens, side to side | mm per pixel at the middle of the work: shoulder / low | Thing held: each low camera sees it | Thing held: three or more see it | Nozzle tip: one sees it / two |
|---|---|---|---|---|
| 90° | 0.69 to 0.71 / 0.53 | 80 % | 90 % | 96 % / 88 % |
| 120° | 1.20 to 1.23 / 0.91 | 93 % | 96 % | 96 % / 88 % |
| 140° | 1.90 to 1.95 / 1.45 | 96 % | 99 % | 96 % / 88 % |

- **It does not show more of the nozzle:** the arm hides the nozzle, not the picture's edge.
- **It brings the hand into the low cameras' pictures more often,** and costs sharpness in the same measure.
- **The seats do not change with the lens.** Something between 90° and 120° is a good start.
- The simulator draws straight lines straight. A real lens this wide bends them, so pictures made for training need the real lens's
  bending put on them. That is not done.

**Cables.**
- Every camera has a cable of its own to the computer: two cameras on one USB 2 hub is the most that works, by the records of others.
- The low ones are on the bench's side of J1.
- The shoulder's two go through J1's bore, with a thin pair for the trigger: 30 % full, 36 % with a wired wrist camera as well;
  45 % is allowed ([`arm/wiring.toml`](../arm/wiring.toml)).
- **The tight place is not the bore but the slot in the shoulder bracket's foot,** where the wires turn flat under the shoulder
  joint. They lie in two layers there now, and with all three USB cables the lower layer is 15.6 mm wide. The slot was 17 mm wide
  and is 20 now; the strap's two threads moved out with it.
- **The cables turn there with 8 mm,** two and a half times a USB cable's thickness. That is tight for a shielded cable, and no sum
  here covers a sheathed cable's wear: the twist test of 010 decides.
- From the strap on the shoulder bracket to the cameras, the two cables are not drawn.
- **The wrist camera keeps the wiring of [`010`](010-electrical-and-tool-interface.md).** It gets no trigger wire, as J4's and J5's
  bores are full; its pictures are timed against a blinking light, the check 010 already has.

**In the simulator.** Each camera stands once in [`arm/bought.toml`](../arm/bought.toml): where it is, what it looks at, its lens.
Every simulation has them. `python sim/cameras.py <path.npz> <out folder>` plays a saved job again and writes each camera's
picture at each step kept, and `angles.csv` with the time and the joint angles of those steps. The pictures show the arm's true
shapes. The picture above is one such step. The job is played as planned: the arm stands exactly where it was told, without the
shaking and the give of [`014`](014-printing-loads-and-accuracy.md). The wrist camera has its own, narrower lens there, 60°
*(assumed)*.

## 5. Boards (point 4)

![Power and data with the boards](015/boards.svg)

| Board | How many | Rides on | Takes the place of | What is on it |
|---|---|---|---|---|
| **T board** | three alike | the base plate at J1; the shoulder at J2; the upper arm's lid at the elbow | two lever terminals in a printed clip. At the base also the bought motion sensor | screw posts for trunk in, trunk out and the joint, joined by plain copper: nothing is in series with the trunk. Across the trunk a few small capacitors, together 22 to 220 µF on each board, rated 80 V or more ([`016`](016-failure-modes.md) §2). Beside that, behind a small fuse of its own: motion sensor, two temperature inputs, a plug for lights, CAN C in and out |
| **Forearm board** | one | the forearm, beside the converter | nothing: it is the board of [`010`](010-electrical-and-tool-interface.md) | as there: fuses, the tool's switch, the converter's on/off, 5 V and the USB isolator for the wrist camera, motion sensor. Added: temperature, a plug for lights |
| **Flange board** | one | the tool flange, at the ear of the tool plug | the printed holder of the tool plug | the tool plug; a motion sensor at the tool; lights on its outer edge; CAN C's end resistor. Fed from the tool's 24 V, so it is awake only while the tool's supply is on |
| **Supply board** | one, last | the base plate's rear, behind the base's rear panel | the braking module and the CAN adapter beside the supply | 48 V in from the power box, through a switch that measures the current; a braking clamp, its resistor screwed to the base plate; the adapter for the three CAN lines; the clock and the cameras' trigger |

The proposal had a ring of lights round the tool flange. A closed ring has no room between the tool plates' lobes and the flange,
so it is a small board at the plug's ear.

**The size budget of each board.** This is what the electrical design may fill. Each is drawn as a solid block of this size in
[`arm/bought.toml`](../arm/bought.toml), fitted as "boards", so `CAD/room.py`, `CAD/fit.py` and `CAD/travel.py` prove it: nothing
cuts into it, every screw has its key, and the arm passes it through its whole travel.

![The size budget of each board](015/board-budgets.svg)

| Board | Outline | Holes | Room for parts | Height in all | The nearest thing |
|---|---|---|---|---|---|
| **T board**, three alike | 46 × 22 × 1.6 | two Ø3.2, 38 apart on the long middle line; Ø6.5 kept free round each | under: 5, parts to 3. Over: 10, parts to 6, the rest for lugs, screw heads and wires | 16.6 | base: 3 mm to the front panel's rib. Shoulder: 0.5 mm to the cover and to the wire clamp. Elbow: 1 mm to the cover's screw boss |
| **Flange board** | 30 × 19 × 1.6 | two, 22.6 apart: the plug holder's own | on top only, to 4 | 7.2 with the ear's step | 0.4 mm to the tool plug |
| **Supply board** | 120 × 75 × 1.6 | four Ø3.2, 4 in from the corners: 112 × 67 | under: 10 mm standoffs, parts to 6. Over: parts to 30 | 41.6 above the plate | 1.4 mm to the rear panel's foot; the upper arm passes more than 80 mm above |
| **Forearm board** | 72 × 54 | the converter's pins, soldered | 18.7 above the converter, tallest part 16 | as [`010`](010-electrical-and-tool-interface.md) | unchanged |

- **The T board's 48 V wires end in ring lugs under M3 screws,** not in plugs. A lug's wire leaves over any edge of the board, and
  at the shoulder, the tightest place, there is no room for a plug and its mate in line at either end. It also takes a friction
  plug out of the trunk (section 6).
- **The supply board's plugs** are on two edges: to the arm on the front edge, from the bench on the open side's edge, each with
  20 mm in front for its mate and the cable's first bend. Beside it on the plate: a clamp for the bench's cable, and the braking
  resistor, 50 × 28 × 16 *(assumed)*, flat on the plate that cools it.
- **The supply board stands in the open behind the rear panel.** A cover of its own is not drawn: its shape follows the board's
  plugs.
- **Wires to and from the boards.** The trunk and the taps keep the ways they have with the bought parts. CAN C keeps its two
  wires in the same bores and is cut at each board, in and out by a latching plug ([`arm/wiring.toml`](../arm/wiring.toml)). The
  short leads from each board to its temperature points and lights are not drawn and are in no list yet.
- **Lights:** where they sit, and the thin spots in the covers that they shine through, are not drawn. They follow the boards'
  layouts.

**The order they come in.** No first motion waits on a new board.
- **The first arm** runs as [`010`](010-electrical-and-tool-interface.md) has it: lever terminals, a bought CAN adapter, and by the
  supply the power box with the diode and the braking module. The threads for all six boards are in the metal from the start.
- **T boards and flange board first.** They are simple, carry no current through a part that can fail, and sit where the owner's point
  is: the T's and the routing.
- **The supply board last.** It is the hardest, and the only one that all the power passes through.

**The lines**

- **CAN A and B carry the joints and nothing else.** Three joints already fill a line to a third or more at 500 messages a second.
- **CAN C carries every board and the tool.** It runs the arm's whole length today. Six boards each sending one message 200 times a
  second fill it to 13 to 16 % *(a sum)*; the gripper's motor and a printing tool's board come on top and are not counted. Classic
  frames at 1 Mbit, as the gripper's motor speaks; the boards' processors should be able to do CAN FD for later.
- **The safety line goes through no board:** from the stop button and its own 24 V, joint to joint, two channels, as it is. How the
  emergency stop cuts the 48 V is still to be designed ([`009`](009-next-steps.md)) and is not decided here. If it gets a relay on
  the supply board, the relay's coil sits in the button's own loop, not under a processor.
- **USB.** The adapter has its own cable to the computer, isolated on the board. No camera shares it.
- **One clock.**
  - *Joints:* the adapter stamps every joint's message as it arrives. If EYOU's joints also answer CANopen's sync message, all six
    read their angles at the same instant; the manual pages read do not say, so it is tried on the first joint.
  - *Cameras:* the supply board sends the trigger and numbers each pulse.
  - *Boards:* a time message on CAN C; each board stamps its own readings.
  - *Before the supply board exists:* the bought adapter's stamps and the blinking-light check of 010.

**The power, compared with today**

| | Today ([`010`](010-electrical-and-tool-interface.md)) | With the boards |
|---|---|---|
| A T | two lever terminals in a printed clip | a board with screw posts: each stretch of wire through a bore comes out by itself |
| Braking | a diode that loses 5 W and needs a heatsink, and EYOU's module, whose voltage is not known | the diode stays in the power box, better as a circuit that loses almost nothing; and a clamp whose level is ours to set, its resistor on 2.8 kg of base plate |
| Switching on | not designed yet | a soft start at the stop relay in the power box, with a plain fuse in front; then the board's switch, which measures the current and opens at a set level |
| Knowing what happens | the joints' own readings | voltage at six places along the arm, the current into it, and what each board senses |

**What the circuits must respect.** These come from the arm, EYOU's manual and 010, not from taste:

1. **Every board on the trunk sees up to 60 V** when the arm brakes. The printer toolhead boards one would copy are 12 to 24 V
   parts; each board's own small supply has to be an 80 V kind.
2. **The order along the 48 V is: supply, diode, main fuse, stop relay, the last three in the power box; then on the supply board the switch, then the
   clamp, then the arm.** Leave room for a second clamp: whether it is needed is measured on the first joint ([`016`](016-failure-modes.md) §2). The clamp sits on the arm's side of all
   of them and works by a comparator, not by the processor: it must burn off the arm's braking with the switch open and the processor
   hung, or the joints are left at 60 V.
3. **The clamp's resistor:** EYOU's own table gives 5 Ω and 50 W as the resistor to add to its module's own 50 W, for one PHU17
   or PHU20 (manual, table 4-4). What the whole arm pushes back is in [`016`](016-failure-modes.md) §2: at most 16 J from the set speed limits, 80 J from the joints' peak speed.
4. **Little may be lost in series.** EYOU forbids other equipment "in series within the power circuit", because of "unforeseen
   voltage drop or fluctuation". So the supply board has to lose less than the 0.6 V of today's diode at the supply's 18.75 A, and
   its switch must open on a fault, never hold the current back. Today 46.1 V reaches the last joint at full load; 43.2 are needed.
5. **The start resistor stays under about 19 Ω** (010): above that the 48 V never comes up with the joints' electronics running.
6. **Earth stays joined in one place, at the supply,** as 010 has it. No board ties its circuit to the metal it is screwed to.
7. **A board without power must not load CAN C:** the flange board is off whenever the tool's supply is.
8. **Each camera's trigger is isolated,** one optocoupler a camera: a camera's ground is the computer's earth through its USB
   cable, and the trigger would otherwise tie the arm to earth a second time.

**What each sensor is for**

| Sensor | Where | It earns its place by |
|---|---|---|
| Motion (acceleration and turning) | every board | finding how the arm shakes in each pose, so that the planner can correct for it: the limit on speed in [`014`](014-printing-loads-and-accuracy.md) is the shaking, not the motors. Feeling a knock, as there are no torque sensors. Seeing the bench move |
| Temperature | every board, two points on the link's metal | a 300 mm link grows 0.07 mm for every 10 °C. With it the controller knows when the arm is warm enough to print, and by how much it has grown |
| Voltage and current | supply board; voltage on every board | seeing a drop or a braking peak before a joint alarms |
| Lights | every board, on a short lead to where a camera can see them; the flange board's outer edge | finding the cameras' places from lights whose places the arm knows; putting pictures and joint angles on one clock; later, a free label in every picture of where each link is. Switched from the controller |

**How they are held.** All on M3 ([`CAD/mounts.py`](../CAD/mounts.py)).

| Board | Held by |
|---|---|
| T board, base | two threads in the base plate, on 5 mm standoffs |
| T board, shoulder | a printed carrier behind the shoulder joint. The carrier shares the wire clamp's two screws in the foot's rear edge and has a third beside them; the board sits on two inserts in the carrier |
| T board, elbow | two 5 mm standoffs on the upper arm's lid, nuts behind it, beside the window the trunk comes out of |
| Flange board | the plug holder's two screws in the tool flange |
| Supply board | four 10 mm standoffs in the base plate; two M4 for the cable's clamp, two M3 for the resistor |
| Forearm board | the converter's pins. Its sheet gives the holes; nothing more is drawn |

**Whose work is what.** The circuits and the code are the owner's. The mechanical side gives each board its outline, holes, plug
places and height in the CAD, the wire list with every plug, and the checks that it fits and that every plug comes out.

## 6. What the survey changes outside the five points

**One thing ours lacks: something that keeps a friction plug in.**
- The joints' power plugs and the tool plug hold by friction alone. The CAN plugs latch.
- The wires are clamped at both ends of every bore ([`arm/wiring.toml`](../arm/wiring.toml)), but nothing checks that a clamp sits near
  each plug.
- **Done so far:** the trunk has no friction plug at the three T's when the T boards are in: its wires end under screws.
- **Not done:** a holder or a clamp near each joint's power plug and the tool plug, and a rule for it in the room check: no
  friction plug without a holder or a clamp within 30 mm *(assumed; settled when drawn)*. It has its step in
  [`009`](009-next-steps.md).

**Looked at again, and left as it is**

| | What others say | Ours |
|---|---|---|
| Screw heads on aluminium | a gear maker asks for washers *(search summary)* | checked in [`CAD/loads.py`](../CAD/loads.py): 249 MPa under an M3 socket head, 386 allowed, 1.5 times to spare. With the smallest head the screw standard allows it is 1.2 times *(head size from memory)*. No washers: each would take 0.5 mm of thread from screws that have 4 to 5 mm |
| Path and extruder | must come from one program on one clock | the plan says so already ([`PROPOSAL.md`](../PROPOSAL.md)). It is why the supply board carries the clock |
| Zero by hand | "prone to human errors" on OpenArm; replaced by a script | ours has zero pins on every joint |
| Locating the base | pins, on every arm that states it | ours has two reference pins on the base |

## 7. What it did to the arm

| | Before | Now |
|---|---|---|
| Screws | 227 | 264: 212 between parts, joints and covers, 52 small ones for clamps, lugs, boards and camera mounts. 48 of the small ones are first values, as their things are outlines yet |
| Threads added | | 45: ten for the upper arm's covers, four for J5's (two were drawn), eight for the base's panels, nine for boards, fourteen for camera seats. And seven pin holes |
| Clampings in the mill | 17 | 18. The top plate is cut from both sides, to sink its socket heads. Every other new hole goes in from a side that was cut already (`CAD/machining.py`) |
| Weakest machined part, against yield | ×3.8 | the same, with the new holes and the wider slot in (`CAD/fea.py`). The shoulder bracket keeps ×5.7 |
| The base's stiffness | 548 kN·m/rad in tilt | 545: the plate's 34 new holes do not count |
| J1's bore | 17 % full, 23 % with a wired wrist camera | 30 %, and 36 % |
| J4's and J5's bores | 45 %, full | the same: nothing more goes through the wrist |
| Weight | 9.73 kg | 10.01 kg. The yoke, counted as solid, and its two cameras are 0.28 kg of it, on the shoulder, where only the base joint turns them. The shoulder joint still holds 65 % of its rating |
| Printed covers | four, and a box over J5 | nine: five on the arm, 0.28 kg, and four panels round the base, 0.08 kg |
| Items bought or printed | 53 | 64, each in the CAD and in the simulation (`arm/items.py`) |
| Beside the supply | fuse, diode, braking module, CAN adapter | the same, the stop relay, and a UPS on the floor in front of the supply. With the supply board, the braking module and the adapter move onto the base plate |

## 8. What the owner decided

1. **Cameras:** four on the arm to begin with, with seats for more; more are welcome later. A wide-angle camera as the starting point,
   drawn as a mock-up: the mounts are printed and can change.
2. **Boards:** this set, with a size budget for each, standoffs and cable ways included. The circuits are not started.
3. **Covers** on holes of their own.
4. **Socket heads** on every metal joint.

Taken as settled unless the owner says otherwise:
- lights that are visible and switched from the controller. Infrared ones would need cameras without the usual filter *(from
  memory)*. Whether they are on while recording is a setting, decided when there is something to record;
- the mast's camera and the wrist camera's wiring stay as in 010.

## 9. What is not drawn, and what is not known

**Not drawn.** Each has a step in [`009`](009-next-steps.md) that says what ends it.
- The camera itself, its printed head, the posts and the yoke as real parts. The yoke in metal (section 4).
- The cameras' cables: from the strap on the shoulder bracket to the two on the shoulder, and along the base plate to the low ones.
- A holder or clamp at every friction plug, and its rule in the room check (section 6).
- The supply board's own cover, the lights' places, the thin spots in the covers, and the short leads from each board to its
  temperature points and lights. They wait for the boards' layouts.

**Not known.**
- **Whether three USB cables survive J1's twist.** 010 takes one through already. Robot cables are rated for a quarter to a tenth
  of that twist, so the twist test of 010 decides, now with three.
- **A slip ring at J1,** if one is ever fitted, would have to carry three USB channels, not one.
- **Whether one computer takes five to seven cameras at once.** A cable each is not a USB controller each. An added USB card is
  the way out.
- **Camera and lens.** The lens and 1280 × 800 are assumed. Section 4 has what a wider lens changes.
- **Whether the arm's lights can find the cameras' places** well enough to replace a chequered board.
- **Lights and learning.** No study was found either way.
- **How far the arm is from its drawing.** See "repeating is not being right" in section 2.
- **Whether screw heads sink into the aluminium.** The sum says no. A head that has sunk leaves a ring: looked for when the first
  joint is tightened.

## Sources

Everything on other arms: [`015/survey.md`](015/survey.md), with links. The camera study: `python docs/015/camera_study.py score <path.npz> <scene folder>`,
with the path that `sim/apps/benchy.py` saves and the scene that `sim/apps/film/scene.py` writes. A job's pictures: `python sim/cameras.py`.
EYOU's manual v1.27: the joints speak CAN at a fixed 1 Mbit (4.2.2); the warning on equipment in series (4.2.1); the braking module and its
resistors (table 4-4).
