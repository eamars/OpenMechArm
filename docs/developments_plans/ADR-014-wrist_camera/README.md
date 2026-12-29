# ADR-014: a smaller camera at the wrist

**Status:** open. Studied on 2026-12-30 by electronics. Nothing in the design is changed by this page.

**What closes it:** software's scan of the two places below, and then the owner's yes or no. With a yes the camera, its bracket, its wires and the parts list change together, as one piece.

**What started it (owner, 2026-12-30):** "Currently the camera on the toolhead is huge, and I see it potentially getting too closed to other objects during the operation. I don't want that to be knocked down by accident, so I want you to to dispatch a research task to the coordinator to look into a smaller package and not that expensive option. And yes, the viewing angle is matter, and I don't want it to be obstructed by the toolhead too much. One potential area to look into is the toolhead camera from some of the voron printers, combined with small package and high temperature tolerance."

## The short answer

- **Take the Voron kind: a lens head of 9 x 9 mm on a flat cable, its board of 30 x 15 mm apart from it.** The same construction is sold on Taobao with a 120° lens, from ¥154.
- **It stands out 71 mm from the wrist's axis where today's camera stands out 108.** The hotend tool itself reaches 69, so the camera no longer sticks out beside it.
- **It sees as much of the work as today's camera,** at today's lens place or closer in.
- **What it costs: no trigger, and a rolling shutter.** Neither matters for training at the speeds this arm works at (figures below). The bench's two cameras keep both.
- **No small camera with a trigger was found.** The smallest colour one that exposes the whole picture at once is a board of 32 x 32 mm, and that still stands out 90 mm at its best place.

![The wrist from the front, along its axis](reach.svg)

## The candidates

| | Board and lens | Cable leaves | Lens | Sensor | Trigger | Price |
|---|---|---|---|---|---|---|
| **Today:** [Arducam B0385](../ADR-001-hardware_stack/facts.md#cameras), with a 2.1 mm lens | 38 x 38, its lens 14 across and 17.5 high | at the back | 94° across | OV9782, whole picture at once, 1280 x 800 at 100/s | yes, soldered | [US$60](https://www.arducam.com/100fps-global-shutter-color-usb-camera-board-1mp-ov9782-uvc-webcam-module-with-low-distortion-m12-lens-without-microphones-for-computer-laptop-android-device-and-raspberry-pi-arducam.html) (about ¥430), and the lens |
| **1. [得虹, IMX258 on a flat cable](https://item.taobao.com/item.htm?id=740665029195)** | head 8.5 x 8.5 and 5 to 6.5 deep; board 30 x 15 with four holes | flat cable of 175 mm to the board, then a small USB plug | 46, 75, 80, 120, 135 or 160°, the 120° also with a fixed focus | IMX258, line by line, up to 3840 wide | none | from ¥154 |
| **2. [3DO nozzle camera V2.5](https://github.com/3DO-EU/Enclosure-Nozzle-Camera-V2),** the one the Voron world uses | head 9 x 9 and 7 deep, board 30 x 15 (its maker's drawing) | flat cable of 50, 100 or 250 mm | 80° or 120°, both to be had with a lens that turns to focus | IMX258, line by line, 1920 x 1080 at 60/s, 1280 x 720 at 90/s | none | DKK 396 to 476 (about ¥430 to ¥520); [its shop](https://3do.dk/59-dyse-kamera) had none on 2026-12-30 |
| **3. [DECXIN 2633V2](https://detail.tmall.com/item.htm?id=1065739580644)** | 38 x 38, or 32 x 32 with its frame broken off; 16.6 deep and a plug of 4.7 behind | at the back | 89° across, 73 up and down | SC133HGS, whole picture at once, 1280 x 960 at 120/s | yes, on a plug | from ¥153 |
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
| Small head, lens where today's is | 79 mm | 14° | 8 mm |
| **Small head, closer in** | **71 mm** | **10°** | **4 mm** |
| For comparison: hotend tool, gripper, touch probe | 69, 63, 32 mm | | |

- **A good part of today's size is not the camera.** Behind it 12 mm are kept free for a network board of our own, the way back should USB fail through the wrist's wires (ADR-001).
- **The small head's own board fits against the flange's side,** 54 mm from the axis at most, 4 mm clear of all three tools.
- **The bracket keeps its two screws on the flange's ear.** As far as electronics sees no metal changes; mechanical has the last word.

## 2. What it sees

For software's scan, in the tool face's frame (`arm/bought.toml`), millimetres. Give both the lens of 120° corner to corner; on a wide picture that is about 105 to 113° across and 59 to 81° up and down, depending on how the lens draws straight lines.

| | Front of the lens | Looks along | Must cover | To fingertips, nozzle, probe's ball |
|---|---|---|---|---|
| **A, closer in** | (36.9, 47.3, 44.0) | (-0.18, -0.73, 0.66) | 69 x 46° | 112, 62, 81 mm |
| **B, today's place** | (33.6, 57.5, 39.4) | (-0.157, -0.426, 0.891) | 95 x 59° | 119, 73, 89 mm |

A is turned about its lens so that its picture's long side covers the 69°.

**How much of a disc of 25 mm round each tip is hidden by no part** (the simulator's boxes, a rough sum):

| | Gripper | Hotend | Touch probe |
|---|---|---|---|
| Today's, and B | 74 % | 68 % | 90 % |
| A | 72 % | 70 % | 95 % |

- **No place found shows the nozzle's very tip:** the heater's silicone sock hides it, today as well. The printed line shows from 5 mm beside the tip on.
- **The nozzle camera of 80° is too narrow for B** and just about enough for A.
- **Sharpness:** one focus has to serve from the nozzle to the fingertips. B is as sharp as today's by sum. A is a little softer at both ends, some 3 pixels of a picture 1280 wide (sum for a lens of 2.4 mm and F2.2, assumed), as its nearest and farthest work lie further apart. A model's picture of 640 or less does not show that.
- **Which focus the 120° fixed lens is set to is not in the listing.** It has to be about 80 mm. If the seller cannot set it, number 2 comes with a lens that turns.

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

- **Heat decides nothing here.** The 3DO is rated to 65 °C and its maker ran it for 48 hours at 70. The listing of number 1 gives no figure.
- **Off with one plug and two screws,** bracket and all, as today. Head and board come off together, so nobody opens the flat cable's connector on the arm.

## Recommended

**Number 1 with the 120° fixed lens, at place A if software's scan bears it out, otherwise at B.** It is the smallest found, costs about a third of today's, and comes from a shop in China. If its focus cannot be had at 80 mm, number 2 is the same thing with a lens that turns, once it is in stock again.

**If the owner wants the trigger kept at the wrist,** number 3 is the way: a camera as good as today's for ¥153, 90 to 98 mm from the axis in place of 108.

**The bench's two cameras stay as they are.** For the day they are ordered: number 3 is as large as the Arducam, has its trigger on a plug where ours is soldered, and costs about a third.

## What is not known

- Number 1: its current, its temperature, its small USB plug's kind, the focus of its fixed lens, how deep the head with that lens is, and what the 120° version costs beyond "from ¥154".
- How far the time of a picture without a trigger wanders. The first camera shows it, filming one of the arm's lights.
- Prices are those of 2026-12-30; dollars and kroner are changed into yuan by a rate from memory.
