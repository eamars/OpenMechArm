# ADR-014: a smaller camera at the wrist

- **Asked:** Is there a smaller camera for the wrist, so that it is not knocked off in the work?
- **Came out:** Yes: a lens head of 9 x 9 mm on a flat cable, from ¥154. It stands out 79 mm in place of 108 and is in the way half as often. It has no trigger; its pictures are timed to about 2 ms.
- **When:** 2026-12-30
- **Subject:** Cameras and lights

**Status:** closed, 2026-12-30. The small head stands in the arm's data on its printed mount, which is clear of the arm in every pose the joints allow: 2.8 mm left with J5 at its limit of 107° ([`places.md`](places.md)). Its wires are laid to the plug and the cables' check passes, its line is in the parts list, and the trigger's pair is gone from J4 to J6. Still the owner's, on the bench: one camera bought first, for its focus, its plug and its current (the parts list's line says what to ask for). Decided by the owner on 2026-12-30: "Yes, take it". The small head without a trigger, candidate 1, at place 1 of [`places.md`](places.md): today's lens place, aimed at the middle of the work. On the trigger the owner asked first: "If the stream of video is constant then I guess we should be able to synchronize the frame with relatively good confidence?" It is so, by section 4. Studied that day by electronics; the places counted by software. **What closes it:** the camera stands in its place in the arm's data, on a mount that nothing on the arm meets, with its wires and its line in the parts list, and the trigger's pair gone from J4 to J6.

**What started it (owner, 2026-12-30):** "Currently the camera on the toolhead is huge, and I see it potentially getting too closed to other objects during the operation. I don't want that to be knocked down by accident, so I want you to to dispatch a research task to the coordinator to look into a smaller package and not that expensive option. And yes, the viewing angle is matter, and I don't want it to be obstructed by the toolhead too much. One potential area to look into is the toolhead camera from some of the voron printers, combined with small package and high temperature tolerance." And, the same day: "For camera, the position should also be accounted as the package and position both contributes to the potential obstruction to the arm position and its free space of motion."

## The short answer

- **Take the Voron kind: a lens head of 9 x 9 mm on a flat cable, its board of 30 x 15 mm apart from it.** The same construction is sold on Taobao with a 120° lens, from ¥154.
- **It stands out 78 mm from the wrist's axis where today's camera stands out 108,** and is in the arm's way [half as often](places.md). The hotend tool itself reaches 69.
- **It sees as much of the work as today's camera,** from the same lens place, aimed at the middle of the work. Lying flat on the flange it would stand out least, 57 mm, but there the tools themselves hide most of their work.
- **What it costs: no trigger, and a rolling shutter.** Neither matters for training at the speeds this arm works at (figures below). The bench's two cameras keep both.
- **No small camera with a trigger was found.** The smallest colour one that exposes the whole picture at once is a board of 32 x 32 mm, and that still stands out 90 mm at its best place.

![The wrist from the front, along its axis](reach.svg)

## The candidates

| | Board and lens | Cable leaves | Lens | Sensor | Trigger | Price |
|---|---|---|---|---|---|---|
| **Today:** [Arducam B0385](../ADR-001-hardware_stack/facts.md#cameras), with a 2.1 mm lens | 38 x 38, its lens 14 across and 17.5 high | at the back | 94° across | OV9782, whole picture at once, 1280 x 800 at 100/s | yes, soldered | [US$60](https://www.arducam.com/100fps-global-shutter-color-usb-camera-board-1mp-ov9782-uvc-webcam-module-with-low-distortion-m12-lens-without-microphones-for-computer-laptop-android-device-and-raspberry-pi-arducam.html) (about ¥430), and the lens |
| **1. [得虹, IMX258 on a flat cable](https://item.taobao.com/item.htm?id=740665029195)** | head 8.5 x 8.5 and 5 to 6.5 deep; board 30 x 15 with four holes | flat cable of 175 mm to the board, then a small USB plug | 46, 75, 80, 120, 135 or 160°, the 120° also with a fixed focus | IMX258, line by line, up to 3840 wide | none | from ¥154 |
| **2. [3DO nozzle camera V2.5](https://github.com/3DO-EU/Enclosure-Nozzle-Camera-V2),** the one the Voron world uses | head 9 x 9 and 7 deep, board 30 x 15 (its maker's drawing, `NC_LED-FPC_PCB_V2.5.step`) | flat cable of 50, 100 or 250 mm | 80° or 120°, to be had with a lens that turns to focus; the nozzle camera's glued lens is fixed at 34.5 mm, too near for us | IMX258, line by line, 1920 x 1080 at 60/s, 1280 x 720 at 90/s | none | DKK 396 to 476 (about ¥430 to ¥520); [its shop](https://3do.dk/59-dyse-kamera) had none on 2026-12-30 |
| **3. [DECXIN 2633V2](https://detail.tmall.com/item.htm?id=1065739580644)** | 38 x 38, or 32 x 32 with its frame broken off; 16.6 deep and a plug of 4.7 behind | at the back, to the rear | 89° across, 73 up and down | SC133HGS, whole picture at once, 1280 x 960 at 120/s | yes, on a plug | from ¥153 |
| **4. [Goobuy's OV9782 on flat cables](http://okgoobuy.com/ov9782-split-usb-camera.html)** | small heads, size not given | flat cable | 100° corner to corner | OV9782, whole picture at once | not said | only as a pair of heads on one board, for makers' projects; no price |
| **5. [Wrist camera sold for hobby arms](https://github.com/INNO-MAKER/U20CAM-1080P-S1)** | 32 x 32 | at the back | 103 to 106° across | line by line, 1920 x 1080 at 30/s | none | the like on Taobao: ¥58 |

- **All are plain USB cameras** at 480 Mbit/s that compress by themselves and need no driver.
- **Current:** today's takes 200 mA at most. Neither 1 nor 2 gives a figure, so the first one is measured. 250 mA would lose about 0.25 V on the way through the arm (sum), and 4.75 V would arrive.
- **Number 4 would be the best of both,** if it were sold with one head. Its own page says the flat cable is not made to be bent often. On the wrist nothing bends it, as head and board sit on one bracket.
- **Number 5 is no smaller than 3** and has none of its advantages.
- **Not taken up:** endoscope cameras of 6 to 8 mm, as the ones found see only 60 to 70° or are made to be sharp very close; depth cameras, which are larger and dearer than today's.

## 1. How far it stands out

By the drawn arm: `python docs/developments_plans/ADR-014-wrist_camera/reach-and-view.py`. Each figure takes in the printed holder round the camera, but not yet the stalk that carries a small head.

| | From the wrist's axis | Nozzle may lean towards it | Nearest part of a tool |
|---|---|---|---|
| Today's, with the room kept behind it | 108 mm | 5° | 6 mm |
| Board of 32 mm, lens where today's is | 98 mm | 7° | 5 mm |
| Board of 32 mm, its closest place | 90 mm | not at all: it hangs below the nozzle's tip | 6 mm |
| Small head, lens where today's is | 79 mm | 14° | 7 mm |
| **The same, aimed at the middle of the work: taken** | **78 mm** | **12°** | **7 mm** |
| Small head, closer in | 71 mm | 10° | 4 mm |
| Small head, sunk beside the flange's ear | 68 mm | 25° | 4 mm |
| Small head, lying on the ear | 57 mm | 29° | stands on the ear |
| For comparison: hotend tool, gripper, touch probe | 69, 63, 32 mm | | |

- **A good part of today's size is not the camera.** Behind it 12 mm were kept free for a network board of our own, the way back should USB fail through the wrist's wires (ADR-001).
- **The small head's own board sits on the mount,** its plug beside the slot the wires come out of ([where](../../mechanics.md)). Standing upright beside the flange, as the scan counted it, it brought its corner so near to the bench that the nozzle could lean only 6° towards it, by mechanical's first drawing. At 36 or 44° round the hotend's holder would touch it as that tool is taken ([the count](places.md)).
- **As drawn the camera stands out 79 mm and the nozzle can lean 12° towards it** ([the mount](../../mechanics.md)). The mount keeps the two screws on the flange's ear, and no metal changes. The picture stands turned by 10° about its own axis against the place counted here, so that the mount prints without support.

## 2. What it sees

| | Must cover | To fingertips, nozzle, probe's ball |
|---|---|---|
| **A, closer in** | 69 x 46° | 112, 62, 81 mm |
| **B, today's place** | 95 x 59° | 119, 73, 89 mm |
| **B aimed at the middle of the work, taken** | 62 x 36° | 119, 73, 89 mm |
| Sunk beside the ear | 95 x 51° | 150, 102, 115 mm |
| Lying on the ear | 97 x 58° | 138, 90, 102 mm |

The lens of 120° corner to corner covers about 105 to 113° across on a wide picture and 59 to 81° up and down, depending on how the lens draws straight lines.

**How much of a disc of 25 mm round each tip is hidden by no part** (the simulator's boxes, a rough sum):

| | Gripper | Hotend | Touch probe |
|---|---|---|---|
| Today's, and B | 74 % | 68 % | 90 % |
| A | 72 % | 70 % | 95 % |
| Sunk beside the ear | 19 % | 19 % | 56 % |
| Lying on the ear | 4 % | 15 % | 42 % |

- **Low places see past the tools badly:** from there the gripper's motor and body and the hotend stand before their own tips. All round the flange, no low place shows more than a third of both.
- **No place found shows the nozzle's very tip:** the heater's silicone sock hides it, today as well. The printed line shows from 5 mm beside the tip on.
- **A lens of 80° covers the angle at A and at B aimed anew, but not the distances:** with its focus at 80 mm it is sharp only from 72 to 89 mm (sum). So it stays the one of 120°.
- **Sharpness:** one focus has to serve from the nozzle, 73 mm away, to the fingertips at 119. Set to 90 mm, both ends are smeared by 2 pixels of a picture 1280 wide; set to 80, the fingertips by 3 (sum for a lens of 2.4 mm and F2.2, assumed). A model's picture of 640 or less shows neither.
- **Which focus the 120° fixed lens is set to is not in the listing.** It should be 90 mm; 80 still does. If the seller cannot set it, number 2 comes with a lens that turns.

## 3. The wire through the wrist

- **The same four thin wires and the same plugs do.** Only the last plug, at the camera, is another kind.
- **A lower data rate does not make the pair easier.** Fast USB always signals at 480 Mbit/s, whatever the camera sends. Fewer data only mean fewer packets that noise can hit. The bench test stays as planned.
- **Two wires fewer through J4, J5 and J6:** the trigger's pair goes, with its plug and its soldered end.
- **Given up: the ready place for a network board behind the camera.** If USB fails on the bench, the first way back stays, a cable with a wound screen; the second would need a new place for that board.

## 4. What is lost for recording

| | Today's | Small head | Does it matter |
|---|---|---|---|
| **When was the picture taken?** | known to 0.14 ms | the computer notes when each picture begins to arrive; the camera's own delay is measured once and taken off. Left: about 2 ms (assumed, the first camera shows it) | No. The joints are read every 8 ms, and the angles in between are worked out. At 0.25 m/s, 2 ms are 0.5 mm |
| **At the same moment as the bench's cameras?** | yes | at 60 pictures a second the nearest one is at most 8 ms off | Hardly: 2 mm at 0.25 m/s, and its time is known |
| **The whole picture at once?** | yes | from its top to its bottom 12.5 ms pass (sum from the [sensor's Linux driver](https://github.com/torvalds/linux/blob/master/drivers/media/i2c/imx258.c)) | At 0.25 m/s what passes by leans by 3 mm over the picture's height. The exposure of 10 ms that our lamps ask for smears it by 2.5 mm with any camera. The tool stands still in the picture |
| **Even light under lamps** | every picture on the same beat | must be exposed for 10 ms or a multiple, or it shows stripes; the 3DO has a setting for 50 Hz mains | A setting |

- **Others train without a trigger at the wrist.** [UMI](https://arxiv.org/html/2402.10329v3) uses one GoPro at the wrist, measures its delay once, takes 10 to 20 pictures a second and works out the arm's place at each picture's time. [ALOHA](https://arxiv.org/abs/2304.13705) uses four webcams, two of them at the wrists.
- **What would turn it round:** measuring from the wrist's pictures while the arm moves fast. Nothing planned does: the look at the mark on the probe's holder (ADR-012) is taken standing still.

## 5. Heat and repair

- **Heat decides nothing here.** The 3DO is rated to 65 °C and its maker ran it for 48 hours at 80. The listing of number 1 gives no figure.
- **Off with one plug and two screws,** bracket and all, as today. Head and board come off together, so nobody opens the flat cable's connector on the arm.

## Recommended

**Number 1 with the 120° fixed lens, at today's lens place, aimed at the middle of the work.** The camera is the smallest found, costs about a third of today's, and comes from a shop in China. One is bought and tried first. If its focus cannot be had at 80 to 90 mm, number 2 is the same thing with a lens that turns, once it is in stock again.

**If the owner wants the trigger kept at the wrist,** number 3 is the way: a camera as good as today's for ¥153, 90 to 98 mm from the axis in place of 108.

**The bench's two cameras stay as they are.** For the day they are ordered: number 3 is as large as the Arducam, has its trigger on a plug where ours is soldered, and costs about a third.

## What is not known

- Number 1: its current, its temperature, its small USB plug's kind, the focus of its fixed lens, how deep the head with that lens is, and what the 120° version costs beyond "from ¥154".
- How far the time of a picture without a trigger wanders. The first camera shows it, filming one of the arm's lights.
- Prices are those of 2026-12-30; dollars and kroner are changed into yuan by a rate from memory.

## For the scan of places

Software's scan and its result: [`places.md`](places.md). The places and boxes are those of `reach-and-view.py`, which the scan reads; the script prints the table of places. All in millimetres.

**The packages,** as boxes in the camera's own frame: z = 0 at the lens's front, z the way it looks, x along the picture's long side. A printed holder of 2 mm round a small head is in them, a stalk is not.

| Package | Boxes, x by y by z | Held by | Its cable |
|---|---|---|---|
| **Small head** (1 and 2) | head ±6.5 by ±6.5 by -9 to 0; the flat cable's fold ±4.5 by -9.5 to -6.5 by -9 to -6 | a printed clip round it: it has no holes | flat, 9 wide, leaves to one side along the back |
| **The small head's own board,** as the scan had it | 30 x 23 x 7, of it 5 at one long side for the USB plug's wires and 3 at the other for the flat cable's fold | four holes, 26 x 11 apart, 2 wide (number 2's drawing) | four thin wires |
| **Board of 32** (3) | plug and parts ±16 by ±16 by -25.3 to -21.3; behind the board ±13 by ±13 by -21.3 to -16.6; board ±16 by ±16 by -16.6 to -15; lens ±7 by ±7 by -15 to 0; the plug's wires ±6 by -16 to -10 by -31 to -25.3 | four holes, 28 x 28 apart, 2.2 wide | to the rear |
| **Today's,** with the room behind it for a network board | board and lens ±19 by ±19 by -39.6 to -18, ±8.5 by ±8.5 by -18 to 0 | four holes, 28 x 28 apart, 2.8 wide | along the board or to the rear, not published |

**The places,** in the tool face's frame (`arm/bought.toml`). They turn with J6.

| Place | Front of the lens | Looks along | Its picture's long side along |
|---|---|---|---|
| Today's; B; the board of 32 there | (33.6, 57.4, 39.4) | (-0.157, -0.426, 0.891) | (0.127, -0.904, -0.409) |
| **B aimed at the middle of the work, small head: taken** | (33.6, 57.4, 39.4) | (-0.121, -0.732, 0.671) | (0.745, -0.514, -0.425) |
| Board of 32, its closest place | (41.7, 43.2, 44.0) | (-0.261, -0.702, 0.662) | (0.697, -0.612, -0.375) |
| A, small head, closer in | (36.9, 47.3, 44.0) | (-0.180, -0.730, 0.660) | (0.705, -0.563, -0.431) |
| Small head, lying on the ear | (17.2, 44.8, 8.7) | (0, 0, 1) | (-0.174, 0.985, 0) |
| Small head, sunk beside the ear | (21.5, 56.0, 0.0) | (0, 0, 1) | (0, 1, 0) |

- **Before J6, on its housing,** the scan found no good place. The housing is bare on the side away from J5, from 19 to 43 mm behind the tool face and 38 mm from the axis. Head and board both have room there. The camera's four wires then end before J6 and no longer twist with it.
- **On the bracket between J4 and J5, or further back: no place given.** J5 bends by up to 107°, and with it the tool leaves the picture, which reaches some 55° to each side.
- **Lying on the ear,** the head takes the room of the bracket's two screws, so another hold has to be found. Beside the ear nothing is in its way.

**What limits a place:**

| | Lens, across by up and down | Sharp, with the focus at 80 mm | Cable | Warmth |
|---|---|---|---|---|
| **Number 1** | 105 x 59° at the least, with 120° corner to corner | 60 to 120 mm (assumed lens) | 175 mm, so some of it lies folded | not given |
| **Number 2** | the same | the same; its lens turns | 50, 100 or 250 mm; 50 is enough at A | 65 °C, tried at 80 |
| **Number 3** | 89 x 73° | 57 to 134 mm | thin wires | not given |
| **Today's** | 94 x 62° | 60 to 119 mm | thin wires | not known here |

- **Sharp** means here: smeared by no more than 3 pixels of a picture 1280 wide (sum). With the focus at 90 mm numbers 1 and 2 are sharp from 65 to 145.
- **The flat cable is folded once and then left alone.** The 3DO's maker allows one fold of 180° at the same spot. So head and board sit on the same side of J6, whichever it is.
- **From the heater** A is 47 mm away, B 57, the two low places 68 or more, and J6's housing behind the tool face 84. Nothing that melts may come nearer than 6 mm (`arm/bought.toml`). How warm a camera gets there is not worked out.
