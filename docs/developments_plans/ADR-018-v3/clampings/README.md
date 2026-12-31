# Milled parts: does an error between two clampings add up in the arm?

- **Asked:** Does an error between two clampings of a milled part add up from part to part in the arm?
- **Came out:** Only at the shoulder's two stops, and today's drawings keep that under 0.3 mm, where 0.5 are allowed. No part needs other metal; wrist bracket 2 and the forearm need other words for the shop. One tolerance on seven drawings may be twice as wide.
- **When:** 2026-12-31
- **Subject:** Zeros and accuracy

**No part needs other metal. Two need other words, thirteen hold as they are.** One error does add up from part to part, at the shoulder's two stops, and today's drawings already keep it small enough. One tolerance on seven drawings can be twice as wide.

All of this is by sum. Nothing has been cut or measured. The words are changed since 2026-12-31: on the drawings of nine parts, and in [`making.md`](../../../making.md#for-the-shop-drawings), where the pages for the shop take theirs from.

## What the question is

A mill cuts from above. For another side the part is taken out, turned over and held again: a new clamping. It never comes back to exactly the same place. So whatever is cut after turning sits a little off, or leans a little, against what was cut before. Tried here for every part: **0.1 mm off, and leaning by 0.1 mm over 100.**

One of three things follows:

- **Harmless.** The parts still go together.
- **Measured away.** The arm goes together, and its tool is off by the same error everywhere. Measuring the finished arm once finds it. Before that, one part's 0.1 puts the tool off by 0.1 mm when it is shifted, and by up to 0.5 mm when it leans.
- **Neither.** It does not go together, or no measuring helps.

## The eight parts at the joints

| Part | Clampings | Verdict | Why |
|---|---|---|---|
| **Wrist bracket 2** | 4 | **Other words** | J6 sits in a pocket cut from behind, and its screws go through holes drilled from the front. Off by 0.1 every screw goes in. If it also leans, the two add to 0.2 and the screws bind |
| **Forearm** | 3 | **Other words** | The six threads in its end are cut with the bar standing 213 mm tall. A lean counts double at that height: 0.3 in all, and the end wall takes 0.14 to 0.24 |
| **Shoulder bracket** | 3 | Holds | J2's pocket and its screw holes come from two sides here too. But the shop sees the front's Ø72 bore right under the pocket and finds the middle from it. Stops: see below |
| **Upper arm** | 2 | Holds | Everything for a joint comes from one clamping, but for the stop keys: see below |
| **Tool flange** | 2 | Holds | The lock has room: off by 0.1 or leaning by 0.1 it stays within all the limits of its own sum |
| **Wrist bracket 1** | 3 | Holds | J5's pocket and holes come from one clamping. The rest is measured away |
| **Forearm end wall** | 2 | Holds | All from one clamping. The second only makes it flat |
| **Base top** | 1 | Holds | Never turned over |

**The other seven hold as they are.** Base plate, holder foot, lock ring, tool plate and switch bridge are never turned over. The holder plate is turned only to be made flat, the probe foot only for two small threads.

## Wrist bracket 2

![Wrist bracket 2, held for J6's pocket and for its screw holes](wrist-bracket-2.png)

Our page for the shop said: place the holes from the pocket, which is found again. **That cannot be done:** from the front the pocket lies under a wall. And one jaw presses on sawn stock, which may push the part askew.

The smallest change is three sentences, with no other order of clampings and no other metal:

1. Pocket and holes both take their place from the upper face of the plate for J5, and from the middle between the two sides of the plate for J6.
2. That place is felt up at the plate for J6, where the holes are drilled, not down at the jaws.
3. The milled face lies on the fixed jaw, with a round bar between the sawn side and the loose one.

Cutting the front first and the pocket last looks better, but the plate would then be an open ring in the vice, and the vice could press it out of round.

**The forearm** needed one sentence of the same kind: the threads' place is felt at the fork's two sides, up where they are cut.

## The one error that adds up: the shoulder's two stops

Two rubber rings on the bracket stop the upper arm, one on each side of the axis, and both have to be met together. If the bracket is 0.1 off, one ring is met early and the other late, so they differ by 0.2. The upper arm's error comes on top, and no measuring helps.

| | The rings differ by |
|---|---|
| both parts as the drawings ask | up to 0.2 mm, and 0.08 from the play of the plug that centres the arm |
| both parts 0.1 off instead | 0.4 mm, and the same 0.08 |
| allowed | 0.5 mm |
| at 1.0 mm | the joint's bearing carries 74 % of what it may |

So it holds, and one feels it: the assembly manual tries both rings with a strip of metal 0.5 thick. **Nothing changes, and these two tolerances stay as tight as they are.**

## What can be looser, and what stays

**Looser: a part's two seats, square or parallel to each other, from 0.05 to 0.1 mm,** on seven drawings: every part in the table but the base top. By itself that puts the tool of an arm not yet measured 1.1 mm off instead of 1.0, and at worst 1.7 instead of 1.6. The same rule holds the distance between the seats to 0.1 too, where nothing was asked, and with both it is 0.7 mm, 1.2 at worst (`python arm/tolerance.py`). After measuring, both together cost 0.01 mm. Not wider: at 0.4 over the seat it would be 1.7 mm, and 3.6 at worst. How much money this saves I cannot say.

**Stays:**

- the shoulder's stops: threads within Ø0.1, key faces ±0.05
- every screw pattern within Ø0.2 of its seat
- the pockets and the holes for the centring plug
- how flat each seat is, as the joint's bearing feels that
- the slots for the zero pins
- the tool mount's heights and places

## What it rests on

- **The arm has to be measured, and its software has to use what was measured.** Both exist now, [in the simulator](../measuring/README.md#5-built-and-tried); on the real arm neither has been tried. The formula knows only the arm as drawn. Asked again three times, each time corrected by what it missed, it brings a measured arm to within 0.001 mm.
- **A part that comes off and goes back on** brings its clamping errors back unchanged. What does change is the play of plug and pin, whatever the clampings. A new part means measuring again.
- **Assumed:** our holes lie within 0.03 mm of their pattern, and the joint's threads within 0.05. EYOU gives no figure for its threads. The first joint shows it.

What each clamping cuts, and from where it takes its place: [the table](each-clamping.md).
