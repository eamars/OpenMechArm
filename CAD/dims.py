"""The sizes of the parts we make: the one place they are written.

The drawing scripts (CAD/*/*_fusion.py) draw the parts from these; loads.py checks them. Millimetres. docs/mechanics.md says why the parts are as they are.
"""

import math

# ================================================================ holes the parts share

M3_TAP, M8_TAP = 2.5, 6.8   # drawn at the drill size; the shop taps them
ZERO_PIN = 4.0              # a pin through both sides of a joint finds its zero
ZERO_LONG, ZERO_WIDE = 8.0, 4.5     # where the part is thicker, only so much of its hole fits the pin; before that it is wider. A long narrow hole that is not quite straight pinches it
ZERO_SLOT = 5.0             # in the part on the joint's output its hole is a slot this long, pointing at the axis. Turning the joint lines the two
                            # holes up round the axis; nothing lines them up in distance from it, so two round holes would refuse the pin
ZERO_AT = {"J1": (50.5, 209.0), "J2": (50.0, 30.0), "J3": (44.0, 15.0),      # radius and angle of each zero pin
           "J4": (30.5, 125.1), "J5": (30.5, 234.9), "J6": (30.0, 125.1)}        # half way between two of the ring's screws, where both parts keep 1.5 mm or more round it.
                            # J1's stands 12.5 mm from the rim under the foot, so that a cutter's holder passes the rim when the slot is cut, and beside
                            # the shoulder joint's body, where the pin goes in from above
# The marks: at J1 to J3 a magnet in the turning part passes a sensor in the standing one, so the arm knows after a start where it is (ADR-013). For each: the joint's angle at which it
# passes, how far out, and the angle of the magnet in the zero pose, from +x, the way the joint turns
MARKS = {"J1": (20.0, 51.5, 180.0), "J2": (-81.1, 50.0, 3.0), "J3": (-120.9, 47.0, -29.0)}
MARK_MAGNET, MARK_MAGNET_IN = 5.2, {"J1": 3.2, "J2": 3.2, "J3": 1.5}       # its hole for a disc of 5 x 3, glued in: 0.2 below the face, and at J3 1.5 proud, as the gap is wider there
MARK_SENSOR, MARK_WEB = 6.5, 1.0        # the sensor's hole, from the back and flat at its end: so much metal stays before it, which sets the sensor's depth and keeps chips out
MARK_DEEP = {"J1": 14.0, "J2": 16.0, "J3": 31.0}        # what that leaves of the hole, from the part's back
MARK_BOSS = (12.0, 2.0)     # at J3 the sensor's hole ends in a boss that stands out of the face towards the magnet: Ø, how high. 1 of air is left to the magnet
WIRE_EDGE = 1.0             # bevel on the open mouth of a hole that wires pass
WIRE_EDGE_IN = 0.3          # and on the other mouth, on the joint: our hole is no wider than the joint's bore and may stand 0.13 aside, so its edge would be in the wires' way

# Hard stops of the base, shoulder and elbow: a thick polyurethane ring on a hardened pin, at the elbow on an M8 screw,
# which a flat face on the other part runs into. `python sim/dynamics.py stops` has the energy
STOP_PIN = 8.0              # an M8 screw's thread
STOP_RING = {"J1": (30.0, 7.5, "95A"), "J2": (30.0, 7.5, "95A"), "J3": (70.0, 20.0, "80A")}     # outside Ø, length, hardness. The elbow's is a large disc: it gives way further, which spares that gear
STOP_RING_OFF = {"J1": 1.2, "J2": 1.6, "J3": 0.3}       # how far each ring stands off the face its pin stands on; at the shoulder over a screw head beside it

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
CABLE_HOLE = 10.8           # as wide as the joint's bore: one pin through both centres the part (PINS)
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
J4_LEG_MILL = 10.0          # towards the other leg that edge ends in the round a Ø20 cutter leaves, just before the inside corner begins
FILLET = 8.0                # inside corner between the legs: a Ø16 ball cutter leaves it in one pass
SLOT_W, SLOT_L = 10.0, 20.0  # the cable's slot beside J5

# Bracket 2: a plain angle, its floor on J5's output and its head round J6's ring
FLOOR = 9.0                 # on J5's output: the screws' heads are flush with it
FLOOR_HALF = 32.5           # half its width. No wider: it has to stay clear of bracket 1 for two degrees past J5's limit. No narrower: it has to
                            # meet bracket 1 before J6's own body does (CAD/travel.py). The head narrows to it from its round top
