# The metal: what was decided, and why

Sizes are in [`CAD/dims.py`](../CAD/dims.py), positions in [`arm/arm.toml`](../arm/arm.toml), the order of assembly in
[`arm/order.toml`](../arm/order.toml), what to buy in [`BOM.csv`](../BOM.csv). Loads, margins, weights and stiffness are not written here: the scripts
print them from the drawn parts (`python check.py -v`). The main ones are in the [`README`](../README.md).

## Decisions

| Subject | Decision | Why |
|---|---|---|
| Motors | EYOU PHU20 at base and shoulder, PHU17 at the elbow, PHU14 three times in the wrist. All ratio 101, all with a brake | only what the shop lists is bought (owner, 2026-12-23). On published figures no other maker did better for this arm. Without a brake nothing holds a joint when the power is off, the base turn included. J2 holds 88 % of its rated torque with the arm stretched out (`python arm/sizing.py`). A PHU25 at base and shoulder would suit the arm better: about half of its rated torque there, and a sixth less give sideways. It is hard to source, so the PHU20 is the motor of this run (owner, 2026-12-27): [ADR-006](developments_plans/ADR-006-shoulder_motor/README.md) |
| Wrist | in line: roll, pitch, roll, with the three axes meeting in one point | the tool stays on the forearm's centre line, and the joint angles split into two small problems. An offset wrist puts the tool 70 mm to the side. A differential wrist puts belts and bevel gears after the joint's own encoder, so their play cannot be seen or corrected |
| Base | bolted to a bench with a steel frame and a 30 mm wooden top, four M8 into two steel strips under it. The work (print bed, trickler) stands on the same metal plate as the arm, so that a moving bench moves both | the bench is probably the softest thing under the arm. Four bolts close outside the four posts are enough: with half their pull lost in the wood they stand 5 times what the base joint's bearing passes on, and the base slides round only at 1.6 times what its gear takes in a knock (`python CAD/loads.py`). The plate's four corner holes stay empty, as spares. Bolts there would need strips of another length, and by a rough sum for the wood they would save 0.002 to 0.005 mm at the tool for a 10 N push, where the arm itself gives 0.1 to 0.4 |
| The spare RU124 bearing | stays in reserve | the base joint carries the load several times over. Two stiff bearings on one axis fight each other, so it would need a flex plate and two more precision parts |
| Metal and plastic | metal is the skeleton, printed parts are the skin. Strength is reckoned on the bare metal; the skin counts as dead weight only | owner, 2026-12-24 |
| Upper arm | one solid bar, 52 mm wide and 30 thick between two round ends. No pocket, no lid, no channel for the cable. On its inner side a round pad, 4 mm high, stands on the shoulder joint's output, with the two keys of the shoulder's stops on either side of it: all one piece, from 40 mm plate. Round them that side lies 0.6 mm deeper, so that the stops' rubber rings pass 1 mm beside it | alone it is as stiff as the pocketed bar with its 2 mm lid was, and stronger, for 0.3 kg more. The skin will hide the cable (owner, 2026-12-24). Pad and key were a separate spacer: one more part, and two more faces between the joint and the arm, each with its own error |
| Holes on the upper arm | two rows of ten M3 threads, 19 mm apart along the bar and 30 across, on the outer face | one pattern for wire clips, boards and the skin |
| Spare threads | M3, 38 mm apart, wherever a part has a free face with room above it | one printed fixture with two holes fits every part, and carries what went wrong or was changed until new metal arrives: [ADR-008](developments_plans/ADR-008-spare_mounting_points/README.md) |
| Places of the T boards | 52 x 50 mm, three alike. At the base flat, beside the posts on the open side, on one printed tray with the clamp's board. Behind the shoulder joint, on the side away from the work, on a printed frame that also holds the wires at the bore: it leans there, so that its two 48 V plugs beside each other point out to the rear, where a hand gets hold of them, and the joint is turned so that its own sockets look to the front. On the upper arm on a printed bridge over the wires, plugs towards shoulder and elbow. Drawn by [`carriers_fusion.py`](../CAD/carriers/carriers_fusion.py), from the outlines electronics gives | the plugs stand on two opposite edges, so each place leaves a hand's way on both. The tray hangs on the plate's pattern of threads, not on threads of its own, so a board may still change its holes. The carriers are stiff because of the motion sensor on each board: by itself the shoulder's shakes at 330 a second and the elbow's at 590 (`python CAD/carriers/try_carriers.py`; the print's stiffness is assumed). The shoulder's stands on an edge only 5 mm high and would rock there at 100 a second, so two pads on it lean on the joint's back |
| Place of the wrist camera's plug pair at the base | a printed plate on the base plate's rear corner, under the touch probe's holder; two cable ties hold it, and two more places stay empty | the wrist camera's thin wires end there, 0.1 m after they leave the trunk, and a pull at the camera's own cable does not reach them. Two spare threads were there. The plate is open round a bench screw |
| The bench cameras' mounts | printed, and alike where the camera sits: four bosses under its inner holes, 28 mm apart, four M2.5 x 8. The mast's is a bent strip under one M8 x 25, the front one's a post on the bench with four wood screws. **Both cameras hang on their heads,** and software turns their pictures | the outer holes and the edges belong to a frame that is made to be broken off. On its head the USB plug is up and away from what carries the camera. On these mounts a camera shakes by itself at 85 a second or more, the arm at 17 to 24, which adds a tenth at most (`python CAD/carriers/try_carriers.py`, by sums; bench and mast count as stiff there). Nothing brings a camera back to the same place, so it is measured each time |
| The wrist camera's mount | one printed piece on the tool flange's ear, two M3 x 10: a foot, a shelf 12 mm higher, a wall, and on its top the seat for the lens head of 9 mm, which one M2 x 6 holds. The camera's own board hangs under the shelf by four M2 x 6, on the arm's side, with the rest of the flat cable rolled up between the two. Head, cable, board and mount come off as one, with one plug and the two screws ([ADR-014](developments_plans/ADR-014-wrist_camera/README.md)) | it stands out 79 mm from the wrist's axis, no more than its head asks for, and the nozzle can lean 12° towards it. Under the shelf the board is out of the way of whatever comes from the tool's side, far from the heater, and beside the slot its wires come out of. The shelf stands higher than the foot for the forearm's sake: with J5 bent to its limit of 107° the forearm still passes 3 mm behind the board. The picture stands turned by 10° about its own axis, so that the seat prints without support. By sum the head shakes at 95 to 107 a second by itself, the arm at 17 to 24. Not known until a camera is in hand: how deep the head is, and which small plug its board has |
| Places of the cameras on the bench | the mast at the left edge, its middle at (690, 450) from J1's axis, its camera 775 mm high and looking 53° down. The front one at (1000, 110), 200 mm high, looking level under tool and cup | tried by rays at seven kinds of moment ([ADR-013](developments_plans/ADR-013-v2/README.md)). The mast stands 28 mm beyond what the arm sweeps in its jobs |
| The wrist camera's plugs on the arm | each tied round the half without the latch's lever: at the shoulder to a small printed post on the right edge of the bracket's foot, at the elbow to the trunk under it. The plug behind J6 the same way, to its own wires | a plug that hangs on its wires swings with every move. A tie on the half with the lever could press it open |
| The fixed camera's mast | a 30 mm profile, 748 long, in the middle of a third foot of the tools' holders: one M8 x 25 from below into its end, two M8 x 50 through the bench into a steel strip | no part that is not there already, only a third hole in that foot. By sum the camera shakes at 22 to 35 a second, depending on how much of the foot presses on the wood; 1 N moves it by 0.1 to 0.2 mm. Standing with its bare end on the wood it would be 11 a second and 0.9 mm. The foot begins to lift when the camera is pushed with some 200 N |
| Place of the hotend's board | behind the extruder's motor, on a post of the printhead's printed plate: two printed spacers of 4 mm and two M3 x 20 ([ADR-007](developments_plans/ADR-007-hotend_feed/README.md)) | there it is out of the heat and out of the wrist camera's sight. Its motion sensor reads 3.0 % too much at 50 shakes a second, 5 are allowed (`python CAD/carriers/try_carriers.py`; the board's weight and the print's stiffness are assumed) |
| Forearm | one flat solid bar, 60 mm wide and 20 thick, between a round end at the elbow and a fork round J4. No pocket and no walls | the wires out of J4's back need a straight run and hands need to reach its plugs, so nothing stands beside them (owner, 2026-12-24). The forearm board lies over the bar and under those wires, so no more than 20 fits. 80 wide was 70 g heavier for 0.004 mm less give at the tool |
| Holes on the forearm | four M3 threads for the board, at the corners of 34 x 38 mm in the middle of the bar, two beside the elbow, and two on each side of the fork | the board stands on four printed spacers of 8, clear of J3's screws and cut back at J4's plugs. Two printed pieces hold the wires: one on two screws at the elbow, one on the end wall |
| Marks at J1, J2 and J3 | in the moving part a magnet of 5 across, in the standing part a blind hole with a small magnetic sensor in it, on a printed plug with one screw. The magnet passes the sensor at 20° (J1), -81° (J2) and -121° (J3), near the rest pose | as the arm sweeps past, the joint's own angle at that moment shows whether its zero still holds ([ADR-013](developments_plans/ADR-013-v2/README.md)). The hole ends 1 mm before the face the magnet passes, so nothing can fall into the gap. All six holes are cut in clampings the parts have anyway |
| Forearm's end | two pieces: the bar and an end wall with six M3 x 20. A tongue on the wall lies between the fork's two sides; no pins | in one piece a cutter would have to reach 165 mm along the bar to make J4's seat |
| Brackets | each from one block | bolted plates come out heavier, or weak where a thin edge has to carry bending |
| The bracket between J4 and J5 | its leg on J4 narrows from 75 mm to a round end of 60. Both legs stay 12 thick | the load runs from J4's screws towards J5, so the metal beyond them only weighed: 23 g less. Thinner legs would cost twice as much give for each gram as a slimmer forearm. The motors set the rest: J5's Ø70 ring the height, and the legs are too short for a waist |
| The bracket between J5 and J6 | a plain angle: a floor 9 thick and 65 wide, and a head round J6's ring that narrows to it. No side walls | it hardly adds to the give at the tool, so strength and room set it. Side walls weighed 19 g for 0.002 mm. A thicker floor meets J6's ring. A wider one meets the other bracket less than 2° past J5's limit; a narrower one lets J6's own body meet it first |
| Tool flange | the arm's half of a quick mount that all tools share, 82 mm round and 14 high, with a lock ring of 84 mm behind its wall | hot swap, one way for every tool (owner, 2026-12-24). It weighs about 0.1 kg more on the arm than the plain flange with three screws and a plug, and puts a tool 4.3 mm further out. The same eight screws hold it on J6, so a plain flange can go back on |
| Bought tube for the forearm | dropped | friction alone would have set its turn and its length |
| Finish on the metal | none: as machined | any finish moves the fits (owner, 2026-12-23) |
| Accuracy | may be relaxed: this is for learning, not production | owner, 2026-12-22 |
| Judging the machining | here, from the guides JLCPCB and PCBWay publish. Both shops' own price and check are taken once, at the end of v3 | owner, 2026-12-22 and 2026-12-31 |

