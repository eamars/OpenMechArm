"""What carries our own boards and the cameras, all printed: for the boards a carrier behind the shoulder joint, one on the upper arm, two kinds of spacer
and the plate of the hotend tool, with what else that tool is held by; for the cameras the wrist's bracket, the head on the mast, the front one's post, and a post for a plug on the wrist camera's way.

Drawn without Fusion: python CAD/trials/trials.py draw writes the STEP files. python CAD/carriers/try_carriers.py checks them against the real boards,
wires, screws and skin, and bends them. arm/bought.toml has a plain box for every limb of them, for whatever moves past.

Frame, in mm: the carriers lie in the arm's own frame, zero pose; the hotend's duct in the nozzle's and
the wrist camera's bracket in the frame "camera stalk" (arm/bought.toml). A spacer stands on z = 0.

  T board carrier shoulder   on the rear edge of the shoulder bracket's foot, two screws: a flat frame between the joint's back and the pins behind the board, which leans on it
                             behind the bore, on two screws and a rest. Two pads lean on the joint's back. It carries the hold at the joint's bore too. Printed lying on its feet's front, the board's side up, so that its layers run along the legs:
                             the frame then lies 2.6 over the bed, on support
  T board carrier elbow      on four threads of the upper arm's outer face: a bridge over the wires. Printed lying on its feet, so its layers lie flat on the
                             arm; between the two columns it bridges 17 mm
  hotend wedge               on the hotend's tool plate, in a frame of its own: tool face z = 0, z out of it, x down its slope. It goes on half round (frame "wedge" in arm/bought.toml), so that the wrist's camera sees the nozzle. It leans the printhead by 25 degrees. Four M3 x 10 through
                             the plate's back, in the holes of the gripper's motor, into lock nuts, which drop into their pockets from the slope. A printed plate, one for each kind of
                             head, goes on the slope and covers them; its screws sit in threaded inserts. Printed standing on its foot (docs/developments_plans/ADR-007-hotend_feed)
                             Beside it, in one piece with it, a springy finger lies against the side of the holder's mouth as the tool waits, and keeps the filament's tube from turning it
  Orbiter plate              between that wedge and an Orbiter v3.5, in a frame of its own: z = 0 lies on the slope, z out of it, x down it from the flange's axis. The head's four
                             M3 x 10 come through it from behind and the wedge then stands 0.4 behind them; four more in the wedge's inserts hold it, all in reach with the head on.
                             Two posts beside the filament's inlet: one holds the tool's board behind the motor's end by two M3 x 20, the other the cooling fan by two M3 x 30.
                             A third, lower one in line with the inlet has a groove to which the filament's tube and the wires that come along it are tied
                             A way for a cable tie goes through the top of both posts, through the edge of the arm to the first, and through the back of the third: every wire is held there
                             Printed lying on the face that goes on the wedge
  Orbiter duct               between that post and the cooling fan, which one of its two screws goes through as well: it leads the air under the printhead's own fan to the nozzle.
                             In the nozzle's frame. Printed lying on its flat side
  Rapido block               the other printhead, a Phaetus Rapido, hangs in it on the same plate, by the Orbiter's four holes: so the plate, the board, the cooling fan and the duct serve both.
                             Four M2.5 x 8 hold the hotend, four M3 x 20 the fan for its heatsink; the coupling for the tube is screwed into its top. In the nozzle's frame. Printed
                             standing on that top
  camera head mast           on the top of the mast's profile, one M8: a strip with a bend in it, foot and plate, as the camera looks down steeply. Printed standing on its rear wall, so
                             that nothing hangs over more than 45 degrees and the layers cross neither the bend's inside nor a boss
  mast bracket               on the mast's side that looks away from the arm's base: a stub for the spool of filament, the hold in which the hot tool's tube and its two wires end, a second one for the
                             tube's own end over the spool, and two places for cable ties, for the wires' plug and for the lead from the power box. So the arm pulls at the mast, not at the plug.
                             In a frame of its own (arm/bought.toml): z = 0 lies on the mast, z out of it, y up. Printed lying on that face
  mast strap                 round the mast's other three sides, in the same frame: four M3 x 20 through the bracket into lock nuts, which lie against its cheeks and cannot turn. So nothing goes into the
                             profile's slots, and both can be put on beside a mast that stands. Printed standing on its lower end
  camera post front          on the bench in front of the arm, four wood screws: foot, column, and a plate at its top that looks level at the work. Printed standing, with a brim
  camera plug post           on one thread in the rear edge of the shoulder bracket's foot: the wrist camera's plug is tied to its tongue.
                             Printed lying on its side
  camera bracket             on the ear of the tool flange, two screws: foot, a shelf higher than that, a wall on it, and on the wall's top the seat for the camera's head, in
                             which one M2 x 6 holds it. The camera's own board hangs under the shelf, on the arm's side, and the rest of the head's flat cable lies rolled up between the two.
                             Printed standing on its long edge beside the first screw: so every wall stands, and the layers run along the bends
  Jetson tray                on the bench behind the base plate, for the arm's computer and the UPS's isolator, so that none of their metal meets the
                             arm's. A floor; low rims round the kit, open where its sockets are; slots for cable ties under the isolator, whatever its size, and under
                             room for a USB hub up to 110 x 45 x 20, which a fourth camera would bring; and a tongue on the base plate, two screws. Printed lying, with support from the bed under the tongue
  plug plate                 on the base plate's rear corner, two screws: on it lie the three plug pairs where the wrist's and the shoulder's cameras' own cables end
  wire clamp bench trunk     on the base plate beside the control board, two screws: the arm's thick wires lie in its groove, the power box's signals on top of them, two ties round
                             both. Pulling at the bench's cables ends here
  wire clamp bench cables    the same for the thin cables that plug into the control board: they lie side by side over its two screws. The ties go in above the Jetson tray's tongue
  wire clamp base            in the base plate's hole: a trough in which the wires dip and stand up, and a column they are tied to right below the joint's bore, where no hand reaches.
                             So it goes in with the wires tied to it: its tongue reaches out between two posts to its two screws. Loose, it lifts by 12 out of the hole and slides out
  wire saddle shoulder       in the slot of the shoulder bracket's foot, two screws: the wires come up out of the base joint's bore, bend over its nose and climb on in a slanted groove,
                             so that they turn by 63 degrees and not 90, which leaves them a rounder bend. It only guides them. Printed standing on the groove's upper end
  wire clamp shoulder        two screws in the rear edge of that foot: a plate in the foot's trough, and on it beside the joint a groove, to which the wires are tied as they turn to the rear. Printed standing on its rear face
                             Beside a joint a hold has to grip each wire, as the turning may not run on into a bend: two cable ties, and the wires bare in a round groove
  wire clamp elbow           two screws in the upper arm's outer face: a column behind the elbow's bore, to which the wires are tied before they turn into it
  wire clamp upper arm       two screws in the upper arm, beside the shoulder joint's bore: the wires are tied to it twice where they come out
  wire clamp forearm         two screws in the forearm: the elbow's wires are tied to it in front of the bore
  wire clamp behind J4       two screws in the forearm's end wall: an arm past J4's body, and 22 behind the joint a column on its axis, to which the wires are tied. It comes off with the
                             wrist and its wires. Printed lying on its side: the layers run along arm and column
  wire clamp wrist           two screws in wrist bracket 1: takes the wires past J5's motor and holds them behind its bore
  wire cradle wrist          two screws in wrist bracket 2: an arch over the flat wires, which it only guides, and a column behind it, to which they are tied
  wire strap wrist           two screws in wrist bracket 1: an arch over the flat wires, and in front of it a tongue under them, to which they are tied just where they come round out of J4's
                             bore. Tongue and ties are thin, as J5 turns past them. The wires lie side by side there and stick out over the tongue on both sides, so that the ties
                             press them against each other
  mark plug J1, J2, J3       in the hole for the sensor of a joint's mark, one screw: a rod that carries the sensor on its end, flat against the metal the magnet passes behind. The
                             sensor's legs and wires leave through a groove along it. The ear at its other end bends a little when it is screwed down and so presses the sensor on.
                             Printed standing on that ear
  board tray base            on the base plate beside the posts, three screws in its spare threads: it carries the base's T board and the clamp's board, each on two screws, and the T board
                             on two rests beside them. Its middle is open. Printed lying, as it stands
  board spacer 8, 10         round, under the forearm board and under the control board. Their chamfer goes to the metal: they may be no wider than 7

The board's screws, M3 x 10, cut their own thread into the plastic, and so do a bench camera's four M2.5 x 8 and the wrist camera's five M2 x 6.

A camera's seat is the same everywhere: four square bosses under its four inner holes, 5 high, so that nothing on its back is touched. The camera is mounted on
its head, its USB plug up and away from what carries it: its picture has to be turned by software. What stands out leans on a slope of 45 degrees below it.
Why the T boards' carriers are so stout: a motion sensor sits on each board (docs/developments_plans/ADR-001-hardware_stack).
"""

import importlib
import math
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import parts_fusion as pf  # noqa: E402

importlib.reload(pf)

PARTS = ["T board carrier shoulder", "T board carrier elbow", "hotend wedge", "Orbiter plate", "Orbiter duct", "Rapido block", "camera bracket", "camera head mast", "mast bracket", "mast strap", "camera post front", "camera plug post", "Jetson tray", "plug plate", "wire clamp bench trunk", "wire clamp bench cables", "wire clamp base", "wire saddle shoulder", "wire clamp shoulder", "wire clamp elbow", "wire clamp upper arm", "wire clamp forearm", "wire clamp behind J4", "wire clamp wrist",
         "wire cradle wrist", "wire strap wrist", "mark plug J1", "mark plug J2", "mark plug J3", "board tray base", "board spacer 8", "board spacer 10"]
CLEAR, TAP, HEAD = 3.4, 2.8, 6.0            # M3: free, cut straight into plastic, its head
M8_CLEAR = 9.0
UNDER_HEAD = 4.0                            # plastic under a head that holds a carrier: 6 of an M3 x 10 is in the metal
BOSS, TAP_DEEP = 7.0, 9.6                   # no wider where it touches a board: beside the holes there is copper. The screw goes 8.4 in
INSERT, INSERT_DEEP = 4.7, 5.2              # a heat-set insert M3 x 5 x 4 and room for what it pushes ahead
WEDGE_LEAN = 25.0                           # the slope to the tool face: the nozzle then stands 65 degrees off the flange's axis. From 55 to 70 the arm reaches the whole plate and
                                            # prints a pipe with a 90 degree bend
WEDGE, WEDGE_CORNER = pf.dims.HOTEND_FOOT, pf.dims.HOTEND_FOOT_CORNER
WEDGE_MIDDLE = 27.5                         # the slope over the tool face, on the flange's axis. Lower, and the nuts at the low end stand out of it
WEDGE_OUT = 18.0                            # so far up the slope from there the holes for a head's plate have their middle: it holds the flange, and the wrist's camera, off a hot plate
WEDGE_FLOOR, WEDGE_NUT = 2.0, 5.8           # the plastic between tool plate and nut: ten layers, solid, so there is little that can settle; a pocket for a lock nut, across its flats
WEDGE_LOW = (34.0, 19.0)                    # where the head's plate is screwed on: two in the slope, so far down it and to each side: beyond the nut under one of them. And
WEDGE_HIGH = (-25.0, 19.0)                  # two up at its high end, just clear of the gearbox: nearer to the nozzle, they would be the first on a hot plate. All four are square to the
                                            # slope, so they pull the plate straight down on it
WEDGE_WALL = 4.25                           # the plastic round an insert's middle: four walls. The high end grows out at 45 degrees to give it, above what goes through the mouth
WEDGE_RAIL = 20.0                           # and four more, the pattern of an MGN12H carriage, for a head that comes with a mount of its own
WEDGE_SCREW = 8.0                           # room for a screw in all but the high two, from the face
ORBITER, ORBITER_SHELF = 9.4, 6.0           # the Orbiter's plate: how thick under the head, and under the heads of its own four screws, M3 x 10, which are 4 in their inserts. With 4 there it
                                            # gave over twice as much
ORBITER_HEADS = 3.4                         # the head's four M3 x 10 lie so deep in its back: 0.4 under the slope's face, so none can turn back by a whole turn. 4 of each are in the
                                            # printhead, whose threads are 4.6 deep
ORBITER_HOLES = ((-13.27, 9.73), (3.17, -13.33))    # those four, down the slope and across, by its maker's model (of the v3.0; the v3.5 is 0.5 wider)
ORBITER_TIP = 43.6                          # and the nozzle's tip, up the slope from the plate's middle
ORBITER_PAD = ((-21.7, 30.7), (-19.2, 19.2))        # the thick part: as near to the heads of the plate's own screws as they allow, so that little of it bends
ORBITER_LID = (((-22.7, -16.4), (-5.0, 2.0)), -15.2, 0.4)     # at one edge, from there and there down the slope, and so far in across it, it is lower by the last: there the lid of the head's gearbox lies level with
                                            # the head's back, and the back alone is to lie on the plate
LAYER = 0.2
# Two posts grow out of that plate at its low end, beside the filament's inlet: on the motor's side for the tool's board, on the fan's for the blower. x down the slope, y across, z out of it
WING = dict(x=(2.0, 27.0), thick=8.4, web=9.0, post=18.0, screw=21.4, over=11.3)   # the plate reaches out here; the post stands from there on; both posts' screws. A web leans against each post's foot.
                                            # `over`: what stands beside a holder's mouth begins so far in front of the tool plate: 11 are asked (CAD/dims.py, HOLDER_MOUTH)
BOARD_POST = dict(y=(-24.5, -43.5), holes=(12.0, 50.0), deep=15.0, free=5.0, groove=(1.2, 37.0, 46.9), web=23.4, tie=53.2, bevel=2.5)      # its face clears the motor's end by 1. The board stands on two
                                            # spacers of 4 before it, on two M3 x 20, which cut their thread behind 5 of plain hole. In the groove, which ends where the upper spacer's foot begins, lies the coil on the board's back, 4.2 high at most
BLOWER_POST = dict(y=(28.4, 39.0), holes=(15.6, 50.6), deep=9.5, pad=2.0, web=16.4, tie=53.6, foot=(13.0, 24.0))        # two M3 x 30 through the blower. Under the lower one lies the duct, 2 thick, so the upper has a pad of that height
POST_TIE = (3.0, 2.0, 2.0)                  # through both posts' tops a cable tie holds what crosses there: its way, wide and high, from `tie` up, and the plastic over it. The board's post has a bevel towards the motor,
                                            # whose flange has ears; the blower's is deeper down to `foot`, out from there and up to there, as a hand's pull at its top bends it across its layers
ARM_TIE = (4.0, -39.0)                      # the same through the arm to the board's post, upright: from so far down the slope, and across. The heater's wires pass before the arm's edge
REAR_TIE = (42.0, 9.6)                      # and in the rear of the tube's hold, for the wires from the tool plate: up from the bed so far out, then out at 45 degrees from so high
# The blower and its duct, in the nozzle's frame: z = 0 the tip, z the way it points, x towards the wedge, y towards the motor. The blower stands so far off the fan that this one breathes
BLOWER = dict(x=(-19.4, 21.7), y=(-60.5, -41.0), z=(-67.8, -27.3), mouth=(-9.0, 22.2))        # 40 x 40 x 20; a maker's sheet of one fits in it (CAD/bought/blower.py). Its outlet looks along z
DUCT_WALL, DUCT_HALF, DUCT_PLATE = 1.0, 9.0, 2.0    # two lines; half the slot's width; what lies between post and blower
DUCT_ROOM, DUCT_CLEAR = 20.7, 0.6           # between that and the lip: for a blower 19.5 to 20.5 thick. Its two screws place it, so its outlet ends so far before the duct's rim
DUCT_TOP = ((-41.0, -27.3), (-17.6, -13.0))         # y, z of its two long walls, inside: the one towards the printhead passes 6 under the fan and ends 6 beside the heater's sock,
DUCT_LOW = ((-60.5, -27.3), (-17.6, -8.0))          # the other is over the print by more than a lean of 30 degrees takes, from 10 mm of print on
# The tube that brings the filament and the tool's 24 V is tied to that plate before the printhead's inlet, in line with the nozzle: a post at the plate's low end with a groove on it for any
# thickness of bundle. Neither the plugs on the board nor the inlet feel its pull
TUBE_HOLD = dict(x=(34.4, 46.4), y=7.0, axis=33.8, groove=5.0, rim=3.0, ties=(37.8, 43.0), slot=(3.0, 2.0), under=5.0, foot=20.0)       # x down the slope; `axis` = the nozzle's, over the slope; the groove's
                                            # floor stands `groove` below it at the walls of a V, which end `rim` below it; a tie's way through the post, wide and high, `under` the V