GAP = 3.0                   # between J6's ring and the floor, on which the wires come out of J5's bore, backwards
SWING = 36.0                # nothing behind J5's axis is further from it than this: it leaves 14 mm in front of bracket 1 for the cable
BRACKET_2_BACK = 27.5       # and its rear end is cut flat this far behind J5's axis: J6's seat lies 94.4 mm from there, where a Ø20 cutter ends

# The quick mount: the tool flange on J6, the lock ring behind its wall, and the tool plate that every tool has. Heights count from J6's
# output towards the tool, with the ring shut and a tool on; angles as in the tool face's frame, from up towards its y.
# Three balls in the tool plate sit on three pairs of pins in the flange: they place the tool. Three shoulder screws in the tool plate reach
# through the flange, and the ring, turned, draws their heads back: three flat ramps in its front run up on three pads in the wall's back. The ring
# bends a little and is its own spring, and friction holds it (docs/developments_plans/ADR-021-simpler_tool_changer)
FLANGE_D = 82.0             # the wall that carries it all
FLANGE_HUB = 53.0           # what stands on J6's output. The ring turns round it
FLANGE = 14.0
FLANGE_WALL = 8.8           # from here to the front: 5.2 of wall
MOUNT_AT = 34.0             # balls and shoulder screws stand this far out: just outside the foot of a bought tool, Ø63
MOUNT_STUDS = [53.0, 168.0, 293.0]      # the second stands 5 degrees off a third of a turn, so that a tool goes on in one position only
MOUNT_SEATS = [93.0, 213.0, 333.0]
MOUNT_PADS = [116.0, 236.0, 356.0]       # each 23 degrees behind a ball, clear of the ways and of the switch's bay
MOUNT_TURN = 21.0           # degrees from open to where the lock stops as a rule, towards larger angles: as drawn
MOUNT_SHUTS = (12.0, 29.5)  # from here to here it may stop, as the parts come out: before, a head has not gone in; after, no tool is there (CAD/tool_mount.py)
MOUNT_ROOT = 4.0            # radius of the curves where lobes, levers and rests run into a round rim
MOUNT_GAP = 0.3             # between flange and tool plate: only the balls touch
# The balls and pins: bearing balls, bearing rollers of Ø6 x 10, all glued in
BALL, SEAT_PIN, SEAT_PIN_LONG = 8.0, 6.0, 10.0
SEAT_DEEP = 3.5             # the pins lie this deep, a little over half, so that the pocket's sides hold them
SEAT_POCKET = (26.6, 39.4)  # each pair's pocket, from and to this far from the axis: longer than the pins, clear of its round corners
SEAT_PIN_AT = 33.2          # the pins' middles, so that their ends clear the pocket's round corners
SEAT_PIN_CORNER, SEAT_CORNER = 1.5, 2.0       # that pocket's; the deeper ones'
# The shoulder screws: Ø5 x 10 with M4 threads, a washer under each shoulder: on the bare plate it would stand on a ring of metal 0.35 wide
STUD, STUD_LONG, STUD_HEAD, STUD_HEAD_HIGH, STUD_TAP = 5.0, 10.0, 9.0, 4.0, 3.3
STUD_WASHER = (9.0, 4.3, 0.8)       # outside, hole, thick: M4, 300 HV
STUD_SEAT = FLANGE + MOUNT_GAP - STUD_WASHER[2] - STUD_LONG         # where the heads bear on the ring's back. Behind them they pass the heads of J6's own screws with 1.5 mm of air
STUD_WAY = 10.5             # their heads' way through wall and ring: 0.75 to spare on each side
STUD_MOUTH = 1.0            # bevel on those ways in the flange's face: the heads find in from 1.75 off, and draw a tool that lies loose in its holder to the middle
# The lock ring, 7075 with a hard coat. Its angles are counted with the ring open. In its flat back the ways of the three heads, in its front the grooves of the three ramps
RING = 5.0
RING_D = 84.0               # a little wider than the wall: the rim outside the keyholes carries the most, and the studs of a tool's holder push on it as well
RING_BORE, RING_NECK, RING_NECK_TURN = 53.4, 5.8, 31.0       # on the hub of 53.0, both to 0.1: nothing is fitted; the necks' slots go on so many degrees from the ways
RING_LEVER = (55.0, 11.0)   # its two lever ends: how far out, how wide
RING_LEVERS = [-30.0 + MOUNT_TURN, 150.0 + MOUNT_TURN]      # shut as drawn. Open they stand at -30 and 150: so a tool waits in its holder at the angle it always had
RING_ROOT = 3.0             # the curves at the levers' necks: small, so that the open ring meets its stop with flat metal
# The ramps are cut like the flank of a screw thread, so that a pad meets one alike at every angle, and the pads' faces are flanks of the same thread
RAMP_SLOPE = 4.0            # degrees at MOUNT_AT. Friction holds a ramp of 4 degrees 2.3 times over at the least that is assumed (CAD/tool_mount.py)
RAMP_RISE = MOUNT_AT * math.tan(math.radians(RAMP_SLOPE)) * math.pi / 180          # mm a degree
RAMP_ENDS = 28.0            # degrees from open: there a ramp is level with the ring's front. The lock stops some 7 before it
RAMP_GROOVE = (29.4, 40.0, 1.2)     # from and to so far out: inside it stays a rim, 0.9 thick beside the switch's bay; and its flat floor's depth, which begins where the ring is open
RAMP_BEYOND, RAMP_CORNER = 10.0, 3.0        # degrees that the groove goes on past a pad's middle as the ring is open; its end's two corners
RING_MAGNET = (5.2, 2.2)    # a hole for a disc of 5 x 2, which the hard coat makes 0.04 narrower, in each groove's floor, over the steel head of a pad's screw while the ring is open: they keep it there
RING_BAY = (28.5, 8.0, -2.3, -11.3)      # while the ring is open the switch's lever stands in this bay of the bore: how far out, from and to, and the end of the flank that presses the lever in
RING_BAY_CORNER = 1.5       # radius of its corners
RING_PIN = (312.0, 5.0, 32.5)       # J6's zero pin passes the ring here, with no tool on: angle, how wide, how far out
RING_FOR_PIN = 83.0         # degrees from open that the ring is turned for it, by hand, past where it would be shut
RING_PIN_FLANK = 302.0      # and the switch's lever climbs out of that notch again up to here, as the ring is turned on by hand
# The pads: POM, each in a pocket of the wall's back, under an M2 x 3
PAD, PAD_AT, PAD_OUT, PAD_DEEP = (8.0, 8.0, 2.2), 34.7, 0.8, 2.4       # wide, long, its corners; its middle; how far it stands out of the wall there, and how deep in it. In the middle of the
                            # groove: a flat cutter leaves a ridge along both of its walls, as high as 0.15 where a pad ended 0.6 beside one
