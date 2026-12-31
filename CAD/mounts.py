"""What is bolted onto the metal, and the holes for it: the one place they are listed.

The drawing scripts drill these holes (parts_fusion.mounts); fit.py checks on the drawn parts that each is there, that the
thing it is for stands over it, that tap, screw and key get to it, that enough of the screw is in metal and its end meets nothing.
When each thing is fitted: arm/order.toml. The joints and the parts themselves have their screws in screws.py.
Plain data, no packages.

Each line: the part; what stands there, by its names in arm/bought.toml ("spare: ..." = nothing yet); the thread; how deep the hole is
drawn, mm; how far the screw goes in, mm; the way it goes in; where, on the part's face, mm, in the arm's own frame and zero pose.
"""

import math

import dims

DRILL = {"M2": 1.6, "M3": 2.5, "M8": 6.8, "pin Ø4": 4.0}    # drawn at the drill size; the shop taps them
THREAD = {"M2": 2.0, "M3": 3.0, "M8": 8.0, "pin Ø4": 4.0}    # as wide as the hole is in the end
HEAD = {"M2": 3.8, "M3": 5.5, "M8": 13.0, "pin Ø4": 4.0}
SLOTTED = ("switch bridge",)        # its screw stands in a slot: nothing of it is met on the screw's own line
KEY = {"M2": 1.5, "M3": 2.5, "M8": 6.0, "pin Ø4": 4.0}

DOWN, UP, IN_X, OUT_X, IN_Y, OUT_Y = (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)
J6_FACE, AXIS_Z = 628.9, 191.0
BASE_M3 = 7.0               # M3 is not tapped through 12 mm: from below, a wider hole meets these


def on_flange(r, angle, high, off=0.0):
    """A place on the tool flange: distance from J6's axis, angle in the tool face's frame, height over J6's output, and how far off that line."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return J6_FACE + high, -(r * s + off * c), AXIS_Z + r * c - off * s


def behind_j4(across):
    """A place on the end wall's back, below J4 on the board's side: 40 from the joint's axis at 225 degrees from +y to +z, and so far across that line."""
    k = math.sqrt(0.5)
    return 473.0, -k * (40.0 - across), AXIS_Z - k * (40.0 + across)


def on_upper_arm(step, side):
    """A place in the two rows of threads on the upper arm's outer face: the step along the bar from the shoulder, and which row."""
    return dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, 77.0, AXIS_Z + side * dims.UPPER_ROW_OFF


# mm in the metal, less than one and a half diameters: the flange's wall has no more behind a pad's pocket. The screw only keeps the pad there, and by sum the thread stands five times what 0.1 N·m pulls
SHORT = {f"lock pad {i}": 2.2 for i in (1, 2, 3)}