# The block that hangs a Phaetus Rapido on the same plate, in the nozzle's frame, its tip where the Orbiter's is: so board, cooling fan, duct and hold stay, and it takes no more room. By the maker's
# model of the hotend: 54 from the tip to its top, there four M2.5 threads, 3.5 deep, on a circle of 16
RAPIDO = dict(top=-54.0, circle=16.0, body=22.4, free=0.4, head=-61.2, low=-32.8, foot=(17.6, -26.0))      # `head` = the block's upper face, on the printer's bed, 0.4 below the board's post; `low` = its lower end, 6 over the heater's
                                            # sock; `foot` = on the plate it goes on down beside that sock, 6 from it, round the lower two inserts: from there out, and down to there
RAPIDO_BLOCK = dict(x=(-13.1, 24.4), y=(-13.1, 22.4), wing=((-20.5, 10.2), (7.0, 26.4)), under=4.8, m25=(2.9, 5.0), collet=5.0, lead=0.4)    # an M2.5 x 8 is 3.2 in the hotend. The coupling for the tube, PC4-M6, cuts its thread into the middle
RAPIDO_FAN = dict(x=-5.2, z=-45.9, pitch=24.0, hole=24.2, size=(30.0, 10.0), deep=10.2)            # 30 x 30 x 10, on four M3 x 20, where the Orbiter has its motor: it blows across, away from the board.
                                            # It clears the board's post by 0.2 and more; on the slim side the block grows out for it, no further than the board does,
                                            # and the fan stands so far out that its lower screws keep 6 from the heater's sock. `hole` = the window behind it: five layers stay between it and the lower end
RAPIDO_OUT = dict(half=9.5, end=3.5)        # the way out for its air, on the cooling fan's side: half as wide, and at its end, which narrows at 45 degrees as it is printed
# The mast's bracket: y is up from the strap's middle, x across from the mast's
MAST_BRACKET = dict(thick=8.0, bar=((-76.0, 36.0), (-32.0, 32.0)), spine=((-17.0, 17.0), (-192.0, 10.0)), arm=((-66.0, 10.0), (-192.0, -162.0)), web=14.0,
                    hub=(-65.0, -176.8), hub_d=(48.0, 44.0), pin=34.0, bore=24.0, rest=24.6, lip=(97.0, 4.0, 8.0), long=103.0,     # the spool's bore is 40 or wider: it hangs on the pin and is lifted over its lip
                    axis=50.0, sleeve=((-65.0, 20.0), 0.3, 5.0, (14.0, 16.0), (-3.1, 3.1)),                              # where the tube is held in its sleeve as it leaves for the tool: how far it leans from
                    tube=((27.0, 0.0), 0.0, 2.0, (12.0, 14.0), (0.0,)),                                                 # upright, its groove's radius, the post along it and across, the ties. And its own end
                    screws=(22.2, 16.0), plug=(-41.0, 9.6, (4.0, -25.0)))                                               # two ties: across, half apart, and how high
MAST_STRAP = dict(mast=(15.15, 30.0), cheek=4.0, back=6.0, flange=6.6, gap=0.6, wide=26.5, high=26.0)        # it ends `gap` before the bracket, so that the screws press both on the mast
CORNER, BED = 1.0, 0.4                      # upright edges; the edge on the printer's bed

# ---------------------------------------------------------------- shoulder: x to the front, z up, the board behind it at -y
# A flat frame between the joint's back and the pins that stand out behind the board, on two feet at the bracket's rear edge. The board leans: what follows it is given in its own frame in arm/bought.toml, from the
# lower left corner of its back, x and y along its edges
FRAME = dict(y=(-49.2, -43.6))              # 0.8 off the joint's back, 6 behind the board
DEEP, FEET_FACE = (-54.4, -43.6), -41.0     # as deep as the feet, wherever no pins of the board are; the bracket's rear edge
FEET = [dict(x=(-17.5, -6.5), z=(136.6, 145.0), screw=(-12.0, 138.8)), dict(x=(-51.5, -41.5), z=(136.6, 149.0), screw=(-46.5, 141.0))]      # with their threads in the bracket (CAD/mounts.py)
LEGS = [dict(x=(-20.0, -9.2), z=(143.0, 197.5), deep=182.0), dict(x=(-51.5, -38.0), z=(147.0, 212.0), deep=164.0)]          # the first ends beside the unused power socket of the joint
BAR = dict(x=(-39.0, -19.0), z=(150.0, 162.0))      # between the two
BOARD_FRAME = "T board behind J2"
BOARD_BAR = ((-2.0, 46.0), (19.5, 30.5))    # along the board, under its two screws
BOARD_HOLES, BOARD_REST = [(4.0, 25.0), (40.0, 25.0)], (29.0, 47.0)         # as electronics gives them (docs/developments_plans/ADR-013-v2/boards.toml)
BOARD_BACK = -55.2                          # y: the board's back is at -55.25; on the printer's 0.2 mm grid
REST_EAR = dict(x=(-62.0, -50.0), z=(187.0, 199.0))         # out from the second leg, to the rest, beside the 48 V plugs that a hand pulls
PADS, PAD, PAD_TIP = [(-15.5, 192.0), (-41.0, 192.0)], 6.0, -42.4       # x, z of two that lean on the joint's back at -42.8, their width, and y of their tips: drawn 0.4 into it, so that they press on it. Without
                                            # them the foot rocks on the bracket's edge, which is 5 high, and the board shakes at 100 a second
BACK = dict(x=(-12.0, -0.4), z=(184.5, 197.5))      # the hold at the joint's bore: a round groove open to the front, and two ties. It grows out of the first leg between the unused power socket and the board
COLUMN_FRONT = FRAME["y"][1]
BORE = (0.0, 191.0)                         # x, z

# ---------------------------------------------------------------- elbow: y out from the upper arm, z across it
FACE = 77.0
SOLE = dict(x=(141.0, 172.0), thick=UNDER_HEAD)
SOLES = [(199.5, 214.5), (165.5, 182.5)]    # z from, to
SOLE_SCREWS = [(147.0, 206.0), (166.0, 206.0), (147.0, 176.0), (166.0, 176.0)]      # x, z: threads in the bar (CAD/mounts.py)
POST = dict(x=(150.4, 162.6), top=96.6)     # between the two heads, a key's way clear of both; 6 below the board
BRIDGE = (88.0, 91.0)                       # y: over the wires, which reach 85.6
ELBOW_BACK = 102.6                          # the board's back is at 102.65; on the printer's 0.2 mm grid
ELBOW_HOLES = [(157.0, 206.0), (157.0, 170.0)]                      # x, z

LEG = 6.8                                   # as wide as what touches the hotend's board at its screws may be: a coil begins 0.8 beside one of them

# ---------------------------------------------------------------- cameras: x to the picture's right, y down in it, z the way it looks; 0 = the board's front
CAMERA_HOLES, CAMERA_BOARD = 14.0, 1.6      # Arducam B0385: its inner holes, either way of its middle; its thickness is assumed
TAP_CAMERA = 2.3                            # M2.5, cut straight into plastic: 6.4 of an M2.5 x 8, the hole 8 deep
SEAT, SEAT_HIGH, SEAT_BACK = 18.0, 5.0, 4.0         # half the plate's width; how high the bosses are; how thick the plate
BOSS_IN, BOSS_OUT = 2.7, 4.0                # from a hole to its boss's sides: inwards it is narrow, as the USB plug sits 3 beside one
USB_WAY = (-11.3, -1.5, -8.0)               # the plate is open here from its upper edge down to the last: whether the plug opens back or up is not published

SHOULDERS = 23.0                            # the front post's plate goes down that far as wide as it is, then in at 45 degrees to the column's width
# the front camera's post, in the frame "camera head, bench front": 0 = the bench's top under the column's middle, x the way the camera looks, z up
FRONT = dict(foot=(35.0, 22.0), thick=5.0, column=12.0, low=6.0, screws=(28.0, 15.0), corner=5.0, spread=5.0)       # half its foot, half its column; the column ends so far over the camera's middle; the root's bevel
WOOD_CLEAR = 5.5                            # for a wood screw 5 x 25

# the wrist's camera, in the frame "camera stalk": x outwards from the wrist, y down in the printer, z the way the tool points
STALK = dict(bed=6.2, end=-33.2, foot=(-0.3, 3.7), z=(11.8, 15.5), wall=(62.5, 67.0), boss=7.5)       # y of its lowest and highest edge as it is printed; foot; shelf; its wall; how far the bosses for the camera's own board reach down from the shelf
STALK_FOOT = [(41.9, 2.6), (45.5, 6.2), (56.4, 6.2), (56.4, -26.75), (37.6, -18.9)]
STALK_SHELF = [(57.6, 6.2), (75.4, 6.2), (75.4, -16.0), (72.5, -25.0), (63.0, -29.5), (57.6, -27.25)]       # with J5 bent to its limit the forearm passes 3 mm behind what hangs under it. So the shelf stands higher than the foot
STALK_RISER = [(51.4, -0.3), (56.4, -0.3), (56.4, 13.84), (51.4, 6.9)], [(56.3, 9.7), (58.4, 11.8), (58.4, 15.5), (57.6, 15.5), (56.3, 13.7)]       # x and z of what joins the two, slanted at its top beside the hotend's wires
STALK_SLIT = (59.4, 62.4), (-14.6, -4.6)    # x and y of the way for the head's flat cable, down to the board
STALK_WINDOW = [((45.0, -12.0, -1.3), (48.3, -7.0, 4.7)), ((47.3, -14.4, -1.3), (51.5, -4.6, 4.7)), ((51.3, -14.4, 1.5), (56.5, -4.6, 8.2))]        # the way for the camera's wires, up out of the slot through the foot, before the ear's sharp edge;
                                            # for their plug to come out; and through the riser to the board's socket
STALK_ROOF = [(45.0, -11.0), (45.0, -11.9), (50.3, -17.5), (53.2, -14.4), (53.2, -11.0)]          # x and y: the foot closes over them as a roof, and so does the riser as far as its slanted top is too low to hold a flat ceiling in the printer
STALK_GUSSET = [(46.0, 3.6), (51.5, 3.6), (51.5, 9.1)], [(53.5, 9.8), (57.6, 15.4), (62.6, 15.4), (62.6, 25.6)], [(66.9, 15.4), (75.4, 15.4), (66.9, 23.9)]         # x and z, on the printer's bed: foot to riser, and that one again at the other end; from there to the wall, and behind it
EAR_SCREWS = [(44.0, -7.5), (44.0, 7.5)]    # in the frame "camera foot"
TAP_M2 = 1.8                                # M2, cut straight into plastic: 4.4 of an M2 x 6 below a board of 1.6
WRIST_BOARD = [(x, y) for x in (59.0, 70.0) for y in (4.0, -22.0)]         # x and y of the four holes in that board
SEAT_IN, SEAT_WALL, SEAT_FROM, SEAT_TO = 4.6, 1.9, -7.0, -2.8        # the head's seat, in the camera's frame: half its width, its walls, and z of its floor and of the walls' ends, which stay behind the lens
SEAT_SCREW = (9.1, 2.6, -4.9)               # an M2 x 6 presses on the head's side: how far out its boss goes, half its width, its z

# The camera's head on the mast, in the frame "camera head, bench mast": 0 = the middle of the profile's top, x the way the camera looks, level, z up. An M8 x 25 through its foot into the profile
HEAD_X, HEAD_FOOT = (-15.0, 15.0), 8.0      # its foot, as long as the profile is wide; the plastic under the M8's head
HEAD_REAR = (4.0, 24.0)                     # the wall at its rear on which it stands on the printer: how thick, how high
HEAD_WAY = 14.0                             # for that head and its key, from above

# The post for the wrist camera's plug at the shoulder, in the arm's frame: its foot behind the bracket's rear edge, between the wires' hold and the earth lug, 0.3 higher than the bracket's underside, as the base's stop passes below, and the
# tongue beside the plug; the notches for the tie, round the plug's upper half: the lower one has the latch's lever
PLUG_POST = dict(screw=(38.0, 138.8), x=(34.5, 41.9), foot=(136.6, 148.0), under=144.6, tongue=(34.5, 41.5), y=(-50.3, -46.0), high=183.0, tie=(173.6, 177.0, 1.0))

# ---------------------------------------------------------------- the Jetson's tray: the bench is z = 0
TRAY, TRAY_CORNER = dict(x=(-340.0, -174.0), y=(-8.0, 149.0), z=(0.0, 3.0)), 6.0
KIT = dict(x=(-280.0, -177.0), y=(0.0, 90.5))       # the Jetson on its own stand (arm/bought.toml)
RIM, RIM_AIR, RIM_TOP = 1.9, 0.5, 8.0       # round the kit; at the front only at its two corners, as its sockets are there
RIM_FRONT = (8.0, 5.0)                      # so long, and so high: under the plugs, which come out above the kit's stand (assumed)
TIE_SLOT, TIE_GROOVE = (4.4, 2.0), 1.4      # for ties up to 3.6 wide; below the floor they lie in a groove, so that the tray stands flat
HUB_TIES = dict(x=(-336.6, -323.0, -311.0, -299.0, -286.0), y=(12.0, 50.0, 88.0))           # a row of slots across the room for a hub in three places: two of the three would hold it
ISOLATOR_TIES = dict(x=(-262.0, -240.0, -218.0), y=(95.6, 113.0, 130.4))
TRAY_FOOT = dict(x=(-158.0, -152.0), y=(99.0, 149.0))        # a wall beside the base plate, on it the tongue
TRAY_RIBS = (-172.0, 3.0)                   # three ribs behind it: from there, so thick
TONGUE = dict(end=-133.0, z=(12.0, 16.0))
TONGUE_SCREWS = [(-141.0, 106.0), (-141.0, 142.0)]          # x, y: threads in the base plate (CAD/mounts.py)
PLUG_PLATE = dict(x=(-152.0, -100.0), y=(-149.0, -95.0), z=(12.0, 16.0), screws=[(-141.0, -142.0), (-141.0, -106.0)], wing=(-119.0, -90.0))     # wing: beside the probe holder's post it goes on so far
PLUG_BENCH = ((-125.0, -125.0), 19.0)       # open there: one of the screws that hold the base on the bench, with its washer
# one pair in each row, as (x, y, how far out the two slots are) of the tie round it and of the tie round its camera's own cable. The last row's cable steps aside for a screw's head
PLUG_ROWS = [((-128.0, -99.5, 6.3), (-147.0, -99.5, 3.6)), ((-112.0, -112.8, 6.3), (-147.0, -112.8, 3.6)), ((-112.0, -138.0, 6.3), (-147.0, -134.8, 3.6))]

