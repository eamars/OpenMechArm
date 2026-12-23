# 016: When things go wrong: the 48 V line, crashes, and the arm's weak points

- **Status:** study, 2026-12-23, gone through a second time the same day. Three things changed: the speed rule (it had summed one
  joint at a time), the soft piece (dropped), and where the capacitor bank sits. **The bank is open again:** the owner took it and then voiced
  a concern. Section 6 says where each other proposal is carried. Nothing in the CAD is changed by it.
- **Asked by the owner:** what if braking trips the supply and takes every joint with it; how to avoid a crash; how to make
  a crash cost less; where the design is weak.
- **Closed when** the owner has taken or dropped each proposal of section 6. Those taken become steps in
  [`009`](009-next-steps.md).
- Sums: `python sim/supply.py` (the 48 V line), `python sim/dynamics.py crash` (a crash), both in seconds.

## 1. The answers

| Question | Answer | What it asks of the design |
|---|---|---|
| Can braking trip the supply and take every joint with it? | **As bought, yes, on the bad side of two things nobody knows yet.** Then the supply switches off, the joints let go and their brakes close on a moving arm, and it starts within a few thousandths of a second. With the diode and braking module of [`010`](010-electrical-and-tool-interface.md): no | a diode, a capacitor bank of about 33 mF and a braking switch on the supply board, each tested at every start (section 2) |
| And the line falling instead of rising? | Pulling more than the supply gives drops the line in 1 to 3 ms. A break in the 48 V drops it in 9 ms. A driven stop and the brakes need 330 ms | the same bank gives 80 to 520 ms. The set torque and speed limits already keep the joints under what the supply gives |
| How hard is a crash? | **At the set limit of 75°/s the tool hits something hard with 350 to 760 N. That loads the first wrist joint's bearing or the shoulder's gear to 1.1 to 2.1 times what the maker allows in a blow, and 3.2 times with three joints turning.** Against something hard the three big joints can afford 35 to 45°/s one at a time, and about 23°/s all together | one speed rule in the controller: 0.15 m/s at the tool wherever the path has not been tested (section 4) |
| How is a crash avoided? | In layers. The first exists: every job's path is tested in the simulator. Three are missing: the growing print in that test, the same test in the controller while it runs, and the speed rule | software, when the controller is written. Nothing in the metal |
| Where is the design weak? | Ten places, ranked in section 5. First the crash above, then the single 48 V line, then stiffness | |

## 2. The 48 V line

### Braking lifts it

**A joint that slows down works as a generator.** The energy of everything that moves comes back onto the 48 V line and
lifts it, as water poured into a tank lifts its level. How high depends on how much comes and how big the tank is. The
tank is the capacitors on the line.

**The energy is small.** With every joint at its set speed limit and 2 kg at the flange, the moving arm holds up to 9.5 J. That
is a 2 kg bag falling half a metre. The arm's own weight adds more when the arm is coming down as it stops, so at most 16 J
come back.

| Every joint stops at once, in 0.2 s | Energy of motion | At most comes back | With the losses [`010`](010-electrical-and-tool-interface.md) assumes |
|---|---|---|---|
| from the set limits, 75°/s and 120°/s at the wrist | 9.5 J | 16.0 J | 0.1 J |
| from the joints' rated speed, 120°/s | 22.0 J | 31.8 J | 2.8 J |
| from their peak speed, 186 to 300°/s | 63.5 J | 79.4 J | 14.4 J |

The worst case is the stretched arm coming down to level as it stops. Only stops the arm can make count: inside every
joint's travel and above the bench.

**Two things decide whether that matters, and neither is known.**

- **How much is lost on the way.** With the losses 010 assumes, the six joints' own electronics and windings eat nearly all
  of it: 0.1 J of 16 reach the line. With no loss, all 16 J do.
- **How big the tank is.** EYOU does not give the capacitors inside a joint. Taken at 0.1 mF each, 16 J would lift the
  line to 236 V. It never gets there, because the joints let go at 60 V.

A design must not hang on either. So the rest of this section takes the bad side of both.

![How high the line goes against the capacitors on it](016/line-height.png)

### The chain the owner asked about

On the bad side, with the supply and joints wired straight together:

1. **1 ms:** the line passes 55.2 V. From there up the supply (Mean Well LRS-600-48) may switch itself off, and it stays
   off until the mains is switched off and on.
2. **2 ms:** the line reaches 60 V. Every joint alarms, lets go of its motor and closes its brake (manual, 2.2.3). Nothing
   drives the arm.