RING_BACK = FLANGE_WALL - PAD_OUT + (RAMP_ENDS - MOUNT_TURN) * RAMP_RISE - RING     # the shut ring's back over J6's output, as it is drawn: unbent, on its pads. The heads pull it 0.2 off that
PAD_POCKET = (8.1, 8.1, 2.1)              # its corners are for a cutter of 4
PAD_SCREW, PAD_HOLE = 3.0, 2.4          # how long it is under its head; its hole in the pad
PAD_SCREW_AT = 35.3         # and how far out it is: 0.6 beside the pad's middle, as a pad turned round by a half or a quarter would slant the wrong way. So it does not go on
PAD_SINK, PAD_HEAD = 0.4, (4.2, 2.0)    # its head lies so far under the pad's face: that head's hole, and how high it is
# The flange's middle: the contacts' block with the wires under it, and round it, in the wide gaps between J6's screws, a pocket each for the
# block's two ears, which earth the flange too, and the switch that feels the ring's bore
MIDDLE, MIDDLE_FLOOR = 33.0, 3.0
MIDDLE_EARS, MIDDLE_EAR_AT, MIDDLE_EAR, MIDDLE_EAR_FLOOR = [102.6, 282.6], 19.5, 9.0, 8.0
SWITCH_AT, SWITCH_BAY, SWITCH_FLOOR = 10.0, (28.5, 14.2), 3.2         # its angle; how far out the bay goes, through the hub's rim, and how wide; its floor
# The switch hangs on a printed bridge by two M2 x 6 through its own two holes, and the bridge lies on a shelf beside the bay, on one M3 x 10 in a slot. So the switch
# slides 1.5 mm outwards or inwards as it is set, and nothing presses on its case. All in the frame of its angle: outwards, and to the side
SWITCH_HOLES = [(18.4, -3.25), (18.4, 3.25)]        # where the switch's holes come to stand if it clicks just where its maker says; 1.2 mm more or less
BRIDGE, BRIDGE_HEAD = 2.2, 1.4      # printed, whole layers of 0.2; under its M3's head it is thinner, or that head would meet the tool plate
M2_TAP, M2_PLASTIC = 1.6, 1.8       # drawn at the drill size, as every thread; and where it cuts its thread into plastic
BRIDGE_AT, BRIDGE_SLIDE = 9.2, 1.5                  # its underside over J6's output: J6's screws end at 9.0 beside it
BRIDGE_SCREW = (20.0, -32.5)                        # distance and angle, as on the mount. Between two of J6's screws
BRIDGE_ROUND, BRIDGE_INNER = 2.9, 16.4              # its corners' radius; its side towards the contact block, on a circle about J6's axis
BRIDGE_AIR, BRIDGE_EDGE = 0.3, 0.3                  # round it on its shelf; its broken edge, where the switch's two wires pass
BRIDGE_TONGUE, BRIDGE_PLAY = (26.7, 2.2), 0.3      # it reaches out over the switch between the bay's two walls, so far and with corners so round, and is narrower than the bay by so
                            # much. So it can only slide: a screw that is tightened cannot turn it by more than a degree
