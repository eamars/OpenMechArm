# What a sensor can tell of the arm's place before a joint moves

Part of the study of a safe way to the zeros ([the study](README.md)). It answers which sensor could say where the arm points on its base, and what that takes in v3. Nothing here is drawn or built. Where a figure is assumed, it says so.

## In short

- **Only J1 is open.** Gravity tells where the shoulder and the elbow stand. J1 turns about an upright axis, so gravity is blind to it.
- **A magnetometer: no.** Inside this arm it gives ±30° at best, after it was calibrated at its place. On a new arm it gives nothing, and it does not notice when it is wrong.
- **First, and free: what J1 itself counts.** Its sensor is absolute. As long as it is the same joint, its raw count less the kept zero is its angle, whatever was done to its zero. The control board keeps both numbers already, but only to notice that a zero was changed. To take the angle from them is a little firmware more, once a real joint has borne the papers out.
- **What remains is a new arm, or another joint at J1.** A person stands beside it then, and says on the page which way it points, or the cameras do.
- **If the arm is to know it with nobody's word:** magnets in a coded row round the base's top, and four small sensors in the part that turns. That gives ±5° at any place before anything moves. It is the one sensor of this page worth new hardware.
- **No sensor here sees what stands round the arm.** Knowing J1 says where the arm's own base, stops and tool rack are, not whether a hand or a cup is in the way.

## When J1 is not known at all

| What happened | What the joint still knows |
|---|---|
| Power off, or turned by hand without power | everything |
| Its zero set anew with the maker's program, or the joint set back | its raw count. Less the kept zero, that is the angle |
| A new control board | the same, as the arm's computer keeps the numbers too |
| A link slipped on its screws | the angle to under 1°, enough for a safe direction |
| **Another joint, or a new arm** | **nothing that can be proved.** Its zero was taken from its pin as it was built in, but nothing shows that the pin was in |

The second and third line rest on the maker's papers. The trial is on the bench list in [`todo.md`](../../todo.md): raw count and angle read together at five places. **One reading more is worth taking there:** the raw count of the three PHU14 with the output at the same place against the housing. If the three agree within some degrees, even a new joint knows roughly where it stands, for nothing.

## 1. A magnetometer

**The part.** ST's LIS2MDL, 2 x 2 mm, is the one ST's own people name beside our motion sensor. The LSM6DSV16X can read it over two pins of its own (its "sensor hub") and hands the reading on with its own. Its built-in sum of the direction does not use it: that takes only its own two sensors, so our firmware would do the sum. Or it goes on the module's bus, with one of the four free pins to select it.

**Where.** One on the shoulder's board, which turns with J1. A second on the base's board only if the base itself may be turned in the room.

**What it has to feel:** the level part of the Earth's field, about 20 µT; 15 to 40 by the place on Earth. Beside that, on our boards:

| | At the shoulder's board | At the base's board |
|---|---|---|
| The sensor's own zero, at most | 6 µT | 6 |
| J1's mark, a magnet of 5 x 3 mm | 8 to 16, 89 mm off; it turns with the board, so it stays the same | 2 to 4, 143 mm off; it goes round with J1 |
| J2's mark | 4 to 7, 116 mm off in the rest pose; it moves with J2 | under 1 |
| The nearest motor's rotor (**assumed:** its magnets differ by 2 %) | 2 to 8 from J2, 76 mm off | 1 to 2 from J1, 114 mm off |
| 48 V while the arm waits, 0.5 A | 0.5 | 0.5 |
| 48 V while it moves, 10 A | 9 | 9 |
| The fan, the brakes, the steel in the joints' gears and bearings | not known; the fan's magnets stop another way round each time | not known |

The magnets are reckoned as dipoles from their size, the currents as two wires side by side. **5 µT across the field turn the reading by 14°, 10 µT by 30°, 20 µT by any angle.**

**The rotor is what cannot be calibrated away.** It turns once for every 3.6° of the joint, so its share points another way at nearly every stop.

**What others found.** In an ordinary room heaters, screens and steel furniture turned the direction by up to 16° (Bachmann and others), and in a laboratory by up to 29° (de Vries and others, as a later paper quotes them). I read both in summaries, not in the papers. I found no measurement on an arm like ours.

**So how rough is rough?**

- **Calibrated** by turning J1 through its travel once, on the bench where the arm stays: ±10 to ±30°, read with the drives off. That tells front from side.
- **Not calibrated:** nothing. The magnet of J1's mark alone is nearly as strong as the Earth. And turning J1 round is just what a new arm may not do yet.
- **Moved to another bench:** calibrated anew.

**The difference between the two boards** takes out which way the base looks, and what of the room is alike at both. It adds the errors of the second board, which lies low over the bench and its steel. If the base stays where it is, the shoulder's board alone, held against a kept reading, is the better of the two.

**One trial, only if the owner wants a compass after all:** a LIS2MDL on a small bought board, 76 mm beside the axis of a bare joint with its power on. The joint goes through 3.6° in ten steps, then the brake opens and shuts, then a fan runs beside it. If the reading moves by more than 5 µT, the compass is out. It takes some minutes.

## 2. Other ways to know J1

