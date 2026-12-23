"""The sizes of the parts we make: the one place they are written.

The drawing scripts (CAD/*/*_fusion.py, inside Fusion) draw the parts from these; loads.py checks
them (outside Fusion). Millimetres. docs/004-wrist-parts.md, docs/005-forearm.md,
docs/006-upper-arm-shoulder-base.md, docs/008-redraw-and-covers.md and docs/011-machining-balance.md say why each has its value.
"""

# ================================================================ holes the parts share

M3_TAP, M4_TAP = 2.5, 3.3   # drawn at the drill size; the shop taps them
COVER_TAP_DEEP = 8.0        # M3 threads that hold printed covers and cable clips
ZERO_PIN, ZERO_PIN_WRIST = 4.0, 3.0     # a pin through both sides of a joint finds its zero
ZERO_AT = {"J1": (50.0, 205.0), "J2": (50.0, 40.0), "J3": (44.0, 15.0),      # radius and angle of each zero pin
           "J4": (30.0, 180.0), "J5": (30.0, 135.0), "J6": (28.5, 349.0)}
WIRE_EDGE = 1.0             # bevel on the open mouth of a hole that wires pass; the other mouth lies on a joint, whose
                            # own bore is narrower, so no wire touches it

# Hard stops of the base, shoulder and elbow: a hardened pin with a loose thick polyurethane ring on it,
# which a flat face on the other part runs into. `python sim/dynamics.py stops` has the energy
STOP_PIN = 8.0              # pressed into its hole
STOP_RING = {"J1": (25.0, 7.5, "90A"), "J2": (28.0, 7.5, "80A"), "J3": (35.0, 14.0, "70A")}     # outside Ø, length, hardness
STOP_WASHER = (16.0, 8.4, 1.6)          # M8 washer under the elbow's ring (ISO 7089): outside and inside Ø, thickness
STOP_RING_OFF = {"J1": 0.3, "J2": 0.3, "J3": STOP_WASHER[2]}      # how far the ring stands off the face its pin stands on

# ================================================================ the wrist (docs/004)

# Holding an RHU joint
SEAT = 6.0                  # wall under the M2.5 heads: an M2.5 x 10 screw then has 4 mm in the ring
POCKET = 3.0                # depth of the Ø52 pocket that centres the ring (the ring is 4.7 long)
BORE_EXTRA = 0.4            # the bore for the output stage, over the stage's diameter
M25_HOLE = 2.7

# Bolting onto an RHU joint's output
M3_HOLE = 3.4
M3_HEAD_BORE = 6.5
M3_UNDER_HEAD = 4.0         # an M3 x 8 screw then has 4 mm in the output's 5 mm deep thread
PIN_HOLE = 2.0
CABLE_HOLE = 12.0           # over the joint's 8 mm bore: EYOU's lead comes out with its plug on, 11.6 across
PIN_RELIEF = 5.0            # round each of those joints' two pins, down to the seats of the screws beside them
EDGE = 0.5                  # bevel on the other edges that wires lie across
BLUNT = 3.0                 # outside corners that a hand can meet are rounded or cut off by this much

# Bracket 1
LEG = 56.0                  # height of both legs: the Ø52 pocket plus 2 mm of wall each side
J4_LEG = 12.0               # thickness of the leg on J4's output: the arm's weakest place
J4_LEG_FRONT = 36.0         # its height at its front face: the edges are cut back from LEG so that
                            # bracket 2 can swing past 110 degrees before it meets them
J5_COVER_SCREWS = [(48.0, 21.0), (48.0, -21.0), (28.5, 24.0), (23.0, -23.5)]    # M3 for the cover over J5, in the leg's outer face:
                            # from J5's axis towards J4, and upwards. None beside the joint: the leg is only 2 mm wider than its
                            # pocket. The upper one of the second pair stands clear of J5's zero pin, the lower one of the wires' post
J5_POCKET = 6.0             # J5's ring sits deeper than the others', so that the leg holding it is 12 thick
FILLET = 8.0                # inside corner between the legs: a Ø16 ball cutter leaves it in one pass, 70 mm down
SLOT_W, SLOT_L = 10.0, 20.0  # the cable's slot beside J5

