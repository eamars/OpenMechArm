# 009: Decisions, approach, and the check that closes each step

- Status: **reviewed six times on 2026-12-22; the changes are in this text (see the end).** Steps 1 to 6 are done, but for the bench tests of
  steps 3, 4 and 5a. **The studies of step 9 are parked by the owner since 2026-12-23;** what is done and what is
  left is written there. Step 7, the printed build, is put off by the owner.
- **Closes when** step 8 is done. Electrical and looks then get their own records.
- **Order (owner, 2026-12-23):** the arm's look is brought to "ok" before the metal is refined further, because it could change the metal
  ([`019`](019-looks.md)). Until then nothing more is drawn in metal. Before that day the order was machined parts, electrical, looks last.
- **A step is closed by its check, not by a statement that it is done.** Four screws that cannot be
  fitted got through two designs and a review, because nobody had tested the claim "the assembly
  order works".

## Decisions (owner, 2026-12-22)

This is still research, so **nothing here is nailed down**. Each line is a working assumption, and evidence can overturn it.

| Subject | Decision |
|---|---|
| Machining cost | **Estimated here, from the guides JLCPCB and PCBWay publish.** The shops are not used as a test instrument. The exact price does not matter; what matters is machine time, clamping the part again, and features that add much of either |
| Budget | in **tiers of machining complexity**, not money |
| Machining | 3-axis, from one side. Changing tools (drills, chamfers) is fine. A second side needs a written reason |
| Camera on the toolhead | for a vision-language model or other reasoning. The owner asks whether it also serves training; answered in [`010`](010-electrical-and-tool-interface.md) §5 |
| Slip ring | wanted for a tidy cable and a more versatile arm. **Reserve the room and keep the option**; Claude selects it |
| Tools | the gripper first. **The hotend is in the model too, as a proof**, with its cooling fan |
| Power | expected to be a problem. Worked out in [`010`](010-electrical-and-tool-interface.md) §1 and §2 |
| Mock-ups | every item, in the CAD and in the simulation, before metal is settled |
| Joint maker and order | **EYOU is the working choice, not settled.** Compared with other makers on 2026-12-22, on published figures, none does better for this arm ([`joint-comparison`](../Hardware/joint-comparison.md)). Its §5 lists the answers from EYOU that would change that; Leadshine HJ2 and TI5 are the fallbacks. Another maker would mean new screw patterns and centring steps on every bracket, and a longer wrist. No order before the modelling is done. Accuracy may be relaxed |
| Metal order | while the joints travel ([`PROPOSAL.md`](../PROPOSAL.md)), once step 8 has passed and the joint maker has confirmed its drawings |
| Review | a reviewer agent checks the work before it continues |

## How machining is judged

One script, `CAD/machining.py`, reads each STEP file. It counts the sides the part must be clamped on, compares each inside
corner with its depth, finds square corners no cutter leaves and metal under 0.8 mm between holes, and checks that a cutter or a
standard drill reaches every face with its holder clear of the part. Then it cuts each part out of its block with four end mills as long as JLC's,
and fails if metal stays where it must not. It does **not** look at other thin walls or the number of tools. So its count is the least a shop needs, not a quote.

| Tier | Meaning | Inside corner radius | Allowed |
|---|---|---|---|
| **A** | one side, easy depths | at least depth ÷ 3 (PCBWay) | the aim |
| **B** | two sides, or one deep feature | at least depth ÷ 10 + 0.5 mm (JLC) | with a written reason |
| **C** | three sides | the same | with a written reason that says what the third side buys |
| **D** | more, or past JLC's limit, or a place no cutter reaches or leaves square | | none |

**Clampings are also added up for the whole arm**, so that cutting one part into two cannot hide any: **28 before, 18 now**, the lid and
the small stop key included. It was 15 for a day: the review of 2026-12-23 ([`012`](012-dfm-review.md)) gave three brackets a third clamping back. On nine flat parts one or both outside faces stay as the plate was supplied; the drawing has to say so. The script lists them and counts every other face
([`011`](011-machining-balance.md)).

| | Base plate, lid, tool flange | Base top | Forearm end wall | Upper arm | Wrist bracket 1 | Wrist bracket 2 | Forearm | Shoulder bracket |
|---|---|---|---|---|---|---|---|---|
| Before | 1 each | 6 | 2 | 2 | 3 | 5 | 3 | 4, and four holes nothing reached |
| **Now** | 1 each | **1** | **1** | **1**, and 1 for the key | **3** | **3** | **2** | **3** |

