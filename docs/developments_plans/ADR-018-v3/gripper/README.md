# The gripper, read as the one who prints it and puts it together

- **Asked:** Can the gripper's three printed parts be printed and put together as they are drawn, also with the errors of printing and of the bought parts, and how much has to come off to change what wears?
- **Came out:** Yes, since body and jaw were mended once, in small things: the rails' screws could miss their holes, the finger could rub on the other jaw, and a new cable tie did not find its way. The pinion stayed as it was. A spring is changed with one screw, a jaw with five.
- **When:** 2027-01-02
- **Subject:** Tools and their lock

Read from the drawn parts with their new springs, and from the makers' sheets, on 2027-01-01; the mended parts were measured again a day later, and nothing is left to mend. Nothing is printed or bought yet.

| Part | Verdict | Why |
|---|---|---|
| **Body** | **mended** | Two holes for the rails' screws came out too near to each other, and the holes for cable ties could not be used again |
| **Jaw** | **mended** | Its finger passed too closely over the other jaw |
| **Pinion** | **keep** | Prints flat, without support. Its teeth are as strong as the racks' |

Each of the three stays as it lies on the printer's bed, and the jaw stays one piece, by [what counts for printed parts](../../../making-sheets/README.md#printed).

## What was mended in the drawings

![The body from above and the closed gripper, the places marked in red](places.png)

| | Part | What was wrong | What it would have caused | Now |
|---|---|---|---|---|
| 1 | Body | The threaded inserts for a rail's two screws were 80.0 mm apart. ABS shrinks by about 0.5 % as it cools, which is 0.4 mm here, and our printer's settings do not make up for it. The rail's holes forgive 0.5 in all | At about one rail in four the second screw does not find its insert | Drawn 80.4 apart. Both screws find their holes on 99 rails of 100, whether the print shrinks by 0.3 % or by 0.7 |
| 2 | Body | The holes for the inserts and for the two stops had no bevel where they start on the bed | Plastic that the hot insert pushes up, and the first layer's burr, stand out of the face on which the rails lie | A bevel of 0.5 at all six |
| 3 | Jaw | The finger passed 0.4 mm over the other jaw's plate. At 50 N it bends down by 0.2, and each print is off by 0.1 or so | About one finger in seven rubs when it grips hard, and part of the force is lost unseen | 0.8 mm of air: none rubs |
| 4 | Body | Behind each hole for a cable tie are 2 mm to the motor. A tie pushed up from the tongue's end ran straight past the hole | The first ties can go in before the motor is there, and the steps now say so. But one is cut each time a board comes off, and the new one has to be fished out | The hole is 4 high, and on its far side a slope of 45° leads the tie's end outwards. It prints without support |
| 5 | Both | 45 sharp upright edges on the body, most on its tongues, and 22 on the jaw | Corners bulge, and a hand pulls the jaws open there | Rounded by 0.8. The sharp ones that are left lie under the two boards or inside |

**The jaw also gets a brim,** 5 mm wide, as the parts list says. It stands on its lug alone, 2.5 cm², where it used to lie on 15, and the rest rests on support: 13 cm² of rack and plate, 13 mm up, and the finger's 3 cm², 29 mm up.

## With the errors put in

What the makers allow, each screw anywhere in its hole, and a print off by 0.1 to 0.2 mm.

| What | As drawn | With the errors | |
|---|---|---|---|
| **The gear's play** | 0.25 mm along the rack | A rack stands up to 0.56 mm nearer or further, in 19 of 20 cases. Left as it comes, one rack in nine binds | **keep**, set once with a strip of paper while the rails' screws are loose. The steps say how |
| **The rails' screws in the body** | 80.4 mm apart | see 1 above | keep |
| **The finger over the other jaw** | 0.8 mm | see 3 above | keep |
| **Between the two carriages** | 1.0 mm | 0.5 in 19 of 20 grippers, 0.1 at worst | keep |
| **The rack between body and post** | 0.8 mm on either side | 0.3 | keep |
| **Pinion under the body's roof** | 0.4 mm | 0.2 | keep |
| **Screws in the carriage**, [thread 3 deep](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) | 2.6 mm in | 2.5 to 2.7 | keep. If a jaw still moves under tight screws, they stand on the bottom |
| **Screws in the motor's front and output**, 5 deep | 4.6 mm in | 4.5 to 4.7 | keep, the same |
| **The spring on the powder cup's handle** | 11.5 N | 9.7 at the least; 8.5 are needed | keep |
| **The spring fully open** | 26 mm long | 25.5 when the carriage meets its stop; 25.1 is allowed | keep |
| **The rod in the jaw's lug** | 0.7 mm all round | Every fourth rod touches, lightly: it gives way, and by a rough sum that costs well under 1 N | keep |

**Where the print's layers are pulled apart,** 5 MPa allowed:

- the rack's teeth, 3.6 at 50 N, by mechanical's sum
- a spring's post, 2.1 from the spring, 4.4 if a hand pushes on it with 30 N more
- a board's tongue, 3.1 if a hand pulls its end with 30 N

The pinion's teeth bend along the layers, where 10 are allowed: 8 at 50 N. So at the motor's limit neither gear is the weaker one.

## The order of assembly

The steps are written in [`order.toml`](../../../../arm/order.toml). What is new in them:

1. **A cable tie into each of the body's two holds first,** while the motor is not there yet.
2. **The body's four screws are tightened again the next day,** before the rails hide them.
3. **The rails stay loose** until the jaws are on.
4. **Each jaw goes on from the front,** its carriage 1 mm past the rail's end. Its balls come free only 5 mm out.
5. **The gear's play is set with a strip of printer paper,** then the rails' screws are tightened: a key gets to one with the jaws closed, to the other with them 40 mm apart.
6. **The springs with the jaws closed:** pressed in by 12 mm with 6 N, then the rod from behind and its screw. The rod is round and would turn along, so a key's end holds it against the post until the screw has caught.

Every screw is reached with a straight key.

## What has to come off

| To change | Off comes | Screws |
|---|---|---|
| **A spring** | its rod | 1 |
| **A jaw,** or the rubber on it | its spring, then the jaw; the other one stays on | 5 |
| **Either board** | its plug or wires, and the tie at its hold | 2 |
| **A rail with its carriage** | its jaw; then the gear's play is set again | 7 |
| **The pinion** | both jaws, both rails and the body | 24 |

The pinion is the only part that wears and lies deep, as it has its place between the motor and the rails.

## Its screws

Four M3 x 6, 28 M3 x 10, two M3 x 20 and four threaded inserts: nothing that the arm does not use already, no nut and no washer.

The four M3 x 6 hold the motor on the metal plate and get thread glue. All others hold plastic and get none, so only being tight keeps them from turning:

- **20 can be seen or reached,** and tightened again.
- **The body's four** lie under the rails. That is why they are tightened again the next day.
- **The pinion's six** lie under the body, which is so close over them that they come out by 1.6 mm at the most and still have 3 in the thread.

## Only refines

- Two of the jaw's four screws have only 0.75 mm of plastic beside them, one line, towards the other jaw. More would take the air between the two.
- Three levels lie between two layers, by 0.06 mm at the most: one in the jaw's lug, two at the holes for the ties.
- Between the pinion's screw heads and the gaps of its teeth is one line of plastic, 0.6 mm. The teeth do not need it.
