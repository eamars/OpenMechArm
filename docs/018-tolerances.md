# 018: Tolerances added up: does it go together, and where is the tool

- **Status:** closed, 2026-12-23. The owner took the two changes to the metal of section 7. They are **not drawn yet**: that waits for the
  arm's look ([`009`](009-next-steps.md) step 9).
- **Asked by the owner:** the tolerances of the machined parts and of the bought parts added up, for putting the arm
  together and for its work. And: the metal stays as machined, with no blasting and no anodising, to keep the risk from
  tolerances small.
- **Closed when** the owner has taken or dropped the proposals of section 7, and the list of section 3 is in the notes for
  the shop drawings ([`012`](012-dfm-review.md) §5).
- Sums: `python arm/tolerance.py` (seconds).

## 1. The answers

| Question | Answer |
|---|---|
| Does it go together if the drawing asks for nothing? | **No.** A shop's general class lets a hole be 0.3 mm off its place. A screw into a joint has 0.2 mm of room round it, the wrist's M2.5 only 0.1 |
| What must the drawing ask? | **Seven kinds of thing, on about a tenth of the features** (section 3). Everything else can stay in the general class, which is what keeps the risk and the price down |
| Where is the tool, on an arm made that way? | About 1.1 mm from where the controller thinks it is, 1.7 mm on the worst arm in twenty. Over a 60 mm print 0.09 mm is left, over the whole plate 0.4 mm |
| Do tighter drawings cure that? | **Only partly.** After our own bars' lengths, the largest share is the joint maker's tolerance on how far each output stands out, 0.3 to 0.5 mm, which no drawing of ours can change |
| What does cure it? | **Measuring the finished arm once.** Every error from machining is fixed for good, so once found it is gone. What is left is what moves: play in the pins after taking a part off, warmth ([`017`](017-heat.md)), give and lost motion ([`014`](014-printing-loads-and-accuracy.md)) |
| Is leaving the metal bare right? | **Yes, for the fits.** An anodised layer is as thick as most of a fit's tolerance. It costs 9 degrees of warmth |

## 2. Does it go together

**A screw goes in when its hole and the thread below are off by less than the room round the screw.**

| Screws into a joint | Room round the screw | Our hole may be off by | The general class allows | |
|---|---|---|---|---|
| A big joint's ring, 12 × M3 on Ø84 | 0.20 mm | 0.15 mm | 0.30 mm | binds |
| A big joint's output, 16 × M3 on Ø62 | 0.20 | 0.15 | 0.30 | binds |
| The elbow joint's ring and output, M3 on Ø74 and Ø54 | 0.20 | 0.15 | 0.30 | binds |
| **A wrist joint's ring, 12 × M2.5 on Ø47** | **0.10** | **0.05** | 0.30 | binds |
| A wrist joint's output, M3 on Ø27 | 0.20 | 0.15 | 0.20 | binds |

- The joint's own threads are taken as within 0.05 mm of their place. EYOU's drawings do not say.
- **A shop usually does much better than its general class** when one clamping cuts the whole pattern. But the class is
  all it promises. So each pattern's place goes onto the drawing.
- **The wrist's M2.5 are the tight ones:** 36 holes that must each be within 0.05 mm. Opened from 2.7 to 2.9 mm, the usual
  size for M2.5, they may be off by 0.15 like the rest. That is proposal 1.

**The fits that centre a joint** are sliding fits and go together by their classes:

| Fit | Joint's side | Our side | Play |
|---|---|---|---|
| A big joint's ring in its pocket, Ø90 and Ø80 | h7: up to 0.035 under at Ø90, 0.030 at Ø80 | H7: as much over | 0 to 0.07 mm at Ø90, 0 to 0.06 at Ø80 |
| The base joint's output in the shoulder bracket's rim, Ø70 | h7 | H7 | 0 to 0.06 |
| A wrist joint's ring in its pocket, Ø52 | h7 | H7; J6's is H9 | 0 to 0.06; J6 to 0.10 |
| **A wrist joint's two Ø2 pins in our two holes** | up to 0.02 under | **both drawn Ø2.0** | 0 to 0.03 each |

- **The two pins are the one place that can refuse.** Two tight pins in two tight holes go in only if the holes are as far
  apart as the pins, within their play. The usual cure: one hole round, the other a short slot along the line through
  both. The shoulder's key already does it that way. That is proposal 2.