**Three brackets are in C,** allowed for now by the owner on 2026-12-23, who will weigh each again before the metal is ordered (step 8).
What the third side buys on each is in [`012`](012-dfm-review.md) §2. What the second side buys on the two that could be asked about:

- **Shoulder bracket: the underside.** The rim that centres it on the base joint, the lug of the base's hard stop, the wires' slot and the foot's screws.
- **Forearm: the end.** Eight drilled holes for the end wall. Drawn without them, with the wall screwed onto the forearm's
  long edges, a sideways push moved the tool 0.18 mm instead of 0.16 (tried on the drawing before). That is over the limit of 0.165.

## The steps

### 1. One list, one check command: done 2026-12-22

A list of every item: our parts, joints, screws, pins, sleeves, plugs, wires, boards, supplies, controller, cameras and their
mast, slip ring, tools with extruder and filament path. One command runs every check: overlaps, a key at every screw, a cutter
at every hole, the tiers, strength, every joint's travel, stops, finger gaps, the simulator's shapes against the drawn parts, the jobs.
The wiring has its own check since step 4, the order of assembly since step 6.

The list is [`arm/items.toml`](../arm/items.toml); the command is `python check.py`. **All 19 checks pass**, in about a minute; three when a
part was redrawn.

- [x] The command names every item missing from the CAD or the simulator.
- [x] On the old parts it found the faults listed in [`008`](008-redraw-and-covers.md) and gave the "before" row above.
- [x] A test tray with bevelled rims counts as one side.

### 2. Block or plates, for the shoulder and wrist brackets: done 2026-12-22, one piece for all three

Chosen on trial shapes, before the wires, slots and sensor holes of the next steps land on these parts.

| Shoulder bracket | Before | **One piece, two ribs** | Two pieces, six M5 |
|---|---|---|---|
| Clampings | 4 | **3** | at least 3 |
| Screws a key reaches | 4 of the 14 in the foot blocked | **all** | all |
| Metal, weakest place | ×2.7 | **×5.7** | ×8.0 |
| Weight | 0.42 kg | **0.43 kg** | 0.59 kg |

- **Why one piece:** as strong as needed and 160 g lighter, with no extra joint. Two pieces would only add two screws onto J1.
- **Correction:** this step first said two clampings for the bracket and 18 for the arm. That was wrong. The counter did not know
  how long a drill is, and the trial shape had lost its centring rim. Step 5a has the true numbers.
- **Wrist brackets: one piece, two clampings each.** Plates would need at least three, and two M4 in a 12 mm edge hold only ×1.3.

- [x] Each version compared on clampings for the whole arm, strength, stiffness, and a key at every screw in assembly order.
      Wrist plates by count and hand sum only, as they already lose there.
- [x] Stiffness counts bolted parts as joined only at pads round the screws, not grown together.

### 5a. Redraw the metal: done 2026-12-22, before steps 3 and 4

The new shapes are in the real parts, the Fusion assembly and the simulation, so that steps 3 and 4 fit their items to parts
that exist.

![The shoulder bracket from above, from below, and the base's hard stop](009/shoulder-bracket.png)

*The bracket as it was then. It has been redrawn since, with two clampings instead of three: [`011`](011-machining-balance.md) §8.*

**Found while redrawing: the old centring rims centred nothing.** EYOU grinds a seat on each big joint's output and marks it
"locate here". It starts 4.4 mm behind the output's face on the base and shoulder joints and 3.4 mm on the elbow; in front of it is a cap,
0.5 mm smaller. Our rims were 2 mm deep, so they ended on the cap with 0.25 mm of play. All three rims now reach over the seat:
7.5 mm deep on base and shoulder, 6.5 mm on the elbow. The reviewer confirmed it on EYOU's own models, and a check now watches it.

| What | Result |
|---|---|
| Metal at each joint's own limit, weakest place (wrist bracket 1), after step 6 | ×2.9 |
| Metal under a stop's hit, weakest place (shoulder bracket's lug) | ×4.9, and ×2.6 at its sharpest corner |
| Bolted joints and stops, by hand sums | ×1.3 or more |
| 10 N sideways at the tool, at work, after step 6 | 0.163 mm |
| Weight of the arm without its base | 9.14 kg, as before; 9.82 kg with everything of step 3 on it |
| Pieces, screws, keys | nothing overlaps, and a key reaches each of the 194 screws |

