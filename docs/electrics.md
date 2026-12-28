# Power, wires, tools, cameras, boards

The wires that pass a joint are in [`arm/wiring.toml`](../arm/wiring.toml) (`python arm/wiring.py` checks them, `python arm/wiring.py list` prints the lengths to cut). Every cable, the short ones too, is in [`arm/cables.toml`](../arm/cables.toml), from pin to pin (`python arm/cables.py list`). Where everything bought
sits is in [`arm/bought.toml`](../arm/bought.toml). What to buy is in [`BOM.csv`](../BOM.csv), and nowhere else.

The computer, the set of boards, the cameras and where control and power are kept apart: [ADR-001](developments_plans/ADR-001-hardware_stack/README.md).

**Two parts of this page still show the arm as it was before its wiring was drawn anew:** "Wires", and which plug is reached how. Until they are renewed, [the agreed wiring](developments_plans/ADR-013-v2/wiring.md) holds where it differs.

![Power and data from the bench to the tool](pictures/power.svg)

## Power

| Subject | Decision | Why |
|---|---|---|
| Order along the line | wall, UPS, main switch, 48 V supply, diode, main fuse, two stop contactors, braking module, plug, arm | each reason in [`safety.md`](safety.md) |
| Trunk | one 48 V pair, 16 AWG, through J1, J2 and J3 to the forearm, over a T board at each big joint | in a chain, J2's circuit board would carry everything after it, and EYOU gives no figure for that. EYOU's manual says the same: a tree for big joints, a chain for small ones only |
| Where its wires end | at a plug on both sides of J1, J2 and J3: an XT30, soldered on | a broken piece is replaced alone. The XT30 is the plug the joints have, and goes in one way only |
| Wrist's 48 V | three pairs from the forearm board, 20 AWG, one each to J4, J5 and J6, each behind a fuse of 5 A | the wrist's wires wear first. They come off as one module with the wrist, and a short in one takes only its own fuse |
| Main fuse | 10 A, a 58 V type | car fuses are for 32 V. Such a fuse may take half an hour to blow at 135 %, so the trunk stands 13.5 A |
| Clamp at the arm's foot | burns what a hard stop sends back, above 56.2 to 57.4 V | the box's braking module does it from 54 V on. The clamp is there for a dead module or an unplugged trunk ([its page](../Hardware/boards/clamp/README.md)) |
| Tool power at the mount | 48 V, 120 W at most, on only while a tool is locked and has said which it is | no converter sits in the arm. The gripper [makes the 24 V](../Hardware/boards/gripper-supply/README.md) of its motor itself |
| Hot tool's power | 24 V from the power box, two wires of 18 AWG along the filament's tube, 2.8 m | the Rapido takes 143 W, 6 A, for about a minute. That goes round the arm and not through six joints. In its holder the tool has no power |
| 24 V in the power box | two supplies, one for the stop circuit alone and one for the hot tool, behind the same main switch and UPS | a short in the hot tool's long wire then takes nothing from the stop contactors, which would drop the arm. A contact in that wire lets go in every stop, and when the control board's watch no longer permits it |
| Second power socket on a joint | covered with an empty plug | its pins are bare, and live |
| Returns and earth | the arm's are joined in one place, in the power box, the hot tool's with them; the control side's zero is tied to none of them; on each board the 5 V return is tied to the 48 V return | otherwise 48 V on the metal goes unnoticed |
| Zero of the tool's CAN line | meets the mount's return through 2 kΩ, on every tool | should the hot tool lose its own return, 12 mA go this way and not its 6 A |
| Earth wire | from lug to lug, one on every link, no toothed washers. Each lug takes two wires, one in and one on. The tool flange has none: there the contact block's two ears, each under a screw, do the same | bare aluminium grows a skin, but a tightened screw's thread breaks it: lug, screw, metal. The same for each joint's housing. Measured at every lug as it is fitted |

- **180°/s² is a limit set in the controller.** Faster starts cost current: 600°/s² takes 12 A through the base.
- **In a short the supply does not switch off.** It keeps giving 16.5 to 19.6 A until the fuse blows, a minute and a half at worst. The trunk and the T boards stand that.

### Pin 3 of a joint's CAN socket

**It is the joint's metal shell,** by EYOU's user manual: "Metal Shell Ground" (page 43), a "low-impedance" way out for interference and static (page 77). So from pin 3 to bare metal it has to beep. What to do when it does not, no paper of theirs says.

**The arm does not need it for CAN.** The lines have their zero on the 48 V return: the control board gets it with the power box's signals, each joint with its 48 V. That a joint's CAN part hangs on that return inside is what we assume; no paper says it. The thin wire from pin 3 to the earth lug only gives the shell a second way to earth, beside the screws that hold the joint.

| Pin 3 to bare metal | Pin 3, or the metal, to the power's minus | What to do |
|---|---|---|
| beeps | silent | as planned, with the thin wire |
| silent | silent | Again, on the other CAN socket and on another spot, scraped bare: anodised metal does not conduct. Still silent, and the other joints are the same: build it in, with the thin wire, and write it down. Only this one is silent: put it aside and ask EYOU, as something inside it is not as in the others |
| either | beeps | no thin wire at any joint: a broken trunk would send its current through it |

Between pin 3 and the power's **plus** it never beeps. If it does, that joint gets no power and EYOU is asked.

### The power box

![The circuit of the power box](pictures/power-box.svg)

A closed steel case, 500 x 400 x 150 mm, hung under the bench's front edge: the reset button is then where the person stands, out of the arm's reach.
`python sim/stop.py` breaks every part of the stop circuit in turn and prints what the arm does.

