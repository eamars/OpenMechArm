# The arm's cables, as they lie

Every cable of [`arm/cables.toml`](../../arm/cables.toml) that has a drawn way is a solid here: one STEP file for each section of the arm, two where it has more than 24 wires (`base-more`, `shoulder-bracket-more`, `forearm-more`), and one more for what lies in the printed skin and comes off with it (`base-skin`, `shoulder-bracket-skin`, `upper-arm-skin`, `forearm-skin`); each wire with its cable's name and in the colour the assembly manual has for it. The sections meet in the middle of the joints' bores, so each file turns with its section.

| File | What |
|---|---|
| `lay.py` | lays the cables and writes `laid.json`. It begins from what is laid: a few minutes. `lay.py anew` lays all from the start: about half an hour |
| `laid.json` | each wire's line, and what its cable is to be cut to |
| `draw.py` | makes the STEP files from `laid.json`, those whose wires have changed |
| `files.json` | which wires each STEP file was made of |
| `turn.py` | what comes near a wire while a joint turns; part of `check.py` |
| `spare.toml` | the length to spare that is laid as a bow beside a plug: how much, and where |
| `reach.py` | whether each wire of the skin can be plugged in while its piece is held beside the arm; part of `check.py` |
| `check.py` | checks the laid cables against the arm as it is drawn today. Two and a half minutes, one when nothing on the arm has changed since the last time |
| `picture.py` | pictures out of the STEP files. A bend that is too tight has a black ring |

After a part, a plug or a way has changed: `lay.py`, `draw.py`, `check.py`. Where something is wrong, the wires close to that place are moved and nothing else, and one that does not come right that way, or has another way, is laid in again. All others stay as they lie. The laying and the check use the same tests, so what `lay.py` calls right passes.

## When the arm changes

`check.py` reads the arm's files in this folder at every run: the metal and its screw heads, the joints, the [printed skin](../../CAD/skin/), our own boards, the holds, and what is bought ([`arm/bought.toml`](../../arm/bought.toml)). With each wire `laid.json` keeps what it was laid by: its way, its two ends, and how far the nearest part was from it all along.

- **Something within 6 mm of a wire's middle is no longer where it was,** by more than 0.3 mm: the check fails, says "out of date", and names the cable, the place and the part. So it does for a changed way, plug or thickness, and for a new cable.
- **A change where no wire lies** does not show, and nothing has to be laid again.

## When the arm moves

Each section's file turns with its section, as in a film of the arm. The wires are cut in the middle of the joints' bores, 38 mm deep or more in the joint and at most 4 mm from its axis: however a joint is turned, both ends stay in the bore, and nobody sees them.

`check.py` turns each joint through its whole travel, the wires stiff as they lie: past those before the joint goes all that is behind it, and the other way round, with metal, skin, boards, bought parts, every tool and the other wires. 0.5 mm have to be left, as [`CAD/travel.py`](../../CAD/travel.py) asks of everything else; to the printed skin 1.5 mm, the skin's own rule. One joint turns at a time; poses with several joints turned are not looked at.

- **Nearest is the wrist's printed shell:** with J5 at either end of its travel, 107°, it passes the tool's 24 V and wrist bracket 1's earth at 1.8 mm. Everything else stays 3 mm away or more.
- **On the arm the wires give a little** between the two holds of a joint. In a film they do not: they keep the shape they have with each joint in the middle of its travel.

## How a cable is laid

Each wire is a rope between its two pins. It leaves a plug straight, a lug along its barrel, and lies flat on the board beside a soldered hole. A lug with room beside it is turned up to 15° on its screw, towards where its wire goes; the earth lug on the shoulder bracket is turned upwards, clear of the T board's carrier. In between it lies in its strand and goes through the holds beside the joints. It keeps off the parts, the printed skin among them, and off the other wires. Thick wires lie singly. A pair or four of thin ones, which are twisted, is one round.

It is 3 % and 5 mm longer than its taut way. The lock switch's two wires are only a few millimetres long and get 1.5 mm. A wire that would still bend too tightly gets more, and afterwards as much of that is taken back as its bends allow, so no loop is larger than it has to be. The slack is drawn where it lies: in the loops, as a wire lies straight where its way is straight. The length to cut is the drawn length, 1 % more for a twisted pair, the two ends (`spare` and `tails` in [`arm/wiring.toml`](../../arm/wiring.toml)), and up to the next 10 mm. `arm/wiring.py list` and the parts list take it from here.

**A piece of the skin is plugged in before it is screwed on.** Whoever holds it beside the arm, as far off as its step in the [assembly manual](../../docs/manual/94-the-skin.md) says, has to get its plug into the board. So the cable from the board to the first light of each piece is 36 to 56 mm longer than the way it lies, and the rest lies as a bow inside the skin, beside the board's plug. The wires to the fans of shoulder, upper arm and forearm reach as they lie, the last with a small bow. The check fails for one that would not reach.

**No wire runs on the outside of the printed skin.** The check looks at every laid wire that has a printed wall within 15 mm, every 8 mm along it, and asks from how many directions that place can be seen past skin and metal. Up to 40 % passes: the strand in the base, whose skin is open at the rear, comes to 35, a wire on the outer side of a wall to 45 and more. Wires that lead to the outer cameras and to the power box are left out. What hangs on the wires in the skin, sensors, plugs and light pieces, [the skin's own check](../../CAD/skin/) looks at in the same way.

## How tightly it may bend

The figures are the radius of the wire's middle line in times its own thickness. They stand in `arm/wiring.toml`, under `bend`.

| Wire | Its maker asks | The least, below which the check fails |
|---|---|---|
| Silicone, 16 to 20 AWG | 6 (Lapp, ÖLFLEX HEAT 180 SiF, laid for good) | 3 |
| Teflon, 28 AWG | 10 (Alpha Wire 5852) | 3 |
| A camera's own USB cable | 5 (Lynxeo, USB 2.0 of 3.5 mm, laid for good) | 5 |

**Only the cameras' own USB cables are held to a maker's figure.** The silicone and Teflon wires are held to the least alone: 3 times is the limit below which no harness may go, not good practice. `lay.py` aims for the maker's figure and gives way where there is no room, mostly within 60 mm of a wire's end; `check.py` prints how much of each wire lies tighter than its maker asks. It is almost a quarter of the silicone wire's length.

**Where a looser bend can be made by hand.** Of the 31.7 m in the arm's strands, 2.7 m lie tighter than their maker asks, most of it within 30 mm of a wire's end.

| What stands beside the bend | Length | Looser by hand? |
|---|---|---|
| Nothing | 0.2 m | Yes, a little. A third of it is at the elbow, between J3's T board and the hold |
| Other wires | 0.9 m | A good half, where the others are laid a few mm aside: in the forearm, at the elbow, in the base and at the back of J5. The rest turns within 20 mm of its plug |
| A wall: metal, a board, a hold or the skin | 1.6 m | No: the 48 V wires round the T boards in the base and at the shoulder, the converter's 48 V under the two boards, the wires into the contact block |

**Where a wire turns with a joint,** between that joint's two holds, the check also reckons how many full swings its finest strands last with the bends it has there: 5,000 at least, by the sum in `arm/wiring.py`, which is good to a factor of ten.

The least for single wires is that of NASA-STD-8739.4A, table 7-1, for a harness of wires of 10 AWG or thinner. The makers' figures are for other makers' wire of the same kind: the shops that sell ours give none.

## What is not here

- **Cables without a drawn way:** the tools, the computer's side, and the bench leads.
- **Lugs and crimps are not drawn,** and a twisted pair is one round.
