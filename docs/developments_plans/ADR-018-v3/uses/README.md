# What people do with six-joint arms, and what that asks of this one

*Researched on 2026-12-31 for the owner's question: "learn the common household/hobby 6 DOF arm requirement and their typical use case and limitations … and check if the reachable area will limit the capability from design perspective?" The master coordinator ran six of the spaces again, looked at the raw numbers of the two training sets, and read nine of the sources: all agree. The rest is as the researcher found it.*

**How to read it.** **(C)** Counted. **(E)** Estimated. A link: a source says it. J2 is the shoulder joint: at 0° the upper arm lies level to the front, at -90° it stands upright. "Out" is how far the fingertips are from the middle of the base. "Reached" is the share of 1,600 random places in the space a use needs where this arm can hold its fingertips, by the project's simulator ([`area.py`](area.py), one command for one use), good to 2 points. No arm of this design is built, so nothing here is measured on it.

## 1. Verdict

**J2 keeps its travel, -110° to +3°.** 26 cases were tried (C). Turning back to -180° helps one of them, camera moves, from 81 to 89 %; the others gain about 1 point at most. Turning forward to +30° helps one, work 300 mm below the base, from 74 to 85 %. Standing the arm 100 mm lower does more: 91 %. The one project found that works so far below its base has [two small arms on a kitchen trolley](https://groups.google.com/g/hbrobotics/c/XRpjKicK6qQ). Of the complaints found, none is about work too near the base or behind it.

*What would change this:* a shelf or a machine nearer than 370 mm and higher than 320, entered with level fingers: the orange field on the right of the picture. Nobody was found who works there.

**The reachable area does limit this arm, but not because of J2.** What limits it most, in this order:

1. **Where it stands.** Fixed to its bench, it reaches nothing in a dishwasher or on the floor, and a third of a wall cupboard. From a box 300 mm high it reaches 96 % of that cupboard (C).
2. **Its length when the fingers point straight down:** 540 mm out, against 760 with level fingers (C). That loses the far corners of a chess board and half of the space above a machine's vice. If the fingers may lean 30 to 60°, 95 % of that space is reached.
3. **It is one arm.** All four cloth-folding projects found use two.

**Is it too short?** For a bench, no: put the work within 500 mm, or let the fingers lean. For real furniture, yes. But longer links would cost load: stretched out with 2 kg in the gripper, J2 is already at its rated torque.

Owners complain more often about software and about play in the joints than about reach. How this arm does there shows only once it moves.

![Side view: where the fingertips get, and where some uses have their work](side-view.png)

## 2. Requirements to adopt

| | Requirement | Figure | For | Where it comes from | This arm |
|---|---|---|---|---|---|
| 1 | Work on a table, fingers within 30° of straight down, leaning away from the base | 200 to 500 mm out, 500 wide, up to 200 high | sorting, kitchen things, games, most training | half of 1,734 [recorded sets](https://huggingface.co/datasets/lerobot/community_dataset_v3) are this; in [BridgeData V2](https://arxiv.org/html/2308.12952v3) the hand is 213 to 403 mm out for nine tenths of the time (C) | **met,** 99 % (C) |
| 2 | Into a machine from the front, fingers level | 400 to 700 mm out, 60 to 350 up | 3D printer, mill, coffee machine | (E), from the size of [two](https://www.ifixit.com/Device/Bambu_A1_Mini) [printers](https://3dpros.com/compares/bambu-lab-p1p-vs-bambu-lab-a1-mini) | **met,** 100 % (C) |
| 3 | Load in the fingers, arm stretched out | 1 kg | bottles, a printer's plate with its print, blanks for the mill | (E); one AR4 owner wanted [2.7 kg](https://anninrobotics.com/community/general-discussion/can-the-current-ar4-handle-a-2-7-kg-work) | **met** by sums: 2 kg |
| 4 | Comes back to the same place, also after a power cut | within 0.5 mm (E) | machines, soldering, plugging in | the most common complaint about the arms themselves, section 4 | **not known.** Sums: 0.12 mm as a rule, 0.3 at worst |
| 5 | Gripper opens wide | more than 85 mm | cups, boxes, ready-made models | [UMI](https://umi-gripper.github.io), a public way to train, asks for it | **met,** just: 86 mm as drawn |
| 6 | The base level with the work, or a little higher | up to 200 mm higher costs little (C) | nearly all uses | in BridgeData V2 the hand goes down to 10 mm above the base's foot (C, median of 500 demonstrations) | **met** |
| 7 | A stand or box for furniture, beside the bench | base 100 to 300 mm above the worktop, movable. At 200 the cupboard goes from 35 to 84 %, and table work from 99 to 94 (C) | drawers, cupboards | DROID's arm stands on [a wheeled desk](https://arxiv.org/html/2403.12945v2); one team built [a lift](https://seeed.cc/post/2025-embodied-ai-hackathon-recap) | **not met,** none drawn. It can wait: the arm does not change |
| 8 | A camera at the wrist, and one that looks from beside the shoulder | two at least | training | [BridgeData V2](https://arxiv.org/html/2308.12952v3), [DROID](https://arxiv.org/html/2403.12945v2) | wrist **met;** the bench's two look from the far left and from the front |
| 9 | Keeps up with a person's hand | the pace of the recording | training | BridgeData V2 (C) | **partly:** 71 % of whole demonstrations at full pace, 95 % at half (C) |
| 10 | A person can lead it while it records | a hand controller | training | [BridgeData V2](https://arxiv.org/html/2308.12952v3) and [DROID](https://arxiv.org/html/2403.12945v2) used one each; at home a [3D mouse](https://dfdxlabs.com/research/2026/robotics-setup/) | **not met.** Pushing it by hand is a first version in the simulator |

## 3. The uses

Places, weights and accuracies are estimates (E) unless linked: owners do not publish them. "Fingers down" allows them to lean by 15 to 45°, as the use does. In brackets: the work 100 mm further away. "Sets" are the 1,734 recorded sets, counted by the words of their task (C); DROID is a very large set from [laboratories](https://huggingface.co/datasets/lerobot/droid_1.0.1), counted the same way.

| Use | How often, how real | Asks for | Base and work | Reached, % | What is in its way |
|---|---|---|---|---|---|
| Small things from A to B, sorting | 857 sets by 316 accounts. One AR4 stacks books [in production](https://anninrobotics.com/user-builds) | 200 to 500 mm out, 500 wide, to 200 up, fingers down; 0.2 kg; 3 mm | same table | 99 (88) | nothing |
| Cups, plates, food | 412 sets by 134 accounts, 57 % of DROID. No home found where an arm does it daily | 250 to 600 out, 700 wide, to 300 up, fingers down to level; 1 kg; 5 mm | same table; DROID: a desk of its own | 86 (77) | far corners |
| Loading a mill or drill | the most real one: [a shop in Milan](https://anninrobotics.com/user-build/ar4-powered-cnc-and-drilling-for-fully-automated-production/) tells of 1,000 cycles in 3 months, [another](https://marginallyclever.com/tag/ar3) uses the AR3, [a hobbyist](https://anninrobotics.com/forum/general-discussion/does-ar4-work-reliably-in-an-industrial-setup-over-multiple-cycles-does-anyone-have-experience-with-such-use-case/) ran 24 hours | vice 400 to 650 out, 100 to 350 up; 1 kg; 0.5 mm, the vice does the rest | same bench (E) | from the front 100 (97), from above 50 (17) | its length from above. 150 mm nearer: 94 |
| Emptying a 3D printer | [14 prints in 8 hours](https://anninrobotics.com/user-build/uc-davis-ar4-bambu-a1-mini-automated-print-cell/) at a university, but [its code](https://github.com/koghalai123/ar4Automating3DPrinter) needs watching; [one](https://news.ycombinator.com/item?id=48601477) gave up | plate 350 to 600 out, 80 to 250 up, fingers level to 45°; 0.5 kg; 1 mm | same table (E) | 98 (100); with a door 100 (90) | getting the print loose, and the way with the plate in hand |
| Drawing, soldering, glue, laser | 16 sets by 11 accounts; [soldering](https://anninrobotics.com/user-build/ar4-soldering-robot-with-extruder-feed/) shown, [drawing](https://3dprintingindustry.com/news/review-the-dobot-magician-all-in-one-robot-for-education-139097/) fine on a desktop arm | an A3 sheet, 200 to 500 out, tool straight down; light; 0.3 mm | same table | 100 (89) | accuracy, not known yet |
| Board games | 85 sets by 18 accounts; [several](https://www.youtube.com/watch?v=qwZDZwg1g9o) [shown](https://www.hackster.io/ricpd/chess-playing-robot-arm-that-will-beat-you-678035) | 400 x 400 mm, 200 to 600 out, fingers down; 50 g; 3 mm | same table | 91 (65); 97 if 50 mm nearer | far corners |
| Coffee, drinks | shown: [pour-over](https://scferro.github.io/projects/07-pour-over-coffee-using-a-7dof-robot-arm), [matcha](https://seeed.cc/post/2025-embodied-ai-hackathon-recap) | machine 400 to 650 out, 150 to 400 up, level; 0.3 kg; 3 mm | same worktop (E) | 100 (92) | hot drink beside the wires (E) |
| Pouring | 11 sets by 7 accounts, 3 % of DROID | 300 to 600 out, 100 to 350 up, hand level | same table | hand pointing away 89 (98), sideways 10 (3) | a hand that points sideways |
| Drawers, doors, cupboards | 29 sets by 13 accounts, 15 % of DROID | drawer 350 to 650 out, from 100 below the base to 300 above; cupboard 480 to 900 over the worktop ([400 at least](https://www.homebuilding.co.uk/advice/kitchen-worktop-height) is usual) | DROID: a desk of its own, pushed up to it | drawer 94 (91), cupboard 35 (21) | where it stands. On a 300 mm box: 96 (84) |
| Dishwasher, low drawers, floor | [wished for](https://github.com/PCrnjak/PAROL6-Desktop-robot-arm/issues/9); one team added [a lift](https://seeed.cc/post/2025-embodied-ai-hackathon-recap) | 300 to 750 below the worktop | base would have to stand lower | 0 (0) | where it stands. J2 to +30°: 2 |
| Folding cloth | 27 sets by 14 accounts, 12 % of DROID; [one](https://cwoodhayes.github.io/projects/lehome-challenge-2026/), [another](https://cyberwave-bostonx-cloth-folding-so101.netlify.app/), [two more](https://seeed.cc/post/2025-embodied-ai-hackathon-recap) | 500 x 700 mm, 200 to 700 out, fingers down; 0.3 kg; 10 mm | same table | 70 (52) | needs two arms |
| Wiping | 26 sets by 19 accounts | 500 x 800 mm, flat | same table | 73 (56) | its length |
| Plugging in, screws, assembly | 61 sets by 26 accounts, 1.4 % of DROID | 250 to 500 out, fingers pointing any way; 0.2 kg; 0.3 mm | same table | 69 (53) | fingers that point back at the base; accuracy |
| Welding, grinding | tried or shown: [1](https://anninrobotics.com/forum/robot-builds/tig-welding-with-ar2/), [2](https://www.youtube.com/shorts/D0Alrxj0Mb4), [3](https://anninrobotics.com/user-build/ar4-for-grinding-and-pick-and-place/). None found in use | 300 to 600 out, tool leaning any way; 1 kg; 0.5 mm | same bench (E) | 54 (35) | its length; welding [stopped one AR4's controller](https://anninrobotics.com/forum/questions/help-needed-teensy-hangs-and-fails-during-welding-on-ar4-robot-possible-emi-issue/) |
| Camera moves | [one owner](https://www.hackster.io/news/is-the-annin-ar4-the-workhorse-robot-arm-for-you-6a26487fb517): too jerky; [one](https://www.youtube.com/watch?v=AuHI6kJaxq0) in a music studio | 200 to 650 out, 150 to 600 up, level; 0.5 kg; smooth | same table (E) | 81 (76) | smoothness. J2 to -180°: 89 |
| Laboratory racks, slides | 19 sets by 8 accounts; [an AR4 loads slides](https://anninrobotics.com/user-build/hans-de-bruin-ar4-slide-to-cassette-loader/) | 250 to 550 out, 600 wide, to 250 up; 0.1 kg; 1 mm | same bench (E) | 88 (87) | little |
| Fetching, handing over | 4 sets by 4 accounts; [a wrench, on a spoken word](https://www.youtube.com/shorts/Phs3fWpO80E) | 500 to 750 out, 200 to 500 up, level; 0.5 kg | same table | 84 (45) | a person within its reach |
| Teaching | [hundreds of courses](https://makiuto.github.io/p/ar4-6-axis-robot-arm.html), says its maker's text; [a teacher](https://news.ycombinator.com/item?id=37446953) finds the AR4 cheap enough | nothing special | | | |

## 4. What owners complain about

Voices that were met, not a survey.

| | Complaint | Voices (C) | For example | This arm |
|---|---|---|---|---|
| 1 | Set-up, software, finding the zero | about 30 | 26 of 31 [problems](https://github.com/ycheng517/ar4_ros_driver/issues) filed at the AR4's driver; [a steep start](https://the-gadgeteer.com/2023/06/02/elephant-robotics-mycobot-280-robotic-arm-review-a-cool-robotic-arm-that-costs-an-arm-and-a-leg/) | its software is its own and nobody else has tried it. By the joints' papers it keeps its zero without power |
| 2 | Play, shaking, drift | about 20 | [much play](https://www.hackster.io/news/is-the-annin-ar4-the-workhorse-robot-arm-for-you-6a26487fb517); [5 to 10 mm off](https://anninrobotics.com/community/resolved-issues/axis-coordinates-off-after-poweroff-repeatability-issue) after a restart; [bending](https://news.ycombinator.com/item?id=14036013) under 1 kg | not known. By sums it gives 0.17 mm to a push of 10 N |
| 3 | Cannot reach: too far, too high, too low | about 13 | a chess board [beyond the first pawns](https://news.ycombinator.com/item?id=48595157), fingers held down; [longer parts](https://www.hackster.io/ricpd/chess-playing-robot-arm-that-will-beat-you-678035) for its corners; [a metal sheet](https://anninrobotics.com/community/questions/ar4-and-sliding-table); [a whole flat](https://github.com/TheRobotStudio/SO-ARM100/issues/154) | as in section 1 |
| 4 | The gripper | 7 | ["the weakest part"](https://dfdxlabs.com/research/2026/robotics-setup/) of one set-up | 86 mm, 40 N; feels its grip only roughly |
| 5 | Too weak | 5 | [hobby arms lack load and reach](https://news.ycombinator.com/item?id=32152883) | 2 kg stretched out |
| 6 | No use for it once built | 3 | [it would sit around](https://hackaday.com/2014/10/19/robot-arm-you-can-build-at-home) | two first jobs are set |
| 7 | Hot or burnt motors | 2 | [folding cloth](https://cyberwave-bostonx-cloth-folding-so101.netlify.app/), [Thor](https://github.com/AngelLM/Thor/issues/29) | J2 holds 88 % of its rated torque in the worst pose with 2 kg on the flange |

## 5. For training: how to stand the arm

- **Begin on the same surface as the work, its middle about 350 mm in front of the base.** That distance fits both sets below.
- **[BridgeData V2](https://huggingface.co/datasets/IPEC-COMMUNITY/bridge_orig_lerobot):** a small arm among toy kitchens and cups. Stand ours the same way, 50 mm further back. It then traces 95 % of 499 whole demonstrations (C).
- **[DROID](https://huggingface.co/datasets/lerobot/droid_1.0.1):** a longer arm in front of real furniture. Its hand works 330 to 750 mm out, from 80 below the base's foot to 470 above (C). From the same place ours traces 6 % of 400 demonstrations. Stood 200 to 250 mm nearer and 100 higher, 45 to 49 %. J2 from -180° to +30° would add 3 (C). The rest needs a longer arm.
- **Cameras:** a model trained on DROID [failed every time](https://arxiv.org/html/2612.08282v1) with a view from the front. Put one camera beside the shoulder before using a ready-made model.
- **RH20T:** nothing was found on how its arms stand.

## 6. Not sure of

- Where the work lies: the spaces in section 3 are mostly estimates. Doors, drawer fronts and the thing in hand were not modelled.
- The AR4 maker's site with its forum, and Hackster, refused automated reading, so they are known from search excerpts. The maker's gallery shows successes only. Reddit was closed. Of videos only the titles were seen.
- "In use" is what owners say of themselves.
- DROID's fingertips are taken 165 mm beyond that arm's flange (E). One picture a second was used, without the first three, as all start from one resting pose.
- The pace rests on the joints' catalogue speeds.
- An "account" may be a person or a group. A set can count under two uses.
