# ADR-019: the arm led by hand

**Status:** open. A first version is built in the simulator (owner, 2026-12-31), after the program that measures the arm. Studied on 2026-12-31 by one researcher; the master coordinator read it and checked the figures it rests on against EYOU's manual. Nothing in the design is changed by it, and the metal can be ordered without it.

**What closes it:** the first joint on the bench shows whether it turns evenly enough ("What the first joint has to show"). If it does, the version from the simulator goes onto the arm; if not, it is dropped.

**What started it (owner, 2026-12-31):** "Previous the agent mentioned due to the gear reduction ratio I might not be able to hand change the pose of the arm. However I think with software enabled especially the force feedback, the controller can provide torque based on the real time force feedback. Not sure if the motor supports that. If possible then I think this is a good improvement from the controller side to make the arm even more self contained."

The question: can a person take the arm at the tool and push it to a new pose, with the six joints that are ordered and only software added? How hard do they have to push, and does the metal have to be ready for it? All of it is reckoned or simulated; nothing is measured on an EYOU joint.

**In short**

- **Yes, it is worth building, as software alone.** Pushed slowly, a joint starts at about 11 N at the tool, the weight of 1.1 kg. Led at 100 mm/s it takes 16 to 28 N. That is right for showing the arm a pose now and then. It is not light, and straight out or in it takes about twice as much.
- **Without such software the earlier word stands:** with only its weight carried, one joint takes 30 to 90 N.
- **Nothing in the metal, no wire through a joint, no sensor.** The hold-to-run grip that is planned for first runs is enough for a first version.
- **One figure decides it, and nobody gives it: how evenly EYOU's gears turn.** The first joint on the bench shows it.

![What moves the joints, and the shoulder led by a hand](push.png)

## How hard a hand has to push

N at the hand, which holds the gripper's body. First with the weight carried and nothing done about friction, which asks a third more to break loose from rest; then with the law below, as it starts. One joint alone, the push square to its lever. J6 is only twisted, with 4.4 / 1.6 N·m.

| Hand, mm from the base's axis | J1 | J2 | J3 | J4 | J5 |
|---|---|---|---|---|---|
| 250 | 92 / 20 | 92 / 20 | 38 / 9 | 36 / 13 | 29 / 11 |
| 450 | 51 / 11 | 51 / 11 | 42 / 10 | 30 / 11 | 29 / 11 |
| 650, tool level | 35 / 8 | 35 / 8 | 35 / 8 | 85 / 32 | 29 / 11 |

A push straight on, several joints together. The middle of 56 working poses; in brackets what nine of ten stay under:

| | Weight carried only | 60 % of the friction carried too, as torque | With the law, starting | With the law, at 100 mm/s |
|---|---|---|---|---|
| Sideways | 41 (66) | 16 (26) | 11 (15) | 16 (26) |
| Up or down | 50 (87) | 20 (35) | 11 (19) | 16 (34) |
| Out or in | 89 (146) | 36 (58) | 24 (32) | 40 (66) |

- **What is easy:** a push with one arm, sitting, should stay under some 20 to 25 N in most directions, by EN 1005-3 [1].
- **Out and in is the heavy way.** The hand is then about level with the shoulder's axis, so the shoulder feels nothing of the push and stays behind. If the law is reckoned for the tool as a whole, what the other joints feel moves the shoulder too, and such a push is first felt at 14 N. That form is not simulated.

## What feels the hand

The gear's friction sits on the motor's side, so the motor feels mostly friction. Behind it the gear is a stiff spring, and the two encoders sit at its two ends: 10 N at the hand wind it up by 16 to 21 of their steps. The smallest push that each can tell, J2 / J5, 450 mm out:

| | At rest | Moving |
|---|---|---|
| Motor's current, 0x6077 | 50 / 30 N. With nobody pushing, J2's motor may stand anywhere from 5 to 52 N·m, by what came before | 17 / 10 N; 8 / 4 once friction is known to 15 % |
| **The two encoders' difference, 0x2776** | **2 to 4 N** | **5 to 9 N,** the gear's own unevenness; less once that is learnt |
| Motion sensors on our boards | nothing under 25 N: 10 N lean the upper arm by 0.2 thousandths of a radian | only a knock |

**Over CAN:** the drive forms the difference itself and may send it in every cycle, 4 bytes. All four telegrams that a joint may send are in use, so one makes room. A line with three joints is 46 % busy today and may be 60. With it every 2 ms it is 60 %, every 4 ms 53 %. Readings that are 2 ms older change nothing in the model, so every 4 ms should do.

## How the joint gives way

It stays in the position mode that we use anyway. Every 2 ms the controller reckons for each joint:

1. **Felt:** the arm's weight by sum, less the torque in the gear, which is the encoders' difference times the gear's stiffness. What this came to at rest, before anybody pushed, is taken off.
2. **Speed:** what is felt above a small threshold, divided by a drag. Never more than 0.15 m/s at the tool.
3. **Target:** the last one, and this speed for 2 ms.