# ---------------------------------------------------------------- wire holds beside a joint. Bare wires, tied into a groove a little wider than half their bundle
BUNDLE = {"J1": 6.4, "J2": 5.9, "J3": 5.8, "J4": 6.4, "J5": 6.4}                        # as they lie pressed together (arm/wiring.py)
HOLD_TIE, HOLD_WEB, MOUTH = (3.0, 1.8), 3.0, 1.0    # a slot for a tie 2.5 wide: along the wires, through; the plastic between it and the groove; the bevel at the groove's ends
# in the base plate's hole, seen from +x: over the plate's edge, 68 degrees down, round, and up beside the column. Both bends 10.9, so that cables with a screen can take the same way.
# The two in `over` and `under` and `x` lie along y: the wires come in from -y, between two posts
DIP = dict(over=(-24.36, 7.6), under=(-4.20, 15.9), r=10.9, angle=67.62, x=6.70)
CLAMP_BASE = dict(d=39.6, floor=0.0, top=12.0, half=6.5, column=(7.5, 16.2), high=21.0, ties=(13.9, 18.7), end=-46.0, foot=17.5, foot_to=-15.0, ear=(-52.0, -40.0, 26.0), round=(-35.0,))      # the
# column as low as it goes: what is free above it is what the joint turns. The tongue's two ears lie beyond the joint's body, so that a key comes straight down to their screws, and pass
# between the posts. The cheeks end before them, as the wires turn aside there before the T board; `round`: where the wire of J1's power plug and the bundle are tied down
CLAMP_EARS = [(-21.5, -47.0), (21.5, -47.0)]        # threads in the base plate (CAD/mounts.py)
# in the shoulder bracket's slot, 20.4 wide: x along the slot, away from the bore
PLATE = 12.0                                    # the base plate's face
TRUNK = dict(x=(-134.0, -121.0), y=(-81.0, -62.2), slot=-71.8, wires=(-67.0, 19.6), screws=[(-131.0, -76.5), (-124.0, -76.5)], ties=(-130.9, -124.1))       # `slot`: here the ties go down
CABLES = dict(x=(-149.6, -132.4), y=(80.2, 97.8), deck=19.2, under=16.2, screws=[(-141.0, 85.0), (-141.0, 93.0)], ties=(-146.6, -135.4))      # the deck clears the screws' heads by 0.2
# beside the posts: its floor, and how thick; as high as the boards' backs lie: their pins need 6 over the floor, and an M3 x 10 goes 8.4 deep into a post; the pattern's threads (CAD/mounts.py); the boards' screws, the T board's first, and what else that lies on
BOARD_TRAY = dict(floors=[((-26.0, -114.0), (62.0, -70.0)), ((56.0, -102.0), (73.0, -91.0)), ((71.0, -62.0), (118.0, -13.0))],    # the T board's with a tongue, the clamp's
                  round=[[(69.0, -102.0), (75.5, -102.0), (116.0, -67.8), (103.0, -62.3), (69.0, -91.0)], [(103.0, -62.3), (116.0, -67.8), (116.0, -58.0), (103.0, -58.0)]],         # from one to the other, outside a bolt of the bench and inside the skin's slanted side
                  floor=3.0, top=21.0, screws=[(-21.0, -95.0), (55.0, -95.0), (93.0, -19.0)], under=(9.0, 9.0, 6.0),     # the last head's seat is narrow: the clamp's board begins 3 beside it
                  holes=[(20.0, -72.0), (20.0, -108.0), (75.5, -42.0), (113.5, -42.0)], rests=[(-2.0, -92.0), (42.0, -97.0)],
                  open=[((-34.0, -80.0), (-5.0, -60.0)), ((46.0, -91.0), (68.0, -64.0)), ((46.0, -124.0), (68.0, -102.0))])       # below the T board's 48 V plugs, where a fingertip goes under them
# the wires' middle: straight up to `corner`, then up by `rise` for each mm out, the corner as round as `bend`. No ties: under the shoulder joint no hand reaches them.
# The bend begins 8 deep in the joint's bore, so the bundle leans a little to its far side to pass the edge of the mouth (arm/wiring.py). Over it, J2's body leaves 0.9
SADDLE = dict(corner=135.2, rise=0.5, bend=17.0, floor=132.9, end=19.2, half=9.7, top=141.5, foot=141.3, over=145.3, ears=[(11.0, -14.0), (11.0, 14.0)], first=7.6, out=17.4)
# the hold is behind the turn that follows, in the trough of the bracket's foot beside the joint's body: from the bracket's side a hand reaches its ties
HOLD_SHOULDER = dict(x=36.5, half=6.0, y=(-18.8, -9.4), low=141.6, slot=(1.0, 2.6), web=1.4, plate=145.0, way=(28.9, 36.0), rear=-45.0, foot=136.6, ear=(18.4, 33.4), screws=[(22.0, 138.8), (30.0, 138.8)])      # clear of the heads of three of the bracket's screws, which stand 3 over the foot

# the others are drawn where they stand in the arm's zero pose
# a mark's sensor: a rod Ø d in the hole of dims.MARK_SENSOR, for a case so long, wide and thick (TO-92, lying flat), which sits `seat` deep in its end; its legs' groove, wide and deep.
# The ear, `neck` thick, stands `over` off the metal before its screw is tightened
MARK_PLUG = dict(d=6.1, sensor=(4.0, 3.15, 1.52), seat=0.6, groove=(3.4, 2.2), ear=7.6, neck=2.0, over=0.3)
TIE_PITCH, END_WALL, HALF = 4.4, 1.0, 6.5       # from one slot to the next; the plastic outside them; half of a column's width, where nothing stands beside it
TIED = 2 * END_WALL + TIE_PITCH + HOLD_TIE[0]   # how long a groove with two ties is
UPPER_ARM = dict(x=(12.0, 18.2), y=89.0, z=191.0, face=77.0, screws=[(16.0, 182.5), (16.0, 199.5)], foot=(179.0, 203.0), half=4.4)     # its foot from, its column from: clear of
                   # the screws' heads, so that the ties do not catch on them, and far enough from the bore for the thick wires to turn in 12
ELBOW = dict(x=300.0, z=191.0, y=120.5, face=77.0, screws=[(242.0, 176.0), (242.0, 206.0)], bed=171.6, foot=(236.0, 211.0), post=(248.0, 258.0), low=181.0, beam=(128.5, 183.0), plugs=177.2)
FOREARM = dict(x=307.0, y=2.2, z=191.0, face=22.5, screws=[(313.5, 182.5), (313.5, 199.5)], bed=177.0, high=205.0, half=5.2, to=323.0)
# in its own frame, on J4's axis: from the column's far side to the end wall; the arm's distance from the axis; the underside as it is printed, the arm's side, and the foot's far side; the
# foot's thickness; the screws, how far out and at which heights; half the column's width; the slope where the arm turns in
BEHIND_J4 = dict(x=(380.4, 473.0), r=(36.5, 46.5), w=(-14.0, -4.0, 14.0), thick=6.0, screws_r=40.0, screws=(-0.8, 9.6), half=5.7, root=6.0, plug_tie=(10.1, 17.1))       # `plug_tie`: from there out two slots for the tie that holds J4's power wire on the column's side
WRIST = dict(x=(503.0, 514.0), y=-133.5, z=186.0, face=-64.0, screws=[(508.5, 172.5), (508.5, 207.5)], bed=167.5, high=211.5, back=505.2, deep=-72.0, low=177.5, end=533.0, half=4.0)
CRADLE = dict(x=533.0, z=191.0, face=-38.0, screws=[(544.0, 179.0), (544.0, 203.0)], arch=-35.2, top=-32.0, half=8.4, end=-18.6,
              finger=(546.0, 188.0, 195.6, 199.8, 0.0), plug_tie=-1.6)       # `finger`: the back wall made thicker, and on from there over the wires, which
              # turn below it: the wire of J6's power plug lies beside it, with a tie round both. How far out, where the wall begins, its underside, its top (the head of the strap's upper screw slides in along it), its end
STRAP_WRIST = dict(x=502.0, y=(-30.0, -18.0), z=(175.0, 207.0), thick=3.0, under=2.0, way=2.4, half=8.4, middle=191.0, screws=[(-24.0, 179.0), (-24.0, 203.0)],
                   arch=-25.0, root=(-20.0, -18.0), tip=-5.6, plate=2.2, band=1.2, tongue=(7.0, 7.5), ties=(-6.6, -10.2, -13.8))      # the arch begins at `arch`. In front of it the wires lie
                   # 2.2 higher, on the tongue: three ties' bands run under it, 1.2 deep; closer to each other than TIE_PITCH, as their heads lie to one side and the other in turn. `tongue`: half its width under a tie and beside it. All 21 wires, the thin ones three high, make a row 15.3 to 16 wide


def _place(name):
    """A frame of arm/bought.toml, in the arm's own: its origin and its three directions. The bench's cameras ("camera, <name>") are given by where they or their mast stand and what they
    look at; "camera head, <name>" is the frame of what carries one: level, 0 where it stands."""
    text = tomllib.loads((pf.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))
    if name in text["frame"]:
        f = text["frame"][name]
        at, x, z = f["origin"], f["x"], f["z"]
        outer = _place(f["in"]) if "in" in f else ([0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0])
        at, x, z = _at(outer, at), _along(outer, x), _along(outer, z)
    else:
        what, whose = name.split(", ", 1)
        f = text["camera"][whose]
        back, below = f["head"]
        if "stands_on" in f:
            top = f["stands_on"]
            way = [q - p for p, q in zip(top[:2], f["towards"])]
            ahead = [v / math.hypot(*way) for v in way]
            at, z = [top[0] + back * ahead[0], top[1] + back * ahead[1], top[2] + below], [*ahead, -math.tan(math.radians(f["down"]))]
        else:
            at, z = f["at"], [q - p for p, q in zip(f["at"], f["looks_at"])]
            ahead = [v / math.hypot(*z[:2]) for v in z[:2]]
        x = [z[1], -z[0], 0.0]
        if what == "camera head":
            at, x, z = [at[0] - back * ahead[0], at[1] - back * ahead[1], at[2] - below], [*ahead, 0.0], [0.0, 0.0, 1.0]
    z = [v / math.dist(z, [0, 0, 0]) for v in z]
    off = sum(p * q for p, q in zip(x, z))
    x = [p - off * q for p, q in zip(x, z)]
    x = [v / math.dist(x, [0, 0, 0]) for v in x]
    return at, x, [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]], z


def _along(frame, v):
    return [sum(v[k] * frame[k + 1][i] for k in range(3)) for i in range(3)]


def _at(frame, p):
    return pf.add(frame[0], _along(frame, p))


def _blunt(corners, off=1.5, keep=()):
    """An outline with its corners cut off, so that nothing is pointed, but for those in `keep`."""
    out = []
    for before, here, after in zip(corners[-1:] + corners[:-1], corners, corners[1:] + corners[:1]):
        if here in keep:
            out.append(here)
            continue
        for other in (before, after):
            k = off / math.dist(here, other)
            out.append([p + k * (q - p) for p, q in zip(here, other)])
    return out


def _bed(solid, lo, hi, k):
    """Break the four straight edges that lie on the bed: those of the box `lo` to `hi` at its low end along axis k."""
    i, j = [n for n in range(3) if n != k]
    up = [float(n == k) for n in range(3)]
    for n, along in ((i, j), (j, i)):
        for end, way in ((lo[n], 1.0), (hi[n], -1.0)):
            at = [(u + v) / 2 for u, v in zip(lo, hi)]
            at[n], at[k] = end, lo[k]
            pf.chamfer_edge(solid, at, [way * (m == n) for m in range(3)], up, BED, hi[along] - lo[along])


def _screw_hole(solid, at, into, sunk):
    """For a screw that holds a carrier: `at` on the face that lies on the metal, `into` the way it goes. Its head is `sunk` below the outside."""
    out = [-v for v in into]
    solid.cut_cyl(pf.add(at, into, 1), pf.add(at, out, UNDER_HEAD + 1), CLEAR)
    if sunk:
        solid.cut_cyl(pf.add(at, out, UNDER_HEAD), pf.add(at, out, UNDER_HEAD + sunk + 1), HEAD)


def _plate(x, y, z, r=CORNER):
    """A block that is printed lying on its side at the higher y: its edges along the way it is printed are round."""
    return pf.rounded([x[0], y[0], z[0]], [x[1], y[1], z[1]], 1, r)


def _back():
    d, (x, z), rear = BUNDLE["J2"] + 0.4, BORE, COLUMN_FRONT - TIED
    s = _plate(BACK["x"], (rear, COLUMN_FRONT), BACK["z"])
    _groove(s, 1, rear, COLUMN_FRONT, [x, 0.0, z], d)
    slot = x - d / 2 - HOLD_WEB
    _ties(s, 1, rear, 0, slot - HOLD_TIE[1], slot, z)
    return s


def shoulder():
    y, s, board = FRAME["y"], pf.Solid(), _place(BOARD_FRAME)
    on_board = lambda x, z, at: [_at(board, [x, z, 0.0])[0], at, _at(board, [x, z, 0.0])[2]]
    for foot, leg in zip(FEET, LEGS):
        s.add_solid(_plate(foot["x"], (DEEP[0], FEET_FACE), foot["z"]))
        s.add_solid(_plate(leg["x"], DEEP, (leg["z"][0], leg["deep"])))
        s.add_solid(_plate(leg["x"], y, leg["z"]))
    s.add_box([BAR["x"][0], DEEP[0], BAR["z"][0]], [BAR["x"][1], DEEP[1], BAR["z"][1]])
    s.add_solid(_plate(REST_EAR["x"], y, REST_EAR["z"]))
    (x0, x1), (z0, z1) = BOARD_BAR
    s.add_solid(pf.prism(_blunt([on_board(*q, y[0]) for q in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], CORNER), [0.0, 1.0, 0.0], y[1] - y[0]))
    s.add_solid(_back())
    s.cut_solid(pf.prism([on_board(*q, BOARD_BACK - 5.0) for q in ((-0.6, -5.0), (60.0, -5.0), (60.0, 55.0), (-0.6, 55.0))], [0.0, 1.0, 0.0], y[0] - BOARD_BACK + 5.0))        # the hold's corner under the board, where its pins stand out
    for q in BOARD_HOLES:
        x, _, z = on_board(*q, 0.0)
        s.add_cyl([x, y[0] + 1, z], [x, BOARD_BACK, z], BOSS)
        s.cut_cyl([x, BOARD_BACK - 1, z], [x, BOARD_BACK + TAP_DEEP, z], TAP)
    x, _, z = on_board(*BOARD_REST, 0.0)
    s.add_cyl([x, y[0] + 1, z], [x, BOARD_BACK, z], 6.0)
    for x, z in PADS:
        s.add_cyl([x, y[1] - 1, z], [x, PAD_TIP, z], PAD)
    for foot in FEET:
        x, z = foot["screw"]
        _screw_hole(s, [x, FEET_FACE, z], [0.0, 1.0, 0.0], FEET_FACE - DEEP[0] - UNDER_HEAD)
    return s


def hold_shoulder():
    p, d = HOLD_SHOULDER, BUNDLE["J1"] + 0.4
    x, (y0, y1), low, half, (left, right), rear = p["x"], p["y"], p["low"], p["half"], p["way"], p["rear"]
    middle = low + p["slot"][1] + p["web"] + d / 2
    s = pf.rounded([x - half, y0, low], [x + half, y1, middle - 0.4], 1, CORNER)
    edge = x + half                                         # the plate on the foot, from the ear to the wires' groove; it widens on a slope, as it is printed standing on the ear
    s.add_solid(pf.prism([[left, FEET_FACE + 0.6, low], [right, FEET_FACE + 0.6, low], [right, y1, low], [left, y1, low]], [0.0, 0.0, 1.0], p["plate"] - low))
    s.add_solid(pf.prism([[right - 1, y0 - (edge - right) - 1, low], [right, y0 - (edge - right), low], [edge, y0, low], [edge, y1, low], [right - 1, y1, low]], [0.0, 0.0, 1.0], p["plate"] - low))
    s.cut_solid(pf.prism([[left - 1, y1 + 1, low - 1], [x - half, y1 + 1, low - 1], [x - half, y0 - 1, low - 1], [left - 1, y0 - 1 - (x - half - left + 1), low - 1]], [0.0, 0.0, 1.0], 12.0))        # past the head of the screw beside it
    (e0, e1) = p["ear"]
    s.add_solid(pf.rounded([e0, rear, p["foot"]], [e1, rear + UNDER_HEAD, p["plate"]], 1, CORNER))
    s.add_box([left, rear, low], [e1, FEET_FACE + 0.6 + 0.5, p["plate"]])
    s.cut_solid(pf.prism([[edge - 2.7, y0 - 9, low - 0.1], [edge + 0.1, y0 - 9, low - 0.1], [edge + 0.1, y0 - 9, low + 2.7]], [0.0, 1.0, 0.0], y1 - y0 + 10))        # the foot rises towards its wall there
    _groove(s, 1, y0, y1, [x, 0.0, middle], d)
    _ties(s, 1, y1 - TIED, 2, low + p["slot"][0], low + p["slot"][1], x)
    high = middle - 0.4 - p["plate"] + 1                    # what would hang over the bed as it is printed goes at 45 degrees: the head's two horns, and the plate beside the ear
    s.cut_solid(pf.prism([[x - half - 1, y0 - 1, p["plate"]], [x - half - 1, y0, p["plate"]], [x - half - 1, y0 + high, p["plate"] + high], [x - half - 1, y0 - 1, p["plate"] + high]], [1.0, 0.0, 0.0], 2 * half + 2))
    s.cut_solid(pf.prism([[e1, FEET_FACE - 1, low - 1], [right + 1, FEET_FACE - 1, low - 1], [right + 1, FEET_FACE + 0.6 + right + 1 - e1, low - 1], [e1, FEET_FACE + 0.6, low - 1]], [0.0, 0.0, 1.0], p["plate"] - low + 2))
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, rear + UNDER_HEAD, sz], [0.0, 1.0, 0.0], 0.0)
    _bed(s, [e0, rear, p["foot"]], [e1, rear + 1, p["plate"]], 1)
    return s