**Hard stops: sized for a runaway.** That is when a stop is needed: a wrong zero, or a drive that keeps pushing. The first version was
sized with the motor already off, and would have failed. Two things changed:

- **The drives get limits of their own**: 75°/s for the three big joints, and 25, 55 and 25 N·m. No job turns them faster than 37°/s,
  and the hardest move needs 21, 47 and 21 N·m. The wrist joints keep 120°/s.
- **Softer rings, and a bigger one at the shoulder.** Each is on a Ø8 pin, pressed into its hole, and a flat face runs into it. (First Ø10; step 5b
  says why.)

| | Limit in software | Ring first touched | After a runaway hits it | Ring squeezed | Gear, of its limit | Joint's own bearing, of its limit |
|---|---|---|---|---|---|---|
| J1 base turn | ±155°, was ±165° | ±159.6° | ±164.3° | 48 % | 43 % | 82 % |
| J2 shoulder | −180 to **+3°**, was +5° | −185.9 and +5.9° | −192.6 and +12.6° | 59 % | 37 % | 80 % |
| J3 elbow | ±155° | ±157.9° | ±160.7° | 53 % | 90 % | 65 % |

- Each figure is the worst with the motor pushing, gravity helping, 2 kg, and rubber from 30 % softer to 30 % harder than assumed.
- **Why the base gives up 10° each way and the shoulder 2°:** room for rings this thick. The jobs use −24 to +63° and −96 to −20°.
- **How stiff the rubber is, is assumed** from typical figures. One ring squeezed in a vice on a scale checks the slow figure. The shoulder's
  first: it has only 1 mm of room to bulge, so it will be stiffer than the sum has it, and 1.7 times is all its joint's bearing takes. In a fast
  hit rubber is stiffer: with twice the assumed stiffness the gears still hold (91 % at most), but the base's and shoulder's bearings
  see up to 1.1 times EYOU's limit. That limit is for steady loads; whether it holds for one knock is asked in the order message.
- The elbow's ring is open in front, so it is glued to its pin. The other two are held in by the parts.
- **All this only holds once the limits are set in the drives.** The controller has to read them back before it lets a joint move, and refuse
  otherwise. Neither exists yet; it is a check in [`010`](010-electrical-and-tool-interface.md).

- [x] No part in D. B and C have their written reasons, which the check prints.
- [x] Stress simulation: metal at least 2 times as strong as needed. Hand sums for bolted joints and stops: at least 1.3 times.
- [x] Sideways give at work no worse than 0.165 mm.
- [x] Every joint reaches its limit, then its stop, before anything else touches. Tested on the drawn parts with covers, screw heads, plugs
      and the wires. What turning does to a wire is step 4.
- [x] The shoulder's two rings fit on their pins (step 5b).
- [x] Every part is centred on the ground seats of the joints it touches, measured on the drawn parts.
- [x] Every part file is the one its script exported, from today's sizes.
- [x] The simulator has the drawn parts themselves, taken from their STEP files: same weight and balance, and what it tests for touching follows them within 2.5 mm.
- [ ] One ring squeezed on the bench, against the assumed figures.

### 3. Mock-ups of everything bought: done 2026-12-22, but for one bench test

Which parts, and why, is in [`010`](010-electrical-and-tool-interface.md).

![The arm with everything on it, covers off: from both sides, with the gripper, with the hotend](009/mock-ups.png)

Everything bought, from plugs to supplies, is described once in [`arm/bought.toml`](../arm/bought.toml): size, weight, place. The
checks, the simulation and Fusion all read it. The grey rods in the picture are EYOU's own loose power leads, as its model draws them; they
are hidden in Fusion since, and drawn where they really run.

**What the mock-ups found**

| Found | Now |
|---|---|
| **The shoulder's two stop rings do not fit:** each sits on a screw head that is already in, by 2.3 mm. Step 5a's check had left the rings out | thinner pins and rings, a little further out (step 5b) |
| At full bend J5 leaves only 5 mm for the wires that cross wrist bracket 1 | they lie flat there, and the wider hole of step 5b leaves them 9.8 mm at the bore's mouth |
| The second power socket on J1, J2 and J3 has bare pins with 48 V on them | an empty plug covers it |
| J6's unused power lead comes out in the middle of the tool | asked for without it |
| No key reached two of the hotend's three hand screws | hotend 8 mm further out, one screw moved round by 20° |
| The hotend's air duct touched the plate when the nozzle leans | shorter |
| The wired camera rubbed on wrist bracket 2, and had no real mount | 5 mm further out, on a 4 mm plate behind it |
| Clamps hung in the air, or stood where no screw or key goes | moved onto metal |

