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
STOP_RING = {"J1": (30.0, 7.5, "95A"), "J2": (30.0, 7.5, "95A"), "J3": (70.0, 20.0, "80A")}     # outside Ø, length, hardness. The elbow's is a large disc: it gives way further, which spares that gear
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
# output towards the tool, with the ring locked and a tool on; angles as in the tool face's frame, from up towards its y.
# Three balls in the tool plate sit on three pairs of pins in the flange: they place the tool. Three shoulder screws in the tool plate reach
# through the flange, and the ring, turned by MOUNT_TURN, pulls their heads back against disc springs: that holds it
FLANGE_D = 82.0             # the wall that carries it all
FLANGE_HUB = 53.0           # what stands on J6's output. The ring turns round it
FLANGE = 14.0
FLANGE_WALL = 8.4           # from here to the front: 5.6 of wall
MOUNT_AT = 34.0             # balls, shoulder screws and springs all stand this far out: just outside the foot of a bought tool, Ø63
MOUNT_STUDS = [53.0, 168.0, 293.0]      # the second stands 5 degrees off a third of a turn, so that a tool goes on in one position only
MOUNT_SEATS = [93.0, 213.0, 333.0]
MOUNT_SPRINGS = [116.0, 237.5, 351.5]   # where the ring has room for them between its keyholes, open and locked
MOUNT_TURN = 30.0           # degrees from open to locked, towards larger angles
MOUNT_ROOT = 4.0            # radius of the curves where lobes, levers and rests run into a round rim
MOUNT_GAP = 0.3             # between flange and tool plate: only the balls touch
# The balls and pins: bearing balls, bearing rollers of Ø6 x 10, all glued in
BALL, SEAT_PIN, SEAT_PIN_LONG = 8.0, 6.0, 10.0
SEAT_DEEP = 3.5             # the pins lie this deep, a little over half, so that the pocket's sides hold them
SEAT_POCKET = (26.6, 39.4)  # each pair's pocket, from and to this far from the axis: longer than the pins, clear of its round corners
SEAT_PIN_AT = 33.2          # the pins' middles, so that their ends clear the pocket's round corners
SEAT_PIN_CORNER, SEAT_CORNER = 1.5, 2.0       # that pocket's; the deeper ones'
# The shoulder screws: Ø5 x 10 with M4 threads
STUD, STUD_LONG, STUD_HEAD, STUD_HEAD_HIGH, STUD_TAP = 5.0, 10.0, 9.0, 4.0, 3.3
STUD_WAY = 10.5             # their heads' way through wall and ring: 0.75 to spare on each side
STUD_MOUTH = 1.0            # bevel on those ways in the flange's face: the heads find in from 1.75 off, and draw a tool that lies loose in its holder to the middle
# The lock ring, from 3 mm steel plate. On its back, beside each neck, a ramp for the screw's head, and at its end a shallow seat in which the head comes to rest
RING = 3.0
RING_D = 84.0               # a little wider than the wall: the rim outside the keyholes carries the most, and the studs of a tool's holder push on it as well
RING_BORE, RING_NECK = 53.25, 5.8       # the bore 53.20 to 53.30 when the ring comes out of the salt bath, the hub 53.0 or up to 0.05 less: 0.1 to 0.18 mm of air to each side
RING_SEAT = 0.2             # how deep the head's seat is: to open, the ring has to be pressed over its edge
RING_DROP = 0.87            # how much thinner the ring is where the heads come in
RING_WAY = (5.7, 7.1, 12.9)     # along the way of the head, from its middle when locked: the seat's edge, the ridge, the ramp's foot. Longer seats would push the ramp into
                            # the keyhole, and the heads would not always go in. A flat ridge, 1 mm wide, would raise the ring's stress by a quarter
RING_SEAT_TILT = 6.0        # degrees by which the seat's edge is turned. The heads come along a curve: over a straight edge square to it the outer side of a head
                            # climbs nearly a degree before its inner side. Turned, both leave the seat at 3.5 (CAD/tool_mount.py)
RING_PAST = 0.6             # degrees past locked, where the ring stops: on the flange's spring posts, as at its other end, and not on the tool's screws, whose seats
                            # in the tool plate are near their limit from tightening alone
