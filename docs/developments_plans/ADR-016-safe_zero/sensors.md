# What a sensor can tell of the arm's place before a joint moves

Part of the study of a safe way to the zeros ([the study](README.md)). The arm should find its zeros with nobody there, and needs only a rough place for that: enough to know which way a joint may move. This page says which sensors on the arm itself give it, and ends with what each would change. Nothing here is drawn or built. Where a figure is assumed, it says so.

## In short

- **Shoulder and elbow are known today,** by gravity, from the motion sensors on the boards.
- **J1 is not.** It turns about an upright axis, so gravity is blind to it. **Magnets in a coded row round the base's top, read by four small sensors, tell it to ±5° before anything moves.** That is what I recommend for v3.
- **A magnetometer may tell which part of the circle the arm points into,** by sum to ±50° in 19 of 20 cases, with nobody to calibrate it. That sum hangs on how magnetic the joints' steel is, which nobody has measured, and a wrong reading does not show. Not taken, but the way out if the base's metal cannot take the magnets.
- **The wrist, J4 to J6,** is known roughly after two small moves if a motion sensor sits at the flange. It costs a small board and one wire more. Good to have.
- **Without any new part** a joint still knows its angle after its zero was set anew, by its raw count. That covers most cases, but not another joint or a new arm, and no real joint has shown it yet.
- **No sensor here sees what stands round the arm.** They say where the arm is against its own base, not whether a hand or a cup is in the way.

## When a joint's place is lost

| What happened | What the joint still knows by itself |
|---|---|
| Power off, or turned by hand without power | everything |
| Its zero set anew with the maker's program, or the joint set back | its raw count. Less the kept zero, that is the angle |
| A new control board | the same, as the arm's computer keeps the numbers too |
| A link slipped on its screws | the angle to under 1°, enough for a safe direction |
| **Another joint, or a new arm** | **nothing that can be proved.** Its zero was taken from its pin as it was built in, but nothing shows that the pin was in |

- **The second and third line rest on the maker's papers.** The control board keeps both numbers already, but only to notice that a zero was changed. To take the angle from them is a little firmware more, once a real joint has borne the papers out. The trial is on the bench list in [`todo.md`](../../todo.md).
- **One reading more is worth taking there:** the raw count of the three PHU14 with the output at the same place against the housing. If the three agree within some degrees, even another joint knows roughly where it stands, for nothing.
- **The sensors below are for the last line,** and a second witness for all the others.

## 1. J1 by coded magnets

- **Magnets stand still, sensors turn.** At the mark's 51.5 mm from the axis the base's top has metal all round, but for the zero pin's hole. The shoulder bracket reaches there with one ear only. Today it is the other way round, one magnet in the ear.
- **39 places, 9° apart,** each with its magnet's north up, its south up, or empty: 33 magnets of today's size. Four sensors in a row, also 9° apart, read four places at once, and no four in a row come twice over the 310° of travel.
- **By sum it reads at every angle,** also halfway between two magnets: any two angles more than 6° apart differ by 13 mT or more in at least one of the four sensors. The motor's own field is assumed at 2 mT. A sensor's own zero may be off by 12, so each is read once without a magnet before it is built in. With 11 or 12° between the places that margin is gone, so there cannot be many fewer magnets.
- **Nobody calibrates it.** The code is in the metal, the same on every arm.
- **It takes the place of J1's mark.** Any edge of any magnet serves for the fine zero, so J1 sweeps some degrees where it stands. Today it turns by up to 175° to reach its one mark.
- **With one sensor in place of four** the same row tells J1 after at most 36° of turning. That saves three small parts and gives up the point of it: J1 would move before it knows where it is.

## 2. J1 by a magnetometer

**The part.** ST's LIS2MDL, 2 x 2 mm, is the one ST's own people name beside our motion sensor. The LSM6DSV16X has none. It can read one over two pins of its own (its "sensor hub") and hands the reading on with its own. Its built-in sum of the direction does not use it, so our firmware would do the sum.

**Where.** One on the shoulder's board, which turns with J1, and one on the base's: with nobody there, only the difference between the two says how the arm stands on its base. The three T boards stay alike, so all three carry one.

