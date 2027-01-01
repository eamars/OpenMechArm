"""Load check of the parts we make, from their sizes in dims.py. Runs outside Fusion.

Run:  python CAD/loads.py

Strength is checked at the JOINT'S OWN LIMIT, not at the working load: what its bearing may
carry across the axis, and EYOU's "momentary" torque about it (wrist joints 42 and 66 N·m,
arm/joints.toml; elbow 78 and 134 N·m). A part that carries that is never the weak
link, whatever the arm does or hits.

Hand formulas on plain sections; holes and corners are not modelled. CAD/fea.py checks the drawn
shapes, and `sim/dynamics.py stiffness` says how much the arm gives. Screws are tightened to
75 % of proof, friction 0.15. The screws into a joint are taken as class 12.9: at the elbow,
shoulder and base joints class 8.8 would slip before the joint's own limit. The screws that only
clamp our own parts are taken as class 8.8. EYOU's manual (3.3.3) asks for class 12.9 at 2 N·m
for M3. That is the preload taken here if the threads' and the head's
friction is 0.12, the best case; at 0.14, the usual figure for a screw as delivered, it is a tenth less
(docs/accuracy.md).

At a hard stop a joint's ring is judged by the whole of it moving in its seat (ring_holds), not by its first screw beginning to slip. That rests on a friction
of 0.15 at clean, dry faces: no oil, no grease and no thread glue between a joint and its seat. The margin goes with it in proportion.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import dims as D  # noqa: E402
import dynamics  # noqa: E402
import sizing  # noqa: E402
import screws  # noqa: E402
import tool_mount  # noqa: E402

YIELD = 275.0        # MPa, 6061-T6
BEARING = 386.0      # MPa, 6061-T6 under a screw head
FRICTION = 0.15
ABS_E = 1800.0       # MPa, printed ABS along its layers (assumed; the moulded one has 2200)
PRESSES = 380.0      # N, straight down: how hard the arm presses a waiting tool into its recess as it comes down on it, or the ring as it turns. From the simulator, as a mean over 20 ms: 320 at the
#                      touch probe's holder, 1 mm off its place and turned by 0.8 degrees; 375 with 1.5 mm. sim/change_check.py holds every change against it
STUDS = 1130.0       # N on a holder's studs, both together, for 2 ms as J6 brings the lock ring to the end of its way. From the simulator, where ring and stud do not give: 1122 at the touch probe's
#                      holder, 1 mm off its place and turned by 0.8 degrees; 959 at the hotend's. More than twice the push that stays, 929. All with the lock that had a latch;
#                      with the wedge ring J6 alone gave 734 at the most
WRIST_LANDS, LANDS_AT = 860.0, (38.8, 21.9)    # N on a holder's plate as the 48 V die while a tool slides in, and where, from the waiting tool's axis. From the simulator, as a mean over 10 ms, of cuts at every
#                                         0.02 s of the slide: 851 at a holder on the bench with the gripper, 833 with the hot tool, 590 at the touch probe's before the engine made the slides. Joints without friction, so the most there can be
LANDS_TILTS, LANDS_TWISTS = 0.36, 0.33          # N·m on J1's bearing and on J2's gear for each N of it, from the same runs
SKIPS = 330.0           # N·m at which the teeth of a gear of J2's size and ratio skip, by a maker who says it (Leaderdrive, LCSG, ratcheting torque; 260 for its plain kind). EYOU only says that no shock may pass its limit
BESIDE_MAGNET = 0.8     # mm of metal the shop drawing asks for on each side of the magnet's hole in J1's stop; drawn are 0.9 (docs/mechanics.md, notes for the shop drawings)
NEAR_POST = 0.9         # of what tips the plate forwards then goes into the nearer post, as the plate's back edge twists (finite elements: 0.86 on the bench, 0.90 at the probe's)
ON_WOOD, WOOD_GIVES = 0.2, 0.5          # friction of the base plate on the bench top, the low end for metal on wood; how much of its pull a bolt through wood is taken to lose until it is tightened again
PROOF = {"8.8": 580.0, "12.9": 970.0}   # MPa
STRESS_AREA = {"M3": 5.03, "M8": 36.6}   # mm²
HEAD_D = {"M3": 5.5, "M8": 13.0}
# which screws of screws.py hold each joint's ring, and which hold what is on its output
HOLD = {("J1", "ring"): "base joint to top plate", ("J1", "output"): "shoulder bracket to base joint",
        ("J2", "ring"): "shoulder joint to bracket", ("J2", "output"): "upper arm to shoulder joint",
        ("J3", "ring"): "elbow joint to upper arm", ("J3", "output"): "forearm to elbow joint",
        ("J4", "ring"): "J4 to end wall", ("J4", "output"): "wrist bracket 1 to J4",
        ("J5", "ring"): "J5 to wrist bracket 1", ("J5", "output"): "wrist bracket 2 to J5",
        ("J6", "ring"): "J6 to wrist bracket 2", ("J6", "output"): "tool flange to J6"}
ASKED = 1.3          # times stronger than the load, everywhere; with a screw missing, a second fault beside the runaway, ASKED_MISSING
# the ring at a hard stop, each case judged: how much less the screws of one half pull than on average, and the other half more; how many screws are missing
MISSING, ASKED_MISSING = ", one screw missing", 1.1
HARD_CASES = {"": (0.0, 0), ", its screws' pull uneven by a quarter": (0.25, 0), MISSING: (0.0, 1)}
SCREW_YIELD, M8_CORE = 1080.0, 6.47     # MPa, class 12.9; mm, an M8 thread's core


def on_its_edge(moment, r):
    """N in the screw in the middle of a round end that is tipped until it stands on its edge alone, with so much of it pressed flat that aluminium bears it. moment N·mm, r mm."""
    pull = moment / r
    for _ in range(20):
        flat = (pull / BEARING / (4 / 3 * math.sqrt(2 * r))) ** (2 / 3)        # mm: how far in from the edge that sliver of the circle goes
        pull = moment / (r - .6 * flat)                                         # its middle
    return pull


def preload(size, grade="12.9"):
    return 0.75 * PROOF[grade] * STRESS_AREA[size]      # N


def _core(r, half):
    """How far off the middle of a round face, flat on two sides at `half` from its middle, a pull may stand along those flats before the face lifts at that end, mm.
    The hole in it is left out."""
    along = ((np.arange(2000) + .5) / 1000 - 1) * r
    wide = np.minimum(np.sqrt(r * r - along * along), half)
    return float((wide * along * along).sum() / wide.sum() / r)


def held_by(joint, side):
    """How many M3 hold a joint's ring or what is on its output, and their circle's radius, m."""
    count, circle = next((g[7], g[8]) for g in screws.SCREWS if g[0] == HOLD[joint, side] and g[1] == "M3")
    return count, circle[1] / 1000


def ring_holds(n, r, grip, hits, uneven=0.0, missing=0):
    """How many times the worst of these hits a joint's n screws stand by friction before the whole joint moves in its seat, and which hit that is. `r` = their
    circle's radius, m; `grip` = one screw's friction, N; `hits` = (torque about the axis, N·m; push across it, N, from whichever side is worst);
    `uneven`, `missing`: see HARD_CASES.
    To move, the joint has to turn about some point, `off` from its axis. Every screw then slips with its full friction, and what they take up together is set
    against what torque and push give. The point where least is needed decides. Taken for that: a rigid ring, and as much friction in
    sliding as before it. Left out: that the push also tilts the ring, 3 % at most, and that the seat round the ring holds it sideways, which helps."""
    grips = grip * np.where(np.arange(n) < n // 2, 1 - uneven, 1 + uneven) * (np.arange(n) >= missing)
    off = np.concatenate([np.linspace(0.0, 3.0, 601), np.geomspace(3.0, 1000.0, 200)[1:]]) * r
    around = 2 * np.pi * (np.arange(n) / n - np.arange(8 * n)[:, None] / (8 * n))
    takes = np.min([(grips * np.hypot(r * np.cos(a) - off[:, None], r * np.sin(a))).sum(axis=1) for a in around], axis=0)
    torque, push = np.array(hits, float).T[:, :, None]
    stands = (takes / (torque + push * off)).min(axis=1)
    return float(stands.min()), int(stands.argmin())


def limit_of(joint, what):
    return next(j["spec"][what] for j in sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")[1] if j["name"] == joint)


def asked(what):
    return ASKED_MISSING if MISSING in what else ASKED


def at_a_stop(joint, hits):
    """What a hit into a stop does to a joint's screws, on both sides of it: rows (what, torque of the worst hit, what the screws stand of it)."""
    grip = preload("M3") * FRICTION
    for side in ("ring", "output"):
        n, r = held_by(joint, side)
        first = min(n * grip * r / (torque + push * r) for torque, push in hits)
        for case, (uneven, missing) in HARD_CASES.items():
            stands, at = ring_holds(n, r, grip, hits, uneven, missing)
            yield (f"{joint} moving under its {n} {side} screws{case or f' (the first slips at x{first:.2f})'}", hits[at][0], stands * hits[at][0])


