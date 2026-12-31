# ADR-005: the shoulder's hard stop

- **Asked:** How does the shoulder's hard stop take a runaway arm without harming the joint's bearing?
- **Came out:** Two rubber rings on opposite sides of the axis, met at the same moment. The bearing then gets half of what it may; the old stop gave it over 4,000 N, where 2,826 are allowed. The price is travel: -110° to +3°.
- **When:** 2026-12-25
- **Subject:** Joints and stops

**Status:** decided, 2026-12-25, by the master coordinator for the owner, who reviews it.
**Closed,** 2026-12-25: shoulder bracket and upper arm are drawn, a second reader has passed the sum, and `python sim/dynamics.py stops` and `python CAD/loads.py` pass.

**Decided: a pair of stops, and less travel.** Two rubber rings stand on opposite sides of the shoulder's axis. Two keys on the upper arm meet both at the same moment. They turn against each other, so the joint's bearing gets only what the two differ by. The price: the shoulder goes from 3° below level to 20° past upright, and no longer level over its back.

![Both ends of the travel, cut from the drawn parts](two-stops.png)

## Why the old stop could not stay

A runaway is a wrong zero or a program gone wrong: the arm runs into its stop at full speed, 2 kg in hand, with the motor still pushing. The old stop took that on one side of the axis, 44 mm from it. All of its force went sideways through the joint's bearing: over 4,000 N, where EYOU allows 2,826. The ring was squeezed right through as well, but no rubber cures the bearing. A force on one side does that whatever makes it.

## What was compared

In per cent of what EYOU allows, for the arm stretched out, with a gear that loses 10 %. The bearing decides.

| | Travel | Bearing, runaway | Bearing, wrong zero at low speed | What it costs |
|---|---|---|---|---|
| **A.** One stop, much further out, on wings of the upper arm; low torque limit downwards | all of it | 79 to 90 | 66 to 77 | wings that stand out 124 mm from the axis, beyond the skin, where a hand can be caught; hardly any reserve |
| **B.** The old outline with a better shape; low torque limit downwards | all of it | 154 | 123 | does not hold |
| **C.** As A, without a torque limit for each direction | all of it | 118 to 135 | 125 to 155 | does not hold |
| **D. A pair on opposite sides (decided)** | -110° to 3° | **49** | **44** | 9.2 % of the working poses, most of them behind the arm |

**Why a pair cannot have the full travel.** Each key also passes the other end's ring on its way. That would take two pairs, one behind the other. There is no room for it: the screws of the second pair stand in the way of the first pair's keys, which sweep the whole circle.

**What the lost travel means.** 9,257 poses were counted: 5 % are lost in front of the arm, 6 % at its sides, 18 % behind it. Behind, the base joint turns the arm round instead. Every job in the simulator still runs; the furthest any of them leans back is 100°.

## The limits that belong to it

The stop holds only with these set in the drive (`arm/arm.toml`, J2):

- **Speed 50°/s.** The jobs need 43 at most.
- **Torque 33 N·m** going down, always; both ways from 5° before upright and all the way back (behind -85°; the 66 returns in front of -80°); and as long as the angle is not known. The drive wakes up with it. One exception, for lifting only: with its zero in doubt the shoulder may lift with 40 while gravity itself says that the upper arm lies within 45° of level, as the arm with a tool on needs 35 there ([ADR-016](../ADR-016-safe_zero/README.md)). The rear stops are 55° away from that at the least, and both processors look for themselves.
- **Torque 66 N·m** only for lifting in front of that. The arm needs 59 there, 25 to come forward from behind, 18 to be held behind.

**The worst case is a 66 that is not taken back.** Then a runaway into the rear stops winds the gear to 150 % of what it takes, and 172 % if the gear lost nothing. Going slower does not help, as the motor's push does it. So the controller lowers the limit on the way back, reads it back by -95°, and stops the arm if it is not there.

**What these limits do not cover by themselves: a wrong zero at the rear.** Controller and watch both go by the angle the joint says. The 66 has to be gone at -95° and the rear rings are met no earlier than -115°, so with a zero far enough off the shoulder could meet its rear stops with the 66 still on: from 18.6° on if it also keeps the 66 where it should have given it back, and from 25° on by the wrong zero alone. So the shoulder gets its 66 only after gravity, as the boards on the links feel it, agrees with the joint's angle within 8°. In doubt the arm stays on its brakes, and only a person can switch it on, with the low torque, to look for the zero pin ([ADR-002](../ADR-002-software_stack/README.md), section 2). The boards may sit crooked too: up to 15.9° can go unnoticed on 997 arms of 1000, and 24° if every error were at its worst at once. Shown in simulation only: `python sim/limits_check.py`.

## What the stop takes

With the corrected sum: the elbow at every angle, each hit followed until it is over, the worse of the two rings either way, rubber 30 % softer or harder than assumed. The arm weighs what is on it as drawn, with our boards, the wrist camera and the printed skin.

| | Rings squeezed, 60 % at most | Gear | Bearing |
|---|---|---|---|
| Front, with the limits above | 53 % | 87 % | 50 % |
| Rear, with the limits above | 48 % | 83 % | 45 % |
| Front, if the gear loses nothing | 54 % | 94 % | 57 % |
| Front, rings met 1 mm apart instead of 0.5 | 56 % | 93 % | 74 % |
| Front, 1.5 mm apart | 59 % | 99 % | 97 % |
| Front, one ring missing | 75 % | 94 % | **230 %** |

- **The second reader** wrote a sum of their own and a hand sum of the energies, and came to the same figures for the stretched arm. They found that the bent elbow is worse for the rear stop, that the arm bounces and is pushed in again, and that the first limits (65°/s, 40 N·m behind) left almost nothing. All of that is in the sum now, and the limits came down.
- **Left out, on the safe side:** what the arm itself gives, and all friction. **Assumed:** how stiff the rubber is and that it gives back at most 80 % of its push. One ring squeezed in a vice settles the first.
- **Not known: a power cut on the way down.** The arm falls until the brake bites. Without any friction the shoulder's stop still holds that (96 %), but the elbow's gear would be wound to 158 %. How fast the joints really fall is measured on the bench ([`todo.md`](../../todo.md), section 3).

## What the rear key passes on its way

It sweeps low over the base. When the base stands turned to the side, the base's own stop ring lies under it. So both keys end 55.5 mm from the axis: 1.5 mm over that ring. `python sim/check.py` turns base and shoulder together and looks for this; `CAD/travel.py`, one joint at a time, could not see it.

## Both rings met together

They have to be met within 0.5 mm of each other. Nothing is made to fit for that:

1. The outside and the wall of six rings are measured. The two most alike are used, and the thickest place of each points to the shoulder's axis. The design is the same after half a turn, so then both ends match.
2. The threads and the keys' faces have their own tolerance ([`accuracy.md`](../../accuracy.md)): together at most about 0.25 mm of the 0.5.
3. Checked with the upper arm on, at both ends: a loose piece of metal 0.5 mm thick lies on one key, a piece of paper on the other, and the arm is pushed gently until it stops. The metal has to be the one that is held fast. Then the two change places. If the metal stays loose once, the ring is turned or another one taken. Only then are they glued. The check is done again whenever the upper arm has been off.