MOUNTS = [
    # the base plate, 12 thick, on the bench: every hole goes right through, so that it is drilled and tapped from one side
    ("base plate", ["spare: under the control board"], "M3", BASE_M3, 6.0, DOWN, [(-95.0, -25.0, 12.0), (-95.0, 25.0, 12.0)]),
    ("base plate", ["earth lug, base plate"], "M3", BASE_M3, 9.2, DOWN, [(-142.0, -70.0, 12.0)]),
    ("base plate", ["clamp's resistor"], "M3", BASE_M3, 7.5, DOWN, [(34.15, -0.7, 12.0), (73.85, 20.7, 12.0)]),
    ("base plate", ["spare: the clamp's resistor, should its maker drill the other two corners"], "M3", BASE_M3, 6.0, DOWN, [(34.15, 20.7, 12.0), (73.85, -0.7, 12.0)]),
    ("base plate", ["board tray, boss 1"], "M3", BASE_M3, 6.0, DOWN, [(-21.0, -95.0, 12.0)]),       # three of the pattern's
    ("base plate", ["board tray, boss 2"], "M3", BASE_M3, 6.0, DOWN, [(55.0, -95.0, 12.0)]),
    ("base plate", ["board tray, boss 3"], "M3", BASE_M3, 6.0, DOWN, [(93.0, -19.0, 12.0)]),
    ("base plate", ["wire clamp, base, ears"], "M3", BASE_M3, 6.0, DOWN, [(-21.5, -47.0, 12.0), (21.5, -47.0, 12.0)]),
    ("base plate", ["control board, standoff 1", "control board"], "M3", BASE_M3, 9.0, DOWN, [(-143.0, -56.0, 12.0)]),
    ("base plate", ["control board, standoff 2", "control board"], "M3", BASE_M3, 9.0, DOWN, [(-143.0, 56.0, 12.0)]),
    ("base plate", ["control board, standoff 3", "control board"], "M3", BASE_M3, 9.0, DOWN, [(-76.0, -56.0, 12.0)]),
    ("base plate", ["control board, standoff 4", "control board"], "M3", BASE_M3, 9.0, DOWN, [(-76.0, 56.0, 12.0)]),
    ("base plate", ["wire clamp, control board"], "M3", BASE_M3, 6.0, DOWN, [(-141.0, 85.0, 12.0), (-141.0, 93.0, 12.0)]),
    ("base plate", ["wire clamp, trunk past the control board, foot"], "M3", BASE_M3, 6.0, DOWN, [(-131.0, -76.5, 12.0), (-124.0, -76.5, 12.0)]),
    ("base plate", ["spare: a camera seat, open side"], "M3", BASE_M3, 6.0, DOWN, [(-6.0, -141.0, 12.0), (22.0, -141.0, 12.0)]),
    ("base plate", ["spare: a camera seat, upper arm's side"], "M3", BASE_M3, 6.0, DOWN, [(-14.0, 141.0, 12.0), (14.0, 141.0, 12.0)]),
    ("base plate", ["spare: a camera seat, front or rear corner"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x, y in ((141.0, -142.0), (141.0, -106.0), (141.0, 106.0), (141.0, 142.0))]),
    ("base plate", ["plug plate"], "M3", BASE_M3, 6.0, DOWN, [(-141.0, -142.0, 12.0), (-141.0, -106.0, 12.0)]),
    ("base plate", ["Jetson tray, tongue"], "M3", BASE_M3, 6.0, DOWN, [(-141.0, 106.0, 12.0), (-141.0, 142.0, 12.0)]),
    # M3 threads 38 mm apart, for whatever has to hang there one day (docs/developments_plans/ADR-008-spare_mounting_points); four of them hold the base's skin
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (-97.0,) for y in (95.0, 133.0)]),
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (-59.0, 55.0) for y in (-133.0, -95.0, 95.0, 133.0) if (x, y) != (55.0, -95.0)]),
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (-21.0,) for y in (-133.0, 95.0)]),
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (17.0,) for y in (-95.0, 95.0)]),
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (93.0,) for y in (-133.0, -95.0, -57.0, 19.0, 57.0, 95.0, 133.0)]),
    ("base plate", ["spare: the pattern"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (131.0,) for y in (-19.0, 19.0)]),
    ("base plate", ["spare: a reference hole; a zero pin stands in it when the bench is measured"], "pin Ø4", 13.0, 12.0, DOWN, [(130.0, -50.0, 12.0), (130.0, 50.0, 12.0)]),
    # the base's top plate, from below: the plug that holds the mark's sensor
    ("base top", ["mark's sensor, J1, ear"], "M3", 8.0, 6.0, UP, [(-49.5, -8.1, 110.3)]),
    # the shoulder bracket: the strap lies under the shoulder joint; its holes go right through, as only from below a drill gets past the
    # upright, and the base joint lies behind them. The rest is reached from behind
    ("shoulder bracket", ["wire saddle, shoulder bracket, ears"], "M3", 9.5, 6.0, DOWN, [(11.0, -14.0, 141.3), (11.0, 14.0, 141.3)]),
    ("shoulder bracket", ["wire clamp, shoulder bracket, ear"], "M3", 8.0, 6.0, IN_Y, [(22.0, -41.0, 138.8), (30.0, -41.0, 138.8)]),
    ("shoulder bracket", ["earth lug, shoulder bracket"], "M3", 10.7, 9.2, IN_Y, [(46.5, -41.0, 141.0)]),
    ("shoulder bracket", ["T board carrier, shoulder, foot"], "M3", 8.0, 6.0, IN_Y, [(-12.0, -41.0, 138.8)]),
    ("shoulder bracket", ["T board carrier, shoulder, foot 2"], "M3", 8.0, 6.0, IN_Y, [(-46.5, -41.0, 141.0)]),
    ("shoulder bracket", ["plug post, shoulder, foot"], "M3", 8.0, 6.0, IN_Y, [(38.0, -41.0, 138.8)]),
    ("shoulder bracket", ["spare: the bracket's rear edge"], "M3", 8.0, 6.0, IN_Y, [(13.0, -41.0, 138.8)]),      # clear of the screws in the foot
    ("shoulder bracket", ["spare: the bracket's ear"], "M3", 8.5, 6.5, IN_Y, [(-60.5, 20.5, 141.0)]),
    # the upper arm's outer face: two rows of ten, 19 apart along the bar and 30 across it (dims.UPPER_ROW)
    ("shoulder bracket", ["spare: the skin"], "M3", 8.0, 6.0, IN_Y, [(-19.0, 20.5, 238.0), (19.0, 20.5, 238.0)]),
    ("shoulder bracket", ["spare: the block of a spring at the shoulder, optional (docs/developments_plans/ADR-018-v3/spring)"], "M8", 17.0, 15.0, IN_Y, [(-46.0, 20.5, 164.0)]),      # right through
    ("shoulder bracket", ["mark's sensor, J2, ear"], "M3", 8.0, 6.0, IN_Y, [(0.3, 20.5, 241.0)]),
    ("upper arm", ["mark's sensor, J3, ear"], "M3", 8.0, 6.0, OUT_Y, [(249.8, 77.0, 167.4)]),
    ("upper arm", ["wire clamp, upper arm's shoulder end, foot"], "M3", 8.0, 6.0, OUT_Y, [(16.0, 77.0, 182.5), (16.0, 77.0, 199.5)]),
    ("upper arm", ["earth lug, upper arm"], "M3", 10.7, 9.2, OUT_Y, [on_upper_arm(0, -1)]),
    ("upper arm", ["T board carrier, elbow, side 1"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(4, 1), on_upper_arm(5, 1)]),
    ("upper arm", ["T board carrier, elbow, side 2"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(4, -1), on_upper_arm(5, -1)]),
    ("upper arm", ["elbow bridge, foot 1"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(9, -1)]),
    ("upper arm", ["elbow bridge, foot 2"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(9, 1)]),
    ("upper arm", ["spare: wire clips and boards"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(k, -1) for k in (1, 2, 3, 6, 7, 8)]),
    ("upper arm", ["spare: wire clips and boards"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(k, 1) for k in (0, 1, 2, 3, 6, 7, 8)]),
    # the forearm: four threads for the board (dims.FOREARM_BOARD), and two on each side of the fork
    *(("forearm", [f"forearm board, standoff {i + 1}", "forearm board"], "M3", 13.0, 10.4, IN_Y, [(300.0 + dims.FOREARM_BOARD[0][i % 2], 22.5, AXIS_Z + dims.FOREARM_BOARD[1][i // 2])]) for i in range(4)),      # M3 x 20
    ("forearm", ["wire clamp, forearm, foot"], "M3", 8.0, 6.0, IN_Y, [(313.5, 22.5, 182.5), (313.5, 22.5, 199.5)]),
    ("forearm", ["earth lug, forearm"], "M3", 10.7, 9.2, IN_Y, [(449.0, 12.5, AXIS_Z - 40.0)]),
    ("forearm", ["spare: beside the elbow"], "M3", 8.0, 6.0, IN_Y, [(300.0, 22.5, AXIS_Z + side * dims.FOREARM_SPARE) for side in (-1, 1)]),
    ("forearm", ["spare: the skin"], "M3", 8.0, 6.0, IN_Y, [(430.0, 12.5, AXIS_Z - 40.0), (430.0, 12.5, AXIS_Z + 40.0), (449.0, 12.5, AXIS_Z + 40.0)]),
    # the end wall, from behind: the hold for the wires behind J4
    ("forearm end wall", ["wire clamp, J4's back, foot"], "M3", 8.0, 6.0, OUT_X, [behind_j4(w) for w in (-0.8, 9.6)]),
    # the wrist
    ("forearm", ["spare: the skin"], "M3", 8.0, 6.0, IN_Y, [(405.0, 22.5, 160.0)]),
    ("forearm", ["spare: the pattern"], "M3", 8.0, 6.0, OUT_Y, [(x, 42.5, z) for x in (418.0, 456.0) for z in (151.0, 231.0)]),
    ("wrist bracket 1", ["wire strap, wrist bracket 1, ear 1"], "M3", 9.5, 8.0, IN_X, [(502.0, -24.0, 179.0)]),
    ("wrist bracket 1", ["wire strap, wrist bracket 1, ear 2"], "M3", 9.5, 8.0, IN_X, [(502.0, -24.0, 203.0)]),
    ("wrist bracket 1", ["wire clamp, post"], "M3", 8.0, 6.0, IN_Y, [(508.5, -64.0, 172.5)]),
    ("wrist bracket 1", ["wire clamp, wrist bracket 1"], "M3", 8.0, 6.0, IN_Y, [(508.5, -64.0, 207.5)]),
    ("wrist bracket 1", ["earth lug, wrist bracket 1"], "M3", 10.7, 9.2, IN_Y, [(496.4, -64.0, 180.0)]),
    ("wrist bracket 1", ["spare: the pattern"], "M3", 8.0, 6.0, IN_X, [(502.0, -37.0, z) for z in (172.0, 210.0)]),      # no nearer to the plate for J5: a drill chuck of 28 mm has 1 mm to it
    ("wrist bracket 1", ["spare: the skin"], "M3", 8.0, 6.0, IN_Y, [(518.0, -64.0, z) for z in (160.0, 220.0)]),
    ("wrist bracket 2", ["wire strap, wrist bracket 2, ear 1"], "M3", 9.5, 6.0, OUT_Y, [(544.0, -38.0, 179.0)]),
    ("wrist bracket 2", ["wire strap, wrist bracket 2, ear 2"], "M3", 9.5, 6.0, OUT_Y, [(544.0, -38.0, 203.0)]),
    ("wrist bracket 2", ["earth lug, wrist bracket 2"], "M3", 10.5, 9.2, OUT_Y, [(534.5, -38.0, 216.0)]),
    ("wrist bracket 2", ["spare: the pattern"], "M3", 9.0, 6.0, IN_Y, [(604.0, -47.0, z) for z in (172.0, 210.0)]),
    ("wrist bracket 2", ["spare: the skin"], "M3", 9.0, 6.0, OUT_Y, [(546.0, -38.0, z) for z in (166.0, 219.0)]),
    ("tool flange", ["camera bracket, foot"], "M3", 6.5, 6.0, IN_X, [on_flange(44.0, dims.CAMERA_EAR[0], dims.FLANGE, off) for off in (-7.5, 7.5)]),
    *(("tool flange", [f"lock pad {i}"], "M2", dims.FLANGE - dims.FLANGE_WALL - dims.PAD_DEEP, dims.PAD_SCREW - 0.8, OUT_X, [on_flange(dims.PAD_SCREW_AT, a, dims.FLANGE_WALL + dims.PAD_DEEP)]) for i, a in enumerate(dims.MOUNT_PADS, 1)),
    ("tool flange", ["switch bridge"], "M3", 9.2, 8.6, IN_X, [on_flange(*dims.BRIDGE_SCREW, dims.BRIDGE_AT)]),
    ("tool flange", ["contact block, ear 1"], "M3", 8.5, 4.8, IN_X, [on_flange(dims.MIDDLE_EAR_AT, dims.MIDDLE_EARS[0], dims.MIDDLE_EAR_FLOOR)]),
    ("tool flange", ["contact block, ear 2"], "M3", 8.5, 4.8, IN_X, [on_flange(dims.MIDDLE_EAR_AT, dims.MIDDLE_EARS[1], dims.MIDDLE_EAR_FLOOR)]),
    ("tool flange", ["spare: an earth lug, but the contact block's ears earth the flange"], "M3", 10.5, 9.2, IN_X, [on_flange(*dims.EARTH_AT, dims.EARTH_FLOOR)]),
]


def of(part):
    return [m for m in MOUNTS if m[0] == part]
