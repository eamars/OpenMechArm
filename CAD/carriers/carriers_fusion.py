"""What carries our own boards and the cameras, all printed: for the boards a carrier behind the shoulder joint, one on the upper arm, a holder on the hotend tool
and two kinds of spacer; for the cameras the wrist's bracket and the two low ones' posts.

Drawn without Fusion: python CAD/trials/trials.py draw writes the STEP files. python CAD/carriers/try_carriers.py checks them against the real boards,
wires, screws and skin, and bends them. arm/bought.toml has a plain box for every limb of them, for whatever moves past.

Frame, in mm: the carriers lie in the arm's own frame, zero pose; the hotend's holder in the nozzle's and
the wrist camera's bracket in that camera's (arm/bought.toml). A spacer stands on z = 0.

  T board carrier shoulder   on the rear edge of the shoulder bracket's foot, three screws. A foot, on it a low wall that keeps the wires against the joint's
                             back, and a column behind each of the board's two screws; one of them goes on up to a hold at the joint's bore. A cable tie at
                             the wall and two at the hold keep the wires. Printed standing on its foot, as it stands on the arm: what stands out leans
                             out at 45 degrees, so it needs no support, but a brim
  T board carrier elbow      on four threads of the upper arm's outer face: a bridge over the wires. Printed lying on its feet, so its layers lie flat on the
                             arm; between the two columns it bridges 17 mm
  hotend board holder        on the cooling fan's face, under the heads of its two upper screws: a flat bar past the board's edge, which leaves the fan's inlet
                             open, and a leg behind each of the board's two screws. A tie goes through the groove below the bar and holds the wires that
                             cross on it. Printed lying on the face that touches the fan
  hotend wedge               on the hotend's tool plate, in the tool's frame: tool face z = 0, z out of it, x to the wrist camera. It leans the printhead by 25 degrees. Four M3 x 10 through
                             the plate's back, in the holes of the gripper's motor, into lock nuts, which drop into their pockets from the slope. A printed plate, one for each kind of
                             head, goes on the slope and covers them; its screws sit in threaded inserts. Printed standing on its foot (docs/developments_plans/ADR-007-hotend_feed)
  Orbiter plate              between that wedge and an Orbiter v3.5, in a frame of its own: z = 0 lies on the slope, z out of it, x down it from the flange's axis. The head's four
                             M3 x 10 come through it from behind and the wedge then stands 0.4 behind them; four more in the wedge's inserts hold it, all in reach with the head on.
                             Printed lying on the face that goes on the wedge
  camera post open side,     on the middle of the base plate's side edges, two screws each: foot, column, and a plate that looks where the camera is to look.
  .. upper arm's side        Printed standing, with a brim
  camera bracket             on the ear of the tool flange, two screws: a plate behind the camera and a foot, one strip with a bend in it. Printed standing on
                             the plate's lower edge, the picture's height upright: so every wall stands, and the layers run along the bend. The camera's wires come up through
                             the slot in the foot
  Jetson tray                on the bench behind the base plate, for the arm's computer, its USB hub and the isolator, so that none of their metal meets the
                             arm's. A floor; low rims round the kit, open where its sockets are; slots for cable ties under hub and isolator, whatever their size
                             (the hub up to 110 x 45 x 20); and a tongue on the base plate, two screws. Printed lying, with support from the bed under the tongue
  plug plate                 on the base plate's rear corner, two screws: on it lie the three plug pairs where the wrist's and the shoulder's cameras' own cables end
  wire clamp bench trunk     on the base plate beside the control board, two screws: the arm's thick wires lie in its groove, the power box's signals on top of them, two ties round
                             both. Pulling at the bench's cables ends here
  wire clamp bench cables    the same for the thin cables that plug into the control board: they lie side by side over its two screws. The ties go in above the Jetson tray's tongue
  wire clamp base            in the base plate's hole, two screws: a trough in which the bench's wires dip and stand up, and a column they are tied to
  wire saddle shoulder       in the slot of the shoulder bracket's foot: the wires come up out of the base joint's bore, bend over its nose and are tied down on it
  wire strap shoulder        over that slot, two screws. It keeps the saddle down and does not touch the wires
                             Beside a joint a hold has to grip each wire, as the turning may not run on into a bend: two cable ties, and the wires bare in a round groove
  wire clamp elbow           two screws in the upper arm's outer face: a column behind the elbow's bore, to which the wires are tied before they turn into it
  wire clamp upper arm       two screws in the upper arm, beside the shoulder joint's bore: the wires are tied to it twice where they come out
  wire clamp forearm         two screws in the forearm: the elbow's wires are tied to it in front of the bore, and at the end of its arm those that go through J4
  wire clamp wrist           two screws in wrist bracket 1: takes the wires past J5's motor and holds them behind its bore
  wire cradle wrist          two screws in wrist bracket 2: an arch over the flat wires, which it only guides, and a column behind it, to which they are tied
  wire strap wrist           two screws in wrist bracket 1: an arch over the flat wires, and in front of it a tongue under them, to which they are tied just where they come round out of J4's
                             bore. Tongue and ties are thin, as J5 turns past them. The wires lie side by side there and stick out over the tongue on both sides, so that the ties
                             press them against each other
  board spacer 4, 10         round, under the board at the base and under the control board. Their chamfer goes to the metal: they may be no wider than 7

The board's screws, M3 x 10, cut their own thread into the plastic, and so do a camera's four M2.5 x 8.

A camera's seat is the same everywhere: four square bosses under its four inner holes, 5 high, so that nothing on its back is touched. The camera is mounted on
its head, its USB plug up and away from what carries it: its picture has to be turned by software. What stands out leans on a slope of 45 degrees below it.
Why the carriers are so stout: a motion sensor sits on each board (docs/developments_plans/ADR-001-hardware_stack).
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

PARTS = ["T board carrier shoulder", "T board carrier elbow", "hotend board holder", "hotend wedge", "Orbiter plate", "camera post open side", "camera post upper arm side", "camera bracket", "camera head", "camera head mast", "Jetson tray", "plug plate", "wire clamp bench trunk", "wire clamp bench cables", "wire clamp base", "wire saddle shoulder", "wire strap shoulder", "wire clamp elbow", "wire clamp upper arm", "wire clamp forearm", "wire clamp wrist",
         "wire cradle wrist", "wire strap wrist", "board spacer 4", "board spacer 10"]
CLEAR, TAP, HEAD = 3.4, 2.8, 6.0            # M3: free, cut straight into plastic, its head
M8_CLEAR = 9.0
UNDER_HEAD = 4.0                            # plastic under a head that holds a carrier: 6 of an M3 x 10 is in the metal
HOLES_IN_BOARD = [(-19.0, 6.7), (19.0, 6.7)]        # the T board's, in its own frame (Hardware/boards/t-board)
BOSS, TAP_DEEP = 7.0, 9.6                   # no wider where it touches a board: beside the holes there is copper. The screw goes 8.4 in
INSERT, INSERT_DEEP = 4.7, 5.2              # a heat-set insert M3 x 5 x 4 and room for what it pushes ahead
WEDGE_LEAN = 25.0                           # the slope to the tool face: the nozzle then stands 65 degrees off the flange's axis. From 55 to 70 the arm reaches the whole plate and
                                            # prints a pipe with a 90 degree bend
WEDGE, WEDGE_CORNER = (26.0, 25.0), 11.0    # half its length and width; its corners keep inside the circle of 64 that goes through a holder's mouth
WEDGE_MIDDLE = 27.5                         # the slope over the tool face, on the flange's axis. Lower, and the nuts at the low end stand out of it
WEDGE_FLOOR, WEDGE_NUT = 2.0, 5.8           # the plastic between tool plate and nut: ten layers, solid, so there is little that can settle; a pocket for a lock nut, across its flats
WEDGE_LOW = (21.5, 19.0)                    # where the head's plate is screwed on: two in the slope, so far down it and to each side; a key passes the Orbiter's gearbox by 1 mm. And
WEDGE_HIGH = (-29.5, 22.5)                  # two up at its high end, where the heatsink leaves room: a key passes the wires of the Orbiter's heater by 2.8 mm. All four are square to the
                                            # slope, so they pull the plate straight down on it
WEDGE_WALL = 4.25                           # the plastic round an insert's middle: four walls. The high end grows out at 45 degrees to give it, above what goes through the mouth
WEDGE_RAIL = 20.0                           # and four more, the pattern of an MGN12H carriage, for a head that comes with a mount of its own
WEDGE_SCREW = 8.0                           # room for a screw in all but the high two, from the face
ORBITER, ORBITER_SHELF = 9.4, 6.0           # the Orbiter's plate: how thick under the head, and under the heads of its own four screws, M3 x 10, which are 4 in their inserts. With 4 there it
                                            # gave over twice as much
ORBITER_HEADS = 3.4                         # the head's four M3 x 10 lie so deep in its back: 0.4 under the slope's face, so none can turn back by a whole turn. 4 of each are in the
                                            # printhead, whose threads are 4.6 deep
ORBITER_HOLES = ((-13.27, 9.73), (3.17, -13.33))    # those four, down the slope and across, by its maker's model (of the v3.0; the v3.5 is 0.5 wider)
ORBITER_PAD = ((-26.2, 18.2), (-19.2, 19.2))        # the thick part: as near to the heads of the plate's own screws as they allow, so that little of it bends
LAYER = 0.2
CORNER, BED = 1.0, 0.4                      # upright edges; the edge on the printer's bed

# ---------------------------------------------------------------- shoulder: x to the side, z up, the board behind it at -y
FOOT = dict(x=(5.8, 42.0), y=(-54.4, -41.0), z=(136.2, 144.8))      # on the bracket's rear edge, below the wires. It passes 0.9 over the end of the base's stop
                                            # screw, which is why the three heads' recesses are open below by a hair
FOOT_SCREWS = [(13.0, 138.8), (22.0, 138.8), (30.0, 138.8)]         # x, z: threads in the bracket (CAD/mounts.py)
WALL = dict(y=(-51.6, -48.8), top=150.6)    # behind the wires, over the foot's whole length, up to the board's edge
TIE = dict(x=(17.6, 38.2), z=(146.0, 149.4), wide=2.0)              # two slots beside the wires, for a tie 2.5 wide
END_TIE = dict(x=(7.3, 8.9), y=(-47.5, -44.5), floor=137.6, z=(144.4, 147.0))   # one more round the foot's end, for the shoulder cameras' four cables, which pass it on the left: down through
                                            # the foot, below it in a groove, as the base's stop screw passes close under it, and out over the end below the column
COLUMN_FRONT, TOP = -43.6, 164.8            # 0.8 off the joint's back; as high as the board's screws need
# x from, to; their rear, clear of what stands on the board's back; from where on they lean out over the camera yoke and over the earth lug
COLUMNS = [dict(x=(0.4, 16.4), rear=-52.2, foot=5.8, low=146.2, way=-1.0), dict(x=(37.8, 48.0), rear=-53.8, foot=42.0, low=144.4, way=1.0)]
# The first column goes on up behind the board as a mast. On it stands the hold for the wires in front of the joint's bore, which reaches back over the
# board's edge: a round groove and two ties, as at the other joints
MAST = dict(x=(0.4, 14.0), rear=-51.6, top=180.0)
BACK = dict(rear=-49.2, lean=170.6, over=182.0)      # it leans out sideways from the mast from `lean` on, and is as long as two ties ask from `over` on
BORE = (0.0, 191.0)                         # x, z
BOARD_BACK = -55.2                          # y
BOARD_HOLES = [(4.0, 161.3), (42.0, 161.3)]                         # x, z

# ---------------------------------------------------------------- elbow: y out from the upper arm, z across it
FACE = 77.0
SOLE = dict(x=(179.0, 210.0), thick=UNDER_HEAD)
SOLES = [(199.5, 214.5), (167.5, 182.5)]    # z from, to
SOLE_SCREWS = [(185.0, 206.0), (204.0, 206.0), (185.0, 176.0), (204.0, 176.0)]      # x, z: threads in the bar (CAD/mounts.py)
POST = dict(x=(188.4, 200.6), top=97.6)     # between the two heads, a key's way clear of both
BRIDGE = (88.0, 91.0)                       # y: over the wires, which reach 85.6
ELBOW_BACK = 102.6                          # the board's back is at 102.7; on the printer's 0.2 mm grid
ELBOW_HOLES = [(198.3, 210.0), (198.3, 172.0)]                      # x, z

# ---------------------------------------------------------------- hotend: the nozzle's frame; it lies on the cooling fan and grows along -y
FAN, HOLDER, HOTEND_BACK = -37.9, 6.0, -44.5        # y of the fan's face; thickness; y of the board's back, which touches it only round the screws
UNDER_FAN_HEAD = 3.0                        # an M3 x 30 then is 5 in the toolhead's plate; its head ends level with the bar
BAR = dict(x=(-29.4, 18.2), z=(-7.4, -2.0))         # between the board's edge and the fan's inlet
PADS = dict(x=[(-29.4, -16.6), (10.2, 18.2)], z=1.0)                # its ends are wider, beside the inlet: the wider they stand, the stiffer
FAN_SCREWS = [(-20.7, -4.8), (14.3, -4.8)]          # x, z
HOTEND_HOLES = [(-26.0, -11.95), (12.0, -11.95)]    # x, z
LEG = 6.8                                   # wide, as what touches the board there may be. The coil begins 0.8 beside the left one
GROOVE = dict(x=(-9.0, -6.0), deep=1.4)

# ---------------------------------------------------------------- cameras: x to the picture's right, y down in it, z the way it looks; 0 = the board's front
CAMERA_HOLES, CAMERA_BOARD = 14.0, 1.6      # Arducam B0385: its inner holes, either way of its middle; its thickness is assumed
TAP_CAMERA = 2.3                            # M2.5, cut straight into plastic: 6.4 of an M2.5 x 8, the hole 8 deep
SEAT, SEAT_HIGH, SEAT_BACK = 18.0, 5.0, 4.0         # half the plate's width; how high the bosses are; how thick the plate
BOSS_IN, BOSS_OUT = 2.7, 4.0                # from a hole to its boss's sides: inwards it is narrow, as the USB plug sits 3 beside one
USB_WAY = (-11.3, -1.5, -8.0)               # the plate is open here from its upper edge down to the last: whether the plug opens back or up is not published

POSTS = {"open side": dict(foot=(-12.0, 28.0), y=(-147.0, -135.0), column=(2.0, 14.0), screws=[(-6.0, -141.0), (22.0, -141.0)]),
         "upper arm's side": dict(foot=(-20.0, 20.0), y=(135.0, 147.0), column=(-6.0, 6.0), screws=[(-14.0, 141.0), (14.0, 141.0)])}
POST_FLOOR, POST_FOOT, POST_TOP = 12.0, 4.0, 56.0   # z: the base plate's top; the foot's thickness; where the column ends, inside the plate's lower end
SHOULDERS, NECK = 23.0, 4.5                 # the plate goes down that far as wide as it is, then in at 45 degrees to half this width and into the column

WRIST_BACK, WRIST_ROOM = 4.4, 12.0          # the back of the wrist's camera; so much more behind it, over what is on its back, stays free for a board of our own
STRIP = [(40.5, 11.0), (40.5, -11.0), (78.0, -21.8), (79.3, -15.2), (65.0, 10.0)]           # its foot and the slope down into the plate, in the frame "camera foot"
STRIP_Z, EAR_SCREWS = (-0.3, 3.7), [(44.0, -7.5), (44.0, 7.5)]
WIRES_OUT = [[(39.0, -2.6), (50.0, -2.6), (50.0, 0.9), (39.0, 4.0)], [(49.0, -5.0), (57.0, -5.0), (57.0, -1.1), (49.0, 1.2)]]      # in the same frame: a slot between
# the two screws, open at the foot's end, and wider where the wires come up. So the bracket comes off with them in place. Its upper side as it is printed leans by 45 degrees

# A camera's head on a post, in a frame of its own: 0 = the middle of the post's top, x the way the camera looks, level, z up. An M8 x 25 through its foot into the post
HEAD_Z, HEAD_Y, HEAD_FOOT = (-12.0, 15.0), 13.0, 8.0        # its foot along x, half its width, the plastic under the M8's head
HEAD_SHELF = 5.0                            # from here on forwards the foot's block widens at its top to the plate's width
HEAD_WAY = 15.0                             # for that head and its key: open above and to the rear
HEAD_WINGS = (16.0, 12.0, 2.0)              # two walls beside the key's way hold the plate from behind: at the rear so far below the foot's top, at the plate up to this y

# ---------------------------------------------------------------- the Jetson's tray: the bench is z = 0
TRAY, TRAY_CORNER = dict(x=(-340.0, -174.0), y=(-8.0, 149.0), z=(0.0, 3.0)), 6.0
KIT = dict(x=(-280.0, -177.0), y=(0.0, 90.5))       # the Jetson on its own stand (arm/bought.toml)
RIM, RIM_AIR, RIM_TOP = 1.9, 0.5, 8.0       # round the kit; at the front only at its two corners, as its sockets are there
RIM_FRONT = (8.0, 5.0)                      # so long, and so high: under the plugs, which come out above the kit's stand (assumed)
TIE_SLOT, TIE_GROOVE = (4.4, 2.0), 1.4      # for ties up to 3.6 wide; below the floor they lie in a groove, so that the tray stands flat
HUB_TIES = dict(x=(-336.6, -323.0, -311.0, -299.0, -286.0), y=(12.0, 50.0, 88.0))           # a row of slots across the hub in three places: two of the three hold it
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
# in the base plate's hole, seen from -y: over the plate's edge, 68 degrees down, round, and up beside the column. Both bends 10.9, so that cables with a screen can take the same way
DIP = dict(over=(-24.36, 7.6), under=(-4.20, 15.9), r=10.9, angle=67.62, x=6.70)
CLAMP_BASE = dict(d=39.6, floor=0.0, top=12.0, lip=-28.0, half=6.5, column=(7.5, 16.2), high=21.0, ties=(13.9, 18.7))      # as low as they go: what is free above them is what the joint turns
CLAMP_EARS, EAR_HALF, EAR_OUT = [(0.0, -25.0), (0.0, 25.0)], 6.0, 30.0       # threads in the base plate (CAD/mounts.py)
EAR_TIE = (3.0, -16.0, 2.6)     # through the first ear, x and y: the wire of J1's power plug lies on it; how far beside its middle a tie goes down
# in the shoulder bracket's slot, 20.4 wide: x along the slot, away from the bore
PLATE = 12.0                                    # the base plate's face
TRUNK = dict(x=(-134.0, -121.0), y=(-81.0, -62.2), slot=-71.8, wires=(-67.0, 19.6), screws=[(-131.0, -76.5), (-124.0, -76.5)], ties=(-130.9, -124.1))       # `slot`: here the ties go down
CABLES = dict(x=(-149.6, -132.4), y=(80.2, 97.8), deck=19.2, under=16.2, screws=[(-141.0, 85.0), (-141.0, 93.0)], ties=(-146.6, -135.4))      # the deck clears the screws' heads by 0.2
SADDLE = dict(floor=132.9, web=1.2, slot=1.4, groove=136.5, bend=8.0, end=19.2, keel=4.6, half=9.7, top=141.5)       # 0.1 higher than the strap leaves it: the strap presses it down
SADDLE_TIES = [(8.2, 1.0), (15.4, -1.0)]    # where each begins, and on which side its head finds room
TIE_BAND, TIE_HEAD = 3.0, 4.8
STRAP = dict(x=(11.2, 14.4), foot=141.3, over=141.4, arch=143.9, top=146.2, half=5.6, ears=[(11.0, -14.0), (11.0, 14.0)])

# the others are drawn where they stand in the arm's zero pose
TIE_PITCH, END_WALL, HALF = 4.4, 1.0, 6.5       # from one slot to the next; the plastic outside them; half of a column's width, where nothing stands beside it
TIED = 2 * END_WALL + TIE_PITCH + HOLD_TIE[0]   # how long a groove with two ties is
UPPER_ARM = dict(x=(12.0, 18.2), y=89.0, z=191.0, face=77.0, screws=[(16.0, 182.5), (16.0, 199.5)], foot=(179.0, 203.0), half=4.4)     # its foot from, its column from: clear of
                   # the screws' heads, so that the ties do not catch on them, and far enough from the bore for the thick wires to turn in 12
ELBOW = dict(x=300.0, z=191.0, y=120.5, face=77.0, screws=[(242.0, 176.0), (242.0, 206.0)], bed=171.0, foot=(236.0, 211.0), post=(248.0, 258.0), low=181.0, beam=(128.5, 183.0), plugs=177.2)
FOREARM = dict(x=307.0, y=2.2, z=191.0, face=22.5, screws=[(313.5, 182.5), (313.5, 199.5)], bed=177.0, high=205.0, half=5.2, root=(317.6, 323.0), arm=(-4.8, 3.8, 186.0),
               end=351.6, low=181.0, top=189.4, keel=(-2.8, 3.9))        # at its end it is narrow: the converter's board is on one side, the tie's head has to pass the forearm board on the other
WRIST = dict(x=(503.0, 514.0), y=-133.5, z=186.0, face=-64.0, screws=[(508.5, 172.5), (508.5, 207.5)], bed=167.5, high=211.5, back=505.2, deep=-72.0, low=177.5, end=533.0, half=4.0)
CRADLE = dict(x=533.0, z=191.0, face=-38.0, screws=[(544.0, 179.0), (544.0, 203.0)], arch=-35.2, top=-32.0, half=8.4, end=-18.6,
              finger=(546.0, 188.0, 195.6, 199.8, 0.0), plug_tie=-1.6)       # `finger`: the back wall made thicker, and on from there over the wires, which
              # turn below it: the wire of J6's power plug lies beside it, with a tie round both. How far out, where the wall begins, its underside, its top (the head of the strap's upper screw slides in along it), its end
STRAP_WRIST = dict(x=502.0, y=(-30.0, -18.0), z=(175.0, 207.0), thick=3.0, under=2.0, way=2.4, half=8.4, middle=191.0, screws=[(-24.0, 179.0), (-24.0, 203.0)],
                   arch=-25.0, root=(-20.0, -18.0), tip=-5.6, plate=2.2, band=1.2, tongue=(7.0, 7.5), ties=(-6.6, -10.2, -13.8))      # the arch begins at `arch`. In front of it the wires lie
                   # 2.2 higher, on the tongue: three ties' bands run under it, 1.2 deep; closer to each other than TIE_PITCH, as their heads lie to one side and the other in turn. `tongue`: half its width under a tie and beside it. All 21 wires, the thin ones three high, make a row 15.3 to 16 wide


def _place(name):
    """A frame of arm/bought.toml, in the arm's own: its origin and its three directions. The low cameras are given by where they stand and what they look at."""
    text = tomllib.loads((pf.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))
    if name in text["frame"]:
        f = text["frame"][name]
        at, x, z = f["origin"], f["x"], f["z"]
        outer = _place(f["in"]) if "in" in f else ([0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0])
        at, x, z = _at(outer, at), _along(outer, x), _along(outer, z)
    else:
        f = text["camera"][name]
        at, z = f["at"], [q - p for p, q in zip(f["at"], f["looks_at"])]
        x = [z[1], -z[0], 0.0]
    z = [v / math.dist(z, [0, 0, 0]) for v in z]
    off = sum(p * q for p, q in zip(x, z))
    x = [p - off * q for p, q in zip(x, z)]
    x = [v / math.dist(x, [0, 0, 0]) for v in x]
    return at, x, [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]], z