**What it weighs:** 0.67 kg on the arm that the model had not carried before. The shoulder now holds 65 % of its rating instead of 61. The stops,
stiffness and drive limits of step 5a still hold.

- [x] The command of step 1 names no missing item: 50 of 50 are in the CAD and in the simulation.
- [x] EYOU's plugs first. Their places are measured on EYOU's models, their sizes from the makers' sheets: XT30 for power, JST GH for CAN and the
      safety line. All 30 come straight out with their neighbours in, and their wires have room to turn with the covers on.
- [x] Slip ring: 22 mm wide and 55 long fits, with its holder in the base plate. It hangs 39 mm below the bench top, so the bench needs a hole. The base's
      stop pin can be taken out later, for endless turning. **What turns its inner half:** the base joint's bore tube turns with the output, as
      EYOU's drawing suggests (asked in the order message).
- [x] Cameras: the wrist camera sees between the gripper's fingers and beside the nozzle, with nothing in the way.
- [ ] On the bench: a sharp picture at the working distance, and no dropouts beside a running 3D printer.
- [x] Motion sensors: three are placed: on the base, on the forearm's board, at the tool. Upper arm and forearm have
      threads for one more each. The two wrist brackets have none: the bores of J4 and J5 are full, so no wire could reach it.
- [x] Gripper, hotend with both fans, converter, the camera's 5 V: in place. What is hot keeps its distance from everything but its own mount.
- [x] A "fits" is only claimed against the drawn parts. In Fusion also against EYOU's real models: nothing touches their metal.
- [x] Pouring and printing pass in the simulation, each with its own tool at true size and weight. Leaning prints need the wrist camera off.

**Assembly:** J4's plugs go in before the forearm's board; behind it they have 11 mm. The board needs notches for the converter's four screw heads.

### 4. Power and wiring, end to end

**On paper done 2026-12-22; the bench tests are open.** Every wire is in one list, [`arm/wiring.toml`](../arm/wiring.toml); `python arm/wiring.py` checks it. How
it is built, and why, is in [`010`](010-electrical-and-tool-interface.md).

![The wires in red, what holds them and the terminals in yellow, plugs in orange; lid and covers off](009/wiring.png)

**What working it through found**

| Found | Now |
|---|---|
| **The bundles were drawn with bends of 4 to 6 mm**, tighter than they are thick, at the shoulder and all through the wrist | new routes: straight through each bore, bent only just outside, held on both sides |
| **EYOU's wrist leads cannot be threaded:** their plugs are 11.6 mm across, our holes 8.5 | three holes opened to 12 mm (step 5b) |
| **No return was tied to earth**, so 48 V on the metal would have gone unnoticed | one tie at the supply box, one at the forearm board |
| **Braking could have switched the supply off for good:** it may shut down above 55.2 V | a diode behind the supply, and a braking module on the arm's side |
| Common Teflon wire has strands too coarse to be twisted often, in the thick sizes | the thick wires are soft silicone with 0.08 mm strands; the thin ones stay Teflon |
| At the tool flange the wires would have lain across two of J6's screw heads | they leave between two heads, under a steel clip |
| The T's did not pass the bores they had to go through | lever terminals, fitted on the arm; each big joint now comes off by itself |
| The shoulder cover's opening ended where the bundle turns up | 12 mm longer, redrawn |

- [x] Every wire and plug is rated above the fuse in front of it. A slip ring has to have three circuits of 15 A and twelve small ones.
- [x] Every plug goes in and out with its neighbours in place.
- [x] Through each joint's full travel nothing touches, and the wires wind up by less than their slack. The worst, J6, should last about 7,000 full swings
      *(hand sum, good to a factor of ten at best)*.
- [x] Every bore at most 45 % full, instead of the 40 % first asked here: that rule is for long pipes with bends.
- [x] No wire lies within 0.6 mm of a sharp edge of the metal; a check watches it since step 5b.
- [x] Every link has an earth lug on bare metal, and the wire takes a full short until the supply shuts down.
- [ ] The bench tests of [`010`](010-electrical-and-tool-interface.md) are passed: twist, CAN without a screen, one wire pulled at a time.

