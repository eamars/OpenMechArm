"""The sizes of the parts we make: the one place they are written.

The drawing scripts (CAD/*/*_fusion.py, inside Fusion) draw the parts from these; loads.py checks
them (outside Fusion). Millimetres. docs/mechanics.md says why the parts are as they are.
"""

# ================================================================ holes the parts share

M3_TAP, M8_TAP = 2.5, 6.8   # drawn at the drill size; the shop taps them
ZERO_PIN = 4.0              # a pin through both sides of a joint finds its zero
ZERO_SLOT = 5.0             # in the part on the joint's output its hole is a slot this long, pointing at the axis. Turning the joint lines the two
                            # holes up round the axis; nothing lines them up in distance from it, so two round holes would refuse the pin
ZERO_AT = {"J1": (52.0, 209.0), "J2": (50.0, 30.0), "J3": (44.0, 15.0),      # radius and angle of each zero pin
           "J4": (30.5, 125.1), "J5": (30.5, 234.9), "J6": (30.0, 125.1)}        # half way between two of the ring's screws, where both parts keep 1.5 mm or more round it.
                            # J1's stands 14 mm from the rim under the foot, so that a cutter's holder passes the rim when the slot is cut, and beside
                            # the shoulder joint's body, where the pin goes in from above
WIRE_EDGE = 1.0             # bevel on the open mouth of a hole that wires pass; the other mouth lies on a joint, whose
                            # own bore is narrower, so no wire touches it

# Hard stops of the base, shoulder and elbow: a thick polyurethane ring on a hardened pin, at the elbow on an M8 screw,
# which a flat face on the other part runs into. `python sim/dynamics.py stops` has the energy
STOP_PIN = 8.0              # an M8 screw's thread
STOP_RING = {"J1": (30.0, 7.5, "80A"), "J2": (30.0, 7.5, "80A"), "J3": (30.0, 15.0, "80A")}     # outside Ø, length, hardness
STOP_RING_HIGH = 7.5        # one ring; at the elbow two lie on each other
STOP_RING_OFF = {"J1": 1.2, "J2": 1.2, "J3": 0.3}       # how far each ring stands off the face its pin stands on; at the shoulder over a screw head beside it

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
SLOT_CORNER = 2.0           # the upright corners where the tool flange's slots run out
EDGE = 0.5                  # bevel on the other edges that wires lie across
BLUNT = 3.0                 # outside corners that a hand can meet are rounded or cut off by this much

# Bracket 1
LEG = 75.0                  # height of the leg that holds J5: the Ø70 pocket plus 2.5 mm of wall each side
J4_LEG = 12.0               # thickness of the leg on J4's output
J4_LEG_END = 30.0           # from the other leg's height it narrows to a round end of this radius. The load runs from the output screws towards
                            # J5, so metal beyond them would only weigh
J4_LEG_EDGE = 3.0           # its front edges are cut off by this much: bracket 2's rear end passes there at J5's full bend. That leaves
                            # 1.7 mm of wall round the recesses of the outer screws' heads
J5_POCKET = 7.0             # J5's ring sits deeper than the others', so that the leg holding it is 12 thick
FILLET = 8.0                # inside corner between the legs: a Ø16 ball cutter leaves it in one pass
SLOT_W, SLOT_L = 10.0, 20.0  # the cable's slot beside J5

# Bracket 2: a plain angle, its floor on J5's output and its head round J6's ring
FLOOR = 9.0                 # on J5's output: the screws' heads are flush with it
FLOOR_HALF = 32.5           # half its width. No wider: it has to stay clear of bracket 1 for two degrees past J5's limit. No narrower: it has to
                            # meet bracket 1 before J6's own body does (CAD/travel.py). The head narrows to it from its round top
GAP = 3.0                   # between J6's ring and the floor, on which the wires come out of J5's bore, backwards
SWING = 36.0                # nothing behind J5's axis is further from it than this: it leaves 14 mm in front of bracket 1 for the cable
BRACKET_2_BACK = 27.5       # and its rear end is cut flat this far behind J5's axis: J6's seat lies 94.4 mm from there, where a Ø20 cutter ends

# Tool flange, ISO 9409-1-50-4-M6: a plain round plate. Tools, camera, plug and earth lug have their screws round its rim
FLANGE_D = 70.0             # as wide as J6 itself
FLANGE_LOBE, FLANGE_ROOT = 11.0, 6.0        # round each of the tools' three M6 a lobe this wide, which runs into the rim with this radius. They stand 34.5 mm
                            # out, where their heads clear the gripper's motor; everything else lies inside J6's outline
