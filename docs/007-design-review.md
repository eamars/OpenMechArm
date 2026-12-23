# 007: Design review before the joint order

- Status: **open, 2026-12-22.** A review of the whole arm as drawn, asked for by the owner: making,
  cost, stiffness, assembly, safety, looks, joint travel, wiring, sensors and cameras.
- **Closes when** the owner has decided on §1's list and the accepted changes are drawn. Drawn on
  2026-12-22: 3 to 8 ([`008`](008-redraw-and-covers.md)). Left: 9 and 10, with the electrical parts list.
- **The numbers here are of the arm before that redraw.** The new ones are in 008.
- Numbers come from `python CAD/fea.py` (stress simulation of the STEP files) and
  `python sim/dynamics.py` (the whole arm), unless marked otherwise. *(memory)* marks a figure
  nobody has checked against a source yet.

## Verdict

**The layout and the joint sizes are right. The arm is strong enough everywhere. It is not ready to
be made**, for four reasons:

1. **It is soft sideways.** The upper arm is a plate on edge: stiff against gravity, but turning
   the base bends it across its thin 15 mm.
2. **Three parts cannot be milled as drawn.**
3. **Nothing stops a joint that runs away**, and two of the joint limits are wrong.
4. **An emergency stop that only cuts the motors lets the arm fall** by up to about 75 mm.

All four are cheap to fix now.

## 1. What to change, in order

| # | Change | Why | Settle before |
|---|---|---|---|
| 1 | **Brakes on all six joints**, not four | with the power off, nothing holds the base turn (§6). ¥200 more for J1; it also makes the three wrist joints one identical part | the joint order |
| 2 | **Ask EYOU four more questions** (§2) | they decide the emergency stop, the turn limits and the screws | the joint order |
| 3 | **Upper arm 25 mm thick**, not 15 | the arm gives 35 % less when pushed sideways (§3) | redrawing |
| 4 | **Forearm in two pieces**: plate and end wall, with two pins | J4's pocket faces backwards: a cutter would have to reach 165 mm along the plate (§4) | redrawing |
| 5 | **Round every inside corner** | a round cutter cannot make a sharp one (§4) | redrawing |
| 6 | **A hard stop** on J1, J2 and J3, and correct limits | today only software stands between a wrong zero and a torn cable (§5) | redrawing |
| 7 | **A zero mark on every joint**: one pin hole through both sides | taking a part off moves the zero by up to 0.4° with nothing to find it again by | redrawing |
| 8 | **A 40 mm hole in the base plate under J1** | the cable's way in, and the place for a slip ring if one is ever wanted (§5) | redrawing |
| 9 | **Emergency stop in two steps**: brake to a halt first, then cut the power (§6) | a plain cut drops the arm | the electrical parts list |
| 10 | **Fuses, an earth strap along the arm** (§7) | the supply can push 12 A into a thin wrist lead; anodised parts are insulated from each other | the electrical parts list |

**As drawn, 3 differs from this table**: not a solid 25 mm plate but a pocketed 30 mm block with a
flat lid. It is stiffer and 0.6 kg lighter.

## 2. The joint order

| Joint | Model | Holding, worst pose | Moving, worst mix | Price |
|---|---|---|---|---|
| J1 base | PHU20H-90-101, **with brake** | 0 of 50 N·m | 16 of 102 N·m; bearing ×3.2 | ¥2,475 |
| J2 shoulder | PHU20H-90-101, with brake | 29 of 50 (59 %) | 41 of 102 | ¥2,475 |
| J3 elbow | PHU17H-80-101, with brake | 12 of 30 (39 %) | 17 of 66 | ¥2,275 |
| J4, J5, J6 wrist | RHU-14L-52-100, **with brake**, × 3 | 3.2 of 5.4 (60 %) | 5.9 of 19; bearing ×4.4 | ask |
| Spare | RHU-14L-52-100 with brake | fits any wrist place | | ask |

