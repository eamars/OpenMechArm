"""The base, drawn into the Fusion assembly around EYOU's real base joint model.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, and whether any part cuts into a joint
            or into another part
  export()  writes one STEP file per part beside this script (one post; the four are alike)

The parts (docs/006-upper-arm-shoulder-base.md):
  base plate    lies on the bench and is bolted through it
  base post     four of them, between the base plate and the top plate, around the joint's body
  base top      holds the base joint, which hangs between the posts

To run one through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)      # Fusion keeps modules loaded between runs
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

POSTS = [f"base post {i}" for i in (1, 2, 3, 4)]
PARTS = ["base plate", "base top"] + POSTS
JOINTS = ["J1"]


def _levels(j1):
    """Heights: the base plate's top, the top plate's underside and its top."""
    if j1["axis"] != [0.0, 0.0, 1.0]:
        raise RuntimeError("the base is drawn for J1 along +Z; arm.toml has changed")
    ring = j1["output_face"][2] - j1["spec"]["ring_to_output"]
    return BASE_PLATE[2], ring - TOP_POCKET, ring + PHU20_SEAT


def _post_places(j1):
    x, y = j1["output_face"][0], j1["output_face"][1]
    return [(x + sx * POST_AT, y + sy * POST_AT) for sx in (-1, 1) for sy in (-1, 1)]


def base_plate(j1):
    x, y = j1["output_face"][0], j1["output_face"][1]
    plate_top, _, _ = _levels(j1)
    s = pf.rounded([x - BASE_PLATE[0] / 2, y - BASE_PLATE[1] / 2, 0.0], [x + BASE_PLATE[0] / 2, y + BASE_PLATE[1] / 2, plate_top],
                   2, PLATE_CORNER)
    s.cut_cyl([x, y, -1], [x, y, plate_top + 1], CABLE_ENTRY_D)
    pf.mounts(s, "base plate")
    for row in pf.mounted.of("base plate"):                 # M3 threads are not cut through 12 mm: a wider hole meets them from below
        if row[2] == "M3":
            for px, py, top in row[6]:
                s.cut_cyl([px, py, -1.0], [px, py, top - row[3]], M3_HOLE)
    for turn in range(4):                               # the covers' threads, two for each panel
        for side in (-1, 1):
            px, py = pf.quarter_turns([BASE_COVER_SCREWS[0], side * BASE_COVER_SCREWS[1]], turn)
            pf.drill(s, [x + px, y + py, plate_top], [0, 0, -1], pf.mounted.BASE_M3, M3_TAP)
            s.cut_cyl([x + px, y + py, -1.0], [x + px, y + py, plate_top - pf.mounted.BASE_M3], M3_HOLE)
    for px, py in _post_places(j1):                     # the posts' screws come up from underneath, heads sunk
        s.cut_cyl([px, py, -1], [px, py, plate_top + 1], POST_SCREW_HOLE)
        s.cut_cyl([px, py, -1], [px, py, POST_HEAD_SINK], POST_HEAD_BORE)
    for d in (HOLD_DOWN_NEAR, HOLD_DOWN_FAR):
        for sx in (-1, 1):
            for sy in (-1, 1):
                s.cut_cyl([x + sx * d, y + sy * d, -1], [x + sx * d, y + sy * d, plate_top + 1], HOLD_DOWN_HOLE)
    return s


def base_post(j1, place):
    plate_top, top_under, _ = _levels(j1)
    px, py = place
    s = pf.Solid()
    s.add_cyl([px, py, plate_top], [px, py, top_under], POST_D)
    s.cut_cyl([px, py, plate_top - 1], [px, py, plate_top + 15], POST_SCREW_TAP)
    s.cut_cyl([px, py, top_under - 15], [px, py, top_under + 1], POST_SCREW_TAP)
    return s


def base_top(j1, p1):
    x, y = j1["output_face"][0], j1["output_face"][1]
    _, under, top = _levels(j1)
    half = TOP_PLATE / 2
    s = pf.rounded([x - half, y - half, under], [x + half, y + half, top], 2, TOP_CORNER)
    pf.hold(s, j1, p1["ring"], 84.0, PHU20_SEAT, TOP_POCKET, M3_HOLE, RIM_BORE_EXTRA)
    for px, py in _post_places(j1):
        s.cut_cyl([px, py, under - 1], [px, py, top + 1], POST_SCREW_HOLE)
        s.cut_cyl([px, py, top - POST_HEAD_SINK], [px, py, top + 1], POST_HEAD_BORE)
    # the pin of the base turn's stop, opposite the lug under the foot; the zero pin's hole
    s.cut_cyl([x + TURN_PIN_AT, y, under - 1], [x + TURN_PIN_AT, y, top + 1], STOP_PIN)
    at = pf.zero_at(j1, top)
    s.cut_cyl(pf.add(at, [0, 0, 1], 1), pf.add(at, [0, 0, -1], top - under + 1), ZERO_PIN)
    return s


def build():
    j1 = pf.joints()["J1"]
    p1 = pf.phu_patterns(pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)["J1"], j1, 62.0, 84.0)
    solids = {"base plate": base_plate(j1), "base top": base_top(j1, p1)}
    for name, place in zip(POSTS, _post_places(j1)):
        solids[name] = base_post(j1, place)
    pf.draw(solids)


def report():
    pf.report(PARTS, JOINTS)


def export():
    pf.export(PARTS[:3], HERE)
