# What is open

The one list. A line goes when it is done; git keeps it. What has to be bought and is not chosen yet is not here: `python arm/bom.py` prints it.

## 1. Before the metal is ordered

- [ ] The look is with the owner ([`looks.md`](looks.md)). Until it is settled, only what the new motors force is redrawn.
- [ ] The skin is designed again (owner, 2026-12-24); the old covers are out. **Before the metal is ordered:** only the upper arm and the forearm have threads to spare for it, the other parts need holes. With it: seats for two small fans, 1.5 mm to the boards, and the loads summed again with its weight.
- [ ] The Fusion model follows the STEP files: it still has the old upper arm, its lid, the old forearm and the covers.
- [ ] The review of fasteners and small parts, with the owner ([`fasteners.md`](fasteners.md)). Closed when each point there is decided and drawn.
- [ ] The owner weighs the three brackets' third clampings again, and wrist bracket 2's fourth.
- [ ] The finishing pass on the milled parts, once every part's bulk shape is settled (owner, 2026-12-24): the edges that wires bend over. On the tool flange these are the ends of its two slots at the rim: a 1 mm bevel there. Until then `check.py` has that one check red. With it: the shoulder bracket's two front edges, which sweep over the base, and the 0.5 mm lead-in of its rim; wrist bracket 1's bevels, whose ends leave two slivers 0.6 mm wide. Closed when no wire lies against a sharp edge (`python CAD/room.py`).
- [ ] The ISO 9409 pattern checked against the standard or a bought tool.
- [ ] Shop drawings, with the notes of [`mechanics.md`](mechanics.md) and the table of [`accuracy.md`](accuracy.md). An independent reviewer checks each against the STEP file and the joint's drawing.
- [ ] The two kinds of centring plug drawn and ordered with the parts.
- [ ] The rules for milled parts: written up as the skill `design-for-cnc`. Closed when the owner has read it and agrees.

## 2. Things that are only outlines yet

- [ ] A camera chosen, and its printed head, the posts and the yoke drawn as parts. Then `python CAD/fasteners.py` prints "first value" beside none of their screws.
- [ ] The shoulder cameras' cables, and those of the low ones, drawn.
- [ ] A holder or clamp within 30 mm of each friction plug, and that rule in `CAD/room.py`.
- [ ] The tool plug's printed holder: it also has to clamp the wires in the tool flange's slot, as the steel clip there is gone.
- [ ] What holds the clamps on the backs of J2 and J3. EYOU's M2 threads there are not used unless its manual allows it; until then a printed bridge.
- [ ] Small pieces that have no line in `BOM.csv` yet (found 2026-12-24). Each gets one, or a reason why not:
  - the forearm board: its four standoffs, about 28 mm long, and the screws on top of them
  - the gripper: the pinion between its two racks, and the screws of its motor, rail and fingers
  - the cameras: the screws that hold each to its mount, once the camera is chosen
  - the power box: wire ferrules, end stops for the rails, an earth terminal, bridges between terminals, the screws of the supply and the braking module, and what hangs the box under the bench
- [ ] Fewer M3 lengths: six now (6, 8, 10, 12, 20, 25), perhaps four. 12 goes when the base top's twelve are sunk as well, and the motion sensor's two take another length. Looked at with each part as it is taken up.
- [ ] Each of our boards laid out inside its room (the owner).
- [ ] A thin sleeve over the four safety wires through the bores of J1 to J3, so that the trunk cannot rub through to them. It fits: J1 would be 38 % full.

## 3. With the first joint on the bench

EYOU is not asked; the joint is. The arm is not put together before one runs.