# What the wrist camera stands on, and the slot for its wires, out over the ear's end; and the rests beside the lever ends
CAMERA_EAR = (69.0, 48.0, 22.0)         # angle, how far out, how wide
CAMERA_SLOT, CAMERA_SLOT_DEEP = 5.0, 3.2
RESTS, REST, REST_END = [19.43, 199.43, 317.0], (49.0, 9.0), 47.0      # for a hand that turns the ring. This far round, and cut off square so far out, they pass the studs of a
                            # tool's holder with 3.4 mm of air wherever J6 stands, also at a holder that stands 1 mm off, where the ring draws the arm over by up to 2.7 mm (sim/change_check.py)
RING_STOP = (44.4, 3.6, 6.5)            # and the third reaches back beside a lever's neck, where the open ring stops, flat on flat: from so far out, down to so far over J6's output, so wide
RING_STOP_ROOT = 2.0        # the curve from that side into the wall's rim: small, so that the key that sets the switch lies flat on it
# The tool plate: round, with a lobe round each ball and shoulder screw. All from its back
TOOL_PLATE, TOOL_PLATE_D = 8.0, 58.0
TOOL_LOBE = 6.5             # radius
TOOL_RESTS = [7.5, 127.5]   # two more lobes, with nothing in them. Without the first a tool would drop through its holder's mouth; the second keeps it in the
                            # recess there after a knock: it shifts by 0.7 mm or so, instead of 2.6, and the mount takes 0.75 (CAD/rack)
TOOL_REST_ROOT = 3.1        # and where those two run into the round: closer to the ball lobes than the others stand, so 4.0 would leave a corner no cutter makes
BALL_HOLE, BALL_CONE_END = 8.2, 3.4     # a hole with a 90 degree bottom, which the ball touches on a circle. The plate ends before the cone does, so it is open in front there, Ø3.6
PIN_ROOM = (27.5, 19.0, 2.8)            # room round the pins, from here outwards: how wide, how deep. The pins begin at 28.2 and must not meet its wall or its round corners, or a
                            # ball is kept off its seat (CAD/tool_mount.py)
ISO_CIRCLE, ISO_CENTRE_D, ISO_M6_TAP, ISO_AT = 50.0, 31.5, 5.0, 48.0        # ISO 9409-1-50-4-M6, for a bought tool. The middle is open, so its collar centres it.
                            # At 48 degrees two of the threads stand as far as they can from the room round the pins. That is too near for a wall between them, so the room goes on
                            # round these two: their thread begins at its floor, 5.2 mm long
ISO_AIR = 0.4               # so far it reaches past the thread's Ø6
PAD_BOARD, PAD_BOARD_DEEP = 40.0, 2.0   # the contacts' board, glued on the ledge round that opening
TOOL_WIRES = (270.0, 10.0, 5.0)         # the tool's wires leave under that board, over the rim: angle, how wide, how deep.
TOOL_FRONT = (21.5, 11.0)              # four M3 threads for what is screwed on from the front, so far to each side: a touch probe's foot comes off there with the pad board glued in
TOOL_EARTH = 253.0          # a lobe with an M3 thread, for the earth lug, on the tool's side
TOOL_MOTOR = (19.0, {15.0: 5.2, 105.0: 5.2, 195.0: 5.2, 285.0: 6.0})    # four M3 x 6 for the gripper's motor, which stands on the plate by its back: how far
                            # out, and at which angle how deep the head lies. All under the pad board; deeper beside the wires' slot, where the gripper's earth lug goes
                            # under the head, as the motor's plug is over that lobe. The heads' pockets are open to the middle: a wall there would be a sliver

