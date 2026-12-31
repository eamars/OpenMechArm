# The wrist on the forearm, and the forearm's wires

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model d89b9af5ff4f5aa5317556c61f122736 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw | 1 |
| M3 x 20 socket head cap screw, class 12.9 | 6 |
| Crimp contact for GH 1.25 | 2 |
| Resistor 120 Ω, 1 W, with wires | 1 |
| Fuse with wires, 0.125 A quick, for 60 V or more | 1 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 3 |
| Blade fuse MINI, 5 A, 58 V | 4 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Zero pin Ø4 x 60, needle roller, bearing steel
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Slim long-nose pliers, straight, about 200 mm long: 3 mm at the tip, no thicker than 7 mm at 60 mm and 14 mm at 130 mm
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [trunk, J3 to the forearm](cables.md#trunk-j3-to-the-forearm) | 48 V | the T board at J3 (its socket "48 V on") | the forearm board (its socket "48 V in") | 450 mm |
| [CAN B, J3 to the forearm](cables.md#can-b-j3-to-the-forearm) | CAN | the T board at J3 (its socket "CAN on") | the forearm board (its socket "CAN in") | 430 mm |
| [CAN C, J3 to the forearm](cables.md#can-c-j3-to-the-forearm) | CAN | the T board at J3 (its socket "CAN on") | the forearm board (its socket "CAN in") | 440 mm |
| [wrist camera's USB, elbow to the forearm](cables.md#wrist-cameras-usb-and-5-v-elbow-to-the-forearm) | USB | the camera's plug at the elbow | the plug beside the forearm board | 490 mm |
| [wrist camera's 5 V, elbow to the forearm](cables.md#wrist-cameras-usb-and-5-v-elbow-to-the-forearm) | USB | the camera's plug at the elbow | the plug beside the forearm board | 490 mm |
| [earth, to the forearm](cables.md#earth-to-the-forearm) | earth | the earth lug on the upper arm | the earth lug on the forearm | 620 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

What goes through one joint together is drawn here laid out flat, at one scale, each wire as thick as it is beside the others. Those with a length to cut are made for this page, the others came with an earlier one. Mark each with a strip of tape where its ties will sit: that shows later whether it lies as it should. What the bar of a hold does not cover goes by that hold. The distances are along the wire from its finished end, to the nearest 5 mm. What a length to cut has over the three together is for its two ends, half at each: to strip, and to try once more. No tie goes on here: a strand tied together cannot twist in the joint.

![The strand through J3, laid out flat](strand-j3.png)

*The strand through J3: all of it is in at step 77.*

### Step 76

The wrist onto the forearm as one piece. Its wires are held back over the wrist meanwhile, and the printed arm behind J4 goes ahead over the bar, past the board's cut-out. Then the wall's tongue between the fork's two sides, where it carries the wrist, and six screws, thread glue on them, 2 N·m. Prop the forearm from below while pushing. With J5 a quarter turn aside a driver with a 100 mm bit reaches three of them. For the other three J5 is driven to the other side, the bench lead still on as for J5 before, in its second power socket. The prop stays until all six are in. Then J5 to its zero, the power off, the leads out, the empty plugs back on. A dummy joint is turned by hand.

**Bag 76**

- 6x M3 x 20: 2 N·m, thread glue on its end.

Mind: [Turning a joint](rules.md#turning-a-joint).

![Step 76](76-the-wrist-onto-the-forearm.png)

*Seen from the front and the right.*

### Step 77

- **trunk, J3 to the forearm**, 48 V, drawn red: from the T board at J3 (its socket "48 V on") to the forearm board (its socket "48 V in").
- **CAN B and C, J3 to the forearm**, CAN, drawn yellow: from the T board at J3 (its socket "CAN on") to the forearm board (its socket "CAN in").
- **wrist camera's USB and 5 V, elbow to the forearm**, USB, drawn orange: from the camera's plug at the elbow to the plug beside the forearm board.
- **earth, to the forearm**, earth, drawn green: from the earth lug on the upper arm to the earth lug on the forearm.

The wires through the elbow. Until now none could go through it, as the pin that centres the forearm was in its bore. They go in from the upper arm's side, their front ends first, which are bare or have only their contacts: the trunk's two and the green one, then the thin ones, the camera's four last, whose Teflon sleeve stays inside the bore. Their other ends have their plugs and their lug already and are held there by a strip of tape, until the elbow's T board comes. Out of the elbow they all turn towards J4.

Mind: [Ends that wait](rules.md#ends-that-wait), [Measuring a cable](rules.md#measuring-a-cable), [Sleeves in a bore](rules.md#sleeves-in-a-bore).

![Step 77](77-the-wires-through-the-elbow.png)

*Seen from the right.*

### Step 78

In the hold at the elbow's end, 5 cables:

1. **earth, to the forearm**, earth, green
2. **CAN C, J3 to the forearm**, CAN, yellow
3. **wrist camera's USB and 5 V, elbow to the forearm**, USB, orange
4. **trunk, J3 to the forearm**, 48 V, red
5. **CAN B, J3 to the forearm**, CAN, yellow

The hold on the forearm at the elbow's end, for all that comes out of the elbow. The list above has the wires in the order in which they go in: what lies nearest the groove's floor first, so that none has to be pushed in under another. The groove is open on the side away from the bar. J3 stands at its zero: the zero pin goes in once more, as a check, and comes out. The clamp's two ties, and the pull test.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 78](78-the-hold-on-the-forearm.png)

*Seen from the right.*

### Step 79


Plugged in now, laid before:

- **wrist camera's USB and 5 V** into the plug beside the forearm board; its other end is at the camera.
- **trunk, J3 to the forearm** into the forearm board (its socket "48 V in"); its other end is at the T board at J3.
- **CAN B and C, J3 to the forearm** into the forearm board (its socket "CAN in"); their other ends are at the T board at J3.
- **wrist camera's USB and 5 V, elbow to the forearm** into the plug beside the forearm board; its other end is at the camera's plug at the elbow.

The ends of what came through the elbow. The trunk gets its 48 V plug here, soldered on as [Ends made at the arm](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) says, 100 mm behind the hold's last tie. The two CAN pairs go into one 6-pin housing, into pins 3 to 6; 1 and 2 stay empty, as CAN A ends at the elbow. The camera's four go into their half of the latching plug. The meter through every one of them, plus to plus and minus to minus above all. Then into the board's edge towards the elbow: 'CAN in' above, with the slim pliers, '48 V in' below it. What the trunk is longer lies beside the board in one flat loop, as drawn, and a cable tie holds both its legs, within 30 mm of the plug. The two halves of the camera's plug are joined below that, beside the board, and a tie round the plug and the hold's foot keeps it there. Without a camera they are joined all the same.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [30 mm to spare](rules.md#30-mm-to-spare).

![Step 79](79-the-ends-of-what-came.png)

*Seen from the right.*

### Step 80


Plugged in now, laid before:

- **earth, to the wrist bracket 1** and **earth, to the forearm** into the earth lug on the forearm; their other ends are at the earth lug on wrist bracket 1 and the earth lug on the upper arm.

The earth's two lugs on the forearm, one on the other in a V, under one M3 x 10, near the end wall: that of the wire from the elbow, which runs along the lower part of the board and is crimped on only now, and that of the wire to the wrist, which has had its own since the bench. So the wrist comes off one day without a cut wire.

**Bag 80**

- 1x M3 x 10: 0.45 N·m, thread glue on its end.

Mind: [An earth lug](rules.md#an-earth-lug).

![Step 80](80-the-earth-s-two-lugs.png)

*Seen from the right.*

### Step 81


Plugged in now, laid before:

- **48 V, to J5** into the forearm board (its socket "J5"); its other end is at J5.
- **48 V, to J6** into the forearm board (its socket "J6"); its other end is at J6.
- **tool's 48 V, to the plug behind J6** into the forearm board (its socket "tool 48 V"); its other end is at the plug behind J6.
- **tool's CAN, to the plug behind J6** and **tool present, to the plug behind J6** into the forearm board (its socket "tool CAN"); their other ends are at the plug behind J6.
- **48 V, to J4** into the forearm board (its socket "J4"); its other end is at J4.
- **CAN B, to J4** into the forearm board (its socket "wrist CAN"); its other end is at J4.

The wrist's plugs into the forearm board. Along its upper edge, from the elbow's end: J5's 48 V, J6's, and J4's at the corner. The three fit each other's sockets: each by its flag. Changed over they harm nothing, as each has a fuse of the same kind; the trunk never goes there, or everything hangs on one such fuse. Along its lower edge, after the sensors: the tool's 48 V, the only power plug whose half has bare pins, the tool's line with 5 pins, the wrist's CAN with 3. The tool's power plug does not snap in: a cable tie goes down through one of the two slots beside it, up through the other, and closes over the plug between its two wires. The socket named 'shell', with 11 pins, is for the skin, and the one named 'camera', with 2, stays empty: no camera on the arm has a trigger. J4's two cables pass the hold behind J4 on the outside.

Mind: [Power plugs](rules.md#power-plugs).

![Step 81](81-the-wrist-s-plugs-into.png)

*Seen from the right.*

### Step 82

The forearm board's four fuses. First the meter on its beeper, while the trunk's other end is still in no socket, on the upper arm's side: from the board's hole '48 V' to its hole '0 V'. It may chirp once, as capacitors fill, but not go on. Then the fuses by hand into their holders at the board's upper edge, 5 A in each: the tool, J5, J4, J6. Never a larger one: it does not blow before the one in the power box, and then the whole arm is without power.