# Bracket 2
FLOOR = 9.0                 # on J5's output
SIDE = 4.0                  # the two side walls,
SIDE_HIGH = 14.0            # and how high they stand on the floor: higher adds weight and no stiffness
GAP = 2.0                   # between J6's body and the channel's walls
SWING = 33.5                # nothing behind J5's axis is further from it than this: it leaves
                            # 8 mm in front of bracket 1 for the cable (docs/003)
BRACKET_2_BACK = 28.0       # and its rear end is cut flat this far behind J5's axis: 94 mm from there to its front, where a Ø20 cutter ends
CORNER = 10.5               # radius of the channel's two inside corners: a Ø20 cutter reaches their 60 mm

# Tool flange, ISO 9409-1-50-4-M6
FLANGE_D = 63.0
FLANGE = 8.0
ISO_CIRCLE = 50.0
ISO_CENTRE_D = 31.5         # centring recess
ISO_M6_TAP = 5.0
ISO_PIN_D = 6.0
ISO_PIN_DEPTH = 6.0
PIN_2 = (26.8, 296.0)       # our tools' second pin, the same hole: radius and angle. Straight opposite, the wires' slot is in the way
# Ears round the rim, all as thick as the flange. Each: the angle it points to; how far it reaches to either side of that line,
# and out from the axis; radius of its outer corners
EAR_ROOT = 3.5              # radius where an ear runs into the rim
FLANGE_EARS = [(55.0, -8.0, 8.0, 46.0, 8.0), (325.0, -8.0, 8.0, 46.0, 8.0),       # two hand screws
               (180.0, -21.0, 17.8, 44.7, 8.0),                                    # the third, and the camera's bracket beside it
               (250.0, -14.5, 14.5, 39.5, 4.0)]                                    # the tool plug's holder
# Slots for the wires, level with the middle's floor, in the tool face's frame: width and way
FLANGE_SLOTS = [(7.0, [(-15.0, -7.0), (-32.3, 11.8)]), (7.0, [(-17.5, 0.5), (-26.5, 5.5)]),            # to the plug
                (7.0, [(10.0, 4.7), (16.9, 7.9)]), (4.0, [(16.9, 7.9), (9.6, 17.5)]), (5.0, [(9.6, 17.5), (9.6, 50.0)])]   # to the camera
# Round pockets where slots, screw recesses and the middle meet: without them thin tips of metal are left standing
FLANGE_POCKETS = [(11.0, (-15.0, -7.0)), (8.0, (-17.5, 0.5)), (12.0, (10.5, 10.5))]

# ================================================================ the forearm (docs/005)

# Like the upper arm: a 30 mm block with one pocket milled in its cable side, so that its two long
# edges stay deep and stiff. One end bolts onto the elbow joint's output (PHU17: sixteen holes on a
# Ø54 circle, each a Ø3.5 clearance 9.5 deep with 6 mm of M3 thread below it). A separate wall,
# bolted and pinned across the other end, holds J4 as every RHU joint is held.
FOREARM_THICK = 30.0
FOREARM_WIDE = 82.0
FOREARM_RIM = 10.0          # width of the two long edges
FOREARM_FLOOR = 6.0         # left under the pocket; the elbow screws' heads sit on it: M3 x 20, 4.5 mm in the thread
FOREARM_STEP_AT = 20.0      # the last part of the pocket, this far from the end wall, is shallower,
FOREARM_STEP = 15.0         # leaving this much metal for the wall's screws
ELBOW_CABLE_HOLE = 11.0     # at the joint's 10.8 mm bore
WALL_THICK = 12.0           # the end wall
M4_HOLE, M4_DEEP = 4.5, 11.0     # M4 x 20 on the wall's flat front, 8 mm in the forearm
WALL_SCREWS = [(35.0, 14.0), (35.0, 32.0), (17.0, 36.0)]   # each on both sides: the offset from J4's axis, across and up
WALL_PIN, WALL_PIN_DEEP, WALL_PIN_AT = 4.0, 8.0, (26.0, 36.0)          # two locating pins, the same way