RING_LEVER = (55.0, 11.0)   # its two lever ends: how far out, how wide
RING_LEVERS = [0.0, 180.0]  # square to the way a tool slides into its holder on the bench, so that the holder's studs stand beside its mouth (CAD/rack)
# Disc springs 12.5 x 6.2 x 0.35, three in a row at each place, round a post on the flange's wall. An M3 x 10 with a wide washer on the post's end keeps
# the ring from sliding back when it is open. Free, three are 2.4 mm high; open 1.8, on the ridge 1.1, locked 1.3, and 0.1 more where they bend the ring; flat, 1.05
SPRING_POST, SPRING_POST_END = 6.0, 3.6      # wall and post end stand so that half the usual error of a shoulder screw's length, +0.25, is allowed for
SPRING_SLOT = 6.6           # the ring's curved slots, in which the posts stand
SPRINGS = 3
# The flange's middle: the contacts' block with the wires under it, and round it, in the wide gaps between J6's screws, a pocket each for the
# block's two ears, the switch that feels the ring's bore, and an earth lug that is not used: the ears earth the flange
MIDDLE, MIDDLE_FLOOR = 33.0, 3.0
MIDDLE_EARS, MIDDLE_EAR_AT, MIDDLE_EAR, MIDDLE_EAR_FLOOR = [102.6, 282.6], 19.5, 9.0, 8.0
EARTH_AT, EARTH_POCKET, EARTH_FLOOR = (20.0, 192.6), 10.0, 10.0
SWITCH_AT, SWITCH_BAY, SWITCH_FLOOR = 10.0, (28.5, 14.2), 3.2         # its angle; how far out the bay goes, through the hub's rim, and how wide; its floor
# The switch hangs on a bridge by two M2 x 6 through its own two holes, and the bridge lies on a shelf beside the bay, on one M3 x 10 in a slot. So the switch
# slides 1.5 mm outwards or inwards as it is set, and nothing presses on its case. All in the frame of its angle: outwards, and to the side
SWITCH_HOLES = [(18.4, -3.25), (18.4, 3.25)]        # where the switch's holes come to stand if it clicks just where its maker says; 1.2 mm more or less
BRIDGE = 1.5                # so its M3's head stays 0.3 below the flange's face
M2_TAP = 1.6                # drawn at the drill size, as every thread
BRIDGE_AT, BRIDGE_SLIDE = 9.2, 1.5                  # its underside over J6's output: J6's screws end at 9.0 beside it
BRIDGE_SCREW = (20.0, -32.5)                        # distance and angle, as on the mount. Between two of J6's screws
BRIDGE_ROUND, BRIDGE_INNER = 2.9, 16.4              # its corners' radius; its side towards the contact block, on a circle about J6's axis
BRIDGE_AIR, BRIDGE_EDGE = 0.3, 0.3                  # round it on its shelf; its broken edge, where the switch's two wires pass
BRIDGE_TONGUE, BRIDGE_PLAY = (26.7, 2.2), (0.05, 0.15)      # it reaches out over the switch between the bay's two walls, so far and with corners so round, and is narrower than the bay by so
                            # much, least and most (both drawings give the width to 0.05). So it can only slide: a screw that is tightened cannot turn it
RING_PRESSES = (7.8, 28.4, 8.4)     # from this angle on, up to the zero pin's slot, the ring's bore is wider, this far out, with a round end of the last
                            # figure. The round end of the switch's lever stands 4.25 to the side of the switch's middle, at 0.5 degrees, and comes out there. The switch
                            # is set at 1.8 degrees, and one that the arm has proven tells the ring shut before it is locked and after the heads are in their seats: shut means
                            # latched (CAD/tool_mount.py). The springs pull at the heads with all they have until 17 degrees open, and with less until 25
