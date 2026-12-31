# The wiring of v2

- **Asked:** Where do v2's wires run and end, and how is a broken one replaced?
- **Came out:** Every wire through J1, J2 or J3 ends on both sides of it, and the wrist is one module. The 48 V goes on one wire a pole to a soldered XT30. The safety line is out. J1 passes 13 wires in place of 25.
- **When:** 2026-12-29

**Agreed by the owner on 2026-12-29. The boards and cables of v2 are drawn from this page.** Figures are sums on v1's metal, the arm as cut; none is measured.

## In short

- **Every wire through J1, J2 or J3 ends on both sides of that joint,** so one section is replaced, not a whole line. In v1 CAN B runs whole through all three.
- **No plug goes through a bore.** The 48 V go through bare, the thin wires with their contacts on. The ends are finished at the arm, with spare wire for two more times.
- **One 48 V wire a pole,** ending in an XT30 with a snap nub, soldered on. It is the plug the joints have already.
- **The wrist is one module:** plugs at the forearm board, an earth lug, three ties, six screws and its shells.
- **The safety line is out.**
- **J1, J2 and J3 get a magnet mark each** for the first zero. The wrist keeps its pins.
- **Yours to decide:** the marks (part 6), where the wires end, and how (part 7). The page describes what I recommend.

![Where the wires begin and end](looms.svg)

## 1. Through the joints

| Bore | v1: wires, full | v2: wires, full | In v2 | Its 48 V wire lasts, full swings |
|---|---|---|---|---|
| J1 | 25, 32 % | 13, 19 % | 48 V 2, CAN 6, wrist camera 4, earth 1 | 7,400 |
| J2 | 17, 24 % | 13, 19 % | 48 V 2, CAN 6, wrist camera 4, earth 1 | 32,900 |
| J3 | 15, 33 % | 11, 27 % | 48 V 2, CAN 4, wrist camera 4, earth 1 | 10,300 |
| J4 | 21, 38 % | 17, 29 % | 48 V for J5 and J6 4, tool 2 and its signals 4, CAN 2, camera 4, earth 1 | 8,600 |
| J5 | 21, 38 % | 15, 24 % | the same without J5's pair | 9,900 |
| J6 | 13, 22 % | 11, 17 % | tool 2 and its signals 4, camera 4, earth 1 | 8,600 |

- **The limits:** 45 % full, 5,000 swings from stop to stop. First to wear, as the wires lie, is the tool's 48 V at J6, at about 5,200.
- **J1's 48 V last 7,400,** v1's 7,900: v2's hold at the shoulder leaves two bends between the holds, but the wires leave the bore on a slope, with a bend of 17 mm. That piece also ends in a plug on both sides of J1, so it can be changed.
- **Screened camera cables,** the way back if a camera is disturbed, would bring J1 to 21 % and J3 to 29. At J1 they would last some 5,300 swings, just enough.
- **No bore forces two wires a pole.** The trunk's 16 AWG is 3 mm thick and bends there to 12.5 to 14 mm, four times its thickness; under three the check fails. J5, J6 and the tool have 20 AWG behind 5 A.

**How a wire ends, and is made again:**

| Wire | Through the bore | Its end | Made again at the arm |
|---|---|---|---|
| 48 V | bare | XT30 soldered on | iron |
| CAN, cameras, tool's signals | contacts crimped on at the bench | housing clicked on behind the bore | a new pair from the bench; the old one draws it in |
| Earth | one lug on | the other lug crimped on | lug pliers |

