# OpenMechArm assembly manual

<!-- written by CAD/manual.py from arm/order.toml: change it there. Its pictures are of the model 88564bfade779bb600d12b2c5ab74ec8 -->

![The base with its joint](25-the-top-plate-onto-the.png)

**A sample: the base up to its joint, and one cable.** In the pictures, blue is what a step adds, drawn apart along the way it goes in.

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp below the base joint | 1 | Printed standing on its foot, with support from the bed under the ears and the lip. Two cable ties hold the bare wires against its column |
| Wire clamp for the arm's wires behind the base | 1 | Printed as it stands, no support. Two cable ties round the arm's wires and the power box's signals on top of them |
| Wire clamp for the control board's thin cables | 1 | Printed as it stands, no support. Two cable ties |
| Board spacer, 4 mm high | 2 | Its chamfer goes to the metal |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Base plate, 300 x 300 x 12 | 1 | CNC, 6061-T651, as machined |
| Base post, Ø34 x 98.3 | 4 | turned, 6061 |
| Touch probe's holder, post, Ø20 x 84, M8 in both ends | 2 | turned, 6061 |
| Steel strip 200 x 40 x 10, two M8 threads right through, 140 apart | 2 | steel, as cut and tapped |
| T board, three alike | 1 | own board |
| Base top plate, 124 x 124 x 15 | 1 | CNC, 6061-T651, as machined |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 6 |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 9 |
| M8 x 25 socket head cap screw, class 12.9 | 11 |
| M8 x 50 socket head cap screw, class 12.9 | 8 |
| Plug housing GH 1.25, 3 pins | 2 |
| Crimp contact for GH 1.25 | 5 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 5 |
| Ring lug M3 for wires of 0.25 to 1.65 mm² (22 to 16 AWG), with a sleeve, 5.5 mm wide, 6 at most | 7 |
| Plug housing GH 1.25, 4 pins | 2 |

## Tools

- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for JST GH contacts, 26 to 30 AWG
- Calliper 150 mm, reads 0.01 mm
- Bench vice with jaws 100 mm wide, and soft jaws
- Cordless drill, a 9 mm bit for wood and 100 mm deep, a step drill 4 to 32 mm for sheet steel
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Paint marker, fine tip, white or yellow
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Safety glasses
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Isopropanol, 250 ml or more, and lint-free cloth

## Cables

### CAN A, to J1

From the control board to J1, 28 AWG Teflon.

![CAN A, to J1, pin by pin](cable-can-a-to-j1.png)

1. Cut a yellow and a green wire, 410 mm each: 5 % longer than the finished 390 mm, as twisting takes some and the ends are cut off.
2. Twist the two together: 6 turns in every 100 mm.
3. Now cut the pair to 390 mm.
4. Cut a black wire, 280 mm: J1's CAN reference. It is not twisted in, and shares only the plug at J1. It is left out if the bench test finds the joint's housing joined to the power's minus.
5. Crimp a contact on each end: two at the control board's end, three at J1's. The black wire's other end stays bare: it goes into the earth lug later, together with the two earth wires.
6. Push the contacts into a 3-pin housing at either end, until each one clicks. Held with the wires towards you and the latch up, pin 1 is on the left. No more is untwisted than the contacts need. A light pull at every wire.
7. Measure it, both plugs out: pin 1 to pin 1 and pin 2 to pin 2 joined, pin 3 at J1 joined to the black wire's bare end. Yellow to green open, and each of them to black. The meter's tips only touch the contacts' front edge, lightly: pushed in, they would spread them. The meter shows whether the right pins are joined, not whether a contact is pressed well: that only the pull tells.
8. Mark both ends, on a small flag of cloth tape round the wire right behind the plug: CAN A, J1. The bench lead and the cable from J1 to J2 have the same plugs.

Mind: [Twisting a pair](#twisting-a-pair), [Crimping a GH contact](#crimping-a-gh-contact).

## The base

### Step 8

The base plate lies turned over on the bench: the side with the six holes sunk for screw heads is up. Four posts below it, an M8 x 25 from above through each of the four holes round the middle.

Once the plate is on the bench no key gets to these heads.

**Bag 8**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 8](08-the-base-plate-lies-turned.png)

*Seen from below: the part lies turned over.*

### Step 9

In the same way the two thinner posts for the touch probe's holder, at one corner.

These heads too are out of reach once the plate is on the bench.

**Bag 9**

- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 9](09-in-the-same-way-the.png)

*Seen from below: the part lies turned over.*

### Step 10

The base plate stands the right way up on the bench, as the template for eight Ø9 holes: drill them through the bench top. A steel strip under each side of the plate, eight M8 x 50 from above into the strips.

After the first weeks, as the wood shrinks: one screw at a time out, thread glue on it, back in, as tight as before.

**Bag 10**

- 8x M8 x 50: 12 N·m, no thread glue.

![Step 10](10-the-base-plate-stands-the.png)