# What the wrist camera stands on, and the slot for its wires, out over the ear's end; and the rests beside the lever ends
CAMERA_EAR = (69.0, 48.0, 22.0)         # angle, how far out, how wide
CAMERA_SLOT, CAMERA_SLOT_DEEP = 5.0, 3.2
RESTS, REST, REST_END = [19.43, 199.43, 304.0], (49.0, 9.0), 47.0      # for a hand that turns the ring. This far round, and cut off square so far out, they pass the studs of a
                            # tool's holder with 3.4 mm of air wherever J6 stands, also at a holder that stands 1 mm off, where the ring draws the arm over by up to 2.7 mm (sim/change_check.py).
                            # An 8 mm key between a lever end and the first two holds the ring 2.1 degrees before locked: there the switch is set
# The tool plate: round, with a lobe round each ball and shoulder screw. All from its back
TOOL_PLATE, TOOL_PLATE_D = 8.0, 58.0
TOOL_LOBE = 6.5             # radius
TOOL_RESTS = [7.5, 127.5]   # two more lobes, with nothing in them. Without the first a tool would drop through its holder's mouth; the second keeps it in the
                            # recess there after a knock: it shifts by 0.7 mm or so, instead of 2.6, and the mount takes 0.75 (CAD/rack)
TOOL_REST_ROOT = 3.1        # and where those two run into the round: closer to the ball lobes than the others stand, so 4.0 would leave a corner no cutter makes
BALL_HOLE, BALL_CONE_END = 8.2, 3.4     # a hole with a 90 degree bottom, which the ball touches on a circle, and a small one through
PIN_ROOM = (28.0, 17.0, 2.8)            # room round the pins, from here outwards: how wide, how deep
ISO_CIRCLE, ISO_CENTRE_D, ISO_M6_TAP, ISO_AT = 50.0, 31.5, 5.0, 45.0        # ISO 9409-1-50-4-M6, for a bought tool. The middle is open, so its collar centres it
PAD_BOARD, PAD_BOARD_DEEP = 40.0, 2.0   # the contacts' board, glued on the ledge round that opening
TOOL_WIRES = (270.0, 10.0, 5.0)         # the tool's wires leave under that board, over the rim: angle, how wide, how deep.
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
HOLDER_FLOOR, HOLDER_WALL = 4.0, 4.0    # thickness under the tool plate; and the recess is so deep: a tool slides in 1.5 over its edge (sim/apps/tool_change.toml)
HOLDER_AIR = 0.3            # round the tool plate's lobes at the recess's floor. More would let a knocked tool creep by twice as much more
HOLDER_LEAD = 3.0           # bevel on the recess's edge, over most of its depth: a tool let go a little high slides home by its weight, though the holder stands 1 mm off
HOLDER_STUDS = (54.2, 11.6, 62.0)       # beside each lever end, on both sides: how far out their inner round ends are, how far to the side, and the outer ends.
                            # 2 of air to the lever end. A holder 1 mm off and turned by 0.8 degrees at once just leaves room for the studs' own places and
                            # the ring's play on its hub, which may take 0.4 of it. J6 turns until the
                            # ring is at its end, so how much it is does not matter otherwise
HOLDER_STUD, HOLDER_STUD_TOP = 10.0, 11.5   # how thick; how high over the tool face: they cover 2.8 of the open ring's edge as a tool is let go. A tool
                            # slides in 5.5 high (sim/apps/tool_change.toml), its lever ends 1.2 over them. A holder 1 mm lower than the arm thinks leaves 1.8 of that edge
HOLDER_POSTS = [(-64.0, -78.0), (71.0, -78.0)]      # Ø20, an M8 x 25 at both ends: from above through the plate, 17 deep in the post, from below out of the foot, 21.5 deep
HOLDER_POST = 20.0
HOLDER_POST_FLATS = (17.0, 4.0, 15.0)   # two flats near the upper end, for a spanner: how far across, how far under the plate they begin, how long. The end itself stays
                            # round, as a post may stand any way round. Lower down, cables and boards keep a spanner from the touch probe's (CAD/fit.py). No
                            # groove here: the plate ends 10 from the posts' middle (CAD/posts.py)