### 5b. Finish the metal: done 2026-12-22

- **Every hole for something bolted on is in one list**, [`CAD/mounts.py`](../CAD/mounts.py). The parts are drawn from it and checked against it: the hole
  is there, deep enough, with metal round it; tap, screw and key get to it; the thing it is for covers it; the screw's end meets nothing.
  And nothing stands on the metal without saying what holds it.
- **The tool flange has its final shape:** three ears for the hand screws, one for the camera, one for the plug, two slots for wires. Still one clamping.

| Found | Now |
|---|---|
| Sinking the two screw heads under the shoulder's stop rings would have cost a fourth clamping | thinner stop pins, Ø8 instead of Ø10, and rings of Ø28 instead of Ø30, a little further out. Nothing is sunk, and the stops got gentler |
| The camera cut into the ear that holds it | moved and turned, so that its lower edge runs along the ear. The nozzle can now lean 16° towards it instead of 12° (wired one 13° instead of 8°) |
| Wires lay on sharp edges where screw recesses, pins and slots meet | bevelled or cut away |
| The tool plate's three lobes were missing in the mock-up. With them, one touched the hot plate in a leaning print | the hotend sits 3 mm further out |

- [x] The holes, slots and edges that steps 3 and 4 ask for are there.
- [x] The shoulder's stop rings fit.
- [x] The command of step 1 passes completely: 19 of 19, with 17 clampings as before.

### 6. A second look

- [x] A reviewer agent goes through the parts, the list and the results. Each finding is fixed or answered in writing: "What the sixth review
      changed", below.

### 7. Print it and build it

Printed parts, printed dummy joints, real screws, plugs and wires.

- **First, a print set of the parts.** The drawn files are for metal: threads at the metal drill's size, seats and pins size on size. Printed, nothing
  would slide together, and it would look like a design fault. One switch in the drawing scripts gives the print's own holes and play.
- **The order is written once**, with the wires in it: [`arm/order.toml`](../arm/order.toml), or `python CAD/order.py`.
- **The dummy joints are parts to design**, one for each of the three sizes. They have to turn, with the real bore, the screw threads
  as inserts, and the plugs in their true places. A solid copy of EYOU's model would show none of the cable's troubles.
- **Two parts are too big for the printer:** the upper arm (396 mm) and the base plate (300 × 300 mm). The upper arm is printed in two
  halves, joined between the joints. The base plate is not printed: a 12 mm board, drilled through a printed template.
- **The dummies turn by hand but stay where they are left,** as a real joint stays under its brake ([`013`](013-assembly-review.md) §7).
- [ ] It goes together in the written order with ordinary keys.
- [ ] Every joint turned by hand from stop to stop with all wires in place: none pulled, pinched or rubbed.

### 8. Shop drawings, then the metal order

A STEP file has no tolerances. Without a drawing the shop makes everything to its general class. This step starts only when the
joint maker is chosen, since every fit comes from the joint's own drawing.

- [ ] Each face that seats or centres a joint, and each pin hole, has its fit, worked out from the joint maker's drawings. Everything else gets the general class.
- [ ] On the drawings: a true press fit for the stop pins and the key's dowels; which faces stay as supplied; 6061-T651; the two bars dimensioned from their inner
      face; M3 in the base plate 7 mm deep and no deeper; a cutting tap for the M3 in the shoulder bracket's rear edge, where 1 mm of metal is
      left; the wires' slot edges broken by hand; under each joint one bare spot for a toothed washer, and one under each earth lug.
- [ ] On the drawings as well: the notes of [`012`](012-dfm-review.md) §5, on flat seats, burrs, edges and corners, fits and the order of some cuts.
- [ ] The owner has weighed the three third clampings again and kept or dropped each: [`012`](012-dfm-review.md) §1 has what each costs, buys, and what going without it takes.
- [ ] The joint maker has answered whether an output may sit on a flat face without a rim (question 18 of [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md)).
      If not, [`012`](012-dfm-review.md) §4 has what to do.
- [ ] On the drawings as well: the marks of [`013`](013-assembly-review.md) §7, for the top plate's front and each joint's socket side. The two centring plugs are drawn and ordered with the parts.
- [x] Finish chosen: none. The metal stays as machined (owner, 2026-12-23), so no seat, thread or earth spot needs covering:
      [`018`](018-tolerances.md) §6 has what that costs.
