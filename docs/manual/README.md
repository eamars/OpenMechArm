# OpenMechArm assembly manual

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model 29bbd4897692d65c28e04c3367673665 -->

![The base with its joint](28-all-six-stop-rings-of.png)

In the pictures, blue is what a step adds, drawn apart along the way it goes in. What is there already is drawn in outline only.

**The joints** are J1 at the base, J2 the shoulder, J3 the elbow, and J4, J5 and J6 in the wrist. J1 is the first from the bench. What a joint turns belongs to the next: J1 turns the shoulder bracket, J2 the upper arm, J3 the forearm, J4 wrist bracket 1, J5 wrist bracket 2, J6 the tool flange.

**Sides:** the arm looks to the front in its zero pose, stretched out forward. Left and right are the arm's own. The right is also called the open side, the left the upper arm's side. On the base plate the front edge is the one with two smooth 4 mm holes beside it.

**The steps have one numbering** through all pages. Each step's screws lie ready in a bag with its number. Read a step to its end before you begin it, and first of all [the rules](rules.md).

**Cables:** each kind of signal has its colour, in the pictures and, where it can be bought, on the wire.

| Page | Steps |
| --- | --- |
| [Before the arm](01-before-the-arm.md) | 1 to 7 |
| [The base](08-the-base.md) | 8 to 28 |
| [The shoulder and the upper arm](29-the-shoulder-and-the-upper-arm.md) | 29 to 42 |
| [The elbow and the forearm](43-the-elbow-and-the-forearm.md) | 43 to 45 |
| [The wrist](46-the-wrist.md) | 46 to 65 |
| [The wrist on the forearm, and the forearm's wires](66-the-wrist-on-the-forearm-and-the-forearms-wires.md) | 66 to 74 |
| [The upper arm's wires](75-the-upper-arms-wires.md) | 75 to 79 |
| [The first power](80-the-first-power.md) | 80 to 85 |
| [The cameras](86-the-cameras.md) | 86 to 91 |
| [The gripper](92-the-gripper.md) | 92 to 96 |
| [Tools, their holders and the mast](97-tools-their-holders-and-the-mast.md) | 97 to 101 |

- [Cables](cables.md): how each is made and measured, before the arm is begun
- [Rules](rules.md): what holds at every step

## Not there yet

These steps rest on something that does not exist yet. The rest of the manual does not wait for it.

- **[Step 5](01-before-the-arm.md#step-5):** The modules' programs do not exist for the module itself yet, only on a PC (docs/todo.md, 'The chip's own layer of all our programs'). Nothing in this step or the next two needs them. When they are there, each module gets its own before its board goes onto the arm: the USB socket points up on every board, so on the bench a cable reaches it, and nobody has checked yet whether one does inside the arm. What the makers' papers say of it: the BOOT button held down while the USB cable goes into the computer, then let go; a drive named RP2350 appears, and the program's file is copied onto it.
- **[Step 41](29-the-shoulder-and-the-upper-arm.md#step-41):** camera yoke, root: how tight is not settled, the yoke is on hold, and only 1 mm of metal stands beside two threads of that edge.
- **[Step 62](46-the-wrist.md#step-62):** How the lock switch is held and set is being drawn anew: a small bridge with two screws holds it, and a key between lever end and rest sets it, in place of the epoxy and the 0.3 mm. This step still tells the old way.
- **[Step 84](80-the-first-power.md#step-84):** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Nor does anything open its page on the real arm yet. Real joints wait for both in this step and in the next; the dummies do not.
