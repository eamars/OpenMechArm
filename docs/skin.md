# How the skin is held, split, printed and cooled

**Agreed by the owner, 2026-12-26.** The skin has its first shape ([`mechanics.md`](mechanics.md#the-skin)). This page settles what is behind it, one section at a time, and ends with [the threads it has in the metal](#threads-the-metal-has-for-it). **All five sections are drawn like this.**

**In short:**

- **Eight new threads in metal,** three of them in the shoulder's bracket. The base plate and the upper arm need none.
- **Every piece comes off with the arm together,** with the long 2.5 mm key of the parts list.
- **A joint's zero pin asks for little:** J1 the base's cover, two pieces with two screws each; J2 the upper arm's cap, three screws; J3 its drum, four; J4 the shell of the wrist's second half, two; J5 and J6 none. Cap, drum and shell come off alone, straight
  outwards. The upper arm's dark frame has a notch for J2's and for J3's pin.
- **Two sections change their shape:** the base, now in three pieces with a flat top, and the forearm's shell, which reaches 14 mm further past the elbow. The others change in small places.
- **Each of the four links gets four light pieces and a seat for one fan.** On the shoulder that takes a slightly longer shell.

## What the owner looks at

| | Proposed | The other way |
|---|---|---|
| Base, top | flat, and the four black M8 heads show in it | none: the bar that carries the shoulder's cameras passes too close above them for a cover |
| Base, back | an opening 126 mm wide and 58 high for the control board; its plugs and USB are used there | none: the board cannot move back |
| Forearm, elbow end | the deep shell reaches 14 mm further past the elbow, as high as today, and a narrow rim stands back from it | a smaller forearm board, with other corners |
| Upper arm, white band | in two, with a fine joint in the middle of each long side | none: it is 406 mm long, the printer's bed 256 |
| Screw heads that show | three in the shoulder's back wall, two on top of the wrist's last shell, four at the base's back | none without glue or clips |
| Lights | **decided: marks,** four pieces a link, two lights on each | the whole arm glows: some 20 lights a link on the same plug, 8 mm of air behind the skin and something to hold them ([figures](developments_plans/ADR-001-hardware_stack/lights.md)). Still possible later, with a new print |

## For all sections

- **Screws:** M3 x 10 throughout. 4 mm of plastic under the head and 6 mm in the metal; plastic to plastic into a heat-set insert where it comes off often.
- **Light piece:** a small board with two lights, [drawn](../Hardware/boards/light-piece/README.md). It goes in from inside, one M3 in its middle, each light behind a 6 mm hole. A clip in the skin holds its cable within 30 mm of each plug, as these plugs have no latch.
- **Fan:** one size for all, 25 x 25 x 10 mm, 5 V, held by two M3 x 10 beside it, a wide washer under each head, which reaches over its edge. A small plug in each fan's wires lets the shell come off with it. **Which section has one, and why** ([the sum](accuracy.md#heat), nothing measured; in brackets how much warmer it may turn out). At 70 °C the control board stops the arm:

  | | Its board without a fan of its own, °C: printing, and 2 kg held for good | With it | |
  |---|---|---|---|
  | Shoulder | 76 (+14), 89 (+18) | 62 (+13), 70 (+14) | **Fan.** Its motor is the warmest of the arm as well |
  | Upper arm | 65 (+11), 75 (+14) | 56 (+11), 64 (+13) | **Fan.** Without it the arm could stop in a long print |
  | Forearm | 65 (+8), 67 (+8) | 48 (+5), 51 (+6) | **Fan.** It would stay under 70 on paper, but too narrowly to count on, and the fan takes 17 off |
  | Base | 54 (+11), 62 (+14) | 52 (+11), 60 (+13) | **Seat only.** A fan gains 2, and it is one more part that wears. Its two places in the board's plug stay free, no wires are laid |
  | Wrist | no board there | | **Seat only,** over J5's motor |
- **Air:** in through slots in the wall before the fan's seat, out through slots on the other side. They are 3 mm wide, with or without a fan, so no finger gets in. None is in a face that looks up over the work, where powder could fall in. How well this cools, with a fan and without: the table above.
- **Printing:** ABS on the X2D, wall 2 mm. Four pieces need a little support or a steeper wall; it says so at each.

## Base

![The base's skin apart](pictures/skin/base.png)

**Drawn** (`base_pieces` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)), 119, 24 and 7 g with solid walls.

- **Split:** a large front piece with three sides and the top, and a cover over the control board, whose corner beside the touch probe's holder is a piece of its own. In one piece the skin could never come off, as the arm stands on it; and with that corner in one piece the cover would meet the holder. On the two slanted walls beside the opening the joint runs down at 45°: level, the front's rear corners would begin in the air as it is printed. So the cover has a blunt tongue on either side of the opening, seen from behind only.
- **Held:** the front piece by four feet on the base plate, on ADR-008's threads at x 93, y ±19 and x 17, y ±95. The cover and its corner by two screws each from behind, into inserts in the front piece. The corner's wall lies over a lip of the cover, 6 mm wide, and so holds its edge there. All eight screws M3 x 10.
- **Off, with the arm's base at any angle,** so also when it cannot turn: the corner first, 50 mm back, then slanted inwards between the holder's post and the control board, and out. Then the cover straight back, then the front piece forwards; its lights' and fan's plugs are pulled first. The front's top is open at its two rear corners, over a place of 32 x 17 mm: there the shoulder bracket's foot is in the way when the base stands turned to one side.
- **Top at 128.4 mm over the bench.** The camera yoke, the metal arch that carries the shoulder's two cameras, sweeps all the way round just above, its underside at 130 mm.
- **Stays open:** the back, for the control board; the lower rear corner on the open side, for the wires from the bench.
- **Lights and fan:** two light pieces on each side, 42 and 108 mm over the bench, each on one M3 x 6 from inside, a ledge against turning. The seat for a fan between those on the upper arm's side, behind four slots; it stays empty. Air leaves round the turning shoulder and at the back.
- **Cables:** ten small eyes for ties along the walls, one within 20 mm of each light's plug.
- **Printed** upside down, all three, without support: every slope is 45° or steeper, and the widest bridge is 7 mm, in the feet. The checker for printed parts finds no fault in any of the three. It warns of two things that stay: the sharp upright edges, which are the skin's look, and the edges of the holes in the top without a bevel, where nothing has to fit.

## Shoulder

![The shoulder's skin apart](pictures/skin/shoulder.png)

**Drawn for the PHU20,** the motor of this run (owner, 2026-12-27). If a PHU25 comes in a later one, this section is drawn again ([ADR-006](developments_plans/ADR-006-shoulder_motor/README.md)).

**Drawn** (`shoulder_body` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): one piece, 88 g with solid walls, 7 more than before. Its back wall stands 5 mm further out than in the first drawing: six thick wires turn round there between the T board and the joint.

![The shoulder's skin from inside](pictures/skin/shoulder-inside.png)

- **Held** by three M3 x 10 from behind, through holes in its back wall, into the bracket's upright. The key goes 92 mm deep, so the long one.
- **What keeps a part from turning on a single screw:** only the four light pieces hang on one, and each lies along a ledge, as in the upper arm.
- **Off,** the upper arm level: 40 mm up, 9 mm back, then up. Straight up it would catch the head of the upper stop's screw with its lowest foot. J2's thin wires are held in with a finger as the fan passes them. The shell comes off before a shoulder camera's holder does.
- **Room for what stands in its way:** a bulge over the head of the stop's screw, open downwards, and on the open side the lower edge goes round the camera yoke and the cameras' wires.
- **Lights:** two pieces on each side, askew, with the 12 mm for each plug. Thick wires, bracket and motor set where they lie: the nearest wire passes a plug's room by 1.6 mm.
- **Fan: fitted from the start,** in the back wall beside the T board, blowing on the shoulder's motor, the warmest place of the arm. It hangs on the T board's own fan plug. The air leaves through slots in both sides beside the motor's front, and below.
- **Cables:** three eyes for ties: two over the top, for the cable between the lights on both sides, and one for the small plug in the fan's wires.
- **Printed** standing on its back wall, without support.

| | PHU20, as drawn | PHU25 |
|---|---|---|
| Shell | its shape stays | 10 mm higher and about 20 wider: the motor is Ø110 instead of Ø90, its axis at 201 mm |
| Threads | as listed below | the same three, further out with the motor's ring |
| Motor's housing over the room, 2 kg held stretched out for good; 60 °C are allowed | 33 °C with the load on the flange, 37 with the gripper; each may be 11 to 13 warmer | some 4 to 6 less |

## Upper arm

![The upper arm's skin apart](pictures/skin/upper-arm.png)

**Drawn** (`bands`, `frames`, `cap`, `body`, `drum` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): seven pieces, 504 g with solid walls, as much as before.

![The body of the upper arm's skin from inside](pictures/skin/upper-arm-inside.png)

- **Held:** the dark frame on the bar's two rows of threads, all white pieces into the frame. No new thread. Three screws for each half of the frame, six in all.
- **Split:** band and frame are both too long for the bed. The band is cut at x 152 and the frame at x 137, so that each bridges the other's joint.
- **Off:** everything outwards: body, cap, drum, frame, band. Beside the elbow's T board the frame has no foot, and its long edges stand 1.5 mm further out, so it comes off past the board. None of it shows. Only J3's thin tap wire has to be held aside at the elbow's half.
- **Lights:** one piece on top, one on the slanted face above, one on the main face, one below. From above and from outside a camera sees four lights, from below two. [ADR-001](developments_plans/ADR-001-hardware_stack/README.md) asks for two pieces on either side; the inner side is bare metal, along which the forearm passes.
- **Each light piece hangs on one screw and lies along a ledge,** 48 mm of its 57 mm length: whichever way the screw turns it, one of its ends meets the ledge after about half a degree. No other piece of base or upper arm hangs on a single screw.
- **Marks:** no two pieces lie in line. The one on the main face lies 20° askew, the one on the slanted face 15°.
- **Fan** near the elbow, over the T board, behind four slots. The air runs along the bar and leaves through four slots in the lower side, near the shoulder.
- **Fitted from the start.** While 2 kg are held in the gripper stretched out for good it takes the elbow's motor from 46 degrees over the room to 31, and the T board beside it from 75 °C to 64 ([the sum](accuracy.md#heat)). It does little for the shoulder's motor, which has its own.
- **Cables:** six eyes for ties, five on the lights' way round from the T board and one at the small plug in the fan's wires.
- **Printed:** band, frame, cap and drum lying flat. The faceted body stands on its shoulder end, 204 mm high, on two narrow ends of its walls: with a wide brim, and support.

With a PHU25 the bar's round end and with it cap, band and frame grow at the shoulder. How they are held stays.

## Forearm

![The forearm's skin apart](pictures/skin/forearm.png)

**Drawn** (`fore_back`, `fore_rim`, `fore_front`, `fore_frame` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): six pieces, 229 g with solid walls, 25 more than before.

![The deep shell of the forearm's skin from inside](pictures/skin/forearm-inside.png)

- **Why it changed:** the forearm's board reaches further out than the round shell did, which cut through the board's corners and could not be pulled off past it.
- **Split:** the deep shell has a wider elbow end. The strip round the elbow is a rim of its own, in two halves.
- **Held:** the frame's upper half on two threads that were there, its lower half on the new one. The thread at x 430 below stays empty: the earth wire runs over it. Front and rim screw into the frame from the sides. The deep shell hangs on four screws from behind, down long posts: two into the frame, two into the rim. All M3 x 10.
- **What keeps a part from turning on a single screw:** each light piece lies along a ledge, as in the upper arm. The frame's lower half has one foot, and its rail lies along the metal's edge, 0.4 mm from it, until front and rim tie the two halves together.
- **Off,** the elbow bent by 30°: the deep shell outwards, the front to the other side, the rim's halves 115 mm back along the arm past the elbow and then to the side, as a post of the base stands further back, then the frame up and down.
- **The frame goes round what lies there:** above over the wrist camera's plug, with a web down to its feet outside the plug's thin wires; below over the earth wire.
- **Lights:** one piece on top, one below, one on each of the two slanted faces: four lights from above, from below and from outside. Those on top and below sit near the wrist: further back the board's edge would catch them as the shell comes off. **Fan** in the middle of the deep shell, over the board, behind four slots; the air leaves through four slots below, at the elbow. It is fitted, and an eye in the back wall holds the small plug in its wires.
- **Weight:** with skin, light pieces, cables and fan in it the elbow's motor needs 26.8 of its 27 N·m at full stretch with 2 kg. So forearm and wrist may still gain about 0.1 kg.
- **Printed:** deep shell and front lying on their large faces, without support. The front's slanted edges are 47° steep for it, so they are narrower than before. The rim stands on its ring, with a little support along its two straight ends. How the frame lies and what support it needs is on its making sheets, [upper half](making-sheets/skin-forearm-frame-upper.md) and [lower half](making-sheets/skin-forearm-frame-lower.md). Its strip across the face, the floor of the groove, is 1 mm thick, as much as the front shell leaves room for; fitted, it rests on the metal.

## Wrist

![The wrist's skin apart](pictures/skin/wrist.png)

**Drawn** (`wrist_body`, `wrist_cap`, `wrist_seam`, `tip_shell` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)): four pieces, 122 g with solid walls, 1 less than before.

![The body of the wrist's first half from inside](pictures/skin/wrist-inside.png)

- **First half:** the body on two threads in wrist bracket 1, reached with the cap off, past the motor. Four screws go through the cap and the dark ring into the body's corners behind the motor and press the ring between the two. Cap and rear wall leave room for J5's power wire.
- **Second half:** one shell on two threads in wrist bracket 2, the key through its top. Its round back and its sides stand back a little, so that at J5's full bend it passes the laid wires with 1.8 mm. It is cut back 0.5 mm on both sides where the heads of the wires' ties pass it at the full bend. In front its lower edges end higher up, where the motor's way in would leave the wall less than 1 mm.
- **What keeps a part from turning on a single screw:** nothing here hangs on one.
- **Off:** cap, ring and body to one side, the shell to the other.
- **No lights and no board here.** One place for a fan over J5's motor is kept, in the body's rear wall behind four slots, as [`accuracy.md`](accuracy.md#heat) asks; the air leaves through four slots in the round end. It draws its air from the gap to the forearm, 6 mm. **With a fan in it,** J5's power wires have to be pushed in by some 6 mm while the body comes off: they bow out past the fan there.
- **Printed:** the first half's three pieces standing on their outer ends, the shell on its top, all without support. The shell's slanted faces are a degree or two steeper for it.

## Threads the metal has for it

M3, 8 mm deep; in wrist bracket 2 right through its 9 mm. Places in millimetres, with the arm in its zero pose.

| Part | New | Where (x, y, z) | Cut from | Holds |
|---|---|---|---|---|
| Shoulder bracket | 3 | -19, 20.5, 238 · 19, 20.5, 238 · -48, 20.5, 172 | behind | the shoulder's shell |
| Forearm | 1 | 405, 22.5, 160 | the wires' side | the frame's lower half |
| Wrist bracket 1 | 2 | 518, -64, 160 · 518, -64, 220 | J5's side | the first half's body |
| Wrist bracket 2 | 2 | 546, -38, 166 · 546, -38, 219 | J6's side | the second half's shell |
| **Together** | **8** | | | |

- **Fans and lights need none:** they screw into the skin.
- **Each lies on a side that has M3 threads already,** so no clamping and no tool is added.
- **Two pairs are not 38 mm apart** as ADR-008 asks: between them is the joint's motor.
- **Used from what is there or decided:** four of ADR-008's in the base plate, six in the upper arm's rows, two on the forearm.

## Spare threads under the skin

| Threads of ADR-008 | What comes off first |
|---|---|
| Base plate | nothing. Four of the 25 hold the skin's feet; a longer screw can take a fixture on top |
| Upper arm, the two rows | the faceted body, four screws. **Of the eleven free today the skin's frame takes six;** two pairs 38 mm apart stay, both in the upper row |
| Forearm, towards the upper arm | the front shell, four screws |
| Forearm, the board's four posts and those on the wires' side | the deep shell |
| Wrist bracket 1, front | nothing, but the second half's shell passes over them |
| Wrist bracket 2, underneath | nothing |

## What was measured

- **The base, as it is drawn now:** the skin's own check (`CAD/skin/try_skin.py`) finds nothing touched at rest, nor with J1 turned. With all joints turned at random, bare, with the hotend and with the gripper, 470,000 poses that the bare arm can stand in: the covers take away 6 to 9 in 10,000, all with the elbow bent by 110° or more and the wrist down beside the base. The recorded tool changes, the levelling and the search for the shells run with the covers on, and nothing touches. Each cover was moved off in steps of 2 mm along its way. The light piece's own model and a fan's block sit in their seats, 6 mm or more from anything else on the base.
- **The upper arm, as it is drawn now:** nothing touched at rest, nor with a joint turned. With all joints turned at random, bare, with the hotend and with the gripper, 470,000 poses that the bare arm can stand in: the skin takes away 5 in 1,000, all with the elbow folded by 120° or more, bare by 135°, mostly where the wires at J5's back come to the white band. Each piece was moved off in steps of 2 mm, with the elbow at 0 and at 90° both ways. The light piece's own model, room for its plugs and a fan's block sit in their seats, 2 mm or more from anything else on the arm.
- **The forearm, as it is drawn now:** nothing touched at rest, nor with J3 and J4 turned. In the same 470,000 poses with all joints turned at random the skin takes none away. The nearest thing that passes is the lock ring. Each piece was moved off in steps of 2 mm. Lights, room for their plugs and a fan's block sit in their seats, 1.6 mm or more from anything else.
- **The wrist, as it is drawn now:** nothing touched at rest, nor with J4, J5 and J6 turned. In the same poses the skin takes away 7 to 9 in 1,000, as it did before: mostly the cap at the shoulder's bracket, at J2's motor and at the bench. Each piece was moved off in steps of 2 mm.
- **The shoulder, as it is drawn now:** nothing touched at rest, nor with J1 and J2 turned. In the same poses the skin and the lights in it take away 4 to 5 in 1,000, where it was 4 before: where the wires at J5's back come to it. It was moved off in steps of 2 mm, with a fan and the lights in it. Lights and fan sit in their seats, 1.2 mm or more from anything else, and the room for the lights' plugs is free.
- **Every new thread** has solid metal all round it, 1.8 mm at the thinnest, and a straight free way for screw and key past all that is fitted. A second reader measured all of them anew.
- **Eyes and electrics:** each eye for a tie is whole, and light pieces, fans and sensors lie inside with all their plugs and wires. The skin's own check looks at both.
- **Every screw** has the skin under its head and at least 3.5 mm of its thread in metal, in an insert or in plastic: 61 of the skin, 16 of the light pieces, 6 of the fans. The skin's own check looks at each.
- **The light pieces and the fans stand in the arm's model,** as their boards are drawn, where the skin's drawing puts their seats (`CAD/skin/seats.toml`). Nothing comes against them at rest, nor with one joint turned at a time.
- **Strength:** bent with ADR-008's threads and these cut in, the two wrist brackets and the forearm stay 5.3, 3.4 and 8.9 times stronger than needed; two is asked. The shoulder's bracket was not bent.
- **How warm it gets under it:** [reckoned](accuracy.md#heat), with every section's air and the boards in it. The boards stay under 70 °C while printing, nothing is measured.
