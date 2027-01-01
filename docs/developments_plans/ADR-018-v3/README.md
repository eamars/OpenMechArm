# ADR-018: what v3 is

- **Asked:** What does the arm's third version, v3, change before its metal is ordered?
- **Came out:** A simpler [tool lock](../ADR-021-simpler_tool_changer/README.md), [looser sizes](tight-sizes/README.md), [four places](edges/README.md) with more room, and a thread for a spring. A part's seats for two joints agree within 0.1 mm. The shoulder keeps its travel, -110° to +3°. The metal is gone through again after v4.
- **When:** 2026-12-31
- **Subject:** The whole arm

**Status:** the metal is done since 2027-01-01, at f244c584. The tools follow (the owner, below). The release is the owner's. v2 was cut on 2026-12-31, tag `v2`. The reading for v3 is done, by sums and in the simulator. The metal is drawn since 2026-12-31, and what the simpler tool lock and the worst tolerances change in it since 2027-01-01. The words for the shop stand on the drawings since the same day. How far the shoulder has to turn is settled: from -110° to +3°, as drawn (owner, 2026-12-31). That came out of [what turning further would cost](shoulder-range/README.md) and of [what people do with such arms](uses/README.md), and with it the owner took ten [requirements](../../requirements.md). None of them asks for other metal.

**What closes it:** what the owner takes from this page is drawn and stands on the shop drawings, `python behind.py` names nothing, and the whole check passes in a clean copy. For the metal that was so at f244c584. Before the cut it is drawn once more in a few places, in one go and with what JLC's people say of the shoulder bracket, as the owner would rather do design work now than later (2027-01-01). For the tools it asks the same: each of their parts has its verdict by the rules for printing and for assembly, their wires lie as they will lie, and the errors of printed and bought parts have been put in ([`todo.md`](../../todo.md#v3-the-metal-first-pass-and-the-tools)). v3's cut is the commit that has both. **The metal is not ordered on it.** The owner has it gone through once more when the electronics stand, in v5, and the shops' prices wait for that too ([`todo.md`](../../todo.md)).

## The owner's words

- 2027-01-01, on the whole arm's file: "the tools are under developed, perhaps not subject to the DFM yet", and "Do the same for tools, similar to what you did in v3." Only the tools' metal had been gone through: the tool plate, the touch probe's foot and the holders.
- 2027-01-01: "although the metal work is done, I'm not confident, as the electronics is not yet completed, therefore after v4, the metal work will be revisited again, and this is the part of the iterative design process."
- 2026-12-30: "v3 will focus on metal work machining and optimization for which includes but not limit to 1. setup-by-setup datum and tolerance-decoupling audit across all multi-setup CNC milled parts. 2. Machining and re-clamping errors between setups must NOT compound in ways that prevent assembly or make calibration intractable. Instead, every setup shift should collapse into an independent, calibratable rigid-body offset."
- 2026-12-30: "any change to the arm itself needed to be scoped as early as possible."
- 2026-12-31, on a spring that carries a part of the arm's weight: "I think that's one of the solution to be considered in v3." And on margin: "if safe margin is needed then I'd overengineer rather than gambling on the quality of the motor."
- 2026-12-31, on moving the arm by hand: "I think with software enabled especially the force feedback, the controller can provide torque based on the real time force feedback. Not sure if the motor supports that."

## What the reading found

| Question | Answer | Page |
|---|---|---|
| Does an error between two clampings add up in the arm? | In one place only, the shoulder's two stops, and v2's drawings already keep that small. No part needs other metal; two need other words for the shop | [clampings](clampings/README.md) |
| Does measuring the arm once take away what is left? | Yes, with v2's touch probe and nothing made for it: 140 touches on the base plate and the holders' posts, 18 minutes. Before it the nozzle ends 0.30 mm off over the printing plate, after it 0.06, and 0.11 in the worst arm of twenty. Built, and tried through the whole chain in the simulator | [measuring](measuring/README.md) |
| Can a spring carry a part of the arm's weight? | Yes, and it can come off again. One from a catalogue finds room and leaves the shut brake 24 N·m at the most, not 50. While it is on, it costs a chain in the open behind the shoulder, a place that pinches, and 0.9 kg. An independent reviewer calls it sound, and advises to make nothing ready for it but one thread | [spring](spring/README.md), [review](spring/review.md) |
| What does leading the arm by hand ask of the metal? | Nothing. It is software, and a button for it can sit in the tool | [ADR-019](../ADR-019-led_by_hand/README.md) |
| Would lighter metal spare the shoulder? | No. Of the 50 N·m it holds with 2 kg in the gripper, stretched out, all the milled parts together are 8. The rest is joints and load | by the masses that `arm/sizing.py` reads |