def elbow():
    s = pf.Solid()
    x, thick = SOLE["x"], SOLE["thick"]
    for (z0, z1), (hole_x, hole_z) in zip(SOLES, ELBOW_HOLES):
        lo, hi = [x[0], FACE, z0], [x[1], FACE + thick, z1]
        sole = pf.rounded(lo, hi, 1, 2 * CORNER)
        _bed(sole, lo, hi, 1)
        s.add_solid(sole)
        s.add_solid(pf.rounded([POST["x"][0], FACE + 1, z0], [POST["x"][1], POST["top"], z1], 1, CORNER))
        s.add_cyl([hole_x, FACE + 1, hole_z], [hole_x, ELBOW_BACK, hole_z], BOSS)
        s.cut_cyl([hole_x, ELBOW_BACK - TAP_DEEP, hole_z], [hole_x, ELBOW_BACK + 1, hole_z], TAP)
    s.add_box([POST["x"][0], BRIDGE[0], SOLES[1][1] - 2], [POST["x"][1], BRIDGE[1], SOLES[0][0] + 2])
    for hole_x, hole_z in SOLE_SCREWS:
        _screw_hole(s, [hole_x, FACE, hole_z], [0.0, -1.0, 0.0], 0.0)
    return s


def slope():
    """The wedge's sloped face: the middle of the holes in it, the way down it towards the filament's inlet, and the way out of it towards the head."""
    a = math.radians(WEDGE_LEAN)
    along = [math.cos(a), 0.0, -math.sin(a)]
    return pf.add([0.0, 0.0, WEDGE_MIDDLE], along, -WEDGE_OUT), along, [math.sin(a), 0.0, math.cos(a)]


def on_slope(down, across, out=0.0):
    middle, along, up = slope()
    return pf.add(pf.add(pf.add(middle, along, down), [0.0, 1.0, 0.0], across), up, out)


def wedge_nuts():
    """The four that hold it: the middle of each one's foot, on the tool plate."""
    r, seats = pf.dims.TOOL_MOTOR
    return [[r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), pf.dims.TOOL_PLATE] for a in seats]


def wedge_inserts():
    """Where a head's plate is screwed on: the point on the slope and the way in. The first four are ours, the high two last; the others are the carriage's pattern."""
    inwards = [-v for v in slope()[2]]
    ours = [(on_slope(down, i * across), inwards) for down, across in (WEDGE_LOW, WEDGE_HIGH) for i in (1, -1)]
    return ours + [(on_slope(i * WEDGE_RAIL / 2, j * WEDGE_RAIL / 2), inwards) for i in (1, -1) for j in (1, -1)]


def _on_the_bed(x, y, r, low, high):
    """A block with round upright corners between two pairs of sides, the edge of the face it is printed on taken off: two crossed blocks with their ends cut off, and a cone at each corner."""
    s = pf.rounded([x[0], y[0], low + BED], [x[1], y[1], high], 2, r)
    middle = [sum(x) / 2, sum(y) / 2, low]
    for i, (a, b) in enumerate(((x, (y[0] + r, y[1] - r)), ((x[0] + r, x[1] - r), y))):
        limb = pf.Solid()
        limb.add_box([a[0], b[0], low], [a[1], b[1], low + 1])
        for end, w in zip((a, b)[i], (-1, 1)):
            at, way = list(middle), [0.0, 0.0, 0.0]
            at[i], way[i] = end, -w
            pf.chamfer_edge(limb, at, way, [0.0, 0.0, 1.0], BED, abs((b, a)[i][1] - (b, a)[i][0]) + 2)
        s.add_solid(limb)
    for u in (x[0] + r, x[1] - r):
        for v in (y[0] + r, y[1] - r):
            corner, ring = pf.Solid(), pf.Solid()
            corner.add_cyl([u, v, low], [u, v, low + 1], 2 * r)
            ring.add_cyl([u, v, low - 1], [u, v, low + BED], 2 * r + 4)
            under = min(1.0, (r - BED) / 2)
            ring.cut_cone([u, v, low - under], 2 * (r - BED - under), [u, v, low + BED], 2 * r)
            corner.cut_solid(ring)
            s.add_solid(corner)
    return s


def wedge_flare():
    """How the wedge grows out at its high end, below the slope: five planes at 45 degrees, each the way it looks and the height at which it begins there. They begin inside the round
    corners, so nothing hangs flatter, and as low as four walls round the high two inserts ask."""
    x, y, r = *WEDGE, WEDGE_CORNER
    inwards = [-v for v in slope()[2]]
    out = []
    for angle in (90.0, 135.0, 180.0, 225.0, 270.0):
        way = [math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0.0]
        begins = abs(way[0]) * (x - r) + abs(way[1]) * (y - r) + r * math.cos(math.radians(22.5))
        lowest = []
        for i in (1, -1):
            end = pf.add(on_slope(WEDGE_HIGH[0], i * WEDGE_HIGH[1]), inwards, INSERT_DEEP)
            down = [-w + v for w, v in zip([0.0, 0.0, 1.0], way)]           # what the round end of the plastic reaches out towards this plane
            over = sum(d * n for d, n in zip(down, inwards))
            reach = math.sqrt(sum(d * d for d in down) - over * over) * WEDGE_WALL
            lowest.append(end[2] - sum(p * w for p, w in zip(end, way)) - reach)
        out.append((way, begins, begins + min(lowest)))
    return out


def _finger():
    """The springy finger beside the wedge. Its points are given along the side of a holder's mouth, as the tool waits there, and out from the tool's axis."""
    f, foot, up, way = pf.dims.HOTEND_FINGER, pf.dims.TOOL_PLATE, (0.0, 0.0, 1.0), math.radians(pf.dims.HOTEND_FINGER["way"])
    u0, n0, *corner = pf.dims.HOTEND_FINGER_ROOT
    corner, place = tuple(corner), lambda u, n: (u * math.cos(way) - n * math.sin(way), u * math.sin(way) + n * math.cos(way))
    (u1, n1, r), out, (thick, thin), root = f["nose"], f["out"], f["thick"], f["root"]
    inner = lambda u: out - thick + (thick - thin) * (u - u0) / (u1 - u0)
    lie = lambda points: pf.prism([(*place(*p), foot) for p in points], up, f["high"])
    s = lie([(corner[0], out), (u1, out), (u1, inner(u1)), (u0, inner(u0)), (corner[0] + 4.0, inner(u0))])
    s.add_solid(lie([corner, (u0, n0), (u0, out - thick + 1.0), (corner[0] + 2.0, out - thick + 1.0)]))
    nose = [(*place(u1, n1 - r), foot + z) for z in (-1.0, 0.0, BED, f["high"])]
    s.cut_cyl((*place(u0, n0), foot - 1.0), (*place(u0, n0), foot + f["high"] + 1.0), 2 * root)
    s.cut_cone((*place(u0, n0), foot - 1.0), 2 * (root + BED + 1.0), (*place(u0, n0), foot + BED), 2 * root)
    for (a, b), into in (((corner[0], out), (u1, out)), -1.0), (((u0, inner(u0)), (u1, inner(u1))), 1.0):
        (p, q), long = (place(*a), place(*b)), math.dist(a, b)
        along = [(w - v) / long for v, w in zip(p, q)]
        pf.chamfer_edge(s, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, foot], [-into * along[1], into * along[0], 0.0], up, BED, long)
    s.add_cyl(nose[2], nose[3], 2 * r)
    tip = pf.Solid()
    tip.add_cyl(nose[1], nose[2], 2 * r)
    ring = pf.Solid()
    ring.add_cyl(nose[0], nose[2], 2 * r + 4)
    ring.cut_cone(nose[0], 2 * (r - BED - 1.0), nose[2], 2 * r)
    tip.cut_solid(ring)
    s.add_solid(tip)
    return s


def wedge():
    foot, (x, y) = pf.dims.TOOL_PLATE, WEDGE
    middle, along, up = slope()
    s, high = _on_the_bed((-x, x), (-y, y), WEDGE_CORNER, foot, foot + 45.0), pf.Solid()
    wide, end = WEDGE_HIGH[1] + WEDGE_WALL, on_slope(WEDGE_HIGH[0] - WEDGE_WALL, 0.0)
    high.add_solid(pf.rounded([end[0] - 20.0, -wide, foot + 1], [-x + 12.0, wide, foot + 45.0], 2, WEDGE_WALL))
    high.cut_slab(pf.add(end, along, -50.0), up, [0.0, 1.0, 0.0], 200.0, 200.0, 100.0)
    for i in (1, -1):                                       # no corner beside the high two inserts: there it would be the first thing on a hot plate when the nozzle leans
        way = [(i * v - a) / math.sqrt(2) for a, v in zip(along, (0.0, 1.0, 0.0))]
        level = [(i * v + a) / math.sqrt(2) for a, v in zip(along, (0.0, 1.0, 0.0))]
        high.cut_slab(pf.add(on_slope(WEDGE_HIGH[0], i * WEDGE_HIGH[1]), way, WEDGE_WALL + 50.0), up, level, 200.0, 200.0, 100.0)
    for way, begins, at in wedge_flare():
        hangs = [w / math.sqrt(2) for w in way[:2]] + [-1 / math.sqrt(2)]             # the way out of the plastic there
        high.cut_slab(pf.add([begins * way[0], begins * way[1], at], hangs, 50.0), [w / math.sqrt(2) for w in way[:2]] + [1 / math.sqrt(2)], [-way[1], way[0], 0.0], 300.0, 300.0, 100.0)
    s.add_solid(high)
    s.add_solid(_finger())
    s.cut_slab(pf.add(middle, up, 50.0), along, [0.0, 1.0, 0.0], 200.0, 200.0, 100.0)
    for a in wedge_nuts():
        s.cut_cyl(pf.add(a, [0, 0, 1.0], -1), pf.add(a, [0, 0, 1.0], WEDGE_FLOOR + 1), CLEAR)
        pf.bevel(s, a, [0.0, 0.0, -1.0], CLEAR, BED)
        r6 = WEDGE_NUT / math.sqrt(3)
        s.cut_solid(pf.prism([(a[0] + r6 * math.cos(math.radians(60 * n)), a[1] + r6 * math.sin(math.radians(60 * n)), foot + WEDGE_FLOOR) for n in range(6)], (0.0, 0.0, 1.0), 60.0))
    for i, (at, into) in enumerate(wedge_inserts()):
        pf.drill(s, at, into, INSERT_DEEP, INSERT)
        if i not in (2, 3):
            pf.drill(s, at, into, WEDGE_SCREW, CLEAR)
    return s


def orbiter_plate():
    wall, (x0, x1), (y0, y1) = WEDGE_WALL, *ORBITER_PAD
    wide = WEDGE_HIGH[1] + wall
    s, slim = _on_the_bed((WEDGE_HIGH[0] - wall, min(WING["x"][1], _over_a_holder())), (-wide, wide), wall, 0.0, ORBITER_SHELF), WEDGE_LOW[1] + wall
    s.add_solid(_on_the_bed((0.0, WEDGE_LOW[0] + wall), (-slim, slim), wall, 0.0, ORBITER_SHELF))         # slimmer at its low end, to go through a holder's mouth
    s.add_solid(pf.rounded([x0, y0, 1.0], [x1, y1, ORBITER], 2, CORNER))
    spans, edge, low = ORBITER_LID
    for a, b in spans:
        s.cut_box([a, y0 - 1.0, ORBITER - low], [b, edge, ORBITER + 1.0])
    _post(s, BOARD_POST)
    _post(s, BLOWER_POST)
    _tube_hold(s)
    for x, y in ((x, i * y) for x, y in (WEDGE_LOW, WEDGE_HIGH) for i in (1, -1)):
        s.cut_cyl([x, y, -1], [x, y, ORBITER_SHELF + 1], CLEAR)
        pf.bevel(s, [x, y, 0.0], [0.0, 0.0, -1.0], CLEAR, BED)
    for x in ORBITER_HOLES[0]:
        for y in ORBITER_HOLES[1]:
            seat = ORBITER_HEADS                            # it opens downwards, so two layers bridge it: first a slot is left, then a square, then the hole
            s.cut_cyl([x, y, -1], [x, y, seat], HEAD)
            pf.bevel(s, [x, y, 0.0], [0.0, 0.0, -1.0], HEAD, BED)
            s.cut_box([x - HEAD / 2 + 0.2, y - CLEAR / 2, seat - 1], [x + HEAD / 2 - 0.2, y + CLEAR / 2, seat + LAYER])
            s.cut_box([x - CLEAR / 2, y - CLEAR / 2, seat], [x + CLEAR / 2, y + CLEAR / 2, seat + 2 * LAYER])
            s.cut_cyl([x, y, seat], [x, y, ORBITER + 1], CLEAR)
    return s


def _tube_hold(s):
    """The post for the tube: a V along the slope, open upwards, and two ways for cable ties below it."""
    h, (x0, x1) = TUBE_HOLD, TUBE_HOLD["x"]
    floor, rim = h["axis"] - h["groove"] * math.sqrt(2), h["axis"] - h["rim"]
    s.add_solid(_on_the_bed((h["foot"], x1), (-h["y"], h["y"]), 2.0, 0.0, ORBITER_SHELF))
    post = pf.rounded([x0, -h["y"], 1.0], [x1, h["y"], rim], 2, 2.0)
    post.cut_solid(pf.prism([(x0 - 1.0, 0.0, floor), (x0 - 1.0, 20.0, floor + 20.0), (x0 - 1.0, -20.0, floor + 20.0)], (1.0, 0.0, 0.0), x1 - x0 + 2.0))
    (wide, high), low = h["slot"], math.floor((floor - h["under"]) / LAYER) * LAYER
    for x in h["ties"]:
        post.cut_box([x - wide / 2, -20.0, low], [x + wide / 2, 20.0, low + high])
    s.add_solid(post)
    (x, z), (wide, thick, _) = REAR_TIE, POST_TIE
    k, far = thick * math.sqrt(2), x1 + 1.0
    s.cut_box([x, -wide / 2, -1.0], [x + thick, wide / 2, z])
    s.cut_solid(pf.prism([(u, -wide / 2, v) for u, v in ((x, z - 0.01), (x + thick, z - 0.01), (far, z + far - x - thick), (far, z + far - x - thick + k), (x, z + k - thick))], (0.0, 1.0, 0.0), wide))


def _bridged_seat(s, x, y, seat, clear, head):
    """Above a head's seat that is printed in the air, z the way it grows: first a slot, then a square, then the hole."""
    s.cut_box([x - head / 2 + 0.2, y - clear / 2, seat - 1], [x + head / 2 - 0.2, y + clear / 2, seat + LAYER])
    s.cut_box([x - clear / 2, y - clear / 2, seat], [x + clear / 2, y + clear / 2, seat + 2 * LAYER])


