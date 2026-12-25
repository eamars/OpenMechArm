# Contact block

The arm's half of the [tool mount](../../../docs/mechanics.md): one round board in the middle of the tool flange, with eleven spring pins. The tool's half is the [pad board](../pad-board/README.md). Circuit and copper are drawn; whoever reads them for the first time has not done so yet.

## What it does

| Pins | For | How far they stand out, free | Pressed with a tool on |
|---|---|---|---|
| 1 large | earth | 8.1 mm: touches first, parts last | 1.8 of 2.3 mm |
| 5 small | CAN high and low, the zero of that line, two free | 7.5 mm | 1.2 of 1.9 mm |
| 2 + 2 large | 24 V and its return | 7.3 mm | 1.0 of 2.3 mm |
| 1 small | "tool present" | 7.0 mm: touches last, parts first | 0.7 of 1.4 mm |

- **The large pins are listed at 9 A each** (Mill-Max 0853, and 0851 for earth, [their catalogue, page 28](https://www.mill-max.com/sites/default/files/external/catalog/2020-03/028M.pdf)), and carry 4.2 at most. So one of a pair could do it alone. The small ones are listed at 1.5 A (YTC1P-5025-01 and -5020-01) and carry milliamperes.
- **The end of the tool's CAN line** is here, 120 Ω with a fuse of 0.125 A, so that no tool needs one.
- **The lock ring's switch** sits in the line "tool present", with 100 kΩ across it. While the ring is not fully shut the [forearm board](../forearm-board/README.md) reads the 100 kΩ and allows no 24 V.

| When this breaks | Then |
|---|---|
| "tool present" does not touch, or a wire of the switch breaks | no 24 V |
| The switch stays closed for good | the resistor in the tool still has to be there. A tool with its ring open would keep its 24 V, as long as its pins touch |
| One of the two 24 V pins does not touch | the other carries all of it |
| 24 V reaches a CAN pin | the fuse beside the 120 Ω opens if the other wire of the pair touches zero; the parts on the forearm board stand it |
| 24 V reaches the pin "tool present" | no 24 V, and a fault |

## Room

- **Ø28 mm, 1.2 thick, two layers of 35 µm,** with an ear on each side. It lies with its bare earthed ears straight on the two seats in the flange, an M3 x 10 through each. No printed body.
- **5 mm are free under it** for the wires. They come up through J6, turn, and lie flat under the board towards the earth lug. A cable tie through its two holes takes the pull; its head sits on top, between the pins.
- **6.3 mm from the board to the tool's pads.** The parts between them, at the bad end of their tolerances together, take 0.65 mm from the stroke or add as much. Then "tool present" may not touch, and the 24 V stays off; or the earth pin is pressed to its end 0.2 mm early, and the board gives way by that much.
- **All pins together press with about 10 N.** The mount holds with far more.

## Putting it together

- **The maker solders the small parts and small pins.** The five large pins go in by hand, from the top, flat on their collar.
- **Wires from below,** bared for 3 mm, bent up into their holes and soldered on top. Printed beside them: + and - twice, H, L, Z for the zero, P for "tool present". The two free contacts have holes marked 1 and 2, and no wire.
- **E is the short wire from the earth lug** in the flange, crimped into that lug together with the wire that comes from the arm. The ears are a second way.
- **SW: two short thin wires to the switch,** its common and its normally open leg.

## Before it is ordered

- **The large pins need a shop:** the board maker's own does not list them. Others must stand out as far, with as much stroke.

## Done when

- `python Hardware/boards/check.py contact-block` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
