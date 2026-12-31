# How far does the shoulder (J2) have to turn?

- **Asked:** How far does the shoulder, J2, have to turn?
- **Came out:** From -110° to +3°, as drawn. No job leans further back than -98°, and what lies behind is reached by turning the base. More would help only with level fingers at work nearer than 375 mm and higher than 300 mm.
- **When:** 2026-12-31
- **Subject:** Joints and stops

*Studied on 2026-12-31 for the owner's question: "What's the use case for J2 to turn over 113 deg? I guess you can also turn J1 to work on backwards, but what is the cost for doing so?" The master coordinator counted the table in front again with a script of their own (section 2) and put PAROL6's travel right by its maker's manual. The rest is as the study found it. The owner took the travel as drawn on the same day, with the arm's [requirements](../../../requirements.md).*

**J2 turns from -110° to +3°, because its zero pin goes in at 0°, no job leans further back than -98°, and with the work 330 mm or more from the base's axis -110° is enough for what people do with such arms on a table. Leave it as it is. What lies behind, J1 reaches just as fast by turning round, but for 50° that hold the arm's own electronics.**

**What would change that:** work nearer than 375 mm with the gripper level and more than 300 mm over the bench, such as a shelf or a second arm close by. The stops can be drawn for about -119°, which brings that to 340 mm, but only before the metal is ordered.

**(C)** counted in the project's simulator, **(R)** reckoned, **(A)** assumed, **(M)** from a maker or a public data set. J2: 0° is level to the front, -90° upright, -180° level over the back. Distances run from the base's axis to the fingertips of the gripper.

![Where the fingertips get today and what more travel would add](reach.png)

## 1. Who would need more?