def _along(frame, v):
    return [sum(v[k] * frame[k + 1][i] for k in range(3)) for i in range(3)]


def _at(frame, p):
    return pf.add(frame[0], _along(frame, p))


def _blunt(corners, off=1.5):
    """An outline with its corners cut off, so that nothing is pointed."""
    out = []
    for before, here, after in zip(corners[-1:] + corners[:-1], corners, corners[1:] + corners[:1]):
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


def _column(c, rear, top):
    """One of the shoulder's, with nothing of it below a slope of 45 degrees that begins at the foot's end."""
    s, k = pf.rounded([c["x"][0], rear, FOOT["z"][0]], [c["x"][1], COLUMN_FRONT, top], 2, CORNER), 1 / math.sqrt(2)
    s.cut_slab(pf.add([c["foot"], (rear + COLUMN_FRONT) / 2, c["low"]], [c["way"] * k, 0.0, -k], 30.0), [c["way"] * k, 0.0, k], [0.0, 1.0, 0.0], 200.0, 60.0, 60.0)
    return s


def _back():
    p, d, (x, z), rear, k = BACK, BUNDLE["J2"] + 0.4, BORE, COLUMN_FRONT - TIED, 1 / math.sqrt(2)
    s = pf.rounded([x - HALF, rear, p["lean"] - 10], [x + HALF, COLUMN_FRONT, z - 0.4], 2, CORNER)
    s.cut_slab(pf.add([MAST["x"][0], rear, p["lean"]], [-k, 0.0, -k], 30.0), [-k, 0.0, k], [0.0, 1.0, 0.0], 200.0, 60.0, 60.0)
    s.cut_slab(pf.add([x, rear, p["over"]], [0.0, -k, -k], 30.0), [0.0, -k, k], [1.0, 0.0, 0.0], 200.0, 60.0, 60.0)
    s.cut_box([x - 20, rear - 1, p["lean"] - 11], [x + 20, p["rear"], p["over"] - (p["rear"] - rear)])
    _groove(s, 1, rear, COLUMN_FRONT, [x, 0.0, z], d)
    low = z - d / 2 - HOLD_WEB
    _ties(s, 1, rear, 2, low - HOLD_TIE[1], low, x)
    return s


