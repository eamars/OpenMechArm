# The wiring of v2, second version: a second look

- **Asked:** Are the first reader's finds answered in the second version of v2's wiring, and can the owner decide on it?
- **Came out:** Yes, on all three: the magnet marks, where the wires end, and how. One thing before anything is drawn: the clamp must not hang on the base joint's own board, which would carry up to 8.3 A. [It got a socket of its own](../README.md).
- **When:** 2026-12-29

Read on 2026-12-29: `docs/developments_plans/ADR-013-v2/wiring.md` as committed in fc0e76f, with `looms.svg`, the list, mechanical's page and making's note on ends as they stand there. Nothing in the repository was changed. "Page", "list" and "mechanical" as in the first report; line numbers are those of fc0e76f.

The wires in all six bores and their percentages add up again, also with the cameras' screened cables.

## 1. The first report's points

| Point | Answered | In one line |
|---|---|---|
| 1. The safety line's way back | truly | two ways with their price, J5 and J6 named, what a dead feed does. Its percentages for the line leave out the sleeve v1 has: 32, 24, 33, 37, 31 %, not 30, 21, 29, 33, 27 |
| 2. The clamp stuck on | in part | the fuse is chosen and reckoned against a stop and the plate. The resistor's own case and the fuse's rating for 60 V direct are "to be read" (list, line 114); the page says 13 s and 2 K plainly |
| 3. "The first silent joint tells where" | in part | the sentence is gone and the shared plug is said. The new way to find the plug is a sum, see N2 |
| 4. One contact against the main fuse | truly | one XT30 a pole, 15 A against 10; its warmth is reckoned |
| 5. A loom through its bore | truly | no plug through a bore; the rows in part 7 follow |
| 6. The marks at the drawn gaps | in part | the figures are now for 1.5, 2 and 1.5 mm, as mechanical has them (line 79). The sum behind them is not kept, see N4 |
| 7. The hot tool's returns | truly | the join is named and one part of 1 kΩ takes the risk away |
| 8. Rule 4 across boards | truly | gone through by kind and pins (list, line 21); the program's check is said to come with the cables |
| 9. Sizes and places as tried | truly | marked "by area", "not tried". One left over, see N7 |
| 10. Where the clamp is connected | truly, and it opens a new question | J1's second socket, see N1. The trunk opening further on is said |
| 11. "Joints go on" | truly | |
| 12. Smaller figures | truly, but one | 0.78 s against ADR-011's 0.76 s stands as it was |
| a. Nine plugs in CAN B | in part | as 3. A contact that opens only at times is still not said |
| b. Safe stop off | truly | |
| c. The hot tool | truly | |
| d. The clamp stuck on | in part | as 2 |
| e. "Tied too short" | truly | both of the motor's sockets closed for good |
| f. Rules unmet unsaid | truly | the table now says what is given up and what was not tried |
| g. The three decisions | truly | the sweep, the wrist's pins, the counts, the cameras' way back are all there |

## 2. New in this version

**N1. The clamp on J1's second 48 V socket. Does not hold against the record.**
- Page, line 50.
- v1 does not pass power through a big joint's own board: "J2's circuit board would carry everything after it, and EYOU gives no figure for that" (`docs/electrics.md`, line 15). EYOU: a chain "is only recommended for small-power modules" (user manual, line 2936).
- Through J1's board would go 7 A for 5 ms at each start, up to 8.3 A in a hard stop, and 7 A for 13 s when the clamp sticks.
- Settles it: a fourth XT30 on the base's board, or EYOU's figure for a PHU20, or the bench.

**N2. "It is found with a meter." Said as fact; the list marks it "[sum, to be tried]".**
- Page, line 168; list, line 27. It needs a command of the control board that is not written.
- The count is right: four boards with pads, then two plugs.
- It finds a plug that is off. It does not find a contact that opens only at times.

**N3. "An XT30 that snaps." Said as fact.**
- Page, lines 9 and 142. The list reads it from a drawing and a picture, "not from a word of the maker" (line 22). v1 calls the joints' power plugs friction plugs that need a hold (`docs/electrics.md`, line 354). Part 8 keeps a tie, which is the right guard.

**N4. The marks' figures. They hold, on two assumptions the page does not name.**
- 0.05 mm of creep and 2 mT are "assumed" in the list (line 36). The first version reckoned with 0.1 mm.
- The sum is not kept: `out/electronics/v2/mark.py` is still the first version's. My own rough sum with the list's figures gives the same edges, 3.9 to 4.3° from the middle, and 0.12 to 0.15° if the motor's field is as bad as it can be at both edges; the page's 0.09 and 0.10 follow if it is taken by chance. With 0.1 mm of creep J3 comes to 0.16 to 0.20°, where 0.17 is needed.
- Not said: a sweep of 6° sees both edges only if the joint stands within about 1.5° of its mark.

**N5. The feed for the safety sockets.** It holds as a way back and names its unknowns. One more: the line reaches 60 V in a stop, and what the input stands is in no paper.

**N6. The part of 1 kΩ.** It holds by sum: 24 mA and 0.6 W if the tube's return breaks, under 1 mA in work. "Enough for the CAN" is the author's judgement; no simulation has run with it.

**N7. "Reached: fingers" at the T boards.** The author's own search gives fingers for the three XT30, and only pliers for CAN in, sensors and trigger at the shoulder and for CAN on and the joint's CAN at the elbow (`out/electronics/v2/ends_shoulder.txt`, `ends_elbow.txt`).

**N8. The table of counts. It holds as far as I can reckon.**
- v1 is counted from `arm/cables.toml` by the author's script, which I ran: 51, 184, 44. The 24 screws are ADR-011's (line 27).
- v2 is typed in by hand. From the page's own tables I get 57 plugs as well, 160 to 170 crimps, about 61 soldered joints. The clamp's trial cable is not in it: one or two plugs and four crimps more.

**N9. Making would take the other end.** The note the page links says: "Spring terminals that unplug" (`research/ends-made-on-the-arm.md`, line 42). The page recommends the soldered XT30 and gives the spring clamp's faults, but not that making prefers it.

## 3. Where page and list still differ

- The list's body still has the clamp on the "on" screws (line 59) and "a second lug under two screws" (line 74).
- "In its holder its fan runs on" (line 138); head and page say no power.
- "127 cables with 318 wires" (line 50) is the state before the safety line went.
- Open in the list, not on the page: the gripper motor's capacitors (line 143); the tool's values as "a first try" (line 94); the 0.2 A fuse for 100 V (line 127).
- Marked as a sum or as assumed in the list, plain on the page: N2, N3, N4, and the clamp's 13 s.
- Mechanical puts the clamp's resistor at +x, away from its board (line 88); the page has it "fixed to it".

## 4. Can the owner decide now?

**Yes, all three.**
- **The marks:** yes. If they fall short the pins stay, and the cost is six holes and three sensors.
- **Where the wires end:** yes.
- **How they end:** yes, once the page says that making would take the spring clamp (N9).
- **Before anything is drawn:** the clamp's place (N1). It is no decision of the owner's.
- **The way back for the safety line** can wait for the bench: nothing drawn hangs on it.

## Not checked

- No maker's sheet: no web. The figures for the XT30, the fuse and the spring clamp are the list's.
- The stop's times, the heat, the USB line and the reach searches were not run again.
- I ran the author's `count.py`, which only prints, and a rough sum of my own outside the repository.
