# ADR-013: what v2 is

**Status:** open. v1 was cut at commit bae1334 on 2026-12-28. On 2026-12-29 the owner said what goes into v2. This page holds their words, what follows from them, the order of work and what closes it. Its first piece, the wiring, was agreed by the owner on 2026-12-29 as [`wiring.md`](wiring.md) recommends; the build goes by "The plan for the rest" below.

**What closes it:** the film the owner asked for, in which the arm as v2 draws it takes its first zero and fetches the touch probe the new way; on that commit `python behind.py` names nothing and the whole check passes. That commit is v2's cut.

## The owner's words (2026-12-29)

1. **The metal:** "in v2 the metal is generally stable, it may subject to change if PHU-25 is decided, I'm still querying the availability. PHU-20 is still the priority." And: "any change require the change of metal, then so be it."
2. **The tool's power:** "I'm still learning towards letting the DCDC to go, and power to be supplied by DCDC converter or external PSU to the tool alone. Secondary changes, including the cable, shall be redone."
3. **The hot tool fed along its tube, sized for the Rapido:** "Yes, I will accept this. You may need to design the toolhead accordingly".
4. **The zeros and the probe:** "Yes, and I still want you to consider a robust solution to get the probe without crash." And: "I want a film that will include your proposal to grab the touch probe, as well as your initial zero after the v2 changes are done."
5. **The cameras:** "Cameras shall be adjusted accordingly based on the films you have made so far, and some camera position is bad proven by the firm already, I want the camera to be placed suitable for training like https://thinkworld-project.github.io/. The mast can also be placed behind the arm, for the future learnings. Other cameras shall be positions appropriately. This shall be done after the new skin (with DCDC removal) is redone."
6. **What v2 is for:** "Yes I'm aware the v2 will not reduce the wire. I intended to add the repairability, and modularity. The T board shall also consider the position of each connector, or screw terminals. Those connectors and terminals shall be designed accessible. Also with the removal of the DCDC, the thermal solution can be reconsidered."
7. **The safety line, and the order:** "Yes I think we should reduce the overengineered safety lines. Perhaps do the new electrical wiring first before planning the rest of the v2 changes?"

**Later the same day:**

8. **The printheads:** "For the hotend, prioritize on the smart orbiter v3.5 as direct extruder example, and rapido for the bowden setup. And your tool should support both."
9. **The lights:** "I'm ok with your proposal for the LED." That is one stiff board a side, with the skin that is drawn again.
10. **An easier zero:** "based on your previous zeroing research, I'd prefer a easier zero process in case the motor moves while powering down. Perhaps IMU based absolute reference to the gravity? Or hall effect sensor or even mechanical switch?"
11. **The zero in two steps:** "I think you may overlooked your zeroing. The zeroing is good to take the probe. Then you should use the probe to perform fine zeroing do you?"
12. **Which probe:** "Can you ask an agent to look for a good enough probe from Taobao, instead of several hundreds dollar ones? We arenot building the precision CNC, so getting the repeatibility is what we need." What the arm asks of a probe is in `docs/mechanics.md`; the search looks for one that meets it at a small price.

13. **The probe's mount:** "we are just picking parts, and your design should be parametric to support as many types of touch probe as possible. Yes please prepare the holder for different parts and make sure, similar to the hot end tool plate, the touch probe one should be replaceable."

14. **The power wires, on reading the wiring proposal:** "I'm not keen to use two thin wires to replace the one power wire unless that's for bending radius challenge." So the trunk stays one wire a pole, as in v1, and a pole is doubled only where a bore's bend asks for it. The proposal's four wires of 18 AWG were for a twin that is left when one fails, not for the bend; electronics takes them back and chooses the 48 V plug to suit one wire a pole.

15. **How a wire is replaced:** "I don't want the redundancy for the power wire, as it will become extremely hard to observe the failure. If failed I want relatively easy replacement, meaning the easy to access cable terminals etc." And: "replacing the cable may mean re-crimping the wire, so you should not expect I will run the cable with connectors through the hollow shaft."