def shoulder():
    x, y, z = FOOT["x"], FOOT["y"], FOOT["z"]
    s = pf.rounded([x[0], y[0], z[0]], [x[1], y[1], z[1]], 2, CORNER)
    s.add_solid(pf.rounded([x[0], WALL["y"][0], z[0]], [x[1], WALL["y"][1], WALL["top"]], 2, CORNER))
    s.add_solid(_column(COLUMNS[0], y[0], WALL["top"]))      # below the board's edge it is as deep as the foot
    s.add_solid(pf.rounded([MAST["x"][0], MAST["rear"], WALL["top"] + 4.0], [MAST["x"][1], COLUMN_FRONT, MAST["top"]], 2, CORNER))
    s.add_solid(_back())
    for c, (hole_x, hole_z) in zip(COLUMNS, BOARD_HOLES):
        s.add_solid(_column(c, c["rear"], TOP))
        s.add_solid(_boss(hole_x, hole_z, c["rear"]))
        s.cut_cyl([hole_x, BOARD_BACK - 1, hole_z], [hole_x, BOARD_BACK + TAP_DEEP, hole_z], TAP)
    for hole_x, hole_z in FOOT_SCREWS:
        _screw_hole(s, [hole_x, y[1], hole_z], [0.0, 1.0, 0.0], y[1] - y[0] - UNDER_HEAD)
    for slot in TIE["x"]:
        s.cut_box([slot - TIE["wide"] / 2, y[0] - 1, TIE["z"][0]], [slot + TIE["wide"] / 2, COLUMN_FRONT + 1, TIE["z"][1]])
    e = END_TIE
    s.cut_box([e["x"][0], e["y"][0], z[0] - 1], [e["x"][1], e["y"][1], e["z"][1]])
    for low, high in ((z[0] - 1, e["floor"]), e["z"]):
        s.cut_box([COLUMNS[0]["x"][0] - 1, e["y"][0], low], [e["x"][1], e["y"][1], high])
    b, z1, edge = TIE["x"][1] + TIE["wide"] / 2, TIE["z"][1], COLUMNS[1]["x"][0]                   # the second one cuts into the column, whose edge would hang over it
    s.cut_solid(pf.prism([[b, y[0] - 1, z1 - 0.1], [edge - 0.5, y[0] - 1, z1 - 0.1], [edge - 0.5, y[0] - 1, z1 + b - edge + 0.5], [b, y[0] - 1, z1]], [0.0, 1.0, 0.0], y[1] - y[0] + 5))
    _bed(s, [x[0], y[0], z[0]], [x[1], y[1], z[1]], 2)
    return s


