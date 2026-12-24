"""What is bolted onto the metal, and the holes for it: the one place they are listed.

The drawing scripts drill these holes (parts_fusion.mounts); fit.py checks on the drawn parts that each is there, that the
thing it is for stands over it, that tap, screw and key get to it, that enough of the screw is in metal and its end meets nothing.
When each thing is fitted: arm/order.toml. The joints and the parts themselves have their screws in screws.py.
Plain data, no packages.

Each line: the part; what stands there, by its names in arm/bought.toml ("spare: ..." = nothing yet); the thread; how deep the hole is
drawn, mm; how far the screw goes in, mm; the way it goes in; where, on the part's face, mm, in the arm's own frame and zero pose.
"""

import dims

DRILL = {"M3": 2.5, "M4": 3.3, "M6 tool screw": 5.0, "pin Ø3": 3.0, "pin Ø4": 4.0}    # drawn at the drill size; the shop taps them
THREAD = {"M3": 3.0, "M4": 4.0, "M6 tool screw": 6.0, "pin Ø3": 3.0, "pin Ø4": 4.0}    # as wide as the hole is in the end
HEAD = {"M3": 5.5, "M4": 7.0, "M6 tool screw": 10.0, "pin Ø3": 3.0, "pin Ø4": 4.0}
KEY = {"M3": 2.5, "M4": 3.0, "M6 tool screw": 5.0, "pin Ø3": 3.0, "pin Ø4": 4.0}

DOWN, UP, IN_X, IN_Y, OUT_Y = (0, 0, -1), (0, 0, 1), (-1, 0, 0), (0, 1, 0), (0, -1, 0)
FLANGE_FACE, AXIS_Z = 638.9, 191.0
BASE_M3 = 7.0               # M3 is not tapped through 12 mm: from below, a wider hole meets these


def on_flange(x, y):
    """A place on the tool flange's front, given in the tool face's frame."""
    return FLANGE_FACE, -y, AXIS_Z + x


def on_upper_arm(step, side):
    """A place in the two rows of threads on the upper arm's outer face: the step along the bar from the shoulder, and which row."""
    return dims.UPPER_ROW + dims.UPPER_ROW_STEP * step, 77.0, AXIS_Z + side * dims.UPPER_ROW_OFF


