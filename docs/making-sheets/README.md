# How each part is made

One page for each part we have made or print ourselves: from what it is cut, how it is held in each clamping, with which tools, and what is cut last; or how it lies on the printer's bed and what needs support. Each is a recommendation: how a part is cut stays the shop's business. What the milled parts have in common and what they taught is in [Making the milled parts](../making.md).

The pages are written by [`CAD/sheet.py`](../../CAD/sheet.py) from the drawn parts, so nothing is changed here by hand. `python CAD/sheet.py current` tells which page is older than its part.

## Milled

|  | Part | Where it goes | Block | Clampings | Cutting |
| --- | --- | --- | --- | --- | --- |
| <img src="forearm-part.png" alt="part" width="140"> | [Forearm](forearm.md) | on J3 | 219 x 98 x 35 mm | 3 | 24 min |
| <img src="upper-arm-part.png" alt="part" width="140"> | [Upper arm](upper-arm.md) | on J2, holds J3; the shoulder's two hard stops meet its keys | 409.5 x 102 x 45 mm | 2 | 54 min |
| <img src="forearm-end-wall-part.png" alt="part" width="140"> | [Forearm end wall](forearm-end-wall.md) | holds J4 | 98 x 95 x 25 mm | 2 | 11 min |
| <img src="base-plate-part.png" alt="part" width="140"> | [Base plate](base-plate.md) | on the bench | 310 x 310 x 12 mm | 1 | 12 min |
| <img src="base-top-part.png" alt="part" width="140"> | [Base top](base-top.md) | holds J1 | 130 x 130 x 15 mm | 1 | 16 min |
| <img src="shoulder-bracket-part.png" alt="part" width="140"> | [Shoulder bracket](shoulder-bracket.md) | on J1, holds J2 | 127 x 126 x 85 mm | 3 | 57 min |
| <img src="wrist-bracket-1-part.png" alt="part" width="140"> | [Wrist bracket 1](wrist-bracket-1.md) | on J4, holds J5 | 108 x 100 x 81 mm | 3 | 34 min |
| <img src="wrist-bracket-2-part.png" alt="part" width="140"> | [Wrist bracket 2](wrist-bracket-2.md) | on J5, holds J6 | 105.5 x 92.5 x 81 mm | 4 | 25 min |
| <img src="holder-plate-part.png" alt="part" width="140"> | [Holder plate](holder-plate.md) | one for each tool: two on the bench, the touch probe's on the base plate | 165 x 124 x 30 mm | 2 | 19 min |
| <img src="holder-foot-part.png" alt="part" width="140"> | [Holder foot](holder-foot.md) | under each tool holder's two posts, and one under the camera's mast: bolted to the bench | 177 x 68 x 12 mm | 1 | 2 min |
| <img src="lock-ring-part.png" alt="part" width="140"> | [Lock ring](lock-ring.md) | behind the tool flange's wall | 130 x 130 x 6 mm | 1 | 36 min |
| <img src="tool-flange-part.png" alt="part" width="140"> | [Tool flange](tool-flange.md) | on J6 | 105 x 99 x 20 mm | 2 | 60 min |
| <img src="tool-plate-part.png" alt="part" width="140"> | [Tool plate](tool-plate.md) | one on every tool | 98 x 98 x 8 mm | 1 | 22 min |
| <img src="probe-foot-part.png" alt="part" width="140"> | [Probe foot](probe-foot.md) | on the touch probe's tool plate | 74 x 56 x 20 mm | 2 | 4 min |

## Turned, sawn, and the lock's pads

|  | Part | Where it goes | Cut from | Clampings |
| --- | --- | --- | --- | --- |
| <img src="base-post-1-part.png" alt="part" width="140"> | [Base post](base-post-1.md) | between base plate and top plate; its flat end stands in the top plate's groove | round bar Ø35 | 4 |
| <img src="probe-post-part.png" alt="part" width="140"> | [Probe post](probe-post.md) | under the touch probe's holder plate, on the base plate | round bar Ø20: the outside may stay as the bar is supplied | 3 |
| <img src="bench-strip-part.png" alt="part" width="140"> | [Bench strip](bench-strip.md) | under the bench top, two under the base plate, along its sides, one under each tool's holder on the bench and one under the mast's foot: the M8 end in them | flat steel bar 40 x 10, any common kind, as rolled | 1 |
| <img src="lock-pad-part.png" alt="part" width="140"> | [Lock pad](lock-pad.md) | in the back of the tool flange's wall, three, each under one M2 x 3: the lock ring's ramps run up on them | POM plate or strip of 6 mm, all pads side by side out of one piece | 2 |

## Printed

**How a printed part is weighed between easy to print and strong.** A judgement, in this order, and not a law:

