# 020: How the finished arm is measured once

- **Status:** study, 2026-12-23, parked by the owner the same day. The sums are done, nothing is drawn or built. Section 7 lists what it proposes.
- **Asked by the owner:** the study that [`018`](018-tolerances.md) leaves open. Machining and EYOU's own tolerances leave the tool about 1 mm off; measuring
  the arm once takes that out. With what, at which poses, what stays, and does the metal need anything for it?
- **Closed when** the owner has taken or dropped the proposals of section 7.
- Sums: `python arm/measuring.py` (about a minute).

## 1. The answers

| Question | Answer |
|---|---|
| With what? | **A steel ball on the arm touches three steel balls on a plate.** Both sides are metal, so the touch closes a circuit. No probe, no camera, no laser |
| How? | The arm creeps up to a ball from many sides, and at each touch the six joints' angles are read. About 240 touches, which it does by itself in half an hour *(estimate)*. A fit finds the one arm that explains them all |
| What stays? | **0.03 mm over the whole plate instead of 0.53, and 0.01 over a 60 mm print instead of 0.16,** by the sum. Count on 0.1 until the real arm has shown better: small arms that others measured this way ended at 0.2 to 0.3 mm (section 5) |
| How do I know it worked? | Forty of the touches are kept out of the fit. If they miss by 0.015 mm, the arm is as good as this page says. Up to 0.03, count on 0.1 over the plate. More than that, and something is wrong that this page does not know. **One thing they cannot show:** a wrong scale. So the distance between two balls is measured with a calliper |
| Does the metal need anything? | **No.** The stick goes onto the tool flange like any tool, and the plate finds its place, to a millimetre, on the base's two reference pins, which are drawn already |

![The arm touches a ball with its own, from the side and close up](020/touching.png)

*The arm as it is in the CAD. Red: the balls. Blue: the plate with its posts, and the stick on the tool flange. The two small orange pins behind the plate are the base's
reference pins.*

## 2. Why it works

- **At a touch one thing is known exactly:** the two balls' centres are 10 mm apart, the sum of their radii. Bearing balls are round to a thousandth
  *(memory)*, so they are the ruler.
- **Each touch is one equation** between the six angles and the arm's lengths, tilts and zeros. One tells little. Some hundreds, from every side
  and with the wrist turned every way, leave only one arm that fits.
- **Nobody has to know where the balls are.** The fit finds that too. Only one length has to come from outside, and a calliper gives it.
- **The gears do not matter.** The angle is read behind the gear, on the output's own encoder. What the gear does is not in it.
- **Tolerances help.** The fit starts from the drawing and knows how far off each size may be (018). What the touches do not show stays as drawn.

## 3. What each part of it buys

Sixty arms for each line, made on the computer with the tolerances of 018, measured there, and then sent to where a print goes.

![What measuring the arm once leaves](020/what-is-left.png)

| The farthest the nozzle is off, usual arm (worst in twenty) | Over a 60 mm print | Over the whole plate | Over it, leaning 30° | The forty touches kept out miss by |
|---|---|---|---|---|
| Not measured | 0.16 mm (0.27) | 0.53 (1.05) | 0.75 (1.37) | |
| **Three balls, 200 touches, a calliper** | **0.011 (0.018)** | **0.029 (0.045)** | **0.047 (0.071)** | 0.011 |
| One ball | 0.019 (0.039) | 0.060 (0.135) | 0.077 (0.145) | 0.012 |
| Three balls, no distance known | 0.021 (0.037) | 0.061 (0.123) | 0.075 (0.127) | 0.011 |
| Three balls, the distance known to 0.005 mm | 0.010 (0.016) | 0.024 (0.038) | 0.044 (0.064) | 0.011 |
| A fourth ball, higher up | 0.012 (0.018) | 0.029 (0.045) | 0.047 (0.070) | 0.011 |
| 50 touches | 0.019 (0.029) | 0.046 (0.070) | 0.089 (0.134) | 0.018 |
| 100 touches | 0.013 (0.022) | 0.033 (0.047) | 0.056 (0.088) | 0.012 |

- **The calliper halves what is left over the plate,** and nothing else shows that it is missing: without it the touches agree just as well. A better
  ruler than a calliper buys almost nothing.
- **Three balls are enough.** A fourth changes nothing.
- **200 touches.** Below 100 it gets worse, mostly for leaning prints.
- **Beside the plate it holds too:** a third of a turn round the base, where nothing was measured, the nozzle is off by 0.05 mm (0.07).
- "Not measured" is more than the 0.41 mm of 018 over the plate, as sag, encoders and a nozzle that is not known to the last millimetre are in it as well.

## 4. What could spoil it

The usual arm. Each line makes one thing worse and leaves the rest as it was.

| If this is worse than taken | Over a 60 mm print | Over the whole plate | The forty miss by |
|---|---|---|---|
| The touch is noticed up to 0.05 mm late, not 0.005 | 0.013 mm | 0.035 | 0.020 |
| The arm warms by 10 degrees while it is measured, not 3 | 0.011 | 0.034 | 0.020 |
| The output encoders are 60 arc seconds wrong once a turn, not 10 | 0.015 | 0.041 | 0.014 |
| The same, and the fit does not look for it | 0.025 | 0.066 | 0.021 |
| The encoders are 20 arc seconds wrong five times a turn, not 5 | 0.029 | 0.064 | 0.018 |
| The output bearings wander 0.01 mm over their seats, not 0.003 | 0.021 | 0.062 | 0.030 |