- [ ] On the drawings as well: the list of [`018`](018-tolerances.md) §3, which says what must be asked for and what stays in the general class.
- [ ] The rules learnt here for one-sided, 3-axis parts written up as a skill, as the proposal promised.
- [ ] A reviewer agent checks every drawing against the STEP file and against the joint's drawing.

**Later:** electrical (circuit, two-step emergency stop, fuses, earth, first joint on the bench).

**The real arm is not put together before a joint runs on the bench:** real joints turn only under power and each needs its own address, so the
build's first step is every joint on the bench with the controller ([`013`](013-assembly-review.md) §1, [`arm/order.toml`](../arm/order.toml)).

- [x] The owner answered the two questions of [`015`](015-covers-cameras-boards.md): four cameras on the arm with spare seats, and the
      boards with a size budget each; and asked for socket heads on every metal joint. Drawn: the lid's own screws and the covers'
      own threads, the cover over J5 and the base's panels, camera seats with mock-up cameras, board mounts and budgets; the wire
      list and [`010`](010-electrical-and-tool-interface.md) follow, and `python check.py` passes. 015 is closed.
- [ ] What 015 left, each by itself:
  - **A camera chosen, and its mounts drawn as parts:** its printed head, the two posts, the yoke in metal.
    Done when `python CAD/fasteners.py` prints "first value" beside none of their screws.
  - **The cameras' cables drawn:** from the strap on the shoulder bracket to the two on the shoulder, along the base plate to the
    low ones. Done when `python CAD/room.py` passes with them in [`arm/bought.toml`](../arm/bought.toml).
  - **Every friction plug held:** a holder or a clamp within 30 mm of each joint's power plug and of the tool plug, and that rule
    in `CAD/room.py`. Done when the rule passes.
  - **Each board laid out inside its budget** (the owner's work; 015 §5). Done, board by board, when its outline from the board's
    own design takes the block's place in `arm/bought.toml` and the checks pass. With the layouts come the lights' places, the thin
    spots in the covers, the supply board's own cover, and the short leads from each board to its temperature points and lights,
    which then go into [`arm/wiring.toml`](../arm/wiring.toml).
- [ ] With the first joint on the bench, measure what [`014`](014-printing-loads-and-accuracy.md) took from the maker: how far the output is off
      after it turns back, how stiff the gear is, and that the drive holds position on the output encoder. Put the figures in and run
      `python sim/apps/benchy.py` again. That closes 014.

### 9. Studies before anything is made (owner, 2026-12-23): parked the same day

The owner put the printed build of step 7 off and asked first for what can go wrong, for heat, for tolerances and for looks.
Each study ends in proposals. A fifth study, 020, came out of the third. Nothing of them is drawn yet.

**Parked by the owner on 2026-12-23, with nothing half done.** They are taken up again when the owner says so, one at a time.

- **Done:** 016, 017, 018 and 019. What they decided is in the records and in the list below.
- **Waits for one decision:** 020. Its sums are done; the owner takes or drops the ball plate and the stick.
- **Not started:** the three subjects under "Not looked at yet".
- **The design as it stands:** the CAD, the simulator and the checks agree, and all 19 checks pass. The simulator takes its parts from the CAD's own files.

- [x] [`016`](016-failure-modes.md), what can go wrong: closed. Instead of a capacitor bank the owner takes a UPS in front of the 48 V supply, and some capacitors
      on each T board. It feeds the stop line's 24 V supply and the computer as well.
- [ ] [`020`](020-measuring-the-arm.md), how the finished arm is measured once: the owner has taken or dropped the ball plate and the stick (its §7). If taken, they
      are drawn with the shop drawings of step 8. The arm's own metal needs nothing for it.
- [x] [`017`](017-heat.md), heat: nothing in it waits for a decision. It closes with the bench line below.
- [x] [`018`](018-tolerances.md), tolerances: closed. The owner took both changes to the metal.
- [ ] **Drawn once the look is settled, and before step 8** (018 §7): the 36 clearance holes for the wrist joints' M2.5, from 2.7 to 2.9 mm (`M25_HOLE` in
      [`CAD/dims.py`](../CAD/dims.py)); and one of each wrist joint's two Ø2 pin holes made a short slot along the line through both. Then the parts are
      exported again, `python check.py` passes, and the wall to each bore, 0.85 mm, is still allowed.
