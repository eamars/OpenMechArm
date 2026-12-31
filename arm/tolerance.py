"""What machining tolerances do to where the tool is, and which screws still go in: the sums of docs/accuracy.md.

Run:  python arm/tolerance.py            (about a minute)

Two parts.

1. Screws. A screw goes in when its clearance hole and the thread below it are off by less than the room round the screw.
   Printed for every screwed joint between a part and a bought joint, against the general class and against what the
   drawing can ask.

2. The tool. Many arms are "made", each with every seat a little off within its tolerance: where a joint's axis stands, with the play of its fits,
   how it leans, how the part on its output leans, how far along its axis the output stands (the joint maker's own
   tolerance), and where its zero pin puts its zero. Each arm is then sent to the same poses, and three things are read:
   how far the tool is from where the controller thinks it is, how much of that is left over a 60 mm print and over the
   250 mm plate once the plate has been probed, and which kind of error gives the most.

The general class is ISO 2768-mK, what a shop promises when a drawing says nothing. Fits are ISO 286.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))
sys.path.insert(0, str(REPO / "CAD"))

import dims  # noqa: E402
import kinematics  # noqa: E402
import solids  # noqa: E402


def general(mm):
    """ISO 2768-m: plus or minus, for a length in mm."""
    return next(t for top, t in ((3, .1), (6, .1), (30, .2), (120, .3), (400, .5), (1000, .8)) if mm <= top)


def flat(mm):
    """ISO 2768-K: flatness over a length in mm."""
    return next(t for top, t in ((10, .05), (30, .1), (100, .2), (300, .4), (1000, .6)) if mm <= top)


def square(mm):
    """ISO 2768-K: how far one face may be out of square to another, over the shorter of the two, mm."""
    return next(t for top, t in ((100, .4), (300, .6), (1000, .8)) if mm <= top)


# ---- 1. screws ---------------------------------------------------------------------------------------------------------------
# joint: (screw, its clearance hole in our part, the circle it sits on, how many). From CAD/dims.py and the makers' drawings
SCREWED = {"a big joint's ring (J1, J2): 12 M3 on Ø84": (3.0, 3.4, 84.0, 12), "a big joint's output (J1, J2): 16 M3 on Ø62": (3.0, 3.4, 62.0, 16),
           "the elbow joint's ring: 12 M3 on Ø74": (3.0, 3.4, 74.0, 12), "the elbow joint's output: 16 M3 on Ø54": (3.0, 3.4, 54.0, 16),
           "a wrist joint's ring: 8 M3 on Ø64": (3.0, 3.4, 64.0, 8), "a wrist joint's output: 8 M3 on Ø44": (3.0, 3.4, 44.0, 8)}
THEIRS = 0.05       # how far a thread in a joint may be off its place. Not given by EYOU: assumed


def screws():
    print("Screws into a joint: how far our hole may be off its place before a screw binds (the joint's own threads taken as within 0.05 mm, assumed)")
    print(f"  {'':<46}{'room round the screw':>22}{'our hole may be off':>21}{'the general class allows':>26}")
    for name, (screw, hole, circle, count) in SCREWED.items():
        room = (hole - screw) / 2
        ours = room - THEIRS
        print(f"  {name:<46}{room:19.2f} mm{ours:18.2f} mm{general(circle):23.2f} mm   {'binds' if general(circle) > ours else 'goes in'}")
    print("  So every pattern needs its place given on the drawing: within Ø0.2 of true (0.1 either way) for M3 in a 3.4 hole.")


# ---- 2. the tool -------------------------------------------------------------------------------------------------------------
# for each joint: the seat's diameter (its ring), the output's diameter, how far its zero pin is from its axis, and the longest
# drawn length that places its axis in the part before it. mm. From arm/joints.toml and CAD/dims.py
SEATS = {n: (ring, out, dims.ZERO_AT[n][0], far) for n, ring, out, far in (("J1", 90.0, 70.0, 90.0), ("J2", 90.0, 70.0, 191.0), ("J3", 80.0, 60.0, 300.0), ("J4", 70.0, 50.0, 252.0), ("J5", 70.0, 50.0, 62.0), ("J6", 70.0, 50.0, 77.0))}
MAKER_ALONG = {"J1": 0.3, "J2": 0.3, "J3": 0.3, "J4": 0.3, "J5": 0.3, "J6": 0.3}       # the output face along the axis, EYOU's drawings

# what each class of drawing allows, for one joint, mm and rad:
#   (its axis off its place; its axis leaning, as the part that holds it has its two seats out of square or out of parallel;
#    the part on its output leaning, as that face is not flat; along the axis; its zero)
SQUARE, APART = 0.1, 0.1            # what the drawing asks between a part's two seats (docs/accuracy.md): mm over the seat, how square or parallel; mm either way, how far apart
FLAT = 0.03         # mm: how flat the drawing asks each face under an output. EYOU asks 0.01, which milling does not give
FIT = 0.1           # mm that each hole which centres something may be over its name: a joint's pocket, the rim on J1's output, the centring pin's hole, the zero pin's round hole and its slot
RING = {"J1": 0.035, "J2": 0.035} | dict.fromkeys(("J3", "J4", "J5", "J6"), 0.030)     # how far under its name EYOU grinds a joint's ring (h7), and J1's output
PLACE = 0.1         # mm to any side that a hole of a joint's screw pattern may stand off its place, counted from its seat: within Ø0.2
PIN_PLACE = 0.05    # the same for the zero pin's round hole and its slot: within Ø0.1. Every part that has one is in the class ±0.05 anyway
POSTS, FLOORS = 0.05, 0.05          # mm: how far the base's four posts may differ in length, and the four floors they stand on in height
STOP_AT, STOP_FACE = 0.05, 0.05     # mm: a shoulder stop's thread off its place (within Ø0.1), and the face of a key that meets its ring
TONGUE = 0.05       # mm: the forearm's tongue and the slot it lies in, each either way
OUTPUT, BORE = 0.030, 0.1           # the bore: over its name, by EYOU's drawing of the PHU14; the two others name nothing and are taken alike
UNDER = {n: joint["spec"]["bore_d"] - dims.PINS[n] for n, joint in solids.joints().items() if n in dims.PINS}       # the centring pin under its bore
ZERO_UNDER = 0.008                  # a zero pin, a needle roller, under its name


def room(*parts):
    """The mean square of a room that is the sum of these, each anywhere from .. to, mm²."""
    return sum((a + b) / 2 for a, b in parts) ** 2 + sum((b - a) ** 2 / 12 for a, b in parts)


def play(name):
    """How far a joint's axis lies aside, one way, by the fits: the joint in its pocket, and before it the part on the joint before. As a spread: each lies anywhere where its room lets it, mm."""
    before = {b: a for a, b in zip(SEATS, list(SEATS)[1:])}.get(name)
    fits = [room((0, FIT), (0, RING[name]))]
    if before == "J1":
        fits += [room((0, FIT), (0, OUTPUT))]
    elif before:
        fits += [room((0, wide), (UNDER[before],) * 2) for wide in (FIT, BORE)]
    return math.sqrt(sum(fits) / 16)


