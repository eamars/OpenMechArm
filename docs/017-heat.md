# 017: How warm the arm gets, and whether it needs a fan

- **Status:** study, 2026-12-23. Nothing in the CAD is changed by it.
- **Asked by the owner:** a thermal simulation, to decide whether the arm needs active cooling.
- **Closed when** one joint has held a known load on the bench with a thermometer on its housing, the figures assumed
  here are replaced by measured ones, and the verdict below stands or is changed.
- Sums: `python sim/heat.py` (about a minute).

## 1. The answer

**No fan, as expected. But the sum cannot rule one out, so the printed parts over the shoulder joint and over the wrist's
second joint should each keep a place for one.**

| Question | Answer | How much room |
|---|---|---|
| Printing, and working with 2 kg | every joint's housing is 24 to 36 degrees warmer than the air round it | the maker allows 60. With every assumption taken unkind: 40 to 57 |
| Holding 2 kg at full stretch for hours | the shoulder joint reaches 41 degrees over the room and the wrist's second joint 42 | unkind: 83 and 78, over the limit after 51 and 38 minutes. This is the one case that can need a fan |
| The wrist over a 100 degree plate | the joints are fine. The air there is warm, and the tool flange reaches 68 to 83 °C | warm for a camera and for our board on the flange. Unkind: 112 °C. Section 5 |
| Does heat spoil the print? | **more than it endangers the joints.** The two bars grow 0.13 and 0.16 mm while the boat prints | the whole error at the nozzle is 0.09 mm as a rule ([`014`](014-printing-loads-and-accuracy.md)) |
| What does bare metal cost? | 9 degrees at the shoulder joint. Bare aluminium hardly radiates | anodised black it would be 32 instead of 41 |

**How sure:** not very. Nothing here is measured, and the unkind and kind results lie a factor of four apart. That spread
is the finding: a sum cannot decide this, one joint on the bench can.

## 2. Where the heat is made

| Watts | Holding 2 kg stretched | Holding 2 kg in the working pose | Printing |
|---|---|---|---|
| J1, base | 9 | 9 | 9 |
| **J2, shoulder** | **26** (it holds 32 of its rated 50 N·m) | 14 | 12 |
| J3, elbow | 14 | 10 | 9 |
| J4, J5, J6 | 7, 10, 7 | 7 each | 7 each |
| Boards, converter, hotend's mount | 10 | 10 | 17 |
| **All together** | **82** (unkind: 136) | 62 | 67 |

- **A joint that stands still and holds nothing still makes 9 or 7 W:** its electronics, and the current that holds its
  brake open. Neither figure is from EYOU: both are assumed.
- **Holding makes heat without doing work.** The winding's loss goes with the square of the torque: at 65 % of rated
  torque it is 42 % of the loss at full torque.
- **Moving adds almost nothing here.** The print moves at 38 mm/s.

## 3. Where it goes

- **From a joint into the metal that holds its ring:** 5 W for each degree at a big joint. This step is easy.
- **From a joint's own housing into the air:** 0.18 W for each degree under its cover, 0.31 without.
- **From the metal into the room:** the shoulder bracket gives off 0.18 W for each degree, the upper arm 0.40.

**So the narrow place is the metal's skin, not the joint's seat.** Of the shoulder joint's 26 W, 46 % leave through the
shoulder bracket, 21 % through the upper arm, and 33 % from its own housing. A paste under the joint changes nothing.
What helps is more air over the surfaces, or surfaces that radiate.

