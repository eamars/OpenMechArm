# Gripper's supply board

One, on the gripper's printed body, across from the [gripper's board](../gripper-board/README.md). It makes the 24 V of the gripper's motor out of the 48 V at the tool mount. Circuit and copper are drawn. Nobody else has read them yet.

## What it does

- **A bought converter does the work:** Traco THN 30-4815WI, 18 to 75 V in, 24 V and 1.25 A out ([its sheet](https://www.tracopower.com/sites/default/files/products/datasheets/thn30wi_datasheet.pdf)). In a short it holds itself at 1.9 to 2.6 A and comes back by itself; above 105 °C it switches off. The line's 57.4 V in a hard stop are within its range.
- **The motor needs about 11 W** with the jaws' speed limited, and the converter then gets some 20° warmer than the air [sum].
- **What the springs give back ends in D1.** When the jaws close, the springs drive the motor, 1.4 J from fully open. At the speed the [gripper's board's page](../gripper-board/README.md#what-the-software-has-to-keep) allows, the motor uses that up itself. If a program lets them close quicker, D1 takes what is over: it holds the motor's volts at 27.4 after one such closing with the worst part of its kind, 28 after many in a row [sum]. The motor stands 28.
- **The motor's side is a side of its own.** It meets the arm's return only over R1, 2 kΩ, as the CAN line's zero does on the pad board. So a broken return wire puts the converter out and brings no 48 V onto the motor's CAN part.
- **No fuse:** in a short in here the forearm board's switch lets go, at 4.0 to 5.2 A, and the tool is without power.

| What breaks | What happens |
|---|---|
| The converter gives nothing, or is shorted inside | the motor is dead, the springs hold the jaws shut |
| The converter gives too much | D1 takes it until it melts shut. Then the converter holds itself in the short, and the motor lives |
| D1 breaks open | nothing shows. A closing that is too quick then goes to the motor alone, which may switch itself off or die |
| D1 is shorted | the motor is dead |

## Wires

All four are soldered into holes at the board's end beside the motor's plug, from its outer side. Each pair has a cable tie through the two slots before it.

| Hole | Wire | Where from |
|---|---|---|
| J1, "48 V in", "+" | 20 AWG, 110 mm | the pad board's large "+" |
| J2, "48 V in", "-" | 20 AWG, 110 mm | the pad board's large "-" |
| J3, "motor 24 V", "+" | red of the motor's own cable, cut to 80 mm from its plug | the motor's plug, plus |
| J4, "motor 24 V", "-" | black of the motor's own cable, cut to 80 mm | the motor's plug, minus |

**Never the motor's wires into "48 V in":** 48 V kill it. Its first try, below, shows which pair is which before the motor is plugged in.

## Room

- **58 x 26 x 1.6 mm, two layers of copper,** all parts on the outer side. The converter stands 9.9 mm over the board, half a millimetre more or less.
- **Two M3 holes, 33 apart,** one on each side of the converter. Two M3 x 10 go into the ribs of the body's tongue.
- **Behind it are 3 mm to the tongue:** the converter's six pins are cut to 1.5 mm after soldering.
- Where it goes: [`place.toml`](place.toml).

## Putting it together

- **The converter is soldered on by hand,** last. The case lies flat on the board. There is no copper under it on that side, as its maker asks.
- **The four wires after that,** each pair tied down.

## First try, on the bench

Before the board goes onto the gripper and before the motor is plugged in.

| | Do | Has to show |
|---|---|---|
| 1 | No power. The beeper from "+" to "-", in both pairs | no beep that stays |
| 2 | The meter from the "-" of one pair to the "-" of the other | 1.9 to 2.1 kΩ |
| 3 | The bench supply on "48 V in", 30 V, limit 0.1 A | 0.03 A at most |
| 4 | The meter in the motor's plug, red tip on its plus | 23.7 to 24.3 V, and no minus sign |

**Off at once** when the supply sits at its limit for longer than a second. The motor is plugged in only after row 4.

## To find out

- **The motor's own capacitors:** the converter starts 375 µF at most, and 20 of them are on this board. The motor's maker does not say what it has. The meter, on the motor's unplugged socket, tells. With more than 350 the motor would not come up.

## Done when

- `python Hardware/boards/check.py gripper-supply` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
