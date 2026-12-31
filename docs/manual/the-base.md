# The base

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 432a51efbfca8201b592fd432a74234e -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp below the base joint | 1 | Printed standing on its foot, with support from the bed under the ears and the lip. Two cable ties hold the bare wires against its column, a third holds J1's plug wire beside them |
| Wire clamp for the arm's wires behind the base | 1 | Printed as it stands, no support. Two cable ties round the arm's wires and the power box's signals on top of them |
| Wire clamp for the control board's thin cables | 1 | Printed as it stands, no support. Two cable ties |
| Tray for the base's T board and the clamp's board | 1 | Printed lying on its floor, no support. Four M3 x 10 for the boards cut their thread into it |
| Board spacer, 10 mm high | 4 | Its chamfer goes to the metal |
| Tray for the Jetson and the UPS's isolator | 1 | Printed lying, with support from the bed under the tongue. No metal of the computer may touch the arm's: the kit stands on plastic, on its own stand. A cable tie holds the isolator. Beside the kit a place stays free, with slots for ties, for a hub of up to 110 x 45 x 20 mm, should a fourth camera come |
| Plate for the wrist camera's plug pair | 1 | Printed lying, no support. Two cable ties go through its slots before it is screwed on. Room for three pairs up to 30 x 11 x 9 mm: two places stay empty |
| Plug that holds the mark's sensor, J1 | 1 | Printed standing on its ear with a brim, and support from the bed under the ear's thin part. It presses the sensor flat against the metal at the hole's end. No glue |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Base plate, 300 x 300 x 12 | 1 | CNC, 6061-T651, as machined |
| Base post, Ø34 x 101.3, one end flat on two sides, 22 across | 4 | turned, 6061 |
| Base top plate, 124 x 124 x 15 | 1 | CNC, 6061-T651, as machined |
| Post, Ø20 x 84, M8 in both ends, two flats 17 across | 2 | turned, 6061 |
| Steel strip 200 x 40 x 10, two M8 threads right through, 140 apart | 2 | flat steel bar 40 x 10, sawn, drilled and tapped by its seller |
| Clamp: burns what a hard stop sends back into the 48 V | 1 | own board |
| Resistor 6.8 ohm, 5 %, 50 W, in an aluminium case with two holes 39.7 x 21.4 mm apart | 1 | bought |
| T board, three alike | 1 | own board |
| Control board: streams to the joints, stops the arm, keeps the clock. Three isolated CAN lines | 1 | own board |
| NVIDIA Jetson Orin Nano Super, developer kit with its supply | 1 | bought |
| USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it | 1 | bought |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |
| Magnetic sensor TI DRV5055A4, in the case with three legs (LPG) | 1 | bought |
| Polyurethane ring Ø30 x 7.5, hole Ø8, 95 Shore A | 1 | bought |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 21 |
| M3 x 20 socket head cap screw | 4 |
| M8 x 25 socket head cap screw, class 12.9 | 11 |
| M8 x 50 socket head cap screw, class 12.9 | 4 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 12 |
| Woven sleeve of polyester (PET), sold as 8 mm, opens and closes round the wires | 1.5 m |
| NVMe drive M.2 2280, 2 TB | 1 |
| Branch in the Jetson's supply cable: socket and plug 5.5 x 2.5 mm, as on the Jetson's own brick, and two bare wires of 0.5 mm² or more | 1 |
| Blade fuse MINI, 2 A, 58 V | 1 |
| Holder for a MINI blade fuse, on 16 AWG wire or thicker | 1 |
| USB 2.0 cable, A to C, 0.5 m, its 5 V wire cut | 1 |
| UPS, 1350 VA / 810 W, true sine, USB | 1 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Adjustable spanner, 200 mm, opens to 22 mm or wider, jaws 8 to 14 mm thick
- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Safety glasses
- Files, flat and half-round, second cut
- Isopropanol, 250 ml or more, and lint-free cloth
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Bench vice with jaws 100 mm wide, and soft jaws
- Paint marker, fine tip, white or yellow
- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Slim long-nose pliers, straight, about 200 mm long: 3 mm at the tip, no thicker than 7 mm at 60 mm and 14 mm at 130 mm
- Calliper 150 mm, reads 0.01 mm

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [clamp's 48 V](cables.md#clamps-48-v) | 48 V | the T board at J1 (its socket "48 V clamp") | the clamp (red on "+", black on "-") | 130 mm |
| [clamp's resistor](cables.md#clamps-resistor) | 48 V | the clamp (red on "resistor", black on "resistor") | the clamp's resistor | 180 mm |
| [clamp's trial](cables.md#clamps-trial) | other | the control board (its socket "watch's outputs") | the clamp (its socket "trial") | 310 mm |
| [earth, to the base plate](cables.md#earth-to-the-base-plate) | earth | the power box (green on "earth") | the earth lug on the base plate | 1890 mm |
| [earth, to the shoulder bracket](cables.md#earth-to-the-shoulder-bracket) | earth | the earth lug on the base plate | the earth lug on the shoulder bracket | 490 mm |
| [trunk, to J1](cables.md#trunk-to-j1) | 48 V | the power box (red on "48 V, plus", black on "48 V, return") | the T board at J1 (its socket "48 V in") | 2030 mm |
| [CAN A, to J1](cables.md#can-a-to-j1) | CAN | the control board (its socket "CAN A") | the T board at J1 (its socket "CAN in") | 220 mm |
| [CAN B, to J1](cables.md#can-b-to-j1) | CAN | the control board (its socket "CAN B") | the T board at J1 (its socket "CAN in") | 250 mm |
| [CAN C, to J1](cables.md#can-c-to-j1) | CAN | the control board (its socket "CAN C") | the T board at J1 (its socket "CAN in") | 240 mm |
| [wrist camera's USB, to the shoulder](cables.md#wrist-cameras-usb-and-5-v-to-the-shoulder) | USB | its plug behind the base | the camera's plug at the shoulder | 520 mm |
| [wrist camera's 5 V, to the shoulder](cables.md#wrist-cameras-usb-and-5-v-to-the-shoulder) | USB | its plug behind the base | the camera's plug at the shoulder | 520 mm |
| [trunk, J1 to J2](cables.md#trunk-j1-to-j2) | 48 V | the T board at J1 (its socket "48 V on") | the T board at J2 (its socket "48 V in") | 590 mm |
| [CAN A, J1 to J2](cables.md#can-a-j1-to-j2) | CAN | the T board at J1 (its socket "CAN on") | the T board at J2 (its socket "CAN in") | 590 mm |
| [CAN B, J1 to J2](cables.md#can-b-j1-to-j2) | CAN | the T board at J1 (its socket "CAN on") | the T board at J2 (its socket "CAN in") | 590 mm |
| [CAN C, J1 to J2](cables.md#can-c-j1-to-j2) | CAN | the T board at J1 (its socket "CAN on") | the T board at J2 (its socket "CAN in") | 600 mm |
| [power box's signals](cables.md#power-boxs-signals) | other | the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return") | the control board (its socket "power box") | 1950 mm |
| [hot tool's contact](cables.md#hot-tools-contact) | other | the power box (purple on "hot tool's contact, 1", white on "hot tool's contact, 2") | the control board (its socket "watch's outputs") | 1950 mm |
| [Jetson's serial line](cables.md#jetsons-serial-line) | other | the Jetson | the control board (its socket "Jetson, serial") | 280 mm |
| [Jetson to the watch](cables.md#jetson-to-the-watch) | USB | the Jetson | the control board (its socket "watch, USB to the Jetson") | bought as it is |
| [control board's supply](cables.md#control-boards-supply) | other | the Jetson's supply cable | the control board (its socket "9 to 20 V") | as its entry says |
| [Jetson's supply](cables.md#jetsons-supply) | other | the Jetson's supply cable | the Jetson | bought as it is |
| [UPS's USB](cables.md#upss-usb) | USB | the Jetson | the UPS's isolator | bought as it is |
| [wrist camera's lead](cables.md#wrist-cameras-lead) | USB | the Jetson | its plug behind the base | 0.3 m |
| [sensor, base](cables.md#sensor-base) | other | the sensor at the base | the T board at J1 (its socket "sensors") | 310 mm, its own wires |
| [mark's sensor, J1](cables.md#sensor-base) | mark | the mark's sensor at J1 | the T board at J1 (its socket "sensors") | 240 mm |
| [J1's CAN](cables.md#j1s-can) | CAN | the T board at J1 (its socket "joint CAN") | J1 (its first CAN socket) | 250 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J1, laid out flat](strand-j1.png)

*The strand through J1: all of it is in at step 30.*

## The base

### Step 10

The base is screwed together upside down, and the top plate helps, though it is not screwed on yet. Lay it on the bench with its four grooves up, one across each corner, and stand a post in each, the flat end down: the groove keeps the post from turning along with its screw. The base plate on top of them, turned over, so that the six holes sunk for screw heads face up and the four round the middle lie over the posts. An M8 x 25 through each of those four. The base plate's front edge, now and later, is the one with the two smooth 4 mm holes beside it.

Once the plate is on the bench no key gets to these heads.

**Bag 10**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 10](10-the-base-is-screwed-together.png)

*Seen from below: the part lies turned over.*

### Step 11

While it still stands there, the two thinner posts for the touch probe's holder, below the last two of the six holes, at one corner. Their two flats are away from the base plate, and the adjustable spanner holds each by them as its screw is tightened. Then lift the base plate with its six posts off the top plate, which comes back later with the base joint in it.

These heads too are out of reach once the plate is on the bench.

**Bag 11**

- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 11](11-while-it-still-stands-there.png)

*Seen from below: the part lies turned over.*

### Step 12

The base plate stands the right way up on the bench, whose top is 1500 x 900 mm, a short side to the front. Its front edge is towards the bench's front, its rear edge 230 mm from the bench's rear edge, its side edge beside the touch probe's two posts 263 mm from the bench's edge on that side. There it is the template for four Ø9 holes through the bench top: drill through its four holes beside the posts. Those at its corners stay empty. A fifth hole, Ø30, is for the arm's wires, its middle 40 mm behind the base plate's rear edge and 75 mm across; both its edges are rounded by 3 mm with the half-round file. Two steel strips under the bench top, one along each side, each below a front hole and the rear one behind it, and four M8 x 50 from above into them. That is for a top 30 mm thick; for another the screws are 20 mm longer than it is thick.

After the first weeks, as the wood shrinks: one screw at a time out, thread glue on it, back in, as tight as before. The arm is without power, and over the screw at the front on the right three wires are held aside by hand meanwhile: they lie loose there and stay plugged in.

**Bag 12**

- 4x M8 x 50: 12 N·m, no thread glue.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 12](12-the-base-plate-stands-the.png)

*Seen from the front and the right.*

### Step 13

The printed clamp for the wires below the base joint. First an open cable tie down through one slot in its ear, under the ear and up through the other, its ends laid outwards: it waits for J1's power plug. Then the clamp's foot into the hole in the plate's middle, two M3 x 10 through its ears.

Once the ear is screwed down no tie goes under it any more.

**Bag 13**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 13](13-the-printed-clamp-for-the.png)

*Seen from the right.*

### Step 14

Two small printed clamps, one on each side of the control board's place, each with two M3 x 10 from above. The one away from the touch probe's posts is for the thin cables at that board's plugs, which will lie over its screws: so it goes on now. The other is for the power box's wires.

**Bag 14**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 14](14-two-small-printed-clamps-one.png)

*Seen from the rear and the right.*

### Step 15

With our own boards: the printed tray for two of them, flat on the plate on its open side, three M3 x 10 from above into threads of the plate's pattern.

**Bag 15**

- 3x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 15](15-with-our-own-boards-the.png)

*Seen from the front.*

### Step 16

- **clamp's 48 V**, 48 V, drawn red: from the T board at J1 (its socket "48 V clamp") to the clamp (red on "+", black on "-").
- **clamp's resistor**, 48 V, drawn red: from the clamp (red on "resistor", black on "resistor") to the clamp's resistor.
- **clamp's trial**, other, drawn grey: from the control board (its socket "watch's outputs") to the clamp (its socket "trial").

On the tray's posts the T board behind and the clamp's small board in front of it, their parts up, two M3 x 10 each, which cut their own thread into the plastic: only until the board lies firm. Beside them the clamp's resistor, on its two wires already, with its whole underside on the bare metal, which carries its heat away: both faces wiped clean first, no paste and no pad between them, then two M3 x 10 through two opposite corners of its case. The clamp's power plug goes into '48 V clamp' of the T board. The clamp's trial, a thin pair with its plug on, goes in at the clamp and hangs free at its other end until the control board is there.

**Bag 16**

- 4x M3 x 10, T boards and the clamp's board, into their printed carriers: by hand until the head sits, no thread glue: they cut their thread into plastic, which gives, and which thread glue cracks.
- 2x M3 x 10, clamp's resistor (its length is not settled yet): 1 N·m, thread glue on its end: its case has soft feet.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs).

![Step 16](16-on-the-tray-s-posts.png)

![Step 16, the wires](16-on-the-tray-s-posts-wires.png)

*Seen from the front.*

### Step 17

- **earth, to the base plate**, earth, drawn green: from the power box (green on "earth") to the earth lug on the base plate.
- **earth, to the shoulder bracket**, earth, drawn green: from the earth lug on the base plate to the earth lug on the shoulder bracket, on through the base joint.

The earth's two lugs onto the bare metal of the plate, one on the other in a V, under one M3 x 10 into the thread between the printed clamp and the plate's rear edge: that of the power box's wire, and that of the wire that goes on to the shoulder. That one keeps its other end bare, as it goes up through the base joint.

They go on before the other wires, as those will lie over them.

**Bag 17**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 17](17-the-earth-s-two-lugs.png)

*Seen from above, the front of the arm at the top.*

### Step 18

- **trunk, to J1**, 48 V, drawn red: from the power box (red on "48 V, plus", black on "48 V, return") to the T board at J1 (its socket "48 V in").

The trunk from the power box: along the side of the touch probe's posts, past the control board's place, round the outside of the bench screw there, then in between the two posts on that side. Its plug goes into '48 V in' of the T board.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs), [Measuring a cable](rules.md#measuring-a-cable).

![Step 18](18-the-trunk-from-the-power.png)

*Seen from above, the front of the arm at the top.*

### Step 19

- **CAN A, to J1**, CAN, drawn yellow: from the control board (its socket "CAN A") to the T board at J1 (its socket "CAN in").
- **CAN B, to J1**, CAN, drawn yellow: from the control board (its socket "CAN B") to the T board at J1 (its socket "CAN in").
- **CAN C, to J1**, CAN, drawn yellow: from the control board (its socket "CAN C") to the T board at J1 (its socket "CAN in").

The three CAN lines from the control board, on the same way. They end in one 6-pin plug, which goes into 'CAN in' of the T board. The control board itself comes later: until then their three plugs for it lie on its place, each marked with its line.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs), [Measuring a cable](rules.md#measuring-a-cable).

![Step 19](19-the-three-can-lines-from.png)

*Seen from above, the front of the arm at the top.*

### Step 20

- **wrist camera's USB and 5 V, to the shoulder**, USB, drawn orange: from its plug behind the base to the camera's plug at the shoulder, on through the base joint.

The wrist camera's wires as far as the shoulder: four thin ones, with their half of a latching plug on the end that stays behind the base. They lie with the others as far as the bench screw, turn off before it to the base plate's rear corner, and are held there by a strip of tape until that plug is joined. The other end has its contacts on, and no housing yet.

They go in even if no camera is planned, as later the arm would have to come apart for them.

Mind: [Ends that wait](rules.md#ends-that-wait), [Measuring a cable](rules.md#measuring-a-cable).

![Step 20](20-the-wrist-camera-s-wires.png)

*Seen from above, the front of the arm at the top.*

### Step 21

- **trunk, J1 to J2**, 48 V, drawn red: from the T board at J1 (its socket "48 V on") to the T board at J2 (its socket "48 V in"), on through the base joint.
- **CAN A, B and C, J1 to J2**, CAN, drawn yellow: from the T board at J1 (its socket "CAN on") to the T board at J2 (its socket "CAN in"), on through the base joint.

The pieces for the next stretch, to the shoulder. They start at the T board: the three CAN lines, in one 6-pin plug, at 'CAN on', the trunk at '48 V on'. The CAN plug goes in now. The trunk's stays out until its other end has its plug too. Those other ends have to pass the base joint: the trunk's two are bare, the CAN lines' have their contacts on and no housing.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs).

![Step 21](21-the-pieces-for-the-next.png)

*Seen from above, the front of the arm at the top.*

### Step 22

In the hold below the joint, 6 cables:

1. **CAN B, J1 to J2**, CAN, yellow
2. **trunk, J1 to J2**, 48 V, red
3. **CAN C, J1 to J2**, CAN, yellow
4. **CAN A, J1 to J2**, CAN, yellow
5. **earth, to the shoulder bracket**, earth, green
6. **wrist camera's USB and 5 V, to the shoulder**, USB, orange

The hold below the joint. All that goes up is laid from above into the groove of the clamp in the hole, all from the side on which the T board lies: it dips through the hole and stands up at the column. The list above has these cables in the order in which they go in, what lies nearest the column first, so that none has to be pushed in under another. The camera's four wear a thin Teflon sleeve since they were made: it is pushed up, out of the groove, as the clamp has to grip bare wires. Two ties round wires and column, one below the other, and the pull test.

Later the base joint hangs over all this.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [Sleeves in a bore](rules.md#sleeves-in-a-bore), [The pull test](rules.md#the-pull-test).

![Step 22](22-the-hold-below-the-joint.png)

*Seen from the rear.*

### Step 23

Held here with the rest, 3 cables:

1. **earth, to the shoulder bracket**, earth, green
2. **trunk, to J1**, 48 V, red
3. **CAN C, to J1**, CAN, yellow
- **power box's signals**, other, drawn grey: from the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return") to the control board (its socket "power box").
- **hot tool's contact**, other, drawn grey: from the power box (purple on "hot tool's contact, 1", white on "hot tool's contact, 2") to the control board (its socket "watch's outputs").

The hold behind the base: the trunk, the earth wire that goes on and CAN C into the groove of their clamp, in the order of the list above. They lie over the two earth lugs, so pull at each lug once more before. The power box's own earth ends at its lug, just before the clamp: it keeps a small bow there, so that a pull from the bench comes to the clamp first. On top of them the power box's thin wires, round the same corner to the control board's place: the pair of the hot tool's contact, whose contacts wait for the plug they share with the clamp's trial, and the five signals, whose plug is held by a strip of tape until the control board is on. Two ties round all of it, as hard as in the holds beside the joints: each goes down through the slot beside the wires, and a slope below turns its tip out on the control board's side. Pull at the wires from outside, each one by itself, the thin ones on top too: none may move, as this clamp keeps every pull from the bench away from the arm. Outside the plate's edge all ten wires then go into one woven sleeve, 1.5 m long, which opens along its side to let them in. Cut it with a hot tip, or its ends come apart. The two wires with the hot tool's 24 V come into the same sleeve when that tool is built: here at the plate's edge they leave it, past the clamp, and go on to the mast. In the clamp the wires stay bare.

The thin wires go in now even if our own boards come later, as sleeve and clamp would have to come open again for them. And all this before the control board is on: afterwards its edge stands 2 mm beside the clamp, and a new tie's tip has to be fetched up through that gap with a hook of thin wire.

Mind: [Ends that wait](rules.md#ends-that-wait), [Gripping the wires](rules.md#gripping-the-wires).

![Step 23](23-the-hold-behind-the-base.png)

*Seen from above, the front of the arm at the top.*

### Step 24


Plugged in now, laid before:

- **clamp's trial** and **hot tool's contact** into the control board (its socket "watch's outputs"); their other ends are at the clamp and the power box.
- **CAN A, to J1** into the control board (its socket "CAN A"); its other end is at the T board at J1.
- **CAN B, to J1** into the control board (its socket "CAN B"); its other end is at the T board at J1.
- **CAN C, to J1** into the control board (its socket "CAN C"); its other end is at the T board at J1.
- **power box's signals** into the control board (its socket "power box"); its other end is at the power box.

With our own boards: the control board on four printed spacers, 10 mm high, their chamfered end on the metal, over their threads in the plate. An M3 x 20 down through board and spacer into the plate at each, lightly, and without thread glue, which cracks the plastic: so tighten them once more after the first weeks. Then its plugs from the list above, each into the socket with that name printed beside it. The hot tool's contact and the clamp's trial go into one 12-pin housing first, the first into pins 1 and 2, the second into 11 and 12. '9 to 20 V', 'Jetson, serial' and 'triggers' stay empty for now: the supply and the computer come in the next step, the triggers with the cameras.

**Bag 24**

- 4x M3 x 20: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 24](24-with-our-own-boards-the.png)

![Step 24, the wires](24-with-our-own-boards-the-wires.png)

*Seen from above, the front of the arm at the top.*

### Step 25

- **Jetson's serial line**, other, drawn grey: from the Jetson to the control board (its socket "Jetson, serial").
- **Jetson to the watch**, USB, drawn orange: from the Jetson to the control board (its socket "watch, USB to the Jetson").
- **control board's supply**, other, drawn grey: from the Jetson's supply cable to the control board (its socket "9 to 20 V").
- **Jetson's supply**, other, not drawn: from the Jetson's supply cable to the Jetson.
- **UPS's USB**, USB, not drawn: from the Jetson to the UPS's isolator.

With our own boards, the Jetson behind the base plate. Its power brick first, by itself: the meter between the minus of its plug and the earth pin of the mains plug. If they are joined, another brick. The printed tray gets the isolator's cable tie first, through its slots and the groove below: one loop of two 100 mm ties joined end to end. The slots beside the kit's place stay empty. Then it lies flat on the bench, its tongue on the plate, two M3 x 10 from above, lightly and without thread glue, tightened once more after the first weeks. Before anything stands on it, the control board's three cables, from this side: through the gap between tray and plate, round to its plugs, side by side over the clamp there; two ties round them, pushed through the clamp from this side, just above the tray's tongue. A third through the board's two holes, over the plug marked 'watch, USB to the Jetson', which it holds down on the foam pad. Their other ends are finished once the Jetson stands. The meter at the control board's supply plug before that goes in: plus on pins 7 and 8, zero on 1 and 2. The NVMe drive into its slot under the kit's board. Then the kit as it is sold, on its own stand, between the tray's low rims, its sockets to the side where the arm's cables leave the plate; beside it the isolator, in the cable of the UPS, the loop round it pulled tight. What the watch's USB cable is longer than its way, about 90 mm, lies flat under the isolator's loop, in one round bow. The control board's serial line ends in a housing over all 40 bare pins of the Jetson, with contacts in 1, 6, 8 and 10 only and pin 1 marked. Look at it before the Jetson gets power: if a bare pin sticks out beside it, it sits one row off, and 5 V meet our signals. The kit's four USB sockets are all alike: two take the control board's watch and the UPS now, the other two the wrist camera and the front one later, in any order. The USB-C stays free for the mast's camera, as the four sockets are one line, on which no more than two cameras can send. No metal of the computer may touch the arm.

**Bag 25**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 25](25-with-our-own-boards-the.png)

![Step 25, the wires](25-with-our-own-boards-the-wires.png)

*Seen from the rear and the right.*

### Step 26

- **wrist camera's lead**, USB, drawn orange: from the Jetson to its plug behind the base.

Plugged in now, laid before:

- **wrist camera's USB and 5 V, to the shoulder** into its plug behind the base; its other end is at the camera's plug at the shoulder.

The wrist camera's plug, behind the base. First this camera by itself at a computer, its cable still whole: its focus cannot be turned, so its picture has to be sharp as it is, from 75 to 120 mm in front of the lens, where the tools' tips will be. If it is not, it goes back, and nothing is cut. Then, of its own cable only the end with the big USB plug is used, cut to 0.3 m, with the other half of the latching plug on it: the meter from each pin of the USB plug to its pin there, as the page on cables lists them, for the colours in a bought cable prove nothing. The other end, with the small plug that fits the camera, is kept: it is the pattern for the plug made here. The meter from the USB plug's pins to the colours at the cut, and from the same colours to the small plug's pins, and both are written down. Then the printed plate for that plug, onto the base plate's rear corner on the side of the touch probe's posts. First two cable ties through the slots of the place next to the control board, open, as they run below it; its other two places stay empty; then two M3 x 10 from above, lightly and without thread glue, tightened once more after the first weeks: under the touch probe's holder an ordinary short 2.5 mm key gets to one of them then, a long one does not. The two halves are joined and laid onto it, the thin wires towards the base. One tie round the plug, one round the camera's own cable, so that a pull from outside does not reach the thin wires, the heads on top. The thin wires are about 0.1 m longer than their way: what is left over lies in a loop here, not beside the 48 V. The cable goes down over the plate's rear edge to one of the Jetson's four USB sockets.

**Bag 26**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 26](26-the-wrist-camera-s-plug.png)

![Step 26, the wires](26-the-wrist-camera-s-plug-wires.png)

*Seen from the rear and the right.*

## The base joint in the top plate

### Step 27

The base turn's stop screw, M8 x 25, into the bare top plate from below, the side with the round pocket and the grooves. The plate stands with one edge in the vice, between soft jaws: 12 N·m turn a loose plate in the hand.

Its end stands 10 mm out on top, and the shoulder bracket's foot turns 1 mm over it: measure it, and if it stands more than 10.3 mm out take another of the same screws: their lengths differ by a few tenths of a millimetre. Once the joint hangs there no key reaches its head.

**Bag 27**

- 1x M8 x 25: 12 N·m, thread glue on its end.

![Step 27](27-the-base-turn-s-stop.png)

*Seen from below: the part lies turned over.*

### Step 28

- **sensor, base**, other, drawn grey: from the sensor at the base to the T board at J1 (its socket "sensors").
- **mark's sensor, J1**, mark, drawn purple: from the mark's sensor at J1 to the T board at J1, in one plug with **sensor, base**.

The base joint into the top plate from below, twelve M3 x 10 from above. The sockets are in its underside: the stop screw to the front, the CAN sockets and the four with the empty 4-pin plugs are at the rear and the two power sockets on the right. Then its mark's sensor, on the end of its printed plug, into the plate from below, one M3 x 10 through the plug's ear.

With our own boards: the base's one temperature sensor is glued to the plate's underside, beside the joint, where the picture shows it, with a drop of epoxy. It shares its 10-pin plug with the mark's sensor and J1's resistor; the plug hangs down for the T board below.

**Bag 28**

- 12x M3 x 10, base joint to top plate: 2 N·m, thread glue on its end.
- 1x M3 x 10, mark's sensor: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [Temperature sensors](rules.md#temperature-sensors).

![Step 28](28-the-base-joint-into-the.png)

![Step 28, the wires](28-the-base-joint-into-the-wires.png)

*Seen from the front and the right.*

### Step 29

The top plate onto the posts, its stop screw to the front, each post's flat end in its groove, four M8 x 25. The wires that stand up at the column are bent aside and stay below: they come up through the joint in the next step..

The plate fits four ways and only this one is right.

**Bag 29**

- 4x M8 x 25: 12 N·m, thread glue on its end.

![Step 29](29-the-top-plate-onto-the.png)

*Seen from the front and the right.*

### Step 30

- **J1's CAN**, CAN, drawn yellow: from the T board at J1 (its socket "joint CAN") to J1 (its first CAN socket).

The wires up through the base joint's bore, from below, the top plate sitting on its posts; the picture leaves posts and base plate out. The trunk's two first, then the green one, all three bare; then the thin ones with their contacts on, one behind the other, the camera's four last. The Teflon sleeve on these four stays inside the bore, close to the clamp below. No plug goes on up there yet. Then the base joint's own CAN: one plug goes into J1's first CAN socket, the one nearer the middle, the other, with the slim pliers, into 'joint CAN' of the T board. The second CAN socket gets an empty plug: from here the line goes on by the T board, not by the joint.

Mind: [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 30](30-the-wires-up-through-the.png)

*Seen from below. Some of what is there already is left out.*

### Step 31

All six stop rings of the pack are measured first, though only one goes on here: the outside, and the wall where it is thickest and thinnest. The two most alike are put aside for the shoulder, the thickest place marked on each. One of the others goes over the end of the base's stop screw and is glued to the plate with epoxy, both faces roughened with the file and wiped.

![Step 31](31-all-six-stop-rings-of.png)

*Seen from the front and the right.*