- **The touch may be crude.** A late touch is late every time, and the fit finds how much. So a bare contact will do, with no bought probe.
- **What limits the arm is EYOU's part:** bearings and encoders. Nothing on this page makes those better. But the forty touches show it when they are bad.
- **It eases one condition of the joint order.** [`014`](014-printing-loads-and-accuracy.md) calls encoder errors of tens of arc seconds a reason to wait. An error that goes
  once or twice round with the turn and comes back the same is found and taken out here, up to 60 arc seconds. A fast one is not.

## 5. Why not to trust 0.03 yet

- **The sum only holds what was put into it.** The arms were made with errors that seemed likely, and two that the fit does not know about. A real arm has more.
- **What others reached:** a small ABB arm measured with three balls went from 2.6 mm to 0.2 as a rule and from 6.3 to 0.5 at worst, checked with a laser on 506
  poses. It used three dial gauges on the arm in place of a contact, about $5,000 in all. A Franka arm went from 7.8 mm to 0.35 with a ball on the arm,
  moved by hand in two printed sockets.
- **Their test was harder.** Theirs counts the whole error over all those poses. Ours counts what is left over one plate after the plate has been found, which is what a
  print sees.
- **Why this arm may do better anyway:** its angles are read behind the gears, and its sag is small, known to about a third, and fitted as well. That is a reason to
  hope, not a result.
- **So the figure to plan with is 0.1 mm** *(a judgement, between our sum and their results)*, and the forty touches decide.

## 6. When, and how often

1. **After the build, once.** The arm stands enabled for two hours first, as it takes that long to be warm through ([`017`](017-heat.md) §6).
2. **Each tool once,** and after each change if it has to be true: it touches one ball, upright and leaning, which finds its tip. A nozzle is metal and closes
   the circuit too. If the plate has been away since, the stick touches each ball a few times first.
3. **A quick check after a crash or every few months:** a dozen touches. A zero that slipped by 0.01° puts the tool 0.06 mm off (014 §3), five times what a
   touch misses by. If they fit, nothing moved.
4. **All of it again** when a bar, a wrist part or a joint has been off ([`011`](011-machining-balance.md) §5).

## 7. What this study proposes

| # | Proposal | Touches |
|---|---|---|
| 1 | **The ball plate:** aluminium, about 280 × 250 × 10 mm, three posts with a Ø10 bearing ball each, 60 mm above the bench, 200 and 242 mm apart. A printed tongue at its back goes over the base's two reference pins and puts it within a millimetre, which is all the first touches need. **Tongue and feet are plastic:** the pins are earthed, and nothing but a touch may join the plate to earth. It is held down so that it does not move while the arm is measured | one more flat part on the metal order, one clamping |
| 2 | **The stick:** a Ø10 ball on a steel rod, 100 mm out and 40 mm to the side of the flange's middle, on the usual tool plate with three hand screws. To the side, so that turning the last joint moves it | a tool |
| 3 | **One input** on the bench that sees the plate joined to earth. The arm's earth wire closes the circuit, so there is no wire on the arm | the CAN adapter's or the controller's board, which is the owner's |
| 4 | **The program:** creep at 2 mm/s, read the six output angles at the touch, back off. The fit is the one in [`arm/measuring.py`](../arm/measuring.py) | the controller, when it is written |
| 5 | **Nothing in the arm's metal** | |
| 6 | With the first joint on the bench: a ball on its output touches a fixed ball fifty times, and the spread of the angles shows how good a bare contact is. The output is turned under a dial gauge, which shows how far its bearing wanders | the bench list of [`009`](009-next-steps.md) |

**For the owner to decide:** the ball plate and the stick (1 and 2). Recommended. No part of the arm depends on them, so nothing waits for the answer: they are drawn with the other shop
drawings, in step 8 of 009.

## 8. What this rests on

| Taken as given | From |
|---|---|
| The arm's errors: the list of 018 §3, and EYOU's own 0.3 and 0.5 mm | 018 |
| One count of the output encoder: 2.5 arc seconds | EYOU's manual, as 014 has it |
| The encoders' own error: 10 arc seconds once a turn, 5 twice, 5 five times | **assumed.** Question 4 to EYOU |
| The output bearings wander 0.003 mm over their seats, twice a turn | **assumed.** EYOU does not publish it |
| Sag through bearings and metal, within 30 % of the sum | 014 |
| A bare touch of steel on steel is noticed within 0.005 mm | **assumed.** No source found. Ten times worse still works (section 4) |
| A calliper is good to 0.03 mm over 200 mm | *(memory)* |

Not in it: the way from one touch to the next was not tested for collisions, only the touches themselves. The sag was taken with the hotend on the arm, also while
the lighter stick is on it. The plate and posts are not drawn, and how a ball is held
on its post so that it conducts is open.

## Sources

- Gaudreault, Joubair, Bonev: ["Self-Calibration of an Industrial Robot Using a Novel Affordable 3D Measuring Device"](https://pmc.ncbi.nlm.nih.gov/articles/PMC6210369), Sensors 2018. The ABB arm, three balls 300 mm apart.
- Franzese and others: ["MUKCa: Accurate and Affordable Cobot Calibration Without External Measurement Devices"](https://arxiv.org/html/2503.12584v1), 2025. The Franka arm. Its distance too was taken with a calliper.
