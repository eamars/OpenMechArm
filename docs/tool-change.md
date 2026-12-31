# How a tool is locked in and out

What the lock does at a tool's holder, step by step, and what happens when something is not as it should be. Why it is built this way is in [`mechanics.md`](mechanics.md), "The tool mount" and "Changing tools". What each contact bears and how it wears is in [`lock-contacts.md`](lock-contacts.md).

**This page and its pictures still show the lock with a latch and springs.** The arm's lock is now the wedge ring, as [`mechanics.md`](mechanics.md#the-tool-mount) has it: no latch, no springs, some 21° in the place of 30, shut where J6 reaches 7.5 N·m. The holder, the ways of the arm and most of what is under "What if" stay as they are.

**Nothing here has been built or measured.** The pictures are the drawn parts, standing where the simulator had them while the arm's own program changed the hotend. Forces come from sums, with a friction that is assumed.

**To try it on the simulated arm:** `python Software/serve.py --open`, "Set the arm up", "Switch on", "Take the hotend". Press Stop in the middle, and "Lead the arm out". The menu at the top also has an arm whose lock switch was set without its gauge.

## The parts

![The lock in its holder, cut open; its ring, the arm's half, the tool's half and the holder's plate, each alone](pictures/tool-change/parts.png)

- **The tool's half** is a plate with three balls and three shoulder screws. The arm's half is the flange with six rollers, the lock ring and its springs.
- **The balls place the tool, the ring holds it.** The springs push the ring away from the tool, and the ring takes the three screw heads with it.
- **The holder has nothing that moves:** a recess the tool lies in, and four studs that keep the ring from turning.

## The way of a head

![One head on the ring, cut along its way, with what holds the tool at each angle](pictures/tool-change/way-of-a-head.png)

This is a diagram, drawn from the ring's own figures. The whole lock is this one line, three times round the ring. J6 turns the flange and the tool by 30°, the studs hold the ring, and so each head moves along it.

- **The latch is 0.2 mm.** To open, the heads have to climb out of their seats, against 463 N. That takes 90 to 133 N at a lever end.
- **When the switch under the ring says "shut", the heads are in their seats.** The first of the three begins to climb out of its seat at 3.2° at the earliest, mostly at 3.5°, and a switch that was set by its key says "shut" when 1.3 to 2.8° are left. Of 10,000 locks about one still has a head out then, however the parts come out within their tolerances ([`mechanics.md`](mechanics.md)).
- **At every tool that it takes, the arm reads whether that switch stands right:** how far before locked it changes, from how far the flange was turned then to where J6 felt the ring's end. That has to be 1.2 to 3.1°, and within 0.5° of the switch's own first ten readings. In the simulator the arm reads it to 0.15°. Those ten are kept in a file on the arm's computer, and begin anew when somebody tells the arm "lock switch set": after the switch was set, or it or the flange was changed ([`lock_switch.py`](../Software/lock_switch.py)).
- **As the ring opens, the tool's power goes off by 5°,** before the heads are over the edge, and while the tool is still held as firmly as before.
- **On the ramps, between 17° and 25°, friction alone keeps the ring where it is.** The least that is assumed, 0.08 on each side of the ring, is just enough. Below 0.075 the springs would push the ring open from there. How friction changes as ring and heads wear in shows only on the real lock ([the first test](lock-contacts.md#the-tests-that-settle-it)).
- **The last degree counts as well.** An open ring that stops up to 0.6° short of its end lets all three heads go. From about 1 to 2° short it may hold one or two of them, and the tool would hang from those.
- **So J6 feels both ends of the ring in each change.** How a holder stands turned moves both alike, so the way from one to the other is always the same: by the drawing and the simulator the flange turns by 36.2°, its air at the studs included. J6 alone does not tell that: at the touch probe's holder J4 gives way under its push, so the arm reckons it from all its joints. The real lock's has to be measured. If an opening ends more than half a degree short of that, the ring is not open.

## Putting a tool back

As a film: `out/film/tool-change-putting-back.mp4`, 19 seconds, the turning six times slower than it is. [`film/`](../film/README.md) says how both films are made. **Both films show the lock ring and the studs before they were drawn anew,** and without the short press at the end where the ring stands. The pictures on this page show them as they are drawn now.

![1](pictures/tool-change/back-1.png)

The arm slides the tool in 5.5 mm higher than it will lie, so the lever ends pass over the studs.

![2](pictures/tool-change/back-2.png)

It goes down until 1.0 mm is left: each lever end now stands between two studs, and its power is switched off.

![3](pictures/tool-change/back-3.png)

J6 first presses the ring shut, to feel where that end is. Then it turns the other way, the ring stands still, and the heads climb the 0.2 mm out of their seats.

![4](pictures/tool-change/back-4.png)

The heads run down the ramps. The springs pull with all they have until 17°, and less and less until 25°.

![5](pictures/tool-change/back-5.png)

At 28.5° the heads are over the keyholes, and the tool drops the last millimetre by its own weight. J6 goes on until it feels the ring's end, and compares.

![6](pictures/tool-change/back-6.png)

J6 goes back until the lever ends are free of the studs. The arm rises 3 mm and looks whether the tool has stayed.

![7](pictures/tool-change/back-7.png)

The arm goes up.

## Taking a tool

As a film: `out/film/tool-change-taking.mp4`, 20 seconds.

![1](pictures/tool-change/take-1.png)

The arm comes down with its ring open. The ways for the heads have bevelled mouths, which draw a tool that lies up to 1.75 mm off to the middle.

![2](pictures/tool-change/take-2.png)

The arm feels the tool 0.9 mm before it sits, and goes on until the balls lie between their rollers.

![3](pictures/tool-change/take-3.png)

J6 feels the open ring's end, turns the other way, and the ramps pull the heads back against the springs.

![4](pictures/tool-change/take-4.png)

The heads pass the edge.

![5](pictures/tool-change/take-5.png)

They drop 0.2 mm into their seats. J6 feels that the ring turns no further, and goes back until the lever ends are free. The arm now knows how far before that end the switch changed.

![6](pictures/tool-change/take-6.png)

The arm asks which tool it is, gives it its power and goes up by 5.5 mm.

![7](pictures/tool-change/take-7.png)

It draws the tool out over the studs.

## What if

Each case was tried in the simulator with the arm's own program, or calculated. The last column says what stands behind the line: a check that `check.py` repeats, a sum, or **one try** that nothing repeats.

- **One picture for each case.** What happens and what the arm notices stands beside it, and its number is the first column of the tables below. The pictures are the drawn parts where the simulator had them, tried with the touch probe at its holder. J6, the wrist, the holder's posts and the tool under its plate are left out, but for the one case they matter in.
- **A knock no longer stops the arm** (2027-01-01, [why](dfmea.md#what-comes-out)). It stops when a joint falls behind, by that joint's own drive. Rows 11 and 12 were tried again so, and end as before. **Rows 3, 6, 10 and 23 were not:** where they name a knock, it was felt and stopped the arm in the old tries.
- **Rows without a number have no picture,** as there is nothing to see in them: the wrong tool, J6's torque limit, a hotend that is still hot, a change to the tool that is already on.
- Checks without a file are in `python sim/change_check.py`. One alone: `python sim/change_check.py wrong_tool`.
- "Lead out" is the command for a person after a stop in the middle of a change: it brings the arm out of the holder, with the tool if it is firmly on, else without it. **Which of the two is what J6 feels the lock ring to be, not what J6's angle would say.** While the switch says "shut", J6 presses the ring shut: if it feels the locked end, the tool comes along. If not, or if the switch says "open", J6 opens the ring all the way and leaves the tool. If it feels neither end, the arm stays and asks.

### Not noticed, or not proven

![1  The switch was just set wrong, and a tool is put on by hand](pictures/tool-change/what-if/set-wrong-by-hand.png)

![2  The switch has slipped by 0.3 mm](pictures/tool-change/what-if/slipped-a-little.png)

![3  A holder stands 1 mm too low](pictures/tool-change/what-if/holder-too-low.png)

![4  One of the three spring stacks is broken](pictures/tool-change/what-if/broken-spring.png)

![5  A grain lies under a ball](pictures/tool-change/what-if/grain-under-a-ball.png)

![6  A chip lies in the recess, on the one side](pictures/tool-change/what-if/chip-not-noticed.png)

![7  The 48 V die as the tool slides in](pictures/tool-change/what-if/power-dies-sliding-in.png)

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 1 | **The switch under the ring was just set wrong,** and a tool is put on by hand, its ring not at its end, before the arm has taken one itself | the switch says "shut" while the heads still stand on the edge of their seats: held with full force, but almost without a latch | **not noticed.** Nobody has read yet where this switch changes | works on with it. Should the ring creep open later, the tool's 48 V go off and the arm stands within 0.51 s, the tool still held. So after setting the switch, let the arm take a tool first | the later stop: `sim/tool_check.py`, `comes_loose` |
| 3 | **A holder stands 1 mm too low** | an open ring lies 0.5 mm further back, and the studs still cover 1.8 mm of its edge. A tool without a filament tube touches nothing, down to 2 mm too low. The hotend's tube rubs along the underside of the holder's plate as the tool slides in, with 40 N: **its holder may be 0.5 mm too low at most.** From 1.5 mm on the arm stops there with a knock, and "lead out" brings the hotend along | **not noticed** | changes the tool as usual | the studs: the drawing's heights, as the simulator's ring does not move back. The rest: one try |
| 4 | **A spring stack is broken** (by sum they last 94,000 changes as drawn, and 16,000 if the heights come out badly) | one ball is hardly pressed any more. It lifts at 0 to 0.7 N·m; the heaviest tool asks for 3.3 | **not noticed** | works on with a tool that is not firm | `film/lock.py sums` |
| 2 | The switch under the ring has slipped by 0.3 mm | it says "shut" 0.3° earlier. The heads are in their seats by then | not noticed; from half a millimetre on it is | works on, rightly | `slips_later`; the figures: `CAD/tool_mount.py` |
| 4 | A spring stack is a third weaker | a ball lifts at 4.8 N·m, still enough | not noticed | works on, rightly | `film/lock.py sums` |
| 5 | **A grain lies under a ball** | up to 0.3 mm thick the lock shuts over it. The tool's end, 100 mm out, is then up to 0.5 mm off. A soft one leaves no mark, sand leaves pits in ball and roller | **not noticed.** Thicker, the springs are flat, the ring stops short, and that is noticed | works on, that much off | `film/lock.py sums` |
| 6 | **A chip lies in the recess, on the one side** | the tool lies askew in its holder. J6 opens the ring all the same if the chip is 1 mm thick | **1 mm thick: not noticed when the tool is put back.** The next time the ring stops after 4 to 8°, or a knock is felt. 2 mm thick: noticed at once, in five tries of six, as the ring does not open | the next time: goes up again without the tool, or stops in the middle of locking, by where the chip lies. Then somebody may have to free it. 2 mm: keeps the tool on, and mostly brings it back | twelve tries, one each |
| 7 | **The 48 V die as the tool slides in,** before it is over its recess: the supply, the main fuse, the trunk or the main switch. Not the emergency stop or the grip: with those the arm stands on its brakes 0.2 s before its power goes, and nothing sinks | the arm sinks by 28 mm until its brakes hold, and not the tool but the arm lands on the holder's plate: the wrist's bracket at a holder on the bench, with up to 840 N, the flange at the touch probe's, with up to 600 in one try, as a mean over 10 ms. The lock stays shut and feels nothing of it; but in one spot, half a millimetre long, the plate's edge falls between the wrist and a lever end of the ring and is jammed there. The ring is then a few degrees open, and the heads still hold. The simulator, in which nothing gives, shows some thousand newtons; on the arm it is far less, but a lever end may be bent. The plate gets a nick, and for some hundredths of a second the base joint's bearing gets twice what it may carry as it turns, and the shoulder's gear half more than it may ([`mechanics.md`](mechanics.md)) | the control board, once there is power again | "lead out" draws the tool away from the holder first, as low as it hangs, then lifts it and brings it to the resting pose. Then it asks for a look at the lock ring. With the edge jammed it does not pull: somebody holds the tool, takes the two M8 out of the top of the holder's plate with a 6 mm key and draws the plate straight away from the arm, off its posts (tried on the drawn parts: over the screws all is free, and up, down or towards the arm it cannot go), looks whether the ring is bent and shuts it by hand; then "lead out" works | `power_dies_sliding`, `grip_let_go_sliding`, `power_dies_hardest`, `power_dies_and_its_edge_is_caught`; the spot: 22 cuts, 0.002 s apart |

### Noticed, but somebody has to help

![8  A tool is put on by hand, and its ring is not at its end](pictures/tool-change/what-if/on-by-hand.png)

![9  The switch under the ring stands wrong](pictures/tool-change/what-if/switch-stands-wrong.png)

![10  A lever end comes down on a stud](pictures/tool-change/what-if/lever-on-a-stud.png)

![11  A holder is 3 mm too high](pictures/tool-change/what-if/holder-too-high.png)

![12  The holder is full](pictures/tool-change/what-if/holder-full.png)

![13  The ring jams half way](pictures/tool-change/what-if/ring-jams.png)

![14  The ring does not shut any more, and the tool has to come off](pictures/tool-change/what-if/does-not-shut.png)

![15  A chip lies in the recess, on the other side](pictures/tool-change/what-if/chip-noticed.png)

![16  The studs do not hold the ring](pictures/tool-change/what-if/no-studs.png)

![17  The lock is open, but the tool sticks to the flange](pictures/tool-change/what-if/tool-sticks.png)

![18  The ring's switch is stuck shut](pictures/tool-change/what-if/switch-sticks.png)

![19  Emergency stop with the ring half turned](pictures/tool-change/what-if/emergency-stop.png)

![20  The 48 V die with the ring half turned](pictures/tool-change/what-if/power-dies-half-turned.png)

![21  The tool is gone, and its ring was never open](pictures/tool-change/what-if/tool-vanished.png)

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 8 | **A tool is put on by hand, and its ring is not at its end** | the heads stand on the edge of their seats, almost without a latch | the switch under the ring does not say "shut" | gives the tool no power, and no job begins. A hand that squeezes the lever end to its rest brings the ring to its end, by the metal | `on_and_on_the_edge_said_right`, `shut_means_latched` |
| 9 | **The switch under the ring stands wrong:** set without its gauge, or slipped since | the lock works, but the switch says "shut" too early, too late or never | the arm reads it as it takes the next tool: outside 1.2 to 3.1° before locked, or more than 0.5° from its first readings. From where its key sets it, a slip of half a millimetre moves it by about 0.6° and is noticed. One of 0.3 mm moves it by 0.3 to 0.4° and is not, and the switch still says "shut" only with the heads in their seats | opens the lock again and leaves the tool. It says what it read, whether the switch stands too far out or in, and asks for it to be set again. Until it is told so, no job works with a tool put on by hand | `set_blindly`, `slips_later`, `switch_never_shuts`; `sim/tool_check.py`, `job_does_not_trust_a_switch_out_of_place`. That it takes a right one for right: `reads_the_switch`. That the checks would see a program that looks only at the band: `only_the_band` |
| 10 | **A lever end comes down on a stud:** the holder is 2 mm off along the way a tool slides in, and turned by 0.8° as well | the air is used up, and the ring lies on the stud with up to 300 N. The tool stays firmly locked. A stud pressed like that gets a flat, 1 mm wide | putting the touch probe back: a knock. Putting the hotend back: nothing. Taking either: something is in the way 4 mm over the tool's place | the touch probe: stops there, and "lead out" brings it along. The hotend: J6's first press takes the lever end off the stud, and the tool goes down into its place, but is not taken from there the next time. Taking: goes up again without it | `lever_on_a_stud`, in the simulator, where the ring cannot tilt; with the touch probe: one try each, 2 and 2.5 mm |
| 11 | The holder is 2 to 3 mm too high | the tool meets the plate as it slides in, with up to 240 N. It leaves a nick of under 1 mm² | a joint falls behind | the touch probe goes in up to 2.5 mm all the same. Else the arm stops there, the tool on. "Lead out" brings it along up to 2.5 mm; **at 3 mm it stops as well,** and somebody has to help | `too_far_off`; the rest: one try each |
| 12 | **The holder is full** | the tool meets the one that lies there, 5 mm over its place | a joint falls behind: the wrist's bend with the touch probe, the elbow with the hotend | stops there, the tool on. "Lead out" works | `another_lies_there` |
| 13 | The ring jams and does not turn back | J6 pushes with all it has. The ring takes it: 303 of 750 MPa in bending. A stud gets a flat of 0.2 mm; if it jams at a screw's head, that screw bends | the end comes too early, both ways | stays at the holder and holds the tool | `stays_jammed`; `CAD/tool_mount.py` |
| 14 | **The ring does not shut any more,** and a tool has to come off | one end is missing to measure from, so an open ring may still hold a head | the shut end comes too early, twice | opens the ring as far as it goes, leaves the tool and stops close over the holder, not further than 16 mm. It asks somebody to look whether the tool lies there | `leads_out_without_it`, `caught_and_jammed` |
| 15 | A chip lies in the recess, on the other side | the tool cannot turn with J6 the whole way, and the ring stands still after 23° | the end comes too early, both ways | stays at the holder and holds the tool. **"Lead out" refuses,** each time it is asked | `chip_in_the_recess`; "lead out": one try with each tool |
| 16 | The studs do not hold the ring | the ring turns with J6 | J6 feels no end | stays at the holder and holds the tool | `no_end` |
| 17 | **The lock is open, but the tool sticks to the flange** | it comes along as the arm rises | the pin still feels it after 3 mm | lowers it again and waits over the holder. A program that does not look is stopped by the control board after 28 mm | `hangs_on` |
| 18 | **The ring's switch is stuck shut** | nothing: the lock works | the tool is gone, and the ring was never seen to open | stands over the holder, gives no power and goes nowhere until somebody has looked | `switch_sticks`; `sim/tool_check.py`, `ring_switch_sticks` |
| 19 | **Emergency stop with the ring half turned** | the arm brakes and stands. The ring stays where it is: friction holds it, and the tool lies in its holder or still hangs on its heads | the control board | does nothing by itself. After the reset "lead out" works, however far the ring is open: with the tool as long as the switch says "shut", else without it. The same with no tool on the flange | `stopped_on_the_way`, `led_out_taking`, `led_out_putting_back`; at each degree from locked to past the edge `out_from_each_degree_straight`, `out_from_each_degree_turned`, `out_with_no_tool_seated`. That the checks would see a program that takes the switch's word: `trusts_where_the_switch_is` |
| 20 | **The 48 V die with the ring half turned** | the arm presses on the holder with up to 220 N until its brakes hold. The ring stays where it is | the control board, once there is power again | "lead out" works, as above. Where the ring does not open to its end it is shut again, and the tool comes along firmly on. The arm has sunk by then, and lies on the tool up to 1 mm beside its place and 1.3° askew. So it goes to its place first and presses the balls into their seats, before it turns the ring | `power_dies_taking`, `power_dies_putting_back`, `power_dies_beside`, `power_fails`; tried besides: 48 cuts at four places of the holder, eight at the touch probe's |
| 21 | **The tool is gone from the flange, and its ring was never open** | that cannot be with a whole lock: up to 5.8° the heads hold | the control board: the tool's wire is open, and the ring's switch never said "open" | "lead out" goes up from the holder and no further, and asks somebody to look. No tool gets power | `out_when_the_tool_vanished` |
| 19 | The computer hangs, or its wire breaks | as with the emergency stop | the control board, or the program | stops. "Lead out" works | `cut_off` |

### Noticed, and put right by the arm

![22  The holder is up to 1 mm off](pictures/tool-change/what-if/one-mm-off.png)

![23  The holder is 2 mm off, and a tool is to be taken](pictures/tool-change/what-if/misses-the-mouths.png)

![24  A waiting tool was knocked](pictures/tool-change/what-if/knocked.png)

![25  J6 stops with the heads not over the edge](pictures/tool-change/what-if/not-over-the-edge.png)

![26  The ring opens 1 to 3° too little](pictures/tool-change/what-if/one-head-caught.png)

![27  The tool does not lie down in its recess](pictures/tool-change/what-if/lies-too-high.png)

![28  The arm comes with its ring shut](pictures/tool-change/what-if/comes-shut.png)

![29  The holder is empty](pictures/tool-change/what-if/holder-empty.png)

In all of these the tool ends up safe, on the arm or in its holder, and the arm goes back to its resting pose.

| | What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|---|
| 22 | **The holder is up to 1 mm off, whichever way, and turned by 0.8° as well;** or 1 mm off and 0.7 mm too high, or 0.5 too low | the lever ends have 2 mm of air to the studs and go down between them. The recess and the bevelled mouths draw tool and arm together. [`mechanics.md`](mechanics.md) promises the same | nothing, and nothing has to | changes the tool as usual. The holder is pressed with up to 200 N, the touch probe's straight down with up to 290, as J4 gives way there under J6's push | `off_sideways`, `off_and_turned`, `off_and_too_low`, `up_to_the_studs`; besides, all 81 tries with each of the three tools in 27 positions, and all 32 with the turn, with the hotend and the touch probe |
| 23 | The holder is 2 mm off without a turn, or turned by 2° alone, and a tool is to be taken | 2 mm off, the screw heads miss their bevelled mouths, by the drawing. Turned by 2° the one way, a lever end meets a stud | something is in the way; or the end comes 1° too early, or a knock is felt | mostly goes up again without the tool; after a knock it stops, and "lead out" works. To some sides it takes it all the same. The simulator has no mouths: it takes the touch probe at 2 mm to three sides of four, and at 2.5 mm to none | one try each |
| 24 | A waiting tool was knocked | it creeps by 0.7 mm at most in its recess | nothing, and nothing has to | takes it as usual | `knocked_as_it_waits`; further than that is not tried |
| 13 | **The ring jams half way** and turns back | the heads stand on the ramps, still pulled by the springs | the end comes too early | turns the ring back, and says at how many degrees it stopped | `ring_jams` |
| 25 | **J6 stops with the heads not over the edge,** 3.5° short of locked or more | the tool is held with full force, but without a latch: the heads stand on the edge of their seats or on the ramps | the end comes too early. The switch under the ring says so too, if it was set right. The checks take one that was set wrong, as J6 has to notice it alone | turns the ring back and leaves the tool. If the ring was being shut again after a jam, it stays at the holder and says so | `heads_on_the_edge`, `ring_jams`. That a ring which does shut is taken for shut, at turned holders too: `shuts_at_any_holder`, `jams_at_a_turned_holder`. That the checks would see a program that trusts such a switch: `trusts_the_switch` |
| 25 | **The arm is stopped just before the ring is shut,** and then led out | the same | "lead out" does not believe the switch alone either: J6 presses the ring to its end first | takes the tool along with its ring shut. If the end does not come, see "The ring does not shut any more" above | `leads_out_only_shut` |
|  | **The arm is asked to change to the tool that is on,** and has not felt its ring: put on by hand, moved out of its holder by hand, or the program has started anew since | the ring may stand on the edge or in its seats | the program knows which tool's ring it has felt shut, and forgets it when the ring opens or the control board falls silent | puts it into its holder and takes it anew, in half a minute. If the switch turns out to stand wrong, the tool stays there | `on_and_in_its_seats`, `on_and_on_the_edge`, `felt_once_is_enough` |
| 26 | **The ring opens 1 to 3° too little** | from about 1° on one head may stay caught while the other two are free, and the tool drops on their side. From 2° on all three are held | the way between the ring's two felt ends is too short. Where the end was felt would not tell it: a turned holder moves that by as much | goes down onto the tool again, as when it takes one, shuts the ring and brings the tool back | `caught_head`, `ring_not_quite_open`. That a ring which does open is taken for open: `ends_hardly_short`, `off_and_turned`. That the checks would see a program that takes any end: `takes_any_end` |
| 26 | **The arm is stopped as the ring is all but open,** and then led out | the same | "lead out" does not take that for open either | goes down onto the tool, feels both ends and opens the ring to the last degree, then leaves the tool | `caught_and_stopped` |
| 27 | **The tool does not lie down in its recess** | the flange meets it too soon | it is felt 4 mm too high | goes up again without it | `something_in_the_way` |
| 28 | The arm comes with its ring shut, or half shut | the ring meets the heads 7 mm over the tool's place, before a lever end can meet a stud | something is in the way, and no tool is felt | goes up again, having pressed with 65 N, and with 165 at the touch probe's holder | `something_in_the_way`, `ring_half_shut` |
| 29 | **The holder is empty** | the flange meets nothing | no tool is felt | goes up again | `nobody_in` |
|  | **The wrong tool lies there** | it locks like any other | each tool has its own resistor | opens the lock again and leaves it, without having given it any power | `wrong_tool` |
|  | **The touch probe reads like another tool:** its contact is worn, or it presses on something as all power comes back | nothing | the wire reads a tool that has a board of its own, and no board answers | gives it its 48 V once, to ask. Then takes no path for it, not by hand either, and has somebody look which tool it is and take it off by hand | `sim/tool_check.py`, `says_who_it_is` |
|  | **J6's higher torque limit is not taken back** | nothing yet. A tool that is stuck later could be twisted off its balls | the control board reads the limit back | no other joint moves before J6 is weak again. Forgotten, it ends by itself after 10 s; if J6 does not obey, the arm stops | `sim/limits_check.py`, `lock_ring` |
|  | The hotend is still hot, or has a short | nothing | its sensor; the switch of its supply | does not take a hot one off; puts one with a short back | `too_hot`, `no_power` |

## Getting a tool out by hand

- **With power:** "lead out", for every case above where it works.
- **The ring cannot be turned by hand at a holder.** The lever ends stand between the studs, lower than their tops, and J6 or its brake holds the flange. The arm's message says so, and asks for "lead out" first (`stays_jammed`).
- **Without power, or when "lead out" refuses,** the holder has to go, not the tool. With the plate's edge jammed in front of the holder: case 7 above. With the tool sitting in the holder, by the drawing and **not tried:** hold the tool. Undo the two M8 on top of the holder's plate and the foot's bolts in the bench, and take the foot away with its posts. Lower the plate until the studs are clear of the ring, and draw it away from the arm.
  Now the ring is free: squeeze a lever end against its rest on the flange. The tool comes off at once.

## What the simulator leaves out

- **The ring's own way along the screws,** 0.5 mm. So it cannot show a lever end slipping over a stud.
- **The bevelled mouths** for the heads, and every wire.
- **Tolerances:** all parts have their drawn sizes. What touches in a change, holder, tool plate, ring and flange, is held against the parts' own files (`python sim/shapes_check.py`). What hangs under a tool's plate, a tool's plugs and its camera are plain boxes.
- **Real friction and wear.** 0.08 to 0.15 is assumed. How the lock wears is in [`lock-contacts.md`](lock-contacts.md).
