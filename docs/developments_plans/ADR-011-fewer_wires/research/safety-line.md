# Can the safety line through the arm go?

- **Asked:** Can the hard-wired safety line through the arm go, with software and watchdogs in its place?
- **Came out:** It can go, but not for software: a second stop contactor in the power box takes its place, as the third way to stop. It saves 4 wires in five bores and 44 crimps. v2 took it without waiting for a bench: [ADR-013](../../ADR-013-v2/README.md).
- **When:** 2026-12-28

A study for the decision record, 2026-12-28. Nothing in the repo was changed.

Marks: **[repo: file]** read here. **[tried]** a run of the repo's own script, or of a scratch copy. **[web n]** fetched, see Sources. **[search]** seen only in a search result's summary. **[own]** my general knowledge, not checked.

## The question

Can the hard-wired safety line leave the arm, with software and watchdog timers in its place? Every wire is one more place for a poor contact, and safety is to stay in the hardware. To answer: what takes the line's place when a program hangs, a board dies or a cable parts; which faults then need two failures and which one; how many wires each bore loses.

## Where the arm stands

**What the line is.** Four thin wires of 0.1 mm²: channel 1 with its return, channel 2 with its return. They bring 24 V from the power box to the two safe-stop inputs of every joint, in one socket and out of the next, J1 to J6. No board of ours is in it. [repo: `arm/wiring.toml`, `docs/electrics.md` "Data", ADR-001 section 1]

**In the box.** Each plus wire hangs on one delayed contact of the safety relay, behind a fuse of 0.5 A and a diode. The same contact holds the stop contactor (wire 1) or the supply relay (wire 2), which tells the 48 V supply to run. [repo: `sim/stop.py`, `docs/electrics.md`]

**What it takes up.**

| Bore | Wires in it | Of them the line | Full today | Full without it |
|---|---|---|---|---|
| J1 | 25 | 4 and a sleeve | 32 % | 28 % |
| J2 | 17 | 4 and a sleeve | 24 % | 19 % |
| J3 | 15 | 4 and a sleeve | 33 % | 27 % |
| J4 | 21 | 4 and a sleeve | 38 % | 32 % |
| J5 | 21 | 4 and a sleeve | 38 % | 32 % |
| J6 | 13 | none | 22 % | 22 % |

45 % is allowed. [tried: `python arm/wiring.py`; the counts and the last column by its own loader and formula, in a scratch script] The thin wires outlast the thick ones in every bore [repo: `docs/electrics.md`]. So the line limits neither room nor life. It costs handwork and contacts: six cables, eleven 4-pin plugs, 44 crimps on very thin wire, five sleeves; in the box four of eleven terminals, two fuses and two diodes; four of the bench lead's five wires. [repo: `arm/cables.toml`, `BOM.csv`, `docs/electrics.md`]

**What takes the drive away with no program of ours.**

| What happens | What the line does | What acts besides |
|---|---|---|
| Stop button, grip let go, braking module too hot | half a second later both wires lose their 24 V: every joint is told to stop | in the same instant contactor and supply relay cut the 48 V. No drive 0.57 s after the button |
| The 24 V supply dies | the same, at once | the contactor drops |
| A wire of the line parts, a plug comes off, its fuse or diode opens | the joints behind the break let go, unbraked. Those before it drive on until the controller stops them | nothing: the 48 V stays on |
| 48 V touches one wire, or both | the joints' inputs stay fed | the diodes keep it from the relay's coils, and the 48 V is still cut |

[repo: `docs/safety.md`, `sim/stop.py`; tried: its output]

**What the line does not do.**

- **It does not cut the 48 V.** Contactor and supply relay do, in the box.
- **It plays no part when a program hangs or a board dies.** No program can open it. A hung control board is caught by each joint's own heartbeat watchdog after 50 ms, a wrong one by the watch's gates within 4 ms. A dead board on the arm ends the job in an orderly stop after 0.3 s. [repo: ADR-003, the control board's page, `arm/buses.toml`, `docs/joints.md`: "No relay for a hung computer in the button's loops"]
- **It is not a rated safe torque off.** A setting, 0x253B, switches it off. The two manuals disagree on how it ships. No paper gives a rating. The user manual v1.27 adds a mode 4: "stop the machine with a ramp-down". A ramp needs the drive, so the joint's own program reads the input (my reading). [repo: EYOU's user manual 5.7, `docs/joints.md`] "No program involved" is true of the box. In the arm it is "no program of ours".