def rapido_block():
    """Printed standing on its upper face. Round the hotend's heatsink it is a tube with a window for the fan on the motor's side and one for the air to leave on the other; both end in a roof at 45 degrees."""
    r, b, f = RAPIDO, RAPIDO_BLOCK, RAPIDO_FAN
    bed, low, top, bore = r["head"], r["low"], r["top"], r["body"] + 2 * r["free"]
    s, y1, half = _on_the_bed(b["x"], b["y"], 2.0, bed, low), b["wing"][1][1], f["hole"] / 2
    s.add_solid(_on_the_bed(*b["wing"], CORNER, bed, low))
    s.add_solid(pf.rounded([r["foot"][0], -ORBITER_HOLES[1][0] - INSERT / 2 - 2.0, top], [b["x"][1], -ORBITER_HOLES[1][1] + INSERT / 2 + 2.0, r["foot"][1]], 2, CORNER))
    fan = [(f["x"] + i * f["pitch"] / 2, f["z"] + j * f["pitch"] / 2) for i in (1, -1) for j in (1, -1)]
    for x, z in fan:                                                # round two of the fan's screws it goes up over the rest
        if z > f["z"]:
            s.add_cyl([x, y1 - f["deep"], z], [x, y1, z], TAP + 3.8)
    s.cut_cyl([0, 0, top], [0, 0, low + 1], bore)
    flat = half * (math.sqrt(2) - 1)
    for y0, reach in ((b["wing"][1][0] + 2.0, 50.0), (0.0, bore / 2 - 1.2)):           # behind the fan as wide as it is, on into the bore no wider than that
        window = pf.Solid()
        window.add_cyl([f["x"], y0, f["z"]], [f["x"], y1 + 1, f["z"]], f["hole"])
        window.add_solid(pf.prism([(f["x"] + i * u, y0, f["z"] + v) for i, u, v in ((-1, half / math.sqrt(2), half / math.sqrt(2)), (-1, flat, half), (1, flat, half), (1, half / math.sqrt(2), half / math.sqrt(2)))], (0.0, 1.0, 0.0), y1 + 1 - y0))
        window.cut_box([-50, -50, bed - 1], [50, 50, top])          # not into the plate over the hotend,
        for i in (1, -1):
            window.cut_box([i * reach, -50, -200], [i * 100, 50, 200])
        s.cut_solid(window)
    side = f["pitch"] / 2 - 3.6                                     # but between the fan's upper screws that one's edge slopes away from the fan
    s.cut_solid(pf.prism([(f["x"] - side, y1 - 6.0, top + 0.1), (f["x"] - side, y1 + 1.0, top + 0.1), (f["x"] - side, y1 + 1.0, top - 7.0)], (1.0, 0.0, 0.0), 2 * side))
    w, e, end = RAPIDO_OUT["half"], RAPIDO_OUT["end"], low - 1.2
    s.cut_solid(pf.prism([(x, b["y"][0] - 1, z) for x, z in ((-w, top), (w, top), (w, end - w + e), (e, end), (-e, end), (-w, end - w + e))], (0.0, 1.0, 0.0), 6.0))
    clear, head = b["m25"]
    for x, y in ((r["circle"] / 2, 0), (0, r["circle"] / 2), (-r["circle"] / 2, 0), (0, -r["circle"] / 2)):
        seat = top - b["under"]
        s.cut_cyl([x, y, bed - 1], [x, y, seat], head)
        _bridged_seat(s, x, y, seat, clear, head)
        s.cut_cyl([x, y, seat], [x, y, top + 1], clear)
    s.cut_cyl([0, 0, bed - 1], [0, 0, top + 1], b["collet"])
    for x, z in fan:
        s.cut_cyl([x, y1 + 1, z], [x, y1 - f["deep"], z], TAP)
    for x in ORBITER_HOLES[0]:
        for y in ORBITER_HOLES[1]:
            at = [b["x"][1], -y, -(ORBITER_TIP + x)]
            pf.drill(s, at, [-1.0, 0.0, 0.0], INSERT_DEEP, INSERT)
            pf.bevel(s, at, [1.0, 0.0, 0.0], INSERT, b["lead"])      # what the hot insert pushes up stays below the face that lies on the plate
    s.round_upright(2, CORNER)
    return s


def _over_a_holder():
    """How far down the slope a head's plate may reach out to the side: further down it would hang into a tool's holder."""
    middle, down, _ = slope()
    return (middle[2] - pf.dims.TOOL_PLATE - WING["over"]) / -down[2]


def _post(s, p):
    """A post on the plate's edge with two holes across the slope for screws that cut their thread, and a pad on the upper one for what has another thing between it and the lower."""
    (near, far), (x0, x1), x = p["y"], WING["x"], WING["screw"]
    way, r, top = math.copysign(1.0, far), 2.0, p["tie"] + POST_TIE[1] + POST_TIE[2]
    post = pf.Solid()
    post.add_solid(_on_the_bed((x0, x1), sorted((way * (WEDGE_LOW[1] - 1.0), far)), r, 0.0, ORBITER_SHELF))
    post.add_solid(pf.rounded([WING["post"], min(near, far), 1.0], [x1, max(near, far), top], 2, CORNER))
    post.add_solid(pf.rounded([x0, min(near, far), 1.0], [WING["post"] + CORNER, max(near, far), WING["thick"]], 2, CORNER))     # thicker, as far as the motor allows,
    inside = sorted((way * (ORBITER_PAD[1][1] - 1.0), way * (abs(near) + 1.0)))
    post.add_solid(pf.rounded([x0, inside[0], 1.0], [min(x1, WEDGE_LOW[0] - 3.9), inside[1], WING["thick"]], 2, CORNER))                    # and so it goes on into the thick part, beside the screw's head
    post.add_solid(pf.prism([(WING["web"], min(near, far) + 1.0, WING["thick"] - 0.1), (WING["post"] + 1.5, min(near, far) + 1.0, WING["thick"] - 0.1), (WING["post"] + 1.5, min(near, far) + 1.0, p["web"])],
                            [0.0, 1.0, 0.0], abs(far - near) - 2.0))
    if "foot" in p:
        (deep, high), over = p["foot"], WING["post"] + 1.5
        post.add_solid(pf.rounded([deep, min(near, far), 1.0], [over, max(near, far), high], 2, CORNER))
        post.add_solid(pf.prism([(u, min(near, far) + 1.0, v) for u, v in ((deep, high - 0.1), (over, high - 0.1), (over, high + over - deep))], [0.0, 1.0, 0.0], abs(far - near) - 2.0))
    if "bevel" in p:
        pf.chamfer_edge(post, [WING["post"], near, (WING["thick"] + top) / 2 + 1.0], [1.0, 0.0, 0.0], [0.0, way, 0.0], p["bevel"], top - WING["thick"] + 2.0)
    low, high = p["holes"]
    if "pad" in p:
        ends = [(far - way * 1.5, high - LEG / 2 - p["pad"] - 1.5), (far + way * p["pad"], high - LEG / 2), (far + way * p["pad"], high + LEG / 2), (far - way * 1.5, high + LEG / 2)]
        post.add_solid(pf.prism([(x - LEG / 2, y, h) for y, h in ends], [1.0, 0.0, 0.0], LEG))
        for i in (1, -1):
            pf.round_edge(post, [x + i * LEG / 2, far + way * p["pad"], high], [-i * 1.0, 0.0, 0.0], [0.0, -way, 0.0], CORNER, LEG)
    if "groove" in p:
        deep, z0, z1 = p["groove"]
        post.cut_solid(pf.prism([(x0 - 1.0, y, h) for y, h in ((far + way, z0 - deep - 1.0), (far - way * deep, z0), (far - way * deep, z1 - deep), (far + way, z1 + 1.0))], [1.0, 0.0, 0.0], x1 - x0 + 2.0))
        for u, i in ((WING["post"], 1.0), (x1, -1.0)):
            pf.round_edge(post, [u, far - way * deep, (z0 + z1 - deep) / 2], [i, 0.0, 0.0], [0.0, -way, 0.0], CORNER, z1 - deep - z0)
    for z, face in ((low, far), (high, far + way * p.get("pad", 0.0))):
        post.cut_cyl([x, face + way, z], [x, face - way * p["deep"], z], TAP)
        post.cut_cyl([x, face + way, z], [x, face - way * p.get("free", 0.0), z], CLEAR)
    middle = (near + far) / 2
    post.cut_box([x0, middle - POST_TIE[0] / 2, p["tie"]], [x1 + 1.0, middle + POST_TIE[0] / 2, p["tie"] + POST_TIE[1]])
    if way < 0:
        post.cut_box([ARM_TIE[0], ARM_TIE[1] - POST_TIE[0] / 2, -1.0], [ARM_TIE[0] + POST_TIE[1], ARM_TIE[1] + POST_TIE[0] / 2, WING["thick"] + 1.0])
    r = math.sqrt(0.5)                                      # its low corner would hang into a tool's holder: off at 45 degrees
    post.cut_slab([_over_a_holder() + 50.0 * r, 0.0, -50.0 * r], [r, 0.0, r], [0.0, 1.0, 0.0], 200.0, 200.0, 100.0)
    s.add_solid(post)


def _on_line(line, y, out=0.0):
    """z of one of the duct's long walls at y, moved out by `out`, square to it."""
    (a, b), (c, d) = line
    return b + (d - b) / (c - a) * (y - a) + out * math.hypot(c - a, d - b) / (c - a)


def orbiter_duct():
    """Printed lying on its flat side, x low: every wall then stands, and the side that narrows the mouth to the slot leans by 45 degrees."""
    (x0, x1), (y0, y1), (high, face), wall, end = BLOWER["mouth"], BLOWER["y"], BLOWER["z"], DUCT_WALL, DUCT_TOP[1][0]
    bed, back, lip, face = x0 - wall, y1 + DUCT_PLATE, y1 - DUCT_ROOM - wall, face + DUCT_CLEAR
    lie = lambda points, a, b: pf.prism([(a, y, z) for y, z in points], [1.0, 0.0, 0.0], b - a)
    box = lambda y, z: [(y[0], z[0]), (y[1], z[0]), (y[1], z[1]), (y[0], z[1])]
    meets = lambda out: lip + (face - _on_line(DUCT_LOW, lip, out)) / (_on_line(DUCT_LOW, lip + 1.0) - _on_line(DUCT_LOW, lip))        # where the wall over the print comes up to the rim

    def narrowed(solid, thick):
        """Without what lies beyond the side over the slot, `thick` out of it."""
        r, bend = math.sqrt(0.5), y1 + thick * (1 - math.sqrt(2))                       # where the leaning side meets the slot's
        solid.cut_slab([DUCT_HALF + thick + r * 100.0, bend, 0.0], [r, -r, 0.0], [0.0, 0.0, 1.0], 100.0, 200.0, 100.0)
        solid.cut_box([DUCT_HALF + thick, bend, -100.0], [100.0, 100.0, 100.0])
        return solid

    def on_bed(points, far):
        """The same with its edge on the bed taken off."""
        solid, middle = lie(points, bed, far), [sum(p[k] for p in points) / len(points) for k in (0, 1)]
        for p, q in zip(points, points[1:] + points[:1]):
            long = math.dist(p, q)
            into = [-(q[1] - p[1]) / long, (q[0] - p[0]) / long]
            if sum(v * (m - w) for v, m, w in zip(into, middle, p)) < 0:
                into = [-v for v in into]
            pf.chamfer_edge(solid, [bed, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2], [1.0, 0.0, 0.0], [0.0, *into], BED, long + 2.0)
        return solid

    outline = [(meets(wall), face), (end, _on_line(DUCT_LOW, end, wall)), (end, _on_line(DUCT_TOP, end, -wall)), (back, face)]
    s = narrowed(on_bed(_blunt(outline, 0.4, keep=(outline[0], outline[3])), x1 + wall), wall)
    under, before, behind = box((lip, back), (face, face + wall)), box((lip, lip + wall), (face - 6.0, face + wall)), box((y1, back), (high, face + wall))
    s.add_solid(on_bed(_blunt(under, 0.8, keep=[under[k] for k in (0, 1, 3)]), x1))                 # round the blower's outlet: under its end,
    s.add_solid(on_bed(_blunt(before, 0.4, keep=before[2:]), x1))                                   # before it
    s.add_solid(on_bed(_blunt(behind, 0.8, keep=behind[3:]), x1 + 1.2))                             # and between it and its post
    pf.chamfer_edge(s, [(bed + x1) / 2, lip, face + wall], [0.0, 1.0, 0.0], [0.0, 0.0, -1.0], 0.8, x1 - bed + 2.0)
    on = end + 1.0
    s.cut_solid(narrowed(lie([(y1, face - 1.0), (y1, face), (on, _on_line(DUCT_TOP, on)), (on, _on_line(DUCT_LOW, on)), (meets(0.0), face), (meets(0.0), face - 1.0)], x0, x1), 0.0))
    x, z = ORBITER + 24.4 - BLOWER_POST["holes"][0], -(WING["screw"] + ORBITER_TIP)
    s.cut_cyl([x, y1 - 1.0, z], [x, back + 1.0, z], CLEAR)
    return s


def _seat(frame, back, plate, low, reach=None):
    """A camera's four bosses, `back` = z of the board's back, `plate` = z of the face they stand on, `low` = y of the plate's lower end. `reach` = how far down the slope below a boss goes, if not as far as it is high. Then the screws' holes."""
    s, holes, high = pf.Solid(), [], back - plate
    for x in (-CAMERA_HOLES, CAMERA_HOLES):
        for y in (-CAMERA_HOLES, CAMERA_HOLES):
            out = 1.0 if x > 0 else -1.0
            a, b = sorted((x - out * BOSS_IN, x + out * BOSS_OUT))
            top, end = (y - BOSS_OUT, y + BOSS_IN) if y < 0 else (y - BOSS_IN, y + BOSS_OUT)
            long = reach or high
            slope = max(end, min(end + long, low))
            side = [[a, top, plate - 1], [a, top, back], [a, end, back], [a, slope, back - high * (slope - end) / long], [a, slope, plate - 1]]
            side = [p for k, p in enumerate(side) if k == 0 or math.dist(p, side[k - 1]) > 1e-6]
            s.add_solid(pf.prism([_at(frame, p) for p in side], frame[1], b - a))
            holes.append((_at(frame, [x, y, back + 1]), _at(frame, [x, y, back - 8.0])))
    return s, holes


def _looks(name):
    """A bench camera of arm/bought.toml in the frame of what it stands on: its own frame there, and how it looks: the sine and cosine of how far down."""
    (o, *axes), camera = _place(f"camera head, {name}"), _place(f"camera, {name}")
    turn = lambda v: [round(sum(p * q for p, q in zip(v, a)), 9) for a in axes]
    frame = (turn([p - q for p, q in zip(camera[0], o)]), *(turn(v) for v in camera[1:]))
    return frame, -frame[3][2], frame[3][0]


def front_post():
    frame, down, out = _looks("bench front")
    if abs(down) > 1e-6:
        raise RuntimeError("the front camera's post is drawn for a camera that looks level")
    f, half = FRONT, FRONT["column"]
    (x, y), high = f["foot"], frame[0][2] + f["low"]
    lo, hi = [-x, -y, 0.0], [x, y, f["thick"]]
    s = pf.rounded(lo, hi, 2, f["corner"])
    _bed(s, lo, hi, 2)
    s.add_solid(pf.rounded([-half, -half, 1.0], [half, half, high], 2, CORNER))
    wide, z = half + f["spread"], f["thick"]
    s.add_solid(pf.prism([[u, -half, w] for u, w in ((-wide, z), (wide, z), (half, z + f["spread"]), (-half, z + f["spread"]))], [0.0, 1.0, 0.0], 2 * half))
    s.add_solid(pf.prism([[-half, u, w] for u, w in ((-wide, z), (wide, z), (half, z + f["spread"]), (-half, z + f["spread"]))], [1.0, 0.0, 0.0], 2 * half))
    back = -CAMERA_BOARD
    face, lowest = back - SEAT_HIGH, SHOULDERS + SEAT - half
    if abs(frame[0][0] + face - half) > 1e-6:
        raise RuntimeError("the front camera's plate is to be flush with its column")
    plate = pf.prism([_at(frame, [u, v, face - SEAT_BACK]) for u, v in _blunt([[-SEAT, -SEAT], [SEAT, -SEAT], [SEAT, SHOULDERS], [half - 3.0, lowest + 3.0], [3.0 - half, lowest + 3.0], [-SEAT, SHOULDERS]])], frame[3], SEAT_BACK)      # its slopes end inside the column: a blunt corner beside it would hang too flat
    _usb(plate, frame, face)
    s.add_solid(plate)
    bosses, holes = _seat(frame, back, face, SHOULDERS)
    s.add_solid(bosses)
    for a, b in holes:
        s.cut_cyl(a, b, TAP_CAMERA)
    for u in (-f["screws"][0], f["screws"][0]):
        for v in (-f["screws"][1], f["screws"][1]):
            s.cut_cyl([u, v, -1.0], [u, v, f["thick"] + 1.0], WOOD_CLEAR)
    return s