def _boss(x, z, foot):
    """What the board lies on: round where it touches it, and before that on a slope of 45 degrees, so that it prints without support."""
    r, neck = BOSS / 2, BOARD_BACK + 0.6
    s = pf.Solid()
    s.add_cyl([x, foot + 0.5, z], [x, BOARD_BACK, z], BOSS)
    deep = foot - neck
    s.add_solid(pf.prism([[x - r, neck, z], [x - r, neck, z - r], [x - r, foot, z - r - deep], [x - r, foot, z]], [1.0, 0.0, 0.0], BOSS))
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


def hotend():
    s, top = pf.Solid(), FAN - HOLDER
    lie = [([x0, z0], [x1, z1]) for (x0, x1), z0, z1 in ((BAR["x"], *BAR["z"]), *((x, BAR["z"][0], PADS["z"]) for x in PADS["x"]))]
    lie += [([x - LEG / 2, z - LEG / 2], [x + LEG / 2, BAR["z"][1] - 1]) for x, z in HOTEND_HOLES]
    for (x0, z0), (x1, z1) in lie:
        limb = pf.rounded([x0, top, z0], [x1, FAN, z1], 1, CORNER)
        for at, way, along, long in (([x0, 0, 0], [1.0, 0, 0], 2, z1 - z0), ([x1, 0, 0], [-1.0, 0, 0], 2, z1 - z0), ([0, 0, z0], [0, 0, 1.0], 0, x1 - x0), ([0, 0, z1], [0, 0, -1.0], 0, x1 - x0)):
            pf.chamfer_edge(limb, [(x0 + x1) / 2 if along == 0 else at[0], FAN, (z0 + z1) / 2 if along == 2 else at[2]], way, [0.0, -1.0, 0.0], BED, long)
        s.add_solid(limb)
    for x, z in HOTEND_HOLES:
        s.add_cyl([x, FAN - 1, z], [x, HOTEND_BACK, z], LEG)
        s.cut_cyl([x, FAN + 1, z], [x, HOTEND_BACK - 1, z], TAP)
    for x, z in FAN_SCREWS:
        s.cut_cyl([x, FAN + 1, z], [x, top - 1, z], CLEAR)
        s.cut_cyl([x, FAN - UNDER_FAN_HEAD, z], [x, top - 2, z], HEAD)
    s.cut_box([GROOVE["x"][0], FAN + 1, BAR["z"][0] - 1], [GROOVE["x"][1], FAN - GROOVE["deep"], BAR["z"][1] + 1])
    return s


