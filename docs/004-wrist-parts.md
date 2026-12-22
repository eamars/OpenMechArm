# 004: The wrist's three parts

- Status: **fourth design, 2026-12-22**: the best balance of weight, stiffness and machine work ([`011`](011-machining-balance.md)). Drawn
  in Fusion around EYOU's real joint models, checked by formulas and stress simulation. Not
  printed, not ordered.
- It draws the parts that [`003-wrist-design.md`](003-wrist-design.md) lists, at the joint
  positions in [`arm/arm.toml`](../arm/arm.toml).
- **Closes when** the printed fit check has been assembled with these three parts in the order
  below, every screw reached with a real key, and what had to change is written here.
- The sizes are in [`CAD/dims.py`](../CAD/dims.py). The drawing script and the load check both
  read them. The STEP files are in `CAD/wrist/`.

![The wrist on the forearm](../CAD/forearm/forearm-iso.png)

From the left: the forearm, whose end wall holds J4 ([`005`](005-forearm.md)); bracket 1 with J5;
bracket 2 with J6 inside; the tool flange. The rods with plugs are EYOU's power leads as their
model draws them: straight, where the real ones bend.

| Part | Turns with | Mass | Size |
|---|---|---|---|
| Wrist bracket 1 | J4 | 0.165 kg | 82 × 82 × 56 |
| Wrist bracket 2 | J5 | 0.208 kg | 94 × 69 × 64 |
| Tool flange | J6 | 0.074 kg | Ø63 × 8, with ears |

## How a wrist joint is held, and what bolts onto it

The joint decides both. All three wrist joints are the same, so the same two features repeat.

**Holding a joint** (the forearm's end wall, bracket 1 and bracket 2 each do it once):
- The joint's Ø52 ring sits 3 mm deep (J5's: 6 mm) in a Ø52 pocket. The pocket centres the joint, so its
  turning output stage clears the bore around it (0.2 mm each side).
- Twelve M2.5 × 10 screws go through a 6 mm wall into the ring, 4 mm into its 5 mm deep threads.
- The ring's face is only 5 mm wide, between the Ø42 output stage and the Ø52 outside. So the
  screw heads cannot be sunk: they stand 2.5 mm proud, and the next part passes 2.6 mm above them.

**Bolting onto a joint's output** (bracket 1, bracket 2 and the tool flange):
- The part sits flat on the output's Ø32 boss.
- The joint's own two Ø2 pins locate it. It fits in two positions, half a turn apart.
- Round each pin the plate is cut back (Ø5) as deep as the screw recess beside it, or a knife edge would stay between them.
- Eight M3 × 8 screws clamp it, 4 mm into the output's 5 mm deep threads. Their heads are sunk
  below the surface, so a cable can lie over them.
- A 12 mm hole at the centre meets the joint's bore, for the wires. EYOU's own lead comes out there with its 11.6 mm plug on. The hole's
  edge and the recesses the wires lie across are bevelled.

**The holes are read from EYOU's model, not typed in.** The script finds each thread and pin in
the placed joint model and puts the part's hole there. Found on each joint: 8 output threads, 2
pins, and 12 usable ring threads (the four that EYOU marks "do not use" are left out).

## The parts

**Bracket 1.** An L. One leg, 12 mm, bolts onto J4: the most loaded place in the arm's metal. The other, 12 mm, holds J5 and has the cable's
slot (10 × 20 mm) between J4's leg and J5.
- The top and bottom edges of the leg on J4 are cut back at its front face, from 56 to 36 mm.
  Without that, bracket 2 met them at 109.7° of wrist pitch, and printing with a leaning nozzle
  uses all 110°.
- The inside corner between the legs is R8, which a Ø16 ball cutter leaves in one pass. R10 brings bracket 2 within 0.5 mm at ±110°.
- The heel, where the two legs' outer faces meet, is cut off at 45°, 3 mm: no pointed corner there ([`012`](012-dfm-review.md) §6).

**Bracket 2.** A 9 mm floor on J5's output, an end wall that holds J6, and two low side walls, 4 mm thick and 14 mm high,
that tie the two together. J6 lies over the floor with 2 mm under it. Higher walls would add weight and no stiffness.
- It is open on one side, so J6 is lowered in and slid about 17 mm forward into its pocket.
- Its back is cut flat 28 mm behind J5's axis. That leaves room for the cable in front of bracket 1, and a Ø20 cutter
  just reaches J6's seat from there.
- Its inside corners are round (10.5 mm), so a Ø20 cutter makes them.
- **J6 is held by all twelve screws** since 2026-12-23: their holes are drilled from the flat front ([`012`](012-dfm-review.md)). It was nine while
  they were drilled from behind, where the floor is in the drill's way for three. Twelve hold ×3.0.
