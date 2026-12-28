# Cables

[All pages](README.md) · [Rules](rules.md)

All cables are made and measured before the arm is begun, except where an end has to wait: that is said at the cable. In the tables stands what is printed beside each place; at a power plug + and - are moulded into it.

The length to cut is that of the cable as it lies on the drawn arm, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![How the pins of a plug are counted](plug-pins.png)

**Plugs with two rows.** The latching 2 x 2 plugs of the cameras: 1 and 2 are one row, 3 and 4 the other. The second half is made while it is plugged into the first, each wire opposite the one with the same number, and a dot of paint on both marks where 1 is. The housing of 2 x 20 for the Jetson counts across its two rows, 1 and 2 side by side, then 3 and 4: so 1 is the first of one row, 6, 8 and 10 the third, fourth and fifth of the other. A dot of paint marks 1 here too. The 4.2 mm power plugs count along one row and then along the other: 1 to 3 and 4 to 6 in the one with six pins, 1 and 2 and 3 and 4 in the one with four. Which corner is 1, the board says: plugged on empty, the hole at the small triangle beside the socket.

**A USB A plug** has its contacts 1 to 4 in a row: the two outer, longer ones are 5 V and zero, the two inner ones data. Which end is 1, the meter says: the plug in a USB charger, the bare wires at the other end kept apart, plus is 1.

## Hardware

The plugs and sleeves of these cables. The empty ones that only cover a socket are on the pages where they go in.

| Name | Quantity |
| --- | --- |
| Plug pair 3.0 mm, two rows of two, latching, wire to wire, with contacts for 26 to 30 AWG | 4 |
| Plug pair 3.0 mm, two pins, latching, wire to wire, with contacts for 26 to 30 AWG | 3 |
| Plug housing GH 1.25, 2 pins | 2 |
| Plug housing GH 1.25, 3 pins | 19 |
| Plug housing GH 1.25, 4 pins | 14 |
| Plug housing GH 1.25, 5 pins | 5 |
| Plug housing GH 1.25, 6 pins | 5 |
| Plug housing GH 1.25, 7 pins | 1 |
| Plug housing GH 1.25, 8 pins | 1 |
| Crimp contact for GH 1.25 | 154 |
| Plug housing 2.54 mm, two rows of 20, with crimp contacts for 28 AWG | 1 |
| Ring lug M4 for wires of 0.25 to 1.65 mm² (22 to 16 AWG), with a sleeve, 8 mm wide at most | 4 |
| Ring lug M3 for wires of 0.25 to 1.65 mm² (22 to 16 AWG), with a sleeve, 5.5 mm wide, 6 at most | 35 |
| Power plug housing 4.2 mm, two rows of two, latching | 1 |
| Power plug housing 4.2 mm, two rows of three, latching | 1 |
| Crimp contact for the 4.2 mm power plugs, 18 to 24 AWG | 9 |
| Cable with a JST SH plug at both ends, 1.0 mm, 4 pins, pin 1 to pin 1, 28 AWG | 16 |
| Power plug, two pins | 8 |
| Plug JST ZH 1.5, 4 pins (ZHR-4), with its contacts | 3 |
| Resistors 22, 68 and 220 kΩ, 1 %, 0.125 W | 3 |
| Teflon tube, at least 2.2 inside, at most 2.7 outside | 1.7 m, 13 pieces |

## Tools

- Crimping tool for JST GH contacts, 26 to 30 AWG
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Bench vice with jaws 100 mm wide, and soft jaws
- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Crimping tool for 4.2 mm power contacts (Mini-Fit Jr, 5556), 18 to 24 AWG
- Crimping tool for small open contacts, jaws from 1.0 to 1.9 mm, 20 to 32 AWG
- Calliper 150 mm, reads 0.01 mm
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Paint marker, fine tip, white or yellow