16. **The power connector:** "For power connector perhaps consider XT30? I'm not sure if there is vertical or horizontal female end can fit to the PCB though."

**On 14 and 15.** No power wire is doubled for a twin. A wire goes through a bore without its connector: bare, or with its contacts at most, and its end is made on the arm, where it can be cut back and made again. So the proposal's looms, made on the bench and drawn through with their plugs on, give way to wires that still end on both sides of a joint, but at terminals and housings that are reached and remade in place. For the 48 V that means a terminal a hand tool reaches, not a plug crimped on the bench.

17. **Soldering at the arm:** "I'm ok with soldering iron if you leave enough room for me to solder the connector. Alternatively if the screw terminal is acceptable then screw terminal can be used." So the 48 V end either in an XT30 soldered on, with room and spare wire to solder it clear of the arm, or in a terminal; electronics shows both and says which fits.

**On 16, looked up on 2026-12-29, from dealers' pages and one manual of the maker, not from its datasheet:** Amass sells the XT30 for boards upright (XT30UPB) and lying (XT30PW), each as plug and socket. Dealers give 15 A for good, 30 A for a moment and 1,000 matings; the maker's manual for the cable kind gives 20 A with 16 AWG. It cannot be put in the wrong way round. There is a kind with two small pins beside the two large ones, XT30(2+2), which carries a CAN pair with the power in one plug. Against it: its cable side is soldered, so an end made again on the arm needs an iron; and no page found says that it latches. Electronics weighs it against a spring clamp.

18. **The wiring, agreed:** "I agree, let's start with the recommended design. Yes we always have the backup plan to fallback to the pin solution anyway." That is: magnet marks at J1, J2 and J3, with the pins as the way back; wires that end on both sides of J1 to J3, the wrist whole; the 48 V on one wire a pole, ending in an XT30 soldered on, and the thin wires with their contacts from the bench.

**On 13.** The probe already sits on a foot of its own, on four M3 in a tool plate that is the same for every tool, and its holder grips that plate, not the probe (`docs/mechanics.md`). But the foot is drawn from three figures for one kind only, a round shank pressed by two screws from the side. In v2 the foot becomes a family drawn from each probe's own figures: a clamp for a round shank, or a bore with the probe's own nuts for a threaded neck, the cable out at the side or back through the tool plate's bore, and the holder's post as high as the probe is long. The probes looked at stand in one table with their figures, the one from Taobao beside the one drawn. Printed while a probe is tried, as the hot end's adapters are; milled to the same outline for the one that stays, as plastic gives under a nut with the months. Which probe it is stays open.

**On 10, from the record, and what the master coordinator recommended; the owner answered with 11:**

- **The case the owner names is a gap in v1, and it needs no sensor.** A joint's sensor on its output is absolute and needs no battery (`docs/joints.md`), so a joint that was turned without power still knows its angle. Yet v1 asks for that joint's pin, because the control board infers "this zero is still ours" from where the joint woke, and cannot tell a joint that was only turned from one that was exchanged or set anew (`docs/zeroing.md`, "What the arm remembers"). By the maker's papers a joint can prove this by its own data, which we do not read today: its own number ("Uid 0" to "Uid 3", 0x26A4 to 0x26A7), and the raw count of the output's sensor less the position it reports, which is the zero itself wherever the joint stands. Read at each start and held against what was kept with the pin, they prove the same joint and the same zero. Software checked the papers ([`research/zero-first-step.md`](research/zero-first-step.md)): the object first thought of here, 0x2248, is not safe, as the manual and the device file name it differently. A bench reads the counts in some minutes; until then the page asks whether anybody set that zero with the maker's program, and a "no" replaces the pin.
- **Gravity by the boards' motion sensors** stays what it is in v2, a check: about 1° against a remembered reading, at shoulder and elbow only, never at J1, whose axis stands upright, and the wrist has no board. A zero wants 0.2°.
- **A hall mark across a joint** is the only one of the three that is exact enough, and it sees the link itself, so it also finds a link that slipped and outlasts an exchanged motor. Recommended at J1, J2 and J3 only: a T board sits at each, so no wire goes through a joint, and these three carry the large errors, 36 to 75 mm at the probe's holder against 3 to 16 mm from the wrist. J1 gets the witness it has not got. Not at the wrist: four wires more through J4 and J5, and no board near. The joints themselves take no home switch: by the maker's manual only homing method 35 exists, "the current position is zero". ADR-012 weighed marks at all six joints and left them out; marks at three were not weighed there. Electronics and mechanical put the price and the places into the wiring proposal.
- **A switch or a stop** is good to about 1°, wears, and J4 and J6 have no stop: not taken.
- **The pins** stay for the wrist, and for the day a mark is learnt. With the skin drawn again their holes can be reached without taking a piece off; today J1 to J4 need one off first.
- **Taken back:** this page first named ADR-012's fixed touch post as the recommendation. It leans on the measuring study the owner parked, and it does not answer the case they named. The control board's free input and the base plate's spare threads stay free for it.