- **J4's real load is ten times what the README's table shows** (3.2 against 0.3 N·m). That table
  is for the arm stretched out; J4 works hardest with the wrist bent square. It still fits.
- **Smaller joints do not fit.** A PHU17 at the shoulder would hold at 97 % of its rating. At the
  base it would carry the load, but the arm would give a third more sideways.
- **Bigger joints are not worth it.** PHU25 at base and shoulder raises the slowest vibration
  from 15.1 to 15.7 Hz and adds about 0.9 kg each.

**Added to the message to EYOU** ([`eyou-order-message.md`](../Hardware/eyou-order-message.md), 11 to 14):
is the turn count kept with the power off; does STO cut the motor in hardware or through firmware;
the screw grade, torque and thread material; how to release a brake by hand.

## 3. Strength and stiffness

**Strength: pass.** Each part at its joints' own limits, against yield:

| Part | Margin | |
|---|---|---|
| Wrist bracket 1 | ×2.2 | the weakest. The hand formula said ×3.8: it missed the cable slot's corner |
| Shoulder bracket | ×3.8 | |
| Forearm | ×5.2 | |
| Upper arm | ×6.1 | |
| Wrist bracket 2 | ×7.3 | |

One caution on **screws**. At friction 0.10 (oily faces) instead of 0.15, the base joint's output
screws would slip at ×0.87 of a crash load, but still hold ×1.56 of the joint's own peak. So the
faces are degreased at assembly.

**Stiffness is the real limit.** A 10 N push sideways at the tool, arm stretched, moves it 0.66 mm.
Almost half of that is the upper arm's plate.

![Three upper arms](007/upper-arm-options.png)

| Whole arm | Sideways, stretched | Sideways, working pose | Slowest vibration, 2 kg, stretched / working | Arm mass |
|---|---|---|---|---|
| As drawn | 0.66 mm | 0.26 mm | 9 / 15 Hz | — |
| Upper arm 20 mm | 0.49 | 0.22 | 11 / 16 Hz | + 0.4 kg |
| **Upper arm 25 mm** | **0.43** | **0.20** | **12 / 17 Hz** | **+ 0.8 kg** |
| Upper arm and forearm as trays with lids | 0.38 | 0.17 | 12 / 18 Hz | about the same |

**Recommended: the 25 mm plate.** It gets most of the tray's gain with the simplest part in the
arm, and its extra weight sits near the shoulder, which goes from 59 to about 61 % of its rating.
The tray is lighter, but it needs deep pocketing and its lid must carry load: without the lid the
arm is softer than today in the working pose.

After that, the softest things left are J1's gear and wrist bracket 1.

**What this means for printing:**
- **The arm shakes slowly.** Even with a light hotend it is near 23 Hz, well below a good
  printer *(memory)*. So printing means gentle acceleration and input shaping, as on Klipper.
- **Heat moves the tool more than the target allows.** The two bars are 530 mm of aluminium. Warmed
  by 20 °C, they grow **0.25 mm**, and no joint encoder sees it. The joints' housings may run up to
  60 °C above the room. So: warm up first, then touch a fixed reference pin on the base plate
  before each print.

## 4. Making and cost

**No machining price here:** nobody has quoted. What drives it is below. The STEP files can be
quoted free once the changes are drawn; uploading them is the owner's step.

| Part | Raw block → part | What to fix |
|---|---|---|
| Forearm | 3.12 → 0.61 kg, 80 % chips | **make it two flat pieces.** Its nine sharp inside edges go away with it (the two small triangles are dropped; the load check never counted them) |
| Shoulder bracket | 2.63 → 0.38 kg, 85 % chips | round the inside corners (at least 3 mm), or two plates and pins, like the forearm |
| Wrist bracket 2 | 1.19 → 0.28 kg, 76 % chips | five sharp inside edges 56 to 69 mm long: round them, at least 3 mm; J6 is round, so the corners are free |
| Wrist bracket 1 | 0.96 → 0.12 kg, 88 % chips | two short sharp edges; a 10 mm leg on J4 for stiffness |
| Upper arm, 25 mm | 2.8 → 2.0 kg | the easiest of all: a plate, two bores, holes |
| Base plate, top, posts, tool flange | little waste | nothing sharp |