HOLDER_FOOT = (-80.0, 87.0, -107.0, -49.0, 12.0)    # from and to along x and along y, and how thick
MAST_HOLE = (3.5, -78.0)    # the same foot also carries the fixed camera's mast, a 30 mm profile, in the middle between the two posts' holes: an M8 x 25 from below into its end
# The touch probe's holder stands on the base plate, at the back where nobody works, so that the probe is always there to find the others. The same plate on
# shorter posts, closer together, without a foot; and it is open away from the arm, as its posts have to stand on the base plate
PROBE_HOLDER = (-125.0, 208.0)          # degrees round J1 and how far out: the waiting probe's axis. There it is clear of the arm's skin and of the control board
PROBE_HOLDER_FACE = 108.0               # its tool face over the bench: the shoulder camera's yoke passes over it from 130 on
PROBE_POSTS = [(-40.0, -78.0), (40.0, -78.0)]   # in the holder's frame, y towards the open side
PROBE_POST_LONG = PROBE_HOLDER_FACE - TOOL_PLATE - HOLDER_FLOOR - 12.0          # from the base plate's top up. The camera yoke stands two more of them under its cameras
# The touch probe itself: a passive one, its contact closed at rest, drawn in the sizes a dealer gives for Amastone's, as an example (docs/mechanics.md, "The touch probe"). Another product is
# other figures in the first three lines
PROBE_SHANK = (7.0, 20.0)   # its round shank: Ø, how long
PROBE_BODY = (40.0, 38.5)   # Ø, and how long down to where the stylus begins
PROBE_STYLUS = (31.0, 2.5, 4.0)         # how far the ball's end stands out of the body, the stem's Ø, the ball's
PROBE_SEAL, PROBE_NOSE = (16.0, 2.8), (4.3, 7.0)        # the ring round the stylus at the body's end, and the stylus's thicker beginning: Ø and how high. From its maker's picture
PROBE_BORE = PROBE_SHANK[0] + 0.3       # no close fit: its screws press the shank to one side, and the arm finds the tip's place by touch. An unmarked size may come out 0.2 smaller
PROBE_FOOT, PROBE_FOOT_CORNER = (46.0, 20.0), 6.0       # square, and as thick as the shank is long, so that this ends flush with the tool plate's front, clear of the pad board's wires.
                            # The head of an M3 x 20 on the shank stands 0.3 outside
PROBE_SCREWS = (5.0, 15.0)  # the two on the shank, over the foot's back
PROBE_SCREW_IN, PROBE_SCREW_WAY = 8.5, 4.2               # so much thread in front of the shank; outside it a plain hole, wide enough for the shank of a tap, which is often 4
PROBE_THREAD = 10.0         # drilled for the four from the back: an M3 x 10 is 7.2 or 8 in
PROBE_TIE = (-5.0, -18.0, 4.2)          # a hole beside the edge for the cable's tie: where, Ø. The same drill
PROBE_SPARE = 17.5          # spare M3 threads in the foot's front, one at each corner, this far out along x and y: a head beside the probe's body has 2 of air
HOLDER_BOLTS = [(-66.5, -97.0), (73.5, -97.0)]      # M8 through the bench into a steel strip: as far apart as those of the base's strips, so that it is the same strip

# ================================================================ the hotend tool (CAD/hotend, ADR-007)

HOTEND_ANGLE = 65.0         # degrees between the nozzle and the flange's axis. From 55 to 70 the arm reaches the whole plate and prints a pipe with a 90 degree bend
# The wedge between tool plate and printhead. Its outline: the middles of its rounded corners, one half; the other mirrors it. All of it inside the circle of 64 that goes
# through a holder's mouth
WEDGE_CORNERS, WEDGE_ROUND = [(18.0, 15.0), (-6.0, 15.0), (-18.0, 8.0)], 8.0
WEDGE_MIDDLE = 27.5         # the slope's height over the tool face, on the flange's axis. Lower, and the thread from the back at the low end has no metal over its drill's point
WEDGE_THREAD = 8.0          # drilled for an M3 x 10 through 4 mm of plastic: 6 in
WEDGE_THIN = 9.2            # drilled for the screw from the back at the low end, an M3 x 10 that is 7.2 in. The slope is 10.9 over it, 1 more than the drill's point
WEDGE_LOW = (22.0, 19.0)    # the printed plate's two screws in the slope: so far down it, and to each side. 38 mm apart, as every spare pair (ADR-008). The key passes the Orbiter's
                            # gearbox by 1.2 mm