1. **Strength first.** The layers run along the main load: across them a part bears half as much, 5 MPa against 10.
2. **What has to be true never lies on support:** teeth, seats, a face on which a joint, a rail or a sensor lies. It lies on the bed, stands upright or is printed last, on top.
3. **Few parts and few screws.** No part is cut in two or made weaker only to save support.
4. **Support of HIPS is fine** where it grows from the bed and a hand gets it out.
5. **A part that lies well and is weak in one place** gets a little more plastic there, before the whole part is turned.

The gripper's jaw shows it. It is one piece and stands on its lug, teeth up, all the rest on HIPS. So finger and plate bend along the layers, and the faces on the carriage and on what is gripped stand upright. Only the rack's teeth bend across the layers: 3.6 MPa at 50 N. What lies on support touches nothing: the rack's back, the plate's outer side and one side of the finger.

|  | Part | Where it goes | Height | Support | The checker |
| --- | --- | --- | --- | --- | --- |
| <img src="wire-clamp-base-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp base](wire-clamp-base.md) | in the base plate's cable hole and out to the open side, two M3 x 10 | 21 mm | 1330 mm² | passes, with notes |
| <img src="wire-saddle-shoulder-on-the-bed.png" alt="on the bed" width="140"> | [Wire saddle shoulder](wire-saddle-shoulder.md) | in the slot of the shoulder bracket's foot, two M3 x 10 | 15.6 mm | none | passes, with notes |
| <img src="wire-clamp-shoulder-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp shoulder](wire-clamp-shoulder.md) | in the trough of the bracket's foot, beside the shoulder joint, two M3 x 10 | 35.6 mm | none | passes, with notes |
| <img src="wire-clamp-elbow-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp elbow](wire-clamp-elbow.md) | upper arm's outer face, two M3 x 10 | 39.4 mm | none | passes, with notes |
| <img src="wire-clamp-upper-arm-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp upper arm](wire-clamp-upper-arm.md) | upper arm, two M3 x 10 | 11.6 mm | none | passes, with notes |
| <img src="wire-clamp-forearm-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp forearm](wire-clamp-forearm.md) | forearm, two M3 x 10 | 19.9 mm | none | passes, with notes |
| <img src="wire-clamp-behind-J4-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp behind J4](wire-clamp-behind-J4.md) | forearm end wall, from behind, two M3 x 10 | 46 mm | none | passes, with notes |
| <img src="wire-clamp-wrist-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp wrist](wire-clamp-wrist.md) | wrist bracket 1, two M3 x 10 | 44 mm | none | passes, with notes |
| <img src="wire-cradle-wrist-on-the-bed.png" alt="on the bed" width="140"> | [Wire cradle wrist](wire-cradle-wrist.md) | wrist bracket 2, two M3 x 10 | 38 mm | 18 mm² | passes, with notes |
| <img src="wire-strap-wrist-on-the-bed.png" alt="on the bed" width="140"> | [Wire strap wrist](wire-strap-wrist.md) | wrist bracket 1, two M3 x 10 | 3 mm | none | passes, with notes |
| <img src="switch-bridge-on-the-bed.png" alt="on the bed" width="140"> | [Switch bridge](switch-bridge.md) | in the tool flange, under one M3 x 10; the switch hangs under it by two M2 x 6 | 2.2 mm | none | passes, with notes |
| <img src="wire-clamp-bench-trunk-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp bench trunk](wire-clamp-bench-trunk.md) | base plate, beside the control board, two M3 x 10 | 7.2 mm | none | passes, with notes |
| <img src="wire-clamp-bench-cables-on-the-bed.png" alt="on the bed" width="140"> | [Wire clamp bench cables](wire-clamp-bench-cables.md) | base plate, beside the control board's plugs, two M3 x 10 | 7.2 mm | none | passes, with notes |
| <img src="T-board-carrier-shoulder-on-the-bed.png" alt="on the bed" width="140"> | [T board carrier shoulder](T-board-carrier-shoulder.md) | right edge of the shoulder bracket's foot, two M3 x 10 | 14.2 mm | 2253 mm² | passes, with notes |
| <img src="T-board-carrier-elbow-on-the-bed.png" alt="on the bed" width="140"> | [T board carrier elbow](T-board-carrier-elbow.md) | upper arm's outer face, over the wires, four M3 x 10 | 25.6 mm | none | passes, with notes |
| <img src="board-tray-base-on-the-bed.png" alt="on the bed" width="140"> | [Board tray base](board-tray-base.md) | base plate, open side, three M3 x 10 in threads of the pattern | 9 mm | none | passes, with notes |
| <img src="board-spacer-8-on-the-bed.png" alt="on the bed" width="140"> | [Board spacer 8](board-spacer-8.md) | under the forearm board | 8 mm | none | passes |
| <img src="board-spacer-10-on-the-bed.png" alt="on the bed" width="140"> | [Board spacer 10](board-spacer-10.md) | under the control board | 10 mm | none | passes |
| <img src="mark-plug-J1-on-the-bed.png" alt="on the bed" width="140"> | [Mark plug J1](mark-plug-J1.md) | in the base's top plate, from below, one M3 x 10 | 17.1 mm | 62 mm² | passes, with notes |
| <img src="mark-plug-J2-on-the-bed.png" alt="on the bed" width="140"> | [Mark plug J2](mark-plug-J2.md) | in the shoulder bracket, from behind, one M3 x 10 | 19.1 mm | 66 mm² | passes, with notes |
| <img src="mark-plug-J3-on-the-bed.png" alt="on the bed" width="140"> | [Mark plug J3](mark-plug-J3.md) | in the upper arm, from outside, one M3 x 10 | 34.1 mm | 61 mm² | passes, with notes |
| <img src="camera-bracket-on-the-bed.png" alt="on the bed" width="140"> | [Camera bracket](camera-bracket.md) | on the tool flange's ear, two M3 x 10 | 39.4 mm | none | passes, with notes |
| <img src="camera-head-mast-on-the-bed.png" alt="on the bed" width="140"> | [Camera head mast](camera-head-mast.md) | on the mast, an M8 x 25 | 62.4 mm | none | passes, with notes |
| <img src="camera-post-front-on-the-bed.png" alt="on the bed" width="140"> | [Camera post front](camera-post-front.md) | bench top, four wood screws 5 x 25 | 218 mm | none | passes, with notes |
| <img src="camera-plug-post-on-the-bed.png" alt="on the bed" width="140"> | [Camera plug post](camera-plug-post.md) | right edge of the shoulder bracket's foot, near its front end, one M3 x 10 | 7.4 mm | none | passes, with notes |
| <img src="plug-plate-on-the-bed.png" alt="on the bed" width="140"> | [Plug plate](plug-plate.md) | rear corner of the base plate, two M3 x 10 | 4 mm | none | passes, with notes |
| <img src="Jetson-tray-on-the-bed.png" alt="on the bed" width="140"> | [Jetson tray](Jetson-tray.md) | on the bench behind the base plate, two screws into the plate | 16 mm | 915 mm² | passes, with notes |
| <img src="Orbiter-duct-on-the-bed.png" alt="on the bed" width="140"> | [Orbiter duct](Orbiter-duct.md) | between that fan and its post, one of the fan's two M3 x 30 through it | 32.9 mm | none | passes, with notes |
| <img src="gripper-body-on-the-bed.png" alt="on the bed" width="140"> | [Gripper body](gripper-body.md) | on the gripper motor's front | 46 mm | none | passes, with notes |
| <img src="gripper-pinion-on-the-bed.png" alt="on the bed" width="140"> | [Gripper pinion](gripper-pinion.md) | on the gripper motor's output | 9.6 mm | none | passes, with notes |
| <img src="gripper-jaw-on-the-bed.png" alt="on the bed" width="140"> | [Gripper jaw](gripper-jaw.md) | one on each carriage | 38 mm | 333 mm² | passes, with notes |
| <img src="hotend-wedge-on-the-bed.png" alt="on the bed" width="140"> | [Hotend wedge](hotend-wedge.md) | on the hotend's tool plate, four M3 x 10 through the plate's back into lock nuts | 39.5 mm | none | passes |
| <img src="Orbiter-plate-on-the-bed.png" alt="on the bed" width="140"> | [Orbiter plate](Orbiter-plate.md) | on the hotend's wedge, four M3 x 10 into its inserts | 54 mm | none | passes, with notes |
| <img src="Rapido-block-on-the-bed.png" alt="on the bed" width="140"> | [Rapido block](Rapido-block.md) | on the hotend's plate, four M3 x 10 from behind into its inserts | 35.2 mm | none | passes, with notes |

