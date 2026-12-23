# Power, wires, tools, cameras, boards

Every wire is in [`arm/wiring.toml`](../arm/wiring.toml) (`python arm/wiring.py` checks it, `python arm/wiring.py list` prints the lengths to cut). Where everything bought
sits is in [`arm/bought.toml`](../arm/bought.toml). What to buy is in [`BOM.csv`](../BOM.csv), and nowhere else.

![Power and data from the bench to the tool](pictures/power.svg)

## Power

| Subject | Decision | Why |
|---|---|---|
| Order along the line | wall, UPS, main switch, 48 V supply, diode, main fuse, stop relay with soft start, braking switch, arm | each reason is in [`safety.md`](safety.md) |
| Trunk | one 48 V pair, 16 AWG, through J1, J2 and J3 to the forearm, with a T at each big joint | in a chain, J2's circuit board would carry everything after it, and EYOU gives no figure for that. EYOU's manual says the same: a tree for big joints, a chain for small ones only |
| Forearm board | every line is broken here | the wrist's wires wear first. This way they are changed without touching the rest |
| Main fuse | 10 A, a 58 V type | car fuses are for 32 V. Such a fuse may take half an hour to blow at 135 %, so every wire behind it stands 13.5 A |
| Tool power | 200 W at 24 V: a 115 W hotend with room for a stronger one (owner) | |
| Converter | one, 48 to 24 V, 300 W half-brick, flat on the forearm's metal, which is its heatsink | at the base it would need two more thick wires through every bore; in each tool its weight would sit where the wrist is weakest |
| 24 V for the safety line | a small supply of its own on the bench, on the same UPS | when it falls, every joint lets go |
| Second power socket on a joint | covered with an empty plug | its pins are bare, and live |
| Returns and earth | joined in one place, at the supply box; at the forearm board the 24 V and 5 V returns are tied to the 48 V return | otherwise 48 V on the metal goes unnoticed |
| Earth wire | from lug to lug, one on every link, a toothed washer under each joint | bare aluminium grows a skin that a flat face does not break |

- **180°/s² is a limit set in the controller.** Faster starts cost current: 600°/s² takes 12 A through the base.
- **The converter is on when its on/off pin is left open,** so its board has to hold the pin down until told otherwise.
- **The start resistor of the soft start stays under about 19 Ω,** or the 48 V never comes up.
- **The board that drives a 115 W heater must switch at least 6 A, better 10.** The common BTT EBB36 gives 4.
- **After a short the supply stays off** until it is switched off and on, and it needs four minutes.

## Wires

- **Thick wires are soft silicone with 0.08 mm strands, thin ones Teflon 28 AWG.** Common Teflon wire in thick sizes has coarse strands, which break about five times sooner when twisted.
- **Straight through each bore, bent only just outside, held on both sides,** laid with the joint in the middle of its travel, with 2 mm of slack.
- **Bends:** 6 to 8 mm radius where a bundle lies flat over a bore's mouth, 10 mm elsewhere.
- **A bore may be 45 % full.** The common 40 % is for long pipes with bends.
- **Life asked: 5,000 full swings,** in the sum and in the twist test alike. No cable maker rates a sheathed cable for this much twist, so the wires are loose and the test decides.
- **CAN pairs are twisted, not screened, on the arm.** A screen is the first thing to break when a cable twists. From the supply box to the base a braid sleeve lies over them, earthed at the box.

## Data

- **CAN A** J1 to J3, **CAN B** J4 to J6, nothing else on either. **CAN C** carries the tool and the boards, so that swapping a tool cannot disturb a joint. Classic frames, 1 Mbit/s, 120 Ω at both ends of each.
- **The safety line** has two channels with their returns, in one socket and out of the next, J1 to J6. It goes through no board of ours.
- **Each camera has a cable of its own** to the computer. Two on one USB 2 hub is the most that works.

## One interface for every tool

- **ISO 9409-1-50-4-M6** pattern on the tool flange. It was drawn from memory of the standard: check it against the standard or a bought tool before the metal is ordered.
- **Our own tools:** two pins and three captive M6 hand screws, plug XT30(2+2) for 24 V and CAN.
- **Each tool answers on CAN C with its own number.** The controller loads its weight, tip and limits, and refuses an unknown one.
- **Not automatic.** A self-locking changer adds weight at the wrist. The ISO pattern keeps that open.
- **Gripper first** (owner): our own, on a Damiao DM-J4310-2EC motor. A spring closes the jaws, so a filled cup stays held when the power goes. A ledge under the cup's handle keeps it upright.
- **The hotend sits 70° off the flange's axis.** On the axis, turning J6 only spins the nozzle, and printing with a leaning nozzle asks J4 for impossible speeds.

## Cameras

| Where | What for |
|---|---|
| Wrist, beside the tool flange, on the arm's side of the quick change | looking at what the tool does. It comes off for prints with a leaning nozzle |
| A mast at the bench's front corner | sees the whole arm and bench, and does not move |
| Two on a yoke on the shoulder, turning with the base joint | see the thing held in nearly every place, also with the arm turned aside |
| Two low at the middle of the base plate's side edges, and four empty seats at its corners | see the nozzle and the first layers |

- **They are mock-ups.** Lens and picture size are assumed. A lens of 90 to 120° is a good start. Global shutter and a trigger input, so that all see the same instant.
- **Not on the base plate's front corners:** there the wrist touches them while printing.
- **Every seat has a pin,** so a camera comes back to its place and the place is known from the drawing.
- **The yoke must be metal when it is made.** Printed, it shakes as slowly as the arm does.
- **One Wi-Fi camera at the wrist is enough to look and reason, not to train a policy.** That needs a wrist view and a fixed view, 15 to 30 pictures a second, on the same clock as the joints.
- **A wired wrist camera needs a USB isolator** on the forearm board: the trunk's return stands higher there than at the base.

## Our own boards

The circuits are the owner's work. The arm keeps a proven room for each, drawn as a block in `arm/bought.toml` (fitted = "boards"). No first motion waits on a board: the arm starts on
bought parts, and the threads for the boards are in the metal from the start.

![Power and data with the boards](pictures/boards.svg)

![The size budget of each board](pictures/board-budgets.svg)

| Board | How many | Takes the place of | What is on it |
|---|---|---|---|
| T board | three alike | the lever terminals at J1, J2 and J3 | screw posts for the trunk, nothing in series. 22 to 220 µF, 80 V. Motion sensor, two temperature inputs, a plug for lights, CAN C |
| Forearm board | one | nothing: needed from the start | fuses, the tool's switch, the converter's on/off, 5 V and USB isolator for the wrist camera, motion sensor, temperature |
| Flange board | one | the tool plug's holder | tool plug, motion sensor, lights, CAN C's end resistor |
| Supply board | one, last | the braking module and the CAN adapter | a switch that measures the current, the braking switch, the adapter for three CAN lines, the clock and the cameras' trigger |

**What a circuit must respect**

1. Everything on the trunk sees up to 60 V when the arm brakes. Parts for 80 V. Printer toolhead boards are 12 to 24 V parts.
2. The braking switch works by a comparator, not by a processor, and sits on the arm's side of everything else. Room for a second one.
3. Little may be lost in series: EYOU wants 43.2 V at the last joint. A switch opens on a fault and never holds the current back.
4. No board ties its circuit to the metal it is screwed to.
5. A board without power must not load CAN C.
6. Each camera's trigger is isolated.

**What a friction plug needs:** on another open arm, plugs without a latch came loose after half a day. The joints' power plugs and the tool plug are of that kind, so each gets a holder or a clamp close by.
