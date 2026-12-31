# Does measuring the arm once take away what a turned-over part does?

- **Asked:** Can the arm measure itself once with its touch probe, so that errors between two clampings of its milled parts no longer matter?
- **Came out:** Yes, with nothing made for it: some 100 touches on the base plate and the holders' posts. The nozzle then ends 0.06 mm off over the printing plate, 0.11 in the worst arm of twenty, as long as each part's two seats are within 0.1 mm.
- **When:** 2026-12-31
- **Subject:** Zeros and accuracy

**Yes, with nothing made for it.** With each link's two seats off by 0.1 mm and leaning by 0.1 mm over 100, the nozzle ends 0.06 mm off over the printing plate, 0.11 in the worst arm of twenty. The seats' errors do not add up: together they cost 0.01 mm. It is built, and runs in the simulator through the arm's own programs: [what came of it](#5-built-and-tried).

- **v2's 18 places are not enough:** 0.17 mm, 0.31 at worst.
- **The least to add: the posts of the two holders on the bench.** Some 100 touches, on the base plate's top and on the posts, about 25 minutes, as today's 18 take 5. They stand there already.
- **One error is never seen: how J6 leans in wrist bracket 2.** It does no harm. It leaves the tool leaning by about 0.1°.
- **It holds for 0.1 mm, and today's drawings allow more:** 0.3 to 0.5 mm in the lengths from seat to seat. See "How loose".

Sections 1 to 4 are by sum, the same 300 made arms for each row, so the rows compare well with each other. As figures of their own they are a little too good, as that draw of arms was a lucky one: for 100 touches it says 0.05 and 0.09, and seven other draws say 0.05 to 0.06, and 0.10 to 0.12 at worst. No joint and no probe has been measured. "At worst" is the worst arm in twenty throughout. What is asked: 0.1 mm over the printing plate ([accuracy](../../../accuracy.md)); a holder forgives 1 mm and 0.8° ([mechanics](../../../mechanics.md)).

## 1 and 2. Before and after

| | Nozzle over the plate, mm | Tool's lean there | Tool at a holder, mm | Tool's lean there |
|---|---|---|---|---|
| Not measured, zeros by their pins | 0.30, at worst 0.58 | 0.19°, 0.32° | 0.36, 0.65 | 0.13°, 0.24° |
| v2's 18 places | 0.17, 0.31 | 0.15°, 0.22° | 0.27, 0.61 | 0.10°, 0.18° |
| **Base plate and posts, 100 touches** | **0.05, 0.09** | 0.09°, 0.14° | 0.19, 0.35 | 0.08°, 0.13° |

In each row the printing plate, the holder and the nozzle's own place have been found by touch first, as the arm does today. For the holders every row is good enough.

**Printing with the tool leaning by 30°, up to 150 mm over the plate,** is a little over the 0.1 mm in the worst arms: 0.08 mm, 0.12 at worst. Before measuring it is 0.47 and 0.85.

**Each part alone,** at worst, before and after the 100 touches:

| The two seats of | Shifted by 0.1: nozzle, mm | Leaning by 0.1 in 100: nozzle, mm | The same: tool's lean over the plate |
|---|---|---|---|
| the base, under J1 | 0.06 → 0.03 | 0.05 → 0.01 | 0.08° → 0.01° |
| the shoulder bracket, J1 to J2 | 0.04 → 0.02 | 0.07 → 0.01 | 0.09° → 0.01° |
| the upper arm, J2 to J3 | 0.10 → 0.03 | 0.28 → 0.01 | 0.12° → 0.02° |
| the forearm, J3 to J4 | 0.08 → 0.00 | 0.11 → 0.00 | 0.09° → 0.01° |
| wrist bracket 1, J4 to J5 | 0.07 → 0.01 | 0.13 → 0.01 | 0.10° → 0.03° |
| wrist bracket 2, J5 to J6 | 0.06 → 0.01 | 0.07 → 0.02 | **0.10° → 0.08°** |

## 3. The least to add

| What is touched | Touches | Nozzle over the plate, mm |
|---|---|---|
| Base plate only, top and edges | 100 | 0.09, at worst 0.17 |
| the same | 200 | 0.08, 0.15 |
| the same, its width known to 0.05 mm | 200 | 0.06, 0.12 |
| Base plate and printing plate | 100 | 0.08, 0.15 |
| **Base plate and the holders' posts** | 40 | 0.06, 0.12 |
| | 80 | 0.05, 0.11 |
| | **100** | **0.05, 0.09** |
| | 200 | 0.05, 0.10 |
| A ball plate made for it | 200 | 0.03, 0.05 |

- **Why the posts help:** the base plate is low and close to the arm. The posts are farther out and up to 120 mm high, and are touched with the probe held nearly level.
- **They need not be exact.** They are plain bar. The sum takes each one's place, lean and diameter as unknown, and 0.03 mm of roundness. Holders 4 mm beside the drawing change nothing.
- **The ball plate can stay parked.** It gains 0.02 mm that nothing asks for.

**How loose the seats may be:**

| Seats off by | Not measured: at a holder, mm | 100 touches: nozzle, mm | 200, and the base plate's width known to 0.05: nozzle, mm |
|---|---|---|---|
| 0.1 mm, and in 100 | 0.36, 0.65 | 0.05, 0.09 | 0.04, 0.07 |
| 0.2 | 0.59, 1.07 | 0.07, 0.14 | 0.05, 0.09 |
| 0.4 | 1.11, 1.97 | 0.08, 0.19 | 0.06, 0.12 |
| as v2's drawings ask: up to 0.5, and 0.07 in 100 | 0.44, 0.82 | 0.08, 0.16 | 0.04, 0.08 |