*Seen from the front and the right.*

### Step 11

The printed clamp for the wires below the base joint. First an open cable tie down through one slot in its ear, under the ear and up through the other, its ends laid outwards: it waits for J1's power plug. Then the clamp's foot into the hole in the plate's middle, two M3 x 10 through its ears.

Once the ear is screwed down no tie goes under it any more.

**Bag 11**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 11](11-the-printed-clamp-for-the.png)

*Seen from the right.*

### Step 12

Two small printed clamps, one on each side of the control board's place, each with two M3 x 10 from above. The one away from the touch probe's posts is for the thin cables at that board's plugs, which will lie over its screws: so it goes on now. The other is for the power box's wires.

**Bag 12**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 12](12-two-small-printed-clamps-one.png)

*Seen from the rear and the right.*

### Step 13

With our own boards: the T board on its two printed spacers, 4 mm high, their chamfered end on the metal, an M3 x 10 through each. Its parts are up, its plugs forwards between the two front posts, its lugs to the wires in the middle. Without our boards the T goes in the same place.

**Bag 13**

- 6x M3 x 6: ring lugs onto the terminals of the T boards and the forearm board, 0.45 N·m, thread glue on its end.
- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on a plastic spacer, which gives, and which thread glue cracks.

![Step 13](13-with-our-own-boards-the.png)

*Seen from the front.*

### Step 14

The earth lug, its three wires in it, onto the bare metal of the plate, an M3 x 10. It goes on before the other wires, as they will lie over it.

