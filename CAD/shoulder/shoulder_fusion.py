"""The shoulder bracket and the upper arm, drawn into the Fusion assembly around EYOU's real
base, shoulder and elbow joint models.

Runs inside Fusion (its own Python), with `OpenMechArm assembly` open and active.

  build()   draws the parts as components of the assembly, replacing any drawn before
  report()  each part's mass, centre of mass and size, whether any part cuts into a joint or
            into another part, and how far the elbow folds before the forearm meets the upper arm
  export()  writes one STEP file per part beside this script

The parts (docs/006-upper-arm-shoulder-base.md):
  shoulder bracket  one piece: a foot on the base joint's output, an upright that holds the shoulder
                    joint, which lies over the foot, and a rib at each edge
  upper arm         one flat plate with a pocket in its outer side for the cable. One end bolts onto
                    the shoulder joint's output, the other holds the elbow joint
  upper arm spacer  flat sheet between the shoulder joint's output and the upper arm
  upper arm key     the shoulder stop's block, pinned and screwed to the upper arm's inner face
  upper arm lid     flat sheet over that pocket. It stops the arm from twisting

To run one through the Fusion MCP, send a script whose run() loads this file and calls it.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)      # Fusion keeps modules loaded between runs
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

PARTS = ["shoulder bracket", "upper arm", "upper arm spacer", "upper arm key", "upper arm lid"]
JOINTS = ["J1", "J2", "J3"]


def _check_axes(j1, j2, j3):
    if (j1["axis"], j2["axis"], j3["axis"]) != ([0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [0.0, -1.0, 0.0]):
        raise RuntimeError("these parts are drawn for J1 along +Z, J2 along +Y and J3 along -Y; arm.toml has changed")


def shoulder_bracket(j1, p1, j2, p2):
    c1, c2 = j1["output_face"], j2["output_face"]
    x, y, half = c1[0], c1[1], SHOULDER_WIDE / 2
    z0, z1, z2 = c1[2], c1[2] + FOOT, c1[2] + FOOT_SIDE     # the foot's underside, and the tops of its middle and its sides
    ring = c2[1] - j2["spec"]["ring_to_output"]             # the shoulder joint's ring face
    y0, y1 = ring - SHOULDER_COLLAR, ring + PHU20_SEAT   # the upright's back and front
    rear = y + FOOT_REAR
    s = pf.rounded([x - FOOT_HALF, rear, z0], [x + FOOT_HALF, y1 + 10.0, z2], 2, 8.0)                # foot
    s.cut_box([x - FOOT_HALF - 1, y1, z0 - 1], [x + FOOT_HALF + 1, y1 + 20, z2 + 1])
    inner, r = half - RIB, FOOT_CORNER                      # between the ribs the foot is low, with a round corner up into each
    s.cut_box([x - inner, rear - 1, z1], [x + inner, y0, z2 + 1])

    def corner(side, back, low, high):
        a, b = sorted((x + side * (inner - r), x + side * inner))
        c = pf.Solid()
        c.add_box([a, back, low], [b, y0, high])
        c.cut_cyl([x + side * (inner - r), back - 1, z1 + r], [x + side * (inner - r), y0 + 1, z1 + r], 2 * r)
        return c
    for side in (-1, 1):
        s.add_solid(corner(side, rear, z1, z2))
    # the underside: what lies on the output and the rim stay low, the rest is raised, but for the stop's lug
    raised = pf.Solid()
    raised.add_box([x - FOOT_HALF - 1, rear - 1, z0 - 1], [x + FOOT_HALF + 1, y1 + 1, z0 + FOOT_RAISE])
    raised.cut_cyl([x, y, z0 - 2], [x, y, z0 + FOOT_RAISE + 1], j1["spec"]["out_d"] + 2 * RIM_WALL)
    s.cut_solid(raised)
    top = c1[2] - j1["spec"]["ring_to_output"] + PHU20_SEAT                                          # the base's top plate
    near, far, wide = TURN_LUG
    s.add_box([x - far, y - wide, top + TURN_LUG_CLEAR], [x - near, y + wide, z0 + FOOT_RAISE + 1])
    pf.rim(s, j1, RIM_PHU20, 1.0)
    s.cut_box([x - FOOT_HALF, y1, z0 - 20], [x + FOOT_HALF, y1 + 10, z2])       # the front is one flat face, on which the part lies
    # the upright, round on top, and its ribs
    s.add_box([c2[0] - half, y0, z2 - 1], [c2[0] + half, y1, c2[2]])
    head = pf.Solid()
    head.add_cyl([c2[0], y0, c2[2]], [c2[0], y1, c2[2]], SHOULDER_WIDE)
    head.cut_box([c2[0] - half - 1, y0 - 1, c2[2] - half - 1], [c2[0] + half + 1, y1 + 1, c2[2] - 1])      # only its upper half
    s.add_solid(head)
    for side in (-1, 1):                                # the two front edges, which sweep over the base: cut off, up to where the top turns in
        pf.chamfer_edge(s, [c2[0] + side * half, y1, (z0 - 5 + c2[2] + 30) / 2], [-side, 0, 0], [0, -1, 0], BLUNT, c2[2] + 35 - z0)
    k = 1 / math.sqrt(2)
    for side in (-1, 1):
        a, b = sorted((c2[0] + side * half, c2[0] + side * (half - RIB)))
        rib = pf.Solid()
        rib.add_box([a, y0 - RIB_LONG, z2 - 1], [b, y0 + 1, z2 + RIB_LONG])
        rib.add_solid(corner(side, y0 - RIB_LONG, z2 - 1, z1 + r))
        rib.cut_box([a - 20, y0 - RIB_LONG - 1, c2[2]], [b + 20, y0 + 2, c2[2] + 20])     # no higher than the upright's straight part
        rib.cut_slab([(a + b) / 2, y0 - RIB_LONG / 2 - k * 50, z2 + RIB_LONG / 2 + k * 50], [1, 0, 0], [0, k, k], 90, 300, 100)
        s.add_solid(rib)
    # below the shoulder joint's ring the collar is open, from the foot's middle up into the ring's pocket
    r, back = FOOT_WINDOW_R, y + FOOT_WINDOW_BACK
    window = pf.Solid()
    window.add_box([x - FOOT_WINDOW, y0 - 1, z1 + r], [x + FOOT_WINDOW, back, c2[2]])
    window.add_box([x - FOOT_WINDOW + r, y0 - 1, z1], [x + FOOT_WINDOW - r, back, z1 + r + 1])
    for side in (-1, 1):
        at = x + side * (FOOT_WINDOW - r)
        window.add_cyl([at, y0 - 1, z1 + r], [at, back, z1 + r], 2 * r)
    s.cut_solid(window)
    # what bolts and turns: the foot's screws, the cable's hole and slot, the shoulder joint's ring
    used = [a for a in p1["output"]
            if not (math.sin(math.radians(a)) > 0 and abs(31.0 * math.cos(math.radians(a))) < FOOT_TOO_NEAR)]
    print("shoulder bracket: uses", len(used), "of the base joint's 16 output holes")
    for angle in used:
        at = pf.around(c1, j1["axis"], 31.0, angle)
        s.cut_cyl([at[0], at[1], z0 - 1], [at[0], at[1], z1 + 1], M3_HOLE)
    wide, long = SLOT_OUT
    s.cut_box([x, y - wide / 2, z0 - 1], [x + long - wide / 2, y + wide / 2, z1 + 1])
    for at in (x, x + long - wide / 2):
        s.cut_cyl([at, y, z0 - 1], [at, y, z1 + 1], wide)
    pf.hold(s, j2, p2["ring"], 84.0, PHU20_SEAT, SHOULDER_COLLAR, M3_HOLE, PHU_BORE_EXTRA)
    # the zero pins: through the foot into the base's top plate, and through the upper arm into the upright
    at = pf.zero_at(j1, z2)
    s.cut_cyl(pf.add(at, [0, 0, 1], 1), [at[0], at[1], z0 - 1], ZERO_PIN)
    at = pf.zero_at(j2, y1)
    s.cut_cyl(pf.add(at, [0, 1, 0], 1), pf.add(at, [0, -1, 0], y1 - y0 + 1), ZERO_PIN)
    a = math.radians(KEY_PIN_ANGLE)                         # the pins of the shoulder's two stops, right through
    for side in (-1, 1):
        px, pz = c2[0] + side * KEY_PIN_R * math.cos(a), c2[2] - KEY_PIN_R * math.sin(a)
        s.cut_cyl([px, y0 - 1, pz], [px, y1 + 1, pz], STOP_PIN)
        pf.drill(s, [x + side * SHOULDER_COVER_AT[0], rear, z0 + SHOULDER_COVER_AT[1]], [0, 1, 0], COVER_TAP_DEEP, M3_TAP)
    pf.mounts(s, "shoulder bracket")
    return s


def upper_arm(j2, p2, j3, p3):
    c2, c3 = j2["output_face"], j3["output_face"]
    ring = c3[1] + j3["spec"]["ring_to_output"]         # the elbow joint's ring face (its axis is -Y)
    y0 = ring - PHU17_SEAT                              # the inner face; the elbow joint is held against it
    y1, floor = y0 + UPPER_THICK, y0 + UPPER_FLOOR      # the outer face, and the pocket's floor
    if y0 <= c2[1]:
        raise RuntimeError("the upper arm would start behind the shoulder joint's output face")
    zc, half, inside = c2[2], UPPER_WIDE / 2, UPPER_WIDE / 2 - UPPER_RIM
    s = pf.Solid()
    s.add_box([c2[0], y0, zc - half], [c3[0], y1, zc + half])
    for c in (c2, c3):
        s.add_cyl([c[0], y0, zc], [c[0], y1, zc], UPPER_WIDE)
    end = c3[0] - UPPER_POCKET_END
    s.cut_solid(pf.rounded([c2[0], floor, zc - inside], [end, y1 + 1, zc + inside], 1, POCKET_CORNER))
    s.cut_box([c2[0], floor, zc - inside], [c2[0] + 2 * POCKET_CORNER, y1 + 1, zc + inside])
    s.cut_cyl([c2[0], floor, zc], [c2[0], y1 + 1, zc], 2 * inside)
    pf.carry(s, j2, p2["output"], 62.0, floor - c2[1], M3_HOLE, M3_HEAD_BORE, floor - c2[1], PHU20_CABLE_HOLE)
    pf.hold(s, j3, p3["ring"], 74.0, PHU17_SEAT, PHU_POCKET, M3_HOLE, PHU_BORE_EXTRA)
    s.cut_cyl([c3[0], ring + PHU_POCKET, zc], [c3[0], y1 + 1, zc], j3["spec"]["ring_d"] + 1.0)      # clear of its body
    # the stops: the shoulder key's dowels and screws, and the elbow's pin in its boss
    front = c2[1] - j2["spec"]["ring_to_output"] + PHU20_SEAT        # the shoulder bracket's front
    for (along, across), d in ((KEY_DOWEL_AT, KEY_DOWEL), (KEY_SCREW_AT, M3_TAP)):
        for side in (-1, 1):
            s.cut_cyl([c2[0] + along, y0 - 1, zc + side * across], [c2[0] + along, floor + 1, zc + side * across], d)
    x = c3[0] - FOLD_PIN_AT
    s.add_cyl([x, y0, zc], [x, y0 + FOLD_BOSS, zc], FOLD_BOSS_D)
    s.cut_cyl([x, y0 - 1, zc], [x, y0 + FOLD_BOSS + 1, zc], STOP_PIN)
    # the zero pins: through this part into the shoulder bracket, and through its other end into the forearm
    z = pf.zero_at(j2, floor)
    s.cut_cyl(pf.add(z, [0, 1, 0], 1), pf.add(z, [0, -1, 0], floor - front), ZERO_PIN)
    z = pf.zero_at(j3, y0)
    s.cut_cyl(pf.add(z, [0, -1, 0], 1), pf.add(z, [0, 1, 0], UPPER_THICK + 1), ZERO_PIN)
    pf.bevel(s, [c2[0], floor, zc], [0, 1, 0], PHU20_CABLE_HOLE)
    for x, z in _lid_screws(c2, c3) + _cover_screws(c2, c3):
        pf.drill(s, [x, y1, z], [0, -1, 0], COVER_TAP_DEEP, M3_TAP)
    pf.mounts(s, "upper arm")
    return s


def upper_arm_spacer(j2, p2, j3):
    c, a = j2["output_face"], j2["axis"]
    thick = j3["output_face"][1] + j3["spec"]["ring_to_output"] - PHU17_SEAT - c[1]
    if abs(thick - SPACER) > 1e-6:
        raise RuntimeError(f"between the shoulder joint and the upper arm there are {thick:.2f} mm, the spacer is {SPACER}")
    s = pf.Solid()
    s.add_cyl(c, pf.add(c, a, SPACER), j2["spec"]["out_d"])
    s.cut_cyl(pf.add(c, a, -1), pf.add(c, a, SPACER + 1), PHU20_CABLE_HOLE)
    for angle in p2["output"]:
        at = pf.around(c, a, 31.0, angle)
        s.cut_cyl(pf.add(at, a, -1), pf.add(at, a, SPACER + 1), SPACER_HOLE)
    return s


def upper_arm_key(j2, j3):
    c, (x0, x1, up) = j2["output_face"], KEY
    y0 = c[1] - j2["spec"]["ring_to_output"] + PHU20_SEAT + KEY_CLEAR
    y1 = j3["output_face"][1] + j3["spec"]["ring_to_output"] - PHU17_SEAT        # the upper arm's inner face
    if abs(y1 - y0 - KEY_THICK) > 1e-6:
        raise RuntimeError(f"the key has {y1 - y0:.2f} mm of room, its plate is {KEY_THICK}")
    s = pf.Solid()
    s.add_box([c[0] + math.sqrt(x0 ** 2 - up ** 2) - 1, y0, c[2] - up], [c[0] + x1, y1, c[2] + up])
    s.cut_cyl([c[0], y0 - 1, c[2]], [c[0], y1 + 1, c[2]], 2 * x0)
    for side in (-1, 1):
        pf.round_edge(s, [c[0] + x1, (y0 + y1) / 2, c[2] + side * up], [-1, 0, 0], [0, 0, -side], BLUNT, y1 - y0 + 2)       # its two outer corners
        x, z = c[0] + KEY_DOWEL_AT[0], c[2] + side * KEY_DOWEL_AT[1]
        s.cut_cyl([x, y0 - 1, z], [x, y1 + 1, z], KEY_DOWEL_HOLE)
        x, z = c[0] + KEY_SCREW_AT[0], c[2] + side * KEY_SCREW_AT[1]
        s.cut_cyl([x, y0 - 1, z], [x, y1 + 1, z], M3_HOLE)
        s.cut_cyl([x, y0 - 1, z], [x, y1 - KEY_UNDER_HEAD, z], M3_HEAD_BORE)
    return s


def _lid_screws(c2, c3):
    """The lid's own screws (X, Z)."""
    own = [(c2[0] + along, c2[2] + side * across) for along, across in LID_SCREWS for side in (-1, 1)]
    return own + [(c[0] + along, c[2] + across) for c, screws in ((c2, LID_SCREWS_SHOULDER), (c3, LID_SCREWS_ELBOW))
                  for along, across in screws]