def slope():
    """The wedge's sloped face: its middle over the tool plate's, the way down it towards the filament's inlet, and the way out of it towards the head."""
    a = math.radians(WEDGE_LEAN)
    return [0.0, 0.0, WEDGE_MIDDLE], [math.cos(a), 0.0, -math.sin(a)], [math.sin(a), 0.0, math.cos(a)]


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
            ring.cut_cone([u, v, low - 1], 2 * (r - BED - 1), [u, v, low + BED], 2 * r)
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


def wedge():
    foot, (x, y) = pf.dims.TOOL_PLATE, WEDGE
    middle, along, up = slope()
    s, high = _on_the_bed((-x, x), (-y, y), WEDGE_CORNER, foot, foot + 45.0), pf.Solid()
    wide, end = WEDGE_HIGH[1] + WEDGE_WALL, on_slope(WEDGE_HIGH[0] - WEDGE_WALL, 0.0)
    high.add_solid(pf.rounded([end[0] - 20.0, -wide, foot + 1], [-x + 12.0, wide, foot + 45.0], 2, WEDGE_WALL))
    high.cut_slab(pf.add(end, along, -50.0), up, [0.0, 1.0, 0.0], 200.0, 200.0, 100.0)
    for way, begins, at in wedge_flare():
        hangs = [w / math.sqrt(2) for w in way[:2]] + [-1 / math.sqrt(2)]             # the way out of the plastic there
        high.cut_slab(pf.add([begins * way[0], begins * way[1], at], hangs, 50.0), [w / math.sqrt(2) for w in way[:2]] + [1 / math.sqrt(2)], [-way[1], way[0], 0.0], 300.0, 300.0, 100.0)
    s.add_solid(high)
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
    s = _on_the_bed((WEDGE_HIGH[0] - wall, WEDGE_LOW[0] + wall), (-wide, wide), wall, 0.0, ORBITER_SHELF)
    s.add_solid(pf.rounded([x0, y0, 1.0], [x1, y1, ORBITER], 2, CORNER))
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