def finger():
    """The springy finger on the hotend's wedge, as a beam from the wedge's round corner to its nose: N for each mm its nose is pushed in, and how much its plastic is stretched by that, as a share."""
    f, (root, middle, corner, _) = D.HOTEND_FINGER, D.HOTEND_FINGER_ROOT
    (nose, _, r), (thick, thin), curve = f["nose"], f["thick"], f["root"]
    u = np.linspace(root - curve * 0.95, nose, 4001)                # from where the curve at its root has made it three times as thick
    deep = np.where(u > root, thick + (thin - thick) * (u - root) / (nose - root), f["out"] - middle - np.sqrt(np.maximum(curve ** 2 - (u - root) ** 2, 0.0)))
    arm, stiff = nose - u, ABS_E * f["high"] * deep ** 3 / 12
    gives = 1.0 / np.trapezoid(arm ** 2 / stiff, u)
    return float(gives), float((gives * arm * deep / 2 / stiff).max())


def main() -> int:
    _, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    by_name = {j["name"]: j for j in joints}
    spec = by_name["J4"]["spec"]
    limit = spec["bending_moment"]                  # N·m across the bearing
    LIMIT_TORQUE = spec["momentary_torque"]         # N·m about the axis
    wall = D.SEAT + D.POCKET                        # a wall that holds a joint
    out = []                                        # (part, what, demand, capacity, unit)

    # --- screws, the same at every wrist joint
    f3 = preload("M3")
    slips = lambda joint, side: (lambda n, r: (f"slipping, {n} x M3 on Ø{2000 * r:.0f}", n * f3 * FRICTION * r))(*held_by(joint, side))
    for side in ("ring", "output"):
        n, r = min((held_by(j, side) for j in ("J4", "J5", "J6")), key=lambda nr: nr[0] * nr[1])
        out.append((f"{side} screws", f"slip about the axis, {n} x M3 on Ø{2000 * r:.0f}", LIMIT_TORQUE, n * f3 * FRICTION * r, "N·m"))
        out.append((f"{side} screws", "most-loaded screw under the bearing's limit", 2 * limit / (n * r), f3, "N"))
    # M3 as the joints' maker has them tightened; M8, between our own parts, as the sums here take them: as class 8.8
    for size, hole, grade in (("M3", D.M3_HOLE, "12.9"), ("M8", D.POST_SCREW_HOLE, "8.8")):
        area = math.pi / 4 * (HEAD_D[size] ** 2 - hole ** 2)
        out.append(("under a screw head", f"{size} head on aluminium, tightened as {grade}", preload(size, grade) / area, BEARING, "MPa"))

    # --- bracket 1
    w = D.LEG * D.J4_LEG ** 2 / 6
    out.append(("bracket 1", "leg on J4, bent across its thickness", limit * 1000 / w, YIELD, "MPa"))
    out.append(("bracket 1", "leg on J4, twisted", 3 * limit * 1000 / (D.LEG * D.J4_LEG ** 2), 0.58 * YIELD, "MPa"))
    w = (D.LEG - D.SLOT_L) * (D.SEAT + D.J5_POCKET) ** 2 / 6
    out.append(("bracket 1", "leg holding J5, bent across its thickness at the cable slot", limit * 1000 / w, YIELD, "MPa"))

    # --- bracket 2, across its floor at J5's axis
    out.append(("bracket 2", "floor bent across its thickness", limit * 1000 * 6 / (2 * D.FLOOR_HALF * D.FLOOR ** 2), YIELD, "MPa"))
    out.append(("bracket 2", "floor twisted by J6's limit torque", 3 * LIMIT_TORQUE * 1000 / (2 * D.FLOOR_HALF * D.FLOOR ** 2), 0.58 * YIELD, "MPa"))

    # --- the forearm: a solid bar on the elbow joint's output, a fork round J4, and the end wall across it that holds J4
    j3 = by_name["J3"]["spec"]
    elbow_torque = j3["momentary_torque"]
    said, stands = slips("J3", "output")
    out.append(("forearm", f"elbow joint's output screws {said}", elbow_torque, stands, "N·m"))
    out.append(("forearm", "most-loaded elbow screw under the elbow bearing's limit", 2 * j3["bending_moment"] / math.prod(held_by("J3", "output")), f3, "N"))
    wide, thick = D.FOREARM_BAR, D.FOREARM_FLAT
    edge, across, twist = thick * wide ** 2 / 6, wide * thick ** 2 / 6, wide * thick ** 2 / (3 + 1.8 * thick / wide)
    out.append(("forearm", "bent on edge by the elbow's limit torque", elbow_torque * 1000 / edge, YIELD, "MPa"))
    out.append(("forearm", "bent across its thickness by J4's bearing limit", limit * 1000 / across, YIELD, "MPa"))
    out.append(("forearm", "twisted by J4's limit torque", LIMIT_TORQUE * 1000 / twist, 0.58 * YIELD, "MPa"))
    prongs = 2 * (D.FOREARM_WIDE / 2 - D.FORK_BED[0][1]) * D.FOREARM_THICK ** 2 / 6       # at their thinnest all the way down
    out.append(("forearm", "the fork's two sides bent by J4's bearing limit", limit * 1000 / prongs, YIELD, "MPa"))
    places = [(y, side * z) for y, z in D.WALL_SCREWS for side in (-1, 1)]      # from J4's axis
    slip = sum(f3 * FRICTION * math.hypot(y, z) / 1000 for y, z in places)
    out.append(("forearm", "end wall's screws slipping, 6 x M3, its tongue not counted", LIMIT_TORQUE, slip, "N·m"))
    y_out = by_name["J3"]["output_face"][1]
    opens = min(sum(f3 * abs(pivot - y) / 1000 for y, _ in places) for pivot in (y_out, y_out - D.FOREARM_THICK))
    out.append(("forearm", "end wall opening at one edge under J4's bearing limit", limit, opens, "N·m"))
    # the end wall is weakest where J4's pocket thins it, level with the edge of the bore
    chord = 2 * math.sqrt((spec["ring_d"] / 2) ** 2 - ((spec["out_d"] + D.BORE_EXTRA) / 2) ** 2)
    w_wall = ((D.FOREARM_WIDE - chord) * D.WALL_THICK ** 2 + chord * D.SEAT ** 2) / 6
    out.append(("forearm", "end wall bent across its thickness at J4's pocket", limit * 1000 / w_wall, YIELD, "MPa"))

    # --- upper arm, shoulder bracket and base, at the elbow, shoulder and base joints' limits
    j2 = by_name["J2"]["spec"]                      # the base joint is the same model
    big_tilt, big_torque = j2["bending_moment"], j2["momentary_torque"]
    for what, joint, side, torque in (("elbow joint's ring", "J3", "ring", elbow_torque), ("shoulder joint's output", "J2", "output", big_torque)):
        said, stands = slips(joint, side)
        out.append(("upper arm", f"{what} screws {said}", torque, stands, "N·m"))
    wide, thick = D.UPPER_WIDE, D.UPPER_THICK       # a solid bar
    edge, across, twist = thick * wide ** 2 / 6, wide * thick ** 2 / 6, wide * thick ** 2 / (3 + 1.8 * thick / wide)
    out.append(("upper arm", "bent on edge by the shoulder's limit torque", big_torque * 1000 / edge, YIELD, "MPa"))
    out.append(("upper arm", "bent across its thickness by the shoulder bearing's limit", big_tilt * 1000 / across, YIELD, "MPa"))
    out.append(("upper arm", "twisted by the elbow bearing's limit", j3["bending_moment"] * 1000 / twist, 0.58 * YIELD, "MPa"))
    upright = D.PHU20_SEAT + D.SHOULDER_COLLAR
    for what, joint, side in (("shoulder joint's ring", "J2", "ring"), ("base joint's output", "J1", "output")):
        said, stands = slips(joint, side)
        out.append(("shoulder bracket", f"{what} screws {said}", big_torque, stands, "N·m"))
    out.append(("shoulder bracket", "upright bent across its thickness by the shoulder bearing's limit", big_tilt * 1000 / (D.SHOULDER_WIDE * upright ** 2 / 6), YIELD, "MPa"))
    said, stands = slips("J1", "ring")
    out.append(("base", f"base joint's ring screws {said}", big_torque, stands, "N·m"))
    post_r = D.POST_AT * math.sqrt(2) / 1000        # m, a post's distance from the axis
    post_len = (by_name["J1"]["output_face"][2] - j2["ring_to_output"] - D.TOP_POCKET + D.POST_GROOVE[1] - D.BASE_PLATE[2]) / 1000
    lifts = min(D.POST_D / 8, _core(D.POST_D / 2, D.POST_FLATS[0] / 2))       # its lower end is round, its upper one flat on two sides; the joint's torque bends it along them, as
    #                                                                         the groove runs round the joint's axis
    f8 = screws.tight("top plate to posts") / (.2 * 8 / 1000)
    post_end = lambda torque: torque / (4 * post_r) * post_len / 2      # N·m at each end of a post
    out.append(("base", "a post pulled by the base bearing's limit, one M8 each end", big_tilt / (2 * 2 * D.POST_AT / 1000), f8, "N"))
    out.append(("base", "a post's end lifting at one edge, base joint driving at its peak", post_end(j2["peak_torque"]), f8 * lifts / 1000, "N·m"))
    out.append(("base", "a post's end tipping over, base joint knocked to its limit", post_end(big_torque), f8 * D.POST_D / 2000, "N·m"))

    # --- the base on the bench: its bolts go through the wooden top into steel strips
    drawn_to = screws.tight("base to bench")
    n, r = next((g[7], g[8][1] / 1000) for g in screws.SCREWS if g[0] == "base to bench")
    left = drawn_to / (.2 * 8 / 1000) * (1 - WOOD_GIVES)
    out.append(("base", f"one of its {n} bolts pulled by the base bearing's limit, half its own pull lost", 2 * by_name["J1"]["spec"]["bending_moment"] / (n * r), left, "N"))
    out.append(("base", "sliding round on the bench, base joint knocked to its limit, the same", by_name["J1"]["spec"]["momentary_torque"], n * left * ON_WOOD * r, "N·m"))

    # --- the tool mount: how well it holds a tool, and what a knock does to the lock ring and the flange's wall, is in tool_mount.py. Here only the tool's own thread: the
    # tool tips over two of its balls, and the head across from them takes it all
    head = 1000 * limit / (1.5 * D.MOUNT_AT)
    deep = screws.SHOULDER_THREAD - D.STUD_WASHER[2]
    out.append(("tool plate", "a shoulder screw's M4 thread torn out, under J6's bearing limit", head / (math.pi * 4 * min(deep, D.TOOL_PLATE) * .5), 0.58 * YIELD, "MPa"))

    # --- a tool's holder, as J6 turns the lock ring against it. At the end of the ring's way J6 pushes with all it has there, in every change: tool_mount.hardest(). As that comes all at
    # once, with J6's rotor still running, STUDS counts for what may bend or tip; what only opens an edge for a moment and closes again is held against the push that stays.
    # One lever end that pushes alone does it only until the tool lies against its recess, after half a millimetre. Everything on one stud is the worst for it; the hub then pushes the arm the other way. The posts are one M8 at each end, drawn to 12 N·m
    push = tool_mount.pushed(tool_mount.hardest())
    top = D.HOLDER_FACE - D.TOOL_PLATE + D.HOLDER_WALL
    high = tool_mount.BACK + D.RING / 2 - D.FLANGE - D.MOUNT_GAP         # the ring's middle, behind the tool face
    root, nest = D.HOLDER_MOUTH[2], D.MOUNT_AT + D.TOOL_LOBE + D.HOLDER_AIR
    narrow, across = -D.HOLDER_PLATE[0] - nest, D.HOLDER_PLATE[1] - nest       # the plate's two arms, counted without their thin part under the recess
    most = max(2 * push, STUDS)
    bent = most * (D.HOLDER_FACE - high - top)
    out.append(("holder plate", "a stud bent by the lock ring, J6 pushing with all it has", bent / (math.pi * D.HOLDER_STUD ** 3 / 32), YIELD, "MPa"))
    out.append(("holder plate", "its narrower arm bent where that stud stands", bent / (narrow * (D.HOLDER_FLOOR + D.HOLDER_TAPE + D.HOLDER_WALL) ** 2 / 6), YIELD, "MPa"))
    out.append(("holder plate", "the floor of its recess, the arm coming down on the tool", PRESSES / 2 * (D.TOOL_LOBE + D.HOLDER_AIR) / (2 * D.TOOL_LOBE * D.HOLDER_FLOOR ** 2 / 6), YIELD, "MPa"))
    # the 48 V die while a tool slides in: the arm sinks until its brakes hold, and J6's bracket lands on the front end of one of the plate's two arms
    out.append(("holder plate", "its wider arm, the wrist landing on it as the 48 V die", WRIST_LANDS * (LANDS_AT[1] - root) / (across * (D.HOLDER_FLOOR + D.HOLDER_TAPE + D.HOLDER_WALL) ** 2 / 6), YIELD, "MPa"))
    for post, places in (("holder post", D.HOLDER_POSTS), ("probe post", D.PROBE_POSTS)):
        # its end lifts all but at one edge for those hundredths of a second and closes again, as long as its screw does not stretch for good
        out.append((post, "its M8 pulled as that end tips up, the same", on_its_edge(NEAR_POST * WRIST_LANDS * (LANDS_AT[1] - places[0][1]), D.HOLDER_POST / 2), PROOF["12.9"] * STRESS_AREA["M8"], "N"))
    for post, places, face, foot in (("holder post", D.HOLDER_POSTS, D.HOLDER_FACE, D.HOLDER_FOOT[4]), ("probe post", D.PROBE_POSTS, D.PROBE_HOLDER_FACE, D.BASE_PLATE[2])):
        apart, tall = places[1][0] - places[0][0], face - D.TOOL_PLATE - D.HOLDER_TAPE - D.HOLDER_FLOOR - foot
        out.append((post, "its end lifting at one edge, both lever ends pushing alike", push * D.HOLDER_STUDS[0] / apart * tall / 2000, f8 * D.HOLDER_POST / 8000, "N·m"))
        out.append((post, "its end tipping over, the same as it comes, all at once", most * D.HOLDER_STUDS[0] / apart * tall / 2000, f8 * D.HOLDER_POST / 2000, "N·m"))
        out.append((post, "its end tipping over, the same, and the arm still pressing down", most * D.HOLDER_STUDS[0] / apart * tall / 2000 + PRESSES / 2 * max(abs(y) for _, y in places) / 1000, f8 * D.HOLDER_POST / 2000, "N·m"))

    # --- the parts that lie on an output's plain face, without a rim (docs/mechanics.md): only the screws' clamping passes the tilt on.
    # The face is taken as a full disc, which lifts sooner than the ring it is
    for joint, part in (("J2", "upper arm"), ("J3", "forearm"), ("J4", "wrist bracket 1"), ("J5", "wrist bracket 2"), ("J6", "tool flange")):
        own, (n, _) = by_name[joint]["spec"], held_by(joint, "output")
        out.append((part, f"its face lifting off {joint}'s output at one edge, bearing's limit", own["bending_moment"], n * f3 * own["out_d"] / 8000, "N·m"))

    # --- the hard stops, hit by a runaway (sim/dynamics.py stops): the screw bent, and pressed into its hole.
    # `arm_` is from the face the screw stands on to the middle of what is hit of its ring
    stops = {"J1": "base turn's stop in the top plate", "J2": "shoulder's stops in the bracket", "J3": "elbow's stop in the upper arm"}
    for name, hit in dynamics.stop_hits().items():
        force, long = hit["force"], D.STOP_RING[name][1]
        # the ring's force goes on through the joint, and with the gear's torque through the screws on both sides of it
        out += [("hard stops", what, twist, stands, "N·m") for what, twist, stands in at_a_stop(name, [(one["gear"], one["bearing"]) for one in hit["each"]])]
        deep = {"J1": D.BASE_SEAT + D.TOP_POCKET - D.KEY_FREE, "J2": D.PHU20_SEAT + D.SHOULDER_COLLAR - D.KEY_FREE, "J3": D.FOLD_THREAD}[name]
        arm_ = D.STOP_RING_OFF[name] + long - dynamics.stop_places()[name][1] / 2
        pull = screws.tight(stops[name]) / (.2 * D.STOP_PIN / 1000)       # the screw is drawn tight: its own pull and the hit's bending, both on the thread's core
        out.append(("hard stops", f"{name}'s screw pulled and bent, class 12.9", pull / (math.pi / 4 * M8_CORE ** 2) + force * arm_ / (math.pi * M8_CORE ** 3 / 32), SCREW_YIELD, "MPa"))
        press = force / (D.STOP_PIN * deep) * (1 + 6 * (arm_ + deep / 2) / deep)
        out.append(("hard stops", f"{name}'s screw pressed into the edge of its hole", press, BEARING, "MPa"))
        if name == "J1":
            near, far, half = D.TURN_LUG
            out.append(("hard stops", "the lug under the foot, bent", force * (D.FOOT_RAISE + j2["ring_to_output"] - D.BASE_SEAT - arm_) / ((far - near) * (2 * half) ** 2 / 6), YIELD, "MPa"))
            # the hole for the mark's magnet ends below where it bends. As if the whole push of the ring went past it, through the two thin walls beside it, as thin as the shop drawing allows
            out.append(("hard stops", "the lug under the foot, pressed beside the magnet's hole", force / (dynamics.stop_places()[name][1] * 2 * BESIDE_MAGNET), YIELD, "MPa"))
        if name == "J2":
            # each ring hits a key, which is one piece with the upper arm and stands on its inner face over its whole length
            near, far, half = D.KEY
            out.append(("hard stops", "a key of the shoulder's sheared off the upper arm", force / ((far - near) * 2 * half), 0.58 * YIELD, "MPa"))
            wide = 2 * D.KEY_PIN_EAR                    # the ear round the upper screw, as a beam that leaves the upright's round there
            out.append(("hard stops", "the ear round the shoulder's upper stop screw, bent and twisted", 6 * force * (D.KEY_PIN_R - D.SHOULDER_WIDE / 2 + D.KEY_PIN_EAR) / (deep * (2 * wide) ** 2)
                        + force * (arm_ + deep / 2) / (2 * wide * deep ** 2 / 4.5), YIELD, "MPa"))

    for name, deep in screws.SHORT.items():
        out.append(("short threads", f"{name}: torn out, {deep:g} mm in, drawn tight", screws.tight(name) / (.2 * 8 / 1000) / (math.pi * 8 * deep * .5), 0.58 * YIELD, "MPa"))

    print("Strength at each joint's own limit\n")
    margins = {}
    for part, what, demand, capacity, unit in out:
        margin = margins[f"{part}, {what}"] = capacity / demand
        print(f"  {part:<18} {what:<68} {demand:7.1f} of {capacity:7.1f} {unit:<4} x{margin:.2f}")

    tilt, twist = LANDS_TILTS * WRIST_LANDS, LANDS_TWISTS * WRIST_LANDS
    safe = limit_of("J1", "bearing_static") / (2000 * tilt / limit_of("J1", "bearing_pitch_d") + .44 * WRIST_LANDS)
    print(f"\nNot judged, as it asks for the 48 V supply itself to die while a tool slides in: the wrist lands on a holder with {WRIST_LANDS:.0f} N, for some hundredths of a second."
          f"\n  J1's bearing gets {tilt:.0f} N·m, {tilt / limit_of('J1', 'bending_moment'):.1f} times what it may carry for good. For a moment its static rating counts: x{safe:.1f}, and EYOU asks for x{dynamics.IMPACT_SAFETY:g} in a knock."
          f"\n  J2's gear gets {twist:.0f} N·m, {twist / limit_of('J2', 'momentary_torque'):.1f} times what EYOU allows for a moment. A gear of its size skips teeth from {SKIPS:.0f} on, x{SKIPS / twist:.1f}. If it does, J2's zero is off.")

    weak = [what for what, margin in margins.items() if margin < asked(what)]
    print("\nVerdict:", "pass, every part carries its joint's limit" if not weak else f"FAIL, less than x{ASKED:g} left, or x{ASKED_MISSING:g} with a screw missing: {'; '.join(weak)}",
          f"(smallest margin x{min(margins.values()):.2f})")
    return int(bool(weak))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
