# ADR-006: the motor at the shoulder

**Status:** open, for the owner to choose. **Closed** when the parts list and `arm/arm.toml` say what was chosen.

**Recommended: the plain PHU25H-110, ratio 101, with brake. Not the F.** The shoulder is the weakest of the six joints, and the plain PHU25 ends that. The F adds a sensor that no planned job uses, and gives up a third of the bearing for it. If the shop sells only the F, take the F: it passes the same sums, and its sensor can stay unused.

**The other five motors can be bought at once:** one PHU20 for the base, the PHU17 and the three PHU14. None of them carries more or less with another motor at the shoulder.

![The larger motor needs the shoulder 10 mm higher; and what each joint can hold](shoulder-motor.png)

## The three beside each other

With today's arm and 2 kg in the hand. Sums and simulation; nothing is measured.

| | PHU20, as drawn | **PHU25, plain** | PHU25-F |
|---|---|---|---|
| Holding the stretched arm, of its rated torque | 45 of 50 N·m, **90 %** | 45 of 84, **54 %** | the same |
| The same with all the weight the skin may have | 97 % | 58 % | 58 % |
| Heaviest thing in the hand, by the shoulder's rated torque | 2.7 kg | 7.6 kg. The elbow ends it at 5.0 | the same |
| Hitting something hard: from what speed on a limit is met. The shoulder is set to 50°/s | **36°/s, its own gear** | 62°/s, the elbow's gear | 63°/s, the elbow's gear |
| Running into its hard stops, of what its gear stands | 87 % | 55 % | 55 % |
| Its bearing against tilting, worst move | 14 of 141 N·m | 14 of 243 | 14 of 156 |
| Holding stretched for good, under a skin: its housing over the room, 60 °C allowed | 55 °C. 116 if all goes badly | 38 °C. 73 if all goes badly | not summed, much the same |
| The tool gives under 10 N, up and down / sideways | 0.10 / 0.170 mm | 0.08 / 0.168 | 0.08 / 0.172 |
| Weight, with brake (EYOU's sheet) | 1.74 kg | 2.61 | 3.14 |
| Size | Ø90 x 86 mm | Ø110 x 94 | Ø110 x 106, and screw heads 6 mm out of its front |
| Bore for the wires | 13 mm | 13 | 13 |
| Price | 2,480 CNY | not in our papers. About 1,000 more, as noted on 2026-12-24 | 3,180 CNY |

**The warmth is the least certain line.** EYOU does not say what a motor's winding loses. Taken: 40 W for the PHU20 and 55 W for the PHU25, each at its rated torque.

## What it opens, and what comes next

- **Today the PHU20 is enough** for the 2 kg asked. It passes every check. What it lacks is margin, in all three ways a joint can fail: load, warmth and a knock.
- **With the PHU25 the next joint at its limit is the elbow:** by its rated torque at 5.0 kg. The wrist follows at 5.6.
- **That is not yet a 5 kg arm.** Its hard stops hold at today's speeds with up to 3 kg. Above that the speed limits have to go down, or the stops be made anew.
- **The base does not notice.** The heavier motor sits almost on the base's own axis: 59 of 141 N·m on its bearing, and 87 % at its hard stop, with all three.
- **Sideways nothing is won.** That give is the base joint's.

## What the F brings

- **One number: the torque at the shoulder,** true to ±1.1 N·m. With the arm stretched out that is about 0.2 kg in the hand. It feels a push sooner than the motor's current does, but only one that turns the shoulder. With one such joint of six the arm cannot be led by hand.
- **An "active brake" is not in EYOU's papers.** The brake is the same on all of them: a spring holds it, power opens it. It is for standing still.
- **It costs:** a third less against tilting than the plain one, 0.5 kg, 12 mm, a pocket in the upper arm for its screw heads, a sensor to be zeroed without load, and one more fault that can stop the arm. EYOU warns that too much push along or across its axis breaks the sensor. Our hard stops stay at 44 % of that.
- **What the papers do not say:** how far the sensor drifts with warmth, and how much a sideways load falsifies it. Both matter most at a shoulder.

## What has to be drawn again for a PHU25

Nothing of it is bought or ordered.

| | |
|---|---|
| Milled, and through CAM again | **two parts:** the shoulder bracket and the upper arm |
| Printed | the carrier of the board behind the shoulder, and the wire clamps there |
| Height | the shoulder's axis 10 mm higher, 201 mm. At today's height the motor would cut 5 mm into the bracket's foot. The print area stays in reach |
| Screws | 28 x M4 instead of M3, a size the arm does not have yet. They grip about twice as hard, and are asked for about twice as much |
| Limits in the drive | the lifting torque goes from 66 to about 80 N·m, as the larger rotor needs 4 of the 66 itself. The change-over at the rear stops is summed again |
| Stays | base, elbow, forearm and wrist as they are; the board itself: both motors have their sockets where the PHU20 has them, only 8 mm further back (20 with the F); its wires, the fuse and the supply |

The camera yoke hangs on that bracket. It is not finished, and follows the choice.

## What the other way costs

**Staying with the PHU20** saves about 1,000 CNY and the redrawing. The shoulder then stays at 90 % and more, may need a fan for long holds, and its gear is what a knock at full speed can break. Changing later means another motor and the two milled parts bought a second time. So if it is to be changed at all, now is the cheapest moment.

## Where the figures are from

- **Sums:** `arm/sizing.py`, and `sim/dynamics.py` with `loads`, `stiffness`, `stops` and `crash`; `sim/heat.py`. Run on a copy of the arm with [the two candidates](candidates.toml) at the shoulder, still at today's height.
- **EYOU's papers** in [`Hardware/vendor/manuals`](../../../Hardware/vendor/manuals/): spec sheet v1.15, user manual v1.27.
- **Drawings and models of both PHU25,** fetched on 2026-12-26 from EYOU's public share, `PHU产品发布包/8、3D压缩模型` and `9、2D外形图`. They come into `Hardware/vendor` with the choice.
- **Current, plugs and wires:** electronics. **Protocol and sensor:** software. Both on 2026-12-26.
