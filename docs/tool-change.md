# How a tool is locked in and out

What the lock does at a tool's holder, step by step, and what happens when something is not as it should be. How it is built and why is in [`mechanics.md`](mechanics.md#the-tool-mount), and so are [the figures of a change](mechanics.md#changing-tools). What each contact bears and how it wears is in [`lock-contacts.md`](lock-contacts.md).

**Nothing here has been built or measured.** The steps are those of the arm's own program in the simulator, changing the hotend. Forces come from sums, with a friction that is assumed.

**To try it on the simulated arm:** `python Software/serve.py --open`, "Set the arm up", "Switch on", "Take the hotend". Press Stop in the middle, and "Lead the arm out".

## The parts

![The lock in its holder, cut open; its ring, the arm's half, the tool's half and the holder's plate, each alone](pictures/tool-change/parts.png)

- **The tool's half** is a plate with three balls and three shoulder screws. The arm's half is the flange with six rollers, and the lock ring behind its wall.
- **The balls place the tool, the ring holds it.** Three ramps in the ring run up on three plastic pads in the flange. So the ring goes back, takes the three screw heads with it and bends a little: that is the pull.
- **The holder has nothing that moves:** a recess the tool lies in, and four studs that keep the ring from turning while J6 turns the flange and the tool.

## What stands at which angle

J6 turns by some 21° between open and shut. Counted from the open ring's stop:

| Degrees | |
|---|---|
| 0 | the ring lies against its stop, and three small magnets hold it there. The heads go in and out |
| up to 0.6 | all three heads are still free |
| about 1 to 2 | one or two heads may be held and the third free. From 2 on all three are held |
| 4.8 to 8.2 | here the switch under the ring says "open" as the ring opens, and the tool's 48 V go |
| 6.0 to 9.4 | here it says "shut" as the ring shuts. **That is not "tight":** nothing pulls yet |
| 19 | the ramps have used up the air behind the heads and begin to pull |
| **21,** between 12 and 29.5 | **tight:** J6 has reached 7.5 N·m. Each tool has an angle of its own, by the heights in its lock, and comes back to it within 1.1° |

- **So the arm goes by J6's torque, and the switch only gives and takes the tool's power.** It is set once with a key and a meter; no program measures where it stands.
- **The arm keeps each tool's angle.** It has to come into the holder with the tool turned so that the lever ends go down between the studs.
- **Friction alone keeps the ring shut,** 2.3 times over at the least that is assumed.

## Putting a tool back

As a film: `out/film/tool-change-putting-back.mp4`. [`film/`](../film/README.md) says how both films are made.

![1](pictures/tool-change/back-1.png)

The arm slides the tool in 5.5 mm higher than it will lie, so the lever ends pass over the studs.

![2](pictures/tool-change/back-2.png)

It goes down until 1.0 mm is left: each lever end now stands between two studs, and the tool's power is switched off.

![3](pictures/tool-change/back-3.png)

J6 turns with up to 16 N·m, and the ring stands still. After some 2° nothing pulls at the heads any more.

![4](pictures/tool-change/back-4.png)

The heads run along the ramps. Before the first can come free, the switch says "open".

![5](pictures/tool-change/back-5.png)

At the end the heads are over the keyholes, and the tool drops the last millimetre by its own weight. J6 goes on to the ring's stop, lets go, and feels the stop once more with 7.5 N·m. That place has to be within 0.5° of where it felt the stop as it took this tool.

![6](pictures/tool-change/back-6.png)

J6 goes back until the lever ends are free of the studs. The arm rises 3 mm and looks whether the tool has stayed.

![7](pictures/tool-change/back-7.png)

The arm goes up.

## Taking a tool

As a film: `out/film/tool-change-taking.mp4`.

![1](pictures/tool-change/take-1.png)

The arm comes down with its ring open. The ways for the heads have bevelled mouths, which draw a tool that lies up to 1.75 mm off to the middle.

![2](pictures/tool-change/take-2.png)

The arm feels the tool 0.9 mm before it sits, and goes on until the balls lie between their rollers.

![3](pictures/tool-change/take-3.png)

J6 feels the open ring's stop with 7.5 N·m, then turns the other way at 10° a second, and the ramps go under the heads.

![4](pictures/tool-change/take-4.png)

The switch says "shut". J6 turns on.

![5](pictures/tool-change/take-5.png)

The ramps pull the heads back, the ring bends, and J6 reaches 7.5 N·m: the lock is tight. The arm keeps the angle, and J6 goes back until the lever ends are free.

![6](pictures/tool-change/take-6.png)

The arm asks which tool it is, gives it its power and goes up by 5.5 mm.

![7](pictures/tool-change/take-7.png)

It draws the tool out over the studs.

## What if

Each case was tried in the simulator with the arm's own program, or calculated. The last column says what stands behind the line: a check that `check.py` repeats, a sum, or **one try** that nothing repeats.

- Checks without a file are in `python sim/change_check.py`. One alone: `python sim/change_check.py wrong_tool`.
- The number of a case is that of its picture. Cases without a number get none, as there is nothing to see in them.
- "Lead out" is the command for a person after a stop in the middle of a change: it brings the arm out of the holder, with the tool if it is firmly on, else without it. **Which of the two is what J6 feels, not what J6's angle or the switch would say.** While the switch says "shut", J6 presses the ring shut: if it gets tight, the tool comes along. If not, or if the switch says "open", J6 opens the ring all the way and leaves the tool. If it does neither, the arm stays and asks.
- **A knock does not stop the arm** ([why](dfmea.md#what-comes-out)). It stops when a joint falls behind, by that joint's own drive.

### Not noticed

![1  A pad is missing in the flange](pictures/tool-change/what-if/pad-missing.png)

![2  A hard chip lies between a ramp and its pad](pictures/tool-change/what-if/chip-on-a-ramp.png)

![3  A hard grain lies between a ball and its roller](pictures/tool-change/what-if/grain-under-a-ball.png)

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 1 | **A pad is missing in the flange,** forgotten as the flange was put together | the ring bears on two pads and tilts. A ball lifts at 0.2 to 2.5 N·m, by which pad it is; the heaviest tool asks for 4.1 | **not noticed.** The lock gets tight at 22 to 28°, where a good one may as well | works on with a tool that rocks. So after the flange was apart: three pads, and a pull at the first tool by hand | `CAD/lock_what_if.py` |
| 2 | **A hard chip lies between a ramp and its pad** | up to 0.14 mm thick it does no harm. With 0.2 mm a ball may lift at 2.4 N·m, with 0.6 at 0.4 | **from 0.15 to 0.6 mm not noticed.** From 0.7 on mostly, from 1.1 always: the lock gets tight too early | up to 0.6 mm: works on with a tool that may rock. Thicker: leaves the tool | `CAD/lock_what_if.py`, for the worst of the three pads |
| 3 | **A hard grain lies between a ball and its roller** | up to 0.28 mm thick the tool still sits firmly, but 0.14 mm off at its end, 100 mm out, for each 0.1 mm of grain. With 0.8 mm it is 1.1 mm off, and a ball may lift at 2.1 N·m. A soft grain leaves no mark, sand leaves pits in ball and roller | **up to 0.8 mm not noticed.** One of 1.5 mm is: the lock gets tight too early | works on, that much off | `CAD/lock_what_if.py`, for the worst of the six rollers |
|  | **The pads are worn** | 0.13 mm, the most that is expected in 20,000 changes: the lock gets tight 3° later, and the tool sits as firmly as before. New pads go in with a key | not noticed, and nothing has to. From some 0.3 mm on the lock gets tight too late | works on, rightly. Then leaves the tool | `CAD/lock_what_if.py`; the wear: [`lock-contacts.md`](lock-contacts.md) |
|  | **A pad is dry** | the ring pulls with 326 N in the place of 510. A ball lifts at 5.2 N·m, 1.3 times what the heaviest tool asks | not noticed as the lock shuts. Once friction is over 0.20, J6 cannot open the ring any more, and that is noticed | works on, rightly. Then keeps the tool on, and says that the ring stopped short of open. A hand at both lever ends opens it, away from the holder | `CAD/tool_mount.py` |
|  | **A pad is oily** | the ring pulls harder, up to 1,230 N. It holds by friction alone, and at 0.08, the least that is assumed, it does so 2.3 times over. Below about 0.035 it would creep open. So no grease with MoS₂ or PTFE | not noticed | works on, rightly. If the ring crept all the same, see case 5 | `CAD/tool_mount.py` |

### Noticed, but somebody has to help

![4  A tool is put on by hand, and its ring is not tight](pictures/tool-change/what-if/on-by-hand.png)

![5  A hand opens the ring while the arm works](pictures/tool-change/what-if/opened-by-hand.png)

![6  The switch under the ring never says “shut”](pictures/tool-change/what-if/switch-stands-wrong.png)

![7  A lever end comes down on a stud](pictures/tool-change/what-if/lever-on-a-stud.png)

![8  The holder is too high](pictures/tool-change/what-if/holder-too-high.png)

![9  The holder is full](pictures/tool-change/what-if/holder-full.png)

![10  The ring jams and does not turn back](pictures/tool-change/what-if/ring-jams.png)

![11  The ring jams as it shuts, and turned back it ends just short of open](pictures/tool-change/what-if/does-not-shut.png)

![13  The studs do not hold the ring](pictures/tool-change/what-if/no-studs.png)

![14  The lock is open, but the tool sticks to the flange](pictures/tool-change/what-if/tool-sticks.png)

![15  The ring's switch is stuck shut](pictures/tool-change/what-if/switch-sticks.png)

![16  Emergency stop with the ring half turned](pictures/tool-change/what-if/emergency-stop.png)

![17  The 48 V die as the tool slides in](pictures/tool-change/what-if/power-dies-sliding-in.png)

![18  The 48 V die with the ring half turned](pictures/tool-change/what-if/power-dies-half-turned.png)

![19  The tool is gone, and its ring was never open](pictures/tool-change/what-if/tool-vanished.png)

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 4 | **A tool is put on by hand, and its ring is not tight** | the heads are behind the ring, but nothing pulls | hardly turned: the switch does not say "shut". Half turned, it does say so, and only J6 can tell | hardly turned: gives the tool no power, and no job begins. Half turned: asked to change to it, the arm finds no way into the holder, brings it back and asks for it to be taken off by hand | `hardly_shut_by_hand` |
| 5 | **A hand opens the ring at its lever end while the arm works** | it takes 46 N at the least, and 19 mm of way. After two thirds of it the switch opens; at the end the tool falls | the switch, before the first head comes free | the tool's 48 V are gone at once, and the arm stands on its brakes after 0.51 s. No guard, but a word where a person leads the arm by hand ([W11](dfmea.md)) | the force: `CAD/tool_mount.py`; the stop: `sim/tool_check.py`, `comes_loose` |
| 6 | **The switch under the ring never says "shut":** set wrong, slipped or broken | the lock works | the ring was felt tight, and the switch does not say so | opens the lock again, leaves the tool, and says that the switch stands wrong or is broken. Until it is set, the arm takes no tool | `switch_never_shuts` |
| 7 | **A lever end comes down on a stud:** the holder is about 2 mm off along the way a tool slides in, and turned by 0.8° as well | the air is used up, and the ring lies on the stud with some 20 to 30 N | taking: something is in the way 4 mm over the tool's place. Putting the hotend back: nothing. Putting the touch probe back: J6 feels no end of the ring's way | taking: goes up again without it, until the holder is put right. The hotend: J6's first press takes the lever end off the stud, and the tool goes down into its place. The touch probe lies in its place too, but the arm stays there, and "lead out" refuses | `lever_on_a_stud`, in the simulator, where the ring cannot tilt; 2 and 2.5 mm: one try each |
| 8 | The holder is 2 to 3 mm too high | the tool meets the plate as it slides in, with 160 to 220 N | a joint falls behind | the hotend and the gripper: stops there, the tool on. The touch probe goes in up to 2.5 mm all the same, with up to 325 N, and stops at 3. "Lead out" brings each of them along | `too_far_off`; the rest: one try each |
| 9 | **The holder is full** | the tool meets the one that lies there | a joint falls behind | stops there, the tool on. "Lead out" brings it along | `another_lies_there` |
| 10 | The ring jams and does not turn back | J6 pushes with all it has. A lever's neck takes that 9 times over, the open ring's stop 4 times | the end comes too early, both ways | stays at the holder and holds the tool. "Lead out" refuses, and says that somebody has to hold the tool and take its holder away | `stays_jammed`; `CAD/tool_mount.py` |
| 11 | **The ring jams as it shuts, and turned back it ends a degree short of open** | it may still hold one head | both ends come too early | stays at the holder and holds the tool. "Lead out" opens the ring as far as it goes and rises slowly. If a head is caught, a joint falls behind and the arm stops, 8 mm over the holder | `caught_and_jammed` |
| 13 | The studs do not hold the ring | the ring turns with J6 | J6 feels no end | stays at the holder and holds the tool | `no_end` |
| 14 | **The lock is open, but the tool sticks to the flange** | it comes along as the arm rises | the pin still feels it after 3 mm | waits over the holder and asks for it to be taken off by hand. A program that does not look is stopped by the control board after 30 mm | `hangs_on` |
| 15 | **The ring's switch is stuck shut** | nothing: the lock works | the tool is gone, and the ring was never seen to open | stands 15 mm over the holder, gives no power and goes nowhere until somebody has looked | `switch_sticks`; `sim/tool_check.py`, `ring_switch_sticks` |
| 16 | **Emergency stop with the ring half turned** | the arm brakes and stands. The ring stays where it is, and the tool lies in its holder or still hangs on its heads | the control board | does nothing by itself. After the reset "lead out" works, however far the ring is open. The same with no tool on the flange | `stopped_on_the_way`, `led_out_taking`, `led_out_putting_back`; at one degree after the other `out_from_each_degree_straight`, `out_from_each_degree_turned`, `out_with_no_tool_seated`. That the checks would see a program that takes the switch's word: `trusts_where_the_switch_is` |
| 17 | **The 48 V die as the tool slides in,** before it is over its recess: the supply, the main fuse, the trunk or the main switch. Not the emergency stop or the grip: with those the arm stands on its brakes before its power goes, and nothing sinks | the arm sinks by up to 34 mm until its brakes hold, and the wrist may land on the holder's plate, with up to 860 N. The holder stands that, and the lock carries none of it. What it does to the joints: [`mechanics.md`](mechanics.md#changing-tools) | the control board, once there is power again | "lead out" draws the tool away from the holder first, as low as it hangs, then lifts it and brings it to the resting pose. If the arm had sunk far, it asks for a look at the lock ring. Nothing stayed caught in 260 tries | `power_dies_sliding`, `grip_let_go_sliding`, `power_dies_hardest`; the 860 N and the 260: tried once |
| 18 | **The 48 V die with the ring half turned,** or as the arm goes down onto a tool | the arm presses on the holder with up to 313 N until its brakes hold. The ring stays where it is | the control board, once there is power again | "lead out" works, as above. The arm goes to its place first and presses the balls into their seats, before it turns the ring | `power_dies_taking`, `power_dies_putting_back`, `power_dies_beside`, `power_fails` |
| 19 | **The tool is gone from the flange, and its ring was never open** | that cannot be with a whole lock | the control board: the tool's wire is open, and the ring's switch never said "open" | "lead out" goes up from the holder and no further, and asks somebody to look. No tool gets power | `out_when_the_tool_vanished` |
|  | The computer hangs, or its wire breaks | as with the emergency stop | the control board, or the program | stops. "Lead out" works | `cut_off` |

### Noticed, and put right by the arm

In all of these the tool ends up safe, on the arm or in its holder, and the arm goes back to its resting pose.

![20  The holder stands a little off](pictures/tool-change/what-if/one-mm-off.png)

![21  The holder is too far off, and a tool is to be taken](pictures/tool-change/what-if/misses-the-mouths.png)

![22  A chip lies in the recess](pictures/tool-change/what-if/chip-not-noticed.png)

![23  The holder is too low](pictures/tool-change/what-if/holder-too-low.png)

![24  A waiting tool was knocked](pictures/tool-change/what-if/knocked.png)

![25  The lock gets tight too early, too late or not at all](pictures/tool-change/what-if/lock-not-tight.png)

![26  The ring opens a little too little](pictures/tool-change/what-if/one-head-caught.png)

![27  The tool does not lie down in its recess](pictures/tool-change/what-if/lies-too-high.png)

![28  The arm comes with its ring shut](pictures/tool-change/what-if/comes-shut.png)

![29  The holder is empty](pictures/tool-change/what-if/holder-empty.png)

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 20 | **The holder is up to 1 mm off, whichever way, or 0.7 mm and turned by 0.8° as well;** or 0.7 mm too high or 0.5 too low | the lever ends have air to the studs and go down between them. The recess and the bevelled mouths draw tool and arm together. [`mechanics.md`](mechanics.md#changing-tools) promises the same | nothing, and nothing has to | changes the tool as usual. The holder is pressed with up to 170 N | `off_sideways`, `off_and_turned`, `off_and_too_low`, `up_to_the_studs` |
| 21 | The holder is 2 mm off or more, or turned by 2°, and a tool is to be taken | 2 mm off, the screw heads miss their bevelled mouths, by the drawing | something is in the way 1 to 4 mm over the tool's place, and no tool is felt | goes up again without it. To some sides it takes it all the same: 2 mm off, the touch probe to three of four, the hotend to one; 2.5 mm off neither; turned by 2° alone both take it, either way. As a tool is put back, 2 mm to a side do no harm | `too_far_off` for putting back; taking: one try each. The simulator has no mouths |
| 22 | **A chip lies in the recess,** under the tool's rim, 1 or 2 mm thick | the tool lies askew on it | **as the tool is put back, mostly nothing.** The next time the ring stops after at most 6 of 21° | goes up again without the tool, each time until the chip is away. Once in 11 tries it took the tool all the same. As a tool was put back, the ring did not open 3 times in 20, always with 2 mm, and the tool stayed on | `chip_in_the_recess`; the rest: one try each, with the chip where the drawn plate has a floor for it |
| 23 | The holder is 1.5 to 2 mm too low | the tool goes down into it all the same as it is put back. The gripper's boards then press on the plate with 105 to 130 N. Up to 1 mm too low nothing is different | the tool is felt 2 mm too low as it is to be taken | goes up again without it | one try each, with all three tools |
| 24 | A waiting tool was brushed by a hand or a sleeve | it slides by 0.7 mm at most in its recess, and may turn a little. The hot tool's finger on its wedge holds it against the side of the holder's mouth | nothing, and nothing has to | takes it as usual, after 3 N for a second from any side; the hot tool after 1.5 N towards the arm and 2.5 towards the back. From 2 N towards the arm on, the hot tool tips out of its holder | `knocked_as_it_waits`, `pushed_by_a_hand`; tipping out: one try each |
|  | **The filament's tube turns the waiting hot tool,** as it happens to be curled | with up to 51 N·mm. The finger's nose lies against the holder's mouth and gives by up to 3 mm as J6 turns | nothing, and nothing has to | takes it and puts it back as usual, also at a holder 1 mm off and turned by 0.8° | `pulled_by_its_tube` |
|  | **A waiting tool stands turned by several degrees:** pushed harder, or the hot tool's finger is broken | its screw heads miss the flange's holes | something is in the way 2 mm over the tool's place, and no tool is felt | goes up again without it, and says so | `turned_as_it_waits` |
| 25 | **The lock does not get tight,** or too early or too late: a screw is not in the ring, or a height in this tool is wrong | a head has not gone in and stops the ring, or there is nothing to pull at | the ring's angle is under 12° or over 29.5° | turns the ring back, leaves the tool and says at how many degrees it stopped. Such a tool gets another washer, or its screw. A lock that gets tight anywhere in between is taken, and its angle kept | `never_tight`, `stops_too_early`; in between `tight_early_or_late`; that a good one is taken at any holder: `shuts_at_any_holder` |
|  | **The ring jams half way** and turns back | the heads are held, but nothing pulls | the end comes too early | turns the ring back, and says at how many degrees it stopped. Putting a tool back, it shuts the lock again and keeps the tool on | `ring_jams`, `jams_at_a_turned_holder` |
|  | **The arm is stopped before the lock is tight,** and then led out | the switch may say "shut", and nothing pulls yet | "lead out" does not believe the switch: J6 presses the ring shut first | takes the tool along with its lock tight. If it does not get tight, the tool stays in its holder | `leads_out_only_tight` |
|  | **The arm is asked to change to the tool that is on,** and has not felt its lock: put on by hand, or the program has started anew since | the ring may stand anywhere | the program knows which tool's lock it has felt tight, and forgets it when the ring opens or the control board falls silent | puts it into its holder and takes it anew, in 30 to 50 s. If it has never taken this tool, it tries five ways to stand turned until the lever ends go in between the studs | `put_on_by_hand`, `felt_once_is_enough` |
| 26 | **The ring opens 1 to 3° too little** | from about 1° on one head may stay caught while the other two are free, and the tool drops on their side. From 2° on all three are held | the stop is felt more than 0.5° from where it was as the arm took this tool | goes down onto the tool again, shuts the lock and brings the tool back | `caught_head`, `ring_not_quite_open`. That a ring which does open is taken for open: `ends_hardly_short`. That the checks would see a program that takes any end: `takes_any_end` |
|  | **The arm is stopped as the ring is all but open,** and then led out | the same | "lead out" does not take that for open either | goes down onto the tool, opens the ring to the last degree, then leaves the tool | `caught_and_stopped` |
| 27 | **The tool does not lie down in its recess** | the flange meets it too soon | it is felt 4 mm too high | goes up again without it | `something_in_the_way` |
| 28 | The arm comes with its ring shut, or half shut | the ring meets the heads 9 mm over the tool's place, before a lever end can meet a stud | something is in the way, and no tool is felt | goes up again, having pressed with some 65 N | `something_in_the_way`, `ring_half_shut` |
| 29 | **The holder is empty** | the flange meets nothing | no tool is felt | goes up again | `nobody_in` |
|  | **The wrong tool lies there** | it locks like any other | each tool has its own resistor | opens the lock again and leaves it, without having given it any power | `wrong_tool` |
|  | **The touch probe reads like another tool:** its contact is worn, or it presses on something as all power comes back | nothing | the wire reads a tool that has a board of its own, and no board answers | gives it its 48 V once, to ask. Then takes no path for it, not by hand either, and has somebody look which tool it is and take it off by hand | `sim/tool_check.py`, `says_who_it_is` |
|  | **J6's higher torque limit is not taken back** | nothing yet. A tool that is stuck later could be twisted off its balls | the control board reads the limit back | no other joint moves before J6 is weak again. Forgotten, it ends by itself after 10 s; if J6 does not obey, the arm stops | `sim/limits_check.py`, `lock_ring` |
|  | The hotend is still hot, or has a short | nothing | its sensor; the switch of its supply | does not take a hot one off; puts one with a short back | `too_hot`, `no_power` |

## Getting a tool out by hand

- **With power:** "lead out", for every case above where it works.
- **The ring cannot be turned by hand at a holder.** The lever ends stand between the studs, lower than their tops, and J6 or its brake holds the flange. The arm's message says so, and asks for "lead out" first (`stays_jammed`).
- **Without power, or when "lead out" refuses,** the holder has to go, not the tool. By the drawing, and **not tried:** hold the tool. Undo the two M8 on top of the holder's plate and the foot's bolts in the bench, and take the foot away with its posts. Lower the plate until the studs are clear of the ring, and draw it away from the arm.
  Now the ring is free: squeeze a lever end against its rest for opening. The tool comes off at once.

## What the simulator leaves out

- **How the ring goes back and bends.** It turns there and nothing else; how hard it pulls at which angle is the sum of `CAD/tool_mount.py`. So the simulator cannot show a ring that tilts, a lever end slipping over a stud, or what a missing pad or a chip does.
- **The bevelled mouths** for the heads, and every wire. The pull of the hot tool's filament tube is in it as a force.
- **Tolerances:** all parts have their drawn sizes. What touches in a change, holder, tool plate, ring and flange, is held against the parts' own files (`python sim/shapes_check.py`). What hangs under a tool's plate, a tool's plugs and its camera are plain boxes.
- **Real friction and wear.** 0.08 to 0.15 is assumed. How the lock wears is in [`lock-contacts.md`](lock-contacts.md).
