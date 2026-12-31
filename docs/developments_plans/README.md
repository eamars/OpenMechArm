# Decisions and studies

Newest first: what was asked, what came out, when. A page here shows what was known on its day; what holds today is on the pages that the [README](../../README.md) names.

Made by `python behind.py make pages` from the first lines of each page.

| Page | Asked | Came out | When |
|---|---|---|---|
| [ADR-018, measuring](ADR-018-v3/measuring/README.md) | Can the arm measure itself once with its touch probe, so that errors between two clampings of its milled parts no longer matter? | Yes, with nothing made for it: some 100 touches on the base plate and the holders' posts. The nozzle then ends 0.06 mm off over the printing plate, 0.11 in the worst arm of twenty, as long as each part's two seats are within 0.1 mm. | 2026-12-31 |
| [ADR-019](ADR-019-led_by_hand/README.md) | Can a person take the arm at its tool and push it to a new pose, with the ordered joints and only software added? | Yes, in the simulator: 15 to 38 N at the tool in most directions, up to 70 straight out and in. Whether the real joints turn evenly enough, the first one on the bench shows. | 2026-12-31 |
| [ADR-021](ADR-021-simpler_tool_changer/README.md) | Can the tool changer be made simpler and cheaper to mill without a weak place in it, and is there one to buy that does the job? | Proposed: a wedge ring in the place of today's latch and springs. All of it can be ordered online, the tool lifts off at 8.3 N·m at the least where 4.1 are needed, and the arm's half costs some US$ 190 instead of 280. Nothing bought does the job for under US$ 1,000. | 2026-12-31 |
| [ADR-021, research](ADR-021-simpler_tool_changer/research/README.md) | How can the tool changer be made easier to mill, without parts that wear unseen, and what do bought ones do better? | A ring with three ramps of 4° on bought rollers does the work of the latch, the nine springs and the finely set switch. It lifts off at 8.3 N·m at the least, 4.1 are needed, and the arm's half costs some US$ 190 instead of 280. No bought one fits. | 2026-12-31 |
| [ADR-021, research, more](ADR-021-simpler_tool_changer/research/more.md) | How do other tool changers hold, what do they cost, which patents stand, and which sums carry the wedge ring? | Changers that the arm can open by itself cost well over US$ 1,000 for three tools, or need compressed air at the wrist. The wedge holds itself 2.3 times over at a friction of 0.08. Six patents are in force; as read here, by no lawyer, none covers it. | 2026-12-31 |
| [ADR-014, places](ADR-014-wrist_camera/places.md) | Where at the wrist does a camera stand least in the arm's way and still see the work? | The small head at today's lens place, aimed at the middle of the work. It is in the way half as often as the large camera and sees as much. | 2026-12-30 |
| [ADR-021, research, market-2026-12-24](ADR-021-simpler_tool_changer/research/market-2026-12-24.md) | Which tool changers are there to buy, how do they hold, and should the arm have one of them? | None: too little current for 8.3 A at 24 V, and 21 to 33 mm longer. Five habits that they share went into the mount that was then drawn. The current no longer speaks against them, as the mount carries 48 V since v2; [the newer study](ADR-021-simpler_tool_changer/research/README.md) asks again. | 2026-12-24 |

## Not in the table

These do not say at their head what was asked, what came out and when.

