"""The sizes of the parts we make: the one place they are written.

The drawing scripts (CAD/*/*_fusion.py, inside Fusion) draw the parts from these; loads.py checks
them (outside Fusion). Millimetres. docs/mechanics.md says why the parts are as they are.
"""

# ================================================================ holes the parts share

M3_TAP, M8_TAP = 2.5, 6.8   # drawn at the drill size; the shop taps them
ZERO_PIN, ZERO_PIN_WRIST = 4.0, 3.0     # a pin through both sides of a joint finds its zero
ZERO_AT = {"J1": (50.0, 205.0), "J2": (50.0, 30.0), "J3": (44.0, 15.0),      # radius and angle of each zero pin
           "J4": (30.5, 35.1), "J5": (30.5, 99.9), "J6": (30.0, 260.1)}         # half way between two of the ring's screws
WIRE_EDGE = 1.0             # bevel on the open mouth of a hole that wires pass; the other mouth lies on a joint, whose
                            # own bore is narrower, so no wire touches it

# Hard stops of the base, shoulder and elbow: a thick polyurethane ring on a hardened pin, at the elbow on an M8 screw,
# which a flat face on the other part runs into. `python sim/dynamics.py stops` has the energy
STOP_PIN = 8.0              # pressed into its hole; at the elbow the screw's thread
STOP_RING = {"J1": (25.0, 7.5, "90A"), "J2": (28.0, 7.5, "80A"), "J3": (35.0, 15.0, "70A")}     # outside Ø, length, hardness
STOP_RING_OFF = 0.3         # how far each ring stands off the face its pin stands on

# ================================================================ the wrist (docs/mechanics.md)

# Holding a PHU14: its ring's eight M3 threads on a Ø64 circle, 5.5 deep
WRIST_RING, WRIST_OUT = 64.0, 44.0      # the circles of its ring's and its output's screws
SEAT = 5.0                  # wall under the heads: an M3 x 10 then has 5 mm in the ring, and the heads stand 2 mm clear of the next part
POCKET = 4.0                # depth of the Ø70 pocket that centres the ring
BORE_EXTRA = 2.0            # the bore for the output stage, over the stage's diameter

# Bolting onto its output: eight holes on a Ø44 circle, each a Ø3.5 clearance 9 deep with 6 mm of M3 thread below it
M3_HOLE = 3.4
M3_HEAD_BORE = 6.5
LAYER = 0.2                 # of the owner's printer
M3_UNDER_HEAD = 6.0         # an M3 x 20 then has 5 mm in the thread
CABLE_HOLE = 11.0           # over the joint's 10.8 mm bore: the plug that centres the forearm centres these parts too
EDGE = 0.5                  # bevel on the other edges that wires lie across
BLUNT = 3.0                 # outside corners that a hand can meet are rounded or cut off by this much

# Bracket 1
LEG = 75.0                  # height of both legs: the Ø70 pocket plus 2.5 mm of wall each side
J4_LEG = 12.0               # thickness of the leg on J4's output
J4_LEG_FRONT, J4_LEG_CUT = 48.0, 6.5    # its upper and lower edges are cut off in front, to this height and this deep: J6's body passes there at J5's full bend
J5_POCKET = 7.0             # J5's ring sits deeper than the others', so that the leg holding it is 12 thick
FILLET = 8.0                # inside corner between the legs: a Ø16 ball cutter leaves it in one pass
SLOT_W, SLOT_L = 10.0, 20.0  # the cable's slot beside J5

# Bracket 2. Its floor is narrower than J6: the low side walls stand where the joint's body is already round
FLOOR = 9.0                 # on J5's output: the screws' heads are flush with it
CHANNEL = 33.0              # half its width
SIDE = 4.0                  # the two side walls,
SIDE_HIGH = 14.0            # and how high they stand on the floor
SIDE_FROM = 6.0             # they start this far in front of J5's axis: behind it stand the wires' holder and the zero pin
GAP = 3.0                   # between J6's ring and the floor, on which the wires come out of J5's bore, backwards
SWING = 36.0                # nothing behind J5's axis is further from it than this: it leaves 14 mm in front of bracket 1 for the cable
BRACKET_2_BACK = 27.5       # and its rear end is cut flat this far behind J5's axis: J6's seat lies 94.4 mm from there, where a Ø20 cutter ends
CORNER = 10.5               # radius of the channel's two inside corners: a Ø20 cutter reaches them