## The bench

![The bench from above: its top, what stands on it, and how far the arm reaches](pictures/bench.svg)

The printing plate and the powder machine stand there in turn, so they overlap in the picture: powder and a hot hotend never share the bench ([`safety.md`](safety.md)).

**The top is 1500 x 900 mm** (owner, 2026-12-27), with a short side to the front, the arm looking along the long side. `python CAD/bench.py` draws this from the model and says whether everything stands inside the top, and where its eleven holes are.

- **320 mm are left between the arm's reach and the front edge.** There the front camera and the buttons stand, and the person beyond them has the reach before them, not over them.
- **The camera's mast stands at the left edge,** the spool beside it, 28 mm beyond what the arm sweeps in its jobs. A hand-guided arm can reach the mast.
- **One printed bracket on the mast holds the spool, and the end of the hot tool's tube.** There the tube and the tool's two wires are tied down, and the wires' plug sits behind that hold. So the arm pulls at the mast, not at the plug. A printed strap round the profile holds the bracket with four screws: nothing goes into the profile's slots, and both can be put on with the mast standing.
  The tube is 1.15 to 1.18 m long from there to the tool. Its length is tried on the arm before it is cut.
- **The power box hangs upright under the front edge,** its door with the reset button and its lamp towards the person. So the frame leaves a space 400 wide, 500 high and 160 deep free there, 90 mm from the left corner on.
- **The wires from the box to the arm run under the top** and come up through a hole of Ø30, its middle 40 mm behind the base plate's edge and 75 to the left of the arm's middle, both its edges rounded by 3 mm ([`electrics.md`](electrics.md), "The power box"). A clip every 350 mm holds them up.

**Another top** is one line in `arm/bought.toml`, `[bench]`. What stands at the front is measured from the front edge and moves with it; the arm, the holders and the powder machine stay. 1200 x 900 has all the work on it too, but the reach then ends 20 mm before the edge, where the buttons and the person are. 1200 x 700 is too narrow: the powder machine and the hotend's holder stand out by 70 mm.

What the room needs:

- **Round the bench:** the arm reaches 0.3 to 0.4 m past the long sides and 0.4 m past the rear edge, at some height or other. A wall, a shelf or a passage nearer than that is within its reach.
- **Above the bench:** nothing hangs or stands within 350 mm of J1's axis, up to 1 m high. There the arm goes up by itself when it looks for its zeros ([`zeroing.md`](zeroing.md)).
- **In front:** a person stands at the short side and looks at the arm. 1 m to stand and step back is assumed.
- **Together:** 1.6 m wide and 2.9 m long. Where people pass beside it, more.
- **On the floor:** only the UPS, a small tower, beside the power box at the front, with one lead to a wall socket. Nothing else of the arm stands there.

## The tool mount

![The two halves of the mount, and a cut through both](pictures/tool-mount.png)

Placing, holding and power are three separate jobs, as in every changer that was looked at.

- **Three balls place the tool,** Ø8, each between two hard rollers, Ø6. All are set in epoxy in drilled and milled places, so there is no press fit. Tools need not be alike, each only has to come
  back to its own place. Six points touch, so a grain of powder seldom lies under one.
- **The lock ring holds it, by three wedges.** Three shoulder screws in the tool plate reach through the flange and through three keyholes in the ring. J6 turns the flange, the ring stands still, and three ramps in the ring's front, 4° steep, run up on three pads in the back of the flange's wall.
  So the ring goes back and takes the screws' heads with it, until the tool lies on its balls. From there on it bends, by some 0.1 mm, and that is the lock's only spring: 510 to 1,230 N together, by how slippery it is.
- **Friction keeps it shut,** 2.3 times over at the lowest that is assumed. There is no latch. Away from a holder nothing turns the ring but a hand, and if it moved all the same, the switch would take the 48 V away before the first head can come free.
- **"Shut" is a torque, not a place.** J6 is asked for 7.5 N·m, and the lock is shut where it reaches that: at 21° from open as a rule, between 14 and 28 in 98 of 100. Under 12 a head has not gone in; past 29.5 there is no tool, or one height is wrong, and that tool gets another washer. The same tool comes to the same angle within 1.1°.
  0.1 mm in any of the lock's heights moves the place by 2.4° and does no harm. `python CAD/tool_mount.py` tries 100,000 mounts.
- **The pads are POM,** 8 x 8 and 3.2 thick, each in a pocket and under an M2 x 3, whose head lies 0.4 under the pad's face. They are what wears in this lock, by 0.01 to 0.13 mm in 20,000 changes, and they are changed with a key once the ring is off. Their screw stands 0.6 mm out of their middle, so that a slanted pad goes on one way round only. They keep 1.3 mm from both sides of the grooves, where a flat cutter leaves a small ridge.
  The ramps are cut like the flank of a screw thread, and the pads' faces are flanks of the same thread: so they bear with their whole face at every angle.