named = lambda s: next(n for n, its in SEATS.items() if its is s)
placed = lambda mm, s: math.sqrt(mm ** 2 + 3 * play(named(s)) ** 2)     # with the play on top: what a spread like that comes to as "anywhere between plus and minus"
ZERO = math.sqrt(2 * room((0, FIT), (0, ZERO_UNDER)) / 4)               # the zero pin in its round hole and in its slot, the same way. At the most it is (FIT + ZERO_UNDER), 0.11.
#                                                                        That the two holes stand PIN_PLACE off, which the drawings allow, is counted in the last class only: cut in one clamping with their seat they stand within 0.03
apart = lambda s: general(s[3]) if s is SEATS["J1"] else APART          # J1's seat is on the base, which hangs on no joint
CLASSES = {
    "nothing asked: the general class": lambda s: (placed(general(s[3]), s), square(s[0]) / s[0], flat(s[1]) / s[1], 0.2, math.sqrt(2) * general(s[2]) / s[2]),
    "the list, but the seats' distances left to it": lambda s: (placed(general(s[3]), s), SQUARE / s[0], FLAT / s[1], 0.1, ZERO / s[2]),
    "the drawings' list asked": lambda s: (placed(apart(s), s), SQUARE / s[0], FLAT / s[1], 0.1, ZERO / s[2]),
    "the list, but the seats' angle left to it": lambda s: (placed(apart(s), s), square(s[0]) / s[0], FLAT / s[1], 0.1, ZERO / s[2]),
    "the drawings' list, and the pins' holes too anywhere in their Ø0.1": lambda s: (placed(apart(s), s), SQUARE / s[0], FLAT / s[1], 0.1, math.hypot(ZERO, math.sqrt(1.5) * PIN_PLACE) / s[2]),
}
ASKED = "the drawings' list asked"
KINDS = ("where the axes stand, by seats and fits", "how square each part's two seats are", "how flat the faces under the outputs are", "along the axes (ours and the joint maker's)", "the zeros")


