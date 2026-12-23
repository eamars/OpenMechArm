# 008: The redraw after the review, and the covers

- Status: **drawn, 2026-12-22, and changed since** by [`009`](009-next-steps.md) step 5a and by [`011`](011-machining-balance.md), which made the parts
  easier to machine. The text below is up to date. The changes the owner accepted from [`007`](007-design-review.md),
  drawn in Fusion around EYOU's real joint models and checked by simulation. Not printed, not
  ordered.
- **Closes when** the printed fit check has gone together with the cable in it, and what had to
  change is written here.
- Sizes: [`CAD/dims.py`](../CAD/dims.py). STEP files: beside each drawing script in `CAD/`.

![The arm with its covers, from both sides](008/covers.png)

Dark: the machined parts and the joints. Light: the four printed covers.

## Result

| | Before | The review's 25 mm plate | As drawn now |
|---|---|---|---|
| 10 N sideways at the tool, arm stretched out | 0.66 mm | 0.43 mm | **0.36 mm** |
| 10 N sideways, tool pointing down at its work | 0.26 mm | 0.20 mm | **0.15 mm** |
| Slowest vibration with 2 kg, stretched / at work | 9 / 15 Hz | 12 / 17 Hz | **12 / 19 Hz** |
| Upper arm | 1.20 kg | 1.97 kg | **1.30 kg** with spacer and lid |
| Weakest machined part, against yield | ×2.2 | | **×3.9** |

The whole arm weighs 10.01 kg without its base, with everything on it; 0.28 kg of that is the five covers on it ([`015`](015-covers-cameras-boards.md) added J5's and the shoulder's cameras). The shoulder holds 65 % of its rating.

## How the bars got stiffer without the weight

A bar is stiff when its metal sits far from its middle.

- **The upper arm is a 30 mm plate with one pocket**, 25 mm deep, milled from the outer side.
  That leaves two tall edges and a 5 mm floor.
- **A flat lid closes it**: 2 mm aluminium sheet, laser cut, held by 17 screws. An open tray is
  stiff in bending but twists easily. Without the lid the arm at work is no stiffer than with
  the old plate (16 Hz); with it, 19 Hz. **So the lid is part of the structure, not a cover.**
- **The forearm is the same plate with nearly the same pocket**, open to J4, which lies in it. It needs no
  lid: it is short, and it gives little of what is left.
- **Wrist bracket 1**: 12 mm on J4 instead of 8, 12 mm round J5 instead of 9.

What is left is mostly the joints' own gears, which no metal of ours can change.

Tried and left out: ribs in the pocket (more milling, in the cable's way, and less gain than the
lid), and a thicker solid plate (0.6 kg more, on the shoulder).

## What else changed

- **The forearm is two pieces.** The end wall is a flat plate, bolted across the end with six
  M4 × 20 and located by two Ø4 pins.
- **Every inside corner can be milled.** A program looked for corners that no round cutter can make
  or reach: three parts had them, now none does.
- **The base plate has a 40 mm hole** under the base joint, for the cable, and later a slip ring
  if one is wanted.

**Hard stops** on the three big joints. Each is a hardened Ø8 pin with a thick polyurethane ring, which a flat face runs into. The
angles and the hit they are sized for are in [`009`](009-next-steps.md) step 5a.

| Joint | Limit in software | How |
|---|---|---|
| J1 base turn | ±155° | a pin in the base's top plate; a lug under the shoulder bracket's foot meets it |
| J2 shoulder | −180 to +3° | a loose key on the upper arm, held by two dowels and two screws, between two pins in the shoulder bracket |
| J3 elbow | ±155° | one pin in the upper arm's middle; the forearm's edges meet it |

J4, J5 and J6 have none. J4 and J6 stop at ±170° in software, J5 at ±110°. The jobs simulated so
far fit inside all of these.

**Zero pins.** Push a loose pin through both sides of a joint and it stands at zero: Ø4 at the base,
shoulder and elbow, Ø3 at the wrist. The covers come off for it; the lid stays on. The base's goes in from below, the elbow's from outside, through the
upper arm's end. A check watches that each has a free way.

## The cable's way

![The lid lifted, the cable in red](008/cable.png)

The picture is older than today's shoulder bracket and base top; the cable's way through both arms has not changed.