# Tool flange, ISO 9409-1-50-4-M6
FLANGE_D = 63.0
FLANGE = 10.0
ISO_CIRCLE = 50.0
ISO_CENTRE_D = 31.5         # centring recess
ISO_M6_TAP = 5.0
ISO_AT = 23.6               # the first of the four M6, as an angle about J6's axis. The pattern stands turned, so that it misses J6's screws
TOOL_PINS = [(29.7, 57.6), (34.9, 207.3)]       # the two pins that place a tool, on two of the ears: radius and angle. The ISO pattern's own pin
                            # is left out: it would stand between two of J6's screws
TOOL_PIN_D, TOOL_PIN_DEEP = 6.0, 6.0
# Ears round the rim, all as thick as the flange. Each: the angle it points to; how far it reaches to either side of that line,
# and out from the axis; radius of its outer corners
EAR_ROOT = 3.5              # radius where an ear runs into the rim
FLANGE_EARS = [(55.0, -8.0, 8.0, 46.0, 8.0), (325.0, -8.0, 8.0, 46.0, 8.0),       # two hand screws
               (180.0, -21.0, 21.5, 44.7, 8.0),                                    # the third with a tool pin on one side, the camera's bracket on the other
               (272.6, -14.5, 14.5, 39.5, 4.0)]                                    # the tool plug's holder
# Slots for the wires, level with the middle's floor, in the tool face's frame: width and way
FLANGE_SLOTS = [(7.5, [(-10.0, -0.45), (-34.35, -1.56)]),                          # to the plug
                (6.5, [(-21.0, 6.6), (-20.8, -0.9)]), (4.0, [(-16.2, -14.9), (-9.0, -8.3)]),      # from two screws' recesses: the clip on the wires, the earth wire
                (5.0, [(-0.5, 11.0), (-1.0, 24.0)]), (5.0, [(-1.0, 24.0), (9.6, 33.0)]), (5.0, [(9.6, 33.0), (9.6, 50.0)])]   # to the camera
FLANGE_POCKETS = [(11.0, (-15.0, -0.7))]        # a round pocket where the slot leaves the middle: no edge there for the wires

# ================================================================ the forearm (docs/mechanics.md)

# One flat solid bar from the elbow joint's output, which opens into a fork round J4. No walls beside J4's plugs, and all the room
# over the bar is left to the board that comes there (arm/bought.toml, "forearm board"). A separate wall, bolted across
# the fork, holds J4 as every joint of the wrist is held. The elbow: PHU17, sixteen holes on a Ø54 circle, each a Ø3.5 clearance
# 9.5 deep with 6 mm of M3 thread below it
FOREARM_BAR, FOREARM_FLAT = 60.0, 20.0      # the bar: width, thickness. No narrower, for the converter's four screws; no thicker, as the converter
                            # lies under the wires out of J4's bore
FOREARM_END, FOREARM_NECK = 40.0, 40.0      # radius of the round end at the elbow, as wide as that joint, and of the curves from it to the bar
FOREARM_THICK, FOREARM_WIDE = 30.0, 92.0    # the fork, and the wall across it
FORK_LONG, FORK_CURVE = 62.0, 40.0          # the fork's length; radius of the curves that widen the bar to it
FORK_BED = [(20.0, 33.5), (28.0, 29.5), (None, 22.0)]    # steps that follow J4's round body 1 mm off it: down to this far from its
                            # axis, half the width there. The last goes right through