def post(side):
    p, frame = POSTS[side], _place(side if side.startswith("base") else f"base, {side}")
    lo, hi = [p["foot"][0], p["y"][0], POST_FLOOR], [p["foot"][1], p["y"][1], POST_FLOOR + POST_FOOT]
    s = pf.rounded(lo, hi, 2, CORNER)
    _bed(s, lo, hi, 2)
    s.add_solid(pf.rounded([p["column"][0], p["y"][0], POST_FLOOR + 1], [p["column"][1], p["y"][1], POST_TOP], 2, CORNER))
    back = -CAMERA_BOARD
    face = back - SEAT_HIGH
    lowest = SHOULDERS + SEAT - NECK
    outline = [[-SEAT, -SEAT], [SEAT, -SEAT], [SEAT, SHOULDERS], [NECK, lowest], [-NECK, lowest], [-SEAT, SHOULDERS]]
    plate = pf.prism([_at(frame, [x, y, face - SEAT_BACK]) for x, y in _blunt(outline)], frame[3], SEAT_BACK)
    plate.cut_solid(pf.prism([_at(frame, [x, y, face - SEAT_BACK - 1]) for x, y in ((USB_WAY[0], -SEAT - 5), (USB_WAY[1], -SEAT - 5), (USB_WAY[1], USB_WAY[2]), (USB_WAY[0], USB_WAY[2]))], frame[3], SEAT_BACK + 2))
    s.add_solid(plate)
    bosses, holes = _seat(frame, back, face, SHOULDERS)
    s.add_solid(bosses)
    for a, b in holes:
        s.cut_cyl(a, b, TAP_CAMERA)
    for x, y in p["screws"]:
        _screw_hole(s, [x, y, POST_FLOOR], [0.0, 0.0, -1.0], 0.0)
    return s


def bracket():
    camera, foot = _place("camera"), _place("camera foot")
    away = [q - p for p, q in zip(camera[0], foot[0])]
    turn = lambda v: [sum(p * q for p, q in zip(v, camera[k])) for k in (1, 2, 3)]
    foot = (turn(away), *(turn(v) for v in foot[1:]))       # the foot's frame in the camera's
    own = ([0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0])
    face = WRIST_BACK - WRIST_ROOM - SEAT_BACK
    s = pf.prism([_at(foot, [x, y, STRIP_Z[0]]) for x, y in _blunt(STRIP)], foot[3], STRIP_Z[1] - STRIP_Z[0])
    s.cut_box([-40, -40, face - SEAT_BACK - 40], [60, 40, face - SEAT_BACK])
    s.cut_box([-40, -40, face], [CAMERA_HOLES - BOSS_IN, 40, 40])
    s.add_solid(pf.prism([[x, y, face - SEAT_BACK] for x, y in _blunt([[-SEAT, -SEAT], [SEAT, -SEAT], [SEAT, SEAT], [-SEAT, SEAT]])], [0.0, 0.0, 1.0], SEAT_BACK))
    bosses, holes = _seat(own, WRIST_BACK, face, SEAT)
    s.add_solid(bosses)
    s.add_box([CAMERA_HOLES - BOSS_IN, -SEAT, face - 1], [SEAT, SEAT, WRIST_BACK])          # on the foot's side the two bosses are one wall
    for a, b in holes:
        s.cut_cyl(a, b, TAP_CAMERA)
    for outline in WIRES_OUT:
        s.cut_solid(pf.prism([_at(foot, [x, y, STRIP_Z[0] - 3]) for x, y in outline], foot[3], STRIP_Z[1] - STRIP_Z[0] + 3.5))
    for x, y in EAR_SCREWS:
        _screw_hole(s, _at(foot, [x, y, STRIP_Z[0]]), [-v for v in foot[3]], 20.0)
    return s


