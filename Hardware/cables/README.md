# The arm's cables, as they lie

Every cable of [`arm/cables.toml`](../../arm/cables.toml) that has a drawn way is a solid here: one STEP file for each section of the arm, two where it has more than 24 wires (`base-more`, `forearm-more`), and one more for what lies in the printed skin and comes off with it; each wire with its cable's name and in the colour the assembly manual has for it. The sections meet in the middle of the joints' bores, so each file turns with its section. The plugs on the wires' ends lie in files of their own, `<section>-plugs`, at most 13 in each: every plug where its socket is, in its maker's size.

| File | What |
|---|---|
| `lay.py` | lays the cables and writes `laid.json`. It begins from what is laid: five to ten minutes. **Do not count on `lay.py anew`,** which lays all from nothing: see below |
| `laid.json` | each wire's line, and what its cable is to be cut to |
| `ends.py` | the plugs on the wires' ends: each one's kind, size and place, with the plugs and caps that sit in a joint's empty sockets. Run alone, it lists them. Part of `draw.py` and `check.py` |
| `tools/` | the plugs of the tools, one STEP file for each tool, as a tool is not always on the arm |
| `draw.py` | makes the STEP files, those whose wires or plugs have changed, and `open.json` |
| `open.json` | the stretches of wire that something can touch from outside, for the simulator |
| `files.json` | which wires or plugs each STEP file was made of |
| `holds.py` | the holds beside the joints' bores: which wires go through which, and each wire's place in those where they lie in a row |
| `turn.py` | what comes near a wire while a joint turns; part of `check.py` |
| `spare.toml` | the length to spare that is asked beside a plug, and the one plug that must never get any |
| `spare.py` | whether the wires have it as they lie; part of `check.py` |
| `reach.py` | whether each wire of the skin can be plugged in while its piece is held beside the arm; part of `check.py` |
| `check.py` | checks the laid cables against the arm as it is drawn today. Two and a half minutes, one when nothing on the arm has changed since the last time |
| `picture.py` | pictures out of the STEP files. A bend that is too tight has a black ring |

After a part, a plug or a way has changed: `lay.py`, `draw.py`, `check.py`. Where something is wrong, the wires close to that place are moved and nothing else, and one that does not come right that way, or has another way, is laid in again. All others stay as they lie. The laying and the check use the same tests, so what `lay.py` calls right passes.

**Laying all cables from nothing does not come out right by itself.** `lay.py anew` was last tried on 2026-12-28: the first four results came after 35 minutes, each with several faults, such as a bend too tight at J1 and bows without their length. So `laid.json` is what to keep. It was reached step by step from earlier layings, and a change goes in from there. When `lay.py` cannot put right what is laid, it tries from nothing as well: stop it then, and look at the place it names.

## When the arm changes

`check.py` reads the arm's files in this folder at every run: the metal and its screw heads, the joints, the [printed skin](../../CAD/skin/), our own boards, the holds, and what is bought ([`arm/bought.toml`](../../arm/bought.toml)). With each wire `laid.json` keeps what it was laid by: its way, its two ends, and how far the nearest part was from it all along.

- **Something within 6 mm of a wire's middle is no longer where it was,** by more than 0.3 mm: the check fails, says "out of date", and names the cable, the place and the part. So it does for a changed way, plug or thickness, and for a new cable.
- **A change where no wire lies** does not show, and nothing has to be laid again.

## When the arm moves

Each section's file turns with its section, as in a film of the arm. The wires are cut in the middle of the joints' bores, 38 mm deep or more in the joint and at most 4.5 mm from its axis: however a joint is turned, both ends stay in the bore, and nobody sees them.

`check.py` turns each joint through its whole travel, the wires stiff as they lie: past those before the joint goes all that is behind it, and the other way round, with metal, skin, boards, bought parts, every tool and the other wires. 0.5 mm have to be left, as [`CAD/travel.py`](../../CAD/travel.py) asks of everything else; to the printed skin 1.5 mm, the skin's own rule. One joint turns at a time.

- **Nearest is the trunk:** the stop ring at J1 passes it at 1.3 mm, with J1 turned by 83°.
- **With several joints turned at once** the simulator looks. `draw.py` writes every stretch of wire that something can touch from outside into `open.json`, and [`sim/model.py`](../../sim/model.py) puts these into its arm: so each planned motion keeps off them as it keeps off metal. What lies inside is reached only through skin or metal, which the simulator has. The drawn ways alone would not do, as the laid wires stand out of them where they are slack.
- **On the arm the wires give a little** between the two holds of a joint. In a film they do not: they keep the shape they have with each joint in the middle of its travel.

## How a cable is laid

Each wire is a rope between its two pins. It leaves a plug straight, a lug along its barrel, and lies flat on the board beside a soldered hole. A lug with room beside it is turned up to 15° on its screw, towards where its wire goes; the earth lug on the shoulder bracket is turned upwards, clear of the T board's carrier. In between it lies in its strand and goes through the holds beside the joints. It keeps off the parts, the printed skin among them, and off the other wires. Thick wires lie singly. A pair or four of thin ones, which are twisted, is one round.