- **Three small magnets in the ring** stand over the heads of those screws while the lock is open, and hold it there.
- **The ring is 7075 aluminium with a hard coat,** 5 mm thick and 84 wide. It has to give, so it is no steel. In the hardest knock that J6's bearing stands, 42 N·m, it keeps x1.4 to where it would bend for good, and the flange's wall, 5.2 thick, as much (`python CAD/ring.py`, finite elements on the drawn parts). The tool gapes by half a millimetre then and falls back.
- **An M4 washer of 300 HV lies under each shoulder screw.** It passes the pull on to the soft tool plate over a wider ring.
- **One shoulder screw stands 5° off,** so a tool turned by a third does not go on, and 48 V never meets a CAN pad.
- **Two lever ends, across from each other,** and three rests on the flange, two for shutting and one for opening: a hand squeezes a lever end against a rest, and the arm feels nothing. The third rest goes on behind the wall, and there the open ring stops, flat on flat.
  A holder on the bench turns the ring too, as the next section says. For that the open ring's lever ends stand square to the way a tool slides in.
- **A small switch feels the ring's bore,** and takes the 48 V away while the tool still sits firm: it says shut from some 8° on as the ring shuts, and open from 5 to 8° as it opens, long after the ring has let go of its pull and well before the first head comes free, at 1.3°. It does not say that the lock is tight. J6's torque says that.
- **The switch sits under a small bridge,** printed, 2.2 mm thick. Two M2 x 6 reach down through the switch's two holes into the bridge. It lies flat on a shelf in the flange, on one M3 x 10 in a slot, tightened to 0.45 N·m. A tongue of it reaches out over the switch between the bay's two walls, with 0.3 mm of play: so it can only slide.
  A switch's own click may lie 1.2 mm off, so it is set: a 6 mm hex key between the open ring's stop and the lever's neck beside it holds the ring 7.6° from open, the bridge is slid outwards until the meter beeps, and its screw is tightened. That may be off by two degrees either way. Whoever takes the flange off sets it again.
- **The ring turns freely on its hub:** 0.1 to 0.3 mm of air to each side, both to 0.1. Nothing is fitted.
- **The tool's wires leave through a slot** in the tool plate's back. Beside it a lobe has the thread for the tool's earth lug.
- **The tool plate is the same for all tools** and is cut from one side. Two of its lobes have nothing in them: on those and the others it lies in its holder. The mount's balls stand out of its front, 0.15 mm as drawn and up to 0.4 with the
  tolerances, so the holder's floor has a notch where one of them passes: a waiting tool stands on its lobes, never on a ball, which only glue holds from there.
- **No rubber, no motor.** The lock holds without power, and no program error can open it. Magnets alone would give a few dozen newtons.
- **Not by turning the whole tool,** as small open arms do: the contacts scrape, and J6's own torque pulls at the lock.

The shoulder screws are the one kind of special screw on the arm: their shoulder sets how high each head sits, to a quarter of a millimetre, which no ordinary screw does.

### What a tool may ask of the mount

For whoever designs a tool. All by sums (`python CAD/tool_mount.py`), nothing is measured.

**The rule: the twist about J6's axis and twice the tip together stay under 10 N·m.** The tip is the tool's weight times how far in front of the tool face it hangs, and what its work adds. The heaviest tool allowed tips by 3.3 N·m, held level, and leaves 3.4 for a twist. Up to there the tool sits as if it were one piece with the arm, with x1.3 to spare, even after five years shut.

The first of the three balls lifts at, N·m:

| The lock | Tipped alone | Twisted alone | Twisted, with a tool that tips it by 1.5 | Twisted, with the heaviest, 3.3 |
|---|---|---|---|---|
| new, pulling as little as it may | 8.2 | 16.6 | 13.5 | 9.9 |
| after five years shut | 6.6 | 13.4 | 10.4 | 6.7 |
| its pads run dry | 5.2 | 10.6 | 7.6 | 3.9 |

What the arm's last joints turn with, if a tool is stuck somewhere:

| Joint | Does to the mount | As it is set | At most, with a good gear |
|---|---|---|---|
| J6 | twists it | 9 | 11.6 |
| J5 | tips it, by less the nearer to the tool face it is stuck | 8 | 10.3 |
| J4 | twists it where it stands in line with J6, and then J6 gives way first | 10 | 12.9 |

- **J6 gives way before the mount does,** as it is set, with any tool that tips the mount by less than 2.2 N·m, and with its best gear by less than 0.9. With a heavier one a ball lifts first.
- **A lifted ball is no lost tool.** With the heaviest tool, after five years and with all that J6 has, the ball stands 0.03 mm off and the tool is turned by 0.02°. It falls back as the twist goes. Its tip is then measured again.
- **The screws behind it hold more, if the tool has a metal foot.** Four M3 of class 8.8 in the tool plate's inner holes slip at 25 N·m. Its other threads, four M3 and four M6, stand further out and hold no less.
  **A printed foot does not:** plastic creeps under the nuts, and by a rough sum friction holds only some 2 N·m for good. Then it turns until its screws lie against their holes. A tool that works with a twist gets a metal foot.
