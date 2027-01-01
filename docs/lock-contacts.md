# The tool lock, contact by contact

Where two parts of the lock and of a tool's holder touch: what presses there, what gives first, how it wears, and the tests that settle what sums cannot. How the lock works is in [`mechanics.md`](mechanics.md#the-tool-mount), why it was chosen in [ADR-021](developments_plans/ADR-021-simpler_tool_changer/README.md).

**Nothing here has been measured.** Forces and stresses are sums from the drawing (`python CAD/tool_mount.py`, two minutes; the ring and the flange's wall by finite elements). Wear is counted with handbook figures that are good to a factor of ten either way.

**The measure is 20,000 tool changes,** ten a day for five and a half years.

## The answer

- **Nothing in the lock breaks in use,** and in the hardest knock that J6's bearing stands, 42 N·m, nothing in it bends for good.
- **What wears in the lock are the three pads of plastic,** the cheapest piece in it. J6 feels it at every change, as the lock then shuts a little later.
- **What wears first at the mount are the gold tips of the spring pins** in the contact block, and that is not the lock's doing. A look with a loupe settles it, the second test below.

## Each contact

Forces are for one place, at rest and in the knock. "x2" means the part stands twice what is asked.

| Contact | What presses | How it stands that | After 20,000 changes |
|---|---|---|---|
| ball on its two pins, hard steel | 115 to 306 N a pin, 940 in the knock | dented by 0.0003 mm at work, by 0.002 in the knock | lasts, a wipe of oil against rust |
| pad on a ramp of the ring, POM on hard coat | 170 to 410 N, 820 in the knock | x1 in the knock at 80 °C, counted as if only 4 parts in 10 of the face bore; at rest x4 | loses 0.01 to 0.13 mm. That is 0.2 to 3° more for J6 |
| a pad's slow creep under the pull | the same, for years, up to 80 °C | the pull sinks by 5 to 19 %, and the next change brings it back. The tool still lifts at 6.6 N·m only, where 4.1 are asked | – |
| head on the ring's flat back, steel on hard coat | 170 to 410 N, 830 in the knock | its ring of contact is 9 wide; it slides there as the lock shuts | the coat loses 0.001 mm greased, half of it if badly greased |
| the ring, bent between heads and pads | the same | 25 to 141 MPa at rest, x3.2; x1.4 in the knock | no wear, and far below what tires it |
| the flange's wall between pads and pins | the same | x5.0 at rest, x1.4 in the knock | – |
| shoulder screw on its washer on the tool plate | its own tightening, 1.5 N·m | the washer passes it on to the aluminium over a ring 9 wide | glued. A paint line shows whether it has turned |
| the open ring on its stop | up to 370 N | x4.4 | – |
| lever end on a stud of the holder | 240 N each as the lock opens, more for a few thousandths of a second as it comes | the stud keeps x1.8 | a flat on the stud, seen from outside |
| tool on the slip tape in the recess | its weight, 10 to 30 N | – | the tape is changed when it is worn |
| spring pins on the gold pads | 1.2 N | – | **not shown.** By the handbook the gold of a small pin is through after some ten changes, that of a large one after 5 to 226 |

**Grease:** one without MoS2 and without PTFE, on pads, ramps, heads and hub. With either of the two the friction could fall below what holds the ring shut. Thin oil on balls and pins, where grease would hold grains. Neither ever on the gold.

**The gold on the pads and pins.** The tools' pads have hard gold, by the handbook 540 to 740 changes of the 10,000 one tool sees ([its page](../Hardware/boards/pad-board/README.md)). The pins' tips go first: they meet every tool, and always with the same spot. A lubricant would help the gold, but a waiting tool lies with its pads open and face up, and powder would stick to it. Gold rubbed through is not yet a bad contact: 48 V break through what grows on nickel, "tool present" and CAN carry too little for that. If the tips do not last some hundred changes, the block takes other pins.

## Hard hits

- **A knock on the tool.** From about 8 N·m a ball begins to lift, at the weakest the lock can be. At 42 N·m the tool gapes by half a millimetre and falls back. After that its tip is measured again.
- **A twist,** and what a tool may ask in all: [`mechanics.md`](mechanics.md#what-a-tool-may-ask-of-the-mount).
- **The arm comes down on a holder that is full or off its place:** 380 N at most, straight down. A nick; the arm notices and stops.
- **The 48 V die as a tool slides in:** the wrist or the tool lands on the holder with up to 860 N. The lock carries none of it ([`mechanics.md`](mechanics.md#changing-tools)).
- **A tool dropped onto a screw's head** bends the screw or sinks its seat. After any fall: the three heads' heights with a calliper, a new screw where one leans, the tip measured again.
- **A hard grain between a ball and its roller:** the lock shuts over it, and up to 0.8 mm nobody notices. Up to 0.28 mm the tool still sits firmly, with its tip up to 0.4 mm off (`python CAD/lock_what_if.py`). A soft one leaves no mark, sand leaves pits.

## The tests that settle it

The first needs only J6, a flange, a ring and a tool plate on a table, with a bar that holds the lever ends. The arm runs the next three by itself, at one holder.

1. **The pull and the friction.** Shut the lock five times with 7.5 N·m and tip the tool with a lever and a luggage scale until it gapes: straight off each of its three balls in turn, and the lowest of the three counts. Tipped between them it takes up to twice as much.
   - **8 to 21 N·m is good.** Under 8 the heaviest work a tool may ask for may lift it once the pads have settled. Over 21 J6 may not open the lock any more once the grease is old.
   - **Then the pull is set to the middle.** J6's `shut_torque` in `arm/arm.toml` is changed in proportion, so that the tool gapes at about 13 N·m: if it gaped at 10, from 7.5 to 9.8. Never over 11, as J4 then gives way before J6 at the touch probe's holder; a tool that gaped at 8 comes to 11.7 with that, which will do. The number reaches the control board with its program. What follows is tried with the new one.

   Leave it shut for three days and open it: under 11 N·m is good. Shake it for an hour: the ring has not moved. Twist the tool to and fro with a bar, 1,000 times by 1.5 N·m to each side, then 1,000 times by 3: a fine line drawn across ring and flange has not parted. If it has, the swing at which it begins is what a tool may ask. Shut and open it 1,000 times: the pads show no groove, the ramps' coat is whole.
2. **The pads and the pins' tips,** with a tool that is really taken and put back 1,000 times. A look with a loupe at 100, 300 and 1,000, at the six small pins first, and the reading of "tool present" written down at every change. Good if the readings stay steady and no grey nickel shows on the pads. On the tips it may.
3. **The screws' seats:** a paint line over each shoulder screw's head and its height, before and after. Good if no line has turned and no head has moved by more than 0.02 mm.
4. **The recess with its tape:** a tool put back 1 mm high and 1 mm off, twenty times. Good if it slides home every time.
5. **The knock,** by hand: 10 kg on a bar at 0.43 m, in six directions. Good if the tip comes back within 0.02 mm.

## Not known

- **Whether a twist that swings walks the ring open.** The heads drag the ring to and fro, and it goes more easily down its ramps than up. By sum that begins at a swing of 0.9 N·m, or only at 9. It would stop for good if the pads rubbed clearly more than the heads: with grease on the heads alone, if dry POM has 0.23 or more. The lock then pulls less, 326 N at the least. So that is tried only if the test shows that the ring walks.
- **The friction** of greased POM on a hard coat, 0.08 to 0.15 assumed, and whether the ring sticks after days under pressure. Both ways of being wrong are mild and seen ([ADR-021](developments_plans/ADR-021-simpler_tool_changer/README.md#what-nobody-knows-yet)).