What is felt is smoothed first, over 0.12 to 0.16 s. At the big joints a small part goes into the speed unsmoothed; without it the stretched arm with 2 kg swings. The drive needs the settings that [the shoulder's page](../ADR-006-shoulder_motor/under-load/README.md) asks for: position from the output's encoder, gain 20 a second, speed feed forward.

**Why not torque mode:** there friction has to be given as a figure, and we know it to a third. So 60 % can be given at the most. The 20 N for up or down are 37 if friction is a third higher than thought, and 3 if it is a third lower: then the arm all but runs off by itself. In position mode the drive's own speed loop overcomes friction 8,000 times a second, whatever its size. A torque loop of our own would swing: CAN is too slow for a spring as stiff as the gear.

**How it does.** One joint, simulated by the model of that same page, with a hand of 1 kg on it:

| | J2 | J5 |
|---|---|---|
| Starts at, pushed slowly | 12 N | 11 N |
| At 20 N the tool goes | 110 mm/s | 150, the limit |
| Let go, it runs on / stands after | 6 mm / 0.1 s | 8 mm / 0.1 s |
| Led 150 mm in 2.5 s, at the most | 22 N | 16 N |
| with friction a third lower / higher | 22 / 22 | 16 / 16 |
| with a tool 0.3 kg heavier than thought | 22 | 17 |
| from the worst place on the gear | 28 | 27 |
| Nobody pushes for 30 s, tool 0.3 or 1 kg heavier than thought | stands | stands |

- **It stays calm** with the drive's speed loop at 15 to 40 Hz, readings 6 ms old, a gear 20 % softer than thought, and from the folded arm to the stretched one with 2 kg.
- **It swings in two cases:** J5 with 2 kg in the gripper and a heavy hand on it, and either joint when something hard holds the tool. So it is led in the open, not pressed onto the bench.

## What it asks of the hardware

**Before the metal is ordered: nothing.**

- **First version:** the hold-to-run grip in one hand, the tool in the other. That is what [the safety page](../../safety.md) asks of whoever commands the arm.
- **A button on the arm, later:** it sits on the tool, in its printed body, with two wires inside the tool. The gripper's board has free pins, the hotend's two free inputs. A tool without a board takes a contact in place of the pad board's bridge B, as the touch probe does. From there the word goes down the tool's lines that the mount and the arm have.
- **A handle, if one is wanted:** printed, on the two free M3 threads underneath wrist bracket 2.
- **If the gears turn too unevenly,** a force sensor would go into the tool, where the mount has 48 V and CAN already.
- **EYOU's -F joints,** for comparison, would tell a push of 2 to 3 N by their own sensor, at rest and moving.

## What could hurt a person, and what covers it

- **A hand between the arm and the bench, or in the elbow's scissors:** both hands have their place, on the tool and on the grip. Let go or clenched, the grip stops the arm.
- **The arm takes something else for a push and goes by itself,** as with a load of more than a kilogram that it does not know of: 0.15 m/s at the most, and the grip.
- **Somebody leans on it as it learns its rest:** the law takes no more than two thirds of its threshold for rest, so the arm stays put when they let go.
- **The 48 V die:** stretched out with 2 kg the tool falls 110 to 190 mm until the brakes have caught the arm, as at any other time ([safety](../../safety.md#the-emergency-stop-in-two-steps)). No hand goes under it.
- **The control board's second processor** lets the arm go only where it was told to. In software it needs a way of being led.

## What others do, with such gears and no torque sensor

- **ABB's YuMi, 2015** [2]: 8 to 12 N, and 5 to 7 with 60 to 80 % of the friction given as torque (read off a figure). At rest it feels the hand by its position loops, as here.
- **YuMi, 2017** [3]: a target that gives way, the motors shaken against sticking. About half of that push.
- **Korea University, 2016** [4]: 1.2 to 4.8 times the push of arms with torque sensors. Second hand.
- **EYOU's own arm with our joints** has a button at the tool for this. How light it is, EYOU does not say.

## What the first joint has to show

1. **It turns evenly.** The bare joint goes slowly round once each way, and 0x2776 is written down. The middle of both ways stays within 12 steps up and down, as it comes or after taking off what repeats at every turn. At 6 the arm is led with 25 N at the most, at 12 with 28, at 24 with 35 and by jerks. **If it fails here, this is not built on the joints' own encoders.**
2. **It feels a weight at rest.** 0.5 and 1 kg, hung on a lever of 0.5 m, on and off: 9 to 14 and 18 to 28 steps at a PHU20, and back within 4.
3. **It is led.** The law, a lever and a luggage scale: it starts at 15 N or less, stands within 0.2 s of letting go, and stays there for a minute.

## What the figures rest on, and what nobody has checked

- **Friction,** 23.0 / 13.8 / 4.4 N·m: Harmonic Drive's joints. It decides the push without the law, and hardly touches the push with it.
- **The gear's unevenness:** Harmonic Drive allows 1 arc minute from top to bottom at the PHU20's size and 1.5 at the PHU14's [5]. All of it is taken as twice a turn of the motor, the worst way. EYOU gives no figure.
- **Friction behind the gear,** in the output's bearing and seal: 1.5 / 0.9 / 0.5 N·m, assumed. Nothing feels it, so the hand carries it. If it is twice that, J2 is led with 26 N, not 22, and J5 with 20, not 16.
- **0x2776:** that it is new every 2 ms, and takes both encoders at the same moment.
- **Not in the model:** the gear winds up and back by slightly different ways, 1 to 2 N; all six joints at once; J3, taken as lying between the two. The hand is assumed to be a spring of 500 N/m.
- **Scripts:** [`push.py`](push.py) for the push by pose and direction, and for what each sensor sees; [`lead.py`](lead.py) for the joint with a hand and the law, the CAN line and the picture.

1. [EN 1005-3, tables 1 and 2](https://cdn.standards.iteh.ai/samples/31655/634bfdeff8734b6b9a14f48568844ef6/SIST-EN-1005-3-2002-A1-2008.pdf): 50 to 62 N, times 0.8 for a movement, times [0.5 for what is recommended](https://www.ergoibv.com/wp-content/uploads/2024/06/17__Module-ENForces.pdf)
2. [Stolt and others, 2015](https://lup.lub.lu.se/search/files/5827355/8051548.pdf)
3. [Capurso and others, 2017](https://lup.lub.lu.se/search/files/26190723/activeLTP.pdf)
4. Lee, Ahn and Song, 2016, as told in [a paper of 2019](https://arxiv.org/pdf/1908.04692)
5. [Harmonic Drive, SHF and SHG catalogue](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmonic_shf_shg_catalog.pdf), pages 20, 21, 86 and 87