FLANGE = 10.0
ISO_CIRCLE = 50.0
ISO_CENTRE_D = 31.5         # centring recess
ISO_M6_TAP = 5.0
ISO_AT = 23.6               # the first of the four M6, as an angle about J6's axis. The pattern stands turned, so that it misses J6's screws
TOOL_PINS = [(27.0, 57.0), (30.5, 218.0)]       # the holes for two pins that place a tool, for the hotend: radius and angle. The ISO pattern's own pin
                            # is left out: it would stand between two of J6's screws
TOOL_PIN_D, TOOL_PIN_DEEP = 6.0, 6.0
# Slots for the wires, straight from the middle to the rim, level with the middle's floor, in the tool face's frame: width and way
FLANGE_SLOTS = [(7.0, [(-10.0, -1.56), (-40.0, -1.56)]), (5.0, [(-0.5, 10.0), (-2.2, 42.0)])]      # to the plug; to the camera. Both open at the rim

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
PHU17_SEAT = 6.0            # wall under the ring at the elbow joint
ELBOW_UNDER_HEAD = 5.0      # its screws' heads are sunk 1 mm from the inner face: the M3 x 10 of every other joint, 5 mm in the 6 mm deep thread.
                            # They lie 2.5 mm clear of the forearm
PHU20_SEAT = 7.0            # the same at the shoulder joint
SHOULDER_UNDER_HEAD = 5.0   # there the heads are sunk 2 mm, for the same 5 mm in the thread
PHU_POCKET = 5.0            # depth of the pocket that centres the ring
PHU_BORE_EXTRA = 2.0        # the bore in front of the ring, over the output's diameter
RIM_BORE_EXTRA = 8.0        # the same at the base joint, where the shoulder bracket's rim turns in it

# Bolting onto a PHU20's output: sixteen holes on a Ø62 circle, each a Ø3.5 clearance 11.5 deep
# with the M3 thread below it
PHU20_UNDER_HEAD = 8.5      # an M3 x 25 screw then has 5 mm in the 6 mm deep thread (4.5 mm in the upper arm)
PHU20_CABLE_HOLE = 13.5     # at the joint's 13 mm bore
# Centring on a PHU's output. Its ground diameter (h7, "locate here" on EYOU's drawings) starts only behind an end
# cap 0.5 mm smaller: 4.4 mm behind the output face of a PHU20. Only the shoulder bracket has a rim that reaches it: on the
# others a rim would cost a thicker plate and one more close fit, so a turned plug through both bores centres them (docs/mechanics.md)
RIM_PHU20 = 7.5
RIM_WALL = 3.0
PLUGS = {"J2": (13.0, 13.5)} | dict.fromkeys(("J3", "J4", "J5", "J6"), (10.8, 11.0))      # the plugs: Ø in the joint's bore, Ø in our part's

# The upper arm: one solid bar from the shoulder joint's output to the elbow joint's ring, narrow between two round ends. Alone it
# is as stiff as a wide pocketed bar with a screwed lid (docs/mechanics.md). Wires, boards and clips lie on its outer face,
# under the skin to come. On its inner side a round pad stands on the shoulder joint's output, and beside the pad the key of the
# shoulder's stop: all one piece, as that side is cut anyway to make the pad's face flat
UPPER_THICK = 30.0
UPPER_WIDE = 52.0
UPPER_END = 48.0            # radius of both round ends: round the elbow joint, and out to each joint's zero pin
UPPER_NECK = 60.0           # radius of the four curves between bar and ends
UPPER_FLOOR = 5.0           # left at the inner face under a hole that is sunk from outside: the shoulder screws' heads sit on it
UPPER_PAD = 4.0             # how far the pad stands out of the inner face: so far the bar is off the shoulder joint's output
# Two rows of M3 threads along its outer face, one pattern for everything that is fixed there: wire clips, boards, later the skin.
# The first from the shoulder's axis, their distance, and each row's distance from the middle line. Our T boards' two holes are two steps apart
UPPER_ROW, UPPER_ROW_STEP, UPPER_ROW_OFF = 71.0, 19.0, 15.0
POCKET_CORNER = 8.0         # radius of a pocket's inside corners: a Ø10 or Ø12 cutter goes round them without stopping

# The upper arm's stops. Shoulder: a key on the arm's inner side, between two screws in the bracket. A web as high as the pad leads out to it,
# over the heads of the joint's screws.
# Elbow: one M8 x 40 in the arm's middle, whose ring the forearm's edges meet when it folds either way. It goes in from the outer face, its
# head pulled tight in a recess there, and stands out on the inner side.
KEY = (40.0, 70.0, 19.5)            # from, to (from the shoulder's axis, along the arm), half its height. Its inner end is an arc of the first about
                                    # that axis, clear of the joint's screw heads: so its corners reach under the whole width of the rings
