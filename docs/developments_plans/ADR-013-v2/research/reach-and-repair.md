# Reach and repair: what v1 taught, as rules for v2's wiring

- **Asked:** Which rules should the arm's wiring follow so that every plug is reached and every wire can be replaced?
- **Came out:** Nine, from v1's faults: nothing soldered on the arm, 30 mm to spare at every end, no board over another module's screws, 25 mm free for fingers. How far v2 keeps them: [its wiring](../wiring.md), which solders the 48 V ends.
- **When:** 2026-12-29

By making and assembly, 2026-12-29, from the assembly manual and the order of assembly. Electronics has the same note for the wiring proposal. "order" is `arm/order.toml`, "cables" is `docs/manual/cables.md`, "009" is ADR-009; line numbers are those of the cut.

1. **Nothing soldered on the arm.** v1: J5's and J6's power plugs pass no bore and are soldered on behind it (cables 826, 998); at the contact block nine joints of solder, seven of them the arm's wires, are undone before lock ring, J6 or J5 come out (`arm/cables.toml`; 009 still says eleven).
2. **A joint comes out without unpinning wires bound further on.** v1, cables per joint: J4 11, J5 11, J6 8 (009).
3. **Every end has 30 mm to spare.** Eleven cables lack it in v1: the trunk J1 to J2; the taps at J1, J2 and J3; the 48 V to J4, to J6 and to the converter; the tool's 24 V, CAN and earth; the lock's switch (cables; order 787). A bad end there means a new wire. This corrects point 2 of making's list in `coordinators-inputs.md`, which named one.
4. **Plugs that fit each other carry the same voltage.** v1: J6's 48 V plug fits the gripper motor's 28 V socket (order 776).
5. **No board over another module's screws, plugs or ties.** v1: the forearm board, with 14 cables, covers the converter, J3's 16 screws and J4's hold (009).
6. **Each hold can be cut and tied again with everything in place.** v1: 2 mm beside the control board (order 400).
7. **One lug a screw, no terminal behind another's wires.** v1: two lugs back to back; a plug that goes in before the converter's lugs (order 935).
8. **Measuring needs no unplugging.** v1's first power check takes off five empty plugs (order 997); plugs last 30 to 100 matings (009).
9. **Room for a hand.** v1 never checked it (`CAD/room.py`, line 14); there are 15 mm before the T board's plugs. Proposed: 25 mm free above and behind what fingers grip (after MIL-STD-1472, known only second hand), and a straight way for the driver to every terminal. Beside it the next plug may stand close: a board's edge has no room for 25 mm there.