# ================================================================ upper arm, shoulder bracket, base (docs/006)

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
# cap 0.5 mm smaller: 4.4 mm behind the output face of a PHU20. Only the shoulder bracket has a rim that reaches it: on the upper
# arm and the forearm a rim would cost a clamping and a thicker plate, so a turned plug through both bores centres them (docs/011)
RIM_PHU20 = 7.5
RIM_WALL = 3.0
PLUGS = {"J2": (13.0, 13.5), "J3": (10.8, 11.0)}       # the plugs: Ø in the joint's bore, Ø in the bar's

# The upper arm: one flat plate from the shoulder joint's output to the elbow joint's ring, with one
# pocket milled in its outer side, where the cable runs. A flat lid screwed over the pocket closes
# the box: without it the arm twists three times as much. A loose spacer lies between it and the shoulder joint
UPPER_THICK = 30.0
UPPER_WIDE = 96.0
UPPER_RIM = 10.0            # width of the two long edges
UPPER_FLOOR = 5.0           # left under the pocket; the shoulder screws' heads sit on it
UPPER_POCKET_END = 50.0     # the pocket stops this far before the elbow joint's axis
LID_THICK = 2.0             # aluminium sheet, laser cut to the arm's outline
SPACER, SPACER_HOLE = 4.0, 4.0      # aluminium sheet, laser cut: no hole in it is narrower than it is thick
LID_WINDOW = (205.0, 243.0, 16.0)       # where the cable comes out to the elbow joint's rear: from, to, half its height
# The lid's 17 screws, M3 x 8: all its own, metal on metal. Along the bar and across it
LID_SCREWS = [(10.0, 41.5), (90.0, 41.5), (128.0, 41.5), (250.0, 41.5)]     # from the shoulder's axis, on both sides
LID_SCREWS_SHOULDER = [(-41.5, 0.0), (50.0, 41.5), (50.0, -41.5), (165.0, 41.5), (165.0, -41.5)]     # from the shoulder's axis
LID_SCREWS_ELBOW = [(-85.0, 41.5), (-85.0, -41.5), (34.0, 28.55), (34.0, -28.55)]                    # from the elbow's
COVER_PASS = 4.0            # hole in the lid where a cover's screw passes to its own thread: wider than a screw hole
POCKET_CORNER = 8.0         # radius of a pocket's inside corners: a Ø10 or Ø12 cutter goes round them without stopping

# The upper arm's stops. Shoulder: a loose key on its inner face, between two pins in the bracket. Two dowels carry the hit into
# the plate, two M3 screws, sunk in the key, only hold it on.
# Elbow: one pin in its middle, which the forearm's edges meet when it folds either way.
KEY = (46.0, 70.0, 19.5)            # from, to (from the shoulder's axis, along the arm), half its height. Its inner end is an arc of the first about
                                    # that axis, clear of the joint's screw heads: so its corners reach under the whole width of the rings
KEY_THICK, KEY_CLEAR = 8.0, 1.5     # plate; what is left between it and the bracket's front
KEY_DOWEL, KEY_DOWEL_AT, KEY_SCREW_AT = 4.0, (58.0, 13.0), (64.0, 6.0)    # places from the shoulder's axis: along the arm, and to both sides
KEY_DOWEL_HOLE = 4.1                # in the key; pressed into the arm only, since two tight pairs would not line up
KEY_UNDER_HEAD = 4.8                # M3 x 10: 5 mm in the upper arm's floor
KEY_PIN_R, KEY_PIN_ANGLE, KEY_PIN_OUT = 58.7, 40.6, 7.8     # degrees below level, on both sides; right through the bracket.
                                    # The ring just clears the head of the joint's nearest screw, the drill the rib and the foot
FOLD_PIN_AT, FOLD_PIN_OUT, FOLD_PIN_LONG = 155.0, 16.0, 32.0     # from the elbow's axis
FOLD_BOSS_D, FOLD_BOSS = 22.0, 20.0     # the boss it sits in; its hole goes right through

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
SHOULDER_COVER_AT = (44.0, 7.6)         # M3 in the foot's rear edge for the shoulder's cover: from the middle, up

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

# ================================================================ printed covers (docs/008)

