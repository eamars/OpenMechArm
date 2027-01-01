# ADR-006: the motor at the shoulder

- **Asked:** Which motor does the shoulder get, EYOU's PHU20 or the larger PHU25?
- **Came out:** The PHU20 for this run; it is ordered. It is enough for the jobs on record, but with a 2 kg part in the gripper and the arm stretched out it stands at its rated torque, 50 N·m. The PHU25 is hard to source.
- **When:** 2026-12-27
- **Subject:** Joints and stops

**Decided: the PHU20 for this run** (owner, 2026-12-27: "On the selection of motors, PHU-20 will become the top candidate as the PHU-25 is hard to source. We may going to switch to PHU-25 later but not in this run."). It is the motor that is drawn, and the one in
the parts list and in `arm/arm.toml`: two of them, at base and shoulder. All six motors can be bought as listed. **Ordered (owner, 2026-12-30):** all six joints as the parts list names them, the two PHU20 among them.

**What would open it again:** a realistic date for a PHU25 from a shop, for a later run; a brake that holds less than 50 N·m while the PHU25's holds more; a load over 2 kg; or a longer arm. The shoulder is then drawn again; what that takes stands below, under "What a PHU25 costs". This page keeps the comparison for that day. **The owner, 2026-12-30, with all six joints ordered:** "PHU-20 is decided for now, but I also quoted the availability for PHU-25 so the option is still on the table."

**Weighed again under load, and kept (owner, 2026-12-31):** "Yes, keep the PHU-20 at the shoulder at this stage." They had asked whether the risk is high enough to cancel it for a PHU25. It is not, by the master coordinator's weighing. The PHU25 is also short in the shops. A reader of the project would rather hang a load on one joint for an hour first. The owner does not intend that at this stage: the risk is understood and designed for first, then tested, and where room is needed it is built in, not left to the quality of the motor ([how much room there is](../../dfmea.md#the-shoulders-motor-phu20-or-phu25)). [The risks of both](../../dfmea.md#the-shoulders-motor-phu20-or-phu25), and [the facts](under-load/README.md): friction, warmth, starting, creeping and the brakes. Once the joints are here, one of them [pushes for an hour on a table](under-load/README.md#an-hour-of-pushing-how-warm-the-motor-gets), with no load hung on it; the metal does not wait for that (2027-01-01).

**What the choice means for the arm**