- **A twist that swings is the one to be careful with,** as from a tool that hammers or chatters. It moves the three screw heads on the lock ring by a third of a thousandth of a millimetre for each N·m, to and fro, and they take the ring along towards open more easily than towards shut. That is how a screw shakes loose.
  It may begin at a swing of 0.9 N·m from the lowest to the highest twist, or only at 9: no sum can tell, and a test on the bench will ([`lock-contacts.md`](lock-contacts.md#the-tests-that-settle-it)).
  - **Driving screws is no worry.** An M4 takes 3 N·m, once for each screw. At the worst a hundred of them cost a tenth of the pull, and the next tool change draws the lock tight again.
  - **A steady twist, as from a drill, is none either.** Only how much it swings counts.
  - **An impact driver or a hammer drill does not go on this mount** before that test. With 6 N·m a blow, half of the pull could be gone after some 200 blows.

### On and off by hand

**A person can put any tool on at the flange and take it off again, with no holder and no key.** The touch probe goes on this way when the arm cannot fetch it, for one after a joint was changed.

Before both, the arm stands on its brakes with its drives off, the flange clear of every holder: between a holder's studs the lever ends cannot be reached.

1. **On:** the ring is open, as it comes out of a change: a lever end lies at the one rest for opening. Hold the tool by its plate or its foot, the probe never by its stylus, and turn it until all three screw heads go into the flange. That is one way only, as one of the three stands 5° off. Press it on until it lies still on its three balls.
2. Keep it there with one hand. With the other squeeze a lever end against the rest beside it that shuts the ring, between thumb and fingers, as hard as it goes. By sum 117 N give what J6 gives at the least, a firm grip. It ends without a click.
3. **The switch under the ring then says "shut".** If it does not, the ring is hardly turned: squeeze once more. Until then the tool gets no power and no job begins. Then pull at the tool: it must not rock.
4. **Off:** hold the tool first, as it comes loose at once. Then squeeze a lever end against its rest for opening. It takes about half as much.

**Put into its holder by hand, a tool has to lie flat in the recess and not rock.** If it rocks, its rim stands on the recess's edge or on a chip.

Nobody has done this on a real mount yet.

## Changing tools

![A tool's holder, and the arm letting the hotend go in it](pictures/tool-holder.png)

- **Each tool waits in a holder of its own,** a plate on two posts. On the bench they stand on a circle round the base, 170 mm high: the arm's motion is the same for all, only J1 differs. There is no common rack. A holder is found again
  after it has been moved, and one more tool is one more holder. All holders are the same three parts.
- **The posts on the bench are bought,** round steel, Ø20 x 146, with an M8 x 16 at each end. Pieces of the mast's square profile would be cheaper and stiffer, but the arm measures itself by touching these posts from all sides, and takes each for a round bar ([`accuracy.md`](accuracy.md)).
  Nobody promises that their ends are square. That does no harm here: the touch probe finds where a holder stands, and a tool forgives 0.8°.
- **J6 opens the lock; there is no motor for it.** The arm slides the tool in from the side, 5.5 mm high, and goes down. The tool plate lies in a round recess, and each lever end of the lock ring stands between two studs.
  J6 turns by some 21° and the ring stands still, so it opens. J6's push may move the wrist 2.4 mm to a side meanwhile, at a holder 1 mm off its place. The flange's rests have 3.4 mm of air to the holder's studs for that. The tool turns along, drops the last millimetre into its recess and stays there as the arm goes up. Taking it is the same backwards.
- **A holder may stand 1 mm off to any side, or 0.7 mm and be turned by 0.8°, and 0.7 mm too high or 0.5 too low.** Three things take that up: the recess is a tight nest only for its lowest millimetre and widens at 45° above it, so it leads tool and arm to its middle on the way down; a lever end has 1.25 mm of air
  to each stud, and the studs are high enough for a holder 1 mm too low; and the flange's holes for the screw heads have a bevelled mouth, so they find a tool that lies up to 1.75 mm off and draw it to the middle.
- **To shut, J6 turns until it reaches 7.5 N·m,** at 10° a second. **To open, it turns with up to 16 N·m until the ring is at its stop,** lets go, and feels the stop once more with 7.5. That second place counts: it tells whether the ring is really open, and in the simulator it comes back within 0.05°. J6's push never reaches the tool's screws from the side. As each tool shuts at an angle of its own, the arm keeps that angle, to come back into the holder with the lever ends between the studs. Then J6 goes back a little, and the ring stands free before the arm moves on.
- **The tool has to slide in its recess.** In the simulator nearly every change goes well up to a friction of 0.4 there; from 0.6 on many stop half way, with the tool still held. Bare, dry aluminium on itself has 1 and more. So the recess's floor and side get slip tape, UHMW polyethylene 0.3 mm thick, and the recess is cut deeper and wider by that. Worn, it is peeled off and stuck on anew. Whether it is enough, a test shows ([`lock-contacts.md`](lock-contacts.md)).
- **An open ring that stops about 1 to 2° short of its end can hold one screw's head** while the other two are free, and the tool then hangs from it. Up to 0.6° short all three are free, from some 2° on all three are held.
- **If the 48 V die as a tool slides in,** the arm sinks until its brakes hold, and in 0.1 s of the way the wrist lands on the holder's plate with up to 860 N, by the simulator, whose joints have no friction. The holder stands that (`python CAD/loads.py`): its posts tip up on one edge and come back. The lock carries none of it. **Only a cut without warning does that:** the 48 V supply itself dying, its fuse, a broken trunk, the main switch. At the button and the grip the arm brakes first and stands on its brakes when the power goes, so nothing falls ([`safety.md`](safety.md#the-emergency-stop-in-two-steps)). A power cut is carried by the UPS.
  - **What it does to the arm,** for some hundredths of a second: the base joint's bearing gets twice the moment it may carry for good. In a knock its static rating counts, by EYOU's manual (tables 3-9 and 3-14): it keeps x2.8, and x2 is asked, so it takes no harm. The shoulder's gear gets half more than its limit for a moment, 182 N·m, which EYOU says no shock may pass, or screws may loosen and parts be damaged. It does not say from where on. By another maker a gear of that size skips teeth from 330 on, x1.2 more than it gets. So the gear should live, without much to spare.
  - **Afterwards** the arm asks for the shoulder's zero by itself, as gravity has to bear it out before it is switched on. 
  - **Nothing stays caught.** Tried in the simulator with the power cut at 260 moments of the slide, with all three tools: the arm came out each time. Cut as the arm comes down on the waiting hot tool, at a holder 0.7 mm off, it may leave the tool leaning by 1 to 2°. It takes it the next time all the same.
- **Without power a tool comes off with a key:** the plate's two screws and the foot's two on the bench can be reached from above with the arm still there. Foot and posts go away backwards, the plate down and out, and a hand can then turn the ring.
- **J6 has two torques for this:** 7.5 N·m to shut, less than its everyday limit of 9, and up to 16 to open, only while it turns the ring at a holder. The lock opens with 2.5 to 9.6 N·m, by how hard it was shut and how slippery it is, and J6 has x1.4 of that even if its gear loses 40 %. J4 stands nearly in line with J6 at the touch probe's holder and holds against all of its push there. It has x1.5, as a gear that is pushed back holds what its motor gives before the losses, 14.3 N·m, or more. Only from a friction of 0.2 on would it need a hand at the lever ends.
  Always 16 would not do: a tool that is stuck somewhere could then be twisted off its balls (`python CAD/tool_mount.py`).
- **A tool that is brushed as it waits stays where the arm can take it.** It lies in its recess by its own weight, without a spring, and has some 0.7 mm of air there. What it can do besides is turn, as only friction holds it that way. A wider nest would let it creep by twice the added air, so only its mouth is wide.
  - **The touch probe and the gripper** stand a push of 3 N from every side, about the weight of 300 g. The hot tool, with its tube on it, stands 3 N from its sides, 2.5 towards the back and 1.5 towards the arm. From 2 N towards the arm on, it tips out of its holder.
  - **The hot tool's tube turns it,** with up to some 50 N·mm by how it happens to be curled. So its printed wedge has a springy finger, whose nose lies lightly against the side of the holder's mouth. It gives by 1 mm for 3.3 N: stiff enough to hold the tool within a degree or so of its place, and soft enough that J6 can still turn the tool those 2° it needs as the lock opens.
    Pushed in by 3 mm, its plastic is stretched by 0.7 %, along its layers and for a moment. If it breaks one day, the arm finds the tool turned, and goes up without it.
- **A holder's place is measured once, with the touch probe,** when it is put up and again when it has been moved. An arm that has been measured finds it to about 0.3 mm ([`accuracy.md`](accuracy.md)), a third of what the holder forgives.
- **The touch probe waits on the base plate,** at its rear corner on the open side, low, so that the arm always has it to find the other holders. The same plate stands there on two shorter posts, without a foot, open away from the arm.
  In the simulator the arm takes it from its resting pose in 25 s. Of the working poses it costs 0.1 % in front, 5.0 % at the sides and 6.8 % behind the arm.
- **Nobody has to teach the arm where the probe is, but about one new arm in six needs a hand.** As the probe is taken, its holder forgives some 1.75 mm to any side. An arm that is not measured yet comes 1.1 mm beside it as a rule and 2.5 in the worst of twenty: most of that is the air round the M8 in their Ø9 holes, under the base and under this holder. In the simulator 20 of 24 took the probe, every one that came no more than 1.78 mm beside it
  ([by which sum](developments_plans/ADR-018-v3/tight-sizes/README.md#what-the-posts-need)). The others feel something in their way a millimetre or two over its place, and go back to the resting pose without it. For these somebody puts the probe on by hand, once: after that the arm has measured itself, and the air no longer counts. A measured arm comes 0.3 mm beside it, 0.5 at worst ([tried](developments_plans/ADR-018-v3/measuring/README.md#5-built-and-tried)). The first taking presses on the holder with some 90 N, and with up to 300 where the arm comes 2 mm beside it.
  Then the probe touches its own holder, from the top and from every side, and from there on the arm knows that place as well as the others.
- **Behind the base there is room for a box** for the computer and the control board: 160 mm along the arm, 200 across and 80 high, from 160 mm behind J1's axis on. Together with the probe's holder it costs the same in front and at the sides, and 10.7 % behind.
  80 mm longer costs hardly more, 40 mm higher twice as much. Its plugs belong on the side towards the arm or on the side away from the probe, which slides past the other.
- **The studs are one piece with the plate,** so nothing in the lock's way can work loose. The plate's shape is all cut from above; a second clamping only takes off what the vice held.
- **What is checked:** `python sim/apps/tool_change.py` drives every change, with the wrist camera on, and looks for anything that touches. The forces of a change are in `python sim/change_check.py`. `python CAD/loads.py` has the holder's strength, `python CAD/tool_mount.py` what J6 has to turn.

## The gripper

![The gripper closed on a cup's handle, open, and from below](pictures/gripper.png)

Two printed jaws slide apart on two short rails side by side, driven by a motor through a printed gear between their racks. Drawn by [`gripper_fusion.py`](../CAD/gripper/gripper_fusion.py); `python CAD/gripper/try_gripper.py` checks it.

| | |
|---|---|
| Opening | 0 to 86 mm, both jaws alike |
| Force on each side, closing | 40 N as long as wanted, 50 N for seconds; 6 to 26 N from the springs alone |
| Force outwards | 25 to 30 N, as the springs pull against it |
| Part | up to 2 kg, with the arm stretched out: there J2 is at its rated torque, with nothing to spare |
| Size | 136 mm long, 94 along the jaws, 91 across its two boards; 0.64 kg with both, without the tool plate |

- **It is small so that it gets to more places.** Of 1976 places and directions counted in the simulator it can hold a 30 mm part in 958. One long rail with both jaws on it, 184 mm wide, got to 615.
- **The motor is a joint of a small robot** (Damiao DM-J4310-2EC, [drawing and manual](https://github.com/dmBots/DM-J4310-2EC)). DM_Gripper, OpenArm and i2rt's grippers use the same size. It runs on 24 V;
  the small bus servos looked at need 12 V and a converter for their data line.
- **It makes these 24 V itself from the 48 V at the mount** ([ADR-013](developments_plans/ADR-013-v2/README.md)). A bought converter for 30 W, a block of 25 x 25 x 10 mm and 17 g, sits on a board of 58 x 26 mm on a second tongue of the printed body, across from the first board. Two M3 x 10 hold it. With the jaws' speed limited the motor takes about 11 W, and the converter then warms by some 22°, both by sum, so it needs no heatsink. Two wires bring the 48 V over the motor's plug, two take the 24 V back to it, and both pairs are tied to the body.
- **A board of its own,** 48 x 26 mm, sits beside the motor on a tongue of the printed body, for a motion sensor and the jaws ([`gripper-board`](../Hardware/boards/gripper-board/README.md)).
- **It feels how hard it grips** through the motor's current. Friction in gear and rail blurs that by a few newtons, so it is an estimate, and it feels no light touch.
- **A gear and racks, not cranks:** the same force at every opening, and no bearings or pivots. The teeth are large (module 2), as printed ones have to be.
- **Finger, plate and rack are one printed piece,** alike for both jaws, printed lying on the outer face of the lug that its spring pushes on, with support from the bed under rack and finger: so finger and plate bend along the layers. The teeth bend across them, which sets the 50 N: 3.6 MPa there, of 5 allowed. The owner takes 50 N as enough; a stronger tool, or one for a special job, can come later (2026-12-28).
- **The motor is held to 2.5 A, because of those teeth:** that is the 50 N on each jaw, 4.2 MPa in the teeth if no spring helps. At 3.0 A they reach the 5 MPa allowed, which is about a third of what breaks such a print. The motor trips at 3.9 A, where they see 6.5. As it is delivered it would press with some 280 N, 23 MPa in the teeth. So no gripper job runs before both limits are written into the motor ([`arm/buses.toml`](../arm/buses.toml), `[gripper_motor]`).
- **A rail and a long carriage (MGN9H) for each jaw,** side by side: that halves the width.
- **Two springs close the jaws** when the power goes, or the lock ring opens. On the powder cup's handle they press with 11.5 N, 1.8 more or less by their maker's tolerance; 8.5 are needed to hold it full. In the simulator they alone carry it through the whole pouring job.
- **They push, each on a rod:** one outside each jaw, between a lug on the jaw and a post on the body. A spring that is pressed has no hooks, where one that is pulled breaks first, and one that breaks stays on its rod and still pushes. [Gutekunst's VD-155](https://www.federnshop.com/en/products/compression_springs/vd-155.html), stainless, 11 mm wide and 81.5 long, is 69 mm long with the jaws closed and 26 with them open, and may be pressed to 25. The rod is a round aluminium post Ø8 x 80 with a thread in its end: one M3 x 10 through the post holds it, and the lug slides along it.
- **A jaw goes on from the front,** its carriage pushed to the far end of its rail first, as its rack lies partly under that carriage. With the jaws 90 to 98 mm apart nothing is in the way.
- **The wires are tied to the body** before they reach a plug: beside each board a hold on its tongue, with a hole for one cable tie. The motor's CAN pair and the cable of the gripper's board share the one, the supply board's two pairs the other. At that board's solder joints the two ties on the board itself hold them, at the mount the one on the pad board.
- **The fingers are flat, with a strip of rubber.** For an odd part another pair of jaws is printed; five screws hold each.
- **It stands on the tool plate by its back,** with four M3 x 6 whose heads lie in the plate, under the pad board.
- **Printed parts need no exact place here:** the rails guide the jaws, the springs take up the play between the teeth, and the tips are found again after a change of jaws.

What is assumed: the strength of the prints and of the threaded inserts, and the rubber's friction (0.6).

## The touch probe

![The touch probe on its tool plate, as it hangs on the arm, and three probes on feet of the same family](pictures/touch-probe.png)

A bought probe, in a small foot on the tool plate. It finds the tool holders and the work, and levels the print bed.

**Which product it is stays open, and may change later.** The foot is a family: one shape, whose sizes follow from the probe's own ([`probes.toml`](../CAD/probe/probes.toml), one table a probe). Another probe takes a new table, a new foot and four screws, and nothing else on the arm changes. `python CAD/probe/try_probes.py` runs the arm with every probe in it, and `python CAD/probe/try_probes.py write <name>` writes its foot for the shop, or for the printer while a probe is only tried. Three are in it: Amastone's, which is drawn on the arm as the example, and two cheap ones, MT25-2-PLus and MT27-1mini. With the printed skin on, each of the three is fetched and put back, levels the hot plate, and reaches every place on the base plate by which the arm sets its zeros fine.

**Any probe fits that has all of this:**

- **a contact that is closed at rest,** without a supply or a light. Then a broken wire looks like a touch, and the arm stops. One that is open at rest would never feel anything, and the arm would push on;
- **two bare wires, neither joined to its body:** the body sits in the arm's metal ([why](../Hardware/boards/pad-board/README.md));
- **it feels sideways all round, and downwards;**
- **it gives way downwards by 3 mm or more:** after a touch at 10 mm/s the arm runs on by 1.3;
- **something to hold it by:** a round shank up to 12 thick, pressed by two screws from the side; a threaded neck behind a thicker body, with one nut that the foot's legs keep from turning; or a body threaded all along, with two such nuts. A nut may be 33 over its flats;
- **from the foot's back to the tip 91 mm at the most,** or 83 where the cable leaves backwards. Then the tip waits 9 over the bench. The thickest body tried is 80.

**The foot is screwed on from the front,** four M3 x 20 into the tool plate, so the probe is changed with the plate on the arm. A small plug, tied to the foot, joins its cable to the pad board's two wires: no soldering iron. Every foot keeps the tip on J6's axis.

Accuracy does not decide: each one looked at repeats to 0.015 mm or better, and the arm finds a holder to 0.3.

| | Closed at rest, two wires, no supply | Gives way downwards | Sizes | Price, December 2026 |
|---|---|---|---|---|
| **Amastone's passive probe,** drawn as the example | yes | not found | shank Ø7 x 20, body Ø40 x 38.5, stylus 31 with a ball of Ø4: all from the table on [a dealer's page](https://stonecash.net/store/index.php?route=product/product&product_id=4449) | 299 euros before tax, from a search result of [its maker's page](https://amastone.fr/boutique/palpeur-pour-machines-cnc-amastone) |
| [Tormach's passive probe](https://tormach.com/passive-probe-probe-only-50355.html), maker's page | yes | 5 mm | shank Ø10; the body's are not published | 649 dollars |
| [3D-finder](https://www.upload.sorotec.de/doku/manuals/3D-finder_Manual_R07_ENG.pdf), maker's manual | closed at rest, but four wires and 12 to 24 V | 5 mm | full drawing, shank Ø8 | not found |
| [Renishaw's LP2](https://www.rgbautomatyka.pl/pl/p/file/eb7c1b7bb90af1de4cb9dfb9bb0eadd3/SONDA+LP2+M28883+RENISHAW+DATASHEET.pdf), maker's sheet | yes, by a socket with two wires | 6.5 mm | full drawing; a thread, no shank | [2,555 euros](https://store.renishaw.com/en-AT/product/A-2063-6098) without a stylus |
| [HLTNC's](https://www.hlt-cnc.com/cnc-part/cnc-3d-touch-probe.html), a cheap one for hobby mills, maker's page | **no:** open at rest, 5 to 24 V | 2 mm | | not looked up |

**To ask Amastone, if it is to be theirs:** how far it gives way downwards, and how long the shank is. The dealer's page contradicts itself: 20 mm in its table, 32 in its text, and with 32 it would have to be cut off. It also calls the contact an "electronic switch" and in the same breath passive, without a supply.

Two cheap ones are sold closed at rest with two wires, 牧野精控's MT25-2-PLus and MT27-1mini ([what is known of them](developments_plans/ADR-013-v2/research/mechanical-room-and-heat.md), "Any touch probe on one tool plate"). No page says whether the wires are kept from the body: a meter tells.

- **The foot is one outline along its whole width:** a base 14 thick with a screw at each corner, and on it a core as high as the probe needs. Milled of aluminium it weighs 31 to 72 g with the three probes, printed 12 to 27. Printed it lies on its side, without support. Plastic gives way under a nut or a screw in time, so a printed one is for trying, a milled one for the probe that stays. After any change of foot or probe the tip is measured again.
- **It hangs on four threads of its own in the tool plate's front,** 43 x 22 apart. The gripper's motor goes on the same plate from its back, so every tool plate stays the same.
- **The tip stands 97.5 mm before the tool face,** and 10.5 mm over the bench while the probe waits in its holder. In the simulator the arm takes it and puts it back, levels the bed and finds the block of shells with it, and nothing else touches. Against a tip at 75 mm it costs no reach at the
  bench, 4 mm at a holder's height and 8 at 170 mm over the bench.
- **Assumed:** its weight, 0.2 kg, and where on its round the cable leaves it. **It pushes** with 1 N sideways and 5 N downwards by the maker; the dealer has the two the other way round.

## How a joint is held, and how a part sits on its output

The same two features repeat everywhere.

- **Held:** the joint's ground ring sits in a pocket that centres it, against a wall, and screws go through the wall into the ring.
- **On the output:** the part lies flat on the output's face, with its screw heads sunk where a cable has to pass over them.
- **Centring on the output:** EYOU marks one ground diameter "locate here". It starts 3.5 mm (PHU14), 3.4 mm (PHU17) and 4.4 mm (PHU20) **behind** the face; in
  front of it is a cap 0.5 mm smaller. A short rim centres nothing. The shoulder bracket has a rim that reaches it.
- **Nothing else has a rim: not the two bars, not the wrist.** A plain pin through the part's hole and the joint's bore centres each while its screws are tightened. Both holes are the same size, so any straight pin does: two pin gauges are bought, 50 long, Ø12.97 for the upper arm and Ø10.77 for all the rest. A part then sits 0.13 mm aside at the most, a fixed error, which the measuring finds. Tape round the pin's last 4 mm stops it and is what one pulls it out by. **When wrist bracket 1 comes back onto a new J4, the pin goes in from behind,** through J4's bore, 38 mm deep from its front face: J6 leaves 47 mm in front of the bracket's hole at the best, with J5 at 30°. The wires are out of J4 then, and nothing else stands behind it. A strip of tape on the pin's rear end hangs out of the bore, to pull it back by.
  Friction holds it. After such a part has been off, zero and calibration are done again. A rim would save no clamping, as its seat is milled anyway. It would add
  one more close fit to each part, which cannot be put right at home, and a thicker plate.
- **Every face a joint sits on is milled,** never left as the plate came.
- **The output holes are not plain threads:** clearance for 9 mm (PHU14), 9.5 mm (PHU17) or 11.5 mm (PHU20), then the M3 thread. A screw too long stops in the
  hole before it clamps anything, and still feels tight.
- **The holes are read from EYOU's 3D model,** never typed in.

**What EYOU's manual asks** (v1.27, §3.3): class 12.9 screws, thread glue, M3 at 2 N·m, crosswise in three rounds. A clean, flat, burr-free
seat. A rim over at least 3/5 of the register's length, flat and round to 0.01 mm on PHU joints. It says the rim also passes the bending load to the bearing, so
the parts without a rim go against its advice, knowingly. What stands in for it:

- the clamped face alone passes each bearing's limit on, several times over (`python CAD/loads.py`);
- the seats are milled, and the drawings ask them flat to 0.03 mm. The 0.01 of the manual takes grinding ([`accuracy.md`](accuracy.md)).

If that turns out not to be enough: the seats ground, then a rim on the part concerned.

## Hard stops and zero pins

- **J1, J2 and J3 have hard stops** just outside their software limits: a thick polyurethane ring that a flat face runs into. At J1 it is Ø30 x 7.5, in 95 Shore A, on an M8 x 25 screwed into the top plate from below; at J2 there are two of the same, screwed in from the bracket's back; at J3 it is a disc of Ø70 x 20 on an M8 x 40
  whose head is pulled tight in a recess on the upper arm's outer face.
- **The shoulder's two stop keys are one piece with the upper arm:** no pins and no screws of their own.
- **They are sized for a runaway,** with the motor still pushing. That only holds with the speed and torque limits of `arm/arm.toml` set in the drives.
  A drive limits its motor, before the gear, and what the gear loses is not known. So the stops are counted with a gear that loses only 10 %.
  The controller has to read the limits back before it lets a joint move.
- **The shoulder has a pair of stops,** on opposite sides of its axis and met at the same moment, so that its bearing gets only what the two differ by ([ADR-005](developments_plans/ADR-005-shoulder_stop/README.md)). A runaway loads the gear to 86 % of what it takes (`python sim/dynamics.py stops`), and its own bearing to about half.
  It costs travel: 20° past upright is as far back as the shoulder goes. And its drive needs a second, lower torque limit: 33 N·m down, and both ways past upright. With the 66 N·m for lifting still on back there, a runaway would wind the gear to 150 %.
- **The shoulder's two rings are matched before they are glued,** and checked again whenever the upper arm has been off: the two have to be met within 0.5 mm of each other. The two screws are drawn to 8 N·m, not 12 like every other M8, as a hit bends them the most.
- **The base's stop holds a runaway** with its bearing at 86 % and its gear at 44 % of what they take. For that its drive is held to 55°/s and 22 N·m; its jobs need 51°/s and 16 N·m.
  Its lug under the shoulder bracket has the magnet's hole of the base's mark in its end, Ø5.2 and 3.2 deep, with 0.9 mm of metal on both sides. Two sums stand for it. Where the lug bends, at its root and above the hole: 84 of 275 MPa, the ring's push of 2.3 kN taken at the middle of what the ring covers. Beside the hole: 195 of 275 MPa, as if the whole push went through the two thin walls, with the 0.8 mm a side that the shop drawing asks for at the least. That one is a bound, not a load: most of the push goes up into the foot above the hole.
- **The elbow's disc is large to spare its gear,** which is the part a runaway would break first: 85 % of what it takes, and 91 % if the gear lost nothing. A ring of Ø30 like the others did not hold.
  Rubber on a screw gets stiffer the further it is squeezed, so only more of it helps, and the disc needs room between the arm and the folded forearm: the elbow's limit is 150.5° for it instead of 155°.
  That costs about 1 % of the working poses, all within 300 mm of the base. The leaning print nearest the base needs 149.8°.
- **What was looked at instead:** two rubber buffers on a block of their own come to about 74 % with nothing lost in the gear, for a milled part and two more kinds of small parts, and another 2° of travel.
- **Not covered: a power cut just before a stop.** The joint falls until its brake bites, 0.15 s later. Without any friction the elbow's gear would be wound to 155 % of what it takes; how fast the joints really fall is measured on the bench.
- **How stiff the rubber is, is assumed.** One ring and one disc squeezed in a vice on a scale settle it.
- **J1's and J2's stop screws go into the bare parts.** Once the joint is in, no key reaches J1's.
- **J4 and J6 have no stop.** They are held to ±170° in software. More than ±180° is not safe: after a power cut the output encoder only knows the angle within one turn.
- **What a stop does to a joint's screws** is judged by the whole joint moving in its seat, which would cost its zero, not by the first screw beginning to slip (`python CAD/loads.py`). Every ring and output at a stop has to keep x1.3, also with the screws' pull uneven by a quarter, and x1.1 with one screw missing; the least is the shoulder's ring, x1.56, x1.42 and x1.37. **This rests on a friction of 0.15, so on clean, dry faces:** no oil, no grease and no thread glue between a joint and its seat. The margin falls with the friction: at 0.142 the shoulder is down to x1.3 with one screw missing, at 0.125 with all twelve.
- **J5 has no rubber.** Its limit is ±107° (owner, 2026-12-24): the wrist's skin has 2 mm of air to the metal there, 0.3 mm at 110°, and passes the heads of three cable ties at 1.1 mm. Its two brackets meet at 111°, metal on metal.
  Its speed limit is set so low that a runaway into that stays within what its gear and its bearing take (`python CAD/travel.py`); the skin is hit first. A runaway into the brackets leaves J5's eight output screws x1.53, with an uneven pull x1.39, and with one missing x1.24.
  Printing with a leaning nozzle needs 105°. The powder jobs need 104° with the pan 503 mm from J1; about 3° more for every 10 mm it stands nearer.
- **Zero:** a pin that slides through both sides of a joint, Ø4 x 60 at all six. It is a tool and comes out again. For J4's, J5 is first turned 30° aside: anything from 18 to 37° keeps the pin clear of J6 and of the wires behind it.
  With the skin on, all but J1's go in as they are, through holes in it; at J1 the base's back cover comes off first, two pieces (`python CAD/fit.py` tries it;
  how the zeros are taken: [`zeroing.md`](zeroing.md)).
  In the part that holds the joint its hole is round. In the part on the output it is a slot, 4 wide and 5 long, that points at the axis: the pin that centres that part leaves it
  up to 0.13 mm aside, and two round holes that far off each other would refuse the pin.

## Rules for machining

- **3-axis. A part held in a vice takes two clampings,** as what the vice held comes off from the other side. One is enough only for a flat plate as thick as the plate on sale, screwed down through its own holes while its outline is cut.
  A third needs a written reason, and is a sign to split the part or change it. `python CAD/machining.py` counts them, and prints the reasons.
- **One clamping:** base plate, base top, lock ring, tool plate and the holders' foot. The ring is cut from the front, out of 6 mm plate, and its back stays as the plate is supplied.
- **Two:** upper arm, tool flange, forearm end wall, the holders' plate and the touch probe's foot. On the first two the second also mills the seat on the joint's output, on the flange the room for the lock ring and the pads' pockets too.
- **Three:** shoulder bracket, wrist bracket 1, forearm. The forearm's second cuts its seat on the elbow joint, the third only drills and taps six holes in its end.
  **Wrist bracket 2 takes four:** below for J5's seat, above for the screws' heads on its floor, behind for J6's pocket, and the front only for two of J6's eight screw holes, which lie 99 mm down from behind.
  Six screws would have saved that side; all eight are kept, as EYOU lists them. How each part is cut, and why: [`making.md`](making.md).
- **The vice gets 3 mm or more of block below the part. A seat is cut last,** with the part lying on a face milled together with the faces the seat has to be true to.
- **Depth is not free.** A cutter standing twice as far out of its holder bends eight times as much. No seat and no small hole at the end of a long tool.
- **Four end mills do nearly all of it:** Ø20, 10, 6, 4. Inside corners are drawn for them. The six zero slots are as wide as the Ø4, or take a Ø3: the deepest, in the shoulder bracket's foot, is 9.2 mm, and a Ø3 reaches 12.
- **Plate keeps its supplied face** where nothing locates on it. That saves turning the part over just to skim it.
- **Clampings, holes and tools cost the time, not chips.** Lightening holes save next to nothing.
- **Weight is worth fighting from J5 outwards, and nowhere else.**
- **How much heavier the arm may get, with 2 kg in hand:** the elbow's drive comes first. It needs 26.7 of its 27 N·m when all joints move at full speed at once (`python sim/dynamics.py loads`), so forearm and wrist together may gain 0.1 kg, or 0.06 kg if it all sits at the wrist. The upper arm may gain 2 kg. The ring screws at the stops would take 1.2 kg more, spread as the skin is.
- **No pointed corners** where a hand can meet them (owner, 2026-12-23). In the model where the cutter does it for free, by a note on the drawing elsewhere.
- **JLC's cutter reach:** Ø3 12 mm, Ø4 15, Ø6 25, Ø8 35, Ø10 45, Ø12 55, Ø16 75, Ø20 95.

## Notes for the shop drawings

How tight each place has to be is in [`accuracy.md`](accuracy.md).

- 6061-T651. Faces that stay as supplied are named. The upper arm is dimensioned from its outer face, the forearm from its inner one: that is the face cut first, on which the part then lies.
- Every face a joint sits on: milled, flat to 0.03 mm.
- Every edge broken 0.2 to 0.5 mm. Every corner where three faces meet blunted to R1 by hand.
- A 0.3 mm lead-in at the mouth of each joint pocket; the 0.5 mm one of the shoulder bracket's rim is drawn. The corner at its floor: R0.3 at most, as the joints' ground rings start 0.4 to 0.5 mm behind their front face.
- The hole in the middle of the upper arm, the forearm, both wrist brackets and the tool flange: +0.1 / 0. Both its mouths are bevelled as drawn and then rounded by hand with emery cloth, until a finger feels no edge: the wires pass there.
- No burr where a hole comes out on a seat. On five of the six seats every hole does.
- Each zero pin's slot: 4.00 to 4.10 wide, 5 long, its long side pointing at the joint's axis.
- Which pin holes are pressed and which slide: the table in `accuracy.md`.
- The base's four posts: one length, as a set, within 0.05 mm. Their two flats are milled before the end is faced for the last time.
- Base top plate: the floors of its four grooves within 0.05 mm of each other, cut in one clamping with J1's seat. The posts stand on them.
- Tool holders' and touch probe's posts: the two flats are for a spanner only, ±0.2.
- Base plate: M3 threads 7 mm deep and no deeper. Shoulder bracket's right edge: a cutting tap, only 1 mm of metal is left at five of the threads. The spare thread in the ear on its upright is cut from the front, through the wider hole: from behind there is no room for the tap's holder.
- The bridge of the lock's switch is printed: flat on the bed as it lies, in whole layers of 0.2.
- Wrist bracket 1: stock for the vice is left under J4's face and faced off last. Never gripped across J5's pocket.
- Upper arm: 16 screw holes are sunk 25 mm deep from the outer face, Ø6.5, flat at the bottom. That is all an ordinary Ø6 cutter reaches.
- The marks' three sensor holes, Ø6.5: what counts is the 1.0 mm of metal left before the face that the magnet passes, +0.2/-0.1, measured from that face and not from the hole's depth. A drill stops with its point 0.2 before the floor; the last 2 mm are cut flat. At the upper arm the hole is 31 deep, so that takes a long Ø6 cutter or a drill with a flat end.
- The marks' magnet holes, Ø5.2: flat, +0.1/0, no thread. At the shoulder bracket's stop the hole stands in the middle, with at least 0.8 of metal on both sides, 0.9 as drawn; only the burr is taken off.
- Slopes may be left in steps.
- Tool flange, lock ring, tool plate: the heights and places in the table of `accuracy.md`. The ring's back stays as the plate is supplied, flat to 0.1 mm, lying free.
- Lock ring: 7075-T651, hard coated on every side, 30 to 50 µm, as the last step. Every size counts with the coat on. All edges are broken 0.3 mm before it, as a coat chips on a sharp one. Its three ramps are flanks of a screw thread of 14.94 mm lead, its hand as the 3D file shows, cut by turning the part or by three axes at once, and not three tilted planes: a pad has to bear with its whole face.
- Lock pads: POM, natural or black. Their face is a flank of the same thread. Printed ones do not do.
- Tool flange, the rims of the three roller pockets: only the burr is taken off, 0.2 mm at most. A roller leans on the pocket's wall 0.5 mm under that rim, and with the usual 0.5 broken off it would lean on the slope.
- Tool flange, the pads' pockets: their floors in one plane, cut in one go with the wall's back, their corners with a cutter of 4 mm. The hub is cut with the rest, and nothing is fitted.
- Tool plate, the four M6 for a bought tool: two of them begin at the floor of a ball's pocket and are 5.2 mm long. All four screws are pulled to 5 N·m at most, about 4.2 kN each; a thread that short tears out at 7.8 kN, by sum.
- Tool plate, the three M4: no countersink, only the burr taken off. The shoulder screw stands on what is left there, 0.5 mm wide once the thread is cut.
- Touch probe's foot: made only once the probe is chosen, as its sizes follow from it. For a probe with a shank, the bore free of burrs after the two threads from the side are cut, which break into it.
- Tool holder: the recess's floor flat to 0.1 mm, no burr on its edge or on the studs.
- Every face that touches a joint, the seat round its ring as well as the face that sits on its output, stays bare metal as machined, with no coating, and is delivered free of oil: at a hard stop friction alone holds the joint there. The metal under each earth lug and on the contact block's two seats in the tool flange stays bare too: those two earth the flange. The wire slots' edges broken by hand.
- Tool flange, the camera wires' slot: two bevels in its floor are drawn and made by hand, 1 mm where it opens into the middle, 0.5 mm round the screw's recess it runs over. No bevel cutter reaches them well. The wires lie on them.

## The cable's way

Wires run through the bores, straight, held just outside on both sides. A cable on the axis only twists when the joint turns. Out of J5's bore
the wires lie flat on the bracket, run backwards under J6 and come up behind it, where its plugs are. J6's own length then sets the wrist's length. Sizes, fuses and routes: [`electrics.md`](electrics.md) and [`arm/wiring.toml`](../arm/wiring.toml).

**What holds the wires beside a joint has to grip every single one** (printed parts, `CAD/carriers`). A wire that can turn in its hold turns on into the next bend and breaks there. So the wires lie bare in a round groove, and two cable ties pull
them into it. **At the shoulder bracket there is no hold right at the bore:** under the shoulder joint no hand reaches one, and a wire is to be changed there without taking the arm apart. The wires leave the bore on a slope, over a printed guide with a radius of 17, and are tied as they turn to the rear, beside the joint. So they twist on through two bends, and the thickest lasts about 7,400 full swings, stop to stop, where a hold at the bore would give it 7,900 (`python arm/wiring.py`, by sum). Two ties, each pulled with 30 to 50 N, hold the thin, slippery Teflon wires two to three times as firmly as the turning asks, by sum. On wrist bracket 1 there is no depth for a round bundle, as J5 turns past it.
There the wires lie side by side on a tongue that is narrower than their row, so the ties press them against each other. By sum three ties hold the thin wires 3.6 times as firmly as the turning asks, and still 1.8 times with half of their pull gone. They are pulled at once more after the first weeks all the same. A wedge in the bracket's hole was drawn first: plastic pressed that hard gives way within months by an amount nobody can say, and its grip lived on some 0.01 mm of stored stretch. A tie has about 0.25 mm, can be seen, and is replaced with the wrist closed.

**Every hold can be cut and tied again with the arm together,** by measure: the one below J1 from the open side with the base's cover off, it comes out with the wires on it; the shoulder's from the side, over the bracket's edge; the one behind J4 from the elbow's side, on an arm that is screwed to the end wall and leaves with the wrist.

On the base plate two smaller clamps, two ties each, take the pull of the bench's cables: one the arm's thick wires, which take the same way past the control board's place with our boards and without, the other the thin cables that plug in there.

**A plug without a latch has its wire held within 30 mm** (`python CAD/room.py` measures it along the wire). That is every joint's power plug and the gripper motor's. Most take one cable tie more: to the bundle beside them where it does not turn yet (J3, J5), to the first plug's wire (J5's second one), to the clamp in the base plate (J1). For J6 the cradle behind it has a finger, which reaches over the wires that turn.

A strap over wires that lie flat, without ties, only guides them. It would press on the thickest and leave the others loose.
J6's front hold is the contact block's own cable tie, for the wrist camera's wires too. It has to stay if the flange's middle is ever changed: without it they would last about 300 full swings instead of 14,000, by sum.

The tight place is the way out of the base joint's bore: a right angle under the shoulder joint, with hardly more room than the wires need.

## The skin

It is drawn again from the owner's reference picture, one section at a time: [`CAD/skin/skin_fusion.py`](../CAD/skin/skin_fusion.py). All sections are drawn as they are made, 22 pieces, about 1.1 kg together. The simulator shows it and weighs it, as solid as it is drawn, but lets nothing touch it, unless asked (`skin` in `sim/model.py`). Where two sections meet, the metal shows with its black screws, and at least 1.5 mm of air is left to turn in. Dark pieces are only there to hold white ones (owner, 2026-12-24). How it is held, split, printed and cooled, with the threads it needs in the metal: [`skin.md`](skin.md). The covers taken out on 2026-12-24 are in git.

**Whether it still fits the arm** says `python CAD/skin/try_skin.py`: every piece against everything drawn, as it sits and with each joint turned through its travel. It also looks for walls thinner than the printer can lay, 0.5 mm, and for large ones under 1 mm; a hole that nobody meant shows up that way, as the wall round it runs out to nothing. It names each place by its coordinates, and fails as long as there is one. Poses with several joints turned are the simulator's; of the jobs, `check.py` runs only the finding of the shells with the skin counted.

What holds:

- It carries no load, and has screws and holes of its own (owner, 2026-12-23). In strength sums it is dead weight only (owner, 2026-12-24).
- At least 1.5 mm of air to what turns past it, and to our own boards.
- Printed in ABS, lying on a large face where it has one, without support where the shape allows it. Piece by piece: [`skin.md`](skin.md).
- Air slots 3 mm wide, low and high: warm air passes, a finger does not.
- The look is the owner's to take up again: [`looks.md`](looks.md).

## What the checks rest on

Several faults were missed because a check passed by what it was meant to look at, or stopped before the thing it waited for had happened. Three things guard against that:

- **A check says what it is meant to look at and ticks it off,** read from the arm's data and never from its own list: [`CAD/looked.py`](../CAD/looked.py). What is left fails by name. An exception is named, with its reason.
- **What runs until something happens fails when it has not:** `until` in the same file. The powder is counted when every kernel lies still, and the arm's heat is given when it has settled.
- **Each guard has seen its mistake.** `python CAD/trials/plant.py` plants one mistake after another in a copy, by the list [`CAD/trials/mistakes.toml`](../CAD/trials/mistakes.toml), and says which one its check does not notice. Run it when a check was changed. A new check brings its mistakes along.

What they found at once: our own boards were never turned with the joints (nothing is in their way); no check compared a joint's screws with the depth of its threads (all have 4.5 mm or more); and the strength sums had the number of screws typed in by hand.
