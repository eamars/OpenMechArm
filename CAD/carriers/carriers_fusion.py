"""What carries our own boards on the arm, all printed: a carrier behind the shoulder joint, one on the upper arm, a holder on the hotend tool, and two kinds of spacer.

Drawn without Fusion: python CAD/trials/trials.py draw writes the STEP files. python CAD/carriers/try_carriers.py checks them against the real boards,
wires, screws and skin, and bends them. arm/bought.toml has a plain box for every limb of them, for whatever moves past.

Frame, in mm: the carriers lie in the arm's own frame, zero pose; the hotend's holder in the nozzle's (arm/bought.toml). A spacer stands on z = 0.

  T board carrier shoulder   on the rear edge of the shoulder bracket's foot, three screws. A foot, on it a low wall that keeps the wires against the joint's
                             back, and a column behind each of the board's two screws; one of them goes on up to a fork at the joint's bore. A cable tie at
                             the wall and one at the fork hold the wires. Printed standing on its foot, as it stands on the arm: what stands out leans
                             out at 45 degrees, so it needs no support, but a brim
  T board carrier elbow      on four threads of the upper arm's outer face: a bridge over the wires. Printed lying on its feet, so its layers lie flat on the
                             arm; between the two columns it bridges 17 mm
  hotend board holder        on the cooling fan's face, under the heads of its two upper screws: a flat bar past the board's edge, which leaves the fan's inlet
                             open, and a leg behind each of the board's two screws. A tie goes through the groove below the bar and holds the wires that
                             cross on it. Printed lying on the face that touches the fan
  board spacer 4, 10         round, under the board at the base and under the control board. Their chamfer goes to the metal: they may be no wider than 7

The board's screws, M3 x 10, cut their own thread into the plastic.
Why the carriers are so stout: a motion sensor sits on each board (docs/developments_plans/ADR-001-hardware_stack).
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import parts_fusion as pf  # noqa: E402

importlib.reload(pf)

PARTS = ["T board carrier shoulder", "T board carrier elbow", "hotend board holder", "board spacer 4", "board spacer 10"]
CLEAR, TAP, HEAD = 3.4, 2.8, 6.0            # M3: free, cut straight into plastic, its head
UNDER_HEAD = 4.0                            # plastic under a head that holds a carrier: 6 of an M3 x 10 is in the metal
HOLES_IN_BOARD = [(-19.0, 6.7), (19.0, 6.7)]        # the T board's, in its own frame (Hardware/boards/t-board)
BOSS, TAP_DEEP = 7.0, 9.6                   # no wider where it touches a board: beside the holes there is copper. The screw goes 8.4 in
CORNER, BED = 1.0, 0.4                      # upright edges; the edge on the printer's bed

# ---------------------------------------------------------------- shoulder: x to the side, z up, the board behind it at -y
FOOT = dict(x=(5.8, 42.0), y=(-54.4, -41.0), z=(136.2, 144.8))      # on the bracket's rear edge, below the wires. It passes 0.9 over the end of the base's stop
                                            # screw, which is why the three heads' recesses are open below by a hair
FOOT_SCREWS = [(13.0, 138.8), (22.0, 138.8), (30.0, 138.8)]         # x, z: threads in the bracket (CAD/mounts.py)
WALL = dict(y=(-51.6, -48.8), top=150.6)    # behind the wires, over the foot's whole length, up to the board's edge
TIE = dict(x=(17.6, 38.2), z=(146.0, 149.4), wide=2.0)              # two slots beside the wires, for a tie 2.5 wide
COLUMN_FRONT, TOP = -43.6, 164.8            # 0.8 off the joint's back; as high as the board's screws need
# x from, to; their rear, clear of what stands on the board's back; from where on they lean out over the camera yoke and over the earth lug
COLUMNS = [dict(x=(0.4, 16.4), rear=-52.2, foot=5.8, low=146.2, way=-1.0), dict(x=(37.8, 48.0), rear=-53.8, foot=42.0, low=144.4, way=1.0)]
# The first column goes on up behind the board as a mast. On it stands a fork, open at the top, that holds the wires in front of the joint's bore: a tie goes
# through the slot below them and round it
MAST = dict(x=(0.4, 14.0), rear=-51.6, top=180.0)
FORK = dict(x=(-9.0, 9.0), rear=-49.2, top=199.0, lean=170.6, wires=8.6, tie=(182.0, 184.0))      # it leans out from the mast from `lean` on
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


def _fork():
    f, r, (x, z) = FORK, FORK["wires"] / 2, BORE
    s, k = pf.rounded([f["x"][0], f["rear"], f["lean"] - 10], [f["x"][1], COLUMN_FRONT, f["top"]], 2, CORNER), 1 / math.sqrt(2)
    s.cut_slab(pf.add([MAST["x"][0], f["rear"], f["lean"]], [-k, 0.0, -k], 30.0), [-k, 0.0, k], [0.0, 1.0, 0.0], 200.0, 60.0, 60.0)
    s.cut_cyl([x, f["rear"] - 1, z], [x, COLUMN_FRONT + 1, z], 2 * r)
    s.cut_box([x - r, f["rear"] - 1, z], [x + r, COLUMN_FRONT + 1, f["top"] + 1])
    middle = (f["rear"] + COLUMN_FRONT) / 2
    s.cut_box([f["x"][0] - 1, middle - 1.7, f["tie"][0]], [f["x"][1] + 1, middle + 1.7, f["tie"][1]])
    return s


def shoulder():
    x, y, z = FOOT["x"], FOOT["y"], FOOT["z"]
    s = pf.rounded([x[0], y[0], z[0]], [x[1], y[1], z[1]], 2, CORNER)
    s.add_solid(pf.rounded([x[0], WALL["y"][0], z[0]], [x[1], WALL["y"][1], WALL["top"]], 2, CORNER))
    s.add_solid(_column(COLUMNS[0], y[0], WALL["top"]))      # below the board's edge it is as deep as the foot
    s.add_solid(pf.rounded([MAST["x"][0], MAST["rear"], WALL["top"]], [MAST["x"][1], COLUMN_FRONT, MAST["top"]], 2, CORNER))
    s.add_solid(_fork())
    for c, (hole_x, hole_z) in zip(COLUMNS, BOARD_HOLES):
        s.add_solid(_column(c, c["rear"], TOP))
        s.add_solid(_boss(hole_x, hole_z, c["rear"]))
        s.cut_cyl([hole_x, BOARD_BACK - 1, hole_z], [hole_x, BOARD_BACK + TAP_DEEP, hole_z], TAP)
    for hole_x, hole_z in FOOT_SCREWS:
        _screw_hole(s, [hole_x, y[1], hole_z], [0.0, 1.0, 0.0], y[1] - y[0] - UNDER_HEAD)
    for slot in TIE["x"]:
        s.cut_box([slot - TIE["wide"] / 2, y[0] - 1, TIE["z"][0]], [slot + TIE["wide"] / 2, COLUMN_FRONT + 1, TIE["z"][1]])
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


MAKE = {"T board carrier shoulder": shoulder, "T board carrier elbow": elbow, "hotend board holder": hotend, "board spacer 4": lambda: spacer(4.0), "board spacer 10": lambda: spacer(10.0)}
UNDER = {"board spacer 4": "T board, base", "board spacer 10": "control board"}         # which board stands on it
