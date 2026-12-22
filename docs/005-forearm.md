# 005: The forearm

- Status: **fourth design, 2026-12-22**: one flat plate, without a centring rim ([`011`](011-machining-balance.md)). Drawn in
  Fusion around EYOU's real elbow and J4 joint models, checked by formulas and stress simulation.
  Not printed, not ordered.
- **Closes when** the printed fit check has bolted these parts onto a real elbow joint with J4 in
  the end wall, and what had to change is written here.
- The sizes are in [`CAD/dims.py`](../CAD/dims.py); the STEP files are in `CAD/forearm/`.

![The forearm with the wrist on it](../CAD/forearm/forearm-iso.png)

The forearm without its cover, on the elbow joint (behind). J4 lies in the pocket's open end, held
by the end wall. Then the wrist of [`004`](004-wrist-parts.md).

| Part | Mass | Size | Made by |
|---|---|---|---|
| Forearm | 0.562 kg | 202 × 82 × 30 plate, one pocket 24 deep | CNC, two clampings |
| Forearm end wall | 0.135 kg | 84 × 82 × 12, flat | CNC, one clamping |

## The design

**A block with one pocket, like the upper arm.** Two tall edges make it stiff; the cable runs
between them.

- **The elbow end bolts onto the elbow joint's output** with sixteen M3 × 20 screws on a Ø54
  circle, their heads on the pocket's floor. **It has no rim:** a turned plug through its hole and the joint's bore centres it while the
  screws are tightened. After it has been off, zero and calibration are done again ([`011`](011-machining-balance.md) §5).
- **The end wall holds J4** as every wrist joint is held ([`004`](004-wrist-parts.md)): a Ø52
  pocket, twelve M2.5 × 10 screws from the front.
- **Six M4 × 20 button head screws and two Ø4 pins** join the wall to the forearm. The pins put J4's axis back
  in the same place each time.
- **The cable** comes out of the elbow joint's bore through an 11 mm hole and runs in the pocket to
  J4's rear.

**The elbow joint's output holes are not plain threads.** Each of the sixteen is a Ø3.5 hole
9.5 mm deep with 6 mm of M3 thread below it (EYOU's drawing). That is why the screws are
M3 × 20.

**Order of assembly:** [`arm/order.toml`](../arm/order.toml), or `python CAD/order.py`. The forearm covers the screws that hold the elbow joint in the upper arm,
and wrist bracket 1 covers J4's.

**Why two clampings.** The pocket's side, and the end with its eight drilled holes; the outer face stays as the plate was supplied.
Screwing the wall onto the forearm's long edges instead would save the second, but costs too much stiffness ([`009`](009-next-steps.md)).

## Why not the tube

The first design, and the proposal, had a bought Ø60 tube with a clamp at each end. The owner
questioned its clamping and its assembly on 2026-12-22, and it was dropped:

- Friction alone set the tube's turn and its length, at both ends.
- A bought tube is not round to a machined seat's accuracy.
- J4 and its plugs were up to 80 mm inside the tube, and the elbow joint's screws under it.
- The two clamps and the collar weighed 0.85 kg; with the tube, 1.14 kg.

Now every position comes from a joint's own register or a pin, every screw is reachable, and the
forearm weighs 0.70 kg with its end wall.

## Load check

`python CAD/loads.py`, 2026-12-22, at the joints' own limits: 134 N·m about the elbow's axis and
78 N·m across its bearing; 35 N·m both ways at J4.

| What | Load | Carries | Margin |
|---|---|---|---|
| The 16 screws on the elbow joint's output slipping | 134 N·m | 237 N·m | ×1.8 |
| The end wall's six screws slipping, pins not counted | 35 N·m | 143 N·m | ×4.1 |
| The end wall opening at one edge | 35 N·m | 309 N·m | ×8.8 |
| End wall bent at J4's pocket | 25 MPa | 275 MPa | ×11 |
| Both parts, stress simulation of the drawn shapes | 39 MPa | 275 MPa | ×7.0 |

**Verdict: pass.** The screws into the elbow joint are class 12.9, as on every joint
([`006`](006-upper-arm-shoulder-base.md)).

## Checked on the drawn parts in Fusion

- **They cut into no joint and no other part.** J4 has 2 mm of air under it in the pocket.
- **The elbow folds clear past its hard stop** (±158°, limit ±155°), with 1.5 mm between the
  forearm's face and the screw heads on the upper arm.

## Still to find out

- **Tolerances** for the pocket, the two pins and the hole the plug centres, on the shop drawing.
