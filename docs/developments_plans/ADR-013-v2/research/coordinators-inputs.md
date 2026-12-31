# What each coordinator names for the v2 list (2026-12-28, after the cut)

- **Asked:** What did software, making, electronics and mechanical each want in v2, right after v1 was cut?
- **Came out:** Four lists, with no answer of their own: what each area had left open or needed changed, such as a Rapido that takes up to 143 W, and J6's 48 V plug that fits a 28 V socket. What was taken: [ADR-013](../README.md).
- **When:** 2026-12-29
- **Subject:** The whole arm

## Software

1. **48 V at the mount (ADR-011, electronics' table):** the forearm board's program gets new guard values, start times and volt dividers, tries the second transistor too, and reads a 24 V tool's resistor as "no power".
2. **Hot tool along its tube (ADR-011):** the forearm board can no longer cut its heater. The control board has to open that contact: a new output.
3. **Clamp at the foot (ADR-011):** the control board tries it before each start.
4. **Safety line gone (ADR-011, option 5):** every joint's setting for its safety input changes, and both contactors are tried at each reset; `sim/stop.py` and the simulated power box follow.
5. **Zeros (ADR-012, steps 1 to 4):** programs only. The control board's free isolated input stays free.
6. **Out of date in ADR-011:** "no program reads" the 48 V signal. It is built (`docs/safety.md`).

## Making and assembly ("order" = arm/order.toml, "to-do" = docs/todo.md, line numbers as of the cut)

1. J6's 48 V plug fits the gripper motor's socket, 28 V at most. Only ties and a short wire keep them apart (order 776, 787). Settle it with 48 V at the mount.
2. Length margin: nearly every end has 30 mm to spare, enough for one new end (order 1488). That 48 V wire has none (order 787).
3. Base wire clamp: once the control board is in, 2 mm gap, a new tie only with a hook (order 400).
4. J6 comes out only after the strap behind it (order 756).
5. Taps right through, nine parts, with the metal pass (to-do 98).
6. Metal's order of work: to-do 99.
7. Unfinished: hotend tool's steps (order 1391), lever terminals' clip (to-do 94).

To-do 70 is out of date: the touch probe has steps (order 1340).

## Electronics (beyond its own list in out/electronics/v2/v2-electronics.md)

1. **The Rapido** (ADR-007, owner: tool for two printheads). Its list sizes the tube's 24 V for the Orbiter, 90 W. The Rapido takes up to 143 W, about 6 A, and four motor wires along the tube.
2. **Tool cables laid as solids** (to-do, "Wiring, last"): 25 of 121 cables have no way, 12 of them the tools'. Mechanical gives the way first.
3. **Slip ring lines out of date** in `arm/bought.toml`, BOM and `arm/wiring.py` (to-do, section 0).
4. **Light piece:** wire holes beside its sockets, at its next layout (ADR-011, part 4).

Only if something else happens: processor built onto the boards, if the sockets fail (ADR-001); plugged small pins in the contact block, if they wear (ADR-009); PHU25, T board's carrier and clamps only (ADR-006).

Settled in v1: socket height, debug pins. Already on its list: air sensor, lights, house list for forearm and control.

## Mechanical (2026-12-29, written before it had read ADR-013)

- **The metal:** the pass that waits (to-do, "Shop drawings").
- **The tool's power** (ADR-011) changes forearm, gripper and a clamp at the base, so it goes in before any metal is cut anew.
- **The skin once more:** one stiff light board a side (ADR-011); a hold for the lights' and fans' plugs, which have no latch (to-do, section 2).
- **The pipe with a 90° bend:** its slicer, then the Rapido's plate (owner, 27 December; to-do, section 0).
- **Cameras:** product and final mounts. The wrist hides most of the funnels from three of them (to-do, section 0).
- **Screws of tools and cameras,** still with the owner (fasteners.md).
- **PHU25 at the shoulder:** only if a shop names a date (ADR-006). It redraws two milled parts, so it is asked before the metal.
- **Groups for cameras and boards** in Fusion (owner, 28 December).