- **For the jobs on record the PHU20 is enough,** at about half of what EYOU allows.
- **At the 2 kg the arm promises it has no torque to spare.** With a 2 kg part in the gripper and the arm stretched out, the shoulder stands at its rated torque; with all the weight the skin may add, at 107 %. That rating is for turning without a pause. Standing still, the motor's warmth
  counts, and there it has 25 degrees in hand after [a small step down](under-load/README.md#with-the-brake-open), and none without it.
- **So weight counts on the upper arm, the forearm and the tools.** Margin at a joint cannot be added later without a new motor and two milled parts.
- **The load stays at 2 kg** (owner, 2026-12-26).

**What had been recommended:** the plain PHU25H-110, ratio 101, with brake, for its torque: it stands at 59 and 63 % where the PHU20 is at 100 and 107. Not the F, for the reasons below. It is hard to source.

![The larger motor needs the shoulder 10 mm higher; and what the shoulder has to carry, against what the motors are rated for](shoulder-motor.png)

## What EYOU's figures mean

| | What it is for | PHU20 | PHU25, both |
|---|---|---|---|
| Rated torque | turning without a pause at 20 turns a minute, for 10,000 hours | 50 N·m | 84 N·m |
| Average load | the mean over a job. Above it the grease ages early and the teeth wear | 61 | 133 |
| Start and stop | each time it speeds up or slows down | 102 | 194 |
| Momentary | an unforeseen knock | 182 | 351 |

**A joint that stands still does not wear its gear.** What counts then is how warm the motor gets.

## The margin at 2 kg

Sums and simulation; nothing is measured.

| | PHU20 | **PHU25, plain** |
|---|---|---|
| **The jobs on record,** with 2 kg in the hand all the time | | |
| Average for the gear: a print, ten shells, the hardest short job | 27, 25 and 33 of 61 N·m | the same, of 133 |
| Most while moving | 41 of 102 N·m | 43 of 194 |
| The gear's life in a print, by the usual formula for these gears | hundreds of times the 10,000 hours | more still |
| **Stretched out, standing still** | | |
| 2 kg on the flange | 45 N·m, 90 % of rated | 54 % |
| The gripper with a part of 2 kg | 50 N·m, **100 %** | 59 % |
| The same with all the weight the skin may add | 53 N·m, **107 %**, and 87 % of the average allowed | 63 and 40 % |
| The motor inside, of its own rated torque: to hold that, and to lift it slowly | 62 and 89 % | 33 and 47 % |
| **Warmth,** housing over the room, 60 °C allowed | | |
| Stretched, 2 kg on the flange, for good, under the skin with its three fans | 33 °C, or 44 if things go badly | 28 |
| Stretched, gripper with 2 kg, the same | 37 °C, or 50 | 30 |
| The gripper's case without any fan | 58 °C, or 78 | 48 |
| **What the stretched arm may still gain,** 2 kg on the flange: on the upper arm, or on the forearm | | |
| until the rated torque | 3.4 or 1.2 kg | 26 or 9 kg |

- **Warmth no longer speaks for the PHU25.** These are the figures of the corrected sum ([`accuracy.md`](../../accuracy.md#heat)). The older one had 55 and 66 °C for the PHU20 under a skin and 38 and 43 for the PHU25: it took 40 W for the PHU20's winding, where the maker's rating of the motor inside gives some 16.
  The PHU25 is reckoned here with its own motor in a housing no larger than the PHU20's, so it is a little cooler still. **All of them leave the gear's friction out:** with it the PHU20's motor may switch itself off within the hour in a stretched hold, a PHU25's after 80 minutes at the earliest ([under load](under-load/README.md#with-the-brake-open)).
- **What speaks for it is the torque:** the lines above on what the stretched arm holds stand as they are.
- **A long stretched hold ends its move with a small step down,** whichever motor it is (2026-12-31; until then it was to go onto the brakes, which are the last resort by the owner's word). The gear's friction then carries a part of the arm, and the shoulder's board likes it better too: 61 to 64 °C and not 68 to 78 ([how](under-load/README.md#with-the-brake-open)).
- **On the forearm the elbow ends the growth long before the shoulder:** it leaves 0.1 kg for forearm and wrist ([`mechanics.md`](../../mechanics.md)). A PHU25 does not change that.

## What the jobs feel of it otherwise

| | PHU20 | PHU25, plain | PHU25-F |
|---|---|---|---|
| The tool gives under 10 N, up and down / sideways | 0.10 / 0.170 mm | 0.08 / 0.168 | 0.08 / 0.172 |
| Slowest two vibrations, 2 kg, working pose | 16.5 and 17.3 a second | 16.6 and 19.0 | 16.4 and 19.0 |
| Its bearing against tilting, worst move | 14 of 141 N·m | 14 of 243 | 14 of 156 |
| Into its hard stops, of what its gear stands | 87 % | 55 % | 55 % |
| The shoulder alone turning, the tool against something hard: from what speed on a limit is met | **36°/s, its own gear.** It is set to 50; the jobs turn it at up to 42 | 62°/s, the elbow's gear | 63°/s, the elbow's gear |
| All three big joints at once against something hard | about 26°/s, the shoulder's gear | 30°/s, the elbow's gear | the same |

**Neither the stiffness nor the bearing is a reason.** The knock is half a one: with several joints turning at once the elbow is hardly better off than the shoulder was.

## Why not the F

- **It brings one number: the torque at the shoulder,** true to ±1.1 N·m, about 0.2 kg in the hand with the arm stretched out. It feels a push sooner than the motor's current does, but only one that turns the shoulder. No planned job uses it, and with one such joint of six the arm cannot be led by hand.
- **An "active brake" is not in EYOU's papers.** The brake is the same on all of them: a spring holds it, power opens it. It is for standing still.
- **It costs:** a third less against tilting than the plain one, 0.5 kg, 12 mm, a pocket in the upper arm for eight screw heads that stand 6 mm out of its front, a sensor to be zeroed without load, and one more fault that can stop the arm. EYOU warns that too much push along or across its axis breaks the sensor. Our hard stops stay at 44 % of that.
- **What the papers do not say:** how far the sensor drifts with warmth, and how much a sideways load falsifies it. Both matter most at a shoulder.
- **If the shop sells only the F, take the F.** It passes the same sums, and its sensor can stay unused.

## What a PHU25 costs

| | PHU20 | PHU25, plain | PHU25-F |
|---|---|---|---|
| Price | 2,480 CNY | 2,680 CNY, as quoted to the owner on 2026-12-26 | 3,180 CNY |
| Weight, with brake (EYOU's sheet) | 1.74 kg | 2.61 | 3.14 |
| Size | Ø90 x 86 mm | Ø110 x 94 | Ø110 x 106 |

- **It is hard to source** (owner, 2026-12-27); no date for one is on record.
- **The base does not notice the weight.** It sits almost on the base's own axis: 59 of 141 N·m on the base's bearing, and 87 % at its hard stop, with all three.

**What is drawn again,** none of it bought or ordered:

| | |
|---|---|
| Milled, and through CAM again | **two parts:** the shoulder bracket and the upper arm |
| Printed | the carrier of the board behind the shoulder, and the wire clamps there |
| Height | the shoulder's axis 10 mm higher, 201 mm. At today's height the motor would cut 5 mm into the bracket's foot. The print area stays in reach |
| Screws | 28 x M4 instead of M3, a size the arm does not have yet. They grip about twice as hard, and are asked for about twice as much |
| Limits in the drive | the lifting torque goes from 66 to about 80 N·m, as the larger rotor needs 4 of the 66 itself. The change-over at the rear stops is summed again |
| Stays | base, elbow, forearm and wrist as they are; the board itself: both motors have their sockets where the PHU20 has them, only 8 mm further back (20 with the F); its wires, the fuse and the supply; the 13 mm bore |

What hangs on that bracket goes up with it.

## What the PHU20 costs

It saves 200 CNY and the redrawing, and is a sound choice for the jobs on record. The arm has no torque to spare at the shoulder when it holds 2 kg in the gripper far out, and every gram of skin and tool counts there. Changing later means another motor and both milled parts bought a second time.

## Where the figures are from

- **[`margin.py`](margin.py)** prints the margin at 2 kg and the jobs. The jobs' paths are those of `python sim/turns.py`.
- **`sim/dynamics.py`** with `loads`, `stiffness`, `stops` and `crash`, and `sim/heat.py`: run on a copy of the arm with [the two candidates](candidates.toml) at the shoulder, still at today's height.
- **EYOU's papers** in [`Hardware/vendor/manuals`](../../../Hardware/vendor/manuals/): spec sheet v1.15, user manual v1.27 (chapter 1.4 says what each torque means).
- **Drawings and models of both PHU25,** fetched on 2026-12-26 from EYOU's public share, `PHU产品发布包/8、3D压缩模型` and `9、2D外形图`. They come into `Hardware/vendor` if a PHU25 is chosen one day.
- **Current, plugs and wires:** electronics. **Protocol and sensor:** software. Both on 2026-12-26.
