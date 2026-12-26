"""Does the quick tool mount hold, and does it still work with every part a little off? Hand sums from the sizes in dims.py, and finite elements for the
lock ring (CAD/ring.py).

Run:  python CAD/tool_mount.py          (half a minute)

Three balls in the tool sit on six pins in the tool flange. Three stacks of disc springs behind the lock ring pull the tool onto them. As long as
all six contacts are pressed, the tool sits as firmly as if it were one piece with the arm; so no contact may lift at work. After a knock that lifts one,
the tool falls back into place, but its tip is measured again.

The contacts are taken without friction, which would only help. Nothing here has been measured.
"""

from __future__ import annotations

import math
import os
import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent / "arm")) if p not in sys.path]
import dims as D  # noqa: E402
import mounts  # noqa: E402
import ring as lock_ring  # noqa: E402
import sizing  # noqa: E402

HOLDS = 3.3                     # N·m: what a tool's weight may ask of the mount, held level: kg x 9.81 x metres from the tool face. Every tool keeps to it
SPRING = (12.5, 6.2, 0.35, 0.45)        # mm: outside, inside, thick, cone's height (DIN 2093; GB/T 1972)
SPREAD = (0.925, 1.25)          # a disc spring's force may be this much off (DIN 2093, thinner than 1.25 mm)
RUB = (0.08, 0.15)              # greased steel on steel (assumed)
ENDS = tomllib.loads((HERE.parent / "arm" / "buses.toml").read_text(encoding="utf-8"))["touch"]["ring"]      # J6 takes a push of this share of its torque for the end of the ring's way
LOSES = 0.4                     # what J6's gear may lose at worst (assumed: EYOU gives no figure). Its limits in arm/arm.toml count with the share in arm/buses.toml
STEP, RAMP = (math.degrees(math.atan2(up, along)) for up, along in ((D.RING_SEAT, D.RING_WAY[1] - D.RING_WAY[0]), (D.RING_DROP, D.RING_WAY[2] - D.RING_WAY[1])))
#                                 degrees: what the heads climb out of their seats as the ring opens, and up the ramp as it shuts
SLOPE = max(STEP, RAMP)         # the steepest thing on the ring: what a sum takes that does not ask which way it turns
RATED = 4.2                     # GPa a ball bearing's balls may press at rest (ISO 76)
SWITCH = (1.3, -2.5, 0.5)       # the small switch under the ring: radius of its lever's round end, mm; the angle at which that stands; mm it has to come back until it clicks open (assumed)
SWITCH_SET = (0.15, 0.45)       # mm past its click that the switch may end up as it is set by hand: 0.3 is asked, with the locked ring pushed outwards on that side (arm/order.toml)
RING_YIELD = 750.0              # MPa, 42CrMo4 bought quenched and tempered, the ring's: EN 10083-3's figure for 16 to 40 mm, from memory; thinner plate has more
# What the drawings ask, mm, each to both sides (docs/accuracy.md), and what is bought
EXACT = 0.05                    # the flange's wall, its posts' length, the pins' pockets (deep, wide), the ball holes' depth, the ring's seats
PLATE = 0.10                    # the lock ring's thickness
SHOULDER = (0.0, 0.25)          # a shoulder screw's length over its name (Ganter's ISO 7379)
GLUE = (0.0, 0.03)              # under a pin or a ball (assumed)
SPRING_THICK = 0.02             # a disc spring's
PIN_UP = D.FLANGE - D.SEAT_DEEP + D.SEAT_PIN / 2        # the pins' axes and the balls' middles over J6's output
BALL_UP = PIN_UP + (D.BALL + D.SEAT_PIN) / 2 * math.cos(math.radians(45))
FACE = D.FLANGE + D.MOUNT_GAP                           # the tool face


def spring(high):
    """N of one stack of springs, pressed to this height, mm. Almen and Laszlo's formula, as in DIN 2092."""
    out, inside, t, cone = SPRING
    s, d = cone + t - high / D.SPRINGS, out / inside
    k1 = ((d - 1) / d) ** 2 / math.pi / ((d + 1) / (d - 1) - 2 / math.log(d))
    return 4 * 206e3 / (1 - .3 ** 2) * t ** 4 / k1 / out ** 2 * s / t * ((cone / t - s / t) * (cone / t - s / 2 / t) + 1)