- [ ] When the controller is written: the measuring of 020 §7; the tool at 0.15 m/s at most unless the simulator has tested that very path; the growing print and what is on the bench
      in that test (016 §4); every joint's temperature read, a long hold handed to the brakes, the two bars' lengths corrected for warmth (017 §7);
      and when the UPS says by USB that the mains is gone: the tool lifted, the heater off, the arm parked and its brakes closed (016 §2).
- [ ] When the printed covers are next redrawn: a seat for a small fan over the shoulder joint and over the wrist's second joint (017 §7), and 1.5 mm from
      the boards at the shoulder and elbow to their covers (018 §5).
- [x] [`019`](019-looks.md), looks: closed. The owner rejected every proposal, and none of them is in the design. The look stays with the
      owner and is taken up again when the owner asks.
- [ ] With the first joint on the bench, as well as what 014 asks: how far the 48 V line rises when the joint brakes a flywheel with nothing
      else on the line (that gives the capacitors inside it, and whether the supply board needs a second braking switch, 016 §2); whether the gap between its two encoders shows a push on the output
      early enough to be a crash sense (016 §4); how evenly a bare ball touches a ball, and how far the output's bearing wanders
      (020 §7); and its housing's warmth after an hour at a known torque (017 §8).

**Not looked at yet,** found while doing the four. Each stays here until the owner picks it up or drops it.

- **How the arm is taught for the learning data.** Gears of 100 to 1 do not follow a hand. A second small arm to lead it, guiding by the
  joints' own torque, or a force sensor at the wrist: the last would need room between the last joint and the tool.
- **How long the joints and wires live in printing.** A print turns each joint back 4,200 to 5,100 times in small strokes
  ([`014`](014-printing-loads-and-accuracy.md)). What that does to the grease in a gear of this kind and to the wires over each bore is not worked out.
- **Lifting and moving the arm:** where it is held, and what keeps it folded.

## What the first review changed, 2026-12-22

- The side counter took bevelled edges for extra sides. Fixed: wrist bracket 1 needs 3 sides, not 5.
- The strength check could not be passed by bolted joints, and the stiffness check could not tell a block from bolted plates.
- Block or plates is now decided before wires and sensors, not after.
- J1's own current had been counted as crossing the slip ring; it does not. The first Rapido's heater is 115 W, not 90 W.
- The slip ring does not fit where it was reserved without a hole in the bench. The candidate now has room for the tool's bus,
  the safety line's return and earth.
- The metal order had been moved to after the joints arrive. The owner's earlier decision is back.
- A machine-time estimate was dropped as more than needed.

## What the second review changed, 2026-12-22

- **The metal is redrawn before the mock-ups, not after** (5a). Fitting plugs and wires to parts that are about to change would be done twice.
- Step 2's bracket needed three clampings, not two, and had lost its centring rim. Both are put right above.
  The rims themselves turned out to be too short, which neither the review nor any check had seen.
- The shoulder joint's screws nearly touched the bottom of their threads. The seat is now 7 mm instead of 6.5.
- The hard stops were too weak at full speed. They were sized again, with their angles, on the drawn parts (and once more after the third review).
- The command now also tests each joint's travel, drill reach, the loads in 6000 poses, and the simulator's shapes against the drawn parts.
  That last one found the lid 106 mm too short in the simulator, and the forearm cover 9 mm outside its shape. Both are corrected.
- Step 7's dummy joints have to turn. Step 8 is new: nothing had tied tolerances to the metal order.

## What the third review changed, 2026-12-22

It took the redrawn parts and our claims about them, and tried to break both.

- **The stops held only with the motor off.** They are now sized for a runaway, with limits in the drives (5a).
- **The stopped joint's own bearing had not been looked at.** It took 1.7 times EYOU's limit; now 96 %.
- **The cable's slot had four square corners** that no cutter makes, and our check had passed it. The slot has round ends now.
- **0.5 mm of metal** beside two of the zero pins' holes. The pins moved outwards; the least metal between two holes is now 0.8 mm.
- **No check would have seen the short rims again.** Now one does. Six faults put into copies of the parts on purpose are all found.
- Left as it is: the sunk screw heads at the elbow open into the bore beside them. That costs no strength that matters, and a
  narrower bore would leave a feather edge.

## What the fourth review changed, 2026-12-22

It took the mock-ups and planted faults in copies of them.

