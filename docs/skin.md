# How the skin is held, split, printed and cooled

**Agreed by the owner, 2026-12-26.** The skin has its first shape ([`mechanics.md`](mechanics.md#the-skin)). This page settles what is behind it, one section at a time, and ends with what the metal waits for: [the list of threads](#threads-the-metal-needs). **Drawn like this so far: the base.** The other four follow one by one.

**In short:**

- **Eight new threads in metal,** three of them in the shoulder's bracket. The base plate and the upper arm need none.
- **Once drawn like this, every piece comes off with the arm together,** with the long 2.5 mm key of the parts list. Today seven of the fifteen do not even fit.
- **Two sections change their shape:** the base, now in two pieces with a flat top, and the forearm's shell, which reaches 14 mm further past the elbow. The others change in small places.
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
- **Light piece:** a small board with two lights. It goes in from inside, one M3 in its middle, each light behind a 6 mm hole. A clip in the skin holds its cable within 30 mm of each plug, as these plugs have no latch.
- **Fan:** one size for all, 25 x 25 x 10 mm, 5 V, held by two M3 beside it with their heads over its edge. **The skin gets the seats only; no fan is bought** until a board's sensor asks for one.
- **Air:** in through slots in the wall before the fan's seat, out through slots on the other side. They are 3 mm wide, with or without a fan, so no finger gets in. None is in a face that looks up over the work, where powder could fall in. How well this cools without a fan is not summed yet.
- **Printing:** ABS on the X2D, wall 2 mm. Four pieces need a little support or a steeper wall; it says so at each.

## Base

![The base's skin apart](pictures/skin/base.png)

**Drawn** (`base_pieces` in [`skin_fusion.py`](../CAD/skin/skin_fusion.py)), 121 and 29 g with solid walls.

- **Split:** a large front piece with three sides and the top, and a small cover over the control board. In one piece it could never come off, as the arm stands on it. On the two slanted walls beside the opening the joint runs down at 45°: level, the front's rear corners would begin in the air as it is printed. So the cover has a blunt tongue on either side of the opening, seen from behind only.
- **Held:** the front piece by four feet on the base plate, on ADR-008's threads at x 93, y ±19 and x 17, y ±95. The cover by four screws from behind, into inserts in the front piece. All eight M3 x 10.
- **Off,** with the arm's base turned to -135°: the cover first, 50 mm backwards, then up. Behind it stands the touch probe's holder, and at most other angles a camera's bar or the upper arm is over it. Then the front piece forwards; its lights' and fan's plugs are pulled first.
- **Top at 128.4 mm over the bench.** The camera yoke, the metal arch that carries the shoulder's two cameras, sweeps all the way round just above, its lowest bar at 130 mm. **The yoke is still an outline:** when it is drawn as a part, that bar stays at 130 mm or higher.
- **Stays open:** the back, for the control board; the lower rear corner on the open side, for the wires from the bench.
- **Lights and fan:** two light pieces on each side, 42 and 108 mm over the bench, each on one M3 x 6 from inside, a ledge against turning. The fan between those on the upper arm's side, behind four slots. Air leaves round the turning shoulder and at the back.
- **Cables:** ten small eyes for ties along the walls, one within 20 mm of each light's plug.
- **Printed** upside down, both pieces, without support: every slope is 45° or steeper, and the widest bridge is 7 mm, in the feet. The checker for printed parts finds no fault. It warns of two things that stay: the sharp upright edges, which are the skin's look, and the edges of the holes in the top without a bevel, where nothing has to fit.

## Shoulder

![The shoulder's skin apart](pictures/skin/shoulder.png)

**Drawn for the PHU20** (owner, 2026-12-26). If a PHU25 comes after all, this section is drawn again ([ADR-006](developments_plans/ADR-006-shoulder_motor/README.md)).

- **One piece,** as today. Three screws from behind, through holes in its back wall, into the bracket's upright.
- **Off:** straight up. Two things stand in the way today: the end of the upper stop's screw, which gets a pocket open downwards, and the camera yoke's upright, which gets a notch. The shell comes off before a shoulder camera's holder does.
- **Lights:** four pieces fit on its sides, but with 6 mm for each plug where 12 are needed. The new shell has to be that much longer there.
- **Fan:** at the back, blowing on the shoulder's motor, the warmest place of the arm.
- **Key:** 90 mm deep through the shell's back wall, so the long one.
- **Printed** on its back wall; 2 cm² need support.

| | PHU20, as drawn | PHU25 |
|---|---|---|
| Shell | its shape stays | 10 mm higher and about 20 wider: the motor is Ø110 instead of Ø90, its axis at 201 mm |
| Threads | as listed below | the same three, further out with the motor's ring |
| Motor's housing over the room, 2 kg held stretched out for good; 60 °C are allowed | 55 °C with the load on the flange, **66 with the gripper: too warm** without a fan, or without handing the hold to the brakes | 38 and 43 °C |

## Upper arm

![The upper arm's skin apart](pictures/skin/upper-arm.png)

- **Held** as drawn: the dark frame on the bar's two rows of threads, all white pieces into the frame. No new thread. Three screws for each half of the frame are enough, six in all.
- **Split:** band and frame are both too long for the bed. The band is cut at x 152 and the frame at x 137, so that each bridges the other's joint.
- **Off:** everything outwards. Today the frame is caught under the elbow's T board after 12 mm. It loses the one foot that sits under that board, and its long edges move out by 1.5 mm there. None of it shows.
- **Lights:** one piece on top, one on the slanted face above, one on the main face, one below. From above and from outside a camera sees four lights, from below two. [ADR-001](developments_plans/ADR-001-hardware_stack/README.md) asks for two pieces on either side; the inner side is bare metal, along which the forearm passes.
- **Fan** near the elbow, over the T board.
- **Printed:** band, frame, cap and drum lying flat. The faceted body stands on its shoulder end, 204 mm high; 3 to 4 cm² need support.

With a PHU25 the bar's round end and with it cap, band and frame grow at the shoulder. How they are held stays.

## Forearm

![The forearm's skin apart](pictures/skin/forearm.png)

- **Why it changes:** the forearm's board reaches further out than the round shell. As drawn, the shell cuts through the board's corners and could not be pulled off past it.
- **Split:** the deep shell gets a wider elbow end. The strip round the elbow becomes a rim of its own, in two halves.
- **Held:** the frame's upper half on two threads that are there, its lower half on one new one. The thread at x 430 below stays empty: the earth wire runs over it. Front and deep shell screw into the frame, the rim's halves into the frame's ends, the deep shell's elbow end into the rim.
- **Off:** the deep shell outwards, the front to the other side, then rim and frame up and down.
- **The frame's lower half** gets a channel for the earth wire, which it cuts today.
- **Lights:** one piece on top, one below, one on each of the two slanted faces: four lights from above, from below and from outside. **Fan** in the middle of the deep shell, over the board.
- **Weight:** the new shape is about 7 g heavier. For forearm and wrist 0.1 kg is left before the elbow's motor has no reserve. Light pieces, cables and a fan come out of it too, some 20 g by guess.
- **Printed** lying on their large faces. The rim's small hooks need a little support. The front shell's slanted edges lie too flat to print in the air, 16 cm² of them: they are made steeper.

## Wrist

![The wrist's skin apart](pictures/skin/wrist.png)

- **First half:** the body on two new threads in wrist bracket 1, reached with the cap off. The dark ring and the cap behind it screw into it as drawn. Both get room for J5's power wire and its clamp, which they touch today.
- **Second half:** one shell on two new threads in wrist bracket 2, the key through its top. It is cut back 0.4 mm where the heads of the wires' ties pass it.
- **Off:** cap, seam and body to one side, the shell to the other.
- **No lights and no board here.** One place for a fan over J5's motor is kept, in the body's rear wall, as [`accuracy.md`](accuracy.md#heat) asks. The gap to the forearm behind it is 9 mm, through which it would draw its air.
- **Printed:** the first half's three pieces flat, without support. The shell's two slanted walls lean a degree or two too far to print without support: they are drawn that much steeper.

## Threads the metal needs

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
- **The forearm was drawn as a trial** and held against everything on the arm in the same way: nothing is touched at rest, nor with J3 and J4 turned, and its pieces were pulled off.
- **The other sections** were measured as they were first drawn, without the changes named here.
- **Every new thread** has solid metal all round it, 1.8 mm at the thinnest, and a straight free way for screw and key past all that is fitted. A second reader measured all of them anew.
- **Every light and fan seat** is 1.5 mm clear of the arm.
- **Strength:** bent with ADR-008's threads and these cut in, the two wrist brackets and the forearm stay 5.3, 3.4 and 8.9 times stronger than needed; two is asked. The shoulder's bracket was not bent.
- **Not yet:** for the other sections, poses with several joints turned, slots, clips and screw seats; they follow with each one's drawing. How warm it gets under the skin, once four are drawn.