![How warm each joint's housing gets](017/heat-joints.png)

## 4. What would change it

The shoulder joint's housing over the room, holding 2 kg stretched for good:

| | Expected | Every assumption unkind |
|---|---|---|
| As drawn: covers on, bare metal, no fan | 41 | 83 |
| Covers off | 34 | 65 |
| The metal anodised black | 32 | 67 |
| **A fan on the shoulder joint** | **27** | **50** |
| A paste or pad under the joint | 40 | 81 |
| **The brakes hold the pose and the motors rest** | **16** | **23** |

- **The cheapest cure is not a fan but the brakes.** They are made for holding still. A controller that hands a pose to
  the brakes after a minute removes the winding's heat altogether. It needs the brakes to hold 32 N·m at the shoulder,
  which is question 3 to EYOU.
- **A fan is the cure that always works.** It can sit in the shoulder's printed cover, so it needs no metal.
- **The wrist's second joint is as warm as the shoulder:** 42 as expected and 78 unkind. Stretched out with 2 kg it holds
  3.2 of its rated 5.4 N·m, and it is small. A fan at the shoulder does nothing for it; one of its own brings it to 28 and
  48. Brakes holding the pose bring it to 26 and 42.
- **A hold of a quarter of an hour is no trouble either way:** 13 degrees at the shoulder as expected, 28 on the unkind
  side; 18 and 35 at the wrist's second joint.
- **Each joint reports its own temperature** (objects 0x2779 and 0x277A) and stops itself when too hot (faults E123,
  E124). So the arm cannot cook itself unnoticed. The controller should watch the figures and rest before a joint does.

## 5. Over the hot plate

- **The air where the wrist works is taken as 20 degrees warmer than the room,** 10 to 30. That is an estimate for a
  250 mm plate at 100 °C, as for ABS. Over a 60 °C plate it is about half.
- **The wrist joints stay inside the limit:** 29 to 36 degrees over that air, 50 to 57 unkind.
- **The tool flange is the warm spot: about 83 °C.** It is small, it sits in the warm air, and 3 W are taken to come up
  the hotend's mount. Those 3 W are a guess. With none, the flange is at about 68 °C and the last wrist joint at 74 °C.
- **With every assumption unkind** the flange is at 112 °C and the last wrist joint's housing at 110 °C. That joint is
  then still 55 degrees over its air, inside the maker's 60, but the air itself is at 55 °C, near the 60 °C the maker
  allows round a joint.
- **What follows:** the hotend's holder is printed, not metal on metal. Printed parts at the wrist are of the ABS family,
  which softens near 100 °C, not PLA. The camera and the parts of our board on the flange have to be chosen for 85 °C
  as expected and would not do on the unkind side. So the flange's own temperature is one to measure on the first hot
  print, and the wrist camera comes off for hot prints until then, as it already does for leaning ones
  ([`009`](009-next-steps.md) step 3).

## 6. Heat and accuracy

![Warming up while printing](017/heat-warming.png)

| | After 30 minutes | When the boat is done, 92 minutes | After 4 hours |
|---|---|---|---|
| Upper arm, warmer than the room | 9 | 19 | 23 |
| Forearm | 17 | 29 | 32 |
| The upper arm has grown by | 0.06 mm | 0.13 mm | 0.16 mm |
| The forearm has grown by | 0.09 mm | 0.16 mm | 0.18 mm |

- **The arm takes two to three hours to settle.** A print started cold drifts all the way through.
- **The cure is to know the bars' temperature.** Aluminium grows 0.007 mm for each degree on a 300 mm bar, evenly and
  predictably. With one temperature sensor on the metal of each bar, the controller stretches the two lengths in its
  sums and the drift is gone. Our own boards at the elbow and on the forearm sit on those bars
  ([`015`](015-covers-cameras-boards.md) §5).
- Without that: let the arm stand enabled for two hours before a print that has to be true.

## 7. What this study proposes

Nothing below is drawn or built.

| # | Proposal | Touches |
|---|---|---|
| 1 | No fan now. The printed parts over the shoulder joint and over the wrist's second joint each keep a seat for a small fan when they are next redrawn | printed parts |
| 2 | The controller reads every joint's temperature and hands a long hold to the brakes | software. Needs EYOU's answer on the brakes' holding torque |
| 3 | A temperature sensor on the metal of the upper arm and of the forearm. The controller corrects the two lengths | no new board: the elbow's T board and the forearm board already have the inputs ([`015`](015-covers-cameras-boards.md) §5) |
| 4 | Two more questions to EYOU: what a joint draws when enabled and standing still, and on what mounting its 60 degrees are measured. **Added,** 19 and 20 | [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md) |
| 5 | On the first joint on the bench: hold a known load for an hour and read its housing and its own two temperatures | the bench list of [`009`](009-next-steps.md). It closes this study |

**Nothing here waits for a decision.** Proposal 1 is carried in 009 step 9 until the covers are redrawn, 2 and 3 are software, 4 is done.

## 8. What this rests on

The arm is taken as thirteen lumps, each at one temperature: six joints and seven groups of metal.

| Taken as given | Expected | Kind | Unkind | From |
|---|---|---|---|---|
| Winding loss at rated torque: 40, 40, 30 and 10 W | × 1 | × 0.7 | × 2 | assumed in [`010`](010-electrical-and-tool-interface.md). EYOU's rated currents allow up to about twice |
| A joint's electronics, enabled | 5 W | 4 | 7 | assumed in 010 |
| Holding a brake open: 8 W big joints, 3 W wrist | × 0.5 | none | × 1 | assumed. Not given by EYOU |
| Heat passing where a joint's ring is screwed on | 2,000 W/m²K | 4,000 | 1,000 | usual for dry machined aluminium |
| From housing to output, through bearing and gear | 0.5, 0.4, 0.2 W/K | × 2 | × 0.4 | assumed |
| Share of the metal's outside the air reaches | 70 % | 85 % | 55 % | by eye from the model |
| How well bare aluminium radiates, black = 1 | 0.10 | 0.15 | 0.05 | usual for machined aluminium |
| Air over the plate | + 20 | + 10 | + 30 | an estimate |
| Still air: 4 to 6 W/m²K off a surface | | | | the usual formula for air rising along a warm wall |
| Air blown by a small fan: 20 W/m²K off a housing | | | | assumed. 15 to 25 is usual for a few metres a second |
| The maker's limit: a housing 60 degrees over its air | | | | EYOU's sheets. On what mounting is not said |

Not in it: air moved by the arm's own motion, which helps; the sun or a lamp on the arm; the warmth inside a joint
between its winding and its housing, which the joint watches itself.

## Sources

- EYOU's sheets and user manual v1.27: rated torques and currents, housing temperature rise, temperature objects and
  faults. Not in the repository.
- [`010`](010-electrical-and-tool-interface.md) for the losses assumed, [`014`](014-printing-loads-and-accuracy.md) for
  the print and the error at the nozzle.
