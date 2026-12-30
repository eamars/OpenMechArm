# OpenMechArm assembly manual

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its picture is of the model 18f288d5d2cd46bc8fb8c5c27ee0124c -->

![The base with its joint](31-all-six-stop-rings-of.png)

In the pictures, blue is what a step adds, drawn apart along the way it goes in. What is there already is drawn in outline only. A step that fits a part and has wires too has two pictures: first the part as it goes on, then the wires, with the plugs on them in blue. A pale outline is a thing that comes later, or one that would hide a plug from you.

**The joints** are J1 at the base, J2 the shoulder, J3 the elbow, and J4, J5 and J6 in the wrist. J1 is the first from the bench. What a joint turns belongs to the next: J1 turns the shoulder bracket, J2 the upper arm, J3 the forearm, J4 wrist bracket 1, J5 wrist bracket 2, J6 the tool flange.

**Sides:** the arm looks to the front in its zero pose, stretched out forward. Left and right are the arm's own. The right is also called the open side, the left the upper arm's side. On the base plate the front edge is the one with two smooth 4 mm holes beside it.

**The steps have one numbering** through all pages. Each step's screws lie ready in a bag with its number. Read a step to its end before you begin it, and first of all [the rules](rules.md).

**Cables:** each kind of signal has its colour, in the pictures and, where it can be bought, on the wire.

| Page | Steps |
| --- | --- |
| [Before the arm](before-the-arm.md) | 1 to 9 |
| [The base](the-base.md) | 10 to 31 |
| [The shoulder and the upper arm](the-shoulder-and-the-upper-arm.md) | 32 to 46 |
| [The elbow and the forearm](the-elbow-and-the-forearm.md) | 47 to 50 |
| [The wrist](the-wrist.md) | 51 to 74 |
| [The wrist on the forearm, and the forearm's wires](the-wrist-on-the-forearm-and-the-forearms-wires.md) | 75 to 81 |
| [The upper arm's wires](the-upper-arms-wires.md) | 82 to 88 |
| [The first power](the-first-power.md) | 89 to 94 |
| [The cameras](the-cameras.md) | 95 to 97 |
| [The skin](the-skin.md) | 98 to 116 |
| [The gripper](the-gripper.md) | 117 to 123 |
| [Tools, their holders and the mast](tools-their-holders-and-the-mast.md) | 124 to 134 |

- [Cables](cables.md): how each is made and measured, before the arm is begun
- [Rules](rules.md): what holds at every step
- [Mending the wrist](mending-the-wrist.md): how it comes off the finished arm, and what is done again
- [Ends made at the arm](ends-made-at-the-arm.md): how a 48 V plug is soldered on beside the arm, how plugs come out and go in, and how a new wire is drawn through a joint
- [Spare threads](spare-threads.md): where a printed fixture can be screwed on, if something goes wrong or changes

## Not there yet

These steps rest on something that does not exist yet. The rest of the manual does not wait for it.

- **[Step 5](before-the-arm.md#step-5):** no module has gone through this yet: it is taken from the papers of its makers (docs/todo.md, 'The chip's own layer of all our programs').
- **[Step 93](the-first-power.md#step-93):** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Nor does anything open its page on the real arm yet. Real joints wait for both in this step and in the next; the dummies do not.
- **[Step 95](the-cameras.md#step-95):** Where on the camera's board the resistor's other end goes. It has to be the camera's own supply, 1.8 to 3.3 V and never the 5 V of its cable. The maker does not say where that is found: it is measured on the first camera, while that runs, and this step then names the place.
- **[Step 132](tools-their-holders-and-the-mast.md#step-132):** how the touch probe measures: the arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Until it moves this one, tools go on by hand, as the gripper did.
- **[Step 133](tools-their-holders-and-the-mast.md#step-133):** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'), and it is that program which measures the holder first, with the touch probe.
