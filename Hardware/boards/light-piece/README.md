# Light board

Four coloured lights on a stiff board, seated in the printed skin. They show people what the arm is about to do, and they are the marks by which the cameras check where each link really is. One board like all others: two to a link, plugged one behind the other. Circuit and copper are drawn and pass the checks; nobody but who drew them has read them yet.

## What it does

- **Four lights, 19.5 mm apart along the board, by turns 4 mm above and below its middle line.** So the four marks of one board already show how the link is turned about it. SK9822-A, 5 x 5 mm, the one light chosen for every place ([ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md), section 4).
- **Two plugs side by side on the lower edge:** "in" from the link's board or from the light board before, "out" to the next one. The second one's "out" stays empty.
- **Two boards at most in a row,** as the board in each link drives eight lights: 0.24 A with every colour at 10 mA. The light's maker allows 12.
- **When something fails:** a board that dies, or a cable that comes off, takes the board behind it along. A short between 5 V and zero darkens both, and the board that feeds them may start anew once, until its fuse has let go. Nothing that moves or stops the arm hangs on either.

| Pin, both plugs | JST SH, 4 pins |
|---|---|
| 1 | 5 V |
| 2 | zero |
| 3 | clock |
| 4 | data |

**Not the arm's usual GH plug:** the joints' safety line has 4 pins of that kind, with 24 V on the first. It would kill every light in the row and the board that feeds them. It does not fit an SH socket.

## Where they go

- **Two boards on each link: base, shoulder, upper arm, forearm.** On two sides of the link, so that a camera sees four lights whichever way the arm is turned. The places are in [`CAD/skin/seats.toml`](../../../CAD/skin/seats.toml).
- **Each link's two hang on the board in it:** the base's on the T board at J1, the forearm's on the forearm board. The control board's plug for lights stays free.

## Room, for its seat in the skin

- **65 x 15 x 1.6 mm,** all parts on one side, which looks outwards. The wall stands 3.2 mm off it.
- **Two M3 holes** on the middle line, 22.35 mm to the left and 16.65 to the right of the middle. A post of the skin, 6.8 square, stands on the front round each: no copper and no part there.
- **Lights:** at 29.25 and 9.75 mm to either side of the middle, each behind an open hole of 6 mm.
- **Plugs:** 3 mm high, "in" with its middle 12.7 mm to the left of the board's, "out" 3 mm. They open over the lower edge; 9 mm below it are kept for plug and first bend.
- **"in" stands 6 mm clear of the post beside it,** as a post in an upright wall has a slope over it, on which it is printed.

## Putting it together

- **Between two light boards: a ready-made cable,** a 4-pin SH plug at both ends, 28 AWG, pin 1 to pin 1. They are also sold crossed over, so each is tried with a meter before it is plugged in. Go by the pin, not by the colour: many such cables have black on pin 1, which is 5 V here. A crossed one breaks nothing: 220 Ω in clock and data at each end hold the current under 25 mA, and the lights stay dark or light up wildly.
- **From the link's board to "in" of the first:** the same cable with one plug cut off. Its four wires get the contacts of the 11-pin GH plug, which at the shoulder takes the fan's two wires as well.
- **An SH plug holds by friction alone.** The skin has an eye beside each light board: a cable tie there holds the cables, so nothing pulls at the plugs.
- **Try pure red, green and blue on the first board.** This light's sheet sends the colours as red, blue, green; other lights sold as SK9822 send blue, green, red.
- **The lights take up damp:** the shop that solders them on has to bake them if the bag was open longer than a day (their sheet: level 5a).

## Before it is ordered

- **White solder mask,** so that the board does not show dark through a hole or a thin wall.
- **Somebody who did not draw it** goes through circuit and copper with the data sheets.

## Done when

- `python Hardware/boards/check.py light-piece` passes, and its STEP file sits in the arm's model, in the skin's seats: eight, two each on base, shoulder, upper arm and forearm.
