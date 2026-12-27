# Tools, their holders and the mast

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 4159921ed0687c78628defd38d7ee62c -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## What to print

| Part | Quantity | How |
| --- | --- | --- |
| Head of the mast's camera | 1 | Printed standing on its foot, no support. The camera's four M2.5 x 8 cut their thread into it |

## Parts

| Part | Quantity | How |
| --- | --- | --- |
| USB camera 38 mm, global shutter, trigger input | 1 | bought |
| Tool holder, foot, 167 x 58 x 12 | 3 | CNC from 12 mm plate, 6061-T651, as machined |
| Aluminium profile 30 x 30 with an 8 mm slot, 748 long, both ends sawn square and tapped M8 in the middle, 25 deep, by the seller | 1 | bought |
| Steel strip 200 x 40 x 10, two M8 threads right through, 140 apart | 3 | steel, as cut and tapped |
| Tool holder, plate, 155 x 114 x 23.5: a tool waits in its recess, and its four studs hold the lock ring while J6 turns | 3 | CNC from 30 mm plate, 6061-T651, as machined |
| Tool holder, post, Ø20 x 146, M8 in both ends, two flats 17 across | 4 | turned, 6061 |

## Hardware

| Name | Quantity |
| --- | --- |
| M2.5 x 8 socket head cap screw | 4 |
| M8 x 25 socket head cap screw, class 12.9 | 12 |
| M8 x 50 socket head cap screw, class 12.9 | 6 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Cordless drill, a 9 mm bit for wood and 100 mm deep, a 30 mm one, a step drill 4 to 32 mm for sheet steel
- Bench vice with jaws 100 mm wide, and soft jaws
- Hex keys 1.5 to 8 mm, long, ball end at one side
- Torque screwdriver 0.4 to 3 N·m, with 100 mm hex bits 2, 2.5 and 3
- Thread glue, medium strength, 10 ml
- Low torque wrench, 2 to 12 N·m or wider, its head no more than 30 mm wide, with a 6 mm hex bit, and a 2.5 bit that stands 35 to 40 mm out of the head
- Dry film of PTFE, spray can
- Adjustable spanner, 200 mm, opens to 22 mm or wider, jaws 8 to 14 mm thick

## Cables

