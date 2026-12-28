# Contact block

The arm's half of the [tool mount](../../../docs/mechanics.md): one round board in the middle of the tool flange, with eleven spring pins. The tool's half is the [pad board](../pad-board/README.md). Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

| Pins | For | How far they stand out, free | Pressed with a tool on |
|---|---|---|---|
| 1 large | earth | 8.1 mm: touches first, parts last | 2.0 of 2.3 mm |
| 5 small | CAN high and low, the zero of that line, two free | 7.5 mm | 1.4 of 1.9 mm |
| 2 + 2 large | 48 V and its return | 7.3 mm | 1.2 of 2.3 mm |
| 1 small | "tool present" | 7.0 mm, the shortest | 0.9 of 1.4 mm |

Only "earth first" is sure. The other three lengths lie closer together than their tolerances, and nothing depends on their order.

- **The large pins are listed at 9 A each** (Mill-Max 0853, and 0851 for earth, [their catalogue, page 28](https://www.mill-max.com/sites/default/files/external/catalog/2020-03/028M.pdf)), and carry 5.2 at most, where the tool's switch lets go. So one of a pair could do it alone. The small ones are listed at 1.5 A and only 12 V (YTC1P-5025-01 and -5020-01) and carry milliamperes: no 48 V on the two free ones. "Tool present" has up to 10 V.
- **The small pins are the first to wear out:** their maker lists 10,000 strokes and 0.25 µm of gold, where the large ones have up to 1,000,000 and 0.5 µm. The pins meet every tool, so in 20,000 changes the contact block is replaced once, after 10,000: the main switch off, no tool on, the shell over J6 off, the two ties behind J6 cut, the two M3 x 6 out. The wires then come 25 mm forward and the block stands up like a lid. The nine, seven of the arm's and the switch's two, go over to the new block one at a time, each into the hole with the same print. The two screws, two new ties with the zero pins of J5 and J6 in, and E measured to the flange as at the first time.
- **Longer-lived small pins, not taken:** Mill-Max's series 807 for holes ([catalogue, page 19.6](https://www.mill-max.com/sites/default/files/external/catalog/2021-02/004-022.pdf)), up to 1,000,000 strokes and 0.5 µm of gold, 7.7 and 7.0 mm high. They are 2.8 mm thick, not 2.0, and stand in a hole, so the board would be drawn anew. They press with 0.6 N instead of 1, and "tool present" would have no more than 0.06 mm to spare with all tolerances at their bad end.
- **The end of the tool's CAN line** is here, 120 Ω with a fuse of 0.125 A, so that no tool needs one.
- **The lock ring's switch** sits in the line "tool present", with 100 kΩ across it. While it is open the [forearm board](../forearm-board/README.md) reads the 100 kΩ and allows no 48 V. As the ring shuts, the switch closes when 1.3 to 2.8° are left, and by then the screws' heads are in their seats: "shut" means latched. As the ring opens, the switch opens by 4.2° (`python CAD/tool_mount.py`). About one lock in 10,000 has a head still out when the switch says "shut". The switch hangs on a small metal bridge and is set with a key and a meter. At every tool it takes, the arm reads whether the switch still stands right ([tool change](../../../docs/tool-change.md)).

| When this breaks | Then |
|---|---|
| "tool present" does not touch, or its wire breaks | no 48 V. It reads as if no tool were on; with one on, the arm stands and goes nowhere until its ring was opened and shut once |
| The switch stays open for good, a wire of it breaks, or it has slipped towards the middle | no 48 V, as with an open ring. A tool that is on loses them and the arm stops, the tool still locked; a new one is left in its holder |
| The switch stays closed for good, or its two wires touch each other. By the tolerances alone it stays closed in about one lock of 400 | the resistor in the tool still has to be there. A tool with its ring open keeps its 48 V as long as its pins touch, so they may part under load, with an arc that burns the gold: look at pins and pads afterwards. The arm sees it at that same change, as "ring not shut" never came between "tool" and "nothing": no tool gets its 48 V any more, and the arm goes nowhere until somebody has looked. By itself the arm never carries a tool off on the switch's word alone: J6 has to feel the ring's end |
| A wire of the switch is on NC instead of NO | the wrong way round: a locked tool never gets its 48 V, and one with its ring open reads as locked and may get them, until the ring is shut. The meter finds it as the switch is set, and the first tool would |
| One of the two 48 V pins does not touch, or one of the two for its return | the other carries all of it, and nobody is told |
| Both return pins do not touch | "tool present" has no way back either: no 48 V |
| 48 V reach a CAN pin | the parts on the forearm board stand it. If the other wire of the pair touches zero as well, the 120 Ω take 19 W where 2 are allowed, until the fuse beside them opens, within 0.2 s. The one on the forearm board opens as well. Both are soldered: the tool's line is dead until both boards are mended |
| 48 V reach the pin "tool present" | no 48 V for the tool, and a fault. If they stay there, a small resistor in a tool with a bridge burns, and that tool gets no 48 V until its [pad board](../pad-board/README.md) is changed |

## Room

- **Ø28 mm, 1.2 thick, two layers of 35 µm,** with an ear on each side. It lies with its bare earthed ears straight on the two seats in the flange, an M3 x 6 through each, never a longer one: the metal there is 8 mm thick, and an M3 x 10 would come out behind and press on J6. No printed body.
- **The lock ring's switch goes in before this board and comes out after it:** its legs lie 1.5 mm under the board and reach 0.6 mm in beneath its edge, 2.1 when the switch is set as far in as it goes. The bridge that holds it then stays 0.9 mm from the board's edge.
- **5 mm are free under it** for the wires. They come up through J6, turn, and lie flat under the board towards the earth lug. A cable tie through its two holes takes the pull; its head sits on top, between the pins. The same tie holds the wrist camera's six thin wires, which then go back along the wall to their slot. The two 48 V wires lie outermost and the camera's in the hollow between them: with the tie that takes 4.4 mm at most.
- **6.1 mm from the board to the tool's pads.** All pins together press with about 12 N; both boards bend, and that takes 0.05 to 0.2 mm from every pin.
- **Tolerances take 0.62 mm or add as much,** if all are at their bad end together: 0.15 mm the pin, 0.12 and 0.10 the two boards' thickness, 0.1 each the seat in the flange and the recess in the plate, 0.05 the mount's gap. Only the pin's and the boards' are from a maker. "Tool present" then still touches, by 0.08 mm at the least; the earth pin reaches its end 0.3 mm early, and the board gives way by that much.

## Putting it together

- **The maker solders the small parts and small pins.** The five large pins go in by hand, from the top, flat on their collar.
- **Wires from below,** bared for 3 mm, bent up into their holes and soldered on top. Printed beside them: + and - twice, each for one wire into either of its two holes, as the board joins them; H, L, Z for the zero, P for "tool present". The two free contacts have holes marked 1 and 2, and no wire.
- **E is the arm's earth wire,** soldered from below like the others. The flange has no lug: the board's two ears earth it, bare copper under two tightened screws. Measured from E to the flange when the screws are in, as at every lug.
- **SW: two short thin wires to the switch,** the lower hole to its leg C, the upper one to NO, which is the middle leg: so they do not cross. With NC instead the arm would read "shut" while the ring is open, and "open" while it is shut.

## Before it is ordered

- **Finish: gold over nickel (ENIG).** The maker's default is tin.
- **The switch is listed from 1 mA and 5 V up,** and carries 0.9 mA at 10 V. A bad contact means no 48 V, which is safe but would end a job. Watch it on the first tool.
- **The large pins are bought apart,** from Digi-Key: the board maker's own shop does not list them. What counts is the maker's drawing: 7.3 mm over the board for 48 V, 8.1 for earth, which touches first. Digi-Key prints 8.08 mm for both.

## Done when

- `python Hardware/boards/check.py contact-block` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