**The line is the third way to stop on the button.** A scratch copy of `sim/stop.py` with the joints' inputs bridged [tried]: every single failure still ends without drive. With nothing broken after 0.67 s, where it is 0.57 today. With the contactor stuck after 0.76 s, by the supply relay alone: 0.06 s over the script's own 0.7, and resting on 0.1 s that the script assumes for the supply. The arm stands on its brakes 0.37 s after the button either way [repo: `docs/safety.md`].

**One fault in the box is found by nothing:** the two wires that switch the supply touch each other. The supply then always runs, and the next reset passes [tried: `sim/stop.py` prints "runs"]. Today the line covers that.

## Industrial against hobby practice

**Industrial arms and cobots**

- **Two channels are the rule.** The robot standard of 2011 asks performance level d with a Category 3 structure, or SIL 2 with one fault tolerated [web 3]. Category 3 means that no single fault loses the function. Categories B, 1 and 2 have one channel; 2 adds a test from time to time [web 2]. One program with a watchdog is Category 2 at best [own].
- **An emergency stop ends with the power removed.** Only stop categories 0 and 1 are allowed for it. Universal Robots: "Command all joints to stop and upon all joints coming to a monitored standstill state, power is removed", at PL d, Category 3 [web 1]. That is this arm's two steps.
- **In a drive, safe torque off is a circuit.** Two inputs, each cuts the supply of the transistors' drivers. The processor only diagnoses [web 4].
- **Cobots have no hard-wired line to each joint.** The stop travels on the joints' bus, by a rated protocol between rated electronics in every joint. At UR the communication "within the robot (between joints)" is "SIL 2 for safety data" [web 1]. Safety over EtherCAT guards each frame with a CRC, a connection number and a watchdog, up to SIL 3, with no separate safety cable (a drive maker's page) [web 5]. CANopen Safety (EN 50325-5) is approved up to SIL 3 [web 6]; on the same CAN wires each message goes twice, the second time inverted, and its timing is watched [search].
- **EYOU's own EC05, built from these joints:** the button "cut[s] off the power supply of the robotic arm; the brake of the robotic arm engages" [repo: EYOU's arm manual, table 5-3]. Whether a safe-stop line runs inside it is not said.

**Hobby and open arms**

- **moteus drive:** a watchdog on commands. A late one puts it into a mode that damps the motion and that only a stop command ends. It can be switched off [web 7]. **ODrive:** a watchdog per axis that disarms the motor [search: forum posts].
- **da Vinci Research Kit:** a hard-wired chain through all its controller boxes, which has to be closed for the motor supplies to come on [web 8].
- **uFactory xArm:** the manual's table reads: emergency stop, the arm's power off. The copy is garbled [web 9].
- **AR4, PAROL6:** no description of their stop found. Most printed arms have neither brakes nor a stop circuit, and the plug is the stop [own].

**The pattern.** Hobby: one program, a watchdog, and cutting the supply. Industry: two channels; where the wires through the arm went, rated electronics in every joint took their place, never a plain watchdog. EYOU's joints offer neither safety protocol and no rating [repo: no such word in EYOU's manuals].

## The options

| | Line's wires in a bore | A program hangs, a board dies | Button pressed, the arm keeps its drive: what must fail | One fault that drops the arm unbraked | Costs | A person relies on |
|---|---|---|---|---|---|---|
| **1. As it is** | 4 in J1 to J5 | the watchdogs | three: contactor, the supply's switch-off, the joints' safe stop | any of the line's 48 contacts, 44 in plugs and 4 under screws | nothing | button and grip, hard-wired in the box; a third stop in the joints |
| **2. Three wires, one return for both** | 3 | the same | the same three | 36 contacts | six plugs wired otherwise | the same |
| **3. Our boards feed the inputs, by bus and watchdog** | none in J1 to J3; 4 in J4 and J5 | a T board that dies or starts anew lets its joint go | three, the third through two programs | a T board starting anew | 24 V and two switches on four boards, laid out and read again; safety firmware on them | the same box, and boards that were kept out of safety on purpose |
| **4. No line, the box as drawn** | none | the watchdogs | two: contactor and the supply's switch-off. One fault of the second is found by nothing | the line's are gone | less of everything; one setting against EYOU's warning | button and grip, relay, contactor, supply relay |
| **5. No line, a second contactor in the box** | none | the watchdogs | three: two contactors and the supply's switch-off. Both contactors are tried at every reset | the line's are gone | as 4, and one contactor | as 4, with nothing unchecked |

