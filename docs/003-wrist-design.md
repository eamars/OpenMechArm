# 003: Wrist design: where the three joints sit and how the cable runs

- Status: **working design, 2026-12-21. The owner accepted it** (the 79 mm wrist), and asked that
  the cable path not be refined further at this stage: get the arm started, polish later.
- It builds on wrist layout A ([`001-wrist-layout.md`](001-wrist-layout.md)) and is what the wrist
  parts are drawn to.
- **Closes when** the printed fit check has carried the real cable through both bores while J4,
  J5 and J6 are turned by hand over their full travel, and the result is written here.
- The positions are in [`arm/arm.toml`](../arm/arm.toml). The sizing check and the Fusion assembly
  were re-run on them: both pass.

![The wrist from above](003-wrist-section.svg)

## The cable decides the wrist

Every joint's plugs are on its rear face, and the joints are chained: power, CAN and STO go from
one joint to the next. Between two joints the cable has to cross a turning joint. Each joint has
an 8 mm hole along its axis for exactly that: a cable on the axis only twists when the joint
turns; anywhere else it would have to wrap around.

**EYOU builds the joint for this.** Its drawing (page 2) and its 3D model show the power-out lead
leaving the rear, turning back and running through the joint's own bore, to come out at the
centre of the output face. The power-in lead leaves the rear directly.

So the cable's path is fixed by the joints (numbers as in the picture):

1. Down the forearm tube into J4's rear.
2. Out of J4's rear, back through J4's bore, out at the centre of bracket 1.
3. Along the face of bracket 1.
4. Through a slot in bracket 1 beside J5, along J5's body, into J5's rear.
5. Out of J5's rear, back through J5's bore.
6. Out inside bracket 2, into J6's rear.
7. A tool's cable goes through J6's bore to the tool flange.

## What this changed

Step 6 needs J5's bore to come out **behind** J6, where J6's plugs are. In the first skeleton it
came out under J6's body, with 2 mm of room. So J5 moved back by 20 mm:

| | First skeleton | Now |
|---|---|---|
| Elbow axis to wrist centre (forearm) | 250 mm | **230 mm** |
| Wrist centre to tool face | 59 mm | **79 mm** |
| Tool face from the shoulder axis | 609 mm | 609 mm, unchanged |
| J5 holding 2 kg level | 2.7 N·m, 50 % of rated | **3.2 N·m, 59 %** |
| Wrist pitch before the wrist meets itself | about ±115° | **about ±110°** *(hand estimate from the plain shapes; the drawn parts touch at ±116°, see 004)* |

79 mm is the shortest this joint allows with the cable in the bore: 10 mm from J5's axis to J6's
rear, 50 mm of body, 11 mm of output stage, 8 mm of tool flange.

**The cost:** a longer wrist means the arm moves more to turn a tool about its tip, and J5 works
harder. Both stay inside the ratings.

**The alternative, not taken:** keep 59 mm and lead the cable through a channel milled in bracket
2's floor, under J6. That bends the cable sharply at the one place where it also twists.

## The parts

The parts are now drawn: [`004-wrist-parts.md`](004-wrist-parts.md). The forearm is a flat plate
and not a tube ([`005-forearm.md`](005-forearm.md)): its end wall is the "forearm end plate", and
J4 lies beside the plate, not inside a tube. Bracket 2's "tub" is the channel there. The table below is the
brief they were drawn to.

| Part | Turns with | Shape | What it must have |
|---|---|---|---|
| Forearm end plate | forearm | a ring, 8 mm | bolts onto J4's housing ring; J4's output passes through it; J4 hangs inside the tube |
| Bracket 1 | J4 | an L, 8 mm | one leg on J4's output, with an 8 mm hole at the bore and its bolt heads sunk flush, so the cable can lie on it; the other leg holds J5's ring and has a cable slot beside J5 |
| Bracket 2 | J5 | a tub: floor, front wall, top and bottom walls | the floor bolts onto J5's output, with an 8 mm hole at the bore; the front wall holds J6's ring; J6 sits inside. Its rear corners are rounded to 34 mm about J5's axis, which leaves 10 mm in front of bracket 1 for the cable |
| Tool flange | J6 | a disc, 8 mm | ISO 9409-1-50-4-M6 tool pattern, a centre hole for the tool's cable |

## Bolt patterns of the wrist joint

Read from EYOU's 3D model in Fusion and checked against the drawing's angles; they agree.

- **Output** (the part that turns), on a Ø27 circle:
  - 8 × M3, 5 deep, in four pairs. The two holes of a pair are 36° apart; the pairs repeat
    every 90°.
  - Two Ø2 dowel pins, opposite each other, each 18° before the first hole of a pair. They stand
    3 mm proud, so the mating part needs two Ø2 holes, and it fits in two positions only, half a
    turn apart.
  - The holes are in a Ø32 boss that stands 2 mm proud of the Ø42 stage. The mating part sits on
    the boss.
- **Housing ring** (the part that is held), on a Ø47 circle:
  - 12 × M2.5, 5 deep, every 30°. These are ours to use.
  - Between them, on the same circle, are EYOU's own eight screw heads, sunk below the face, and
    four more threaded holes that the drawing marks as not to be used. The holding plate simply
    has no holes there.

## No slip ring yet

**The owner wants a slip ring included later** (2026-12-21) and counts it a minor detail to add
then. Which joint it serves is not decided. Until then the arm has none: every joint has a travel
limit, and the cable twists inside the bore within it.

- **J1, J4 and J6** turn about their own cable: ±180° each, set in software.
- **J2, J3 and J5** are stopped by the arm's own shape well before the cable matters.
- **Why not:** a slip ring in the joint chain would carry 48 V power, CAN and STO through sliding
  contacts, and none that does so fits an 8 mm bore (J1's is 13 mm). The limit costs an
  occasional unwinding move, which the planner handles.
- **The one place it could go later** is on the tool flange, for a tool that must spin without
  end. J6 is the last joint, so only the tool's own wires would cross it, and the arm does not
  change.

## Still to find out

- **The leads are long.** Each power lead is 300 mm. Between J5 and J6 the plugs are 20 mm apart,
  so about half a metre of lead would have to be stowed inside bracket 2. Question 5 to EYOU now
  asks for shorter leads; failing that, they are shortened and their XT30 plugs soldered on again.
  J6's power-out lead has nothing to feed and comes out in the middle of the tool. The same question asks for J6 without it.
- **CAN and STO through the bore.** The power pair is already in it. The CAN and STO wires must
  share the 8 mm hole. Measured on EYOU's model, the sockets have the size of JST GH: the 3-pin plug is
  5 × 4.3 mm and passes the hole alone, but not beside the power pair, so it is fitted after threading. Tried on the real joint.
- **Twist life.** J4 and J6 twist the cable by ±180° over about 60 mm. High-flex wire and a
  software limit of ±180° are assumed, and the fit check shows whether the cable takes it.
- **Room behind each joint: settled on the models, 2026-12-22.** The CAN and STO plugs stand only 2.8 mm out of
  the back, and the leads about 9 mm. 30 mm is kept, so there is room to turn.