def _usb(solid, frame, face):
    solid.cut_solid(pf.prism([_at(frame, [x, y, face - SEAT_BACK - 1]) for x, y in ((USB_WAY[0], -SEAT - 5), (USB_WAY[1], -SEAT - 5), (USB_WAY[1], USB_WAY[2]), (USB_WAY[0], USB_WAY[2]))], frame[3], SEAT_BACK + 2))


def plug_post():
    p, face = PLUG_POST, -41.0                              # y of the bracket's rear edge
    (x0, x1), (low, high), (t0, t1), (y0, y1), (screw, z) = p["x"], p["foot"], p["tongue"], p["y"], p["screw"]
    s = pf.rounded([x0, face - UNDER_HEAD, low], [x1, face, high], 0, 0.6)
    neck = [(face, p["under"]), (face - UNDER_HEAD, p["under"]), (y0, p["under"] + face - UNDER_HEAD - y0), (y0, high + 3.0), (y1, high + 3.0), (face, high)]
    s.add_solid(pf.prism([[t0, *q] for q in neck], [1.0, 0.0, 0.0], t1 - t0))
    s.add_solid(pf.rounded([t0, y0, high], [t1, y1, p["high"]], 0, CORNER))
    a, b, deep = p["tie"]
    s.cut_box([t0 - 1.0, y0 - 1.0, a], [t0 + deep, y1 + 1.0, b])
    s.cut_box([t1 - deep, y0 - 1.0, a], [t1 + 1.0, y1 + 1.0, b])
    _screw_hole(s, [screw, face, z], [0.0, 1.0, 0.0], 0.0)
    return s


def bracket():
    stalk, s = _place("camera stalk"), pf.Solid()
    turn = lambda v: [sum(p * q for p, q in zip(v, a)) for a in stalk[1:]]
    here = lambda name: (lambda f: (turn([p - q for p, q in zip(f[0], stalk[0])]), *(turn(a) for a in f[1:])))(_place(name))
    (x0, x1), (low, high), bed, end = STALK["wall"], STALK["z"], STALK["bed"], STALK["end"]
    camera, plate, foot = here("camera"), here("camera plate"), here("camera foot")
    # foot, riser and shelf, with a bevel along the wall's root, and three gussets on the printer's bed
    for outline, (z0, z1) in ((STALK_FOOT, STALK["foot"]), (STALK_SHELF, (low, high))):
        s.add_solid(pf.prism([[x, y, z0] for x, y in _blunt(outline, 0.8, keep=[STALK_FOOT[1]])], [0.0, 0.0, 1.0], z1 - z0))        # that corner lies on the bed and is blunt as it is
    for profile in STALK_RISER:
        s.add_solid(pf.prism([[x, bed, z] for x, z in profile], [0.0, -1.0, 0.0], bed + 25.0))
    s.add_solid(pf.prism([[x0 + 0.1, bed, high - 0.1], [x0 + 0.1, bed, high + 2.5], [x0 - 2.5, bed, high - 0.1]], [0.0, -1.0, 0.0], 34.0))
    for profile in STALK_GUSSET:
        s.add_solid(pf.prism([[x, bed, z] for x, z in profile], [0.0, -1.0, 0.0], 4.4))
    (_, z), (x, _), _ = STALK_GUSSET[0]                             # the one at the other end begins in the corner and grows out of it at 45 degrees, as nothing is under it
    far, k = pf.prism([[p, -18.8, q] for p, q in STALK_GUSSET[0]], [0.0, -1.0, 0.0], 5.2), math.sqrt(0.5)
    far.cut_solid(pf.prism([[x - k * (out + 10.0), y, z + k * (out - 10.0)] for out, y in ((-2.0, -16.8), (6.0, -25.1), (6.0, -10.0), (-2.0, -10.0))], [k, 0.0, k], 20.0))
    s.add_solid(far)
    (a, b), (y0, y1) = STALK_SLIT
    s.cut_box([a, y0, low - 1], [b, y1, high + 3])
    for a, b in STALK_WINDOW:
        s.cut_box(list(a), list(b))
    s.cut_solid(pf.prism([[x, y, -1.3] for x, y in STALK_ROOF], [0.0, 0.0, 1.0], 9.5))
    # the plate behind the head: its front meets the wall's at the fold
    out, up, half = plate[3], plate[1], SEAT_IN + SEAT_WALL
    corner = math.sqrt(2) * half                                    # the seat stands on its corner
    fold = (x0 - _at(plate, [0.0, 0.0, SEAT_FROM])[0]) / up[0]
    top = _at(plate, [fold, 0.0, SEAT_FROM])[2]
    s.add_solid(pf.prism([_at(plate, [u, v, SEAT_FROM - 4.5]) for u, v in ((fold, corner - fold), (corner - 1.0, 1.0), (corner - 1.0, -1.0), (0.0, -corner), (fold, -corner))], out, 4.5))
    y = plate[0][1] + corner - fold                                 # there the plate begins
    s.add_solid(pf.prism([[x0, *p] for p in ((bed, low), (bed, top - (bed - y)), (y, top), (end, top), (end, top - 5.0), (end + 5.0, low))], [1.0, 0.0, 0.0], x1 - x0))
    a, b, off = _at(plate, [fold + 1.8, 0.0, SEAT_FROM - 4.5]), _at(plate, [corner, 0.0, SEAT_FROM - 2.0]), [-9.0 * v for v in out]         # and the plate towards its upper end
    b = pf.add(b, [q - p for p, q in zip(a, b)])
    s.cut_solid(pf.prism([[p[0], 30.0, p[2]] for p in (a, b, pf.add(b, off), pf.add(a, off))], [0.0, -1.0, 0.0], 100.0))
    # the head's seat: three walls, open where its flat cable leaves. Two of them would begin in the air in the printer: so they start at the plate and gain height at 45 degrees
    ring = lambda q0, q1, z0, z1: pf.prism([_at(camera, [*p, z0]) for p in ((q0[0], q0[1]), (q1[0], q0[1]), (q1[0], q1[1]), (q0[0], q1[1]))], camera[3], z1 - z0)
    far, wide, z = SEAT_SCREW
    seat = ring((-half, -half), (half, half), SEAT_FROM - 2.0, SEAT_TO)
    seat.add_solid(ring((half - 1.0, -wide), (far, wide), SEAT_FROM, SEAT_TO))
    for lowest, a, b in ((corner, -3.0, 9.0), ((half - SEAT_IN) / math.sqrt(2), -12.0, -3.0)):
        seat.cut_solid(pf.prism([_at(plate, [a, *p]) for p in ((lowest, SEAT_FROM), (lowest - 9.0, SEAT_FROM + 9.0), (lowest + 9.0, SEAT_FROM + 9.0), (lowest + 9.0, SEAT_FROM))], up, b - a))
    seat.cut_solid(ring((-SEAT_IN, -half - 1.0), (SEAT_IN, SEAT_IN), SEAT_FROM, SEAT_TO + 1.0))
    s.add_solid(seat)
    s.cut_cyl(_at(camera, [far + 1.0, 0.0, z]), _at(camera, [0.0, 0.0, z]), TAP_M2)
    # what the camera's own board hangs on, under the shelf
    b = STALK["boss"]
    for x, y in WRIST_BOARD:
        foot_y = (bed, bed) if y > 0 else (y + 2.6, y + 2.7 + low - b)       # the two on the bed go down to it
        s.add_solid(pf.prism([[x - 2.5, y - 2.4, low + 0.1], [x - 2.5, y - 2.4, b], [x - 2.5, foot_y[0], b], [x - 2.5, foot_y[1], low + 0.1]], [1.0, 0.0, 0.0], 5.0))
        s.cut_cyl([x, y, b - 1.0], [x, y, b + 5.5], TAP_M2)
    for x, y in EAR_SCREWS:
        _screw_hole(s, _at(foot, [x, y, STALK["foot"][0]]), [0.0, 0.0, -1.0], 20.0)
    return s


def head():
    """On the mast. Its plate looks down so steeply that it is one strip with its foot; it is printed standing on its rear wall, the way the camera looks, level, upwards."""
    frame, down, out = _looks("bench mast")
    at = lambda y, z: (lambda p: (p[0], p[2]))(_at(frame, [0.0, y, z]))                          # x and z in the head's frame
    (x0, x1), (wall, top), face = HEAD_X, HEAD_REAR, -CAMERA_BOARD - SEAT_HIGH
    if out > down:
        raise RuntimeError("the mast's head is drawn for a camera that looks down by 45 degrees or more")
    back = face - SEAT_BACK
    on_face, on_back = (at(0.0, face)[0] - x1) / down, (at(0.0, back)[1] - HEAD_FOOT) / out      # y in the picture where the plate's face meets the foot's front, and its back the foot's top
    front, root = at(on_face, face), at(on_back, back)
    if front[1] < HEAD_FOOT or root[0] < HEAD_WAY / 2 - 1.0:
        raise RuntimeError("the mast's camera is too low or too near for its head")
    slab = lambda *corners: pf.prism([[x, -SEAT, z] for x, z in corners], [0.0, 1.0, 0.0], 2 * SEAT)
    s = pf.rounded([x0, -SEAT, 0.0], [x0 + wall, SEAT, top], 0, 2.0)
    _bed(s, [x0, -SEAT, 0.0], [x0 + wall, SEAT, top], 0)
    s.add_solid(slab((x0 + 1.0, 0.0), (x1, 0.0), (x1, HEAD_FOOT), (x0 + 1.0, HEAD_FOOT)))
    s.add_solid(slab((root[0], HEAD_FOOT - 2.0), (x1, HEAD_FOOT - 2.0), front, root))
    plate = slab(front, at(-SEAT, face), at(-SEAT, back), root)
    _usb(plate, frame, face)
    s.add_solid(plate)
    s.cut_cyl([0, 0, HEAD_FOOT], [0, 0, top + 40.0], HEAD_WAY)
    s.cut_cyl([0, 0, -1], [0, 0, HEAD_FOOT + 1], M8_CLEAR)
    r = M8_CLEAR / 2 * math.sqrt(0.5)                       # it lies as it is printed: its roof runs out to a point
    s.cut_solid(pf.prism([[r, -r, -1.0], [2 * r, 0.0, -1.0], [r, r, -1.0]], [0.0, 0.0, 1.0], HEAD_FOOT + 2.0))
    bosses, holes = _seat(frame, -CAMERA_BOARD, face, on_face, max(0.1, SEAT_HIGH * (down - out) / (down + out)))
    s.add_solid(bosses)
    for a, b in holes:
        s.cut_cyl(a, b, TAP_CAMERA)
    return s


def _in_a_groove(s, at, lean, axis, r, size, ties):
    """A post with a V along its top for a round thing of radius r, held by cable ties that go through the post under it. at = its middle on the bed; lean = how far the thing leans from y, as a tangent;
    size = the post along it and across; ties = where along it."""
    k = math.hypot(1.0, lean)
    along, across = [lean / k, 1.0 / k, 0.0], [1.0 / k, -lean / k, 0.0]
    (long, wide), floor, rim = size, axis - r * math.sqrt(2), axis - 0.6 * r
    post = pf.Solid()
    post.add_slab([*at, rim / 2], along, across, long, wide, rim)
    foot = pf.add([*at, floor], along, -long / 2 - 1.0)
    post.cut_solid(pf.prism([pf.add(pf.add(foot, across, w), [0.0, 0.0, 1.0], abs(w)) for w in (0.0, 20.0, -20.0)], along, long + 2.0))
    (tie, high, _), low = POST_TIE, math.floor((floor - 5.0) / LAYER) * LAYER
    for u in ties:
        post.cut_slab(pf.add([*at, low + high / 2], along, u), along, across, tie, wide + 2.0, high)
    s.add_solid(post)


def mast_bracket():
    b, w = MAST_BRACKET, MAST_BRACKET["web"]
    thick, (hx, hy), (foot, rest) = b["thick"], b["hub"], b["hub_d"]
    s = _on_the_bed(*b["bar"], 3.0, 0.0, thick)
    for part in ("spine", "arm"):
        s.add_solid(_on_the_bed(*b[part], 3.0, 0.0, thick))
    (x0, x1), low, (a0, a1) = b["spine"][0], b["bar"][1][0], b["arm"][1]
    for x, y, i, j in ((x0, low, -1, -1), (x1, low, 1, -1), (x0, a1, -1, 1)):                       # its inner corners are not sharp
        s.add_solid(pf.prism([(x - i, y - j, BED), (x + i * w, y - j, BED), (x + i * w, y, BED), (x, y + j * w, BED), (x - i, y + j * w, BED)], (0.0, 0.0, 1.0), thick - BED))
    hub, ring = pf.Solid(), pf.Solid()
    hub.add_cyl([hx, hy, 0.0], [hx, hy, thick], foot)
    ring.add_cyl([hx, hy, -1.0], [hx, hy, BED], foot + 4.0)
    ring.cut_cone([hx, hy, -1.0], foot - 2 * (BED + 1.0), [hx, hy, BED], foot)
    hub.cut_solid(ring)
    s.add_solid(hub)
    s.add_cyl([hx, hy, 1.0], [hx, hy, b["rest"]], rest)
    s.add_cyl([hx, hy, 1.0], [hx, hy, b["long"]], b["pin"])
    (at, up, half), r = b["lip"], b["pin"] / 2
    s.add_solid(pf.prism([(hx - half, hy + y, z) for y, z in ((r - 4.0, at - 4.0), (r - 2.0, at - 2.0), (r + up, at + up), (r + up, b["long"]), (r - 4.0, b["long"]))], (1.0, 0.0, 0.0), 2 * half))
    s.cut_cyl([hx, hy, -1.0], [hx, hy, b["long"] + 1.0], b["bore"])
    for at, lean, r, size, ties in (b["sleeve"], b["tube"]):
        _in_a_groove(s, at, lean, b["axis"], r, size, ties)
    for i in (1, -1):
        for j in (1, -1):
            at = [i * b["screws"][0], j * b["screws"][1], 0.0]
            s.cut_cyl(pf.add(at, [0, 0, 1.0], -1), pf.add(at, [0, 0, 1.0], thick + 1), CLEAR)
            pf.bevel(s, at, [0.0, 0.0, -1.0], CLEAR, BED)
    x, half, rows = b["plug"]
    (tie, slot, _) = POST_TIE
    for y in rows:
        for i in (1, -1):
            s.cut_box([x + i * half - slot / 2, y - tie / 2, -1.0], [x + i * half + slot / 2, y + tie / 2, thick + 1.0])
    s.round_upright(2, CORNER, within=([-1e3, -1e3, thick - 1.0], [1e3, 1e3, 1e3]))
    return s


