# The metal: what was decided, and why

Sizes are in [`CAD/dims.py`](../CAD/dims.py), positions in [`arm/arm.toml`](../arm/arm.toml), the order of assembly in
[`arm/order.toml`](../arm/order.toml), what to buy in [`BOM.csv`](../BOM.csv). Loads, margins, weights and stiffness are not written here: the scripts
print them from the drawn parts (`python check.py -v`). The main ones are in the [`README`](../README.md).

## Decisions

| Subject | Decision | Why |
|---|---|---|
| Motors | EYOU PHU20 at base and shoulder, PHU17 at the elbow, PHU14 three times in the wrist. All ratio 101, all with a brake | only what the shop lists is bought (owner, 2026-12-23). On published figures no other maker did better for this arm. Without a brake nothing holds a joint when the power is off, the base turn included. PHU25 at base and shoulder would suit today's arm better: J2 at 50 % of its rated torque instead of 84, and 0.140 mm of give sideways instead of 0.167. But the shop has only the PHU25H, 1,000 yuan more and mounted another way (owner, 2026-12-24) |
| Wrist | in line: roll, pitch, roll, with the three axes meeting in one point | the tool stays on the forearm's centre line, and the joint angles split into two small problems. An offset wrist puts the tool 70 mm to the side. A differential wrist puts belts and bevel gears after the joint's own encoder, so their play cannot be seen or corrected |
| Base | bolted to a bench with a steel frame and a 30 mm wooden top, eight M8 into steel strips under it. The work (print bed, trickler) stands on the same metal plate as the arm, so that a moving bench moves both | the bench is probably the softest thing under the arm |
| The spare RU124 bearing | stays in reserve | the base joint carries the load several times over. Two stiff bearings on one axis fight each other, so it would need a flex plate and two more precision parts |
| Metal and plastic | metal is the skeleton, printed parts are the skin. Strength is reckoned on the bare metal; the skin counts as dead weight only | owner, 2026-12-24 |
| Upper arm | one solid bar, 52 mm wide and 30 thick between two round ends. No pocket, no lid, no channel for the cable. On its inner side a round pad, 4 mm high, stands on the shoulder joint's output, with the shoulder's stop key beside it: all one piece, from 40 mm plate | alone it is as stiff as the pocketed bar with its 2 mm lid was, and stronger, for 0.3 kg more. The skin will hide the cable (owner, 2026-12-24). Pad and key were a separate spacer: one more part, and two more faces between the joint and the arm, each with its own error |
| Holes on the upper arm | two rows of ten M3 threads, 19 mm apart along the bar and 30 across, on the outer face | one pattern for wire clips, boards and later the skin. The T board's two holes are two steps apart |
| Forearm | one flat solid bar, 60 mm wide and 20 thick, between a round end at the elbow and a fork round J4. No pocket and no walls | the wires out of J4's back need a straight run and hands need to reach its plugs, so nothing stands beside them (owner, 2026-12-24). The converter sets the bar: its four screws need the 60, and it lies under those wires, so no more than 20 fits. 80 wide was 70 g heavier for 0.004 mm less give at the tool |
| Holes on the forearm | four M3 threads for the board, at the corners of 95 x 69 mm, and two on each side of the fork | the bar has no room beside the converter, so the board stands on posts at its two ends. One printed piece on two screws at the elbow holds the wires at both ends of the bar |
| Forearm's end | two pieces: the bar and an end wall with six M3 x 20. A tongue on the wall lies between the fork's two sides; no pins | in one piece a cutter would have to reach 165 mm along the bar to make J4's seat |
| Brackets | each from one block | bolted plates come out heavier, or weak where a thin edge has to carry bending |
| The bracket between J4 and J5 | its leg on J4 narrows from 75 mm to a round end of 60. Both legs stay 12 thick | the load runs from J4's screws towards J5, so the metal beyond them only weighed: 23 g less. Thinner legs would cost twice as much give for each gram as a slimmer forearm. The motors set the rest: J5's Ø70 ring the height, and the legs are too short for a waist |
| The bracket between J5 and J6 | a plain angle: a floor 9 thick and 65 wide, and a head round J6's ring that narrows to it. No side walls | it hardly adds to the give at the tool, so strength and room set it. Side walls weighed 19 g for 0.002 mm. A thicker floor meets J6's ring. A wider one meets the other bracket less than 2° past J5's limit; a narrower one lets J6's own body meet it first |
| Tool flange | J6's own outline, 70 mm round, with a small lobe at each of the three tool screws. Both wire slots run straight out over the rim | those screws stand 34.5 mm out, because their heads have to clear the gripper's motor. Everything else lies over J6. A full 80 mm disc weighed 22 g more, and nothing needed that metal (owner, 2026-12-24) |
| Bought tube for the forearm | dropped | friction alone would have set its turn and its length |
| Finish on the metal | none: as machined | any finish moves the fits (owner, 2026-12-23) |
| Accuracy | may be relaxed: this is for learning, not production | owner, 2026-12-22 |
| Judging the machining | here, from the guides JLCPCB and PCBWay publish. No quotes used as a probe | owner, 2026-12-22 |