**On 11: the zero in two steps, taken into v2.**

- **Today the probe only looks.** Once it is on, it touches a few faces of the base plate whose place is known and says whether something is off by a millimetre (`docs/zeroing.md`); the pins then set it right. It corrects no zero. The sum that would was left with the measuring study the owner parked.
- **The first step has to be good only to take the probe:** 1 mm at its holder, whose mouths catch 1.75 mm. That is 0.28° at J1, 0.26° at J2, 0.17° at J3, 0.63° at J5, and 1.3° or more at J4 (ADR-012). The pins and a hall mark meet that. Gravity's 1° and a switch's 1° do not: 4 to 6 mm at the holder from shoulder or elbow.
- **The second step is the probe's:** touches on faces of the base plate, and a fit of six numbers, one for each joint. That is far less than the parked study, which fits the whole arm's shape from about 200 touches on a ball plate and stays parked.
- **So the hall marks at J1, J2 and J3 have one job:** they bring the arm to the probe without a person. The camera's look is a guard beside them, and nothing the zero rests on; the fetch has to be safe without it. On that ground the marks go into the wiring proposal as the recommended way, and the owner reads their price and places there before anything is drawn.
- **Software's to say:** which faces and how many touches; touches kept out of the fit that bear it out; how far off the first step may be for the fit to find its way; and J6, which a tip on its own axis cannot see.

## What follows from them

- **The wiring comes first, and the rest is planned from it.** The wiring says which boards there are and where their plugs sit, and that says what the metal and the skin have to leave room for. It is the owner's earlier rule, wiring before shape. The pass over the metal that v1 left open waits for it, so that each part changes once.
- **The safety line leaves the arm in the design,** as option 5 of [ADR-011](../ADR-011-fewer_wires/README.md): no line through a joint, and a second stop contactor in the power box, both tried at every reset. ADR-011 had waited for a joint on a bench; nothing is on a bench, so the design goes on with it and the wiring plan says what is redone if a joint will not run that way.
- **The T boards are opened too:** every plug and screw terminal is placed where it is reached.
- **The skin is drawn again,** as the converter leaves the forearm and the heat is reckoned anew. With a new skin the lights can become one stiff board a side, as ADR-011 recommends for the day the skin is next drawn.
- **The cameras follow the skin.** The places that the films showed to be bad change, and the mast may stand behind the arm.
- **The shoulder's motor stays the PHU20.** Nothing is drawn for a PHU25; if the owner decides for it, shoulder bracket and upper arm are drawn again.
- **v2 does not make the wires fewer by itself.** Its aim is repair and modules: what may fail comes off without opening the arm.

## Decided for the owner, for their review

- **The control board's two new outputs are held by the watch, which only permits (2026-12-29).** One closes the hot tool's 24 V contact in the power box, one tries the clamp at the arm's foot before a start. The options: the first processor, which has no free pin and is the one that commands; or the watch, which has seven free pins, cannot send on a line, and already hears the leader's request and the tool's own words. The criteria: a hung processor must not hold the heater's supply on; what permits is kept apart from what commands ([ADR-003](../ADR-003-who_controls_what/README.md)); no new part. Taken: the watch, on software's three conditions. The contact hangs on a signal that keeps changing, as the gates do, so that a hung watch lets it go. The clamp's trial is one short pulse made by the circuit from one edge. A failed contact or trial never shuts the gates of a moving arm: the one takes the tool's 24 V away, the other refuses the next start.