3. **About 150 ms later** the brakes bite, on a moving arm, which the maker warns against. Until then the arm falls: 35 to
   110 mm at the tool ([`007`](007-design-review.md) §6).

The first two times follow from the capacitors assumed. With 2 mF more on the line, which the supply itself may hold, they
are 6 and 11 ms. The order stays.

So one stop pulls the whole arm down, and what triggers it is the stop itself. Any fault makes the controller stop every
joint, and that stop is the largest braking the arm ever does.

![The line during a stop, four ways of building it](016/line-stop.png)

### Three barriers, each enough for the usual case

| Barrier | What it does | With only this one working | How it fails, and how that is found |
|---|---|---|---|
| **A diode behind the supply** | the arm's push cannot reach the supply | the supply never trips. The line still climbs to the joints' 60 V | shorted, it does nothing and nobody notices. Found by the start-up test below |
| **A capacitor bank, about 33 mF,** on the arm's side | a bigger tank: 16 J lift it to 57.1 V only, and to 59.1 V if its cans hold a fifth less than their name | nothing trips from the set limits. From 120°/s the joints alarm | it dries out over years and holds less. Found by timing how fast it charges |
| **A braking switch:** on at 54 V, off at 52 V, into 5 Ω | burns what the tank cannot hold | holds 54 V from the set limits and from 120°/s. From peak speed the line goes to 56 V and it burns 79 J, 400 W for 0.2 s | broken, nothing shows until the day it is needed. Found by switching it on for a moment at start-up and seeing the line dip. Stuck on, it puts 461 W into a 50 W resistor: a thermal cut-out on the resistor stops that |

- **010 already has the first and the third.** This study adds the bank and the tests.
- **Why the bank, when the switch alone holds 54 V:** a switch that has failed is found only when it is needed. With the
  bank, a stop from the set limits stays under 60 V without it. And the bank is what helps when the line falls (below).
- **Lowering the arm is no trouble.** At 75°/s the stretched arm's weight gives 42 W, less than the joints take
  themselves. At 186°/s, 37 W reach the line, well inside what a 50 W resistor burns for good.
- **Voltages in order:** supply 48.0 V, switch off 52 V, switch on 54 V, joints alarm 60 V. Every part on the line should
  be rated 80 V where it can be: parts for 60 V leave no room above the alarm.

### The line falling

| What happens | On the joints' own capacitors | With the bank |
|---|---|---|
| The joints pull 720 W, a hard start with a heavy tool. The supply's limit may begin at 13 A, 624 W | the brakes close after 3 ms | after 142 ms |
| Every joint pushes with its peak torque at once, a fault: 880 W | after 1 ms | after 78 ms |
| The 48 V breaks while the arm holds 2 kg stretched, 55 W | the line is at 24 V after 9 ms | after 524 ms |

- **Today's worst move takes 418 W and the line holds at 47.6 V.** Up to 576 W it holds. Above 624 W it does not sag, it
  collapses: a joint that gets less voltage draws more current for the same work.
- **The set limits already keep the joints under it.** Every joint at its set torque limit and its set speed limit at
  once takes about 500 W, 10.4 A, with the losses 010 assumes. So whatever the software asks, the joints cannot pull the
  line down while those limits stand. When a limit in [`arm/arm.toml`](../arm/arm.toml) is raised, this sum is done again.
- **A supply held in its limit switches off after 3 seconds and stays off** (010).
- **With the bank the arm can settle instead of dropping.** A driven stop takes up to 0.18 s and the brakes then 0.15 s to
  bite: 0.33 s. The bank gives 0.52 s, and 0.42 s if its cans hold a fifth less. The supply board sees the line go and says
  so on CAN. The controller tells every joint to stop. The joints' own way of stopping slows down first and closes the
  brake after (manual, 6.5.5: mode 3, the default). The fall of 35 to 110 mm becomes none.
- **When the mains goes** rather than the 48 V, the supply's own capacitors come first. Its sheet gives 20 ms at full load,
  which is 12 J, so about 0.2 s at this small load *(a sum)*.

### What it takes

1. **The diode,** as an ideal diode. A plain one loses about 5 W at full load (010).
2. **The bank:** about 33 mF, charged through a resistor at switch-on, with a small resistor of its own across it that empties it
   after switch-off.
3. **The braking switch,** worked by a comparator, not by firmware. Its 5 Ω resistor must take 80 J at once and 50 W for
   good, and carries a thermal cut-out against a switch that sticks. EYOU pairs 50 W and 5 Ω with these joints (manual,
   table 4-4).