| Use | What today's limits do to it | Who does it | For this arm |
|---|---|---|---|
| Below the bench's top, over its edge | +30° instead of +3° gets 4 mm deeper (C) | no job here | no, the edges are 380 mm away or more |
| Over its own back | straight behind, 39 to 49 % is left of what -180° reaches (C) | makers, for [crowded cells and hanging robots](https://www.fanucamerica.com/products/robot/lr-mate-200id) (M) | no, J1 turns round |
| Close to the base, fingers down | nothing missing from 150 mm out (C) | the tool holders | covered |
| Close to the base, fingers leaning or level | leaning 45°: missing nearer than 312 mm; level: nearer than 375 mm, if also higher than 300 (C) | recorded demonstrations | only if the work stands too near |
| Straight up | nothing, that is -90° | | covered |
| A second posture, round an obstacle or away from a bad pose | 39 % of the places have one, 78 % with -180° (C) | no job: the motion engine keeps one posture | nice to have |
| Folding small | nothing: 208 mm round the axis, 526 high, J2 at -70° (C) | | covered, the elbow does it |
| On a wall | not the hurdle: J1 may push 22 N·m; stretched out, the arm's weight asks 35, with 2 kg 50 (R) | makers | no |
| Two arms side by side | little: each works in front of itself | the ALOHA set-up: base joint within -37 to +27° for 98 % of the time (M) | none planned |
| **Recording demonstrations** | **the one real case** | below | likely |

**Other arms lean back further (M).** That shows habit, not need.

| Arm | J2 in all | Past upright |
|---|---|---|
| **This arm** | **113°** | **20°** |
| [AR4](https://raw.githubusercontent.com/ycheng517/ar4_ros_driver/main/annin_ar4_description/config/mk3.yaml) | 132° | 42° |
| [PAROL6](https://docs.source-robotics.com/PAROL-docs/latest/03-technical-data/joint-limits/) | 113° | 56° |
| [Meca500](https://www.mecademic.com/en/meca500-robot-arm) | 160° | 70°, if its 0 is upright (A) |
| [ViperX 300 S](https://docs.trossenrobotics.com/interbotix_xsarms_docs/specifications/vx300s.html), used in ALOHA | 202° | 101° |
| EYOU EC05 (sheet in this repo) | 240° | 120° |

**Do demonstrations need it?** 4,960 arm poses were taken from [14 public ALOHA data sets](https://huggingface.co/datasets/lerobot/aloha_static_cups_open): cups, tape, batteries, coffee, a towel. That shoulder leans back more than 20° past upright for 34 % of the time (M). Can this arm hold its fingertips in the same places (C)?

| This arm stands | Can hold at all | Of these, within -110° |
|---|---|---|
| where the ViperX stood | 73 % | 94.6 % |
| 50 mm further back | 83 % | 99.1 % |
| **100 mm further back** | **96 %** | **100 %** |

So the work belongs 330 mm or more from the axis. In [DROID](https://huggingface.co/datasets/lerobot/droid_1.0.1), a very large set, the base joint mostly stays within 20° of straight ahead (M).

## 2. What is lost

% kept of what J2 from -180° to +30° reaches, fingers **down / level / up** (C):

| | -110° (today) | -125° | -140° | -160° | -180° | -110°, front +15° or +30° |
|---|---|---|---|---|---|---|
| Straight ahead, within 25° | 96 / 84 / 93 | 100 / 91 / 93 | 100 / 95 / 93 | 100 / 99 / 93 | 100 / 100 / 93 | 96 / 85 / 100 |
| Front, within 45° | 98 / 91 / 92 | 100 / 95 / 92 | 100 / 97 / 92 | 100 / 99 / 92 | 100 / 100 / 92 | 98 / 91 / 100 |
| Sides | 100 / 99 / 92 | 100 / 99 / 92 | 100 / 99 / 92 | 100 / 100 / 92 | 100 / 100 / 92 | 100 / 100 / 100 |
| Behind, over 135° | 66 / 69 / 69 | 79 / 77 / 80 | 90 / 85 / 87 | 99 / 96 / 94 | 100 / 100 / 96 | 66 / 70 / 73 |

By distance and height, today, in brackets with -125° (C):

| | Front: down / level / up | Behind: down / level / up |
|---|---|---|
| Under 250 mm out | 90 (99) / 47 (56) / 90 (90) | 99 (100) / 97 (97) / 94 (94) |
| 250 to 500 | 100 / 88 (97) / 92 (92) | 59 (77) / 90 (94) / 60 (78) |
| Over 500 | 100 / 99 / 95 | 43 (43) / 52 (64) / 51 (51) |
| Under 200 high | 99 (100) / 99 / - | 60 (73) / 45 (46) / - |
| 200 to 500 | 95 (100) / 92 (95) / 90 | 80 (93) / 69 (80) / 45 (45) |
| Over 500 | - / 82 (92) / 92 | - / 92 (98) / 71 (81) |

Everything: [`by-region.txt`](by-region.txt).

- **On the table in front** (200 to 600 mm out, 300 to each side, up to 400 high, fingers from down to level) 98.8 % of the poses in reach are kept today, 99.5 with -125°, 99.7 with -180° (C). That counts fingers that point any way round. **If they point away from the base,** as they mostly do when the arm reaches for something, 96 % are kept, and 99 with -125°. All that is missing lies nearer than 375 mm for level fingers; from there on nothing is (second count, 12,000 places).
- **The front limit** costs level fingers 1 %, fingers that point up 7 to 8 %.
- **A second posture:** 39, 51, 61, 72, 78 % of the places at -110, -125, -140, -160, -180° (C). On the bench in front, fingers down: 12 % today, 45 with -180°.
- **The jobs** use J2 from -97.5 to -19.6°, in 28 motions and test paths; the furthest back is pouring into the hopper (C).

## 3. Turning J1 instead

- **Seconds: nothing.** From front to behind J1 takes 3.4 s flat out, 4.6 at the pace of the tool change. Going over the top would take 3.3 to 3.9, as the elbow has to swing across (R). Between places in front and at the sides more J2 saves nothing; all round 0.1 s of 2.5 on average, over half a second in one move of nine (R).
- **Room:** 311 mm round the axis with the arm at rest. Only the touch probe's holder is in the way; 30 mm higher the gripper clears it (C).
- **The 50° behind** that J1 never faces hold the arm's own control board, computer and wires. Nothing is lost.
- **Wires:** half a turn and back about 27,000 times (R, good to a factor of ten).
- **A motion that must not stop** has 310° to run in. To cross the 50° behind, the arm must work over its back all the way, within 290 mm of the axis (C, fingers down, 100 mm up), or J1 unwinds with the tool lifted: 6 to 9 s (R). No job does that.

## 4. What more travel would cost

Only the two stops limit J2: skin, base and wires leave room back to -180° (C).

| Way | Rear limit | What changes, and the work | In a runaway | CNY |
|---|---|---|---|---|
| **Leave it** | -110° | nothing | bearing at 50 %, gear at 87 % of what they take (ADR-005) | 0 |
| Same pair of stops, keys 16 mm wide, not 24 | -119° (R) | upper arm and bracket drawn again, and all that is made from them | same rings, same push | 0 to 50 (A) |
| One stop further out | -180° | wings 124 mm out on the upper arm, a wider blank, new skin | bearing at 79 to 90 % (ADR-005); wings pinch | 200 to 500 (A) |
| Software only, like the EC05 | -180° | keys and rings go; limits and safety sums anew | no metal in the way: 99 % of the poses meet nothing before today's stop (C), then the arm comes down behind its base | 50 less (A) |

**More travel is also weak.** Behind upright the drive may push 33 N·m. With 2 kg, fingers down, -180° then reaches 47 % of the places straight behind, against 39 today (C).

## 5. The requirement

**As at the top: J2 turns from -110° to +3°. Leave it.** If the upper arm is drawn again before the order for another reason, take the 16 mm keys along: 9° more for next to nothing, but not worth a change of their own.

## Not sure of

- The count takes poses, not the ways between them.
- The 16 mm keys are a hand sum, not run through the project's stop sums.
- The ALOHA poses take its table as level with the arm's base.
- Where the AR4 has its zero is a reading of its files.
- A leader arm copied joint by joint would bring habits of its own.
- Costs are a guess; no shop was asked.
