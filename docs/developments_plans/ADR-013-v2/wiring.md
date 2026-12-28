# The wiring of v2

**A proposal; nothing is drawn.** All figures are sums on v1's metal, none is measured. "v1" is the arm as cut.

## In short

- **Every wire through J1, J2 or J3 ends on both sides of that joint,** at a plug, the earth at a lug. In v1 a broken wire of CAN B in J2 takes the arm off at the shoulder, 45 screws; in v2 one loom is drawn out.
- **The wrist is one module:** plugs at the forearm board, one earth lug, two ties, six screws.
- **The 48 V go by latching plugs, not ring lugs,** and nothing is soldered on the arm.
- **The safety line is out,** and the bores get emptier.
- **J1, J2 and J3 get a magnet mark each,** so the arm finds its first zero without a person.
- **Yours to decide:** the marks (part 6), where the wires end and how the 48 V end (part 7). The page describes what I recommend.

![Where the looms begin and end](looms.svg)

## 1. Through the joints

| Bore | v1: wires, full | v2: wires, full | In v2 |
|---|---|---|---|
| J1 | 25, 32 % | 23, 30 % | 48 V 4, CAN 6, three cameras 12, earth 1 |
| J2 | 17, 24 % | 15, 21 % | 48 V 4, CAN 6, wrist camera 4, earth 1 |
| J3 | 15, 33 % | 13, 30 % | 48 V 4, CAN 4, wrist camera 4, earth 1 |
| J4 | 21, 38 % | 19, 31 % | 48 V for J5 and J6 4, tool 2 and its signals 4, CAN 2, camera 6, earth 1 |
| J5 | 21, 38 % | 17, 25 % | the same without J5's pair |
| J6 | 13, 22 % | 13, 18 % | tool 2 and its signals 4, camera 6, earth 1 |

- **The limit is 45 %.** Should a bench ask for screened camera cables, J1 comes to 35 and J3 to 32.
- **The trunk is four wires of 18 AWG in place of two of 16.** A wire or contact that fails leaves its twin, which stands the main fuse's limit alone: 114 °C, 180 allowed.
- **J5, J6 and the tool each get a pair of 20 AWG behind a fuse of 5 A.** The power wires at J6, the first to wear, then last 8,600 full swings instead of 7,100.

## 2. Boards and modules

On every board, what comes from the base arrives at the edge towards the base, and what goes on leaves opposite. In brackets: a plug's pins. On one board no two plugs have the same number, unless they carry the same.

| Module | Its plugs | Reached | Comes out by | Lost when it fails |
|---|---|---|---|---|
| **T boards,** three alike: branch 48 V and CAN; warmth, lights, a camera's trigger, the mark | 48 V in and on (4), the joint's (2). CAN in and on (6), the joint's (3). Sensors (5), mark (4), shell (7), trigger (2) | fingers, one shell off | shoulder 5 screws, elbow 6, shell included; v1 11 and 12. Base 2 and its cover's; v1 16 | that link's lights, warmth, trigger, mark. Joints go on: 48 V and CAN pass as bare copper |
| **Clamp,** new, beside the base's T board: burns what a hard stop sends back | 48 V, its trial | fingers, the same cover off | 2 screws, its resistor 2 more | the next start is refused |
| **Control board,** on the base plate | power box and CAN A, B, C move to the free side edge; in v1 they face the base joint | nothing off, the arm as it stands: three by fingers, CAN C by a flat hand | 4 screws and its plugs | the arm stops |
| **Forearm board:** feeds the wrist, switches the tool | 48 V in (4), J4, J5, J6 (2 each), tool (6). CAN in (6), wrist's CAN (3), tool's signals (4) | fingers, shell off | 8 screws, shell included; v1 14 | the arm stops |
| **Contact block,** in the flange | made on the bench with its wires; one plug (6) behind J6 | fingers, one shell off, J5 turned 60° | its screws, that plug, the lock switch on its bridge, an earth lug, a tie | the tool |
| **Tool:** its boards and its own supply | in the tool | on the bench | with the tool | that tool |

