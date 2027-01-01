# The hot tool, read as the one who prints it and puts it together

- **Asked:** Can the hot tool's printed parts be printed and put together as they are drawn, and where do its wires and its tube need a hold?
- **Came out:** Yes, since the plate and the duct were mended once: the cooling fan on the parts list did not go into the duct, and the printhead's motor touched the plate's post. Every wire has a hold before its plug now, and the steps stand in the manual. All but tube, 24 V and one plug is done on the table.
- **When:** 2027-01-02
- **Subject:** Tools and their lock

Read from the drawn parts, the maker's 3D model of the Orbiter v3.0 and [a maker's sheet of a fan like ours](https://www.sameskydevices.com/product/resource/cbm-40b.pdf). Nothing is printed or bought yet. The touch probe, the Rapido and the gripper are not in it.

Read on 2027-01-01. The mended parts were measured again a day later, with two new ones, the bracket and the strap that hold spool, tube and plug at the camera's mast: **nothing is left to mend.**

| Part | Verdict | Why |
|---|---|---|
| **Wedge** | **keep** | Prints without support, every screw is reached, enough plastic round each hole. The springy finger that it got since lies on the bed and bends along its layers |
| **Plate** | **mended** | The motor touched a post, one screw hole nearly came out at the back, the fan's post was weak at its foot, and the wires had no holds |
| **Duct** | **mended** | It was made for a fan 19.5 mm thick; ours is sold as 20 |
| **Bracket and strap at the mast** | **keep** | Both print without support, no wall is under 1.85 mm, and a key gets to all four screws |

Each of them stays as it lies on the printer's bed, by [what counts for printed parts](../../../making-sheets/README.md#printed).

## What was mended in the drawings

| | Part | What was wrong | What it would have caused | Now |
|---|---|---|---|---|
| 1 | Duct | Between its lip and the plate were 19.7 mm. The fan on the parts list, GDB4020, is 20 thick by its name; the 19.5 drawn is another maker's, ±0.5 | The fan does not go in | 20.7 inside, good for 19.5 to 20.5 |
| 2 | Duct | The fan's outlet stood on the duct's rim (drawn 0.05 into it), while two screws fix the fan as well. Each fan is ±0.5 | With a longer outlet the screws do not find their holes | The rim is 0.6 away from the outlet, and the mouth 31.2 wide, not 30.7. The screws alone place the fan; the lip still covers the gap by more than 5 mm |
| 3 | Duct | Three levels lay between two layers | The slicer moves them by 0.1, and the mouth with them | All lie on whole layers |
| 4 | Duct | No bevel at the bed, and 13 sharp upright edges outside | A burr round the flat side, and bulging corners on walls of two lines | A bevel of 0.4 all round, and the corners blunted |
| 5 | Plate | An ear of the motor's flange reached 0.12 mm into the board's post, 42 mm up. The v3.5 that we buy is [0.5 mm wider](https://www.orbiterprojects.com/orbiter-v3-5/), and we have no model of it | The printhead does not lie flat, or its motor leans on the post that carries the board | A bevel of 2.5 mm along that post's whole inner edge: 0.8 mm of air. With the v3.5 wider on that side there are still 0.3 |
| 6 | Plate | The gearbox's lid lay level with the raised pad at one corner (0.01 mm) | The lid may bear instead of the head's back with its four threads | The pad is 0.4 lower there |
| 7 | Plate | The fan's lower screw hole stopped 0.2 mm before the back of its post | So thin a skin does not print: a ragged hole | 1.1 mm stay, two lines, and the screw still goes in by 8.5 |
| 8 | Plate | 8 sharp upright edges outside | Corners lift from the bed and bulge | Rounded by 1 mm |
| 9 | Plate | Nothing held the wires of heater, sensor and both fans, or the CAN wires. The [board's page](../../../../Hardware/boards/hotend-board/README.md) asks for it at the sensor | A wire that catches pulls at its plug, or the sensor out of the heater | The holds below |
| 10 | Plate | The fan's post was the weakest of the three. A hand that pulls at its top with 30 N put 9 MPa across its layers at the lower hole, where 5 are allowed; the board's post has 4 | It breaks when somebody takes the tool by its fan | 14 mm deep along the slope instead of 9, at the foot: 5.4, by a sum. That is enough, as what is allowed is a third of what breaks it |

**Before the duct is drawn for good the fan is bought and measured.** The parts list says so already. Rows 1 and 2 make it fit without that for any fan within its maker's ±0.5.

## Where the holds go

![The hot tool from two sides, with the five places for cable ties in red](holds.png)

Each is a slot of 3.0 x 2.0 mm for the cable tie that is on the parts list.

| | Where | Holds | Why there |
|---|---|---|---|
| 1 | Top of the middle post, two ties | The tube, and the 24 V wires tied to it | It takes the tube's pull. The 24 V plug does not latch, but it is only 6 cm on and needs no tie of its own |
| 2 | Back of the same post, just above the wedge | The three CAN wires | They pass there anyway |
| 3 | Front edge of the arm that leads to the board's post | The heater's two wires | 3 mm beside their way, 6 cm from the nozzle, just before their plug |
| 4 | Top of the fan's post | Both fans' wires | They cross to the other post from here, over the printhead |
| 5 | Top of the board's post | Both fans' wires and **the sensor's** | Just before their plug. The sensor's wires go over the motor and not round the board's outer edge, where they stand out furthest and catch first. Both ways are about 9 cm |

The motor's wires are 3 cm long and need none.

## The order of assembly

The steps are written in [`order.toml`](../../../../arm/order.toml), nine of them, on a page of their own in the manual. Every part comes into its place past what is there by then, tried with the maker's model of the printhead. What has to be in this order, and why:

- **The wedge before the pad board,** whose glue covers the wedge's four screws for good. Its lock nuts go down shafts 11 to 28 mm deep and are held down there with the long arm of a 4 mm key.
- **Those four are tightened again the next day:** 2 mm of plastic under each nut settle.
- **The wedge would go on in four ways.** Right is the one with the end of its springy finger straight out from the tool plate's slot.
- **One screw lies in the plate before the printhead comes on,** as nobody gets it in afterwards. Later it needs the key's ball end: a thin metal clip at the nozzle crosses the middle of a straight key's way, 24 mm above the screw. Leaning by 4 degrees passes it.
- **The printhead's four screws go 4.0 mm into threads that are 4.6 deep** by the model of the v3.0. The real head's are measured first.
- **Tube and 24 V last,** on the arm's bench.

So the whole printhead comes off the wedge again with four screws, one plug and the tie at 2, after tube and 24 V are off. The wedge itself comes off only after the pad board has been cut out of its elastic glue. That is rare enough to leave.

## Screws and nuts

- **Thirteen of its 17 screws are M3 x 10,** with the earth lug's, and the board's two are M3 x 20. The bracket at the mast takes four more M3 x 20. The parts list has both kinds.
- **M3 x 30, two, is a new kind, and stays.** The fan is 20 thick, and an M3 x 25 would hold by 3 mm of plastic only.
- **Lock nuts M3, four, stay too.** These screws hold plastic where nobody gets to them later, and in an insert they could come loose unseen.
- **The lock nuts have a line on the parts list,** for later. The M3 x 30 gets one when the hot tool is bought, as that list counts the first arm's screws only, and four threaded inserts come on top.

## Only refines

- **The board's two spacers of 4 mm** are not drawn as parts yet. They are like the one of 8 mm.
- **Three inner corners of the mast's bracket** begin 0.4 mm over the bed. The first lines there sag onto it, which only looks untidy; begun on the bed they would be clean.

## The earth wire

The tool plate gets one, from the pad board to the lobe beside the slot, as the other two tools have it. Its lug with two wide washers stands 3 mm beside the wedge's foot and well inside the holder's mouth.