# ================================================================ a tool's holder on the bench (CAD/rack)

# One for each tool: a plate on two posts, open towards the arm. The tool comes in from there, a little high, and goes down: its plate then lies in a round
# recess, and the lock ring's two lever ends stand between two studs each. J6 turns, the ring cannot, and the arm is free. Places from the axis of the
# waiting tool: x to the right as seen from the arm, y towards the arm; heights over the bench.
HOLDER_FACE = 170.0         # the tool face of a waiting tool: the longest tool hangs clear of the foot
HOLDER_PLATE = (-74.0, 81.0, -88.0, 26.0)   # from and to, along x and along y. Wider on the side where the hotend's power board swings past the post; no longer
                            # towards the arm, as the wrist camera's plug comes up there
HOLDER_CORNER = 10.0        # radius of its outside corners
HOLDER_MOUTH = (-32.5, 36.0, -66.0)     # from and to along x, and how far back it goes. Any tool goes through that keeps inside a circle of 64 for the first
                            # 11 mm in front of its plate; plug and wires may stand out further, backwards
HOLDER_MOUTH_CORNER = 8.0
HOLDER_PLUG = (40.0, -28.0)                # behind the tool's lobe the mouth is wider on this side, so far out and from here back: as J6 presses the ring shut, the plug
                            # of the gripper's motor swings to 34.7 out here, and a holder 1 mm off and the wrist's way sideways take 3 more (sim/change_check.py)
HOLDER_BALL = (-37.0, -18.0, 7.5, 5.5)     # a notch in the floor on the other side, so far out, from and to along y, its corners' radius, for the 10 mm mill: one of the mount's balls passes there as J6 turns, and
                            # stands 0.15 out of the tool plate's front, up to 0.4 with the tolerances. No wider mouth instead: two lobes rest on the last millimetre of floor beside the notch, and without
                            # them a tool with its weight towards the arm would tip into the mouth (sim/shapes_check.py)
HOLDER_FLOOR, HOLDER_WALL = 3.7, 4.0    # thickness under the tape; and so far its edge stands over a waiting tool's front: a tool slides in 1.5 over it (sim/apps/tool_change.toml)
HOLDER_TAPE = 0.3           # slip tape on the recess's floor and side (UHMW-PE, 3M 5423): the tool turns and slides on it, so the recess is cut wider and deeper by that
HOLDER_AIR = 0.3            # round the tool plate's lobes at the recess's floor, inside the tape. More would let a knocked tool creep by twice as much more
HOLDER_LEAD = 3.0           # bevel on the recess's edge, over most of its depth: a tool let go a little high slides home by its weight, though the holder stands 1 mm off
HOLDER_STUDS = (54.2, 11.75, 62.0)      # beside each lever end, on both sides: how far out their inner round ends are, how far to the side, and the outer ends.
                            # 1.25 of air to the lever end on each side. A holder 1 mm off and turned by 0.8 degrees at once just leaves room for the studs' own places and
                            # the ring's play on its hub, which may take 0.4 of it. J6 turns until the
                            # ring is at its end, so how much it is does not matter otherwise
HOLDER_STUD, HOLDER_STUD_TOP = 10.0, 10.1   # how thick; how high over the tool face: they cover 4.6 of the open ring's edge as a tool is let go. A tool
                            # slides in 5.5 high (sim/apps/tool_change.toml), its lever ends 1.2 over them. A holder 1 mm lower than the arm thinks leaves 3.6 of that edge
HOLDER_POSTS = [(-64.0, -78.0), (71.0, -78.0)]      # round steel posts, bought: Ø20, an M8 x 16 at both ends, from above through the plate, 8 deep in the post, from below out of the foot, 12.5 deep.
                            # Round, as the arm measures itself by touching them from all sides (arm/measures.toml)
HOLDER_POST = 20.0          # the touch probe's are as thick, and milled from aluminium, with M8 x 25
HOLDER_POST_TAP = 18.0      # how deep the bought ones are drilled: 16 of thread
PROBE_POST_FLATS = (17.0, 4.0, 15.0)    # the touch probe's
HOLDER_POST_FLATS = (17.0, 4.0, 10.0)   # two flats near the upper end, for a spanner: how far across, how far under the plate they begin, how long. The end itself stays
                            # round, as a post may stand any way round. Lower down, cables and boards keep a spanner from the touch probe's (CAD/fit.py). No
                            # groove here: the plate ends 10 from the posts' middle (CAD/posts.py)