## 3. What the drawing must ask, and what it can leave

| Ask | Where | How tight | Why |
|---|---|---|---|
| The place of every screw pattern and pin hole, measured from the seat it belongs to | every joint seat, the forearm's end wall, the key | within Ø0.2 of true; Ø0.1 for the wrist's M2.5 as drawn today | screws and pins go in |
| The fit of each pocket and rim that centres a joint | six pockets, one rim | H7; H9 for J6's | the joint centres and still slides in |
| Flatness of each face an output sits on | six faces | 0.01 mm big joints, 0.03 wrist, as the maker asks ([`012`](012-dfm-review.md) §4) | the output bearing is loaded evenly |
| **A part's two seats square or parallel to each other** | every part that sits on one joint and holds the next | within 0.05 mm over the seat | the axes point where the sums think. Flatness alone does not give this, and the general class allows 0.4 mm |
| Reamed holes for pins | zero pins, stop pins, wall pins, the wrist's pin holes | H7 | a pin finds the same place each time |
| The four posts one length | as a set | within 0.02 of each other | the base joint stands upright |
| No burr on a seat; edges broken | all | as 012 §5 | |

**Left in the general class:** outlines, pockets for weight, wire slots, covers' threads, the bars' lengths, the place of
one joint's seat from the next. None of them decides whether the arm goes together, and measuring the arm once takes
their effect out.

## 4. Where the tool is

Many arms were "made" in the sum, each with every seat a little off within its tolerance. Each was sent to the same
places over the plate.

![What machining tolerances do to the tool](018/tool-error.png)

| What the drawing asks | Tool off its place | Left over a 60 mm print | Left over the 250 mm plate |
|---|---|---|---|
| Nothing: the general class | 4.2 mm (7.1) | 0.31 mm (0.59) | 1.5 mm (2.9) |
| **The list of section 3** | **1.1 mm (1.7)** | **0.09 mm (0.16)** | **0.41 mm (0.76)** |
| The same, and both bars' lengths within 0.1 mm | 0.71 mm (1.2) | 0.06 mm (0.11) | 0.26 mm (0.48) |
| The list without its line on square seats | 1.9 mm (3.5) | 0.20 mm (0.38) | 0.94 mm (1.8) |

The usual arm, and in brackets the worst in twenty. "Left over" is what remains once the plate has been probed with the
nozzle, so that a shift or a tilt of the whole print does not count.

**Which kind of error gives how much,** for the list of section 3:

| Kind | Tool off its place | Over a 60 mm print |
|---|---|---|
| Where the axes stand: the bars' lengths, in the general class | 0.80 mm | 0.064 mm |
| **How far each output stands out: the joint maker's 0.3 to 0.5 mm, and 0.1 of ours** | **0.53** | **0.047** |
| The zeros, from the play of the zero pins | 0.25 | 0.013 |
| How square each part's two seats are to each other, within 0.05 mm | 0.19 | 0.021 |
| How the part on an output leans, from its face's flatness | 0.12 | 0.011 |

- **A 60 mm boat comes out up to 0.1 mm wrong in shape on an arm that was never measured.** That is as much as everything
  that moves during the print (0.09 mm, 014).
- **The line on square seats is worth the most of the seven:** without it the figures double.
- **Paying for tighter bars buys a third.** The joint maker's share stays whatever we ask.
- **So the arm is measured once after it is built,** and the controller keeps the lengths, offsets and zeros it found.
  How that measuring is done is not designed yet: it needs the tool's place known to about 0.02 mm at some tens of poses.

## 5. Small gaps that tolerances can close

