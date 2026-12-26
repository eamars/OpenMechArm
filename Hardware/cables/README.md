# The arm's cables, as they lie

Every cable of [`arm/cables.toml`](../../arm/cables.toml) that has a drawn way is a solid here: one STEP file for each section of the arm, each wire with its cable's name and in the colour the assembly manual has for it. The sections meet in the middle of the joints' bores, so each file turns with its section.

| File | What |
|---|---|
| `lay.py` | lays the cables and writes `laid.json`. About five minutes |
| `laid.json` | each wire's line, and what its cable is to be cut to |
| `draw.py` | makes the STEP files from `laid.json` |
| `check.py` | checks the laid cables against the arm as it is drawn today. About a minute |
| `picture.py` | pictures out of the STEP files. A bend that is too tight has a black ring |

After a part, a plug or a way has changed: `lay.py`, `draw.py`, `check.py`.

## How a cable is laid

Each wire is a rope between its two pins. It leaves a plug straight, a lug along its barrel, and lies flat on the board beside a soldered hole. A lug with room beside it is turned up to 15° on its screw, towards where its wire goes; the earth lug on the shoulder bracket is turned upwards, clear of the T board's carrier. In between it lies in its strand and goes through the holds beside the joints. It keeps off the parts and off the other wires. Thick wires lie singly. A pair or four of thin ones, which are twisted, is one round.

It is 3 % and 5 mm longer than its taut way, and a little more where it would bend too tightly beside a plug. That slack is drawn where it lies: in the loops, as a wire lies straight where its way is straight. The length to cut is the drawn length, 1 % more for a twisted pair, the two ends (`spare` and `tails` in [`arm/wiring.toml`](../../arm/wiring.toml)), and up to the next 10 mm. `arm/wiring.py list` and the parts list take it from here.

## How tightly it may bend

The figures are the radius of the wire's middle line in times its own thickness. They stand in `arm/wiring.toml`, under `bend`.

| Wire | Its maker asks | The least, below which the check fails |
|---|---|---|
| Silicone, 16 to 20 AWG | 6 (Lapp, ÖLFLEX HEAT 180 SiF, laid for good) | 3 |
| Teflon, 28 AWG | 10 (Alpha Wire 5852) | 3 |
| A camera's own USB cable | 5 (Lynxeo, USB 2.0 of 3.5 mm, laid for good) | 5 |

**Only the cameras' own USB cables are held to a maker's figure.** The silicone and Teflon wires are held to the least alone: 3 times is the limit below which no harness may go, not good practice. `lay.py` aims for the maker's figure and gives way where there is no room, mostly within 60 mm of a wire's end; `check.py` prints how much of each wire lies tighter than its maker asks. It is almost a quarter of the silicone wire's length: beside a wall or between other wires for the most part, and only a tenth of that in the open, where a larger bend would cost nothing.

**Where a wire turns with a joint,** between that joint's two holds, the check also reckons how many full swings its finest strands last with the bends it has there: 5,000 at least, by the sum in `arm/wiring.py`, which is good to a factor of ten.

The least for single wires is that of NASA-STD-8739.4A, table 7-1, for a harness of wires of 10 AWG or thinner. The makers' figures are for other makers' wire of the same kind: the shops that sell ours give none.

## What is not final

- **Eight cables carry "way not final" in their name.** Four in the forearm take a way that the drawn wires do not show. The wrist camera's four end where the plug beside the forearm board has no place yet.
- **Cables without a drawn way are not here:** lights, sensors and fans, the tools, the computer's side, and the bench leads.
- **A twisted pair is drawn as one round,** and a lug or a crimp not at all.
