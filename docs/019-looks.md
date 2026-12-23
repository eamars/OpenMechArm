# 019: Looks: what was proposed, and rejected

- **Status:** closed, 2026-12-23. The owner rejected every proposal made here. None of them is in the design: the arm is as
  drawn in [`015`](015-covers-cameras-boards.md), and the Fusion model was never touched for this.
- **Asked by the owner:** a study of industrial and open arms, so that the arm does not look bare. Then: the look is brought
  to "ok" before the metal is refined further, because the look could change the metal.
- **What stays open, with the owner:** the look itself. Why the owner finds today's design poor was not understood here:
  each reading of it below got a "no". Whoever takes it up again starts from the owner's own words, not from these proposals.

## What the owner said

In the order it was said, word for word:

- "I don't think my issue is the colour, if you compare with other open source solutions, or even the industrial solutions."
- "The reason I'm bring up the appearance is, this could change how we design the mechanical part, therefore I'd like to
  implement the appearance to the point that is "ok", then we can continue to refine the metal part."
- "The current design is inspired by the attached image, and you can find more photos from https://arctosrobotics.com/."
  The image was a printed Arctos arm.
- "I think my complain is the arm is NOT symmetrical for each arm. All good looking designs are somehow monolithic. This is
  not something about the "bar is covered or not"."
- "I'm ok to have the current aluminum bar design, but the skin make it even more asymmetrical."
- "No, this is the iterative design, and nothing is fixed."

The metal stays as machined, with no blasting and no anodising ([`018`](018-tolerances.md)).

## What was proposed

| Proposal | The owner's answer |
|---|---|
| Dark printed parts and one colour against the bright metal | colour is not the issue |
| One closed printed body per link and a pedestal over the base, drawn as six bodies on the real metal | worse than today's design. The bodies could not be printed as drawn, and they met the joints on their own links |
| A printed skin with each bar's own outline, so that each link is even about itself | no |
| Every link as two plates on one centre line, with the joints lying across between them | no |

The last two were sketches in talk only. The programs and pictures of the first two are removed.

## One finding that does not depend on any of them

In the simulator's four jobs the elbow folds one way only, by 39 to 151 degrees. The two bars pass side by side, and that
is what lets the forearm fold that far along the upper arm. A change of layout has to keep this fold or give a reason.

## Arms that were looked at, 2026-12-23

- [Arctos](https://arctosrobotics.com/), named by the owner
- [Mecademic Meca500](https://mecademic.com/industrial-robots-mecademic/meca500-industrial-robot-arm/)
- [Annin Robotics AR4](https://anninrobotics.com/)
- [Dummy robot](https://github.com/peng-zhihui/Dummy-Robot)
- [AgileX PiPER](https://global.agilex.ai/products/piper-6-dof-robotic-arm)
- [Enactic OpenArm](https://docs.openarm.dev/)
- [Niryo Ned2](https://niryo.com/products-cobots/robot-ned-2/)
- [Unitree Z1](https://www.unitree.com/z1)
- [Universal Robots](https://www.universal-robots.com/)
- [Franka Research 3](https://franka.de/franka-research-3), [Kinova Gen3](https://www.kinovarobotics.com/product/gen3-robots),
  [igus ReBeL](https://www.igus.com/product/REBEL-6DOF-03), [PAROL6](https://github.com/PCrnjak/PAROL6-Desktop-robot-arm)