- **Room for the iron:** 100 mm of 48 V wire from the last tie to the plug. The end comes out clear of the arm, and two remakes of 15 mm still leave enough. With the shell off, hand and iron have room at every board ([making's note](research/ends-made-on-the-arm.md)).
- **The spare lies as a hairpin,** flat on the link beside the board, 45 x 30 mm, with its own tie. There is room at the base, the elbow, above the shoulder's board and on the forearm towards the elbow [measured, not laid]; none towards J4, so the wrist's own 48 V ends are made again at the bench.
- **A meter before the first plugging:** an XT30 cannot go in the wrong way round, but can be soldered so.

## 2. Boards and modules

In brackets: the pins of a GH plug, the small kind v1 uses.

| Module | Its plugs | Reached | Comes out by | Lost when it fails |
|---|---|---|---|---|
| **T boards,** three alike: branch 48 V and CAN; warmth, lights, trigger, the mark | XT30: in, on, the joint's, at the base a fourth for the clamp; all live, changed over they harm nothing. CAN in and on (6), the joint's (3); sensors and mark (10); shell (11); trigger (2) | one shell off: every plug by hand, but CAN in at the base by slim pliers | shoulder 5 screws, elbow 6; v1 11 and 12. Base 2 and its cover's; v1 16 | 48 V and CAN go on as bare copper, but a board silent for 0.3 s brings the arm to a stand. Then it starts only by hand, weak. v1 spares the base's; here the clamp's trial needs it |
| **Clamp,** new, base: burns what a hard stop sends back | XT30 into the base's T board, its trial (12). Its resistor stands apart on the base plate, on two soldered wires | the same cover off | 2 screws, resistor 2 more | the next start is refused |
| **Control board** | power box and CAN A, B, C on its free side edge | nothing off: all by hand | 4 screws | the arm stops |
| **Forearm board:** feeds the wrist, switches the tool | XT30: in, J4, J5, J6; the tool's with the socket on the board, so it fits no live one. CAN in (6), wrist's CAN (3), tool's signals (5); sensors (10), shell (11), trigger (2) | one shell off, all other plugs in: every plug by fingertips, the shell's by a flat hand | 8 screws; v1 14 | the arm stops |
| **Contact block** | made at the bench with its wires; one plug behind J6 (3.0 mm kind, 6) | one shell off, J5 turned 60° | its screws, plug, switch, earth lug, a tie | the tool |

**Where they sit** ([outlines, holes and plugs](boards.toml), [mechanical's measures](research/mechanical-room-and-heat.md)):

- **T board, 52 x 50 mm, one kind with room for the fourth XT30.** Four of its thin plugs open upwards, so fingers come from above, over the plugs beside them. They stand no higher than the processor's module. Shoulder: beside the joint, the shell 6 mm wider. Elbow: outside on the bar. It stands in nothing at any of its three places [tried on the drawn arm, all plugs in].
- **At the base** it leaves its place under J1 and goes beside the posts, on the side of the control board's plugs, with the clamp, under one flat cover [the arm's own way past it not tried].
- **Forearm board, 74 x 92 mm in place of 131 x 80.** The 48 V come in on the elbow's side. All other plugs stand up, those to J4, J5 and J6 above the notch, the tool's below it, and their wires run along the arm, so that the shell over it stays slim. All plugs with 48 V snap in but one, the tool's: a cable tie holds it, and is cut to take the plug off.
- **Plug behind J6:** the shell grows by up to 9 mm. Fingers reach it with 15 mm of wire at each end; 30 were not tried.

**CAN A, B and C share one plug at each T board.** A short or a bad contact still takes only one line, as [ADR-011](../ADR-011-fewer_wires/README.md) wants. A whole plug off takes all three, and each joint brakes by itself after 0.05 s. A plug for each line would mean twelve more, alike enough to be mixed up.

**Making's nine rules** ([in full](research/reach-and-repair.md)):

| Rule | v2 |
|---|---|
| 1. Nothing soldered on the arm | given up for the 48 V, by your word |
| 2. A joint comes out without unpinning others' wires | J1 to J3 met; J4 to J6 on the bench |
| 3. 30 mm to spare at every end | 40 for the 48 V; behind J6 not tried |
| 4. Plugs that fit each other carry the same voltage | gone through by kind and pins for the whole arm, and tried by program on the list of cables. One pair is left: J6's plug fits the gripper motor's two sockets, and 48 V kill that motor. **Both get closed for good:** its own cable is fixed in one, an empty plug in the other |
| 5 to 7. No board over others' screws; every hold tied again in place; one lug a screw | met; three holds move for it, and two lugs lie side by side at most |
| 8. Measuring without unplugging | met: marked pads on each board for the 48 V and for each CAN line |
| 9. 25 mm for fingers | met but at three plugs, which want the slim pliers: J1's CAN at the base, where the post of a low camera stands in the way until that camera goes, and CAN in and the sensors on the forearm board. Fingers reach all others on the four boards and hold them by the housing, tried on the drawn arm with all other plugs in |

## 3. Power and heat

- **Trunk:** at most 0.35 V lost each way, plugs included. The plugs warm by 11 K, and by 49 at the 13.5 A the main fuse may let through for half an hour.
- **Clamp:** behind the base's T board, whose sensor sees it. With the power box unplugged it holds 57 V when the joints stop from rated speed. Where the trunk opens further on, the joints beyond let go at 60 V.
- **Stuck on, the clamp** draws 7 A and 340 W, which the main fuse does not see. The T board does, so the arm comes to a stand and says why. Its own blade fuse of 3 A then opens within 4 s at worst, before the resistor is harmed ([the clamp](../../../Hardware/boards/clamp/README.md)). In normal work it stays cold.
- **At the mount: 48 V, up to 120 W,** off until the ring is shut and the tool has said which it is. The gripper makes its own 24 V.
- **Touch probe:** its contact is fed with 10 V, 0.9 mA when shut. A two-pin latching plug beside its foot (3.0 mm kind) lets you change a probe without an iron. No other on the arm has that kind and number, as the fans' plugs go. Left open, it reads as a touch.
- **Hot tool, one for both printheads: 24 V along its tube,** two wires of 18 AWG, 3.5 m, 1.1 V lost. The Rapido takes 143 W, 6 A, for about a minute. Its plug is an MR30, which fits nothing else. In its holder the tool keeps these 24 V while the watch permits them; its own board keeps the heater off.
- **The hot tool's way back:** its return joins the others in the power box and nowhere else. The tool's CAN zero meets the mount's minus through one part. In v1 it has 0 Ω and must come off for such a tool; forgotten, it lets the heater's current back through the arm unnoticed. In v2 it has 2 kΩ on every tool and stays: enough for the CAN [judged, not simulated], 12 mA at worst for the heater.
- **Heat:** the converter goes, and the forearm's fan with it; the lights there reach 67 to 69 °C in place of 60. The shoulder's fan stays: 86 °C without it, and 70 stop the arm. The upper arm's goes too: its new shell has wider openings.

**The power box, as advice for your build:** a second stop contactor; a 24 V supply of about 200 W with its fuse, apart from the stop circuit's small one, as a short in the hot tool's wire would otherwise drop the arm; a contact in that 24 V, which the control board's watch permits and the stop opens: a relay for 10 A whose contacts are made for lamps or motors, 80 A or more for a moment, as the hot tool's board takes some 60 to 100 A for 0.1 ms each time it closes. Its coil takes at most 0.05 A at 24 V and has a diode across it; four terminals; an M20 gland. The safety line's parts go. **Why the relay takes that surge and nothing holds it down:** a limiter on the tool's board would sit in its 7 A, get warm and be one more part to fail before the heater; one at the supply does not help, as the surge comes out of the supply's own capacitors behind its current limit. The relay made for it costs no more than a common one.

## 4. The safety line is out

- **Each joint:** its safe-stop setting (0x253B) goes from 3 to 0, read back at every start.
- **The box:** two stop contactors in a row, each on its own contact of the safety relay. The reset works only if both have let go.
- **The stop, tried by software with every part broken in turn:** 0.67 s from button to no drive; 0.7 allowed, 0.57 in v1. Both contactors stuck: 0.78 s. Not caught: one stuck shut whose telltale is stuck as well, two faults in one part.
- **EYOU's manuals forbid 0 in operation.** If a joint will not run so, there are two ways back, and the choice is yours:

| | A small feed at each joint | The line itself |
|---|---|---|
| What | 24 V made from the joint's own 48 V, on its free second socket | as in v1, from the power box |
| Bores | no wire | 4 wires more in J1 to J5: 32, 24, 33, 37, 31 % |
| Parts | six small boards, 24 crimps | 11 plugs, 44 crimps |
| When it fails | that joint lets go, unbraked, until its brake bites | every joint behind the break does |
| Not known | what the input draws; room at J5 and J6 | nothing |

I would take the first. Our boards cannot feed them all: J5 and J6 have none.

## 5. Lights and cameras

- **Lights, decided:** one stiff board a side, eight in place of sixteen.
- **Cameras** come after the skin, three in place of six. Only the wrist's has its wires in the arm: four all the way: it has no trigger ([ADR-014](../ADR-014-wrist_camera/)). The two plug pairs more in the wrist camera's line leave 200 mV of 250; 150 are asked.

## 6. The marks for the first zero

A magnet of 5 x 3 mm sits in the link beyond the joint, a magnetic sensor (TI DRV5055) on the near side. The joint sweeps past from both sides, and the middle counts.

| | |
|---|---|
| Price | three magnets, three sensors on the sensors' plugs, two holes a joint. No wire through a joint, no new clamping |
| How exact, the same joint, its zero lost | 0.15° asked; likely 0.09 to 0.11°, at worst 0.13 at J1, 0.16 at J2, 0.14 at J3 ([the sum](marks.py)). J2 needs 0.26 to take the probe. **Two figures in it are assumed:** 2 mT of the motor's own field, 0.05 mm of creep. With twice the creep J3 comes to 0.20°, and needs 0.17 |
| How exact, another joint in its place | the link sits anew, by the fits up to 0.13 mm beside its old place at J1, 0.23 at J2, 0.22 at J3. At the mark that is up to 0.14, 0.26 and 0.27° more. **At J3 the arm may then miss the probe's holder:** in 84 of 100 such changes it comes within 1 mm, in 99.8 within the 1.75 its mouths catch. The zero pin does no better ([the table](README.md), "After a joint was changed"; `python sim/marks_check.py`). So the first fetch feels its way down slowly, a miss ends in a stop, and then a person puts the probe on by hand |
| Sweep | the joint turns until it has passed both edges, 4° to each side of the mark. J2 and J3 have their marks in the rest pose; J1 turns from 40° to 14° and back, its mark lies at 20° |
| Further off | a joint sees its magnet from 4.5° away, with every part at its worst. Beyond that a person turns it near with the page's buttons, until the page says it sees the mark; the pin is the last way |
| Sensor dead, wire off | without a magnet it rests at half its supply, and before one it stays 0.2 V clear of either end. So 0 or 3.3 V tells, at any time |
| Magnet lost | no peak: the arm says "mark not found" and asks for the pin |
| The joints' own sensors | 42 mm or more from any magnet; under 0.2 mT. What disturbs them no paper says |

**They serve** when a joint has lost its count; one only turned without power needs no mark. At the wrist they would cost four wires more through J4 and J5.

## 7. The choices

Recommended in bold.

| Where the wires end | v1: whole over several joints | **On both sides of J1 to J3, the wrist whole** | On both sides of every joint |
|---|---|---|---|
| CAN B breaks in J2 | a new wire through J1, J2 and J3 | one pair through J2, 10 screws of skin | the same |
| A wire breaks in J5 | wrist to the bench | wrist to the bench | one wire |
| Room | as drawn | larger T boards | none at J5 |
| Plugs in CAN B before J4 | one | nine | nine, more behind |

| How the 48 V end | v1: ring lugs | **XT30, soldered** | Spring clamp that unplugs (WAGO picoMAX) |
|---|---|---|---|
| Made again with | lug pliers, key, thread glue | iron | cutter and stripper |
| Plus and minus changed over | at any repair | only when soldered | when wired, or put on other pins: nothing keys it |
| When shaken | thread glue | a nub, read from the maker's drawing; no word how hard it holds, so a tie as well | latches |
| Carries | 15 A, judged | 15 A | 16 A |
| On the board | six screws | 10 mm wide, stands 8 mm out | 10 mm wide, plug 35 mm long |
| At the joints | XT30 | the same plug | XT30 all the same |

- **Making would take the spring clamp:** remade in the hand, with no iron at the arm. I take the XT30 all the same: the joints want it in any case, and only it cannot be plugged with plus and minus changed over.
- **A screw block that unplugs** would do for 12 A, but three do not fit beside the CAN plugs, and soft strands settle under a screw.
- **The XT30's price:** its pins are on the board. Pulled with the power on, they stay live in an open shroud, as on the joints today.

| How the thin wires end | **Contacts from the bench** | Small spring terminals |
|---|---|---|
| At the arm | click the housing on; a new end needs the crimper | cutter and stripper |
| Wire | 28 AWG | 24 AWG: J1 35 % full, J4 37 % |
| Six wires on the board | 12 mm | 17 mm |
| At the joints' own sockets | the same contacts | contacts all the same |

**What it comes to,** counted for both by one rule from the list of cables: from the power box to the tool mount, with the earth, the wrist's camera and the clamp, without lights, fans and sensors.

| | v1 | v2 |
|---|---|---|
| Plugs | 47 | 58 |
| Crimps by hand | 156 | 133 |
| Soldered joints | 36 | 61; for the 48 V six at the arm, the rest at the bench |
| Screws that carry 48 V | 24 | none |
| Screws to a T board: base, shoulder, elbow | 16, 11, 12 | 2 and a cover, 5, 6 |
| Screws to the forearm board | 14 | 8 |

**The price of my recommendation:** eleven plugs and 25 soldered joints more, for a seventh fewer crimps. And CAN B has nine plugs in a row before J4: a loose one silences J4, J5 and J6 together. **A meter should find it** [sum, to be tried]: the control board keeps calling, and the CAN B pads show that up to the loose plug, and next to nothing behind it. That is four boards at most, then two plugs. The command for it is not written, and a contact that opens only at times is not found so.

## 8. What a bench has to show

| Question | Meanwhile |
|---|---|
| Does a joint run at 0 with empty safety sockets? | the design goes on without the line; each joint's second socket stays free |
| Does a new wire follow the old one through a bore, and hold a pull? | J3 is tried first |
| Do the XT30 stay cool at 10 A, and shut when shaken? | a tie within 30 mm of each |
| Does the camera lose pictures over an hour of turning? | its wires can be laid whole, but are then no sections |
| Does the Jetson's USB-C run a camera through a plain adapter? The first camera tells, in a minute | the hub comes back, onto its place on the tray |
| Does a mark come back to 0.15°, and leave the joint's own sensors alone? | the pins stay |

**Open on the boards:** the gripper motor's own capacitors. Its converter starts 350 µF at most, and the motor's maker does not say what it has. The meter tells, once there is a motor.

Board by board and cable by cable, as it is today: each board's own page under [`Hardware/boards/`](../../../Hardware/boards/), and [`arm/wiring.toml`](../../../arm/wiring.toml).