4. **Measured and sent on CAN:** the line on both sides of the diode, the current, the resistor's warmth, and "the mains
   is going".
5. **Three tests at every start,** before the joints are enabled: the bank's charging time, a dip when the braking switch
   is tried, and no voltage on the supply's side when the bank feeds the line alone.

**Where the bank sits: in the power box on the bench, not on the arm's base.** Seven cans of 4,700 µF and 80 V are 25 to 35 mm
across and 37 to 50 mm long *(sellers' pages)*. The supply board has 30 mm above it, so they would have to lie down and would fill
it. The power box has the room, no metal is touched, and the first arm has the bank too, before the supply board exists. **What this does not cover:** a break in the cable
from the box to the arm. Then the arm drops as it does without a bank.

**The order along the line matters:** supply, diode, bank, main fuse, stop relay, braking switch, arm.

- **The relay comes after the bank.** It is the one stop that does not depend on EYOU's firmware ([`007`](007-design-review.md) §6).
  In front of the bank it would open and the arm would run on from the bank: 0.06 s pushing with everything, 0.5 s holding
  a load, 1 s idle.
- **The main fuse comes after the bank.** The supply alone gives a short 13 to 19 A. A full bank gives it 38 J at once, with only
  the wire to limit it.
- **The braking switch stays on the arm's side of the relay,** as 007 §6 asks, or it is cut off when it is needed.
- **So the supply board gets lighter:** diode, fuse and relay stay in the box, and the board keeps its measuring switch, the braking
  switch, the CAN adapter and the clock ([`015`](015-covers-cameras-boards.md) §5).

**How others do it.** Universal Robots' control box has a braking load it calls an "energy eater", and its safety board
switches the 48 V on for about a second at start-up to test it. MAB Robotics sells a braking resistor module for a 48 V
actuator line that switches on when its power stage sees over-voltage. EYOU sells the PD50 for the same job; at what
voltage it starts is question 8 to EYOU.

## 3. How hard a crash is

**Three things decide it: speed, the weight that has to be stopped, and how much gives.**

force = speed × √(stiffness × weight felt)

- **The weight felt at the tool is 7 to 16 kg,** though the arm weighs 10. The motors turn 100 times for each turn of a
  joint, and their rotors count as if they were heavy wheels.
- **What gives is the arm itself:** 28 to 119 N/mm at the tool, the same springiness as in
  [`014`](014-printing-loads-and-accuracy.md).
- **The rotors hit late.** A rotor sits behind its gear, and the gear is a spring. The links stop first, against the arm's
  metal and bearings; the rotors then wind up the gears. So the push on the tool is up to 1.9 times what weight and
  stiffness as one lump would give.
- **The hardest push comes 6 to 25 ms after the first touch.** A driven stop from 75°/s takes 170 to 180 ms. So nothing
  the arm does after it notices can soften the first blow. Only what was set before can: the speed, and something soft
  in the way.

| One joint at 75°/s, the tool stopped dead | Tool speed | Force | Hit hardest | The arm can afford |
|---|---|---|---|---|
| Stretched, the base turning | 0.80 m/s | 436 N | the first wrist joint's bearing: 66 of 48 N·m | 55°/s, 0.58 m/s |
| Stretched, the shoulder turning | 0.80 m/s | 686 N | the first wrist joint's bearing: 103 of 48 N·m | 35°/s, 0.37 m/s |
| Stretched, the elbow turning | 0.41 m/s | 349 N | the first wrist joint's bearing: 53 of 48 N·m | 68°/s, 0.37 m/s |
| Working pose, the base turning | 0.42 m/s | 451 N | the first wrist joint's bearing: 62 of 48 N·m | 58°/s, 0.32 m/s |
| Working pose, the shoulder turning | 0.42 m/s | 760 N | the shoulder joint's gear: 273 of 182 N·m | 44°/s, 0.25 m/s |
| Working pose, the elbow turning | 0.39 m/s | 524 N | the first wrist joint's bearing: 75 of 48 N·m | 48°/s, 0.25 m/s |

![The speed the joints can afford](016/crash-speed.png)

- **What the limits are.** A gear's is the maker's momentary torque: 182, 134 and 35 N·m. A bearing's is its static rating
  with the safety the maker asks where there are blows, 2 (manual, tables 3-9 and 3-14). Written as the tilting moment
  that alone would use it up, that is 444, 248 and 48 N·m. The 141, 78 and 35 N·m of the data sheets are for loads that
  stay, and a crash is not held against them.
- **The wrist's first joint is the weak one.** It is the small size, and everything in front of it hangs on its bearing.
  A real tool reaches further out than the flange and loads it more. That is not in the sum.
- **Over the whole plate,** 25 poses: against something hard the base affords 45°/s at the least, the shoulder 35°/s and
  the elbow 44°/s. At the tool that is anything from 0.16 to 0.58 m/s.
- **Printing is far from it.** The nozzle moves at 38 mm/s. A crash at that speed presses with about 70 N at the most.
- **Turning together is worse.** The table has one joint turning at a time. With base, shoulder and elbow all at 30°/s the first wrist
  joint's bearing takes 1.27 times what it is allowed, and at 75°/s 3.2 times: 1.6 times its full static rating, past which it dents.
- **The moves between jobs are the risk:** they are the only ones near the speed limit.
- **The hard stops are a different case and pass.** There a rubber ring gives, and the gear sees 66 to 122 N·m
  (`python sim/dynamics.py stops`).
- **What exceeding the limit does:** EYOU calls a gear's the most "unexpected impact torque from external sources that the
  reducer can endure", and its manual lists impact as a cause of a damaged flexible gear. A bearing loaded past its static
  rating keeps dents in its track. A joint is the dearest part of the arm and takes two months to replace.
- **The screwed joint under the shoulder slips first if the gear holds:** at about 1.3 times the gear's limit (014 §5).
  Then the zero is lost, and the zero pins find it again.

## 4. Avoid, notice, soften

### Avoid: five layers

| Layer | What it is | Today |
|---|---|---|
| 1. The plan is tested | every job's path runs in the simulator with the true shapes; nothing may touch | **exists** (`python sim/apps/printer.py`, `trickler.py`). It found the wrist meeting the low cameras ([`015`](015-covers-cameras-boards.md) §4) |
| 2. The test knows what is on the bench | the print as it grows, the tray, what the owner put down today | **missing.** The printed boat is not in the test (014 §1) |
| 3. The controller tests again while it runs | the same model, looking ahead by the stopping distance. No set point leaves the controller unless that stretch is free | **missing:** there is no controller yet |
| 4. The speed rule | slow wherever the path has not been tested | **missing** |
| 5. Limits in the joints | turn limits, speed limit, torque limit, then the hard stops | **exists** in [`arm/arm.toml`](../arm/arm.toml) and in the metal |

**The speed rule: the tool moves at 0.15 m/s at most, unless the simulator has tested that very path.**

- **Why the tool's speed and not each joint's:** it is one number that holds whichever joints turn. Over 25 poses and 6,250 mixes of
  all six joints, a crash at 0.15 m/s takes half of what is allowed as a rule and 1.08 times at worst.
- **The first version is withdrawn:** 30°/s for each big joint, anywhere. It had left out joints turning together.
- **It is the same figure as with a person near** (007 §6), so there is one rule to keep and not two.
- **It costs nothing today.** The pouring jobs carry the cup at 0.15 m/s ([`trickler.toml`](../sim/apps/trickler.toml)) and the nozzle
  moves at 0.06 m/s or less.
- **Faster is for a tested path only,** with room to stop. A driven stop from 75°/s takes 72 mm at the stretched tool, from 50°/s 32 mm,
  from 30°/s 12 mm.
- **Tried and dropped: a lower limit in the drives.** At 40°/s printing with a leaning nozzle at 60 mm/s no longer works. There the big joints
  turn at up to 55°/s while the tool hardly moves.
- **Not in the sum:** the elbow or the forearm hitting something instead of the tool.
- **For comparison:** industrial robots are held to 0.25 m/s at the tool while a person teaches them (ISO 10218, as robot
  makers' manuals quote it).

### Notice: three senses, none of them a safety device

| Sense | What it sees | What it misses | Costs |
|---|---|---|---|
| **The drive's own:** position error (fault E302) and motor current against what the move should take | a slow, steady push | anything below the gear's friction, which is not known for these joints | nothing: it is in every joint |
| **The two encoders of each joint.** A push twists the gear between them | 1 N·m twists a big joint's gear by 9 arc seconds, 3.6 steps of the output encoder. A 20 N push at the stretched tool is 44 steps at the base. The drive has its own fault for it (E212) with a limit that can be set, so the trip is inside the joint, with no delay on the bus | pushes smaller than the gear's own ripple, which is not known (question 4 to EYOU) | nothing. To be tried on the first joint on the bench |
| **The motion sensors on our own boards** | a hard blow: 436 N on 8.5 kg is 5 g at the tool, seen within a thousandth of a second | a slow squeeze | already planned (015 §5) |

They limit what follows the first blow: how long the motors go on pushing. With the set torque limits that push is at
most 143 N at the stretched tool.

### Soften

1. **The speed rule** (above). It costs nothing and is worth more than everything below.
2. **No soft piece between flange and tool.** The first version proposed one, 20 N/mm with 15 mm of travel. The speed rule makes it
   unnecessary, and it would spoil the print: the nozzle would hang on it, 10 N would move it 0.5 mm on top of today's 0.24, and a
   printing tool would ring on it at about 34 Hz. A piece that stays rigid until something hits it is a different part. If a job ever has to
   move fast near things, it belongs in that job's tool.
3. **Torque limits set for the job,** as they are: 25, 55, 25 and 10 N·m. A drive that cannot push hard cannot squeeze
   hard.
4. **After a crash: stop under power, then back off 10 mm,** so that nothing stays clamped. The same move frees a trapped
   hand.
5. **Never the brakes on a moving arm.** The maker forbids it as a habit. The capacitor bank of section 2 is what makes a
   driven stop possible when the power goes.
6. **Let the cheap thing break.** The cameras' posts and yoke stick out furthest and are printed. They should snap before
   they pass a blow on.

## 5. Where the design is weak

Ranked by how likely it is and what it costs.

| # | Weak point | How it shows | What stands against it | What this study adds |
|---|---|---|---|---|
| 1 | **A crash at speed costs a joint** | the first wrist joint's bearing or the shoulder's gear at 1.1 to 2.1 times what the maker allows in a blow, at 75°/s, and 3.2 times with three joints turning | the tested plan; torque limits | the speed rule (section 4) |
| 2 | **One 48 V line for everything** | any short, overload or over-voltage stops all six; a plain cut drops the tool 35 to 110 mm | fuses, the two-step emergency stop, diode and braking module (007, 010) | the capacitor bank, the sum of all set limits kept under the supply, tests at start-up (section 2) |
| 3 | **Stiffness** | 10 N moves the tool 0.24 mm; the arm may only be sped up at about 1 m/s² (014) | the pocketed blocks, covers screwed through the lid | nothing. It is what makes a crash at 0.15 m/s cheap enough to survive |
| 4 | **Screwed joints hold by friction alone** | × 1.3 against the hardest knock, × 0.9 to × 1.5 with the scatter of screw friction (014 §5) | glue, clean faces, full torque in three rounds; zero pins find the zero again | nothing |
| 5 | **Wires that turn with the joints** | the wrist's wires last about 7,000 full swings; three USB cables turn with 8 mm at the shoulder; plugs held by friction | every line broken at the forearm board, so the wrist's wires are changed alone | nothing. The plug holders of 015 §6 are still to draw |
| 6 | **The arm cannot feel** | no force sensor anywhere: it learns of a touch from its motors | torque limits | the two encoders as a sense, to be tried on the first joint |
| 7 | **Everything rests on one maker's figures and firmware** | the output position loop on the wrist joints, the encoders' accuracy, the brakes' holding torque, the default of the safe-stop input: all unanswered | the questions in [`Hardware/eyou-order-message.md`](../Hardware/eyou-order-message.md); one joint on the bench first | nothing |
| 8 | **Power off, brakes on: the arm cannot be moved** | a trapped hand stays trapped | question 14 to EYOU; the rule to try the rescue before the first run | the back-off move, while there is power |
| 9 | **The cameras stick out** | the wrist met a low camera in the first design (015) | they moved; the plan test | let them snap |
| 10 | **Heat** | see [`017`](017-heat.md) | | |

## 6. What this study proposed, and what became of it

Nothing below is built.

| # | Proposal | Touches | Why |
|---|---|---|---|
| 1 | A 33 mF bank in the power box, and the line in the order of section 2, with its tests and messages. The braking resistor gets a thermal cut-out | the power box, and the supply board's design, which is the owner's. No metal | the chain of section 2 cannot start, and a power cut no longer drops the arm |
| 2 | Whenever a torque or speed limit in `arm/arm.toml` is raised, the sum of all six at their limits is done again: about 500 W today, of the supply's 600 | settings | the line cannot be pulled down |
| 3 | The controller holds the tool to 0.15 m/s, unless the simulator has tested that very path | software | a crash costs no joint |
| 4 | The growing print and the day's things on the bench go into the plan test | the simulator | the likeliest crash is with something the test does not know |
| 5 | ~~A soft piece between flange and tool~~: dropped, section 4 | | |
| 6 | On the first joint on the bench: try the two encoders as a crash sense, and measure the capacitors inside a joint | the bench list of 009 | two unknowns of this study become figures |

**Proposal 1 is open again:** the owner took it on 2026-12-23 and voiced a concern about it the same day. It is written into [`010`](010-electrical-and-tool-interface.md) §2 and [`015`](015-covers-cameras-boards.md) §5. The rule of 2 stands
where the limits are set, in [`arm/arm.toml`](../arm/arm.toml). 3, 4 and 6 are carried by [`009`](009-next-steps.md) step 9.

## 7. What this rests on

| Taken as given | From | If it is wrong |
|---|---|---|
| The supply may switch off from 55.2 V and limits from 13 A | its sheet, as 010 has it | the levels of section 2 move with it |
| The joints alarm at 60 V and close their brakes below 22 V | EYOU's manual, 4.1.2 and 4.1.3 | the same |
| 0.1 mF inside each joint | **assumed.** Not published | with more, the bad case is milder. The bank makes it not matter |
| No braking energy is lost on the way | the bad side, on purpose | with 010's losses almost none arrives |
| A crash: the tool hits, the rotors sit behind their gears' springs, everything else is one spring at the tool, nothing damps, nothing slips | a sum, not a measurement | real crashes are softer. Good for the size, not the last digit |
| The gears' momentary torques | EYOU's sheets | the affordable speeds go with them |
| The bearings' static ratings, and a safety of 2 for blows | EYOU's manual, tables 3-9 and 3-14. How it adds force and moment into one load is a picture the text copy lacks: the usual sum for this kind of bearing is taken, **assumed** | the wrist's limit of 48 N·m goes with it |
| The gears' and bearings' stiffness | EYOU's manual; the bearings from another maker's size class | a softer arm crashes more gently |

**How sure.** The supply sums follow from energy and from the makers' voltages. The crash figures are estimates within
perhaps a third either way. Neither has been measured. An independent reviewer went through the sums, and its corrections
are in. That reviewer has not seen the second pass: joints turning together, the 0.15 m/s rule and the order along the line.

## Sources

- [Mean Well LRS-600 sheet](https://www.meanwellaustralia.com.au/sites/default/files/2025-05/MEAN%20WELL%20LRS-600%20DATA%20SHEET.pdf): 20 ms at full load.
- Sizes of 4,700 µF, 80 V cans: [Rubycon](https://www.digikey.com/en/products/detail/rubycon/80MXG4700MEFCSN30X35/6827463),
  [Nichicon](https://www.digikey.ca/en/products/detail/nichicon/LGU1K472MELC/2540689), [EPCOS](https://uk.rs-online.com/web/p/aluminium-capacitors/7714731P).
- EYOU's user manual v1.27: 2.2.3 (the brake), 3.3 (the output bearing: tables 3-9 and 3-14), 4.1 (voltages), 4.3 (braking
  energy, PD50, table 4-4), 6.5.5 (how a joint stops), the fault list. Not in the repository.
- [UR3 service manual](https://www.crossco.com/wp-content/uploads/2019/07/Universal-Robots-3-Service-Manual.pdf): the
  "energy eater" and the 48 V test at start-up.
- MAB Robotics: [power stage](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/power_stage.html) and
  [brake resistor](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/brake_resistor.html).
- The 0.25 m/s of ISO 10218, as quoted by makers:
  [Doosan](https://manual.doosanrobotics.com/en/user/2.9/2.-A-Series/manual-mode),
  [Hyundai](https://hyundai-robotics.gitbook.io/hi6-s-controller-maintenance-manual/cm-english/1-safety/1-8-safety-function/1-main-safety-function).
  The standard itself was not read.
- Collision sensors for robot tools: [ATI](https://ati-ia.com/products/collision_sensor/collision_sensor_description.aspx),
  [a trade report on one](https://mmsonline.com/products/robotics-collision-sensor-self-resets-after-crashes).
- Motion sensors on links to notice a crash:
  ["Collision Detection and Identification on Robot Manipulators Based on Vibration Analysis"](https://pmc.ncbi.nlm.nih.gov/articles/PMC6427331),
  Sensors 2019. Title and summary only.
