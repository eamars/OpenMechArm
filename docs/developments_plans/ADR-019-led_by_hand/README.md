# ADR-019: the arm led by hand

- **Asked:** Can a person take the arm at its tool and push it to a new pose, with the ordered joints and only software added?
- **Came out:** Yes, in the simulator: 14 to 38 N at the tool in most directions, up to 70 straight out and in. Whether the real joints turn evenly enough, the first one on the bench shows.
- **When:** 2026-12-31
- **Subject:** Control and motion

**Status:** open. Studied, built and tried in the simulator (2026-12-31). The master coordinator checked the figures it rests on against EYOU's manual. It changes nothing in the metal, which can be ordered without it.

**What closes it:** the first joint on the bench shows whether it turns evenly enough ("What the first joint has to show"). If it does, what is built goes onto the arm; if not, it is dropped.

**What started it (owner, 2026-12-31):** "Previous the agent mentioned due to the gear reduction ratio I might not be able to hand change the pose of the arm. However I think with software enabled especially the force feedback, the controller can provide torque based on the real time force feedback. Not sure if the motor supports that. If possible then I think this is a good improvement from the controller side to make the arm even more self contained."

The question: can a person take the arm at the tool and push it to a new pose, with the six joints that are ordered and only software added? How hard do they have to push, and does the metal have to be ready for it? All of it is reckoned or simulated; nothing is measured on an EYOU joint. To try it with the mouse: `python sim/pull.py`.

**In short**

- **Yes, and it is built, as software alone.** Led at 100 mm/s the arm takes 14 to 38 N at the tool sideways, up and down, the weight of 1.5 to 4 kg. That is right for showing the arm a pose now and then. It is not light.
- **Straight out and in, far from the base, is where it does badly:** up to 70 N ("What it does not do").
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

A push straight on without the law, several joints together. The middle of 56 working poses; in brackets what nine of ten stay under. With the law, see "Built, and tried".

| | Weight carried only | 60 % of the friction carried too, as torque |
|---|---|---|
| Sideways | 41 (66) | 16 (26) |
| Up or down | 50 (87) | 20 (35) |
| Out or in | 89 (146) | 36 (58) |

- **What is easy:** a push with one arm, sitting, should stay under some 20 to 25 N in most directions, by EN 1005-3 [1].
- **Out and in is the heavy way.** The hand is then about level with the shoulder's axis, so the shoulder feels next to nothing of the push.

## What feels the hand

The gear's friction sits on the motor's side, so the motor feels mostly friction. Behind it the gear is a stiff spring, and the two encoders sit at its two ends: 10 N at the hand wind it up by 16 to 21 of their steps. The smallest push that each can tell, J2 / J5, 450 mm out:

| | At rest | Moving |
|---|---|---|
| Motor's current, 0x6077 | 50 / 30 N. With nobody pushing, J2's motor may stand anywhere from 5 to 52 N·m, by what came before | 17 / 10 N; 8 / 4 once friction is known to 15 % |
| **The two encoders' difference** | **2 to 4 N** | **5 to 9 N,** the gear's own unevenness; less once that is learnt |
| Motion sensors on our boards | nothing under 25 N: 10 N lean the upper arm by 0.2 thousandths of a radian | only a knock |

**Over CAN:** each joint sends what its motor's encoder counts (0x2775) every 4 ms, and the control board takes the angle off it. The lines with three joints are 54 % busy with it, 60 allowed (`python arm/buses.py`). The drive forms the difference itself as well (0x2776), but whether that may ride in a telegram EYOU's papers say in two ways.

## How the joint gives way

It stays in the position mode that we use anyway. Every 2 ms the control board reckons:

1. **Felt, for each joint:** the arm's weight by sum, less the torque in the gear, which is the encoders' difference times the gear's stiffness. In the first second nobody pushes, and what is felt then shows a tool that is heavier than thought. Only what is more than a joint may feel by itself is taken off for it: that feels otherwise at the next place, and would then count twice. Taken off whole, it sent the stretched arm off by 205 mm with nobody at it.
2. **Whether somebody pushes at all.** With nobody there each joint still feels something of its own: its gear turns unevenly, and friction behind the gear holds. Together that is up to 4.1 N·m at J1 and J2, 3.2 at J3 and 1.7 at the wrist, more than the threshold below, and it differs from place to place. So the arm stands until one joint feels more than that. For J2 and J3 the figure is 0.9 and 0.6 higher, for a tool that weighs 0.3 kg more than the arm knows. Within 0.1 s it then gives way, and 0.3 s after no joint feels so much any more it stands again.
3. **Speed:** what is felt above a small threshold, divided by a drag.
4. **Target:** the last one, and this speed for 2 ms.

A person chooses one of two ways:

- **The tool keeps its direction.** J1 to J3 give way, and the wrist turns against them. The three have one threshold together and one drag for the tool, 50 N for each m/s whichever way it goes. What the wrist feels is reckoned over to them, so a twist alone moves nothing.
- **The tool turns as well.** Each of the six joints gives way by itself, with its own threshold and drag.