MOUNTS = [
    # the base plate, 12 thick, on the bench: every hole goes right through, so that it is drilled and tapped from one side
    ("base plate", ["wire clamp, base plate"], "M4", 13.0, 10.0, DOWN, [(-95.0, -25.0, 12.0), (-95.0, 25.0, 12.0)]),
    ("base plate", ["earth lug, base plate"], "M4", 13.0, 10.0, DOWN, [(-142.0, -70.0, 12.0)]),
    ("base plate", ["trunk T, base", "T board, base"], "M3", BASE_M3, 6.0, DOWN, [(40.0, -19.0, 12.0), (40.0, 19.0, 12.0)]),
    ("base plate", ["bush in the base plate, flange", "slip ring, holder's flange"], "M3", BASE_M3, 6.0, DOWN, [(0.0, -25.0, 12.0), (0.0, 25.0, 12.0)]),
    ("base plate", ["motion sensor on the base"], "M3", BASE_M3, 5.0, DOWN, [(-117.65, 60.0, 12.0), (-97.35, 60.0, 12.0)]),
    ("base plate", ["supply board, standoff 1"], "M3", BASE_M3, 6.0, DOWN, [(-143.0, -56.0, 12.0)]),
    ("base plate", ["supply board, standoff 2"], "M3", BASE_M3, 6.0, DOWN, [(-143.0, 56.0, 12.0)]),
    ("base plate", ["supply board, standoff 3"], "M3", BASE_M3, 6.0, DOWN, [(-76.0, -56.0, 12.0)]),
    ("base plate", ["supply board, standoff 4"], "M3", BASE_M3, 6.0, DOWN, [(-76.0, 56.0, 12.0)]),
    ("base plate", ["wire clamp, supply board"], "M4", 13.0, 10.0, DOWN, [(-141.0, -93.0, 12.0), (-141.0, -85.0, 12.0)]),
    ("base plate", ["braking resistor"], "M3", BASE_M3, 6.0, DOWN, [(-114.8, 94.0, 12.0), (-75.2, 94.0, 12.0)]),
    ("base plate", ["base camera post, open side"], "M3", BASE_M3, 6.0, DOWN, [(-14.0, -141.0, 12.0), (14.0, -141.0, 12.0)]),
    ("base plate", ["base camera post, open side"], "pin Ø4", 13.0, 12.0, DOWN, [(0.0, -141.0, 12.0)]),
    ("base plate", ["base camera post, upper arm's side"], "M3", BASE_M3, 6.0, DOWN, [(-14.0, 141.0, 12.0), (14.0, 141.0, 12.0)]),
    ("base plate", ["base camera post, upper arm's side"], "pin Ø4", 13.0, 12.0, DOWN, [(0.0, 141.0, 12.0)]),
    ("base plate", ["spare: a camera seat, front or rear corner"], "M3", BASE_M3, 6.0, DOWN, [(x, y, 12.0) for x in (141.0, -141.0) for y in (-142.0, -106.0, 106.0, 142.0)]),
    ("base plate", ["spare: a camera seat, front or rear corner"], "pin Ø4", 13.0, 12.0, DOWN, [(x, y, 12.0) for x in (141.0, -141.0) for y in (-124.0, 124.0)]),
    ("base plate", ["reference pin 1"], "pin Ø4", 13.0, 12.0, DOWN, [(130.0, -50.0, 12.0)]),
    ("base plate", ["reference pin 2"], "pin Ø4", 13.0, 12.0, DOWN, [(130.0, 50.0, 12.0)]),
    # the shoulder bracket: the strap lies under the shoulder joint; its holes go right through, as only from below a drill gets past the
    # upright, and the base joint lies behind them. The rest is reached from behind
    ("shoulder bracket", ["wire strap, shoulder bracket"], "M3", 9.5, 6.0, DOWN, [(11.0, -14.0, 141.3), (11.0, 14.0, 141.3)]),
    ("shoulder bracket", ["wire clamp, shoulder bracket's foot"], "M3", 8.0, 6.0, IN_Y, [(22.0, -41.0, 138.8), (30.0, -41.0, 138.8)]),
    ("shoulder bracket", ["earth lug, shoulder bracket"], "M3", 8.0, 6.0, IN_Y, [(-26.0, -41.0, 138.8)]),
    ("shoulder bracket", ["T board carrier, shoulder, foot"], "M3", 8.0, 6.0, IN_Y, [(13.0, -41.0, 138.8)]),
    ("shoulder bracket", ["camera yoke, root"], "M3", 8.0, 6.0, IN_Y, [(-17.0, -41.0, 138.8), (0.0, -41.0, 138.8)]),      # clear of the two foot screws at x = ±6
    ("shoulder bracket", ["camera yoke, root"], "pin Ø3", 7.5, 6.0, IN_Y, [(-11.5, -41.0, 138.8)]),
    # the upper arm's outer face: two rows of ten, 19 apart along the bar and 30 across it (dims.UPPER_ROW)
    ("upper arm", ["wire clamp, upper arm's shoulder end"], "M3", 8.0, 6.0, OUT_Y, [(16.0, 77.0, 182.5), (16.0, 77.0, 199.5)]),
    ("upper arm", ["earth lug, upper arm"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(0, -1)]),
    ("upper arm", ["trunk T, elbow", "T board, elbow"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(6, 1), on_upper_arm(8, 1)]),
    ("upper arm", ["spare: wire clips and boards"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(k, -1) for k in range(1, 10)]),
    ("upper arm", ["spare: wire clips and boards"], "M3", 8.0, 6.0, OUT_Y, [on_upper_arm(k, 1) for k in (0, 1, 2, 3, 4, 5, 7, 9)]),
    # the forearm: four posts for the board (dims.FOREARM_POSTS), and two on each side of the fork
    ("forearm", ["converter"], "M3", 9.5, 7.3, IN_Y, [(x, 22.5, z) for x in (332.85, 381.15) for z in (165.6, 216.4)]),      # M3 x 20
    ("forearm", ["wire clamp, forearm"], "M3", 8.0, 6.0, IN_Y, [(313.5, 22.5, 182.5), (313.5, 22.5, 199.5)]),
    ("forearm", ["earth lug, forearm"], "M3", 8.0, 6.0, IN_Y, [(449.0, 12.5, AXIS_Z - 40.0)]),
    ("forearm", ["spare: the forearm board, post 1"], "M3", 8.0, 6.0, IN_Y, [(300.0 + dims.FOREARM_POSTS[0], 22.5, AXIS_Z - dims.FOREARM_POSTS_OFF)]),
    ("forearm", ["spare: the forearm board, post 2"], "M3", 8.0, 6.0, IN_Y, [(300.0 + dims.FOREARM_POSTS[0], 22.5, AXIS_Z + dims.FOREARM_POSTS_OFF)]),
    ("forearm", ["spare: the forearm board, post 3"], "M3", 8.0, 6.0, IN_Y, [(300.0 + dims.FOREARM_POSTS[1], 22.5, AXIS_Z - dims.FOREARM_POSTS_OFF)]),
    ("forearm", ["spare: the forearm board, post 4"], "M3", 8.0, 6.0, IN_Y, [(300.0 + dims.FOREARM_POSTS[1], 22.5, AXIS_Z + dims.FOREARM_POSTS_OFF)]),
    ("forearm", ["spare: the skin"], "M3", 8.0, 6.0, IN_Y, [(430.0, 12.5, AXIS_Z - 40.0), (430.0, 12.5, AXIS_Z + 40.0), (449.0, 12.5, AXIS_Z + 40.0)]),
    # the wrist
    ("wrist bracket 1", ["wire strap, wrist bracket 1, ear 1"], "M3", 8.0, 6.0, IN_X, [(502.0, -24.0, 179.0)]),
    ("wrist bracket 1", ["wire strap, wrist bracket 1, ear 2"], "M3", 8.0, 6.0, IN_X, [(502.0, -24.0, 203.0)]),
    ("wrist bracket 1", ["wire clamp, post"], "M3", 8.0, 6.0, IN_Y, [(508.5, -64.0, 172.5)]),
    ("wrist bracket 1", ["wire clamp, wrist bracket 1"], "M3", 8.0, 6.0, IN_Y, [(508.5, -64.0, 207.5)]),
    ("wrist bracket 1", ["earth lug, wrist bracket 1"], "M3", 8.0, 6.0, IN_Y, [(496.4, -64.0, 180.0)]),
    ("wrist bracket 2", ["wire strap, wrist bracket 2, ear 1"], "M3", 7.5, 6.0, OUT_Y, [(544.0, -38.0, 179.0)]),      # the same strap
    ("wrist bracket 2", ["wire strap, wrist bracket 2, ear 2"], "M3", 7.5, 6.0, OUT_Y, [(544.0, -38.0, 203.0)]),
    ("wrist bracket 2", ["earth lug, wrist bracket 2"], "M3", 7.5, 6.0, OUT_Y, [(534.5, -38.0, 216.0)]),
    ("tool flange", ["gripper, tool plate, lobe 1", "hotend, tool plate, lobe 1"], "M6 tool screw", 11.0, 10.0, IN_X, [on_flange(28.26, -19.79)]),
    ("tool flange", ["gripper, tool plate, lobe 2", "hotend, tool plate, lobe 2"], "M6 tool screw", 11.0, 10.0, IN_X, [on_flange(-8.93, 33.32)]),
    ("tool flange", ["gripper, tool plate, lobe 3", "hotend, tool plate, lobe 3"], "M6 tool screw", 11.0, 10.0, IN_X, [on_flange(-13.76, -31.64)]),
    ("tool flange", ["camera bracket, foot"], "M3", 9.0, 7.0, IN_X, [on_flange(3.13, 32.45), on_flange(15.56, 28.65)]),
    ("tool flange", ["earth lug, tool flange"], "M3", 8.0, 6.0, IN_X, [on_flange(-24.23, -21.81)]),
    ("tool flange", ["tool plug, holder, ear 1", "flange board, ear 1"], "M3", 9.0, 5.0, IN_X, [on_flange(-29.5, -13.85)]),
    ("tool flange", ["tool plug, holder, ear 2", "flange board, ear 2"], "M3", 9.0, 5.0, IN_X, [on_flange(-30.64, 11.12)]),
]


def of(part):
    return [m for m in MOUNTS if m[0] == part]