HOLDER_FOOT = (-80.0, 87.0, -107.0, -49.0, 12.0)    # from and to along x and along y, and how thick
MAST_HOLE = (3.5, -78.0)    # the same foot also carries the fixed camera's mast, a 30 mm profile, in the middle between the two posts' holes: an M8 x 25 from below into its end
# The touch probe's holder stands on the base plate, at the back where nobody works, so that the probe is always there to find the others. The same plate on
# shorter posts, closer together, without a foot; and it is open away from the arm, as its posts have to stand on the base plate
HOTEND_FOOT, HOTEND_FOOT_CORNER = (26.0, 25.0), 11.0        # the hotend's wedge: half its length and width; its corners keep inside the circle of 64 that goes through a holder's mouth
# A springy finger on that wedge's foot. The filament's tube turns the waiting tool a little; the finger's nose then meets the side of the holder's mouth, and the arm finds the tool where it
# looks for it. It has to give, as J6 turns a tool some 2 degrees past its place while it lets go. It lies on the printer's bed, so that it bends along its layers
HOTEND_FINGER = dict(way=60.0, out=31.0, nose=(54.0, 32.65, 2.5), thick=(3.7, 1.9), root=3.0, high=12.0)       # in the wedge's frame: the way that side of the mouth runs as the tool waits; how far
                            # out from the tool's axis its outer face lies; its nose: along that way, out to there, its radius. The mouth's side is at 32.5, and the tool may lie 0.3 further from it in its recess: so the nose touches from the start; how thick it is at its root and at
                            # its nose, so that it bends evenly; the curve it grows out of the wedge with; how high it stands on the tool plate


def _finger_root(f, half, r):
    """Where along its way it begins and how far out the middle of its root's curve lies, and the same of the middle of the wedge's round corner from which it grows."""
    a, x, y = math.radians(f["way"]), r - half[0], half[1] - r
    along, out, n = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a), f["out"] - f["thick"][0] - f["root"]
    return along + math.sqrt((r + f["root"]) ** 2 - (n - out) ** 2), n, along, out


HOTEND_FINGER_ROOT = _finger_root(HOTEND_FINGER, HOTEND_FOOT, HOTEND_FOOT_CORNER)
PROBE_HOLDER = (-125.0, 208.0)          # degrees round J1 and how far out: the waiting probe's axis. There it is clear of the arm's skin and of the control board
PROBE_HOLDER_FACE = 108.0               # its tool face over the bench
PROBE_POSTS = [(-40.0, -78.0), (40.0, -78.0)]   # in the holder's frame, y towards the open side
PROBE_POST_LONG = PROBE_HOLDER_FACE - TOOL_PLATE - HOLDER_TAPE - HOLDER_FLOOR - 12.0         # from the base plate's top up
HOLDER_BOLTS = [(-66.5, -97.0), (73.5, -97.0)]      # M8 through the bench into a steel strip: as far apart as those of the base's strips, so that it is the same strip

# ================================================================ the forearm (docs/mechanics.md)

# One flat solid bar from the elbow joint's output, which opens into a fork round J4. No walls beside J4's plugs, and all the room
# over the bar is left to the board that comes there (arm/bought.toml, "forearm board"). A separate wall, bolted across
# the fork, holds J4 as every joint of the wrist is held. The elbow: PHU17, sixteen holes on a Ø54 circle, each a Ø3.5 clearance
# 9.5 deep with 6 mm of M3 thread below it
FOREARM_BAR, FOREARM_FLAT = 60.0, 20.0      # the bar: width, thickness. No narrower, for the board's four screws; no thicker, as the board lies
                            # under the wires out of J4's bore
FOREARM_END, FOREARM_NECK = 40.0, 40.0      # radius of the round end at the elbow, as wide as that joint, and of the curves from it to the bar
FOREARM_THICK, FOREARM_WIDE = 30.0, 92.0    # the fork, and the wall across it
FORK_LONG, FORK_CURVE = 62.0, 40.0          # the fork's length; radius of the curves that widen the bar to it
FORK_BED = [(20.6, 33.5), (28.6, 29.5), (None, 22.0)]    # steps that follow J4's round body 1 mm off it: down to this far from its
                            # axis, half the width there. The last goes right through