| Gap | Drawn | What eats it | At worst | |
|---|---|---|---|---|
| The shoulder bracket turning over the base's top | 1.0 mm | the maker's ± 0.3 on the output's height; our pocket and rim, ± 0.1 each | 0.5 mm | stays open |
| The forearm passing the upper arm | 1.5 to 3.5 | the maker's ± 0.3, ours ± 0.2 | 1.0 | stays open |
| The last wrist joint's turning part in its seat | 0.2 | the H9 seat, off centre by up to 0.05 | 0.15 | stays open (012) |
| Metal between the Ø2.7 holes and a wrist joint's bore | 0.95 | the holes' place, within 0.05 | 0.9 | holes drilled first (012) |
| Metal behind the M3 in the shoulder bracket's rear edge | 1.0 | ± 0.1 | 0.9 | a cutting tap (009) |
| **Our board at the shoulder, to its cover** | **0.5** | a printed cover ± 0.3, the board ± 0.2, its standoffs ± 0.1 | **touches** | open to 1.5 mm when the covers are redrawn |
| Our board at the elbow, to the cover's screw boss | 1.0 | the same | 0.4 | the same |
| The supply board, to the rear panel's foot | 1.4 | the same | 0.8 | stays open |

The two that can touch are between a printed part and a board, and both can still move. Nothing in the metal closes.

## 6. Bare metal

- **Why it is right for the fits:** an anodised layer is 5 to 25 thousandths of a millimetre thick, and a third to a half
  of it grows outward *(usual figures)*. The whole tolerance of a Ø90 H7 pocket is 35 thousandths. Blasting rounds every edge
  and cannot keep a face flat to 0.01 mm. Either would need every seat masked.
- **What it costs:**
  - **Warmth:** bare aluminium hardly radiates. The shoulder joint runs 9 degrees warmer than with black anodising (017).
  - **Marks:** bare aluminium takes fingerprints and dulls over the years. It does not rust.
  - **Looks:** the metal is bright, where the first design had it dark under light covers ([`008`](008-redraw-and-covers.md)).
- **What it gives besides:** no seat or earth spot has to be kept free of a coating. The earth wire, its lugs and the
  toothed washers stay ([`010`](010-electrical-and-tool-interface.md)): bare aluminium grows a thin skin of its own that a
  flat face does not reliably break.

## 7. What this study proposes

| # | Proposal | Touches | Why |
|---|---|---|---|
| 1 | The wrist joints' M2.5 clearance holes from 2.7 to 2.9 mm | 36 holes in the end wall and the two wrist brackets. The head's pressure on the aluminium goes from 242 to 265 MPa. 386 are allowed in our sums, and 360 for the sister alloy 6082-T6 in a [published table](https://patriotbolt.com/technical/bolted-joint-calculator/); the wall to the bore from 0.95 to 0.85 mm | the tightest ask on the drawings becomes three times looser |
| 2 | One of each wrist joint's two pin holes becomes a short slot | three parts, one hole each | two pins always go in |
| 3 | The list of section 3 goes into the notes for the shop drawings. Its line on square seats is new: 012 asks for flat seats only | [`012`](012-dfm-review.md) §5 | the drawing asks for what matters and nothing else |
| 4 | The boards at the shoulder and elbow get 1.5 mm to their covers | printed covers, when next redrawn | a printed part's tolerance |
| 5 | The finished arm is measured once; how is to be designed | a new step in [`009`](009-next-steps.md) | it removes every fixed error, ours and the joint maker's |

**The owner took proposals 1 and 2 on 2026-12-23.** They are drawn once the arm's look is settled ([`019`](019-looks.md)), so that the metal is
opened once. Until then the drawn parts have the old holes. Proposals 1, 2, 4 and 5 are carried by [`009`](009-next-steps.md) step 9, and 3 is in 012 §5.

## 8. What this rests on

| Taken as given | From |
|---|---|
| The general class: ± 0.1 to 6 mm, ± 0.2 to 30, ± 0.3 to 120, ± 0.5 to 400; flatness 0.2 over 30 to 100 mm; square within 0.4 up to 100 mm | ISO 2768-mK, checked by the reviewer against a published table. Its second part, the K, was withdrawn in 2021 for ISO 22081, though shops still quote it. A shop may hold another class: ask it |
| Fits | ISO 286 |
| The joints' diameters h7, lengths ± 0.3 and ± 0.5, pins Ø2 with up to 0.02 under | EYOU's drawings, as transcribed in `Hardware/` |
| The joints' threads within 0.05 mm of their place | **assumed** |
| A printed part within ± 0.3 mm | **assumed,** usual for this kind of printer |
| Errors spread evenly inside their tolerance, each on its own | the usual way to add tolerances up |

Not in it: how square and how true EYOU's own outputs run, which it does not publish, and the encoders' own error
(question 4 to EYOU).
