# Light piece

Two coloured lights on a small board, seated in the printed skin. They show people what the arm is about to do, and they are the marks by which the cameras check where each link really is. One piece like all others: four to a board, plugged one behind the other. Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

- **Two lights, 30 mm apart, on the piece's middle line.** SK9822-A, 5 x 5 mm, the one light chosen for every place ([ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md), section 4).
- **A plug at each end:** "in" from the link's board or from the piece before, "out" to the next one. The last one's "out" stays empty.
- **Four pieces at most on one board,** as each board drives eight lights: 0.24 A with every colour at 10 mA. The light's maker allows 12.
- **When something fails:** a piece that dies, or a cable that comes off, takes the pieces behind it along. A short between 5 V and zero darkens all four, and the board that feeds them may start anew once, until its fuse has let go. Nothing that moves or stops the arm hangs on either.

| Pin, both plugs | JST SH, 4 pins |
|---|---|
| 1 | 5 V |
| 2 | zero |
| 3 | clock |
| 4 | data |

**Not the arm's usual GH plug:** the joints' safety line has 4 pins of that kind, with 24 V on the first. It would kill every light in the row and the board that feeds them. It does not fit an SH socket.

## Where they go

- **Four pieces on each link: shoulder, upper arm, forearm, and four on the base.** Two on either side of the link, so that a camera sees four lights whichever way the arm is turned.
- **The two pieces of one side do not lie in one line,** and their lights stand 30 mm or more from each other. Four marks in a row would not show how the link is turned about that row.
- **Each link's four hang on the board in it:** the base's on the T board at J1, the forearm's on the forearm board. The control board's plug for lights stays free.

## Room, for its seat in the skin

- **57 x 10 x 1.6 mm,** all parts on one side, which looks outwards. One M3 hole in the middle.
- **Lights:** 15 mm to either side of the hole, 1.6 mm high. **Plugs:** the outer 7 mm at both ends, 3 mm high.
- **12 mm beyond each end** for plug and wire.
- **A light shines 60° to either side.** Behind a thin white wall it makes a blot of light; behind an open hole of 6 mm its place is sharper, which the cameras like better.

## Putting it together

- **Cables: ready-made, a 4-pin SH plug at both ends, 28 AWG, pin 1 to pin 1.** They are also sold crossed over, so each is tried with a meter before it is plugged in. Go by the pin, not by the colour: many such cables have black on pin 1, which is 5 V here. A crossed one breaks nothing: 220 Ω in clock and data at each end hold the current under 25 mA, and the lights stay dark or light up wildly.
- **An SH plug holds by friction alone.** The skin's seat, or a drop of the elastic glue that also holds the [pad board](../pad-board/README.md), keeps it in; at the board's end always the drop.
- **Try pure red, green and blue on the first piece.** This light's sheet sends the colours as red, blue, green; other lights sold as SK9822 send blue, green, red.
- **The lights take up damp:** the shop that solders them on has to bake them if the bag was open longer than a day (their sheet: level 5a).

## Before it is ordered

- **White solder mask,** so that the piece does not show dark through a hole or a thin wall.

## Done when

- `python Hardware/boards/check.py light-piece` passes, and its STEP file sits in the arm's model, in the skin's seats: sixteen, four each on base, shoulder, upper arm and forearm ([`CAD/skin/seats.toml`](../../../CAD/skin/seats.toml)).
- A reader who did not draw it has gone through circuit and copper with the data sheets.
