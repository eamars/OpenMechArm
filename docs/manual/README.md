# OpenMechArm assembly manual

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its picture is of the model 870d59a051c5654f3945df0a9b064d1b -->

![The base with its joint](29-all-six-stop-rings-of.png)

In the pictures, blue is what a step adds, drawn apart along the way it goes in. What is there already is drawn in outline only.

**The joints** are J1 at the base, J2 the shoulder, J3 the elbow, and J4, J5 and J6 in the wrist. J1 is the first from the bench. What a joint turns belongs to the next: J1 turns the shoulder bracket, J2 the upper arm, J3 the forearm, J4 wrist bracket 1, J5 wrist bracket 2, J6 the tool flange.

**Sides:** the arm looks to the front in its zero pose, stretched out forward. Left and right are the arm's own. The right is also called the open side, the left the upper arm's side. On the base plate the front edge is the one with two smooth 4 mm holes beside it.

**The steps have one numbering** through all pages. Each step's screws lie ready in a bag with its number. Read a step to its end before you begin it, and first of all [the rules](rules.md).

**Cables:** each kind of signal has its colour, in the pictures and, where it can be bought, on the wire.

| Page | Steps |
| --- | --- |
| [Before the arm](before-the-arm.md) | 1 to 8 |
| [The base](the-base.md) | 9 to 29 |
| [The shoulder and the upper arm](the-shoulder-and-the-upper-arm.md) | 30 to 43 |
| [The elbow and the forearm](the-elbow-and-the-forearm.md) | 44 to 46 |
| [The wrist](the-wrist.md) | 47 to 69 |
| [The wrist on the forearm, and the forearm's wires](the-wrist-on-the-forearm-and-the-forearms-wires.md) | 70 to 79 |
| [The upper arm's wires](the-upper-arms-wires.md) | 80 to 84 |
| [The first power](the-first-power.md) | 85 to 90 |
| [The cameras](the-cameras.md) | 91 to 96 |
| [The skin](the-skin.md) | 97 to 116 |
| [The gripper](the-gripper.md) | 117 to 122 |
| [Tools, their holders and the mast](tools-their-holders-and-the-mast.md) | 123 to 132 |

- [Cables](cables.md): how each is made and measured, before the arm is begun
- [Rules](rules.md): what holds at every step
- [Mending the wrist](mending-the-wrist.md): how it comes off the finished arm, and what is done again
- [Spare threads](spare-threads.md): where a printed fixture can be screwed on, if something goes wrong or changes

## Not there yet

These steps rest on something that does not exist yet. The rest of the manual does not wait for it.

- **[Step 5](before-the-arm.md#step-5):** The modules' programs do not exist for the module itself yet, only on a PC (docs/todo.md, 'The chip's own layer of all our programs'). Nothing in this step or the next three needs them. When they are there, each module gets its own before its board goes onto the arm. The four for the T boards and the forearm board get it outside their sockets, as on the board a part stands in front of the module's USB socket. The other three get it on their boards, where that socket points up and a cable reaches it on the bench; nobody has checked yet whether one does inside the arm. What the makers' papers say of it: the BOOT button held down while the USB cable goes into the computer, then let go; a drive named RP2350 appears, and the program's file is copied onto it.
- **[Step 89](the-first-power.md#step-89):** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Nor does anything open its page on the real arm yet. Real joints wait for both in this step and in the next; the dummies do not.
- **[Step 91](the-cameras.md#step-91):** Where on the camera's board the resistor's other end goes. It has to be the camera's own supply, 1.8 to 3.3 V and never the 5 V of its cable. The maker does not say where that is found: it is measured on the first camera, while that runs, and this step then names the place.
- **[Step 130](tools-their-holders-and-the-mast.md#step-130):** how the touch probe measures: the arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Until it moves this one, tools go on by hand, as the gripper did.
- **[Step 131](tools-their-holders-and-the-mast.md#step-131):** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'), and it is that program which measures the holder first, with the touch probe.
