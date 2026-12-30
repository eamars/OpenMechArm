# How the skin is held, split, printed and cooled

**Agreed by the owner, 2026-12-26,** and drawn again on 2026-12-29 round v2's metal, boards and laid wires ([ADR-013](developments_plans/ADR-013-v2/README.md)). The look stays as it was agreed; what the owner has not seen yet is marked below. This page says how the skin is held, split, printed and cooled, one section at a time, and ends with [the threads it has in the metal](#threads-the-metal-has-for-it).

**In short:**

- **22 printed pieces, 1.1 kg,** held by 63 screws, all M3 x 10.
- **Every piece comes off with the arm together,** with the long 2.5 mm key of the parts list.
- **A joint's zero pin goes in with the skin on,** through a hole of 10 mm or past an edge. Only J1's asks for something: its pin goes in from below, inside the base, so the two pieces of the base's back cover come off, two screws each. For J4's, J5 stands at 30°.
- **Each of the four links has two light boards,** four lights on each.
- **One fan, at the shoulder.** The other sections breathe through slots low and high.

## What the owner looks at

| | As drawn | The other way |
|---|---|---|
| **Shoulder, the bay behind the motor: new** | over the last 58 mm of its depth, away from the upper arm, its two rear faces stand further out: 79 mm from the shoulder's axis, where they are at 58 and 68 in front. The top and the front run straight through. In the bay are the T board, its plugs and the loops of the wires ([picture](#shoulder)) | none with the T board there: its corner and the wires' turn reach that far out |
| **Base, a cover of its own on the open side: new** | 54 mm high, over the T board and the clamp, which stand outside the base's front piece ([picture](#base)) | one large front piece round all of it: it could not come off past the wires and the posts |
| Base, top | flat, and the four black M8 heads show in it | none: the shoulder bracket turns 8 mm above it, too close for a cover over them |
| Base, back | an opening 126 mm wide and 58 high for the control board; its plugs and USB are used there | none: the board cannot move back |
| Forearm, elbow end | three flat faces round the elbow, deep shell and rim alike, and a back that falls towards them in one flat face, as nothing lies behind it there ([picture](#forearm)) | none needed: the shell follows what is inside |
| Upper arm, white band | in two, with a fine joint in the middle of each long side | none: it is 406 mm long, the printer's bed 256 |
| Screw heads that show | three in the shoulder's back wall, two on top of the wrist's last shell, four at the base's back, seven on the base plate | none without glue or clips |
| Lights | **decided: marks,** two boards a link, four lights on each | the whole arm glows: some 20 lights a link on the same plug, 8 mm of air behind the skin and something to hold them ([figures](developments_plans/ADR-001-hardware_stack/lights.md)). Still possible later, with a new print |

## For all sections

- **Shape:** few large flat faces that meet in clear edges. Round is only what goes round the upper arm's bare bar, where its round ends show: its band, and the side walls of cap and drum. All sections are drawn so.
- **Screws:** M3 x 10 throughout. 4 mm of plastic under the head and 6 mm in the metal; plastic to plastic into a heat-set insert where it comes off often.
- **Light board:** one kind, 65 x 15 mm, four lights, [drawn](../Hardware/boards/light-piece/README.md). It goes in from inside on two M3 x 6, each light behind a 6 mm hole. Its two plugs have no latch, so an eye in the skin stands between the two cables, and one tie there holds both.
- **Plugs:** each shell with lights comes off with one plug, at the board of that section; at the shoulder the fan's wires end in the same plug.
- **Fan:** 25 x 25 x 10 mm, 5 V, at the shoulder only, held by two M3 x 10 beside it, a wide washer under each head, which reaches over its edge. **Why there** ([the sum](accuracy.md#heat), nothing measured; in brackets how much warmer it may turn out). At 70 °C the control board stops the arm:

  | Its board, °C, while printing and while 2 kg are held for good in the gripper | No fan at all | As fitted, one at the shoulder |
  |---|---|---|
  | Shoulder | 74 (+11), 84 (+14) | **62 (+10), 68 (+11)** |
  | Upper arm | 65 (+11), 71 (+11) | 64 (+10), 69 (+11) |
  | Forearm | 68 (+8), 66 (+8) | 68 (+8), 65 (+8) |
  | Base | 60 (+9), 66 (+9) | 58 (+8), 64 (+9) |

  **The stop does not read the board itself.** The shoulder's two sensors sit in the air behind the motor and on the bracket. With 2 kg held for good they would read 45 and 62 °C, by the same sum: the distance to the stop is 8 degrees, not 2. The forearm's two lie on its metal, which comes to 61 °C at most, over a hot plate.

  The converter left the forearm with v2, and with it the reason for a fan there; the upper arm's shell has wider openings than before. The wrist keeps a seat for a fan over J5's motor, empty.
- **Holes and slots lie whole in one face:** a screw's hole at least 3 mm from the edge of its face, or in the middle of a strip that is too narrow for that; a light's hole 6 mm. `CAD/skin/try_skin.py` measures it. It fails if one lies nearer.
- **On the printer a tall piece has its weight over its foot.** The same check measures it, for the way up in `CAD/printing.toml`. A piece up to 50 mm high may lean on its support.
- **Air:** in through slots low in a wall, out through slots high in another, 3 mm wide, so no finger gets in. None is in a face that looks up over the work, where powder could fall in.
- **Printing:** ABS on the X2D, wall 2 mm. A few pieces need a little support; it says so at each.

## Base

![The base's skin apart](pictures/skin/base.png)

**Drawn** (`base_pieces` and `board_cover` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): four pieces, 96, 42, 24 and 7 g with solid walls.

- **Split:** a front piece with three sides and the top; a low cover over the T board and the clamp on the open side; and a cover over the control board, whose corner beside the touch probe's holder is a piece of its own. In one piece the skin could never come off, as the arm stands on it. On the two slanted walls beside the opening behind, the joint runs down at 45°: level, the front's rear corners would begin in the air as it is printed.
- **Held:** the front piece by three feet on the base plate, the low cover by four, on ADR-008's threads. The back cover and its corner by two screws each from behind, into inserts in the front piece. The corner's wall lies over a lip of the cover, 6 mm wide, and so holds its edge there. Eleven screws.
- **Off, with the arm's base at any angle,** so also when it cannot turn: the low cover up, its four screws first; then the corner, 50 mm back and out past the holder's post; the back cover straight back; and the front piece forwards, its lights' plug pulled first.
- **Top at 128.4 mm over the bench.** The shoulder bracket turns 8 mm above it.
- **Stays open:** the back, for the control board; the low cover's rear end, for the wires from the bench.
- **Lights:** one board in front, one on the upper arm's side, 104 mm over the bench, where the cameras on the bench see them. **Cables:** five eyes along the walls.
- **Air:** ten slots in the low cover's outer side and the opening behind.
- **A hand** gets over the clamp's fuse with the low cover off.
- **Printed** upside down, all four: every slope is 45° or steeper, and the widest bridges are in the feet. Only the low cover needs a little support, 12 mm² under one foot.

## Shoulder

![The shoulder's skin apart](pictures/skin/shoulder.png)

**Drawn for the PHU20,** the motor of this run (owner, 2026-12-27). If a PHU25 comes in a later one, this section is drawn again ([ADR-006](developments_plans/ADR-006-shoulder_motor/README.md)).

**Drawn** (`shoulder_body` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): one piece, 117 g with solid walls.

![The shoulder's skin from inside](pictures/skin/shoulder-inside.png)

- **Shape:** one slanted face on each side from front to back, 60 mm from the axis in front and 68 at the rear, where it covers the metal's ear with the stop's upper screw. At the front edge the walls close onto the metal.
- **The bay behind the motor** gives the T board room for its plugs and for the wires that turn round beside it. It reaches 79 mm from the axis to the rear; to the front and above it is no wider than the rest.
- **Held** by three M3 x 10 from behind, through holes in its back wall, into the bracket's upright, with the long key: two at the top, one low at the rear in the ear that was spare. The key to the upper one at the rear goes in between thin wires.
- **Off,** the upper arm level: straight up.
- **Room for what stands in its way:** on the open side the lower edge goes round the low ear on the bracket's upright.
- **Lights:** the first board upright in the bay's rear face, the second in the slanted face at the front.
- **Fan,** in the back wall in front of the T board, over the sockets of the shoulder's motor, the warmest place of the arm. One of its screws is above it and one below: beside it the wires come up. The plugs and wires behind it stay 3 mm away. The air leaves through six slots in each side beside the motor's front, and below.
- **Cables:** four eyes: one beside each light board's plugs, one at the very top for the cable between the two, and one for the fan's wires.
- **Printed** standing on its back wall, without support.

## Upper arm

![The upper arm's skin apart](pictures/skin/upper-arm.png)

**Drawn** (`bands`, `frames`, `cap`, `body`, `drum` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): seven pieces, 499 g with solid walls.

![The body of the upper arm's skin from inside](pictures/skin/upper-arm-inside.png)

- **Shape:** the body in large faces that meet in clear edges. Round are only band, cap and drum, round the bar's two round ends. Three slanted faces cut the cap's edge and five the drum's, so that every screw, and the hole for J2's zero pin, lies whole in one face.
- **Held:** the dark frame on the bar's two rows of threads, all white pieces into the frame. No new thread. Three screws for each half of the frame, six in all.
- **Split:** band and frame are both too long for the bed. The band is cut at x 152 and the frame at x 137, so that each bridges the other's joint.
- **Off:** everything outwards: body, cap, drum, frame, band. The frame comes off past the elbow's T board, its long edges stand a little further out beside it; the band after the board.
- **Zero pins:** J2's goes in through a hole in the cap, J3's through the opening where the wires come in behind the drum.
- **Lights:** one board on the main face, in one row with the slots there, and one in the lower side, between its slots. The inner side is bare metal, along which the forearm passes.
- **Air:** in through ten slots in the lower side, five on either side of its lights, out through five in the main face near the elbow, so there is a low and a high way however the arm stands.
- **Cables:** two eyes, one beside each board's plugs.
- **Printed:** band, frame, cap and drum lying flat, the frame's elbow end with a little support, 63 mm² under one block. The faceted body stands on its elbow end, 204 mm high, over which its weight lies, on the ends of its walls: with a wide brim, and a little support under the low arch in that end.

## Forearm

![The forearm's skin apart](pictures/skin/forearm.png)

**Drawn** (`fore_back`, `fore_rim`, `fore_front`, `fore_frame` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): six pieces, 188 g with solid walls. It is 99 mm wide.

![The deep shell of the forearm's skin from inside](pictures/skin/forearm-inside.png)

- **Shape:** few large flat faces. The back is level over the wrist's end, where J4 stands behind it, and falls by 17° from there to the elbow. Three flat faces go round the elbow; their corners lie 52 mm from its axis.
- **Split:** the deep shell ends in one level edge all the way round. Above it a narrow rim closes the elbow, in two halves.
- **Held:** the frame's upper half by two screws on the fork. Its lower half has none in the metal, as both earth wires lie over the threads there: front, rim and deep shell tie it to the upper half, right round the metal. Front and rim screw into the frame from the sides. The deep shell hangs on four screws: two at the elbow, one in each slanted end face, into the rim's halves, and two at the wrist's end, one in each side, into the frame. It covers the rim's own four. So nothing crosses the room over the board.
- **Off:** the deep shell outwards, the front to the other side, the rim's halves 115 mm back along the arm past the elbow, the first 8 mm slanting 4 mm outwards, clear of the wire to a temperature sensor, and then to the side, then the frame up and down.
- **Lights:** one board in the upper side, one in the lower, near the wrist: further back the board's edge would catch them as the shell comes off.
- **Air:** in through five slots in the lower side, beside the board, out through five in the back near the wrist. No more are needed: five more in the back at the elbow would cool the board by 1 degree.
- **Cables:** three eyes: one beside each light board's plugs, one in the back between the two.
- **Printed:** without support, but for the frame. The deep shell stands on its open end at the wrist, 233 mm high, with a wide brim: its weight lies well inside that edge, which spreads over 74 x 99 mm, and 8 mm outside the small flat end at the elbow. That end closes last, as a bridge; a rib inside, across its middle, halves it to 17 mm a side. Lying on its back, the falling face would hang in the air. The front lies on its large face, the rim's halves on the face that shows. How the frame lies and what support it needs is on its making sheets, [upper half](making-sheets/skin-forearm-frame-upper.md) and [lower half](making-sheets/skin-forearm-frame-lower.md). Its strip across the face, the floor of the groove, is 1 mm thick, as much as the front shell leaves room for; fitted, it rests on the metal.

## Wrist

![The wrist's skin apart](pictures/skin/wrist.png)

**Drawn** (`wrist_body`, `wrist_cap`, `wrist_seam`, `tip_shell` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): four pieces, 127 g with solid walls.

![The body of the wrist's first half from inside](pictures/skin/wrist-inside.png)

- **Shape:** both halves are octagons round the bend's axis, the first drawn out towards the forearm. A slanted corner lies round each of the cap's four screws.
- **First half:** the body on two threads in wrist bracket 1, reached with the cap off, past the motor. Four screws go through the cap and the dark ring into the body's corners behind the motor and press the ring between the two.
- **Second half:** one shell on two threads in wrist bracket 2, the key through its top. Its back is half an octagon, with room for the plug behind J6 and the bow of its wires; the wires' ties pass its corners with 1.5 mm of air. It is slimmer in front, where it passes the first half with 2 mm of air at J5's full bend, and cut back 0.5 mm on both sides where the heads of the wires' ties pass it.
- **Zero pin:** J4's goes through two holes in this shell, with J5 at 30°.
- **Off:** cap, ring and body to one side, the shell to the other.
- **No lights and no board here.** One place for a fan over J5's motor is kept, in the body's rear wall behind four slots; the air leaves through four slots in the face opposite.
- **Printed:** the first half's three pieces standing on their outer ends, the shell on its top, all without support.

## Threads the metal has for it

M3, 8 mm deep; in wrist bracket 2 right through its 9 mm. Places in millimetres, with the arm in its zero pose.

| Part | New | Where (x, y, z) | Cut from | Holds |
|---|---|---|---|---|
| Shoulder bracket | 3 | -19, 20.5, 238 · 19, 20.5, 238 · -48, 20.5, 172 | behind | the shoulder's shell, with the spare thread in the bracket's ear at -60.5, 20.5, 141. The third of these holds nothing since the T board stands before it. It goes when the part is next drawn |
| Forearm | 1 | 405, 22.5, 160 | the wires' side | nothing since v2: the frame's lower half did, before the earth wires lay there. It goes when the part is next drawn |
| Wrist bracket 1 | 2 | 518, -64, 160 · 518, -64, 220 | J5's side | the first half's body |
| Wrist bracket 2 | 2 | 546, -38, 166 · 546, -38, 219 | J6's side | the second half's shell |
| **Together** | **8** | | | |

- **Fans and lights need none:** they screw into the skin.
- **Each lies on a side that has M3 threads already,** so no clamping and no tool is added.
- **Two pairs are not 38 mm apart** as ADR-008 asks: between them is the joint's motor.
- **Used from what is there or decided:** seven of ADR-008's in the base plate, six in the upper arm's rows, two on the forearm.

## Spare threads under the skin

| Threads of ADR-008 | What comes off first |
|---|---|
| Base plate | nothing. Seven of the 25 hold the skin's feet; a longer screw can take a fixture on top |
| Upper arm, the two rows | the faceted body, four screws. **Of the eleven free today the skin's frame takes six;** two pairs 38 mm apart stay, both in the upper row |
| Forearm, towards the upper arm | the front shell, four screws |
| Forearm, the board's four posts and those on the wires' side | the deep shell |
| Wrist bracket 1, front | nothing, but the second half's shell passes over them |
| Wrist bracket 2, underneath | nothing |

## What was measured

All on the drawn shapes, nothing on a printed part.

- **At rest and with one joint turned:** nothing touched, neither by what stands on the same link nor by what a joint turns past, through every joint's whole travel (`python CAD/skin/try_skin.py`). All laid cables lie clear of the shells (`python Hardware/cables/check.py`).
- **With all joints turned at random,** bare, with the hotend and with the gripper, 469,000 poses that the bare arm can stand in: the skin takes away 1.8 to 1.9 in 100, mostly with the elbow folded, where the wrist's cap comes to the shoulder's shell.
- **Every piece comes off** the way it is said above, moved in small steps past metal, boards, plugs and holds.
- **Every screw** has the skin under its head and at least 3.5 mm of its thread in metal, in an insert or in plastic, and no head stands in a wire: 63 of the skin, 16 of the light boards, 2 of the fan.
- **Eyes and electrics:** each of the 14 eyes for a tie is whole; light boards, fan and sensors lie inside with all their plugs and wires, and every plug is held within 30 mm.
- **Printing:** each piece was measured for what hangs over more steeply than 45° the way it lies on the bed. No piece has more of it than its first shape had, and the base's low cover only the bridges under its feet.
- **Strength:** bent with ADR-008's threads and these cut in, the two wrist brackets and the forearm stay 5.3, 3.4 and 8.9 times stronger than needed; two is asked. The shoulder's bracket was not bent.
- **How warm it gets under it:** [reckoned](accuracy.md#heat), with every section's air and the boards in it. The boards stay under 70 °C, nothing is measured.