FOREARM_FLOOR = 6.0         # left under the elbow screws' heads: M3 x 20, 4.5 mm in the thread
# Four M3 threads at the corners of a rectangle carry the board, over the converter and the wires: 95 apart along the arm from the elbow's axis,
# and this far from the middle line
FOREARM_POSTS, FOREARM_POSTS_OFF = (0.0, 95.0), 34.5
ELBOW_CABLE_HOLE = 11.0     # at the joint's 10.8 mm bore
WALL_THICK = 12.0           # the end wall
WALL_SCREW_DEEP = 10.5      # M3 x 20 on the wall's flat front, 8 mm in the forearm
WALL_SCREWS = [(36.0, 41.0), (18.0, 41.0), (33.5, 31.5)]   # each on both sides: the offset from J4's axis, across and up
# A tongue on the wall's back lies between the fork's two sides, under J4: it places the wrist and carries it while it is screwed on.
# How far it reaches in, its thickness from the outer face, and the gap on each side of it
WALL_TONGUE = (8.0, 6.0, 0.1)

# ================================================================ upper arm, shoulder bracket, base (docs/mechanics.md)

# Holding a PHU joint: its ring sits in a pocket and against a wall, as on the wrist. Here the
# twelve screws are M3.
PHU17_SEAT = 6.0            # wall under the ring at the elbow joint: M3 x 10, 4 mm in the 6 mm deep thread. The heads lie on
                            # its flat face, 1.5 mm clear of the forearm
PHU20_SEAT = 7.0            # the same at the shoulder and base joints, whose heads lie on the flat front: M3 x 12,
                            # 5 mm in the 6 mm deep thread
PHU_POCKET = 5.0            # depth of the pocket that centres the ring
PHU_BORE_EXTRA = 2.0        # the bore in front of the ring, over the output's diameter
RIM_BORE_EXTRA = 8.0        # the same at the base joint, where the shoulder bracket's rim turns in it

# Bolting onto a PHU20's output: sixteen holes on a Ø62 circle, each a Ø3.5 clearance 11.5 deep
# with the M3 thread below it
PHU20_UNDER_HEAD = 8.5      # an M3 x 25 screw then has 5 mm in the 6 mm deep thread (4.5 mm in the upper arm)
PHU20_CABLE_HOLE = 13.5     # at the joint's 13 mm bore
# Centring on a PHU's output. Its ground diameter (h7, "locate here" on EYOU's drawings) starts only behind an end
# cap 0.5 mm smaller: 4.4 mm behind the output face of a PHU20. Only the shoulder bracket has a rim that reaches it: on the
# others a rim would cost a clamping and a thicker plate, so a turned plug through both bores centres them (docs/mechanics.md)
RIM_PHU20 = 7.5
RIM_WALL = 3.0
PLUGS = {"J2": (13.0, 13.5)} | dict.fromkeys(("J3", "J4", "J5", "J6"), (10.8, 11.0))      # the plugs: Ø in the joint's bore, Ø in our part's

# The upper arm: one solid bar from the shoulder joint's output to the elbow joint's ring, narrow between two round ends. Alone it
# is as stiff as a wide pocketed bar with a screwed lid (docs/mechanics.md). Wires, boards and clips lie on its outer face,
# under the skin to come. A loose spacer lies between it and the shoulder joint
UPPER_THICK = 30.0
UPPER_WIDE = 52.0
UPPER_END = 48.0            # radius of both round ends: round the elbow joint, and out to each joint's zero pin
UPPER_NECK = 60.0           # radius of the four curves between bar and ends
UPPER_FLOOR = 5.0           # left at the inner face under a hole that is sunk from outside: the shoulder screws' heads sit on it
SPACER = 4.0                # it carries the shoulder's stop key as well, in one piece
# Two rows of M3 threads along its outer face, one pattern for everything that is fixed there: wire clips, boards, later the skin.
# The first from the shoulder's axis, their distance, and each row's distance from the middle line. Our T boards' two holes are two steps apart
UPPER_ROW, UPPER_ROW_STEP, UPPER_ROW_OFF = 71.0, 19.0, 15.0
POCKET_CORNER = 8.0         # radius of a pocket's inside corners: a Ø10 or Ø12 cutter goes round them without stopping

# The upper arm's stops. Shoulder: a key on the spacer, between two pins in the bracket. A web as thick as the spacer leads out to it,
# over the heads of the joint's screws. The joint's own sixteen screws hold it.
# Elbow: one M8 x 40 in the arm's middle, whose ring the forearm's edges meet when it folds either way. It goes in from the outer face, its
# head pulled tight in a recess there, and stands out on the inner side.
KEY = (46.0, 70.0, 19.5)            # from, to (from the shoulder's axis, along the arm), half its height. Its inner end is an arc of the first about
                                    # that axis, clear of the joint's screw heads: so its corners reach under the whole width of the rings