def mast_strap():
    m = MAST_STRAP
    (half, deep), out, y = m["mast"], m["mast"][0] + m["cheek"], m["high"]
    lie = lambda x0, x1, z0, z1: pf.rounded([x0, -y, z0], [x1, y, z1], 1, CORNER)
    s = lie(-out, out, -deep - m["back"], -m["gap"])
    s.add_solid(lie(-m["wide"], m["wide"], -m["gap"] - m["flange"], -m["gap"]))
    s.cut_box([-half, -y - 1.0, -deep], [half, y + 1.0, 1.0])
    for i in (1, -1):
        for j in (1, -1):
            x, v = i * MAST_BRACKET["screws"][0], j * MAST_BRACKET["screws"][1]
            s.cut_cyl([x, v, 1.0], [x, v, -m["gap"] - m["flange"] - 1.0], CLEAR)
    _bed(s, [-out, -y, -deep - m["back"]], [out, y, -m["gap"]], 1)
    s.round_upright(1, CORNER)
    return s


def tray():
    lo, hi = zip(TRAY["x"], TRAY["y"], TRAY["z"])
    (x0, x1), (y0, y1), floor = KIT["x"], KIT["y"], hi[2]
    s = pf.rounded(list(lo), list(hi), 2, TRAY_CORNER)
    _bed(s, lo, hi, 2)
    near, far = RIM_AIR, RIM_AIR + RIM
    s.add_solid(pf.rounded([x0 - far, y0 - far, floor - 1], [x1 + far, y1 + far, RIM_TOP], 2, 2.0))
    s.cut_box([x0 - near, y0 - near, floor], [x1 + near, y1 + near, RIM_TOP + 1])
    s.cut_box([x0 - far - 1, y0 - far - 1, RIM_FRONT[1]], [x1 + far + 1, y0, RIM_TOP + 1])
    s.cut_box([x0 + RIM_FRONT[0], y0 - far - 1, floor], [x1 - RIM_FRONT[0], y0, RIM_TOP + 1])
    for ties, across in ((HUB_TIES, 0), (ISOLATOR_TIES, 1)):       # which way the ties go over what they hold: along x or along y
        rows, ends = (ties["y"], ties["x"]) if across == 0 else (ties["x"], ties["y"])
        half = [TIE_SLOT[1] / 2, TIE_SLOT[0] / 2]
        for row in rows:
            for low, high, a, b in [(-1.0, floor + 1, e, e) for e in ends] + [(-1.0, TIE_GROOVE, ends[0], ends[-1])]:
                p, q = [a - half[0], row - half[1]], [b + half[0], row + half[1]]
                s.cut_box([*(p if across == 0 else p[::-1]), low], [*(q if across == 0 else q[::-1]), high])
    (wall, edge), (y0, y1) = TRAY_FOOT["x"], TRAY_FOOT["y"]
    under, top = TONGUE["z"]
    foot_lo, foot_hi = [hi[0] - 2 * TRAY_CORNER, y0, 0.0], [edge, y1, floor]
    s.add_box(foot_lo, foot_hi)
    _bed(s, [hi[0], y0, 0.0], foot_hi, 2)
    s.add_box([wall, y0, 0.0 + BED], [edge, y1, top])
    s.add_solid(pf.rounded([wall, y0, under], [TONGUE["end"], y1, top], 2, 2.0))
    s.add_box([wall, y0, under], [wall + 4, y1, top])
    start, thick = TRAY_RIBS
    for y in (y0, (y0 + y1 - thick) / 2, y1 - thick):
        s.add_solid(pf.prism([[start, y, floor - 1], [wall + 1, y, floor - 1], [wall + 1, y, top], [wall, y, top]], [0.0, 1.0, 0.0], thick))
    for x, y in TONGUE_SCREWS:
        _screw_hole(s, [x, y, under], [0.0, 0.0, -1.0], 0.0)
    return s


def plug_plate():
    p = PLUG_PLATE
    lo, hi = zip(p["x"], p["y"], p["z"])
    s = pf.rounded(list(lo), list(hi), 2, 4.0)                  # printed as it lies, no support but the ties' short bridges
    s.add_solid(pf.rounded(list(lo), [p["wing"][0], p["wing"][1], hi[2]], 2, 4.0))
    for x, y, out in (tie for row in PLUG_ROWS for tie in row):
        half = TIE_SLOT[0] / 2, TIE_SLOT[1] / 2
        s.cut_box([x - half[0], y - out - half[1], lo[2] - 1], [x + half[0], y + out + half[1], lo[2] + TIE_GROOVE])
        for side in (-out, out):
            s.cut_box([x - half[0], y + side - half[1], lo[2] - 1], [x + half[0], y + side + half[1], hi[2] + 1])
    (x, y), d = PLUG_BENCH
    s.cut_cyl([x, y, lo[2] - 1], [x, y, hi[2] + 1], d)
    for x, y in p["screws"]:
        _screw_hole(s, [x, y, lo[2]], [0.0, 0.0, -1.0], 0.0)
    return s


def _tube(points, d):
    """What a bundle of wires takes along a line."""
    s = pf.Solid()
    for a, b in zip(points, points[1:]):
        more = [(v - u) / math.dist(a, b) * d * 0.05 for u, v in zip(a, b)]         # a little longer at both ends, or the outside of a bend keeps thin fins
        s.add_cyl([u - m for u, m in zip(a, more)], [v + m for v, m in zip(b, more)], d)
    return s


def _way(points, d, up):
    """The same and all that is above it, so that the wires can be laid in: to be cut out."""
    s = _tube(points, d)
    for a, b in zip(points, points[1:]):
        flat = [[a[0], -d / 2, a[2]], [b[0], -d / 2, b[2]], [b[0], -d / 2, up], [a[0], -d / 2, up]]
        if abs(a[0] - b[0]) > 0.05:
            s.add_solid(pf.prism(flat if a[0] < b[0] else flat[::-1], [0.0, 1.0, 0.0], d))
    return s


def _arc(centre, r, start, end, y=0.0):
    """Points on an arc in the plane y, angles in degrees from +x towards +z, every 10 or less."""
    n = max(1, math.ceil(abs(end - start) / 10.0))
    return [[centre[0] + r * math.cos(math.radians(start + (end - start) * i / n)), y, centre[1] + r * math.sin(math.radians(start + (end - start) * i / n))] for i in range(n + 1)]


def bench_trunk():
    p, d = TRUNK, BUNDLE["J1"] + 0.4
    (x0, x1), (y0, y1), slot, (y, z), low = p["x"], p["y"], p["slot"], p["wires"], PLATE
    s = pf.rounded([x0, y0, low], [x1, y1, low + UNDER_HEAD], 2, CORNER)                          # printed as it stands
    s.add_solid(pf.rounded([x0, slot, low], [x1, y1, z - 0.4], 2, CORNER))
    _bed(s, [x0, y0, low], [x1, y1, 0.0], 2)
    _groove(s, 0, x0, x1, [0.0, y, z], d)
    for x in p["ties"]:
        a, b = x - HOLD_TIE[0] / 2, x + HOLD_TIE[0] / 2
        s.cut_box([a, slot - HOLD_TIE[1], low - 1], [b, slot, z])                                 # down beside the wires and out under them: a slope turns the tie's tip
        s.cut_box([a, slot - 1, low - 1], [b, y1 + 1, low + HOLD_TIE[1]])
        s.cut_solid(pf.prism([[a, slot - 0.1, low + HOLD_TIE[1] - 0.1], [a, slot + 2.4, low + HOLD_TIE[1] - 0.1], [a, slot - 0.1, low + HOLD_TIE[1] + 2.4]], [1.0, 0.0, 0.0], HOLD_TIE[0]))
    for sx, sy in p["screws"]:
        _screw_hole(s, [sx, sy, low], [0.0, 0.0, -1.0], 0.0)
    return s


def bench_cables():
    p = CABLES
    (x0, x1), (y0, y1), low = p["x"], p["y"], PLATE
    s = pf.rounded([x0, y0, low], [x1, y1, p["deck"]], 2, CORNER)                                 # printed as it stands
    _bed(s, [x0, y0, low], [x1, y1, 0.0], 2)
    for x in p["ties"]:
        s.cut_box([x - HOLD_TIE[0] / 2, y0 - 1, p["under"]], [x + HOLD_TIE[0] / 2, y1 + 1, p["under"] + HOLD_TIE[1]])
    for sx, sy in p["screws"]:
        _screw_hole(s, [sx, sy, low], [0.0, 0.0, -1.0], 12.0)
    return s


def clamp_base():
    c, d, p, half = DIP, BUNDLE["J1"] + 0.8, CLAMP_BASE, CLAMP_BASE["half"]
    s = pf.Solid()
    s.add_cyl([0, 0, p["floor"]], [0, 0, p["top"]], p["d"])
    ring = pf.Solid()                                       # the edge on the printer's bed
    ring.add_cyl([0, 0, -1], [0, 0, BED], p["d"] + 2)
    ring.cut_cone([0, 0, -1], p["d"] - 2 * (BED + 1), [0, 0, BED], p["d"])
    s.cut_solid(ring)
    end, wide, ends = p["end"], p["foot"], c["over"][1] + c["r"]
    s.add_solid(pf.rounded([-wide, p["ear"][0], p["top"]], [wide, p["foot_to"], p["top"] + UNDER_HEAD], 2, 3.0))        # the tongue on the plate
    s.add_solid(pf.rounded([-p["ear"][2], p["ear"][0], p["top"]], [p["ear"][2], p["ear"][1], p["top"] + UNDER_HEAD], 2, 3.0))
    s.add_solid(pf.rounded([-half, end, p["top"]], [half, 0.0, ends - 1.0], 2, 2.0))                            # two low cheeks beside the wires
    front, back = p["column"]
    s.add_solid(pf.rounded([-half, front, p["floor"] + 1], [half, back, p["high"]], 2, CORNER))
    way = [[0.0, p["ear"][0] - 5, ends], [0.0, c["over"][0], ends]] + _arc(c["over"], c["r"], 90.0, 90.0 - c["angle"])[1:]
    way += _arc(c["under"], c["r"], 270.0 - c["angle"], 360.0)[1:]
    way = [q if q[0] == 0.0 and i < 2 else [0.0, q[0], q[2]] for i, q in enumerate(way)]
    s.cut_solid(_way(way, d, p["high"] + 1))
    s.cut_cyl([0, c["x"], c["under"][1] - 0.5], [0, c["x"], p["high"] + 1], d)
    s.cut_cone([0, c["x"], p["high"] - MOUTH], d, [0, c["x"], p["high"] + 0.5], d + 2 * MOUTH + 1)
    y = c["x"] + d / 2 + HOLD_WEB
    for z in p["ties"]:
        s.cut_box([-half - 1, y, z - HOLD_TIE[0] / 2], [half + 1, y + HOLD_TIE[1], z + HOLD_TIE[0] / 2])
    for y in p["round"]:                                    # a tie round the cheeks and all that lies in them: down through the tongue on both sides, and under it in a groove
        for x in (-half - HOLD_TIE[1], half):
            s.cut_box([x, y - HOLD_TIE[0] / 2, p["top"] - 1], [x + HOLD_TIE[1], y + HOLD_TIE[0] / 2, p["top"] + UNDER_HEAD + 1])
        s.cut_box([-half - HOLD_TIE[1], y - HOLD_TIE[0] / 2, p["top"] - 1], [half + HOLD_TIE[1], y + HOLD_TIE[0] / 2, p["top"] + 1.2])
    for x, y in CLAMP_EARS:
        _screw_hole(s, [x, y, p["top"]], [0.0, 0.0, -1.0], 0.0)
    return s


def saddle_way(on=5.0):
    """The middle of the wires over the saddle, from the joint's bore to `on` past its end."""
    p = SADDLE
    turn = math.atan2(1.0, p["rise"])
    low = p["corner"] - p["bend"] * math.tan(turn / 2)
    end = p["end"] + on
    return [[0.0, 0.0, low - 2.0], *_arc((p["bend"], low), p["bend"], 180.0, 180.0 - math.degrees(turn)), [end, 0.0, p["corner"] + p["rise"] * end]]


def saddle_shoulder():
    p, d = SADDLE, BUNDLE["J1"] + 0.4
    nose = d / 2 + 0.2
    s = pf.rounded([nose, -p["half"], p["floor"]], [p["end"], p["half"], p["top"]], 0, 1.0)
    s.add_solid(pf.rounded([p["first"], -p["out"], p["foot"]], [p["end"], p["out"], p["over"]], 0, 0.8))
    s.cut_solid(_way(saddle_way(), d, p["over"] + 1))
    s.cut_cone([p["end"] - MOUTH, 0, p["corner"] + p["rise"] * (p["end"] - MOUTH)], d, [p["end"] + 0.5, 0, p["corner"] + p["rise"] * (p["end"] + 0.5)], d + 2 * MOUTH + 1)
    for x, y in p["ears"]:
        _screw_hole(s, [x, y, p["foot"]], [0.0, 0.0, -1.0], 3.0)
    return s


def _ties(s, k, first, j, lo, hi, middle):
    """Slots for two ties: one behind the other along axis k from `first` on, `lo` to `hi` along axis j, and through the part along the third axis, round `middle`."""
    n = 3 - k - j
    for i in range(2):
        a, b = [0.0] * 3, [0.0] * 3
        a[k], b[k] = first + END_WALL + i * TIE_PITCH, first + END_WALL + i * TIE_PITCH + HOLD_TIE[0]
        a[j], b[j], a[n], b[n] = lo, hi, middle - 20, middle + 20
        s.cut_box(a, b)


def _groove(s, k, lo, hi, at, d, mouth=None):
    """For a bundle along axis k from `lo` to `hi`, its middle at `at`: with both ends bevelled. `mouth` = (the axis, the way) it is open to, if that is to the side: its upper
    lip then rises at 45 degrees from where the round one would hang."""
    if mouth:
        (j, way), n = mouth, d / 2 / math.sqrt(2)
        corners = [(-n, 0.0), (d, 0.0), (d, 2 * n + d), (-n, n)]
        s.cut_solid(pf.prism([[at[i] + (way * u if i == j else 0.0) + (w if i == 2 else 0.0) if i != k else lo - 1 for i in range(3)] for u, w in corners], [float(i == k) for i in range(3)], hi - lo + 2))
    a, b = list(at), list(at)
    a[k], b[k] = lo - 1, hi + 1
    s.cut_cyl(a, b, d)
    for end, out in ((lo, -1.0), (hi, 1.0)):
        a[k], b[k] = end - out * MOUTH, end + out * 0.5
        s.cut_cone(a, d, b, d + 2 * MOUTH + 1)


def clamp_elbow():
    p, d = ELBOW, BUNDLE["J3"] + 0.4
    x, y0, z, face, bed = p["x"], p["y"], p["z"], p["face"], p["bed"]
    slot = x - d / 2 - HOLD_WEB - HOLD_TIE[1]
    back, (px0, px1), (by, bz) = slot - 2.5, p["post"], p["beam"]
    s = pf.rounded([p["foot"][0], face, bed], [px1, face + UNDER_HEAD, p["foot"][1]], 1, 2.0)     # printed lying on the side at `bed`
    s.add_solid(pf.rounded([px0, face, bed], [px1, by, p["low"]], 2, 1.0))
    s.add_solid(pf.rounded([px0, y0, bed], [slot - 0.1, by, bz], 2, 1.0))
    s.cut_box([px0 - 1, y0 - 1, p["low"]], [x - 36, by + 1, bz + 1])                             # the wires come up over it here
    s.add_solid(pf.rounded([back, y0, bed], [x - 0.4, y0 + TIED, z + HALF], 2, 1.0))
    s.cut_solid(pf.prism([[slot, y0 - 1, bed - 1], [x + 9, y0 - 1, bed - 1], [x + 9, y0 - 1, p["plugs"] + x + 9 - slot], [slot, y0 - 1, p["plugs"]]], [0.0, 1.0, 0.0], TIED + 2))   # there J3's plugs come out
    _groove(s, 1, y0, y0 + TIED, [x, 0.0, z], d, (0, 1.0))
    _ties(s, 1, y0, 0, slot, slot + HOLD_TIE[1], z)
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, -1.0, 0.0], 0.0)
    return s