**What it has to feel** is the level part of the Earth's field, about 20 µT; 15 to 40 by the place on Earth. Beside that, on our boards:

| | At the shoulder's board | At the base's board |
|---|---|---|
| The sensor's own zero, at most | 6 µT | 6 |
| J1's mark, a magnet of 5 x 3 mm | 8 to 16, 89 mm off; it turns with the board | 2 to 4, 143 mm off; it goes round with J1 |
| J2's mark | 4 to 7, 116 mm off in the rest pose | under 1 |
| The nearest motor's rotor (**assumed:** its magnets differ by 2 %) | 2 to 8 from J2, 76 mm off | 1 to 2 from J1, 114 mm off |
| 48 V while the arm waits, 0.5 A | 0.5 | 0.5 |
| 48 V while it moves, 10 A | 9 | 9 |
| The steel in the joints' gears, bearings and brakes, the fan's magnets | **not known** | **not known** |

The magnets are reckoned as dipoles from their size, the currents as two wires side by side. 5 µT across the field turn the reading by 14°, 10 µT by 30°, 20 µT by any angle.

**So does it tell which part of the circle?**

| Two boards, read with the drives off, nobody calibrates | Half the time within | 19 of 20 within |
|---|---|---|
| The marks' magnets taken off by the drawing; steel up to 5 µT, each board turned by some 10° by the room (**both assumed**) | 17° | 49° |
| The same, nothing taken off | 20° | 59° |
| For comparison: calibrated on its bench, the shoulder's board alone, the base not moved | 9° | 21° |

- **By that sum, yes:** the third of the circle that the arm points into.
- **I would not build on it.** One case in 20 is worse, and nothing shows which. And if the steel beside the board pulls with 20 µT and not 5, the reading is worth nothing.
- **The room pulls too:** in ordinary rooms heaters, screens and steel furniture turned the direction by up to 16° (Bachmann and others), and in a laboratory by up to 29° (de Vries and others, as a later paper quotes them). I read both in summaries, not in the papers. The base's board lies low over the bench and its steel. I found no measurement on an arm like ours.

**One trial, if the magnets fall through:** a LIS2MDL on a small bought board, 76 mm beside the axis of a bare joint with its power on. The joint goes through 3.6°, one turn of its rotor, in ten steps; then the brake opens and shuts. Then the joint is taken away. If the reading differs by more than 10 µT between any two of these, the compass is out. It takes some minutes.

## 3. The wrist: a motion sensor at the flange

**What is there today.** Each T board and the forearm board has a motion sensor, and so have the gripper and the hot tool. The touch probe has no board, so it has none. With no tool on, nothing sits beyond the forearm.

**The tools' own do not make it unneeded.** An arm that has lost a zero starts with its bare flange: it is switched on weak, and weak and stretched out it can just carry the hot tool, with nothing to spare. And the first tool it fetches is the probe.

**What it would tell:**

1. **At rest, by gravity, none of the three alone.** It only shows whether the three angles that the joints say fit together. That is a check, not yet a place.
2. **After two small moves, all three.** J5 turns by 5° and J4 by 5°, and the sensor feels about which axis it is being turned. The first gives J6, the second J5, and gravity against the forearm's board then gives J4. The flange moves by 10 to 15 mm.
3. **How well:** with each direction 1° beside the truth (assumed), J5 and J6 within 2° and J4 within 5° in 19 of 20 poses. J4 only while the forearm is not nearly upright.
4. **Not seen:** a whole turn too many at J4 or J6, which twists the wires. Only the stripe on the earth wire shows that.
5. **Not reached:** the fine zero. At the probe's holder J5 has to be within 0.6°.

**What it costs:**

- **A small board of its own at the flange,** beside the camera's on its mount: processor module, CAN part and motion sensor. It is the gripper's board without its 48 V supply, so smaller than that one's 48 x 26 mm.
- **One wire more through J4, J5 and J6.** It speaks on the tool's CAN line, whose two wires and zero end at the flange already. The forearm board makes an isolated 5 V for that line, which is there without a tool too, and its plug has a free pin for it. The plug behind J6 has none: it becomes one with 8 pins.
- **Two other ways, not taken:** from the camera's 5 V it needs no wire more, but the camera hangs on the control side and the tool's line on the power side, so the board would need an isolator and a supply of its own. A bare sensor read by the forearm board needs four wires more or six, and no board at the flange but a tiny one.
- **J6 is where the wires wear first** ([`electrics.md`](../../electrics.md)). One thin wire more is to be laid and reckoned there before it is promised.