It is 3 % and 5 mm longer than its taut way. The lock switch's two wires are only a few millimetres long and get 1.5 mm. A wire that would still bend too tightly gets more, and afterwards as much of that is taken back as its bends allow, so no loop is larger than it has to be. The slack is drawn where it lies: in the loops, as a wire lies straight where its way is straight. The length to cut is the drawn length, 1 % more for a twisted pair, the two ends (`spare` and `tails` in [`arm/wiring.toml`](../../arm/wiring.toml)), and up to the next 10 mm. `arm/wiring.py list` and the parts list take it from here.

**Every hold has two ties, and every wire lies under both.** Where a hold has no groove left for all of them, on wrist bracket 1, they lie in a row side by side, some in two layers, in the order that `holds.py` gives. A wire beside a tie fails the check. **A camera's data and its 5 V share a sleeve** through each joint, so they lie together there and come out of it side by side; more than 1.6 mm between them fails, but for the 8 mm at each end where the sleeve is over.

**A joint's 48 V plug is held by a tie as well.** It has a window for a nub, and its maker does not say how hard that holds. Where such a tie is drawn, each of the plug's wires passes it within 40 mm of wire from the plug and at most 2 mm beside it, since the tie pulls it in. More fails the check.

**100 mm of 48 V wire between the last tie and the plug,** wherever the trunk ends beside J1, J2 or J3. These plugs are soldered on at the arm: that leaves room for two hands and an iron, and for another try after a bad one. The wire lies there in a loop beside the board, which is part of its drawn way. Less fails the check. A thin wire, and all of the wrist's, are made again at the bench as a whole. **One plug must never get any:** J6's for the 48 V also fits the gripper motor's socket, and only its short wire keeps it away. The check fails if that wire reaches more than 60 mm past its last tie.

**A piece of the skin is plugged in before it is screwed on.** Whoever holds it beside the arm, as far off as its step in the [assembly manual](../../docs/manual/the-skin.md) says, has to get its plug into the board. So the cable from the board to the first light of each piece is longer than the way it lies, and the rest lies as a bow inside the skin (`[bows]` in `spare.toml`). The check fails for a cable that would not reach.

**No wire runs on the outside of the printed skin.** The check looks at every laid wire that has a printed wall within 15 mm, every 8 mm along it, and asks from how many directions that place can be seen past skin and metal. Up to 40 % passes. Wires that lead to the power box are left out.

## The plugs

**A plug stands by its socket, not by its wires.** So its place is right even where a wire was laid a little beside it. At the upright thin plugs of our boards the wires begin 2 mm beside the plug's middle, by its side.

**One rule is checked:** each plug lies inside the room that is kept for it in `arm/bought.toml`, a joint's in its box, a board's in the board's own room or in one kept for its plugs, the gripper motor's in its box and with its nose in the motor.

**The gripper motor's plug sits where the motor's own model has the socket:** its mouth 26.6 mm from the axis, its middle 4.0 over the motor's back. The motor has two such sockets, across from each other, and a small one for its maker's debug cable a quarter turn round. The gripper's own wires are not laid: from the plug to where `arm/bought.toml` lets them begin, 20 mm out, they are drawn straight.

**What is not from a maker's drawing:** how deep the two halves of a pair between wires sit in each other, how deep the camera's plug sits in the camera, and the width of the gripper motor's plug, which is read off the half it goes into.

## How tightly it may bend

The figures are the radius of the wire's middle line in times its own thickness. They stand in `arm/wiring.toml`, under `bend`.

| Wire | Its maker asks | The least, below which the check fails |
|---|---|---|
| Silicone, 16 to 20 AWG | 6 (Lapp, ÖLFLEX HEAT 180 SiF, laid for good) | 3 |
| Teflon, 28 AWG | 10 (Alpha Wire 5852) | 3 |
| A camera's own USB cable | 5 (Lynxeo, USB 2.0 of 3.5 mm, laid for good) | 5 |

**Only the cameras' own USB cables are held to a maker's figure.** The silicone and Teflon wires are held to the least alone: 3 times is the limit below which no harness may go, not good practice. `lay.py` aims for the maker's figure and gives way where there is no room, most of all in the bows beside the plugs; `check.py` prints how much of each wire lies tighter than its maker asks. It is a fifth of the silicone wire's length.

**Where a wire turns with a joint,** between that joint's two holds, the check also reckons how many full swings its finest strands last with the bends it has there: 5,000 at least, by the sum in `arm/wiring.py`, which is good to a factor of ten.

The least for single wires is that of NASA-STD-8739.4A, table 7-1, for a harness of wires of 10 AWG or thinner. The makers' figures are for other makers' wire of the same kind: the shops that sell ours give none.

## What is not here

- **Cables without a drawn way:** those of the tools, those round the Jetson, the leads of the two cameras that stand on the bench, and the leads to the bench.
- **Lugs and crimps are not drawn,** and a twisted pair is one round.
- **Plugs without their latches, windows and contacts:** a housing is a plain block of its maker's size.
- **The plugs of the hot tool, and those at the Jetson:** the first has no drawn cables yet, the second's sockets have no known places.