- **One piece or two?** For the forearm, two: the geometry decides it. The upper arm is one.
  Both are then flat plates made the same way, as the owner wants.
- **Only these need tight tolerances:** the pockets that centre a joint (Ø90, Ø80, Ø52), the rims
  that centre on an output (Ø70, Ø60), the Ø2 pin holes, and how square and parallel those faces are
  to each other. Everything else can take the shop's normal tolerance.
- **Anodising** adds a few hundredths on a bore *(memory)*: the drawing must say that sizes are
  after anodising, or that the seats are masked. *Since 2026-12-23 the metal stays as machined, so
  this does not arise: [`018`](018-tolerances.md) §6.*

## 5. Assembly, joint travel and the slip ring

**Assembly.** The order in [`004`](004-wrist-parts.md) and [`006`](006-upper-arm-shoulder-base.md)
does **not** work as drawn: four of the fourteen screws into the base joint cannot be fitted
(found on 2026-12-22, after this review; see [`008`](008-redraw-and-covers.md)). Also missing:
- **About 150 small screws**, each needing a set torque (M2.5 about 1.2, M3 about 2.2 N·m, until
  EYOU's table replaces it). Put a torque screwdriver on the parts list, and mark each head with paint
  once it is tight.
- **The arm weighs over 12 kg with its base.** Lift it by the base, never by a joint's output.
- **Zero marks** (§1): a pin through both sides of a joint at zero finds the zero in a minute,
  without measuring.

**Joint travel.** What the simulation shows against what the description says:

| Joint | Limit before | What stops it | Used by our jobs | Settled in the redraw |
|---|---|---|---|---|
| J1 | ±180° | nothing | −24 to 63° | ±155°, hard stop at ±160° |
| J2 | −180 to 90° | **the upper arm meets the base's corner at +15°** | −96 to −20° | −180 to +3°, hard stops at −185 and +5° |
| J3 | ±165° | **the wrist meets the shoulder, from ±151° in the worst wrist poses** | −152 to −38° | ±155°, hard stop at ±158°, and the collision check for the rest |
| J4 | ±180° | nothing | −116 to 28° | ±170° |
| J5 | ±110° | the bracket, at ±116° | −97 to 108° | keep |
| J6 | ±180° | nothing | −114 to 124° | ±170° |

**Why not ±180°?** The cable is not the reason: half a turn needs under 1 mm of extra length.
**The encoder is.** The output encoder only knows the angle within one turn. A joint switched off at
+181° wakes up reading −179°, and may then wind the cable a whole turn further. The motor's encoder
cannot tell either, because the gear ratio is a whole number. More travel is possible if EYOU's turn
count survives a power cut (question 11).

**Slip ring: none for now.** No job uses more than about ±125° on any joint that could spin.

| Where | What it would give | What it costs | Verdict |
|---|---|---|---|
| **J1** | stations all round the arm, without unwinding (a full turn back takes about 3 s) | 48 V, both CAN buses and STO on sliding contacts, where one bounce can trip the stop. **No hard stop is possible any more.** It wears | not now. The hole in §1 keeps the place: a 22 mm capsule with 12 circuits of 2 A is about 27 mm long and fits under J1 |
| **J4** | nothing any job needs | everything of the wrist through an 8 mm bore | no |
| **J6** | a tool that spins without end: driving screws, stirring | only the tool's own few wires. A hotend's filament cannot pass it | the one worth having, **as part of that tool** |

## 6. Safety

**This is not an arm to work beside.** It is geared 100 to 1: it does not give when it hits.

| Hit at 75°/s (the big joints' limit), stretched, 2 kg | Force | Limit | Safe below |
|---|---|---|---|
| A hand caught against the bench | 630 N | 140 N | 0.18 m/s |
| A head | 520 N | 130 N | 0.20 m/s |

Limits are those of ISO/TS 15066 as quoted in research papers. **Lowering the torque limit does not
solve it:** near the shoulder, the arm's own weight alone presses with about 200 N.

![The bench from above](007/bench-plan.png)

**Rules for running it**
- Nobody inside 1.2 m while it moves at speed. With anyone nearer: 0.15 m/s, and never a hand between
  the arm and the bench.
- First runs with a hold-to-run button: let go, and it stops.
- After any stop it stays still until someone resets it on purpose.
- **Know how to free a trapped hand.** With the power off, the brakes keep the arm pressed on it.
  This must be written down and tried before the first run (question 14).
- **The elbow is a pair of scissors:** the forearm passes the upper arm 1.5 to 3.5 mm away.
- **Joint housings can get hot enough to burn** (up to 60 °C above the room).

**What happens when things fail**

| Event | What the arm does | What to build |
|---|---|---|
| Motors cut at once (plain STO) | falls until the brakes bite, 0.15 s later: **64 mm** stretched and standing still, up to 110 mm if it was moving down, 34 mm in a working pose (gear friction, unknown, will reduce it) | do not use a plain cut as the normal stop |
| **Emergency stop, as proposed** | brakes under power in under 0.2 s, within about 65 mm even at the big joints' speed limit | the button tells the controller to stop; a timer relay cuts STO, then the 48 V, half a second later whatever the software does |
| 48 V lost | as the plain cut. **J1 without a brake coasts on** | brakes on all six |
| Gripper loses power | drops the cup | a gripper that holds without power (spring or worm gear) |
| Braking energy | lowering the arm pushes up to about 85 W back into the supply | the clamp goes on the arm's side of the 48 V relay, or it is cut off just when it is needed |
| Controller hangs | joints stop on a lost heartbeat | set it up, and test it by pulling the plug |

- **Do not trust STO alone.** EYOU's STO has a setting that switches it off. The
  communication manual says it ships switched on; EYOU's own device file says off. So firmware has a hand in it *(inferred)*. The 48 V relay is the
  stop that does not depend on it. The controller refuses to start if STO is switched off.
- **Powder and hotend never share the bench.** Smokeless powder must be kept from heat, sparks and
  flame, and these joints are not built for explosive surroundings. The arm should refuse to heat
  a hotend while the trickler is set up. Keep little powder out, sweep up spills, earth the arm and the
  trickler together, and mount the braking resistor, which gets hot, away from both.

## 7. Wiring

*Worked out since in [`010`](010-electrical-and-tool-interface.md), whose figures replace these.*

How full each bore gets with 48 V, CAN, STO and the tool's wires (wire sizes are typical ones).
Above about 40 % a bundle no longer twists freely *(memory)*.

| Bore | Without a USB cable | With one |
|---|---|---|
| J1, J2 (13 mm) | 25 % | 30 % |
| J3 (10.8 mm) | 26 % | 34 % |
| J4, J5 (8 mm) | **40 %** | **54 %, too full** |

- **Feed the tool from the wrist's own 48 V**, with a small 24 V converter at the tool, instead of a
  separate 24 V pair. The wrist bores drop to 31 %. EYOU's last power lead already comes out at the
  tool flange.
- **The wrist camera's USB cable runs outside**, in a loose loop from the forearm to bracket 2.
- **Fuse the 48 V twice:** the main feed, and the wrist (about 5 A). The wrist leads are thin
  (22 AWG).
- **Earth:** a strap across each joint, to one point on the base. Without it the arm's parts float,
  which is bad for CAN and for powder.
- **Close the 48 V relay through a resistor first**, so that six empty drives do not weld it.
- Wires are fixed on both sides of each bore, with a little slack between, never inside it.
- CAN: J1 to J3 on one bus, J4 to J6 on the other, 120 Ω at both ends of each.

## 8. Sensors and cameras

**An IMU per joint: no.** The joints' own encoders step in 2.5 arcseconds. A small accelerometer
knows its tilt to 0.1 to 0.5° *(memory)*, over a hundred times coarser. **Three in total are useful:**

| Where | What for | Cost |
|---|---|---|
| **Tool** | measuring vibration for input shaping; feeling a knock | none: the CAN tool boards from the Voron world have one built in |
| **Forearm** | checks the encoders against gravity at every start: a wrong zero or a slipped joint shows | one small board on the tool's CAN bus |
| **Base plate** | feels the wooden bench rock | one USB board, no wires through the arm |

They cannot check J1: gravity does not change when the base turns. The camera does that.

**Cameras.** The arm was drawn from eleven places in 120 working poses each, tool pointing down.
Share of poses in which each thing can be seen:

| Camera | Forearm | Wrist | Tool | Work area | Base |
|---|---|---|---|---|---|
| On the base plate, looking out | 59 % | 96 % | 94 % | **0 %** | 0 % |
| Straight above | 100 % | 0 % | 0 % | 100 % | 54 % |
| Behind, on a mast | 48 % | 28 % | 98 % | 100 % | 100 % |
| **Front corner, on the upper arm's side, 0.8 m up** | **100 %** | **100 %** | **100 %** | **100 %** | **100 %** |

- **The base is the wrong place** for the camera that watches the arm: the bench is edge-on and the
  arm hides its own work. Put it on a mast at the front corner, out of the arm's reach (see the bench
  plan).
- **Printed square markers** go on the forearm, on the base plate and beside the work area. The
  base's marker lets the camera find its own place again if the mast is knocked.
- **What it can do:** at that distance a 1080p camera sees about 0.7 mm per pixel. It can check that the
  arm is where it says, to a few millimetres, before a run starts, and that nobody is inside the
  line. **It is not a safety device:** in 0.1 s of delay the tool moves 130 mm.
- **The wrist camera goes on bracket 2**, not on the tool flange. It then does not turn with J6, and
  its cable crosses one joint less.
- **For contact work later:** a force sensor between flange and tool. Nothing above replaces it.

## 9. Looks

![The arm with a 25 mm upper arm and printed covers](007/look.png)

A sketch, not a design: the cable and J4 are under printed covers.
- **One rule for all parts:** plates in one plain finish, joints black as EYOU makes them, one
  accent colour, only on printed covers.
- **The covers do the work:** they hide the cable and J4, and keep fingers and dust out. They cost
  filament, not machining. Leave gaps for air: the plates cool the joints.
- **The same small bevel on every edge** makes the parts look like one family, and stops them cutting
  hands.
- **Round the base's top plate.** Its corner is also what the upper arm hits.

## 10. What this review does not know

- **The bearings' tilt stiffness** is taken from another maker's size class. It is 4 to 6 % of the
  result, so an error changes little.
- **Bolted faces are taken as perfectly rigid**, and the wooden bench is left out. The real arm will be
  softer. Only a push with a scale and a dial gauge on the built arm tells how much.
- **Brake holding torque and gear friction:** unknown. The falls in §6 assume no friction.
- **The tray and the 25 mm plate were tested as plain shapes**, without screw holes.
- **Camera and wire figures** use typical parts, not chosen ones.

## Sources

- Contact limits: [arXiv 2311.13814](https://arxiv.org/pdf/2311.13814), which quotes ISO/TS 15066;
  [Frontiers 2021](https://www.frontiersin.org/articles/10.3389/frobt.2021.667818/full) calls most of
  those limits preliminary. The standard itself was not read.
- Slip ring: [SparkFun, 12 wires, 2 A, 22 × 26.5 mm](https://sparkfun.com/products/13065).
- Tool board with accelerometer: [BIGTREETECH EBB36](https://bttwiki.com/EBB%2036%20CAN.html).
- Powder: [Alliant Powder's guidelines](https://alliantpowder.com/getting_started/safety/general_guidelines.aspx).
- Joints: EYOU's sheets and manuals, as transcribed in `Hardware/` and in OpenAutoTurret.