KEY_THICK, KEY_CLEAR = 8.0, 1.5     # what is left between it and the bracket's front
KEY_CORNER = 6.0                    # radius of the two corners where the web leaves the pad's round
KEY_PIN_R, KEY_PIN_ANGLE = 56.0, 44.0       # the two stop screws, M8 x 25 from behind: degrees below level, on both sides. The head lies on the back, clear of the foot's wall
KEY_FREE = 5.0              # so far in from the back the hole is wide, that the head can pull; then 12 of thread. The end stands 8 out in front
FOLD_AT = 168.0             # from the elbow's axis
FOLD_LONG, FOLD_SINK, FOLD_THREAD = 40.0, 8.5, 13.0     # the screw; how deep its head's recess is; the tapped end of its hole. Before that it is wide
FOLD_HEAD_BORE, FOLD_HOLE = 15.0, 9.0
FOLD_TORQUE = 12.0          # N·m

# The shoulder bracket, one piece: a foot on the base joint's output, an upright that holds the shoulder joint, and
# a straight wall along each side of the foot. Heights are above the output face, `rear` and `front` along Y from the base joint's axis
SHOULDER_COLLAR = 10.0      # depth of the pocket that centres the shoulder joint's ring: the upright is thicker there
SHOULDER_WIDE = 110.0
FOOT = 8.5                  # the foot's middle: the heads of its M3 x 25 lie on it, under the shoulder joint
FOOT_SIDE = 23.5            # a straight wall along each side carries the upright, 15 over the middle: without them it is left with x2.0
FOOT_CORNER = 12.0          # radius from the foot's middle up into each wall: a Ø20 cutter from behind. The heads beside it lie flat
FOOT_HALF, FOOT_REAR = 55.0, -41.0      # half its width: flush with the walls
FOOT_RAISE = 3.5            # outside the rim the underside lies this much higher: 1 mm over the turn's stop
FOOT_WINDOW, FOOT_WINDOW_R = 33.0, 10.5     # under the shoulder joint the collar is open, down to the seat's own face: half its
                            # width, corner radius. Two foot screws go down through it
FOOT_TOO_NEAR = 10.0        # no foot screw nearer than this to the middle in front: the seat is above it
SLOT_OUT = (20.0, 27.0)     # the cable's slot from the bore, sideways, round at both ends: width, length. It goes right through; a printed
                            # saddle in it carries the wires clear of the joint's edge
RIB = 5.5                   # how thick those walls are

# The base turn's stop: the ring's screw stands in the top plate in front, a lug hangs under the foot behind
TURN_PIN_AT = 55.0          # M8 x 25 from below, before the joint hangs there: its end stands 10 out on top, 1 mm under the foot
TURN_LUG = (45.0, 55.0, 6.0)            # from, to (from the axis), half its width
TURN_LUG_CLEAR = 1.0                    # above the top plate

# The base: a plate on the bench, four posts, and a top plate that holds the base joint
BASE_PLATE = [300.0, 300.0, 12.0]
POST_D = 34.0               # as round as the top plate's corners, and 1.9 mm clear of the joint's body
POST_AT = 45.0              # each post's centre, this far from the joint's axis along X and along Y
TOP_PLATE = 124.0           # square
BASE_SEAT = 5.0             # wall under the base joint's ring: M3 x 10, their heads on the flat top
TOP_POCKET = 10.0           # depth of the pocket that centres its ring. The plate is both together, 15 thick: all of it is cut from below
TOP_CORNER, PLATE_CORNER = POST_D / 2, 15.0     # radius of the two plates' corners
CABLE_ENTRY_D = 40.0        # hole in the base plate under the base joint: the cable's way in, and room for a slip ring
POST_SCREW_HOLE, POST_TAP_DEEP, POST_HEAD_BORE, POST_HEAD_SINK = 9.0, 25.0, 15.0, 8.5    # M8 x 25 at both ends of a post: 10 mm in it on
                            # top, their heads on the top plate; 21 in it below, their heads sunk under the base plate
HOLD_DOWN_HOLE = 9.0        # M8 through the bench
HOLD_DOWN_NEAR = 70.0       # four hold-downs just outside the posts, this far from the axis along X and along Y
HOLD_DOWN_FAR = 125.0       # and four at the plate's corners, the same way
