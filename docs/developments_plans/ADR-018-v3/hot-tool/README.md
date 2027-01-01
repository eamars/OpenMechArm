# The hot tool, read as the one who prints it and puts it together

- **Asked:** Can the hot tool's three printed parts be printed and put together as they are drawn, and where do its wires and its tube need a hold?
- **Came out:** The wedge stays. The plate and the duct are mended once: as drawn, the cooling fan on the parts list does not go into the duct, and the printhead's motor touches the plate's post. Four new places for cable ties, and an order of assembly in which all but one plug is done on the table.
- **When:** 2027-01-01
- **Subject:** Tools and their lock

Read from the drawn parts, the maker's 3D model of the Orbiter v3.0 and [a maker's sheet of a fan like ours](https://www.sameskydevices.com/product/resource/cbm-40b.pdf). Nothing is printed or bought yet. The touch probe, the Rapido and the gripper are not in it.

| Part | Verdict | Why |
|---|---|---|
| **Wedge** | **keep** | Prints without support, every screw is reached, enough plastic round each hole. Two things belong in the steps of assembly |
| **Plate** | **mend** | The motor touches a post, one screw hole nearly comes out at the back, the fan's post is weak at its foot, and the wires have no holds |
| **Duct** | **mend** | Made for a fan 19.5 mm thick; ours is sold as 20 |

Each of the three stays as it lies on the printer's bed, by [what counts for printed parts](../../../making-sheets/README.md#printed).

## What to mend in the drawings

| | Part | What is wrong | What it would cause | Proposed |
|---|---|---|---|---|
| 1 | Duct | Between its lip and the plate are 19.7 mm. The fan on the parts list, GDB4020, is 20 thick by its name; the 19.5 drawn is another maker's, ±0.5 | The fan does not go in | Lip 1.0 further out: 20.7 inside, good for 19.5 to 20.5 |
| 2 | Duct | The fan's outlet stands on the duct's rim (drawn 0.05 into it), while two screws fix the fan as well. Each fan is ±0.5 | With a longer outlet the screws do not find their holes | Rim 0.6 away from the outlet, and the mouth 31.2 wide, not 30.7, its middle on the outlet's. The screws alone then place the fan; the lip still covers the gap by more than 5 mm |
| 3 | Duct | Three levels lie between two layers: 31.7, 32.7 and 32.9 above the bed | The slicer moves them by 0.1, and the mouth with them | With the mouth at 31.2 they become 32.2, 33.2 and 33.4 above the bed |
| 4 | Duct | No bevel at the bed, and 13 sharp upright edges outside | A burr round the flat side, and bulging corners on walls of two lines | Bevel 0.4; edges rounded by 0.8 |
| 5 | Plate | An ear of the motor's flange reaches 0.12 mm into the board's post, 42 mm up. The v3.5 that we buy is [0.5 mm wider](https://www.orbiterprojects.com/orbiter-v3-5/), and we have no model of it | The printhead does not lie flat, or its motor leans on the post that carries the board | A bevel of 2.5 mm along that post's whole inner edge: 0.8 mm of air |
| 6 | Plate | The gearbox's lid lies level with the raised pad at one corner (0.01 mm) | The lid may bear instead of the head's back with its four threads | That edge of the pad 1 mm back |
| 7 | Plate | The fan's lower screw hole stops 0.2 mm before the back of its post | So thin a skin does not print: a ragged hole | Hole 9.5 deep, not 10.4. The screw goes in by 8.5, and 1.1 mm stay, two lines |
| 8 | Plate | 8 sharp upright edges outside | Corners lift from the bed and bulge | Rounded by 1 mm, as it is drawn again anyway |
| 9 | Plate | Nothing holds the wires of heater, sensor and both fans, or the CAN wires. The [board's page](../../../../Hardware/boards/hotend-board/README.md) asks for it at the sensor | A wire that catches pulls at its plug, or the sensor out of the heater | The holds below |
| 10 | Plate | The fan's post is the weakest of the three. A hand that pulls at its top with 30 N puts 9 MPa across its layers at the lower hole, where 5 are allowed; the board's post has 4 | It breaks when somebody takes the tool by its fan | 14 mm deep along the slope instead of 9, at the foot only: about 5, by a sum |

**Before the duct is drawn for good the fan is bought and measured.** The parts list says so already. Rows 1 and 2 make it fit without that for any fan within its maker's ±0.5.

## Where the holds go

![The hot tool from two sides, with the five places for cable ties in red](holds.png)

Each new one is a slot of 3.0 x 2.0 mm, as the tube's hold has it, for the cable tie that is on the parts list. All five places are free of everything that is drawn.

| | Where | Holds | Why there |
|---|---|---|---|
| 1 | Top of the middle post, **drawn already**, two ties | The tube, and the 24 V wires tied to it | It takes the tube's pull. The 24 V plug does not latch, but it is only 6 cm on and needs no tie of its own |
| 2 | Back of the same post, just above the wedge | The three CAN wires | They pass there today, 1 mm off |
| 3 | Front edge of the arm that leads to the board's post | The heater's two wires | 3 mm beside their way, 6 cm from the nozzle, just before their plug |
| 4 | Top of the fan's post | Both fans' wires | They cross to the other post from here, over the printhead |
| 5 | Top of the board's post | Both fans' wires and **the sensor's** | Just before their plug. The sensor's wires go over the motor and not round the board's outer edge, where they stand out furthest and catch first. Both ways are about 9 cm |

The motor's wires are 3 cm long and need none.

## The order of assembly

**On the table:**

1. **Wedge:** four threaded inserts into the slope's outer places; the four inner ones stay empty.
2. **Wedge on the tool plate:** a lock nut down each of the four shafts, 11 to 28 mm deep, then the screws from behind. **Each nut is held down with the long arm of a 4 mm key,** until the thread has caught; the screw only pushes it up otherwise.
3. **A day later, tighten these four again.** There are 2 mm of plastic under each nut, and it settles. After step 4 nobody reaches them.
4. **Pad board into the tool plate,** with its three wires soldered on. Its glue covers the wedge's screws, so the wedge has to be on before.
5. **Printhead on the plate:** first drop an M3 x 10 into the plate's hole at the nozzle, on the board's side. Then the head, four M3 x 10 from behind. They go 4.0 mm into threads that are 4.6 deep: measure those on the real head first.
6. **Fan and duct:** the fan into the duct's mouth in the hand, both M3 x 30 through, then onto the post.
7. **Board:** two spacers, two M3 x 20.
8. **Wires:** heater, motor, and the plug for fans and sensor; then the ties at 3, 4 and 5.
9. **Plate on the wedge:** four M3 x 10 from the front. **For the one at the nozzle on the board's side a key with a ball end:** a thin metal clip of the nozzle's crosses the middle of a straight key's way, 24 mm above the screw. Leaning by 4 degrees passes it. The long keys on the parts list have a ball end.
10. **CAN plug,** and its tie at 2.

**On the arm's bench:** tube and 24 V, the two ties at 1.

So the whole printhead comes off the wedge again with four screws, one plug and the tie at 2, after tube and 24 V are off. The wedge itself comes off only after the pad board has been cut out of its elastic glue. That is rare enough to leave.

## Screws and nuts

- **Twelve of the sixteen screws are M3 x 10,** the board's two are M3 x 20. All are on the parts list.
- **M3 x 30, two, is a new kind, and stays.** The fan is 20 thick, and an M3 x 25 would hold by 3 mm of plastic only.
- **Lock nuts M3, four, stay too.** These screws hold plastic where nobody gets to them later, and in an insert they could come loose unseen.
- **Neither has a line of its own on the parts list.** Four inserts of the kind already there come on top. That is to be entered when the hot tool is bought.

## Only refines

- **The tube's hold** has 1.5 mm beside its slots; 1.9 would be four whole lines.

## For electronics

Does the hot tool's plate get an earth wire? The pad board has a pad for it and the tool plate a thread for the lug, but the hot tool's pages name only the three CAN wires. If it does, it joins them at the pad board and is fitted in step 4.
