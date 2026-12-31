# The shoulder and the upper arm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model ec6c5d751c3efca16d1a48a3d6c72d47 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Plug that holds the mark's sensor, J2 | 1 | Printed standing on its ear with a brim, and support from the bed under the ear's thin part. It presses the sensor flat against the metal at the hole's end. No glue |
| Wire saddle above the base joint | 1 | Printed standing on the end where its groove is highest, no support. The bare wires bend over its nose. It only guides them: they are tied behind the turn that follows |
| Wire clamp of the base joint's wires on the shoulder bracket | 1 | Printed standing on its rear end, no support. Two cable ties, which a hand reaches from the side |
| Plug that holds the mark's sensor, J3 | 1 | Printed standing on its ear with a brim, and support from the bed under the ear's thin part. It presses the sensor flat against the metal at the hole's end. No glue |
| Post for the wrist camera's plug at the shoulder | 1 | Printed lying on its side, no support. A cable tie holds the plug to it |
| Carrier of the shoulder's T board, with the wire clamp at the joint's bore | 1 | Printed lying, the board's side up, with support from the bed under its frame. Two pads on it press on the joint's back. The board's two M3 x 10 cut their thread into it |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| Shoulder bracket | 1 | CNC, 6061-T651, as machined |
| Disc magnet Ø5 x 3, N35 or stronger, magnetised through its thickness | 2 | bought |
| Magnetic sensor TI DRV5055A4, in the case with three legs (LPG) | 2 | bought |
| Joint motor, 90 mm, gear ratio 101, with brake | 1 | bought |
| Upper arm, 404 x 96 x 38, with its pad and two stop keys | 1 | CNC, 6061-T651, as machined |
| Polyurethane ring Ø30 x 7.5, hole Ø8, 95 Shore A | 2 | bought |
| T board, three alike | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw, class 12.9 | 12 |
| M3 x 10 socket head cap screw | 12 |
| M3 x 25 socket head cap screw, class 12.9 | 30 |
| M8 x 25 socket head cap screw, class 12.9 | 2 |
| M8 x 40 socket head cap screw, class 12.9 | 1 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 7 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Power plug, two pins | 2 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Bench vice with jaws 100 mm wide, and soft jaws
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Isopropanol, 250 ml or more, and lint-free cloth
- Paint marker, fine tip, white or yellow
- Zero pin Ø4 x 60, needle roller, bearing steel
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Slim long-nose pliers, straight, about 200 mm long: 3 mm at the tip, no thicker than 7 mm at 60 mm and 14 mm at 130 mm
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Crimping tool for JST GH contacts, 26 to 30 AWG
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Pin gauges Ø12.97, 12.95 and 12.93, 50 long, hardened steel, one of each
- Files, flat and half-round, second cut
- Metal strip, 0.5 mm thick, 8 mm wide, 0.1 m or longer, brass or soft steel
- Epoxy for metal, two parts, without solvent, holds at 100 °C

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [mark's sensor, J2](cables.md#marks-sensor-j2) | mark | the mark's sensor at J2 | the T board at J2 (its socket "sensors") | 180 mm |
| [tap to J1](cables.md#tap-to-j1) | 48 V | the T board at J1 (its socket "48 V joint") | J1 (its first power socket) | 210 mm |
| [earth, to the upper arm](cables.md#earth-to-the-upper-arm) | earth | the earth lug on the shoulder bracket | the earth lug on the upper arm | 370 mm |
| [mark's sensor, J3](cables.md#marks-sensor-j3) | mark | the mark's sensor at J3 | the T board at J3 (its socket "sensors") | 280 mm |
| [tap to J2](cables.md#tap-to-j2) | 48 V | the T board at J2 (its socket "48 V joint") | J2 (its first power socket) | 170 mm |
| [J2's CAN](cables.md#j2s-can) | CAN | the T board at J2 (its socket "joint CAN") | J2 (its first CAN socket) | 200 mm |
| [sensors, shoulder](cables.md#sensors-shoulder) | other | the two temperature sensors | the T board at J2 (its socket "sensors") | 100 mm and 200 mm, their own wires |
| [trunk, J2 to J3](cables.md#trunk-j2-to-j3) | 48 V | the T board at J2 (its socket "48 V on") | the T board at J3 (its socket "48 V in") | 460 mm |
| [CAN A, J2 to J3](cables.md#can-a-j2-to-j3) | CAN | the T board at J2 (its socket "CAN on") | the T board at J3 (its socket "CAN in") | 540 mm |
| [CAN B, J2 to J3](cables.md#can-b-j2-to-j3) | CAN | the T board at J2 (its socket "CAN on") | the T board at J3 (its socket "CAN in") | 540 mm |
| [CAN C, J2 to J3](cables.md#can-c-j2-to-j3) | CAN | the T board at J2 (its socket "CAN on") | the T board at J3 (its socket "CAN in") | 550 mm |
| [wrist camera's USB, shoulder to elbow](cables.md#wrist-cameras-usb-and-5-v-shoulder-to-elbow) | USB | the camera's plug at the shoulder | the camera's plug at the elbow | 370 mm |
| [wrist camera's 5 V, shoulder to elbow](cables.md#wrist-cameras-usb-and-5-v-shoulder-to-elbow) | USB | the camera's plug at the shoulder | the camera's plug at the elbow | 360 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J2, laid out flat](strand-j2.png)

*The strand through J2: all of it is in at step 45.*

### Step 32

The shoulder's two stop screws, M8 x 25, into the bare shoulder bracket from the side its foot is on, that foot in the vice between soft jaws. Their ends stand 8 mm out on the other side, where the upper arm comes.

**Bag 32**

- 2x M8 x 25: 8 N·m, thread glue on its end: less than every other M8, as a hit bends these two the most.

![Step 32](32-the-shoulder-s-two-stop.png)

*Seen from the front and the left.*

### Step 33

- **mark's sensor, J2**, mark, not drawn: from the mark's sensor at J2 to the T board at J2 (its socket "sensors").

The shoulder bracket onto the base joint, fourteen screws. It fits on in sixteen ways: right is the one that brings its upright nearest to the arm's left side, its foot reaching to the right, so that the base joint has only a few degrees to turn to its zero. The shoulder joint will lie over the screws. Four stand under the upright, two of them with only 89 mm above their heads: the low torque wrench with its short 2.5 mm bit for those four; the driver for the other ten. The wrench cannot be set below 2 N·m, so in the first two rounds it draws the four only lightly, well before it clicks. Now the base joint to its zero, before its own 48 V plug is on, so that nothing else on the arm is live. The bench lead's power plug goes into J1's first power socket, with the empty plug on the second; the service lead into the service socket, whose empty plug is off meanwhile. The zero pin goes in from above, through the only small slot in the bracket's foot, in its rear corner on the right, into the round hole of the top plate. Then the power off, the leads out, and the service socket's empty plug back in. J1's magnet is glued into the bracket's stop dog before that, and J2's sensor sits in the upright on its printed plug, one M3 x 10 through the plug's ear; its three wires, with their contacts on, hang over the top of the upright until the shoulder's T board is there.

**Bag 33**

- 1x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 14x M3 x 25: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint), [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

![Step 33](33-the-shoulder-bracket-onto-the.png)

*Seen from the front and the right.*

### Step 34

- **tap to J1**, 48 V, drawn red: from the T board at J1 (its socket "48 V joint") to J1 (its first power socket).

Plugged in now, laid before:

- **sensor, base** and **mark's sensor, J1** into the T board at J1 (its socket "sensors"); their other ends are at the sensor at the base and the mark's sensor at J1.

J1's 48 V: its tap from '48 V joint' of the T board into J1's first power socket, the one nearer the rear, from the front with the slim pliers. The plug's wire lies on the ear of the clamp in the base plate, and the tie that waits there closes round both, from outside. J1's second power socket keeps its empty plug, as its pins are live from now on.

With our own boards the 10-pin plug, with the mark's sensor, the temperature sensor and J1's resistor in it, goes into the T board now, from between the posts.

Mind: [Power plugs](rules.md#power-plugs), [The T board's plugs](rules.md#the-t-boards-plugs).

![Step 34](34-j1-s-48-v-its.png)

*Seen from the front and the right. Some of what is there already is left out.*

### Step 35

In the clamp beside it, 6 cables:

1. **earth, to the shoulder bracket**, earth, green
2. **wrist camera's USB and 5 V, to the shoulder**, USB, orange
3. **CAN A, J1 to J2**, CAN, yellow
4. **CAN C, J1 to J2**, CAN, yellow
5. **trunk, J1 to J2**, 48 V, red
6. **CAN B, J1 to J2**, CAN, yellow

In front of the base joint's bore two printed pieces, one that guides the wires and one that grips them. First the saddle: lift the wires, and set it down into the foot's slot beside them. They bend over its nose and climb on in its groove, in the order of the first list above. Two M3 x 10 through its ears, without thread glue. It only guides, so no tie here. Then the clamp, into the trough of the foot beside the saddle, from the foot's right edge. Two ties go through its slots before, open, as none gets through once it lies there. Two M3 x 10 through its ear into that edge, without thread glue and gently, as only 1 mm of metal stands beside the threads. The wires turn to the right there, into its groove, which is open at the top, in the order of the second list. The two ties round them, and the pull test. Past the clamp the wires hang down over the foot's edge. Once the shoulder joint is in, no hand gets to the saddle; the ties of the clamp can still be changed from the side.

**Bag 35**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [At its zero](rules.md#at-its-zero), [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Before it is hidden](rules.md#before-it-is-hidden).

![Step 35](35-in-front-of-the-base.png)

![Step 35, the wires](35-in-front-of-the-base-wires.png)

*Seen from the front and the right.*

### Step 36


Plugged in now, laid before:

- **trunk, J1 to J2** into the T board at J1 (its socket "48 V on"); its other end is at the T board at J2.

The ends of the wires that came through the base joint, now, while there is still room round them. The trunk gets its 48 V plug here, soldered on as [Ends made at the arm](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) says, 170 mm behind the clamp's last tie: its board will sit at the rear, on the other side of the shoulder joint's bore. The three CAN pairs go into one 6-pin housing, the camera's four into their half of the latching plug, each wire into the pin that [the page on cables](cables.md) gives, until it clicks. The meter through every one of them. Only when the trunk's plus and minus are right at both ends does its plug at the base go into '48 V on' of the T board.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Crimping a GH contact](rules.md#crimping-a-gh-contact).

### Step 37

- **earth, to the upper arm**, earth, drawn green: from the earth lug on the shoulder bracket to the earth lug on the upper arm, on through the shoulder joint.

Plugged in now, laid before:

- **earth, to the shoulder bracket** into the earth lug on the shoulder bracket; its other end is at the earth lug on the base plate.

The earth's two lugs onto the right edge of the shoulder bracket's foot, at its front end, one on the other in a V, under one M3 x 10: that of the wire that came through the base joint, crimped on only now, and that of the wire that goes on to the upper arm. That one keeps its other end bare.

**Bag 37**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 37](37-the-earth-s-two-lugs.png)

*Seen from the right.*

### Step 38

The shoulder joint into the upright from the arm's right, where it lies over the foot, screws from the left. The wires past the clamp are held aside. Its CAN sockets and the four with the empty plugs to the front of the arm, its two power sockets below its bore: the screws fit the other ways too, and only this one is right.

**Bag 38**

- 12x M3 x 10: 2 N·m, thread glue on its end.

Mind: [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 38](38-the-shoulder-joint-into-the.png)

*Seen from the front and the right.*

### Step 39

The elbow's stop screw, M8 x 40, into the upper arm from its outer face, the arm in the vice between soft jaws. Its head disappears in the recess, its end stands 18.5 mm out of the inner face.

**Bag 39**

- 1x M8 x 40: 12 N·m, thread glue on its end.

![Step 39](39-the-elbow-s-stop-screw.png)

*Seen from the front and the left.*

### Step 40

- **mark's sensor, J3**, mark, not drawn: from the mark's sensor at J3 to the T board at J3 (its socket "sensors").

The two rings put aside, and the two places on the bracket where they will sit, are roughened with the file and wiped. The rings go over the ends of the shoulder's stop screws, the mark of each towards the joint's axis, not glued yet. The upper arm onto the shoulder joint: its pad on the joint's output, each of its two keys between the two rings, screws from outside. The thick centring pin, a plain pin gauge 50 mm long, goes through the arm's hole into the joint's bore and centres the arm until all screws are tight. There are three, 12.97, 12.95 and 12.93 mm thick: the largest that slides into the joint's bore by hand is taken, tried before the arm is on. Tape round its last 4 mm stops it, and by that end it is pulled out again. J2's magnet is glued into the arm's stop dog before that, and J3's sensor sits in the arm on its printed plug, one M3 x 10 through the plug's ear; its three wires, with their contacts on, are held by a strip of tape on the arm's outer face until the elbow's T board is there.

**Bag 40**

- 1x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 16x M3 x 25: 2 N·m, thread glue on its end.

Mind: [Ends that wait](rules.md#ends-that-wait), [Faces at a joint](rules.md#faces-at-a-joint), [Screws into a joint](rules.md#screws-into-a-joint).

![Step 40](40-the-two-rings-put-aside.png)

*Seen from the front and the left.*

### Step 41

Are both rings met together? That is felt with a piece of the 0.5 mm strip, cut 20 mm long, and a piece of paper as large, each with a tail of tape to hold it by. The shoulder joint on the bench lead, its brake opened by command, somebody holding the arm all the time; a dummy joint has no brake to open. The arm is turned to a hand's breadth before one end of its travel. The metal piece is laid on the flat of the one key, where that will meet its ring, half of it standing out; the paper on the other key in the same way. Then the arm is pushed gently by hand until it stops. Right is: the metal is held fast. Now metal and paper change places, and again it has to be the metal that is held. The same two tries at the other end of the travel. If once the metal is loose and the paper held, the ring at the paper is met too early. It is turned on its screw, or another one taken: the screw comes out to the right, the ring sideways out of the gap, and the screw goes back with new thread glue. When all four tries are right, the arm is turned away from both rings, each ring is pushed 1 mm off the bracket, epoxy goes under it from the side, and it is pushed back. Then the shoulder joint to its zero, while all its sockets are still free, somebody holding the arm, until the zero pin goes through shoulder bracket and upper arm; and the leads off. All of this again whenever the upper arm has been off.

Mind: [At its zero](rules.md#at-its-zero), [Turning a joint](rules.md#turning-a-joint).

### Step 42

- **tap to J2**, 48 V, drawn red: from the T board at J2 (its socket "48 V joint") to J2 (its first power socket).
- **J2's CAN**, CAN, drawn yellow: from the T board at J2 (its socket "joint CAN") to J2 (its first CAN socket).
- **sensors, shoulder**, other, drawn grey: from the two temperature sensors to the T board at J2 (its socket "sensors").

J2's sockets. The CAN plug into the first of the two CAN sockets, the one nearer the middle, an empty plug into the second. The tap's plug into the first power socket, an empty one onto the second, as its pins are live. The other ends of both cables, their plugs on, are held by a strip of tape until the T board is there.

With our own boards a temperature sensor first, the second of the shoulder's two, glued to the shoulder bracket beside the joint, at the rear, where the picture shows it: the T board and its wires hide the place later.

Mind: [Ends that wait](rules.md#ends-that-wait), [Temperature sensors](rules.md#temperature-sensors).

![Step 42](42-j2-s-sockets-the-can.png)

*Seen from the rear and the right.*

### Step 43

The post for the wrist camera's plug, printed, onto the right edge of the shoulder bracket's foot, between the clamp of the wires from the base and the two earth lugs: one M3 x 10 from the right, lightly and without thread glue, the post held upright while it is tightened.

**Bag 43**

- 1x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 43](43-the-post-for-the-wrist.png)

*Seen from the rear and the right.*

### Step 44

- **trunk, J2 to J3**, 48 V, drawn red: from the T board at J2 (its socket "48 V on") to the T board at J3 (its socket "48 V in"), on through the shoulder joint.
- **CAN A, B and C, J2 to J3**, CAN, drawn yellow: from the T board at J2 (its socket "CAN on") to the T board at J3 (its socket "CAN in"), on through the shoulder joint.
- **wrist camera's USB and 5 V, shoulder to elbow**, USB, drawn orange: from the camera's plug at the shoulder to the camera's plug at the elbow, on through the shoulder joint.

The pieces for the next stretch, to the elbow. They start at the T board and at the camera's plug, which come later: until then these ends, with their plugs on, are held by a strip of tape on the bracket behind the joint. The ends that go through the shoulder joint are like those at the base: the trunk's bare, the thin ones' with their contacts and no housing.

Mind: [Ends that wait](rules.md#ends-that-wait), [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 44](44-the-pieces-for-the-next.png)

*Seen from the rear and the right.*

### Step 45

In the hold behind the shoulder joint, 6 cables:

1. **wrist camera's USB and 5 V, shoulder to elbow**, USB, orange
2. **CAN B, J2 to J3**, CAN, yellow
3. **CAN C, J2 to J3**, CAN, yellow
4. **trunk, J2 to J3**, 48 V, red
5. **earth, to the upper arm**, earth, green
6. **CAN A, J2 to J3**, CAN, yellow

The hold behind the shoulder joint. It is part of the printed carrier for the T board, which goes onto the right edge of the bracket's foot, from the right, two M3 x 10, without thread glue and gently, as only 1 mm of metal stands beside the threads. Its two pads then lie on the joint's back. What is there already stays outside of it: the wires from the base, which come up in front of it, and J2's tap and CAN. The hold at the bore is a round groove, open to the front: the wires for the upper arm are laid into it from there, in the order of the list above, the green one up from its lug, and go through the joint and the arm, the trunk's two and the green one first, then the thin ones. The camera's Teflon sleeve stays inside the bore. Two ties, through the slots behind the groove, close it. The pull test there.

**Bag 45**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [At its zero](rules.md#at-its-zero), [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 45](45-the-hold-behind-the-shoulder.png)

![Step 45, the wires](45-the-hold-behind-the-shoulder-wires.png)

*Seen from the rear and the right.*

### Step 46


Plugged in now, laid before:

- **wrist camera's USB and 5 V, to the shoulder** into the camera's plug at the shoulder; its other end is at its plug behind the base.
- **trunk, J1 to J2** into the T board at J2 (its socket "48 V in"); its other end is at the T board at J1.
- **CAN A, B and C, J1 to J2** into the T board at J2 (its socket "CAN in"); their other ends are at the T board at J1.
- **mark's sensor, J2** and **sensors, shoulder** into the T board at J2 (its socket "sensors"); their other ends are at the mark's sensor at J2 and the two temperature sensors.
- **tap to J2** into the T board at J2 (its socket "48 V joint"); its other end is at J2.
- **J2's CAN** into the T board at J2 (its socket "joint CAN"); its other end is at J2.
- **CAN A, B and C, J2 to J3** into the T board at J2 (its socket "CAN on"); their other ends are at the T board at J3.
- **wrist camera's USB and 5 V, shoulder to elbow** into the camera's plug at the shoulder; its other end is at the camera's plug at the elbow.

With our own boards: the shoulder's T board onto its carrier from the right, its parts to the right, tilted as the picture shows it, two M3 x 10, which cut their own thread into the plastic: no thread glue, and only until the board lies firm. Not before the hold at the bore is closed: the plugs' wires lie over it. Then its plugs. Into the edge that looks up to the front what comes from the base, '48 V in' and 'CAN in', and the 10-pin plug, into whose housing the mark's sensor, the two temperature sensors and J2's resistor go now. Into the edge opposite, which looks down to the rear, J2's tap and 'CAN on'. '48 V on', beside the tap, stays empty until the wire that belongs there has its other plug, at the elbow. Into the edge that looks up to the rear J2's CAN. The first temperature sensor hangs free above the board, glued to nothing: it feels the air. A cable tie holds J2's power plug, within 30 mm of it, round its two wires and the trunk's beside them, another the trunk from the base and the three CAN pairs beside it, where they go up in front of the joint. Last the two halves of the wrist camera's plug, in front, below the joint's CAN sockets, and a cable tie round them and their post, in its two notches: round the upper half, as the lower one has the latch's lever.

**Bag 46**

- 2x M3 x 10, T boards and the clamp's board, into their printed carriers: by hand until the head sits, no thread glue: they cut their thread into plastic, which gives, and which thread glue cracks.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs), [Power plugs](rules.md#power-plugs), [Temperature sensors](rules.md#temperature-sensors).

![Step 46](46-with-our-own-boards-the.png)

![Step 46, the wires](46-with-our-own-boards-the-wires.png)

*Seen from the right.*