In every option the supply, the main fuse and the trunk can each drop the arm alone, as today. A rated stop over the bus is no option: these joints cannot do it.

**1. As it is.** A third stop behind two hard-wired ones, and it reaches into the joints. Its price: one of its contacts opening for a moment is the worst kind of stop. The joints behind it let go at once, and the arm falls until the brakes bite, 45 to 115 mm at the tool [repo: `docs/safety.md`]. It is also the one way by which a fault in the twisting harness reaches the stop circuit: the diodes and fuses only keep that out, and six of the failures in `sim/stop.py` exist only because of the line.

**2. Three wires.** The two returns are one point in the box already [repo: `docs/electrics.md`], and EYOU draws them joined [repo: user manual, figure 4-7]. One wire less in five bores, eleven crimps less. It changes little.

**3. Our boards feed the inputs.** "Software and watchdog timers" taken literally. Each T board and the forearm board would give 24 V to its joint only while it hears the control board and its own watchdog is fed. J5 and J6 still need the line through J4 and J5. The joint's stop then hangs on a board that shares its supply with the motors. ADR-001 says of these boards: "may trip and start again. Nothing that keeps the arm safe hangs on them." Here each restart would drop a joint. It costs the most and protects the least.

**4. No line, the box as drawn.** The inputs stay empty and 0x253B is set to 0. Out go six cables, eleven plugs, five sleeves, two diodes, two fuses, eight terminals with the bench lead's, and six rows of `sim/stop.py`. Hung programs, dead boards and parted cables are handled exactly as today. The button keeps two hard-wired ways, 0.1 s later. Against it: EYOU writes "It is prohibited to set the STO Fault Mode to 0 (Disabled) during normal operation" [repo: user manual 5.7], though the same manual ships it at 0. And the unfound fault above leaves one way where everybody counts on two.

**5. No line, a second contactor.** As 4, with the third way put back where nothing twists: a second contactor of the same type in series, its telltale contact in the reset loop. A stuck one is found at the next reset, as today's is. A way with no part at all: the control board already has the wire "48 V is there" [repo: the control board's page], and 48 V before the reset means that the supply runs unasked. That is a check by program, and the firmware does not seem to read that wire yet [repo: `Firmware/control/core/port.h`, a quick search only].

## Recommendation

**Take the line out of the arm and put a second stop contactor into the power box (option 5). Decide it once the first joint has been on the bench; until then the line stays as drawn.**

- **The owner's aim is met, the owner's means is not.** Watchdogs already do all that watchdogs can do here, and the line never did their work. The line is a further way to stop on the button. That is hardware, and its place is the box, in screw terminals, tried at every reset; not boards on the arm.
- **The saving is modest, and it is not room:** 4 of 15 to 25 wires in five bores, 44 crimps, and the cause of an unbraked drop that the line itself adds.
- **Nothing rated is lost.** The joint's program reads its input, and a setting switches it off.
- **It follows practice:** industry and EYOU's own arm cut the power. Where industry dropped the wires, it put rated electronics into the joint, which these joints do not have.

**What would change it**

- The bench shows that the input takes the torque away by circuit, at once, in every mode: then the line is a true channel of its own. Keep it, as 1 or 2.
- A joint does not run with empty inputs in any mode: then 4 and 5 need 24 V at six joints, and 1 is cheaper.
- People are to come nearer than today's rules allow: then none of these is enough. That takes rated joints.
- The twist test shows no trip of the line in 5,000 swings and the owner wants the stop in the joints: it costs four thin wires.

## What only the bench tells

