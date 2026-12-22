# 001: Wrist layout

- Status: **closed 2026-12-21. The owner chose A, the in-line wrist.**
- Three options were recorded: A (in-line), B (offset), C (differential, for J5 and J6).
- The choice is in the arm description, [`arm/arm.toml`](../arm/arm.toml), and the skeleton CAD
  (PROPOSAL §2.3, step M3) is built on it.
- Option A's lengths below are as they were when the choice was made. The cable path has since
  moved J5 back by 20 mm (wrist centre to tool face 79 mm, pitch about ±110°):
  [`003-wrist-design.md`](003-wrist-design.md).
- Why it is decided first: it sets the wrist's three brackets, the forearm's end, the cable path
  and the kinematics. Everything else in the arm can change later at the cost of one part.

## The joint both options are built from

RHU-14L-52 ([`Hardware/eyou-rhu14l.md`](../Hardware/eyou-rhu14l.md)), as measured in Fusion:

- a Ø52 mounting ring; behind its front face, 50 mm of body; in front of it, 9 mm of Ø42 output
  stage and a 2 mm centring step;
- the holding link is a plate on the ring's front face, up to 8 mm thick, with the output stage
  passing through it;
- about 30 mm kept free behind the body for connectors and the two power leads.

## The options

Positions in mm, arm stretched along X, top view. Concept geometry: CAD settles the clearances.

**A: in-line wrist** (roll, pitch, roll; the three axes meet at one point, the wrist centre).
- J4 sits inside the forearm tube and turns about the forearm's own axis. Its output face is
  52 mm behind the wrist centre.
- J5's axis crosses the forearm axis at the wrist centre. Its body sits wholly to one side, from
  45 to 95 mm off the forearm axis, so that J6's body can straddle the wrist centre.
- J6 is on the forearm axis again. Its output face is 51 mm ahead of the wrist centre; with an
  8 mm tool flange, the tool face is at **59 mm**.
- Parts: the forearm's end plate, an L-bracket from J4's output to J5's ring, an L-bracket from
  J5's output to J6's ring.

**B: offset wrist** (the Universal Robots arrangement: each joint at a right angle on the side of
the last).
- J4's axis lies across the forearm's end, parallel to the elbow's.
- J5's axis crosses J4's at a right angle, 70 mm to the side of the forearm axis.
- J6's axis crosses J5's at a right angle, 65 mm above J4's axis. The tool face is 42 mm ahead of
  J5's axis.
- Parts: a lug on the forearm's end, an L-bracket from J4's output to J5's ring, an L-bracket from
  J5's output to J6's ring.

## Side by side

2 kg payload with its centre 70 mm beyond the tool face.

| | A: in-line | B: offset |
|---|---|---|
| Where the tool sits | on the forearm's centre line | 70 mm to the side and 65 mm above |
| Torque on the wrist's pitch joint, of 5.4 N·m rated | ≈ 2.6 N·m (J5) | ≈ 2.9 N·m (J4) |
| Tilting load on J4's bearing, of 35 N·m allowed | ≈ 4.2 N·m (×8) | ≈ 1.5 N·m (×20) |
| Solving joint angles from a tool pose | position comes from J1–J3, orientation from J4–J6: two small problems | one coupled problem with a known exact solution (the UR method) |
| Pose where the wrist loses a direction | wrist straight: tool in line with the forearm | J5 turned so that J6 lies parallel to J4 |
| Wrist pitch range | about ±115°, until the tool meets the forearm | nearly a full turn: the wrist is beside the forearm |
| Cable path | straight down the forearm through J4's bore, then two right-angle turns | three right-angle turns through 8 mm bores |
| Access to J4's connectors | inside the tube: needs a window, or wiring before J4 slides in | open |
| Same joint order as | the study's sizing; ViperX / ALOHA-style research arms | Universal Robots arms |
| Machined parts | 3 | 3 |

## Option C: a differential wrist for J5 and J6

Raised to the owner by someone else, 2026-12-21, as a way to keep backlash low and accuracy high.

**What it is.** The two wrist joints do not sit on their own axes. Both sit further back, side by
side, and each drives one of two bevel gears that face each other on the pitch axis, usually
through a toothed belt. A third bevel gear meshes with both and carries the tool.
- Both inputs turn the same way: the tool pitches.
- They turn opposite ways: the tool rolls.
- So pitch = (a + b) / 2 and roll = (a − b) / 2, and both joints share the load of either motion.

**What it is good at.**
- The motors' mass moves back from the wrist toward the elbow.
- Pitch gets the torque of two joints.
- The wrist itself is short and narrow.

**Why it does not suit this arm.**

| | Options A and B | C: differential |
|---|---|---|
| What sits between the joint's output encoder and the tool | nothing: the joint's output flange is the link | a belt and a bevel gear mesh, both after the encoder |
| Lost motion at the tool | the joint's own: ≤ 20″, about 0.013 mm at 130 mm | adds the bevel mesh: typically several arcminutes for catalogue gears *(a class figure, not measured)*. 5′ is about 0.19 mm at 130 mm |
| Can full closed loop remove it | yes, it is inside the loop (0x221A = 2) | no. It needs two more encoders at the wrist and a loop of our own around a gear with play |
| Who carries the tool's loads | the joint's built-in crossed-roller bearing, with the maker's ratings | bearings we choose, seat and preload ourselves |
| Tool cables | through the joints' 8 mm bores | around the outside: the gears occupy both axes |
| Parts to make | 3 brackets | a split gear housing, shafts, two belt drives with tensioners, three bevel gears set by shims |
| Mass saved at the shoulder | — | moving 0.78 kg of joints back by about 0.15 m saves about 1.1 of 28 N·m (4 %), before the mechanism's own mass is added at the wrist |
| Torque needed | pitch is at about half its rating already | doubles a margin that is not short |

- **On the claim itself:** a differential lowers backlash only in special forms: driven by
  tensioned cables instead of gears, or with ground, preloaded gears. Two inputs cannot be
  preloaded against each other here, because the mechanism has two inputs for two motions: an
  opposing torque is simply a roll torque. With ordinary belts and bevel gears it adds play and
  springiness, and puts both outside the joint's own position loop.
- **Where it is the right design:** bare motors with low gear ratios, where the motors are heavy,
  have no output bearing or output encoder to lose, and easy back-driving matters more than
  accuracy. EYOU's joints are already light, hollow, and carry their own bearing and output
  encoder: the differential would bypass exactly those parts.

**Verdict: not for this arm.** It would be the hardest mechanism in the build and would lower the
accuracy that printing needs. It stays a good subject for a separate, later experiment: a
back-drivable wrist or a leader arm built from bare motors.

## Recommendation: A

- The tool stays on the forearm's centre line, so reach and clearance are the same to both sides.
- The kinematics split into two small problems. That is the easier one to write, to check and to
  learn from.
- It is the layout the study sized, and both options leave the wrist's pitch joint near half its
  rating, so the choice does not change which joints to buy.

**What A costs:** J4's connectors are inside the forearm tube, its bearing margin is ×8 instead of
×20, and the wrist cannot fold back past about 115°. B is the better choice only if the arm must
point the tool back toward its own base.