## 4. Other ways, not taken

| Way | Why not |
|---|---|
| A ring encoder round J1, such as RLS's AksIM-2 | 0.03° where ±45° would do. Its gap to the ring has to stay within 0.05 to 0.35 mm all round, and it has a readhead with a cable of its own |
| One magnet on the tube that turns in J1's bore, one sensor for all three directions beside it (TI's TMAG5273) | the fewest parts, but it sits at the joint's back, where the joint's own two sensors are. No paper says what field they stand |
| Coded magnets at J4 to J6 | four wires more through J4 and J5, for joints that carry the arm nowhere far |
| Gravity, with the base leaning | the base is screwed down |

## 5. What each would change on the arm

**Needed, if the arm is to find J1 with nobody there:**

| Where | What changes |
|---|---|
| T board, all three alike | a new layout: a plug with 4 pins for the new sensors, on two of the module's four free pins |
| A new small board, about 35 x 10 mm | four magnetic sensors in a row and their converter, in the shoulder bracket's ear |
| Wires | one cable of four thin wires inside the shoulder, from that board to the T board. J1's sensor of today and its cable at the base go. Nothing through a joint |
| Base top, metal | 33 blind holes of 5.2 mm in its upper face, in place of the sensor's one |
| Shoulder bracket, metal | the ear some 35 mm wide where it has 13, with a seat for the small board |
| Skin | the base's and the shoulder's shells keep clear of the wider ear as it goes round |

**Good to have, for the wrist:**

| Where | What changes |
|---|---|
| A new small board at the flange | processor module, CAN part, motion sensor |
| Forearm board | a new layout: one track, from its isolated 5 V to the free pin of the tool's line |
| Wires | one thin wire more through J4, J5 and J6; the plug behind J6 with 8 pins, not 6; four short wires from the contact block to the new board |
| The camera's mount, printed | a seat for that board, and its cover |

**Not recommended, but free to add while the T board is laid out anew:** the magnetometer, one part of 2 x 2 mm on each T board. Two pins of the motion sensor that are tied to zero today go to it. No wire, no metal.

**No change on the arm:** the angle from the raw count, in firmware.

The holes, the ear and the shells are mechanical's to judge; nobody has looked at them yet. **What would turn the first list round:** the raw count holds on a real joint, and three joints of a kind show the same count at the same place. Then J1 needs no sensor.

## Read for this

- ST's papers on the [LSM6DSV16X](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf) and [how to use it](https://cdn.sparkfun.com/assets/0/a/c/c/9/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf) (section 7), the [LIS2MDL](https://cdn.sparkfun.com/assets/d/b/f/b/3/lis2mdl.pdf), and [ST's forum](https://community.st.com/t5/mems-sensors/what-is-the-best-magnetometer-to-pair-with-the-lsm6dsv16x/m-p/729430) on which magnetometer goes with it (a summary)
- RLS's sheet on the [AksIM-2](https://www.rls.si/media/wysiwyg/RLS/datasheet/MBD01_02.pdf), an older issue
- TI's sheet on the [TMAG5273](https://www.ti.com/document-viewer/lit/html/SLYS045B/GUID-200C58BF-3C20-4A1D-BFEB-9AFDCFE014C2) (a summary)
- Basarur and others, a [motor's stray field](https://isas.iar.kit.edu/pdf/FUSION20_Basarur.pdf): some 0.4 mT beside a small motor with four poles, and it changes with the rotor's angle
- Summaries only: Bachmann and others, [magnetic variations and orientation sensors](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_pascalfrancis_primary_17808899); de Vries and others, [magnetic distortion in motion labs](https://scilit.net/publications/ca79496c7bfdb5cb7c71466c89a6f665)
- Our own: the sum of the marks' field ([`marks.py`](../ADR-013-v2/marks.py)), the places of boards, magnets and wires from the drawn arm. The sums on the code, the compass and the wrist were made for this page and are not kept in the repo