## The printed skin

Still being worked on, so a piece may change: each page is of the piece as drawn on the day it names.

|  | Piece | Where it goes | Height | Support | The checker |
| --- | --- | --- | --- | --- | --- |
| <img src="skin-upper-arm-band-shoulder-end-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: band, shoulder end](skin-upper-arm-band-shoulder-end.md) | round the upper arm's shoulder end, held by the frame's screws from inside | 28.4 mm | none | passes, with notes |
| <img src="skin-upper-arm-band-elbow-end-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: band, elbow end](skin-upper-arm-band-elbow-end.md) | round the upper arm's elbow end, held by the frame's screws from inside | 28.4 mm | none | passes, with notes |
| <img src="skin-upper-arm-cap-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: cap](skin-upper-arm-cap.md) | over the shoulder joint's end, three M3 x 10 into the frame | 42 mm | none | passes, with notes |
| <img src="skin-upper-arm-body-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: body](skin-upper-arm-body.md) | along the upper arm's outer side, four M3 x 10 into the frame; carries two light boards | 204 mm | 71 mm² | passes, with notes |
| <img src="skin-upper-arm-drum-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: drum](skin-upper-arm-drum.md) | over the elbow joint's back, four M3 x 10 into the frame | 60 mm | none | passes, with notes |
| <img src="skin-upper-arm-frame-shoulder-end-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: frame, shoulder end](skin-upper-arm-frame-shoulder-end.md) | on the upper arm's rows of threads, three M3 x 10; four more go through it into the band | 22.6 mm | none | passes, with notes |
| <img src="skin-upper-arm-frame-elbow-end-on-the-bed.png" alt="on the bed" width="140"> | [Skin, upper arm: frame, elbow end](skin-upper-arm-frame-elbow-end.md) | on the upper arm's rows of threads, three M3 x 10; six more go through it into the bands | 22.6 mm | 63 mm² | passes, with notes |
| <img src="skin-forearm-front-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: front](skin-forearm-front.md) | on the forearm's open side, four M3 x 10 into the frame | 15.2 mm | none | passes, with notes |
| <img src="skin-forearm-back-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: back](skin-forearm-back.md) | the deep shell over the forearm's board, four M3 x 10; carries two light boards | 233.3 mm | none | passes, with notes |
| <img src="skin-forearm-rim-upper-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: rim, upper half](skin-forearm-rim-upper.md) | round the elbow, two M3 x 10 into the frame | 37.4 mm | none | passes, with notes |
| <img src="skin-forearm-rim-lower-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: rim, lower half](skin-forearm-rim-lower.md) | round the elbow, two M3 x 10 into the frame | 37.4 mm | none | passes, with notes |
| <img src="skin-forearm-frame-upper-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: frame, upper half](skin-forearm-frame-upper.md) | on the forearm, two M3 x 10 | 35 mm | 1295 mm² | passes, with notes |
| <img src="skin-forearm-frame-lower-on-the-bed.png" alt="on the bed" width="140"> | [Skin, forearm: frame, lower half](skin-forearm-frame-lower.md) | round the forearm's lower edge; front, rim and back shell tie it to the upper half | 35 mm | 1016 mm² | passes, with notes |
| <img src="skin-wrist-1-body-on-the-bed.png" alt="on the bed" width="140"> | [Skin, wrist: body of the first half](skin-wrist-1-body.md) | on wrist bracket 1, two M3 x 10 beside J5's motor | 75 mm | none | passes, with notes |
| <img src="skin-wrist-1-cap-on-the-bed.png" alt="on the bed" width="140"> | [Skin, wrist: cap of the first half](skin-wrist-1-cap.md) | over J5's motor, four M3 x 10 into the body | 18.8 mm | none | passes, with notes |
| <img src="skin-wrist-1-seam-on-the-bed.png" alt="on the bed" width="140"> | [Skin, wrist: seam of the first half](skin-wrist-1-seam.md) | between body and cap, held by the cap's screws | 6.6 mm | none | passes, with notes |
| <img src="skin-wrist-2-shell-on-the-bed.png" alt="on the bed" width="140"> | [Skin, wrist: shell of the second half](skin-wrist-2-shell.md) | on wrist bracket 2, two M3 x 10 | 88.4 mm | none | passes, with notes |
| <img src="skin-shoulder-body-on-the-bed.png" alt="on the bed" width="140"> | [Skin, shoulder](skin-shoulder-body.md) | on the shoulder bracket's upright, three M3 x 10 from behind; carries two light boards and the fan | 115 mm | 12 mm² | passes, with notes |
| <img src="skin-base-front-on-the-bed.png" alt="on the bed" width="140"> | [Skin, base: front](skin-base-front.md) | on the base plate, three M3 x 10; carries two light boards | 116.4 mm | none | passes, with notes |
| <img src="skin-base-back-on-the-bed.png" alt="on the bed" width="140"> | [Skin, base: back cover, large piece](skin-base-back.md) | behind the base, two M3 x 10 into the front piece; its lip holds the corner's edge | 74.4 mm | none | passes, with notes |
| <img src="skin-base-corner-on-the-bed.png" alt="on the bed" width="140"> | [Skin, base: back cover, corner](skin-base-corner.md) | behind the base, beside the touch probe's holder, two M3 x 10 into the front piece | 74.4 mm | none | passes, with notes |
| <img src="skin-base-board-cover-on-the-bed.png" alt="on the bed" width="140"> | [Skin, base: cover over the T board and the clamp](skin-base-board-cover.md) | on the base plate, beside the base's front piece, four M3 x 10 | 42 mm | 12 mm² | passes, with notes |