def _cover_screws(c2, c3):
    """Where the two covers on the lid are screwed down (X, Z): through the lid, into threads of their own."""
    return [(c[0] + along, c[2] + across) for c, screws in ((c2, UPPER_COVER_SCREWS), (c3, ELBOW_COVER_SCREWS))
            for along, across in screws]


def upper_arm_lid(j2, j3):
    c2, c3 = j2["output_face"], j3["output_face"]
    y0 = c3[1] + j3["spec"]["ring_to_output"] - PHU17_SEAT + UPPER_THICK
    y1, zc, half = y0 + LID_THICK, c2[2], UPPER_WIDE / 2
    s = pf.Solid()
    s.add_box([c2[0], y0, zc - half], [c3[0], y1, zc + half])
    for c in (c2, c3):
        s.add_cyl([c[0], y0, zc], [c[0], y1, zc], UPPER_WIDE)
    s.cut_cyl([c3[0], y0 - 1, zc], [c3[0], y1 + 1, zc], j3["spec"]["ring_d"] + 1.0)
    x0, x1, up = LID_WINDOW
    s.cut_solid(pf.rounded([c2[0] + x0, y0 - 1, zc - up], [c2[0] + x1, y1 + 1, zc + up], 1, POCKET_CORNER))
    for x, z in _lid_screws(c2, c3):
        s.cut_cyl([x, y0 - 1, z], [x, y1 + 1, z], M3_HOLE)
    for x, z in _cover_screws(c2, c3):
        s.cut_cyl([x, y0 - 1, z], [x, y1 + 1, z], COVER_PASS)
    for joint in (j2, j3):                              # the zero pins of shoulder and elbow pass, so the lid can stay on
        p = pf.zero_at(joint, y0)
        s.cut_cyl(pf.add(p, [0, -1, 0], 1), pf.add(p, [0, 1, 0], LID_THICK + 1), ZERO_PIN + 1.0)
    pf.mounts(s, "upper arm lid")
    return s


def build():
    joints = pf.joints()
    placed = pf.tagged(pf.design().rootComponent, pf.ATTR_JOINT)
    j1, j2, j3 = (joints[n] for n in JOINTS)
    _check_axes(j1, j2, j3)
    p1 = pf.phu_patterns(placed["J1"], j1, 62.0, 84.0)
    p2 = pf.phu_patterns(placed["J2"], j2, 62.0, 84.0)
    p3 = pf.phu_patterns(placed["J3"], j3, 54.0, 74.0)
    pf.draw({
        "shoulder bracket": shoulder_bracket(j1, p1, j2, p2),
        "upper arm": upper_arm(j2, p2, j3, p3),
        "upper arm spacer": upper_arm_spacer(j2, p2, j3),
        "upper arm key": upper_arm_key(j2, j3),
        "upper arm lid": upper_arm_lid(j2, j3),
    })


def report():
    pf.report(PARTS, JOINTS)
    drawn = pf.tagged(pf.design().rootComponent, pf.ATTR_PART)
    if "forearm" in drawn:
        pf.swing(["forearm", "forearm end wall"], pf.joints()["J3"], [150, 158, 165, -150, -158, -165], ["upper arm", "shoulder bracket"])


def export():
    pf.export(PARTS, HERE)