| Not known | How it is found | What hangs on it |
|---|---|---|
| Does the position loop close on the output encoder, and hold still? | set 0x221A = 2, turn, hold | printing |
| Classic CAN frames at 1 Mbit/s, and the shortest command period | on the bus | the controller |
| Does it answer CANopen's sync message? | on the bus | one clock for all angles |
| Is the safe-stop input on as shipped, and does it cut without firmware? | read 0x253B; pull the wire while the drive is busy | the emergency stop |
| Is the turn count kept with the power off? | turn past 180°, power off and on | travel limits |
| Holding torque of the brake | a known weight on a lever, well under the rating | long holds on the brakes |
| How to open the brake by hand | the manual, then tried | freeing a trapped hand |
| Is the power return joined to the housing? | a meter | the earth wire |
| Is the CAN return joined to the power return inside? | a meter | if so, the thin CAN reference wires are left out: a broken trunk would send its current through them |
| Does a joint stop by itself when CAN goes silent? | pull the plug while it turns | if not, a relay that a hung computer lets go goes into the button's two loops |
| Are the two power sockets, CAN sockets and safety sockets joined inside? | a meter | chain or T at the wrist |
| Does the bore's tube turn with the output? | look | what turns a slip ring |
| How true the bore runs to the ground Ø50 and Ø70 | dial gauge | how well the plug centres the forearm and the wrist's parts |
| Lost motion, gear stiffness, the encoders' error | dial gauge and lever | printing accuracy |
| Tilt stiffness and wander of the output bearing | a known weight on a lever, dial gauge | whether the spare RU124 bearing is ever needed |
| Power when enabled and still, warmth after an hour at a known torque | meter, thermometer | heat |
| How far braking lifts the line | brake a flywheel | whether a second braking switch is needed |
| Does the gap between its two encoders show a push early? | push it | noticing a crash |

**Cannot be found on the bench, and accepted:** what the output bearing takes in a single knock, and whether EYOU stands behind an output that sits on a flat face without a rim.

## 4. Other bench tests

- [ ] The power box alone, the arm unplugged. The mains side is looked over by someone who may work on 230 V. Then: supplies set to 48.0 and 24.7 V, both delay switches of the safety relay to 0.5 s. The button,
      the grip and each heat switch, one at a time: both safety wires and the 48 V are gone half a second later, and nothing comes back without reset.
- [ ] The stop contactor: does it have a spark suppressor inside? The sheet read is that of the LC1D09BD, and ours is the BDC. If not, one is clipped on.
- [ ] The main switch, with a meter: it has to cut both wires.
- [ ] The braking module, the arm still unplugged: its knob set so that it starts burning at 54 V, seen by turning the supply's knob up slowly. Then back to 48.0 V, and the knob sealed.
- [ ] One stop ring squeezed in a vice on a scale.
- [ ] The wrist's wires twisted in a printed copy of the path: 5,000 full swings must hold, then on until the first breaks.
- [ ] The three USB cables through J1's twist.
- [ ] CAN an hour without an error, all joints speeding up and the heater switching.
- [ ] One wire pulled at a time while the arm holds a pose: all joints stop each time.
- [ ] The UPS's plug pulled at the wall, holding 2 kg and moving. Then the emergency stop with the safety line left connected.
- [ ] The converter on the forearm with the skin on, 30 minutes at a long print's load: below 60 °C beside J3 and J4.
- [ ] The gripper with the power cut: a full cup stays held, upright, for a minute.
- [ ] A tool taken off and put back ten times: the tip returns within 0.06 mm.

## 5. When the controller is written

- [ ] It reads each joint's settings at start and refuses to move one with the wrong limits, the loop on the wrong encoder, or the safe-stop input not on (0x253B = 3) or not waiting for a reset by hand (0x253C = 0).
- [ ] The rules of [`safety.md`](safety.md): the speed rule, the growing print in the path test, stop on any fault, the UPS's message.
- [ ] Every joint's temperature read, long holds handed to the brakes, the two bars' lengths corrected for warmth.
- [ ] The measuring of the arm, if the owner takes it.
- [ ] Path and extruder driven by one program on one clock.

## 6. Parked by the owner, 2026-12-23

Taken up again when the owner says so, one at a time.

- **One decision:** the ball plate and the stick for measuring the arm ([`accuracy.md`](accuracy.md)).
- **The printed trial build.** It needs a print set of the parts, dummy joints that turn by hand but stay where they are left, and the upper arm in two halves.
- **Not looked at yet:** how the arm is taught (gears of 100 to 1 do not follow a hand); how long joints and wires live in printing; lifting and moving the arm.