| Way | How well | Before J1 moves? | What it asks of boards and wires | Verdict |
|---|---|---|---|---|
| **J1's raw count less its kept zero** | 0.1° | yes | nothing | **first.** A little firmware, after the bench |
| **A person says it** on the page, beside a picture of the arm | a quarter turn, surely | yes | nothing | **for a new arm or another joint.** Software's |
| **Coded magnets, four sensors** | ±5° | yes | a small board, four wires, a plug on the shoulder's board. No wire through a joint | **the one to take** if nobody is to be asked |
| The same magnets, one sensor | exact, after at most 36° of turning; today up to 175° | no | one more input on the shoulder's board | the cheaper half of the row above; it still has to know a safe side |
| A ring encoder round J1, such as RLS's AksIM-2 | 0.03° | yes | a readhead with its own plug; its gap to the ring 0.05 to 0.35 mm all round | no: it mostly knows what the joint's own sensor knows |
| One magnet on the tube that turns in J1's bore, one sensor for all three directions beside it (TI's TMAG5273) | some degrees | yes | one part, four wires | no: it would sit at the joint's back, where its own two sensors are. No paper says what field they stand |
| Gravity, with the base leaning | some 10° at a lean of 5° | yes | nothing | no: the base is screwed down |

**The coded magnets, as far as they are thought out:**

- **Magnets stand still, sensors turn.** At the mark's 51.5 mm from the axis the base's top has metal all round, but for the zero pin's hole. The shoulder bracket reaches there with one ear only. Today it is the other way round, one magnet in the ear.
- **39 places, 9° apart,** each with its magnet's north up, its south up, or empty: 33 magnets of today's size. Four sensors in a row, also 9° apart, read four places at once, and no four in a row come twice over the 310° of travel.
- **By sum it reads at every angle,** also halfway between two magnets: any two angles more than 6° apart differ by 14 mT or more in at least one of the four sensors. The motor's own field is assumed at 2 mT. A sensor's own zero may be off by 12, so each is read once without a magnet before it is built in.
- **It takes the place of J1's mark.** Any edge of any magnet serves for the fine zero, so J1 sweeps some degrees where it stands and need not go to 20° first.
- **What it asks of the metal, mechanical's to judge:** 33 blind holes in the base top's upper face, and the ear some 35 mm wide where it has 13.

## 3. What each costs a board

| | On the board | Beside it |
|---|---|---|
| Magnetometer | **a new layout of the T board:** one part, two capacitors, two tracks. The two pins of the motion sensor that it needs are tied to zero today. No plug, no pin of the module. The three boards stay alike, so all three carry it | nothing |
| Coded magnets | **a new layout of the T board:** a plug with 4 pins, on two of the module's four free pins | a board of about 35 x 10 mm in the ear, with the four sensors and their converter, and a cable at the shoulder. J1's sensor of today and its cable go |
| One sensor at the same magnets | **a new layout:** one input more. All eight are used | one wire more in the shoulder's sensors' plug, which has a pin free |
| J1's raw count, a person's word | nothing | nothing |

## 4. The wrist, J4 to J6

The raw count serves them as it does J1, but for the whole turn that J4 or J6 may have made, which the stripe on the earth wire shows. Nothing else here helps: coded magnets would cost four wires through J4 and J5, and a compass would sit among three motors.

## For v3

1. **No magnetometer.**
2. **Nothing new for J1 if a person's word or the cameras may settle a new arm.** That is the recommendation, once the bench has shown the raw count.
3. **If not: the coded magnets,** with a new layout of the T board, a small board in the shoulder's ear, and the holes in the base's top.

**What would turn it round:** the raw count does not hold on a real joint. Then J1 is unknown after every reset, and the coded magnets are worth their price.

## Read for this

- ST's papers on the [LSM6DSV16X](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf) and [how to use it](https://cdn.sparkfun.com/assets/0/a/c/c/9/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf) (section 7), the [LIS2MDL](https://cdn.sparkfun.com/assets/d/b/f/b/3/lis2mdl.pdf), and [ST's forum](https://community.st.com/t5/mems-sensors/what-is-the-best-magnetometer-to-pair-with-the-lsm6dsv16x/m-p/729430) on which magnetometer goes with it (a summary)
- RLS's sheet on the [AksIM-2](https://www.rls.si/media/wysiwyg/RLS/datasheet/MBD01_02.pdf), an older issue
- TI's sheet on the [TMAG5273](https://www.ti.com/document-viewer/lit/html/SLYS045B/GUID-200C58BF-3C20-4A1D-BFEB-9AFDCFE014C2) (a summary)
- Basarur and others, a [motor's stray field](https://isas.iar.kit.edu/pdf/FUSION20_Basarur.pdf): some 0.4 mT beside a small motor with four poles, and it changes with the rotor's angle
- Summaries only: Bachmann and others, [magnetic variations and orientation sensors](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_pascalfrancis_primary_17808899); de Vries and others, [magnetic distortion in motion labs](https://scilit.net/publications/ca79496c7bfdb5cb7c71466c89a6f665)
- Our own: the sum of the marks' field ([`marks.py`](../ADR-013-v2/marks.py)), the places of boards, magnets and wires from the drawn arm
