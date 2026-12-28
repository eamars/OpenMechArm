# The base

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 5ed1d3fcf7b99dd50c4eb1117674a375 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp below the base joint | 1 | Printed standing on its foot, with support from the bed under the ears and the lip. Two cable ties hold the bare wires against its column |
| Wire clamp for the arm's wires behind the base | 1 | Printed as it stands, no support. Two cable ties round the arm's wires and the power box's signals on top of them |
| Wire clamp for the control board's thin cables | 1 | Printed as it stands, no support. Two cable ties |
| Board spacer, 4 mm high | 2 | Its chamfer goes to the metal |
| Board spacer, 10 mm high | 4 | Its chamfer goes to the metal |
| Tray for the Jetson with its hub and the UPS's isolator | 1 | Printed lying, with support from the bed under the tongue. No metal of the computer may touch the arm's: the kit stands on plastic, on its own stand. Cable ties hold hub and isolator, the hub up to 110 x 45 x 20 mm |
| Plate for the cameras' three plug pairs | 1 | Printed lying, no support. Six cable ties go through its slots before it is screwed on. Room for pairs up to 30 x 11 x 9 mm |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Base plate, 300 x 300 x 12 | 1 | CNC, 6061-T651, as machined |
| Base post, Ø34 x 101.3, one end flat on two sides, 22 across | 4 | turned, 6061 |
| Base top plate, 124 x 124 x 15 | 1 | CNC, 6061-T651, as machined |
| Post, Ø20 x 84, M8 in both ends, two flats 17 across | 2 | turned, 6061 |
| Steel strip 200 x 40 x 10, two M8 threads right through, 140 apart | 2 | steel, as cut and tapped |
| T board, three alike | 1 | own board |
| Control board: streams to the joints, stops the arm, keeps the clock. Three isolated CAN lines | 1 | own board |
| NVIDIA Jetson Orin Nano Super, developer kit with its supply | 1 | bought |
| USB hub, 5 Gbit/s, with a USB-C plug, four sockets or more and an input for 5 V of its own | 1 | bought |
| USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it | 1 | bought |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |
| Polyurethane ring Ø30 x 7.5, hole Ø8, 95 Shore A | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 6 socket head cap screw | 6 |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 13 |
| M3 x 20 socket head cap screw | 4 |
| M8 x 25 socket head cap screw, class 12.9 | 11 |
| M8 x 50 socket head cap screw, class 12.9 | 4 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 20 |
| Woven sleeve of polyester (PET), sold as 8 mm, opens and closes round the wires | 1.5 m |
| NVMe drive M.2 2280, 2 TB | 1 |
| Branch in the Jetson's supply cable: socket and plug 5.5 x 2.5 mm, as on the Jetson's own brick, and two bare wires of 0.5 mm² or more | 1 |
| Blade fuse MINI, 2 A, 58 V | 1 |
| Holder for a MINI blade fuse, on 16 AWG wire or thicker | 1 |
| Step-down converter, 9 to 24 V in, 5 V 3 A out, closed housing, with a plug that fits the hub's 5 V input | 1 |
| USB 2.0 cable, A to C, 0.5 m, its 5 V wire cut | 1 |
| UPS, 1350 VA / 810 W, true sine, USB | 1 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Adjustable spanner, 200 mm, opens to 22 mm or wider, jaws 8 to 14 mm thick
- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Safety glasses
- Files, flat and half-round, second cut
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Bench vice with jaws 100 mm wide, and soft jaws
- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Calliper 150 mm, reads 0.01 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [earth, to the base plate](cables.md#earth-to-the-base-plate) | earth | the power box (green on "earth") | the earth lug on the base plate | 1920 mm |
| [earth, to the shoulder bracket](cables.md#earth-to-the-shoulder-bracket) | earth | the earth lug on the base plate | the earth lug on the shoulder bracket | 590 mm |
| [J1's CAN reference](cables.md#j1s-can-reference) | CAN reference | J1 (its first CAN socket) | the earth lug on the base plate | 350 mm |
| [trunk, to J1](cables.md#trunk-to-j1) | 48 V | the power box (red on "48 V, plus", black on "48 V, return") | the T board at J1 (red on "+ in", black on "-") | 2190 mm |
| [safety line, to J1](cables.md#safety-line-to-j1) | safety line | the power box (white on "safety line 1, plus", grey on "safety line 1, return", blue on "safety line 2, plus", purple on "safety line 2, return") | J1 (its first safety socket) | 2150 mm |
| [CAN A, to J1](cables.md#can-a-to-j1) | CAN | the control board (its socket "CAN A") | J1 (its first CAN socket) | 190 mm |
| [CAN B, to J4](cables.md#can-b-to-j4) | CAN | the control board (its socket "CAN B") | J4 (its first CAN socket) | 1220 mm |
| [CAN C, to J1](cables.md#can-c-to-j1) | CAN | the control board (its socket "CAN C") | the T board at J1 (its socket "CAN in") | 310 mm |
| [wrist camera's USB, to the forearm](cables.md#wrist-cameras-usb-and-5-v-to-the-forearm) | USB | its plug behind the base | the plug beside the forearm board | 1430 mm |
| [wrist camera's 5 V, to the forearm](cables.md#wrist-cameras-usb-and-5-v-to-the-forearm) | USB | its plug behind the base | the plug beside the forearm board | 1420 mm |
| [shoulder camera's USB, open side](cables.md#shoulder-cameras-usb-and-5-v-open-side) | USB | its plug behind the base | the camera | 1010 mm |
| [shoulder camera's 5 V, open side](cables.md#shoulder-cameras-usb-and-5-v-open-side) | USB | its plug behind the base | the camera | 980 mm |
| [shoulder camera's USB, upper arm's side](cables.md#shoulder-cameras-usb-and-5-v-upper-arms-side) | USB | its plug behind the base | the camera | 1140 mm |
| [shoulder camera's 5 V, upper arm's side](cables.md#shoulder-cameras-usb-and-5-v-upper-arms-side) | USB | its plug behind the base | the camera | 1130 mm |
| [trunk, J1 to J2](cables.md#trunk-j1-to-j2) | 48 V | the T board at J1 (red on "+", black on "-") | the T board at J2 (red on "+ in", black on "-") | 490 mm |
| [CAN C, J1 to J2](cables.md#can-c-j1-to-j2) | CAN | the T board at J1 (its socket "CAN on") | the T board at J2 (its socket "CAN in") | 520 mm |
| [CAN A, J1 to J2](cables.md#can-a-j1-to-j2) | CAN | J1 (its second CAN socket) | J2 (its first CAN socket) | 510 mm |
| [safety line, J1 to J2](cables.md#safety-line-j1-to-j2) | safety line | J1 (its second safety socket) | J2 (its first safety socket) | 510 mm |
| [power box's signals](cables.md#power-boxs-signals) | other | the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return") | the control board (its socket "power box") | 2140 mm |
| [Jetson's serial line](cables.md#jetsons-serial-line) | other | the Jetson | the control board (its socket "Jetson, serial") | 290 mm |
| [Jetson to the watch](cables.md#jetson-to-the-watch) | USB | the Jetson | the control board (its socket "watch, USB to the Jetson") | bought as it is |
| [control board's supply](cables.md#control-boards-supply) | other | Jetson's supply cable | the control board (its socket "9 to 20 V") | as its entry says |
| [Jetson's supply](cables.md#jetsons-supply) | other | Jetson's supply cable | the Jetson | bought as it is |
| [hub's converter, its supply](cables.md#hubs-converter-its-supply) | other | Jetson's supply cable | hub's converter | bought as it is |
| [hub's 5 V](cables.md#hubs-5-v) | other | hub's converter | the USB hub | bought as it is |
| [hub, to the Jetson](cables.md#hub-to-the-jetson) | USB | the USB hub | the Jetson | bought as it is |
| [UPS's USB](cables.md#upss-usb) | USB | the USB hub | UPS's isolator | bought as it is |
| [wrist camera's lead](cables.md#wrist-cameras-lead) | USB | the Jetson | its plug behind the base | 0.3 m |
| [shoulder camera's lead, open side](cables.md#shoulder-cameras-lead-open-side) | USB | the Jetson | its plug behind the base | 0.3 m |
| [shoulder camera's lead, upper arm's side](cables.md#shoulder-cameras-lead-upper-arms-side) | USB | the USB hub | its plug behind the base | 0.6 m |
| [sensors, base](cables.md#sensors-base) | other | the two temperature sensors | the T board at J1 (its socket "fan, NTC") | 100 mm and 160 mm, their own wires |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still hangs loose. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J1, laid out flat](strand-j1.png)

*The strand through J1: all of it is in at step 28.*

## The base

### Step 9

The base is screwed together upside down, and the top plate helps, though it is not screwed on yet. Lay it on the bench with its four grooves up, one across each corner, and stand a post in each, the flat end down: the groove keeps the post from turning along with its screw. The base plate on top of them, turned over, so that the six holes sunk for screw heads face up and the four round the middle lie over the posts. An M8 x 25 through each of those four. The base plate's front edge, now and later, is the one with the two smooth 4 mm holes beside it.

Once the plate is on the bench no key gets to these heads.

**Bag 9**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 9](09-the-base-is-screwed-together.png)

*Seen from below: the part lies turned over.*

### Step 10

While it still stands there, the two thinner posts for the touch probe's holder, below the last two of the six holes, at one corner. Their two flats are away from the base plate, and the adjustable spanner holds each by them as its screw is tightened. Then lift the base plate with its six posts off the top plate, which comes back later with the base joint in it.

These heads too are out of reach once the plate is on the bench.

**Bag 10**

- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 10](10-while-it-still-stands-there.png)

*Seen from below: the part lies turned over.*

### Step 11

The base plate stands the right way up on the bench, whose top is 1500 x 900 mm, a short side to the front. Its front edge is towards the bench's front, its rear edge 230 mm from the bench's rear edge, its side edge beside the touch probe's two posts 263 mm from the bench's edge on that side. There it is the template for four Ø9 holes through the bench top: drill through its four holes beside the posts. Those at its corners stay empty. A fifth hole, Ø30, is for the arm's wires, its middle 40 mm behind the base plate's rear edge and 75 mm across; both its edges are rounded by 3 mm with the half-round file. Two steel strips under the bench top, one along each side, each below a front hole and the rear one behind it, and four M8 x 50 from above into them. That is for a top 30 mm thick; for another the screws are 20 mm longer than it is thick.

After the first weeks, as the wood shrinks: one screw at a time out, thread glue on it, back in, as tight as before.

**Bag 11**

- 4x M8 x 50: 12 N·m, no thread glue.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 11](11-the-base-plate-stands-the.png)

*Seen from the front and the right.*

### Step 12

The printed clamp for the wires below the base joint. First an open cable tie down through one slot in its ear, under the ear and up through the other, its ends laid outwards: it waits for J1's power plug. Then the clamp's foot into the hole in the plate's middle, two M3 x 10 through its ears.

Once the ear is screwed down no tie goes under it any more.

**Bag 12**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 12](12-the-printed-clamp-for-the.png)

*Seen from the right.*

### Step 13

Two small printed clamps, one on each side of the control board's place, each with two M3 x 10 from above. The one away from the touch probe's posts is for the thin cables at that board's plugs, which will lie over its screws: so it goes on now. The other is for the power box's wires.

**Bag 13**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 13](13-two-small-printed-clamps-one.png)

*Seen from the rear and the right.*

### Step 14

With our own boards: the T board on its two printed spacers, 4 mm high, their chamfered end on the metal, an M3 x 10 through each. Its parts are up, its plugs forwards between the two front posts, its terminals to the wires in the middle. Without our boards the T goes in the same place.

The six M3 x 6 in this step's bag are for the ring lugs on its terminals: they wait until the wires come, in the next steps and once the joint is there.

**Bag 14**

- 6x M3 x 6, ring lugs onto the terminals of the T boards: 0.45 N·m, thread glue on its end.
- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on a plastic spacer, which gives, and which thread glue cracks.

![Step 14](14-with-our-own-boards-the.png)

*Seen from the front.*

### Step 15

- **earth, to the base plate**, earth, drawn green: from the power box (green on "earth") to the earth lug on the base plate.
- **earth, to the shoulder bracket**, earth, drawn green: from the earth lug on the base plate to the earth lug on the shoulder bracket, on through the base joint.
- **J1's CAN reference**, CAN reference, drawn black: from J1 (its first CAN socket) to the earth lug on the base plate.

The earth lug onto the bare metal of the plate, an M3 x 10 into the thread between the printed clamp and the plate's rear edge. Its three wires go into its sleeve together and are crimped there first. The black one, J1's CAN reference, ends at its other end in the same plug as CAN A, on pin 3: so CAN A hangs on it, and is laid with the CAN lines.

It goes on before the other wires, as they will lie over it.

**Bag 15**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 15](15-the-earth-lug-onto-the.png)

*Seen from above, the front of the arm at the top.*

### Step 16

- **trunk, to J1**, 48 V, drawn red: from the power box (red on "48 V, plus", black on "48 V, return") to the T board at J1 (red on "+ in", black on "-").
- **safety line, to J1**, safety line, drawn purple: from the power box (white on "safety line 1, plus", grey on "safety line 1, return", blue on "safety line 2, plus", purple on "safety line 2, return") to J1 (its first safety socket).

The wires that end at this joint and come from the power box: along the side of the touch probe's posts, past the control board's place, round the outside of the bench screw there, then in between the two posts on that side. The trunk's two lugs go onto the T board, the plus to the + with 'in' beside it, each under an M3 x 6 from the T board's bag; the safety line's plug waits beside the hole until the base joint is there.

Mind: [The T board's lugs](rules.md#the-t-boards-lugs), [Measuring a cable](rules.md#measuring-a-cable).

![Step 16](16-the-wires-that-end-at.png)

*Seen from above, the front of the arm at the top.*

### Step 17

- **CAN A, to J1**, CAN, drawn yellow: from the control board (its socket "CAN A") to J1 (its first CAN socket).
- **CAN B, to J4**, CAN, drawn yellow: from the control board (its socket "CAN B") to J4 (its first CAN socket), on through the base joint.
- **CAN C, to J1**, CAN, drawn yellow: from the control board (its socket "CAN C") to the T board at J1 (its socket "CAN in").

The three CAN lines from the control board. The board itself comes later: until then their plugs for it lie on its place, each marked with its line. CAN A's other plug, with J1's CAN reference in it, waits beside the hole, as the safety line's does; CAN C's goes into the T board; CAN B goes on up through the joint.

Mind: [Measuring a cable](rules.md#measuring-a-cable).

![Step 17](17-the-three-can-lines-from.png)

*Seen from above, the front of the arm at the top.*

### Step 18

- **wrist camera's USB and 5 V, to the forearm**, USB, drawn orange: from its plug behind the base to the plug beside the forearm board, on through the base joint.
- **shoulder camera's USB and 5 V, open side**, USB, drawn orange: from its plug behind the base to the camera, on through the base joint.
- **shoulder camera's USB and 5 V, upper arm's side**, USB, drawn orange: from its plug behind the base to the camera, on through the base joint.

The cameras' wires, three times four thin ones, each four with its half of a latching plug on the end that stays behind the base. They lie with the others as far as the bench screw, turn off before it to the base plate's rear corner, and hang there until their plugs are joined.

Each four is marked at both ends with its camera: the shoulder's two are not alike, the one for the upper arm's side is longer. They go in even if no camera is planned, as later the arm would have to come apart for them.

Mind: [Measuring a cable](rules.md#measuring-a-cable).

![Step 18](18-the-cameras-wires-three-times.png)

*Seen from above, the front of the arm at the top.*

### Step 19

- **trunk, J1 to J2**, 48 V, drawn red: from the T board at J1 (red on "+", black on "-") to the T board at J2 (red on "+ in", black on "-"), on through the base joint.
- **CAN C, J1 to J2**, CAN, drawn yellow: from the T board at J1 (its socket "CAN on") to the T board at J2 (its socket "CAN in"), on through the base joint.
- **CAN A, J1 to J2**, CAN, drawn yellow: from J1 (its second CAN socket) to J2 (its first CAN socket), on through the base joint.
- **safety line, J1 to J2**, safety line, drawn purple: from J1 (its second safety socket) to J2 (its first safety socket), on through the base joint.

The pieces for the next stretch, to the shoulder. The trunk and CAN C start at the T board, the trunk's two lugs each under an M3 x 6 from its bag. CAN A and the safety line start at the base joint's second sockets: their plugs for it are on already and wait beside the hole too.

Mind: [The T board's lugs](rules.md#the-t-boards-lugs), [Measuring a cable](rules.md#measuring-a-cable).

![Step 19](19-the-pieces-for-the-next.png)

*Seen from above, the front of the arm at the top.*

### Step 20

In the hold below the joint, 9 cables:

1. **wrist camera's USB and 5 V, to the forearm**, USB, orange
2. **CAN C, J1 to J2**, CAN, yellow
3. **trunk, J1 to J2**, 48 V, red
4. **shoulder camera's USB and 5 V, upper arm's side**, USB, orange
5. **safety line, J1 to J2**, safety line, purple
6. **shoulder camera's USB and 5 V, open side**, USB, orange
7. **CAN B, to J4**, CAN, yellow
8. **earth, to the shoulder bracket**, earth, green
9. **CAN A, J1 to J2**, CAN, yellow

The hold below the joint. All that goes up is laid from above into the groove of the clamp in the hole, all from its rear side: it dips through the hole and stands up at the column. The list above has these cables in the order in which they go in, what lies nearest the column first, so that none has to be pushed in under another. Four of them wear a thin Teflon sleeve since they were made, the safety line's and the three cameras': it is pushed up, out of the groove, as the clamp has to grip bare wires. Two ties round wires and column, one below the other, and the pull test.

Later the base joint hangs over all this.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [Sleeves in a bore](rules.md#sleeves-in-a-bore), [The pull test](rules.md#the-pull-test).

![Step 20](20-the-hold-below-the-joint.png)

*Seen from the rear.*

### Step 21

Held here with the rest, 4 cables:

1. **trunk, to J1**, 48 V, red
2. **safety line, to J1**, safety line, purple
3. **J1's CAN reference**, CAN reference, black
4. **earth, to the shoulder bracket**, earth, green
- **power box's signals**, other, drawn grey: from the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return") to the control board (its socket "power box").

The hold behind the base: the trunk, the safety line and the two wires that go on from the earth lug into the groove of their clamp, in the order of the list above. They lie over the earth lug, so pull at the lug once more before. The power box's own earth ends at that lug, just before the clamp: it keeps a small bow there, so that a pull from the bench comes to the clamp first. On top of all the power box's five signal wires, round the same corner; between the posts they turn back, and their plug hangs free until the control board is on. Two ties round all of it, as hard as in the holds beside the joints: each goes down through the slot beside the wires, and a slope below turns its tip out on the control board's side. Pull at the wires from outside, each one by itself, the five thin ones on top too: none may move, as this clamp keeps every pull from the bench away from the arm. Outside the plate's edge all twelve wires then go into one woven sleeve, 1.5 m long, which opens along its side to let them in. Cut it with a hot tip, or its ends come apart. In the clamp the wires stay bare.

The five signal wires go in now even if our own boards come later, as sleeve and clamp would have to come open again for them. And all this before the control board is on: afterwards its edge stands 2 mm beside the clamp, and a new tie's tip has to be fetched up through that gap with a hook of thin wire.

Mind: [Gripping the wires](rules.md#gripping-the-wires).

![Step 21](21-the-hold-behind-the-base.png)

*Seen from above, the front of the arm at the top.*

### Step 22


Plugged in now, laid before:

- **CAN A, to J1** into the control board (its socket "CAN A"); its other end is at J1.
- **CAN B, to J4** into the control board (its socket "CAN B"); its other end is at J4.
- **CAN C, to J1** into the control board (its socket "CAN C"); its other end is at the T board at J1.
- **power box's signals** into the control board (its socket "power box"); its other end is at the power box.

With our own boards: the control board on four printed spacers, 10 mm high, their chamfered end on the metal, over their threads in the plate. An M3 x 20 down through board and spacer into the plate at each, lightly, and without thread glue, which cracks the plastic: so tighten them once more after the first weeks. Then its plugs from the list above, each into the socket with that name printed beside it. The others stay empty for now: the computer's and its supply's come in the next step, the cameras' triggers with the cameras.

**Bag 22**

- 4x M3 x 20: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 22](22-with-our-own-boards-the.png)

*Seen from above, the front of the arm at the top.*

### Step 23

- **Jetson's serial line**, other, drawn grey: from the Jetson to the control board (its socket "Jetson, serial").
- **Jetson to the watch**, USB, drawn orange: from the Jetson to the control board (its socket "watch, USB to the Jetson").
- **control board's supply**, other, drawn grey: from Jetson's supply cable to the control board (its socket "9 to 20 V").
- **Jetson's supply**, other, not drawn: from Jetson's supply cable to the Jetson.
- **hub's converter, its supply**, other, not drawn: from Jetson's supply cable to hub's converter.
- **hub's 5 V**, other, not drawn: from hub's converter to the USB hub.
- **hub, to the Jetson**, USB, not drawn: from the USB hub to the Jetson.
- **UPS's USB**, USB, not drawn: from the USB hub to UPS's isolator.

With our own boards, the Jetson behind the base plate. Its power brick first, by itself: the meter between the minus of its plug and the earth pin of the mains plug. If they are joined, another brick. The printed tray gets its cable ties first, through its slots and the grooves below: two loops for the hub, in the two of its three rows that suit the hub's length, and one for the isolator, each of two 100 mm ties joined end to end. Then it lies flat on the bench, its tongue on the plate, two M3 x 10 from above, lightly and without thread glue, tightened once more after the first weeks. Before anything stands on it, the control board's three cables, from this side: through the gap between tray and plate, round to its plugs, side by side over the clamp there; two ties round them, pushed through the clamp from this side, just above the tray's tongue. A third through the board's two holes, over the plug marked 'watch, USB to the Jetson', which it holds down on the foam pad. Their other ends are finished once the Jetson and the hub stand. The meter at the control board's supply plug before that goes in: plus on pins 7 and 8, zero on 1 and 2. The NVMe drive into its slot under the kit's board. Then the kit as it is sold, on its own stand, between the tray's low rims, its sockets to the side where the arm's cables leave the plate; beside it the hub, on the kit's USB-C, and the isolator, in the cable of the UPS; the loops round them, pulled tight. What the watch's USB cable is longer than its way, about 90 mm, lies flat under the isolator's loop, in one round bow. The hub's own 5 V come from a small step-down converter on the branch that feeds the control board, behind the same fuse: the meter at its plug before that goes into the hub, which may not stand plus and minus changed over. The control board's serial line ends in a housing over all 40 bare pins of the Jetson, with contacts in 1, 6, 8 and 10 only and pin 1 marked. Look at it before the Jetson gets power: if a bare pin sticks out beside it, it sits one row off, and 5 V meet our signals. The USB sockets are all alike, but which device goes where matters, as no more than two cameras can send on one line. Into the Jetson's own: the wrist camera, the shoulder's and the base's on the open side, and the control board's watch. Into the hub's: the shoulder's and the base's on the upper arm's side, the mast's, and the UPS. The cameras come later: each socket gets its mark now, and each plug the same one. No metal of the computer may touch the arm.

**Bag 23**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 23](23-with-our-own-boards-the.png)

*Seen from the rear and the right.*

### Step 24

- **wrist camera's lead**, USB, drawn orange: from the Jetson to its plug behind the base.
- **shoulder camera's lead, open side**, USB, drawn orange: from the Jetson to its plug behind the base.
- **shoulder camera's lead, upper arm's side**, USB, drawn orange: from the USB hub to its plug behind the base.

Plugged in now, laid before:

- **wrist camera's USB and 5 V, to the forearm** into its plug behind the base; its other end is at the plug beside the forearm board.
- **shoulder camera's USB and 5 V, open side** into its plug behind the base; its other end is at the camera.
- **shoulder camera's USB and 5 V, upper arm's side** into its plug behind the base; its other end is at the camera.

The plugs of the wrist's and the shoulder's two cameras, behind the base. Of these cameras' own cables only the end with the big USB plug is used, cut to 0.3 m, the one to the hub to 0.6 m, with the other half of the latching plug on it: the meter from each pin of the USB plug to its pin there, as the page on cables lists them, for the colours in a bought cable prove nothing. The other end, with the small plug that fits the camera, is kept: it is the pattern for the plug made here. The meter from the USB plug's pins to the colours at the cut, and from the same colours to the small plug's pins, and both are written down. Then the printed plate for the three pairs, onto the base plate's rear corner on the side of the touch probe's posts. First six cable ties through its slots, open, as they run below it; then two M3 x 10 from above, lightly and without thread glue, tightened once more after the first weeks: under the touch probe's holder an ordinary short 2.5 mm key gets to one of them then, a long one does not. The pairs are joined by the marks on them and laid onto it, their thin wires towards the base: next to the control board the wrist's, then the shoulder's open side, outermost the upper arm's side. One tie round each pair, one round each camera's own cable, so that a pull from outside does not reach the thin wires; the heads on top. The thin wires are about 0.1 m longer than their way: what is left over lies in a loop here, not beside the 48 V. The cables go down over the plate's rear edge, each to the USB socket with its mark: the wrist's and the open side's at the Jetson, the upper arm's side's at the hub..

**Bag 24**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 24](24-the-plugs-of-the-wrist.png)

*Seen from the rear and the right.*

## The base joint in the top plate

### Step 25

The base turn's stop screw, M8 x 25, into the bare top plate from below, the side with the round pocket and the grooves. The plate stands with one edge in the vice, between soft jaws: 12 N·m turn a loose plate in the hand.

Its end stands 10 mm out on top, and the shoulder bracket's foot turns 1 mm over it: measure it, and if it stands more than 10.3 mm out take another of the same screws: their lengths differ by a few tenths of a millimetre. Once the joint hangs there no key reaches its head.

**Bag 25**

- 1x M8 x 25: 12 N·m, thread glue on its end.

![Step 25](25-the-base-turn-s-stop.png)

*Seen from below: the part lies turned over.*

### Step 26

- **sensors, base**, other, drawn grey: from the two temperature sensors to the T board at J1 (its socket "fan, NTC").

The base joint into the top plate from below, twelve M3 x 10 from above. The sockets are in its underside: the stop screw to the front, the CAN and safety sockets are at the rear and the two power sockets on the right. The two empty 4-pin plugs that it got at its first test stay in the service socket and the torque sensor's: no cable of the arm goes there.

With our own boards: of the T board's two temperature sensors, on one 6-pin plug, the one with the longer wire is glued to the plate's underside, beside the joint, where the picture shows it, with a drop of epoxy; the plug hangs down for the T board below.

**Bag 26**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [Temperature sensors](rules.md#temperature-sensors).

![Step 26](26-the-base-joint-into-the.png)

*Seen from the front and the right.*

### Step 27

The top plate onto the posts, its stop screw to the front, each post's flat end in its groove, four M8 x 25. The wires that stand up at the column are bent aside and stay below: they come up through the joint in the next step.

The plate fits four ways and only this one is right.

**Bag 27**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 27](27-the-top-plate-onto-the.png)

*Seen from the front and the right.*

### Step 28


Plugged in now, laid before:

- **J1's CAN reference** into J1 (its first CAN socket); its other end is at the earth lug on the base plate.
- **safety line, to J1** into J1 (its first safety socket); its other end is at the power box.
- **CAN A, to J1** into J1 (its first CAN socket); its other end is at the control board.
- **CAN A, J1 to J2** into J1 (its second CAN socket); its other end is at J2.
- **safety line, J1 to J2** into J1 (its second safety socket); its other end is at J2.

The wires up through the base joint's bore, from below, the top plate sitting on its posts; the picture leaves posts and base plate out. The four Teflon sleeves stay inside the bore, close to the clamp below. Only after that are the plug housings for the shoulder's end clicked on, each wire into the pin that [the page on cables](cables.md) gives; the shoulder cameras' two fours stay without theirs until those cameras are on. Then J1's CAN and safety plugs: those from the bench into its first sockets, nearer the middle, those that go on to the shoulder into its second ones, nearer the rim: from there these two run down to the clamp and up through the bore with the rest. The two of a pair are joined inside the joint: changed over they do no harm, only the wires do not lie as drawn.

Mind: [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 28](28-the-wires-up-through-the.png)

*Seen from below. Some of what is there already is left out.*

### Step 29

All six stop rings of the pack are measured first, though only one goes on here: the outside, and the wall where it is thickest and thinnest. The two most alike are put aside for the shoulder, the thickest place marked on each. One of the others goes over the end of the base's stop screw and is glued to the plate with epoxy, both faces roughened with the file and wiped.

![Step 29](29-all-six-stop-rings-of.png)

*Seen from the front and the right.*
