# What can go wrong, and the rules that follow

**This is not an arm to work beside.** It is geared 100 to 1 and does not give when it hits.

The figures behind the rules below are printed by `python sim/supply.py` and `python sim/dynamics.py crash`.

## Rules for running it

- Nobody within 1.2 m while it moves at speed. With anyone nearer: 0.15 m/s at most, and never a hand between the arm and the bench.
- First runs with a hold-to-run button: let go, and it stops.
- After any stop it stays still until someone resets it on purpose.
- **Know how to free a trapped hand before the first run.** With the power off the brakes keep the arm pressed on it. While there is power, the arm backs off 10 mm after a crash.
- The elbow is a pair of scissors: the forearm passes the upper arm 1.5 to 3.5 mm away.
- Joint housings can get hot enough to burn.
- **Powder and a hot hotend never share the bench.** The controller does not heat a hotend while the powder job is loaded. Sweep up spills, earth the arm and the trickler together.

## One speed rule

**The tool moves at 0.15 m/s at most, unless the simulator has tested that very path.**

- It is one number that holds whichever joints turn: over 25 poses and 6,250 mixes of all six joints a crash at that speed loads a joint to 0.4 times what it may
  take as a rule, and to 1.09 times at worst. It is the same number as with a person near.
- A crash at the joints' full set speed costs a joint: the hardest push comes long before the arm can stop, so nothing it does afterwards helps.
- A lower limit in the drives was tried and dropped: printing with a leaning nozzle needs quick joints while the tool hardly moves.
- A soft piece between flange and tool was dropped: it would spoil a print and the speed rule makes it unnecessary.

## The emergency stop, in two steps

1. The button tells the controller to brake to a halt under power.
2. Half a second later a timer relay cuts the safety line, then the 48 V, whatever the software does.

- **A plain cut lets the arm fall** until the brakes bite, about 0.15 s: some 45 to 115 mm at the tool, and 145 mm if the base was turning fast.
- **The safe-stop input of the joints (STO) is not trusted alone.** A setting can switch it off, and EYOU's papers disagree on how it ships. The controller refuses to start if it is off.
- **The controller stops all joints when any one reports a fault or goes silent.** A broken safety wire only stops the joints behind the break.

## The 48 V line

| What happens | Without help | What stands against it |
|---|---|---|
| **Braking lifts the line.** A joint that slows down works as a generator | above 55.2 V the supply may switch off and stay off; at 60 V every joint lets go and closes its brake on a moving arm | a diode behind the supply, and a braking switch into 5 Ω: on at 54 V, off at 52 V |
| **The mains goes** | the arm drops | a UPS in front of the supply (owner, 2026-12-23): line-interactive, true sine, 10 ms at most, 2000 VA, a USB port. The supply bridges that gap by itself |
| **The joints pull more than the supply gives** | the line falls in milliseconds | all six torque and speed limits together stay under what the supply gives. When one is raised in `arm/arm.toml`, that sum is done again |
| **The supply dies, a fuse blows, a wire breaks** | one drop, no joint lost | accepted |

- **On the UPS as well:** the 24 V supply of the safety line, and the computer. **Not on it:** a hot plate, lights, screens.
- **Pulling the wall plug no longer makes the arm dead.** The main switch behind the UPS does.
- **Two tests at every start:** the braking switch is tried and the line has to dip; and with the line a little above the supply, nothing of that may show on the supply's side of the diode.
- **The braking resistor carries a thermal cut-out:** a switch stuck on would put 460 W into a 50 W part.
- **Capacitors on each T board: 22 to 220 µF.** More would keep the arm running after an emergency stop.

## Avoiding a crash

| Layer | Today |
|---|---|
| Every job's path runs in the simulator with the true shapes | exists |
| The test knows what is on the bench today, the growing print included | missing |
| The controller tests again while it runs, one stopping distance ahead | missing: there is no controller yet |
| The speed rule | missing, the same |
| Turn, speed and torque limits in the joints, then the hard stops | in `arm/arm.toml` and in the metal |

Senses worth trying on the first joint: position error, motor current, and the gap between a joint's two encoders, which shows a push as twist in the gear.

## Where the design is weak

1. A crash at speed costs a joint, which takes two months to replace.
2. One 48 V line for everything.
3. Stiffness. It also makes a slow crash cheap.
4. Screwed joints hold by friction alone. After a hard knock the zero is found again with the zero pins.
5. Wires that turn with the joints. The wrist's are made to be changed.
6. The arm cannot feel: there is no force sensor.
7. Everything rests on one maker's figures and firmware.
8. With the power off the arm cannot be moved.