- The end wall's four upright edges are round (3 mm), and so are the side walls' rear ends: nothing pointed where a hand can meet it.
- The side walls have no threads. The camera sits on the tool flange ([`010`](010-electrical-and-tool-interface.md) §5).

**Tool flange.** A Ø63 disc, 8 mm thick, with ears on its rim, milled from the front in one clamping. Round the middle, the ISO 9409-1-50-4-M6 pattern: four M6 on a Ø50 circle,
a Ø6 pin hole on the same circle, a Ø31.5 centring recess. *(The pattern is from memory of the
standard. Check it against the standard or a bought tool before the order.)*
- **The centring recess is shallow.** J6's eight screws sit inside it, because their circle
  (Ø27) is smaller than the recess. Their heads leave 1 mm of the 4 mm depth free. A tool with a
  taller centring boss centres on the Ø63 outside or on the pin instead.
- A tool's M6 screws may stand at most 2 mm out of the flange's back: J6's holding screws are
  behind it.
- **Its ears** carry the three hand screws of our tools (at 55°, 195° and 325°, 38 mm out, M6; a worn thread can take an insert), the camera's bracket and the tool plug's
  holder. Two slots, as deep as the middle, take the wires to plug and camera.
- **Our tools' second pin** (Ø6) sits at 296°, 27 mm out: straight opposite the first, the plug's slot is in the way.

## The order of assembly

Each step hides the screws of the one before, so the order is fixed. It is written once, for the whole arm and its wires:
[`arm/order.toml`](../arm/order.toml), or `python CAD/order.py`.

Screws for the wrist: 33 × M2.5 × 10, 22 × M3 × 8, all socket head cap, and 2 × M3 × 8 with low heads (DIN 7984) where the wire clip and the earth lug lie
under them at the tool flange. EYOU's manual gives class 12.9, 2 N·m for M3 and 1.2 for M2.5.

## Load check

`python CAD/loads.py`, 2026-12-22. Strength is checked at **the joint's own limit**, 35 N·m
across its bearing and 35 N·m about its axis, not at the working load. A part that carries that
is never the weak link.

| What | Load | Carries | Margin |
|---|---|---|---|
| Ring screws slipping, 12 × M2.5 | 35 N·m | 104 N·m | ×3.0 |
| J6's twelve ring screws slipping | 35 N·m | 104 N·m | ×3.0 |
| Output screws slipping, 8 × M3 with the two pins | 35 N·m | 93 N·m | ×2.7 |
| Aluminium under a screw head | 249 MPa | 386 MPa | ×1.5 |
| Bracket 1, the leg on J4, bent | 32 MPa | 275 MPa | ×8.7 |
| Bracket 1, the leg holding J5, bent at the cable slot | 41 MPa | 275 MPa | ×6.8 |
| Bracket 1, stress simulation of the drawn shape | 71 MPa | 275 MPa | ×3.9 |
| Bracket 2, bent | 32 MPa | 275 MPa | ×8.6 |
| Bracket 2, stress simulation of the drawn shape | 54 MPa | 275 MPa | ×5.1 |

**Verdict: pass.** For scale, the working load at the wrist is 4.8 N·m.

- Hand formulas on plain sections; holes and corners are not modelled. Screws into the joints
  are taken as class 12.9, as the three big joints need
  ([`006`](006-upper-arm-shoulder-base.md)). The wrist would also pass with class 8.8 (ring
  screws ×1.8).
- **Bracket 1 is the soft part of the wrist.** With the arm at work, 10 N sideways at the tool moves
  it 0.15 mm, and bracket 1 is 14 % of that (`python sim/dynamics.py stiffness`).

## Checked on the drawn parts in Fusion

- **Nothing cuts into a joint or into another part.** The only contact the check reports is the
  joints' Ø2 pins in their Ø2 holes, size for size. EYOU's power leads are left out of it.
- **Wrist pitch range.** Bracket 2 and the tool flange were turned about J5's axis against
  bracket 1 and the forearm: clear at ±110°, touching at ±114°. The limit in
  [`arm/arm.toml`](../arm/arm.toml) is ±110°, where 0.5 mm is left between the brackets and 1.2 mm to the wires and
  their strap (`python CAD/travel.py`). The simulator cannot make
  this check: it does not test a link against the one it hangs from.

## Still to find out

- **Tolerances.** The pockets (Ø52 H7), the pin holes (Ø2) and the flange's recess and pin hole
  need fits on the shop drawing. The model has nominal sizes only.
- **Whether a key reaches every screw.** On the drawn parts it does (`python CAD/fit.py`); the printed fit check shows it for real.