## What v3 changes

**Words, on the drawings and on the pages for the shop:**

1. **One rule for the two seats of a part that sits on one joint and holds the next:** 0.1 mm in distance, and 0.1 mm over the seat in angle. v2's drawings ask 0.05 in angle, tighter than anything needs, and in distance only the general class, 0.3 to 0.5 mm. Until the arm is measured the first fetch of the touch probe is watched, as it is today.
2. **Wrist bracket 2:** J6's pocket and its screw holes both take their place from the same milled face. v2's page has the shop find the pocket again from a side on which it cannot be seen.
3. **Forearm:** the six threads in its end take their place up at the fork, where they are cut.
4. **Each part that is turned over:** one line for every later clamping, from where it takes its place.

**Metal, and little of it: one thread, in the shoulder bracket. It is drawn.**

5. **Ready for a spring that is screwed on when it is wanted** (the owner, below): one M8 thread in the shoulder bracket, in the place of an M3 that holds nothing since v2, and nothing in the upper arm. The chain pulls forwards in every pose, so the block behind the bracket's rear edge leans on the metal, and its one screw only keeps it there. The tube goes onto three threads that are in the upper arm already. Nothing else is made ready for it. Beside the thread stay 4.3 mm of metal to the joint's pocket and 5.0 to the edge (measured on the part by the master coordinator too). Without the spring the bracket is nearly as strong as before, x2.90 after x2.96. With it that corner has x1.7 where x2 is asked of the metal: the block, once it is drawn, has to press on it as wide as it can.

**What stays as it is:** the forearm's thread that holds nothing since v2, as a spare mounting point. The owner, 2026-12-31: "additional mounting holes doesn't cost much and that aligns with design with redundancy concept".

After that, once and only for what moved: tool paths, making pages, drawings, and the manual's pictures with these parts.

## Not in v3

- Boards, wires and skin, but for what a moved face asks of them.
- Another motor at the shoulder: the PHU20 stays at this stage (owner, 2026-12-31).
- Programs: leading by hand, the measuring, and motions that use what was measured. None of them is to change the metal. The measuring is built in the simulator, and asks nothing of the metal; leading by hand follows it (owner, 2026-12-31). On the arm they wait for the real joints.

## For the owner

1. **The spring: optional, answered on 2026-12-31.** "Can you see if you can make the spring optional, I.e., the mounting mechanism shall be the block that can be removed using screw when not needed?" So nothing of it becomes a part of the arm's own metal. Its mounting is a block that is screwed on and comes off again, and without it the arm is as it is today ([both, in three views](spring/spring.png)). On and off are one M8 and three M3, with shells of the shoulder and the upper arm taken off first.
   - **When it is built:** only if the brakes prove too weak. As the joints arrive, both PHU20 [try their own brakes](../ADR-006-shoulder_motor/under-load/README.md#the-joint-tries-its-own-brake) on the bench, up to 1.3 times the load, and the stronger one goes to the shoulder. Then the first arm stands stretched out with 2 kg on its brake for an hour, with a mark on the joint. If both joints slip, or the mark moves, the spring is built.
   - **Reviewed on the same day,** at the owner's wish, by a reviewer who had no part in it ([review](spring/review.md)): J2 keeps its whole travel with the spring on, and arms of this size rely on their brakes and on trying them, not on a spring. Open and hobby arms mostly have no brake and fall; they are parked before they are switched off ([15 of them](spring/other-arms.md)).
   - **What it brings with it:** [as a DFMEA weighs it](../../dfmea.md#the-shoulders-motor-phu20-or-phu25), one alarming line gets rarer, the brake that slips, and three come: a finger in it, a chain that whips, and 29 J that wait for whoever takes the arm apart. So it stays off where it is not needed.
   - **Not for the loss of power** (owner, 2026-12-31): "We don't necessarily need to design against the direct failure mode. But I'd keep the research of the potential mounting holes just in case." The threads stay in the metal, and these studies stay here. What a loss of power does with the brakes at work, and what with a dead one, are [two lines of the DFMEA](../../dfmea.md#the-shoulders-motor-phu20-or-phu25).
2. **The rule of 0.1 mm for a part's two seats.** Recommended, and drawn so unless the owner objects. The other way leaves the distances loose, and then the measuring takes 200 touches and one tight width on the base plate.