| Stretch | Where it runs | What holds it |
|---|---|---|
| Bench to base joint | up through the 40 mm hole | a clamp with two M4 in the base plate, the earth lug beside it |
| Base to shoulder | out of the bore into a slot in the foot, sideways, over the screw heads and up behind the shoulder joint | a printed saddle in the slot and a strap over it, a clamp behind the foot, one on the shoulder joint's back |
| Shoulder to elbow | in the upper arm's pocket, 25 mm deep, under the lid; out through the lid's window to the elbow joint's rear | a clamp near the shoulder, and three spare M3 threads for clips |
| Elbow to J4 | in the forearm's pocket | a clamp near the elbow, and the forearm's board |
| J4 to the tool | flat on bracket 1 and through its slot, round behind J5, through bracket 2 and J6, between two screw heads of the tool flange | straps, a clamp, a cradle, a clip: [`010`](010-electrical-and-tool-interface.md) |

**The tight place is the way out of the base joint's bore**, a right angle under the shoulder joint: 8 mm of radius with the wires lying flat, and they
need 7.5. Try it with the real wires.

## The covers

The look follows the arm the owner pointed at: dark metal, light covers, flat facets, screws in
plain sight. *Since 2026-12-23 the metal stays as machined, which is bright
([`018`](018-tolerances.md)).*

- **Four covers**: behind the shoulder, over the upper arm, over the elbow joint (24 mm of room for
  its plugs), over the forearm and J4. 0.25 kg in ABS together.
- They carry no load. **The upper arm's one is only for looks**, since the lid already hides the
  cable there.
- **Print with the outer face on the bed, no support.** They passed the owner's printing check with
  no failure. What it still remarks on, for when the look is settled: a few sharp edges, and the shoulder cover's two
  screw holes, which print over air and need bridge layers.
- J5, J6 and the base joint have no cover yet. Two M3 threads beside J5 are there for one.

## To buy for these changes

| What | For |
|---|---|
| Hardened pins Ø8 with a thread to pull them out (DIN 7979): 20 mm, 2 × 24 mm, 32 mm. Polyurethane rings with an 8 mm hole: one Ø25 × 7.5 of 90 Shore A, two Ø28 × 7.5 of 80 Shore A, one Ø35 × 14 of 70 Shore A. One M8 washer (ISO 7089) | hard stops |
| Dowel pins Ø4: two 20 long, two 12 long | forearm end wall; the shoulder stop's key |
| 6 × M4 × 20 and 17 × M3 × 8, socket head; 10 × M3 × 10 and 19 × M3 × 8 | end wall; lid; covers: the upper arm's and the elbow's take the longer ones, the shoulder's, the forearm's, J5's and the base's the shorter ([`015`](015-covers-cameras-boards.md)) |
| Two stepped plugs, to turn or print: Ø13 for 15 mm, then Ø13.5; and Ø10.8 for 15 mm, then Ø11. Long enough to pull out again. A 16 mm gauge block, printed | centring the upper arm and the forearm; the height of the elbow's stop pin |
| One Ø4 pin, 60 mm or longer, and one Ø3 pin, 40 mm | finding zero |
| 2 × M3 nut; 2 × M3 × 8 low head (DIN 7984); 1 Ø3 × 10 pin; toothed washers M3 and M2.5, three each | the elbow's T; J6; wrist bracket 2's cradle; each joint's shell to earth |

Plugs, wires and all else bought: [`arm/bought.toml`](../arm/bought.toml) and `python arm/wiring.py list`.

## Checks, 2026-12-22

| Check | Result |
|---|---|
| Parts against each other and the joints, in Fusion | nothing cuts into anything |
| Each joint turned alone through its travel, true shapes, the rest stretched level | clear past every limit but one: with the upper arm level, the elbow folded down meets the base plate at −124°. The simulator's collision check guards that |
| `CAD/fea.py`, at each joint's own limit | pass, ×3.9 or more (wrist bracket 1) |
| `CAD/loads.py`, screws, pins and stops | pass, ×1.3 or more, with class 12.9 screws |
| Powder into the shell and the hopper | pass |
| Printing flat, on a dome, and leaning 30° at 20 places | pass |

## Faults found after the redraw

Found on 2026-12-22 by checking the drawn parts against the owner's original list. **Fixed** in [`009`](009-next-steps.md) step 5a: four of the
shoulder bracket's screws could not be fitted; the hard stops only held up to about 65°/s; holes where wires pass had sharp
edges; the base top's unused side threads cost four clampings. **Fixed** in step 5b:

- **The covers have air gaps now**, slots 3 mm wide: low and high on the elbow's and the forearm's cover, so that warm air rises through; in the
  round top of the shoulder's. A finger does not fit.
- **Threads for motion sensors**, two M3 each: base plate, upper arm and forearm.

## Still to find out

- Whether the real cable makes the bend out of the base joint's bore.
- How much the stops' rings give, measured.
- Whether pocket milling bows the two bars, now cut from one side. Stress-relieved plate (T651) helps; ask the shop to rough the
  pocket, let it rest, then finish.
- Tolerances, for the shop drawings.