def head(name):
    """On a post: `name` = whose, of arm/bought.toml. The two at the shoulder have to come out alike. It is printed standing on its foot, so what stands out in front
    leans on a slope that is 45 degrees then, not against the plate."""
    c = tomllib.loads((pf.REPO / "arm" / "bought.toml").read_text(encoding="utf-8"))["camera"][name]
    back, high = c["head"]
    if "down" in c:
        lean = math.radians(c["down"])
    else:
        x, y, z = (q - p for p, q in zip(c["at"], c["looks_at"]))
        lean = round(math.atan2(-z, math.hypot(x, y)), 6)
    down, out = math.sin(lean), math.cos(lean)
    frame = ([back, 0.0, high], [0.0, -1.0, 0.0], [-down, 0.0, -out], [out, 0.0, -down])         # the camera's
    at = lambda y, z: (lambda p: [p[0], p[2]])(_at(frame, [0.0, y, z]))                          # x and z in the head's frame
    front, face = -CAMERA_BOARD, -CAMERA_BOARD - SEAT_HIGH
    tip = at(CAMERA_HOLES + BOSS_OUT, front)                                 # the lower bosses' lower edge: from there down at 45 degrees onto the foot's block
    low = math.floor(5 * (tip[1] - tip[0] + HEAD_Z[1])) / 5 - 0.2                 # so high that goes, on the printer's grid
    lo, hi = [HEAD_Z[0], -HEAD_Y, 0.0], [HEAD_Z[1], HEAD_Y, low]
    s = pf.rounded(lo, hi, 2, CORNER)
    _bed(s, lo, hi, 2)
    shelf, wider = [HEAD_SHELF, HEAD_Z[1]], SEAT - HEAD_Y                   # the block's top is as wide as the plate
    s.add_solid(pf.prism([[shelf[0], v, w] for v, w in ((-HEAD_Y, low - wider - 4.0), (HEAD_Y, low - wider - 4.0), (SEAT, low - 4.0), (SEAT, low), (-SEAT, low), (-SEAT, low - 4.0))],
                         [1.0, 0.0, 0.0], shelf[1] - shelf[0]))
    lowest = (high + (SEAT_BACK - face) * down - low + 0.3) / out           # the plate ends inside it
    s.add_solid(pf.prism([_at(frame, [x, y, face - SEAT_BACK]) for x, y in ((-SEAT, -SEAT + 1.5), (-SEAT + 1.5, -SEAT), (SEAT - 1.5, -SEAT), (SEAT, -SEAT + 1.5), (SEAT, lowest), (-SEAT, lowest))],
                         frame[3], SEAT_BACK))
    wing = [[HEAD_Z[0], low - HEAD_WINGS[0]], at(lowest, face - 2.0), at(HEAD_WINGS[2], face - 2.0), [HEAD_Z[0], low - HEAD_WINGS[1]]]
    for y in (-HEAD_Y, HEAD_WAY / 2):
        s.add_solid(pf.prism([[u, y, w] for u, w in wing], [0.0, 1.0, 0.0], HEAD_Y - HEAD_WAY / 2))
    s.cut_cyl([0, 0, HEAD_FOOT], [0, 0, high], HEAD_WAY)
    s.cut_box([HEAD_Z[0] - 1, -HEAD_WAY / 2, HEAD_FOOT], [0, HEAD_WAY / 2, high])
    s.cut_cyl([0, 0, -1], [0, 0, HEAD_FOOT + 1], M8_CLEAR)
    s.cut_solid(pf.prism([_at(frame, [x, y, face - SEAT_BACK - 1]) for x, y in ((USB_WAY[0], -SEAT - 5), (USB_WAY[1], -SEAT - 5), (USB_WAY[1], USB_WAY[2]), (USB_WAY[0], USB_WAY[2]))], frame[3], SEAT_BACK + 2))
    bosses, holes = _seat(frame, front, face, CAMERA_HOLES, SEAT_HIGH * (out + down) / (out - down))
    s.add_solid(bosses)
    under = [tip, at(CAMERA_HOLES - BOSS_OUT, front), at(CAMERA_HOLES - BOSS_OUT, face - 0.5), [HEAD_SHELF + 3.0, low - 1.0], [HEAD_Z[1], low - 1.0]]
    for y in (-SEAT, SEAT - BOSS_IN - BOSS_OUT):
        s.add_solid(pf.prism([[u, y, w] for u, w in under], [0.0, 1.0, 0.0], BOSS_IN + BOSS_OUT))
    for a, b in holes:
        s.cut_cyl(a, b, TAP_CAMERA)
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
    c, d, p = DIP, BUNDLE["J1"] + 0.8, CLAMP_BASE
    s = pf.Solid()
    s.add_cyl([0, 0, p["floor"]], [0, 0, p["top"]], p["d"])
    ring = pf.Solid()                                       # the edge on the printer's bed
    ring.add_cyl([0, 0, -1], [0, 0, BED], p["d"] + 2)
    ring.cut_cone([0, 0, -1], p["d"] - 2 * (BED + 1), [0, 0, BED], p["d"])
    s.cut_solid(ring)
    for x, y in CLAMP_EARS:
        lo, hi = [x - EAR_HALF, min(0.0, y / abs(y) * EAR_OUT), p["top"]], [x + EAR_HALF, max(0.0, y / abs(y) * EAR_OUT), p["top"] + UNDER_HEAD]
        ear = pf.rounded(lo, hi, 2, 2.0)
        ear.cut_box([x - 20, -p["half"], 0], [x + 20, p["half"], 40])
        s.add_solid(ear)
    ends = c["over"][1] + c["r"]
    s.add_solid(pf.rounded([p["lip"], -p["half"], p["top"]], [0.0, p["half"], ends - 1.0], 2, 2.0))       # two low cheeks beside the wires, out over the plate's edge
    front, back = p["column"]
    s.add_solid(pf.rounded([front, -p["half"], p["floor"] + 1], [back, p["half"], p["high"]], 2, CORNER))
    way = [[p["lip"] - 5, 0.0, ends], [c["over"][0], 0.0, ends]] + _arc(c["over"], c["r"], 90.0, 90.0 - c["angle"])[1:]
    way += _arc(c["under"], c["r"], 270.0 - c["angle"], 360.0)[1:]
    s.cut_solid(_way(way, d, p["high"] + 1))
    s.cut_cyl([c["x"], 0, c["under"][1] - 0.5], [c["x"], 0, p["high"] + 1], d)
    s.cut_cone([c["x"], 0, p["high"] - MOUTH], d, [c["x"], 0, p["high"] + 0.5], d + 2 * MOUTH + 1)
    x = c["x"] + d / 2 + HOLD_WEB
    for z in p["ties"]:
        s.cut_box([x, -p["half"] - 1, z - HOLD_TIE[0] / 2], [x + HOLD_TIE[1], p["half"] + 1, z + HOLD_TIE[0] / 2])
    x, y, out = EAR_TIE
    a, b = x - HOLD_TIE[0] / 2, x + HOLD_TIE[0] / 2
    for lo, hi in ((y - out - HOLD_TIE[1], y - out), (y + out, y + out + HOLD_TIE[1])):
        s.cut_box([a, lo, p["top"] - 1], [b, hi, p["top"] + UNDER_HEAD + 1])
    s.cut_box([a, y - out - HOLD_TIE[1], p["top"]], [b, y + out + HOLD_TIE[1], p["top"] + 1.2])
    for x, y in CLAMP_EARS:
        _screw_hole(s, [x, y, p["top"]], [0.0, 0.0, -1.0], 0.0)
    return s