What is felt is smoothed first, over 0.12 to 0.16 s. At the big joints a small part goes into the speed unsmoothed; without it the stretched arm with 2 kg swings. The drive needs the settings that [the shoulder's page](../ADR-006-shoulder_motor/under-load/README.md) asks for: position from the output's encoder, gain 20 a second, speed feed forward.

**Why not torque mode:** there friction has to be given as a figure, and we know it to a third. So 60 % can be given at the most. The 20 N for up or down are 37 if friction is a third higher than thought, and 3 if it is a third lower: then the arm all but runs off by itself. In position mode the drive's own speed loop overcomes friction 8,000 times a second, whatever its size. A torque loop of our own would swing: CAN is too slow for a spring as stiff as the gear.

**What one joint by itself showed,** J2 and J5 in the model of that same page (`lead.py`):

- **It stays calm** with the drive's speed loop at 15 to 40 Hz, readings 6 ms old and a gear 20 % softer than thought.
- **It swings when something hard holds the tool.** So it is led in the open, not pressed onto the bench.

## Built, and tried

The control board's own program and its watch lead the simulated arm, all six joints at once, on gears that give, stick and turn as unevenly as the list at the end has it. The hand is a spring that goes 150 mm in 2.5 s, 110 mm/s at its fastest, stays for a second and lets go.

**In ten poses, the tool keeping its direction** (`python sim/lead_check.py poses`). N while it goes at its fastest, the heavier of the two ways. For out and in also the most it took, as the hand is then ahead and pulls on:

| Fingers | Sideways | Up or down | Out or in | at the most |
|---|---|---|---|---|
| down, 200 mm out | 36 | 38 | 31 | 46 |
| leaning by 20°, 270 out, the pose of the short check | 26 | 30 | 38 | 45 |
| down, 350 out, base turned by 60° | 30 | 30 | 32 | 35 |
| down, 500 out | 16 | 24 | 39 | 59 |
| leaning by 30°, 450 out | 21 | 24 | 39 | 52 |
| leaning by 34°, 310 out, forearm rolled by 40° | 38 | 30 | 33 | 38 |
| level, 450 out | 30 | 35 | 33 | 37 |
| level, 600 out, 300 up | 18 | 17 | 40 | 57 |
| 45° down, wrist nearly straight, 480 out | 24 | 18 | 39 | 51 |
| level, 700 out, with 2 kg | 15 | 21 | 40 | 68 |

- **To set it off** a push that grows slowly has to reach 18 N sideways, 16 up, 26 down, 29 out and 32 in, as the middle of the ten poses. The most: 36, 28, 50, 67 and 63, by the unevenness that a joint happens to stand at.
- **Let go at rest it stands,** in each of these poses and ways, and also with friction a third lower or higher. It goes on by 8 mm at the most, and in 180 leads it never set off again by itself. Before it waited for a push that is more than its own, it did so in 16 of these 30 pairs of a pose and a friction, by up to 8 mm. With 0.3 kg more in the gripper than it knows of it crept on in 2 leads of 60, by 4 mm. Left alone for a minute after 40 of these leads, it crept by 0.1 mm at the most.
- **It is calm:** the tool swings by 7 mm at the most about its way, stretched out with 2 kg; by 5 otherwise. No drive stopped with a fault.
- **It is no faster than it may be:** 0.15 m/s for the elbow, the tool face and the fingers' ends, and 45° a second for each joint. That is what the joints are sent. The gears' unevenness shakes the arm besides: where the hand holds it, it reached 0.24 m/s for a hundredth of a second, and 0.155 over a tenth.
- **When the computer falls silent the arm stands** after 0.1 s, with its drives on. If the control board led it faster than it may, or without having been told to, its watch would shut the drives' gates.

## What it does not do

- **Out and in at the edge it hardly feels.** 500 mm out, such a push has a lever of 65 mm at the elbow; friction behind the gear and the gear's unevenness swallow most of it. With 2 kg and 700 mm out it takes up to 69 N, and the quite straight arm does not go further out at all, as no joint could take it there.
  - A cure that is not built: the arm takes it that the hand only pushes and never twists, which makes that lever some 215 mm. Its price is that a twist of the hand is then taken for a push, so it is built only if this way bothers whoever leads the arm.
- **Let go while it goes at its fastest it runs on by 14 to 26 mm,** and stands after some 0.3 s as a rule. It is smoothed for calm, and its own slowing down feels like a push. So: come to rest, then let go.
- **A hard push switches a joint off:** one that comes within 0.15 s, from 90 N on at the fingertips and from 140 on at the gripper's body, in the middle of the reach with the fingers down. Leading takes 25 to 40. The brakes then hold, the page says which joint it was, and one switches on again. That is as it should be.
- **The tool turns after all,** by up to 16° in these poses, where the wrist is nearly straight, where a joint is at its limit, or where a push is more than J5 holds.
- **It does not look what it is led against.** That is for the person who leads it.

## What it asks of the hardware

**Before the metal is ordered: nothing.**

- **First version:** the hold-to-run grip in one hand, the tool in the other. That is what [the safety page](../../safety.md) asks of whoever commands the arm.
- **A button on the arm, later:** it sits on the tool, in its printed body, with two wires inside the tool. The gripper's board has free pins, the hotend's two free inputs. A tool without a board takes a contact in place of the pad board's bridge B, as the touch probe does. From there the word goes down the tool's lines that the mount and the arm have.
- **A handle, if one is wanted:** printed, on the two free M3 threads underneath wrist bracket 2.
- **If the gears turn too unevenly,** a force sensor would go into the tool, where the mount has 48 V and CAN already.
- **EYOU's -F joints,** for comparison, would tell a push of 2 to 3 N by their own sensor, at rest and moving.

## What could hurt a person, and what covers it

- **A hand between the arm and the bench, or in the elbow's scissors:** both hands have their place, on the tool and on the grip. Let go or clenched, the grip stops the arm.
- **The arm takes something else for a push and goes by itself,** as with a load that it does not know of: 0.15 m/s at the most, and the grip.
- **Somebody leans on it as it learns its rest:** it takes off no more than two thirds of its threshold for that.
- **The 48 V die:** stretched out with 2 kg the tool falls 110 to 190 mm until the brakes have caught the arm, as at any other time ([safety](../../safety.md#the-emergency-stop-in-two-steps)). No hand goes under it.

## What others do, with such gears and no torque sensor

- **ABB's YuMi, 2015** [2]: 8 to 12 N, and 5 to 7 with 60 to 80 % of the friction given as torque (read off a figure). At rest it feels the hand by its position loops, as here.
- **YuMi, 2017** [3]: a target that gives way, the motors shaken against sticking. About half of that push.
- **Korea University, 2016** [4]: 1.2 to 4.8 times the push of arms with torque sensors. Second hand.
- **EYOU's own arm with our joints** has a button at the tool for this. How light it is, EYOU does not say.

## What the first joint has to show

1. **It turns evenly.** The bare joint goes slowly round once each way, and the two encoders' difference is written down. The middle of both ways stays within 12 steps up and down, as it comes or after taking off what repeats at every turn. At 6 the arm is led with 25 N at the most, at 12 with 28, at 24 with 35 and by jerks. **If it fails here, this is not built on the joints' own encoders.** The same turn sets right what each joint may feel by itself, which is assumed so far (`[led.own]` in `arm/buses.toml`): the largest difference from that middle, times the gear's stiffness, and half of what lies between the two ways, which is the friction behind the gear.
2. **It feels a weight at rest.** 0.5 and 1 kg, hung on a lever of 0.5 m, on and off: 9 to 14 and 18 to 28 steps at a PHU20, and back within 4.
3. **It is led.** The law, a lever and a luggage scale: it starts at 15 N or less, stands within 0.2 s of letting go, and stays there for a minute.

## What the figures rest on, and what nobody has checked

- **Friction,** 23.0 / 13.8 / 4.4 N·m: Harmonic Drive's joints. It decides the push without the law, and hardly touches the push with it. After a lead J1 may rest 0.07° beside its target, as its torque limit is barely above it.
- **The gear's unevenness:** Harmonic Drive allows 1 arc minute from top to bottom at the PHU20's size and 1.5 at the PHU14's [5]. All of it is taken as twice a turn of the motor, the worst way. EYOU gives no figure.
- **Friction behind the gear,** in the output's bearing and seal: 1.5 / 0.9 / 0.5 N·m, assumed. Nothing feels it, so the hand carries it. If it is twice that, J2 by itself is led with 26 N, not 22, and J5 with 20, not 16.
- **0x2775 and the angle:** that a joint takes both at the same moment.
- **Not in the model:** the gear winds up and back by slightly different ways, 1 to 2 N. The hand is assumed to be a spring of 500 N/m.
- **Scripts of the study:** [`push.py`](push.py) for the push by pose and direction without the law, and for what each sensor sees; [`lead.py`](lead.py) for one joint with a hand and the law, and the picture.

1. [EN 1005-3, tables 1 and 2](https://cdn.standards.iteh.ai/samples/31655/634bfdeff8734b6b9a14f48568844ef6/SIST-EN-1005-3-2002-A1-2008.pdf): 50 to 62 N, times 0.8 for a movement, times [0.5 for what is recommended](https://www.ergoibv.com/wp-content/uploads/2024/06/17__Module-ENForces.pdf)
2. [Stolt and others, 2015](https://lup.lub.lu.se/search/files/5827355/8051548.pdf)
3. [Capurso and others, 2017](https://lup.lub.lu.se/search/files/26190723/activeLTP.pdf)
4. Lee, Ahn and Song, 2016, as told in [a paper of 2019](https://arxiv.org/pdf/1908.04692)
5. [Harmonic Drive, SHF and SHG catalogue](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmonic_shf_shg_catalog.pdf), pages 20, 21, 86 and 87