KEY_THICK, KEY_CLEAR = 8.0, 1.5     # what is left between it and the bracket's front
KEY_CORNER = 6.0                    # radius of the two corners where the web leaves the spacer's round
KEY_PIN_R, KEY_PIN_ANGLE, KEY_PIN_OUT = 58.7, 40.6, 7.8     # degrees below level, on both sides; right through the bracket.
                                    # The ring just clears the head of the joint's nearest screw, the drill the rib and the foot
FOLD_AT = 168.0             # from the elbow's axis
FOLD_LONG, FOLD_SINK, FOLD_THREAD = 40.0, 8.5, 13.0     # the screw; how deep its head's recess is; the tapped end of its hole. Before that it is wide
FOLD_HEAD_BORE, FOLD_HOLE = 15.0, 9.0
FOLD_TORQUE = 12.0          # N·m

# The shoulder bracket, one piece: a foot on the base joint's output, an upright that holds the shoulder joint, and
# a rib at each edge. Heights are above the output face, `rear` and `front` along Y from the base joint's axis
SHOULDER_COLLAR = 10.0      # depth of the pocket that centres the shoulder joint's ring: the upright is thicker there
SHOULDER_WIDE = 110.0
FOOT = 8.5                  # the foot's middle: the heads of its M3 x 25 lie on it, under the shoulder joint
FOOT_SIDE = 15.2            # its two sides, under the ribs, are higher
FOOT_CORNER = 12.0          # radius from the foot's middle up into each rib: a Ø20 cutter from behind. The heads beside it lie flat
FOOT_HALF, FOOT_REAR = 55.0, -41.0      # half its width: flush with the ribs
FOOT_RAISE = 3.5            # outside the rim the underside lies this much higher: 1 mm over the turn's stop
FOOT_WINDOW, FOOT_WINDOW_BACK, FOOT_WINDOW_R = 33.0, 29.1, 10.5    # under the shoulder joint the collar is open: half
                            # its width, how far back, corner radius. Two foot screws go down through it
FOOT_TOO_NEAR = 10.0        # no foot screw nearer than this to the middle in front: the seat is above it
SLOT_OUT = (20.0, 27.0)     # the cable's slot from the bore, sideways, round at both ends: width, length. It goes right through; a printed
                            # saddle in it carries the wires clear of the joint's edge
RIB, RIB_LONG = 5.5, 45.0   # thickness; along the foot and up the upright

# The base turn's stop: the ring's pin stands in the top plate in front, a lug hangs under the foot behind
TURN_PIN_AT, TURN_PIN_OUT = 53.0, 8.0         # right through the top plate
TURN_LUG = (45.0, 55.0, 6.0)            # from, to (from the axis), half its width
TURN_LUG_CLEAR = 1.0                    # above the top plate

# The base: a plate on the bench, four posts, and a top plate that holds the base joint
BASE_PLATE = [300.0, 300.0, 12.0]
POST_D = 30.0
POST_AT = 45.0              # each post's centre, this far from the joint's axis along X and along Y
TOP_PLATE = 124.0           # square
TOP_POCKET = 5.0            # depth of the pocket that centres the base joint's ring; the plate is this plus the seat: 12
TOP_CORNER, PLATE_CORNER = 17.0, 15.0   # radius of the two plates' corners
CABLE_ENTRY_D = 40.0        # hole in the base plate under the base joint: the cable's way in, and room for a slip ring
POST_SCREW_HOLE, POST_SCREW_TAP, POST_HEAD_BORE, POST_HEAD_SINK = 6.6, 5.0, 11.0, 6.5   # M6 x 16: heads sunk under the base plate
                                                                    # and into the top plate, where the upper arm passes over them
HOLD_DOWN_HOLE = 9.0        # M8 through the bench
HOLD_DOWN_NEAR = 70.0       # four hold-downs just outside the posts, this far from the axis along X and along Y
HOLD_DOWN_FAR = 125.0       # and four at the plate's corners, the same way
