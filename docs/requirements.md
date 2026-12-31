# What the arm must do (requirements)

Ten things this arm has to be able to do, each with a figure, and how each is verified: on the design now, on the real arm later. The owner took them on 2026-12-31. They come from a study of [what people do with six-joint arms](developments_plans/ADR-018-v3/uses/README.md), as until then there were two uses, printing and reloading, and no list. What can go wrong while the arm does these things is weighed in [`dfmea.md`](dfmea.md).

**Where they stand:** on the design six are met, three in part, and one is not begun. On the real arm none has been tried, as there is no arm yet.

## How a line is kept

- **It says what the arm does, with a figure that is met or not.** It never says how.
- **It is verified twice:** on the design by a sum, the simulator or the drawing, and then on the real arm by the trial in its line. It is done when that trial is passed.
- **Whoever changes what a line rests on** runs its command again before the change lands.
- **What is not met** has its line in [`todo.md`](todo.md), or the reason here why it is left so.
- **Only the owner takes a line in, changes its figure or drops it.** The master coordinator keeps the page, and set what is enough where the owner's line did not say it: nine of ten places in R1, R2 and R6, nine of ten movements in R9.

## The ten

"Out" is how far the fingertips are from the base's axis, "up" how high they are over the surface the base stands on. **(E)** is an estimate of the study.

| | The arm has to | Figure | For |
|---|---|---|---|
| **R1** | work on a table, fingers pointing down | 200 to 500 mm out, 500 wide, up to 200 up; the fingers lean by 30° at most | sorting, kitchen things, games, most training. Half of 1,734 [recorded sets](https://huggingface.co/datasets/lerobot/community_dataset_v3) are this. In [BridgeData V2](https://arxiv.org/html/2308.12952v3) the hand is 213 to 403 mm out for nine tenths of the time |
| **R2** | reach into a machine from the front, fingers level | 400 to 700 mm out, 300 wide, 60 to 350 up | a 3D printer, a mill, a coffee machine (E), from the size of [two](https://www.ifixit.com/Device/Bambu_A1_Mini) [printers](https://3dpros.com/compares/bambu-lab-p1p-vs-bambu-lab-a1-mini) |
| **R3** | carry a load in its fingers, stretched out | 1 kg | bottles, a printer's plate with its print, blanks for a mill (E). One owner of a hobby arm wanted [2.7 kg](https://anninrobotics.com/community/general-discussion/can-the-current-ar4-handle-a-2-7-kg-work) |
| **R4** | come back to the same place, after a power cut too | within 0.5 mm (E) | machines, soldering, plugging in. Of the arms themselves, this is [what owners complain about most](developments_plans/ADR-018-v3/uses/README.md#4-what-owners-complain-about) |
| **R5** | open its gripper wide | more than 85 mm | cups and boxes. [UMI](https://umi-gripper.github.io), a public way to train, asks for it |
| **R6** | do R1 as well when it stands higher than its work | its foot level with the work, and up to 200 mm above it | nearly all uses |
| **R7** | have a stand for furniture beside its bench | its foot 100 to 300 mm above the worktop; the stand can be moved | drawers and cupboards. Of a wall cupboard the arm reaches 35 % from the bench, 84 % from 200 mm higher and 96 % from 300 |
| **R8** | see its work from its wrist and from beside its shoulder | two cameras at least | training: [both](https://arxiv.org/html/2308.12952v3) [public sets](https://arxiv.org/html/2403.12945v2) look that way |
| **R9** | keep up with a person's hand | the pace at which a movement was recorded | training |
| **R10** | be led by a person while it records | by the hand at its tool, or by a hand controller | training: both public sets were led with a hand controller, at home some use a [3D mouse](https://dfdxlabs.com/research/2026/robotics-setup/) |

## How each is verified

| | On the design | Stands | It rests on | The trial on the real arm |
|---|---|---|---|---|
| **R1** | `area.py`: nine of ten places or more | **met,** 99 % | the lengths of the links, the joints' limits, how long the gripper is | it takes a block to the eight corners and the middle of that space, and touches nothing else |
| **R2** | the same | **met,** 100 % | the same | the same, inside a frame of battens that is open to the front |
| **R3** | `sizing.py`: every joint inside its ratings | **met,** for 2 kg | the joints, and what the parts weigh | ten times in a row it lifts 1 kg off the table 700 mm out, holds it for a minute and sets it down. No joint switches itself off |
| **R4** | [`accuracy.md`](accuracy.md#what-decides-it) | **met** by v1's sum along a print: 0.12 mm as a rule, 0.30 at worst | the joints' loop on the encoder at their output | it touches one post with its probe twenty times, coming from several sides. Five times in between the power is cut and comes back. All of them within 0.5 mm |
| **R5** | `try_gripper.py` says how far it opens | **met,** 86 mm, so with 1 to spare | the gripper's rails and jaws | it takes hold of a block 85 mm wide |
| **R6** | `area.py`, the foot 200 mm higher: nine of ten places or more | **met,** 94 % | as R1 | none of its own: the same arm and the same space as in R1 |
| **R7** | a stand is drawn that does not tip with the arm stretched out and 2 kg in its fingers | **not begun.** It waits until work at furniture is taken up, and asks nothing of the arm | | the arm on it opens a wall cupboard and takes out a cup |
| **R8** | each camera has its place in the model and shows the work in the simulator | **in part:** at the wrist yes; the bench's two look from the far left and from the front | where the cameras stand, in `arm/bought.toml` | one recording has both pictures and the joints' angles, each with its time |
| **R9** | `pace.py`: nine of ten movements at full pace | **in part:** 71 % at full pace, 90 % at three quarters. It is left so, see below | the joints' speed limits in `arm/arm.toml` | of ten movements that it was led through (R10) it repeats nine at the pace of their recording |
| **R10** | in the simulator a person leads the arm through a job, and the arm does it again by itself | **in part:** the arm gives way to a hand at its tool. Doing again what was led is not tried, and there is no hand controller | the control board's program | a person leads it to a cup, lifts the cup and sets it down elsewhere. Then the arm does that by itself |

The commands take some ten seconds each, R5's a few minutes:

```
R1   python docs/developments_plans/ADR-018-v3/uses/area.py --out 200 500 --side -250 250 --up 10 200 --lean 0 30
R2   python docs/developments_plans/ADR-018-v3/uses/area.py --out 400 700 --side -150 150 --up 60 350 --lean 80 90
R3   python arm/sizing.py
R5   python CAD/gripper/try_gripper.py
R6   python docs/developments_plans/ADR-018-v3/uses/area.py --out 200 500 --side -250 250 --up 10 200 --lean 0 30 --raised 200
R9   python docs/developments_plans/ADR-018-v3/uses/pace.py
```

## What follows from them

- **For the metal nothing.** The shoulder turns from -110° to +3°, as drawn (owner, 2026-12-31). [Turning further](developments_plans/ADR-018-v3/shoulder-range/README.md) would help two uses that are not in the list: moving a camera, and work 300 mm below the base.
- **R9 is left as it is.** What holds the arm back are its own speed limits, 50 to 57° a second at J1, J2, J3 and J5. They are what its hard stops stand when a joint runs away. With 120 at every joint, as they are rated, it would be 89 %, at the price of stronger stops in the metal and of harder knocks. A movement that is too fast is repeated at three quarters of its pace.
- **Before R10 is tried on the real arm,** leading by hand gets its lines in [`dfmea.md`](dfmea.md): a person then has their hand at an arm whose drives are on.
- **Left out, as this is one arm on a bench:** a dishwasher and the floor, which it does not reach, and folding cloth, which takes two arms.
