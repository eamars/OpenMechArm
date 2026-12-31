# The upper arm's wires

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model ccba7a2e7ad2797e96ce40413f559c14 -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Wire clamp at the upper arm's shoulder end | 1 | Printed standing on its foot, no support. Two cable ties |
| Wire clamp behind the elbow joint | 1 | Printed lying on its side, no support. Two cable ties |
| Carrier of the elbow's T board | 1 | Printed lying on its feet, no support. The board's two M3 x 10 cut their thread into it |
| Skin, upper arm: band, shoulder end | 1 | Printed lying flat, no support |
| Skin, upper arm: band, elbow end | 1 | Printed lying flat, no support |
| Skin, upper arm: frame, shoulder end | 1 | Printed lying flat, no support. Two inserts |
| Skin, upper arm: frame, elbow end | 1 | Printed lying flat, with a little support under one block. Two inserts |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| T board, three alike | 1 | own board |

## Hardware

| Name | Quantity |
| --- | --- |
| M3 x 10 socket head cap screw | 27 |
| Cable tie, 2.5 mm wide, at most 1.1 mm thick, 100 mm long | 7 |
| Temperature sensor NTC 100 kΩ (B 3950), 1 %, small bead on two wires, 0.3 m | 2 |
| Threaded insert M3, for a soldering iron: outside Ø5, 4 long | 4 |
| Power plug, two pins | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Epoxy for metal, two parts, without solvent, holds at 100 °C
- Isopropanol, 250 ml or more, and lint-free cloth
- Cloth tape for wire looms, polyester, 9 to 19 mm wide, for 125 °C or more
- Crimping tool for ring lugs of 0.5 to 1.5 mm²
- Multimeter with a beeper and a range for capacitors up to 1000 µF, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Zero pin Ø4 x 60, needle roller, bearing steel
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Thread glue, medium strength, 10 ml
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Soldering iron with a set temperature, 60 W or more, chisel tip 2 to 3 mm, with a stand and 2 m of lead or more
- Solder with flux core, 0.8 mm, 100 g
- Crimping tool for JST GH contacts, 26 to 30 AWG
- Heat-shrink sleeve, Ø2 to 6, mixed
- Hot-air gun

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [sensors, upper arm](cables.md#sensors-upper-arm) | other | the two temperature sensors | the T board at J3 (its socket "sensors") | 100 mm and 240 mm, their own wires |
| [tap to J3](cables.md#tap-to-j3) | 48 V | the T board at J3 (its socket "48 V joint") | J3 (its first power socket) | 210 mm |
| [J3's CAN](cables.md#j3s-can) | CAN | the T board at J3 (its socket "joint CAN") | J3 (its first CAN socket) | 260 mm |

In the pictures the wires lie as they do on the finished arm, each as thick as it is and, where it lies by itself, in its own colour; a twisted pair is one round wire in the colour of its signal. The small bows beside plugs and lugs are the [30 mm to spare](rules.md#30-mm-to-spare). A label with numbers has the wires in the order of the list above it, not in the order in which they lie in the picture. What hides a wire lets it show through, pale. Wires of earlier steps are drawn in outline only. A wire has its place in the picture also while it still waits for its board: the board or the plug that takes it later stands there already, as a pale outline, as does what would hide a plug from you, and the label at the wire's end names its socket and the step. Each label begins with the name printed beside the socket. A cable is named by where it goes. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. The length to cut is that of the cable as it lies here, 3 % and 5 mm more than its taut way, and more where a bend asks for it; with [30 mm to spare](rules.md#30-mm-to-spare) at nearly every plug and lug, and with its two ends, up to the next 10 mm.

![What the colours mean](wire-colours.png)

### Step 83

Held here with the rest, 6 cables:

1. **earth, to the upper arm**, earth, green
2. **CAN A, J2 to J3**, CAN, yellow
3. **CAN B, J2 to J3**, CAN, yellow
4. **trunk, J2 to J3**, 48 V, red
5. **CAN C, J2 to J3**, CAN, yellow
6. **wrist camera's USB and 5 V, shoulder to elbow**, USB, orange
- **sensors, upper arm**, other, drawn grey: from the two temperature sensors to the T board at J3 (its socket "sensors").

Plugged in now, laid before:

- **earth, to the upper arm** and **earth, to the forearm** into the earth lug on the upper arm; their other ends are at the earth lug on the shoulder bracket and the earth lug on the forearm.

The wires on the upper arm's outer face, as they come out of the shoulder joint and go on towards the elbow. The printed clamp at the shoulder's end, by two M3 x 10; two ties through its slots, still open. Into its groove go all the wires that come out of the joint, in the order of the list above; the two ties, the pull test. From there they run between the two rows of threads to the elbow, where they hang until the next step. Beside them the earth's two lugs, one on the other in a V, under one M3 x 10: that of the wire that came through the shoulder joint, crimped on only now, and that of the wire that goes on through the elbow, which has its own already.

With our own boards two temperature sensors first, on one plug, glued to the bar: the one cut to 100 mm at the shoulder's end, as the T board's plug for them will sit on that side, the one with the longer wire at the elbow's. Together they tell the bar's length as it warms.

**Bag 83**

- 2x M3 x 10, wire clamp (its length is not settled yet): by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 1x M3 x 10, earth lug (its length is not settled yet): 0.45 N·m, thread glue on its end.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [An earth lug](rules.md#an-earth-lug), [At its zero](rules.md#at-its-zero), [Temperature sensors](rules.md#temperature-sensors).

![Step 83](83-the-wires-on-the-upper.png)

![Step 83, the wires](83-the-wires-on-the-upper-wires.png)

*Seen from the left.*

### Step 84


Plugged in now, laid before:

- **trunk, J2 to J3** into the T board at J2 (its socket "48 V on"); its other end is at the T board at J3.

The ends of what came along the upper arm. The trunk gets its 48 V plug here, soldered on as [Ends made at the arm](ends-made-at-the-arm.md#a-48-v-plug-soldered-on) says, the three CAN pairs go into one 6-pin housing, the camera's four into their half of the latching plug, each wire into the pin that [the page on cables](cables.md) gives. The meter through every one of them. Only when the trunk's plus and minus are right at both ends does its plug at the shoulder go into '48 V on' of the T board there.

Mind: [Measuring a cable](rules.md#measuring-a-cable), [Crimping a GH contact](rules.md#crimping-a-gh-contact).

### Step 85

In the hold behind the elbow joint, 5 cables:

1. **trunk, J3 to the forearm**, 48 V, red
2. **CAN B, J3 to the forearm**, CAN, yellow
3. **wrist camera's USB and 5 V, elbow to the forearm**, USB, orange
4. **CAN C, J3 to the forearm**, CAN, yellow
5. **earth, to the forearm**, earth, green

The hold behind the elbow joint: the printed clamp behind its bore, two M3 x 10 into the arm, without thread glue; two ties through its slots, still open. Into its groove go all the wires that go through the elbow, in the order of the list above. The trunk and the two CAN lines come from the T board's place, from outside, round and in with the others. The zero pin goes in once more, as a check, and comes out; the two ties, and the pull test.

**Bag 85**

- 2x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Gripping the wires](rules.md#gripping-the-wires), [The pull test](rules.md#the-pull-test), [At its zero](rules.md#at-its-zero).

![Step 85](85-the-hold-behind-the-elbow.png)

![Step 85, the wires](85-the-hold-behind-the-elbow-wires.png)

*Seen from the left.*

### Step 86

- **tap to J3**, 48 V, drawn red: from the T board at J3 (its socket "48 V joint") to J3 (its first power socket).
- **J3's CAN**, CAN, drawn yellow: from the T board at J3 (its socket "joint CAN") to J3 (its first CAN socket).

J3's sockets. The CAN plug into the first of the two CAN sockets, an empty plug into the second. The tap's plug into the first power socket, an empty one onto the second, as its pins are live. The other ends of both cables, their plugs on, are held by a strip of tape until the T board is there. Then one tie round the tap's two wires and the bundle that lies along the arm, where the picture shows it: it holds the power plug.

Mind: [Ends that wait](rules.md#ends-that-wait), [Power plugs](rules.md#power-plugs).

![Step 86](86-j3-s-sockets-the-can.png)

*Seen from the left.*

### Step 87

With our own boards: the printed carrier of the elbow's T board, one piece, like a bridge over the wires on the upper arm: four M3 x 10 into the bar, without thread glue. The board will hide the wires, so before it each is pulled and measured once more..

**Bag 87**

- 4x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

Mind: [Before it is hidden](rules.md#before-it-is-hidden).

![Step 87](87-with-our-own-boards-the.png)

*Seen from the left.*

### Step 88

The upper arm's band and frame, of the printed skin that otherwise comes last: later the T board stands in the band's way. First, on the bench, four threaded inserts into the dark frame, two in each half, as step 99 says. Then from outside the white band, whose two halves meet in a fine joint, and over it the dark frame, also in two halves: each bridges the band's joint or the other's. All ends that wait there for the T board come off their tape and out through the middle, and the thin wires of the sensors stay flat on the bar: none lies under band or frame. Three M3 x 10 through each half of the frame into the bar, then ten more through the frame into the band, by hand and only until the head sits.

The band comes off again only after the T board, the frame also past it.

**Bag 88**

- 16x M3 x 10: by hand until the head sits, no thread glue: it presses on plastic, which gives, and which thread glue cracks.

![Step 88](88-the-upper-arm-s-band.png)

*Seen from the left.*

### Step 89


Plugged in now, laid before:

- **mark's sensor, J3** and **sensors, upper arm** into the T board at J3 (its socket "sensors"); their other ends are at the mark's sensor at J3 and the two temperature sensors.
- **trunk, J2 to J3** into the T board at J3 (its socket "48 V in"); its other end is at the T board at J2.
- **CAN A, B and C, J2 to J3** into the T board at J3 (its socket "CAN in"); their other ends are at the T board at J2.
- **wrist camera's USB and 5 V, shoulder to elbow** into the camera's plug at the elbow; its other end is at the camera's plug at the shoulder.
- **trunk, J3 to the forearm** into the T board at J3 (its socket "48 V on"); its other end is at the forearm board.
- **CAN B and C, J3 to the forearm** into the T board at J3 (its socket "CAN on"); their other ends are at the forearm board.
- **wrist camera's USB and 5 V, elbow to the forearm** into the camera's plug at the elbow; its other end is at the plug beside the forearm board.
- **tap to J3** into the T board at J3 (its socket "48 V joint"); its other end is at J3.
- **J3's CAN** into the T board at J3 (its socket "joint CAN"); its other end is at J3.

The elbow's T board onto its carrier, its parts outwards: two M3 x 10 into the plastic, as at the shoulder. Then its plugs. On the side towards the shoulder what comes from there, '48 V in' and 'CAN in', and the 10-pin plug, into whose housing the mark's sensor, the two temperature sensors and J3's resistor go now. On the side towards the elbow '48 V on', J3's tap, and 'CAN on', whose plug also holds the resistor and the fuse that end CAN A. On top J3's CAN. What the trunk's piece from the shoulder is longer lies beside the board in one flat loop, as drawn, and a cable tie holds both its legs, within 30 mm of the plug. Last the two halves of the wrist camera's plug, beside the board towards the shoulder, on top of the trunk, and a cable tie round both: round the half on the elbow's side, as the other has the latch's lever.

**Bag 89**

- 2x M3 x 10, T boards and the clamp's board, into their printed carriers: by hand until the head sits, no thread glue: they cut their thread into plastic, which gives, and which thread glue cracks.

Mind: [The T board's plugs](rules.md#the-t-boards-plugs), [Temperature sensors](rules.md#temperature-sensors).

![Step 89](89-the-elbow-s-t-board.png)

![Step 89, the wires](89-the-elbow-s-t-board-wires.png)

*Seen from the left.*
