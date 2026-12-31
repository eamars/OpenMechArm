# What a sensor can tell of the arm's place before a joint moves

- **Asked:** Which sensor on the arm could tell where the base joint, J1, stands before anything moves?
- **Came out:** Some 30 magnets in a coded row round the base's top, read by six small sensors: by sum to about 1°. Shoulder and elbow are known by gravity already. [The study](README.md) did not need it, as the arm goes upright first.
- **When:** 2026-12-30

Part of the study of a safe way to the zeros ([the study](README.md)). The arm should find its zeros with nobody there, and needs only a rough place for that: enough to know which way a joint may move. This page says which sensors on the arm itself give it, and ends with what each would change. Nothing here is drawn or built. Where a figure is assumed, it says so.

## In short

- **Shoulder and elbow are known today,** by gravity, from the motion sensors on the boards.
- **J1 is not.** It turns about an upright axis, so gravity is blind to it. **Magnets in a coded row round the base's top, read by six small sensors, tell it to about 1° before anything moves,** by sum. If J1 needs a sensor in v3, it is this one. First a real joint has to show that it stands the magnets' field.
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

- **Magnets stand still, sensors turn.** A row of magnets lies round the base's top, and a small board with six sensors goes round with the shoulder.
- **39 places, 9° apart,** each with its magnet's north up, its south up, or empty: some 30 magnets. The sensors stand in three pairs, the two of a pair half a place apart, the pairs 1½ places. So some of them always stand over a magnet.
- **Nobody calibrates it.** The code is in the ring, the same on every arm.

**There are two places for it** ([`metal.md`](metal.md)):

| | A printed ring on the base's shell, 76 mm from the axis | In the metal of the base's top, 51.5 mm |
|---|---|---|
| Magnets | 10 x 3 mm | 5 x 3, as those of the marks |
| What it takes away | nothing of the metal, nothing of J1's travel | one clamping more, and J1's limit goes from ±155° to about ±141° |
| Reads within, 19 of 20 times | 1° | 1° |
| More than 10° wrong | 3 in 10,000, and none of them where it counts itself sure | none in 15,000 |
| Not sure of itself | 3 in 1,000 | 2 in 1,000 |
| The fine zero | today's mark stays. J1 knows where it is, and goes there | any magnet's edge close by, in place of today's mark |

- **Half a millimetre does not matter.** The sum has each magnet of the printed ring 0.25 mm off its place, the whole ring 0.5 aside and the air 0.5 more or less; in metal 0.05, 0.1 and 0.2. In both, each sensor is 5 % off in gain and 3 mT in its zero, read once without a magnet, and the motor adds 2 mT (assumed).
- **Smaller magnets do not do on the ring:** with 5 x 3 one reading in 13 is more than 10° wrong, with 8 x 3 one in 110.
- **Four sensors a whole place apart, as this page had them first, do not do either.** They read well with the air as drawn. With a little more or less some angles look alike, and 7 readings in 1,000 are more than 10° wrong in metal, 12 on the ring.
- **The 8 mm of height on the ring are just enough:** 0.8 floor, 3 magnet, 2.1 air, 1.1 for a sensor in its flat case, 1.0 board. The board is some 48 mm long, bent along the circle, with nothing on its back.

**Open, and first to be tried: the joints' own sensors.** By sum the row puts up to 1.7 mT where J2's may sit and 0.6 where J1's may, on the printed ring; in metal 0.9 and 0.5. Today every magnet is kept so far off that they feel less than 0.2. No paper says what they stand. **The trial:** one magnet of 10 x 3 is moved about 25 to 40 mm from the back of a bare joint, its power on and its brake shut, and the angle it says is read. If that changes by more than 0.03°, the row is out. Some minutes.

### The same ring, half and half, with one sensor

North up on one half, south up on the other. One sensor then says at every angle which way J1 turns to its middle, except within 5° of it, and never how far.