def saddle_shoulder():
    p, d = SADDLE, BUNDLE["J1"] + 0.4
    middle = p["groove"] + d / 2                            # of the wires, on the saddle
    nose = d / 2 + 0.2
    s = pf.rounded([nose, -p["half"], p["floor"]], [p["end"], p["half"], p["top"]], 2, 1.5)
    _bed(s, [nose, -p["half"], p["floor"]], [p["end"], p["half"], p["top"]], 2)
    for x0, side in SADDLE_TIES:                            # beside each tie the block is only the keel, wider where its head lies
        for y in (1.0, -1.0):
            wide = TIE_HEAD if y == side else TIE_BAND
            lo, hi = sorted((y * p["keel"], y * (p["half"] + 1)))
            s.cut_box([x0, lo, p["floor"] - 1], [x0 + wide, hi, p["top"] + 1])
        s.cut_box([x0, -p["keel"] - 1, p["floor"] + p["web"]], [x0 + TIE_BAND, p["keel"] + 1, p["floor"] + p["web"] + p["slot"]])
    way = [[0.0, 0.0, p["floor"] - 5]] + _arc((p["bend"], middle - p["bend"]), p["bend"], 180.0, 90.0) + [[p["end"] + 5, 0.0, middle]]
    s.cut_solid(_way(way, d, p["top"] + 1))
    s.cut_cone([p["end"] - MOUTH, 0, middle], d, [p["end"] + 0.5, 0, middle], d + 2 * MOUTH + 1)
    return s


def strap_shoulder():
    p = STRAP
    (x0, x1), (ex, _) = p["x"], p["ears"][0]
    out = p["ears"][1][1]
    s = pf.Solid()                                          # printed lying on the side at x1: nothing hangs, and the layers run along it
    for _, y in p["ears"]:
        s.add_solid(pf.rounded([ex - 3.4, y - 3.4, p["foot"]], [x1, y + 3.4, p["foot"] + UNDER_HEAD], 0, 0.8))
    s.add_solid(pf.rounded([x0, -out, p["foot"]], [x1, out, p["foot"] + UNDER_HEAD], 0, 0.8))
    s.add_solid(pf.rounded([x0, -out + 4.2, p["foot"]], [x1, out - 4.2, p["top"]], 0, 0.8))
    s.cut_box([x0 - 1, -SADDLE["half"] - 0.3, p["foot"] - 1], [x1 + 1, SADDLE["half"] + 0.3, p["over"]])
    s.cut_box([x0 - 1, -p["half"], p["foot"] - 1], [x1 + 1, p["half"], p["arch"]])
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
    p, d, e = FOREARM, BUNDLE["J3"] + 0.4, BUNDLE["J4"] + 0.4
    x0, y, z, face, bed = p["x"], p["y"], p["z"], p["face"], p["bed"]
    (r0, r1), (a0, a1, high), end = p["root"], p["arm"], p["end"]
    s = pf.rounded([x0, face - UNDER_HEAD, bed], [r1, face, p["high"]], 1, 2.0)                   # against the forearm; printed lying on the side at `bed`
    s.add_solid(pf.rounded([x0, y + 0.4, z - p["half"]], [x0 + TIED, face, z + p["half"]], 1, 1.0))
    s.add_solid(pf.rounded([r0, a0, bed], [r1, face, high], 2, 1.0))
    s.add_solid(pf.rounded([r0, a0, bed], [end - 2, a1, high], 2, 1.0))
    s.add_solid(pf.rounded([r0, a0, bed], [end + TIED, a1, p["low"]], 2, 1.0))
    s.add_solid(pf.rounded([end, p["keel"][0], bed + 1], [end + TIED, p["keel"][1], p["top"]], 2, 0.6))
    _groove(s, 0, x0, x0 + TIED, [0.0, y, z], d, (1, -1.0))
    _groove(s, 0, end, end + TIED, [0.0, 0.0, z], e)
    low = z - e / 2 - HOLD_WEB
    _ties(s, 0, x0, 1, y + d / 2 + HOLD_WEB, y + d / 2 + HOLD_WEB + HOLD_TIE[1], z)
    _ties(s, 0, end, 2, low - HOLD_TIE[1], low, 0.0)
    for sx, sz in p["screws"]:
        _screw_hole(s, [sx, face, sz], [0.0, 1.0, 0.0], 12.0)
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


MAKE = {"T board carrier shoulder": shoulder, "T board carrier elbow": elbow, "hotend board holder": hotend, "hotend wedge": wedge, "Orbiter plate": orbiter_plate, "camera post open side": lambda: post("open side"), "camera post upper arm side": lambda: post("upper arm's side"),
        "camera bracket": bracket, "camera head": lambda: head("shoulder, open side"), "camera head mast": lambda: head("bench mast"), "Jetson tray": tray, "plug plate": plug_plate, "wire clamp bench trunk": bench_trunk, "wire clamp bench cables": bench_cables, "wire clamp base": clamp_base, "wire saddle shoulder": saddle_shoulder, "wire strap shoulder": strap_shoulder,
        "wire clamp elbow": clamp_elbow, "wire clamp upper arm": clamp_upper_arm, "wire clamp forearm": clamp_forearm, "wire clamp wrist": clamp_wrist, "wire cradle wrist": cradle_wrist, 
        "wire strap wrist": strap_wrist, "board spacer 4": lambda: spacer(4.0), "board spacer 10": lambda: spacer(10.0)}
UNDER = {"board spacer 4": "T board, base", "board spacer 10": "control board"}         # which board stands on it
