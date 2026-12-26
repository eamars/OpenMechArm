# How a tool is locked in and out

What the lock does at a tool's holder, step by step, and what happens when something is not as it should be. Why it is built this way is in [`mechanics.md`](mechanics.md), "The tool mount" and "Changing tools".

**Nothing here has been built or measured.** The pictures are the drawn parts, standing where the simulator had them while the arm's own program changed the hotend. Forces come from sums, with a friction that is assumed.

## The parts

![The lock in its holder, cut open; its ring, the arm's half, the tool's half and the holder's plate, each alone](pictures/tool-change/parts.png)

- **The tool's half** is a plate with three balls and three shoulder screws. The arm's half is the flange with six rollers, the lock ring and its springs.
- **The balls place the tool, the ring holds it.** The springs push the ring away from the tool, and the ring takes the three screw heads with it.
- **The holder has nothing that moves:** a recess the tool lies in, and four studs that keep the ring from turning.

## The way of a head

![One head on the ring, cut along its way, with what holds the tool at each angle](pictures/tool-change/way-of-a-head.png)

The whole lock is this one line, three times round the ring. J6 turns the flange and the tool by 30°, the studs hold the ring, and so each head moves along it.

- **The latch is 0.2 mm.** To open, the heads have to climb out of their seats, against 463 N. That takes 90 to 132 N at a lever end.
- **The 24 V go off by 4°,** while the tool is still held as firmly as before.
- **On the ramps, between 16° and 25°, friction alone keeps the ring where it is.** The least that is assumed, 0.08 on each side of the ring, is just enough. Below 0.07 the springs would push the ring open from there. How friction changes as ring and heads wear in: **waits** for the look at every contact, as said under "What if".

## Putting a tool back

As a film: `out/film/tool-change-putting-back.mp4`, 19 seconds, the turning six times slower than it is. [`film/`](../film/README.md) says how both films are made.

![1](pictures/tool-change/back-1.png)

The arm slides the tool in 5.5 mm higher than it will lie, so the lever ends pass over the studs.

![2](pictures/tool-change/back-2.png)

It goes down until 1.7 mm are left: each lever end now stands between two studs, and the 24 V are switched off.

![3](pictures/tool-change/back-3.png)

J6 turns, the ring stands still, and the heads climb the 0.2 mm out of their seats.

![4](pictures/tool-change/back-4.png)

The heads run down the ramps. Until 25° the springs still pull.

![5](pictures/tool-change/back-5.png)

At 28.5° the heads are over the keyholes, and the tool drops the last 1.7 mm by its own weight.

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

J6 turns the other way, and the ramps pull the heads back against the springs.

![4](pictures/tool-change/take-4.png)

The heads pass the edge.

![5](pictures/tool-change/take-5.png)

They drop 0.2 mm into their seats. J6 feels that the ring turns no further, and goes back until the lever ends are free.

![6](pictures/tool-change/take-6.png)

The arm asks which tool it is, gives it the 24 V and goes up by 5.5 mm.

![7](pictures/tool-change/take-7.png)

It draws the tool out over the studs.

## What if

Each case was tried in the simulator with the arm's own program, or calculated. The last column says what stands behind the line: a check that `check.py` repeats, a sum, or **one try** that nothing repeats.

- Checks without a file are in `python sim/change_check.py`. One alone: `python sim/change_check.py wrong_tool`.
- **Waits** stands where it matters how much a contact bears or how it wears. Every contact of the lock is being gone through one by one, its stress, its wear and its materials; until then this page gives no figure for it.
- "Lead out" is the command for a person after a stop in the middle of a change: it brings the arm out of the holder, with the tool if it is firmly on, else without it.

### Not noticed, or not proven

| What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|
| **One head stays caught as a tool is put back,** the other two are free | the tool hangs askew on one screw | **not noticed.** The "tool present" pin loses touch at 0.9 mm, as if the tool were gone | depends on which head. With one of them it **carries the tool off, hanging**, and calls the change done. With the other two a joint falls behind and the arm stops at the holder | one try for each head |
| **A tool is changed by hand in the middle of a job,** and its ring is not pressed to its end | the tool is held with full force, but the heads stand on the edge of their seats, almost without a latch | **not noticed.** The switch under the ring shuts from 4° on, and the seats end at 2.3° | the job goes on with it: to feel the ring the arm would have to take the tool to its holder, past the print. Should the ring creep open later, the 24 V go off and the arm stands within 0.51 s, the tool still held | nothing; the later stop: `sim/tool_check.py`, `comes_loose` |
| **A holder stands 1 mm too low** | an open ring lies 0.5 mm further back, and the studs then cover 0.1 mm of its edge instead of 1.1. A lever end may slip over its stud | nothing before it slips. Then J6 feels no end | in the simulator the change goes well, but there the ring does not move back. **Not proven,** and `mechanics.md` promises 1 mm in every direction | the drawing's heights only |
| **A spring stack is broken** (after how many changes that may happen: **waits**) | one ball is hardly pressed any more. It lifts at 0 to 0.7 N·m; the heaviest tool asks for 3.3 | **not noticed** | works on with a tool that is not firm | `film/lock.py sums` |
| A spring stack is a third weaker | a ball lifts at 4.8 N·m, still enough | not noticed | works on, rightly | `film/lock.py sums` |
| **A grain lies under a ball** | up to 0.3 mm thick the lock shuts over it. The tool's end, 100 mm out, is then up to 0.5 mm off. Whether it leaves a dent in ball or roller: **waits** | **not noticed.** Thicker, the springs are flat, the ring stops short, and that is noticed | works on, that much off | `film/lock.py sums` |
| **A chip lies in the recess, on the one side** | the tool lies askew in its holder | **not noticed when it is put back.** The next time it is felt as a knock | next time it stops in the middle of locking, and "lead out" fails as well: somebody has to free it | one try, 1 mm and 2 mm |
| **The 48 V die as the tool slides in,** before it is over its recess | the arm sinks by 28 mm until its brakes hold, and the wrist lands on the holder's plate with about 800 N. The lock stays shut. What the blow does to plate and wrist: **waits** | the control board, once there is power again | "lead out" refuses, as the arm no longer stands where a tool belongs. Moving it joint by joint is **not tried** | one try |

### Noticed, but somebody has to help

| What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|
| **A lever end comes down on a stud:** the holder is 1 mm nearer to the arm and turned by 0.8° as well, or it is 2 mm off | together that uses up the 1.6 mm of air. The ring lies on the stud and turns with J6, so nothing opens. The tool stays firmly locked. What the edges take from it, pressed with up to 164 N: **waits** | J6 feels no end | stays at the holder and holds the tool. **"Lead out" refuses too.** With the holder 2 mm off to some sides it brings the tool back instead, or does not find it the next time | `lever_on_a_stud`, `too_far_off`; "lead out": one try |
| The holder is 2 mm too high or too low | the tool meets the plate as it slides in or goes down, with up to 160 N. The marks it leaves: **waits** | a joint falls behind, or the tool's sensor feels a knock | stops there, the tool on. "Lead out" works, but refuses at a holder that is too high when the program has started anew since the tool was taken | `too_far_off`; "lead out": one try |
| **The holder is full** | the tool meets the one that lies there, 5 mm over its place | the tool's sensor feels a knock | stops there, the tool on. "Lead out" works | `another_lies_there` |
| The ring jams and does not turn back | J6 pushes with all it has. The ring takes it: 285 of 355 MPa in bending. The heads on their ramps, the lever ends on the studs: **waits** | the end comes too early, both ways | stays at the holder and holds the tool | `stays_jammed`; `CAD/tool_mount.py` |
| A chip lies in the recess, on the other side | the tool cannot turn with J6 the whole way, and the ring jams at 24° | the end comes too early, both ways | stays at the holder. **"Lead out" refuses** | `chip_in_the_recess`; "lead out": one try |
| The studs do not hold the ring | the ring turns with J6 | J6 feels no end | stays at the holder and holds the tool | `no_end` |
| **The lock is open, but the tool sticks to the flange** | it comes along as the arm rises | the pin still feels it after 3 mm | lowers it again and waits over the holder. A program that does not look is stopped by the control board after 28 mm | `hangs_on` |
| **The ring's switch is stuck shut** | nothing: the lock works | the tool is gone, and the ring was never seen to open | stands over the holder, gives no 24 V and goes nowhere until somebody has looked | `switch_sticks`; `sim/tool_check.py`, `ring_switch_sticks` |
| **Emergency stop with the ring half turned** | the arm brakes and stands. The ring stays where it is: friction holds it, and the tool lies in its holder or still hangs on its heads | the control board | does nothing by itself. After the reset "lead out" works, but for the gap in the next line | `stopped_on_the_way`, `led_out_taking`, `led_out_putting_back` |
| **The 48 V die with the ring half turned** | the arm presses on the holder with up to 280 N until its brakes hold. The ring stays where it is | the control board, once there is power again | "lead out" works. **It refuses when the ring is only just opening,** at 3.5° | `power_dies_taking`, `power_dies_putting_back`, `power_fails`; the refusal: one try |
| The computer hangs, or its wire breaks | as with the emergency stop | the control board, or the program | stops. "Lead out" works | `cut_off` |

### Noticed, and put right by the arm

In all of these the tool ends up safe, on the arm or in its holder, and the arm goes back to its resting pose.

| What if | In the metal | What tells the arm | What the arm does | Rests on |
|---|---|---|---|---|
| The holder is 1 mm off to any side, or 0.7 mm high | the recess and the bevelled mouths draw tool and arm together | nothing, and nothing has to | changes the tool as usual | `off_sideways`, `off_and_turned` |
| A waiting tool was knocked | it creeps by 0.7 mm at most in its recess | nothing, and nothing has to | takes it as usual | `knocked_as_it_waits`; further than that is not tried |
| **The ring jams half way** and turns back | the heads stand on the ramps, still pulled by the springs | the end comes too early | turns the ring back, and says at how many degrees it stopped | `ring_jams` |
| **J6 stops with the heads not over the edge,** 2.5° short of locked or more | the tool is held with full force, but without a latch: the heads stand on the edge of their seats or on the ramps | the end comes too early. The switch under the ring cannot tell: it has shut from 4° on | turns the ring back and leaves the tool. If the ring was being shut again after a jam, it stays at the holder and says so | `heads_on_the_edge`, `ring_jams`. That a ring which does shut is taken for shut, at turned holders too: `shuts_at_any_holder`, `jams_at_a_turned_holder`. That the checks would see a program that trusts the switch: `trusts_the_switch` |
| **The arm is stopped just before the ring is shut,** and then led out | the same | "lead out" does not ask the switch either: J6 presses the ring to its end first | takes the tool along with its ring shut. If the end does not come, it leaves the tool in its holder and says so | `leads_out_only_shut`, `leads_out_without_it` |
| **A tool is on whose ring the arm has not felt:** put on by hand, moved out of its holder by hand, or the program has started anew since | the ring may stand on the edge or in its seats | the program knows which tool's ring it has felt shut, and forgets it when the ring opens or the control board falls silent | a job does not begin with it, and says why. Asked to change to that tool, the arm puts it into its holder and takes it anew, in half a minute | `on_and_in_its_seats`, `on_and_on_the_edge`, `felt_once_is_enough`; `sim/tool_check.py`, `job_waits_for_its_tool` |
| The ring opens 3° too little | the heads are still caught | the end comes too early | turns the ring back and keeps the tool | `ring_not_quite_open` |
| **The tool does not lie down in its recess** | the flange meets it too soon | it is felt 4 mm too high | goes up again without it | `something_in_the_way` |
| The arm comes with its ring shut, or half shut | the ring meets the heads 7 mm over the tool's place, before a lever end can meet a stud | something is in the way, and no tool is felt | goes up again, having pressed with 125 N | `something_in_the_way`, `ring_half_shut` |
| **The holder is empty** | the flange meets nothing | no tool is felt | goes up again | `nobody_in` |
| **The wrong tool lies there** | it locks like any other | each tool has its own resistor | opens the lock again and leaves it, without having given it the 24 V | `wrong_tool` |
| The ring's switch never closes | nothing: the lock works | the ring turned all the way, but does not read as shut | opens the lock again and leaves the tool | `switch_never_shuts` |
| **J6's higher torque limit is not taken back** | nothing yet. A tool that is stuck later could be twisted off its balls | the control board reads the limit back | no other joint moves before J6 is weak again. Forgotten, it ends by itself after 10 s; if J6 does not obey, the arm stops | `sim/limits_check.py`, `lock_ring` |
| The hotend is still hot, or has a short | nothing | its sensor; the 24 V switch | does not take a hot one off; puts one with a short back | `too_hot`, `no_power` |

## Getting a tool out by hand

- **With power:** "lead out", for every case above where it works.
- **The ring cannot be turned by hand at a holder.** The lever ends stand between the studs, lower than their tops, and J6 or its brake holds the flange. The arm's message says so, and asks for "lead out" first (`stays_jammed`).
- **Without power, or when "lead out" refuses,** the holder has to go, not the tool. By the drawing, and **not tried:** hold the tool. Undo the two M8 on top of the holder's plate and the foot's bolts in the bench, and take the foot away with its posts. Lower the plate until the studs are clear of the ring, and draw it away from the arm.
  Now the ring is free: squeeze a lever end against its rest on the flange. The tool comes off at once.

## What the simulator leaves out

- **The ring's own way along the screws,** 0.5 mm. So it cannot show a lever end slipping over a stud.
- **The bevelled mouths** for the heads, and every wire.
- **Real friction and wear.** 0.08 to 0.15 is assumed. The heads will rub a track into the ring. How deep, and what is left of the 0.2 mm after many changes: **waits**.
