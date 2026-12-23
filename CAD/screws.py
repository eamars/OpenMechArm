"""Every screw of the arm, in groups: the one place they are listed. When each goes in: arm/order.toml.

Plain data, no packages. fit.py checks them on the drawn parts; arm/bought.py takes their weight from here.
"""

import math

# name, screw, its length, head Ø, key Ø; the part its head sits on, that hole's Ø, how many; which joint's
# circle it lies on and the radius (or None); the way it goes in. What is already there then: arm/order.toml
SCREWS = [
    ("posts to base plate", "M6", 16, 10.0, 6.0, "base plate", 6.6, 4, None, (0, 0, 1)),
    ("base to bench", "M8", 40, 13.0, 8.0, "base plate", 9.0, 8, None, (0, 0, -1)),
    ("base joint to top plate", "M3", 12, 5.5, 3.0, "base top", 3.4, 12, ("J1", 42.0), (0, 0, -1)),
    ("top plate to posts", "M6", 16, 10.0, 6.0, "base top", 6.6, 4, None, (0, 0, -1)),
    ("shoulder bracket to base joint", "M3", 25, 5.5, 3.0, "shoulder bracket", 3.4, 14, ("J1", 31.0), (0, 0, -1)),
    ("shoulder joint to bracket", "M3", 12, 5.5, 3.0, "shoulder bracket", 3.4, 12, ("J2", 42.0), (0, -1, 0)),
    ("upper arm to shoulder joint", "M3", 25, 5.5, 3.0, "upper arm", 3.4, 16, ("J2", 31.0), (0, -1, 0)),
    ("stop key to upper arm", "M3", 10, 5.5, 3.0, "upper arm key", 3.4, 2, None, (0, 1, 0)),
    ("elbow joint to upper arm", "M3", 10, 5.5, 3.0, "upper arm", 3.4, 12, ("J3", 37.0), (0, 1, 0)),
    ("forearm to elbow joint", "M3", 20, 5.5, 3.0, "forearm", 3.4, 16, ("J3", 27.0), (0, 1, 0)),
    ("J4 to end wall", "M2.5", 10, 4.5, 2.5, "forearm end wall", 2.7, 12, ("J4", 23.5), (-1, 0, 0)),
    ("end wall to forearm", "M4", 20, 7.0, 3.5, "forearm end wall", 4.5, 6, None, (-1, 0, 0)),
    ("wrist bracket 1 to J4", "M3", 8, 5.5, 3.0, "wrist bracket 1", 3.4, 8, ("J4", 13.5), (-1, 0, 0)),
    ("J5 to wrist bracket 1", "M2.5", 10, 4.5, 2.5, "wrist bracket 1", 2.7, 12, ("J5", 23.5), (0, -1, 0)),
    ("wrist bracket 2 to J5", "M3", 8, 5.5, 3.0, "wrist bracket 2", 3.4, 8, ("J5", 13.5), (0, -1, 0)),
    ("J6 to wrist bracket 2", "M2.5", 10, 4.5, 2.5, "wrist bracket 2", 2.7, 12, ("J6", 23.5), (-1, 0, 0)),
    ("tool flange to J6", "M3", 8, 5.5, 3.0, "tool flange", 3.4, 8, ("J6", 13.5), (-1, 0, 0)),
    ("lid to upper arm", "M3", 8, 5.5, 3.0, "upper arm lid", 3.4, 17, None, (0, -1, 0)),
    ("shoulder cover", "M3", 8, 5.5, 3.0, "shoulder cover", 3.4, 2, None, (0, 1, 0)),
    ("upper arm cover", "M3", 10, 5.5, 3.0, "upper arm cover", 3.4, 6, None, (0, -1, 0)),
    ("elbow cover", "M3", 10, 5.5, 3.0, "elbow cover", 3.4, 4, None, (0, -1, 0)),
    ("forearm cover", "M3", 8, 5.5, 3.0, "forearm cover", 3.4, 5, None, (0, 1, 0)),
    ("J5 cover", "M3", 8, 5.5, 3.0, "J5 cover", 3.4, 4, None, (0, 1, 0)),
    ("base front cover", "M3", 8, 5.5, 3.0, "base front cover", 3.4, 2, None, (0, 0, -1)),
    ("base left cover", "M3", 8, 5.5, 3.0, "base left cover", 3.4, 2, None, (0, 0, -1)),
    ("base rear cover", "M3", 8, 5.5, 3.0, "base rear cover", 3.4, 2, None, (0, 0, -1)),
    ("base right cover", "M3", 8, 5.5, 3.0, "base right cover", 3.4, 2, None, (0, 0, -1)),
]
HEAD_HIGH = {5.5: 3.0, 4.5: 2.5, 7.0: 4.0, 10.0: 6.0, 13.0: 8.0}     # by head Ø: M3, M2.5, M4, M6, M8. All socket head cap screws
STEEL = 7.85e-6                 # kg/mm³


def weight(size, long, head):
    """One screw's, kg: its head, and its thread as a rod of 85 % of its diameter."""
    d = float(size[1:])
    return STEEL * math.pi / 4 * (head ** 2 * HEAD_HIGH[head] + (.85 * d) ** 2 * long)
