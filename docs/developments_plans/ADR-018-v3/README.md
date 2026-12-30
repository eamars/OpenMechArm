# ADR-018: what v3 is

**Status:** open. v2 was cut on 2026-12-31, tag `v2`. The reading for v3 is done, by sums and in the simulator; nothing is drawn. It waits for the owner's word on the two questions at the end.

**What closes it:** the metal can be ordered. That is so when what the owner takes from this page is drawn and stands on the shop drawings, `python behind.py` names nothing, and the whole check passes in a clean copy. That commit is v3's cut.

## The owner's words

- 2026-12-30: "v3 will focus on metal work machining and optimization for which includes but not limit to 1. setup-by-setup datum and tolerance-decoupling audit across all multi-setup CNC milled parts. 2. Machining and re-clamping errors between setups must NOT compound in ways that prevent assembly or make calibration intractable. Instead, every setup shift should collapse into an independent, calibratable rigid-body offset."
- 2026-12-30: "any change to the arm itself needed to be scoped as early as possible."
- 2026-12-31, on a spring that carries a part of the arm's weight: "I think that's one of the solution to be considered in v3." And on margin: "if safe margin is needed then I'd overengineer rather than gambling on the quality of the motor."
- 2026-12-31, on moving the arm by hand: "I think with software enabled especially the force feedback, the controller can provide torque based on the real time force feedback. Not sure if the motor supports that."

## What the reading found

| Question | Answer | Page |
|---|---|---|
| Does an error between two clampings add up in the arm? | In one place only, the shoulder's two stops, and today's drawings already keep that small. No part needs other metal; two need other words for the shop | [clampings](clampings/README.md) |
| Does measuring the arm once take away what is left? | Yes, with v2's touch probe and nothing made for it: some 100 touches on the base plate and the holders' posts, 25 minutes. Before it the nozzle ends 0.30 mm off over the printing plate, after it 0.05 | [measuring](measuring/README.md) |
| Can a spring carry a part of the arm's weight? | Yes. One from a catalogue finds room and leaves the shut brake 24 N·m at the most, not 50. It costs a chain in the open behind the shoulder, a place that pinches, and 0.9 kg | [spring](spring/README.md) |
| What does leading the arm by hand ask of the metal? | Nothing. It is software, and a button for it can sit in the tool | [ADR-019](../ADR-019-led_by_hand/README.md) |
| Would lighter metal spare the shoulder? | No. Of the 50 N·m it holds with 2 kg in the gripper, stretched out, all the milled parts together are 8. The rest is joints and load | by the masses that `arm/sizing.py` reads |

## What v3 changes, as proposed

**Words, on the drawings and on the pages for the shop:**

1. **One rule for the two seats of a part that sits on one joint and holds the next:** 0.1 mm in distance, and 0.1 mm over the seat in angle. Today's drawings ask 0.05 in angle, tighter than anything needs, and in distance only the general class, 0.3 to 0.5 mm. Until the arm is measured the first fetch of the touch probe is watched, as it is today.
2. **Wrist bracket 2:** J6's pocket and its screw holes both take their place from the same milled face. Today's page has the shop find the pocket again from a side on which it cannot be seen.
3. **Forearm:** the six threads in its end take their place up at the fork, where they are cut.
4. **Each part that is turned over:** one line for every later clamping, from where it takes its place.

**Metal, and little of it:**

5. **Ready for the spring** (the first question below): a longer ear on the shoulder bracket with one M8 thread, 53 g, and four M3 threads in the upper arm.
6. **The thread of the shoulder's plug post 1.2 mm higher,** so that its screw passes the base's stop with 2 mm of air, not 0.8.
7. **Two threads out that hold nothing since v2,** one in the shoulder bracket, one in the forearm.

After that, once and only for what moved: tool paths, making pages, drawings, the skin's edge round the longer ear, the manual's pictures with these parts.

## Not in v3

- Boards, wires and skin, but for what a moved face asks of them.
- Another motor at the shoulder: the PHU20 stays at this stage (owner, 2026-12-31).
- Programs: leading by hand, the measuring, and motions that use what was measured. None of them changes the metal, and all of them wait for a real joint.

## For the owner

1. **The spring: the metal ready for it, or built now, or dropped?** Recommended: ready, not built. The first arm then stands stretched out with 2 kg on its brake for an hour, with a mark on the joint. If the mark holds, the spring is never built. If it moves, the spring goes on and no part of the arm is made again. [As a DFMEA weighs it](../../dfmea.md#the-shoulders-motor-phu20-or-phu25), a spring makes one alarming line rarer, the brake that slips, and brings three of its own: a finger in it, a chain that whips, and 29 J that wait for whoever takes the arm apart.
   - **Built now,** the brake has its margin from the first day. The price is those three lines, 0.9 kg, the skin drawn again, and programs that have to know of the spring.
   - **Dropped,** the brake keeps 1.2 times what it needs, by Harmonic Drive's figure for a joint of that size. EYOU gives none.
2. **The rule of 0.1 mm for a part's two seats.** Recommended, and drawn so unless the owner objects. The other way leaves the distances loose, and then the measuring takes 200 touches and one tight width on the base plate.