**Bag 14**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](#an-earth-lug).

![Step 14](14-the-earth-lug-its-three.png)

*Seen from the rear and the right.*

### Step 15

Draw the bench wires in, along the side of the touch probe's posts, past the control board's place, and with them three times four thin wires, for the wrist camera and the shoulder's two, each four with their half of a latching plug on the end that stays behind the base.

Each four is marked at both ends with its camera: the shoulder's two are not alike, the one for the upper arm's side is longer. They go in even if no camera is planned, as later the arm would have to come apart for them.

Mind: [Measuring a cable](#measuring-a-cable).

![Step 15](15-draw-the-bench-wires-in.png)

*Seen from the rear.*

### Step 16

What ends at this joint leaves the others here: the trunk at the T; with our own boards CAN C too; CAN A and the safety line with their plugs for the joint's first sockets, which wait beside until it is there.

Mind: [The T board's lugs](#the-t-boards-lugs).

![Step 16](16-what-ends-at-this-joint.png)

*Seen from the front.*

### Step 17

What goes up through the joint is laid from above into the groove of the clamp in the hole, all from its rear side: it dips through the hole and stands up at the column. That is what comes from the bench and does not end here, CAN B and the cameras' three fours, and the pieces for the next stretch, to the shoulder: the trunk and CAN C from the T, the earth from the lug, CAN A and the safety line, their plugs for the joint's second sockets already on and waiting beside as well. Two ties round wires and column, and the pull test.

Later the base joint hangs over all this.

Mind: [Gripping the wires](#gripping-the-wires), [The pull test](#the-pull-test).

![Step 17](17-what-goes-up-through-the.png)

*Seen from the rear.*

### Step 18

The power box's wires into the groove of their clamp: trunk, earth and safety line. They lie over the earth lug, so pull at the lug once more before. With our own boards on top of them, round the same corner, the cable with the power box's signals; its plug hangs free until the board is on. Two ties round all of it, as hard as in the holds beside the joints: each goes down through the slot beside the wires, and a slope below turns its tip out on the control board's side. Pull at the wires from outside: none may move, as this clamp keeps every pull at the bench's cables away from the arm.

All this before the control board is on. Afterwards its edge stands 2 mm beside the clamp, and a new tie's tip has to be fetched up through that gap with a hook of thin wire. The cameras' three fours do not go through this clamp: they turn off before it, to the base plate's rear corner on this side, and hang there until their plugs are joined.

![Step 18](18-the-power-box-s-wires.png)

*Seen from the rear.*

*Steps 19 to 22 are not in this sample: the control board, the Jetson and the cameras' plugs. The pictures after them show them in place.*

## The base joint in the top plate

### Step 23

The base turn's stop screw, M8 x 25, into the bare top plate from below. The plate lies turned over: the side with the round pocket is up.

Its end stands 10 mm out on top, and the shoulder bracket's foot turns 1 mm over it: measure it, and if it stands more than 10.3 mm out take a shorter screw from the pack. Once the joint hangs there no key reaches its head.

**Bag 23**

- 1x M8 x 25: 12 N·m, thread glue on its end.

![Step 23](23-the-base-turn-s-stop.png)

*Seen from below: the part lies turned over.*

### Step 24

The base joint into the top plate from below, its sockets on the side away from the stop screw, twelve M3 x 10 from above.

With our own boards: a temperature sensor glued to the plate's underside beside the joint, its wire left hanging for the T board below.

**Bag 24**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](#faces-at-a-joint), [Screws into a joint](#screws-into-a-joint).

![Step 24](24-the-base-joint-into-the.png)

*Seen from the front and the right.*

### Step 25

The top plate onto the posts, its stop screw to the front, four M8 x 25.

The plate fits four ways and only this one is right.

**Bag 25**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 25](25-the-top-plate-onto-the.png)

*Seen from the front and the right.*

## Rules

### Twisting a pair

A twisted pair, for CAN, the cameras' USB and the wrist camera's trigger: 6 turns in every 100 mm, 5 to 7 at any place, the same all along; snug here and loose there costs a camera part of its signal. Only the two wires of the pair, both cut 5 % longer than `python arm/wiring.py list` says. One end of both between the vice's soft jaws, the other in the chuck of the cordless drill, pulled just straight, and the drill turned slowly. Thin Teflon springs back: a short piece first shows how many turns more it takes. Then let go, and count along a ruler at both ends and in the middle. The two wires touch all along, with no loop, above all where they bend. Only now it is cut to its length, as twisting makes it about 1 % shorter. At a plug no more is untwisted than its contacts need.

### Crimping a GH contact

Strip 1.5 mm. The front wings close round the bare strands and carry the pull: pressed, they stand 0.50 to 0.54 mm high. The rear wings are pressed separately, and tighter than usual, as our wire is 0.05 mm thinner than the contact asks for: until they touch the insulation all round without cutting it. A good one has every strand inside the front wings, none cut off, and the insulation ends between the two pairs. A bad one is cut off and made anew, never pressed a second time: the wire is long enough for that. If a contact does not click into its housing, turn it over; do not force it, as it has a small tongue on one side only. The first three contacts go on scrap wire, and each has to hold 1 kg hanging from it, before one goes on a cable.

### An earth lug

An earth lug takes three wires in its sleeve: the earth wire that comes, the one that goes on, and a thin one from pin 3 of the CAN plug of the joint that is screwed to this link, J1's on the base plate. The thin ones are left out if the bench test finds a joint's housing joined to the power's minus.

### Measuring a cable

Every cable made here is measured once both its ends are on, before they go in: the meter from each pin, lug or bare end to the one it belongs to. `python arm/cables.py list` names them all, pin by pin. If one end had to go in first, as before a bore, it comes out again for that. A swapped pair shows nowhere else before the power is on.

### The T board's lugs

With our own boards, on each T board: no washer under its two screws, as one would come too near the camera's plug. Six ring lugs, each under an M3 x 6 with thread glue, never a longer one: its end already stands 0.7 mm out below the board, at 48 V. The plus that comes in goes to the terminal marked in; the other two plus are alike, and so are the three minus. No two of its plugs have the same number of pins.

### Gripping the wires

Beside a joint's bore each wire is gripped, the thin ones too: one that turns on past its hold bends where it turns, and breaks long before its time. So the wires lie bare in the round groove of a printed hold, its ends rubbed smooth before, and two cable ties pull them into it; on wrist bracket 1, where there is no depth for that, they lie in a row on a tongue, under three ties. Each tie is pulled as hard as if 3 to 5 kg hung on its end; its head lies beside the wires, not on them, and what is left over is cut off flush. J2's two holds are a clamp and a fork. An arch over flat wires holds nothing, it only guides. All that goes through a bore goes through the hold behind it, from the hold's far side: also a wire that comes from the joint's own second plug, from a T or from an earth lug. It runs back beside the hold, round, and in with the others; straight from the plug into the bore nothing would hold it. `python arm/wiring.py list` counts its length that way.

### The pull test

At each hold on either side of a joint's bore, as soon as it is closed: every wire is pulled and turned gently by hand, one after the other. None may move in it. If one does, the ties are cut, or the hold is opened again, a turn of cloth tape goes round the wires there, and it is closed anew; on wrist bracket 1 only new ties, no tape, as J5 passes close over them. Teflon slowly gives way where it is pressed: after the first weeks the same test once more behind the elbow, behind J5, and on wrist bracket 1, where fingers and small pliers get to the ties with J5 turned 45°. There the test counts most: if a wire moves, a new tie goes on at once, with the wrist closed, pushed through under the tongue.

### Faces at a joint

Where one of our parts meets a joint, on its ring or on its output, both faces are wiped with alcohol right before they meet, every time: clean and dry, with no oil, no grease and no thread glue between them. At a hard stop friction alone keeps the joint in its seat, and with it its zero.

### Screws into a joint

Every screw that goes into a joint: class 12.9, medium thread glue on its end only, no more than stays in the thread, tightened crosswise in three rounds to 30 %, 60 % and all of its torque, 2 N·m for M3 (the joint maker's manual, 3.3). After the last round each head gets a dot of paint, and the dots are counted: every hole has its screw, as with one missing little is left in hand at a stop.