| Part | Why this one |
|---|---|
| 48 V supply, Mean Well RSP-750-48 | It draws half the mains current of the common LRS-600 for the same power, so a UPS of 1350 VA is enough where that one needs 2000. It holds its current limit instead of switching off. It has an input that switches it on and off |
| UPS, CyberPower CP1350EPFCLCD | The whole bench asks some 500 W and 600 VA of it at the very worst, with the hot tool heating: about 60 % of what it gives. A Jetson Orin Nano, 25 W, takes no more than the small computer counted in there. It switches over in 12 ms at most; the supply bridges 29 ms in the arm's worst move, 160 ms holding still. Bought in New Zealand, for its sockets |
| Safety relay, Omron G9SE-221-T05 | Does the two steps of the emergency stop in one part: two contacts open at once, two half a second later. It checks its own contacts, takes it for a fault when only one of its two inputs goes off, and wants a reset by hand |
| Stop contactors K1 and K3, two Schneider LC1D09BDC | Each breaks 20 A at 48 V with one of its three contacts; all three are in a row. They sit one behind the other in the 48 V, each on its own contact of the safety relay, so either one alone stops the arm. The BDC at the end matters: 24 V DC. The figures are those of the LC1D09BD, sold outside China |
| Supply relay K2, Omron G7SA-3A1B | Its contacts are forced to move together, so the one that says "has let go" cannot lie. A common relay may. Gold on its contacts, for the few mA of the supply's input |
| 24 V supply of the stop circuit, Mean Well HDR-30-24 | Its coils, lamp and signals take 0.7 of its 1.5 A |
| 24 V supply of the hot tool, Mean Well NDR-240-24 | The tool takes 7.3 A for about a minute and 5 at most after that; this gives 10. In a short it holds its current until the fuse of 7.5 A has blown, ten minutes at worst; the wires stand that. Set to 24.7 V, as its wires lose 0.9 |
| Hot tool's relay K4, Finder 46.61.9.024.4040 | Its contact stands 80 A for 5 ms: the tool's board takes 60 to 100 A for 0.1 ms each time it closes, which may weld a common relay. Its coil takes 20 mA, less than half of what the control board's contact may switch. The diode across the coil sits in its socket |
| Braking module, HEXMOVR ABClamp02 | Stands 100 V where the common one stands 60, and the arm can lift the line to 60. Its own 10 Ω resistor is enough for stops from the speeds the controller allows. A second resistor can be added on its terminals |
| 48 V plug, type XT60 (Amass) | One socket, and a plug on the arm's wires and on the bench lead: only one of the two can have 48 V. Its figures are below |
| Diode, Mean Well DRDN20-48 | Loses 0.25 V, so it needs no heatsink. Its DC OK contact tells the computer that the supply gives 48 V |

- **Any one part may fail, and the button still stops the arm.** Reset works only once K1, K2 and K3 have all let go, so a contactor or relay that stuck is found at the next start.
- **Nothing sparks when the arm is switched on.** The two contactors close first, on a dead line. Only then can their own spare contacts pull in K2, which tells the supply to run.
  A resistor on either side of the contactors empties what a stop leaves charged: the supply's side within five seconds, the arm's side, where the braking module has a capacitor, within three.