- **The clamp gets a socket of its own on the base's T board (2026-12-29).** The proposal's second version plugs it into J1's second 48 V socket, so that up to 8.3 A in a hard stop, and 7 A for some 13 s if it sticks, would pass through J1's own board. v1 sends no power through a big joint's board, as EYOU gives no figure for it and recommends a chain for small modules only (`docs/electrics.md`, "Trunk"). The options: J1's socket, on a figure from EYOU or a bench; or a fourth XT30 on the board, fitted at the base only, so that the three boards stay one kind. Taken: the fourth socket. It waits for nothing, and J1's second socket stays free.

- **After a joint was changed, any zero is a first zero, and the probe opens the jobs (2026-12-29).** A link never comes back onto another joint quite where it sat: by the fits, magnet and sensor lie up to 0.13 mm beside their old place at J1, 0.23 at J2 and 0.22 at J3. The zero pins sit as far from their axes as the marks, so the pin's zero turns with the link as the mark's does. Software's sum for a changed joint, 400,000 changes each, nothing measured (`sim/marks_check.py`):

  | Changed joint | Zero from | Probe's holder met within 1 mm | within 1.75 mm, which its mouths catch | all at its worst |
  |---|---|---|---|---|
  | J1 | mark | all | all | 1.2 mm |
  | J1 | pin | all | all | 0.9 mm |
  | J2 | mark | 96.4 % | all | 2.1 mm |
  | J2 | pin | 98.5 % | all | 1.5 mm |
  | J3 | mark | 83.7 % | 99.8 % | 2.7 mm |
  | J3 | pin | 84.2 % | 99.8 % | 2.4 mm |

  For the same joint that has only lost its zero, a mark brings it back to 0.03 to 0.08 degrees. The options for the changed joint: a plug at the elbow that centres the link to under 0.1 mm, a tolerance on a bore; longer lead-ins at the probe's holder; the pin as a second throw after a miss, which helps as its error is only partly the mark's; or the probe put on by hand. Taken: the marks stay as they are. The first fetch after a newly set zero always goes the slow feeling way down, so a miss ends in a stop, never a knock; then a person puts the probe on by hand, and its touches set the zero fine from wherever the probe was taken. No skin comes off and no metal changes. And one rule in place of cases: a zero that was newly set, by pin or by mark, is a first zero, good to fetch the probe; the probe's fine zero opens the jobs. A zero that a joint proved by its own data is unchanged and needs nothing. In v1 a pin alone opened the jobs, also after a joint was changed, with the tool up to 2.4 mm from its place. Longer lead-ins at the probe's holder are taken only if they cost nothing in its new drawing.

- **The forearm stays slim: its board's plugs are turned, the shell is not widened (2026-12-29).** The forearm's board stands with its 94 mm across the arm, and the plugs on two of its edges look across it: 48 V to J4, J5 and J6, the sensors, the tool's 48 V, the wrist's CAN, the trigger. With each wire's turn that takes 146 mm, where v1's shell is 99 mm wide over the board; mechanical found it when it drew the skin, and no check had said so ([both from above](forearm-width.png)). The outlines' round had looked at the gaps between plugs and not at where a wire goes after its plug. The criteria: the forearm's width and look, what is drawn again, the wires, a hand's reach. The options: the board stays and the shell swells to 150 mm, which draws nothing again, makes the forearm half as wide again and leaves the picture the skin is drawn from; or the board is laid out again so that no wire leaves it across the arm, by plugs that look along the arm or upright ones, which costs one board laid out and read again. Taken: the board is laid out again, before a cable is laid at the forearm, as that is the last moment at which it costs one board and nothing else. The shell over the board is to be no wider than 100 mm, which is v1's width; in height it may take up to 43 mm over the board, where the first layout had 22. Electronics says first how, and whether outline, notch and the four screws can stay; if they cannot, the metal is looked at before anything is drawn.