**Where they sit,** tried on the drawn arm ([mechanical's measures](research/mechanical-room-and-heat.md)):

- **T board:** 50 x 50 mm in place of 50 x 34, as its 48 V plugs lie 22 mm deep. Shoulder: beside the joint, the shell 6 mm wider there. Elbow: outside on the bar, clear of everything.
- **At the base it leaves its place under J1.** With the clamp it goes beside the posts, on the control board's plug side, under a flat cover that comes off as one piece.
- **Forearm board:** 74 x 94 mm in place of 131 x 80, low over the bar. J3's 16 screws and J4's plugs stay free.

**What makes them modules:**

- **A joint keeps its short cable** and is unplugged at the board. An unplugged joint no longer cuts the CAN line behind it.
- **The resistor that tells the place moves into the sensors' plug,** which stays on the link. Any spare board then knows where it sits.
- **A shell comes off with one latching plug** for its lights and fan.
- **The contact block gets one plug behind J6** in place of nine joints of solder. The shell there grows by up to 9 mm.

**Making's nine rules** ([in full](research/reach-and-repair.md)):

| Rule | v2 |
|---|---|
| 1. Nothing soldered on the arm | met |
| 2. A joint comes out without unpinning others' wires | J1 to J3 met; J4 to J6 on the bench, by releasing contacts |
| 3. 30 mm to spare at every end | met but for J6's 48 V plug, see 4 |
| 4. Plugs that fit each other carry the same voltage | J6's fits the gripper motor's socket, and is tied too short to reach it. Else met |
| 5. No board over another module's screws, plugs, ties | met |
| 6. Every hold cut and tied again in place | three move: in the shoulder bracket, below J1, and behind J4, onto the wrist's end wall |
| 7. One lug a screw | two at most, side by side: each loom brings its own earth lug |
| 8. Measuring without unplugging | met: two marked pads for the meter on each board |
| 9. 25 mm for fingers | met at all T boards; elsewhere as the table says |

## 3. Power and heat

- **Trunk:** power box, three T boards, forearm board. At most 0.25 V are lost each way.
- **Clamp:** on J1's branch, behind the T board's current sensor. It is tried before each start. With the trunk unplugged it still holds 57 V when the joints stop from their rated speed.
- **At the mount: 48 V, up to 120 W,** off until the ring is shut and the tool has said which it is. Two transistors in a row, each tried alone.
- **Gripper:** its own converter to 24 V, 25 x 25 x 10 mm, beside its motor.
- **Hot tool, one for both printheads: 24 V along its tube,** 2.8 m from the power box over the mast. The Rapido takes 143 W, 6 A, for about a minute. Four wires of 20 AWG lose 0.7 V. In its holder the tool has no power.
- **The tool's board changes for it.** Its supply gets a plug of its own (8), which fits nothing else; the CAN pair and its zero come from the mount by a second one. The motor's plug takes the Orbiter's motor, or four wires along the tube from the Rapido's extruder on the mast.
- **Heat:** with the converter gone the forearm's fan goes. The shoulder's stays: 86 °C on its board without it, and 70 stop the arm. If the new shells let in more air, the upper arm's goes too, and no board passes 66 while the arm holds 2 kg for good. Else it stays.

**The power box, as advice for your build:** a second stop contactor; a 24 V supply of about 200 W with its fuse, its return joined to the others in the box; a contact in that 24 V which opens with the stop, or when the control board lets go; four terminals; an M20 gland. The safety line's terminals, diodes and fuses go, and the bench lead's four.

## 4. The safety line is out

- **Each joint:** its safe-stop setting (0x253B) goes from 3 to 0, read back at every start.
- **The box:** two stop contactors in a row, each on its own contact of the safety relay. The reset works only if both have let go.
- **The stop, tried by software with every part broken in turn:** 0.67 s from button to no drive; 0.7 allowed, 0.57 in v1. One contactor stuck shut refuses the next start. Both stuck: 0.78 s, as the supply itself is switched off.
- **EYOU's manuals forbid 0 in operation.** If a joint will not run so, the line still does not come back: each board beside a joint makes 24 V for that joint's sockets. T boards and forearm board change, bores and looms do not.

## 5. Lights and cameras

- **Lights, decided:** one stiff board a side, eight boards and eight cables in place of sixteen each, with holes for wires kept beside the sockets.
- **Cameras** come after the skin. Kept for them: three lines through J1, one on to J6, a trigger on each T board and the forearm board. The two plugs more in the wrist camera's line leave 200 mV of 250; 150 are asked. A wrist camera that does not turn with J6 would take six of thirteen wires out of the bore that wears first.

## 6. The marks for the first zero

A magnet of 5 x 3 mm sits in the link beyond the joint, a sensor for magnetism (TI DRV5055) 3 mm from it on the near side. The joint sweeps past from both sides; the middle counts, so the sensor's threshold and the delay drop out.

| | |
|---|---|
| Price | three magnets, three sensors, three cables of three wires, one spare input on each T board. No wire through a joint |
| How exact | 0.03°, or 0.12° if the motor's own field reaches 2 mT there; 0.15° are asked. Both parts sit on metal: 0.1 mm of creep is 0.13° |
| Sensor dead, wire off | it rests at half its supply, so 0 or 3.3 V tells |
| Magnet lost | no peak in the whole sweep: the arm says "mark not found" and asks for the pin. It never guesses |
| The joint's own sensors | By EYOU's exploded view they sit at the drive's end, 40 mm or more from the magnet; its field is under 0.2 mT there. What disturbs them no paper says |
| Places | J1 and J2: magnet in the stop dog, sensor in the metal it passes. J3: magnet in the forearm's inner face, sensor in the upper arm's. One hole each, no new clamping |

**At the wrist** marks would cost four wires more through J4 and J5, and no board is near; its pins stay. Without the marks, their plug stays on the T boards as a spare input.

## 7. The choices

Recommended in bold.

| Where the wires end | v1: lines whole over several joints | **A loom for each of J1 to J3, the wrist whole** | A loom for every joint |
|---|---|---|---|
| CAN B breaks in J2 | arm off at the shoulder | one loom, 10 screws of skin | one loom |
| A wire breaks in J5 | wrist to the bench, solder | wrist to the bench, no solder | one loom |
| Room | as drawn | larger T boards | none for plugs at J5 |
| Plugs in CAN B before J4 | one | nine | nine, more behind |

| How the 48 V end | v1: ring lugs | **4.2 mm latching plug** | a 20 A plug |
|---|---|---|---|
| Plus and minus changed over | at any repair | only when the plug is made | only when the plug is made |
| Needs | key, thread glue, meter | fingers | fingers |
| Is it on the parts list | yes | yes, with its tools | no |
| On the board | six screws | 11 mm wide | 17 mm: three do not fit |

**The price of my recommendation:** nine plugs in CAN B where v1 has one, and one CAN plug that comes loose silences all joints beyond it. The arm then stops, and the first silent joint tells where. The 48 V plugs are made for 30 matings.

## 8. What a bench has to show

| Question | Meanwhile |
|---|---|
| Does a joint run at 0 with empty safety sockets? | the design goes on without the line; the boards keep room for the 24 V |
| Does a bench-made loom go through its bore, and hold a pull? | drawn so; J3 is tried first |
| Do the 48 V plugs stay cool at 10 A, and shut when shaken? | two contacts a pole |
| Does the camera lose pictures over an hour of turning, with the two plugs more? | the same wires can be laid whole |
| Does a mark come back to 0.15°, and leave the joint's own sensors alone? | the pins stay |

[Board by board and cable by cable](research/electronics-list.md), as listed before this page.