def about(axis, point, angle):
    a = axis / np.linalg.norm(axis)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    r = np.eye(3) + math.sin(angle) * k + (1 - math.cos(angle)) * k @ k
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = r, point - r @ point
    return t


def made(arm, rng, allow, only=None):
    """One arm as made: for each joint its axis, a point on it, the lean and shift of everything after it, and its zero's error."""
    out = []
    for name, a, face in zip(arm.names, arm.axes, arm.points):
        place, lean, next_lean, along, zero = allow(SEATS[name])
        use = [1.0 if only in (None, k) else 0.0 for k in range(5)]
        a, face = np.array(a, float), np.array(face, float)
        u = np.cross(a, [1.0, 0.0, 0.0]) if abs(a[0]) < 0.9 else np.cross(a, [0.0, 1.0, 0.0])
        u /= np.linalg.norm(u)
        v = np.cross(a, u)
        e = rng.uniform(-1, 1, 8)
        axis = a + use[1] * lean * (e[0] * u + e[1] * v)
        point = face + use[0] * place * (e[2] * u + e[3] * v)
        after = about(u, face, use[2] * next_lean * e[4]) @ about(v, face, use[2] * next_lean * e[5])
        after[:3, 3] += use[3] * (along * e[6] + MAKER_ALONG[name] * rng.uniform(-1, 1)) * a
        out.append((axis, point, after, use[4] * zero * e[7]))
    return out


def tool(arm, built, q):
    t = np.eye(4)
    for (axis, point, after, zero), angle in zip(built, q):
        t = t @ about(axis, point, angle + zero) @ after
    return (t @ arm.home)[:3, 3]


def fitted(found, meant):
    """What is left of `found` against `meant` after the best shift and turn (the plate probed, the print placed)."""
    a, b = found - found.mean(axis=0), meant - meant.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(vt.T @ u.T))
    r = vt.T @ np.diag([1, 1, d]) @ u.T
    return np.linalg.norm(a @ r.T - b, axis=1)


def poses(arm, half, n=5, height=60.0):
    import reach
    out = []
    for x in np.linspace(reach.PLATE_X - half, reach.PLATE_X + half, n):
        for y in np.linspace(-half, half, n):
            q = next((q for q in arm.ik(reach.down_pose(x, y, height, 0.0)) if arm.working(q)), None)
            if q is not None:
                out.append(q)
    return out