## How a joint is held, and how a part sits on its output

The same two features repeat everywhere.

- **Held:** the joint's ground ring sits in a pocket that centres it, against a wall, and screws go through the wall into the ring.
- **On the output:** the part lies flat on the output's face, with its screw heads sunk where a cable has to pass over them.
- **Centring on the output:** EYOU marks one ground diameter "locate here". It starts 3.5 mm (PHU14), 3.4 mm (PHU17) and 4.4 mm (PHU20) **behind** the face; in
  front of it is a cap 0.5 mm smaller. A short rim centres nothing. The shoulder bracket has a rim that reaches it.
- **Nothing else has a rim: not the two bars, not the wrist.** A turned plug through the part's hole and the joint's bore centres each while its screws are tightened.
  Friction holds it. After such a part has been off, zero and calibration are done again. A rim would save no clamping, as its seat is milled anyway. It would add
  one more close fit to each part, which cannot be put right at home, and a thicker plate.
- **Every face a joint sits on is milled,** never left as the plate came.
- **The output holes are not plain threads:** clearance for 9 mm (PHU14), 9.5 mm (PHU17) or 11.5 mm (PHU20), then the M3 thread. A screw too long stops in the
  hole before it clamps anything, and still feels tight.
- **The holes are read from EYOU's 3D model,** never typed in.

**What EYOU's manual asks** (v1.27, §3.3): class 12.9 screws, thread glue, M3 at 2 N·m, crosswise in three rounds. A clean, flat, burr-free
seat. A rim over at least 3/5 of the register's length, flat and round to 0.01 mm on PHU joints. It says the rim also passes the bending load to the bearing, so
the parts without a rim go against its advice, knowingly. What stands in for it:

- the clamped face alone passes each bearing's limit on, several times over (`python CAD/loads.py`);
- the seats are milled, and the drawings ask them flat to 0.03 mm. The 0.01 of the manual takes grinding ([`accuracy.md`](accuracy.md)).

If that turns out not to be enough: the seats ground, then a rim on the part concerned.

## Hard stops and zero pins

- **J1, J2 and J3 have hard stops** just outside their software limits: a thick polyurethane ring that a flat face runs into. At J1 it sits on an M8 x 25 screwed into the top plate from below; at J2 on two of them, from the bracket's back; at J3 on an M8 x 40
  whose head is pulled tight in a recess on the upper arm's outer face.
- **The shoulder's stop key is one piece with the upper arm:** no pins and no screws of its own.
- **They are sized for a runaway,** with the motor still pushing. That only holds with the speed and torque limits of `arm/arm.toml` set in the drives.
  The controller has to read them back before it lets a joint move.
- **How stiff the rubber is, is assumed.** One ring squeezed in a vice on a scale settles it.
- **J1's and J2's stop screws go into the bare parts.** Once the joint is in, no key reaches J1's.
- **J4 and J6 have no stop.** They are held to ±170° in software. More than ±180° is not safe: after a power cut the output encoder only knows the angle within one turn.
- **J5 has no rubber.** Its limit is ±107° (owner, 2026-12-24): the wrist's skin has 2 mm of air there, and 0.3 mm at 110°. Its two brackets meet at 112.5°, metal on metal.
  Its speed limit is set so low that a runaway into that stays within what its gear and its bearing take (`python CAD/travel.py`); the skin is hit first.
  The powder jobs need 102.3° and the printed dome 102°. What 107° costs: with the nozzle leaning 30°, 200 mm above the plate, the spots nearest the base are out of reach.
- **Zero:** a pin that slides through both sides of a joint, Ø4 x 60 at all six. It is a tool and comes out again. For J4's, J5 is first turned 45° aside.
  In the part that holds the joint its hole is round. In the part on the output it is a slot, 4 wide and 5 long, that points at the axis: the plug centres that part only
  to a few hundredths, and two round holes that far off each other would refuse the pin.

## Rules for machining