FORK_BED_ON = 4.5           # and so far they go on behind the fork's root, so that their round corners lie clear of the joint's rear edge
FOREARM_FLOOR = 6.0         # left under the elbow screws' heads: M3 x 20, 4.5 mm in the thread
FOREARM_BOARD = ((42.0, 76.0), (-20.0, 18.0))       # four M3 threads carry the board, 8 over the bar: along the arm from the elbow's axis, and from the middle line
FOREARM_SPARE = 34.5        # two more beside the elbow's axis, for whatever comes there: so far from the middle line
ELBOW_CABLE_HOLE = 10.8     # as wide as the joint's bore
WALL_THICK = 12.0           # the end wall
WALL_SCREW_DEEP = 10.5      # M3 x 20 on the wall's flat front, 8 mm in the forearm
WALL_SCREWS = [(36.0, 41.0), (18.0, 41.0), (33.5, 31.5)]   # each on both sides: the offset from J4's axis, across and up
# A tongue on the wall's back lies between the fork's two sides, under J4: it places the wrist and carries it while it is screwed on.
# How far it reaches in, its thickness from the outer face, and the gap on each side of it
WALL_TONGUE = (8.0, 6.0, 0.2)       # as much as an M3 has in its hole, or the tongue would hold the wall where a screw binds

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
PHU20_CABLE_HOLE = 13.0     # as wide as the joint's bore
# Centring on a PHU's output. Its ground diameter (h7, "locate here" on EYOU's drawings) starts only behind an end
# cap 0.5 mm smaller: 4.4 mm behind the output face of a PHU20. Only the shoulder bracket has a rim that reaches it: on the
# others a rim would cost a thicker plate and one more close fit, so a plain pin through both bores centres them (docs/mechanics.md)
RIM_PHU20 = 7.5
RIM_WALL = 3.0
RIM_LEAD = 0.5              # bevel at the rim's mouth: it finds the joint's ground step by itself
PINS = {"J2": 12.97} | dict.fromkeys(("J3", "J4", "J5", "J6"), 10.77)      # pin gauges, bought in steps of 0.01: Ø. Our holes and the PHU14's bore are +0.1 / 0
PIN_LONG = 50.0             # as they are sold. Tape round its last 4 mm stops it and is what one pulls it out by. So it is 12 deep in J2 behind the upper arm, 33.5 thick there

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
UPPER_LOW = (73.0, 0.6)     # round the shoulder that face lies deeper, but for pad and keys: so far out, by so much. The two stop rings pass there, 1 mm beside it
# Two rows of M3 threads along its outer face, one pattern for everything that is fixed there: wire clips, boards, later the skin.
# The first from the shoulder's axis, their distance, and each row's distance from the middle line.
UPPER_ROW, UPPER_ROW_STEP, UPPER_ROW_OFF = 71.0, 19.0, 15.0
POCKET_CORNER = 8.0         # radius of a pocket's inside corners: a Ø10 or Ø12 cutter goes round them without stopping

# The upper arm's stops. Shoulder: two keys on the arm's inner side, one in front and one straight opposite, which meet two rings on the bracket at the same
# moment. They turn against each other, so the joint's bearing gets only what the two differ by (ADR-005). A web as high as the pad leads out to each,
# over the heads of the joint's screws.
# Elbow: one M8 x 40 in the arm's middle, whose ring the forearm's edges meet when it folds either way. It goes in from the outer face, its
# head pulled tight in a recess there, and stands out on the inner side.
KEY = (40.0, 55.5, 12.0)            # from, to, half its height. Both ends are arcs about the shoulder's axis: the inner one clear of the joint's screw heads,
                                    # the outer one 1.5 mm over the base's own stop ring, which the rear key passes when the base stands turned to the side
KEY_BELOW = 9.0                     # degrees the front key lies below the arm's middle line: so far that the stops are met 6 degrees past each end of the travel
KEY_THICK, KEY_CLEAR = 8.0, 1.5     # what is left between it and the bracket's front
KEY_CORNER = 6.0                    # radius of the two corners where the web leaves the pad's round
KEY_PIN_R, KEY_PIN_ANGLE = 56.0, 44.0       # the two stop screws, M8 x 25 from behind: the front one so many degrees below level, the other straight opposite
KEY_PIN_EAR = 9.0           # radius of the upright round that other one, which stands past its round top
KEY_FREE = 5.0              # so far in from the back the hole is wide, that the head can pull; then 12 of thread. The end stands 8 out in front
FOLD_AT = 176.0             # from the elbow's axis: there the straight edge of the forearm's fork meets the disc
FOLD_LONG, FOLD_SINK, FOLD_THREAD = 40.0, 8.5, 13.0     # the screw; how deep its head's recess is; the tapped end of its hole. Before that it is wide
FOLD_HEAD_BORE, FOLD_HOLE = 15.0, 9.0

