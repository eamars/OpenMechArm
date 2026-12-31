# The wiring of v2, read by someone who took no part in it

- **Asked:** Does the first proposal for v2's wiring hold, read by somebody who took no part in it?
- **Came out:** Yes, with twelve corrections. What did not hold: the way back for the safety line, how a loose CAN plug is found, a clamp stuck on, and one plug contact behind the 10 A fuse. How they were answered: [second look](reader-wiring-2.md).
- **When:** 2026-12-29

An independent reader's report on the proposal's first version, for the master coordinator. Since it was read, the owner has spoken on the power wires and on how a wire is replaced (ADR-013's README, items 14 to 17): findings 4 and 5 are overtaken by that, the others go into the proposal's next version.

Read on 2026-12-29: `docs/developments_plans/ADR-013-v2/wiring.md` as committed in dd42769, with `looms.svg`. Nothing in the repository was changed. "Page" is that file; "list" is `research/electronics-list.md`; "mechanical" is `research/mechanical-room-and-heat.md`; line numbers are those of that commit.

## Verdict

**Yes, with named corrections.** The form holds: looms for J1 to J3, the wrist whole, plugs for lugs, no safety line. The wires in every bore and all six percentages add up; I reckoned them again.
What does not hold are two remedies (the way back for the safety line, how a loose CAN plug is found), one unreckoned failure (the clamp stuck on), and one rating (a single 4.2 mm contact behind the main fuse).
The marks and the looms can be decided once findings 5 and 6 are in the page. The 48 V plug should wait for finding 4, which is a sum, not a bench.

## Findings, most serious first

**1. The way back for the safety line is not what the page says. Wrong.**
- Page, part 4 (line 88): if a joint will not run at 0, "each board beside a joint makes 24 V for that joint's sockets. T boards and forearm board change, bores and looms do not."
- Sources: J5 and J6 have no board beside them. ADR-011 weighed this very way as option 3 and counts "none in J1 to J3, 4 in J4 and J5", and "a board that starts anew drops its joint" (ADR-011 README, line 52). The same page says that in this case "option 1 is cheaper", and that a line which cuts by circuit "stays" (lines 60, 61). EYOU: both circuits need 24 V "for the joint to operate normally" (user manual, line 3036).
- Why it matters: the wrist's loom and two bores would change after all. A T board that dies would then drop its joint unbraked, so "Joints go on" in the module table (line 37) would no longer be true. A fourth plug of 4 pins on the T board breaks the page's own rule beside the mark's 4.
- Settles it: say what the way back really costs (wires through J4 and J5, what a dead board then does), and why ADR-011's two lines are overruled.

**2. The clamp stuck on is not in the page. Missing.**
- Page, part 2 (line 38): lost when it fails, "the next start is refused".
- Sources: stuck on it burns 339 W, the main fuse does not see it, and fuse against resistor is "Not reckoned yet" (list, line 106). It has no heat switch (ADR-011, line 181); the box's module has two (`docs/safety.md`, line 78). Its resistor is not in the heat sum (mechanical, line 22), beside a T board that already reaches 60 to 65 °C where 70 stops the arm (line 18).
- Why it matters: the one failure of the new part that makes heat inside the base's skin is the one not reckoned.
- Settles it: the fuse chosen against a stop's 43 J and the resistor's case, and a line on what is seen meanwhile (the T board at J1 measures those 7 A).

**3. "The first silent joint tells where" is not true for CAN B. Wrong.**
- Page, part 7 (line 128).
- Sources: all nine plugs lie before J4, the first joint on that line (page, line 119; `arm/wiring.toml`, lines 289 to 299). So J4, J5 and J6 fall silent together, whichever plug it is.
- Also not said: A, B and C now share one 6-pin plug at each T board. ADR-011 kept the lines split so that the control board still leads the joints when the boards' line dies (line 80). One loose plug now takes all three.
- Settles it: a way to find the plug (ohms at pads on each board would do; rule 8 gives only two pads), and one sentence on the shared plug.

**4. One 4.2 mm contact does not stand the main fuse by the repo's own figure. Unproven but said as fact.**
- Page, part 1 (line 28): a failed contact "leaves its twin, which stands the main fuse's limit alone: 114 °C, 180 allowed". Part 8 answers the plugs' heat with "two contacts a pole".
- Sources: the 114 °C is the wire's; I got the same from `arm/wiring.py`. The contact is listed at 9 A a pin (`arm/wiring.toml`, line 161); the fuse is 10 A, and the check asks plug at least equal to fuse (`arm/wiring.py`, line 299). The joint's plug on each T board has 2 pins, so one contact a pole, for 7.5 A at most behind that same fuse (`arm/wiring.toml`, lines 213 to 217).
- A lost twin is found by nothing: the arm runs on.
- Settles it: the maker's figure for one contact with 18 AWG, or four pins for the big joints' branches too.

**5. A loom made on the bench does not go through its bore with its 48 V plug on. Unproven but said as fact.**
- Page: "one loom is drawn out" (line 7); part 8 leaves it to a bench, "drawn so".
- Sources: bores are 13.0 and 10.8 mm; at J1 a plug 10 thick may be 16 long to turn the corner (mechanical, lines 40 to 42). The author's own search takes the 4-pin plug as 9.6 x 9.4 x 20 mm (`out/electronics/v2/places.py`): 13.4 across its corners.
- Why it matters: one end of every loom is then put into its housings on the arm, as v1 does today (ADR-009, line 69). That needs two release tools (list, line 22) and a meter, and "plus and minus changed over: only when the plug is made" then happens at the repair.
- Settles it: say which end is housed on the arm, and change the rows "Needs" and "Plus and minus" in part 7.

**6. The marks' accuracy is reckoned for a gap nobody drew. Unproven.**
- Page, part 6: sensor "3 mm from it"; 0.03°, or 0.12° with 2 mT.
- Sources: mechanical's places have gaps of 1, 1.5 and 4.5 mm (lines 55 to 57). The author's sum tried 3 and 5 mm only, and at 5 mm with 2 mT it gives 0.24° (list, line 28; I ran `out/electronics/v2/mark.py` and got the page's figures, as the worst of 60). J3, at 4.5 mm, is the joint with the tightest need, 0.17° (ADR-013 README, line 41). At 1 and 1.5 mm the same formula gives about 320 and 240 mT, where 15 mV/mT has room for about 110.
- The creep of 0.1 mm (0.13°) and the 0.12° are given side by side, not added; together they pass 0.15°.
- Settles it: the sum at the drawn gaps, or the places moved to 3 mm.

**7. Where the hot tool's two returns join is not on the page, and one small part guards it. Missing.**
- Page, part 3: the 24 V's return is joined in the box; CAN and its zero come from the mount.
- Sources: on the hotend's board both zeros are one net (its README, line 19). The forearm board's side of the tool's CAN is isolated, with its own 5 V (its README, lines 113, 180). The pad board joins that zero to the mount's minus "by one part of 0 Ω", which "comes off" for such a tool (pad board's README, lines 35, 59; list, line 121).
- Why it matters: with that part left on, the heater's current has a second way back, through the mount and the arm's trunk. The tool still reads as "no power" and its CAN works, so nothing notices.
- Settles it: the join named on the page, and a check with a meter in the tool's first try.

**8. Rule 4 is called met but was looked at one board at a time. Unproven.**
- Page, part 2 (lines 33, 64).
- Sources: the rule in force is a number of pins "that is not taken" anywhere (`docs/electrics.md`, line 346). The page reuses 7 (the shell; the power box's signals), 6 (CAN in and on; the control board's triggers) and 4 (the mark, the tool's signals; each joint's now empty safety sockets and its service socket). The list says twice that `python arm/cables.py plugs` "has to say" (lines 89, 178); it cannot run before cables are written.
- Settles it: the kind of each new plug beside its pins, and "not yet checked across the arm" in the table.

**9. Sizes and places are given as tried; some are not. Unproven.**
- Forearm board 74 x 94: "possible by area... A layout has to bear it out" (list, line 23), 3 mm over the bar (mechanical, line 31), with more plugs than today.
- T board 50 x 50: no layout.
- Base: "Not yet run against the arm's jobs" (mechanical, line 28).
- Plug behind J6: "Fingers were not tried there" (mechanical, line 35); the page's "J5 turned 60°" is the author's own search, whose result is not kept. It was tried with 15 mm of wire at each end, where rule 3 asks 30 to spare.
- Rule 9 at the T boards: no source I read shows the 25 mm.

**10. Where the clamp is connected is unclear. Unclear.**
- Page: "on J1's branch" (line 74); the three T boards are "alike" and list no plug for it; the picture draws a fifth. The list puts its lugs under the "on" screws (lines 51, 145).
- The clamp's plugs have no pin counts. If its resistor's plug has the joint's two pins, 6.8 Ω can be put on the 48 V.
- "With the trunk unplugged it still holds 57 V" is true for the plug before the base only; v2 adds six more places where the trunk can open beyond the clamp.

**11. "Joints go on" when a T board fails is half the answer. Unclear.**
- Page, line 37. `docs/safety.md`, lines 58 to 60: a board silent for 0.3 s brings the arm to a stand, and without the shoulder's or the upper arm's board only a person switches it on, weak.

**12. Smaller figures.**
- "45 screws" is ADR-009's count for taking J2 itself out (line 66). That a broken wire needs the same I did not find.
- "0.25 V lost each way" is copper alone (`out/electronics/v2/looms.py`); the eight plug pairs are not in it. The joints have 3 V to spare, so it changes nothing.
- "The power wires at J6, the first to wear": as laid, the camera's trigger wire is first, 5,300 swings (`docs/electrics.md`, line 161). The gain to 8,600 does not lift J6's weakest wire.
- Without the forearm's fan the forearm's lights reach 67 / 69 °C, against 60 / 59 today (mechanical, lines 12, 16). The page gives only the gain.
- The hot tool's cable with four wires more, about 80 g/m, "was not run" (mechanical, line 47).
- "Both stuck: 0.78 s": ADR-011 has 0.76 s (line 44). Both rest on 0.1 s assumed for the supply (line 271).
- The wrist's "six screws" leave out the shells; the boards' counts include them.

**Where the page and the list differ,** beyond what the list's own head says: the tool's fuse (7.5 A, 5 A); the tool's pair (18 AWG, 20); J5 and J6 (one pair, a pair each); the clamp's connection; the hotend's plug (as it is, a new one of 8 pins); the contact block (as it is, a plug behind J6). Open in the list and gone from the page: the clamp stuck on; the gripper motor's capacitors, "to be answered first" (line 133); the 0.2 A fuse for 100 V; a tool that does not start at 60 V with weak parts (line 86).

## The named points

**a. Nine plugs in CAN B.** The count is honest, and so is "the arm then stops": each joint brakes by itself 0.05 s after the beat stops (`docs/safety.md`, line 47). Not honest is how the plug is found (finding 3). Not said: one shared plug takes all three lines, and what a contact does that opens only for a moment.

**b. Safe stop set to off.** No, not as cheap (finding 1). The papers disagree on the case itself: the user manual ships 0 and forbids it in operation (lines 3315, 3358); `docs/joints.md`, line 36.

**c. The hot tool.** The returns join on the hotend's board, and with the others only in the box. Heater current gets into the arm in two ways: the 0 Ω part left on the tool's pad board, or the tool's zero touching earthed metal. The CAN is apart from the 24 V by plug and cable; on the tool's board they share one zero, and the wall is on the forearm board (finding 7).

**d. The clamp stuck on.** 339 W until a fuse opens that is not chosen. Not reckoned, by the author's own list, and absent from the page (finding 2).

**e. "Tied too short to reach".** It is v1's guard unchanged (`docs/electrics.md`, line 130), for the very pair the rule names as v1's fault, and making asked to settle it (`research/coordinators-inputs.md`, line 14). It rests on ties that are cut at every repair there, and it costs rule 3 at the same end. What would meet it, my thought and not from a source: a short lead that never leaves the gripper motor and ends in a plug of another kind, so its own socket is never open.

**f. Rules unmet without saying so.** Rule 4 across boards (finding 8). Rule 3 at the plug behind J6 (finding 9). Rule 9 at the T boards rests on a search whose result is not kept. Rules 2, 6 and 7 say openly where they fall short.

**g. Can the three be decided?**
- **Marks:** nearly. Missing: the accuracy at the drawn gaps (finding 6); how far a joint sweeps to find its mark, when software names 7° free each way (`research/zero-first-step.md`, line 29) and J2's mark lies at about -60° (mechanical, line 56); that the wrist keeps its pins, so "without a person" holds only while the wrist's zeros are good; and that the owner's own case, a joint turned without power, needs no mark (ADR-013 README, line 31).
- **Where the wires end:** yes, once finding 5 is in. Missing: how many plugs and crimps v2 adds in all, which was the owner's own reason on record (ADR-011, line 7); and that the cameras' way back, "laid whole", takes those wires out of the looms.
- **How the 48 V end:** not yet. Finding 4 first.

## Not read, or not checkable

- `arm/cables.toml` and `docs/zeroing.md`: only the lines searched for. The makers' manuals: only the safe-stop parts.
- No maker's sheet for the 4.2 mm plug or the hall sensor: no web. Plug sizes are the author's.
- The stop's times, the heat table, the USB line's 200 mV and the reach searches were not run again.
- The author's scratch sum has a later part headed "ONE WIRE A POLE (the owner, 2026-12-29)". The page has two. I found no record of what was said.
- Whether a broken wire in J2 needs the arm off today.
