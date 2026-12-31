# Mechanical's word on the tool's power for v2 (2026-12-28, 21:45)

- **Asked:** Is there room on the arm for v2's tool power: a converter in the gripper, wires along the tube?
- **Came out:** Yes, on the arm as drawn. A converter of 25 x 25 x 10 mm fits beside the gripper's motor. The forearm without its converter is 150 g lighter and, over a hot plate, 10 °C cooler. The clamp's resistor fits into the base.
- **When:** 2026-12-28

Kept outside git until v1 is released; for the study of what goes into v2. Nothing is drawn for it. All figures are from that day's model. Electronics' own list for v2 lies in `out/electronics/v2/v2-electronics.md`; its text is also in the history, commit 0d543ac.

The owner's form fits the arm as drawn, and mechanical would take it.

- **Converter in the gripper: it fits, without a longer tongue.** A part of 25 x 25 x 10 mm has room round the motor, 2 mm of air on all sides, at 30 to 140 degrees and at 210 to 270 (0 is the board's side). It would sit on a printed hold of its own, some 35 g with wires, by estimate. The study's 27 mm of tongue came from putting it in line with the board. Best is 210 to 240 degrees, away from the wrist camera's view.
- **Two wires along the hotend's tube:** the pull at the tool rises from 0.24 to 0.34 N, by simulation of a 1.4 m tube standing still. Over a flat layer that pull changes by 0.04 N at most, some 0.001 mm at the nozzle. The mast has free slots in its profile for them.
- **Forearm without the converter:** 150 g less with board and wires. That is 0.5 N·m of the shoulder's 26 and under 0.1 of the elbow's 9: little. The heat is the real gain: over a hot plate the forearm comes to 24 K over the room instead of 34, J4 to 25 instead of 35. The four threads stay as spares.
- **The clamp's resistor in the base: yes.** Inside the skin a case of 50 x 30 x 16 mm fits beside J1's T board, 50 to 65 mm to the side of the joint's axis. One 70 mm long fits only outside, on the plate's rim, where a hand can touch it. The plate is 12 mm of aluminium, so 43 J do not warm it. The spare threads stand 38 apart and do not match such a case: the plate needs two threads of its own then.
- **If it went back to a supply at the base:** J3 at 42 % was not checked as a bundle to pull through. Mechanical would, before anyone takes that way.
- **The bench plate:** the power box is not drawn, so nothing can be said about what stands in its way.

## Also for the v2 study, from electronics' report of 21:37

- Boards: forearm and control laid out anew, a small clamp board new, the converter's goes; the pad board gets four other parts on the same copper; all others keep circuit and copper.
- v2 takes parts and heat out of the arm, not wires: 121 cables with 316 wires become 127 with 318 by count, the new ones in the base, at the bench and in the tools, none in a bore. Fewer wires come only with the safety line (24).
- What the studies missed: the forearm board needs a new layout for its second transistor; the converter's going takes the protection against a trunk with plus and minus changed over with it; the clamp belongs behind J1's T board, and its 5 ms trial needs a change in the T board's program; with 48 V a pad board with a forgotten bridge must read as "no power" (47 kΩ); without the converter's capacitors the clamp still holds 56.6 V from the joints' rated speed.
- One decision, with software, touching ADR-003: v2 needs two isolated outputs on the control board (the hot tool's contact in the box, the clamp's trial). Recommended by electronics: the watching processor holds them.
- Not checked: a resettable 0.2 A fuse for 100 V that fits the pad board; what one pin of the hotend's plug may carry (3.8 A needed); the clamp's fuse against its resistor; the length and pull of the hot tool's cable.