# ABS on the owner's printer: outer face on the bed, so every facet leans 45 degrees or more and
# needs no support. Hole and wall sizes are from the owner's printing rules.
COVER_WALL = 2.0
COVER_INSET = 1.0           # the metal shows as a thin dark line around each cover
COVER_BOSS, COVER_HEAD, COVER_HOLE = 9.0, 6.2, 3.4      # Ø around, Ø of the screw head's recess, Ø of its hole
COVER_LAND = 3.0            # plastic under the screw head: M3 x 10 through the lid, M3 x 8 elsewhere
LAYER = 0.2
UPPER_COVER_H = 13.0        # height of the upper arm's cover above the metal
ELBOW_COVER_H = 74.0        # and of the one over the elbow joint: 24 mm behind the joint for its plugs
COVER_SPLIT = 110.0         # the two meet this far before the elbow's axis
FOREARM_COVER_H = 43.0      # clears J4 by 2.5 mm
J5_COVER_H = 60.0           # over J5's back: its plugs stand 47 mm off the leg, their wires and clamp 57
J5_COVER_OUT = 1.0          # it stands this far outside the leg all round, to pass the joint
SHOULDER_COVER_R, SHOULDER_COVER_BACK = 48.5, 31.0     # radius about the shoulder's axis; room behind the joint
SHOULDER_COVER_DOOR = 34.0  # half the width of its opening below, for the cable

# the covers' screws: along the bar from the joint's axis, and across it. A cover's screw holds the cover and nothing else:
# those of the two on the upper arm pass the lid in wider holes, between the lid's own screws, into threads of their own
UPPER_COVER_SCREWS = [(-31.8, 26.7), (-31.8, -26.7), (30.0, 41.5), (30.0, -41.5), (177.5, 41.5), (177.5, -41.5)]     # from the shoulder
ELBOW_COVER_SCREWS = [(-97.5, 41.5), (-97.5, -41.5), (-25.0, 41.5), (-25.0, -41.5)]                  # from the elbow: none in the thin
                                                            # ring round the joint, where a wider hole would leave the lid 1.7 mm
FOREARM_COVER_SCREWS = [(-36.0, 0.0), (30.0, 35.0), (30.0, -35.0), (135.0, 35.0), (135.0, -35.0)]    # from the elbow
# Air gaps: slots through both long sides, low and high, so that warm air rises through (over the shoulder joint: through the top).
# From the first to the last along the bar, and from the metal: from, to
AIR_WIDE, AIR_EVERY = 3.0, 6.0
SHOULDER_AIR, ELBOW_AIR, FOREARM_AIR = (-18.0, 18.0, 15.0, 80.0), (5.0, 59.0, 12.0, 60.0), (41.0, 95.0, 5.0, 26.0)
COVER_GAP = 0.4             # between two covers, and between a cover and the forearm's end wall
# Facets: two share each round end, turned this far to either side. For each cover, the facets along
# its sides and at its end: distance from the joint's axis + height above the metal
FACET_TURN = 40.0
SHOULDER_FACETS, UPPER_FACETS = (124.0, 124.0), (53.0, 53.0)
ELBOW_FACETS, FOREARM_FACETS = (98.0, 98.0), (54.0, 54.0)
J5_FACETS = (85.0, 76.0)
J5_AIR = (-12.0, 12.0, 10.0, 38.0)

# The base's covers: four flat panels, each between two posts, so that the posts stay in sight. Each stands on the base plate on
# a foot outside, where a key reaches its two screws past the top plate's edge; two ribs up its inside keep it flat
BASE_COVER_AT = 59.0        # a panel's inner face, from the axis: its outer face lies 1 mm inside the top plate's edge
BASE_COVER_HALF = 38.5      # half its width: 1 mm from each post
BASE_COVER_FOOT = 10.0      # the foot's width; COVER_LAND thick
BASE_COVER_SCREWS = (66.0, 32.0)        # from the axis, and to each side of the panel's middle
BASE_COVER_RIB = (27.0, 10.0)           # the ribs: from the panel's middle, and how far they stand in
BASE_COVER_DOOR = (26.0, 24.0)          # the rear panel's opening for the cable: half its width, and its height
BASE_AIR = (-21.0, 21.0, (8.0, 30.0), (72.0, 96.0))     # slots between the ribs: first, last; low and high, from the base plate