- **3-axis, from one side.** A second side needs a written reason, a third one says what it buys. `python CAD/machining.py` counts them, and prints the reasons.
- **Two brackets take three clampings,** allowed for now by the owner: shoulder bracket, wrist bracket 1. **The forearm takes three since 2026-12-24,** not approved by the owner, who wants real CAM first ([`todo.md`](todo.md)): the third
  skims its seat on the elbow joint. **Wrist bracket 2 takes four,** allowed by the owner (2026-12-24): below for J5's seat, above for the screws' heads on its floor,
  behind for J6's pocket, and the front only for two of J6's eight screw holes, which lie 99 mm down from behind. Six screws would have saved that side;
  all eight are kept, as EYOU lists them, and how the part is cut is the shop's.
- **The upper arm and the tool flange take two:** the second mills the seat on the joint's output.
- **Depth is not free.** A cutter standing twice as far out of its holder bends eight times as much. No seat and no small hole at the end of a long tool.
- **Four end mills do nearly all of it:** Ø20, 10, 6, 4. Inside corners are drawn for them. The six zero slots are as wide as the Ø4, or take a Ø3: the deepest, in the shoulder bracket's foot, is 11 mm, and a Ø3 reaches 12.
- **Plate keeps its supplied face** where nothing locates on it. That saves turning the part over just to skim it.
- **Clampings, holes and tools cost the time, not chips.** Lightening holes save next to nothing.
- **Weight is worth fighting from J5 outwards, and nowhere else.**
- **No pointed corners** where a hand can meet them (owner, 2026-12-23). In the model where the cutter does it for free, by a note on the drawing elsewhere.
- **JLC's cutter reach:** Ø3 12 mm, Ø4 15, Ø6 25, Ø8 35, Ø10 45, Ø12 55, Ø16 75, Ø20 95.

## Notes for the shop drawings

How tight each place has to be is in [`accuracy.md`](accuracy.md).

- 6061-T651. Faces that stay as supplied are named. The two bars are dimensioned from their inner face.
- Every face a joint sits on: milled, flat to 0.03 mm.
- Every edge broken 0.2 to 0.5 mm. Every corner where three faces meet blunted to R1 by hand.
- A 0.3 mm lead-in at the mouth of each joint pocket. The corner at its floor: R0.3 at most, as the joints' ground rings start 0.4 to 0.5 mm behind their front face.
- No burr where a hole comes out on a seat. On five of the six seats every hole does.
- Each zero pin's slot: 4.00 to 4.03 wide, 5 long, its long side pointing at the joint's axis.
- Which pin holes are pressed and which slide: the table in `accuracy.md`.
- The four posts: one length, as a set, within 0.05 mm.
- Base plate: M3 threads 7 mm deep and no deeper. Shoulder bracket's rear edge: a cutting tap, only 1 mm of metal is left at four of the six threads.
- Wrist bracket 1: stock for the vice is left under J4's face and faced off last. Never gripped across J5's pocket.
- Upper arm: 16 screw holes are sunk 25 mm deep from the outer face, Ø6.5, flat at the bottom. That is all a Ø6 cutter reaches.
- Slopes may be left in steps.
- The metal under each earth lug and on every joint's seat stays bare. The wire slots' edges broken by hand.
- Marks: the top plate's front, and the side each joint's sockets point to.

## The cable's way

Wires run through the bores, straight, held just outside on both sides. A cable on the axis only twists when the joint turns. Out of J5's bore
the wires lie flat on the bracket, run backwards under J6 and come up behind it, where its plugs are. J6's own length then sets the wrist's length. Sizes, fuses and routes: [`electrics.md`](electrics.md) and [`arm/wiring.toml`](../arm/wiring.toml).

The tight place is the way out of the base joint's bore: a right angle under the shoulder joint, with hardly more room than the wires need.

## The skin

It is drawn again from the owner's reference picture, one section at a time: [`CAD/skin/skin_fusion.py`](../CAD/skin/skin_fusion.py). All sections have their first shape, about 1.1 kg together. The simulator does not know the skin yet. Where two sections meet, the metal shows with its black screws, and at least 1.5 mm of air is left to turn in. Dark pieces are only there to hold white ones (owner, 2026-12-24). For now only the shape: printing, cooling and practical details come after the design (owner, 2026-12-24). The covers taken out on 2026-12-24 are in git. What holds:

- It carries no load, and has screws and holes of its own (owner, 2026-12-23). In strength sums it is dead weight only (owner, 2026-12-24).
- Printed in ABS, outer face on the bed, no support.
- Air slots 3 mm wide, low and high: warm air passes, a finger does not.
- The look is the owner's to take up again: [`looks.md`](looks.md).