# The shoulder bracket, one piece: a foot on the base joint's output, an upright that holds the shoulder joint, and
# a straight wall along each side of the foot. Heights are above the output face, `rear` and `front` along Y from the base joint's axis
SHOULDER_COLLAR = 10.0      # depth of the pocket that centres the shoulder joint's ring: the upright is thicker there
SHOULDER_WIDE = 110.0
FOOT = 8.5                  # the foot's middle: the heads of its M3 x 25 lie on it, under the shoulder joint
FOOT_SIDE = 23.5            # a straight wall along each side carries the upright, 15 over the middle: without them it is left with x2.0
FOOT_CORNER = 12.0          # radius from the foot's middle up into each wall: a Ø20 cutter from behind. The heads beside it lie flat
FOOT_HALF, FOOT_REAR = 55.0, -41.0      # half its width: flush with the walls
FOOT_EAR = (10.0, 150.0)     # on the upright's open side, with a spare thread: how far it stands out, and its top
FOOT_EAR_IN = 6.0           # radius of the corner over it
FOOT_RAISE = 3.5            # outside the rim the underside lies this much higher: 1 mm over the turn's stop
FOOT_WINDOW, FOOT_WINDOW_R = 33.0, 10.5     # under the shoulder joint the collar is open, down to the seat's own face: half its
                            # width, corner radius. Two foot screws go down through it
FOOT_TOO_NEAR = 10.0        # no foot screw nearer than this to the middle in front: the seat is above it
SLOT_OUT = (20.0, 27.0)     # the cable's slot from the bore, sideways, round at both ends: width, length. It goes right through; a printed
                            # saddle in it carries the wires clear of the joint's edge
RIB = 5.5                   # how thick those walls are

# The base turn's stop: the ring's screw stands in the top plate in front, a lug hangs under the foot behind
TURN_PIN_AT = 55.0          # M8 x 25 from below, before the joint hangs there: its end stands 10 out on top, 1 mm under the foot
TURN_LUG = (48.0, 55.0, 6.0)            # from, to (from the axis), half its width. The groove between it and the rim is 10.5 wide, for a Ø10 cutter
TURN_LUG_CLEAR = 1.0                    # above the top plate

# The base: a plate on the bench, four posts, and a top plate that holds the base joint
BASE_PLATE = [300.0, 300.0, 12.0]
POST_D = 34.0               # as round as the top plate's corners, and 1.9 mm clear of the joint's body
POST_AT = 45.0              # each post's centre, this far from the joint's axis along X and along Y
TOP_PLATE = 124.0           # square
BASE_SEAT = 5.0             # wall under the base joint's ring: M3 x 10, their heads on the flat top
TOP_POCKET = 10.0           # depth of the pocket that centres its ring. The plate is both together, 15 thick: all of it is cut from below
TOP_CORNER, PLATE_CORNER = POST_D / 2, 15.0     # radius of the two plates' corners
POST_GROOVE = (22.4, 3.0)   # straight across each corner of the top plate, from below: how wide, how deep. The posts' flat upper ends stand in them, so that no post turns
                            # with its screw. Wider, the plate's round corner leaves too little metal outside it (CAD/posts.py)
POST_FLATS = (22.0, 18.0)   # a post's upper end: how far across its two flats, how long they are. What stands out of the groove takes a spanner
CABLE_ENTRY_D = 40.0        # hole in the base plate under the base joint: the cable's way in, and the wire clamp's foot
POST_SCREW_HOLE, POST_TAP_DEEP, POST_HEAD_BORE, POST_HEAD_SINK = 9.0, 27.0, 15.0, 8.5    # M8 x 25 at both ends of a post: 13 mm in it on
                            # top, their heads on the top plate; 21 in it below, their heads sunk under the base plate
HOLD_DOWN_HOLE = 9.0        # M8 through the bench
BENCH_TOP = 30.0            # its wooden top (assumed: no bench is bought yet)
BENCH_STRIP = (200.0, 40.0, 10.0)   # steel, under the bench: two of those M8 end in it, 140 apart
HOLD_DOWN_NEAR = 70.0       # the four hold-downs just outside the posts, this far from the axis along X and along Y
HOLD_DOWN_FAR = 125.0       # four more holes at the plate's corners, the same way: spare, for a bench that proves too soft (docs/mechanics.md, "Base")