Mind: [Crimping a GH contact](rules.md#crimping-a-gh-contact), [Twisting a pair](rules.md#twisting-a-pair), [Sleeves in a bore](rules.md#sleeves-in-a-bore), [Measuring a cable](rules.md#measuring-a-cable).

## Before the arm

### bench supply's lead, M4 lugs

Used in step 7. 2 x 16 AWG, 0.5 m. For the forearm board, whose trunk terminals are M4.

| Wire | Carries | At the bench supply | At the forearm board on the bench |
| --- | --- | --- | --- |
| red | 48 V | + | + trunk |
| black | zero | - | - trunk |

1. At the bench supply: bare. The ferrules come on inside the box, behind its gland.
2. At the forearm board on the bench: an M4 ring lug on each wire, for the larger screws.
3. Mind: only one of the bench supply's two leads is on it at a time.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: bench supply's lead, M4 lugs.

### bench supply's lead, M3 lugs

Used in step 5. 2 x 16 AWG, 0.5 m. For the three T boards, one after the other.

| Wire | Carries | At the bench supply | At the T board on the bench |
| --- | --- | --- | --- |
| red | 48 V | + | + in |
| black | zero | - | - |

1. At the bench supply: bare. The ferrules come on inside the box, behind its gland.
2. At the T board on the bench: an M3 ring lug on each wire.
3. Mind: only one of the bench supply's two leads is on it at a time.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: bench supply's lead, M3 lugs.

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

### bench lead, CAN reference

Used in step 2. 28 AWG Teflon, under the same lug.

| Wire | Carries | At the joint on the bench lead | At the lead's ring lug, on the joint's bare metal |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut it to 2 m, like the rest of the bench lead.
2. It shares the CAN pair's 3-pin plug at the joint, on pin 3. Its other end goes into the ring lug of the lead's earth wire, crimped together with it.
3. At the joint on the bench lead: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. The housing at the joint on the bench lead also takes bench lead, CAN: make them together.
5. At the lead's ring lug, on the joint's bare metal: bare. It is crimped into the lead's ring lug, on the joint's bare metal together with that lug's other wires.
6. [Measure it](rules.md#measuring-a-cable), from end to end.
7. Mark both ends with its name on a small flag of cloth tape: bench lead, CAN reference.

### bench lead, earth

Used in step 2. 20 AWG, 2 m, a ring lug under a screw in the joint's bare metal.

| Wire | Carries | At the power box, for the bench lead | At the lead's ring lug, on the joint's bare metal |
| --- | --- | --- | --- |
| green | earth | lead: earth | earth |

1. At the power box, for the bench lead: bare. The ferrules come on inside the box, behind its gland.
2. At the lead's ring lug, on the joint's bare metal: bare. It is crimped into the lead's ring lug, on the joint's bare metal together with that lug's other wires.
3. [Measure it](rules.md#measuring-a-cable), from end to end.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, earth.

### bench lead, CAN

Used in step 2. 2 x 28 AWG Teflon, twisted, 2 m, the same plug at both ends. For the questions to the first joint (docs/todo.md, section 3); it stays unplugged while EYOU's program turns the joint. At the control board it goes into CAN A for J1 to J3, into CAN B for J4 to J6; in the last joint's second CAN socket the plug with 120 Ω.

| Wire | Carries | At the control board, the arm off it | At the joint on the bench lead |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Its plug at the joint has a third wire, the CAN reference: make both together.
2. At the control board, the arm off it: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. At the joint on the bench lead: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. The housing at the joint on the bench lead also takes bench lead, CAN reference: make them together.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: bench lead, CAN.

### bench lead, safety line

Used in step 2. 4 x 28 AWG Teflon, 2 m.

| Wire | Carries | At the power box, for the bench lead | At the joint on the bench lead |
| --- | --- | --- | --- |
| white | safety line, plus | lead: safety line 1, plus | pin 1 |
| grey | zero | lead: safety line 1, return | pin 2 |
| blue | safety line, plus | lead: safety line 2, plus | pin 3 |
| purple | zero | lead: safety line 2, return | pin 4 |

1. At the power box, for the bench lead: bare. The ferrules come on inside the box, behind its gland.
2. At the joint on the bench lead: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, safety line.

### bench lead, 48 V

Used in step 2. 2 x 16 AWG, 2 m, with an XT60 for the box and an XT30 for the joint. For J5 and J6 it goes into J6's second power socket, as J4 passes no 48 V on to them; the two lugs of J5's pair are live then, each taped by itself.

| Wire | Carries | At the power box, for the bench lead | At the joint on the bench lead |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. At the power box, for the bench lead: bare. The larger power plug, XT60, is soldered on inside the box, behind its gland, a shrink sleeve over each of its two joints, its cover over both.
2. At the joint on the bench lead: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: bench lead, 48 V.

## The base

### earth, to the base plate

Used in step 15. 20 AWG soft, 1920 mm.

| Wire | Carries | At the power box | At the earth lug on the base plate |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 1920 mm.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the earth lug on the base plate: bare. It is crimped into the earth lug on the base plate together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the base plate.

### earth, to the shoulder bracket

Used in step 15. 20 AWG soft, 590 mm.

| Wire | Carries | At the earth lug on the base plate | At the earth lug on the shoulder bracket |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 590 mm.
2. At the earth lug on the base plate: bare. It is crimped into the earth lug on the base plate together with that lug's other wires.
3. At the earth lug on the shoulder bracket: bare. It is crimped into the earth lug on the shoulder bracket together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the shoulder bracket.

### J1's CAN reference

Used in step 15. 28 AWG Teflon, 350 mm.

| Wire | Carries | At J1, its first CAN socket | At the earth lug on the base plate |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 350 mm.
2. At J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J1 also takes CAN A, to J1: make them together.
4. At the earth lug on the base plate: bare. It is crimped into the earth lug on the base plate together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J1's CAN reference.

### trunk, to J1

Used in step 16. 16 AWG soft, 2190 mm.

| Wire | Carries | At the power box | At the T board at J1 |
| --- | --- | --- | --- |
| red | 48 V | 48 V, plus | + in |
| black | zero | 48 V, return | - |

1. Cut a red and a black wire, 2190 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the T board at J1: an M3 ring lug on each wire.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, to J1.

### safety line, to J1

Used in step 16. 28 AWG Teflon, 2150 mm.

| Wire | Carries | At the power box | At J1, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | safety line 1, plus | pin 1 |
| grey | zero | safety line 1, return | pin 2 |
| blue | safety line, plus | safety line 2, plus | pin 3 |
| purple | zero | safety line 2, return | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 2150 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At J1: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: safety line, to J1.

### CAN A, to J1

Used in step 17. 28 AWG Teflon, 190 mm.

| Wire | Carries | At the control board, its socket "CAN A" | At J1, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 200 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 190 mm.
3. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. The housing at J1 also takes J1's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN A, to J1.

### CAN B, to J4

Used in step 17. 28 AWG Teflon, 1220 mm.

| Wire | Carries | At the control board, its socket "CAN B" | At J4, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 1290 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 1220 mm.
3. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J4: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J1 to J3.
5. The housing at J4 also takes J4's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN B, to J4.

### CAN C, to J1

Used in step 17. 28 AWG Teflon, 310 mm.

| Wire | Carries | At the control board, its socket "CAN C" | At the T board at J1, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 330 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 310 mm.
3. At the control board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At the T board at J1: a contact on each wire, then into a 5-pin GH housing, until each one clicks.
5. In that housing a resistor of 22 kΩ as well, a contact on each leg, between pins 4 and 5: by it the board knows that it is the one at J1.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN C, to J1.

### wrist camera's USB and 5 V, to the forearm

Used in step 18. 28 AWG Teflon, 1430 mm.

| Wire | Carries | At its plug behind the base | At the plug beside the forearm board |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 1510 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 1430 mm.
3. Cut a red and a black wire, 1420 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeves](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 120 mm for J1's bore, 140 mm for J2's bore, 114 mm for J3's bore.
5. At its plug behind the base: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the plug beside the forearm board: a socket contact on each wire. Not yet into the half of the latching 2 x 2 plug that takes socket contacts: that comes once the wires are through J1 to J3.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V, to the forearm.

### shoulder camera's USB and 5 V, open side

Used in step 18. 28 AWG Teflon, 1010 mm.

| Wire | Carries | At its plug behind the base | At the camera |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 1070 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 1010 mm.
3. Cut a red and a black wire, 980 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 120 mm for J1's bore.
5. At its plug behind the base: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the camera: a contact on each wire. Not yet into a 4-pin ZH housing, the camera's own size: that comes once the wires are through J1, and its camera stands there, in step 96.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: shoulder camera's USB and 5 V, open side.

### shoulder camera's USB and 5 V, upper arm's side

Used in step 18. 28 AWG Teflon, 1140 mm.

| Wire | Carries | At its plug behind the base | At the camera |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 1200 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 1140 mm.
3. Cut a red and a black wire, 1130 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 120 mm for J1's bore.
5. At its plug behind the base: a pin contact on each wire, then into the half of the latching 2 x 2 plug that takes pin contacts.
6. At the camera: a contact on each wire. Not yet into a 4-pin ZH housing, the camera's own size: that comes once the wires are through J1, and its camera stands there, in step 96.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: shoulder camera's USB and 5 V, upper arm's side.

### trunk, J1 to J2

Used in step 19. 16 AWG soft, 490 mm.

| Wire | Carries | At the T board at J1 | At the T board at J2 |
| --- | --- | --- | --- |
| red | 48 V | + | + in |
| black | zero | - | - |

1. Cut a red and a black wire, 490 mm each.
2. At the T board at J1: an M3 ring lug on each wire.
3. At the T board at J2: an M3 ring lug on each wire.
4. No [length to spare](rules.md#30-mm-to-spare) at the T board at J1: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: trunk, J1 to J2.

### CAN C, J1 to J2

Used in step 19. 28 AWG Teflon, 520 mm.

| Wire | Carries | At the T board at J1, its socket "CAN on" | At the T board at J2, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 550 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 520 mm.
3. At the T board at J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At the T board at J2: a contact on each wire. Not yet into a 5-pin GH housing, until each one clicks: that comes once the wires are through J1.
5. In that housing a resistor of 68 kΩ as well, a contact on each leg, between pins 4 and 5: by it the board knows that it is the one at J2.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN C, J1 to J2.

### CAN A, J1 to J2

Used in step 19. 28 AWG Teflon, 510 mm.

| Wire | Carries | At J1, its second CAN socket | At J2, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 540 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 510 mm.
3. At J1: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J2: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J1.
5. The housing at J2 also takes J2's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN A, J1 to J2.

### safety line, J1 to J2

Used in step 19. 28 AWG Teflon, 510 mm.

| Wire | Carries | At J1, its second safety socket | At J2, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | pin 1 | pin 1 |
| grey | zero | pin 2 | pin 2 |
| blue | safety line, plus | pin 3 | pin 3 |
| purple | zero | pin 4 | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 510 mm each.
2. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 120 mm for J1's bore.
3. At J1: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. At J2: a contact on each wire. Not yet into a 4-pin GH housing, until each one clicks: that comes once the wires are through J1.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: safety line, J1 to J2.

### power box's signals

Used in step 21. 28 AWG Teflon, 2140 mm.

| Wire | Carries | At the power box | At the control board, its socket "power box" |
| --- | --- | --- | --- |
| brown | safety relay, contact 13-14 | safety relay, contact 13-14 | pin 1 |
| orange | safety relay, contact 23-24 | safety relay, contact 23-24 | pin 2 |
| yellow | 48 V is there | 48 V is there | pin 3 |
| black | zero | signals, return | pin 5 |
| grey | zero | signals, return | pin 6 |

1. Cut a brown, an orange, a yellow, a black and a grey wire, 2140 mm each.
2. At the power box: bare. The ferrules come on inside the box, behind its gland.
3. At the control board: a contact on each wire, then into a 7-pin GH housing, until each one clicks.
4. Mind: one terminal for both returns.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: power box's signals.

### Jetson's serial line

Used in step 23. 4 x 28 AWG Teflon, a housing of 2 x 20 at the Jetson.

| Carries | At the Jetson | At the control board, its socket "Jetson, serial" |
| --- | --- | --- |
| Jetson's 3.3 V | pin 1 | pin 1 |
| Jetson sends | pin 8 | pin 2 |
| Jetson hears | pin 10 | pin 3 |
| zero | pin 6 | pin 4 |

1. Cut its 4 wires, 290 mm each.
2. At the Jetson: a contact on each wire, then into the housing of 2 x 20.
3. At the control board: a contact on each wire, then into a 5-pin GH housing, until each one clicks.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: Jetson's serial line.

### Jetson to the watch

Used in step 23. USB A to USB C, without its 5 V.

1. The cable is bought whole, and its 5 V wire is cut: near the USB A plug the sheath is opened for about 20 mm, the red wire alone cut through, and its two ends turned back and covered with a shrink sleeve each.
2. The meter: from the A plug's 5 V contact, one of the two outer ones, nothing gets through to the other end any more; the board has its own supply.

### control board's supply

Used in step 23. 4 x 28 AWG Teflon, a fuse of 2 A in the plus. Its plug's end is made first, on wires of 0.6 m: the bare ends bring the bench supply to the board at its first try. They are cut to length and soldered on once the Jetson is there.

| Wire | Carries | At Jetson's supply cable | At the control board, its socket "9 to 20 V" |
| --- | --- | --- | --- |
| red | Jetson's supply | Jetson's supply | pin 7 |
| red | Jetson's supply | Jetson's supply | pin 8 |
| black | zero | zero | pin 1 |
| black | zero | zero | pin 2 |

1. Cut its wires to 0.6 m for now, and make its plug's end first: with their other ends bare they bring the bench supply to the board at its first try. In the arm, once the Jetson stands there, they are laid along their way, cut to 460 mm and soldered on.
2. The Jetson's supply cable has a branch for it, two bare wires between the brick's plug and the Jetson's. The brick on, the Jetson not yet plugged in: the meter on these two says which is plus. The brick off again.
3. The branch's plus goes into one end of the fuse holder. Onto the holder's other end three wires together: the two for pins 7 and 8, and the plus of the hub's converter.
4. Onto the branch's minus three wires together as well: the two for pins 1 and 2, and the converter's minus.
5. Each of these places is soldered and gets its own shrink sleeve. The fuse of 2 A goes in last.
6. At Jetson's supply cable: bare, stripped and tinned: it is soldered on there.
7. At the control board: a contact on each wire, then into an 8-pin GH housing, until each one clicks.
8. Mind: two thin wires to each, as the plug's contacts take no thicker ones.
9. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
10. Mark both ends with its name on a small flag of cloth tape: control board's supply.

### Jetson's supply

Used in step 23. The branch's own plug, behind the kit's brick.

Nothing to make: it is bought as it is.

### hub's converter, its supply

Used in step 23. The converter's own wires, behind the same fuse.

1. Its two wires are joined to the branch together with the control board's supply: how, is said there.

### hub's 5 V

Used in step 23. The converter's own plug.

Nothing to make: it is bought as it is.

### hub, to the Jetson

Used in step 23. The hub's own cable.

Nothing to make: it is bought as it is.

### UPS's USB

Used in step 23. The UPS's own cable, plugged into the isolator, and the isolator's own plug. Nothing is cut.

Nothing to make: it is bought as it is.

### wrist camera's lead

Used in step 24. The end with the USB A plug of the cable that comes with the camera, cut to 0.3 m.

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

### shoulder camera's lead, open side

Used in step 24. The end with the USB A plug of the cable that comes with the camera, cut to 0.3 m.

| Carries | At the Jetson | At its plug behind the base |
| --- | --- | --- |
| computer's 5 V | pin 1 | pin 1 |
| USB data | pin 2 | pin 2 |
| USB data | pin 3 | pin 3 |
| zero | pin 4 | pin 4 |

1. At the Jetson: its own plug stays on.
2. At its plug behind the base: a socket contact on each wire, then into the half of the latching 2 x 2 plug that takes socket contacts.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: shoulder camera's lead, open side.

### shoulder camera's lead, upper arm's side

Used in step 24. The end with the USB A plug of the cable that comes with the camera, cut to 0.6 m: it goes round to the hub's sockets.

| Carries | At the USB hub | At its plug behind the base |
| --- | --- | --- |
| computer's 5 V | pin 1 | pin 1 |
| USB data | pin 2 | pin 2 |
| USB data | pin 3 | pin 3 |
| zero | pin 4 | pin 4 |

1. At the USB hub: its own plug stays on.
2. At its plug behind the base: a socket contact on each wire, then into the half of the latching 2 x 2 plug that takes socket contacts.
3. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
4. Mark both ends with its name on a small flag of cloth tape: shoulder camera's lead, upper arm's side.

### sensors, base

Used in step 26. The sensors' own wires. The first sensor is the one in the air beside the board, the second the one on the base top, beside the joint.

| Carries | At the two temperature sensors | At the T board at J1, its socket "fan, NTC" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |

1. The first sensor is the one that stays in the air beside the board. The second is glued beside the joint.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 160 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. At the two temperature sensors: as it comes, nothing to fit.
4. At the T board at J1: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: sensors, base.

## The shoulder and the upper arm

### tap to J1

Used in step 32. 16 AWG soft, 150 mm.

| Wire | Carries | At the T board at J1 | At J1, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 150 mm each.
2. At the T board at J1: an M3 ring lug on each wire.
3. At J1: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. No [length to spare](rules.md#30-mm-to-spare) at J1 and the T board at J1: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: tap to J1.

### earth, to the upper arm

Used in step 34. 20 AWG soft, 440 mm.

| Wire | Carries | At the earth lug on the shoulder bracket | At the earth lug on the upper arm |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 440 mm.
2. At the earth lug on the shoulder bracket: bare. It is crimped into the earth lug on the shoulder bracket together with that lug's other wires.
3. At the earth lug on the upper arm: bare. It is crimped into the earth lug on the upper arm together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the upper arm.

### J2's CAN reference

Used in step 34. 28 AWG Teflon, 260 mm.

| Wire | Carries | At J2, its first CAN socket | At the earth lug on the shoulder bracket |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 260 mm.
2. At J2: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J2 also takes CAN A, J1 to J2: make them together.
4. At the earth lug on the shoulder bracket: bare. It is crimped into the earth lug on the shoulder bracket together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J2's CAN reference.

### tap to J2

Used in step 39. 16 AWG soft, 130 mm.

| Wire | Carries | At the T board at J2 | At J2, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 130 mm each.
2. At the T board at J2: an M3 ring lug on each wire.
3. At J2: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. No [length to spare](rules.md#30-mm-to-spare) at J2 and the T board at J2: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: tap to J2.

### sensors, shoulder

Used in step 39. The sensors' own wires. The first sensor is the one in the air beside the board, the second the one on the shoulder bracket, beside the joint.

| Carries | At the two temperature sensors | At the T board at J2, its socket "fan, NTC" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |
| fan | fan's plug, shoulder, pin 1 | pin 5 |
| fan's return | fan's plug, shoulder, pin 2 | pin 6 |

1. The first sensor is the one that stays in the air beside the board. The second is glued beside the joint.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 150 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. Cut the 2 wires to fan's plug, shoulder, 190 mm each.
4. At fan's plug, shoulder: a socket contact on each wire, then into the half of the small latching 2-pin plug that takes socket contacts.
5. At the two temperature sensors: as it comes, nothing to fit.
6. At the T board at J2: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: sensors, shoulder.

### trunk, J2 to J3

Used in step 40. 16 AWG soft, 610 mm.

| Wire | Carries | At the T board at J2 | At the T board at J3 |
| --- | --- | --- | --- |
| red | 48 V | + | + in |
| black | zero | - | - |

1. Cut a red and a black wire, 610 mm each.
2. At the T board at J2: an M3 ring lug on each wire.
3. At the T board at J3: an M3 ring lug on each wire.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, J2 to J3.

### CAN C, J2 to J3

Used in step 40. 28 AWG Teflon, 580 mm.

| Wire | Carries | At the T board at J2, its socket "CAN on" | At the T board at J3, its socket "CAN in" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 610 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 580 mm.
3. At the T board at J2: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At the T board at J3: a contact on each wire. Not yet into a 5-pin GH housing, until each one clicks: that comes once the wires are through J2.
5. In that housing a resistor of 220 kΩ as well, a contact on each leg, between pins 4 and 5: by it the board knows that it is the one at J3.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN C, J2 to J3.

### CAN A, J2 to J3

Used in step 40. 28 AWG Teflon, 680 mm.

| Wire | Carries | At J2, its second CAN socket | At J3, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 720 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 680 mm.
3. At J2: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J3: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J2.
5. The housing at J3 also takes J3's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN A, J2 to J3.

### safety line, J2 to J3

Used in step 40. 28 AWG Teflon, 680 mm.

| Wire | Carries | At J2, its second safety socket | At J3, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | pin 1 | pin 1 |
| grey | zero | pin 2 | pin 2 |
| blue | safety line, plus | pin 3 | pin 3 |
| purple | zero | pin 4 | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 680 mm each.
2. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 140 mm for J2's bore.
3. At J2: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. At J3: a contact on each wire. Not yet into a 4-pin GH housing, until each one clicks: that comes once the wires are through J2.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: safety line, J2 to J3.

## The elbow and the forearm

### 48 V, to the converter

Used in step 46. 2 x 16 AWG.

| Wire | Carries | At the forearm board | At the converter board |
| --- | --- | --- | --- |
| red | 48 V | + converter | 48 V + |
| black | converter's minus | - converter | 48 V 0 |

1. Cut a red and a black wire, 140 mm each.
2. At the forearm board: an M3 ring lug on each wire.
3. At the converter board: bare, stripped and tinned: it is soldered on there.
4. No [length to spare](rules.md#30-mm-to-spare) at the converter board and the forearm board: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: 48 V, to the converter.

### 24 V, from the converter

Used in step 46. 4 x 18 AWG and one of 24 AWG.

| Wire | Carries | At the converter board | At the forearm board, its socket "converter 24 V" |
| --- | --- | --- | --- |
| blue | 24 V | 24 V + | pin 1 |
| blue | 24 V | 24 V + | pin 2 |
| white | zero | 24 V 0 | pin 4 |
| white | zero | 24 V 0 | pin 5 |
| blue | converter may run | run | pin 3 |

1. The thin wire, 24 AWG, is the one on 'run'. The other four are 18 AWG.
2. Cut its 5 wires, 280 mm each.
3. At the converter board: bare, stripped and tinned: it is soldered on there.
4. At the forearm board: a contact on each wire, then into a 6-pin power housing of 4.2 mm.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: 24 V, from the converter.

### sensors, forearm

Used in step 46. The sensors' own wires. The first sensor is the one at the bar's elbow end, the second the one at J4's end.

| Carries | At the two temperature sensors | At the forearm board, its socket "fan, heat" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |
| fan | fan's plug, forearm, pin 1 | pin 5 |
| fan's return | fan's plug, forearm, pin 2 | pin 6 |

1. The first sensor is glued at the bar's elbow end, near the plug, the second at J4's end.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 100 mm and the second's to 250 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. Cut the 2 wires to fan's plug, forearm, 310 mm each.
4. At fan's plug, forearm: a socket contact on each wire, then into the half of the small latching 2-pin plug that takes socket contacts.
5. At the two temperature sensors: as it comes, nothing to fit.
6. At the forearm board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: sensors, forearm.

## The wrist

### 48 V, to J5

Used in step 49. 18 AWG soft, 580 mm.

| Wire | Carries | At the forearm board | At J5, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + wrist, 2 lugs | + |
| black | zero | - wrist, 2 lugs | - |

1. Cut a red and a black wire, 580 mm each.
2. At the forearm board: an M3 ring lug on each wire.
3. At J5: not yet its power plug, which does not pass a bore: it is soldered on once the wires are through.
4. Mind: two lugs lie back to back under each of the board's two screws, this pair's and J4's.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: 48 V, to J5.

### 24 V, to the tool

Used in step 49. 18 AWG soft, 830 mm.

| Wire | Carries | At the forearm board, its socket "tool 24 V" | At the contact block |
| --- | --- | --- | --- |
| blue | 24 V | pin 1 | + |
| blue | 24 V | pin 2 | + |
| white | zero | pin 3 | - |
| white | zero | pin 4 | - |

1. Cut a blue and a white wire, 830 mm each, one of each, though the table has two: each forks into two contacts at one of its ends, as said below.
2. At the forearm board: bare for now. Once the wires are through their last bore, each gets a second leg: 40 mm of the same wire, soldered on 40 mm before its end, under a shrink sleeve. Then a contact on each of the ends, and into the housing.
3. At the contact block: bare, stripped and tinned: it is soldered on there.
4. No [length to spare](rules.md#30-mm-to-spare) at the contact block: there is no room for it.
5. Mind: one wire each way: behind the forearm's plug it forks into two contacts, soldered under shrink tube. In the contact block one hole is enough, as the board joins its two pins.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: 24 V, to the tool.

### CAN, to the tool

Used in step 49. 28 AWG Teflon, 850 mm.

| Wire | Carries | At the forearm board, its socket "tool" | At the contact block |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | H |
| green | CAN low | pin 2 | L |
| white | zero | pin 3 | Z |
| grey | tool present | pin 5 | P |

1. Cut a yellow and a green wire, 900 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 850 mm.
3. Cut a white wire, 850 mm. It is not twisted in with the others.
4. Cut a grey wire, 870 mm. It is not twisted in with the others.
5. At the forearm board: a contact on each wire. Not yet into a 5-pin GH housing, until each one clicks: that comes once the wires are through J4 to J6.
6. At the contact block: bare, stripped and tinned: it is soldered on there.
7. No [length to spare](rules.md#30-mm-to-spare) at the contact block: there is no room for it.
8. zero of the tool's CAN: no [length to spare](rules.md#30-mm-to-spare) at the contact block: there is no room for it.
9. tool present: no [length to spare](rules.md#30-mm-to-spare) at the contact block: there is no room for it.
10. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
11. Mark both ends with its name on a small flag of cloth tape: CAN, to the tool.

### earth, to the wrist bracket 1

Used in step 49. 20 AWG soft, 600 mm.

| Wire | Carries | At the earth lug on the forearm | At the earth lug on the wrist bracket 1 |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 600 mm.
2. At the earth lug on the forearm: bare. It is crimped into the earth lug on the forearm together with that lug's other wires.
3. At the earth lug on the wrist bracket 1: bare. It is crimped into the earth lug on the wrist bracket 1 together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the wrist bracket 1.

### wrist camera's USB and 5 V

Used in step 50. 28 AWG Teflon, 910 mm.

| Wire | Carries | At the plug beside the forearm board | At the camera |
| --- | --- | --- | --- |
| white | USB data | pin 2 | pin 2 |
| orange | USB data | pin 3 | pin 3 |
| red | camera's 5 V | pin 1 | pin 1 |
| black | zero | pin 4 | pin 4 |

1. Cut a white and an orange wire, 960 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 910 mm.
3. Cut a red and a black wire, 890 mm each. They are not twisted in with the others.
4. Slide its [Teflon sleeves](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 144 mm for J4's bore, 110 mm for J5's bore, 108 mm for J6's bore.
5. At the plug beside the forearm board: a pin contact on each wire. Not yet into the half of the latching 2 x 2 plug that takes pin contacts: that comes once the wires are through J4 to J6.
6. At the camera: a contact on each wire. Not yet into a 4-pin ZH housing, the camera's own size: that comes once the wires are through J4 to J6, and its camera stands there, in step 94.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: wrist camera's USB and 5 V.

### wrist camera's trigger

Used in step 50. 28 AWG Teflon, 1000 mm.

| Wire | Carries | At the forearm board, its socket "camera" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 1 | F |
| grey | trigger's return | pin 2 | G |

1. Cut a brown and a grey wire, 1050 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 1000 mm.
3. At the forearm board: a contact on each wire. Not yet into a 2-pin GH housing, until each one clicks: that comes once the wires are through J4 to J6.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: wrist camera's trigger.

### CAN B, J4 to J5

Used in step 51. 28 AWG Teflon, 540 mm.

| Wire | Carries | At J4, its second CAN socket | At J5, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 570 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 540 mm.
3. At J4: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J5: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J4.
5. The housing at J5 also takes J5's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN B, J4 to J5.

### safety line, J4 to J5

Used in step 51. 28 AWG Teflon, 520 mm.

| Wire | Carries | At J4, its second safety socket | At J5, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | pin 1 | pin 1 |
| grey | zero | pin 2 | pin 2 |
| blue | safety line, plus | pin 3 | pin 3 |
| purple | zero | pin 4 | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 520 mm each.
2. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 144 mm for J4's bore.
3. At J4: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. At J5: a contact on each wire. Not yet into a 4-pin GH housing, until each one clicks: that comes once the wires are through J4.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: safety line, J4 to J5.

### earth, to the wrist bracket 2

Used in step 53. 20 AWG soft, 400 mm.

| Wire | Carries | At the earth lug on the wrist bracket 1 | At the earth lug on the wrist bracket 2 |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 400 mm.
2. At the earth lug on the wrist bracket 1: bare. It is crimped into the earth lug on the wrist bracket 1 together with that lug's other wires.
3. At the earth lug on the wrist bracket 2: bare. It is crimped into the earth lug on the wrist bracket 2 together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the wrist bracket 2.

### J5's CAN reference

Used in step 53. 28 AWG Teflon, 240 mm.

| Wire | Carries | At J5, its first CAN socket | At the earth lug on the wrist bracket 1 |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 240 mm.
2. At J5: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J5 also takes CAN B, J4 to J5: make them together.
4. At the earth lug on the wrist bracket 1: bare. It is crimped into the earth lug on the wrist bracket 1 together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J5's CAN reference.

### 48 V, J5 to J6

Used in step 56. 18 AWG soft, 350 mm.

| Wire | Carries | At J5, its second power socket | At J6, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 350 mm each.
2. At J5: the power plug, soldered on, a shrink sleeve over each wire's cup.
3. At J6: not yet its power plug, which does not pass a bore: it is soldered on once the wires are through.
4. Never any [length to spare](rules.md#30-mm-to-spare) at J6: this plug fits the gripper motor's socket, which 48 V kill. Only its short wire keeps it away.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: 48 V, J5 to J6.

### CAN B, J5 to J6

Used in step 56. 28 AWG Teflon, 370 mm.

| Wire | Carries | At J5, its second CAN socket | At J6, its first CAN socket |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 390 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 370 mm.
3. At J5: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
4. At J6: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J5.
5. The housing at J6 also takes J6's CAN reference: make them together.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: CAN B, J5 to J6.

### safety line, J5 to J6

Used in step 56. 28 AWG Teflon, 390 mm.

| Wire | Carries | At J5, its second safety socket | At J6, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | pin 1 | pin 1 |
| grey | zero | pin 2 | pin 2 |
| blue | safety line, plus | pin 3 | pin 3 |
| purple | zero | pin 4 | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 390 mm each.
2. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 110 mm for J5's bore.
3. At J5: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. At J6: a contact on each wire. Not yet into a 4-pin GH housing, until each one clicks: that comes once the wires are through J5.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: safety line, J5 to J6.

### earth, to the tool flange

Used in step 59. 20 AWG soft, 310 mm.

| Wire | Carries | At the earth lug on the wrist bracket 2 | At the contact block |
| --- | --- | --- | --- |
| green | earth | earth | E |

1. Cut a green wire, 310 mm.
2. At the earth lug on the wrist bracket 2: bare. It is crimped into the earth lug on the wrist bracket 2 together with that lug's other wires.
3. At the contact block: bare, stripped and tinned: it is soldered on there.
4. No [length to spare](rules.md#30-mm-to-spare) at the contact block: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: earth, to the tool flange.

### J6's CAN reference

Used in step 59. 28 AWG Teflon, 180 mm.

| Wire | Carries | At J6, its first CAN socket | At the earth lug on the wrist bracket 2 |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 180 mm.
2. At J6: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J6 also takes CAN B, J5 to J6: make them together.
4. At the earth lug on the wrist bracket 2: bare. It is crimped into the earth lug on the wrist bracket 2 together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J6's CAN reference.

### lock ring's switch

Used in step 64. Two short wires, 28 AWG Teflon.

| Carries | At the contact block | At lock ring's switch |
| --- | --- | --- |
| lock switch, behind it | SW | C |
| tool present | SW | NO |

1. Any colour will do, and either of the two wires may go into either of the two holes. What is too much is cut off when they are soldered into the contact block.
2. Cut its 2 wires, 90 mm each.
3. At the contact block: bare, stripped and tinned: it is soldered on there.
4. At lock ring's switch: bare, stripped and tinned: it is soldered on there.
5. No [length to spare](rules.md#30-mm-to-spare) at the contact block and lock ring's switch: there is no room for it.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: lock ring's switch.

## The wrist on the forearm, and the forearm's wires

### trunk, J3 to the forearm

Used in step 71. 16 AWG soft, 440 mm.

| Wire | Carries | At the T board at J3 | At the forearm board |
| --- | --- | --- | --- |
| red | 48 V | + | + trunk |
| black | zero | - | - trunk |

1. Cut a red and a black wire, 440 mm each.
2. At the T board at J3: an M3 ring lug on each wire.
3. At the forearm board: an M4 ring lug on each wire, for the larger screws.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: trunk, J3 to the forearm.

### CAN C, J3 to the forearm

Used in step 71. 28 AWG Teflon, 530 mm.

| Wire | Carries | At the T board at J3, its socket "CAN on" | At the forearm board, its socket "CAN C" |
| --- | --- | --- | --- |
| yellow | CAN high | pin 1 | pin 1 |
| green | CAN low | pin 2 | pin 2 |

1. Cut a yellow and a green wire, 560 mm each: 5 % longer than they will be, as twisting takes some.
2. [Twist the two together](rules.md#twisting-a-pair), 6 turns in every 100 mm, then cut the pair to 530 mm.
3. At the T board at J3: a contact on each wire. Not yet into a 3-pin GH housing, until each one clicks: that comes once the wires are through J3.
4. At the forearm board: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: CAN C, J3 to the forearm.

### safety line, J3 to J4

Used in step 71. 28 AWG Teflon, 400 mm.

| Wire | Carries | At J3, its second safety socket | At J4, its first safety socket |
| --- | --- | --- | --- |
| white | safety line, plus | pin 1 | pin 1 |
| grey | zero | pin 2 | pin 2 |
| blue | safety line, plus | pin 3 | pin 3 |
| purple | zero | pin 4 | pin 4 |

1. Cut a white, a grey, a blue and a purple wire, 400 mm each.
2. Slide its [Teflon sleeve](rules.md#sleeves-in-a-bore) over all four wires before the second end gets its contacts: 114 mm for J3's bore.
3. At J3: a contact on each wire. Not yet into a 4-pin GH housing, until each one clicks: that comes once the wires are through J3.
4. At J4: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: safety line, J3 to J4.

### earth, to the forearm

Used in step 71. 20 AWG soft, 690 mm.

| Wire | Carries | At the earth lug on the upper arm | At the earth lug on the forearm |
| --- | --- | --- | --- |
| green | earth | earth | earth |

1. Cut a green wire, 690 mm.
2. At the earth lug on the upper arm: bare. It is crimped into the earth lug on the upper arm together with that lug's other wires.
3. At the earth lug on the forearm: bare. It is crimped into the earth lug on the forearm together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: earth, to the forearm.

### 48 V, to J4

Used in step 72. 18 AWG soft, 80 mm.

| Wire | Carries | At the forearm board | At J4, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + wrist, 2 lugs | + |
| black | zero | - wrist, 2 lugs | - |

1. Cut a red and a black wire, 80 mm each.
2. At the forearm board: an M3 ring lug on each wire.
3. At J4: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. No [length to spare](rules.md#30-mm-to-spare) at J4 and the forearm board: there is no room for it.
5. Mind: two lugs lie back to back under each of the board's two screws, this pair's and J5's.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: 48 V, to J4.

### J4's CAN reference

Used in step 72. 28 AWG Teflon, 210 mm.

| Wire | Carries | At J4, its first CAN socket | At the earth lug on the forearm |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 210 mm.
2. At J4: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J4 also takes CAN B, to J4: make them together.
4. At the earth lug on the forearm: bare. It is crimped into the earth lug on the forearm together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J4's CAN reference.

## The upper arm's wires

### J3's CAN reference

Used in step 80. 28 AWG Teflon, 400 mm.

| Wire | Carries | At J3, its first CAN socket | At the earth lug on the upper arm |
| --- | --- | --- | --- |
| black | CAN reference | pin 3 | earth |

1. Cut a black wire, 400 mm.
2. At J3: a contact on each wire, then into a 3-pin GH housing, until each one clicks.
3. The housing at J3 also takes CAN A, J2 to J3: make them together.
4. At the earth lug on the upper arm: bare. It is crimped into the earth lug on the upper arm together with that lug's other wires.
5. [Measure it](rules.md#measuring-a-cable), from end to end.
6. Mark both ends with its name on a small flag of cloth tape: J3's CAN reference.

### sensors, upper arm

Used in step 80. The sensors' own wires. The first sensor is the one at the bar's shoulder end, the second the one at its elbow end.

| Carries | At the two temperature sensors | At the T board at J3, its socket "fan, NTC" |
| --- | --- | --- |
| temperature sensor | first sensor | pin 1 |
| zero | first sensor | pin 2 |
| temperature sensor | second sensor | pin 3 |
| zero | second sensor | pin 4 |
| fan | fan's plug, upper arm, pin 1 | pin 5 |
| fan's return | fan's plug, upper arm, pin 2 | pin 6 |

1. The first sensor is glued at the bar's shoulder end, the second at the elbow's end, near the board.
2. The two sensors come with wires of their own, 0.3 m. Cut the first one's two wires to 180 mm and the second's to 100 mm, and mark the first with a strip of tape. The one with 100 mm gets no longer ones: so its plug reaches no other board's socket.
3. Cut the 2 wires to fan's plug, upper arm, 190 mm each.
4. At fan's plug, upper arm: a socket contact on each wire, then into the half of the small latching 2-pin plug that takes socket contacts.
5. At the two temperature sensors: as it comes, nothing to fit.
6. At the T board at J3: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
7. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
8. Mark both ends with its name on a small flag of cloth tape: sensors, upper arm.

### tap to J3

Used in step 81. 16 AWG soft, 250 mm.

| Wire | Carries | At the T board at J3 | At J3, its first power socket |
| --- | --- | --- | --- |
| red | 48 V | + | + |
| black | zero | - | - |

1. Cut a red and a black wire, 250 mm each.
2. At the T board at J3: an M3 ring lug on each wire.
3. At J3: the power plug, soldered on, a shrink sleeve over each wire's cup.
4. No [length to spare](rules.md#30-mm-to-spare) at J3: there is no room for it.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: tap to J3.

## The cameras

### base camera's USB, open side

Used in step 95. The camera's own cable.

Nothing to make: it is bought as it is.

### base camera's USB, upper arm's side

Used in step 95. The camera's own cable.

Nothing to make: it is bought as it is.

### base camera's trigger, open side

Used in step 95. 2 x 28 AWG Teflon.

| Wire | Carries | At the control board, its socket "triggers" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 1 | F |
| grey | zero | pin 2 | G |

1. Cut a brown and a grey wire, 730 mm each.
2. At the control board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
3. The housing at the control board also takes base camera's trigger, upper arm's side and mast's camera's trigger: make them together.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
6. Mark both ends with its name on a small flag of cloth tape: base camera's trigger, open side.

### base camera's trigger, upper arm's side

Used in step 95. 2 x 28 AWG Teflon.

| Wire | Carries | At the control board, its socket "triggers" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 3 | F |
| grey | zero | pin 4 | G |

1. Cut a brown and a grey wire, 440 mm each.
2. At the control board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
3. The housing at the control board also takes base camera's trigger, open side and mast's camera's trigger: make them together.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. Mind: pin 4 takes the mast's zero as well: pin 5 has to stay empty.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: base camera's trigger, upper arm's side.

### mast's camera's trigger

Used in step 95. 2 x 28 AWG Teflon.

| Wire | Carries | At the control board, its socket "triggers" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 6 | F |
| grey | zero | pin 4 | G |

1. The camera's end stays bare: it is soldered on once the mast stands.
2. It is made together with the trigger of the base camera on the upper arm's side: its grey wire goes into the same contact as that one's, on pin 4.
3. Cut a brown and a grey wire, 2540 mm each.
4. At the control board: a contact on each wire, then into a 6-pin GH housing, until each one clicks.
5. The housing at the control board also takes base camera's trigger, open side and base camera's trigger, upper arm's side: make them together.
6. At the camera: bare, stripped and tinned: it is soldered on there.
7. Mind: pin 4 takes the mast's zero as well: pin 5 has to stay empty.
8. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
9. Mark both ends with its name on a small flag of cloth tape: mast's camera's trigger.

### shoulder camera's trigger, open side

Used in step 96. 2 x 28 AWG Teflon.

| Wire | Carries | At the T board at J2, its socket "camera" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 1 | F |
| grey | trigger's return | pin 2 | G |

1. Cut a brown and a grey wire, 570 mm each.
2. At the T board at J2: a contact on each wire, then into a 2-pin GH housing, until each one clicks.
3. The housing at the T board at J2 also takes shoulder camera's trigger, upper arm's side: make them together.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. Mind: one plug for both shoulder cameras: two wires in each of its contacts.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: shoulder camera's trigger, open side.

### shoulder camera's trigger, upper arm's side

Used in step 96. 2 x 28 AWG Teflon.

| Wire | Carries | At the T board at J2, its socket "camera" | At the camera |
| --- | --- | --- | --- |
| brown | trigger | pin 1 | F |
| grey | trigger's return | pin 2 | G |

1. Cut a brown and a grey wire, 690 mm each.
2. At the T board at J2: a contact on each wire, then into a 2-pin GH housing, until each one clicks.
3. The housing at the T board at J2 also takes shoulder camera's trigger, open side: make them together.
4. At the camera: bare, stripped and tinned: it is soldered on there.
5. Mind: one plug for both shoulder cameras: two wires in each of its contacts.
6. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
7. Mark both ends with its name on a small flag of cloth tape: shoulder camera's trigger, upper arm's side.

## The skin

### lights, base, to the first

Used in step 99. Ready-made, JST SH at both ends.

1. The one of 25 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, base, 1 to 2

Used in step 99. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, base, 2 to 3

Used in step 99. Ready-made, JST SH at both ends.

1. The one of 25 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, base, 3 to 4

Used in step 99. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, shoulder, to the first

Used in step 101. Ready-made, JST SH at both ends.

1. The one of 16 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, shoulder, 1 to 2

Used in step 101. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, shoulder, 2 to 3

Used in step 101. Ready-made, JST SH at both ends.

1. The one of 16 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, shoulder, 3 to 4

Used in step 101. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### fan, shoulder

Used in step 101. The fan's own wires.

| Carries | At the fan, shoulder | At fan's plug, shoulder |
| --- | --- | --- |
| fan | red | pin 1 |
| fan's return | black | pin 2 |

1. Cut its 2 wires, 90 mm each.
2. At the fan, shoulder: as it comes, nothing to fit.
3. At fan's plug, shoulder: a pin contact on each wire, then into the half of the small latching 2-pin plug that takes pin contacts.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: fan, shoulder.

### lights, upper arm, to the first

Used in step 103. Ready-made, JST SH at both ends.

1. The one of 16 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, upper arm, 1 to 2

Used in step 103. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, upper arm, 2 to 3

Used in step 103. Ready-made, JST SH at both ends.

1. The one of 16 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, upper arm, 3 to 4

Used in step 103. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### fan, upper arm

Used in step 103. The fan's own wires.

| Carries | At the fan, upper arm | At fan's plug, upper arm |
| --- | --- | --- |
| fan | red | pin 1 |
| fan's return | black | pin 2 |

1. Cut its 2 wires, 80 mm each.
2. At the fan, upper arm: as it comes, nothing to fit.
3. At fan's plug, upper arm: a pin contact on each wire, then into the half of the small latching 2-pin plug that takes pin contacts.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: fan, upper arm.

### lights, forearm, to the first

Used in step 105. Ready-made, JST SH at both ends.

1. The one of 25 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, forearm, 1 to 2

Used in step 105. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, forearm, 2 to 3

Used in step 105. Ready-made, JST SH at both ends.

1. The one of 16 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### lights, forearm, 3 to 4

Used in step 105. Ready-made, JST SH at both ends.

1. The one of 10 cm. What is too long is folded in at a tie.
2. The meter, before it goes in: pin 1 to pin 1, and so on to 4. They are sold crossed over too, and the colours of their wires tell nothing.

### fan, forearm

Used in step 105. The fan's own wires.

| Carries | At the fan, forearm | At fan's plug, forearm |
| --- | --- | --- |
| fan | red | pin 1 |
| fan's return | black | pin 2 |

1. Cut its 2 wires, 90 mm each.
2. At the fan, forearm: as it comes, nothing to fit.
3. At fan's plug, forearm: a pin contact on each wire, then into the half of the small latching 2-pin plug that takes pin contacts.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: fan, forearm.

## The gripper

### gripper motor's cable

Used in step 118. The motor's own: 2 x 18 AWG and 2 thin ones.

| Carries | At the gripper's pad board | At gripper's motor |
| --- | --- | --- |
| 24 V | + | + |
| zero | - | - |
| CAN high | H | pin 3 |
| CAN low | L | pin 4 |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
3. At gripper's motor: its own plug stays on.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: gripper motor's cable.

### gripper board's cable

Used in step 118. 4 x 28 AWG Teflon.

| Carries | At the gripper's pad board | At the gripper's board, its socket "+ - H L" |
| --- | --- | --- |
| 24 V | +.2A | pin 1 |
| zero | - | pin 2 |
| CAN high | H | pin 3 |
| CAN low | L | pin 4 |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
3. At the gripper's board: a contact on each wire, then into a 4-pin GH housing, until each one clicks.
4. [Measure it](rules.md#measuring-a-cable), wire by wire, as the table says, and each wire against its neighbours, which has to stay open.
5. Mark both ends with its name on a small flag of cloth tape: gripper board's cable.

### gripper's earth

Used in step 118. 20 AWG.

| Wire | Carries | At the gripper's pad board | At the gripper, earth lug |
| --- | --- | --- | --- |
| green | earth | E | earth |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the gripper's pad board: bare, stripped and tinned: it is soldered on there.
3. At the gripper, earth lug: bare. It is crimped into the gripper, earth lug together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: gripper's earth.

## Tools, their holders and the mast

### mast's camera's USB

Used in step 124. The camera's own cable, ordered with 3 m of it; the camera comes with 1.

Nothing to make: it is bought as it is.

### touch probe's earth

Used in step 126. 20 AWG.

| Wire | Carries | At the touch probe's pad board | At the touch probe, earth lug |
| --- | --- | --- | --- |
| green | earth | E | earth |

1. Cut its wires once both the things it joins are in their place: laid along their way, and 20 mm more.
2. At the touch probe's pad board: bare, stripped and tinned: it is soldered on there.
3. At the touch probe, earth lug: bare. It is crimped into the touch probe, earth lug together with that lug's other wires.
4. [Measure it](rules.md#measuring-a-cable), from end to end.
5. Mark both ends with its name on a small flag of cloth tape: touch probe's earth.

### touch probe's contact

Used in step 127. The probe's own cable, two cores, cut to 0.15 m.

| Carries | At the touch probe's pad board, its socket "B" | At the touch probe |
| --- | --- | --- |
| zero | B | zero |
| touch probe's contact | B | touch probe's contact |

1. Either of the two wires may go to either half of the bridge 'B'.
2. At the touch probe's pad board: bare, stripped and tinned: it is soldered on there.
3. At the touch probe: as it comes, nothing to fit.
4. The meter: between its two wires it beeps, and stops as soon as the stylus is pushed to any side.
5. Mark both ends with its name on a small flag of cloth tape: touch probe's contact.

## The wrist's wires, a second time

These go through J4, J5 or J6. They bend there with every move and are the first to break, if only after years. Once the wrist has run on the arm and none of them has pulled, each is made once more, to the length that the first one really needed: as far as that was finished before it went in, with its sleeves on and its ends marked. All in one bag, for [the repair](mending-the-wrist.md).

| Cable | Length to cut, by the drawing |
| --- | --- |
| 48 V, to J5 | 580 mm |
| 24 V, to the tool | 830 mm |
| CAN, to the tool | 850 mm |
| zero of the tool's CAN | 850 mm |
| tool present | 870 mm |
| earth, to the wrist bracket 1 | 600 mm |
| wrist camera's USB | 910 mm |
| wrist camera's 5 V | 890 mm |
| wrist camera's trigger | 1000 mm |
| CAN B, J4 to J5 | 540 mm |
| safety line, J4 to J5 | 520 mm |
| earth, to the wrist bracket 2 | 400 mm |
| 48 V, J5 to J6 | 350 mm |
| CAN B, J5 to J6 | 370 mm |
| safety line, J5 to J6 | 390 mm |
| earth, to the tool flange | 310 mm |

## Plugs without a cable

### Plug that ends a CAN line

1. Two are made: for J6 and for J3.
2. The resistor of 120 Ω and the fuse of 0.125 A are soldered one behind the other, end to end, so that what flows through one flows through the other.
3. A piece of wire, 28 AWG, 40 mm, onto each free end; one shrink sleeve over all of it.
4. A contact on each wire, then into a 3-pin GH housing: pins 1 and 2, whichever way round. Pin 3 stays empty.
5. The meter from pin 1 to pin 2 shows 120 Ω.

### Test plug for a joint

1. Two are made, for the first tests with a real joint.
2. Four pieces of 28 AWG wire, 100 mm each: a contact on one end of each, the other end bared for 5 mm.
3. Into a 4-pin GH housing, and the bare ends marked 1 to 4 by their pins.
4. The bare ends are taped apart whenever the plug sits in a joint.
