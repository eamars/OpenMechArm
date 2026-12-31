# Cables

[All pages](README.md) · [Rules](rules.md)

All cables are made and measured before the arm is begun, except where an end has to wait: that is said at the cable. In the tables stands what is printed beside each place; at a power plug + and - are moulded into it.

The length to cut is that of the cable as it lies on the drawn arm, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![How the pins of a plug are counted](plug-pins.png)

**Plugs with two rows.** The latching 2 x 2 plugs of the cameras: 1 and 2 are one row, 3 and 4 the other. The second half is made while it is plugged into the first, each wire opposite the one with the same number, and a dot of paint on both marks where 1 is. The housing of 2 x 20 for the Jetson counts across its two rows, 1 and 2 side by side, then 3 and 4: so 1 is the first of one row, 6, 8 and 10 the third, fourth and fifth of the other. A dot of paint marks 1 here too. The latching 2 x 3 plug behind J6 counts like the cameras': 1 to 3 are one row, 4 to 6 the other.

**A USB A plug** has its contacts 1 to 4 in a row: the two outer, longer ones are 5 V and zero, the two inner ones data. Which end is 1, the meter says: the plug in a USB charger, the bare wires at the other end kept apart, plus is 1.

## Hardware

The plugs and sleeves of these cables. The empty ones that only cover a socket are on the pages where they go in.

| Name | Quantity |
| --- | --- |
| Plug pair 3.0 mm, two rows of two, latching, wire to wire, with contacts for 26 to 30 AWG | 4 |
| Plug pair 3.0 mm, two pins, latching, wire to wire, with contacts for 26 to 30 AWG | 1 |
| Plug housing GH 1.25, 10 pins | 4 |
| Plug housing GH 1.25, 11 pins | 4 |
| Plug housing GH 1.25, 12 pins | 2 |
| Plug housing GH 1.25, 3 pins | 17 |
| Plug housing GH 1.25, 4 pins | 2 |
| Plug housing GH 1.25, 5 pins | 2 |
| Plug housing GH 1.25, 6 pins | 8 |
| Plug housing GH 1.25, 7 pins | 1 |
| Plug housing GH 1.25, 8 pins | 1 |
| Crimp contact for GH 1.25 | 153 |
| Plug housing 2.54 mm, two rows of 20, with crimp contacts for 28 AWG | 1 |
| Ring lug M3 for wires of 0.25 to 1.65 mm² (22 to 16 AWG), with a sleeve, 5.5 mm wide, 6 at most | 15 |
| Cable with a JST SH plug at both ends, 1.0 mm, 4 pins, pin 1 to pin 1, 28 AWG | 8 |
| Plug pair 3.0 mm, two rows of three, latching, wire to wire, with contacts for 20 AWG and for 26 to 30 AWG | 1 |
| Power plug, two pins | 22 |
| Power plug, two pins, the half with the bare pins | 1 |
| Plug JST ZH 1.5, 4 pins (ZHR-4), with its contacts | 1 |
| Resistors 22, 68 and 220 kΩ, 1 %, 0.125 W | 3 |
| Teflon tube, at least 2.2 inside, at most 2.7 outside | 0.8 m, 6 pieces |

## Tools

- Crimping tool for JST GH contacts, 26 to 30 AWG
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Bench vice with jaws 100 mm wide, and soft jaws
- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Crimping tool for small open contacts, jaws from 1.0 to 1.9 mm, 20 to 32 AWG
- Calliper 150 mm, reads 0.01 mm
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Paint marker, fine tip, white or yellow

