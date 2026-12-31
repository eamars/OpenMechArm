# Does what the DFMEA says reach the design?

- **Asked:** Does what the DFMEA says about the arm's risks reach its design?
- **Came out:** Mostly. Of 183 points checked 159 were in order. Nine findings, all taken: among them a trapped hand that stays pressed, the brakes' trial missing from the order of assembly, and nothing in the DFMEA on the arm at work.
- **When:** 2026-12-31

An independent review, asked for by the owner with a checklist from another agent, which was to be taken as reference only. **What became of it is in the table; below it stands the review as it was handed in.** It was read on commit ba4f32fa, 2026-12-31: paths start at the root of the repository, and lines are those of that commit.

| Finding | What became of it |
|---|---|
| 1. A trapped hand stays pressed | taken. The sentence that promised a way back is struck, and [`safety.md`](../../../safety.md#rules-for-running-it) says how a hand is freed. Simulated since ([`pinned.py`](pinned.py)): W2 in [`dfmea.md`](../../../dfmea.md#the-arm-at-work) |
| 2. The brakes' trial is not in the order of assembly | taken: the two large joints are A and B until their brakes were tried (`arm/order.toml`) |
| 3. A heater whose sensor has slipped out | taken: W6, and a condition in [`todo.md`](../../../todo.md) without which that program is not done |
| 4. Powder and heat | taken: W7, a condition in the same program, a rule until then |
| 5. The arm at work has no lines | taken: [the arm at work](../../../dfmea.md#the-arm-at-work), W1 to W10. Nothing in metal or skin follows |
| 6. The mains away for longer than the UPS lasts | taken: W8, a program and no part |
| 7. Three trials and a free space | taken: on the bench's list, and in [`mechanics.md`](../../../mechanics.md) |
| 8. A look at the 48 V that nothing takes | taken: struck, nothing is built |
| 9. Figures that get old | taken: a rule in [`dfmea.md`](../../../dfmea.md#how-a-line-is-weighed), and N8 counted anew |

- **The guards of part 2 are weighed** in [`dfmea.md`](../../../dfmea.md#the-guards-that-v2-has): 77 stay, 19 come out on the owner's word, 6 wait for the tool changer.
- **Of the 183 points of part 3** 159 were in order, 21 belong to the nine findings, and 3 are turned down for good: they ask for lists and labels that would change no line.
- **Of part 4** the old words are corrected, the UPS's minutes looked up. A cold trial of the brakes is enough to choose between two alike joints; whether the chosen one holds when it is warm, the arm's own trial shows, at its first power-off after work.

---

**The answer in short.** Where the DFMEA has a line, its answer mostly is in the design and a check shows it. The search for the zeros is the best example: what it asks of a program is there, and the simulator tries it. Three things are missing. One answer never got into the order of assembly (finding 2). The arm at work, beside a person, has no lines yet (finding 5). And the safety page tells of three guards that do not exist (findings 1, 4 and 8).

**Lines whose answer I found in the design, and a check behind it:** A2, A4, N3, N5 and N10 (guards 95 to 97 in part 2), N1's look (`docs/manual/rules.md:33`), M7's settings (`arm/buses.toml:219` to 233), H1 and H2 (`sim/stop.py`, `sim/tool_check.py:638`, `:702`). M3 and M6 wait for the first joint, each with a line that says when it is done (`docs/todo.md:134`, `:151`, `:218`).

The checklist: 183 points, of which 159 are in order, 21 ask for a change and 3 are turned down.

## 1. Findings

In the order of what they would cost.

### 1. A trapped hand stays pressed, and the safety page says that it does not

- **DFMEA:** no line. M10 has a hand under an arm that loses its power, not under one that works.
- **What happens:** somebody's hand is between the tool and the bench while the arm works. The arm notices it only at about 300 N (`docs/safety.md:60`, `docs/todo.md:65`). Then every stop ends the same way, also the one by the grip or the button: the brakes shut, and the hand is still under the tool.
- **What the design has:** `docs/safety.md:14` says "While there is power, the arm backs off 10 mm after a crash." Nothing does that. A knock stops the arm onto its brakes, no more (`Firmware/control/core/control.c:265` to 272 and `:93` to 109, `sim/boards_check.py:404`). The watch would even take a way back for a runaway (`sim/watch_check.py:124`, "it goes back along it"). The sentence is of 2026-12-24, older than any firmware. Only the search for the zeros goes back a little (`Software/up_first.py:131` to 148).
- **The way out that the page gives** is a brake opened by command. That takes both hands, one at the grip and one at the page, and for shoulder and elbow a second person who holds the arm up (`Software/page.html:209`). Somebody alone is not freed by it. The to-do item that will reword this very line speaks only of the brake (`docs/todo.md:215`).
- **Proposal:** the sentence comes off `docs/safety.md:14`, and in its place stands what is true: a trapped hand is freed only by a second person. The open item for that line is the place to do it. The danger itself gets its line with finding 5, and there the owner may take it as they took M10: no hand belongs between the arm and the bench.
- **The other way** is to build what the page says: after a knock the control board goes back 10 mm the way it came, before the brakes shut. That is a program in both processors. It helps only where the arm notices the hand, from some 300 N on, and not after the grip or the button, as the power is gone half a second later. It would also be a move after a stop, which `docs/safety.md:12` rules out. I would not build it for this.
- **Touches:** a page.
- **How sure:** very sure that nothing backs off. Fairly sure that the page is the right place.

### 2. The trial of the two large brakes is not in the order of assembly

- **DFMEA:** M1, alarming. M12 rests on it too: its O of 1 counts on a bad brake being found this way (`docs/dfmea.md:40`).
- **What happens:** chance decides which PHU20 carries the shoulder. If it is the weaker one, the arm may sink with the power off, onto a hand that is under it.
- **What the design has:** M1's answer is that both joints push against their own shut brake, up to 65 N·m, and the stronger one goes to the shoulder (`docs/dfmea.md:37`, `docs/todo.md:150`, `docs/developments_plans/ADR-006-shoulder_motor/under-load/README.md:125` to 135). The order of assembly says otherwise. Step 2 paints the names J1 and J2 on them before they have had any power: "Among alike ones any may be which, but from now on it stays so" (`arm/order.toml:264`, `docs/manual/before-the-arm.md:90`). Step 4 has a person "try by hand that the brake holds" (`arm/order.toml:279`, `docs/manual/before-the-arm.md:118`). It does point to the bench's list, where the trial stands, but says that one joint answers it, and that "nothing waits for it before the base joint is screwed on". So the base joint may be in the arm before anybody knows which of the two is the stronger. Later steps have hands at and under the stretched arm on its brakes (`docs/manual/the-first-power.md:60`, `docs/manual/the-skin.md:182`, `:211`). Bare, it asks 30 N·m of the shoulder's (`docs/developments_plans/ADR-006-shoulder_motor/under-load/README.md:77`).
- **Who learns of the trial later** takes the arm apart to change J1 and J2 over.
- **Proposal:** in `arm/order.toml`, step 4 gets the trial for the two PHU20, and their two names in paint come after it.
- **Touches:** a page, the manual.
- **How sure:** very.

### 3. Nothing will show that a heater goes off when its sensor has slipped out

- **DFMEA:** no line yet. `docs/dfmea.md:136` names it with S 9 and puts it off until v2's cut. That was on 2026-12-31 (`docs/todo.md:249`).
- **What happens:** the sensor reads cold, and the heater goes on without end. Plastic burns on the bench, perhaps with nobody there.
- **What the design has:** both guards on the hotend's board believe the same sensor. Its page says so itself: "If the sensor slips out of the heater's block, there is no limit" (`Hardware/boards/hotend-board/README.md:59`). What is left is a tie on the sensor's wires (`:151`) and one rule of a program that is not written: full heat for 10 s and hardly warmer, off (`:88`). The to-do item for that program closes when it passes the failures of the board's own check, `heater.py` (`docs/todo.md:222`). All of those are failures of the circuit (`Hardware/boards/hotend-board/heater.py:88` to 109). So the item could close without the one rule that counts here.
- **Proposal:** the closing condition in `docs/todo.md:222` also asks for a sensor that is out of the block, once from cold and once while hot.
- **Touches:** a page now, a program when it is written.
- **How sure:** very sure of the gap. The rule itself looks right to me, by thought only.

### 4. No program knows that powder and heat must not meet

- **DFMEA:** no line. A4 names powder near anything hot, but only for a cup that is turned over.
- **What happens:** the nozzle is heated while powder lies open on the same bench. It burns, beside a person.
- **What the design has:** `docs/safety.md:19` says "The controller does not heat a hotend while the powder job is loaded." Nothing in `Firmware/` or `Software/` asks for it: the word stands there once, in the data of a picture (`Software/picture.py:63`). What helps already: a nozzle above 50 °C is not taken off, so no hot one waits in its holder (`arm/buses.toml:534`, `Software/change.py:263` to 274), and the plate and the powder machine take the same place on the bench (`docs/mechanics.md:44`).
- **Today nobody can ask for heat at all.** The to-do item that will build the asking says who has to refuse, and does not name this (`docs/todo.md:222`).
- **Proposal:** in that item: heat is given only for a print job that is loaded.
- **Touches:** a page now, one condition in a program later.
- **How sure:** very sure that nothing does it. It takes a person who puts both on the bench, so it is unlikely.

### 5. The arm at work has no lines, and the table that is planned would not bring them

- **DFMEA:** so far it holds the shoulder's motor, the search for the zeros and the hot tool after a stop (`docs/dfmea.md:7`). A3 sends the finger in the elbow "to the arm's own table" (`docs/dfmea.md:91`). Nobody has that table on a list. The next one, `docs/todo.md:84`, begins with the guards. A danger that has no guard gets no line there.
- **What is weighed nowhere, though a person is hurt:**
  - somebody is struck or pinned in a job. Slowing down for a person nearby is missing (`docs/safety.md:90`, `docs/todo.md:217`);
  - a finger on the elbow's edges, which pass each other at 2.5 to 4.5 mm (`docs/safety.md:15`);
  - the arm runs off while a hand leads it. The requirements ask for these lines already (`docs/requirements.md:62`);
  - 230 V on the arm's metal. The earth is measured once, before the first power (`docs/electrics.md:70`, `docs/manual/the-first-power.md:44`);
  - findings 1, 3 and 4.
- **Proposal:** one block "The arm at work" in `docs/dfmea.md`, from what the arm does beside a person, before v3's cut (`docs/todo.md:254`). After that the metal can be ordered, and the elbow's edges are the one line here that could still ask something of metal or skin.
- **Touches:** a page. One line of it perhaps metal or skin.
- **How sure:** sure of the gap. I expect that most of these lines end in "the rule is enough".

### 6. A mains cut that lasts longer than the UPS

- **DFMEA:** M11, S 5. Its O takes the mains as bridged (`docs/dfmea.md:39`), and so does `docs/safety.md:69`.
- **What happens:** the battery is empty, the 48 V go without a warning, and the arm falls as M11 has it. In a print of some hours, with nobody there, I take this for the likeliest way to lose the 48 V.
- **What the design has:** no page says for how long the battery bridges. The sum for the UPS counts the 12 ms in which it switches over, and no more (`sim/supply.py:49`). Its cable to the computer is planned, with an isolator (`docs/developments_plans/ADR-001-hardware_stack/README.md:31`, `arm/order.toml:440`), but no program reads it. All there is are three words in a list, "the UPS's message" (`docs/todo.md:217`).
- **Proposal:** a line of its own in `docs/todo.md`: when the UPS says that it runs on its battery, the arm goes to its rest pose and stands on its brakes. Closed when the simulator shows it. It needs no part.
- **Touches:** a program.
- **How sure:** fairly. Whoever never leaves the arm alone may shrug at it.

### 7. Three trials and a free space never left the DFMEA's page

- **DFMEA:** A1, A2, N3 and N2.
- **What happens:** A1 stays alarming, and the grip stays in somebody's hand in each search, until a joint has pressed a scale with less than 65 N, lifting and going down (`docs/dfmea.md:89`). Nobody will do that trial, as it is not on the list for the bench.
- **What the design has:** `docs/dfmea.md:123` sends three trials to the bench: that scale, a new limit every 20 ms, and two boards that feel upright alike. They stand in `docs/developments_plans/ADR-016-safe_zero/README.md:201` to 204. The list that somebody works through with the first joint is `docs/todo.md:130` to 164, and it has none of the three. In the same way N2's answer, 350 mm round J1's axis kept free up to 1 m, "goes into the set-up page" (`docs/dfmea.md:99`). It is not at "What the room needs" (`docs/mechanics.md:55` to 60).
- **Proposal:** one row in the bench's list that names the three and links to their table. The 350 mm can go along in the same change.
- **Touches:** a page.
- **How sure:** very.

### 8. The safety page names a look at the 48 V that nothing takes

- **DFMEA:** no line.
- **What happens:** nobody is hurt. Whoever reads the page believes in a guard that is not there.
- **What the design has:** `docs/safety.md:77` says "The controller watches the line in every stop. Above 55 V the braking module does not work, and the arm is not started again until someone has looked." No program does. The only one that compares the volts with anything is the forearm board's, before it gives a tool its 48 V (`Firmware/forearm-board/forearm.c:223`). Another guard does this work: the clamp at the arm's foot takes over from a dead module (`Hardware/boards/clamp/README.md:21`), and it is tried before every start (`Firmware/control/watch/watch.c:336` to 345, `sim/watch_check.py:321`).
- **Proposal:** strike the sentence, and build nothing.
- **Touches:** a page.
- **How sure:** very.

### 9. The DFMEA's figures are typed in, and nothing tells when they are old

- **DFMEA:** all lines with a figure from a study, M1 and M10 to M12 above all.
- **What happens:** the arm gets heavier or a limit changes, and the 50 N·m of M1 stay as they are.
- **What the design has:** neither `check.py` nor `behind.py` knows the studies' scripts. `docs/requirements.md:11` has a rule for its own lines: "Whoever changes what a line rests on runs its command again before the change lands." The DFMEA has none. One line is old already: N8 waits to be counted again with the skin (`docs/dfmea.md:105`), and ADR-016 has done that (`docs/developments_plans/ADR-016-safe_zero/README.md:84`).
- **Proposal:** the same rule in `docs/dfmea.md`, under "How a line is weighed". Not the studies in `check.py`: that would be too much.
- **Touches:** a page.
- **How sure:** sure. The figures that I ran again today agree with the page (part 4).

## 2. The guards that v2 has

Facts only, without marks and without a verdict. Short names:

- `control.c`, `box.c`, `gravity.c`, `limits.c`, `path.c`, `rule.c`, `led.c`, `zeros.c`, `tool.c`, `joints.c` and `link.c` are in `Firmware/control/core/`;
- `watch.c`, `follow.c`, `down.c` and `sides.c` in `Firmware/control/watch/`;
- `board.c`, `lines.c` and `device.c` in `Firmware/shared/`, `forearm.c` in `Firmware/forearm-board/`;
- `buses.toml` is `arm/buses.toml`; every `…_check.py`, `stop.py`, `supply.py` and `dynamics.py` is in `sim/`; `control/README.md` and the like are in `Hardware/boards/`; the other pages are in `docs/`.

"Stands on its brakes" means: the job is lost, and a person has to set the arm up again. "None" in the last column: no line of the DFMEA names it.

### The power box

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 1 | Emergency stop button, two contacts | `electrics.md:74`, `safety.md:33` | either contact opens | somebody has to stop the arm | `stop.py`, `bus_check.py:303` | the arm stands on its brakes, its 48 V go half a second later. Button free, five seconds, reset | M10, as a rule |
| 2 | Hold-to-run grip, three positions | `safety.md:10`, `:11`, `electrics.md:74` | let go, or clenched | whoever leads the arm is hit | `limits_check.py:924`, `bus_check.py:303` | as 1 | A1, A2 |
| 3 | Two heat switches on the braking module | `safety.md:79` | the module gets too hot | a module that is stuck on, 230 W, and no fuse blows | `stop.py`, `bus_check.py:303` | as 1 | none |
| 4 | Stop in two steps, half a second apart | `safety.md:33` to 48 | every stop by 1, 2 or 3 | the arm falls when its power is cut at once | `limits_check.py:904`, `:924`, `change_check.py:850` | it is how a stop runs | M11 names it |
| 5 | Two stop contactors in a row, K1 and K3 | `electrics.md:57` | the safety relay lets go | one of them has welded | `stop.py` | as 1 | none |
| 6 | K2 switches the 48 V supply itself off | `electrics.md:58`, `:66` | the same | both contactors fail to cut | `stop.py`, `bus_check.py:352` | as 1 | none |
| 7 | Reset only once K1, K2 and K3 have let go and both inputs were off | `electrics.md:66`, `safety.md:52` | one of them has stuck, or one input stayed shut | a stuck contact that nobody sees | `stop.py` | the reset's lamp stays dark, and the arm is not used | none |
| 8 | The button has to be seen to work | `box.c:37` to 47, `watch.c:114` to 120 | the two quick contacts were not both seen open since the start or the last stop | a contact that is stuck shut, or its wire at 24 V | `bus_check.py:303` | no set-up. The button once more | none |
| 9 | "48 V is there": away before reset, there after it | `box.c:43` to 49 | 48 V while the contacts say stop, or none after reset | a supply that runs on by itself, or a dead signal | `bus_check.py:352` | no set-up, and the page says what to look at | none |
| 10 | Fuses: mains, trunk, wrist, hot tool, each board | `electrics.md:69`, `:18`, `:17`, `:60`, `t-board/README.md:61` | too much current | a wire or a board that burns | `arm/wiring.py` | the trunk's: the arm falls until its brakes hold. A wrist joint's: that joint falls silent, and the arm stands on its brakes | M11 names the main fuse as a cause |
| 11 | A fuse beside each 120 Ω of the CAN lines | `control/README.md:32`, `:48` | 48 V across a pair | a resistor that burns, 19 W | by sum on that page | the line loses its end resistor. A meter shows it | none |
| 12 | Earth from the mains plug to the last lug | `electrics.md:70`, `manual/the-first-power.md:44` | 230 V on the metal: a mains fuse blows | 230 V on the arm | measured once by hand | cannot | none |
| 13 | Braking module, with a diode behind the supply | `safety.md:68`, `electrics.md:62`, `:64` | the line comes to 54 V | drives that brake lift the line, until the supply or all joints let go | `supply.py`, which gives no verdict and is not in `check.py` | its resistor gets warm | none |
| 14 | UPS | `safety.md:69`, `electrics.md:55` | the mains go | the arm falls | `supply.py` | nothing | M11 |
| 15 | One socket for the arm's plug and for the bench lead's | `electrics.md:77` | by its shape | a loose plug that is live | nothing | cannot | none |
| 16 | Relay K4 takes the hot tool's 24 V away | `electrics.md:61`, `:72`, `:73` | every stop, or the watch permits them no more | a heater that goes on after a stop | `stop.py`, `tool_check.py:638` | the nozzle gets cold, the print is lost | H1, H2 |

### The clamp at the arm's foot

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 17 | Clamp | `clamp/README.md:21` | the line comes to 56.2 to 57.4 V | a dead braking module, or a trunk that is unplugged | `Hardware/boards/clamp/clamp.py` | stuck on, its own fuse of 3 A opens within 4 s | none |
| 18 | Its trial before every start | `watch.c:336` to 345, `buses.toml:440` to 446 | the push of current is missing, too short or too long. With the T board at the base silent nobody can tell, and the start goes on (`watch.c:181`) | a clamp that is dead, and nobody knows | `watch_check.py:321` | the arm is not switched on | none |

### In the joints' drives, by settings

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 19 | Every setting is written and read back at each set-up | `joints.c:135` to 164, `buses.toml:202` to 351 | a joint refuses one, or has another value | a joint that works with a wrong setting | `bus_check.py:180` | no set-up, and the page names joint and setting | M7: its answer is among them, `buses.toml:219` to 233 |
| 20 | The joint listens for the control board's beat | `buses.toml:12`, `:338` | 50 ms without it | a board that hangs, a broken wire, gates that shut | `bus_check.py:262`, `:274` | stands on its brakes | none |
| 21 | Speed limits | `buses.toml:285`, `arm/arm.toml:48` | a joint is asked for more | a runaway into its stop | `dynamics.py stops` | the joint falls behind | none |
| 22 | Torque limits, each way and by where the joint stands | `buses.toml:295` to 303, `limits.c:38` to 65, `arm/arm.toml:61` to 66 | the joint pushes harder | the shoulder's rear stops, and the gears | `limits_check.py:103`, `dynamics.py stops` | the joint does not lift, falls behind, and the arm waits | M6, A2, N9 |
| 23 | How far a joint may lag | `buses.toml:29`, `:323` | 0.05 s of its full speed behind | a joint that is held up | simulated in `eyou_joint.py:623`. I found no check that trips it on purpose | the joint reports a fault: stands on its brakes | none |
| 24 | The drive's own: 86 °C, 60 V | `dfmea.md:42`, `safety.md:68` | as they say | motor and drive | EYOU's papers. `bus_check.py:285` for a joint that is too hot | stands on its brakes | M3 |
| 25 | Slows down on a fault and when switched off | `buses.toml:240` to 278 | a fault, or "off" | the arm falls until the brakes bite | `bus_check.py:285` | it is how a joint stops | none |
| 26 | The brake follows the drive | `buses.toml:280` | the drive is off | the arm falls | `bus_check.py:398` | the joint stands | M1, M11, M12 rest on it |
| 27 | The joint's own turning limits | `buses.toml:309` to 321 | a target past them | a target that is wrong | nothing: the papers do not say whether they work. On the bench's list, `todo.md:136` | not known | none |

### The control board's first processor

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 28 | A joint is silent, has a fault, or lets go | `control.c:240` to 252 | three answers missed, a fault, a drive that is off by itself | the others go on with one joint dead | `bus_check.py:274`, `:285` | stands on its brakes | none |
| 29 | A dead CAN line | `lines.c:121` to 152, `control.c:468` to 476 | nothing acknowledged for 100 ms, or more broken frames than whole | a wire that touches 48 V: going on to send heats the CAN part | `boards_check.py:235` | stands on its brakes, and tries the line once a second | none |
| 30 | Each joint says which torque limits are in force | `limits.c:81` to 88, `control.c:253` to 255, `:394` | not what it was told for 100 ms, or before it is switched on | a joint that does not take its limit | `limits_check.py:161`, `:185`, `:552` | stands on its brakes | A2 |
| 31 | Gravity against shoulder and elbow | `gravity.c:81` to 93, `buses.toml:56` to 77, `control.c:256` to 260, `:627` to 636 | 8° between what the joint says and what the two boards feel | a wrong zero: the shoulder at its rear stops with all its torque | `limits_check.py:372`, `:392`, `:1159` | a right zero is doubted, in 3 of 1,000 arms by sum. No job, only weak, until a mark or a pin | `dfmea.md:122`, only as a line against itself |
| 32 | A joint past its travel | `zeros.c:186` to 192, `control.c:487` to 489 | 0.5° past a limit | a joint that its stop has turned in its seat | `limits_check.py:698`, `:992` | no job until its zero pin was in | none |
| 33 | What a joint tells of itself when it wakes | `zeros.c:141` to 159, `buses.toml:93` to 109 | another number, or another place than when it last spoke | another joint, a zero set anew, a joint turned without power | `limits_check.py:778`, `:819`, `:842`, `:1029`, `Firmware/control/kept_check.py` | no job until a person's word, a mark or a pin | none |
| 34 | A new zero has to read 0 | `control.c:227` to 238 | the joint says more than 0.1° after it | a zero that was not taken or not kept | `limits_check.py:1005` | the pin once more | none |
| 35 | Knock | `board.c:99` to 122, `control.c:265` to 272, `buses.toml:368` | a board loses 50 mm/s within 8 ms while the arm moves | a crash that breaks a gear | `boards_check.py:404` | stands on its brakes | none. M5 names the look after it |
| 36 | A board at 70 °C | `board.c:154`, `control.c:279` to 282, `buses.toml:372` | a sensor of a board reads it | a board or a motor that gets too hot | `boards_check.py:338` | slows down on its path, then stands on its brakes | none |
| 37 | A temperature sensor is lost | `control.c:274` to 286 | one that was there gives nothing any more | heat that nobody sees | `boards_check.py:353` | as 36. Set up again, the arm goes without it | none |
| 38 | One of our boards is silent | `control.c:287` to 291, `buses.toml:363` | 0.3 s | knocks, warmth and tool are felt by nobody | `boards_check.py:203` | as 36 | none |
| 39 | The tool is not the path's, is loose or in doubt | `control.c:306` to 313, `tool.c:101` to 118 | what the forearm board says | a tool that falls, or a path made for another | `tool_check.py:131`, `:338` | as 36 | none |
| 40 | With the ring open no further than 20 mm from the holder | `control.c:307`, `rule.c:98` to 102, `buses.toml:53` | the tool face goes farther | a tool that hangs by one head is carried off | `change_check.py:591`, `:1089` | the arm stands over the holder | none |
| 41 | The lock ring's torque for J6 | `limits.c:90` to 96, `buses.toml:40` | asked away from a holder, or for more than 10 s | a stuck tool that is twisted off its balls | `limits_check.py:261` | it is asked for anew | none |
| 42 | Speed rule | `rule.c:79` to 90, `path.c:61` to 63, `buses.toml:21` | an untried path takes elbow, tool face or tip over 0.15 m/s | a crash at speed | `bus_check.py:494` | the path is refused | M5, "the rules for speed" |
| 43 | Limits of a path | `path.c:50` to 58 | a point past a turning limit, or too far for one cycle | a wrong path | `bus_check.py:212` | the path is refused | none |
| 44 | The path runs dry | `path.c:93` to 95, `buses.toml:19` | less than 100 ms of it left | the computer hangs or is late | `bus_check.py:244`, `:422` | the arm comes to a stand on its path, and goes on with the next points | none |
| 45 | The computer is away | `link.c:278` to 285, `buses.toml:663` | 60 s without a word, the arm on and standing | drives that stay on with nobody there | `bus_check.py:462`, its last case | stands on its brakes | none |
| 46 | A path that ends at a touch | `control.c:315` to 362, `buses.toml:42` to 50 | J6's torque, the probe, the tool's wire, or a joint 1° behind | pressing on when something is met | `change_check.py:488`, `up_first_check.py:159` | the path ends too soon, and the program says so | A1, N5 |
| 47 | A brake that a person holds open | `control.c:414` to 423, `:582` to 601, `buses.toml:408` to 410 | not asked for again within 0.3 s. J2 and J3 only once somebody holds the arm | the arm falls on whoever opens it | `brake_check.py:103` | the brake shuts | none |
| 48 | All brakes shut as the program starts | `control.c:87` to 89 | every start | a brake that was left open | `brake_check.py:103` | nothing | none |
| 49 | Led by hand | `led.c:102` to 171, `buses.toml:412` to 418 | the speed rule, 45° a second, the joint's travel, 0.1 s without the weights | an arm that runs off with a hand at it | `lead_check.py:155` | the arm stands where it is | none. `requirements.md:62` asks for lines |
| 50 | Nothing starts by itself after a stop | `control.c:557` to 571, `:637` to 640, `safety.md:12` | any stop | an arm that moves unasked | `bus_check.py:398`, `:462` | a person sets it up | none |
| 51 | Made from the same `arm/buses.toml` | `watch.c:456`, `buses.toml:792` | another mark | numbers that are read wrongly | `bus_check.py:485`, `boards_check.py:292` | nothing moves until the boards have their new programs | none |

### Its second processor, the watch

What it does when it trips for nothing is the same everywhere: it shuts the gates, the joints miss their beat, and all six stand on their brakes within half a second. `watch_check.py:289` tries that it leaves a good arm alone.

| | Guard | Where | Trips on | Built against | Shown by | DFMEA |
|---|---|---|---|---|---|---|
| 52 | The gates are open only while its pin keeps changing | `control/README.md:50` to 51, `watch.c:735` to 740 | the watch hangs or restarts | a dead watch that says yes | `watch_check.py:228` | none |
| 53 | The gates are tried at every start, four ways | `watch.c:605` to 634, `control/README.md:143` to 158 | something passes a gate that should be shut, or nothing one that is open | a broken gate | `watch_check.py:207` | none |
| 54 | The gates shut by themselves | `watch.c:726` to 733 | they are shut and it did not do it | a broken circuit | `watch_check.py:207` | none |
| 55 | Before a drive goes on | `watch.c:208` to 218 | clamp not tried, sides joined, beat not listened for, target more than 0.2° from where the joint stands | a start that jumps, or that nothing could stop | `watch_check.py:166` | none |
| 56 | Off the path | `watch.c:396` to 398, `follow.c:70` to 127 | a target beside the path, too soon, or backwards | a first processor that lives and is wrong | `watch_check.py:122` | none |
| 57 | Past a limit | `watch.c:291` to 298, `:384` to 387 | a target past a turning limit and further out | the same | `watch_check.py:122` | none |
| 58 | Left behind, silent, fault | `watch.c:664` to 671 | a joint for 50 ms, and the first processor does not stop | the same | `watch_check.py:122` | none |
| 59 | Too strong | `watch.c:642` to 657 | a joint has more torque than it may there, or does not say | the shoulder's rear stops, a tool on the lock ring | `limits_check.py:216` | none |
| 60 | Shoulder in doubt with all its torque | `watch.c:660` to 662, `down.c:82` to 122 | 9°, by its own sum from the two boards | the same | `limits_check.py:216` | none |
| 61 | Settings and zeros | `watch.c:269` to 287 | one is changed while a drive is on, or a zero is taken that no person asked for | the same | `watch_check.py:122`, `:166` | none |
| 62 | A knock, or a wish to stop, that is not heeded | `watch.c:418` to 420, `:679` to 687 | 50 ms | the same | `boards_check.py:404`, `watch_check.py:122` | none |
| 63 | The power box, at pins of its own | `watch.c:104` to 121, `:682` to 684 | the first processor has not stopped 10 ms after the contacts opened | the same | `watch_check.py:122` | none |
| 64 | Led too fast | `watch.c:363` to 372 | elbow or tool face over the speed rule, over 50 ms | the same, with a hand at the arm | `lead_check.py:155` | none |
| 65 | The computer's side and the arm's metal are apart | `sides.c:30` to 71, `watch.c:690` to 700 | they are joined, looked at every 5 s | the next fault drives 19 A through a camera's wire and the computer | `watch_check.py:248` | none |
| 66 | The hot tool's contact in the power box | `watch.c:300` to 360 | the tool speaks on though the contact should be open | a contact that has welded | `tool_check.py:638`, `:702` | H2 |

### The boards themselves

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 67 | The chip's own watchdog | `Firmware/shared/chip/program.c:26` to 56, `control/README.md:38` | 0.1 s without a round of the program | a program that hangs | nothing: no program has run on a module yet (`todo.md:214`) | the module starts anew, and the arm stands on its brakes | none |
| 68 | Which place am I in | `control/README.md:131`, `buses.toml:376` to 380 | a resistor says another place | two programs or two boards taken for each other | `boards_check.py:471` | the board does nothing, and its light says so | N3 names the T boards |
| 69 | Isolation, and "no signal" means stop | `control/README.md:55`, `:56` | a wire breaks | 48 V on the computer's side, a stop that is not heard | the board check, `Hardware/boards/check.py` | stands on its brakes | none |
| 70 | The amps have to rise as the drives go on | `buses.toml:401` to 407, `Software/link.py:284` to 318 | they do not | the trunk on a joint's plug, past sensor and fuse | `boards_check.py:457`, `:500` | words on the page, and the arm goes on | none |
| 71 | A new program is on trial | `device.c:88` to 105, `buses.toml:382` to 399 | the board starts anew before it was kept | a bad program in a board inside the arm | `boards_check.py:575`, `:600`, `:773` | the old one runs again | none |

### At the tool

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 72 | A circuit reads the wire "tool present" | `forearm-board/README.md:50` to 59 | no tool, ring open, wire broken, on metal or on 48 V | 48 V on open contacts | `Hardware/boards/forearm-board/tool.py`, `tool_check.py:98` | the tool loses its 48 V and stays locked. The arm stands on its brakes | none |
| 73 | A memory, and two switches one behind the other | `forearm-board/README.md:61`, `:62` | the 48 V were gone, or one part is stuck | 48 V that come back by themselves | `tool.py`, `tool_check.py:724` | they are asked for anew | none |
| 74 | That circuit is tried with no tool on, once a minute | `forearm.c:161` to 175, `buses.toml:518` | it takes an "on" | a circuit that is dead, and nobody knows | `tool_check.py:515` | no tool gets 48 V until the board starts anew | none |
| 75 | After "off" the tool has to be empty | `forearm.c:178` to 185 | over 5 V after 0.3 s | contacts that part with 48 V on them | `tool_check.py:724` | as 74 | none |
| 76 | The program reads the wire as well | `forearm.c:189` to 195 | 5 ms outside the tool's range | a circuit that is broken | `tool_check.py:515` | the tool goes off | none |
| 77 | A tool came or went and the ring was not seen open | `forearm.c:139` to 150 | as it says | a switch that is stuck shut, or a broken wire | `tool_check.py:295` | "doubt": the arm goes nowhere until the ring was open and shut | none |
| 78 | "On" only under 54 V and with a steady wire | `forearm.c:221` to 229 | more volts, or 50 ms not yet over | a tool switched on in a hard stop, or as it slides on | `tool_check.py:479` | it waits | none |
| 79 | The board measures nothing | `forearm.c:244` to 254 | 0.3 s | a tool that nobody sees | `tool_check.py:534` | as 77 | none |
| 80 | The tool's line: only what is its own, four frames a round | `forearm.c:78` to 86, `buses.toml:483` | anything else | a tool that fills our line | `tool_check.py:376` | nothing | none |
| 81 | The tool's switch holds its current and its volts | `forearm-board/README.md:65`, `:66` | 4.6 A, under 31 to 34 V, over 63 to 71 V | a short in the tool | `tool.py`, `tool_check.py:461` | the tool goes off | none |
| 82 | A tool without its bridge, and its fuse of 0.1 A | `pad-board/README.md:17`, `:58` | a forgotten bridge, a short in the tool's thin wire | a tool that is taken for another, a wire that burns | nothing in the simulator | the tool is dead | none |
| 83 | The gripper motor's current | `buses.toml:552` to 561, `gripper-board/README.md:9`, `:10` | 2.5 A asked at the most, 3.9 A in the drive | jaws that break their teeth | nothing: no program drives it (`todo.md:99`) | not known | none |
| 84 | The gripper supply's fuse and diode | `gripper-supply/README.md:9`, `:11` | fuse of 1 A: 2 A for five seconds. Diode: the springs drive the motor | a half dead converter, volts that rise | by sum on that page | the motor is dead, the springs hold the jaws | none |
| 85 | The heater's two switches | `hotend-board/README.md:53`, `:54` | 320 °C, or 0.15 s without the program's beat | a heater that runs away | `Hardware/boards/hotend-board/heater.py` | no heat, the print is lost | `dfmea.md:134` |
| 86 | Six steps before each heating, and six rules while it heats | `hotend-board/README.md:72` to 77, `:87` to 92 | one of them fails | a switch that is dead, a sensor that is gone | `heater.py` for the steps. The program is not written | no heat | `dfmea.md:135`, `:136` |

### Metal

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 87 | Hard stops at J1, J2 and J3. J5's brackets meet | `mechanics.md:239` to 260 | a joint past its limit | a runaway that breaks a gear | `dynamics.py stops`, `CAD/loads.py`, `CAD/travel.py` | cannot | N3 and N7 name them |
| 88 | The lock ring's latch | `lock-contacts.md:24` to 26 | by its shape | a ring that opens by itself | `CAD/tool_mount.py` | cannot | none |
| 89 | A dark ring on the earth wire behind J4 and J6 | `manual/rules.md:33`, `buses.toml:106`, `:107` | a person looks at it | wires that are twisted by a turn | `limits_check.py:804` for when it may be asked | the joint is looked at once more | N1 |
| 90 | Zero pins at all six joints | `mechanics.md:262` | a person puts them in | a zero that is lost | `CAD/fit.py`, `limits_check.py:628` | cannot | N1, N4, N11 |

### The arm's computer

| | Guard | Where | Trips on | Built against | Shown by | When it trips for nothing | DFMEA |
|---|---|---|---|---|---|---|---|
| 91 | Every path is tried before it is sent | `moves/trial.py:101` to 128, `Software/planner.py:64` to 70 | nearer than 1 mm to anything drawn, over 80 % of a torque limit, past a limit | a crash with what is known | `job_check.py:77` | the job does not start, and says where | none |
| 92 | J6 feels both ends of the lock ring | `Software/change.py:146` to 153, `:197` to 226 | an end that comes too soon, or not at all | a tool carried off with its ring not quite shut, or left with it not quite open | `change_check.py:192`, `:318`, `:654` | the tool goes back, or a person is asked | none |
| 93 | The switch under the ring is read at every taking | `Software/lock_switch.py:49` to 61, `buses.toml:494` | not between 1.2 and 3.1° before locked, or 0.5° off its first readings | a switch that was set wrong or has slipped | `change_check.py:250`, `:261`, `:284` | no tool is taken until it was set again | none |
| 94 | A hot tool stays on | `Software/change.py:263` to 274, `buses.toml:534` | the nozzle is over 50 °C, or nobody can tell | heat that creeps up once its fan is off | `change_check.py:609` | the change waits | none |
| 95 | Up first waits for a person | `Software/up_first.py:42` to 56 | gripper on, a print that was cut off, a tool half on | a cup turned over, a nozzle frozen into the print | `up_first_check.py:127`, `:135` | a person looks and says so | A4, N10 |
| 96 | Up first: the board behind the shoulder feels itself upright | `Software/up_first.py:65` to 73 | more than 8° off | a loose board, or two taken for each other | `up_first_check.py:147` | the arm stays on its brakes | N3 |
| 97 | Up first: low limits, and 5° back when something is in the way | `Software/up_first.py:76` to 92, `:131` to 148 | a joint falls behind | a person or a thing that is pressed | `up_first_check.py:108`, `:159` | the arm stands on its brakes, and a person looks | A1, A2, N5 |
| 98 | Up first: the lights blink for 10 s | `Software/up_first.py:206` to 209 | every such move | somebody who does not expect it | `up_first_check.py:118` | cannot | A3 |
| 99 | A magnet mark judges itself | `buses.toml:111` to 123, `Software/magnet_marks.py:9` to 11 | no sensor, a field too wide or too narrow, two passes that differ | a wrong mark | `marks_check.py:225` | the pin | N3, N11 |
| 100 | No job on a first zero | `Software/link.py:460`, `Software/job.py:103` | a zero that is new and not yet set fine | work with a rough zero | `marks_check.py:148`, `fine_check.py:69` | five minutes with the probe | none |
| 101 | The probe looks at three places of its plate each time it is taken | `Software/plate.py:30` | 0.15 mm | a link that has slipped, a plate that has moved, a stylus that was knocked | `fine_check.py:144`, `:160`, `:176` | no job until a person has answered | none |
| 102 | A new zero far from the old one | `Software/by_hand.py:676` to 678, `buses.toml:84` | more than 2° between them | a pin that is not in | `limits_check.py:628`, `marks_check.py:264` | the person looks again | none |

## 3. The checklist, point by point

Points are numbered in the order of the list. Its section G has eight parts, so G2.4 is the fourth point of its second part. "Change (5)" means finding 5. The short names are those of part 2.

### A. Boundary and use

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| A1 | what is inside the system and what outside | **turned down** | lines begin with what the arm is to do (`dfmea.md:11`). A list of inside and outside would change none of them |
| A2 | use and surroundings | **in order** | `requirements.md:3`, `safety.md:9` to 11, `mechanics.md:55` to 60 |
| A3 | mounting, load, speed, nearness: the same everywhere | **in order** | one source, `arm/arm.toml:40` to 117 and `:395` to 397. Bench `mechanics.md:44` to 60, speed `safety.md:23` |
| A4 | work, set-up, zeroing, tool change, repair kept apart | **change (5)** | zeroing and the stop have their lines, a job has none. Tool changes have what-ifs without marks (`tool-change.md:199`) |
| A5 | stored energy | **in order** | line and capacitors `safety.md:57`, `:68`, `:80`; weight `dfmea.md:38`; springs `dfmea.md:65`, `gripper-supply/README.md:9`; mains `electrics.md:71` |
| A6 | from the part to the whole arm | **in order** | `dfmea.md:37` to 48 |
| A7 | no protection assumed that is not there | **in order** | the DFMEA counts neither the brake nor a rated stop as its answer (`dfmea.md:26`, `joints.md:55`). What the safety page claims is A9 |
| A8 | rules for people, with their limits | **in order** | `safety.md:9` to 19, `dfmea.md:38`, `:89` |
| A9 | no claim beyond what is shown | **change (1, 4, 8)** | `safety.md:14`, `:19`, `:77` |

### B. Functions and interfaces

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| B1 | the whole is drawn well enough | **in order** | `electrics.md:8` to 26, `developments_plans/ADR-003-who_controls_what/README.md:31` to 45 |
| B2 | what each thing is for, with a figure | **in order** | `requirements.md:21` to 30, and each board's "What it must stand", as `control/README.md:26` to 43 |
| B3 | critical interfaces named | **in order** | `accuracy.md:16` to 37, `lock-contacts.md:49` to 73, `arm/cables.py:10` to 17 |
| B4 | both sides of each | **in order** | every plug in every socket it fits, `arm/cables.py:16`; `contact-block/README.md:20` to 31 |
| B5 | areas agree on their figures | **in order** | one source in `arm/` and `CAD/dims.py`. `CAD/loads.py:37` to 42 reads the drawing's, the simulator's and the joints' own |
| B6 | failures at the interface | **change (5)** | they are tried (`tool-change.md:199` to 216), but plugs and tool lock have no line |
| B7 | what is shared | **in order** | `safety.md:98`, `electrics.md:24`, `control/README.md:62` to 69 |
| B8 | mistakes in assembly and repair | **in order** | `CAD/fit.py:5` to 25, `boards_check.py:471`, `:500` |
| B9 | a change is followed to its neighbours | **in order** | `behind.py:5` to 13 |

### C. The chain of a failure

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| C1 to C4 | effect, mode, cause, and a whole chain | **in order** | `dfmea.md:37` to 48, `:89` to 92, `:131`, `:132` |
| C5, C6 | different causes and effects kept apart | **in order** | one failure to a line, `dfmea.md:12`. M10, M11 and M12 are one cause with three effects |
| C7 | lost, weak, unwanted, late, wrongly told | **in order** | M1, M3, M6, M7, M8 (`dfmea.md:37` to 47) |
| C8 | does not act, and acts unasked | **in order** | a line against itself, `dfmea.md:19`, `:106`, `:122` |
| C9 | failures that hide | **in order** | `dfmea.md:12`, `:40` |
| C10 | start, stop, restart, update, power cut | **in order** | `zeroing.md:122` to 134, `bus_check.py:398`, `:462`, `boards_check.py:600`, `:773` |
| C11 | one, two at once, one cause for both | **in order** | `dfmea.md:12`, `:40` |
| C12 | misuse that one can foresee | **in order** | a hand on the main switch, `dfmea.md:39`, `todo.md:235` |
| C13 | at a level where something can be changed | **in order** | a gain, `dfmea.md:46`; a step of 0.1°, `dfmea.md:42` |

### D. From the DFMEA into the design

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| D1 | an answer for each | **change (5)** | every line there is has a verdict. The missing ones have none |
| D2 | answers sorted into six kinds | **turned down** | the verdicts say it in words. A label would change none |
| D3 | the answer names the thing it touches | **change (2)** | M1 names the bench and the arm, not the order of assembly |
| D4 | specific enough to build | **in order** | `dfmea.md:42`, `:45`, `:46` |
| D5 | a requirement one can measure | **in order** | `requirements.md:21` to 30, `buses.toml:202` to 351. The form "shall" is left out: it would be a second place for the same figure |
| D6 | links back and forth for every line | **turned down** | a table of links is kept by hand and gets old. The two links whose lack matters are findings 2 and 7 |
| D7 | in the design and not only in words | **change (1, 4, 8)** | `safety.md:14`, `:19`, `:77` |
| D8 | the sum looks at the cause itself | **in order** | `developments_plans/ADR-018-v3/spring/fall.py`, `up_first_check.py:108` to 170 |
| D9 | not resting on the sensor that failed | **change (3)** | `hotend-board/README.md:59` |
| D10 | independence looked into | **in order** | `control/README.md:50` to 56, `watch_check.py:207`, `:228`. One sentence about it is old, see part 4 |
| D11 | what the answer itself brings | **in order** | `dfmea.md:19`, `:62` to 71, `:106` |
| D12 | weighed again afterwards | **in order** | `dfmea.md:42`, `:46`, `:89` |
| D13 | S does not fall with O or D | **in order** | `dfmea.md:14`, `:113` |
| D14 | proposed is not done | **in order** | what waits has a closing condition, as `todo.md:150`, `:231` |
| D15 | put off openly | **change (3)** | `dfmea.md:136` waits for a table that has not come |
| D16 | accepted with its reasons | **in order** | `dfmea.md:38`, `:39`, `:131` |

### E. The marks

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| E1, E2 | S from what really happens, with its reason | **in order** | `dfmea.md:14`, `:89` to 92 |
| E3 | O is not falsely exact | **in order** | "(a)" for assumed, `dfmea.md:15`. Six alarming lines still have such an O, M1, A2, A4 and G1 to G3, which `dfmea.md:17` allows only until something shows it. G1 to G3 count only once the spring is built |
| E4, E5 | D is about today's design, and what one would see | **in order** | `dfmea.md:16`, `:89`, `:100` |
| E6 | no credit for a check that fails with the part | **in order** | `dfmea.md:90`, `hotend-board/README.md:59` |
| E7 | not by the product alone | **in order** | `dfmea.md:17`, `:18` |
| E8 | like things marked alike | **in order** | both motors side by side, `dfmea.md:35` to 48 |
| E9, E10 | known, told, estimated, unknown | **in order** | `dfmea.md:15`, `:24`, `joints.md:12` to 29 |
| E11 | which unknown could change a decision | **change (7)** | `dfmea.md:20`, `:73` name them. Three did not get onto the bench's list |
| E12 | how much hangs on an assumption | **in order** | `dfmea.md:50` to 58. `fall.py` counts with brakes of several strengths |

### F. Sums and simulations

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| F1 | what a model is for, and for which line | **in order** | each says in its head what it asks. Where it is made for a line it names it, `up_first_check.py:112`, `:128`, `:136` |
| F2 | inputs and limits written down | **in order** | `CAD/loads.py:5` to 21, `stop.py:33` to 44 |
| F3 | simplifications visible | **in order** | `CAD/fea.py:7` to 15, `CAD/tool_mount.py:10`, `safety.md:38` |
| F4 | it simulates that cause, in that order | **in order** | `stop.py:51` to 79, `watch_check.py:122` to 163 |
| F5 | effects that belong together | **in order** | weight, motion, brakes and gear, `dfmea.md:39`; joints and line, `supply.py:78` |
| F6, F7 | worst cases, not only by chance | **in order** | 6,000 chance poses, `dynamics.py:79`; all directions of three joints, `dynamics.py:463`. And each real path is summed before it runs, `moves/trial.py:114` to 117, which catches what chance missed |
| F8 | near a limit | **in order** | `dynamics.py:691`, `CAD/tool_mount.py:35`, `:36` |
| F9 | tolerances with a real spread | **in order** | `arm/tolerance.py:13` to 18, `buses.toml:63` |
| F10 | usual, worst and uncertain apart | **in order** | `accuracy.md:45`, `dfmea.md:39` |
| F11 | mesh and steps | **in order** | `CAD/fea.py:5`, `:14`, `:15` |
| F12 | a second way for what matters | **in order** | two sums, `dfmea.md:46`; an independent review, `dfmea.md:71`; hand sums and finite elements, `check.py:60`, `:61` |
| F13 | signs, units, frames | **in order** | `bus_check.py:494`, and one source in `arm/` |
| F14 | a pass is not claimed for more | **in order** | `safety.md:91`, `hotend-board/README.md:59` |
| F15 | margin defined | **in order** | `CAD/loads.py:68`, `dfmea.md:50` to 58 |
| F16 | what eats the margin | **in order** | `CAD/tool_mount.py:35`, `lock-contacts.md:30`, `accuracy.md:45` |
| F17 | no old result behind a line | **change (9)** | `dfmea.md:105` |
| F18 | checks that do not share one mistake | **in order** | planted mistakes, `change_check.py:303`, `:429`, `:708`, `watch_check.py:40`. What both processors read wrongly from `arm/` neither would see, and the page says so (`developments_plans/ADR-003-who_controls_what/README.md:45`) |

### G1. Joints, brakes, weight

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G1.1 | torque with weight, load and motion | **in order** | `arm/sizing.py`, `dynamics.py:79` to 130 |
| G1.2, G1.3 | for good, short, peak, brake and gear apart | **in order** | `dfmea.md:39`, `:50` to 58 |
| G1.4 | the maker's data | **in order** | `joints.md:12` to 29, with the papers in `Hardware/vendor/` |
| G1.5 | no figure for the brake | **change (2)** | the trial is the answer to that, and it is not in the order of assembly |
| G1.6 | the order of things as the power goes | **in order** | `zeroing.md:130`, `safety.md:40` to 45 |
| G1.7 | holding, catching, shock, heat | **in order** | `dfmea.md:37`, `:39`, `:40`. The heat of catching again and again is no case here: ordinary stops brake with the motors |
| G1.8 | one joint behaves otherwise | **in order** | `bus_check.py:285` |
| G1.9 | what a spring brings | **in order** | `dfmea.md:62` to 71 |
| G1.10 | what is allowed fits torque and brake | **in order** | `arm/arm.toml:40` to 117, `arm/sizing.py`, `safety.md:13` |

### G2. Motion, knocks, structure

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G2.1 | masses from the CAD | **in order** | `sim/model.py:10`, `:11` |
| G2.2 | tools and loads | **in order** | `arm/arm.toml:394` to 397, `dfmea.md:48` |
| G2.3 | torque, force, give and contact apart | **in order** | `dynamics.py:4` to 13 |
| G2.4 | hardest poses and mixes | **in order** | `dynamics.py:448` to 478, `moves/trial.py:114` to 117 |
| G2.5 | speed, stop and load agree | **in order** | `buses.toml:24`, `safety.md:40` to 45 |
| G2.6 | one limit for all is not taken as safe | **in order** | `safety.md:25` to 28, `dfmea.md:44` |
| G2.7 | base plate and bench | **in order** | `CAD/loads.py:56`, `:57`, `:221` to 226 |
| G2.8 | load path and screws | **in order** | `CAD/loads.py:5` to 21, `CAD/fea.py:7` to 15 |
| G2.9 | vibrations | **in order** | `dynamics.py:213`, `:273`, `dfmea.md:46` |
| G2.10 | no ideal clamping | **in order** | `CAD/fea.py:8` says that the real part is a little softer |

### G3. The 48 V

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G3.1 | all states of the supply | **change (6)** | the mains are taken as bridged for good |
| G3.2 | several joints brake at once | **in order** | `supply.py:78` |
| G3.3 | capacitors, wires, thresholds | **in order** | `safety.md:68`, `:80`, `electrics.md:319` |
| G3.4 | thresholds in step | **in order** | 54, 56.2 to 57.4 and 60 V: `safety.md:68`, `clamp/README.md:21` |
| G3.5 | a dead or stuck braking module | **change (8)** | clamp, trial and heat switches are there. The look at 55 V is not |
| G3.6 | heat in the power parts | **in order** | `clamp/README.md:42` to 54, `accuracy.md:45` |
| G3.7 | what goes dark together | **in order** | `safety.md:74`, `electrics.md:22` |
| G3.8 | a protection that takes needed power away | **in order** | `safety.md:33` to 48 |
| G3.9 | plugs, wires, fuses | **in order** | `arm/wiring.py:7` to 11, `electrics.md:29`, `:80` |
| G3.10 | earth, returns, wrong plugs | **in order** | `electrics.md:24` to 43, `arm/cables.py:16` |

### G4. Stops

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G4.1, G4.2 | kinds of stop, and what each state does | **in order** | `safety.md:33` to 51, `buses.toml:759` to 777 |
| G4.3, G4.4 | single faults, and wires that touch | **in order** | `stop.py:51` to 79, `dfmea.md:131` |
| G4.5 | two ways that are really two | **in order** | `electrics.md:72`, `safety.md:52` |
| G4.6 | a restart does not clear a fault | **in order** | `buses.toml:812`, `box.c:37` to 47 |
| G4.7 | reset moves nothing | **in order** | `safety.md:12`, `control.c:637` to 640, `bus_check.py:398` |
| G4.8 | the hot tool by itself | **in order** | `electrics.md:73`, `dfmea.md:131`, `:132` |
| G4.9 | stop times with their assumptions | **in order** | `safety.md:38` to 47, `todo.md:152` |
| G4.10 | no rated safety claimed | **in order** | `joints.md:55` |

### G5. Cables

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G5.1, G5.6 | whole travel, several joints at once | **in order** | a wire is tied on both sides of its joint and twists only between the two, `Hardware/cables/holds.py:1`. With several joints turned the simulator looks, `Hardware/cables/turn.py:2` |
| G5.2 | still and moving parts | **in order** | `Hardware/cables/holds.py:1`, `arm/wiring.toml:21` |
| G5.3 | bends, twist, slack | **in order** | `arm/wiring.toml:21` to 31, `Hardware/cables/check.py:6`, `:7` |
| G5.4, G5.10 | against today's CAD, also after a change | **in order** | `Hardware/cables/check.py:3` to 4 says "out of date" |
| G5.5 | how stiff a wire is taken | **in order** | `Hardware/cables/turn.py:1`, `:2`, `arm/wiring.py:7` to 10 |
| G5.7, G5.8 | twist after a power cut, and what waits for it | **in order** | `buses.toml:106`, `:107`, `:815`, `limits_check.py:778`, `:962` |
| G5.9 | the look at the ring on the wire | **in order** | `manual/rules.md:33`, `limits_check.py:804` |

### G6. The tool lock

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G6.1 | ways to fail kept apart | **in order** | `tool-change.md:199` to 216 |
| G6.2 | hold, torque, repeat, play | **in order** | `CAD/tool_mount.py:1` to 10 |
| G6.3, G6.5 | friction over its range | **in order** | `CAD/tool_mount.py:36`, `lock-contacts.md:28`, `:31` |
| G6.4 | springs, pressure, wear | **in order** | `lock-contacts.md:24` to 35, `:49` to 73 |
| G6.6 | where the switch sits | **in order** | `Software/lock_switch.py:1` to 10, `change_check.py:250` |
| G6.7 | "locked" not from one vague sign | **in order** | `Software/change.py:146` to 153 |
| G6.8 | tools in the arm's sums | **in order** | `arm/arm.toml:394` to 397, `dfmea.md:48`. The trial of a path leaves out what a tool holds (`moves/trial.py:8`). N6 has what follows |
| G6.9 | what each remedy asks in turn | **in order** | `lock-contacts.md:22` to 31 |

### G7. Programs and lines

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G7.1 | told, measured and kept apart | **in order** | `buses.toml:758` to 823 |
| G7.2 | late, lost, doubled | **in order** | `bus_check.py:410`, `:422`, `:438` |
| G7.3 | turns and lost zeros | **in order** | `zeroing.md:97` to 118, `limits_check.py:731` |
| G7.4 | what a watchdog can do | **in order** | `control/README.md:38`, `watch_check.py:228` |
| G7.5 | failures of a CAN line | **in order** | `lines.c:121` to 152, `boards_check.py:235`, `bus_check.py:274` |
| G7.6 | protection does not need the broken line | **in order** | `buses.toml:12`, `safety.md:48` |
| G7.7 | restart, half an update, other text | **in order** | `boards_check.py:600`, `:710`, `:752`, `:773`, `bus_check.py:485` |
| G7.8 | limits that cannot be passed by | **in order** | `path.c:50` to 63, `watch.c:291` to 298 |
| G7.9 | the order of events | **in order** | `watch_check.py:289`, `change_check.py:734`, `:909` |
| G7.10 | the simulator has the firmware's states | **in order** | it runs the firmware itself, `watch_check.py:5` to 8 |

### G8. Making and repair

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| G8.1, G8.2 | tolerances, and how they add up | **in order** | `accuracy.md:16` to 37, `arm/tolerance.py:5` to 18. Gears and bearings are inside the bought joints |
| G8.3 | clamping moves a datum | **in order** | `developments_plans/ADR-018-v3/clampings/each-clamping.md:1` to 5 |
| G8.4, G8.5 | material, friction, screws | **in order** | `CAD/loads.py:13` to 21, `lock-contacts.md:24`, `manual/rules.md:21` |
| G8.6 | an order of assembly that works | **in order** | `CAD/fit.py:5` to 25, `check.py:29` |
| G8.7 | nothing springs or falls in a repair | **in order** | `Software/change.py:412`, `manual/the-first-power.md:54`, `dfmea.md:65` |
| G8.8 | CAM with the real clamping | **in order** | `CAD/cam.py:1` to 14 |
| G8.9 | the sums are of the drawn shape | **in order** | `CAD/fea.py:1` |
| G8.10 | the same revision everywhere | **in order** | `behind.py:5` to 13, `CAD/drawing.py:5`, `check.py:24` |

### H. Across the areas

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| H1 | failures that cross areas | **in order** | `dfmea.md:39`, `:100` |
| H2 | the shared supply | **change (6)** | M11 has it, but for a mains cut that lasts |
| H3 | a cable with several signals | **in order** | `safety.md:52`, `control/README.md:26` to 43, `t-board/README.md:40` to 54 |
| H4 | movement that breaks wires | **in order** | `dfmea.md:98`, `arm/wiring.py:7` to 11 |
| H5 | warmth | **in order** | `accuracy.md:43` to 73, `dfmea.md:42`. For the brake's trial see part 4 |
| H6 | a program that hides a fault | **in order** | a doubt stays, `gravity.c:90`, `buses.toml:811`, `:812` |
| H7 | a remedy that harms another area | **in order** | `dfmea.md:71`, `:121` |
| H8 | the greatest shared things have a line | **in order** | `dfmea.md:38` to 40 |

### I. Keeping track

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| I1 | each line can be named | **in order** | M, G, A, N and H with a number, `dfmea.md:37` to 132 |
| I2 | links to what it touches | **change (2, 7)** | see D3 and E11 |
| I3 | a claim links to what shows it | **change (1, 4, 8)** | three sentences of `safety.md` have nothing behind them |
| I4 | what shows it is of today | **change (9)** | `dfmea.md:105` |
| I5, I6 | what to run again after a change | **in order** | `behind.py:5` to 13, `check.py:23` to 81, `requirements.md:11` |
| I7 | the DFMEA follows the design | **change (9)** | it has no such rule |
| I8 | closed only with something shown | **change (3)** | the item in `todo.md:222` could close without the rule that counts |
| I9 | accepted risks keep their reasons | **in order** | `dfmea.md:38`, `:39`, `safety.md:72` |

### J. Seeds

| Point | In a few words | Outcome | Evidence, or the reason |
|---|---|---|---|
| J1 | the shoulder's brake | **change (2)** | weighed and answered, but the answer is not in the order of assembly |
| J2 | the fall as the power goes | **in order** | `dfmea.md:38` to 40. Run again, and it agrees |
| J3 | the stop's model | **in order** | `stop.py:51` to 79. Run again, and it passes. Two faults at once are left out on purpose, `dfmea.md:12` |
| J4 | several joints at once | **in order** | as G2.4 |
| J5 | twist at J4 and J6 | **in order** | as G5.7. The arm runs no job until it is known |
| J6 | cables with several joints turned | **in order** | as G5.1 |
| J7 | friction in the tool lock | **in order** | as G6.3. The remedies changed the metal, `lock-contacts.md:22` to 31 |
| J8 | the line as joints brake | **change (8)** | clamp and trial are there. One sentence is not true |
| J9 | an angle that looks right and is not | **in order** | `zeroing.md:97` to 134, `limits_check.py:731` to 1046 |
| J10 | tolerances | **in order** | as G8.1 |

## 4. What I did not look at, or could not settle

- **Run again,** all with a pass or in agreement with the pages: `arm/sizing.py`, `sim/stop.py`, `sim/supply.py` (it gives no verdict), `CAD/fit.py`, `Firmware/pins.py` and `docs/developments_plans/ADR-018-v3/spring/fall.py`. The long simulations and the whole `check.py` were not run. That a check exists and what it tries I read. That it passes on this commit I take from the project.
- **Not read, or only the first page:** the circuit diagrams and boards as drawn, the chips' own layer of the firmware, `toolpath/`, `film/`, most of `sim/apps`, the scripts for gripper, probe and skin, and the ADRs that no page of this subject points to.
- **Does the rule against a slipped sensor trip in time?** Full heat for 10 s and less than 10 °C more: a loose sensor close to the block may get warmer than that. By thought it holds, as the first seconds decide. A sum of the block's warmth would settle it.
- **Would 10 mm back free a hand at all?** I did not simulate it. Finding 1 says why I would not build it.
- **The joint's own fault for falling behind** (guard 23) is simulated, and I found no check that trips it on purpose. The watch's rule for the same case has one.
- **Is the brake's trial done cold or warm?** Neither page says. The brake is asked for after work as well, when the joint is warm.
- **How long does the UPS hold?** No page says, and I did not look it up.
- **The hot plate** is named (`docs/safety.md:74`) and no part is chosen. If one comes, its heater needs the same look as finding 3.
- **Small words that are old,** too small for a finding:
  - `docs/developments_plans/ADR-003-who_controls_what/README.md:45` says that the watch shares only numbers and packing with the first processor, and does not know the speed rule. Since the arm can be led by hand it has the same `rule.c` in it (`Firmware/build.py:35`, `Firmware/control/watch/watch.c:11`). A mistake there would be in both. The lines for leading by hand should count on that.
  - `docs/mechanics.md:74` and `:78` still have 24 V at the tool mount, where it is 48. `:123` says that a program is being written that exists.
  - `docs/dfmea.md:44` sends the reader to "Avoiding a crash" for the look after a knock. It stands at `docs/safety.md:100`.