- **Four faults in the mock-ups:** the stop rings, the hand screws, the camera's mount and five clamps (step 3 has what became of each).
- **Six planted faults got past the checks.** Each now has its rule, and all six are caught: a wire through a motor, a lug on screw heads, a clamp in the
  air, a board beside the heater, a tool that meets the wrist when J6 turns, and a post on the bench inside the first link's way.
- Missing and added: the converter's capacitor, the gripper motor's plug, the wired camera's plug.

## What the fifth review changed, 2026-12-22

It took the wiring: the ten findings are answered in step 4 and in [`010`](010-electrical-and-tool-interface.md).

- **17 of 30 planted faults got past the new wiring check.** It was rewritten and now catches 37 of 38. The one it lets
  through is no failure by its own limit: with the shoulder's wires clamped at zero instead of mid-travel they last 7,400 full swings
  instead of 38,000, and 5,000 are asked.
- Not followed: thinner tool wire with finer strands, which would last twice as long in J6. The wrist's wires are made to be changed instead, and the
  twist test decides.

## What the sixth review changed, 2026-12-22

It took the finished metal and the wiring fixes: "go with changes".

**In the metal**
- **The stop pins were to be pressed in with the joints already mounted.** That needs up to 4.4 kN, and the joints' bearings take 2.8. Now each goes into
  the bare part first. The elbow's hole goes through, so that the pin can be driven out again.
- **The elbow's zero pin had been buried** under the converter. It now comes from the other side, through the upper arm's end and the lid.
- In both wrist brackets two pin holes broke into the screw recess beside them and left knife edges. They open cleanly now.
- The elbow's T hung on threads in 1.5 mm sheet: nuts now. One thread stood where no tap gets in: a pin holds that end now.
- The tool flange's second pin hole moved out by 0.8 mm; at full bend J5 now keeps 1.2 mm from the wires' strap instead of 0.2.

**In the build**
- **The order was spread over three documents and two lists in the code, and they did not agree.** It is written once now, and every check of a screw, a clamp or
  a pin asks it what is already in the way. Writing it showed that the tool plug has to be soldered on last.
- **The thin wire from each joint's shell could not carry a short.** A toothed washer under one ring screw does ([`010`](010-electrical-and-tool-interface.md)).
- Two of J6's screws get low heads, as clip and earth lug lie under them.

**In the checks.** 8 of 17 planted faults got past the new ones, and 5 of 15 past the wiring check. All of those are caught now. With my own added, the metal's checks
catch 22 of 22 and the wiring's 40 of 41; the one left, J2's wires clamped at the wrong angle, only wears them sooner. **The reviewer has not seen the fixes themselves**, only these checks have.
Rebuilding them found two faults nobody had seen: five of the base plate's eight bench holes had landed in the wrong place that same hour, and slanted
flat wires were drawn up to 2.6 mm off.

**Answered, not changed**
- *J5 to ±108°:* two of the twenty leaning test rings need nearly the full 110°. The wrist bracket was trimmed instead.
- *0.165 mm of sideways give is only "no worse than before":* true. No job asks for it by name. It stays, because stiffness is what this arm has least of, and
  it costs one short clamping for eight drilled holes in the forearm's end.
- *Some limits sit close to what the design gives:* true, and worth knowing. The hand sums ask for ×1.3 and the smallest is ×1.31; the bores may be 45 % full
  and two are, with the wired camera. The bores' limit was 40 % at first (step 4).
- *Foam tape at the backs of shoulder and elbow joint:* stays until EYOU answers. If it says no, a printed bridge under the covers' screws takes over.

## Sources, 2026-12-22

- Plugs: [JST GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf), [Amass XT30U](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf). Wrist camera: [Waveshare](https://docs.waveshare.com/ESP32-S3-CAM-OVxxxx).

- [JLCCNC design guideline](https://jlccnc.com/help/article/CNC-Machining-Design-Guideline); PCBWay's [help page](https://www.pcbway.com/helpcenter/cnc_engineering_questions/How_to_Reduce_CNC_Machining_Costs_with_Better_Part_Design.html) and [blog](https://www.pcbway.com/blog/CNC_Machining/10_Ways_to_Reduce_CNC_Machining_Costs_Practical_Design_Tips_b70d5b19.html).
- Slip ring: [ATO, 22 mm](https://www.ato.com/22mm-miniature-slip-ring); length and flange from the maker's drawing, read by the reviewer.
