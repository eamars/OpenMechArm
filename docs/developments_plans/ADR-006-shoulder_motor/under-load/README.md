# The shoulder under load: is the PHU20 enough?

- **Asked:** Can the PHU20 at the shoulder hold, start and creep with 2 kg on the stretched arm?
- **Came out:** Yes, by sum and simulation. Held stretched out right after lifting, its motor may switch itself off within the hour; a step of 0.1° down cures that. Two settings were wrong: limits too low to lift the arm, and a gain that lets it swing.
- **When:** 2026-12-31

Can the PHU20 at the shoulder hold the stretched arm with 2 kg, start from there and move very slowly, or is the risk so high that a PHU25 has to take its place? Asked by the owner on 2026-12-31, after a reader of the project had pointed at the 90 % of its rated torque that it holds.

**This page holds the facts. The risks are weighed, for both motors, in [`dfmea.md`](../../../dfmea.md#the-shoulders-motor-phu20-or-phu25), and the verdict there is to keep the PHU20.** All of it is reckoned or simulated; nothing is measured on an EYOU joint.

**In short**

- **It lifts 2 kg, whatever its friction.** That asks 73 to 85 N·m of its motor, counted at the output. The motor gives 258 at its peak, and 94 as we limit it.
- **What its size decides is how long it can hold the arm stretched out with its brake open.** After lifting, the motor may stand at 71 to 98 % of what it gives for good, and switch itself off within the hour. A step of 0.1° down at the end of the move cures that: the gear's friction then carries a part of the arm.
- **EYOU publishes neither the friction inside its joints nor what their brakes hold.** For both, Harmonic Drive's own joints of the same sizes are the guide.
- **Two settings are wrong for either motor.** Our limits count the friction as a share, where most of it is a fixed amount: the low ones would not lift the arm off the bench. And with the gain as shipped the loaded arm swings by itself.

## Friction

At the output, for a gear of size 20 and ratio 100. EYOU's ratings are 95 % of those of Harmonic Drive's gear of this size.

| | N·m | From |
|---|---|---|
| The bare gear | 1.5 to 2, at most 4 | Harmonic Drive's table: at most 0.043 at the motor, usually a third to a half of it [1] |
| **A whole joint,** Harmonic Drive's SHA20A-101 | **23** (20 to 26 with the rounding of its figures) | its ratings and its own formula: 33 N·m per ampere x 2.0 A, less the 43 N·m that come out [3] |
| A closed unit with seals, the most | 32, and 2.5 more under the load | 0.32 at the motor [2] |
| What EYOU's own ratings leave room for at 20 turns a minute | 33 to 36 | the motor's 0.85 N·m for good, less what the joint gives for good, at ratios 81 and 101 [5] |

**It changes with warmth, and to our side.** Turning fast it falls steeply as the joint warms: to 42 % between 24 and 50 °C in one measurement [4]. In the cold it rises: turning without load 1.4 times at 10 °C, 2.2 times at 0 [1]. Near standstill, where the arm holds and starts, it changes much less. So a cold arm still starts, but its fastest moves may fall behind until it has warmed up.

## Holding, and the arm as a heatsink

EYOU's 50 N·m are for turning at 20 turns a minute for 10,000 hours. A joint that stands still does not wear its gear, so 44 of 50 says nothing about standing still. The motor's warmth does.

Friction works both ways: after lifting, the motor may go on pushing with the weight and the friction; after lowering, the friction carries a part of the weight.

| 2 kg on the flange, stretched out for good. Degrees over the room | Motor, of its rating | Housing, bare | Housing under the skin, without its fan / with it | Winding, on top of that |
|---|---|---|---|---|
| without friction | 51 % | 27 | 48 / 35 | 10 |
| after lifting, with 23 N·m of friction | 78 % | 42 (21 to 71) | 70 / 53 | 23 |
| after lowering, the same | 25 % | 19 | 34 / 25 | 2 |
| the hardest job on record | 47 % | 26 | – / 34 | 8 |

In brackets every assumption at its good end and every one at its bad end.

- **The aluminium arm is in this sum, as six joints and seven groups of metal that pass heat to each other,** and it counts: of the 38 W that the shoulder's joint makes after lifting, 17 go into the shoulder bracket and 6 into the upper arm. Without them its housing would be 79 degrees over the room, not 42. Under the skin the metal gives its heat to the air inside, so the skin costs a good part of that.
- **The friction in the table is one figure, whatever the warmth.** If it falls from 23 N·m at 20 °C as Harmonic Drive's losses do, the motor stays 8 to 11 degrees cooler. If it is 32 at 20 °C and falls, the table is right as it stands.
- **The winding is reckoned on the warm side.** `sim/heat.py` takes 47 W at the motor's rating; a published motor of this size makes 24 to 30. With that one the motor stays about 20 degrees cooler.
- **The joint switches itself off at 86 °C.** In the hardest job its motor stays near 67 °C, in a room of 25.

## With the brake open

The brake is the last resort (owner, 2026-12-31). So how long does the motor hold the arm by itself, stretched out with 2 kg, under the skin with its fan, in a room of 25 °C?

| 2 kg on the flange / in the gripper | PHU20 | PHU25 |
|---|---|---|
| Motor after lifting | 76 to 101 / 82 to 111 °C | 66 to 83 / 70 to 89 °C |
| If things go badly it switches itself off: from cold | after 62 / 36 minutes | never / after 3 hours |
| right after the hardest job | after 10 / 6 minutes | never / after 80 minutes |
| **Motor after a small step down, for good** | **51 to 61 °C** | **47 to 53 °C** |

The lower figure is with friction that falls with warmth and a winding like the published motor's, the higher one with friction that stays and the winding of `sim/heat.py`.

**The small step down:** the shoulder goes 0.1° too high, 1.3 mm at the tool, and comes down into its place, and the elbow does the same. If only the shoulder did, the upper arm's board would come to 71 °C, not 66. Friction works against the last way, so now it carries a part of the arm. Simulated, with the position taken from either encoder:

| A quarter of an hour later | Without the step | With it |
|---|---|---|
| The motor gives, of the 86 N·m that it can give for good | 48 to 80 | 14 to 33 |
| The tool is off its place | 0.05 mm at the most | the same |
| The shoulder's board | 68 to 78 °C | 61 to 64 °C |

With little friction the step does less, and is needed less: without any, the motor comes to 70 to 77 °C by itself. In the arm's rest pose the shoulder carries only 10 to 16 N·m.

## Starting

![What the shoulder's motor has to give to lift the arm, against the limits in force](lifting.png)

| Limit in force, N·m | It lifts, with 23 N·m of friction / with the most published | The stretched arm needs | So, with 23 |
|---|---|---|---|
| 66, ordinary work | 71 / 59 | 44 with 2 kg on the flange, 50 in the gripper | it starts |
| 40, zero in doubt, near level | 34 / 24 | 30 bare, 33 with the hot tool, 35 with the gripper | the bare arm starts, the hot tool only just, the gripper not |
| 33, zero in doubt otherwise | 24 / 14 | the same; bare, at 45°: 21 | it does not start from level |
| the weight and 5 more, while it looks for its zeros | | | a joint may have 7 N·m of friction at most, or it does not move |
| 22 at J1, the same joint, ordinary work | 8 / none | 15 for its hardest move | it falls behind, and the arm stops |

The elbow has nothing to spare either: its hardest move takes 27 N·m of the 27 that its limit gives, with 30 % for the gear already in.

**The cure is one figure for each size of joint:** its friction, and every limit goes up by it. That presses no harder on anything, as the friction takes it away again. It is read on the bare joint, turned slowly both ways, and warm, when it is least.

## Creeping

![Starting to creep; and the swing with the gains as shipped](creeping.png)

How far the target is ahead at the most / how far the tool jumps, in mm at the tool, simulated with 23 N·m of friction. 1° is 12.6 mm.

| Speed at the tool | Position from the motor's encoder, all as shipped | From the output's encoder, gain 20 a second, speed feed forward |
|---|---|---|
| 0.25 mm/s | 0.08 / 0.09 | 0.12 / 0.01 |
| 2.5 mm/s | 0.36 / 0.06 | 0.47 / 0.06 |
| 6.3 mm/s | 0.63 / 0.08 | 0.59 / 0.03 |
| 63 mm/s | 2.5 / 0.5 | 1.2 / 0.8 |

- **The 7° of the reader's robot are not to be expected.** Up to 0.5° a second the target runs 0.06° ahead at the most, at 5° a second 0.24°. A hobby servo pushes in proportion to how far it is off, and no more. This drive's speed loop goes on adding torque until the joint moves.
- **At standstill it is quiet:** less than 0.01 mm in a minute.
- **The swing.** The gear is a spring between the motor and the output's encoder. `arm/buses.toml` takes the position from that encoder. With EYOU's gain as shipped, 48 a second, and no feed forward, the loaded joint swings by 5 to 6 mm at the tool, 12 to 16 times a second, while it moves, and winds J2's gear up to 137 N·m, where EYOU allows 102 at each start. J1 does it too, and J3 a little. A gain of 20 a second with feed forward cures it, as long as the speed loop is not faster than some 40 Hz. Both are in `arm/buses.toml` since 2026-12-31. **A joint without a load does not show it.**

## What a PHU25 would change

| | PHU20 | PHU25 |
|---|---|---|
| Friction, like Harmonic Drive's joint of the size | 23 N·m | 31 |
| Motor after lifting 2 kg on the flange / in the gripper, of what it gives for good | 78 / 85 % | 47 / 50 % |
| The limit of 40, zero in doubt: does it lift the bare arm, 30 N·m? | yes, 34 | **no, 26** |
| The swing at the gain as shipped | yes | only with a fast speed loop, from some 40 Hz on |
| What the brake adds to the joint's weight | 0.16 kg | 0.19 kg |

What it costs stands in [the decision's own page](../README.md#what-a-phu25-costs).

## The brakes

**EYOU gives no figure for either.** The stretched arm asks at most 50 N·m of the shoulder's, less what the gear's friction holds. What there is to go by:

- **Harmonic Drive's own joints of this size and ratio** hold 61 [3] and 90 [6], its next size 101 [3].
- **EYOU's own EC05 arm asks more of the same joint than ours does:** stretched out with its 5 kg at least 54 N·m, if its housings weighed nothing, and some 70 as it is (sums). Its manual says that the brakes keep the arm's pose when the power is cut, and has somebody look every day that nothing drops [7].
- **EYOU's two brakes weigh almost the same,** so a PHU25 may hold little more than a PHU20.

**If more pulls on a brake than it holds, it slips; it does not let go.** EYOU says that it stands being dragged now and then [5]. **A stronger one is not only better:** it catches a falling arm sooner and gives the gear a harder knock, 106 N·m with a brake of 61 and 143 with one of 90, where the gear takes 182 in a rare shock ([`bite.py`](../../ADR-018-v3/spring/bite.py)).

### The joint tries its own brake

Before there is an arm: on the bench, with nothing on the joint's output. The motor sits on the same shaft as the brake, so it can push against it. That takes about an hour for both joints and no other tool. Proposed by the [reviewer of the spring](../../ADR-018-v3/spring/review.md), 2026-12-31; nobody has tried it.

1. The brake open, the joint turns slowly: its friction is read.
2. The brake by command and shut (0x2110 at 0, 0x2111 at 1), then the drive on, its speed held low: in torque mode from our own board, or in current mode from EYOU's program, which has a torque mode only for joints with a torque sensor ([its manual](../../../../Hardware/vendor/manuals/servo-studio-manual-v1.0.md), 3.3.1.3). Whether the speed limit holds in that program is not known: a small current with the brake open shows it first. By EYOU's manual a command opens and shuts the brake whether the drive is on or not [5].
3. The torque goes up slowly, in small steps, to 756 thousandths of the rated one: 0.64 N·m at the motor, 65 at the output. In amperes that is 0.756 times the rated current, which the joint names itself (0x6075, in mA). That is 1.3 times what the stretched arm asks, as the German accident insurers want a holding brake tried [8].
4. The motor's own encoder stands still: the brake holds. If it moves, the torque at which it did is what the brake holds, to about a tenth, as the motor's torque is known no better (assumed).
5. The drive off, the brake back to following the drive (0x2110 at 1), and that is read back.

**Both PHU20 are tried, and the one with the stronger brake goes to the shoulder.** The base's carries no weight.

### An hour of pushing: how warm the motor gets

A reader of the project would hang a load on one joint and watch its warmth for an hour before any metal is cut. **That needs no bar, no weight and no stand.** A motor that stands and pushes turns all that it takes into heat, whether it holds up an arm or pushes against its own brake. So the hour follows on the brake's trial, with the same joint and the same program. Reckoned by [`hour.py`](hour.py) on 2027-01-01; nobody has tried it.

1. One number is read first: 0x2072, the current above which the drive cuts back a motor that stands still, after 0.6 s, or after 0.1 s once the drive is warmer than 73 °C. So we read 0x206F to 0x2074 in EYOU's communication manual, which leaves the value itself open [5]. It has to be above 0.85 times the rated current (0x6075), or the arm cannot stand stretched out after it was lifted there.
2. The joint turns slowly both ways: its friction. Told to creep at 0.1° a second it sets off when its target is some 0.06° ahead, by [the simulation](#creeping). The base of the reader's robot needed 7.
3. It stands cold on a wooden table, on its output's face, with nothing screwed to it. The brake is shut. The push goes up to the 50 N·m of the stretched arm with 2 kg in the gripper, and the friction on top: 848 thousandths with 23 N·m. If the brake slips before that, it pushes with a little less than the brake holds, and the figures below are made again for that.
4. Every five minutes these are written down: the motor's warmth (0x2779), the drive's (0x277A), the push (0x6077) and the amperes at 48 V. It ends after an hour, or when the joint switches itself off.

| The winding makes, at the motor's rating | Amperes at 48 V | The motor after 5, 10 and 20 minutes | It switches itself off after |
|---|---|---|---|
| 24 W, like a published motor of this size | 0.4 | 42, 50, 60 °C | 82 minutes |
| **47 W, as we take it** | **0.8** | **58, 72 °C, off** | **18 minutes** |
| 67 W, the worst we reckon with | 1.1 | 71 °C, off | 9 minutes |

| On the table it switches itself off | So the PHU20 at the shoulder |
|---|---|
| within 7 minutes | is too weak: the hardest job alone may bring it to its limit. It takes a PHU25, and the shoulder bracket and the upper arm are made again |
| later than that | is enough for every job on record, and holds the stretched arm for good after [the small step down](#with-the-brake-open) |
| after much more than an hour, or never | holds it for good without that step too |

**Twenty minutes on a table are no bad sign.** In the arm the metal takes heat off the joint: the hold that ends after 18 minutes here lasts 36 there.

**The metal does not wait for it** (master coordinator, 2027-01-01). The owner had asked whether the set-up is worth what it tells: "if the value to evaluate the motor is low then we might just straight to the CNC". It is low:

- **It is unlikely to fail.** The winding would have to make 97 W at the motor's rating, twice what we take and three to four times what a published motor of this size makes.
- **A failure costs two milled parts,** some US$330 to 480 together. Most of that is a guess, as the shoulder bracket has no price yet ([prices](../../ADR-018-v3/shop-prices/README.md)). The PHU25 has to be bought then in any case, tested or not.

If a joint is here before the metal is ordered, it is tried first, as it costs nothing but the hour.

**What it does not tell:** how much heat the metal takes, whether the joint swings with a load on it, and how the brake lasts. The arm shows that, stretched out over foam with 2 kg.

## Where the figures are from

| Script | What it prints |
|---|---|
| [`poses.py`](poses.py) | the weight by pose, what each limit lifts, the friction table; draws `lifting.png` |
| [`warm.py`](warm.py) | the warmth with friction, by the sum in `sim/heat.py`, which has the friction too since 2026-12-31; the metal as a heatsink; friction that falls with warmth; how long either motor holds with the brake open |
| [`hour.py`](hour.py) | the hour of pushing on a table, and what the same motor does in the arm |
| [`balance.py`](balance.py) | what a balance spring at the shoulder would take off motor and brake |
| [`creep.py`](creep.py) with [`joint.c`](joint.c) | the drive's loops, creeping, standstill, the small step down, the brake opening; draws `creeping.png` |

The swing was reckoned a second time by the master coordinator, without friction, with the same result.

1. [Harmonic Drive, SHF and SHG catalogue](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmonic_shf_shg_catalog.pdf), pages 22 and 87 to 91
2. [Harmonic Drive, an older SHF and SHG catalogue](https://www.slideshare.net/Electromate/harmonic-shf-shgcatalog), tables 38 and 39, read as extracted text only
3. [Harmonic Drive, SHA manual](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmoninc_sha_catalog.pdf), pages 1-10, 1-14, 1-15 and 2-12
4. DLR, friction measured on gears of this kind: [2018](https://elib.dlr.de/120472/), [2019](https://elib.dlr.de/128180/)
5. EYOU: spec sheet v1.15, page 2; user manual v1.27, pages 26 to 37 and 88; communication manual v1.12, pages 186 to 219
6. [Harmonic Drive, CanisDrive-A](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Dokumentation_Vorgaengerversionen/Harmonic_Drive_CanisDrive-A_EN_1070431.pdf), the tables for sizes 14A to 20A: 36, 45 and 90 N·m at a ratio of 100
7. EYOU: EC arm manual v1.1, its first safety rules and its table of daily checks; reach, weight and load from the spec sheet and the drawing, in [`joints.md`](../../../joints.md#an-arm-to-compare-with-eyous-ec05)
8. [DGUV, axes that carry a weight](https://publikationen.dguv.de/widgets/pdf/download/article/4334), page 9