- [ADR-001: the hardware stack](ADR-001-hardware_stack/README.md)
- [Facts behind ADR-001](ADR-001-hardware_stack/facts.md)
- [A glowing skin, or marks of light?](ADR-001-hardware_stack/lights.md)
- [ADR-002: the software stack](ADR-002-software_stack/README.md)
- [ADR-003: who controls what](ADR-003-who_controls_what/README.md)
- [ADR-004: slip rings](ADR-004-slip_rings/README.md)
- [Facts behind ADR-004](ADR-004-slip_rings/facts.md)
- [Which uses need a joint that turns without end?](ADR-004-slip_rings/research/endless-joints.md)
- [ADR-005: the shoulder's hard stop](ADR-005-shoulder_stop/README.md)
- [ADR-006: the motor at the shoulder](ADR-006-shoulder_motor/README.md)
- [The shoulder under load: is the PHU20 enough?](ADR-006-shoulder_motor/under-load/README.md)
- [ADR-007: how the hotend tool is fed](ADR-007-hotend_feed/README.md)
- [ADR-008: spare mounting points in the metal](ADR-008-spare_mounting_points/README.md)
- [ADR-009: taking a part out while the rest stays in place](ADR-009-repair/README.md)
- [ADR-010: what follows from a design, and how it follows by itself](ADR-010-what_follows_from_what/README.md)
- [ADR-011: fewer wires through the arm](ADR-011-fewer_wires/README.md)
- [The arm's boards as a set](ADR-011-fewer_wires/research/boards-as-a-set.md)
- [Fewer CAN lines by running them faster: a study](ADR-011-fewer_wires/research/can-lines.md)
- [Is the arm's 48 to 24 V converter larger than it has to be?](ADR-011-fewer_wires/research/converter.md)
- [Electronics' opinion on the proposals of boards-as-a-set.md](ADR-011-fewer_wires/research/electronics-on-boards.md)
- [Can the safety line through the arm go?](ADR-011-fewer_wires/research/safety-line.md)
- [Where the tool's 24 V is made, and how much a tool may take](ADR-011-fewer_wires/research/tool-power.md)
- [ADR-012: the arm's zeros, checked before the first tool](ADR-012-zeros/README.md)
- [Setting and checking the arm's zeros with less work: a study](ADR-012-zeros/research/zeroing.md)
- [ADR-013: what v2 is](ADR-013-v2/README.md)
- [What each coordinator names for the v2 list (2026-12-28, after the cut)](ADR-013-v2/research/coordinators-inputs.md)
- [Electronics' list for v2, as it stood before the owner said what v2 is](ADR-013-v2/research/electronics-list.md)
- [Ends made on the arm: room, spare length, and what v1 shows](ADR-013-v2/research/ends-made-on-the-arm.md)
- [The probe sets the zeros fine: software's trial](ADR-013-v2/research/fine-zero.md)
- [Ends made at the arm: what they need, and what nobody has tried](ADR-013-v2/research/manual-ends-at-the-arm.md)
- [Mechanical's word on the tool's power for v2 (2026-12-28, 21:45)](ADR-013-v2/research/mechanical-on-tool-power.md)
- [Room, bores and heat for the wiring of v2](ADR-013-v2/research/mechanical-room-and-heat.md)
- [The first fetch of the probe: software's proposal](ADR-013-v2/research/probe-fetch.md)
- [A cheap touch probe for the arm, from Taobao (looked up 2026-12-29)](ADR-013-v2/research/probe-search.md)
- [Reach and repair: what v1 taught, as rules for v2's wiring](ADR-013-v2/research/reach-and-repair.md)
- [v2's power box, read by somebody who did not draw it](ADR-013-v2/research/reader-power-box.md)
- [The wiring of v2, second version: a second look](ADR-013-v2/research/reader-wiring-2.md)
- [The wiring of v2, read by someone who took no part in it](ADR-013-v2/research/reader-wiring.md)
- [What could go into v2: the candidates, from the record](ADR-013-v2/research/v2-candidates.md)
- [The zero's first step: what software found](ADR-013-v2/research/zero-first-step.md)
- [The wiring of v2](ADR-013-v2/wiring.md)
- [ADR-014: a smaller camera at the wrist](ADR-014-wrist_camera/README.md)
- [ADR-015: feeling force at the gripper](ADR-015-gripper_force/README.md)
- [A load cell for the grip, if the bench test asks for one](ADR-015-gripper_force/grip-cell.md)
- [ADR-016: a safe way to the zeros from any pose](ADR-016-safe_zero/README.md)
- [What the magnets would cost in metal](ADR-016-safe_zero/metal.md)
- [What a sensor can tell of the arm's place before a joint moves](ADR-016-safe_zero/sensors.md)
- [ADR-017: one engine for every motion of the arm](ADR-017-one_motion_engine/README.md)
- [ADR-018: what v3 is](ADR-018-v3/README.md)
- [Milled parts: does an error between two clampings add up in the arm?](ADR-018-v3/clampings/README.md)
- [Each clamping: where it takes its place, and what has to agree](ADR-018-v3/clampings/each-clamping.md)
- [Does what the DFMEA says reach the design?](ADR-018-v3/dfmea-review/README.md)
- [What the shops ask for our metal](ADR-018-v3/shop-prices/README.md)
- [How far does the shoulder (J2) have to turn?](ADR-018-v3/shoulder-range/README.md)
- [A spring at the shoulder that carries a part of the arm's weight, and comes off again](ADR-018-v3/spring/README.md)
- [How small robot arms take a sudden loss of power](ADR-018-v3/spring/other-arms.md)
- [The optional shoulder spring: an independent review](ADR-018-v3/spring/review.md)
- [What people do with six-joint arms, and what that asks of this one](ADR-018-v3/uses/README.md)
- [ADR-020: one source of truth for the documents](ADR-020-one_source_for_documents/README.md)