| Cable | Signal | From | To | Cut to |
| --- | --- | --- | --- | --- |
| [mast's camera's USB](cables.md#masts-cameras-usb) | USB | the USB hub | the camera | bought as it is |
| [mast's camera's trigger](cables.md#masts-cameras-trigger) | trigger | the control board (its socket "triggers") | the camera | measured in place |

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 116

The gripper onto the arm, by hand, the power off: the lock ring turned by its two levers to the end where it is open, the gripper pushed onto the flange, where it fits in one position only, and the ring turned back until the tool's three screw heads drop into the ring's seats, which is felt. No key and no plug. Every tool goes on like this.

![Step 116](116-the-gripper-onto-the-arm.png)

*Seen from the front and the right.*

### Step 117

- **mast's camera's USB**, USB, not drawn: from the USB hub to the camera.
- **mast's camera's trigger**, trigger, not drawn: from the control board (its socket "triggers") to the camera.

On the bench: the fixed camera's mast, a profile with an M8 thread in the middle of both ends, on a foot like those of the tools' holders. First two Ø9 holes through the bench top, for the two holes of the bare foot that are not sunk: 1080 mm in front of the base plate's rear edge and 551 mm across, and 1220 mm in front of that edge and 551 mm across. The first is measured, the foot is the template for the second, its three sunk holes on the side away from the middle of the bench. Then the foot onto the profile's lower end, through the sunk hole in its middle, the two for the posts stay empty: the profile in the vice between soft jaws, one M8 x 25 from below, thread glue on it, 12 N·m, the profile's sides in line with the foot's. The mast onto the bench: a steel strip under the holes, two M8 x 50 from above, 12 N·m, no glue yet, and the same second round after the first weeks as under the base plate. The printed head onto it, an M8 x 25 from above, without thread glue, about 2 N·m, and once more after the first weeks. The camera onto the head, held like the others, four M2.5 x 8.

**Bag 117**

- 4x M2.5 x 8, the cameras on their printed mounts, through the four inner holes of each: by hand until the head sits, no thread glue: it cuts its own thread into the plastic: only until the board lies firm.
- 1x M8 x 25, mast's camera head to the mast: 2 N·m, no thread glue: it presses on plastic, which gives, and which thread glue cracks.
- 1x M8 x 25, mast to its foot: 12 N·m, thread glue on its end.
- 2x M8 x 50: 12 N·m, no thread glue.

**Its wires are being redrawn:** see [the first page](README.md).

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 117](117-on-the-bench-the-fixed.png)

*Seen from the front and the right.*

### Step 118

The touch probe's holder. First the round recess of its plate, and of the plates in the next step, gets its dry film of PTFE from the can, on which the tool will turn, and dries. Then the plate, the same that every holder has, onto the two thin posts on the base plate, through the inner two of its four holes, its open side away from the arm. It comes in from outside, just above the posts, as the camera yoke passes low over it. Two M8 x 25 from above, thread glue on them, 12 N·m, the adjustable spanner on the two flats of the post below. Nothing has to be measured: the arm forgives 1 mm here.

**Bag 118**

- 2x M8 x 25: 12 N·m, thread glue on its end.

![Step 118](118-the-touch-probe-s-holder.png)

*Seen from the front and the right.*

### Step 119

A holder for each tool that waits on the bench, beside the arm. First two Ø9 holes through the bench top for each, for the two holes of the bare foot that are not sunk, which lie on its side away from the arm. For the gripper's holder: 13 mm behind the base plate's rear edge and 582 mm across, and 136 mm behind that edge and 514 mm across. For the hotend's: 403 mm in front of the base plate's rear edge and 536 mm across, and 277 mm in front of that edge and 595 mm across. The first is measured, the foot is the template for the second. Then the holder is put together beside them. Two M8 x 25 up through the foot into its posts, thread glue on them, only finger-tight; the third sunk hole, in the middle between them, is for the camera's mast and stays empty. The plate onto the posts with two more, through the outer two of its four holes, its open side away from the two bench holes of the foot. Set it down on the flat bench top, so that foot and plate line up, and tighten the upper two; then lay it on its side and tighten the lower two: 12 N·m each, the adjustable spanner on the two flats of the post whose screw it is. The four screws are alike, and each head sits down on metal: 17 mm of screw in the post under the plate, 21 over the foot.

**Bag 119**

- 8x M8 x 25: 12 N·m, thread glue on its end.

Mind: [Places on the bench](rules.md#places-on-the-bench).

![Step 119](119-a-holder-for-each-tool.png)

*Seen from the rear and the left.*

### Step 120

Each holder over its two holes, open side towards the arm, a steel strip under the bench top, two M8 x 50 from above, 12 N·m, no glue yet: the same strip, the same screws and the same second round after the first weeks as under the base plate. Before the arm takes a tool from it, the touch probe has to have measured where the holder stands, and again whenever it has been moved: holes drilled by hand are not true enough for the 1 mm that the arm forgives.

**Bag 120**

- 4x M8 x 50: 12 N·m, no thread glue.

**Not there yet:** how the touch probe is built and measures. It is a tool of its own and has no steps yet (docs/todo.md, 'Each tool analysed'). Until it has, tools go on by hand, as the gripper did.

![Step 120](120-each-holder-over-its-two.png)

*Seen from the front and the right.*

### Step 121

The first tool, taken by the arm: only this proves that the lock switch stands right. It is asked for after step 65, and again whenever the tool flange was off or the switch was touched. First the gripper comes off by hand, the way it went on, and is laid into the recess of its holder, its motor hanging down through the opening. The arm on its brakes, on its page 'I have set the lock switch'; the page asks whether it was set by its gauge and its screw is tight. Then 'Switch on, to take a tool' and 'Take the gripper', the grip held, nobody within 1.2 m, the other hand on the stop button. Right is: 'The gripper is on, and its lock was felt to be shut. The lock switch stands right', in the list 'What happened'. If not, the tool stays in its holder, and the page says why. If the switch stands too far out or too far in, it is set once more by its gauge, as in step 65, or the spare one goes in.

**Not there yet:** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'), and the touch probe that measures the holder first has no steps yet.

### Step 122

Nothing to do on the first arm. The hotend, a tool of its own, comes later, and with it the spool of filament, on a stub at the side of the mast. Its holder is not designed yet.
