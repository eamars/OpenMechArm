"""Every screw of the arm, in groups: the one place they are listed. When each goes in: arm/order.toml.

Plain data, no packages. fit.py checks them on the drawn parts; arm/bought.py takes their weight from here.
"""

import math
import tomllib
from pathlib import Path

# name, screw, its length, head Ø, key Ø; the part its head sits on, that hole's Ø, how many; which joint's
# circle it lies on and the radius (or None); the way it goes in. What is already there then: arm/order.toml
POSTS = ("J1", 63.64)           # the four posts stand on a circle about the base joint's axis: dims.POST_AT x √2. Every M8 has the same
                                # hole, so only its place tells a post's screw from the others in the two plates
PROBE = ("J1", 136.01)          # and the two posts of the touch probe's holder: dims.PROBE_HOLDER, PROBE_POSTS
HOLD = ("J1", 98.99)            # what holds the base on the bench: dims.HOLD_DOWN_NEAR x √2. The four holes further out are spare
SCREWS = [
    ("posts to base plate", "M8", 25, 13.0, 8.0, "base plate", 9.0, 4, POSTS, (0, 0, 1)),
    ("probe's posts to base plate", "M8", 25, 13.0, 8.0, "base plate", 9.0, 2, PROBE, (0, 0, 1)),
    ("base to bench", "M8", 50, 13.0, 8.0, "base plate", 9.0, 4, HOLD, (0, 0, -1)),
    ("base turn's stop in the top plate", "M8", 25, 13.0, 8.0, "base top", 9.0, 1, None, (0, 0, 1)),
    ("base joint to top plate", "M3", 10, 5.5, 3.0, "base top", 3.4, 12, ("J1", 42.0), (0, 0, -1)),
    ("top plate to posts", "M8", 25, 13.0, 8.0, "base top", 9.0, 4, POSTS, (0, 0, -1)),
    ("shoulder bracket to base joint", "M3", 25, 5.5, 3.0, "shoulder bracket", 3.4, 14, ("J1", 31.0), (0, 0, -1)),
    ("shoulder's stops in the bracket", "M8", 25, 13.0, 8.0, "shoulder bracket", 9.0, 2, None, (0, 1, 0)),
    ("camera posts to yoke", "M8", 25, 13.0, 8.0, "camera yoke", 9.0, 2, None, (0, 0, 1)),
    ("shoulder joint to bracket", "M3", 10, 5.5, 3.0, "shoulder bracket", 3.4, 12, ("J2", 42.0), (0, -1, 0)),
    ("upper arm to shoulder joint", "M3", 25, 5.5, 3.0, "upper arm", 3.4, 16, ("J2", 31.0), (0, -1, 0)),
    ("elbow's stop in the upper arm", "M8", 40, 13.0, 8.0, "upper arm", 9.0, 1, None, (0, -1, 0)),
    ("elbow joint to upper arm", "M3", 10, 5.5, 3.0, "upper arm", 3.4, 12, ("J3", 37.0), (0, 1, 0)),
    ("forearm to elbow joint", "M3", 20, 5.5, 3.0, "forearm", 3.4, 16, ("J3", 27.0), (0, 1, 0)),
    ("J4 to end wall", "M3", 10, 5.5, 3.0, "forearm end wall", 3.4, 8, ("J4", 32.0), (-1, 0, 0)),
    ("end wall to forearm", "M3", 20, 5.5, 3.0, "forearm end wall", 3.4, 6, None, (-1, 0, 0)),
    ("wrist bracket 1 to J4", "M3", 20, 5.5, 3.0, "wrist bracket 1", 3.4, 8, ("J4", 22.0), (-1, 0, 0)),
    ("J5 to wrist bracket 1", "M3", 10, 5.5, 3.0, "wrist bracket 1", 3.4, 8, ("J5", 32.0), (0, -1, 0)),
    ("wrist bracket 2 to J5", "M3", 20, 5.5, 3.0, "wrist bracket 2", 3.4, 8, ("J5", 22.0), (0, -1, 0)),
    ("J6 to wrist bracket 2", "M3", 10, 5.5, 3.0, "wrist bracket 2", 3.4, 8, ("J6", 32.0), (-1, 0, 0)),
    ("lock ring's stops", "M3", 10, 5.5, 3.0, "tool flange", 2.5, 3, ("J6", 34.0), (1, 0, 0)),
    ("tool flange to J6", "M3", 20, 5.5, 3.0, "tool flange", 3.4, 8, ("J6", 22.0), (-1, 0, 0)),
]
# more M8, on parts that are not the arm's own metal: the tools' holders (CAD/rack/rack_fusion.py) and the cameras' printed heads: length, how many in each, whether one stands for every tool or once
HOLDERS = {"tools' holders, plate and foot to the posts": (25, 4, True), "tools' holders to the bench": (50, 2, True), "touch probe's holder, plate to its posts": (25, 2, False),
           "camera heads to their posts": (25, 2, False), "mast's camera head to the mast": (25, 1, False), "mast to its foot": (25, 1, False), "mast's foot to the bench": (50, 2, False)}
# what stands on wood or clamps plastic is tightened once more after the first weeks (arm/order.toml), so a key has to reach it on the finished arm too. By the names here, or of the
# thing in mounts.py. True: the screw comes right out for it, to get its glue. AGAIN_BEFORE: not after weeks, but while the arm is put together, before this thing
# comes, the first that gets in the way
AGAIN = {"base to bench": True, "tools' holders to the bench": True, "mast's foot to the bench": True, "mast's camera head to the mast": False, "camera heads to their posts": False, "plug plate": False, "Jetson tray": False, "control board": False}
AGAIN_BEFORE = {}
SHORT = {"base turn's stop in the top plate": 10.0}       # mm in the thread, less than one and a half diameters: CAD/loads.py has the sum
WASHER = {"lock ring's stops": 0.8}     # mm of washer under these heads (arm/bought.toml has the washers)
HEAD_HIGH = {5.5: 3.0, 7.0: 4.0, 10.0: 6.0, 13.0: 8.0}     # by head Ø: M3, M4, M6, M8. All socket head cap screws
STEEL = 7.85e-6                 # kg/mm³


def tight(name):
    """How tight a group of screws is drawn, N·m: arm/order.toml."""
    return tomllib.loads((Path(__file__).resolve().parents[1] / "arm" / "order.toml").read_text(encoding="utf-8"))["tight"][name]["nm"]


def weight(size, long, head):
    """One screw's, kg: its head, and its thread as a rod of 85 % of its diameter."""
    d = float(size[1:])
    return STEEL * math.pi / 4 * (head ** 2 * HEAD_HIGH[head] + (.85 * d) ** 2 * long)
