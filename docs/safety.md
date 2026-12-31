# What can go wrong, and the rules that follow

**This is not an arm to work beside.** It is geared 100 to 1 and does not give when it hits.

The figures behind the rules below are printed by `python sim/supply.py` and `python sim/dynamics.py crash`.

## Rules for running it

- Nobody within 1.2 m while it moves at speed. With anyone nearer: [0.15 m/s](../arm/buses.toml "path untested") at most, and never a hand between the arm and the bench.
- First runs with a hold-to-run button: let go, and it stops; so it does when the hand clenches.
- **Whoever gives the arm its commands holds that button in the other hand, and nobody else commands it.** Only they know what the arm should do next, so they are the first to see it do something else, and the hand that stops it needs no word from anybody. A second person watches from outside the 1.2 m, the emergency stop in reach, and calls out. When the computer changes hands, the button is let go first and goes with it.
- **The plug with the two bridges takes that button's place only for a job with nobody in the room.** Whoever comes in stays 1.2 m away, or presses the emergency stop first.
- After any stop it stays still until someone resets it on purpose.
- **To switch off: the arm to its rest pose with "Park it" on its page, then the stop button, then the main switch.** At rest the shoulder's brake holds 10 to 16 N·m, stretched out with 2 kg it is 50. The button brakes the arm and shuts its brakes before the power goes; the switch alone lets it fall.
- **Know how to free a trapped hand before the first run.** Every stop ends with the brakes shut, and they keep the arm pressed on it: nothing moves back by itself, and the joints have no lever to open them. **It takes a second person:** power back on, one holds the arm, which falls, the other opens the brakes on the arm's page, "Open a brake by hand" ([how](joints.md#a-brake-opened-by-hand)). Somebody alone is not freed that way. **Does the arm stand there still switched on, it has not noticed the hand:** then a step up on its page frees it, and the stop button does not. What stays on the hand is [80 to 154 N](developments_plans/ADR-018-v3/dfmea-review/pinned.py "what is left"), by simulation ([`dfmea.md`](dfmea.md#the-arm-at-work), W2). Without power only force is left: for its own arms EYOU says 700 N or more, which may damage a joint ([`joints.md`](joints.md)).
- The elbow is a pair of scissors: the forearm passes the upper arm 2.5 to 4.5 mm away, bare metal, and nearer still with the skin on. No finger goes in between, but one that lies on the edge of a bar is sheared off by the other.
- Joint housings can get hot enough to burn.
- **Take a tool off only while the arm stands on its brakes, and hold it before you open the lock ring:** the ring has no catch, some 46 N at one of its lever ends can be enough, and the tool comes off at once ([how](mechanics.md#on-and-off-by-hand)). The tool's power goes off by itself; the 48 V in the arm stay on.
- **When the arm says that its shoulder's zero is in doubt, take its tool off, not only the load, before you switch it on weak.** The shoulder has little more than half its torque then. Stretched out the arm holds itself and 1 kg on its flange, so any one of our tools without a load. With 2 kg it sinks by 7°, 72 mm at the tool, until the brake holds it, with 2.7 kg by 13°, 139 mm. **If the board behind the shoulder or the one on the upper arm is silent, it has only half,** and stretched out level it holds itself and 0.35 kg: the hotend sinks. The plain "switch on" is refused and leaves the brakes shut; "switch on weak" is a command of its own that only a person gives. All this is simulated only (`python sim/limits_check.py`).
- **Powder and a hot hotend never share the bench.** No program keeps them apart yet, so whoever sets up the bench does: the powder is put away before a print, and the hotend is cold before the powder comes out. Sweep up spills, earth the arm and the trickler together.
- **The earth is measured again after any work in the power box or at an earth lug,** before the power comes back: under 1 Ω from the earth pin of the box's mains plug to the arm's last lug. A broken one shows nowhere, and with it the next fault puts 230 V on the arm.

## One speed rule

**The tool moves at [0.15 m/s](../arm/buses.toml "path untested") at most, unless the simulator has tested that very path.**

- It is one number that holds whichever joints turn: over 25 poses and 6,250 mixes of all six joints a crash at that speed loads a joint to 0.4 times what it may
  take as a rule, and to 1.09 times at worst. It is the same number as with a person near.
- A crash at the joints' full set speed costs a joint: the hardest push comes long before the arm can stop, so nothing it does afterwards helps.
- A lower limit in the drives was tried and dropped: printing with a leaning nozzle needs quick joints while the tool hardly moves.
- A soft piece between flange and tool was dropped: it would spoil a print and the speed rule makes it unnecessary.

## The emergency stop, in two steps

1. The button, the hold-to-run grip and the heat switch on the braking module each open the safety relay's two quick contacts. The control board reads them and brakes the arm to a stand under power, onto its brakes.
2. Half a second later the relay cuts the 48 V, by two contactors in a row, whatever the software does. The hot tool's 24 V go already in step 1, if nothing in their circuit is broken ([what if](electrics.md#the-power-box)).

The circuit is in [`electrics.md`](electrics.md). `python sim/stop.py` breaks each of its parts in turn: within 0.7 s of the button the arm has lost its drive, every time, and it never starts again by itself.

**The half second is enough, and the arm does not fall.** All of this is simulated, with the relay's times at their worse end: the warning 15 ms late, the cut a tenth early (`python sim/limits_check.py`, `python sim/change_check.py`).

| Seconds after the button | At a joint's top speed, 2 kg in hand | As a tool slides into its holder |
|---|---|---|
| The last joint stands, and its brake is told to shut | 0.22 | 0.09 |
| The last brake holds | 0.37 | 0.24 |
| The 48 V goes, at the earliest | 0.45 | 0.45 |
| **To spare** | **0.08** | **0.21** |

- **It rests on the brakes' time.** EYOU says "approximately 150 ms"; up to 230 would do. The bench has to measure it. A joint that stops shuts its brake as soon as it stands and holds against it for 0.3 s more (0x2114), so there is no setting to gain time with, and the relay needs no longer delay.
- **If the control board hangs in that moment, the arm does not fall either:** each joint misses the board's beat after 0.05 s and brakes by itself. If the board's first processor drives on in spite of the button, the second, which reads the two contacts at pins of its own, shuts the joints' lines 14 ms after them, and the brakes still hold in time.
- **The control board wants to see the button work before it lets the arm be set up:** both contacts open, and then shut, after every start of the board and at every stop. One that is stuck, or whose wire touches 24 V, is found that way. So the computer is switched on first, then the button and reset. A broken wire reads as "stop".
- **A plain cut lets the arm fall.** The brakes bite after about 0.15 s, with the tool 45 to 115 mm away by then, 145 if the base was turning fast. Then they slip until they have caught the arm. Stretched out with 2 kg the tool comes to stand after 110 to 190 mm, after 190 to 300 if the shoulder was going down at half its speed, and at its full speed it may go to the front stop. At work, with the tool down, it is 20 to 40. All of it is simulated (`python docs/developments_plans/ADR-018-v3/spring/fall.py`), with brakes like those in Harmonic Drive's joints of the same size, 61 to 90 N·m at the shoulder; EYOU gives no figure. **So no hand belongs between the arm and the bench while it is switched on, also when it stands still.** Such a cut is left for what gives no warning: the 48 V supply dies, the main fuse blows, the trunk breaks, or somebody turns the main switch off while the arm is on.
- **The joints' own safe-stop input (STO) is not used:** no wire for it runs through the arm. It is switched off in each joint's settings (0x253B at 0), and the controller reads that back at every start. EYOU's manuals forbid that in operation ([`joints.md`](joints.md)); should a joint not run so, [the wiring plan](developments_plans/ADR-013-v2/wiring.md#4-the-safety-line-is-out) has two ways back.
- **At the start of each session the button is pressed once, let go, and reset pressed: the lamp in the reset has to go out, and to light again.** It goes out even when only one of the button's two contacts opens, as after a crushed cable. But then it does not light again: the safety relay takes it for a fault when only one of its two inputs goes off, and starts only once both have been off (Omron's instruction sheet, "Fault Detection"). Either stop contactor or the supply relay, once stuck, keeps it dark too. So with a lamp that stays dark nothing is used until the reason is found. That one crushed cable cannot take both contacts is why each has a cable of its own.
- **One fault in the power box does not show at the reset: the two wires that switch the 48 V supply on touch each other,** or its small plug is the one it came with. The supply then runs all the time. The button still works, as the two stop contactors cut the 48 V as fast as ever. But one of the three ways to take the power is gone, and a contactor closes onto a live line at the next reset, with a spark.
  - **The control board finds it before the arm moves again** (`python sim/stop.py`, last column). In the last moment before the reset, while both quick contacts say "stop", it reads "48 V is there". If the 48 V are still there, it does not set the arm up, and the page says what to look at: the two wires that switch the supply, and its small plug, CN50. If the signal does not come after the reset, it does not set the arm up either, so a broken wire cannot hide the fault.
  - **What it does not do:** it cannot refuse the reset itself, which is wired; it stops no arm that is at work; and it looks only from one stop to the next. Only the first processor reads the signal, not the watch.
  - **A reset sooner than about 1.5 s after a stop** finds the 48 V still there and is refused in the same way: press the button once more, wait five seconds, reset.
- **After a stop, five seconds before reset.** Two resistors empty both sides of the stop contactors in that time.
- **The controller stops all joints when any one reports a fault or goes silent.**
- **Our own boards on the arm can ask for a stop too** (in simulation: `python sim/boards_check.py`). None of the stops above hangs on them, and the arm can be set up without the base's T board or the forearm board. Without the one behind the shoulder or the one on the upper arm nobody can tell whether the shoulder's zero is right: then only a person can switch it on, weak. Without the forearm board nobody can tell the elbow's either, and the arm goes all the same: the elbow's stops hold all that its motor can push ("Avoiding a crash", below).
  - A knock while the arm moves, [50 mm/s](../arm/buses.toml "own knock") of speed lost within 8 ms at one of the boards, stops it at once. Speed and not g: a hard thing touched slowly on purpose gives up to 1.6 g. If the controller's first processor drives on, the second shuts the joints' lines 50 ms later. **It is no protection for a person:** somebody who can give way is pushed aside without the arm noticing, and a pinned hand is noticed only when it is already squeezed with [126 to 343 N](developments_plans/ADR-018-v3/dfmea-review/pinned.py "the most it gets"), or not at all if the move ends within 2.5° of the touch. That protection is the hold-to-run grip and the emergency stop.
  - A sensor at [70 °C](../arm/buses.toml "own hot") or more, a sensor that breaks, or a board silent for 0.3 s, brings the arm to a stand on its path, then onto its brakes. Set up again, the arm goes without a broken sensor, and the computer keeps showing it.
  - These limits are first values, for the bench to settle. They stand in `arm/buses.toml`, "own".

## The 48 V line

| What happens | Without help | What stands against it |
|---|---|---|
| **Braking lifts the line.** A joint that slows down works as a generator | above 56.6 V the supply may switch off and stay off; at 60 V every joint lets go and closes its brake on a moving arm | a braking module that burns off what lifts the line above 54 V, and a diode behind the supply |
| **The mains goes** | the arm drops | a UPS in front of the supply (owner, 2026-12-23): line-interactive, true sine, 12 ms at most, 1350 VA, a USB port. The supply bridges that gap by itself. Once the battery is empty the arm falls all the same: that the arm goes to rest before is still [to do](todo.md) |
| **The supply gets too hot** | the 48 V goes, and comes back by itself when it has cooled | the controller hears it from the diode module, and waits for a person |
| **The joints pull more than the supply gives** | the line falls in milliseconds | all six torque and speed limits together stay under what the supply gives. When one is raised in `arm/arm.toml`, that sum is done again |
| **The supply dies, a fuse blows, a wire breaks** | one drop, no joint lost | accepted, in a tool change too (owner, 2026-12-28) |

- **On the UPS as well:** the two 24 V supplies in the box, and the computer. **Not on it:** a hot plate, lights, screens.
- **Pulling the wall plug no longer makes the arm dead.** The main switch behind the UPS does.
- **The UPS is tried with the switch at the wall, never by pulling the plug.** The plug is also the earth of UPS, box and arm. With it out and the UPS running, a first fault to the metal shows nothing, and a second one can put 230 V on a person.
- **If the braking module dies,** the clamp at the arm's foot burns off what braking lifts above 56 V, and the control board tries the clamp before every start ([its page](../Hardware/boards/clamp/README.md)). The module itself is tried once, on the bench, with the supply's knob.
- **Two heat switches on the braking module stop the arm.** A module stuck on burns 230 W for as long as the supply is on, and no fuse blows at that.
- **Capacitors on each T board: 22 to 220 µF.** More would keep the arm running after an emergency stop.

## Avoiding a crash

| Layer | Today |
|---|---|
| Every job's path runs in the simulator with the true shapes | exists |
| The test knows the growing print | exists for whole jobs: each path is tried against the print as it stands by then, before it is sent (`python sim/job_check.py`) |
| Something looks after the arm while it runs | the whole path is tried beforehand, and a second processor compares the arm with it as it moves (simulated only, `python sim/watch_check.py`; [ADR-003](developments_plans/ADR-003-who_controls_what/README.md)) |
| The speed rule | exists in simulation: the control board refuses an untried path that moves the elbow, the tool's face or its tip faster than 0.15 m/s (`python sim/bus_check.py`) |
| Turn, speed and torque limits in the joints, then the hard stops | the limits are in `arm/arm.toml`. The stops of base, shoulder and elbow hold a joint whose motor pushes on, by sum and within those limits. **The shoulder's needs its second, lower torque limit,** [33 N·m](../arm/arm.toml "J2 torque_limit_back") going down and, past upright, both ways: with the [66](../arm/arm.toml "J2 torque_limit") for lifting still on back there, its gear would get half as much again as it takes. So software reads the limit back on the way, and stops the arm if it is not there ([ADR-005](developments_plans/ADR-005-shoulder_stop/README.md)). Not covered by a sum: a power cut just before the elbow's stop. The bench decides that |

What is still missing here is in [`todo.md`](todo.md#5-when-the-controller-is-written).

Senses worth trying on the first joint: position error, motor current, and the gap between a joint's two encoders, which shows a push as twist in the gear.

## Where the design is weak

1. A crash at speed costs a joint, which takes two months to replace.
2. One 48 V line for everything.
3. Stiffness. It also makes a slow crash cheap.
4. Screwed joints hold by friction alone. After a hard knock a joint's zero is found again with its zero pin: the pin in, the arm on its brakes, then the command "take zero" ([`by_hand.py`](../Software/by_hand.py)). **The pin comes out again before the arm is switched on.** The arm cannot tell that it is in.
   - A joint that was found past its travel may have been turned in its seat by its stop. No job runs then until its zero pin has shown its zero, also after the power was off. A new control board asks for all six pins, unless the arm's computer knows the joints by their own numbers. Then a person's word is enough that nobody has set their zeros with the maker's program, with a look at the stripes behind J4 and J6. A joint that was in doubt stays so. Simulated only (`python sim/limits_check.py`).
   - **Not noticed:** a joint that met its stop while the control board had no power, unless it still stands past its limit when the arm is next set up. That is far-fetched, as the brakes are shut then: it takes something stronger than a brake, or a fall in the 0.15 s before the brakes bite.
5. Wires that turn with the joints. The wrist's are made to be changed.
6. The arm cannot feel a push: there is no force sensor. Its boards feel only a hard knock.
7. Everything rests on one maker's figures and firmware.
8. With the power off the arm cannot be moved.