## The order of work

1. **The wiring, as a proposal with its options and criteria, before anything is drawn.** Electronics leads; mechanical gives the bores, the room and the heat; making and assembly gives reach and repair; software gives the stop and what the programs take over. The criteria: a repair without opening a link; modules that come off; every plug and terminal reached with fingers or a named tool, with the covers named that have to come off; what is lost when one part fails; heat. The owner reads it before step 2.
2. **The plan for the rest, from the wiring:** the metal (v1's open finds and what the wiring asks), the boards, the tools (the gripper's own converter; the hot tool for both printheads with its tube and wires), the skin, then the cameras, the programs, the zeros' check and the probe's fetch, and once at the end the pages, the manual, the making pages, the shop drawings and the model in Fusion.
3. **The film.**

## The plan for the rest (2026-12-29)

Set by the master coordinator, by what is needed first and what wastes the least work. Each piece is finished and checked in its own area before the next area builds on it.

| # | Piece | Area | Starts when | Done when |
|---|---|---|---|---|
| 1 | The boards' outlines, holes and plug edges, fixed before their copper: T board, forearm board, clamp, control board | electronics | now | mechanical has them, and the wiring page's last corrections are in |
| 2 | The metal's one pass: v1's open finds, the tool plate's four threads, the marks' holes, the three moved holds, the clamp's resistor; the probe's feet | mechanical | now, with 1 | its own checks pass on the new STEP files |
| 3 | The circuits' values in simulation, then the layouts: forearm board, T board, clamp, control board, pad board, the tools' boards | electronics | after 1 | each board's own checks pass, and its STEP file takes its room's place |
| 4 | Tool paths, making pages and shop drawings for the changed metal, once; then one reading by the drawings' reader | making | after 2 | `CAD/drawing.py current` and `CAD/sheet.py current` name nothing |
| 5 | The hot tool for both printheads, and the gripper with its own converter | mechanical, electronics | after 2 | the tool change's check passes with each |
| 6 | The programs that follow: a joint proves its zero by its own data, the marks' sweep, the first fetch, the probe's fine zero, the watch's two outputs, the tool's power at the mount, new programs from the page | software | now in the simulator; on v2's boards after 3 | software's checks pass on the simulated v2 boards |
| 7 | The wire list and the cables, laid once; then the power box as v2 needs it: its circuit, parts list and terminals, and the stop tried on it | electronics, software for the stop | after 2 and 3 | the cables' check passes, and `sim/stop.py` on the new box |
| 8 | The skin: one fan, wider openings, the pins' holes, room for plugs and hairpins, one light board a side | mechanical | after 2, 3 and 7 | its checks pass, and the heat is reckoned on it |
| 9 | The cameras, placed anew for the views the films showed to be bad; the mast's place | mechanical, electronics | after 8 | each job's film shows what it should from each camera |
| 10 | The order of assembly, the manual with ends made at the arm, the parts list, the pages, the model in Fusion | making, all | after 7 to 9 | `python behind.py` names nothing |
| 11 | The film: the first zero, and the probe fetched and used the new way | software | after 10 | it is made on the commit that passes the whole check: v2's cut |