**Recommended: ask 0.1 mm between the two seats, and 100 touches are enough.** If the lengths stay as loose as today, it takes 200 touches and ±0.05 on the base plate's width, one more line on its drawing. At 0.2 and more, an arm that is not measured yet may miss a holder.

## 4. What is never seen

Of the arm's 48 numbers, 29 combinations stay unknown even if every touch were perfect. All of them together leave 0.03 mm over the plate, 0.09 at worst.

- **J6's lean, the face on its output, and its zero.** The probe's tip stands on J6's axis and has one length, so a leaning axis looks like a tip that stands beside. The place of each tool's tip is found with that tool, so only a lean is left: 0.09°, at worst 0.14°.
- **How far the tool face stands out along J6.** It cannot be told from the probe's own length. That is most of the 0.19 mm at a holder.
- **Errors that do the same as another one:** along J2 and along J3, or the base turned against its plate. Only their sum counts, and the sum is seen.

## What it rests on

- **The joints' own encoders.** 10 arc seconds of error are assumed; EYOU gives no figure. At 30 it is 0.06 mm, 0.12 at worst; at 60, 0.09 and 0.16, and then the encoders decide and not the metal.
- **A cheap probe does:** one that repeats to 0.05 mm, each place felt three times, gives 0.05 and 0.11.
- **Posts and plate stand still** for the 25 minutes.
- **How the real arm shows that it worked:** 40 more touches at the same places, kept out of the fit and with the probe held otherwise, miss by 0.016 mm, 0.020 at worst.

## 5. Built, and tried

Through the whole chain in the simulator: our boards' own firmware, the arm's own programs, and three arms that are made wrong without their software knowing (`python sim/measure_check.py`). In them the seats are off as above, the zeros are as their pins leave them, the arm sags by up to 30 % more or less than its software thinks, its encoders and the probe err as assumed above, and the holders' posts are plain bar, up to 1 mm beside their places.

![Where the arm touches the bench to measure itself, and how far its nozzle is off over the printing plate before and after](measured.png)

| | The usual arm | The worst in twenty | Exactly as drawn |
|---|---|---|---|
| Nozzle over the printing plate, before → after, mm | 0.30 → **0.05** | 0.28 → **0.09** | 0.05 → **0.02** |
| The same, leaning by 30° up to 150 mm over it, mm | 0.34 → 0.08 | 0.38 → 0.14 | 0.05 → 0.03 |
| The 40 touches kept out miss by, as a rule and at most, mm | 0.013, 0.024 | 0.018, 0.044 | 0.009, 0.022 |
| Nozzle beside its line on the bent pipe, at the foot, in the bend, at the end, mm | 0.09, 0.09, 0.09 | 0.11, 0.10, 0.11 | 0.09, 0.08, 0.08 |
| Time it took, minutes | 18 | 18 | 19 |

- **It comes out as the sum says.** By sum 93 of 100 arms end under the 0.1 mm over the printing plate. Which one is the worst in twenty hangs on a few grams in the model: another that took its place ended at 0.12.
- **Tried once more on other arms** (master coordinator, 2026-12-31): of 300 drawn anew 91 of 100 end under 0.1 mm, the usual one at 0.06, the very worst at 0.16. Three of them went through the whole chain: the usual one ended at 0.06, two bad ones at 0.15. One of those two had been only 0.12 off before, as errors may cancel out over the plate by luck; leaning by 30° it went from 0.43 to 0.15. So one arm in ten needs its printing plate touched before a print.
- **The nozzle on its line** also lags behind as the arm moves, and no measuring takes that away: the arm that is exactly as drawn is 0.08 to 0.09 mm beside it too. Before it was measured the usual arm was 0.15, 0.32 and 0.61 mm beside.
- **Nothing but the probe's ball touches anything,** in 22 places. Each way was tried with 4 mm of air to all that stands on the bench. The measuring asks nothing of the metal, the base plate or the posts.
- **A new arm may not get its probe by itself.** It comes 0.6 mm beside the probe's holder, 1.2 at worst. Of twenty such arms 19 took the probe. (Found later the same day: this left out the play of the base's screws in their holes. With it [about five in six](../../../mechanics.md#changing-tools) take it, by the trial of 2027-01-01.) For the other one somebody puts it on by hand, once: the page says so, and the measuring begins with that. Once measured, an arm comes 0.3 mm beside it, 0.5 at worst.
- **What that holder forgives** (with the lock of that day; with the wedge ring it is [some 1.75 mm](../../../mechanics.md#changing-tools)): 0.6 mm to any side, with a friction of 0.2 in its recess, which nobody has measured. From 0.7 mm on towards the front left the lock ring stops half way, as the arm presses the probe's plate sideways into the recess. In two of those tries the ring did not turn back either, and the arm stood there with the probe.

**How the paths go by it:**

- **In one place for every job,** on the way to the control board. Jobs, tool changes and the touch probe go on thinking in the drawn arm. The other way, every job reckoning with the numbers itself, would have to be got right again in each.
- **The nozzle's place is kept exactly, its lean as far as it can be.** With J5 nearly straight, a lean of 0.1° would ask J4 for a very large turn. There the lean gives way, and no joint turns by more than about 1° for it.
- **Where J6 alone turns,** as at a lock ring, it stays J6 alone: the board lets nothing else move then.
- **What ends the numbers,** and what a newly shown zero does to them: [the arm's zero](../../../zeroing.md#the-arm-measures-itself-once).

Scripts, beside this page: `reach_more.py` (what the probe can reach), `measure_once.py` (the sum), `table.py`, `parts.py` and `checks.py` (the figures), `picture.py` (the picture).