BACK = D.FLANGE + D.MOUNT_GAP - D.STUD_LONG - D.RING_SEAT       # the locked ring's back
LOCKED = D.FLANGE_WALL - BACK - D.RING                          # the springs' height, tool locked
RIDGE = LOCKED - D.RING_SEAT                                    # and as the heads pass the edge of their seats
OPEN = D.FLANGE_WALL - D.SPRING_POST_END - D.RING               # ring open, resting on its three washers


def pairs():
    """The way each of the six pins pushes its ball, and the ball's middle: in the arm's directions, from the middle of the tool face, mm."""
    middle = np.array(mounts.on_flange(0, 0, FACE))
    for angle in D.MOUNT_SEATS:
        at = np.array(mounts.on_flange(D.MOUNT_AT, angle, BALL_UP)) - middle
        side = np.array(mounts.on_flange(D.MOUNT_AT, angle, BALL_UP, 1.0)) - middle - at
        for k in (-1, 1):
            yield (k * side + np.array([1.0, 0, 0])) / math.sqrt(2), at


ROWS = np.array([np.concatenate([n, np.cross(p, n)]) for n, p in pairs()])


def contacts(pull, moment=0.0, push=0.0, twist=0.0, roll=0.0):
    """N on each of the six contacts. pull = one spring stack's, N; a tool held level that weighs `push` N and asks `moment` N·m, with J6 turned
    by `roll` degrees; twist about J6's axis, N·m. Below zero: that contact has lifted."""
    down = np.array([0.0, math.sin(math.radians(roll)), math.cos(math.radians(roll))])
    load = np.concatenate([push * down, 1000 * moment * np.cross([1.0, 0, 0], down)]) + np.array([0, 0, 0, 1000 * twist, 0, 0])
    for angle in D.MOUNT_STUDS:
        at = np.array(mounts.on_flange(D.MOUNT_AT, angle, FACE)) - np.array(mounts.on_flange(0, 0, FACE))
        load += np.concatenate([[-pull, 0, 0], np.cross(at, [-pull, 0, 0])])
    return np.linalg.solve(ROWS.T, -load)


ROUND = range(0, 360, 5)


def until_lift(pull, **grows):
    """How many times these loads may grow before a contact lifts, whatever way J6 is turned."""
    rest = contacts(pull)
    return min(-rest[i] / d for a in ROUND for i, d in enumerate(contacts(pull, roll=a, **grows) - rest) if d < -1e-9)


def hertz(force):
    """GPa where a ball meets a pin, and how far they approach, mm (Brewe and Hamrock's fit)."""
    r1, r2, e = D.BALL / 2, D.SEAT_PIN / 2, 208e3 / (1 - .3 ** 2)
    rx, ry = 1 / (1 / r1 + 1 / r2), r1
    r, k = 1 / (1 / rx + 1 / ry), 1.0339 * (ry / rx) ** 0.636
    ell, f = 1.0003 + 0.5968 * rx / ry, 1.5277 + 0.6023 * math.log(ry / rx)
    a = (6 * k ** 2 * ell * force * r / (math.pi * e)) ** (1 / 3)
    return 1.5 * force / (math.pi * a * a / k) / 1000, f * (9 / (2 * ell * r) * (force / (math.pi * k * e)) ** 2) ** (1 / 3)


def give():
    """How much the seats give: 6 x 6, N and N·mm in, mm and rad out, at the middle of the tool face, in the arm's directions."""
    force = float(contacts(spring(LOCKED)).mean())
    return np.linalg.inv(ROWS.T @ ROWS * 1.5 * force / hertz(force)[1])


def turning(pull, rub, slope=SLOPE):
    """N·m at the ring to press it over the edges of the heads' seats (slope=STEP), or up the last of the ramps (RAMP)."""
    return 3 * pull * D.MOUNT_AT / 1000 * (math.tan(math.radians(slope) + math.atan(rub)) + rub)


def lever(opened, off):
    """mm the lever of the switch stands further out than on the ring's round bore, with the ring this many degrees open and off its middle by so many mm: + pushes the lever in."""
    (tip, at, _), (first, r, wide), bore = SWITCH, D.RING_PRESSES, D.RING_BORE / 2
    rim, edge = np.radians(np.linspace(-90, 90, 181)), math.radians(first - opened - at)       # where the wide part of the bore begins, seen from the lever
    middle, end = (r - wide / 2) * np.array([math.cos(edge), math.sin(edge)]), wide / 2 + 1e-9

    def fits(out):
        x, y = out + tip * np.cos(rim) + off, tip * np.sin(rim)
        far = np.hypot(x, y)
        return ((far <= bore + 1e-9) | (np.hypot(x - middle[0], y - middle[1]) <= end) | ((np.arctan2(y, x) >= edge) & (far <= r + 1e-9))).all()
    low, high = bore - tip - 2, r
    for _ in range(30):
        low, high = ((low + high) / 2, high) if fits((low + high) / 2) else (low, (low + high) / 2)
    return low - (bore - tip)