WEDGE_HIGH = (7.5, 27.0)    # and its two in the high end: to each side, and over the tool face. Lower, their heads would touch the mouth of a holder
RAIL = 20.0                 # the threads of an MGN12H carriage, M3 at 20 x 20 mm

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
RIM_LEAD = 0.5              # bevel at the rim's mouth: it finds the joint's ground step by itself
PLUGS = {"J2": (13.0, 13.5)} | dict.fromkeys(("J3", "J4", "J5", "J6"), (10.8, 11.0))      # the plugs' two sizes: Ø in the joint's bore, Ø in our part's
PLUG_UNDER = 0.035          # each Ø of the plug under its bore: 0.02 to 0.05, so that it slides in
PLUG_IN = 15.0              # so far into the joint
PLUG_PULL = 10.0            # an M3 so deep in the other end, 8 of it thread: a screw pulls the plug out
PLUG_LONG = {"J2": 36.0, "J3": 22.0}     # then through our part: the upper arm is 33.5 thick there, the forearm 19.5 and the wrist's parts less. So it stands
                            # out by 2.5 or more; longer, it would be in the way of a torque driver's handle
PLUG_LEAD = 1.0             # bevel at the joint's end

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
KEY_PIN_TORQUE = 8.0        # N·m, less than every other M8: a hit bends these two the most, and their own pull adds to that
KEY_PIN_EAR = 9.0           # radius of the upright round that other one, which stands past its round top
KEY_FREE = 5.0              # so far in from the back the hole is wide, that the head can pull; then 12 of thread. The end stands 8 out in front
FOLD_AT = 176.0             # from the elbow's axis: there the straight edge of the forearm's fork meets the disc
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
FOOT_EAR = (10.0, 150.0)     # on the upright's open side, for the camera yoke's third screw: how far it stands out, and its top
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
POST_SCREW_HOLE, POST_TAP_DEEP, POST_HEAD_BORE, POST_HEAD_SINK = 9.0, 25.0, 15.0, 8.5    # M8 x 25 at both ends of a post: 13 mm in it on
                            # top, their heads on the top plate; 21 in it below, their heads sunk under the base plate
HOLD_DOWN_HOLE = 9.0        # M8 through the bench
BENCH_TOP = 30.0            # its wooden top (assumed: no bench is bought yet)
BENCH_STRIP = (200.0, 40.0, 10.0)   # steel, under the bench: two of those M8 end in it, 140 apart
HOLD_DOWN_NEAR = 70.0       # the four hold-downs just outside the posts, this far from the axis along X and along Y
HOLD_DOWN_FAR = 125.0       # four more holes at the plate's corners, the same way: spare, for a bench that proves too soft (docs/mechanics.md, "Base")

# The camera yoke: a flat plate, all of it cut from below. It hangs on two M3 x 25 in the shoulder bracket's rear edge and one M3 x 20 in an ear of its upright, and has
# a post for a camera at each end (CAD/shoulder/shoulder_fusion.py). Its top passes just under the shoulder joint's back. Bending and twisting go with its thickness
YOKE_THICK = 16.0
YOKE_NEAR = (72.0, 10.0)    # so near the base joint's axis it is only so thick: the base's stop ring and the heads on its top plate pass below
YOKE_SLOT = 4.4             # its three slots for M3: a Ø4 cutter's, so a wide washer lies under each head
YOKE_ROOT = 18.2            # how far its foot reaches to the rear of the bracket, all of it under the M3's heads
YOKE_TONGUE = (12.7, 1.0)   # the tongue behind the ear: how long, all of it under the M3's head, and how far it keeps from the bracket's side
YOKE_END = 4.5              # past its last screw
YOKE_INNER, YOKE_WIDE = -73.0, 24.0         # x of the beam's side towards the bracket, and its width there
YOKE_PAD = 22.0             # round, under each Ø20 post; the beam's sides touch this circle
YOKE_FLOOR = 8.0            # over the M8's heads: an M8 x 25 is 17 in the post
YOKE_CORNERS = (8.0, 12.0, 6.0)     # radius of its inside corners: beside the bracket, where a washer lies next to it, behind the foot, and before the tongue, where the ear is near