def clamp_upper_arm():
    p, d = UPPER_ARM, BUNDLE["J2"] + 0.4
    (x0, x), y, z, face = p["x"], p["y"], p["z"], p["face"]
    lo, hi = [x0, face, p["foot"][0]], [x + TIED, face + UNDER_HEAD, p["foot"][1]]
    s = pf.rounded(lo, hi, 1, 2.0)                                                                # printed standing on this foot
    s.add_solid(pf.rounded([x, face, z - p["half"]], [x + TIED, y - 0.4, z + p["half"]], 1, 1.0))
    _groove(s, 0, x, x + TIED, [0.0, y, z], d)
    low = y - d / 2 - HOLD_WEB
    _ties(s, 0, x, 1, face + UNDER_HEAD, low, z)
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, -1.0, 0.0], 0.0)
    _bed(s, lo, hi, 1)
    return s


def clamp_forearm():
    p, d = FOREARM, BUNDLE["J3"] + 0.4
    x0, y, z, face = p["x"], p["y"], p["z"], p["face"]
    s = pf.rounded([x0, face - UNDER_HEAD, p["bed"]], [p["to"], face, p["high"]], 1, 2.0)         # against the forearm; printed standing on this foot
    s.add_solid(pf.rounded([x0, y + 0.4, z - p["half"]], [x0 + TIED, face, z + p["half"]], 1, 1.0))
    _groove(s, 0, x0, x0 + TIED, [0.0, y, z], d)
    _ties(s, 0, x0, 1, y + d / 2 + HOLD_WEB, y + d / 2 + HOLD_WEB + HOLD_TIE[1], z)
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, 1.0, 0.0], 12.0)
    return s


def clamp_j4():
    """In a frame of its own (arm/bought.toml, "behind J4"): x along the joint's axis towards the wrist, y out from it to the arm. Printed lying on the arm's back, so -y is up."""
    p, d, c = BEHIND_J4, BUNDLE["J4"] + 0.4, CORNER
    (x0, wall), (r0, r1), (w0, w1, w2), half = p["x"], p["r"], p["w"], p["half"]
    near = x0 + TIED + p["root"]
    flat = lambda corners, low, high: pf.prism([[x, y, low] for x, y in corners], [0.0, 0.0, 1.0], high - low)
    s = flat([(wall - p["thick"], r0), (wall, r0), (wall, r1 - c), (wall - c, r1), (wall - p["thick"], r1)], w0, w2)       # against the wall
    s.add_solid(flat([(x0 + TIED, r0), (wall - 1.0, r0), (wall - 1.0, r1), (x0 + TIED, r1)], w0, w1))               # the arm
    s.add_solid(flat([(x0, r0), (near, r0), (near, r1), (x0 + c, r1), (x0, r1 - c)], w0, w1))                       # the corner, a slope into it, and the column: beside the arm the key goes past it
    s.add_solid(flat([(x0 + TIED - 0.5, r0 - p["root"] - 0.5), (near, r0), (near, r0 + 0.5), (x0 + TIED - 0.5, r0 + 0.5)], w0, w1))
    s.add_box([x0, 0.5, w0], [x0 + TIED, r0 + 0.5, w1])
    s.add_box([x0, 0.5, w1 - 1.0], [x0 + TIED, r0 - 1.0, half])
    s.cut_solid(pf.prism([[x0 - 1, r0, w1], [x0 - 1, r0 - 1.0, w1], [x0 - 1, r0 - 2.0 - half + w1, half + 1.0], [x0 - 1, r0, half + 1.0]], [1.0, 0.0, 0.0], TIED + 2))       # the head begins on a slope: it is printed lying on the arm's back
    low = d / 2 + HOLD_WEB + 0.1                                                                                     # so that all of it lies on the printer's layers
    s.cut_box([x0 - 1, -1.0, w0 - 1], [x0 + TIED + 1, low + HOLD_TIE[1] + 2.4, -half])                              # as thin round the ties as on the other side
    _groove(s, 0, x0, x0 + TIED, [0.0, 0.0, 0.0], d)
    _ties(s, 0, x0, 1, low, low + HOLD_TIE[1], 0.0)
    lane = x0 + TIED - END_WALL
    for r in p["plug_tie"]:
        s.cut_box([lane - HOLD_TIE[0], r, w0 - 1], [lane, r + HOLD_TIE[1], half + 1])
    for z in p["screws"]:
        _screw_hole(s, [wall, p["screws_r"], z], [1.0, 0.0, 0.0], 130.0)
    return s


def clamp_wrist():
    p, d = WRIST, BUNDLE["J5"] + 0.4
    (x0, x1), y, z, face, bed, end, half = p["x"], p["y"], p["z"], p["face"], p["bed"], p["end"], p["half"]
    s = pf.rounded([x0, p["deep"], bed], [p["back"], face, p["high"]], 2, 0.8)                    # a narrow back beside the wires, which are laid in from the side
    s.add_solid(pf.rounded([x0, face - UNDER_HEAD, p["high"] - 8.0], [x1, face, p["high"]], 1, 2.0))
    out, under = x1 - p["back"], p["high"] - 8.0                                                  # and a slope under that ear
    s.add_solid(pf.prism([[p["back"] - 0.5, face - UNDER_HEAD, under + 1], [x1 - 1, face - UNDER_HEAD, under + 1], [x1 - 1, face - UNDER_HEAD, under - 1], [p["back"], face - UNDER_HEAD, under - out], [p["back"] - 0.5, face - UNDER_HEAD, under - out]],
                         [0.0, 1.0, 0.0], UNDER_HEAD))
    s.add_solid(pf.rounded([x0, y - half, bed], [x1, face, p["low"]], 2, 1.0))                     # past J5's motor, below the wires. The lower screw's key goes through its whole length
    s.add_solid(pf.rounded([x0, y - half, bed], [end, y + half, p["low"]], 2, 1.0))
    s.add_solid(pf.rounded([end - TIED, y - half, bed], [end, y + half, z - 0.4], 2, 1.0))
    _groove(s, 0, end - TIED, end, [0.0, y, z], d)
    low = z - d / 2 - HOLD_WEB
    _ties(s, 0, end - TIED, 2, low - HOLD_TIE[1], low, y)
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, 1.0, 0.0], 80.0)
    return s


def cradle_wrist():
    p, d = CRADLE, BUNDLE["J5"] + 0.4
    x, z, face, arch = p["x"], p["z"], p["face"], p["arch"]
    slot, ex = x + d / 2 + HOLD_WEB, p["screws"][0][0]
    back, y0 = slot + HOLD_TIE[1] + 2.5, p["end"] - TIED
    s = pf.Solid()                                                                               # printed standing on `face`
    for _, sz in p["screws"]:
        s.add_solid(pf.rounded([ex - 4, face, sz - 4], [ex + 4, face + UNDER_HEAD, sz + 4], 1, 1.5))
    s.add_solid(pf.rounded([ex - 3, face, z - p["half"] - 0.5], [ex + 4, p["top"], z + p["half"] + 0.5], 1, 0.5))
    s.cut_box([ex - 9, face - 1, z - p["half"]], [ex + 9, arch, z + p["half"]])
    s.add_solid(pf.rounded([x + 0.4, arch, z - HALF], [back, p["end"], z + HALF], 1, 1.0))
    s.cut_solid(pf.prism([[x - 6, arch, z - 9], [x + 8, arch, z - 9], [x + d / 2, y0 + 0.5, z - 9], [x - 6, y0 + 0.5, z - 9]], [0.0, 0.0, 1.0], 18.0))    # they come off the metal on a slant, still half flat
    _groove(s, 1, y0, p["end"], [x, 0.0, z], d)
    _ties(s, 1, y0, 0, slot, slot + HOLD_TIE[1], z)
    (out, low, under, over, tip), wall = p["finger"], slot + HOLD_TIE[1]
    s.add_solid(pf.rounded([wall, y0, low], [out, p["end"], over], 1, 1.0))
    s.add_solid(pf.prism([[wall - 1, y0 + 0.5, low], [out, y0 + 0.5, low], [out, y0, low], [out - y0 + p["top"], p["top"], low], [wall - 1, p["top"], low]],
                         [0.0, 0.0, 1.0], over - low))                                       # it stands on the arch, on a slope
    s.add_solid(pf.rounded([wall, y0, under], [out, tip, over], 1, 1.0))
    s.cut_box([wall - 1, p["plug_tie"] - HOLD_TIE[0], under - 1], [out + 1, p["plug_tie"], under + 1.2])       # for the tie's band, so that it stays off the wires below
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, -1.0, 0.0], 12.0)
    return s


def strap_wrist():
    p = STRAP_WRIST
    x, (y0, y1), (z0, z1), m, top = p["x"], p["y"], p["z"], p["middle"], p["x"] + p["plate"]
    (thin, wide), (back, root) = p["tongue"], p["root"]
    s = pf.rounded([x, y0, z0], [x + p["thick"], y1, z1], 0, 2.0)                                  # printed lying on the metal's side; three layers go over the wires
    s.cut_box([x - 1, y0 - 1, m - p["half"]], [x + p["way"], y1 + 1, m + p["half"]])
    s.cut_box([x - 1, p["arch"], m - p["half"]], [x + 9, y1 + 1, m + p["half"]])
    s.cut_box([x - 1, y1 - 9.0, m - p["half"]], [x + 9, y1, m + p["half"]])
    s.add_box([x, back, m - p["half"] - 1], [top, root, m + p["half"] + 1])
    s.add_solid(pf.rounded([x, root - 1.0, m - wide], [top, p["tip"], m + wide], 0, 0.5))
    for y in p["ties"]:
        s.cut_box([x - 1, y - HOLD_TIE[0], m - 9], [x + p["band"], y, m + 9])
    for a, b in ((m - 9, m - thin), (m + thin, m + 9)):
        s.cut_box([x - 1, p["ties"][-1] - HOLD_TIE[0], a], [x + 9, p["ties"][0], b])
    for y, way in ((p["tip"], -1.0), (back, 1.0)):                                                 # no edge where the wires come onto it, nor where they leave
        s.cut_solid(pf.prism([[top - 0.8, y - 0.1 * way, m - p["half"]], [top + 0.1, y + 0.8 * way, m - p["half"]], [top + 0.1, y - 0.1 * way, m - p["half"]]], [0.0, 0.0, 1.0], 2 * p["half"]))
    for sy, sz in p["screws"]:
        s.cut_cyl([x - 1, sy, sz], [x + 9, sy, sz], CLEAR)
        s.cut_cyl([x + p["under"], sy, sz], [x + 9, sy, sz], HEAD + 0.4)
    return s


def mark_plug(name):
    """Drawn from the sensor's hole: along it into the metal, and towards the ear's screw."""
    import mounts
    p, joint = MARK_PLUG, pf.joints()[name]
    k = pf.plane(joint["axis"])[0]
    row, = [m for m in mounts.MOUNTS if m[1] == [f"mark's sensor, {name}, ear"]]
    screw, into = list(row[6][0]), [float(v) for v in row[5]]
    at = pf.mark_at(joint, screw[k], True)
    deep = pf.dims.MARK_DEEP[name]
    way = [b - a for a, b in zip(at, screw)]
    far = math.hypot(*way)
    way = [v / far for v in way]
    side = [into[1] * way[2] - into[2] * way[1], into[2] * way[0] - into[0] * way[2], into[0] * way[1] - into[1] * way[0]]
    put = lambda u, v, w: [q + u * a + v * b + w * c for q, a, b, c in zip(at, way, side, into)]     # towards the screw, across, into the metal
    s = pf.Solid()

    def block(u, v, w):
        s.add_slab(put(sum(u) / 2, sum(v) / 2, sum(w) / 2), way, into, u[1] - u[0], w[1] - w[0], v[1] - v[0])
    top, half = -p["over"], p["ear"] / 2
    tip = deep - p["sensor"][2]                             # the rod's end under the sensor
    s.add_cyl(put(0, 0, top - p["neck"]), put(0, 0, tip + p["seat"]), p["d"])
    s.add_cyl(put(0, 0, top - p["neck"]), put(0, 0, top), 2 * half)
    block((0.0, far), (-half, half), (top - p["neck"], top))
    s.add_cyl(put(far, 0, top - p["neck"]), put(far, 0, top), 2 * half)
    s.add_cyl(put(far, 0, -UNDER_HEAD), put(far, 0, top), 2 * half)
    long, wide, _ = p["sensor"]                             # it lies in a shallow seat, its legs to the side away from the screw
    s.cut_slab(put(-p["d"] / 2, 0, tip + 10), way, into, p["d"] + wide + 0.2, 20.0, long + 0.2)
    s.cut_slab(put(-p["d"] / 2, 0, (tip + top) / 2), way, into, 2 * p["groove"][1], tip - top + 20.0, p["groove"][0])
    s.cut_cyl(put(far, 0, 1), put(far, 0, -UNDER_HEAD - 1), CLEAR)
    return s


def board_tray():
    p = BOARD_TRAY
    z0, floor, top = PLATE, PLATE + p["floor"], p["top"]
    s = pf.rounded([*p["floors"][0][0], z0], [*p["floors"][0][1], floor], 2, 4.0)
    for a, b in p["floors"][1:]:
        s.add_solid(pf.rounded([*a, z0], [*b, floor], 2, 4.0))
    for outline in p["round"]:
        s.add_solid(pf.prism([[x, y, z0] for x, y in outline], [0.0, 0.0, 1.0], p["floor"]))
    for a, b in p["open"]:
        s.cut_solid(pf.rounded([*a, z0 - 1], [*b, floor + 1], 2, 4.0))
    for (x, y), d in zip(p["screws"], p["under"]):
        s.add_cyl([x, y, z0], [x, y, z0 + UNDER_HEAD], d)
    for (x, y), d in [(q, BOSS) for q in p["holes"]] + [(q, 6.0) for q in p["rests"]]:
        s.add_cyl([x, y, z0], [x, y, top], d)
    for x, y in p["holes"]:
        s.cut_cyl([x, y, z0 - 1], [x, y, top + 1], TAP)
    for x, y in p["screws"]:
        _screw_hole(s, [x, y, z0], [0.0, 0.0, -1.0], 0.0)
    _bed(s, [*(min(a[k] for a, _ in p["floors"]) for k in (0, 1)), z0], [*(max(b[k] for _, b in p["floors"]) for k in (0, 1)), floor], 2)
    return s


def spacer(high):
    """Chamfered below, where it stands on the metal: what is squeezed out of the first layer would come near a board's copper."""
    s = pf.Solid()
    s.add_cyl([0, 0, 0], [0, 0, high], BOSS)
    s.cut_cyl([0, 0, -1], [0, 0, high + 1], CLEAR)
    ring = pf.Solid()
    ring.add_box([-BOSS, -BOSS, -1], [BOSS, BOSS, BED])
    ring.cut_cone([0, 0, -1], BOSS - 2 * (BED + 1), [0, 0, BED], BOSS)
    s.cut_solid(ring)
    return s


MAKE = {"T board carrier shoulder": shoulder, "T board carrier elbow": elbow, "hotend wedge": wedge, "Orbiter plate": orbiter_plate, "Orbiter duct": orbiter_duct, "Rapido block": rapido_block, 
        "camera bracket": bracket, "camera head mast": head, "mast bracket": mast_bracket, "mast strap": mast_strap, "camera post front": front_post, "camera plug post": plug_post, "Jetson tray": tray, "plug plate": plug_plate, "wire clamp bench trunk": bench_trunk, "wire clamp bench cables": bench_cables, "wire clamp base": clamp_base, "wire saddle shoulder": saddle_shoulder, "wire clamp shoulder": hold_shoulder,
        "wire clamp elbow": clamp_elbow, "wire clamp upper arm": clamp_upper_arm, "wire clamp forearm": clamp_forearm, "wire clamp behind J4": clamp_j4, "wire clamp wrist": clamp_wrist, "wire cradle wrist": cradle_wrist, 
        "wire strap wrist": strap_wrist, "mark plug J1": lambda: mark_plug("J1"), "mark plug J2": lambda: mark_plug("J2"), "mark plug J3": lambda: mark_plug("J3"), "board tray base": board_tray, "board spacer 8": lambda: spacer(8.0), "board spacer 10": lambda: spacer(10.0)}
UNDER = {"board spacer 8": "forearm board", "board spacer 10": "control board"}         # which board stands on it