def switch_tells():
    """Degrees from locked at which the switch tells the ring shut as it closes, earliest and latest, and tells it open as it opens: over every way the ring may lie on its hub
    and the switch be set. A locked ring that reads as open is an error."""
    play, ways = (D.RING_BORE - D.FLANGE_HUB) / 2, np.arange(0, 8, 0.05)
    outs = {off: np.array([lever(a, off) for a in ways]) for off in (-play, 0.0, play)}
    shut, opened = [], []
    for by in SWITCH_SET:
        clicks = outs[-play][0] + by
        for out in outs.values():
            shut.append(ways[np.argmax(out >= clicks)] if out[0] < clicks else -1.0)
            opened.append(ways[np.argmax(out >= clicks + SWITCH[2])])
    if min(shut) < 0:
        raise ValueError("the switch may tell a locked ring open: CAD/dims.py, RING_PRESSES")
    return min(shut), max(shut), min(opened), max(opened)


def heights(bends, count=200_000):
    """Mounts made with every size somewhere inside its tolerance, all values equally likely: which part of them, in %, fails at one of the three
    places at least, and how. bends = mm that the springs bend the ring back from the heads: locked, and on the ridge."""
    luck = np.random.default_rng(1)
    off = lambda by, n=3: luck.uniform(-by, by, (n, count))
    seated = -off(EXACT) - off(EXACT) / 2 - off(EXACT) + luck.uniform(*GLUE, (3, count))      # pockets deeper or wider, holes deeper: the tool sits lower
    head = FACE + seated - D.STUD_LONG - luck.uniform(*SHOULDER, (3, count))
    wall = D.FLANGE_WALL - off(EXACT, 1)
    post = wall - (D.FLANGE_WALL - D.SPRING_POST_END) - off(EXACT)
    ring = D.RING + off(PLATE, 1)
    flat = D.SPRINGS * SPRING[2] + luck.uniform(-SPRING_THICK, SPRING_THICK, (3, D.SPRINGS, count)).sum(1)
    air = head - D.RING_SEAT - off(EXACT) - post
    share = lambda bad: 100 * float(bad.any(0).mean())
    return [("the heads do not go in", share(post + D.RING_DROP + off(EXACT) < head), 0.5),
            ("the ring does not pass the ridge: springs flat", share(wall - ring - head + bends[1] < flat), 0.5),
            ("the locked ring rests on its washers: no pull", share(air < 0), 0.5),
            ("it touches them when bent: less pull", share(air < bends[0]), 5.0)]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm, joints, _ = sizing.load(HERE.parent / "arm" / "arm.toml", HERE.parent / "arm" / "joints.toml")
    j6 = next(j for j in joints if j["name"] == "J6")
    now, low, high = spring(LOCKED), *(f * spring(LOCKED) for f in SPREAD)
    strong = SPREAD[1] * spring(RIDGE)
    still = [(lock_ring.LOCKED, strong), (lock_ring.RIDGE, strong), (lock_ring.PAST, strong), (lock_ring.LOCKED, now), (lock_ring.RIDGE, spring(RIDGE))]
    most6 = sizing.STRONG_GEAR * j6["lock_torque"]           # N·m, if the gear loses only 10 %
    turned = lock_ring.turnings(strong, SLOPE, RUB[1]) + lock_ring.jammed(strong, most6, RUB[1])
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(lock_ring.one, still + turned))
    far = 100.0
    heavy = dict(moment=HOLDS, push=1000 * HOLDS / far)
    quick = 1 + math.radians(sizing.ACCEL_DEG_S2) * (arm["tool_face"]["centre"][0] + far) / 1000 / 9.81       # the arm stretched out, speeding up
    most = lambda pull, **load: max(contacts(pull, roll=a, **load).max() for a in ROUND)
    print(f"Springs, {D.SPRINGS} of {SPRING[0]} x {SPRING[1]} x {SPRING[2]} at each of three places: {3 * spring(OPEN):.0f} N in all with the ring open, {3 * now:.0f} locked, "
          f"{3 * spring(RIDGE):.0f} as it turns over the edge; {3 * low:.0f} to {3 * high:.0f} locked, as such springs vary")
    print(f"Each of the six contacts, no tool's weight: {contacts(now).min():.0f} to {contacts(now).max():.0f} N, {hertz(contacts(now).max())[0]:.2f} GPa")
    c = give()
    print(f"A push of 10 N across, 100 mm out from the tool face, moves the tool in its seat by {1000 * 10 * (c[2, 2] + 2 * far * abs(c[2, 4]) + far ** 2 * c[4, 4]):.1f} µm")
    for rub in RUB:
        t = turning(spring(RIDGE), rub, STEP)
        print(f"Turning the ring over the edge, friction {rub}: {t:.1f} N·m, {1000 * t / D.RING_LEVER[0]:.0f} N at one lever end; up the ramp as it shuts {turning(spring(RIDGE), rub, RAMP):.1f} N·m")
    for knock in (17.0, j6["spec"]["bending_moment"]):
        ball = 1000 * knock / (2 * D.MOUNT_AT) + now
        print(f"A knock of {knock:.0f} N·m tips the tool over one ball: about {ball:.0f} N there, {hertz(ball / math.sqrt(2))[0]:.1f} GPa, and as much on one shoulder screw (M4 of class 12.9 stands 8500), "
              "if the lock ring did not bend. What it does to the ring: CAD/lock_contacts.py")
    first, shut, soon, late = switch_tells()
    seats = math.degrees((D.RING_WAY[0] - math.sqrt(D.STUD_HEAD ** 2 - D.RING_NECK ** 2) / 2) / D.MOUNT_AT)         # degrees from locked at which a head begins to climb out of its seat
    print(f"The switch under the ring tells it shut from {first:.1f} to {shut:.1f} degrees on, as it closes, and open from {soon:.1f} to {late:.1f}, as it opens: by how it was set and how the ring lies on its hub")
    out = [("the switch tells the ring shut: are the heads in their seats by then?", shut, seats, "deg", 1.0),
           ("a ball lifting: the heaviest tool, held level as the arm speeds up; weakest springs", quick * HOLDS, HOLDS * until_lift(low, **heavy), "N·m", 1.3),
           ("a ball lifting: J6 twisting at its drive's limit, its gear losing only 10 %, no tool's weight; weakest springs", sizing.STRONG_GEAR * j6["torque_limit"], until_lift(low, twist=1.0), "N·m", 1.0),
           ("a ball pressing its pin, heaviest tool, strongest springs", hertz(most(high, **heavy))[0], RATED, "GPa", 1.0),
           (f"opening the ring by J6, its gear losing {100 * LOSES:.0f} %, most friction, strongest springs", turning(SPREAD[1] * spring(RIDGE), RUB[1], STEP), (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.5),
           ("the same, before J6 pushes so hard that it takes it for the end of the ring's way", turning(SPREAD[1] * spring(RIDGE), RUB[1], STEP), ENDS * (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.2),
           ("shutting it, up the top of the ramps, before J6 takes that for the end", turning(SPREAD[1] * spring(RIDGE), RUB[1], RAMP), ENDS * (1 - LOSES) / sizing.BEST_GEAR * most6, "N·m", 1.2),
           ("the ring bent between springs and screws, strongest springs", max(mpa for mpa, _ in found[:3]), RING_YIELD, "MPa", 1.5),
           (f"the same, and a holder's studs turn it with {lock_ring.studs(strong, SLOPE, RUB[1])[0]:.0f} N, at worst on one lever end alone", max(mpa for mpa, _ in found[5:11]), RING_YIELD, "MPa", 1.5),
           (f"the ring jammed, J6 pushing with {most6:.0f} N·m, its gear losing only 10 %", max(mpa for mpa, _ in found[11:]), RING_YIELD, "MPa", 1.0)]
    print("\nOf mounts made as the drawings ask, with shoulder screws of the usual tolerance:")
    bad = 0
    bends = [float(np.mean(at_springs)) for _, at_springs in found[3:5]]
    print(f"  (the springs bend the ring back by {bends[0]:.2f} mm locked, {bends[1]:.2f} on the ridge)")
    for what, part, most_ in heights(bends):
        bad += part > most_
        print(f"  {'pass' if part <= most_ else 'FAIL'}  {what:<52} {part:4.1f} %, at most {most_:g} asked")
    print()
    for what, asked, stands, unit, wanted in out:
        ok = stands / asked >= wanted
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {what:<100} {asked:6.1f} of {stands:6.1f} {unit:<4} x{stands / asked:.2f}, x{wanted:g} asked")
    print("\nVerdict:", f"FAIL, {bad}" if bad else f"pass, for tools of up to {HOLDS} N·m")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
