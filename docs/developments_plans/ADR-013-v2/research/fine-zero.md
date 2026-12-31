# The probe sets the zeros fine: software's trial

- **Asked:** Can the touch probe set the joints' zeros fine, and how many touches does it take?
- **Came out:** Yes for J1 to J5: 18 touches on the base plate, about 5 minutes, bring them to 0.02° and the tool to 0.12 mm in 95 of 100 simulated arms. J6 it cannot: the lock ring's two ends gave that to about 0.15°, the new lock's open stop gives it to 0.05° ([zeroing](../../../zeroing.md)).
- **When:** 2026-12-29
- **Subject:** Zeros and accuracy

By software, 2026-12-29, for the owner's point 11 in ADR-013: "you should use the probe to perform fine zeroing". By sum, with places free in v1's simulator; and through the boards' firmware on v2's metal since (`python sim/fine_check.py`; how it is used is in [`zeroing.md`](../../../zeroing.md#the-touch-probe-sets-the-zeros-fine)). The master coordinator's reading is at the end.

**On v2 with its printed skin** the arm reaches fewer places, and none behind the base is used. By the same sum J4 then comes to 0.03 degrees instead of 0.02 and the tool to 0.13 mm, 0.21 at worst. A plate shifted by 0.2 mm passes for a zero in one case of twenty, the tool then 0.6 mm off; the figures below are the trial's own, without the skin.

**The result:** the probe can set J1 to J5 fine, to 0.02 degrees. J6 it cannot, and a tip beside the axis is a trap.

**The sum:** [`fine_zero.py`](fine_zero.py) prints every figure below but J6's 0.15 degrees, on places that [`probe_touches.py`](probe_touches.py) finds on the drawn base plate.

## 1. The fit

Later touches are held against the arm's own first ones, made right after the six pins, as mechanical proposes. Held against the drawing, J1 would come out up to 1 degree wrong, as the plate's place is loose against J1's seat.

## 2. The touches

18, about 5 minutes with fetching and putting back: 2 on the front strip that put the arm right for the rest, 12 for the fit (front edge, both sides, top), 4 kept out of the fit to bear it out.

## 3. The trial

150 made arms with all tolerances, the probe repeating to 0.015 mm.

| | In 95 of 100 |
|---|---|
| J1 | 0.01° |
| J2 | 0.01° |
| J3 | 0.01° |
| J4 | 0.02° |
| J5 | 0.01° |
| The tool | within 0.12 mm, 0.17 mm at worst |

- **Refused** if any touch misses by over 0.1 mm.
- **With a probe that repeats to 0.05 mm:** 0.05° at worst, at J4, and the tool within 0.25 mm. But touched once, 15 good arms of 100 would be refused. So such a probe touches each place three times and the mean counts: then it is 2 of 100, and what is refused below still is.
- **Never taken as a zero in the trial:** a tip knocked by 0.3 mm, a stylus 0.6 mm longer, a chip of 0.5 mm, the plate shifted by 0.2 mm. What slips through leaves the tool 0.6 mm off at most.

## 4. What it does not see

- **A plate turned under J1:** harmless, as the bench is placed from the plate.
- **J6.** With the tip 9 mm beside the axis, a tip knocked by 0.3 mm passes for a wrong J6 in one case of four, by up to 2 degrees. So the tip stays on the axis. J6 is held against the lock ring's two felt ends at the probe's holder: about 0.15 degrees in the simulator, 0.1 mm at the nozzle.

## 5. What the page does with the result

- **Zeros proved ours by data:** a correction of up to 0.1 degrees is taken and logged; more names the joint, asks for a look at its screws and a yes.
- **After a hall mark:** taken up to what the mark allows. Beyond that, or refused twice: pins.

**The box for the base's new boards,** at -y, loses no place by mechanical's measure, only ways to hold the wrist there. If one whole side were lost, J1 to J5 would come out as exact, but a plate shifted by 0.2 mm would be taken for a zero in one case of three, the tool then 0.3 mm off. The touches are chosen again once the box is drawn.

## The master coordinator's reading

- **Taken as v2's second step of the zero.** It brings the arm back to what the pins gave on the day of the first touches; it cannot be finer than the pins, and it does not replace them at first assembly.
- **The probe's foot keeps the tip on J6's axis.** The idea of holding it 8 to 10 mm beside the axis, so that the probe would feel J6, is dropped on this trial.
- **A probe that repeats to 0.05 mm is still good enough,** so the cheap probes are, as the owner said, if each place is touched three times and the mean counts: otherwise the limit of 0.1 mm would refuse 15 good arms of 100.
