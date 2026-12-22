# 002: Base and foundation

- Status: **decided 2026-12-21; one check still open.**
- Decided by the owner, 2026-12-21:
  - **the arm is bolted to a wooden bench;**
  - **the spare RU124 bearing is kept in reserve**, not built into the base.
- Still open: J1's tilt stiffness, the number that says whether the reserve is ever needed.
- **Closes when** one of these gives it, and it is written here with what it means for the RU124:
  EYOU's answer to question 10 of [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md),
  or a bench measurement on the real joint (a known weight on a known lever, a dial indicator on
  the output: about an hour).

## What the base has to do

From the sizing check ([`README.md`](../README.md)): with the arm stretched out and 2 kg in hand,
the base sees the arm's weight (8.3 kg, 81 N) and a tipping moment of **28 N·m**.

1. **Not break.** J1's own output bearing allows 141 N·m: 5 times the load.
2. **Not tip.** With hold-down bolts 250 mm apart, 28 N·m is about 110 N per bolt. Four M8 bolts
   through the bench top, with a backing plate or large washers underneath, carry that many
   times over.
3. **Not flex**, for accuracy work. Every bit of tilt at the base is multiplied by the arm's
   reach, and no encoder sees it. This is the only one of the three that is in question.

## The owner's RU124

A THK RU124 crossed-roller bearing, prepared earlier for OpenAutoTurret: 80 mm bore, 165 mm
outside, 22 mm thick, about 2.6 kg *(from memory of THK's catalogue; check against the part)*.
The owner's idea: put it under the arm to spread the load.

**For strength it is not needed.** J1 already has 5 times the tipping load in hand, and the bench
bolts far more.

**For stiffness it could help, and that is the real reason to consider it.**
- EYOU does not publish its bearings' tilt stiffness. Harmonic Drive's bearing of the same size
  class (pitch circle 70 mm) is listed at about 2.5×10⁵ N·m/rad *(a class figure from memory,
  not EYOU's)*.
- At that stiffness, 28 N·m tilts J1's output by about 23″, which lowers the tool by about
  **0.08 mm** at 680 mm.
- That is the largest flex in the arm that no encoder sees, and it is close to the whole 0.1 mm
  printing target. A bearing with a 124 mm pitch circle would be several times stiffer.
- It is also repeatable: the same pose and load give the same sag. So the calibration of stage 6
  can model it and take most of it out without any extra part.

**What it costs.**
- **Two stiff bearings on one axis fight each other.** J1's bearing and the RU124 would both try
  to set the turntable's axis. If their faces are 0.02 mm out of parallel across J1's 70 mm
  output, that is 0.3 mrad; forcing two bearings of that stiffness together by 0.3 mrad takes
  about 70 N·m, half of what J1's bearing allows, before the arm carries anything.
- **So it cannot simply be added.** The RU124 must carry all the load, and J1 must pass only its
  turning torque through a thin flex plate that is stiff in twist and soft in tilt. That is three
  more precision parts: a bearing seat in the pedestal, a turntable, and the flex plate.
- **Friction.** A crossed-roller bearing sticks before it slides (the turret measured breakaway
  at 6 to 18 times the sliding friction). J1 is geared 101:1 and can overpower it, but the flex
  plate sits between J1's encoder and the turntable, so the friction leaves a small error the
  encoder cannot see.
- About 30 mm more height. It would be the hardest mechanism in a build that otherwise has none.

**The softer link is probably the bench.** Wood creeps and moves with humidity, and a bench top
rocks under a tipping load. The RU124 does nothing for that. What does: fix the work (the print
bed, the trickler station) to the same metal base as the arm, so that the bench moving moves both
together.

## Recommendation

- **Do not build the RU124 in now.** Keep it in reserve.
- **Design the base so the bench does not matter:** one metal base that carries both the arm's
  pedestal and the work area.
- **Get the number first:** question 10 to EYOU, or the bench measurement. If J1's tilt turns out
  to cost more than calibration can remove, the RU124 turntable replaces the pedestal's top and
  the shoulder bracket's foot; the rest of the arm does not change.
- **The cost of waiting:** if the RU124 is wanted after the first CNC order has shipped, its three
  parts are a second order.