Mind: [Crimping a GH contact](rules.md#crimping-a-gh-contact), [Twisting a pair](rules.md#twisting-a-pair), [Sleeves in a bore](rules.md#sleeves-in-a-bore), [Measuring a cable](rules.md#measuring-a-cable).

## Before the arm

### bench supply's lead

Used in step 6. 2 x 16 AWG, 0.5 m, with an XT30. For the three T boards and the forearm board, one after the other.

| Wire | Carries | At the bench supply | At a board on the bench |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. At the bench supply: bare for 10 mm, under its post.
2. At a board on the bench: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: bench supply's lead.

### service lead

Used in step 3. 3 x 28 AWG Teflon, 1 m. The joint's pin 1 to RX, 2 to TX, 3 to GND (user manual, page 78). In and out only with the 48 V off, and always with the USB isolator between adapter and computer.

| Carries | At the joint on the service lead | At the serial adapter |
| --- | --- | --- |
| joint's serial line | pin 1 | RX |
| joint's serial line | pin 2 | TX |
| zero | pin 3 | GND |

1. At the joint on the service lead: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
2. At the serial adapter: a 2.54 mm contact on each wire, as in the Jetson's housing, a shrink sleeve over each.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: service lead.

### bench lead, earth

Used in step 2. 20 AWG, 2 m, a ring lug under a screw in the joint's bare metal.

| Wire | Carries | At the power box, for the bench lead | At the lead's ring lug, on the joint's bare metal |
| --- | --- | --- | --- |
| green | earth | lead: earth | earth |

1. At the power box, for the bench lead: bare. The ferrules come on inside the box, behind its gland.
2. At the lead's ring lug, on the joint's bare metal: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. [Measure it](rules.md#measuring-a-cable), from end to end.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, earth.

### bench lead, CAN

Used in step 2. 2 x 28 AWG Teflon, twisted, 2 m, the same plug at both ends. For the questions to the first joint (docs/todo.md, section 3); it stays unplugged while EYOU's program turns the joint. At the control board it goes into CAN A for J1 to J3, into CAN B for J4 to J6; in the last joint's second CAN socket the plug with 120 Ω.

| Wire | Carries | At the control board, the arm off it | At the joint on the bench lead |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. At the control board, the arm off it: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
2. At the joint on the bench lead: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, CAN.

### bench lead, 48 V

Used in step 2. 2 x 16 AWG, 2 m, with an XT60 for the box and an XT30 for the joint. At J4, J5 and J6 it goes into the joint's second power socket.

| Wire | Carries | At the power box, for the bench lead | At the joint on the bench lead |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. At the power box, for the bench lead: bare. The larger power plug, XT60, is soldered on inside the box, behind its gland, a shrink sleeve over each of its two joints, its cover over both.
2. At the joint on the bench lead: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, 48 V.

## The base

### clamp's 48 V

Used in step 16. 2 x 18 AWG, soldered into the clamp, an XT30 for the T board.

| Wire | Carries | At the T board at J1, its socket "48 V clamp" | At the clamp |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 130 mm each.
2. At the T board at J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At the clamp: bare, stripped and tinned: it is soldered on there.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: clamp's 48 V.

### clamp's resistor

Used in step 16. 2 x 18 AWG, soldered at both ends: board and resistor come out together.

| Wire | Carries | At the clamp | At the clamp's resistor |
| --- | --- | --- | --- |
| red | clamp's resistor | resistor | clamp's resistor |
| black | clamp's resistor | resistor | clamp's resistor |

1. Cut a red and a black wire, 180 mm each.
2. At the clamp: bare, stripped and tinned: it is soldered on there.
3. At the clamp's resistor: bare, stripped and tinned: it is soldered on there.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: clamp's resistor.

### clamp's trial

Used in step 16. 2 x 28 AWG Teflon, twisted. At the control board it shares its plug with the hot tool's contact.

| Wire | Carries | At the control board, its socket "watch's outputs" | At the clamp, its socket "trial" |
| --- | --- | --- | --- |
| orange | clamp's trial | pin 11 | pin 11 |
| brown | clamp's trial | pin 12 | pin 12 |

1. Cut an orange and a brown wire, 310 mm each.
2. At the control board: a contact on each wire, then into a 12-pin GH housing, until each one clicks.
3. The housing at the control board also takes hot tool's contact: make them together.
4. At the clamp: a contact on each wire, then into a 12-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: clamp's trial.

### earth, to the base plate

Used in step 17. 20 AWG soft, 1890 mm.

| Wire | Carries | At the power box | At the earth lug on the base plate |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 1890 mm.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the earth lug on the base plate: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the base plate.

### earth, to the shoulder bracket

Used in step 17. 20 AWG soft, 490 mm.

| Wire | Carries | At the earth lug on the base plate | At the earth lug on the shoulder bracket |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 490 mm.
2. At the earth lug on the base plate: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the earth lug on the shoulder bracket: bare for now: its M3 ring lug is crimped on once the wire is through.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the shoulder bracket.

### trunk, to J1

Used in step 18. 16 AWG soft, 2030 mm.

| Wire | Carries | At the power box | At the T board at J1, its socket "48 V in" |
| --- | --- | --- | --- |
| red | 48 V | 48 V, plus | + |
| black | zero | 48 V, return | - |

1. Cut a red and a black wire, 2030 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the T board at J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, to J1.

### CAN A, to J1

Used in step 19. 28 AWG Teflon, 220 mm.

| Wire | Carries | At the control board, its socket "CAN A" | At the T board at J1, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. CAN A, B and C each have a plug of their own at the control board and share one with 6 pins at the T board. Each high wire is yellow: which line a pair is, its other wire tells.
2. Cut a yellow and a green wire, 240 mm each: 5 % longer than they will be, as twisting takes some.
3. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 220 mm.
4. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
6. The housing at the T board at J1 also takes CAN B, to J1 and CAN C, to J1: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN A, to J1.

### CAN B, to J1

Used in step 19. 28 AWG Teflon, 250 mm.

| Wire | Carries | At the control board, its socket "CAN B" | At the T board at J1, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 3 |
| blue | CAN low | pin 2 | pin 4 |

1. Cut a yellow and a blue wire, 270 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 250 mm.
3. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
5. The housing at the T board at J1 also takes CAN A, to J1 and CAN C, to J1: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN B, to J1.

### CAN C, to J1

Used in step 19. 28 AWG Teflon, 240 mm.

| Wire | Carries | At the control board, its socket "CAN C" | At the T board at J1, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 5 |
| white | CAN low | pin 2 | pin 6 |

1. Cut a yellow and a white wire, 260 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 240 mm.
3. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
5. The housing at the T board at J1 also takes CAN A, to J1 and CAN B, to J1: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN C, to J1.

### wrist camera's USB and 5 V, to the shoulder

Used in step 20. 28 AWG Teflon, 520 mm.

| Wire | Carries | At its plug behind the base | At the camera's plug at the shoulder |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 550 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 520 mm.
3. Cut a red and a black wire, 520 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 147 mm for J1's bore.
5. At its plug behind the base: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the camera's plug at the shoulder: a socket contact on each wire. Not yet into the half of the latching 2 x 2 plug that takes socket contacts: that comes once the wires are through J1.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V, to the shoulder.

### trunk, J1 to J2

Used in step 21. 16 AWG soft, 590 mm.

| Wire | Carries | At the T board at J1, its socket "48 V on" | At the T board at J2, its socket "48 V in" |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 590 mm each.
2. At the T board at J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At the T board at J2: not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, J1 to J2.

### CAN A, J1 to J2

Used in step 21. 28 AWG Teflon, 590 mm.

| Wire | Carries | At the T board at J1, its socket "CAN on" | At the T board at J2, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 620 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 590 mm.
3. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J1 also takes CAN B, J1 to J2 and CAN C, J1 to J2: make them together.
5. At the T board at J2: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J1.
6. The housing at the T board at J2 also takes CAN B, J1 to J2 and CAN C, J1 to J2: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN A, J1 to J2.

### CAN B, J1 to J2

Used in step 21. 28 AWG Teflon, 590 mm.

| Wire | Carries | At the T board at J1, its socket "CAN on" | At the T board at J2, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 3 | pin 3 |
| blue | CAN low | pin 4 | pin 4 |

1. Cut a yellow and a blue wire, 620 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 590 mm.
3. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J1 also takes CAN A, J1 to J2 and CAN C, J1 to J2: make them together.
5. At the T board at J2: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J1.
6. The housing at the T board at J2 also takes CAN A, J1 to J2 and CAN C, J1 to J2: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN B, J1 to J2.

### CAN C, J1 to J2

Used in step 21. 28 AWG Teflon, 600 mm.

| Wire | Carries | At the T board at J1, its socket "CAN on" | At the T board at J2, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 5 | pin 5 |
| white | CAN low | pin 6 | pin 6 |

1. Cut a yellow and a white wire, 630 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 600 mm.
3. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J1 also takes CAN A, J1 to J2 and CAN B, J1 to J2: make them together.
5. At the T board at J2: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J1.
6. The housing at the T board at J2 also takes CAN A, J1 to J2 and CAN B, J1 to J2: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN C, J1 to J2.

### power box's signals

Used in step 23. 28 AWG Teflon, 1950 mm.

| Wire | Carries | At the power box | At the control board, its socket "power box" |
| --- | --- | --- | --- |
| brown | safety relay, contact 13-14 | safety relay, contact 13-14 | pin 1 |
| orange | safety relay, contact 23-24 | safety relay, contact 23-24 | pin 2 |
| yellow | 48 V is there | 48 V is there | pin 3 |
| black | zero | signals, return | pin 5 |
| grey | zero | signals, return | pin 6 |

1. Cut a brown, an orange, a yellow, a black and a grey wire, 1950 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the control board: a contact on each wire, then into a 7-pin GH housing, until each one clicks.
4. Mind: one terminal for both returns.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: power box's signals.

### hot tool's contact

Used in step 23. 28 AWG Teflon, 1950 mm.

| Wire | Carries | At the power box | At the control board, its socket "watch's outputs" |
| --- | --- | --- | --- |
| purple | hot tool's contact | hot tool's contact, 1 | pin 1 |
| white | hot tool's contact | hot tool's contact, 2 | pin 2 |

1. Cut a purple and a white wire, 1950 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the control board: a contact on each wire, then into a 12-pin GH housing, until each one clicks.
4. The housing at the control board also takes clamp's trial: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: hot tool's contact.

### Jetson's serial line

Used in step 25. 4 x 28 AWG Teflon, a housing of 2 x 20 at the Jetson.

| Carries | At the Jetson | At the control board, its socket "Jetson, serial" |
| --- | --- | --- |
| Jetson's 3.3 V | pin 1 | pin 1 |
| Jetson sends | pin 8 | pin 2 |
| Jetson hears | pin 10 | pin 3 |
| zero | pin 6 | pin 4 |

1. Cut its 4 wires, 280 mm each.
2. At the Jetson: a contact on each wire, then into the housing of 2 x 20.
3. At the control board: a contact on each wire, then into a 5-pin GH housing, until each one clicks.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: Jetson's serial line.

### Jetson to the watch

Used in step 25. USB A to USB C, without its 5 V.

1. The cable is bought whole, and its 5 V wire is cut: near the USB A plug the sheath is opened for about 20 mm, the red wire alone cut through, and its two ends turned back and covered with a shrink sleeve each.
2. The meter: from the A plug's 5 V contact, one of the two outer ones, nothing gets through to the other end any more; the board has its own supply.

### control board's supply

Used in step 25. 4 x 28 AWG Teflon, a fuse of 2 A in the plus. Its plug's end is made first, on wires of 0.6 m: the bare ends bring the bench supply to the board at its first try. They are cut to length and soldered on once the Jetson is there.

| Wire | Carries | At the Jetson's supply cable | At the control board, its socket "9 to 20 V" |
| --- | --- | --- | --- |
| red | Jetson's supply | Jetson's supply | pin 7 |
| red | Jetson's supply | Jetson's supply | pin 8 |
| black | zero | zero | pin 1 |
| black | zero | zero | pin 2 |

1. Cut its wires to 0.6 m for now, and make its plug's end first: with their other ends bare they bring the bench supply to the board at its first try. In the arm, once the Jetson stands there, they are laid along their way, cut to 440 mm and soldered on.
2. The Jetson's supply cable has a branch for it, two bare wires between the brick's plug and the Jetson's. The brick on, the Jetson not yet plugged in: the meter on these two says which is plus. The brick off again.
3. The branch's plus goes into one end of the fuse holder. Onto the holder's other end two wires together, those for pins 7 and 8.
4. Onto the branch's minus two wires together as well, those for pins 1 and 2.
5. Each of these places is soldered and gets its own shrink sleeve. The fuse of 2 A goes in last.
6. At the Jetson's supply cable: bare, stripped and tinned: it is soldered on there.
7. At the control board: a contact on each wire, then into an 8-pin GH housing, until each one clicks.
8. Mind: two thin wires to each, as the plug's contacts take no thicker ones.
9. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
10. Mark both ends with its name on a small flag of cloth tape: control board's supply.

### Jetson's supply

Used in step 25. The branch's own plug, behind the kit's brick.

Nothing to make: it is bought as it is.

### UPS's USB

Used in step 25. The UPS's own cable, plugged into the isolator, and the isolator's own plug. Nothing is cut.

Nothing to make: it is bought as it is.

### wrist camera's lead

Used in step 26. The end with the USB A plug of the cable that comes with the camera, cut to 0.3 m.

| Carries | At the Jetson | At its plug behind the base |
| --- | --- | --- |
| computer's 5 V | pin 1 | pin 1 |
| USB data | pin 2 | pin 2 |
| USB data | pin 3 | pin 3 |
| zero | pin 4 | pin 4 |

1. At the Jetson: its own plug stays on.
2. At its plug behind the base: a socket contact on each wire, then into the half of the latching 2 x 2 plug that takes socket contacts.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: wrist camera's lead.

### sensor, base

Used in step 28. The sensor's own wires. It is glued to the base top, beside the joint.

| Wire | Carries | At the sensor at the base | At the T board at J1, its socket "sensors" |
| --- | --- | --- | --- |
|  | temperature sensor | second sensor | pin 3 |
|  | zero | second sensor | pin 4 |
| red | mark's 3.3 V | the mark's sensor at J1, leg 1 | pin 5 |
| purple | mark's signal | the mark's sensor at J1, leg 3 | pin 6 |
| black | zero | the mark's sensor at J1, leg 2 | pin 7 |

1. The base has one sensor only: pins 1 and 2 of that plug stay empty.
2. Cut its 2 wires, 310 mm each.
3. Cut the 3 wires to the mark's sensor at J1, 240 mm each.
4. At the sensor at the base: as it comes, nothing to fit.
5. At the mark's sensor at J1: bare, stripped and tinned: it is soldered on there.
6. At the T board at J1: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
7. In that housing a resistor of 22 kΩ as well, a contact on each leg, between pins 8 and 9: by it the board knows that it is the one at J1.
8. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
9. Mark both ends with its name on a small flag of cloth tape: sensor, base.

### J1's CAN

Used in step 30. 28 AWG Teflon, 250 mm.

| Wire | Carries | At the T board at J1, its socket "joint CAN" | At J1, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 270 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 250 mm.
3. At the T board at J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: J1's CAN.

## The shoulder and the upper arm

### mark's sensor, J2

Used in step 33. 3 x 28 AWG Teflon, twisted, soldered to the sensor's legs.

| Wire | Carries | At the mark's sensor at J2 | At the T board at J2, its socket "sensors" |
| --- | --- | --- | --- |
| red | mark's 3.3 V | leg 1 | pin 5 |
| purple | mark's signal | leg 3 | pin 6 |
| black | zero | leg 2 | pin 7 |

1. Cut a red, a purple and a black wire, 180 mm each.
2. At the mark's sensor at J2: bare, stripped and tinned: it is soldered on there.
3. At the T board at J2: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
4. The housing at the T board at J2 also takes sensors, shoulder: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: mark's sensor, J2.

### tap to J1

Used in step 34. 16 AWG soft, 210 mm.

| Wire | Carries | At the T board at J1, its socket "48 V joint" | At J1, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 210 mm each.
2. At the T board at J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: tap to J1.

### earth, to the upper arm

Used in step 37. 20 AWG soft, 370 mm.

| Wire | Carries | At the earth lug on the shoulder bracket | At the earth lug on the upper arm |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 370 mm.
2. At the earth lug on the shoulder bracket: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the earth lug on the upper arm: bare for now: its M3 ring lug is crimped on once the wire is through.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the upper arm.

### mark's sensor, J3

Used in step 40. 3 x 28 AWG Teflon, twisted, soldered to the sensor's legs.

| Wire | Carries | At the mark's sensor at J3 | At the T board at J3, its socket "sensors" |
| --- | --- | --- | --- |
| red | mark's 3.3 V | leg 1 | pin 5 |
| purple | mark's signal | leg 3 | pin 6 |
| black | zero | leg 2 | pin 7 |

1. Cut a red, a purple and a black wire, 280 mm each.
2. At the mark's sensor at J3: bare, stripped and tinned: it is soldered on there.
3. At the T board at J3: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
4. The housing at the T board at J3 also takes sensors, upper arm: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: mark's sensor, J3.

### tap to J2

Used in step 42. 16 AWG soft, 170 mm.

| Wire | Carries | At the T board at J2, its socket "48 V joint" | At J2, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 170 mm each.
2. At the T board at J2: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J2: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: tap to J2.

### J2's CAN

Used in step 42. 28 AWG Teflon, 200 mm.

| Wire | Carries | At the T board at J2, its socket "joint CAN" | At J2, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 210 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 200 mm.
3. At the T board at J2: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J2: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: J2's CAN.

### sensors, shoulder

Used in step 42. The sensors' own wires. The first sensor is the one in the air beside the board, the second the one on the shoulder bracket, beside the joint.

| Carries | At the two temperature sensors | At the T board at J2, its socket "sensors" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |

1. The first sensor is the one that stays in the air beside the board. The second is glued beside the joint.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 200 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. At the two temperature sensors: as it comes, nothing to fit.
4. At the T board at J2: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
5. The housing at the T board at J2 also takes mark's sensor, J2: make them together.
6. In that housing a resistor of 68 kΩ as well, a contact on each leg, between pins 8 and 9: by it the board knows that it is the one at J2.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: sensors, shoulder.

### trunk, J2 to J3

Used in step 44. 16 AWG soft, 460 mm.

| Wire | Carries | At the T board at J2, its socket "48 V on" | At the T board at J3, its socket "48 V in" |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 460 mm each.
2. At the T board at J2: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At the T board at J3: not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, J2 to J3.

### CAN A, J2 to J3

Used in step 44. 28 AWG Teflon, 540 mm.

| Wire | Carries | At the T board at J2, its socket "CAN on" | At the T board at J3, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 570 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 540 mm.
3. At the T board at J2: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J2 also takes CAN B, J2 to J3 and CAN C, J2 to J3: make them together.
5. At the T board at J3: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J2.
6. The housing at the T board at J3 also takes CAN B, J2 to J3 and CAN C, J2 to J3: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN A, J2 to J3.

### CAN B, J2 to J3

Used in step 44. 28 AWG Teflon, 540 mm.

| Wire | Carries | At the T board at J2, its socket "CAN on" | At the T board at J3, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 3 | pin 3 |
| blue | CAN low | pin 4 | pin 4 |

1. Cut a yellow and a blue wire, 570 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 540 mm.
3. At the T board at J2: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J2 also takes CAN A, J2 to J3 and CAN C, J2 to J3: make them together.
5. At the T board at J3: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J2.
6. The housing at the T board at J3 also takes CAN A, J2 to J3 and CAN C, J2 to J3: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN B, J2 to J3.

### CAN C, J2 to J3

Used in step 44. 28 AWG Teflon, 550 mm.

| Wire | Carries | At the T board at J2, its socket "CAN on" | At the T board at J3, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 5 | pin 5 |
| white | CAN low | pin 6 | pin 6 |

1. Cut a yellow and a white wire, 580 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 550 mm.
3. At the T board at J2: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J2 also takes CAN A, J2 to J3 and CAN B, J2 to J3: make them together.
5. At the T board at J3: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J2.
6. The housing at the T board at J3 also takes CAN A, J2 to J3 and CAN B, J2 to J3: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN C, J2 to J3.

### wrist camera's USB and 5 V, shoulder to elbow

Used in step 44. 28 AWG Teflon, 370 mm.

| Wire | Carries | At the camera's plug at the shoulder | At the camera's plug at the elbow |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 390 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 370 mm.
3. Cut a red and a black wire, 360 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 140 mm for J2's bore.
5. At the camera's plug at the shoulder: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the camera's plug at the elbow: a socket contact on each wire. Not yet into the half of the latching 2 x 2 plug that takes socket contacts: that comes once the wires are through J2.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V, shoulder to elbow.

## The elbow and the forearm

### sensors, forearm

Used in step 49. The sensors' own wires. The first sensor is the one at the bar's elbow end, the second the one at J4's end.

| Carries | At the two temperature sensors | At the forearm board, its socket "sensors" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |

1. The first sensor is glued at the bar's elbow end, near the plug, the second at J4's end.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 180 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. At the two temperature sensors: as it comes, nothing to fit.
4. At the forearm board: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: sensors, forearm.

## The wrist

### 48 V, to J5

Used in step 53. 20 AWG soft, 430 mm.

| Wire | Carries | At the forearm board, its socket "J5" | At J5, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 430 mm each.
2. At the forearm board: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J5: not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: 48 V, to J5.

### 48 V, to J6

Used in step 53. 20 AWG soft, 640 mm.

| Wire | Carries | At the forearm board, its socket "J6" | At J6, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 640 mm each.
2. At the forearm board: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J6: not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through.
4. Never any [length to spare](rules.md#30-mm-to-spare) at J6: this plug fits the gripper motor's socket, which 48 V kill. Only its short wire keeps it away.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: 48 V, to J6.

### tool's 48 V, to the plug behind J6

Used in step 53. 20 AWG soft, 640 mm.

| Wire | Carries | At the forearm board, its socket "tool 48 V" | At the plug behind J6 |
| --- | --- | --- | --- |
| blue | tool's 48 V | + | pin 1 |
| white | zero | - | pin 4 |

1. Cut a blue and a white wire, 640 mm each.
2. At the forearm board: the other half of the power plug, the one with bare pins, soldered on, a shrink sleeve over each wire's cup. No other place takes this half.
3. At the plug behind J6: a socket contact on each wire, of the size for 20 AWG. Not yet into the half of the latching 2 x 3 plug that takes socket contacts: that comes once the wires are through J4 and J5.
4. The housing at the plug behind J6 also takes tool present, to the plug behind J6 and tool's CAN, to the plug behind J6 and zero of the tool's CAN, to the plug behind J6: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: tool's 48 V, to the plug behind J6.

### earth, to the wrist bracket 1

Used in step 53. 20 AWG soft, 400 mm.

| Wire | Carries | At the earth lug on the forearm | At the earth lug on wrist bracket 1 |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 400 mm.
2. At the earth lug on the forearm: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the earth lug on wrist bracket 1: bare for now: its M3 ring lug is crimped on once the wire is through.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the wrist bracket 1.

### tool's CAN, to the plug behind J6

Used in step 53. 28 AWG Teflon, 650 mm.

| Wire | Carries | At the forearm board, its socket "tool CAN" | At the plug behind J6 |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 3 |
| green | CAN low | pin 2 | pin 6 |
| white | zero | pin 3 | pin 5 |
| grey | tool present | pin 5 | pin 2 |

1. Cut a yellow and a green wire, 690 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 650 mm.
3. Cut a white wire, 650 mm. It is not twisted in with the others.
4. Cut a grey wire, 660 mm. It is not twisted in with the others.
5. At the forearm board: a contact on each wire, then into a 5-pin GH housing, until each one clicks.
6. At the plug behind J6: a socket contact on each wire, of the size for thin wire. Not yet into the half of the latching 2 x 3 plug that takes socket contacts: that comes once the wires are through J4 and J5.
7. The housing at the plug behind J6 also takes tool's 48 V, to the plug behind J6: make them together.
8. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
9. Mark both ends with its name on a small flag of cloth tape: tool's CAN, to the plug behind J6.

### wrist camera's USB and 5 V

Used in step 53. 28 AWG Teflon, 810 mm.

| Wire | Carries | At the plug beside the forearm board | At the camera |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 860 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 810 mm.
3. Cut a red and a black wire, 790 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeves](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 115 mm for J4's bore, 123 mm for J5's bore, 108 mm for J6's bore.
5. At the plug beside the forearm board: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the camera: a contact on each wire. Not yet into a 4-pin ZH housing, the camera's own size: that comes once the wires are through J4 to J6, and its camera stands there, in step 98.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V.

### 48 V, to J4

Used in step 54. 20 AWG soft, 140 mm.

| Wire | Carries | At the forearm board, its socket "J4" | At J4, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 140 mm each.
2. At the forearm board: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J4: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: 48 V, to J4.

### CAN B, to J4

Used in step 54. 28 AWG Teflon, 150 mm.

| Wire | Carries | At the forearm board, its socket "wrist CAN" | At J4, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| blue | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a blue wire, 160 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 150 mm.
3. At the forearm board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J4: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: CAN B, to J4.

### CAN B, J4 to J5

Used in step 54. 28 AWG Teflon, 470 mm.

| Wire | Carries | At J4, its second CAN socket | At J5, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| blue | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a blue wire, 500 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 470 mm.
3. At J4: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J5: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J4.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: CAN B, J4 to J5.

### earth, to the wrist bracket 2

Used in step 57. 20 AWG soft, 360 mm.

| Wire | Carries | At the earth lug on wrist bracket 1 | At the earth lug on wrist bracket 2 |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 360 mm.
2. At the earth lug on wrist bracket 1: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the earth lug on wrist bracket 2: bare for now: its M3 ring lug is crimped on once the wire is through.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the wrist bracket 2.

### CAN B, J5 to J6

Used in step 60. 28 AWG Teflon, 360 mm.

| Wire | Carries | At J5, its second CAN socket | At J6, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| blue | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a blue wire, 380 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 360 mm.
3. At J5: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J6: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J5.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: CAN B, J5 to J6.

### lock ring's switch

Used in step 68. Two short wires, 28 AWG Teflon.

| Carries | At the contact block | At the lock ring's switch |
| --- | --- | --- |
| lock switch, behind it | SW | C |
| tool present | SW | NO |

1. Any colour will do, and either of the two wires may go into either of the two holes. What is too much is cut off when they are soldered into the contact block.
2. Cut its 2 wires, 90 mm each.
3. At the contact block: bare, stripped and tinned: it is soldered on there.
4. At the lock ring's switch: bare, stripped and tinned: it is soldered on there.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: lock ring's switch.

### tool's 48 V, on to the contact block

Used in step 69. 20 AWG soft, 260 mm.

| Wire | Carries | At the plug behind J6 | At the contact block |
| --- | --- | --- | --- |
| blue | tool's 48 V | pin 1 | + |
| white | zero | pin 4 | - |

1. Cut a blue and a white wire, 260 mm each.
2. At the plug behind J6: a pin contact on each wire, of the size for 20 AWG, then into the half of the latching 2 x 3 plug that takes pin contacts.
3. The housing at the plug behind J6 also takes tool present, on to the contact block and tool's CAN, on to the contact block and zero of the tool's CAN, on to the contact block: make them together.
4. At the contact block: bare, stripped and tinned: it is soldered on there.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: tool's 48 V, on to the contact block.

### tool's CAN, on to the contact block

Used in step 69. 28 AWG Teflon, 270 mm.

| Wire | Carries | At the plug behind J6 | At the contact block |
| --- | --- | --- | --- |
| yellow | CAN high | pin 3 | H |
| green | CAN low | pin 6 | L |
| white | zero | pin 5 | Z |
| grey | tool present | pin 2 | P |

1. Cut a yellow and a green wire, 290 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 270 mm.
3. Cut a white wire, 260 mm. It is not twisted in with the others.
4. Cut a grey wire, 270 mm. It is not twisted in with the others.
5. At the plug behind J6: a pin contact on each wire, of the size for thin wire, then into the half of the latching 2 x 3 plug that takes pin contacts.
6. The housing at the plug behind J6 also takes tool's 48 V, on to the contact block: make them together.
7. At the contact block: bare, stripped and tinned: it is soldered on there.
8. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
9. Mark both ends with its name on a small flag of cloth tape: tool's CAN, on to the contact block.

### earth, to the tool flange

Used in step 69. 20 AWG soft, 280 mm.

| Wire | Carries | At the earth lug on wrist bracket 2 | At the contact block |
| --- | --- | --- | --- |
| green | earth | earth | E |

1. Cut a green wire, 280 mm.
2. At the earth lug on wrist bracket 2: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the contact block: bare, stripped and tinned: it is soldered on there.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the tool flange.

## The wrist on the forearm, and the forearm's wires

### trunk, J3 to the forearm

Used in step 77. 16 AWG soft, 450 mm.

| Wire | Carries | At the T board at J3, its socket "48 V on" | At the forearm board, its socket "48 V in" |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 450 mm each.
2. At the T board at J3: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At the forearm board: not yet its power plug, which does not pass a bore: it is [soldered on](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) once the wires are through.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, J3 to the forearm.

### CAN B, J3 to the forearm

Used in step 77. 28 AWG Teflon, 430 mm.

| Wire | Carries | At the T board at J3, its socket "CAN on" | At the forearm board, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 3 | pin 3 |
| blue | CAN low | pin 4 | pin 4 |

1. CAN A ends at the elbow, and what ends it sits in this plug at the T board: a resistor of 120 Ω and a fuse of 0.125 A, made as [the plug that ends a CAN line](#plug-that-ends-a-can-line), its two contacts in pins 1 and 2, whichever way round.
2. Cut a yellow and a blue wire, 460 mm each: 5 % longer than they will be, as twisting takes some.
3. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 430 mm.
4. At the T board at J3: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
5. The housing at the T board at J3 also takes CAN C, J3 to the forearm: make them together.
6. At the forearm board: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J3.
7. The housing at the forearm board also takes CAN C, J3 to the forearm: make them together.
8. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
9. Mark both ends with its name on a small flag of cloth tape: CAN B, J3 to the forearm.

### CAN C, J3 to the forearm

Used in step 77. 28 AWG Teflon, 440 mm.

| Wire | Carries | At the T board at J3, its socket "CAN on" | At the forearm board, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 5 | pin 5 |
| white | CAN low | pin 6 | pin 6 |

1. Cut a yellow and a white wire, 470 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 440 mm.
3. At the T board at J3: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the T board at J3 also takes CAN B, J3 to the forearm: make them together.
5. At the forearm board: a contact on each wire. Not yet into a 6-pin GH housing, until each one clicks: that comes once the wires are through J3.
6. The housing at the forearm board also takes CAN B, J3 to the forearm: make them together.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: CAN C, J3 to the forearm.

### wrist camera's USB and 5 V, elbow to the forearm

Used in step 77. 28 AWG Teflon, 490 mm.

| Wire | Carries | At the camera's plug at the elbow | At the plug beside the forearm board |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 520 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 490 mm.
3. Cut a red and a black wire, 490 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 114 mm for J3's bore.
5. At the camera's plug at the elbow: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the plug beside the forearm board: a socket contact on each wire. Not yet into the half of the latching 2 x 2 plug that takes socket contacts: that comes once the wires are through J3.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V, elbow to the forearm.

### earth, to the forearm

Used in step 77. 20 AWG soft, 620 mm.

| Wire | Carries | At the earth lug on the upper arm | At the earth lug on the forearm |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 620 mm.
2. At the earth lug on the upper arm: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
3. At the earth lug on the forearm: bare for now: its M3 ring lug is crimped on once the wire is through.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the forearm.

## The upper arm's wires

### sensors, upper arm

Used in step 83. The sensors' own wires. The first sensor is the one at the bar's shoulder end, the second the one at its elbow end.

| Carries | At the two temperature sensors | At the T board at J3, its socket "sensors" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |

1. The first sensor is glued at the bar's shoulder end, near the plug, the second at its elbow end.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 240 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. At the two temperature sensors: as it comes, nothing to fit.
4. At the T board at J3: a contact on each wire, then into a 10-pin GH housing, until each one clicks.
5. The housing at the T board at J3 also takes mark's sensor, J3: make them together.
6. In that housing a resistor of 220 kΩ as well, a contact on each leg, between pins 8 and 9: by it the board knows that it is the one at J3.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: sensors, upper arm.

### tap to J3

Used in step 86. 16 AWG soft, 210 mm.

| Wire | Carries | At the T board at J3, its socket "48 V joint" | At J3, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 210 mm each.
2. At the T board at J3: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J3: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: tap to J3.

### J3's CAN

Used in step 86. 28 AWG Teflon, 260 mm.

| Wire | Carries | At the T board at J3, its socket "joint CAN" | At J3, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 280 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 260 mm.
3. At the T board at J3: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J3: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: J3's CAN.

## The skin

### lights, base, to the first

Used in step 101. A ready-made cable with JST SH at both ends, one of them cut off: its wires get the contacts of the board's plug.

| Carries | At the T board at J1, its socket "shell" | At light 1, its socket "in" |
| --- | --- | --- |
| lights' 5 V | pin 1 | pin 1 |
| zero | pin 2 | pin 2 |
| lights' clock | pin 3 | pin 3 |
| lights' data | pin 4 | pin 4 |

1. The ready-made one of 30 cm, one of its plugs cut off, so that 270 mm are left. Which wire is on which pin of the plug that stays, the meter says and not the colour: many have black on pin 1, which is 5 V here.
2. At the T board at J1: a contact on each wire, then into an 11-pin GH housing, until each one clicks.
3. At light 1: its own plug stays on.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: lights, base, to the first.

### lights, base, 1 to 2

Used in step 101. Ready-made, JST SH at both ends.

1. The one of 20 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, shoulder, to the first

Used in step 103. A ready-made cable with JST SH at both ends, one of them cut off: its wires get the contacts of the board's plug.

| Carries | At the T board at J2, its socket "shell" | At light 1, its socket "in" |
| --- | --- | --- |
| lights' 5 V | pin 1 | pin 1 |
| zero | pin 2 | pin 2 |
| lights' clock | pin 3 | pin 3 |
| lights' data | pin 4 | pin 4 |

1. The ready-made one of 30 cm, one of its plugs cut off, so that 140 mm are left. Which wire is on which pin of the plug that stays, the meter says and not the colour: many have black on pin 1, which is 5 V here.
2. At the T board at J2: a contact on each wire, then into an 11-pin GH housing, until each one clicks.
3. The housing at the T board at J2 also takes fan, shoulder: make them together.
4. At light 1: its own plug stays on.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: lights, shoulder, to the first.

### lights, shoulder, 1 to 2

Used in step 103. Ready-made, JST SH at both ends.

1. The one of 20 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### fan, shoulder

Used in step 103. The fan's own wires, crimped into the same plug as the shoulder's lights: the shell comes off with one plug.

| Carries | At the fan at the shoulder | At the T board at J2, its socket "shell" |
| --- | --- | --- |
| fan | red | pin 10 |
| fan's return | black | pin 11 |

1. Cut its 2 wires, 210 mm each.
2. At the fan at the shoulder: as it comes, nothing to fit.
3. At the T board at J2: a contact on each wire, then into an 11-pin GH housing, until each one clicks.
4. The housing at the T board at J2 also takes lights, shoulder, to the first: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: fan, shoulder.

### lights, upper arm, to the first

Used in step 105. A ready-made cable with JST SH at both ends, one of them cut off: its wires get the contacts of the board's plug.

| Carries | At the T board at J3, its socket "shell" | At light 1, its socket "in" |
| --- | --- | --- |
| lights' 5 V | pin 1 | pin 1 |
| zero | pin 2 | pin 2 |
| lights' clock | pin 3 | pin 3 |
| lights' data | pin 4 | pin 4 |

1. The ready-made one of 30 cm, one of its plugs cut off, so that 170 mm are left. Which wire is on which pin of the plug that stays, the meter says and not the colour: many have black on pin 1, which is 5 V here.
2. At the T board at J3: a contact on each wire, then into an 11-pin GH housing, until each one clicks.
3. At light 1: its own plug stays on.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: lights, upper arm, to the first.

### lights, upper arm, 1 to 2

Used in step 105. Ready-made, JST SH at both ends.

1. The one of 15 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, forearm, to the first

Used in step 107. A ready-made cable with JST SH at both ends, one of them cut off: its wires get the contacts of the board's plug.

| Carries | At the forearm board, its socket "shell" | At light 1, its socket "in" |
| --- | --- | --- |
| lights' 5 V | pin 1 | pin 1 |
| zero | pin 2 | pin 2 |
| lights' clock | pin 3 | pin 3 |
| lights' data | pin 4 | pin 4 |

1. The ready-made one of 30 cm, one of its plugs cut off, so that 270 mm are left. Which wire is on which pin of the plug that stays, the meter says and not the colour: many have black on pin 1, which is 5 V here.
2. At the forearm board: a contact on each wire, then into an 11-pin GH housing, until each one clicks.
3. At light 1: its own plug stays on.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: lights, forearm, to the first.

### lights, forearm, 1 to 2

Used in step 107. Ready-made, JST SH at both ends.

1. The one of 15 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

## The gripper

### gripper's 48 V, to its supply

Used in step 119. 2 x 20 AWG, 110 mm.

| Wire | Carries | At the gripper's pad board | At the gripper's supply board |
| --- | --- | --- | --- |
| blue | tool's 48 V | + | + 48 V in |
| white | zero | - | - 48 V in |

1. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
2. At the gripper's supply board: bare, stripped and tinned: it is soldered on there.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: gripper's 48 V, to its supply.

### gripper motor's 24 V

Used in step 119. The motor's own two thick wires, cut to 80 mm.

| Wire | Carries | At the gripper's supply board | At the gripper's motor |
| --- | --- | --- | --- |
| red | gripper motor's 24 V | + motor 24 V | + |
| black | zero | - motor 24 V | - |

1. At the gripper's supply board: bare, stripped and tinned: it is soldered on there.
2. At the gripper's motor: its own plug stays on.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: gripper motor's 24 V.

### gripper motor's cable

Used in step 120. The motor's own two thin wires, its CAN. Never its thick ones: the pad board has 48 V, and the motor stands 28.

Nothing to make: it is bought as it is.

### gripper board's cable

Used in step 120. 4 x 28 AWG Teflon.

| Wire | Carries | At the gripper's pad board | At the gripper's board, its socket "+ - H L" |
| --- | --- | --- | --- |
| blue | tool's 48 V | +.1A | pin 1 |
| white | zero | - | pin 2 |
| yellow | CAN high | H | pin 3 |
| green | CAN low | L | pin 4 |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
3. At the gripper's board: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: gripper board's cable.

### gripper's earth

Used in step 120. 20 AWG.

| Wire | Carries | At the gripper's pad board | At the earth lug on the gripper's plate |
| --- | --- | --- | --- |
| green | earth | E | earth |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
3. At the earth lug on the gripper's plate: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: gripper's earth.

## Tools, their holders and the mast

### mast's camera's USB

Used in step 126. The camera's own cable, ordered with 3 m of it; the camera comes with 1. Its plug sits in a small adapter from USB-C to USB A, which stays on it.

Nothing to make: it is bought as it is.

### mast's camera's trigger

Used in step 126. 2 x 28 AWG Teflon, 3 m.

| Wire | Carries | At the control board, its socket "triggers" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 6 | F |
| grey | zero | pin 4 | G |

1. The camera's end stays bare: it is soldered on once the mast stands.
2. Its 6-pin plug at the control board also takes the front camera's trigger.
3. At the control board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
4. The housing at the control board also takes front camera's trigger: make them together.
5. At the camera: bare, stripped and tinned: it is soldered on there.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: mast's camera's trigger.

### front camera's trigger

Used in step 126. 2 x 28 AWG Teflon, 3 m.

| Wire | Carries | At the control board, its socket "triggers" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 1 | F |
| grey | zero | pin 2 | G |

1. The camera's end stays bare: it is soldered on once the camera is on its post.
2. At the control board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
3. The housing at the control board also takes mast's camera's trigger: make them together.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: front camera's trigger.

### front camera's USB

Used in step 127. The camera's own cable, ordered with 3 m of it; the camera comes with 1.

Nothing to make: it is bought as it is.

### touch probe's earth

Used in step 129. 20 AWG.

| Wire | Carries | At the touch probe's pad board | At the earth lug on the touch probe's plate |
| --- | --- | --- | --- |
| green | earth | E | earth |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the touch probe's pad board: bare, stripped and tinned: it is soldered on there.
3. At the earth lug on the touch probe's plate: an M3 ring lug, crimped on, its plastic sleeve over the crimp.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: touch probe's earth.

### touch probe's plug, from the pad board

Used in step 130. 2 x 28 AWG Teflon, 60 mm from the plate's slot, for the tallest foot.

| Wire | Carries | At the touch probe's pad board, its socket "B" | At the touch probe's plug |
| --- | --- | --- | --- |
| black | zero | B | pin 1 |
| grey | touch probe's contact | B | pin 2 |

1. At the touch probe's pad board: bare, stripped and tinned: it is soldered on there.
2. At the touch probe's plug: a socket contact on each wire, then into the half of the small latching 2-pin plug that takes socket contacts.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: touch probe's plug, from the pad board.

### touch probe's contact

Used in step 130. The probe's own cable, two cores.

| Carries | At the touch probe's plug | At the touch probe |
| --- | --- | --- |
| zero | pin 1 | zero |
| touch probe's contact | pin 2 | touch probe's contact |

1. Either of the two wires may go to either half of the bridge 'B'.
2. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
3. At the touch probe's plug: a pin contact on each wire, then into the half of the small latching 2-pin plug that takes pin contacts.
4. At the touch probe: as it comes, nothing to fit.
5. The meter: between its two wires it beeps, and stops as soon as the stylus is pushed to any side.
6. Mark both ends with its name on a small flag of cloth tape: touch probe's contact.

## The wrist's wires, a second time

These go through J4, J5 or J6. They bend there with every move and are the first to break, if only after years. Once the wrist has run on the arm and none of them has pulled, each is made once more, to the length that the first one really needed: as far as that was finished before it went in, with its sleeves on and its ends marked. All in one bag, for [the repair](mending-the-wrist.md).

| Cable | Length to cut, by the drawing |
| --- | --- |
| 48 V, to J5 | 430 mm |
| 48 V, to J6 | 640 mm |
| tool's 48 V, to the plug behind J6 | 640 mm |
| earth, to the wrist bracket 1 | 400 mm |
| tool's CAN, to the plug behind J6 | 650 mm |
| zero of the tool's CAN, to the plug behind J6 | 650 mm |
| tool present, to the plug behind J6 | 660 mm |
| wrist camera's USB | 810 mm |
| wrist camera's 5 V | 790 mm |
| CAN B, J4 to J5 | 470 mm |
| earth, to the wrist bracket 2 | 360 mm |
| CAN B, J5 to J6 | 360 mm |
| tool's 48 V, on to the contact block | 260 mm |
| tool's CAN, on to the contact block | 270 mm |
| zero of the tool's CAN, on to the contact block | 260 mm |
| tool present, on to the contact block | 270 mm |
| earth, to the tool flange | 280 mm |

## Plugs without a cable

### Plug that ends a CAN line

1. It is for J6.
2. The resistor of 120 Ω and the fuse of 0.125 A are soldered one behind the other, end to end, so that what flows through one flows through the other.
3. A piece of wire, 28 AWG, 40 mm, onto each free end; one shrink sleeve over all of it.
4. A contact on each wire, then into a 3-pin GH housing: pins 1 and 2, whichever way round. Pin 3 stays empty.
5. The meter from pin 1 to pin 2 shows 120 Ω.

### Test plug for a joint

1. Two are made for a joint's 4-pin sockets, and one for its CAN socket.
2. For the first two four pieces of 28 AWG wire each, 100 mm: a contact on one end of each, the other end bared for 5 mm, into a 4-pin GH housing, the bare ends marked 1 to 4 by their pins.
3. For the third one piece of the same wire, into pin 3 of a 3-pin GH housing.
4. The bare ends are taped apart whenever the plug sits in a joint.
