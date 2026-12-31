# Fewer CAN lines by running them faster: a study

- **Asked:** Can faster CAN lines save wires through the arm's joints?
- **Came out:** Hardly, so the lines stay as they are. One CAN FD line for everything would save 4 of 25 wires at J1 and none in the wrist, and no board of the arm can speak it today.
- **When:** 2026-12-28

Study only, 2026-12-28. Nothing in the design was changed. It covers part 2 of "Fewer wires through the arm" in `docs/todo.md`.

**How each claim is marked:** **[R file]** read in this repo. **[F n]** fetched from the web and read, source n at the end. **[S n]** seen only in a search result's summary, the page not opened. **[K]** my own general knowledge, not checked. **[Σ]** my own sum from the repo's figures (`load.py`, `load2.py` in the researcher's scratch folder `research-can`, which is not kept).

## 1. The question

The owner, 2026-12-26: "Replace/reduce the number of CANs with high speed CANBUS", because "More wire also means more chance of poor contact, and more place to fail." The to-do asks: which bit rates the joints take by their own manual, whether joints and boards can share a faster line, what one faulty device then does to the others, and how many wires that saves.

**Short answer.** On paper the joints take a faster kind of CAN: CAN FD, with 5 Mbit/s for the data. One line could then carry everything. It would save 4 of 25 wires at J1, 4 of 17 at J2, 2 of 15 at J3, none in the wrist, and one plug of 22. No board of ours can speak it today. Recommendation: keep the lines as they are.

## 2. Where the arm stands

Four lines, classic CAN at 1 Mbit/s, 120 Ω at both ends. The cycle is 2 ms, and a line may be 60 % busy [R `arm/wiring.toml`, `arm/buses.toml`, `arm/buses.py`].

| Line | Who is on it | Bores it passes | Busy at worst [Σ] |
|---|---|---|---|
| CAN A | control board, J1, J2, J3 | J1, J2 | 45.6 % |
| CAN B | control board, J4, J5, J6 | J1 to J5 | 45.6 % |
| CAN C | control board, three T boards, forearm board; the tool behind it | J1 to J3 | 19.5 %; 43.4 % with a tool that sends all it may |
| Tool's line, isolated | forearm board, tool | J4 to J6, and one wire for its zero | not reckoned in the repo |

**The sum for a joint line:** three joints, every frame at its longest. The repo's own `busy()` gives the same [Σ].

| What | Bits | How often | Share |
|---|---|---|---|
| Sync | 55 | 2 ms | 2.75 % |
| Command to each joint, 6 bytes | 3 × 115 | 2 ms | 17.25 % |
| Answer of each joint, 8 bytes | 3 × 135 | 2 ms | 20.25 % |
| Torque limits, there and back | 3 × 2 × 135 | 20 ms | 4.05 % |
| Supply, warmth, heartbeats | | 10 to 480 ms | 1.27 % |
| **Together** | | | **45.6 %** |

One round (sync, three commands, three answers) takes 0.81 ms of the 2 ms [Σ].

**Wires in each bore** [Σ from `arm/wiring.toml`]:

| Bore | All wires | For CAN | Which |
|---|---|---|---|
| J1, Ø13 | 25 | 6 | A, B, C |
| J2, Ø13 | 17 | 6 | A, B, C |
| J3, Ø10.8 | 15 | 4 | B, C |
| J4, Ø10.8 | 21 | 5 | B, the tool's pair, the tool's zero |
| J5, Ø10.8 | 21 | 5 | the same |
| J6, Ø10.8 | 13 | 3 | the tool's pair, the tool's zero |

**Cables:** ten two-wire cables for A, B and C, a plug at each end, and a 120 Ω plug in J3 and in J6: 22 plugs [R `arm/cables.toml`].

**What our boards can speak.** All do CAN in software, with can2040 [R ADR-002]. can2040 goes "up to 1Mbit/s", classic frames only [F 1]. The control board's CAN part, ISO1042, is rated for 5 Mbit/s [F 2]; the T boards' TCAN1042HV for 2, only its "G" version for 5 [S 3].

## 3. What the joints allow, by EYOU's papers

U = user manual v1.27, C = communication manual v1.12, in `Hardware/vendor/manuals/`; PDF pages. All [R].

| | What the papers say | Where |
|---|---|---|
| Classic bit rate | 1 Mbit/s as shipped, and that is the most. 0x26A1 sets 500, 250, 125, 100, 50 or 20 kbit/s. The user manual calls 1 Mbit/s "fixed" | C 230; U 76; EDS lines 20 to 27 |
| CAN FD | The socket is named "CAN FD (In, Out)". 0x26AD, "Canfd Baudrate": 5,000,000 bit/s as shipped, 8,000,000 at most. 0x26AE, its sample point: 75 %. For CANopen only | spec sheet; C 232, C 166 |
| CAN FD in EYOU's library | A line can be opened with 1, 2, 4, 5 or 8 Mbit/s for the data. One example reads a joint's name and version at 1 and 5 Mbit/s | `eu_canopen.h` 108 to 113, 310; `test_read_canfd.cpp` |
| **Not said** | Whether a joint sends its cyclic answers as CAN FD frames. What switches that on. Whether classic and FD frames may share a line. Which CAN part a joint has. A "CAN FD broadcast" is named once, for a mode we do not use, and not described | C 88 |
| CANopen | Four telegrams each way, 8 bytes each at most, on every Nth sync. Heartbeat, and a watch on the controller's. Node numbers 1 to 127. No LSS | C 25 to 35, C 230; EDS 33 |
| Nodes on a line | No limit named but the 127 numbers | C 230 |
| Wire | Twisted pair with its own screen; 25 m at most | U 76 |
| Termination | 120 Ω at the controller and at the last joint. None inside is mentioned | U 77 |
| Sockets | Two, joined inside: CAN high, CAN low, the shell's earth | U 43 |
| The other bus | EtherCAT, four signal wires in and four out | U 44 |

**So:** classic CAN cannot run faster than today. "High speed" can only mean CAN FD, which the papers name and do not describe.

## 4. How other arms do it

**Industrial arms and cobots**

- **EYOU's own arms,** from the same family of joints; the EC05 has our six sizes. The EC02 comes with CANopen only. Its base plug has four pins: power plus and minus, CAN high and low. So its six joints share one CAN pair. The larger ones come with CANopen or EtherCAT. No cycle time is given [R `ec-arm-manual-v1.1.md` pages 20, 35 to 37; `ec-arm-spec-sheet-v1.1.md`].
- **Kinova Gen3:** two 100 Mbit/s Ethernet lines inside, 1 kHz, six or seven joints [F 4].
- **AUBO i5** and **igus ReBeL:** joints on CAN [S 5, S 6]. No bit rate found.
- **KUKA iiwa, Doosan, Techman:** EtherCAT inside, one chain of four signal wires [K].
- **Universal Robots, Franka:** not found.

**Open-source and hobby arms**

- **OpenArm:** eight Damiao motors on one line an arm, CAN FD by default, 1 Mbit/s and 5 for the data [F 7, F 8].
- **RealMan's joints:** CAN FD only, up to 5 Mbit/s, numbers 1 to 30 on a line [F 9].
- **moteus:** CAN FD at 1 and 5 Mbit/s [F 10]. More devices on a line make it slower. On a line that is electrically poor (long, untwisted, badly terminated) the fast data rate has to be switched off. Its author advises several lines [F 11].
- **MIT Mini Cheetah:** four classic lines at 1 Mbit/s, three motors each [S 12].
- **AgileX Piper:** one classic line at 1 Mbit/s [S 13]. **ODrive:** classic by default [S 14].
- **Dynamixel and Feetech arms:** one serial line chained through every joint [K].

**What it shows.** One line for all joints is common: classic where the loop is slow, CAN FD at 5 Mbit/s where it is fast, EtherCAT in industry. Three joints a line is what classic CAN gives at 1 kHz; our split is that at 500 a second, with room left. No maker found says which wire runs inside its joints.

## 5. The options

Loads are worst case, by the repo's rule; 60 % is allowed [Σ].

| | 1. As it is | 2. Six joints on one line, classic, 4 ms | 3. Six joints on one line, CAN FD, 2 ms | 4. Joints and boards on one line, CAN FD | 5. The tool on it too |
|---|---|---|---|---|---|
| **Busy at worst** | 45.6, 45.6, 19.5 % | 44.4 % | 38.7 % | 45.7 %; 55.5 % with a babbling tool | as 4; nothing bounds the tool |
| **Spare** | 14 points | 16 | 21 | 4 to 14 | uncertain |
| **Sync late by, at most** | 0.135 ms | 0.135 ms | 0.056 ms | 0.056 ms, more often | the same |
| **All answers in after** | 0.8 to 1.1 ms | 1.6 to 1.8 ms | 0.7 to 0.8 ms | up to 1.5 ms | the same |
| **One broken wire, or a device that shorts or babbles** | its three joints stop by themselves, the board stops the rest. A fault on the boards' line leaves all six led | all six stop by themselves | as 2 | as 2, and each of five boards can cause it | as 4, and a half-seated tool can |
| **CAN wires saved, J1 to J6** | none | 2, 2, 0, 0, 0, 0 | as 2 | 4, 4, 2, 0, 0, 0 | 4, 4, 2, 3, 3, 1 |
| **Cables, plugs** | 10, 22 | 10, 21 | as 2 | 10, 21 | as 4 |
| **Boards** | none | control board: one line fewer | control board: two CAN FD controllers | as 3, and a controller and a faster CAN part on four boards in the arm | as 4, and the tools' boards; the wall before the tool goes |
| **Firmware** | none | numbers | a second CAN driver | that on every board, and one timetable | and the gripper's bought motor must speak CAN FD |

**1. As it is.** Commands count from the next sync [R `Firmware/control/describe.py`], so only a late sync matters to a joint, and only a heartbeat or one frame can be in its way [Σ]. The split means that nothing which keeps the arm safe hangs on our boards, which "may trip and start again" [R ADR-001]. When the boards' line dies, the control board still leads all six joints and stops the arm on its path [R ADR-002, ADR-003].

**2. Six joints on one line, classic, 4 ms.** At 2 ms six joints fill 87.7 %: it does not fit. With shorter telegrams it is still about 71 %. At 3 ms 58.8 %, at 4 ms 44.4 % [Σ]. 4 ms is EYOU's own example [R `docs/joints.md`].
- **What goes:** two wires in J1 and in J2, the 120 Ω plug in J3, one isolated line on the control board. The long pair from the control board to J4 becomes a short one from J3.
- **What it costs:** joints are recorded 250 times a second, not 500. That touches "What is recorded for training stays as designed" [R `AGENTS.md`]. Every "every N cycles" in `arm/buses.toml` has to be set anew: the torque limits would go round every 40 ms, too slow for their 100 ms rule.
- **Faults:** any break silences all six. Each stops by itself within about 0.45 s, as three do today [R ADR-002].

**3. Six joints on one line, CAN FD, 2 ms.** 38.7 % with 5 Mbit/s for the data; 60.4 % with 2, so only 5 will do [Σ]. A frame's head and tail stay at 1 Mbit/s, so a full frame shrinks from 0.135 to 0.056 ms, not to a fifth.
- **The joints must do it,** which no paper promises.
- **Control board:** can2040 cannot. It needs a CAN FD controller on SPI for the first processor and one for the watch, such as the MCP2518FD [S 15].
- **Simulator:** it cannot be made true from the papers.
- **Cable:** a bit lasts 200 ns. The fast part of a frame fails first on a poor line [F 11], and CiA's advice for a line that is not ideal is a lower data rate [F 17]. Our pair is near 120 Ω by sum [Σ, K], short and without stubs. It has no screen, where EYOU asks for one, and twelve plugs in a row.

**4. Joints and boards on one line, CAN FD.** 45.7 % at worst; the fullest cycle is 1.5 ms of 2 [Σ].
- **Every device has to speak CAN FD:** a controller chip, its clock and five pins [K] on each T board and the forearm board, and the 5 Mbit/s CAN part [S 3]. The T boards have the least room [R ADR-001].
- **The line runs through every device in turn:** still ten cables, twenty plugs in one row.
- **The separation goes.** A board that restarts as the 48 V jumps is then on the joints' only line. When a board fails, the arm no longer stands on its path: six joints stop by themselves, and nothing is left to report why.
- **Nothing is saved in J4 and J5,** the fullest of the small bores.

**5. The tool on it too.** It alone saves wires in the wrist. It ends the isolation before the tool, which the owner asked for at every crossing between control and power, "above all at a motor" [R `docs/electrics.md`]. The tool's spring contacts would lie in the joints' only line. Not recommended.

**EtherCAT** needs four signal wires in every bore, more than one CAN pair, and an Ethernet port the RP2350 has not [R U 44; K]. It is no way to fewer wires.

## 6. Recommendation

**Keep the three lines and the tool's own, and close this part of the study with no change.**

- **The gain is small and in the wrong place:** under 2 % of each bore's area at J1 to J3, nothing in the wrist [Σ].
- **It does not meet the owner's reason.** Contacts follow the number of devices, not of lines: ten cables in every option, 21 plugs in place of 22.
- **The price is real:** a 4 ms cycle, or a CAN FD controller on every board for a side of the joints that is not documented.
- **The split is worth more than the wires.**

**If one step is wanted all the same: option 2.** It adds no part, takes some away, can be simulated today, and is what EYOU's smallest arm does. Its price is 250 a second.

**What would change this**

- **A slip ring is taken up again** (ADR-004): each CAN pair then costs two of its circuits.
- **The boards get another processor anyway,** as ADR-001's backup plan allows: one with CAN FD built in costs no part. The ESP32-C5 is said to have it [S 19].
- **The bench shows the joints' cyclic telegrams running over CAN FD** through the arm's own pairs. Then option 3 is real, for two wires.
- **The owner accepts 250 a second.**

**Outside this part, one figure:** at J1 the three cameras take 12 of the 25 wires, CAN 6, the safety line 4 [Σ].

## 7. What only the bench can tell

With the first joint and a bought USB adapter that speaks CAN FD:

1. Does a joint take commands and send its sync answers and heartbeat as CAN FD frames at 5 Mbit/s, and what switches that on?
2. May classic and FD frames share its line?
3. An hour at 500 a second over CAN FD, through 3 m of the arm's own pair, twisted as in a bore, a loaded 48 V pair beside it: how many frames break, against classic?
4. Does a joint take a sync that carries a count, as the boards' does?
5. What does a joint do on a line where nothing is acknowledged? Unknown already [R ADR-001 facts].
6. Is 4 ms as smooth as 2 ms? [R ADR-002]
7. Is there a 120 Ω inside? Measure between pins 1 and 2 of a CAN socket, without power.

## 8. Found on the way

- **`arm/buses.py`, line 20,** calls 1 Mbit/s "the joints' only speed". C 230 lists six lower rates, C 232 a CAN FD rate.
- **`docs/joints.md`** has no word on CAN FD.
- **ADR-002, section 1:** each joint line busy "37 % of the time, 42 % at worst". `arm/buses.py` gives 45.6 % today.
- **ADR-003's table:** "Our own line, busy at worst: 49 %". `arm/buses.py` gives 19.5 %, and 43.4 % with a babbling tool.
- **EYOU's papers:** "fixed" 1 Mbit/s (U 76) against a settable one (C 230). Manual, EDS file and library differ on the low rates.

**Not found:** the inner bus of Universal Robots and Franka; any maker's wire inside its joints; the cycle of EYOU's EC02; a stub length for 5 Mbit/s (a rule in a TI note only [S 18]); what a classic device does to FD frames (not on CiA's page [F 16]); moteus' rates for two to six devices (in a picture).

## Sources

1. can2040, features: https://github.com/KevinOConnor/can2040/blob/master/docs/Features.md
2. TI, ISO1042: https://www.ti.com/product/ISO1042
3. TI, TCAN1042 family datasheet: https://www.ti.com/lit/pdf/SLLSES7
4. Kinova Gen3 sheet, 2024: https://www.kinovarobotics.com/uploads/Kinova_Onepager_Gen3_2024_EN.pdf
5. AUBO i5 manual: https://www.manualslib.com/manual/1901586/Aubo-I5.html
6. igus ReBeL, open-source version: https://rbtx.de/en-GB/components/robots/rebel-cobot-6-degrees-of-freedom-reach-664-mm/open-source
7. LeRobot, OpenArm: https://huggingface.co/docs/lerobot/openarm
8. LeRobot, Damiao motors and CAN bus: https://huggingface.co/docs/lerobot/damiao
9. RealMan, the joints' CAN FD protocol: https://develop.realman-robotics.com/en/joints/CANFD/explanation/
10. moteus, CAN protocol: https://mjbots.github.io/moteus/protocol/can
11. mjbots, "Optimizing moteus command rate": https://blog.mjbots.com/2024/05/16/optimizing-moteus-command-rate/
12. "What is CAN bus and how is it used in robotics?": https://dokkev.github.io/aboutcan
13. AgileX, piper_sdk: https://github.com/agilexrobotics/piper_sdk
14. ODrive, CAN guide: https://docs.odriverobotics.com/v/latest/guides/can-guide.html
15. Microchip MCP2518FD datasheet, a copy: https://cdn.sparkfun.com/assets/8/a/c/b/5/MCP2518FD_datasheet.pdf
16. CiA, "CAN FD: the basic idea": https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea
17. CiA 601 series, guidelines for CAN FD: https://can-cia.org/can-knowledge/cia-601-series-can-fd-guidelines-and-recommendations
18. TI, note SLLA486 on isolated CAN: https://www.ti.com/document-viewer/lit/html/SLLA486A/GUID-66620DAB-AFC0-41A9-B934-92931CA2ED3D
19. Espressif, TWAI on the ESP32-C5: https://docs.espressif.com/projects/esp-idf/en/stable/esp32c5/api-reference/peripherals/twai.html