- **While v2 is built, main may fail checks that hold two areas against each other.** Each area keeps its own checks passing, and writes into `docs/todo.md` which check it turns red and which piece turns it green again.
- **A printed carrier bridges a board whose layout asks for another outline than piece 1 fixed;** the metal's spare threads are there for that, so the metal does not wait for the copper.
- **What a bench has to show** stays in [`wiring.md`](wiring.md), part 8; nothing here waits for it.
- **Core first (owner, 2026-12-29).** The core of what is left: the forearm's board turned, the wire list and the cables; the programs that follow the new boards; the skin with its holds and lights, and the cameras; the order of assembly, manual and parts list made once; the film. All else is polish, listed in [`docs/todo.md`](../../todo.md) and begun only once released: among it the power box's stop tried in the simulator, the finds of the box's reading ([`research/reader-power-box.md`](research/reader-power-box.md)) beyond one untrue sentence, the brake a person opens, further planted mistakes, more margin in the heat. No reader and no other helper while the allowance is short.
- **The cameras' places are drawn beside the skin's draft, before the cables (2026-12-29).** The wrist's camera is the one whose wire lies in the arm, and the cables are laid once; so its place and plug are settled first and told to electronics. The skin's shape is drawn, and only its holds and lights wait for the cables. The cameras land after the skin, as their own change.
- **Not designed to tolerate failure (owner, 2026-12-29).** A way of failing is weighed by how bad, how likely and how visible it is, and most get no guard; `AGENTS.md`, "The stage". On that word the stop at 60 °C for a dead fan was taken back the hour it was decided, and the box's reading was sorted: mended is what is wrong while everything works.

## The cameras' reference

The project page the owner named shows no camera places, counts or settings. Its paper (arXiv 2610.37666) is to be read for the set-up when the cameras are planned.

## Not in v2

A slip ring, a new look, anything for trained models, software polish and security, a filament sensor, a load cell, a spare small joint. The list with its sources is in [`research/v2-candidates.md`](research/v2-candidates.md), written before the owner's answer; where it differs from this page, this page holds.

## Papers

- [`wiring.md`](wiring.md): **the wiring of v2, electronics' proposal,** with its picture; step 1 of the order of work. Its first version was read by the master coordinator and by an independent reader; the owner's words in items 14 to 17 and the reader's finds go into its next version, which the owner reads.
- [`research/electronics-list.md`](research/electronics-list.md): electronics' list for v2, board by board and cable by cable, written before the proposal.
- [`research/reader-wiring.md`](research/reader-wiring.md): the independent reader's report on the proposal's first version: it holds, with twelve named corrections.
- [`research/reader-wiring-2.md`](research/reader-wiring-2.md): the same reader's second look, on the second version: the owner can decide all three; the clamp's place is settled before anything is drawn.
- [`research/zero-first-step.md`](research/zero-first-step.md): software on the zero's first step: a joint that proves its zero by its own data, the hall marks' sweep, the camera's sum, the force of a touch.
- [`research/probe-fetch.md`](research/probe-fetch.md): software's way to fetch the probe without a crash.
- [`research/fine-zero.md`](research/fine-zero.md): software's trial of the probe setting the zeros fine: J1 to J5 to 0.02 degrees from 18 touches, J6 by the lock ring's ends.
- The sums behind these notes, to be run again: [`research/camera_zero.py`](research/camera_zero.py), [`research/fine_zero.py`](research/fine_zero.py), [`research/probe_touches.py`](research/probe_touches.py), and for the marks [`marks.py`](marks.py). Each says at its top what it reckons and how it is run.
- [`research/probe-search.md`](research/probe-search.md): a touch probe from Taobao, with the check of its listing.
- [`research/reach-and-repair.md`](research/reach-and-repair.md): making's nine rules for the wiring.
- [`research/ends-made-on-the-arm.md`](research/ends-made-on-the-arm.md): making on ends made and remade on the arm: the room a hand and a tool need, the spare length and where it lies, what v1 shows, and its pick of a terminal.
- [`research/manual-ends-at-the-arm.md`](research/manual-ends-at-the-arm.md): making's draft of the manual's page for ends made at the arm: soldering an XT30 clear of the arm, the meter before the first plugging, the loop and its tie, a new wire drawn in by the old one.
- [`research/mechanical-room-and-heat.md`](research/mechanical-room-and-heat.md): mechanical on heat without the converter, room for the boards, the marks' places at J1 to J3, the touch on the probe's holder, and which camera views were bad.
- [`research/v2-candidates.md`](research/v2-candidates.md): every candidate from the record, with its source, by an independent researcher.
- [`research/coordinators-inputs.md`](research/coordinators-inputs.md): what software, making and electronics named from their areas.
- [`research/mechanical-on-tool-power.md`](research/mechanical-on-tool-power.md): mechanical's word on the tool's power, with electronics' corrections.