- **It saves sensors, not magnets:** 36 of 10 x 3. Further apart than 9° the field falls to nothing between two of them, and with 8 x 3 it falls to 17 mT, where a sensor's own zero may be off by 12.
- **On the T board it needs one input, and the free pin does not give it.** Pin 10 of the sensors' plug leads nowhere on the board, and all eight inputs of the converter are taken. So it is a new layout too. **Without one,** it can take the place of the shoulder's second temperature sensor, whose input it is able to drive; the shoulder bracket's warmth is then no longer measured.
- **Its field does not cancel:** up to 2.2 mT at J2's own sensors and 1.1 at J1's. The same trial decides.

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

**The tools' own do not make it unneeded.** An arm that has lost a zero is to start with its bare flange ([`safety.md`](../../safety.md)), and the first tool it fetches is the probe.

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
| T board, all three alike | a new layout: two of the module's four free pins go to the shell's plug, which has five pins free. No plug more |
| A new small board, about 48 x 12 mm | six magnetic sensors and their converter, on the inside of the shoulder's shell |
| Wires | four thin wires in the shell, to the plug that its lights and its fan have already. Nothing through a joint |
| Skin: a printed ring on the base's shell | some 30 magnets of 10 x 3. It comes off with the shell, in its pieces, and stands out by some 6 mm at the flat sides, as a collar one sees |
| Metal | none |

**The same in metal, not recommended:** some 30 blind holes of 5.2 mm in the base top's upper face, for one clamping more; the shoulder bracket's ear some 35 mm wide where it has 12, which takes 14° of J1's travel each way; the base's shell open 4 mm wider; the small board in the ear, with a cable of its own to the T board. J1's sensor of today and its cable go.

**Good to have, for the wrist:**

| Where | What changes |
|---|---|
| A new small board at the flange | processor module, CAN part, motion sensor |
| Forearm board | a new layout: one track, from its isolated 5 V to the free pin of the tool's line |
| Wires | one thin wire more through J4, J5 and J6; the plug behind J6 with 8 pins, not 6; four short wires from the contact block to the new board |
| The camera's mount, printed | a seat for that board, and its cover |

**Not recommended, but free to add while the T board is laid out anew:** the magnetometer, one part of 2 x 2 mm on each T board. It would not do beside the ring, whose magnets are far stronger than the Earth. Two pins of the motion sensor that are tied to zero today go to it. No wire, no metal.

**No change on the arm:** the angle from the raw count, in firmware.

What the metal and the shells have room for is mechanical's finding, in [`metal.md`](metal.md). **What would turn the first list round:** the raw count holds on a real joint, and three joints of a kind show the same count at the same place. Then J1 needs no sensor.

## Read for this

- ST's papers on the [LSM6DSV16X](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf) and [how to use it](https://cdn.sparkfun.com/assets/0/a/c/c/9/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf) (section 7), the [LIS2MDL](https://cdn.sparkfun.com/assets/d/b/f/b/3/lis2mdl.pdf), and [ST's forum](https://community.st.com/t5/mems-sensors/what-is-the-best-magnetometer-to-pair-with-the-lsm6dsv16x/m-p/729430) on which magnetometer goes with it (a summary)
- RLS's sheet on the [AksIM-2](https://www.rls.si/media/wysiwyg/RLS/datasheet/MBD01_02.pdf), an older issue
- TI's sheet on the [TMAG5273](https://www.ti.com/document-viewer/lit/html/SLYS045B/GUID-200C58BF-3C20-4A1D-BFEB-9AFDCFE014C2) (a summary)
- Basarur and others, a [motor's stray field](https://isas.iar.kit.edu/pdf/FUSION20_Basarur.pdf): some 0.4 mT beside a small motor with four poles, and it changes with the rotor's angle
- Summaries only: Bachmann and others, [magnetic variations and orientation sensors](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_pascalfrancis_primary_17808899); de Vries and others, [magnetic distortion in motion labs](https://scilit.net/publications/ca79496c7bfdb5cb7c71466c89a6f665)
- Our own: the sum of the marks' field ([`marks.py`](../ADR-013-v2/marks.py)), the places of boards, magnets and wires from the drawn arm. The sums on the code, the compass and the wrist were made for this page and are not kept in the repo