- **Two mains fuses, one in each wire, ceramic and marked H.** In a short the wall gives hundreds of amperes, through the UPS too. A ceramic one breaks 1500, a glass one, marked L, only 63, and may burst.
- **The mains earth goes from the inlet's pin to a screw of its own on the case,** and from there to the door, the mounting plate, the 48 V supply, the hot tool's supply, the diode module and the one joint of all returns. Without it the supplies' filters put some 115 V on box and arm, too weak to harm; but the first fault then puts 230 V on the whole arm, and no fuse blows. So before the first power: under 1 Ω from the earth pin of the lead's plug to the arm's last earth lug.
- **230 V stays in the box with the main switch off:** at the inlet's lugs, as far as the switch. The same with the wall plug out, from the UPS. So those lugs are insulated, and the lid says: "First pull the lead out of this box, not the wall plug." If only one of the two fuses has blown, the box looks dead and is not.
- **No wire that leaves the box is joined to the coils of K1, K2 or K3.** So 48 V that touches a wire on the arm cannot hold them in, and the button works all the same. The hot tool's relay hangs on one of the quick contacts, as its coil's wire goes out to the control board and back; a diode there keeps 48 V out of the 24 V supply.
- **The hot tool goes dark at once in every stop,** not half a second later, and stays so until reset. Whether K4 has stuck the control board tries before each start with a hot tool on ([its page](../Hardware/boards/control/README.md)).
- **The emergency stop button is wired in for good.** Only the hold-to-run grip has a plug, and a plug with two bridges takes its place. On one plug, the bridges would switch off the button too.
- **What one sees with the box shut:** the lamp in the reset, lit while the safety relay lets the arm drive. It hangs on the relay and not on the 48 V: with the 10 A fuse blown it is lit all the same. That the 48 V are really there each joint shows by its own light, on the face with its sockets (EYOU's user manual, page 47).
- **The supply's small plug (CN50) needs four bridges:** 1-2, 3-4, 5-6 and 7-8. Only 13 and 14 go to K2. The plug it comes with bridges those too, and then the supply always runs.
- **The arm's 48 V go through a plug inside the box, and there is one socket for it.** The bench lead, which feeds single joints while the arm is built or mended, ends in the same plug. So the arm and the lead never have 48 V at once. Otherwise, with the wrist on the bench, a loose plug of the trunk would be live as well.
  The arm's wires stay on their terminals: from the two with the 48 V a short pair of wires leads to the arm's plug. The lead's earth has a terminal of its own, joined to the arm's. The socket is the half with the sleeves, so nothing bare is live. The plug is moved with the main switch off.
  The lead has a gland of its own (M16, its wires with a short piece of the woven sleeve round them) and stays in it for good, as the box is shut while it feeds a joint. While the arm runs, the lead's plug is out.
- **What that plug carries:** 30 A by its maker, 20 A with wires of 16 AWG as here, 40 A for a minute ([sheet](https://electrokit.com/upload/quick/cc/af/7822_410235149en-tds.pdf)). The arm takes 8.7 A for a second at most, reckoned with more at its mount than a tool may take. The 10 A fuse may let 13.5 A through for half an hour, and in a short 19.6 A for a minute and a half at worst. The joints' own type, XT30, is listed at 15 A, less than that short.
- **Eleven terminals lead to the arm, the control board and the hot tool, one more to the bench lead, and each gets its own label.** `python arm/cables.py colours` prints them, with the colour of the wire that goes on each and the pin at its other end. The three signals for the control board are the safety relay's contacts 13-14 and 23-24, as printed on it, and "48 V is there". Their wires and those of the hot tool's contact are thin, as the board's plugs take nothing thicker, and leave the box together with the arm's.
- **The way from the box to the arm is under the bench's top** and up through a hole of Ø30 behind the base plate. Nothing else goes through that hole: the computer's cables go over the bench's rear edge. The gland is in the box's side, high up and next to the terminals, as the mounting plate stands before the rear wall. The wires are cut for 1.8 m: 1.4 to the gland, the rest for the frame's beams and inside the box.
- **Everything that leaves the box for the arm and the hot tool runs in one woven sleeve, through one gland:** the trunk, the earth, the hot tool's pair, the signals and the wires of its contact, twelve wires, about 8 mm with the sleeve. The sleeve keeps them together and takes the rubbing; the gland (M20) grips it with the wires inside. Behind the gland each thin wire keeps a small loop, so that no pull reaches its terminal. At the base plate's edge the sleeve ends, and the printed clamp there grips the wires bare: it takes the pull at the bench's side, for the plug at the control board too. The hot tool's pair goes on from there to the camera's mast. The sleeve does not stop a hard blow, but the emergency stop works all the same, as its contacts are in the box and cut the 48 V there.

### What its terminals have to show

Before any cable of the arm, the hot tool's wires or the bench lead go on. The arm's 48 V plug is in its socket, the stop button and the grip are connected, a piece of wire joins the two terminals "hot tool's contact" in place of the control board, the meter's black tip is on "48 V, return". **Four terminals are one point, 0 V in every state:** the 48 V return, the earth, the return of the signals and the hot tool's.

First with the main switch off, on ohms:

| Between | Has to show | If not |
|---|---|---|
| those four, the case, the door and the earth pin of the mains lead's plug | under 1 Ω, each to each | an earth or the joint is open: no mains before it is found |
| "48 V, plus" and "48 V, return" | climbs, and stays near 470 Ω or somewhat below | about 10 Ω: the braking module is stuck on. Near 0: a short |
| behind the 10 A fuse and "48 V, plus", with K1 pushed in by hand, then K3, then both | some hundred Ω with one, under 1 Ω with both | under 1 Ω with only one: they sit side by side and not in a row, or the other one is stuck |
| "hot tool, plus" and "hot tool, return" | open | near 0: a short. Anything else: K4 is stuck shut |

Then on volts, in this order:

| State | 48 V, plus | contacts 13-14 and 23-24 | hot tool, plus | 48 V is there |
|---|---|---|---|---|
| Main switch on, reset not pressed | 0 | 0 | 0 | 0 |
| Grip held in its middle, reset pressed and let go: the lamp in it is lit | 47.5 to 48.3 within two seconds | 23.5 to 24.5 | 24.4 to 25 | 23.5 to 24.5 |
| Stop button pressed, at once | still 48 | **0** | **0** | still 24 |
| half a second later | falls, 0 after three seconds | 0 | 0 | 0 after about a second |
| Stop button let go, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the grip let go; the same once more with the grip squeezed hard | as with the button | as with the button | as with the button | as with the button |
| The grip back in its middle, reset not pressed | 0 | 0 | 0 | 0 |
| Reset again, then the wire between the two terminals "hot tool's contact" taken off at one end | as before | as before | **0** | as before |
| The wire back on, then the UPS alone: the **switch** at the wall off, its plug stays in | as before, without a flicker | as before | as before | as before |
| Main switch off | falls, 0 after three seconds | 0 within a second | 0 within a second | 0 within a second |

- **The button is pressed once for each column,** as only half a second lies between its two rows and there is one meter: the red tip on that column's terminal first, then the button; then let go, reset, and the next. The meter cannot time the half second. It shows what counts: the contacts and the hot tool's 24 V fall with the button, the 48 V a moment after it. The same with the grip.
- **Once, to see that the safety relay finds a crushed cable of the button:** the main switch off, a piece of wire across one of the button's two contacts, at its terminals in the box; the main switch on, reset, the lamp is lit. The button pressed: the lamp goes out. The button let go and reset pressed: the lamp has to stay dark. Then the main switch off, the wire away, and the button and reset once more: it lights again.
- **The bench lead's earth terminal shows what the arm's shows.**
- **Any other value: the main switch off, the lead out of the box, and no cable of the arm before it is found.**
- **The wire between the two terminals goes before the control board's plug goes in.** Left there, the watch could not take the hot tool's 24 V away.
- **"48 V is there" speaks of the supply,** not of the terminal: when it is off, the terminal may still be falling.
- **Reckoned from the makers' sheets, not measured.** The braking module's sheet was not found; its 1100 µF and 10 Ω are the figures its choice rested on.

## Wires

- **Every wire has strands of 0.08 mm:** thick ones in soft silicone, thin ones in Teflon, 0.1 mm² (27 AWG, 0.71 mm outside; drawn and counted a little thicker). Common Teflon wire has coarse strands, which break about five times sooner when twisted: seven of 0.12 mm in the thin size.
- **Each sort of signal has its colour,** the same in the hand and in the assembly manual, which draws a cable in one of its real wires' colours: 48 V red, 24 V blue, earth green, CAN yellow, a joint's CAN reference black, the safety line purple, USB orange, a camera's trigger brown, all else grey. `python arm/cables.py colours` prints them, with the other wires of each pair and every cable's sort. A sort is what goes into the same plugs, so a camera's 5 V counts as USB. The 24 V pair is blue and white because it runs beside a red and black pair with 48 V, just as thick. Colour is never the only sign: each cable keeps its name, and the meter decides.
- **Straight through each bore, bent only just outside, held on both sides,** laid with the joint in the middle of its travel, with 2 mm of slack.
- **Every hold has two ties, and every wire lies under both.** Where a hold is full, the wires lie in a row in a fixed order, which the assembly manual shows. The check fails for a wire that passes beside a tie.
- **30 mm to spare at each plug and lug,** in a small bow between it and the first tie, and at a joint's 48 V plug beyond the tie that holds it in: enough to cut off a bad end and put on a new one without a new wire. The bow is drawn where it lies, and the lengths in the parts list and in the manual have it in them. It never lies in a length that twists with a joint, where it would wear. Where wires crowd it may come out at 21 mm; the check fails below that.
- **18 plugs and lugs have none.** At most of them there is no room. At the contact block a bow would twist with J6. When one of these ends fails, the wire is replaced, not repaired; the parts list has enough wire for one new piece of each:

  | Cable | No length to spare at |
  |---|---|
  | 48 V, J1's to J2's T board | the T board at J1 |
  | 48 V tap to J1 | J1's plug, T board |
  | 48 V tap to J2 | J2's plug, T board |
  | 48 V tap to J3 | J3's plug |
  | 48 V to J4 | J4's plug, forearm board |
  | 48 V, J5 to J6 | **J6's plug, and it must never get any:** it also fits the gripper motor's socket, which 48 V kill, and only its short wire keeps it away |
  | 48 V to the converter | converter's board, forearm board |
  | Tool's 24 V, its CAN, that line's zero, "tool present" | contact block |
  | Earth to the tool flange | contact block |
  | Lock ring's switch | contact block, switch |

- **What hangs on the skin is plugged in while its piece is held beside the arm.** The first light's cable of each piece and the fan's wire are long enough for that, and the check fails if one is not.
- **Bends:** the drawn way of a bundle turns with 6 to 8 mm radius where it lies flat over a bore's mouth, 10 mm elsewhere. How tightly each kind of wire may bend as it lies: [`Hardware/cables/`](../Hardware/cables/README.md#how-tightly-it-may-bend).
- **A bore may be 45 % full.** The common 40 % is for long pipes with bends.
- **Life asked: 5,000 full swings,** in the sum and in the twist test alike. No cable maker found rates a cable for this much twist: the best, [igus' CFROBOT8.PLUS](https://www.igus.com/product/CFROBOT8_PLUS), stands 360° per metre each way, five million times. So the wires are loose and the test decides.
- **The cameras' USB runs without a screen from the base on,** as twisted pairs of the same thin wires, each with its 5 V (decided for the owner, 2026-12-26). The signal arrives about as strong as through a cable, by sum, and no special cable has to be found. Noise that hits both wires alike is the risk, and only the bench shows it ([why, with figures](developments_plans/ADR-001-hardware_stack/README.md#3-the-wrist-cameras-way)).
- **The way back is a cable with a wound screen,** 2.1 mm across at most: a wider one does not last its 5,000 swings at J1 by sum, and a braid cannot give way when the cable twists. The bores keep its room, and `python arm/wiring.py` checks that.
- **Every pair is twisted alike, the cameras' and the CAN lines': 6 turns in 100 mm, 5 to 7 anywhere.** That keeps the line even: the two wires touch all along and do not open in the tight bends. A pair that is snug in one place and loose in the next throws part of the signal back. By sum 180 mV then arrive at the wrist camera instead of 250, and with poor parts too little.
- **CAN pairs are twisted, not screened, on the arm.** A screen is the first thing to break when a cable twists. They start at the control board on the base plate, so none runs beside the mains.

**Does a joint's turning twist its wires too much?** No, by sum, at none of the six. J4 comes nearest, in a print with something in the way. How far the joints turn: `python sim/turns.py`. How long wires last: `python arm/wiring.py` and [`jobs.py`](developments_plans/ADR-004-slip_rings/jobs.py), good to a factor of ten at best.

| Joint | Free length | Twist at the end of travel | Full swings, 5,000 asked | Hardest everyday job, how often | Print with something in the way, how often | Verdict |
|---|---|---|---|---|---|---|
| J1 | 126 mm | 1,234° per metre | 7,900 | over 100,000 | over 100,000 | enough |
| J2 | 146 mm | 630° | 32,900 | over 100,000 | 40,000 | enough |
| J3 | 120 mm | 1,256° | 10,300 | over 100,000 | 65,600 | enough |
| J4 | 149 mm | 1,138° | 11,700 | 20,700 | 64 | enough |
| J5 | 116 mm | 924° | 8,900 | 39,900 | 1,330 | enough |
| J6 | 113 mm | 1,502° | 7,100 | 24,500 | 1,500 | enough |

- **Why J4:** such a print turns it a whole turn back 234 times in three hours. Its 64 prints are 200 hours of nothing else. Should such prints become a regular job, a slip ring is looked at again ([ADR-004](developments_plans/ADR-004-slip_rings/README.md)).
- **A bend that turns wears wires more than the twist does,** and its end farthest from the hold turns most. So J4's are tied right behind their 6 mm bend, three times, to a tongue on wrist bracket 1, where the ties can be seen and made again. With the first tie loose the second still gives 8,700 full swings.
- **No wire goes past a hold.** What goes on from a joint's second plug, from a T board or from an earth lug starts past the clamp behind the bore. It goes back beside the clamp, round, and in with the others from the far side; held only at its plug, J4's 48 V would last 3,300 to 3,900 full swings. Each such way is drawn and named in the wire list, and `python arm/wiring.py` fails for a wire without one.
- **A sleeve covers thin wires only between the two holds of a joint,** a piece for each joint: the safety line's and the cameras'. There the 48 V moves beside them. In the holds they lie bare, so that the hold grips the wires. A hold on the sleeve would let them turn on inside it, into the next bend: at J4 they would last some 15 of the hardest prints instead of 140, by sum. Gripped they last longer than the thick wires at every joint, 14,000 full swings or more.
- **At J6 the cable tie on the contact block holds the wrist camera's six wires too.** They bend out of the bore right in front of it. Without that tie the bend would turn: they would last some 300 full swings instead of 14,000. The two 24 V wires lie outermost under the tie and the camera's in the hollow between them.
- **J6 has the least to spare.** The table reckons with the drawn runs. With the wires as they lie, loops and all, the first to break there, the wrist camera's trigger, lasts about 5,300 full swings ([`Hardware/cables/check.py`](../Hardware/cables/README.md)), where 5,000 are asked. The bends before and behind J6's bore roll with the joint and wear it most. More holds do not help enough. One more, behind the bend in front of the bore, also shortens the length that turns: tried on one laying, it gave 5,800 in place of 6,200. A hold on J6's axis at both ends gives about 8,500. That is less than the sum can tell apart, so there is no such hold, and the twist test decides.
- **Beyond the holds nothing rubs:** the front hold of each joint and the back hold of the next sit on the same link, and `python arm/wiring.py` fails if they do not.

## Data

- **CAN A** J1 to J3, **CAN B** J4 to J6, nothing else on either. **CAN C** carries our own boards. Classic frames, 1 Mbit/s, 120 Ω at both ends of each.
- **The three share one plug at each T board** and pass through it as copper. A short takes one line only. A plug that is off takes all three, and each joint brakes by itself after 0.05 s.
- **The tool has a line of its own:** isolated, from the forearm board, which passes messages on. A broken or half-seated tool then disturbs neither a joint nor a board, and a motor in the tool is kept from the rest.
- **No safety line runs through the arm.** The emergency stop takes the 48 V away, by two contactors in a row, and each joint's safe-stop input is set to 0, read back at every start.
- **Each camera has a cable of its own** to the computer. Two on one USB 2 hub is the most that works.

## One quick mount for every tool

![The two halves of the mount, and a cut through both](pictures/tool-mount.png)

**Every tool has the same back half** (owner, 2026-12-24). Ring open, push the tool on, turn the ring by 30° until it drops into its seat. No key, no plug, no cable, and the arm stays
switched on. It goes on in one position only. By hand, or by the arm itself at the tool's own holder on the bench ([`mechanics.md`](mechanics.md), "Changing tools").
How it is built and why: [`mechanics.md`](mechanics.md). How well it holds: `python CAD/tool_mount.py`.

**Contacts:** spring pins on a round board in the arm's half ([contact block](../Hardware/boards/contact-block/README.md)), flat gold pads on another in the tool's half ([pad board](../Hardware/boards/pad-board/README.md)). Both sides wear.

| Contacts | For | Remark |
|---|---|---|
| 2 + 2 large | 48 V and its return | 2.5 A for good, both together, 5.2 at most, where the forearm board's switch lets go. Mill-Max lists such pins at 9 A each, so one of the two could carry it alone |
| 1 large | earth | the longest: touches first, parts last |
| 2 small | CAN | the 120 Ω stays on the arm's side, no tool has one |
| 1 small | tool present | the shortest |
| 1 small | zero volts of the tool's CAN line | the line is isolated from the arm, so it brings its own. The pad board joins it to the tool's return by 2 kΩ, and nothing else does |
| 2 small | free | no wires yet. Room for a fast data pair, should a tool need one |

**"Tool present" is one thin wire** from the forearm board to the mount. In the tool a resistor joins it to the return. A small switch, pressed only by the fully shut ring, sits in the same line, with a second
resistor across it. The forearm board allows 48 V only while it reads a resistor that belongs to a tool, **by circuit, not by program:**

- a tool, ring shut: 48 V may go on. The resistor's value also names tools without electronics;
- a tool, ring not fully shut; no tool; a broken wire: no 48 V;
- the wire rubbed through to the metal: no 48 V, and a fault.

The switch says "shut" only when the lock has latched. As the ring opens, it says "open" by 4.6° in 99 of 100 locks, while the tool still sits firm: the springs pull with all their force until 17°. So the power is off before any contact parts, and no spark meets powder on the bench. The 48 V never comes back by itself.

**A change:** ring open, 48 V gone, tool off, next tool on, ring shut. The controller switches the 48 V on, softly; the tool gives its number on CAN; the controller loads its weight, tip and limits, and refuses
an unknown one. The joints' own 48 V is never touched. If the line opens while the arm works, the controller stops it. With the ring open or at a holder the arm moves only at the slow speed of [`safety.md`](safety.md). Without a tool it may go faster only on a path the simulator has tested, as always.

**What every tool keeps to, now and later:**

| | |
|---|---|
| Back half | the tool plate, the same for all, with its three balls, three shoulder screws and one board with pads. In its front four M6 of ISO 9409-1-50-4-M6, so that a bought tool screws on |
| Weight | at most 2.6 kg with its middle 100 mm out, which the shoulder sets, and 1.1 kg at 300 mm, which the mount sets with 3.3 N·m (`python arm/tool_limits.py`) |
| Power | 48 V, 120 W for good, at most 100 µF across it, and no more than 1 A until the 48 V have stood for 20 ms: with more it does not come on. More watts, or another voltage, only with a supply of its own |
| Data | CAN, 1 Mbit/s, no 120 Ω, silent when without power. A tool that needs USB would need the free contacts and a cable through three joints |
| Identity | its own number on CAN, or a resistor |
| Air | none through the mount: a suction tool carries its own small pump |

- **Not bought, but built into the flange.** Bought hand changers add 21 to 33 mm and 0.2 to 0.4 kg, against 4 mm and about 0.1 kg.
- **After a hard knock** the tool falls back into its seat, and its tip touches the measuring ball again.
- **Opened with the arm in the air, the tool falls.** The ring has to be pressed over an edge first; a hand holds the tool.
- **A hot hotend is not taken off:** its fan would stop with it. The controller calls it free only below 50 °C.
- **Gripper first** (owner): our own ([`mechanics.md`](mechanics.md)). It has two small boards. [One](../Hardware/boards/gripper-board/README.md) says who the tool is and carries the motion sensor. [The other](../Hardware/boards/gripper-supply/README.md) makes the 24 V of its motor, which speaks on the tool's CAN line by a cable of its own from the pad board. The jaws take a second or more to close: the springs push the motor, and what it gives back must not lift its 24 V. When the power goes, springs hold what it has, a filled cup too.
- **The hot tool has a board of its own** ([`hotend-board`](../Hardware/boards/hotend-board/README.md)) for heater, extruder, fans, sensor and motion sensor. Its 24 V come along the tube, its CAN from the mount. The heater has a switch in each of its wires. One of them opens by itself when the firmware hangs or the sensor reads over 320 °C, and both are tried before every heating. A third guard is the contact in the power box.
- **The hotend sits 65° off the flange's axis** (tried with the toolhead's outline, 2026-12-25). Between 62° and 72° the nozzle reaches the whole plate, upright and leaning up to 30°. At 90°, straight off a flat plate, only 6 or 7 of 20 leaning test rings can be printed; on the axis, turning J6 only spins the nozzle, and leaning asks J4 for impossible speeds. So a bracket tilts the toolhead by 25° against the tool plate. A nozzle leaning 30° needs 10 mm of print under it first, or its duct touches the plate.

## Cameras

| Where | What for |
|---|---|
| Wrist, beside the tool flange, on the arm's side of the tool mount | looking at what the tool does. Wired, on one clock with the joints. It comes off for prints with a leaning nozzle |
| A mast at the bench's front corner | sees the whole arm and bench, and does not move |
| Two on a yoke on the shoulder, turning with the base joint | see the thing held in nearly every place, also with the arm turned aside |
| Two low at the middle of the base plate's side edges, and four empty seats at its corners | see the nozzle and the first layers |

- **The camera is chosen:** six Arducam B0385, with colour, a global shutter and a trigger input, so that all see the same instant; with the maker's lens M27210H08, about 94° across. All six sit on drawn mounts. **All hang on their heads, USB plug up, so software turns each picture by 180°** ([why](mechanics.md)). Each is held by its four inner holes, 28 mm apart, never by its outer ones or its edges: that frame is made to be broken off ([sizes](developments_plans/ADR-001-hardware_stack/facts.md#cameras)). No more than four send at a time.
- **Not on the base plate's front corners:** there the wrist touches them while printing.
- **Nothing brings a camera back to the same place.** Two screws hold it. Its place is measured after it is mounted, and again whenever it or its mount has been off.
- **The yoke is metal,** and with its cameras shakes 104 times a second, the arm 17 to 24 (`python CAD/camera_yoke.py`). Printed, it would shake as slowly as the arm does.
- **To train a policy** takes a wrist view and a fixed view, 15 to 30 pictures a second, on the same clock as the joints. A Wi-Fi camera cannot give that.
- **A camera on the arm belongs to the computer, not to the arm:** it gets its 5 V and its data from there and touches neither the arm's metal nor its supply: a printed holder, and plastic between camera and screw on the metal yoke. So it needs no USB isolator. The wrist's wires pass the forearm in a plug of their own, off the board, and wear a sleeve where a joint turns them.
- **While the 48 V is on, nothing earthed hangs on the computer:** no monitor, no bare debug probe. The network is the way in, and a USB isolator in the cable is the way for a probe. The control board looks for it, and the arm does not start while something is there. Why: ADR-001, section 1.

## Our own boards

Each board is a KiCad project in its own folder under `Hardware/boards/`, designed here and ordered assembled. `python Hardware/boards/check.py` checks circuit and copper, and that the board stays inside the room the arm keeps for it.
Which boards there are, what each does and in which order they come: [ADR-001](developments_plans/ADR-001-hardware_stack/README.md), section 2.

- **Every board that does something has a processor,** a small module on a base board that carries the CAN part, the supply and the plugs: in low sockets on the T boards and the forearm board, on pins on the control board, soldered on flat on the tools' boards. None on the contact block, the pads, the clamp and the gripper's supply board. On the arm and in the tools each of them has a motion sensor too (owner, 2026-12-25), beside a screw that goes into metal.
- **The room for each** is drawn as a block in `arm/bought.toml` (fitted = "boards"). All are laid out and fit their rooms, the [T board](../Hardware/boards/t-board/README.md) at all three joints, the [clamp](../Hardware/boards/clamp/README.md) beside the lowest, and the [control board](../Hardware/boards/control/README.md) behind the arm among them. The [light pieces](../Hardware/boards/light-piece/README.md) sit in seats of the printed skin.
- **Lights** sit in the skin and are wired to the board in that part of the arm.
- **One fan** sits in the skin, at the shoulder: 25 x 25 x 10 mm, 5 V ([why there](skin.md)). Without it the board there would reach 86 °C, and at 70 the arm stands still. It hangs on the plug its T board has for the shell, together with the lights, and is switched there. Its current is assumed, 0.15 A at most, until a fan is chosen; the board's fuse holds 0.31 A at 70 °C.
- **The bought braking module stays,** and with it the rest of the power box.

**The [forearm board](../Hardware/boards/forearm-board/README.md)** is 74 x 92 mm and stands 8 mm off the forearm's bar. It is cut back where J4's plugs come out. The trunk comes in on the elbow's side. All other plugs stand up, so that no wire leaves the board across the arm and the shell over it stays slim. The wires are held on the bar, not on the board.

**What holds each board, and what could still move a hole in metal.** Inside its outline a board may change until it is ordered. Its holes may not, once the metal is.

| Board | Outline, mm | Its holes | What holds it | Holes in metal | Can anything still move them? |
|---|---|---|---|---|---|
| T board, base | 52 x 50 | 2 x Ø3.4, 36 apart | a printed tray, which also holds the clamp | base plate: 3 threads M3 of its pattern | no: the tray bridges to other threads |
| T board, shoulder | the same | the same | a printed frame that leans on the shoulder joint's back | shoulder bracket: 2 threads M3 in its foot's rear edge | **yes, the motor at the shoulder:** a larger one than the PHU20 has the frame, the board's place and these two drawn again |
| T board, elbow | the same | the same | a printed bridge over the wires | upper arm: 4 threads of its rows | no: there are more of them, 19 mm apart |
| Clamp | 45 x 40 | 2 x Ø3.4, 38 apart | the tray it shares with the T board | see the tray. Its resistor: 4 threads M3 in the base plate | no |
| Control board | 120 x 75 | 4 x Ø3.4, 112 x 67 | four printed spacers, 10 mm | base plate: 4 threads M3 | no: the base's skin opens there, see below |
| Forearm board | 74 x 92 | 4 x Ø3.4, 34 x 38 | four printed spacers, 8 mm | forearm: 4 threads M3 | no |
| Contact block | 47 x 28 with its ears | 2 x Ø3.2, 39 apart | two M3 x 6, straight onto the flange | tool flange: 2 threads M3, and the two seats | no |
| Pad board | Ø39.6 | none | glue | tool plate: the recess in its back | no |
| Gripper's board | 48 x 26 | 2 x Ø3.4, 27 apart | the gripper's printed body | none | |
| Gripper's supply board | 58 x 26 | 2 x Ø3.4, 33 apart | the same, on its other side | none | |
| Hotend's board | 46 x 44 | 2 x Ø3.4, 38 apart | a post of the printhead's printed plate | none | |
| Light piece | 57 x 10 | 1 x Ø3.4 | the printed skin | none | |

- **The lights move none of them:** none go onto the boards ([why](developments_plans/ADR-001-hardware_stack/lights.md)). With lights on it a T board would grow, and its three places with it.
- **The control board stands 13 mm deep in the base's skin,** over 112 mm of its back wall and 54 mm up from the plate, plugs and all. It cannot go back: 3 mm behind it the base plate ends. So the board stays on its four threads and the skin opens there (decided for the owner, 2026-12-26). Its plugs and its USB have to be reached from behind anyway. How the opening looks is settled with the skin.
- **The Jetson's tray** is no board of ours, but it is screwed to the base plate as well: two threads M3 in its rear corner on the upper arm's side, x = -141, y = 106 and 142, with an M3 x 10 from above in each. The plate has them anyway, so the tray moves no hole.
- `python Hardware/boards/check.py` fails when a hole of a board leaves its thread, and `python CAD/carriers/try_carriers.py` when a printed carrier does.

**Can every plug be reached with the arm together?** Yes, every plug and every 48 V screw on the five boards in the arm, once the skin over it is off. No other board and no part of the frame has to go first. Searched on the drawn arm with `python Hardware/boards/plugs.py`; no hand has tried it.

| Board | What | Off first | Reached with |
|---|---|---|---|
| T board, base | CAN in, CAN on, sensors and fan, camera's trigger | the base's skin: corner, back, front piece, 8 screws; the lights' plug comes along | fingers |
| | lights | the same | slim pliers |
| | the six 48 V lugs, M3 | the same | a 2.5 mm hex key with its **short** end in the screw, from the front: J1 is 23 mm above them. It turns 75 to 90° at a time and needs 60. The temperature sensor that hangs there on its wires is held aside |
| | debug | the same | slim pliers |
| | USB | cannot be used | |
| T board, shoulder | CAN in, CAN on, lights, sensors and fan, camera's trigger | the shoulder's shell, 3 screws; the fan's and the lights' plugs | slim pliers |
| | the six 48 V lugs, M3 | the same | a long 2.5 mm hex key |
| | debug | the same | slim pliers |
| | USB | cannot be used | |
| T board, elbow | CAN in, CAN on, lights, sensors and fan, camera's trigger | the body of the upper arm's skin, 4 screws; the fan's and the lights' plugs | fingers |
| | the six 48 V lugs, M3 | the same | a long 2.5 mm hex key |
| | debug | the same | slim pliers |
| | USB | cannot be used | |
| Forearm board | both 24 V plugs, CAN, tool's line, sensors and fan, lights, camera's trigger | the deep shell of the forearm's skin, 4 screws; the fan's and the lights' plugs | fingers |
| | 48 V lugs, two M4 and four M3 | the same | long hex keys, 3 and 2.5 mm |
| | debug | the same | fingers |
| | USB | cannot be used | |
| Control board | supply, Jetson's serial line, lights, triggers | nothing, from behind | fingers |
| | power box, CAN A, CAN B, CAN C | nothing, if the base joint stands at 90°; turned there before the power goes off, as its brake holds it after. Else the base's skin, 8 screws | slim long pliers. **Tight:** free from 2 of 79 directions |
| | debug, first processor | nothing | fingers |
| | debug, watch | nothing | slim pliers |
| | USB, first processor | nothing | fingers |
| | USB, watch | nothing. Its module stands 2.5 mm higher than the other, so that a common plug passes over the supply's socket | fingers |
| Gripper's board | its one plug | nothing | fingers |
| | USB | the tool off the arm, then the board off the gripper, 2 screws: the tool plate is 11 mm in front of the socket | fingers |
| Hotend's board | supply, heater, motor, fans and sensor | nothing, with the tool on the arm or off it | fingers |
| | USB | nothing | fingers |

- **"Cannot be used":** the board's own parts stand in front of the socket, on the T board a capacitor 3 mm away. No common cable goes in, on the bench neither. That was meant so: the first program goes onto the module before it goes onto the board, and later ones come over CAN. On the T boards and the forearm board the module comes out of its [sockets](../Hardware/boards/t-board/README.md#the-module-in-its-sockets), and its USB socket is free in the hand: only the skin over the board comes off for it.

**And the plugs that sit in no board.** The joints' own are reached once the skin over that joint is off:

| Plugs | Off first | Reached with |
|---|---|---|
| Base joint (J1), CAN and safety | the base's skin, 8 screws | two fingers of a flat hand, in the 30 mm between joint and base plate |
| Base joint, 48 V | the same | slim long pliers, from the front. **The tightest of all:** 3 mm at the tip, 7 at 60 mm; thicker ones meet the wire clamp |
| Shoulder joint (J2), all | the shoulder's shell, 3 screws | fingers |
| Elbow joint (J3), all | the drum of the upper arm's skin, 4 screws | fingers |
| J4, all | the deep shell of the forearm's skin, 4 screws | fingers |
| J5, all | the cap over it, 4 screws | fingers |
| J6, all | the shell over it, 2 screws | fingers |
| Fans' small plugs, one each at shoulder, upper arm and forearm | the shell the fan sits in; the plug is parted as the shell comes away | fingers |
| Wrist camera's plug beside the forearm board | the deep shell of the forearm's skin, 4 screws | slim pliers |
| Three camera plugs behind the base | nothing | fingers; two of them with a flat hand |
| All six cameras' own USB plugs | nothing | fingers |

- **The joints' small plugs sit flush with the joint's back,** so nothing stands out to take hold of. They are drawn out by their wires, all of one plug at once, held 12 mm behind it. The caps and the empty plugs stay in.
- **A tie holds some of these plugs or their wires.** It is cut first, and a new one goes on after.

**How far the search can be trusted.** Before each run it is tried on what is known, and does not start if that comes out wrong. The watch's USB plug has to go in as its module stands, and has to be stopped by the supply's socket with the module 2.5 mm lower, as it once was. And each plug's outline is measured: length, width, height, and in line with its socket. It takes for a hand two fingers 22 mm thick with a hand 75 mm thick behind them, a flat hand of 40 mm with fingers of 18, or slim pliers 200 mm long; all these are assumed. Wires are held aside. It does not count the ties, nor ask whether an eye sees the plug.

**What a circuit must respect**

1. Everything on the trunk sees up to 60 V when the arm brakes. Parts for 100 V on the 48 V line, ±70 V for CAN parts. Printer toolhead boards are 12 to 24 V parts. The hot tool's own board sees only its 24 V.
2. The emergency stop and what burns the braking energy work by circuit, not by a processor.
3. Little may be lost in series: EYOU wants 43.2 V at the last joint. A switch opens on a fault and never holds the current back.
4. No board ties its circuit to the metal it is screwed to.
5. A board without power must not load the CAN line it is on.
6. Each camera's trigger is isolated.
7. **Control and power are isolated from each other wherever they meet,** above all at a motor (owner, 2026-12-25). On an earlier machine of the owner's both CAN controllers stopped at once; the owner puts it down to a motor hitting its end stop.
8. **While the 48 V is on, USB and debug probes on any board only through a USB isolator,** one for each. On a board of the arm nothing notices a bare one.

**No wire ends on nothing, and no socket is left without a word.** `python arm/cables.py` fails when a cable ends at a pin that does not exist, joins two things that do not belong together or the computer's side to the arm's, and when a socket or pin of ours has neither a wire nor a reason for having none.

**When a wire changes,** its ends are changed in `arm/cables.toml`. If it is cut from a line of `arm/wiring.toml`, as every wire through a joint is, its kind, number, way and colours are changed there. `arm/cables.py` fails while only one of the two was changed: another number of wires, another part of the arm at an end, another sort of signal than its pins carry, or a cable through a joint that has no line there. It fails too while `BOM.csv` has not each wire in its colour, as long as it is cut, and where two places on one thing read the same although it matters which wire goes where. What is printed beside each socket, lug and hole of our boards stands there too, under `[printed]`, and is looked up on the boards. Not found: another thickness, as only the wire list has it.

**No plug may do harm in a socket it fits.** `python arm/cables.py plugs` puts each into every other and says what happens. Two rules come from it: **every free 4-pin socket of a joint gets an empty plug before any wire comes near the joint,** as a safety plug in EYOU's service socket would destroy the joint; and a new plug on a board of ours gets a number of pins, or a kind, that is not taken.

**Where no plug helps:** single wires, under a screw or soldered, can always be changed over. For each group the list says what keeps them apart: names beside the holes, colours, and a meter before the first power. Three places on the bench need care:

- **The Jetson's pins** stand bare, with 5 V beside our signals. Its plug is a housing over all 40, with contacts in 1, 6, 8 and 10 only: one row off, bare pins stick out where everyone sees them. A small housing would hide the mistake.
- **The hub's 5 V input** must not be a round 5.5 mm one: the Jetson's own plug would fit, with 19 V.
- **USB sockets are all alike.** No more than two cameras may send on one line, and the kit's four sockets are one line, the hub's the other. On the kit: the wrist camera, the shoulder's on the open side, the low one on the open side, the control board's watch. On the hub: the other shoulder camera, the other low one, the mast's, the UPS. Each plug and its socket carry the same mark.

**What a friction plug needs:** on another open arm, plugs without a latch came loose after half a day. The joints' power plugs are of that kind, so each gets a holder or a clamp close by.