1. **What the safe-stop input is.** One input pulled, then both, with the drive busy, in modes 3 and 4: does the torque go at once, or does the joint slow down first? The first half is on the bench list already.
2. **Does a joint run with nothing in its safety sockets:** 0x253B at 0, and at 2. Is there a lasting alarm, and is it the same after the power was off?
3. **The contactor bridged, the button pressed:** how long does the arm keep its drive when only the supply relay acts? The script assumes that the supply holds 0.1 s.
4. **How often the line trips by itself.** The twist test at J1 has the line in it already: a joint on it, and its safe-stop faults counted over the 5,000 swings.
5. **If the line stays:** does an input stand 48 V, should a wire of the line touch the trunk?

## Found wrong or contradictory in the repo

- **`docs/todo.md`, the study's own line:** "today a board on the arm, or a cable that parts, takes the 48 V away with no program involved". No board on the arm is in the line or can cut the 48 V [ADR-001 section 1, `docs/electrics.md`]. A parted safety cable takes the drive from the joints behind it and leaves the 48 V on [`docs/safety.md`, `sim/stop.py`]. And when a program hangs or a board dies, the line has no part today.
- **Mode 4 of 0x253B** is in EYOU's user manual v1.27, whose own table still says 0 to 3. `docs/joints.md` and `sim/eyou_joint.py` do not know it.
- **The supply's two switching wires touching** is found by nothing, by `sim/stop.py`'s own output. `docs/electrics.md` names the wrong plug that does the same, but no page says that nothing finds it.
- **ADR-003's table** gives 10, 10 and 8 thin wires in J1 to J3. With the cameras' pairs of the day after it is 22, 14 and 12 by `arm/wiring.toml`.

## Sources

**In the repo:** `docs/todo.md`, `docs/safety.md`, `docs/electrics.md`, `docs/joints.md`, ADR-001, ADR-003, `arm/wiring.toml`, `arm/buses.toml`, `arm/cables.toml`, `BOM.csv`, `sim/stop.py`, `sim/eyou_joint.py`, `Hardware/boards/control/README.md`, `Firmware/control/core/`, EYOU's user manual v1.27 (2.4.5, 4.2.5, 5.7), communication manual v1.12 (0x253B, 0x5454), EC arm manual v1.1 (table 5-3).

**Tried:** `python sim/stop.py`, `python arm/wiring.py`, and a copy of `sim/stop.py` with the joints' inputs bridged, in `stop_no_line.py` in the researcher's scratch folder `research-safety`, which is not kept.

**Fetched**

1. Universal Robots, e-Series safety functions, 2018: https://www.universal-robots.com/media/1804320/e-series-functional-safety.pdf
2. Wikipedia, ISO 13849: https://en.wikipedia.org/wiki/ISO_13849
3. Texas Instruments, SPRY347, quoting ISO 10218-1: https://www.ti.com/document-viewer/lit/html/SPRY347/GUID-3DA5E464-4391-4248-B254-73C740E37ABB
4. Texas Instruments, TIDA-01599, a safe torque off design: https://www.ti.com/tool/TIDA-01599
5. Synapticon, on Safety over EtherCAT: https://www.synapticon.com/en/motion-control-academy/fsoe-functional-safety-over-ethercat
6. CAN in Automation, newsletter 2/2025, on CANopen Safety: https://can-cia.org/fileadmin/cia/documents/publications/cnlm/june_2025/cnlm_25-2_p21_canopen_safety_gains_acceptance_in_mobile_machine_networks_holger_zeltwanger_olga_fischer_cia.pdf
7. mjbots, moteus timeout mode: https://mjbots.github.io/moteus/troubleshooting/timeout-mode-11
8. da Vinci Research Kit, emergency stop: https://dvrk.readthedocs.io/main/pages/setup/estop.html
9. uFactory xArm manual, page 54, a copy: https://www.manualslib.com/manual/3211390/Ufactory-Xarm.html?page=54

**Seen in search summaries only:** how a CANopen Safety message is built (CAN in Automation, 2017, https://www.can-cia.org/fileadmin/cia/documents/proceedings/2017_rupprecht.pdf); ODrive's watchdog (https://discourse.odriverobotics.com/t/communication-watchdog/1841).

**Not found or not reached:** the stop of the AR4 and of the PAROL6 (its page gave 404); the EtherCAT group's own page and Mecademic's manual (both refused); the wording of ISO 10218-1 and IEC 60204-1 themselves, which are sold; the 2025 edition of the robot standard; whether EYOU's EC05 carries a safe-stop line inside; the circuit behind a joint's safe-stop input.