def tools(arms=300, seed=1):
    arm = kinematics.load()
    boat, plate = poses(arm, 30.0), poses(arm, 125.0)
    meant = {id(p): np.array([arm.fk(q)[:3, 3] for q in p]) for p in (boat, plate)}
    print(f"\nThe tool, tool down 60 mm over the plate, {arms} arms made within each class ({len(boat)} places over a 60 mm print, {len(plate)} over the 250 mm plate):")
    print(f"  {'what the drawing asks':<68}{'tool off its place':>22}{'left over a 60 mm print':>26}{'left over the plate':>22}")
    print(f"  {'':<68}{'usual, worst in 20':>22}{'usual, worst in 20':>26}{'usual, worst in 20':>22}")
    results = {}
    for name, allow in CLASSES.items():
        rng = np.random.default_rng(seed)
        off, small, large = [], [], []
        for _ in range(arms):
            built = made(arm, rng, allow)
            got = {id(p): np.array([tool(arm, built, q) for q in p]) for p in (boat, plate)}
            off.append(np.linalg.norm(got[id(plate)] - meant[id(plate)], axis=1).max())
            small.append(fitted(got[id(boat)], meant[id(boat)]).max())
            large.append(fitted(got[id(plate)], meant[id(plate)]).max())
        results[name] = (off, small, large)
        print(f"  {name:<68}" + "".join(f"{np.median(v):12.2f}, {np.percentile(v, 95):5.2f} mm" + " " * pad for v, pad in ((off, 0), (small, 4), (large, 0))))
    print("\nWhich kind of error gives how much (with the list asked; the usual arm):")
    allow = CLASSES[ASKED]
    for k, kind in enumerate(KINDS):
        rng = np.random.default_rng(seed)
        off, small, large = [], [], []
        for _ in range(arms):
            built = made(arm, rng, allow, only=k)
            got = {id(p): np.array([tool(arm, built, q) for q in p]) for p in (boat, plate)}
            off.append(np.linalg.norm(got[id(plate)] - meant[id(plate)], axis=1).max())
            small.append(fitted(got[id(boat)], meant[id(boat)]).max())
            large.append(fitted(got[id(plate)], meant[id(plate)]).max())
        print(f"  {kind:<50}{np.median(off):12.2f} mm off its place{np.median(small):12.3f} mm over a print{np.median(large):10.3f} mm over the plate")
    return results


def figure(results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = REPO / "out"
    out.mkdir(exist_ok=True)
    labels = ["nothing asked:\nthe general class", "the list, but for the\nseats' distances", "the drawings'\nlist asked", "any of them, after the\narm is measured once"]
    results = dict(list(results.items())[:3])
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, k, title, top in zip(axes, range(3), ("How far the tool is from where\nthe controller thinks it is", "What is left over a 60 mm print\nonce the plate is probed",
                                                  "What is left over the\n250 mm plate"), (8.2, 0.70, 3.4)):
        for y, (name, r) in enumerate(reversed(list(results.items())), start=1):
            usual, worst = np.median(r[k]), np.percentile(r[k], 95)
            ax.barh(y, usual, color="#2c6fbb", height=0.5, zorder=2)
            ax.plot([usual, worst], [y, y], color="#1b3f6b", lw=1.6, zorder=3)
            ax.plot([worst, worst], [y - 0.14, y + 0.14], color="#1b3f6b", lw=1.6, zorder=3)
            ax.text(worst + top * 0.02, y, f"{usual:.2f} mm", va="center", fontsize=9.5, color="#333")
        ax.text(top * 0.02, 0, "what the measuring leaves", va="center", fontsize=9.5, color="#555")
        ax.set_yticks(range(4), list(reversed(labels)) if k == 0 else [""] * 4)
        ax.set_xlim(0, top)
        ax.set_ylim(-0.6, 3.6)
        ax.set_xlabel("mm", fontsize=9.5)
        ax.set_title(title, loc="left", fontsize=10.5, color="#333")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#999")
        ax.tick_params(labelsize=9, colors="#555")
    fig.suptitle("What machining tolerances do to the tool. Bar: the usual arm. Whisker: the worst arm in twenty", x=0.012, ha="left", fontsize=12, color="#333")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out / "tool-error.png", dpi=110)


def main() -> int:
    screws()
    figure(tools())
    return 0


if __name__ == "__main__":
    sys.exit(main())
