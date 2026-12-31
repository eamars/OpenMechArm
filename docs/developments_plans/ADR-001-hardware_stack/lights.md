# A glowing skin, or marks of light?

- **Asked:** Can lights on the arm show a camera which part is which, or make the whole arm glow?
- **Came out:** Small lights in the skin stay, as marks: seen in a lit room, they tell a place to about 0.3 mm. Lights on the boards tint one side only. For a glow it takes 20 lights a link. v2 has [one light board a side](../ADR-013-v2/wiring.md).
- **When:** 2026-12-26
- **Subject:** Cameras and lights

The owner's idea (2026-12-26): print the skin in a light colour, put lights on the boards that are there, perhaps with a deflector, and each part of the arm shows in a colour of its own, which helps a vision model to tell the parts apart. Weighed here against the [light pieces](../../../Hardware/boards/light-piece/README.md) seated in the skin.

## The answer

Decided by the master coordinator for the owner, who agreed, 2026-12-26: points 1 and 2. Point 3 stays open and is decided with the skin.

1. **No lights on the boards.** A board lights only the wall it looks at. The upper arm's bar and the boards themselves keep the rest dark, and the wrist has no board. A T board has no room for such lights either: it would grow, and with it move holes in metal.
2. **The light pieces stay, as marks.** They show in a lit room and say where a point is. Lit in a colour for each link, they also say which part it is.
3. **If the whole arm is to glow, the lights go close behind the skin,** some 20 to a link, on the plug each board already has for lights. That colours all of the four links, pale in a lit room and strong in the dark. It needs no other board, so it can be decided with the skin.

So either way no board changes, and no hole in metal waits for this.

![What the mast's camera would see: lights on the boards, lights spread behind the skin, light pieces as marks; in a lit room and in the dark](lights.png)

*A sum, not a photograph: light followed through the arm as it is drawn (`python docs/developments_plans/ADR-001-hardware_stack/lights.py picture`). Base red, shoulder green, upper arm blue, forearm yellow. The shoulder's board looks away from this camera, so its green is missing in the first row. The marks' places are examples.*

## What a camera gets

| | Lights on the boards | Lights spread behind the skin | Light pieces as marks |
|---|---|---|---|
| Which part is it? | on the side the board looks to | from every side, but for the wrist | from the mark's colour, where a mark is in sight |
| Where exactly is a point? | no: a blot without an edge | no | yes: about 0.3 mm across the picture for a light 0.8 m away (sum) |
| In a lit room | a pale patch | pale | clear: some 170 to 770 times as bright as the white wall beside it |
| In the dark | strong on that side | strong | clear |
| Glare | none | none | too bright for the picture at full current. Turned down to its lowest step it is still 6 to 25 times as bright as the wall |
| Part half hidden | shows if the lit side does | any piece in sight shows its colour | needs a mark in sight |

**A vision model can have the parts without any light.** The joints' angles and the place of each fixed camera give the outline of every part in every picture, hidden parts too. The marks are what finds the cameras' places. This is reasoned, not tried.

**The dark is not where it is needed:** the cameras need a lit room to see the work.

## The way of the light

For 8 lights a link, and for 20. "Tinted" is the share of a link's white outside that shows a tenth or more of what the room's 400 lux show there. "Lights for a colour" are those needed until half of it shows a quarter.

| Link | Where its board looks, and what stands in the way | Board: tinted by 8, by 20 | Lights for a colour | Spread: tinted by 20 | Lights for a colour |
|---|---|---|---|---|---|
| Base | up and forward, under the base top; the base joint and two posts | 9 %, 25 % | 360 | 72 % | 33 |
| Shoulder | to the open side; the shoulder joint is behind it | 14 %, 32 % | 380 | 88 % | 13 |
| Upper arm | outwards, at the elbow's end; the solid bar, 52 x 30 mm, is behind it | 11 %, 14 % | never | 53 % | 44 |
| Forearm | to the open side; the board itself, 146 x 80 mm, shuts off the other | 32 %, 42 % | 105 | 52 % | 47 |
| Wrist | no board | none | | none | |

- **A deflector does not save it.** With everything behind the skin painted white, which is more than a deflector can do, 8 lights tint 25, 35, 14 and 39 %. A colour still takes 52 to 62 lights at the base, shoulder and forearm, and over a thousand at the upper arm.
- **Some 3 to 11 % of the light gets out** from the boards, 9 to 12 % from close behind the skin.

**What no sum gives, only a printed piece:** how much the plastic really lets through (15 % for 2 mm is assumed; with 5 and with 30 % the order stays the same), how far a blot spreads in it, whether layers and infill show, and what the plastic does to the colours. Blue and red differ most from what is drawn.

## Amps and heat

| | Amps at 5 V, for one board | Heat in the skin |
|---|---|---|
| Light pieces, 8 lights | 0.24 with all colours at 10 mA; a mark in one colour takes a third | 0.4 to 1.2 W |
| 8 more on the T board itself | 0.1 to 0.24 on top of the 0.6 the board needs. Its supply gives 1 | 0.5 to 1.2 W more, on the board |
| 20 spread | 0.26 with 12 mA in each light, all colours together | 1.3 W, along the link |

**The plug sets the limit for 20:** its fuse holds 0.31 A on a warm board. So one full colour, or two at half.

## Parts and steps

| | Light pieces | On the boards | Spread behind the skin |
|---|---|---|---|
| Lights | 32 | 32 on four boards | 80 |
| Pieces | 16 | none, and 4 printed deflectors | 40 light pieces, or strips of a kind still to be drawn |
| Cables | 16, ready-made | none | 40 with light pieces, fewer with strips |
| By hand | 16 screws, 32 plugs | 4 deflectors held somehow | 40 screws and 80 plugs, or strips glued in |

## What each changes

| | Light pieces | On the boards | Spread behind the skin |
|---|---|---|---|
| Boards | nothing | four, laid out and read again. No light of 5 x 5 mm fits on a T board, front or back. Eight in rows along its long edge make it some 12 mm wider | nothing |
| How a board is held, which way it looks | nothing | the T boards' holes and rooms at the base, the shoulder and the elbow. Behind the shoulder joint the board already sits in the only way that fits | nothing |
| Skin | 16 seats, each with a hole of 6 mm | light, 2 mm thick all over, nothing dark in the way | light, 2 mm thick, 8 mm or more of air behind it, and something that holds the lights |
| Firmware | a colour for each link | the same, and more lights | the same, and more lights |

**The firmware's open point, for all three:** today the lights' colour says what the arm is doing, the same on every link (`look` in [`arm/buses.toml`](../../../arm/buses.toml)). If the colour names the part, blinking and breathing have to say the rest, or the arm shows its parts only while pictures are taken for a model.

**Both on the board,** lights and the plug, costs what the second column says and gains what the first row of the picture shows. The plug alone already leaves the skin free to choose.
